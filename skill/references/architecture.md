# Architecture

Start with the smallest structure that can carry the requirements, and let the boundaries earn their complexity.

## Defaults that age well

| Default | Why |
|---|---|
| Modular monolith | One deploy, clear modules, cheap refactor |
| One-way dependencies | UI → domain → data; never back |
| Business rules free of HTTP and SQL | Testable without a server or a database |
| Boring technology | Spend innovation on the product, not the plumbing |
| Explicit contracts at boundaries | Versioned APIs, typed payloads |
| Design for failure | Timeout, retry with backoff, idempotency, dead-letter |

## When to split a service

Split when a boundary hurts in a measurable way: a team blocked, a deploy coupled, a scaling need that differs, a compliance boundary. Never because a diagram looks modern.

## The four questions before any structure

1. What is the unit of deploy?
2. What is the unit of data ownership?
3. What is the unit of failure — what goes down together?
4. What is the unit of change — who edits this next month?

## Patterns worth knowing, and when

| Pattern | Use when | Cost |
|---|---|---|
| Layered (UI/domain/data) | Almost always, as a starting point | A little indirection |
| Hexagonal / ports and adapters | Business rules must survive a framework change | More interfaces |
| Event-driven | Several consumers need the same fact | Eventual consistency |
| CQRS | Reads and writes have very different shapes | Two models to keep in sync |
| Microservices | Independent deploy and scale are required | Network, observability, ops |

## Documentation that pays for itself

- `README`: what it is, how to run it, how to deploy, who owns it.
- ADRs: one page per decision, in `docs/adr/`.
- Runbook: what to check when it breaks at 2 a.m.
- A diagram for anything with more than three moving parts.

## Signals of over-engineering

- More services than developers.
- An abstraction with one implementation and no test double.
- A message queue for a workflow that fits in one transaction.
- A framework chosen before the problem was written down.
