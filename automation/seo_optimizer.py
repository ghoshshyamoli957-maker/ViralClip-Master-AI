#!/usr/bin/env python3
"""Free, offline-first SEO pack generator for short-form videos."""
from __future__ import annotations
import argparse, html, json, re, sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree
STOP=set("the and for with that this from your you are was were have has into about what when where how why a an to of in on is it as be by or at".split())
def words(text): return re.findall(r"[\w'-]+",text.lower(),flags=re.UNICODE)
def fetch_google_trends(geo="US",timeout=8):
    """Best-effort free Google Trends RSS. Returns [] if offline or unavailable."""
    url="https://trends.google.com/trending/rss?geo="+re.sub(r"[^A-Z]","",geo.upper())[:2]
    try:
        req=Request(url,headers={"User-Agent":"ViralClipMasterAI/1.0"})
        with urlopen(req,timeout=timeout) as response: root=ElementTree.fromstring(response.read())
        return [x.findtext("title","").strip() for x in root.findall(".//item") if x.findtext("title","").strip()][:20]
    except Exception: return []
def build_pack(topic,transcript="",language="en",platform="youtube",keywords=None,trends=None,channel=""):
    topic=re.sub(r"\s+"," ",topic).strip()
    if not topic: raise ValueError("A non-empty video topic is required.")
    keywords=[x.strip() for x in (keywords or []) if x.strip()]
    trends=[x.strip() for x in (trends or []) if x.strip()]
    transcript=re.sub(r"\s+"," ",transcript).strip()
    terms=[w for w in words(topic) if w not in STOP and len(w)>2]
    freq=Counter(w for w in words(transcript) if w not in STOP and len(w)>3)
    extracted=[w for w,_ in freq.most_common(8)]
    matched=[t for t in trends if any(x in t.lower() for x in terms)]
    selected=list(dict.fromkeys(keywords+matched+terms+extracted))[:12]
    focus=selected[0] if selected else topic
    title=(f"{topic[:78]} | {focus.title()} Explained" if platform.lower()=="youtube" else f"{topic[:78]} — watch till the end")[:100]
    description=(f"{topic}.\n\nIn this video: {', '.join(selected[:6])}.\n\nWatch to the end, share your thoughts in the comments, and follow for more."+(f"\n\n{channel.strip()}" if channel.strip() else "")).strip()
    tags=list(dict.fromkeys(selected+[platform.lower()]))
    hashtags=["#"+re.sub(r"[^\w]","",x.title().replace(" ","")) for x in tags if re.sub(r"[^\w]","",x)][:12]
    captions={"short":(f"{topic} — what do you think? Comment below. "+" ".join(hashtags[:5]))[:500],
      "question_hook":f"Did you know this about {topic}? Tell us below. "+" ".join(hashtags[:5]),
      "educational":f"Here is the key takeaway from {topic}. Save this for later. "+" ".join(hashtags[:5])}
    headline=topic.upper()[:32]
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#101b38"/><stop offset="1" stop-color="#55318b"/></linearGradient></defs><rect width="1280" height="720" fill="url(#bg)"/><circle cx="1080" cy="330" r="210" fill="#f4b942"/><rect x="58" y="70" width="760" height="580" rx="34" fill="#111827" opacity=".76"/><text x="105" y="300" font-family="Arial,sans-serif" font-size="78" font-weight="900" fill="#fff">{html.escape(headline)}</text><text x="108" y="390" font-family="Arial,sans-serif" font-size="34" font-weight="700" fill="#f4b942">WATCH • LEARN • SHARE</text><text x="108" y="590" font-family="Arial,sans-serif" font-size="24" fill="#fff">ViralClip Master AI • edit this template</text></svg>'''
    return {"generated_at_utc":datetime.now(timezone.utc).isoformat(),"topic":topic,"language":language,"platform":platform,
      "title":title,"description":description,"hashtags":hashtags,"captions":captions,
      "keywords":{"primary":selected[:5],"secondary":selected[5:12],"trend_matches":matched,
      "trend_source":"Google Trends RSS (best effort)" if trends else "No live trend feed; topic/transcript keywords only",
      "note":"Trend overlap is relevance filtering, not search-volume or ranking data."},
      "thumbnail":{"format":"1280x720 SVG editable vector","headline":headline,"layout":"Large high-contrast headline left; real subject/frame right; safe margins.",
      "visual_direction":"Replace placeholder with representative footage or licensed/original imagery; avoid misleading claims.","alt_text":f"Thumbnail about {topic}"},
      "thumbnail_svg":svg,"review":{"check_spelling":True,"verify_claims":True,"check_rights":True,"human_approval_required":True,
      "note":"No SEO tool can guarantee reach, ranking, monetization or virality."}}
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--topic",required=True); p.add_argument("--transcript",default="")
    p.add_argument("--language",default="en"); p.add_argument("--platform",choices=["youtube","tiktok","instagram"],default="youtube")
    p.add_argument("--keyword",action="append",default=[]); p.add_argument("--trend",action="append",default=[])
    p.add_argument("--fetch-trends",action="store_true"); p.add_argument("--channel",default=""); p.add_argument("--output-dir",default="seo-output")
    a=p.parse_args(); trends=a.trend+(fetch_google_trends("US") if a.fetch_trends else [])
    try: pack=build_pack(a.topic,a.transcript,a.language,a.platform,a.keyword,trends,a.channel)
    except ValueError as e: print("ERROR: "+str(e),file=sys.stderr); return 2
    out=Path(a.output_dir); out.mkdir(parents=True,exist_ok=True)
    (out/"seo-pack.json").write_text(json.dumps(pack,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (out/"thumbnail-template.svg").write_text(pack["thumbnail_svg"],encoding="utf-8")
    copy="TITLE\n"+pack["title"]+"\n\nDESCRIPTION\n"+pack["description"]+"\n\nCAPTIONS\n"+json.dumps(pack["captions"],ensure_ascii=False,indent=2)+"\n\nHASHTAGS\n"+" ".join(pack["hashtags"])+"\n"
    (out/"publish-copy.txt").write_text(copy,encoding="utf-8")
    print(json.dumps({k:v for k,v in pack.items() if k!="thumbnail_svg"},ensure_ascii=False,indent=2))
    print(f"Created SEO pack in {out}"); return 0
if __name__=="__main__": raise SystemExit(main())
