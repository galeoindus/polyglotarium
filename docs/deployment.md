# Cloudflare deployment guide

## Prerequisites

- Cloudflare account with Workers enabled.
- Recent Node.js/npm and Rust stable toolchain.
- Rust target: `wasm32-unknown-unknown`.
- `worker-build` and Wrangler CLI.
- Workers AI enabled on the account for AI chat.

## Build and deploy the UI + Rust Worker

```bash
rustup target add wasm32-unknown-unknown
cargo install worker-build
npm install
npx wrangler login
npm run dev
npm run deploy
```

The `wrangler.toml` declares Workers Static Assets, an AI binding and a Rust `workers-rs` build. Check Cloudflare's current CLI and compatibility guidance before a production deployment; this starter pins the Wrangler TOML workflow to keep the repository self-contained.

## AI providers: Workers AI and OpenRouter (two key slots)

Owl AI chat uses the Workers AI binding (`[ai] binding = "AI"` in `wrangler.toml`) first.
If that binding is missing or the model call fails, the Worker falls back to OpenRouter:

```bash
npx wrangler secret put OPENROUTER_API_KEY_1   # primary key
npx wrangler secret put OPENROUTER_API_KEY_2   # fallback key (optional)
```

- Slot 1 is tried first; slot 2 is used when slot 1 fails (bad key, quota, rate limit). A single secret named `OPENROUTER_API_KEY` is also accepted when no numbered slot is set.
- `OPENROUTER_MODEL` (under `[vars]`) selects the model; the default is `openrouter/auto`.
- The chat response reports `provider` (`workers-ai` or `openrouter`) and, for OpenRouter, `key_slot` (1 or 2) - never the key itself.
- `/api/health` reports `ai.workers_ai` and `ai.openrouter_keys_configured` (a count, not the keys).
- Snippet analysis and the static library never need an AI provider.

## Deploy the static site (Cloudflare Pages)

The Pages project `polyglotarium` publishes `public/` (build command empty, output directory `public`) and deploys the Pages Functions in `functions/api/` (`health`, `analyze`, `languages`, `chat`, `repo/*`). After a push to `main` the site redeploys automatically.

Set the secrets on the Pages project (these are not the Worker secrets):

```bash
npx wrangler pages secret put OPENROUTER_API_KEY_1 --project-name polyglotarium
npx wrangler pages secret put OPENROUTER_API_KEY_2 --project-name polyglotarium
npx wrangler pages secret put ANALYSIS_RUNNER_URL --project-name polyglotarium
npx wrangler pages secret put ANALYSIS_RUNNER_TOKEN --project-name polyglotarium
```

`OPENROUTER_MODEL` is a plain variable (Dashboard -> Pages project -> Settings -> Variables). Without `ANALYSIS_RUNNER_URL` the repository scanner returns a clear 503 JSON message; without any AI provider the chat answers from the local knowledge library.

## Enable repository scans

Build and run the container runner from the project root:

```bash
docker build -f runner/Dockerfile -t mastercode-owl-runner .
docker run --rm -p 4000:4000 \
  --memory=2g --cpus=2 --pids-limit=128 \
  --tmpfs /tmp:rw,nosuid,nodev,size=1024m,mode=1777 \
  -e RUNNER_TOKEN='replace-with-a-long-random-secret' \
  -e MAX_FILES=3000 -e MAX_TOTAL_BYTES=209715200 \
  mastercode-owl-runner
```

Expose the runner through an HTTPS origin protected by network policy. Set the matching Worker variables/secrets:

```bash
npx wrangler secret put ANALYSIS_RUNNER_TOKEN
```

Set `ANALYSIS_RUNNER_URL` in the Worker environment to the HTTPS runner origin using the Cloudflare dashboard or the current Wrangler vars configuration. The token value must exactly match `RUNNER_TOKEN` on the runner.

For Cloudflare Containers, the runner can be migrated to a containerized Durable Object. Cloudflare documents this feature as available on Workers Paid plans. A separately hosted hardened container service also works.

## Production hardening checklist

- Set strict Content-Security-Policy, HSTS, `frame-ancestors`, `Permissions-Policy` and secure caching headers.
- Replace wildcard CORS with the exact public app origin.
- Add authentication, rate limiting and abuse controls.
- Add D1 for persistent projects, scan jobs and results; R2 for temporary artifacts; Queues/Workflows for long scans.
- Add private repo integration with a GitHub App and narrowly scoped read-only permissions.
- Restrict runner egress and impose CPU, memory, PID, disk, wall-clock and concurrency limits.
- Pin analyzer versions; test runner image updates; add SBOM and vulnerability scanning.
- Add log redaction and a retention/deletion policy.

## Verification after deployment

- Visit `/api/health` and confirm `ok: true`.
- Visit `/` and verify all static assets load.
- In Code Lab, load the JavaScript sample and run the scan. Expected starter rules include eval and innerHTML warnings.
- In Owl AI chat, ask a question about SQL injection and inspect the source list. With no AI provider configured the chat answers from the local knowledge library.
- Repository scanner should return a clear 503-style setup message until `ANALYSIS_RUNNER_URL` is set. It should never classify a repository as useless from this configuration failure.
