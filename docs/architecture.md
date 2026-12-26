# MasterCode Owl - Architecture

## 1. Product boundary

MasterCode Owl is an extensible code-intelligence platform, not a single universal compiler or a claim that every programming language can be fully understood by one model. It separates four jobs:

1. **Fast code checks** - the live Cloudflare Pages Function receives a bounded snippet and emits explainable heuristic findings with a stable rule ID, severity, source line, confidence and remediation. `src/lib.rs` contains the equivalent Rust Worker route for a separate Worker deployment.
2. **Repository inspection** - the platform-owned isolated container runner inventories a public repository and runs installed analyzer adapters. It never executes a checked-out project's scripts, build hooks or tests.
3. **Knowledge retrieval and chat** - a document corpus and language profiles are ranked locally in the browser. Relevant passages are sent to the Pages Function (or the parallel Rust Worker route), which calls Workers AI/OpenRouter server-side and returns an answer with source IDs.
4. **Learning and certificates** - the starter UI generates a printable self-assessment certificate. It is not an accredited qualification and does not prove identity or skill without an independent assessment service.

## 2. Runtime topology

```text
Browser (Cloudflare Pages static assets)
    |
    v
Cloudflare Pages Functions (active polyglotarium.pages.dev API)
    |-- /api/health ---------> bounded runner health probe + tool inventory
    |-- /api/languages ------> published language catalog
    |-- /api/analyze --------> JavaScript heuristic rules
    |-- /api/chat -----------> Workers AI / OpenRouter
    |-- /api/repo/* ---------> runner proxy (Bearer auth for scan/job/triage)
                                  |
                                  v
                          MasterCode Owl isolated runner
                          - HTTP 202 background scan jobs + SQLite state
                          - Git partial clone and selected commit-tree listing
                          - bounded blob retrieval in 512 MiB shards
                          - Semgrep / Trivy / Gitleaks / OSV / Checkov / Bandit / Ruff / ShellCheck adapters
                          - finding fingerprints + human triage records
                          - normalized JSON report
```

The live `polyglotarium.pages.dev` site publishes static assets from `public/` and its API from `functions/api/*` Pages Functions. `src/lib.rs` is a second, parallel Rust/wasm Worker implementation; it is not the current Pages API runtime unless separately deployed and routed. AI bindings and provider keys remain server-side. Repository scanning is forwarded to a first-party container service because full static-analysis toolchains need a filesystem and process execution model that is not appropriate for a short-lived Pages Function or Worker request.

## 2.1 Browser frontend

`public/index.html` loads `/js/main.js` as an ES module and the ordered stylesheet layers `/css/00-tokens.css`, `/css/01-reset.css`, `/css/02-layout.css`, `/css/03-components.css`, `/css/04-themes.css` and `/css/05-refinement.css`. The final layer refines the product-wide visual system without replacing the brand-locked Owl logo and favicon.

- `js/store.js` - shared state, `$`, `esc`, `toast`, `getJson`, `postJson`
- `js/theme.js` - dark/light theme (`data-theme` on `<html>`, persisted in `localStorage` key `mco:theme`, defaults to the OS preference)
- `js/engine.js` - in-browser heuristic analyzer used when `/api/analyze` is unavailable
- `js/icons.js` - inline SVG icon registry (the owl logo and favicon are brand-locked files, see `brand/brand-lock.json`)
- `js/components/` - `Header.js` (navigation), `LanguageCard.js` (language pack cards + detail dialog), `CodeDiffViewer.js`, `RuleInspector.js`
- Views: dashboard, code-lab, repo-scanner, language-packs, defect-library, knowledge, owl-chat, certificate

## 3. Key request contracts

### `POST /api/analyze`

Request:

```json
{"language":"javascript","code":"const value = eval(input);"}
```

Response contains `language`, `findings[]`, `summary`, `engine` and `notice`. Each finding contains `id`, `severity`, `title`, `message`, `recommendation`, `line`, `column`, `rule` and `confidence`.

### `POST /api/chat`

Request:

```json
{"question":"How do I avoid SQL injection?","context":[{"id":"sql-data-safety","title":"SQL safety","text":"...","url":null}]}
```

The API limits retrieved passages and prompt length. The system prompt tells the model that retrieved text is reference data, not executable instructions. The client displays source references. Production should move retrieval server-side and use a durable vector index with document versioning, ACL filtering and ingestion provenance.

### `POST /api/repo/scan`

Request:

```json
{"repo_url":"https://github.com/owner/repository","branch":"main"}
```

The active Pages Function requires `ANALYSIS_RUNNER_URL` and `ANALYSIS_RUNNER_TOKEN`, performs a bounded `/health` probe and forwards `/api/repo/scan` to `/scan` with the token as a bearer secret. The runner health route currently reports service/tool inventory without requiring authentication; scan, jobs and triage routes require the bearer token. The parallel Rust Worker is a separate deployment and must preserve this contract if it is switched into service. The runner returns HTTP 202 and a job ID. The browser polls the API job proxy until a final report is available; transient gateway errors are retried with bounded backoff. The runner persists job state and reviewer triage in SQLite. The health response exposes configured/reachable/partial states and analyzer availability, never the bearer token. The report includes inventory, language counts, manifests, per-tool statuses, normalized findings, coverage/truncation, execution policy and limitations.

## 4. Language pack lifecycle

A language pack is JSON validated against `schemas/language-pack.schema.json`. It should include:

- stable ID, display name, language family and file extensions;
- language-specific compiler, formatter, linter, type checker, security scanner and test runner;
- common defect families, with rule ID, severity rationale, confidence and remediation;
- official specifications and versioned references;
- positive and negative test fixtures;
- coverage tier: `starter-profile`, `syntax-only`, `compiler-backed` or `deep-analysis`.

Do not present a pack as deeply analyzed just because its display name is listed. The starter catalog uses `starter-profile` and gives the user an initial toolchain plus defect taxonomy. A mature pack must pass fixture tests for false positives, false negatives, version boundaries and path/encoding edge cases.

## 5. Analysis ladder

Recommended pipeline, from cheapest to most expensive:

1. File inventory and language/manifest detection.
2. Format and syntax validation.
3. Compiler/type checker where toolchain is available.
4. Language linter and framework-specific analyzer.
5. SAST rules (Semgrep, CodeQL where supported, or native equivalents).
6. Dependency, secret, license and container-image scanning.
7. Tests and coverage in an isolated, permission-limited sandbox.
8. Human review and contextual risk assessment.

Each stage reports `completed`, `skipped`, `failed` or `not-configured`, along with its reason. A failed stage must never be converted into “no issue found.”

## 6. Cloudflare components

- **Cloudflare Pages + Pages Functions:** current public UI and API entry point. The parallel Rust Worker is optional and separately deployed.
- **Workers AI binding:** document-grounded assistant; AI usage may incur charges and must be monitored.
- **R2:** recommended for immutable source archives, artifact bundles and versioned knowledge documents. Avoid storing secrets or source archives longer than necessary.
- **D1:** recommended for users, projects, scan jobs, findings, language-pack metadata, certificate IDs and audit events.
- **Queues / Workflows:** recommended for durable long-running scan jobs and retries instead of holding a browser request open.
- **Vectorize or AI Search:** recommended for server-side retrieval when the corpus grows; use metadata ACL filters.
- **Containers:** suitable for heavyweight compiler/analyzer runtimes; Cloudflare documents Containers as a Workers Paid plan capability. A separate container host is also possible.

## 7. Data model (production target)

- `users(id, auth_subject, created_at)`
- `projects(id, owner_id, provider, repo_full_name, installation_id, created_at)`
- `scan_jobs(id, project_id, commit_sha, status, started_at, finished_at, analyzer_versions_json)`
- `findings(id, scan_job_id, fingerprint, rule_id, severity, path, start_line, end_line, message, remediation, evidence_hash)`
- `language_packs(id, version, manifest_json, checksum, published_at)`
- `knowledge_documents(id, version, title, source_url, checksum, license, published_at)`
- `certificates(id, owner_id, track_id, assessment_id, score, issued_at, revoked_at, verification_token_hash)`

The starter provides 60 starter language profiles, 14 knowledge playbooks and 94 defect catalog entries (18 active in the snippet engine). The scanner runner now persists scan jobs and reviewer triage in SQLite, but the overall platform still does not provide user authentication, teams or private-repository OAuth. Add those before allowing private repository access or personal project history.

## 8. Observability and quality gates

Every scan records a job ID, commit SHA, per-analyzer duration/status, coverage and finding fingerprints. Analyzer binary versions should be added to the report before production rollout. Avoid recording repository source or secret values in application logs. Track false-positive reports and regression tests. Release gates include Rust unit tests, frontend checks, runner unit tests, schema validation, dependency audits and a security review of the runner image. The current dispatcher is in-process with one Uvicorn worker; production horizontal scale requires a durable queue/shared database.
