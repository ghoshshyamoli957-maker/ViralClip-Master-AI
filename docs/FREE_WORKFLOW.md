# Free local video analysis and same-language subtitles

The GitHub Actions queue engine is for metadata validation and reports. Keep large/private media on your own device and run video tools locally.

## Install FFmpeg

- Windows: install FFmpeg and add `ffmpeg` and `ffprobe` to PATH.
- Termux (Android): `pkg update && pkg install python ffmpeg`

## Find clip candidates

```bash
python automation/video_analyzer.py "/path/to/video.mp4" --min 15 --max 45 --top 10
```

It detects visual scene changes and proposes candidate time ranges. Its score is only a scene-activity heuristic, NOT a prediction of virality. Review each candidate for a strong opening, coherent story, clear audio, rights and platform suitability.

## Same-language subtitles (US target market)

**The US is the target market, not an instruction to translate every video into English.** Subtitles stay in the language spoken in the video:

- Bengali speech → Bengali subtitles (`bn`)
- Hindi speech → Hindi subtitles (`hi`)
- English speech → English subtitles (`en`)
- Spanish speech → Spanish subtitles (`es`)

The local Faster-Whisper tool auto-detects the spoken language and writes an SRT file plus a language report. It does not translate. If detection confidence is low, manually verify the language and captions before use.

Install the optional dependency on a supported Windows/Linux Python computer:

```bash
python -m pip install faster-whisper
```

Run with automatic language detection:

```bash
python automation/transcribe.py "/path/to/video.mp4" --model small
```

Or specify the known spoken language:

```bash
python automation/transcribe.py "/path/to/video.mp4" --language bn
python automation/transcribe.py "/path/to/video.mp4" --language hi
```

Outputs: `video-name.srt` and `video-name.language.json`. The first run downloads the selected speech model, so it needs internet once; transcription then runs locally. The `small` model is a practical starting point. Larger models need more RAM and time. Faster-Whisper/CTranslate2 may not install on every Android/Termux device; use Windows/Linux if your phone cannot install it. No paid API key is used.

SRT is a subtitle file, not yet burned into the video. Review spelling, names, punctuation, timing and language. Bengali subtitles need a Bengali-capable font (for example Noto Sans Bengali) when burned into a video. Do not assume a US audience means English subtitles; create an English translation only as a separate optional subtitle track when explicitly requested.

## Render reviewed clips locally

After manually reviewing candidate time ranges, render them:

```bash
python automation/render_clips.py "/path/to/video.mp4" --candidates clip-candidates.json --output-dir rendered-clips
```

Defaults: vertical 1080×1920, 30 fps, H.264/AAC MP4. For vertical 4K output:

```bash
python automation/render_clips.py "/path/to/video.mp4" --resolution 2160x3840 --preset veryfast
```

4K export can be slow and may exceed a phone's memory/thermal limits. Upscaling does not restore missing source detail. Test a short clip first.

## Free workflow

1. Keep source videos on your device; do not commit private or copyrighted media to GitHub.
2. Run the analyzer and inspect `clip-candidates.json`.
3. Generate same-language subtitles with `automation/transcribe.py`; review the SRT and language report.
4. Render reviewed ranges locally and use the matching-language captions in your editor or subtitle workflow.
5. Add reviewed title, description and tags to `automation/queue/jobs.json`.
6. Run GitHub Actions to validate metadata and download the JSON report artifact.
7. Publishing remains disabled until a separate OAuth integration and explicit human approval are configured.

GitHub-hosted runners have usage quotas and are not a free unlimited video-rendering service. Long 4K renders and speech transcription are better done locally.
