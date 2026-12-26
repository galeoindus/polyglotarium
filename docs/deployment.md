# Cloudflare deployment guide

## Prerequisites

- Cloudflare account with Workers enabled.
- Recent Node.js/npm and Rust stable toolchain.
- Rust target: `wasm32-unknown-unknown`.
- `worker-build` and Wrangler CLI.
- Workers AI enabled on the account for AI chat.

## Develop and deploy the current Pages site

```bash
npm install
npx wrangler login
npm run dev:pages
npm run deploy:pages
```

The Pages project `polyglotarium` publishes `public/` and deploys `functions/api/*`. Use this path for local testing and release of the site currently served at `polyglotarium.pages.dev`.

## Optional: build and deploy the parallel Rust Worker

```bash
rustup target add wasm32-unknown-unknown
cargo install worker-build
npm run dev
npm run deploy
```

The `wrangler.toml` declares the alternate Worker's Static Assets, AI binding and Rust `workers-rs` build. This deployment is separate from the Pages project; configure its own bindings, routes and secrets. Check Cloudflare's current CLI and compatibility guidance before a production deployment.

## AI providers: Workers AI and OpenRouter (two key slots)

Owl AI chat uses the Workers AI binding (`env.AI`) first. On the current Cloudflare Pages deployment, add the binding under the Pages project's Settings → Functions → Compatibility/Bindings. If that binding is missing or the model call fails, the Pages Function falls back to OpenRouter. Store the keys on the Pages project:

```bash
npx wrangler pages secret put OPENROUTER_API_KEY_1 --project-name polyglotarium   # primary key
npx wrangler pages secret put OPENROUTER_API_KEY_2 --project-name polyglotarium   # optional fallback
```

For the separate Rust Worker deployment only, use `npx wrangler secret put ...` against that Worker's own environment.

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

Build and run the first-party container runner from the project root. The supplied Compose configuration is the preferred path because it includes persistent job/work volumes, read-only root filesystem, dropped Linux capabilities and resource limits:

```bash
cp .env.runner.example .env
# Generate a private token and place it in .env as RUNNER_TOKEN
python -c "import secrets; print(secrets.token_urlsafe(48))"
docker compose up -d --build
```

The runner is bound to `127.0.0.1:4000`. Put a TLS reverse proxy and a network allow-list in front of it; do not expose port 4000 directly to the public internet. The public HTTPS URL must end at the runner service root, where `/health`, `/scan` and `/jobs/*` are served.

The live application is Cloudflare Pages. Add both values as Pages project secrets:

```bash
npx wrangler pages secret put ANALYSIS_RUNNER_URL --project-name polyglotarium
npx wrangler pages secret put ANALYSIS_RUNNER_TOKEN --project-name polyglotarium
```

`ANALYSIS_RUNNER_TOKEN` must exactly match `RUNNER_TOKEN` in the runner's `.env`. `ANALYSIS_RUNNER_URL` is the TLS reverse-proxy origin, not `http://127.0.0.1:4000`. These secrets are server-side only and are never sent to browser JavaScript. For a separately deployed Rust Worker, set its own Worker secrets with `npx wrangler secret put ...` instead.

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

- Visit `/api/health` and confirm `ok: true`; inspect `repository_scanner.state` (`online`, `partial`, `not-configured`, `unreachable` or `authentication-error`) and verify the installed analyzer list.
- Visit `/` and verify all static assets load.
- In Code Lab, load the JavaScript sample and run the scan. Expected starter rules include eval and innerHTML warnings.
- In Owl AI chat, ask a question about SQL injection and inspect the source list. With no AI provider configured the chat answers from the local knowledge library.
- Repository scanner should only enable Start scan when the health probe confirms the runner is reachable. A partial toolset must remain visibly partial; a configuration failure is not a repository finding.
