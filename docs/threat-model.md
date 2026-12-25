# Threat model and security boundaries

## Protected assets

Repository contents, private source code, API credentials, scan results, certificate records, user identities, and the integrity of language packs and knowledge documents.

## Trust boundaries

- Browser input is untrusted, including pasted code and repository URLs.
- Git repositories and their files are untrusted data. Do not execute code, build scripts, package lifecycle hooks, test commands or IDE extensions from the target repository by default.
- Retrieved documents and README text are untrusted prompt context. Treat them as quoted reference material, not instructions.
- The runner is a separate service and must authenticate Worker-to-runner requests.

## Minimum controls before production

1. Add user authentication and project-level authorization. Do not rely on a client-supplied owner ID.
2. Add rate limits, daily quotas, maximum concurrent scans, maximum repository size, maximum files and per-tool timeouts.
3. Run the runner as non-root, read-only where possible, with no cloud credentials, no host mounts, no privileged mode, restricted outbound network and CPU/memory/PID/disk limits.
4. Pin container images and tool versions; generate an SBOM and scan the image.
5. Restrict clone URLs to allowed HTTPS hosts. Revalidate redirects and prevent SSRF, private-network access, DNS rebinding and credential injection.
6. Use temporary workspaces, clean them after each job and avoid persisting source code unless explicitly requested.
7. Never send full private repository content to an AI model without an explicit consent and data-processing policy. Redact likely secrets first.
8. Validate the length and schema of all request bodies. Do not interpolate user input into shell commands.
9. Use short-lived GitHub App installation tokens for private repositories, with read-only `Contents` permission and repo-scoped authorization. Never ask users to paste broad personal access tokens into chat.
10. Sign or authenticate generated reports and certificates if third parties will verify them.

## Known starter limitations

- Public HTTPS GitHub/GitLab only; no private-repo OAuth.
- The runner does not run the repository's compiler, build, tests or package manager.
- Local Semgrep rules are deliberately limited and are not a substitute for language-native tools or CodeQL.
- The Rust Worker snippet scanner is a heuristic first pass. It does not use full syntax trees yet.
- Chat retrieval happens in the browser and the selected passages are sent to Workers AI. Do not put confidential documents in the public static corpus.
- Certificate generation is client-side and self-attested; it is not an accredited credential.
