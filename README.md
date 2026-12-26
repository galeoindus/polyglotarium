# MasterCode Owl

**A multilingual code-intelligence workspace with a Cloudflare Pages application, first-party isolated repository scanner and responsive analysis UI.**

Version: `0.4.0`

This repository is the source for the static site served at `polyglotarium.pages.dev` (Cloudflare Pages project `polyglotarium`, build command empty, output directory `public/`). The Rust Worker in `src/lib.rs` is a separate deployment; the Pages project also ships `functions/api/*` Pages Functions for the API routes.

## What changed in 0.4.0

- Background scan jobs: `POST /scan` returns `202` + `job_id`; `GET /jobs/{job_id}` polls the persisted status and result.
- Git partial clone: inspect the commit tree first and fetch only selected text/source/configuration blobs.
- Sharded source analysis: materialize and scan bounded 512 MiB shards, instead of loading all eligible source files into one workspace.
- Profiles: quick (250 MiB), standard (2 GiB), deep (up to 20 GiB selected source bytes), all further bounded by `MAX_SOURCE_BYTES`.
- Layered analyzer adapters: Semgrep, Trivy, Gitleaks, OSV-Scanner, Checkov, Bandit, Ruff, ShellCheck, zizmor and actionlint are detected and reported independently. The runner image installs Semgrep, Trivy, Gitleaks, OSV-Scanner, Checkov, Bandit, Ruff, ShellCheck, zizmor and actionlint. The GitHub Actions pipeline separately runs CodeQL, Semgrep, Gitleaks, Trivy filesystem and built-image scans, OSV-Scanner, zizmor, actionlint, cargo-audit, Dependency Review, Rust quality checks and Python runner checks. Checkov, Bandit and ShellCheck run in the isolated runner image rather than being claimed as CI jobs. Missing local tools are reported as `not-installed`, never as a pass.
- GitHub CI pipeline: CodeQL, Semgrep, Gitleaks, Trivy filesystem and built-runner-image scans, OSV-Scanner, zizmor, actionlint, cargo-audit, dependency review, Rust quality checks and Python tests.
- Finding quality: SHA-256 fingerprints, analyzer provenance, severity, confidence, evidence notes and reviewer triage. All matches start as `needs-review`.
- False-positive records: `POST /triage` persists rationale and optional expiry in SQLite. A reviewed false positive remains visible; it is not silently removed. Review history is append-only and a reviewer can reopen a prior decision with a new rationale.
- Updated responsive repository dashboard with scan progress, per-tool status, finding review and JSON report export.

## Product scope

- Cloudflare Pages application with Pages Functions API and responsive static frontend.
- Optional parallel Rust/WebAssembly Worker implementation (`src/lib.rs`) for a separately managed deployment.
- 60 language starter profiles (not a claim of deep static analysis for all 60 languages).
- 14 knowledge playbooks and 94 documented defect patterns (18 active in the fast snippet engine).
- Code Lab for pasted source code.
- Repository scanner for public GitHub/GitLab repositories.
- Document-grounded Owl AI chat: Workers AI binding first, falling back to OpenRouter via `OPENROUTER_API_KEY_1` / `OPENROUTER_API_KEY_2`.
- Print-ready self-assessment certificate preview. It is not accredited and does not independently verify identity or skill.

## Workspace refinement

The frontend now uses a consistent design layer across dashboard, Code Lab, repository scanner, catalogues, knowledge chat and certificate views. The existing Owl logo/favicon remain protected by `brand/brand-lock.json`; the wordmark treatment, layout, spacing, responsive behavior and status presentation are refined in `public/css/05-refinement.css`.

Navigation is URL-backed (`#dashboard`, `#repo-scanner`, etc.) and supports reload plus browser Back/Forward. The repository scanner performs a live runner health probe, distinguishes disconnected, partially provisioned and online states, validates public repository URLs/branch names at both browser and API boundaries, and retries transient job-poll errors with bounded backoff. The Pages API never returns the runner token to the browser.

Run the deterministic checks before deploying:

```bash
npm run check:all
```

This runs frontend/API syntax checks, 16 Node unit tests and 47 Python runner tests. See `docs/platform-architecture-v2.md` for the runtime map, request contracts, failure states, security boundaries and current operational limits.

## Architecture

```text
Browser UI (Cloudflare Pages static assets)
  |-- Pages Functions: /api/health, /api/analyze, /api/chat, /api/repo/*
  |-- platform-owned knowledge catalogs and local retrieval
  |-- Workers AI binding or server-side OpenRouter fallback
  |
  `--> MasterCode Owl isolated runner (HTTPS, bearer token)
       |-- background scan jobs + persistent SQLite state
       |-- partial Git clone / commit-tree inventory
       |-- bounded source materialization in shards
       |-- installed analyzer adapters
       |-- normalized findings + auditable triage
```

`polyglotarium.pages.dev` is currently served by Cloudflare Pages, so `functions/api/*` is the active API implementation. `src/lib.rs` is the parallel Rust Worker implementation for a separate Worker deployment. Both use the same runner contract. The Pages request handler does not clone or analyze large repositories. The scanner implementation (`runner/main.py`, `runner/Dockerfile`, `compose.yaml`) is part of this repository and is first-party project code, but it runs as a separate container process because native analyzers need filesystem access and controlled process resources. Cloudflare Pages does not execute this container. The container must be hosted on a container-capable runtime and connected to Pages over HTTPS. This is not a third-party scanning API. Full production scale-out should replace the runner's in-process dispatcher with a durable queue and shared database. See `docs/security-pipeline.md` and `docs/large-repositories-hi.md`.

## Local development

Prerequisites for the live Pages application: Node.js/npm and Wrangler. Docker is required to run the isolated repository scanner locally. Rust stable, the `wasm32-unknown-unknown` target and `worker-build` are only required for the optional parallel Rust Worker.

```bash
npm install
npx wrangler login
npm run dev:pages
```

`npm run dev:pages` mirrors the live Pages site and runs `functions/api/*` against `public/`. `npm run dev` and `npm run deploy` are retained for the separate Rust Worker deployment; they are not the Pages development/deployment commands. To build that alternate Worker, install the Rust stable toolchain, add `wasm32-unknown-unknown` and install `worker-build` first.

Compile the language-pack artifacts (required after any pack edit; the UI reads these files):

```bash
python3 -m pip install jsonschema
python3 language-packs/build_catalog.py
```

Deploy the static site to the Cloudflare Pages project (the Pages project publishes `public/` and deploys `functions/` automatically):

```bash
npm run deploy:pages
```

Set AI provider configuration on the Pages project (not the separate Worker):

```bash
npx wrangler pages secret put OPENROUTER_API_KEY_1 --project-name polyglotarium
npx wrangler pages secret put OPENROUTER_API_KEY_2 --project-name polyglotarium
```

For Workers AI, add the `AI` binding in Cloudflare Dashboard → Pages → `polyglotarium` → Settings → Functions → Bindings. If no AI binding or OpenRouter key is configured, the local knowledge retrieval remains available, but provider-generated chat responses are not.

## Optional parallel Rust Worker

The commands below deploy the separate Worker implementation; they do not update the current Pages site:

```bash
rustup target add wasm32-unknown-unknown
cargo install worker-build
npm run dev
npm run deploy
```

The `AI` binding in `wrangler.toml` applies to that Worker deployment only. Configure its secrets independently with `npx wrangler secret put ...`. Its route/domain must be deliberately switched before it can serve the current public site. See `docs/deployment.md` for the distinction.

## Start the isolated runner

```bash
cp .env.runner.example .env
# Edit .env: generate a long random RUNNER_TOKEN.
docker compose up -d --build
```

The compose example binds the runner to `127.0.0.1:4000`; expose it only behind a TLS reverse proxy and network allow-list. The current live site is a Cloudflare Pages project, so configure the Pages project (not the separate Rust Worker):

```bash
npx wrangler pages secret put ANALYSIS_RUNNER_URL --project-name polyglotarium
npx wrangler pages secret put ANALYSIS_RUNNER_TOKEN --project-name polyglotarium
```

Use the same token in the runner's `RUNNER_TOKEN` environment variable. Do not put the token in frontend code or commit `.env`. The `/api/health` endpoint now performs a bounded runner health probe and returns connection state plus the installed analyzer inventory without returning the secret.

## Scan profiles and large repositories

| Profile | Selected source budget |
|---|---:|
| quick | 250 MiB |
| standard | 2 GiB |
| deep | up to 20 GiB |

The selected source budget is an aggregate across eligible source/configuration files; it is not the raw Git repository size and does not mean one 20 GiB source file is parsed. By default, individual files above `MAX_FILE_BYTES` (50 MiB) are skipped. The runner also skips common binaries, generated/vendor folders and unsafe paths. It records all relevant skip counts and reports whether the source cap was reached.

A deep 20 GiB scan needs a runner with substantial free disk beyond the source bytes for Git metadata, scanner databases and scratch. The compose example assumes a host with at least 40 GB free working disk. Cloudflare's published largest named Container instance has 20 GB disk, so do not assume it can hold a full 20 GiB source workspace; test a smaller cap (for example 8-12 GiB) there or use an external runner. Large source archive uploads are not implemented; when added, they should upload directly to R2 multipart rather than through a Worker request.

## Runner API

| Route | Method | Purpose |
|---|---|---|
| `/health` | GET | Runner health and installed analyzer availability |
| `/scan` | POST | Enqueue a scan; returns HTTP 202 and a job ID |
| `/jobs/{job_id}` | GET | Poll progress and receive final scan report |
| `/triage` | POST | Persist reviewer verdict and rationale for a finding fingerprint |
| `/triage/{fingerprint}` | GET | Read the append-only human review history for one finding |

The Worker exposes `/api/repo/scan`, `/api/repo/jobs/{job_id}`, `/api/repo/triage` and `/api/repo/triage/{fingerprint}` as authenticated proxies.

## Reading results

- `completed`: tool ran and emitted an output; review all findings.
- `partial`: some shard executions failed or timed out.
- `not-installed`: analyzer was not available; it did not run.
- `skipped`: the relevant file family was not present in that shard.
- `error` / `timed-out`: analysis failed; it is not a pass.
- `needs-review`: every finding starts as a lead requiring a reviewer.
- `false-positive`, `accepted-risk`, `confirmed`: human triage labels with a recorded rationale.

No findings do not prove code is safe, correct or production-ready. The current runner scans the selected commit, not full Git history, and does not execute target repository build scripts, tests or package installation hooks.

## CI / GitHub Actions

The `.github/workflows/mastercode-security.yml` workflow runs on push, pull request, scheduled weekly scan and manual dispatch. It includes Semgrep, Gitleaks, Trivy, OSV-Scanner, zizmor, actionlint, Rust format/lint/tests/Wasm check, Python tests and dependency review on PRs. The existing `.github/workflows/codeql.yml` scans CodeQL-supported language groups. Review branch protection rules and any licensing requirements for the repository's GitHub plan/tools.

## Validation performed in this refinement

- Python runner tests: 47 passed.
- Browser JavaScript syntax check: passed.
- Node unit/API tests: 16 passed, including runner health reporting, secret non-disclosure, URL/branch validation and scan proxy forwarding.
- Browser screenshot automation was attempted, but Chromium blocked localhost navigation in this environment; visual verification is therefore limited to source/layout checks.
- Rust compilation and actual Cloudflare deployment: not run because the Rust/Cargo toolchain and a Cloudflare account were not available.
- GitHub Actions workflows: not executed on GitHub; verify action versions/permissions by running them in the target repository.
- Docker image build: not run; scanner installation and image hardening must be exercised by `docker compose build` on the deployment host.

## Docs

- `docs/architecture.md`
- `docs/platform-architecture-v2.md`
- `docs/security-pipeline.md`
- `docs/large-repositories-hi.md`
- `docs/deployment.md`
- `docs/deployment-hi.md`
- `docs/threat-model.md`
- `docs/coverage-matrix.md`
- `docs/roadmap.md`

## License

MIT for this starter code. Review each third-party scanner, rule set and action's current license and terms before redistribution or commercial use.
