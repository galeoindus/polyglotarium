# Module — teach a language or onboard a developer

**Trigger:** "explain", "teach me", "what is X", "onboard", "how does Y work".

## What to do

1. **Find the reader's level from what they already know**, not from a question about level.
2. **Anchor to something they know.** A closure is "a function that remembers"; a goroutine is "a thread that costs almost nothing".
3. **One concept, one example, one trap.** Three examples of the same idea is a lecture.
4. **Use their language for the explanation, English for the code.**
5. **End with the next small thing they can build**, not a reading list.

The reference gives you the 7-day path per language: `kb/languages/<lang>.md`.

## The shape that works

```
What it is, in one sentence, in their terms.
Why it exists — the problem it solved.
A 10-line example they could run.
The trap everyone hits, and how to spot it.
What to build next.
```

## Per-level defaults

| Reader | Start with | Skip |
|---|---|---|
| Complete beginner | Variables, loops, one output | Pointers, concurrency, types |
| Knows another language | The differences, mapped to what they know | Basic syntax |
| Professional, new language | Idioms, error model, tooling, standard library | Tutorials |
| Reviewing a codebase | The domain, then the data model, then one vertical slice | Language basics |

## Traps

- Teaching syntax to someone who asked about design.
- Explaining the history when they asked how to use it.
- Five examples where one would do.
- Assuming English fluency for technical terms when they are writing in Hindi.
- Ending with "read the docs" instead of one thing to build.
