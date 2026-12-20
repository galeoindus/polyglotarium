# Cloudflare Pages deployment

Polyglotarium v5 is delivered as a static, self-contained Pages site. The browser bundles its language registry, reference pack, language research notes, concept seed, rule engine and interface at build time. It does not need Workers AI, a translation API, D1, R2, or any runtime secret.

## Pages dashboard

- Build command: `python3 tools/build_site.py`
- Build output directory: `dist`
- Compatibility: Python 3.10+

## Wrangler Pages

```bash
python3 tools/build_site.py
npx wrangler pages deploy dist --project-name polyglotarium
```

The `dist` folder contains `index.html` and `assets/logo.svg`. For a local preview, `python3 -m http.server 8000` from the project root serves the root `index.html` and assets.
