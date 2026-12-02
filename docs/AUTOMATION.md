# ViralClip Automation Engine

## Workflow triggers
- Manual: Actions → ViralClip Automation Engine → Run workflow.
- Scheduled: daily at 03:00 UTC / 09:00 Bangladesh time.
- Automatic: pushes that change files under automation/ or this workflow.

## Queue fields
Each entry in automation/queue/jobs.json represents one clip job:
- id: unique identifier
- status: draft, pending_review, approved, published or rejected
- title, description, source_url: required text
- language, platforms, duration_seconds, tags: optional metadata
- metrics: views, likes, comments and shares; all four are needed for a score
- approval_required: defaults to true

Use only media and source URLs you own or are authorized to process.

## Report
The workflow creates a JSON report and stores it as the viralclip-automation-report artifact for 14 days. The score is a transparent weighted-engagement heuristic, not a prediction of future views or virality.

## Important limitations
This first release does not fetch third-party media, call a paid AI service, edit/render videos, upload to YouTube, or publish content. YouTube publishing must be implemented separately with OAuth, repository secrets, platform-compliant API usage, and an explicit human approval step. Never put credentials in queue files or source code.
