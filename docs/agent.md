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
4. The tool runs inside the workspace and cannot leave it.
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

A rule is a specific exception on top of the mode:

```bash
poly run "tidy the docs" --mode edit --rule "deny run_command" --rule "allow write docs/"
```

## Hooks

Five events, in order: `session_start`, `before_tool`, `after_tool`, `before_stop`, `session_end`. A hook returns `None` to leave things alone, or a dict to change them — `{"veto": True}`, `{"args": {...}}`, `{"output": "..."}`, `{"nudge": "you have not run the tests yet"}`.

## Sessions

Every event is appended to a JSONL file as it happens, so a crash loses at most the event in flight, and the transcript on disk is the whole story rather than a summary of it.

```bash
poly replay .poly/sessions/2026-12-21T10-00-00.jsonl
```

## Delegation

`delegate` runs a child agent with its own transcript, a subset of the tools and a smaller step budget, and returns its answer as an observation. Two levels deep, no further.

## MCP

The agent speaks the Model Context Protocol over stdio, so it can use any server — including the one in this repository:

```bash
poly mcp -- python3 skills/coding-master/scripts/py/cm_mcp.py
```

Remote tools appear to the model exactly like local ones, named `mcp__<tool>`.

## Models

`HTTPModel` talks to any endpoint with the OpenAI chat-completions shape. It reads `POLY_BASE_URL`, `POLY_API_KEY` and `POLY_MODEL` from the environment — no key is ever written to a file.

`ScriptedModel` replays a fixed list of replies. Every test in this repository uses it, so the loop, the policy, the hooks and the session are all verified without a network call.

## What it is not

It is not a hosted service, and it does not send your code anywhere except to the model endpoint you configured. It is not a sandbox: `run_command` runs real commands, which is why `guard` is the default mode and why a refusal ends the run.

## Provenance

The runtime was written for this repository after studying how public coding agents are put together. The architecture — a loop, a tool registry, a permission gate, hooks, a transcript, subagents, an MCP client — is not novel and is not owned by anyone. The code here is original, written from a blank file, and covered by this repository's MIT licence. No file from another project was copied, adapted or translated.
