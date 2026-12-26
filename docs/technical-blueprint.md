# MasterCode Owl - Technical Blueprint

**Release:** 0.4.0  
**Product type:** multilingual code intelligence, CI-style security analysis and engineering knowledge assistant  
**Primary application runtime:** Cloudflare Pages static assets + Pages Functions  
**Repository analysis runtime:** isolated Python service with pinned native scanner tools  
**Secondary application runtime:** optional parallel Rust / WebAssembly Worker (`src/lib.rs`)  
**Status:** the Pages source and local tests are implemented; live Cloudflare settings, external runner networking and container image deployment still require validation in the owner account/environment.

---

## 1. Product intent

MasterCode Owl is designed as a multi-purpose coding workspace rather than a single regex checker. It combines a language catalog, defect knowledge library, pasted-code first-pass analysis, repository scanning, a document-grounded AI chat interface and a self-assessment certificate preview.

The platform is intentionally layered. A quick JavaScript heuristic pass is useful for immediate feedback, but serious repository inspection requires dedicated analyzers with their own rule engines, dependency databases and language parsers. A scanner match is therefore a lead with provenance, not an automatic proof that a vulnerability exists.

## 2. Application architecture

```text
Responsive browser application
  |-- Code Lab (small pasted snippets)
  |-- Language / defect / playbook catalogs
  |-- Owl knowledge chat (retrieved document chunks + Workers AI)
  |-- Repository scan and review dashboard
  `-- Certificate preview
          |
          v
Cloudflare Pages + Pages Functions (active public deployment)
  |-- static application assets from public/
  |-- /api/analyze
  |-- /api/chat
  |-- /api/repo/scan, /jobs/{id}, /triage
  `-- server-side HTTPS proxy

Optional parallel Rust / WebAssembly Worker (separate deployment)
  |  (alternate API gateway only; not active on the Pages domain)
  `------------------------------.
                                 v
Isolated repository analysis runner
  |-- persistent scan-job and triage state (SQLite in starter)
  |-- Git partial clone / tree inventory
  |-- selected source-file blob streaming
  |-- bounded 512 MiB workspace shards
  |-- native analyzer adapters
  `-- normalized findings + coverage report + review history
```

The Pages Function must not clone, unpack or scan a large repository in a normal request. It validates the small request, forwards it to the isolated runner and returns a job ID. The UI polls the job endpoint and updates the report as the scan progresses. The parallel Rust Worker has the same separation requirement if deployed.

For a production multi-tenant service, replace the starter's process-local task dispatcher and SQLite job state with a durable queue and shared database. The included runner deliberately uses one Uvicorn worker because task scheduling is process-local. Running multiple API workers without replacing the queue/database would produce unreliable dispatch and recovery behavior.

## 3. CI-style scanning layers

The starter includes a GitHub Actions pipeline that runs on pushes, pull requests, weekly schedule and manual dispatch. It is designed to complement—not impersonate—GitHub's hosted security product. Repository administrators must select the checks required by branch protection/rulesets.

| Layer | Tool | Coverage in this starter |
|---|---|---|
| Semantic SAST | GitHub CodeQL | GitHub Actions workflow with language matrix; build modes and language support still depend on the repository |
| Pattern SAST | Semgrep | Pinned rule-based scan in runner and CI |
| Secrets | Gitleaks | CI checks Git history; local runner checks selected files only; report values are redacted |
| Dependency vulnerabilities | OSV-Scanner | Supported dependency manifests/lockfiles and supported ecosystems |
| Repository / IaC / licenses | Trivy | Vulnerabilities, misconfiguration, secrets and license metadata in supported file types; scans both checked-out source and the built runner image in CI |
| Infrastructure as code | Checkov | Terraform, Kubernetes, Docker and cloud configuration policies supported by installed rules |
| Python security / quality | Bandit and Ruff | Python-specific static diagnostics and lint findings |
| Shell scripts | ShellCheck | Shell diagnostics for selected shell files |
| Workflow security | zizmor | GitHub Actions workflow security patterns |
| Workflow syntax | actionlint | GitHub Actions YAML/expression/schema lint |
| Rust build quality | rustfmt, Clippy, tests, Wasm target check | Executed in GitHub Actions CI, not by the untrusted repository runner |
| PR dependency diff | Dependency Review | New dependency risk checks on pull requests |
| Rust dependency advisory | cargo-audit | RustSec vulnerability advisories for Cargo.lock dependencies |

The runner image pins the principal scanner binaries/libraries. Each tool is reported independently as `completed`, `partial`, `skipped`, `not-installed`, `error` or `timed-out`. A missing tool is never represented as a clean scan.

## 4. Large-repository strategy (12-20 GB)

The deep profile allows up to **20 GiB of selected source/configuration bytes**. This is not the same as promising to download and fully analyze every byte of a repository whose raw Git size is 20 GB.

1. Accept a public HTTPS GitHub or GitLab repository URL (the starter currently rejects private repositories and nested GitLab groups).
2. Request a shallow partial clone using `--filter=blob:none --depth=1 --no-checkout`.
3. Read the selected commit tree and file-size metadata before downloading file contents.
4. Exclude known binary/media/archive formats, generated/vendor folders, unsafe paths, unrecognized files and individual files larger than `MAX_FILE_BYTES`.
5. Fetch allow-listed source/configuration blobs using Git's batch interface and stream them to disk in 1 MiB chunks.
6. Split selected source into bounded shards (512 MiB by default, with a file-count cap), run analyzers, aggregate results and delete each shard workspace.
7. Report exact files/bytes scanned, skipped-file reasons, source-budget truncation, clone filtering status, analyzer availability, failures and the commit SHA.

### Profiles

| Profile | Selected source budget |
|---|---:|
| Quick | 250 MiB |
| Standard | 2 GiB |
| Deep | Up to 20 GiB |

The real ceiling is the minimum of the selected profile and `MAX_SOURCE_BYTES`. This is an aggregate selected-source budget across many eligible files, not a promise to parse a single 20 GiB source file. The default `MAX_FILE_BYTES` is 50 MiB, and larger individual files are skipped unless that limit is deliberately changed and tested. Very large tree listings are also bounded by `MAX_TREE_ENTRIES` and `MAX_TREE_OUTPUT_BYTES`.

### Capacity assumptions

A deep 20 GiB source budget needs a runner with **at least 40 GB of free working disk as an initial planning baseline**, and usually more for repositories with many dependencies, Git metadata or large scanner caches. It also requires adequate CPU/RAM, network throughput, vulnerability database downloads and timeout settings. The supplied Compose example is 12 GiB RAM / 4 CPUs / 40 GB recommended free host disk; it is a starting profile, not a guarantee.

Cloudflare Workers are not suitable for receiving a 20 GB archive request. Common Worker request-body limits are far below 20 GB, and even the Enterprise documented limit is 5 GB. Cloudflare R2 multipart upload is the appropriate design for any future large user-supplied archive ingestion. The starter currently scans public Git repository URLs and does not yet implement archive upload endpoints.

Cloudflare's published standard Container instance table tops out at 20 GB disk. A full 20 GiB selected source workspace plus Git object metadata, tool caches and scratch is not a safe fit for that disk. Use a smaller tested budget (for example 8-12 GiB) on that instance or use an external runner with a larger working volume. Do not advertise 20 GiB as a Cloudflare Container guarantee.

### Important coverage caveats

- The local runner inspects the selected commit tree, not every historical commit. Gitleaks CI runs with full history; a separate scheduled local full-history job is future work.
- Source files are scanned in separate shards. Cross-file whole-program reasoning can be weaker when related files are split between shards.
- The runner never runs the target project's build scripts, tests, package hooks, binaries or workflows. It performs static analysis only.
- CodeQL/compiler/test workflows run in the project's GitHub Actions environment. They are not executed in the untrusted runner.
- If the Git remote does not honor partial-clone filtering, the report warns that Git may have fetched more data than intended.

## 5. Finding accuracy and false-positive review

Every scanner match starts as `needs-review`. Findings carry scanner provenance, rule ID, normalized severity, confidence, path/line where available, explanation, review note and a deterministic SHA-256 fingerprint.

A reviewer can save one of these classifications:

- `needs-review` - reopen a previously triaged finding;
- `false-positive` - evidence indicates the match is not a defect in this context;
- `accepted-risk` - the issue is understood but explicitly accepted;
- `confirmed` - a human reviewer confirms the finding.

A rationale of at least 20 characters is required. Each decision is appended to a review-history table; the current label does not delete the original finding. Optional expiry can return an old exception to review. New fingerprints are never blanket-suppressed by an older decision.

**This is controlled human triage, not an automatically learning model.** The starter does not retrain rules or silently learn from a false-positive click. Rule precision should be evaluated with positive and negative fixtures, precision/recall measurements and periodic revalidation before any high-severity finding becomes a blocking gate.

Gitleaks and Trivy secret findings are redacted before report persistence. The report must never display the actual matched credential. A real exposed credential should still be rotated.

## 6. API and persistence

| Runner route | Method | Purpose |
|---|---|---|
| `/health` | GET | Service version and installed-tool inventory |
| `/scan` | POST | Queue a scan and return HTTP 202 + `job_id` |
| `/jobs/{job_id}` | GET | Poll queue state, progress and final report |
| `/triage` | POST | Append reviewer decision and update current fingerprint label |
| `/triage/{fingerprint}` | GET | Read finding review history |

The active Pages Functions (or the separately deployed Rust Worker) proxy browser requests through `/api/repo/...` paths and supply the runner token server-side. The token must never appear in browser JavaScript. The starter supports public repositories only; private repository support should use a scoped GitHub App installation token, not a user's broad personal access token.

## 7. Security model

- Allow-list HTTPS GitHub/GitLab origins and validate owner/repository/branch syntax.
- Do not execute target source or build/test/install scripts.
- Run the service as a non-root user in a read-only container filesystem, drop Linux capabilities, use resource/PID limits and persistent volumes only for state/work.
- Use argument arrays instead of shell command strings, bounded process timeouts and bounded retained subprocess output.
- Redact secret values in reports.
- Keep a long random runner token in the runner environment and the active Cloudflare Pages project secret (or in the separate Rust Worker secret when using that deployment).
- Put the runner behind TLS and restrict outbound network access to necessary Git and vulnerability database hosts.
- Do not expose the runner port directly to the public internet.

The application-level Git host allow-list does not replace egress firewall/DNS restrictions. Production deployment should add a dedicated queue, shared database, audit logging, rate limits, tenant isolation and a hardened network boundary.

## 8. UI and UX

The UI is a responsive dark engineering dashboard with an Owl identity and views for Home, Code Lab, repository scan, languages, defect catalog, knowledge chat and certificate preview. Layout breakpoints collapse the fixed sidebar into a mobile navigation drawer, convert multi-column grids to stacked content, and adapt report cards, editor controls and finding history to narrow screens.

The repository results screen exposes scan progress, per-tool status, source coverage, skipped files, severity metrics, JSON export, finding rationale and review history. It intentionally avoids a single green "safe" badge when scanners are missing, failed, timed out or only a partial source budget was examined.

## 9. Deployment outline

### Current Cloudflare Pages application

```bash
npm install
npx wrangler login
npm run dev:pages
npm run deploy:pages
```

The Pages project publishes `public/` and deploys `functions/api/*`. Configure `ANALYSIS_RUNNER_URL`, `ANALYSIS_RUNNER_TOKEN` and any OpenRouter fallback keys as Pages project secrets. Add the Workers AI binding in the Pages project's Functions bindings when using that provider. See `docs/deployment.md` for complete instructions.

### Optional parallel Rust Worker

```bash
rustup target add wasm32-unknown-unknown
cargo install worker-build
npm run dev
npm run deploy
```

This is a separate deployment and does not update the current Pages site. Configure its own bindings and secrets only when deliberately using that runtime.

### Isolated scan runner

```bash
cp .env.runner.example .env
# Set RUNNER_TOKEN to a long random value.
docker compose up -d --build
```

Place a TLS reverse proxy and outbound egress allow-list in front of the runner. The Compose file binds the runner to localhost by default. For production multi-instance scaling, replace in-process scheduling and local SQLite with a managed durable queue and shared database.

## 10. Validation status and remaining engineering work

### Validated in the authoring environment

- 47 Python runner tests pass.
- 16 Node unit tests pass, including Pages health and repository scan proxy tests.
- Python runner source compiles.
- Frontend JavaScript and Pages Function modules parse with Node.js.
- The refinement CSS parses; HTML static audit reports no duplicate IDs or broken local asset links.
- All JSON, TOML and YAML configuration files parse.
- Scanner command syntax was checked against upstream Trivy, OSV-Scanner and zizmor documentation.

### Not validated here

- Rust `cargo check`, Clippy and Wasm compilation (Rust/Cargo toolchain unavailable in this environment).
- Docker image build and all binary downloads/checksums (Docker engine unavailable in this environment).
- Live Cloudflare release, Pages bindings/secrets and external runner networking (no access to the owner Cloudflare account).
- Full browser visual review: the local Chromium sandbox rejected localhost access, so pixel-level interaction QA remains to be run in the owner browser/staging environment.
- End-to-end scan of a 20 GiB real repository. That requires the actual runner hardware, repository and network.
- GitHub Actions workflow execution in a target repository.

### Priority next steps

1. Configure and deploy the first-party runner, then set the matching Pages URL/token secrets and verify `/api/health` in the live project.
2. Run a full browser QA pass on mobile/desktop and review the new theme/layout in the deployed Pages project.
3. Build and smoke-test the runner image on both amd64 and arm64; capture scanner versions from `/health`.
4. Add durable distributed job queueing, shard-level resume checkpoints and report storage for long-running scans.
5. Add SARIF ingestion/normalization from CodeQL, Semgrep, Trivy and third-party scanners into one finding schema.
6. Add a golden repository corpus and measure per-rule precision/recall before enabling blocking gates.
7. Add private repository support through a least-privilege GitHub App.
8. Add R2 multipart archive ingestion only if archive uploads are a product requirement.
9. Expand native compilers, formatters, type checkers and test runners per language in disposable sandboxes; never execute untrusted repository code in the API process.

## 11. Upstream references

- GitHub Code Scanning: https://docs.github.com/en/code-security/code-scanning/introduction-to-code-scanning/about-code-scanning-with-codeql
- Trivy repository scanning: https://trivy.dev/docs/latest/guide/target/repository/
- OSV-Scanner source scanning: https://github.com/google/osv-scanner/blob/main/docs/scan-source.md
- OSV-Scanner JSON output: https://github.com/google/osv-scanner/blob/main/docs/output.md
- Gitleaks: https://github.com/gitleaks/gitleaks
- zizmor SARIF output: https://docs.zizmor.sh/usage/
- Cloudflare Workers limits: https://developers.cloudflare.com/workers/platform/limits/
- Cloudflare R2 multipart uploads: https://developers.cloudflare.com/r2/objects/upload-objects/
- Cloudflare Containers: https://developers.cloudflare.com/containers/platform-details/
