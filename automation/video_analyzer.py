#!/usr/bin/env python3
"""Local, free video candidate finder using FFmpeg/FFprobe.

This is an explainable scene-change heuristic, not an AI virality predictor.
Usage: python automation/video_analyzer.py /path/to/video.mp4 --min 15 --max 45 --top 10
"""
from __future__ import annotations
import argparse, json, re, shutil, subprocess, sys
from pathlib import Path

def run(args):
    return subprocess.run(args, text=True, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("video", type=Path)
    p.add_argument("--min", dest="min_duration", type=float, default=15)
    p.add_argument("--max", dest="max_duration", type=float, default=45)
    p.add_argument("--top", type=int, default=10)
    p.add_argument("--output", type=Path, default=Path("clip-candidates.json"))
    p.add_argument("--threshold", type=float, default=0.28)
    a=p.parse_args()
    if not a.video.is_file():
        p.error(f"Video not found: {a.video}")
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        p.error("Install FFmpeg and FFprobe first; both must be on PATH.")
    if a.min_duration <= 0 or a.max_duration < a.min_duration or a.top < 1:
        p.error("Invalid duration or top count.")
    probe=run(["ffprobe","-v","error","-show_entries","format=duration:format_tags=title",
               "-of","json",str(a.video)])
    meta=json.loads(probe.stdout)
    duration=float(meta.get("format",{}).get("duration",0))
    if duration <= 0:
        p.error("Could not read video duration.")
    cmd=["ffmpeg","-hide_banner","-i",str(a.video),"-vf",
         f"select='gt(scene,{a.threshold})',showinfo","-an","-f","null","-"]
    proc=subprocess.run(cmd,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if proc.returncode not in (0,1):
        print(proc.stderr[-2000:],file=sys.stderr); return 2
    cuts=[0.0]
    for m in re.finditer(r"pts_time:([0-9]+(?:\\.[0-9]+)?)",proc.stderr):
        t=float(m.group(1))
        if 0 < t < duration and (not cuts or t-cuts[-1] >= 1.0):
            cuts.append(t)
    cuts.append(duration)
    candidates=[]
    # Consider windows beginning at detected scene changes; retain a broad range.
    for start in cuts[:-1]:
        for length in (a.min_duration, min(30.0,a.max_duration), a.max_duration):
            if length < a.min_duration or start+length > duration:
                continue
            end=start+length
            count=sum(1 for c in cuts[1:-1] if start < c <= end)
            density=count/length
            # Transparent scene-activity score only; no claim about audience virality.
            score=min(100,round(density*300))
            candidates.append({"start_seconds":round(start,2),"end_seconds":round(end,2),
                "duration_seconds":round(length,2),"scene_changes":count,
                "scene_activity_score":score,
                "reason":"Based only on detected visual scene changes; manually review hook, story and audio."})
    candidates.sort(key=lambda x:(x["scene_activity_score"],x["scene_changes"]),reverse=True)
    # Remove near-duplicate start points to provide a useful shortlist.
    selected=[]
    for c in candidates:
        if all(abs(c["start_seconds"]-s["start_seconds"]) >= 5 for s in selected):
            selected.append(c)
        if len(selected)>=a.top: break
    result={"video":a.video.name,"duration_seconds":round(duration,2),
      "detected_scene_changes":len(cuts)-2,"method":"FFmpeg scene-change heuristic",
      "warning":"Not an AI virality score. Scene changes alone cannot determine quality or viral potential.",
      "candidates":selected}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\\n",encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    print(f"Saved: {a.output}")
    return 0
if __name__=="__main__":
    raise SystemExit(main())
