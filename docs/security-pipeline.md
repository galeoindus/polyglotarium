# MasterCode Owl Security Pipeline

Version: 0.4.0

This pipeline is inspired by the layered checks commonly used in GitHub pull-request and release automation. It does not attempt to reproduce every GitHub-hosted product or make a single scan a security guarantee.

## CI checks included

| Layer | Tool / workflow | What it checks | Where it runs |
|---|---|---|---|
| Semantic SAST | GitHub CodeQL workflow | Supported language-specific code paths and security queries | GitHub Actions; starter matrix covers Rust, JavaScript/TypeScript, Python and Actions workflows |
| Pattern SAST | Semgrep | Rule-based application security and correctness patterns | GitHub Actions and optional runner binary |
| Secret detection | Gitleaks | Credential-like content in checked-out files and Git history in CI | GitHub Actions; local runner scans the materialized source tree only |
| Dependency vulnerabilities | OSV-Scanner | Known vulnerabilities in supported manifests, lockfiles and SBOMs | Reusable GitHub workflow and optional runner binary |
| Filesystem / supply chain | Trivy | Dependency vulnerabilities, IaC misconfiguration, secrets, license metadata | GitHub Actions and optional runner binary |
| IaC security | Checkov | Terraform, Kubernetes, Docker and cloud configuration policies | Isolated runner image |
| Python SAST | Bandit | Python-specific security patterns | Runner image |
| Python lint | Ruff | Python correctness, style and selected bugbear diagnostics | Runner image |
| Shell quality | ShellCheck | Shell quoting, portability and correctness | Runner image |
| Workflow security | zizmor | GitHub Actions security anti-patterns and unsafe workflow configuration | GitHub Actions / optional runner binary |
| Workflow syntax | actionlint | GitHub Actions YAML, expression and schema issues | GitHub Actions / optional runner binary |
| Rust quality / dependency audit | rustfmt, Clippy, cargo test, wasm check, cargo-audit | Formatting, compiler lints, tests, Worker target compilation and RustSec advisory checks for Cargo dependencies | GitHub Actions |
| Container image security | Trivy image scan | OS packages, language dependencies, embedded secrets and image configuration in the built scanner image | GitHub Actions |
| Pull-request dependency changes | Dependency Review | Newly introduced dependency vulnerabilities | GitHub Actions on pull requests |

The root `.github/workflows/mastercode-security.yml` is the GitHub CI entry point. The separate `codeql.yml` workflow runs CodeQL. The security workflow builds the scanner image locally and scans that image with Trivy; it does not push the image to a registry. Configure branch protection/rulesets to require the checks that matter to the repository; a workflow file alone does not enforce merge policy.

## Runner API: background jobs

- `POST /scan` validates the repository URL, creates a persistent job row and returns HTTP `202` with a `job_id`.
- `GET /jobs/{job_id}` returns the stage, progress and final report. Jobs are written to SQLite under `/data`.
- `POST /triage` records a reviewer verdict for a finding fingerprint. A rationale of at least 20 characters is mandatory.
- On a runner restart, queued/running jobs are re-queued and restarted from the beginning. There is no shard-level resume checkpoint yet.

The scan service is deliberately configured with one Uvicorn worker. Queue rows live in SQLite on the persistent `/data` volume and queued/running jobs are re-queued after a process restart. A job interrupted mid-scan restarts from the beginning; it does not resume at a precise shard checkpoint. For horizontally scaled production, replace the process-local dispatcher with a durable broker/worker system (Cloudflare Queues, a managed queue, or a dedicated workflow service), and move job state into a shared durable database. Do not simply increase Uvicorn worker count: scheduling is process-local.

## Large repository model

The runner uses `git clone --filter=blob:none --depth=1 --no-checkout`, checks whether the remote confirmed partial-clone filtering, reads the selected commit's tree, then fetches only allow-listed source/configuration blobs. If the remote does not confirm filtering, the report includes a warning because Git may have downloaded more data than expected. Binary assets, generated folders, dependencies and individual files above `MAX_FILE_BYTES` are skipped with explicit counters.

Selected source files are processed in disk-bounded shards. The default shard budget is 512 MiB. The `quick`, `standard` and `deep` profiles cap total materialized source at approximately 250 MiB, 2 GiB and 20 GiB respectively, further bounded by `MAX_SOURCE_BYTES`. The scan reports tree size, source bytes actually materialized, skipped-file reasons, shard count and whether the configured source budget was reached.

A 20 GiB profile is not a promise that every 20 GiB repository will finish in a fixed time. It requires an external runner with enough free disk beyond source/object metadata, adequate CPU/RAM, long job timeouts and a network policy that permits GitHub/GitLab access. The 20 GiB cap is an upper bound on selected source data, not the recommended Cloudflare Container instance size. Cloudflare Container instance disks top out at 20 GB in the published standard instance table; a full 20 GiB working set plus Git object metadata and analyzer scratch space needs a larger external runner or additional sharding/storage design.

For user-supplied archives, upload directly to R2 using multipart upload rather than forwarding a giant file through a Worker. R2 multipart uploads support resumability and very large objects, while Worker request-size limits are much lower on common plans. The current starter scans public Git repository URLs; it does not yet expose archive multipart-upload endpoints.

## False-positive policy

All scanner matches start with `status: needs-review`. Each normalized finding includes:

- scanner and rule ID;
- severity and confidence;
- path and line when available;
- stable SHA-256 fingerprint;
- remediation/context text.

A finding is never labelled “confirmed vulnerability” merely because a scanner matched. A human reviewer can classify it as `false-positive`, `accepted-risk` or `confirmed`, but must provide a written rationale. False-positive and accepted-risk records may have an expiry date. The original finding remains visible and reviewable. Triage is not a blanket rule suppression, does not suppress new fingerprints and should be periodically revisited after code or analyzer updates.

Gitleaks outputs are redacted before they enter the report: secret values and matched source text are never copied into the API result. Rotate any real credential that was committed; merely removing the current file does not invalidate a leaked secret.

## Safety boundaries

- The runner never invokes the target repository's build scripts, tests, package manager install hooks, Makefile targets or application binaries.
- All subprocess calls use argument arrays, bounded timeouts and a reduced environment.
- The service runs non-root, with a read-only container filesystem, dropped Linux capabilities, PID/CPU/memory quotas and explicit persistent volumes.
- Production network egress must be restricted to the necessary Git hosts and vulnerability database endpoints. The Git remote allow-list in application code is not a substitute for host firewall / DNS egress controls.
- Use a long random runner token. Put it in Cloudflare Pages project secrets (or the separate Worker secrets when using that deployment) and runner environment variables; never place it in browser JavaScript or source control.
- Do not grant broad GitHub personal access tokens to this service. Private repository access requires a GitHub App with repository-scoped, read-only permissions and a separate audit design.

## Reading a scan correctly

- `completed`: analyzer ran and returned output; examine findings.
- `partial`: some shard runs failed or timed out; output is incomplete.
- `not-installed`: analyzer was not present; it was not run.
- `skipped`: no applicable files were found in that shard.
- `error` / `timed-out`: the scan stage failed; it is not a passing result.
- No findings means only that the configured analyzers did not emit findings on the analyzed subset. It does not prove correctness, absence of vulnerabilities, or safe deployment.

## Quality gates recommended for production

1. Require formatting, compiler/type checks, unit/integration tests and CodeQL/SAST for the languages actually used.
2. Require dependency and secret scans on pull requests; run scheduled full-history secret scans separately.
3. Fail builds on confirmed, policy-selected critical/high findings; initially keep heuristic findings advisory until fixture tests establish precision.
4. Maintain positive and negative test fixtures for every custom rule. Measure precision and recall on representative projects before enabling blocking mode.
5. Version analyzer binaries, queries and rule packs. Include these versions and the commit SHA in every scan result.
6. Baseline existing findings and gate on new findings only after a reviewed baseline; do not blanket-ignore a repository because it has legacy warnings.
7. Re-test after tool upgrades, and expire human suppressions.
