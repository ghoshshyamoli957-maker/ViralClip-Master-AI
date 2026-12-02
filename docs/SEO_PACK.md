# SEO and thumbnail pack (free-first)

Generate a metadata pack from the topic and transcript:

```bash
python automation/seo_optimizer.py --topic "How to edit short videos" --transcript "Paste transcript" --language en --platform youtube --keyword "video editing"
```

Creates `seo-pack.json`, `publish-copy.txt`, and editable `thumbnail-template.svg`. The SVG is a starter layout, not a finished AI thumbnail; replace it with a representative video frame or licensed/original image.

Optional free US trend context: add `--fetch-trends` to try Google Trends RSS. Feed access can be rate-limited or unavailable; then the tool falls back to topic/transcript terms. Alternatively pass verified terms with repeated `--trend "term"` arguments. Trend matches are relevance filters, not search-volume data. Never use unrelated trending hashtags or promise ranking/virality.

Outputs include title, description, three caption variants, hashtags, primary/secondary keywords, thumbnail brief and review checklist. Verify platform limits, claims, spelling and rights before posting. Nothing is published automatically.
