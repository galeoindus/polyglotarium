// cm-triage — classify a pasted error or log into a category, extract the
// file:line references, and print the next diagnostic commands.
// Std-only Rust. Build: cargo build --release
//
// Usage:
//   cm-triage <error-file>
//   some-command 2>&1 | cm-triage -
//
// This is a heuristic front-end to references/core/error-message-decoder.md and
// references/core/debugging-playbook.md. It narrows the search; it does not
// replace reading the message.

use std::env;
use std::fs;
use std::io::{self, Read};
use std::process;

struct Category {
    name: &'static str,
    signals: &'static [&'static str],
    next: &'static [&'static str],
    why: &'static str,
}

const CATEGORIES: &[Category] = &[
    Category {
        name: "dependency / resolution",
        signals: &[
            "could not resolve", "no matching version", "unable to find package",
            "cannot find module", "modulenotfound", "package not found",
            "missing go.sum", "failed to select a version", "e1101", "nu1101",
            "could not find a version that satisfies", "peer dependency",
            "erl_pkg", "unable to satisfy",
        ],
        next: &[
            "Check the lockfile is committed and consistent with the manifest.",
            "Clean install from the lockfile (npm ci / pip install -r / cargo build --locked).",
            "Check registry reachability and proxy env vars (HTTP_PROXY, HTTPS_PROXY, NO_PROXY).",
            "Look for duplicate versions: pipdeptree / npm ls <pkg> / cargo tree -d / mvn dependency:tree.",
        ],
        why: "The code was never compiled, so the code is not the suspect yet.",
    },
    Category {
        name: "toolchain / version mismatch",
        signals: &[
            "unsupported class file", "unsupportedclassversion", "syntaxerror: invalid syntax",
            "requires python", "engine \"node\"", "this version of the jvm",
            "error: package requires", "msb3644", "target framework",
            "no such file or directory: 'cc'", "linker 'cc' not found", "gcc: not found",
        ],
        next: &[
            "Print the real versions: python --version / node -v / java -version / rustc --version / go version.",
            "Read the project's pin (.nvmrc, .python-version, rust-toolchain.toml, global.json, engines).",
            "Switch to the pinned toolchain, then rebuild from clean.",
        ],
        why: "A version mismatch explains an enormous share of 'works on my machine'.",
    },
    Category {
        name: "compile / type error",
        signals: &[
            "error[E0", "typeerror", "cannot find name", "is not assignable",
            "expected", "undefined reference", "undeclared", "no overload matches",
            "cannot borrow", "does not live long enough", "incompatible types",
            "invalid operation", "cannot use", "unresolved reference",
        ],
        next: &[
            "Read the FIRST error only — the rest are usually cascade.",
            "Open the file and line named in the first error, not the last.",
            "For linker errors, the first undefined symbol is the cause (missing -l or a missing source).",
            "Check the types on both sides of the failing expression before changing anything.",
        ],
        why: "The compiler already localised it; the work is reading, not searching.",
    },
    Category {
        name: "runtime: null / undefined",
        signals: &[
            "nullpointerexception", "nonetype", "cannot read propert", "undefined is not",
            "nil pointer", "null reference", "attempt to index a nil", "is not a function",
            "undefined method", "no method", "unexpectedly found nil",
        ],
        next: &[
            "Find who was supposed to provide the value, not the line that dereferenced it.",
            "Print the value at the boundary where it enters the program.",
            "Add an explicit absence check in the producer, not a default in the consumer.",
        ],
        why: "The crash is at the use site; the defect is at the source.",
    },
    Category {
        name: "runtime: memory / bounds",
        signals: &[
            "segmentation fault", "sigsegv", "out of memory", "outofmemory", "heap",
            "index out of range", "indexerror", "buffer overflow", "stack smashing",
            "use after free", "double free", "invalid pointer", "killed",
            "addresssanitizer", "undefinedbehaviorsanitizer",
        ],
        next: &[
            "Rebuild with -g -fsanitize=address,undefined (or run under valgrind) and reproduce.",
            "For 'Killed' with no message, check dmesg | tail — that is the OOM killer.",
            "Check the allocation size arithmetic for an overflow before blaming the allocation.",
        ],
        why: "Memory defects are usually silent until a sanitizer names the site.",
    },
    Category {
        name: "concurrency",
        signals: &[
            "deadlock", "data race", "race detected", "concurrent modification",
            "all goroutines are asleep", "threadsanitizer", "database is locked",
            "concurrent map writes", "lock wait timeout", "deadlock detected",
        ],
        next: &[
            "Dump every thread/goroutine: jstack, py-spy dump, dotnet-stack, kill -QUIT (Go), gdb -p.",
            "Look for two parties each waiting on what the other holds — that is the ordering bug.",
            "Stress it (1000 iterations, 8+ workers) so the failure rate is measurable.",
        ],
        why: "Concurrency bugs need a stack of every participant, not just the reporter.",
    },
    Category {
        name: "network / timeout / permission",
        signals: &[
            "econnrefused", "etimedout", "timeout", "connection reset", "certificate",
            "ssl", "tls", "permission denied", "eacces", "403", "401", "502", "503",
            "too many connections", "getaddrinfo", "proxy",
        ],
        next: &[
            "Identify WHICH timeout fired (connect, read, pool, gateway) by setting each explicitly.",
            "Test the hop directly: curl -v, openssl s_client, dig, ss -tpn.",
            "Check credentials and scopes before changing code — an expired token is not a bug.",
        ],
        why: "This class is usually outside the code; changing code hides it instead of fixing it.",
    },
    Category {
        name: "test failure",
        signals: &[
            "assertionerror", "assertion failed", "expected", "tests failed",
            "failures:", "1 failing", "test failed", "pytest", "jest", "rspec",
        ],
        next: &[
            "Run only the failing test with maximum verbosity (-vvv / --testdox / --nocapture).",
            "Reproduce the assertion's inputs by hand; print them from inside the test.",
            "Check whether the test or the code is wrong — read the intent in the test name.",
        ],
        why: "A failing test is the cheapest possible bug report: it already has an input.",
    },
    Category {
        name: "configuration / environment",
        signals: &[
            "environment variable", "not set", "missing required", "invalid configuration",
            "no such file or directory", "enoent", "cannot open file", "config",
            "yaml", "parse error", "unexpected token '<'",
        ],
        next: &[
            "Diff the environment: env | sort on both sides, especially PATH, LANG, TZ, proxy vars.",
            "Check the working directory — most 'no such file' errors are a relative path from the wrong cwd.",
            "Validate the config file against the schema the app expects.",
        ],
        why: "Configuration defects look like code defects and are fixed in a different file.",
    },
];

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.is_empty() || args[0] == "-h" || args[0] == "--help" {
        println!("usage: cm-triage <error-file|->");
        return;
    }
    let input = &args[0];
    let text = if input == "-" {
        let mut buf = String::new();
        if let Err(e) = io::stdin().read_to_string(&mut buf) {
            eprintln!("cm-triage: cannot read stdin: {}", e);
            process::exit(1);
        }
        buf
    } else {
        match fs::read_to_string(input) {
            Ok(t) => t,
            Err(e) => {
                eprintln!("cm-triage: cannot read {}: {}", input, e);
                process::exit(1);
            }
        }
    };

    if text.trim().is_empty() {
        eprintln!("cm-triage: input is empty");
        process::exit(1);
    }

    let lower = text.to_lowercase();
    let mut scored: Vec<(usize, &Category)> = Vec::new();
    for cat in CATEGORIES {
        let mut score = 0usize;
        for &signal in cat.signals {
            if lower.contains(signal) {
                score += 1;
            }
        }
        if score > 0 {
            scored.push((score, cat));
        }
    }
    scored.sort_by(|a, b| b.0.cmp(&a.0));

    // Extract file:line references — the single most useful extraction.
    let mut refs: Vec<String> = Vec::new();
    for line in text.lines() {
        let tokens: Vec<&str> = line.split(|c: char| c.is_whitespace() || c == '(' || c == ')' || c == ',' || c == '[' || c == ']').collect();
        for tok in tokens {
            if tok.len() < 4 || tok.len() > 200 {
                continue;
            }
            if let Some(colon) = tok.rfind(':') {
                let (path, num) = tok.split_at(colon);
                let digits = &num[1..];
                if !digits.is_empty()
                    && digits.chars().all(|c| c.is_ascii_digit())
                    && (path.contains('.') || path.contains('/'))
                    && !path.starts_with("http")
                {
                    let entry = format!("{}:{}", path, digits);
                    if !refs.contains(&entry) && refs.len() < 25 {
                        refs.push(entry);
                    }
                }
            }
        }
        // Python tracebacks read: File "src/app.py", line 12
        if let Some(idx) = line.find(", line ") {
            let after = &line[idx + 7..];
            let digits: String = after.chars().take_while(|c| c.is_ascii_digit()).collect();
            if !digits.is_empty() {
                if let Some(close) = line[..idx].rfind('"') {
                    if let Some(open) = line[..close].rfind('"') {
                        let path = &line[open + 1..close];
                        if !path.is_empty() {
                            let entry = format!("{}:{}", path, digits);
                            if !refs.contains(&entry) && refs.len() < 25 {
                                refs.push(entry);
                            }
                        }
                    }
                }
            }
        }
    }

    println!("# Error triage");
    println!();
    let first_line = text
        .lines()
        .find(|l| !l.trim().is_empty())
        .unwrap_or("")
        .trim();
    println!("**First line:** `{}`", first_line.chars().take(300).collect::<String>());
    println!();

    if scored.is_empty() {
        println!("**Category:** unrecognised — fall back to the method, not a guess.");
        println!();
        println!("1. Reproduce the exact case; capture the full error text.");
        println!("2. Shrink it to the smallest input that still fails.");
        println!("3. Print the values you assume are true, at the boundary.");
        println!("4. Read references/core/debugging-playbook.md section 3.");
    } else {
        println!("**Category:** {}", scored[0].1.name);
        println!();
        println!("_{}_", scored[0].1.why);
        println!();
        println!("## Next commands");
        println!();
        for (idx, step) in scored[0].1.next.iter().enumerate() {
            println!("{}. {}", idx + 1, step);
        }
        if scored.len() > 1 {
            println!();
            println!("Also possible: ");
            for (score, cat) in scored.iter().skip(1).take(3) {
                println!("- {} ({} signals matched)", cat.name, score);
            }
        }
    }

    println!();
    println!("## File references found");
    println!();
    if refs.is_empty() {
        println!("_none — the message carries no file:line, so reproduce it first_");
    } else {
        for r in &refs {
            println!("- `{}`", r);
        }
        println!();
        println!("Start at the first reference in YOUR code, not the framework's.");
    }

    println!();
    println!("## Signals");
    println!();
    for (score, cat) in scored.iter().take(3) {
        let mut hits: Vec<&str> = Vec::new();
        for &signal in cat.signals {
            if lower.contains(signal) {
                hits.push(signal);
            }
        }
        println!("- {} ({}): {}", cat.name, score, hits.join(", "));
    }
}
