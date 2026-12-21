// cm-map — build an import/dependency graph of a source tree and emit Graphviz DOT.
// Std-only Rust. Build: cargo build --release
//
// Usage:
//   cm-map <path> [--out graph.dot] [--focus <substring>]
//
// Then: dot -Tsvg graph.dot -o graph.svg
//
// Resolution is deliberately conservative: an edge is drawn only when the
// imported module matches a file that actually exists in the tree. Unresolved
// imports are listed separately — they are usually third-party dependencies and
// that list is itself useful (it is the real dependency surface of the project).

use std::collections::{BTreeMap, BTreeSet};
use std::env;
use std::fs;
use std::path::{Path, PathBuf};

const SKIP_DIRS: [&str; 13] = [
    ".git", "node_modules", "target", "dist", "build", ".venv", "venv",
    "__pycache__", ".idea", ".gradle", "vendor", ".next", ".tox",
];

fn ext_of(path: &Path) -> String {
    match path.extension() {
        Some(e) => e.to_string_lossy().to_lowercase(),
        None => String::new(),
    }
}

fn is_source(ext: &str) -> bool {
    matches!(
        ext,
        "rs" | "py" | "js" | "mjs" | "cjs" | "ts" | "tsx" | "jsx" | "java" | "kt"
            | "go" | "c" | "h" | "cpp" | "cc" | "hpp" | "cs" | "rb" | "php" | "swift"
            | "scala" | "ex" | "exs" | "lua" | "zig" | "nim" | "dart" | "sol" | "ml"
    )
}

fn collect_files(root: &Path, out: &mut Vec<PathBuf>) {
    let mut stack: Vec<PathBuf> = vec![root.to_path_buf()];
    while let Some(dir) = stack.pop() {
        let entries = match fs::read_dir(&dir) {
            Ok(e) => e,
            Err(_) => continue,
        };
        for entry in entries.flatten() {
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

// Pull the module path out of a single source line, per language family.
fn import_target(line: &str, ext: &str) -> Option<String> {
    let t = line.trim();
    match ext {
        "rs" => {
            if let Some(rest) = t.strip_prefix("mod ") {
                let name = rest.trim_end_matches(';').trim();
                if !name.is_empty() {
                    return Some(name.to_string());
                }
            }
            if t.starts_with("use ") {
                let rest = t.trim_start_matches("use ").trim_end_matches(';').trim();
                let rest = rest.trim_start_matches("crate::").trim_start_matches("super::");
                let first = rest.split("::").next().unwrap_or("");
                if !first.is_empty() && first != "self" {
                    return Some(first.to_string());
                }
            }
            None
        }
        "py" => {
            if let Some(rest) = t.strip_prefix("from ") {
                let module = rest.split_whitespace().next().unwrap_or("");
                if !module.is_empty() && module != "." {
                    return Some(module.replace('.', "/"));
                }
            }
            if let Some(rest) = t.strip_prefix("import ") {
                let module = rest.split(|c: char| c == ',' || c.is_whitespace()).next().unwrap_or("");
                if !module.is_empty() {
                    return Some(module.replace('.', "/"));
                }
            }
            None
        }
        "js" | "mjs" | "cjs" | "ts" | "tsx" | "jsx" => {
            if t.starts_with("import ") || t.starts_with("export ") {
                if let Some(idx) = t.find("from ") {
                    let rest = &t[idx + 5..];
                    let q = rest.trim().trim_end_matches(';').trim();
                    let q = q.trim_matches(|c| c == '"' || c == '\'' || c == '`');
                    if q.starts_with('.') {
                        return Some(q.to_string());
                    }
                    if !q.is_empty() {
                        return Some(q.to_string());
                    }
                }
            }
            None
        }
        "java" | "kt" | "scala" => {
            if t.starts_with("import ") {
                let rest = t.trim_start_matches("import ").trim_end_matches(';').trim();
                let rest = rest.strip_prefix("static ").unwrap_or(rest);
                return Some(rest.replace('.', "/"));
            }
            None
        }
        "c" | "h" | "cpp" | "cc" | "hpp" => {
            if let Some(idx) = t.find("#include") {
                let rest = &t[idx + 8..];
                if let Some(start) = rest.find('"') {
                    if let Some(end) = rest[start + 1..].find('"') {
                        return Some(rest[start + 1..start + 1 + end].to_string());
                    }
                }
            }
            None
        }
        "go" => {
            if t.contains('"') {
                let parts: Vec<&str> = t.split('"').collect();
                if parts.len() >= 3 {
                    let p = parts[1];
                    if !p.is_empty() {
                        return Some(p.to_string());
                    }
                }
            }
            None
        }
        "cs" => {
            if t.starts_with("using ") && !t.contains('=') {
                let rest = t.trim_start_matches("using ").trim_end_matches(';').trim();
                return Some(rest.replace('.', "/"));
            }
            None
        }
        "rb" => {
            if t.starts_with("require ") || t.starts_with("require_relative ") {
                let q = t.split_whitespace().last().unwrap_or("");
                let q = q.trim_matches(|c| c == '"' || c == '\'' || c == '(' || c == ')');
                if !q.is_empty() {
                    return Some(q.to_string());
                }
            }
            None
        }
        "ex" | "exs" => {
            if t.starts_with("alias ") || t.starts_with("import ") || t.starts_with("require ") {
                let rest = t.split_whitespace().nth(1).unwrap_or("");
                if !rest.is_empty() {
                    return Some(rest.replace('.', "/"));
                }
            }
            None
        }
        _ => None,
    }
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.is_empty() || args[0] == "-h" || args[0] == "--help" {
        println!("usage: cm-map <path> [--out graph.dot] [--focus <substring>]");
        return;
    }
    let root = PathBuf::from(&args[0]);
    if !root.is_dir() {
        eprintln!("cm-map: not a directory: {}", root.display());
        return;
    }
    let mut out_path = String::from("graph.dot");
    let mut focus = String::new();
    let mut i = 1;
    while i < args.len() {
        match args[i].as_str() {
            "--out" => {
                i += 1;
                if i < args.len() {
                    out_path = args[i].clone();
                }
            }
            "--focus" => {
                i += 1;
                if i < args.len() {
                    focus = args[i].clone();
                }
            }
            _ => {}
        }
        i += 1;
    }

    let mut files: Vec<PathBuf> = Vec::new();
    collect_files(&root, &mut files);

    // index: relative path (no extension) -> relative path
    let mut by_stem: BTreeMap<String, String> = BTreeMap::new();
    let mut sources: Vec<(String, String)> = Vec::new(); // (rel path, ext)
    for path in &files {
        let ext = ext_of(path);
        if !is_source(&ext) {
            continue;
        }
        let rel = path
            .strip_prefix(&root)
            .unwrap_or(path)
            .to_string_lossy()
            .replace('\\', "/");
        let stem = rel.rsplit_once('.').map(|(a, _)| a.to_string()).unwrap_or(rel.clone());
        by_stem.insert(stem, rel.clone());
        sources.push((rel, ext));
    }

    let mut edges: BTreeSet<(String, String)> = BTreeSet::new();
    let mut unresolved: BTreeMap<String, usize> = BTreeMap::new();

    for (rel, ext) in &sources {
        let full = root.join(rel);
        let text = match fs::read_to_string(&full) {
            Ok(t) => t,
            Err(_) => continue,
        };
        for line in text.lines() {
            if line.len() > 400 {
                continue;
            }
            if let Some(target) = import_target(line, ext) {
                let normalised = target
                    .trim_start_matches("./")
                    .trim_start_matches("../")
                    .trim_end_matches('/')
                    .to_string();
                let mut matched = false;
                for (stem, target_rel) in by_stem.iter() {
                    if *target_rel == *rel {
                        continue;
                    }
                    let stem_tail = stem.rsplit('/').next().unwrap_or(stem.as_str());
                    if stem == &normalised
                        || stem_tail == normalised
                        || stem.ends_with(&format!("/{}", normalised))
                        || normalised.ends_with(stem_tail) && normalised.contains(stem_tail)
                    {
                        if stem_tail.len() >= 3 {
                            edges.insert((rel.clone(), target_rel.clone()));
                            matched = true;
                            break;
                        }
                    }
                }
                if !matched && (target.contains('/') || target.contains('.')) {
                    *unresolved.entry(target).or_insert(0) += 1;
                }
            }
        }
    }

    let mut dot = String::new();
    dot.push_str("digraph deps {\n");
    dot.push_str("  rankdir=LR;\n  splines=true;\n");
    dot.push_str("  node [shape=box, fontname=\"Helvetica\", fontsize=10, style=\"rounded,filled\", fillcolor=\"#f7f7f7\"];\n");
    dot.push_str("  edge [color=\"#888888\", arrowsize=0.6];\n");
    for (rel, _) in &sources {
        if !focus.is_empty() && !rel.contains(&focus) {
            // still include the node if it participates in an edge with a focused file
            let involved = edges.iter().any(|(a, b)| (a == rel && b.contains(&focus)) || (b == rel && a.contains(&focus)));
            if !involved {
                continue;
            }
        }
        let label = rel.rsplit('/').next().unwrap_or(rel);
        dot.push_str(&format!("  \"{}\" [label=\"{}\"];\n", rel, label));
    }
    for (from, to) in &edges {
        if !focus.is_empty() && !from.contains(&focus) && !to.contains(&focus) {
            continue;
        }
        dot.push_str(&format!("  \"{}\" -> \"{}\";\n", from, to));
    }
    dot.push_str("}\n");

    if let Err(e) = fs::write(&out_path, &dot) {
        eprintln!("cm-map: cannot write {}: {}", out_path, e);
        return;
    }

    println!("# Dependency map");
    println!();
    println!("{} source files, {} internal edges.", sources.len(), edges.len());
    println!("Written to {} — render with: dot -Tsvg {} -o graph.svg", out_path, out_path);
    println!();
    if !unresolved.is_empty() {
        let mut list: Vec<(&String, &usize)> = unresolved.iter().collect();
        list.sort_by(|a, b| b.1.cmp(a.1));
        println!("## External / unresolved imports (top 20)");
        println!();
        for (name, count) in list.iter().take(20) {
            println!("- {} ({}x)", name, count);
        }
        println!();
        println!("_This list is the project's real third-party dependency surface._");
    }
}
