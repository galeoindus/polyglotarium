# Tooling

The toolchain is part of the language choice. A language with no formatter, linter, test runner and debugger costs more than its syntax suggests.

## The minimum per language

| Need | What to look for |
|---|---|
| Format | One command, no options, run on save and in CI |
| Lint | Catches real bugs, not style; warnings as errors in CI |
| Types | Static checking where the language allows it |
| Test | Fast unit runner, plus one integration path |
| Debug | A real debugger, not print statements, for anything non-trivial |
| Profile | A sampler or a query plan viewer |
| Package | Lockfile committed, versions pinned |

Per-language specifics are in `kb/az/<lang>-az.md`, Part 6 (source, comments, encoding, build) and Part 8 (what ships with it).

## The commands worth knowing by heart

```bash
python -m pytest -q && ruff check . && mypy .
go test ./... -race && go vet ./... && staticcheck ./...
cargo test && cargo clippy -- -D warnings && cargo fmt --check
npm test && npx tsc --noEmit && npx eslint .
dotnet test && dotnet format --verify-no-changes
php vendor/bin/phpunit && vendor/bin/phpstan analyse
```

## CI that earns its place

Order matters — fastest first, so failures come early:

1. Format check
2. Lint
3. Type check
4. Unit tests
5. Build
6. Integration tests
7. Security scan of dependencies
8. Deploy (on the main branch only)

## Repository hygiene

- `.gitignore` before the first commit.
- Lockfile committed.
- `README` with the three commands: install, test, run.
- One command to set up a fresh machine; if onboarding takes an hour, fix it.
