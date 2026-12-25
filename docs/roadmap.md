# Roadmap

## Phase 0 - Starter delivered here

- Rust/wasm Worker scaffold and Workers AI integration.
- Responsive dashboard, code editor, snippet heuristics and explainable findings.
- 60 starter language profiles, 94 documented defect rules (18 active snippet rules) and 14 knowledge playbooks.
- Optional authenticated repository runner with inventory and local Semgrep checks.
- Print-friendly self-assessment certificate generator.

## Phase 1 - Make code analysis dependable

- Replace regex-only snippet checks with Tree-sitter parsing and per-language AST adapters.
- Add compiler/linter adapters: rustc + Clippy, Ruff + mypy/pyright, ESLint + TypeScript, Go vet + staticcheck, javac + SpotBugs, PHPStan/Psalm, Brakeman, SwiftLint and framework-specific tools.
- Add SARIF ingestion/export and finding fingerprints to deduplicate findings across scans.
- Add CodeQL workflows for supported languages and clear `not-supported` statuses for others.
- Build fixture-driven unit tests for every rule and analyzer adapter.

## Phase 2 - Repository product

- GitHub App and GitLab OAuth with read-only, repository-scoped permissions.
- Queue-backed scan jobs, progress updates, cancellation, retries and durable results.
- Monorepo and multi-commit/diff-aware scanning.
- SBOM, license, dependency vulnerability, secret and container scanning.
- Sandboxed test/build execution with explicit user opt-in and disposable credentials.

## Phase 3 - Knowledge and AI

- Server-side document ingestion with source URL, license, version, checksum and review status.
- Chunking, embeddings, vector search, reranking, source citations and ACL-aware retrieval.
- Prompt injection defenses, model evals, answer-grounding tests and cost controls.
- Framework playbooks and architecture pattern library.

## Phase 4 - Accounts and credentials

- Authentication, teams, projects, history, access controls, export/delete controls and audit log.
- Real assessment engine with timed practical tasks, hidden tests, rubrics and reviewer controls.
- Certificate verification page, revocation and tamper-evident signatures.
- Accessibility and localization testing.

## Phase 5 - Broad language coverage

Prioritize ecosystems by user demand and tool maturity. Expand packs only when their toolchain and regression fixtures are available. A finite product cannot guarantee literally every language, compiler and dialect in the world; it should report exact verified coverage instead.
