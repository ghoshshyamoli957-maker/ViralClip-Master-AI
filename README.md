# ViralClip Master AI

Free-first automation toolkit for short-form video clipping, same-language subtitles and SEO publishing packs.

## Features
- GitHub Actions queue validation and JSON reports.
- Local FFmpeg scene-change analysis and reviewed clip rendering.
- Optional local Faster-Whisper transcription; subtitles remain in the spoken language.
- SEO pack generator: title, description, three caption variants, relevant hashtags, primary/secondary keywords, and editable SVG thumbnail starter.
- Optional best-effort Google Trends RSS context for US trends; offline fallback is built in.
- Human review required; automatic publishing is disabled.

## SEO quick start
```bash
python automation/seo_optimizer.py --topic "How to edit short videos" --transcript "Paste transcript" --language en --platform youtube --keyword "video editing"
```
Outputs in `seo-output/`: `seo-pack.json`, `publish-copy.txt`, `thumbnail-template.svg`. Add `--fetch-trends` to try free Google Trends RSS. The feed may be rate-limited/unavailable; relevance matches are not search-volume data and do not guarantee ranking or virality.

## Video and subtitle workflow
See [docs/FREE_WORKFLOW.md](docs/FREE_WORKFLOW.md). Install FFmpeg and optionally Faster-Whisper. Keep large/private media local; GitHub Actions has usage quotas.

## SEO details
See [docs/SEO_PACK.md](docs/SEO_PACK.md). The generated SVG is an editable starter, not an AI-rendered finished thumbnail. Replace it with a relevant frame or licensed/original image.

## Safety
Verify spelling, claims, source/music rights and platform limits. Human approval is required. This repository does not publish automatically. Never commit credentials or private media.
