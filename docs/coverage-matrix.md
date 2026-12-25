# Starter language coverage matrix

The catalog currently has 60 profiles and 94 defect-rule entries, of which 18 are active in the Rust snippet engine and the remainder are documented reference rules. “Profile” means the site provides metadata, defect families, study topics and a suggested toolchain. It does **not** mean that the current Rust Worker has AST, compiler or deep SAST rules for all 60 languages.

| Coverage layer | Starter implementation | Current scope |
|---|---|---|
| Language catalog | JSON profiles | 60 languages and configuration ecosystems |
| Defect taxonomy | JSON rule catalog | 94 documented rules; 18 active snippet rules, 76 catalog-only entries |
| Snippet heuristics | Rust + regex | JavaScript/TypeScript, Python, Rust, SQL, HTML, CSS, Go, plus generic secret/TODO patterns |
| Repository inventory | Python runner | File paths, extension counts, selected manifests, README excerpt |
| Repository SAST | Semgrep | 6 local starter rules; more can be added with tests |
| Deep CodeQL | GitHub Actions template | C/C++, C#, Go, Java/Kotlin, JavaScript/TypeScript, Python, Ruby, Rust, Swift and GitHub Actions; requires a GitHub-hosted workflow run (Swift analysis uses macOS) |
| Compiler/linter adapters | Recommended in profile metadata | Not executed by this starter runner |

The CodeQL template is deliberately separate from the public URL scanner: it runs within the repository owner's GitHub Actions environment and uploads results through GitHub code scanning. CodeQL's supported language groups are narrower than the platform's catalog. For languages outside those groups, build and maintain the corresponding compiler, linter and SAST adapter rather than pretending CodeQL supports them.
