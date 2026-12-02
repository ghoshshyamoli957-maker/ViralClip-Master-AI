#!/usr/bin/env python3
"""Render reviewed clip-candidates.json ranges with FFmpeg (free, local).

Default output is vertical 1080x1920 H.264/AAC MP4 at 30 fps.
Use --resolution 2160x3840 for 4K vertical output (larger files and much slower).
"""
from __future__ import annotations
import argparse, json, shutil, subprocess
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("video",type=Path)
    p.add_argument("--candidates",type=Path,default=Path("clip-candidates.json"))
    p.add_argument("--output-dir",type=Path,default=Path("rendered-clips"))
    p.add_argument("--resolution",choices=("1080x1920","2160x3840"),default="1080x1920")
    p.add_argument("--fps",type=int,default=30)
    p.add_argument("--crf",type=int,default=20,help="H.264 quality: lower is higher quality/larger file (18-28 recommended)")
    p.add_argument("--preset",choices=("ultrafast","superfast","veryfast","faster","fast","medium","slow"),default="veryfast")
    p.add_argument("--limit",type=int,default=5)
    a=p.parse_args()
    if not a.video.is_file(): p.error(f"Video not found: {a.video}")
    if not a.candidates.is_file(): p.error(f"Candidates JSON not found: {a.candidates}")
    if not shutil.which("ffmpeg"): p.error("FFmpeg is not installed or not on PATH.")
    if a.fps<1 or a.limit<1 or not 0<=a.crf<=51: p.error("Invalid fps, limit or CRF.")
    data=json.loads(a.candidates.read_text(encoding="utf-8"))
    candidates=data.get("candidates",[])
    if not isinstance(candidates,list) or not candidates: p.error("No candidate ranges found.")
    w,h=map(int,a.resolution.split("x"))
    vf=f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,fps={a.fps}"
    a.output_dir.mkdir(parents=True,exist_ok=True)
    rendered=[]
    for i,c in enumerate(candidates[:a.limit],1):
        start=float(c["start_seconds"]); end=float(c["end_seconds"])
        if start<0 or end<=start: continue
        target=a.output_dir/f"clip_{i:02d}_{int(start)}s.mp4"
        cmd=["ffmpeg","-hide_banner","-y","-ss",str(start),"-i",str(a.video),
             "-t",str(end-start),"-vf",vf,"-c:v","libx264","-preset",a.preset,
             "-crf",str(a.crf),"-pix_fmt","yuv420p","-c:a","aac","-b:a","192k",
             "-movflags","+faststart",str(target)]
        subprocess.run(cmd,check=True)
        rendered.append({"file":str(target),"start_seconds":start,"end_seconds":end,
                         "resolution":a.resolution,"fps":a.fps})
    report={"source":a.video.name,"rendered_count":len(rendered),"clips":rendered,
            "note":"Review crop, audio, rights and content before publishing. Upscaling to 4K does not create native 4K detail."}
    (a.output_dir/"render-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    return 0 if rendered else 1
if __name__=="__main__":
    raise SystemExit(main())
