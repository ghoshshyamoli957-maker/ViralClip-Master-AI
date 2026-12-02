#!/usr/bin/env python3
"""One-command local pipeline: transcription, clip candidates, optional rendering and SEO."""
from __future__ import annotations
import argparse,json,re,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def read_srt(path:Path)->str:
 if not path.is_file(): return ""
 blocks=re.split(r"\n\s*\n",path.read_text(encoding="utf-8-sig").strip())
 lines=[]
 for block in blocks:
  row=block.splitlines()
  lines.extend(x.strip() for x in row if x.strip() and "-->" not in x and not x.strip().isdigit())
 return " ".join(lines)
def build_render_command(video:Path,candidates:Path,output:Path,resolution:str,limit:int,preset:str,crf:int)->list[str]:
 return [sys.executable,str(ROOT/"automation"/"render_clips.py"),str(video),"--candidates",str(candidates),"--output-dir",str(output),"--resolution",resolution,"--limit",str(limit),"--preset",preset,"--crf",str(crf)]
def run(command): return subprocess.run(command,check=True)
def main():
 p=argparse.ArgumentParser(description=__doc__)
 p.add_argument("video",type=Path); p.add_argument("--topic",default=""); p.add_argument("--language",default="auto")
 p.add_argument("--model",default="small",choices=("tiny","base","small","medium","large-v3"))
 p.add_argument("--platform",choices=("youtube","tiktok","instagram"),default="youtube")
 p.add_argument("--keyword",action="append",default=[]); p.add_argument("--trend",action="append",default=[])
 p.add_argument("--fetch-trends",action="store_true"); p.add_argument("--skip-transcription",action="store_true")
 p.add_argument("--skip-analysis",action="store_true")
 p.add_argument("--render",action="store_true",help="Render top candidate clips locally with FFmpeg.")
 p.add_argument("--resolution",choices=("1080x1920","2160x3840"),default="1080x1920")
 p.add_argument("--render-limit",type=int,default=5)
 p.add_argument("--render-preset",choices=("ultrafast","superfast","veryfast","faster","fast","medium","slow"),default="veryfast")
 p.add_argument("--render-crf",type=int,default=20); p.add_argument("--output-dir",type=Path,default=Path("viralclip-output"))
 a=p.parse_args()
 if not a.video.is_file(): p.error(f"Video not found: {a.video}")
 if a.render_limit<1 or not 0<=a.render_crf<=51: p.error("Invalid render limit or CRF.")
 out=a.output_dir; out.mkdir(parents=True,exist_ok=True)
 srt=a.video.with_suffix(".srt"); metadata=srt.with_suffix(".language.json")
 if not a.skip_transcription:
  cmd=[sys.executable,str(ROOT/"automation"/"transcribe.py"),str(a.video),"--model",a.model,"--output",str(srt),"--json",str(metadata)]
  if a.language!="auto": cmd += ["--language",a.language]
  run(cmd)
 if not srt.is_file(): p.error(f"Subtitle file not found: {srt}. Run transcription or provide an existing SRT.")
 transcript=read_srt(srt)
 if not transcript: p.error("SRT contains no subtitle text.")
 detected=a.language if a.language!="auto" else "unknown"
 if metadata.is_file():
  try: detected=json.loads(metadata.read_text(encoding="utf-8")).get("detected_spoken_language",detected)
  except (OSError,json.JSONDecodeError): pass
 candidates=out/"clip-candidates.json"
 if not a.skip_analysis: run([sys.executable,str(ROOT/"automation"/"video_analyzer.py"),str(a.video),"--output",str(candidates)])
 rendered_dir=out/"rendered-clips"
 if a.render:
  if not candidates.is_file(): p.error(f"Clip candidates not found: {candidates}. Run analysis or provide candidates in the output folder.")
  run(build_render_command(a.video,candidates,rendered_dir,a.resolution,a.render_limit,a.render_preset,a.render_crf))
 from automation.seo_optimizer import build_pack,fetch_google_trends
 topic=a.topic.strip() or " ".join(transcript.split()[:12])
 trends=a.trend+(fetch_google_trends("US") if a.fetch_trends else [])
 pack=build_pack(topic,transcript,detected,a.platform,a.keyword,trends)
 pack["source_video"]=a.video.name; pack["subtitle_file"]=str(srt)
 pack["transcription_metadata"]=str(metadata) if metadata.is_file() else None
 pack["clip_candidates_file"]=str(candidates) if candidates.is_file() else None
 pack["render_report_file"]=str(rendered_dir/"render-report.json") if a.render else None
 pack["review"]["human_approval_required"]=True
 (out/"seo-pack.json").write_text(json.dumps(pack,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 (out/"thumbnail-template.svg").write_text(pack["thumbnail_svg"],encoding="utf-8")
 (out/"transcript.txt").write_text(transcript+"\n",encoding="utf-8")
 copy="TITLE\n"+pack["title"]+"\n\nDESCRIPTION\n"+pack["description"]+"\n\nCAPTIONS\n"+json.dumps(pack["captions"],ensure_ascii=False,indent=2)+"\n\nHASHTAGS\n"+" ".join(pack["hashtags"])+"\n"
 (out/"publish-copy.txt").write_text(copy,encoding="utf-8")
 summary={"video":a.video.name,"language":detected,"transcript_characters":len(transcript),"srt":str(srt),"clip_candidates":str(candidates) if candidates.is_file() else None,"render_report":str(rendered_dir/"render-report.json") if a.render else None,"rendered_clips_directory":str(rendered_dir) if a.render else None,"seo_pack":str(out/"seo-pack.json"),"thumbnail":str(out/"thumbnail-template.svg"),"publish_copy":str(out/"publish-copy.txt"),"status":"prepared_for_human_review","publishing_enabled":False}
 (out/"pipeline-report.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
 print(json.dumps(summary,ensure_ascii=False,indent=2)); return 0
if __name__=="__main__": raise SystemExit(main())
