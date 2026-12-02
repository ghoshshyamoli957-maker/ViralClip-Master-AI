# ViralClip Master AI

Free-first toolkit for short-form clipping, same-language subtitles and SEO publishing packs.

## One-command local preparation
Install FFmpeg/FFprobe and Python. For real local transcription, install Faster-Whisper:

```bash
python -m pip install faster-whisper
python automation/prepare_video.py "/path/to/video.mp4" --topic "Accurately describe the video" --platform youtube --fetch-trends
```

Creates SRT + detected-language metadata, scene-change clip candidates, transcript, title, description, captions, hashtags, keywords, editable SVG thumbnail starter and a pipeline report under `viralclip-output/`. See [docs/VIDEO_PIPELINE.md](docs/VIDEO_PIPELINE.md).

## Other features
- `automation/video_analyzer.py`: local FFmpeg scene-change candidates (not a virality prediction).
- `automation/render_clips.py`: render manually reviewed ranges as vertical 1080p or 4K-upscaled clips.
- `automation/transcribe.py`: local Faster-Whisper, keeps spoken language (no translation).
- `automation/seo_optimizer.py`: metadata drafts and best-effort Google Trends RSS context.
- GitHub Actions validates code, runs unit tests and produces a queue report.

SEO trend matching is not search-volume data and cannot guarantee reach or ranking. SVG thumbnail is a starter template, not an AI-generated final image. Human review is mandatory; automatic publishing is disabled. Keep source media and credentials off GitHub.
