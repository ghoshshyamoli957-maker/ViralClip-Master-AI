# ViralClip Master AI

Free-first toolkit for short-form clipping, same-language subtitles, local rendering and SEO publishing packs.

## One-command local video pipeline
Install Python and FFmpeg/FFprobe. For real local transcription, install Faster-Whisper:

```bash
python -m pip install faster-whisper
python automation/prepare_video.py "/path/to/video.mp4" --topic "Accurately describe the video" --platform youtube --fetch-trends --render
```

Creates SRT + detected-language metadata, scene-change candidates, rendered vertical MP4 clips, transcript, title, description, captions, hashtags, keywords, editable SVG thumbnail starter and report under `viralclip-output/`. Default render is up to five vertical 1080x1920 clips. Add `--resolution 2160x3840` for 4K upscaling, not native detail. See [docs/VIDEO_PIPELINE.md](docs/VIDEO_PIPELINE.md).

## Other features
- `automation/video_analyzer.py`: local FFmpeg scene-change candidates (not a virality prediction).
- `automation/render_clips.py`: local vertical 1080p or 4K-upscaled MP4 rendering.
- `automation/transcribe.py`: local Faster-Whisper, keeps spoken language (no translation).
- `automation/seo_optimizer.py`: metadata drafts and best-effort Google Trends RSS context.
- GitHub Actions validates code, runs tests and produces a queue report; private media is not uploaded to Actions.

SEO trend matching is not search-volume data and cannot guarantee reach or ranking. SVG thumbnail is a starter template, not an AI-generated final image. Human review is mandatory; automatic publishing is disabled. Keep source media and credentials off GitHub.
