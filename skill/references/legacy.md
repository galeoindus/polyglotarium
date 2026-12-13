# Legacy code and maintenance

Most professional coding is changing code someone else wrote, in a language you did not choose, under time pressure. Optimise for that.

## The first three moves

1. **Get it running.** Build it, run it, run the tests. A codebase you cannot run is a codebase you cannot change.
2. **Find the seam.** One path through the system that exercises the behaviour you must change.
3. **Write a characterisation test** that records what it does today — even if today is wrong. Now you can change it safely.

## Working safely

| Move | Why |
|---|---|
| Small commits that each build | Every commit is a rollback point |
| Characterisation tests before refactor | Locks current behaviour, bugs included |
| Refactor and change behaviour in separate commits | Reviewable, revertable separately |
| Strangler pattern for replacements | New path beside old, switch, then delete |
| Never a big-bang rewrite | It fails on schedule, not on quality |

## Reading unfamiliar code

- Start at the entry point, not the file tree.
- Follow one request end to end before reading anything else.
- Find the data model: it explains more than the architecture diagram.
- Look for the oldest file and the most recently changed one — both tell you where the risk is.

## Modernising without a rewrite

1. Add types or tests at the boundary you touch.
2. Replace one module behind an interface.
3. Delete the old path once the new one is proven.
4. Repeat. Never all at once.

## Before you call it improved

- [ ] It builds and runs, and you can prove it
- [ ] A test now covers the behaviour you changed
- [ ] The diff is reviewable in one sitting
- [ ] Nothing else changed as a side effect
- [ ] The next person can find what you did
