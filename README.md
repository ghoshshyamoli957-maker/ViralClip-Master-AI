# ViralClip Master AI

Free-first, GitHub Actions-only automation starter for short-form video jobs.

## What this first engine does
- Manual run from Actions → ViralClip Automation Engine → Run workflow.
- Daily run at 09:00 Bangladesh time (03:00 UTC).
- Validates jobs in automation/queue/jobs.json.
- Creates SEO metadata drafts and an explainable engagement heuristic when metrics are supplied.
- Uploads a JSON report as a workflow artifact.
- Does not publish, download, scrape, or upload videos.

## Quick start
1. Edit automation/queue/jobs.json.
2. Add a clip job using the example schema.
3. Commit changes to main.
4. Open Actions and run ViralClip Automation Engine.
5. Download the viralclip-automation-report artifact.

## Free and privacy notes
Uses Python standard library and GitHub-hosted Actions runners. GitHub Actions usage limits apply. No paid AI API, external server, or API key is required.

SEO output is template-generated, not an LLM result. Engagement score is a heuristic, not a prediction of virality. Never commit passwords, tokens, OAuth credentials, or private media.

YouTube upload can be added later with OAuth credentials in GitHub Actions secrets and an explicit approval gate. This starter intentionally does not publish.


## Local video candidate analysis (free)
See [docs/FREE_WORKFLOW.md](docs/FREE_WORKFLOW.md). The FFmpeg helper at `automation/video_analyzer.py` scans a local video for scene changes and suggests candidate time ranges. Its score measures scene activity only; it is not an AI virality prediction. Large media files should stay on your device, not in GitHub.
