#!/usr/bin/env python3
"""Free, standard-library-only ViralClip queue and report engine."""
from __future__ import annotations
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "automation" / "queue" / "jobs.json"
OUTPUT = ROOT / "automation" / "output"
ALLOWED_STATUSES = {"draft", "pending_review", "approved", "published", "rejected"}

def load_queue() -> dict:
    with QUEUE.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), list):
        raise ValueError("Queue must be an object containing a jobs array.")
    return data

def validate_job(job: object, index: int) -> list[str]:
    errors = []
    prefix = f"jobs[{index}]"
    if not isinstance(job, dict):
        return [f"{prefix}: job must be a JSON object."]
    for field in ("id", "title", "description", "source_url"):
        if not isinstance(job.get(field), str) or not job[field].strip():
            errors.append(f"{prefix}: '{field}' is required.")
    status = job.get("status", "draft")
    if status not in ALLOWED_STATUSES:
        errors.append(f"{prefix}: invalid status '{status}'.")
    url = job.get("source_url", "")
    if url:
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.netloc:
            errors.append(f"{prefix}: source_url must be a valid HTTPS URL.")
    duration = job.get("duration_seconds")
    if duration is not None and (not isinstance(duration, int) or duration < 1):
        errors.append(f"{prefix}: duration_seconds must be a positive integer.")
    tags = job.get("tags", [])
    if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
        errors.append(f"{prefix}: tags must be an array of strings.")
    return errors

def viral_score(metrics: object) -> dict:
    """Explainable engagement heuristic; not a virality prediction."""
    if not isinstance(metrics, dict):
        return {"score": None, "label": "needs_metrics", "reason": "No performance metrics supplied."}
    keys = ("views", "likes", "comments", "shares")
    if any(not isinstance(metrics.get(k), (int, float)) or metrics[k] < 0 for k in keys):
        return {"score": None, "label": "needs_metrics", "reason": "Supply non-negative views, likes, comments and shares."}
    views = metrics["views"]
    if views <= 0:
        return {"score": None, "label": "needs_metrics", "reason": "Views must be greater than zero."}
    engagement = (metrics["likes"] + 2 * metrics["comments"] + 3 * metrics["shares"]) / views
    score = max(0, min(100, round(engagement * 1000)))
    label = "strong_engagement" if score >= 70 else "promising_engagement" if score >= 35 else "early_or_low_engagement"
    return {"score": score, "label": label, "reason": "Weighted engagement: (likes + 2×comments + 3×shares) ÷ views × 1000."}

def seo_draft(job: dict) -> dict:
    title = re.sub(r"\s+", " ", job["title"]).strip()
    description = re.sub(r"\s+", " ", job["description"]).strip()
    tags = list(dict.fromkeys(job.get("tags", [])))
    hashtags = ["#" + re.sub(r"[^\w]", "", tag.replace(" ", "")) for tag in tags if tag.strip()]
    return {
        "title": title[:100],
        "description": description[:5000],
        "hashtags": hashtags[:15],
        "note": "Template-cleaned metadata only; review claims, spelling and platform rules before publishing."
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--task", choices=("scan", "prepare", "report"), default="report")
    args = parser.parse_args()
    try:
        queue = load_queue()
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"ERROR: Cannot load queue: {exc}", file=sys.stderr)
        return 2

    jobs = queue["jobs"]
    errors = []
    for index, job in enumerate(jobs):
        errors.extend(validate_job(job, index))
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    now = datetime.now(timezone.utc)
    prepared = []
    for job in jobs:
        if not isinstance(job, dict):
            continue
        prepared.append({
            "id": job["id"],
            "status": job.get("status", "draft"),
            "approval_required": job.get("approval_required", True),
            "seo_draft": seo_draft(job),
            "engagement_analysis": viral_score(job.get("metrics"))
        })

    report = {
        "project": "ViralClip Master AI",
        "generated_at_utc": now.isoformat(),
        "task": args.task,
        "total_jobs": len(jobs),
        "valid": True,
        "summary": {
            "draft": sum(1 for j in jobs if isinstance(j, dict) and j.get("status", "draft") == "draft"),
            "pending_review": sum(1 for j in jobs if isinstance(j, dict) and j.get("status") == "pending_review"),
            "approved": sum(1 for j in jobs if isinstance(j, dict) and j.get("status") == "approved")
        },
        "results": prepared,
        "safety": "This engine does not publish or transfer media. Human review remains required."
    }

    OUTPUT.mkdir(parents=True, exist_ok=True)
    filename = f"report-{now.strftime('%Y%m%d-%H%M%S')}.json"
    destination = OUTPUT / filename
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Report written: {destination.relative_to(ROOT)}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
