# Coding with AI assistance

The tools are mainstream. What separates good teams is verification, not adoption.

## Use AI for

- Boilerplate and repetitive structure
- Tests for code you already wrote
- Refactors with a clear before and after
- Explaining unfamiliar code or an unfamiliar API
- Log and stack-trace analysis
- A first draft you will rewrite

## Do not trust it for

- Security boundaries, authorisation, crypto
- Money arithmetic and rounding
- Migrations and anything destructive
- Concurrency and locking
- Anything you cannot run and check

## The verification loop

1. **Ask for the smallest diff**, not a rewrite.
2. **Read every line** that enters the main branch.
3. **Run the tests and the type checker** — they are what makes generated code safe to accept.
4. **Check the licence and the source** of anything non-obvious.
5. **Never paste secrets, customer data or proprietary code** into a tool you have not cleared.
6. **Agentic tools that run commands need a sandbox** and a human gate before merge.

## What to tell the model

- The language, version and framework, explicitly.
- The constraint that matters ("money is integer paise", "must not block the event loop").
- What already exists ("we use FastAPI, Pydantic v2, pytest").
- What "done" looks like ("a test that fails today and passes after").

## The failure mode to watch

Confident wrong answers that compile. The model will produce plausible API names that do not exist in your version. Look them up in `kb/` or the official docs — the reference in this skill exists partly for that.

## The skill that appreciates

Specifying precisely, reviewing sharply, and knowing the domain well enough to spot the plausible-but-wrong answer. Everything else is being automated.
