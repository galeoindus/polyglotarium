# Deployment

The site is static. Deployment is a folder upload.

## Cloudflare Pages

Project: `polyglotarium` → `https://polyglotarium.pages.dev`

- Build command: `python3 tools/build_library_site.py`
- Build output directory: `dist`
- Environment: Python 3.10+
- No bindings, no secrets, no Workers AI, no D1.

## From a laptop

```bash
python3 tools/build_library_site.py
npx wrangler pages deploy dist --project-name polyglotarium
```

## Local preview

```bash
python3 tools/build_library_site.py
python3 -m http.server 8000 --directory dist
```

## Why an edit cannot take the site down

1. The build runs on data, not on a running service.
2. The builder catches missing or malformed files and renders an empty state instead of failing.
3. Every page is a separate HTML file, so a bad page is a bad page — not a dead site.
4. The previous deployment stays live until the new upload finishes.

If a build does fail, the fix is always in `data/` or `packs/`; nothing outside them is needed to recover.
