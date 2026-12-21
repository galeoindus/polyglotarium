# Debugging Playbook

The universal method, independent of language. Language-specific mechanics (how to attach a debugger, how to read *that* stack trace) live in `../languages/<lang>.md`.

## Contents
1. The method
2. Shrink the failure
3. Get the observation you are missing
4. Instruments, by category
5. Bug families and their tells
6. Environment and "works on my machine"
7. Heisenbugs, timing and nondeterminism
8. When to stop

---

## 1. The method

```
1  Reproduce      exact case, exact command, exact environment
2  Characterise   when it happens / when it does not
3  Localise       smallest failing unit (file, function, line, input)
4  Hypothesise    one sentence naming the mechanism
5  Predict        what the discriminating test will show
6  Test           cheapest test that separates hypothesis from rivals
7  Fix            the cause, and every sibling of that cause
8  Prove          the original case now passes; nothing else broke
9  Record         one line on what the cause was, for the next person
```

The step people skip is 2. "It crashes" is not a characterisation. "It crashes when the CSV has a quoted comma, on Windows only, from 1,000 rows up" is. Characterisation is where the answer usually becomes visible.

## 2. Shrink the failure

Every technique here is the same idea: halve the search space.

| Space | Technique |
|---|---|
| Input | Delta debugging — delete half the input, keep the half that still fails; repeat. Or start from the smallest input that reproduces. |
| Commits | `git bisect start; git bisect bad; git bisect good <sha>` then `git bisect run ./repro.sh` for a fully automatic hunt. |
| Code | Comment out / early-return half the function. Or bisect the call path: put a print at the midpoint. |
| Dependencies | Pin, then halve the version range. `npm ls`, `cargo tree`, `pipdeptree`, `mvn dependency:tree`. |
| Config | Copy the failing environment's config into a working one, one key at a time. |
| Layers | Is it the app, the library, the DB, the network, the OS, the clock? Test the layer below directly. |
| Data rows | Find the one record that triggers it; that record is the specification of the bug. |

If you cannot shrink it, you do not yet understand it, and any fix is a guess.

## 3. Get the observation you are missing

You are stuck because something you believe is false. Choose the cheapest way to find out which belief.

- **Print the values you assume.** Not the variable names — the values, at the boundary, with types: `print(f"{x!r} {type(x)}")`.
- **Assert the invariant.** If you believe the list is sorted, `assert xs == sorted(xs)`. A failing assert is a faster answer than an hour of reading.
- **Log at the entry point**, not deep inside. Most "impossible" bugs are an input you did not know could arrive.
- **Read the actual error.** The last line of a traceback is the symptom; the *first* `Caused by` is usually the cause. Read the whole chain before the first guess.
- **Check the version that is actually running**, not the one in the manifest: `pip show`, `npm ls <pkg>`, `cargo tree -i <crate>`, `python -c "import x; print(x.__file__, x.__version__)"`, `which -a python`.
- **Check the clock, the locale, the user, the cwd, the env.** `env | sort`, `date`, `locale`, `id`, `pwd`.
- **Ask the machine, not the code.** `strace -f -e trace=file ./bin`, `lsof -p <pid>`, `ss -tpn`, `df -h`, `dmesg | tail` (OOM kills look exactly like random crashes).

## 4. Instruments, by category

| Instrument | Use for | Examples |
|---|---|---|
| Print / log | fastest, works everywhere, no setup | `eprintln!`, `console.log`, `logging`, `log/slog` |
| Debugger | stepping, inspecting state, watchpoints | `gdb`, `lldb`, `pdb`/`debugpy`, `node --inspect`, `jdb`, `dotnet-dump` |
| Breakpoint on exception | catching the throw site instead of the catch site | `catch throw` (gdb), `pdb -c "b raise"`, IDE "break on exception" |
| Watchpoint | "who writes this memory" | `watch -l var` (lldb), `watch var` (gdb) |
| Sanitizers | memory and UB defects that do not crash yet | `-fsanitize=address,undefined`, `-fsanitize=thread`, `-fsanitize=leak` |
| Valgrind | leaks, uninitialised reads (no rebuild needed) | `valgrind --leak-check=full ./bin` |
| Stack dump of a live process | deadlocks, hangs | `jstack`, `py-spy dump`, `dotnet-stack`, `gdb -p`, `rust-gdb` |
| Syscall tracer | file/permission/network mysteries | `strace -f`, `dtruss`, `ltrace` |
| Network | TLS, DNS, proxies, timeouts | `curl -v`, `openssl s_client`, `dig`, `tcpdump`, `mitmproxy` |
| Profiler | slow, not broken | `perf`, `py-spy`, `pprof`, `async-profiler`, `0x` |
| Time-travel | truly nondeterministic bugs | `rr record`/`rr replay`, `gdb` reverse execution |
| Differential | "it worked before" | run old and new side by side, diff the outputs |

## 5. Bug families and their tells

| Family | Tell | First move |
|---|---|---|
| Off-by-one | works for n, breaks at 0 / 1 / last / empty | test the four boundary inputs |
| Null / undefined | "cannot read property", "NoneType", NPE at a call site | find who was supposed to provide the value |
| Aliasing / mutation | one object changes when another is modified | print `id()`/addresses, look for shared references |
| Race | fails 1 in 50, disappears under the debugger, depends on load | stress it (loop 1000×), enable thread sanitizer, add logging with timestamps |
| Deadlock | hangs forever, no CPU use | take a stack dump of every thread, look for the lock cycle |
| Resource leak | slow degradation, "too many open files" | `lsof`, `pprof`, heap snapshots over time |
| Encoding | mojibake, truncation mid-character, "invalid byte sequence" | print bytes, not strings |
| Timezone / DST | wrong by exactly 30/60/330 minutes, or only near midnight | print the raw timestamp and the offset |
| Float | comparison fails, money off by 0.01 | compare with tolerance, use decimal for money |
| Overflow | wrong sign, wraps to a huge number | check types and sizes; enable UB sanitizer |
| Cache / stale state | first request OK, second wrong | clear it; check TTLs and key construction |
| Config / env | works locally, fails in CI/prod | diff the environments |
| Dependency drift | worked last month, nothing changed in the repo | check lockfile and resolved versions |
| Contract mismatch | 400/422 from an API you think you call correctly | log the exact request body and headers |

## 6. Environment and "works on my machine"

Diff these, in this order. Most cross-environment bugs are in the first four.

1. **Language/runtime version** (`python --version`, `node -v`, `java -version`, `rustc --version`).
2. **Resolved dependency versions** — not the declared range, the resolved one.
3. **Environment variables** — `env | sort` on both sides, especially `PATH`, `LANG`, `TZ`, proxy vars, and anything with a key in the name.
4. **Filesystem** — case sensitivity, path separators, permissions, mounted volumes, line endings (`file`, `git config core.autocrlf`).
5. **Locale and timezone** — sorting order, decimal separator, date format, `LANG=C` in CI is a classic.
6. **Network and DNS** — egress blocked in CI, IPv6-only, proxy required.
7. **Resource limits** — memory cap, ulimit, container CPU quota (this is why "it's slow in Docker").
8. **Concurrency** — number of cores changes thread pool size, which changes race probability.

Reproduce in the *target* environment, not yours. A fix verified only on your machine is a hypothesis.

## 7. Heisenbugs, timing and nondeterminism

A bug that vanishes under observation is telling you it is about timing, order, or shared state.

- **Loop it.** `for i in $(seq 1000); do ./bin || break; done`. Failure rate is information.
- **Add load.** `stress-ng`, parallel runs, `--workers 32`. Races need contention.
- **Make it slower on purpose.** Add a sleep in one thread. If it now fails reliably, you have found an ordering dependency.
- **Freeze time and randomness.** Inject a clock, seed the RNG, pin the hash seed (`PYTHONHASHSEED=0`), disable map iteration randomness.
- **Record and replay.** `rr` for native code, a recorded HTTP fixture for network, a captured DB snapshot for state.
- **Check the tooling assumption.** Optimised builds reorder and inline; a bug that only appears with `-O2` is undefined behaviour, not a compiler bug.
- **Read the timestamps.** Interleaved logs with monotonic timestamps usually show the order directly.

## 8. When to stop

Stop and hand back when any of these is true:

- Two fixes have failed for the same symptom.
- You cannot reproduce, and the missing observation is only available from the user's environment.
- The cause is outside the code (a service quota, a certificate, a missing credential, a network block). Say so, show the exact error, and name what to change — do not change code to work around an infrastructure fact.
- The fix would require redesigning something the user did not ask to redesign. Propose it, do not do it silently.

In the hand-back, state: what you eliminated (with the evidence), your best remaining hypothesis, and the single observation that would confirm or kill it. That is a good outcome, not a failure.
