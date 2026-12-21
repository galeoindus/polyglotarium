# Polyglotarium Agent

A coding agent that runs on your machine, in one workspace, under your rules. It is the runtime the rest of this repository was missing: the references say what good code looks like, the scanner says what is wrong with yours, and the agent is the thing that can read, change and check a repository while you watch.

```bash
python3 -m polyglotarium.cli run "add a retry to the uploader" --workspace . --mode edit
```

## The loop

One task in, a transcript out.

1. The model is asked what to do.
2. If it asks for a tool, the **policy** decides whether that is allowed.
3. The **hooks** get a say — they can veto the call or rewrite its arguments.
4. File tools stay inside the resolved workspace. Process commands run as the current OS user and are not sandboxed.
5. The observation goes back to the model, and the loop repeats.

It stops when the model stops asking, the step budget runs out, or a tool is refused. A refusal ends the run: the model is never invited to route around a policy.

## Tools

| Tool | Risk | What it does |
| --- | --- | --- |
| `read_file` | read | Read a text file with line numbers |
| `list_files` | read | List files, optionally by glob |
| `search` | read | Regular-expression search across the tree |
| `write_file` | write | Create or overwrite a file |
| `replace_in_file` | write | Replace an exact anchor; fails if it is missing or ambiguous |
| `run_command` | exec | Run one command in the workspace |
| `delegate` | exec | Hand a self-contained job to a child agent |

Every path is resolved and checked against the workspace root before anything is touched. `../../escape` is refused, not normalised.

## Modes

| Mode | Reads | Writes | Commands |
| --- | --- | --- | --- |
| `plan` | yes | no | no |
| `guard` | yes | only with an approver | only with an approver |
| `edit` | yes | yes | only with an approver |
| `open` | yes | yes | yes |

A matching `deny` rule always wins. A matching `allow` rule is an explicit exception and can override a mode default. Otherwise the mode decides, followed by an optional human approver:

```bash
poly run "tidy the docs" --mode edit --rule "deny run_command" --rule "allow write docs/"
```

## Hooks

Five events, in order: `session_start`, `before_tool`, `after_tool`, `before_stop`, `session_end`. A hook returns `None` to leave things alone, or a dict to change them — `{"veto": True}`, `{"args": {...}}`, `{"output": "..."}`, `{"nudge": "you have not run the tests yet"}`.

## Sessions

Every event is appended to a JSONL file as it happens. Common credentials and token patterns are redacted before persistence and before transcript replay to the model. On POSIX, session files are created with owner-only permissions. Redaction is heuristic, not a guarantee.

```bash
poly replay .poly/sessions/2026-12-21T10-00-00.jsonl
```

## Delegation

`delegate` runs a child agent with its own transcript, a subset of the tools and a smaller step budget, and returns its answer as an observation. Two levels deep, no further.

## Workspace and sensitive files

The workspace path guard canonicalises paths (including symlinks) and rejects targets outside the workspace. `.git` internals and common credential files/directories are excluded by default. To deliberately include them, pass `--allow-sensitive-files` to `poly run` or `poly tools`; the programmatic equivalent is `Workspace(path, allow_sensitive=True)`. Keep this opt-in off for everyday work.

## MCP

The agent speaks the Model Context Protocol over stdio, so it can use any server — including the one in this repository. Each response has a deadline and size limit. The server still runs as a normal child process with the current user's permissions:

```bash
poly mcp -- python3 skills/coding-master/scripts/py/cm_mcp.py
```

Remote tools appear to the model exactly like local ones, named `mcp__<tool>`.

## Models

`HTTPModel` talks to any endpoint with the OpenAI chat-completions shape. It reads `POLY_BASE_URL`, `POLY_API_KEY` and `POLY_MODEL` from the environment — no key is ever written to a file.

`ScriptedModel` replays a fixed list of replies. Every test in this repository uses it, so the loop, the policy, the hooks and the session are all verified without a network call.

## What it is not

It is not a hosted service. The files and tool results included in a conversation are sent to the model endpoint you configured. It is not a sandbox: `run_command` and MCP servers run as real processes with the current user's permissions. A workspace path guard does not restrict what those processes can access. See [the runtime trust model](../docs/trust-model.md) for limits and assumptions.

## Provenance

The runtime is an independent implementation. Public projects were reviewed for general architecture and safety principles; no Anthropic source file, test, documentation passage or asset was copied, adapted or translated into this repository. See [independent design notes](../docs/independent-design-notes.md) for the high-level study record and [the trust model](../docs/trust-model.md) for this runtime's actual guarantees and limits.
