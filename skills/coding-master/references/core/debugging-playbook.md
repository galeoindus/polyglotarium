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
8. A worked example
9. What to record
10. When to stop

---

## 1. The method

```text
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

The step people skip is 2. "It crashes" is not a characterisation. "It crashes when the CSV has a quoted comma, on Windows only, from 1,000 rows up" is. Characterisation is where the answer usually becomes visible: the moment you can say "only when X", you have usually said where the bug is.

Two disciplines hold the method together:

- **One variable at a time.** If you change two things and it starts working, you have learned nothing and you will meet the bug again. If you change two things and it still fails, you have wasted a cycle.
- **Write the hypothesis down before testing it.** A hypothesis you only think is a hypothesis you will quietly revise to fit the result. One line in a scratch file: "H: the second row's trailing space makes the split produce an empty field."

The cost asymmetry is the reason to be strict: a wrong fix costs a deploy, a rollback, and the trust of whoever noticed the bug. Ten minutes of characterisation is cheap.

## 2. Shrink the failure

Every technique here is the same idea: halve the search space. A bug you can reproduce in a five-line script is fixed in minutes; the same bug inside a 200,000-line system takes days.

| Space | Technique |
|---|---|
| Input | Delta debugging — delete half the input, keep the half that still fails; repeat. Or start from the smallest input that reproduces. |
| Commits | `git bisect start; git bisect bad; git bisect good <sha>` then `git bisect run ./repro.sh` for a fully automatic hunt. |
| Code | Comment out / early-return half the function. Or bisect the call path: put a print at the midpoint. |
| Dependencies | Pin, then halve the version range. `npm ls`, `cargo tree`, `pipdeptree`, `mvn dependency:tree`. |
| Config | Copy the failing environment's config into a working one, one key at a time. |
| Layers | Is it the app, the library, the DB, the network, the OS, the clock? Test the layer below directly. |
| Data rows | Find the one record that triggers it; that record is the specification of the bug. |
| Time | Which deploy, which hour, which cron run? `git log --since`, the deploy log, the metric that moved first. |

If you cannot shrink it, you do not yet understand it, and any fix is a guess.

`git bisect` deserves the detail, because it is the highest-leverage tool in this file and most people use it by hand:

```bash
git bisect start
git bisect bad                     # current HEAD is broken
git bisect good v2.3.0             # this tag worked
# manual: run the repro, then `git bisect good` or `git bisect bad`, repeat

# automatic: the script exits 0 for good, non-zero for bad, 125 to skip
cat > /tmp/repro.sh <<'EOF'
#!/bin/sh
set -e
make -s build
./bin/convert fixtures/crlf.csv > /dev/null
EOF
chmod +x /tmp/repro.sh
git bisect run /tmp/repro.sh
git bisect reset
```

Rules for a bisect script: it must build from clean (a stale artefact gives a wrong answer), it must exit 125 for "cannot test this commit" rather than lying, and it must be deterministic — a flaky repro bisects to a random commit. For a bug in a dependency, bisect the dependency's repo against your failing test, not your own.

Delta debugging by hand, for a large input file:

```python
# Shrink a failing input: keep deleting half, keep whatever still fails.
def shrink(data, fails):
    n = len(data) // 2
    while n >= 1:
        i = 0
        while i < len(data):
            candidate = data[:i] + data[i + n:]
            if candidate and fails(candidate):
                data = candidate
            else:
                i += n
        n //= 2
    return data
# Real tools: `creduce` (C/C++), `shrinkray` (JS), `hypothesis`'s shrinking
# (automatic for property tests), `perses` (grammar-based, for structured input).
```

## 3. Get the observation you are missing

You are stuck because something you believe is false. Choose the cheapest way to find out which belief.

- **Print the values you assume.** Not the variable names — the values, at the boundary, with types: `print(f"{x!r} {type(x)}")`. `repr` matters: it shows the difference between `"1"` and `1`, between `" "` and `""`, and between `None` and `"None"`.
- **Assert the invariant.** If you believe the list is sorted, `assert xs == sorted(xs)`. A failing assert is a faster answer than an hour of reading. Put the assert where the invariant should first hold, not where it fails.
- **Log at the entry point**, not deep inside. Most "impossible" bugs are an input you did not know could arrive: a null from an upstream service, an empty body, a duplicate event, a retry.
- **Read the actual error.** The last line of a traceback is the symptom; the *first* `Caused by` is usually the cause. Read the whole chain before the first guess. In Python, distinguish "During handling of the above exception, another exception occurred" (an error inside the handler — the first one is the cause) from "The above exception was the direct cause" (`raise ... from e` — the second is the intended wrapper).
- **Check the version that is actually running**, not the one in the manifest:

```bash
pip show <pkg> | head -3
python3 -c "import x; print(x.__file__, getattr(x,'__version__','?'))"
npm ls <pkg>; node -p "require('<pkg>/package.json').version"
cargo tree -i <crate>
which -a python3 node java; readlink -f "$(which python3)"
```

- **Check the clock, the locale, the user, the cwd, the env.** `env | sort`, `date -u`, `date`, `locale`, `id`, `pwd`, `ulimit -a`. A surprising number of "bugs" are a different working directory.
- **Ask the machine, not the code.** `strace -f -e trace=file ./bin`, `lsof -p <pid>`, `ss -tpn`, `df -h`, `dmesg -T | tail -20` (OOM kills look exactly like random crashes; so do filesystem errors and driver faults).

The framing that helps when you are properly stuck: list the three things you are most sure of, then go and falsify the cheapest one. Certainty is where the bug is hiding.

## 4. Instruments, by category

| Instrument | Use for | Examples |
|---|---|---|
| Print / log | fastest, works everywhere, no setup | `eprintln!`, `console.log`, `logging`, `log/slog`, `fmt.Fprintf(os.Stderr, ...)` |
| Debugger | stepping, inspecting state, watchpoints | `gdb`, `lldb`, `pdb`/`debugpy`, `node --inspect`, `jdb`, `dotnet-dump`, `dlv` |
| Breakpoint on exception | catching the throw site instead of the catch site | `catch throw` (gdb), `pdb -c "b raise"`, IDE "break on exception" |
| Watchpoint | "who writes this memory" | `watch -l var` (lldb), `watch var` (gdb), `rwatch` |
| Conditional breakpoint | the failure needs the 4,000th iteration | `b foo.py:88 if order_id == 991` |
| Sanitizers | memory and UB defects that do not crash yet | `-fsanitize=address,undefined`, `-fsanitize=thread`, `-fsanitize=leak` |
| Valgrind | leaks, uninitialised reads (no rebuild needed) | `valgrind --leak-check=full --track-origins=yes ./bin` |
| Stack dump of a live process | deadlocks, hangs | `jstack`, `py-spy dump`, `dotnet-stack`, `gdb -p`, `eu-stack` |
| Syscall tracer | file/permission/network mysteries | `strace -f -e trace=file,network`, `dtruss`, `ltrace`, `opensnoop` |
| Network | TLS, DNS, proxies, timeouts | `curl -v`, `openssl s_client -connect host:443`, `dig +short`, `tcpdump -i any -n port 443`, `mitmproxy` |
| Profiler | slow, not broken | `perf record -g` + `perf report`, `py-spy record`, `pprof`, `async-profiler`, `0x` |
| Trace / span viewer | distributed, where did the 900 ms go | OpenTelemetry spans, Jaeger, Tempo, a `X-Request-Id` grep across logs |
| Time-travel | truly nondeterministic bugs | `rr record`/`rr replay`, `gdb` reverse execution, WinDbg TTD |
| Differential | "it worked before" | run old and new side by side, diff the outputs |
| Binary search over config | "it broke when we changed something" | `git bisect` on the config repo, or flip flags one at a time |

Two rules for instruments. Use the cheapest one that can answer the question — a print beats a debugger session, a debugger beats an hour of reading. And prefer an instrument that produces a file you can diff over one that produces a screen you have to watch.

What each output looks like, since recognising it saves the setup time:

- `strace -f -e trace=file ./bin` prints one line per syscall: `openat(AT_FDCWD, "/etc/app.conf", O_RDONLY) = -1 ENOENT (No such file or directory)`. The failing call is the one with a negative return; the `ENOENT` names what it wanted.
- `perf record -g ./bin; perf report` gives a call-graph tree with percentages per frame. The leaf with the highest self-percentage is the hot function.
- `py-spy record -o profile.svg --pid <pid>` writes a flame graph you can open in a browser; the widest box is the hot path.
- `curl -v` prints the request line, every header, the TLS handshake summary, and the response headers, in that order. `*` lines are curl's own diagnostics, `>` is the request, `<` is the response.
- `ss -tpn` prints one line per socket: state (`ESTAB`, `SYN-SENT`, `TIME-WAIT`), local and peer address, and the owning process. A hundred `SYN-SENT` lines is a downstream that is not answering.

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
| Ordering assumption | output differs between runs, tests pass in isolation | sort explicitly; check map/dict iteration |
| Silent swallow | no error, wrong data | grep for empty catch; log at the boundary |
| Startup vs steady state | fails on the first request after deploy | check initialisation order, lazy singletons |
| Volume threshold | fine to 10k rows, dies at 500k | look for O(n²), N+1, an unbounded list |

The 330-minute tell is worth memorising: 330 minutes is 5:30, the IST offset, and it means a timestamp was interpreted as UTC when it was local (or the reverse). Similarly 60 minutes is a DST transition and 30 minutes is India's pre-1955 offset or a half-hour zone such as Adelaide/Kathmandu (45 min).

## 6. Environment and "works on my machine"

Diff these, in this order. Most cross-environment bugs are in the first four.

1. **Language/runtime version** (`python --version`, `node -v`, `java -version`, `rustc --version`).
2. **Resolved dependency versions** — not the declared range, the resolved one.
3. **Environment variables** — `env | sort` on both sides, especially `PATH`, `LANG`, `TZ`, proxy vars, and anything with a key in the name.
4. **Filesystem** — case sensitivity, path separators, permissions, mounted volumes, line endings (`file`, `git config core.autocrlf`).
5. **Locale and timezone** — sorting order, decimal separator, date format, `LANG=C` in CI is a classic.
6. **Network and DNS** — egress blocked in CI, IPv6-only, proxy required, a hosts-file entry.
7. **Resource limits** — memory cap, `ulimit -n`, container CPU quota (this is why "it's slow in Docker").
8. **Concurrency** — number of cores changes thread pool size, which changes race probability.

A single command that captures most of it:

```bash
{ uname -a; id; pwd; date; locale; ulimit -a; env | sort; } > /tmp/env-$(hostname).txt
python3 --version; node -v 2>/dev/null; java -version 2>&1 | head -1
```

Then `diff /tmp/env-prod.txt /tmp/env-local.txt`. Read the diff; do not read the two files.

Reproduce in the *target* environment, not yours. A fix verified only on your machine is a hypothesis. `docker run --rm -it -v "$PWD:/w" -w /w <prod-image> sh` is the cheapest faithful reproduction, and it takes a minute to set up.

## 7. Heisenbugs, timing and nondeterminism

A bug that vanishes under observation is telling you it is about timing, order, or shared state. It is not taunting you; it is narrowing the hypothesis for free.

- **Loop it.** `for i in $(seq 1000); do ./bin || break; done`. Failure rate is information: 1 in 1,000 suggests a race, 1 in 3 suggests state carried between runs.
- **Add load.** `stress-ng --cpu 8`, parallel runs, `--workers 32`. Races need contention.
- **Make it slower on purpose.** Add a sleep in one thread. If it now fails reliably, you have found an ordering dependency, and the fix is a synchronisation point.
- **Make it faster on purpose.** Remove logging. If it stops failing, the bug is a timing window that logging widened — the bug is still there.
- **Freeze time and randomness.** Inject a clock, seed the RNG, pin the hash seed (`PYTHONHASHSEED=0`), disable map iteration randomness, set `TZ=UTC`.
- **Record and replay.** `rr` for native code, a recorded HTTP fixture for network (`vcrpy`, `nock`), a captured DB snapshot for state.
- **Check the tooling assumption.** Optimised builds reorder and inline; a bug that only appears with `-O2` is undefined behaviour, not a compiler bug. The same goes for a bug that only appears without a debugger attached: the debugger changes timing.
- **Read the timestamps.** Interleaved logs with monotonic timestamps usually show the order directly. Use `ts` from moreutils, or log `time.monotonic_ns()`.
- **Bisect the schedule.** Insert a barrier or a `sleep(0)` between two lines. If the failure moves, you have found the pair of operations that must be atomic together.

The commonest true cause of a heisenbug is an uninitialised read (garbage is often zero, and the debugger zeroes more) or a race whose window a debugger closes. Both are found by sanitizers, not by staring.

## 8. A worked example

A nightly batch job fails about twice a week with `UnicodeDecodeError: 'utf-8' codec can't decode byte 0x92 in position 4417`. Rerunning it succeeds. Nobody has changed anything.

```text
1  Reproduce      Cannot, on demand. The input file is regenerated each night.
2  Characterise   Fails only on nights when the upstream export includes a
                  customer name with an apostrophe from the legacy CRM.
                  Rerun succeeds because the second export has been re-encoded.
3  Localise       The byte is 0x92: a Windows-1252 right single quote, in a file
                  the job opens as UTF-8.
4  Hypothesise    "The upstream export writes cp1252 when a name contains a
                  character outside ASCII, and the job assumes UTF-8."
5  Predict        Reading the same file with encoding='cp1252' will succeed;
                  re-encoding to UTF-8 will make the current code pass.
6  Test           `python3 -c "open('bad.csv','rb').read()[4410:4430]"` -> shows
                  b'...O\x92Brien...'. Confirmed: cp1252, not a corruption.
7  Fix            Decode with an explicit fallback chain, and fail loudly with
                  the row number and the offending bytes. Do not use
                  errors='ignore' -- that silently deletes customer names.
8  Prove          A test with a cp1252 fixture, plus the original file as a
                  regression case in the test data.
9  Record         "Upstream exports cp1252 for non-ASCII names; decode with
                  utf-8-sig then cp1252; the export team has been asked to fix
                  it (ticket OPS-4412)."
```

What made this fast was step 2, not step 6. The byte value was always going to name the encoding; the hard part was knowing that the trigger was a name with a typographic apostrophe from one legacy system, which turned a random failure into a reproducible one. Two candidate "fixes" that would have been wrong: `errors='replace'` (silent data loss in a customer report), and a `try/except` around the whole read (hides the row). Both would have made the symptom disappear and the data wrong.

## 9. What to record

When you close a bug, write these five things where the next person will look — the ticket, or a comment at the fix site:

- **The trigger**, in the form "happens when X". Not the symptom.
- **The mechanism**, one sentence: "cp1252 bytes decoded as UTF-8".
- **The discriminating observation** that confirmed it, so the next person knows what evidence looks like for this class.
- **What you eliminated**, so the same ground is not covered twice.
- **The test that would have caught it**, linked. If there is no such test, that is the actual finding.

For anything intermittent, add the reproduction parameters (concurrency, duration, data shape) and the observed failure rate. An intermittent bug with a known rate is a manageable bug; without one it is folklore.

## 10. When to stop

Stop and hand back when any of these is true:

- Two fixes have failed for the same symptom. The model of the bug is wrong; more attempts from the same model will also fail. Go back to step 2.
- You cannot reproduce, and the missing observation is only available from the user's environment. Ask for it specifically — "run this and paste the output" with a one-line command — rather than guessing.
- The cause is outside the code (a service quota, a certificate, a missing credential, a network block). Say so, show the exact error, and name what to change. Do not change code to work around an infrastructure fact; the workaround outlives the cause.
- The fix would require redesigning something the user did not ask to redesign. Propose it with the evidence, do not do it silently.
- You are past the point where the bug costs more than it does. A cosmetic defect in a path that runs twice a year can be documented and left.

In the hand-back, state: what you eliminated (with the evidence), your best remaining hypothesis, and the single observation that would confirm or kill it. That is a good outcome, not a failure. The bad outcome is a silent workaround that makes the next occurrence harder to see.
