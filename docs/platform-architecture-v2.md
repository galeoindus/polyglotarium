# MasterCode Owl — Platform Architecture

This document describes the current `polyglotarium.pages.dev` deployment and the responsibilities of each first-party subsystem. It deliberately separates the current runtime from the parallel Rust Worker implementation in `src/lib.rs`.

## 1. Product architecture

```text
┌─────────────────────────────────────────────────────────────┐
│ Browser / Presentation                                      │
│ HTML · CSS token layers · ES modules · URL-backed workspace │
│ Dashboard · Code Lab · Repository scanner · Catalogues       │
└──────────────────────────────┬──────────────────────────────┘
                               │ same-origin HTTPS
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ Cloudflare Pages                                             │
│ Static assets: public/                                       │
│ API gateway: functions/api/*                                 │
│                                                             │
│ /api/health       platform and runner readiness              │
│ /api/analyze      bounded snippet analysis                   │
│ /api/languages    catalogue pointer                          │
│ /api/chat         server-side Workers AI / OpenRouter         │
│ /api/repo/*       validated, authenticated runner proxy      │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTPS + bearer token
                               ▼
┌─────────────────────────────────────────────────────────────┐
│ MasterCode Owl isolated runner (first-party service)         │
│ FastAPI · background job dispatcher · SQLite                │
│                                                             │
│ Repository URL validation                                    │
│ Partial clone · commit tree inventory · bounded blob fetch   │
│ 512 MiB shards · scanner adapters · finding normalization    │
│ Finding fingerprints · reviewer triage · JSON report         │
└─────────────────────────────────────────────────────────────┘
```

The Pages Function is the public API gateway; it is not the repository scanner. Heavy analyzers require native executables, a bounded filesystem and process isolation. The scanner source and its API contract are maintained in this repository (`runner/main.py`, `runner/Dockerfile`, `compose.yaml`), so the runner is first-party project code. It is nevertheless a separate deployment unit: Cloudflare Pages cannot host a persistent Docker container or run native scanner processes inside a Pages Function. Host this container on a container-capable service (including a supported Cloudflare Containers setup where available) and connect it to Pages over HTTPS. It is not a third-party repository-scanning API.

`src/lib.rs` implements a parallel Rust/wasm Worker API. It is not the active API for the current Pages site unless the domain is deliberately routed to that Worker. Avoid maintaining two unrelated frontend API contracts: both implementations must continue to match the Pages Function response contract and the shared runner contract.

## 2. Frontend layers

| Layer | Location | Responsibility |
|---|---|---|
| Shell and semantics | `public/index.html` | Landmark structure, navigation, workspace sections, accessible form IDs and metadata |
| Design tokens | `public/css/00-tokens.css` | Base palette, typography, spacing and radii |
| Layout primitives | `public/css/02-layout.css` | Sidebar, topbar, page grids and responsive breakpoints |
| Feature components | `public/css/03-components.css` | Cards, forms, chat, scanner and result visuals |
| Theme mapping | `public/css/04-themes.css` | Light theme token/surface mapping |
| Final refinement layer | `public/css/05-refinement.css` | Cohesive visual hierarchy, refined scanner states and responsive polish |
| Shared state and HTTP | `public/js/store.js` | State, safe escaping, toast, JSON fetch helpers |
| Navigation | `public/js/components/Header.js` | Validated workspace routes, hash history, mobile drawer and focus behavior |
| Application wiring | `public/js/main.js` | Feature events, lazy loaders, health controller, scan lifecycle, chat and certificate |
| Local snippet rules | `public/js/engine.js` | Bounded in-browser fallback when the API is absent |
| API rule engine | `functions/_lib/rules.js` | Server-side deterministic snippet analysis |
| Catalog components | `public/js/components/*` | Language packs, defect cards, code diff and rule detail views |

Workspace routes are represented by a validated URL hash (`#dashboard`, `#code-lab`, `#repo-scanner`, and so on). This supports reloads, bookmarks and browser Back/Forward without introducing a client-side router dependency. The app retains a static fallback for Code Lab and local knowledge when optional AI services are unavailable.

The design layer preserves the existing Owl logo and favicon as brand-locked assets. The interface can improve their framing, typography and product wordmark treatment without silently replacing the project's identity.

## 3. API contracts

| Endpoint | Method | Gateway responsibility | Upstream / result |
|---|---|---|---|
| `/api/health` | GET | Report Pages API and AI readiness; probe runner with a short timeout | `repository_scanner.state`: `online`, `partial`, `not-configured`, `unreachable` or `authentication-error` |
| `/api/analyze` | POST | Validate UTF-8 byte limit and language field | Stable finding IDs, severity summary, line/column and remediation |
| `/api/languages` | GET | Publish catalogue location | Static `language-packs-index.json` |
| `/api/chat` | POST | Bound prompt/context and keep provider credentials server-side | Workers AI first, OpenRouter fallback, source IDs returned |
| `/api/repo/scan` | POST | Validate clean HTTPS host, repository-root path, branch and profile | Runner returns HTTP 202 + job ID |
| `/api/repo/jobs/:id` | GET | Validate ID and proxy with server-side bearer token | Current state or final report |
| `/api/repo/triage` | POST | Proxy reviewer decision and rationale | Persistent human review event |
| `/api/repo/triage/:fingerprint` | GET | Proxy finding history | Append-only review events |

The browser never receives `ANALYSIS_RUNNER_TOKEN`, OpenRouter keys or runner URLs. `/api/health` reports status and analyzer availability, not secret values.

## 4. Repository scan lifecycle

1. The user submits a GitHub/GitLab repository root URL, optional branch and depth profile.
2. The browser validates the basic URL shape. The Pages Function parses the URL again; only HTTPS `github.com` and `gitlab.com` roots are accepted. Credentials, non-standard ports, query/fragment suffixes, nested paths and unsafe branch names are rejected.
3. The Pages Function forwards the request to the configured runner using a bearer token held in Pages secrets. Tokens never enter the response or browser state.
4. The runner validates the request, creates a persistent job row and returns `202 Accepted` with `job_id`.
5. The runner performs a partial clone and selected commit-tree inventory. It materializes bounded source/configuration blobs, skips binary/generated/vendor/unsafe paths, and splits source into bounded shards.
6. Installed analyzer adapters run independently. Each produces an explicit status such as completed, skipped, not-installed, timed-out or failed. Failed and missing tools are never treated as clean.
7. Findings are normalized with scanner provenance, stable SHA-256 fingerprints, source coordinates, severity, confidence and review status. Secret findings are redacted before persistence.
8. The UI polls the job proxy. Temporary 429/5xx/network errors use bounded exponential backoff. The job ID survives page reload in session storage.
9. A reviewer may record false-positive, accepted-risk, confirmed or needs-review decisions with a written rationale. A review does not delete the original finding; history stays visible.
10. The final report exposes coverage limits, skipped files, analyzer availability, timings, inventory and JSON export.

## 5. Health-state semantics

| State | Meaning | UI behavior |
|---|---|---|
| `online` | Runner answered health check and all reported tools are installed | Enable scan submission |
| `partial` | Runner is reachable, but one or more analyzer binaries are missing | Enable scan submission and show missing tool names |
| `not-configured` | Runner URL/token are absent or invalid | Disable scan submission and explain Pages setup requirement |
| `unreachable` | URL/token exist, but HTTPS/DNS/network/timeout failed | Disable submission and expose operational guidance |
| `authentication-error` | Runner rejected the configured token | Disable submission and call out token mismatch |
| `unavailable` | Runner health endpoint returned a non-success status | Disable submission and expose returned status class |
| `api-unavailable` | Pages API itself did not return JSON | Explain local-only mode; do not imply a repository scan is possible |

Code Lab and the static catalogues remain usable without the repository runner. AI chat may return a local retrieved passage when neither Workers AI nor OpenRouter is configured. The app must not describe a missing dependency as an empty result or a successful scan.

## 6. Deployment ownership

The current live deployment uses a Cloudflare Pages project named `polyglotarium`, with `public/` as the output directory and `functions/api/*` as its Pages Functions. The runner is a first-party service behind HTTPS. The Compose file gives it persistent volumes, read-only root filesystem, dropped capabilities and CPU/memory/PID/tmpfs limits. The Pages project receives `ANALYSIS_RUNNER_URL` and `ANALYSIS_RUNNER_TOKEN` as server-side secrets.

The Rust Worker deployment is a separate topology. Its secrets and bindings must be configured on the Worker itself; Pages secrets do not propagate to a different Worker service.

## 7. Security and correctness boundaries

- Never execute checked-out repository code, package hooks, build scripts, tests or installation scripts in the analysis runner.
- Never put runner credentials or AI provider keys in browser code, public JSON, logs or findings.
- Keep queue, CPU, memory, disk, process-count, file-size, source-budget and wall-clock caps.
- Treat all static-analysis matches as leads that require contextual review.
- Record incomplete coverage and each analyzer's status; absence of a finding is not proof of safety.
- Public-only repository access is the current boundary. Private repository integration requires a narrowly-scoped GitHub App, auth model and explicit data retention/consent policy.
- Do not upload full private repository content to an AI provider without explicit user consent and a documented data-processing policy.

## 8. Production evolution

The current runner stores jobs and triage in SQLite and dispatches background tasks in one process. For horizontal scale, replace that dispatcher with a durable queue and shared state store. Add user/project ownership, D1 or equivalent metadata storage, R2 artifact retention, scan deduplication, cancellation, analyzer version capture, SBOMs, rate limits and observability before expanding access. Cloudflare Containers or another controlled container host can own the runner lifecycle; do not move native scanners into a short-lived Pages Function.

## 9. Current functional limits

- The 60 language records are starter profiles, not proof of deep semantic analysis for all languages.
- The snippet engine has 18 active rules out of 94 documented defect entries.
- AI chat is document-grounded and provider-dependent; local retrieval is not the same as unrestricted web search.
- The repository runner accepts public GitHub/GitLab repository roots; it does not scan full Git history or run target repository tests/builds.
- A missing analyzer or partial source budget must appear in the final report as a coverage limitation.
- Certificates are self-assessment printouts, not accredited qualifications or verified credentials.
