# Independent design notes

This note records architectural lessons considered while developing Polyglotarium Agent. It does not contain imported source code, copied documentation, bundled assets or translated text from the projects below. Polyglotarium's implementation and tests are maintained in this repository.

## Public projects reviewed

- [Anthropic Claude Agent SDK for Python](https://github.com/anthropics/claude-agent-sdk-python): a typed agent interface, lifecycle-managed client, permission callbacks, hooks, cancellation and session behaviour.
- [Anthropic Claude Code Action](https://github.com/anthropics/claude-code-action): workflow input validation, least-privilege controls, path-boundary checks, untrusted-input handling and careful process cleanup. Its security documentation also makes clear that agent permission controls are not an operating-system sandbox.
- [Anthropic Rattle](https://github.com/anthropics/rattle): a research compiler project built around explicit function contracts, proof obligations and a documented trusted base. Its own project notes say it is a research preview and has not been security-audited.

## Principles used in this repository

| Principle | Polyglotarium's independent implementation |
| --- | --- |
| Make permission decisions explicit | A documented deny-first policy with mode defaults, deliberate allow exceptions and an approval fallback |
| Give operations clear preconditions and postconditions | Tool schemas validate inputs before execution; hook-rewritten arguments are authorised again before a handler runs |
| Make trust assumptions inspectable | The trust model names ambient process permissions, external model endpoints, MCP children and the limits of heuristic redaction |
| Bound resource use | File traversal, payloads, response bodies, subprocess output and execution deadlines have explicit ceilings |
| Treat callbacks as contract boundaries | Hook-rewritten arguments are re-authorised; hook vetoes and hook failures stop the run |
| Validate at boundaries | Tool input schemas, HTTP response shapes, MCP message sizes and process timeouts are checked before use |
| Minimise accidental disclosure | Sensitive workspace paths are excluded by default, and common secrets are redacted from saved transcripts |
| Make trust assumptions visible | `docs/trust-model.md` names what the runtime protects and what it does not protect |
| Test behaviour, not only happy paths | Regression tests cover denied paths, policy overrides, bad tool inputs, hooks, delegation and transcript handling |
| State the limits of verification | Tests are described as bounded checks; this project makes no formal-verification claim |

Rattle's `requires`/`ensures` contracts and MIR-level proof obligations informed the emphasis on explicit operation contracts and re-checking invariants at boundaries. Its own threat model also illustrates why a trusted base, foreign-code assumptions, resource aborts and unproved builds must be stated plainly. Polyglotarium does not implement a proof assistant, verified compiler or formal proof system, and it makes no formal-verification claim.

These are general engineering principles, not code ports. No Anthropic implementation file, test fixture, documentation passage, visual asset or repository-specific identifier is included in Polyglotarium.
