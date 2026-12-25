/**
 * MasterCode Owl — shared heuristic rule engine for Cloudflare Pages Functions.
 *
 * JavaScript port of `analyze_code` / `add_rule` / `normalize_language` in
 * `src/lib.rs`. Same rule IDs, same severities, same message/recommendation
 * strings, same ordering (stable sort by severity), same finding and response
 * shapes. Dependency-free: no npm packages, no Node built-ins.
 *
 * IMPORTANT PARITY NOTES (see also the module-level comment on analyzeCode):
 *  - Rust's `Regex::new` inline `(?i)` flag has no JS equivalent, so the four
 *    case-insensitive rules carry the `i` RegExp flag instead. Matching
 *    semantics for those patterns are otherwise unchanged.
 *  - Rust `str::lines()` splits on `\n` and strips a trailing `\r`; rustLines()
 *    reproduces that exactly (a trailing newline does not yield an empty line).
 *  - `line` is 1-based. `column` is 1-based; in JS it counts UTF-16 code units,
 *    where Rust counted UTF-8 bytes. They agree for ASCII lines.
 */

export const ENGINE = 'heuristic-v1';
export const IMPLEMENTED_RULE_COUNT = 18;
export const CATALOG_RULE_COUNT = 94;
export const RULE_COVERAGE = [
  'javascript',
  'typescript',
  'python',
  'rust',
  'sql',
  'html',
  'css',
  'go',
  'generic-secret-todo',
];
export const NOTICE =
  'Fast heuristic pass only; not a compiler, proof, or complete security audit.';

/** Mirrors `normalize_language` in src/lib.rs. */
export function normalizeLanguage(language) {
  const key = String(language == null ? '' : language).toLowerCase();
  switch (key) {
    case 'js':
    case 'jsx':
    case 'javascript':
      return 'javascript';
    case 'ts':
    case 'tsx':
    case 'typescript':
      return 'typescript';
    case 'py':
    case 'python':
      return 'python';
    case 'rs':
    case 'rust':
      return 'rust';
    case 'golang':
      return 'go';
    case 'c++':
    case 'cpp':
      return 'cpp';
    case 'c#':
    case 'csharp':
      return 'csharp';
    default:
      return key;
  }
}

/** Reproduces Rust `str::lines()`: split on \n, drop one trailing empty line, strip \r. */
function rustLines(code) {
  const parts = String(code).split('\n');
  if (parts.length > 0 && parts[parts.length - 1] === '') parts.pop();
  for (let i = 0; i < parts.length; i += 1) {
    if (parts[i].endsWith('\r')) parts[i] = parts[i].slice(0, -1);
  }
  return parts;
}

/**
 * Rule table. Each entry is one `add_rule(...)` call from src/lib.rs, in the
 * same registration order (that order decides tie-breaks inside a severity
 * bucket because the sort is stable).
 *
 * `scopes` is the normalized-language allow-list for the rule; `null` means the
 * rule runs for every language (the two rules registered before the match in
 * analyze_code: MC.SEC.001 and MC.MAINT.001).
 */
const RULES = [
  {
    scopes: null,
    rule: 'MC.SEC.001',
    severity: 'critical',
    title: 'Possible hard-coded secret',
    message: 'A credential-like value may be embedded in source code.',
    recommendation:
      'Move it to a secret manager, rotate exposed credentials, and inspect repository history.',
    regex: /(api[_-]?key|secret|password|token)\s*[:=]\s*['"][^'"]{8,}['"]/i,
  },
  {
    scopes: null,
    rule: 'MC.MAINT.001',
    severity: 'low',
    title: 'Unresolved maintenance marker',
    message: 'A TODO/FIXME marker is present.',
    recommendation: 'Track it as work or remove it after completion.',
    regex: /\bTODO\b|\bFIXME\b|\bXXX\b/,
  },
  {
    scopes: ['javascript', 'typescript'],
    rule: 'JS.SEC.001',
    severity: 'high',
    title: 'Dynamic eval usage',
    message: 'eval can turn untrusted input into code execution.',
    recommendation:
      'Replace eval with explicit parsing or a constrained dispatch table.',
    regex: /\beval\s*\(/,
  },
  {
    scopes: ['javascript', 'typescript'],
    rule: 'JS.SEC.002',
    severity: 'high',
    title: 'Potential unsafe HTML injection',
    message: 'Untrusted content assigned to innerHTML can enable XSS.',
    recommendation:
      'Prefer textContent or a vetted sanitizer with a strict allow-list.',
    regex: /\.innerHTML\s*=/,
  },
  {
    scopes: ['javascript', 'typescript'],
    rule: 'JS.QUAL.001',
    severity: 'low',
    title: 'Debug logging in source',
    message:
      'Console output can expose details or clutter production logs.',
    recommendation: 'Use structured logging with redaction and levels.',
    regex: /console\.(log|debug)\s*\(/,
  },
  {
    scopes: ['javascript', 'typescript'],
    rule: 'JS.QUAL.002',
    severity: 'medium',
    title: 'Empty exception handler',
    message: 'An empty catch block hides failures.',
    recommendation: 'Handle the error, log safe context, or rethrow it.',
    regex: /catch\s*\([^)]*\)\s*\{\s*\}/,
  },
  {
    scopes: ['python'],
    rule: 'PY.QUAL.001',
    severity: 'medium',
    title: 'Bare exception handler',
    message: 'Bare except can hide interrupts and programming errors.',
    recommendation: 'Catch the narrowest expected exception.',
    regex: /except\s*:/,
  },
  {
    scopes: ['python'],
    rule: 'PY.SEC.001',
    severity: 'high',
    title: 'Shell execution with shell=True',
    message: 'Interpolated commands can allow command injection.',
    recommendation:
      'Pass an argument list with shell=False and validate inputs.',
    regex: /subprocess\.[a-z_]+\([^\n]*shell\s*=\s*True/,
  },
  {
    scopes: ['python'],
    rule: 'PY.SEC.002',
    severity: 'high',
    title: 'Unsafe pickle deserialization',
    message:
      'Untrusted pickle data can execute attacker-controlled code.',
    recommendation: 'Use a data-only format such as JSON for untrusted inputs.',
    regex: /\bpickle\.loads?\s*\(/,
  },
  {
    scopes: ['python'],
    rule: 'PY.QUAL.002',
    severity: 'low',
    title: 'Print statement in application code',
    message: 'Print output is difficult to manage in production.',
    recommendation: 'Use a structured logger and redact sensitive values.',
    regex: /\bprint\s*\(/,
  },
  {
    scopes: ['rust'],
    rule: 'RS.REL.001',
    severity: 'medium',
    title: 'Unwrap may panic',
    message: 'unwrap() can panic on an error or None.',
    recommendation: 'Propagate errors with ?, or handle the branch explicitly.',
    regex: /\b\.unwrap\s*\(/,
  },
  {
    scopes: ['rust'],
    rule: 'RS.SEC.001',
    severity: 'medium',
    title: 'Unsafe block requires review',
    message:
      'Unsafe Rust transfers memory-safety obligations to the author.',
    recommendation:
      'Document the safety invariant and minimize the unsafe block.',
    regex: /\bunsafe\s*\{/,
  },
  {
    scopes: ['rust'],
    rule: 'RS.SEC.002',
    severity: 'medium',
    title: 'External process invocation',
    message: 'Process calls need strict argument and environment control.',
    recommendation: 'Avoid shell interpolation and validate all arguments.',
    regex: /std::process::Command/,
  },
  {
    scopes: ['sql'],
    rule: 'SQL.SEC.001',
    severity: 'high',
    title: 'Possible SQL string concatenation',
    message: 'String concatenation may permit SQL injection.',
    recommendation: 'Use prepared statements and bound parameters.',
    regex: /(SELECT|UPDATE|DELETE|INSERT)[^;]*\+\s*\w+/i,
  },
  {
    scopes: ['sql'],
    rule: 'SQL.PERF.001',
    severity: 'low',
    title: 'SELECT * query',
    message: 'Selecting all columns can increase coupling and transfer.',
    recommendation: 'Select only the columns required.',
    regex: /SELECT\s+\*/i,
  },
  {
    scopes: ['html'],
    rule: 'HTML.SEC.001',
    severity: 'medium',
    title: 'Inline event handler',
    message:
      'Inline handlers complicate CSP and can add injection surfaces.',
    recommendation:
      'Use addEventListener and a strict Content-Security-Policy.',
    regex: /on(error|load|click)\s*=\s*['"]/i,
  },
  {
    scopes: ['css'],
    rule: 'CSS.MAINT.001',
    severity: 'low',
    title: 'CSS !important override',
    message:
      'Frequent !important declarations make the cascade hard to reason about.',
    recommendation: 'Prefer component-scoped selectors and design tokens.',
    regex: /!important/,
  },
  {
    scopes: ['go'],
    rule: 'GO.REL.001',
    severity: 'medium',
    title: 'Error ignored',
    message: 'An empty error branch silently discards failure.',
    recommendation: 'Return, wrap, or intentionally record the error.',
    regex: /if\s+err\s*!=\s*nil\s*\{\s*\}/,
  },
];

/** Severity ordering used by the sort: critical, high, medium, low. */
const SEVERITY_RANK = { critical: 0, high: 1, medium: 2 };
const severityRank = (severity) => SEVERITY_RANK[severity] ?? 3;

/**
 * Run the heuristic rules over `code` for `language`.
 * Mirrors Rust `analyze_code(&str, &str) -> Vec<Finding>`.
 *
 * Each rule is tested once per line against the FIRST match on that line
 * (`Regex::find` semantics), so a line yields at most one finding per rule.
 * Findings are then stable-sorted by severity.
 *
 * @param {string} code
 * @param {string} [language]
 * @returns {Array<{id:string,severity:string,title:string,message:string,recommendation:string,line:number,column:number,rule:string,confidence:string}>}
 */
export function analyzeCode(code, language) {
  const lang = normalizeLanguage(language);
  const lines = rustLines(code == null ? '' : code);
  const out = [];

  for (const spec of RULES) {
    if (spec.scopes !== null && !spec.scopes.includes(lang)) continue;
    for (let i = 0; i < lines.length; i += 1) {
      const match = spec.regex.exec(lines[i]);
      if (match === null) continue;
      out.push({
        id: `${spec.rule}-${i + 1}`,
        severity: spec.severity,
        title: spec.title,
        message: spec.message,
        recommendation: spec.recommendation,
        line: i + 1,
        column: match.index + 1,
        rule: spec.rule,
        confidence: 'medium',
      });
    }
  }

  // Array.prototype.sort is stable (ES2019+), matching Rust's sort_by_key.
  out.sort((a, b) => severityRank(a.severity) - severityRank(b.severity));
  return out;
}

/**
 * Full `/api/analyze` payload: exactly the JSON object the Rust handler built.
 *
 * @param {string} code
 * @param {string} [language]
 */
export function analyzeSnippet(code, language) {
  const findings = analyzeCode(code, language);
  const summary = { total: findings.length, critical: 0, high: 0, medium: 0, low: 0 };
  for (const f of findings) {
    if (Object.prototype.hasOwnProperty.call(summary, f.severity)) {
      summary[f.severity] += 1;
    }
  }
  return {
    language: normalizeLanguage(language),
    findings,
    summary,
    engine: ENGINE,
    rule_coverage: RULE_COVERAGE.slice(),
    implemented_rule_count: IMPLEMENTED_RULE_COUNT,
    catalog_rule_count: CATALOG_RULE_COUNT,
    notice: NOTICE,
  };
}

/** Rule IDs the engine can emit, for diagnostics and tests. */
export function implementedRuleIds() {
  return RULES.map((spec) => spec.rule);
}

export default { analyzeCode, analyzeSnippet, normalizeLanguage };
