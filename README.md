# ViralClip Master AI

Free-first automation starter for short-form video jobs, with local FFmpeg tools and optional local speech transcription.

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

## Free local video tools
See [docs/FREE_WORKFLOW.md](docs/FREE_WORKFLOW.md) for scene analysis, local clip rendering and optional same-language subtitles.

- `automation/video_analyzer.py`: suggests candidate ranges from visual scene changes.
- `automation/render_clips.py`: renders reviewed ranges locally with FFmpeg.
- `automation/transcribe.py`: creates SRT subtitles with local Faster-Whisper and detects the spoken language.

**Subtitle language policy:** target market can be the United States, but subtitles remain in the video's spoken language by default (Bengali speech → Bengali subtitles, Hindi → Hindi, English → English, Spanish → Spanish). The transcription tool does not translate. English translation should be a separate optional track only when explicitly requested.

## Free and privacy notes
GitHub Actions usage limits apply. No paid AI API, external server, or API key is required for the queue engine. Optional Faster-Whisper runs locally; its first model download needs internet and model size affects RAM/time. Faster-Whisper may not install on every Android/Termux device; Windows/Linux is the recommended route if installation fails.

SEO output is template-generated, not an LLM result. Engagement score is a heuristic, not a prediction of virality. Never commit passwords, tokens, OAuth credentials, or private media.

YouTube upload can be added later with OAuth credentials in GitHub Actions secrets and an explicit approval gate. This starter intentionally does not publish.
