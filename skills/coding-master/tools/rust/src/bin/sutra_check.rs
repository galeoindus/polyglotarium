// sutra-check — validate Sutra rule files without running them.
// Std-only Rust. Build: cargo build --release
//
// Usage:
//   sutra-check rules/*.sutra
//
// This is the syntax half of the Sutra toolchain: it tokenises and parses every
// rule file and reports malformed rules with file, line and what was expected.
// It does NOT evaluate anything — running rules (regex matching, file walking)
// is the job of the reference implementation, scripts/py/sutra.py. Splitting it
// this way keeps the Rust side small enough to audit in one sitting, which is
// the point of a rule linter that runs on every commit.
//
// Exit codes: 0 all files parse, 1 at least one file has an error, 2 usage.

use std::env;
use std::fs;
use std::process;

#[derive(Clone, PartialEq, Debug)]
enum Kind {
    Ident, Str, Regex, Num, LBrace, RBrace, LParen, RParen,
    Lt, Gt, Le, Ge, EqEq, Ne, Eof,
}

struct Tok {
    kind: Kind,
    text: String,
    line: usize,
}

struct Err {
    file: String,
    line: usize,
    msg: String,
}

fn err(file: &str, line: usize, msg: String) -> Err {
    Err { file: file.to_string(), line, msg }
}

fn tokenize(src: &str, file: &str) -> Result<Vec<Tok>, Err> {
    let bytes: Vec<char> = src.chars().collect();
    let mut toks = Vec::new();
    let mut i = 0usize;
    let mut line = 1usize;
    while i < bytes.len() {
        let c = bytes[i];
        if c == '\n' { line += 1; i += 1; continue; }
        if c == ' ' || c == '\t' || c == '\r' { i += 1; continue; }
        if c == '#' {
            while i < bytes.len() && bytes[i] != '\n' { i += 1; }
            continue;
        }
        if c == '"' {
            let start_line = line;
            i += 1;
            let mut buf = String::new();
            loop {
                if i >= bytes.len() {
                    return Err(err(file, start_line, "unterminated string".to_string()));
                }
                if bytes[i] == '\\' && i + 1 < bytes.len() {
                    let n = bytes[i + 1];
                    buf.push(match n { 'n' => '\n', 't' => '\t', other => other });
                    i += 2;
                    continue;
                }
                if bytes[i] == '"' { i += 1; break; }
                if bytes[i] == '\n' { line += 1; }
                buf.push(bytes[i]);
                i += 1;
            }
            toks.push(Tok { kind: Kind::Str, text: buf, line: start_line });
            continue;
        }
        if c == '/' {
            let start_line = line;
            i += 1;
            let mut buf = String::new();
            loop {
                if i >= bytes.len() {
                    return Err(err(file, start_line, "unterminated regex".to_string()));
                }
                if bytes[i] == '\\' && i + 1 < bytes.len() {
                    if bytes[i + 1] == '/' { buf.push('/'); } else { buf.push(bytes[i]); buf.push(bytes[i + 1]); }
                    i += 2;
                    continue;
                }
                if bytes[i] == '/' { i += 1; break; }
                buf.push(bytes[i]);
                i += 1;
            }
            if i < bytes.len() && bytes[i] == 'i' { i += 1; }
            toks.push(Tok { kind: Kind::Regex, text: buf, line: start_line });
            continue;
        }
        if c.is_ascii_digit() {
            let mut buf = String::new();
            while i < bytes.len() && bytes[i].is_ascii_digit() {
                buf.push(bytes[i]);
                i += 1;
            }
            toks.push(Tok { kind: Kind::Num, text: buf, line });
            continue;
        }
        if c.is_alphabetic() || c == '_' {
            let mut buf = String::new();
            while i < bytes.len() && (bytes[i].is_alphanumeric() || bytes[i] == '_') {
                buf.push(bytes[i]);
                i += 1;
            }
            toks.push(Tok { kind: Kind::Ident, text: buf, line });
            continue;
        }
        // two-character operators
        if i + 1 < bytes.len() {
            let pair: String = [bytes[i], bytes[i + 1]].iter().collect();
            let kind = match pair.as_str() {
                "<=" => Some(Kind::Le), ">=" => Some(Kind::Ge),
                "==" => Some(Kind::EqEq), "!=" => Some(Kind::Ne), _ => None,
            };
            if let Some(k) = kind {
                toks.push(Tok { kind: k, text: pair, line });
                i += 2;
                continue;
            }
        }
        let kind = match c {
            '{' => Kind::LBrace, '}' => Kind::RBrace,
            '(' => Kind::LParen, ')' => Kind::RParen,
            '<' => Kind::Lt, '>' => Kind::Gt, '=' => Kind::EqEq,
            _ => return Err(err(file, line, format!("unexpected character {:?}", c))),
        };
        toks.push(Tok { kind, text: c.to_string(), line });
        i += 1;
    }
    toks.push(Tok { kind: Kind::Eof, text: String::new(), line });
    Ok(toks)
}

struct Parser<'a> {
    toks: Vec<Tok>,
    pos: usize,
    file: &'a str,
    rules: usize,
}

impl<'a> Parser<'a> {
    fn peek(&self) -> &Tok { &self.toks[self.pos] }

    fn bump(&mut self) -> &Tok {
        let t = &self.toks[self.pos];
        self.pos += 1;
        t
    }

    fn expect(&mut self, kind: Kind, what: &str) -> Result<(), Err> {
        if self.peek().kind != kind {
            let t = self.peek();
            return Err(err(self.file, t.line,
                           format!("expected {}, found {:?} {:?}", what, t.kind, t.text)));
        }
        self.bump();
        Ok(())
    }

    fn parse_program(&mut self) -> Result<(), Err> {
        while self.peek().kind != Kind::Eof {
            let t = self.peek();
            if t.kind != Kind::Ident {
                return Err(err(self.file, t.line, "expected `rule` or a property".to_string()));
            }
            let word = t.text.clone();
            if word == "rule" {
                self.parse_rule()?;
            } else if ["language", "severity", "message", "fix", "id"].contains(&word.as_str()) {
                self.bump();
                self.parse_value()?;
            } else {
                return Err(err(self.file, t.line, format!("unknown top-level word `{}`", word)));
            }
        }
        Ok(())
    }

    fn parse_value(&mut self) -> Result<(), Err> {
        let t = self.peek();
        match t.kind {
            Kind::Str | Kind::Ident | Kind::Num => { self.bump(); Ok(()) }
            _ => Err(err(self.file, t.line, "expected a value".to_string())),
        }
    }

    fn parse_rule(&mut self) -> Result<(), Err> {
        let start_line = self.peek().line;
        self.bump(); // `rule`
        self.expect(Kind::Ident, "a rule name")?;
        self.expect(Kind::LBrace, "`{`")?;
        let mut saw_when = false;
        loop {
            let t = self.peek();
            if t.kind == Kind::RBrace { self.bump(); break; }
            if t.kind == Kind::Eof {
                return Err(err(self.file, start_line, "rule is not closed".to_string()));
            }
            if t.kind != Kind::Ident {
                return Err(err(self.file, t.line, "expected a property, `when` or `}`".to_string()));
            }
            let word = t.text.clone();
            match word.as_str() {
                "when" => { self.bump(); self.parse_expr()?; saw_when = true; }
                "unless" => { self.bump(); self.parse_expr()?; }
                "language" | "severity" | "message" | "fix" | "id" => {
                    self.bump();
                    self.parse_value()?;
                }
                other => {
                    return Err(err(self.file, t.line, format!("unknown property `{}`", other)));
                }
            }
        }
        if !saw_when {
            return Err(err(self.file, start_line, "rule has no `when`".to_string()));
        }
        self.rules += 1;
        Ok(())
    }

    fn parse_expr(&mut self) -> Result<(), Err> {
        self.parse_and()?;
        loop {
            let t = self.peek();
            if t.kind == Kind::Ident && t.text == "or" { self.bump(); self.parse_and()?; } else { break; }
        }
        Ok(())
    }

    fn parse_and(&mut self) -> Result<(), Err> {
        self.parse_not()?;
        loop {
            let t = self.peek();
            if t.kind == Kind::Ident && t.text == "and" { self.bump(); self.parse_not()?; } else { break; }
        }
        Ok(())
    }

    fn parse_not(&mut self) -> Result<(), Err> {
        let t = self.peek();
        if t.kind == Kind::Ident && t.text == "not" {
            self.bump();
            return self.parse_not();
        }
        self.parse_atom()
    }

    fn parse_atom(&mut self) -> Result<(), Err> {
        let t = self.peek();
        if t.kind == Kind::LParen {
            self.bump();
            self.parse_expr()?;
            return self.expect(Kind::RParen, "`)`");
        }
        if t.kind != Kind::Ident {
            return Err(err(self.file, t.line, "expected a condition".to_string()));
        }
        let word = t.text.clone();
        if word == "count" {
            self.bump();
            self.expect(Kind::Ident, "`matches`")?;
            self.expect(Kind::Regex, "a /regex/")?;
            let cmp = self.peek();
            match cmp.kind {
                Kind::Lt | Kind::Gt | Kind::Le | Kind::Ge | Kind::EqEq | Kind::Ne => { self.bump(); }
                _ => return Err(err(self.file, cmp.line, "expected a comparison".to_string())),
            }
            return self.expect(Kind::Num, "a number");
        }
        if ["line", "file", "path", "text"].contains(&word.as_str()) {
            self.bump();
            let mut negate = false;
            let n = self.peek();
            if n.kind == Kind::Ident && n.text == "not" { self.bump(); negate = true; }
            let op = self.peek();
            if op.kind != Kind::Ident {
                return Err(err(self.file, op.line, "expected contains / matches / starts / ends".to_string()));
            }
            let opname = op.text.clone();
            if !["contains", "matches", "starts", "ends"].contains(&opname.as_str()) {
                return Err(err(self.file, op.line, format!("unknown test `{}`", opname)));
            }
            self.bump();
            if opname == "starts" || opname == "ends" {
                self.expect(Kind::Ident, "`with`")?;
            }
            let operand = self.peek();
            if opname == "matches" {
                return self.expect(Kind::Regex, "a /regex/");
            }
            let _ = negate;
            return self.expect(Kind::Str, "a \"string\"");
        }
        Err(err(self.file, t.line, format!("unknown subject `{}`", word)))
    }
}

fn check_file(path: &str) -> Result<usize, Err> {
    let src = match fs::read_to_string(path) {
        Ok(s) => s,
        Err(e) => return Err(err(path, 0, format!("cannot read: {}", e))),
    };
    // version declaration, if any
    if let Some(first) = src.lines().next() {
        if first.contains("sutra:") {
            let digits: String = first.chars().skip_while(|c| !c.is_ascii_digit()).take_while(|c| c.is_ascii_digit()).collect();
            if !digits.is_empty() && digits != "1" {
                return Err(err(path, 1, format!("file targets Sutra {}; this checker speaks Sutra 1", digits)));
            }
        }
    }
    let toks = tokenize(&src, path)?;
    let mut p = Parser { toks, pos: 0, file: path, rules: 0 };
    p.parse_program()?;
    Ok(p.rules)
}

fn main() {
    let args: Vec<String> = env::args().skip(1).collect();
    if args.is_empty() || args[0] == "-h" || args[0] == "--help" {
        println!("usage: sutra-check <file.sutra> [...]");
        return;
    }
    let mut total_rules = 0usize;
    let mut failures = 0usize;
    for path in &args {
        match check_file(path) {
            Ok(n) => {
                println!("ok    {} — {} rule(s)", path, n);
                total_rules += n;
            }
            Err(e) => {
                failures += 1;
                println!("error {}:{}: {}", e.file, e.line, e.msg);
            }
        }
    }
    println!();
    if failures > 0 {
        println!("{} file(s) failed, {} rule(s) parsed", failures, total_rules);
        process::exit(1);
    }
    println!("{} file(s), {} rule(s), all parse", args.len(), total_rules);
}
