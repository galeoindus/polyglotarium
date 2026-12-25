# MasterCode Owl

**An extensible multilingual code-intelligence platform with a Rust Cloudflare Worker, responsive web UI and isolated background analysis runner.**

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

- Rust Cloudflare Worker API and responsive static frontend.
- 60 language starter profiles (not a claim of deep static analysis for all 60 languages).
- 14 knowledge playbooks and 94 documented defect patterns (18 active in the fast snippet engine).
- Code Lab for pasted source code.
- Repository scanner for public GitHub/GitLab repositories.
- Document-grounded Owl AI chat: Workers AI binding first, falling back to OpenRouter via `OPENROUTER_API_KEY_1` / `OPENROUTER_API_KEY_2`.
- Print-ready self-assessment certificate preview. It is not accredited and does not independently verify identity or skill.

## Architecture

```text
Browser UI (static assets)
  |-- Rust Worker: /api/analyze, /api/chat, /api/repo/*
  |-- Cloudflare Workers AI binding
  |-- optional R2/D1/Queues integration in production phase
  |
  `--> Isolated runner (HTTPS, token protected)
       |-- durable scan job + SQLite state
       |-- shallow partial Git clone / commit tree listing
       |-- selected blob materialization in 512 MiB shards
       |-- installed analyzer adapters
       |-- normalized findings + triage
```

The Worker does not clone or analyze large repositories. The scanner runs separately because native analyzers need filesystem access, processes and controlled resources. Full production scale-out should replace the runner's in-process dispatcher with a durable queue and shared database. See `docs/security-pipeline.md` and `docs/large-repositories-hi.md`.

## Local development

Prerequisites: Rust stable, `wasm32-unknown-unknown` target, Node.js/npm and Wrangler.

```bash
rustup target add wasm32-unknown-unknown
cargo install worker-build
npm install
npx wrangler login
npm run dev
```

Compile the language-pack artifacts (required after any pack edit; the UI reads these files):

```bash
python3 -m pip install jsonschema
python3 language-packs/build_catalog.py
```

Deploy the static site to the Cloudflare Pages project (the Pages project publishes `public/` and deploys `functions/` automatically):

```bash
npx wrangler pages deploy public --project-name polyglotarium
```

Set the API secrets on the Pages project (not the Worker):

```bash
npx wrangler pages secret put OPENROUTER_API_KEY_1 --project-name polyglotarium
npx wrangler pages secret put OPENROUTER_API_KEY_2 --project-name polyglotarium
```

Deploy the Worker/frontend:

```bash
npm run deploy
```

Workers AI must be enabled and the `AI` binding configured in `wrangler.toml`. As a fallback, the Worker also accepts two OpenRouter key slots as secrets (`OPENROUTER_API_KEY_1`, `OPENROUTER_API_KEY_2`, optional `OPENROUTER_MODEL`); see `docs/deployment.md`. The default model is `@cf/zai-org/glm-5.3`, a coding-focused model that requires Workers Paid or prepaid AI Gateway credits. For a currently listed Workers Free-plan option, set `AI_MODEL = "@cf/zai-org/glm-4.7-flash"` in `wrangler.toml`; model availability and daily quotas can change. The chat route can incur model usage charges. Snippet analysis and the static library do not require AI.

## Start the isolated runner

```bash
cp .env.runner.example .env
# Edit .env: generate a long random RUNNER_TOKEN.
docker compose up -d --build
```

The compose example binds the runner to `127.0.0.1:4000`; expose it only behind a TLS reverse proxy and network allow-list. Set `ANALYSIS_RUNNER_URL` to its HTTPS origin and configure the Cloudflare Worker secret:

```bash
npx wrangler secret put ANALYSIS_RUNNER_TOKEN
```

Use the same token in the runner's `RUNNER_TOKEN` environment variable. Do not put the token in frontend code or commit `.env`.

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

## Validation performed in this build

- Python runner tests: 25 passed.
- Python compile check: passed.
- Frontend JavaScript syntax check: passed.
- Rust compilation and actual Cloudflare deployment: not run in this environment because the Rust/Cargo toolchain and a Cloudflare account were not available.
- GitHub Actions workflows: authored but not executed on GitHub; verify action versions/permissions by running them in the target repository.
- Docker image build: not run in this environment; scanner download/checksum steps are pinned in the Dockerfile and must be exercised by `docker compose build`.

## Docs

- `docs/architecture.md`
- `docs/security-pipeline.md`
- `docs/large-repositories-hi.md`
- `docs/deployment.md`
- `docs/deployment-hi.md`
- `docs/threat-model.md`
- `docs/coverage-matrix.md`
- `docs/roadmap.md`

## License

MIT for this starter code. Review each third-party scanner, rule set and action's current license and terms before redistribution or commercial use.
