// cm-scan — repository census, entry points and defect-smell scan.
// Std-only Rust. Build: cargo build --release
//
// Usage:
//   cm-scan <path> [--format md|json] [--rules <defects.tsv>] [--top N]
//
// Output: languages by file/line count, entry-point candidates, TODO/FIXME
// markers, and matches against the shared defect rule file.

use std::collections::BTreeMap;
use std::env;
use std::fs;
use std::path::{Path, PathBuf};
use std::process;

const SKIP_DIRS: [&str; 13] = [
    ".git", "node_modules", "target", "dist", "build", ".venv", "venv",
    "__pycache__", ".idea", ".gradle", "vendor", ".next", ".tox",
];

struct Rule {
    lang: String,
    severity: String,
    pattern: String,
    hint: String,
}

struct Finding {
    file: String,
    line: usize,
    severity: String,
    pattern: String,
    hint: String,
    text: String,
}

fn ext_of(path: &Path) -> String {
    match path.extension() {
        Some(e) => e.to_string_lossy().to_lowercase(),
        None => String::new(),
    }
}

fn language_for(ext: &str) -> Option<&'static str> {
    match ext {
        "rs" => Some("Rust"),
        "py" | "pyi" => Some("Python"),
        "js" | "mjs" | "cjs" | "jsx" => Some("JavaScript"),
        "ts" | "tsx" => Some("TypeScript"),
        "java" => Some("Java"),
        "kt" | "kts" => Some("Kotlin"),
        "scala" => Some("Scala"),
        "groovy" => Some("Groovy"),
        "c" | "h" => Some("C"),
        "cc" | "cpp" | "cxx" | "hpp" | "hh" | "hxx" => Some("C++"),
        "cs" => Some("C#"),
        "fs" => Some("F#"),
        "vb" => Some("VB.NET"),
        "go" => Some("Go"),
        "swift" => Some("Swift"),
        "m" | "mm" => Some("Objective-C"),
        "rb" => Some("Ruby"),
        "php" => Some("PHP"),
        "pl" | "pm" => Some("Perl"),
        "lua" => Some("Lua"),
        "sh" | "bash" | "zsh" => Some("Shell"),
        "ps1" | "psm1" => Some("PowerShell"),
        "sql" => Some("SQL"),
        "r" | "rmd" => Some("R"),
        "jl" => Some("Julia"),
        "mlx" => Some("MATLAB"),
        "dart" => Some("Dart"),
        "ex" | "exs" => Some("Elixir"),
        "erl" | "hrl" => Some("Erlang"),
        "hs" => Some("Haskell"),
        "ml" | "mli" => Some("OCaml"),
        "clj" | "cljs" => Some("Clojure"),
        "lisp" | "el" | "scm" | "rkt" => Some("Lisp"),
        "elm" => Some("Elm"),
        "zig" => Some("Zig"),
        "nim" => Some("Nim"),
        "cr" => Some("Crystal"),
        "f" | "f90" | "f95" | "f03" => Some("Fortran"),
        "cob" | "cbl" => Some("COBOL"),
        "sol" => Some("Solidity"),
        "v" | "sv" | "vhd" | "vhdl" => Some("HDL"),
        "cu" | "cl" => Some("CUDA/OpenCL"),
        "s" | "asm" => Some("Assembly"),
        "tcl" => Some("Tcl"),
        "awk" => Some("AWK"),
        "html" | "htm" => Some("HTML"),
        "css" | "scss" | "sass" => Some("CSS"),
        "json" | "yaml" | "yml" | "toml" | "ini" => Some("Config"),
        "md" | "rst" => Some("Docs"),
        _ => None,
    }
}

fn is_entry_point(name: &str) -> bool {
    matches!(
        name,
        "main.rs" | "lib.rs" | "main.py" | "__main__.py" | "app.py" | "manage.py"
            | "main.go" | "main.c" | "main.cpp" | "main.cc" | "main.java" | "Main.java"
            | "index.js" | "index.ts" | "server.js" | "server.ts" | "app.js" | "app.ts"
            | "Program.cs" | "Startup.cs" | "main.kt" | "App.swift" | "main.swift"
            | "index.php" | "main.rb" | "config.ru" | "mix.exs" | "main.dart"
            | "main.zig" | "main.nim" | "main.ex" | "main.exs"
    )
}

fn collect_files(root: &Path, out: &mut Vec<PathBuf>) {
    let mut stack: Vec<PathBuf> = vec![root.to_path_buf()];
    while let Some(dir) = stack.pop() {
        let entries = match fs::read_dir(&dir) {
            Ok(e) => e,
            Err(_) => continue,
        };
        for entry in entries {
            let entry = match entry {
                Ok(e) => e,
                Err(_) => continue,
            };
            let path = entry.path();
            let name = entry.file_name().to_string_lossy().to_string();
            let ft = match entry.file_type() {
                Ok(t) => t,
                Err(_) => continue,
            };
            if ft.is_dir() {
                if SKIP_DIRS.contains(&name.as_str()) {
                    continue;
                }
                stack.push(path);
            } else if ft.is_file() {
                out.push(path);
            }
        }
    }
}

fn load_rules(path: &Path) -> Vec<Rule> {
    let text = match fs::read_to_string(path) {
        Ok(t) => t,
        Err(e) => {
            eprintln!("cm-scan: cannot read rules file {}: {}", path.display(), e);
            process::exit(2);
        }
    };
    let mut rules: Vec<Rule> = Vec::new();
    for raw in text.lines() {
        let line = raw.trim_end();
        if line.trim().is_empty() || line.trim_start().starts_with('#') {
            continue;
        }
        let parts: Vec<&str> = line.split('\t').collect();
        if parts.len() < 4 {
            continue;
        }
        rules.push(Rule {
            lang: parts[0].trim().to_string(),
            severity: parts[1].trim().to_string(),
            pattern: parts[2].to_string(),
            hint: parts[3].trim().to_string(),
        });
    }
    rules
}

fn default_rules_path() -> PathBuf {
    // <exe dir>/../../rules/defects.tsv, with a fallback to ./rules/defects.tsv
    if let Ok(exe) = env::current_exe() {
        let mut p = exe.clone();
        for _ in 0..4 {
            p = match p.parent() {
                Some(parent) => parent.to_path_buf(),
                None => break,
            };
            let candidate = p.join("rules").join("defects.tsv");
            if candidate.is_file() {
                return candidate;
            }
        }
    }
    PathBuf::from("rules/defects.tsv")
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.is_empty() || args[0] == "-h" || args[0] == "--help" {
        println!("usage: cm-scan <path> [--format md|json] [--rules <file>] [--top N]");
        return;
    }
    let root = PathBuf::from(&args[0]);
    if !root.exists() {
        eprintln!("cm-scan: no such path: {}", root.display());
        process::exit(1);
    }

    let mut format = String::from("md");
    let mut rules_path = default_rules_path();
    let mut top: usize = 15;

    let mut i = 1;
    while i < args.len() {
        match args[i].as_str() {
            "--format" => {
                i += 1;
                if i < args.len() {
                    format = args[i].clone();
                }
            }
            "--rules" => {
                i += 1;
                if i < args.len() {
                    rules_path = PathBuf::from(&args[i]);
                }
            }
            "--top" => {
                i += 1;
                if i < args.len() {
                    top = args[i].parse::<usize>().unwrap_or(15);
                }
            }
            other => eprintln!("cm-scan: ignoring unknown argument {}", other),
        }
        i += 1;
    }

    let rules = if rules_path.is_file() {
        load_rules(&rules_path)
    } else {
        eprintln!(
            "cm-scan: rules file not found at {} — continuing without smell rules",
            rules_path.display()
        );
        Vec::new()
    };

    let mut files: Vec<PathBuf> = Vec::new();
    collect_files(&root, &mut files);

    let mut lang_files: BTreeMap<String, usize> = BTreeMap::new();
    let mut lang_lines: BTreeMap<String, usize> = BTreeMap::new();
    let mut entry_points: Vec<String> = Vec::new();
    let mut manifests: Vec<String> = Vec::new();
    let mut markers: BTreeMap<String, usize> = BTreeMap::new();
    let mut findings: Vec<Finding> = Vec::new();
    let mut total_lines: usize = 0;

    let manifest_names = [
        "package.json", "Cargo.toml", "pom.xml", "build.gradle", "build.gradle.kts",
        "go.mod", "pyproject.toml", "requirements.txt", "setup.py", "composer.json",
        "Gemfile", "mix.exs", "pubspec.yaml", "Package.swift", "CMakeLists.txt",
        "Makefile", "build.zig", "build.sbt", "deno.json", "docker-compose.yml",
        "Dockerfile", "*.csproj", "*.sln", "go.sum", "Cargo.lock", "package-lock.json",
    ];

    for path in &files {
        let name = match path.file_name() {
            Some(n) => n.to_string_lossy().to_string(),
            None => continue,
        };
        let rel = path
            .strip_prefix(&root)
            .unwrap_or(path)
            .to_string_lossy()
            .to_string();

        if manifest_names.contains(&name.as_str()) || name.ends_with(".csproj") || name.ends_with(".sln") {
            manifests.push(rel.clone());
        }
        if is_entry_point(&name) {
            entry_points.push(rel.clone());
        }

        let ext = ext_of(path);
        let lang = match language_for(&ext) {
            Some(l) => l.to_string(),
            None => continue,
        };

        let bytes = match fs::read(path) {
            Ok(b) => b,
            Err(_) => continue,
        };
        // Skip binary files (a NUL in the first 2 KB is a reliable enough tell).
        let head = if bytes.len() > 2048 { &bytes[..2048] } else { &bytes[..] };
        if head.contains(&0u8) {
            continue;
        }
        let text = String::from_utf8_lossy(&bytes).to_string();
        let mut line_count = 0usize;
        for (idx, line) in text.lines().enumerate() {
            line_count += 1;
            for marker in ["TODO", "FIXME", "HACK", "XXX", "BUG"] {
                if line.contains(marker) {
                    *markers.entry(marker.to_string()).or_insert(0) += 1;
                }
            }
            for rule in &rules {
                if rule.lang != "*" && rule.lang != lang {
                    continue;
                }
                if !rule.pattern.is_empty() && line.contains(rule.pattern.as_str()) {
                    if findings.len() < 5000 {
                        findings.push(Finding {
                            file: rel.clone(),
                            line: idx + 1,
                            severity: rule.severity.clone(),
                            pattern: rule.pattern.clone(),
                            hint: rule.hint.clone(),
                            text: line.trim().chars().take(140).collect(),
                        });
                    }
                }
            }
        }
        total_lines += line_count;
        *lang_files.entry(lang.clone()).or_insert(0) += 1;
        *lang_lines.entry(lang.clone()).or_insert(0) += line_count;
    }

    // Order languages by line count, descending.
    let mut langs: Vec<(String, usize, usize)> = lang_lines
        .iter()
        .map(|(l, lines)| {
            let f = *lang_files.get(l).unwrap_or(&0);
            (l.clone(), f, *lines)
        })
        .collect();
    langs.sort_by(|a, b| b.2.cmp(&a.2));

    if format == "json" {
        let mut json = String::from("{\n");
        json.push_str(&format!("  \"root\": \"{}\",\n", root.display()));
        json.push_str(&format!("  \"total_files\": {},\n", files.len()));
        json.push_str(&format!("  \"total_lines\": {},\n", total_lines));
        json.push_str("  \"languages\": [\n");
        for (idx, (lang, count, lines)) in langs.iter().enumerate() {
            let comma = if idx + 1 < langs.len() { "," } else { "" };
            json.push_str(&format!(
                "    {{\"language\": \"{}\", \"files\": {}, \"lines\": {}}}{}\n",
                lang, count, lines, comma
            ));
        }
        json.push_str("  ],\n  \"entry_points\": [\n");
        for (idx, ep) in entry_points.iter().enumerate() {
            let comma = if idx + 1 < entry_points.len() { "," } else { "" };
            json.push_str(&format!("    \"{}\"{}\n", ep, comma));
        }
        json.push_str("  ],\n  \"findings\": [\n");
        for (idx, f) in findings.iter().enumerate() {
            let comma = if idx + 1 < findings.len() { "," } else { "" };
            json.push_str(&format!(
                "    {{\"file\": \"{}\", \"line\": {}, \"severity\": \"{}\", \"hint\": \"{}\"}}{}\n",
                f.file,
                f.line,
                f.severity,
                f.hint.replace('"', "'"),
                comma
            ));
        }
        json.push_str("  ]\n}\n");
        println!("{}", json);
        return;
    }

    println!("# Repository scan: {}", root.display());
    println!();
    println!("{} files, {} text lines scanned.", files.len(), total_lines);
    println!();
    println!("## Languages");
    println!();
    println!("| Language | Files | Lines |");
    println!("|---|---|---|");
    for (lang, count, lines) in langs.iter().take(top) {
        println!("| {} | {} | {} |", lang, count, lines);
    }
    println!();
    println!("## Entry points");
    println!();
    if entry_points.is_empty() {
        println!("_none matched by filename — look for a router, a `func main`, or a Dockerfile CMD_");
    } else {
        for ep in entry_points.iter().take(top) {
            println!("- {}", ep);
        }
    }
    println!();
    println!("## Build manifests");
    println!();
    if manifests.is_empty() {
        println!("_none found — read the README and any Dockerfile before guessing how to build_");
    } else {
        for m in manifests.iter().take(top) {
            println!("- {}", m);
        }
    }
    println!();
    println!("## Markers");
    println!();
    if markers.is_empty() {
        println!("_no TODO/FIXME markers_");
    } else {
        for (k, v) in markers.iter() {
            println!("- {}: {}", k, v);
        }
    }
    println!();
    println!("## Smell findings ({} total)", findings.len());
    println!();
    if findings.is_empty() {
        println!("_nothing matched the rule set_");
    } else {
        println!("| Severity | Location | Hint |");
        println!("|---|---|---|");
        for f in findings.iter().take(top * 3) {
            println!("| {} | {}:{} | {} |", f.severity, f.file, f.line, f.hint);
        }
        if findings.len() > top * 3 {
            println!();
            println!("_{} more not shown; use --format json for the full list_", findings.len() - top * 3);
        }
    }
}
