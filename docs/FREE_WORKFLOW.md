# Free local video analysis

The GitHub Actions queue engine is for metadata validation and reports. For actual video inspection, use this local FFmpeg helper so large video files do not need to be committed to GitHub.

## Install

- Windows: install FFmpeg from its official download page and add `ffmpeg` and `ffprobe` to PATH.
- Termux (Android): `pkg update && pkg install python ffmpeg`

## Run

```bash
python automation/video_analyzer.py "/path/to/video.mp4" --min 15 --max 45 --top 10
```

It detects visual scene changes and proposes candidate time ranges. The score is only a scene-activity heuristic; it is NOT a prediction of virality. Review each candidate for a strong opening, coherent story, clear audio, rights, and platform suitability.

## Free pipeline

1. Put video files on your own device; do not upload private or copyrighted media to the repository.
2. Run the analyzer locally and inspect `clip-candidates.json`.
3. Use FFmpeg to trim approved ranges and optionally normalize/crop them.
4. Add reviewed title, description and tags to `automation/queue/jobs.json`.
5. Run the GitHub Actions workflow to validate metadata and download the JSON report artifact.
6. Publishing remains disabled until a separate OAuth integration and explicit human approval are configured.

GitHub-hosted runners have usage quotas and are not a free unlimited video-rendering service. For long 4K renders, local processing is the practical free route.


## Render reviewed clips locally

After manually reviewing candidate time ranges, render them:

```bash
python automation/render_clips.py "/path/to/video.mp4" --candidates clip-candidates.json --output-dir rendered-clips
```

Defaults: vertical 1080×1920, 30 fps, H.264/AAC MP4. For vertical 4K output:

```bash
python automation/render_clips.py "/path/to/video.mp4" --resolution 2160x3840 --preset veryfast
```

4K export can be slow and may exceed a phone's memory/thermal limits. Upscaling does not restore missing source detail. Test a short clip first. The script only renders candidate ranges; it does not add captions, music, effects, or publish.
