# MasterCode Owl - Architecture

## 1. Product boundary

MasterCode Owl is an extensible code-intelligence platform, not a single universal compiler or a claim that every programming language can be fully understood by one model. It separates four jobs:

1. **Fast code checks** - a Rust Worker receives a bounded snippet and emits explainable heuristic findings with a stable rule ID, severity, source line, confidence and remediation.
2. **Repository inspection** - a separately deployed container runner inventories a public repository and runs local Semgrep rules. It never executes a checked-out project's scripts, build hooks or tests.
3. **Knowledge retrieval and chat** - a document corpus and language profiles are ranked locally in the browser. Relevant passages are sent to the Rust Worker, which calls Workers AI through its binding and returns an answer with source IDs.
4. **Learning and certificates** - the starter UI generates a printable self-assessment certificate. It is not an accredited qualification and does not prove identity or skill without an independent assessment service.

## 2. Runtime topology

```text
Browser (static assets)
    |
    v
Cloudflare Workers + Rust/wasm (workers-rs)
    |-- /api/health
    |-- /api/languages
    |-- /api/analyze --------> Rust heuristic rules
    |-- /api/chat -----------> Workers AI binding
    |-- /api/repo/scan ------> authenticated runner URL
                                  |
                                  v
                          Isolated container runner
                          - HTTP 202 background scan jobs + SQLite state
                          - Git partial clone and selected commit-tree listing
                          - bounded blob retrieval in 512 MiB shards
                          - Semgrep / Trivy / Gitleaks / OSV / Checkov / Bandit / Ruff / ShellCheck adapters
                          - finding fingerprints + human triage records
                          - normalized JSON report
```

Static assets use Cloudflare Workers Static Assets. The API is implemented in Rust through the `workers-rs` crate, compiled to WebAssembly. Workers AI is attached as a Cloudflare binding; no provider key is put in the browser. Repository scanning is forwarded to a container service because full static-analysis toolchains need a filesystem and process execution model that is not appropriate for a short-lived API handler.

## 2.1 Browser frontend

`public/index.html` loads `/js/main.js` as an ES module and `/css/tokens.css`, `/css/layout.css`, `/css/components.css`, `/css/theme-light.css`.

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

The Worker requires `ANALYSIS_RUNNER_URL` and forwards to `/scan`, passing `ANALYSIS_RUNNER_TOKEN` as a bearer secret. The runner returns HTTP 202 and a job ID. The browser polls the Worker job proxy until a final report is available. The runner persists job state and reviewer triage in SQLite. The report includes inventory, language counts, manifests, per-tool statuses, normalized findings, coverage/truncation, execution policy and limitations.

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

- **Workers + Static Assets:** public UI and API entry point.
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
