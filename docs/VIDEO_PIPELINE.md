# One-command video preparation

Run on a Windows/Linux computer with FFmpeg + FFprobe on PATH and Python installed. For real transcription install Faster-Whisper first:

```bash
python -m pip install faster-whisper
python automation/prepare_video.py "/path/to/video.mp4" --topic "Describe the actual video topic" --platform youtube --model small --fetch-trends
```

The pipeline creates same-language SRT subtitles, FFmpeg scene-change candidate JSON, transcript text, SEO JSON, publish-copy text, editable SVG thumbnail starter, and a pipeline report in `viralclip-output/`.

If an SRT already exists beside the video, use `--skip-transcription`. To skip scene analysis use `--skip-analysis`. Supply an accurate `--topic`; automatic fallback uses the first transcript words and may be a poor title/topic. Add keywords with repeated `--keyword "..." ` and trend terms with `--trend "..." `. `--fetch-trends` attempts the free Google Trends RSS feed; internet/feed failure falls back safely.

This pipeline prepares drafts only. Review transcript, candidate ranges, title, claims, tags, thumbnail and copyright. No upload/publishing happens. The SVG is a template, not a generated photo-realistic thumbnail. Large video processing is local; GitHub Actions does not process your private media.
