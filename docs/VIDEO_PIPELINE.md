# One-command local video pipeline

Install Python and FFmpeg/FFprobe, then Faster-Whisper for local transcription:

```bash
python -m pip install faster-whisper
python automation/prepare_video.py "/path/to/video.mp4" --topic "Describe the actual video topic" --platform youtube --fetch-trends --render
```

Creates same-language SRT, detected-language metadata, scene-change candidates, rendered vertical MP4 clips, transcript, SEO JSON, publish-copy text, editable SVG thumbnail starter and pipeline report under `viralclip-output/`.

Rendering defaults to vertical 1080x1920 at 30 fps, up to five clips. Add `--resolution 2160x3840` for 4K upscaling (not native detail), or `--render-limit 3` to render fewer clips. Omit `--render` to prepare SEO and candidates without encoding.

Use `--skip-transcription` with an existing same-name SRT. Use `--skip-analysis` only if a candidates JSON already exists in the output folder when rendering. Add repeated `--keyword` and `--trend` values; `--fetch-trends` tries the free Google Trends RSS feed.

Processing is local. Review crop, audio, candidate timing, transcript, title, claims, tags, thumbnail and copyright. Scene activity is not a virality score. The SVG is a template, not a finished thumbnail. No upload or publishing happens; human approval remains required. Large 4K renders can be slow and need substantial storage.
