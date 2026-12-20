# Cloudflare deployment and multilingual roadmap

Polyglotarium now has two complementary engines:

1. **Local reference engine** — the existing deterministic English↔Hindi rules, lexicon, morphology and script tooling. It remains offline-capable and auditable.
2. **Cloud translation API** — a Cloudflare Worker using Workers AI `@cf/meta/m2m100-1.2b` for language pairs outside the hand-authored pack. It is not a clone of Google Translate and does not reuse Google's proprietary models or data.

## Deploy

1. Install Node.js 20+ and Wrangler: `npm install -g wrangler`.
2. From the repository root, authenticate: `wrangler login`.
3. Deploy: `wrangler deploy`.
4. Test `https://<worker-name>.<account-subdomain>.workers.dev/api/health`.
5. `GET /api/languages` returns Wikimedia SiteMatrix languages plus a `translationSupported` flag. This flag is the model's currently configured language map, not a guarantee of equal quality.
6. `POST /api/translate` JSON: `{"text":"Hello","source":"en","target":"hi"}`.

The `AI` binding in `wrangler.toml` enables Workers AI. Workers AI usage is billed according to Cloudflare's current pricing and account limits. Do not expose Cloudflare API tokens in browser code.

## Language data pipeline

Run `python scripts/import_wikimedia_languages.py` to refresh `data/wikimedia-languages.json`. This imports language/project metadata from Wikimedia SiteMatrix, not every Wikipedia article. Article dumps are huge, change over time, and are not a ready-made translation dictionary or parallel corpus. For translation-quality training, curate aligned sentences, language-specific morphology/tokenization, and human-reviewed evaluation sets. Preserve attribution and share-alike obligations when reusing Wikimedia text; do not ingest indiscriminately.

## API

- `GET /api/health` — status and AI binding.
- `GET /api/languages` — cached Wikimedia language catalogue and translation capability indicator.
- `POST /api/translate` — bounded text translation (5,000 characters per request).

The current API uses M2M100's configured language set. A language can exist on Wikimedia and still be unavailable in this model. The browser's original Hindi pack is not silently replaced by neural output; keep the local engine as a separate, explainable option.

## Production checklist

- Add Cloudflare rate limiting / Turnstile before public launch.
- Configure allowed origins instead of wildcard CORS for a public deployment.
- Add request-size and abuse monitoring, quotas, and cost alerts.
- Cache only language metadata; do not log user translation text by default.
- Build language-specific evaluation suites and review low-resource language quality with native speakers.
- Add a queue/batch endpoint only after measuring latency and model limits.
