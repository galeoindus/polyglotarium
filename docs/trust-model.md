# Runtime trust model

Polyglotarium Agent is a local coding assistant with explicit tool permissions. Its guards reduce accidental access and disclosure; they do not turn a normal operating-system process into a sandbox.

## Permission decisions

The decision order is deliberate:

1. A matching `deny` rule refuses the call, regardless of mode or approver.
2. A matching `allow` rule is an explicit exception and can grant a risk level that the mode does not grant by default.
3. Otherwise, the mode's default applies.
4. If the mode does not allow the operation, an attached approver may decide; without one, the call is refused.

| Mode | Read tools | Write tools | Process execution |
| --- | --- | --- | --- |
| `plan` | allowed | refused | refused |
| `guard` | allowed | approval required | approval required |
| `edit` | allowed | allowed | approval required |
| `open` | allowed | allowed | allowed |

A hook may veto a tool or change its arguments. A veto stops the run. If arguments change, the policy is checked again against the changed values before the handler is called. Tool arguments are checked against the declared JSON-Schema subset before execution.

## Workspace boundary

File tools resolve the target (including existing symlinks) and verify that it remains under the configured workspace. `.git` internals and common credential locations are blocked by default. This includes `.env` files (but not `.env.example`, `.env.sample`, `.env.template`, `.env.dist` or `.env.defaults`), common private-key files and directories such as `.ssh`, `.aws`, `.azure`, `.gnupg`, `.kube` and `.docker`.

For a deliberate task that requires those files, the caller must explicitly opt in with `--allow-sensitive-files` or `Workspace(..., allow_sensitive=True)`. This opt-in also makes those paths eligible for listings and searches. Do not enable it for routine coding tasks.

File reads, writes, replacements, search patterns, search traversal, command timeouts, subprocess output, HTTP responses and MCP response lines have explicit limits. Those limits are guardrails, not a proof that every input is harmless.

## Process execution is not a sandbox

`run_command` runs a real process as the current OS user, from the workspace directory. It does not isolate filesystem access, network access, environment variables, child processes or system calls. A command can still read or modify anything that the current user can access. Use `guard` or `edit` for ordinary work; use `open` only when broad execution is intended. Review commands before granting execution permission.

## Transcript and secrets

Session transcripts are append-only JSONL files and are created with owner-only permissions on POSIX systems. Common token formats, bearer values, private-key blocks and secret-named fields are redacted before transcript persistence and before transcript replay to the model. This is heuristic redaction: it can miss unfamiliar secret formats and can also redact benign strings. It is not a substitute for avoiding secrets in prompts and tool output.

The configured model endpoint receives the messages and tool results sent to it. Review the endpoint and its data-handling terms before sending private source code. Polyglotarium does not make that endpoint local or private.

## MCP and hooks

An MCP server runs as a child process with the same OS identity and ambient permissions as Polyglotarium. Requests have a response deadline and line-size limit, but the child process is not sandboxed. Hooks execute Python callbacks in-process; treat hook implementations as trusted code. A failing `before_tool` hook fails closed.

## What is checked, and what is not

The automated suite checks permission precedence, path boundaries, sensitive-file defaults, argument contracts, hook rewrites, transcript redaction, process deadlines and repository integrity. The checks do not formally prove correctness. They do not eliminate time-of-check/time-of-use races, every secret format, all denial-of-service inputs, unsafe command effects, malicious model output or vulnerabilities in dependencies and the configured model endpoint.

This runtime does not claim formal verification. A green test suite means only that the checked cases passed under the tested environment. Human review remains necessary for permission changes, execution, external endpoints and sensitive workspaces.
