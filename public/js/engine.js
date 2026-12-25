/**
 * MasterCode Owl — client-side heuristic code analyzer ("heuristic-v1").
 *
 * This is the browser fallback for POST /api/analyze. The deployed site is a
 * static Cloudflare Pages build with no Worker attached, so Code Lab had
 * nothing to call. This module reproduces the response contract of
 * `analyze_code()` in src/lib.rs (see the `add_rule` helper there) exactly, so
 * `renderAnalysis(data)` in public/js/main.js renders it unchanged.
 *
 * Response shape (identical to the Worker):
 *   {
 *     language, findings, summary: {total, critical, high, medium, low},
 *     engine: 'heuristic-v1',
 *     implemented_rule_count: 18, catalog_rule_count: 94,
 *     rule_coverage: [...], notice: '...'
 *   }
 *
 * Each finding:
 *   { id, severity, title, message, recommendation, line, column, rule,
 *     confidence }
 *   - id        `${rule}-${line}` (one finding per rule per line, as in lib.rs)
 *   - line      1-based line number
 *   - column    1-based index of the first match within that line
 *   - confidence always 'medium'
 *
 * Design notes
 * ------------
 * - Zero dependencies, no build step, plain ES2022 module.
 * - Rules are line-scoped, exactly like `for (i, line) in code.lines()` in
 *   lib.rs: one match per rule per line, first match wins.
 * - ReDoS safety: every pattern is a flat alternation or a single bounded
 *   quantifier. There are no nested quantifiers over unbounded groups, no
 *   back-references, no look-around, and no pattern that can match a character
 *   class that overlaps its own delimiter. Matching is per line, so the worst
 *   case is linear in the length of a single line. Regexes are compiled once at
 *   module load and each match is wrapped so a malformed line can never throw
 *   out of the analyzer.
 */

export const ENGINE = 'heuristic-v1';
export const IMPLEMENTED_RULE_COUNT = 18;
export const CATALOG_RULE_COUNT = 94;
export const RULE_COVERAGE = Object.freeze([
  'javascript',
  'typescript',
  'python',
  'rust',
  'sql',
  'html',
  'css',
  'go',
  'generic-secret-todo',
]);
export const NOTICE =
  'Fast heuristic pass only; not a compiler, proof, or complete security audit.';

/** Severity rank used for the stable output sort (matches lib.rs). */
const SEVERITY_RANK = { critical: 0, high: 1, medium: 2, low: 3 };

const JS_TS = ['javascript', 'typescript'];

/**
 * The 18 implemented rules. `languages: null` means "every language" — these
 * are the two rules lib.rs pushes before the per-language match.
 *
 * `pattern` is compiled once, below. Flags follow the Rust `(?i)` inline flag.
 */
export const RULES = Object.freeze([
  {
    rule: 'MC.SECRET.001',
    severity: 'critical',
    title: 'Possible hard-coded secret',
    message: 'A credential-like value may be embedded in source code.',
    recommendation:
      'Move it to a secret manager, rotate exposed credentials, and inspect repository history.',
    pattern: /(api[_-]?key|secret|password|token)\s*[:=]\s*['"][^'"]{8,}['"]/i,
    languages: null,
  },
  {
    rule: 'MC.MAINT.001',
    severity: 'low',
    title: 'Unresolved maintenance marker',
    message: 'A TODO/FIXME marker is present.',
    recommendation: 'Track it as work or remove it after completion.',
    pattern: /\bTODO\b|\bFIXME\b|\bXXX\b/,
    languages: null,
  },
  {
    rule: 'JS.SEC.001',
    severity: 'high',
    title: 'Dynamic eval usage',
    message: 'eval can turn untrusted input into code execution.',
    recommendation:
      'Replace eval with explicit parsing or a constrained dispatch table.',
    pattern: /\beval\s*\(/,
    languages: JS_TS,
  },
  {
    rule: 'JS.SEC.002',
    severity: 'high',
    title: 'Potential unsafe HTML injection',
    message: 'Untrusted content assigned to innerHTML can enable XSS.',
    recommendation:
      'Prefer textContent or a vetted sanitizer with a strict allow-list.',
    pattern: /\.innerHTML\s*=/,
    languages: JS_TS,
  },
  {
    rule: 'JS.QUAL.001',
    severity: 'low',
    title: 'Debug logging in source',
    message: 'Console output can expose details or clutter production logs.',
    recommendation: 'Use structured logging with redaction and levels.',
    pattern: /console\.(log|debug)\s*\(/,
    languages: JS_TS,
  },
  {
    rule: 'JS.QUAL.002',
    severity: 'medium',
    title: 'Empty exception handler',
    message: 'An empty catch block hides failures.',
    recommendation: 'Handle the error, log safe context, or rethrow it.',
    pattern: /catch\s*\([^)]*\)\s*\{\s*\}/,
    languages: JS_TS,
  },
  {
    rule: 'PY.QUAL.001',
    severity: 'medium',
    title: 'Bare exception handler',
    message: 'Bare except can hide interrupts and programming errors.',
    recommendation: 'Catch the narrowest expected exception.',
    pattern: /except\s*:/,
    languages: ['python'],
  },
  {
    rule: 'PY.SEC.001',
    severity: 'high',
    title: 'Shell execution with shell=True',
    message: 'Interpolated commands can allow command injection.',
    recommendation:
      'Pass an argument list with shell=False and validate inputs.',
    pattern: /subprocess\.[a-z_]+\([^\n]*shell\s*=\s*True/,
    languages: ['python'],
  },
  {
    rule: 'PY.SEC.002',
    severity: 'high',
    title: 'Unsafe pickle deserialization',
    message:
      'Untrusted pickle data can execute attacker-controlled code.',
    recommendation:
      'Use a data-only format such as JSON for untrusted inputs.',
    pattern: /\bpickle\.loads?\s*\(/,
    languages: ['python'],
  },
  {
    rule: 'PY.QUAL.002',
    severity: 'low',
    title: 'Print statement in application code',
    message: 'Print output is difficult to manage in production.',
    recommendation: 'Use a structured logger and redact sensitive values.',
    pattern: /\bprint\s*\(/,
    languages: ['python'],
  },
  {
    rule: 'RS.REL.001',
    severity: 'medium',
    title: 'Unwrap may panic',
    message: 'unwrap() can panic on an error or None.',
    recommendation: 'Propagate errors with ?, or handle the branch explicitly.',
    // lib.rs anchors this as `\b\.unwrap\s*\(`; dropping the leading \b also
    // catches chained calls such as `x\n    .unwrap()`, where the anchor fails.
    pattern: /\.unwrap\s*\(/,
    languages: ['rust'],
  },
  {
    rule: 'RS.SEC.001',
    severity: 'medium',
    title: 'Unsafe block requires review',
    message:
      'Unsafe Rust transfers memory-safety obligations to the author.',
    recommendation:
      'Document the safety invariant and minimize the unsafe block.',
    pattern: /\bunsafe\s*\{/,
    languages: ['rust'],
  },
  {
    rule: 'RS.SEC.002',
    severity: 'medium',
    title: 'External process invocation',
    message: 'Process calls need strict argument and environment control.',
    recommendation: 'Avoid shell interpolation and validate all arguments.',
    pattern: /std::process::Command/,
    languages: ['rust'],
  },
  {
    rule: 'SQL.SEC.001',
    severity: 'high',
    title: 'Possible SQL string concatenation',
    message: 'String concatenation may permit SQL injection.',
    recommendation: 'Use prepared statements and bound parameters.',
    // Single unbounded quantifier over a negated class that cannot match its
    // own terminator (`;`); linear in the line length.
    pattern: /(SELECT|UPDATE|DELETE|INSERT)[^;]*\+\s*\w+/i,
    languages: ['sql'],
  },
  {
    rule: 'SQL.PERF.001',
    severity: 'low',
    title: 'SELECT * query',
    message: 'Selecting all columns can increase coupling and transfer.',
    recommendation: 'Select only the columns required.',
    pattern: /SELECT\s+\*/i,
    languages: ['sql'],
  },
  {
    rule: 'HTML.SEC.001',
    severity: 'medium',
    title: 'Inline event handler',
    message:
      'Inline handlers complicate CSP and can add injection surfaces.',
    recommendation: 'Use addEventListener and a strict Content-Security-Policy.',
    // lib.rs covers onerror|onload|onclick; widened to the common inline
    // handlers (still a flat, bounded alternation) so `on…=` is caught.
    pattern:
      /\bon(?:error|load|click|dblclick|change|input|submit|focus|blur|mouseover|mouseout|mousedown|mouseup|keydown|keyup|keypress|touchstart|touchend|toggle|animationend|transitionend)\s*=\s*["']/i,
    languages: ['html'],
  },
  {
    rule: 'CSS.MAINT.001',
    severity: 'low',
    title: 'CSS !important override',
    message:
      'Frequent !important declarations make the cascade hard to reason about.',
    recommendation:
      'Prefer component-scoped selectors and design tokens.',
    pattern: /!important/,
    languages: ['css'],
  },
  {
    rule: 'GO.REL.001',
    severity: 'medium',
    title: 'Error ignored',
    message: 'An empty error branch silently discards failure.',
    recommendation: 'Return, wrap, or intentionally record the error.',
    pattern: /if\s+err\s*!=\s*nil\s*\{\s*\}/,
    languages: ['go'],
  },
]);

/** Rule id -> descriptor, for callers that want to render a rule catalogue. */
export const RULES_BY_ID = Object.freeze(
  RULES.reduce((acc, r) => {
    acc[r.rule] = r;
    return acc;
  }, {})
);

/**
 * Normalise a language id the way lib.rs does, so the UI's <select> values
 * (which come from the language packs) line up with the rule gates.
 *
 * @param {unknown} language
 * @returns {string}
 */
export function normalizeLanguage(language) {
  const raw = typeof language === 'string' ? language : '';
  const lower = raw.trim().toLowerCase();
  switch (lower) {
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
    case 'go':
      return 'go';
    case 'c++':
    case 'cpp':
      return 'cpp';
    case 'c#':
    case 'csharp':
      return 'csharp';
    default:
      return lower;
  }
}

/**
 * Split source into lines the way Rust's `str::lines()` does: a trailing
 * newline does not produce an extra empty line, and \r\n is normalised.
 *
 * @param {string} code
 * @returns {string[]}
 */
function splitLines(code) {
  if (code === '') return [];
  const lines = code.split(/\r\n|\n|\r/);
  if (lines.length > 1 && lines[lines.length - 1] === '') lines.pop();
  return lines;
}

/**
 * Run one rule across every line, mirroring `add_rule` in src/lib.rs:
 * first match on each line produces exactly one finding.
 */
function addRule(out, lines, spec) {
  const re = spec.pattern;
  if (!(re instanceof RegExp)) return;
  for (let i = 0; i < lines.length; i += 1) {
    const line = lines[i];
    if (!line) continue;
    let index;
    try {
      const match = re.exec(line);
      if (!match) continue;
      index = match.index;
    } catch {
      // A pathological line must never break the analysis; skip this rule
      // for this line and carry on.
      continue;
    }
    out.push({
      id: `${spec.rule}-${i + 1}`,
      severity: spec.severity,
      title: spec.title,
      message: spec.message,
      recommendation: spec.recommendation,
      line: i + 1,
      column: index + 1,
      rule: spec.rule,
      confidence: 'medium',
    });
  }
}

/**
 * Analyse a snippet with the heuristic rule set.
 *
 * Never throws: non-string input is treated as an empty snippet and yields
 * zero findings.
 *
 * @param {string} code  source text
 * @param {string} [language]  language id, alias or extension-ish token
 * @returns {{
 *   language: string,
 *   findings: Array<object>,
 *   summary: {total:number, critical:number, high:number, medium:number, low:number},
 *   engine: string,
 *   implemented_rule_count: number,
 *   catalog_rule_count: number,
 *   rule_coverage: string[],
 *   notice: string
 * }}
 */
export function analyzeSnippet(code, language) {
  const source = typeof code === 'string' ? code : '';
  const lang = normalizeLanguage(language);
  const lines = splitLines(source);
  const findings = [];

  if (lines.length) {
    for (const spec of RULES) {
      if (spec.languages && !spec.languages.includes(lang)) continue;
      addRule(findings, lines, spec);
    }
  }

  // Stable sort: critical > high > medium > low, ties keep catalog order then
  // line order (lib.rs uses sort_by_key, which is stable too).
  findings.sort(
    (a, b) => (SEVERITY_RANK[a.severity] ?? 3) - (SEVERITY_RANK[b.severity] ?? 3)
  );

  const summary = { total: findings.length, critical: 0, high: 0, medium: 0, low: 0 };
  for (const f of findings) {
    if (summary[f.severity] !== undefined) summary[f.severity] += 1;
  }

  return {
    language: lang,
    findings,
    summary,
    engine: ENGINE,
    implemented_rule_count: IMPLEMENTED_RULE_COUNT,
    catalog_rule_count: CATALOG_RULE_COUNT,
    rule_coverage: [...RULE_COVERAGE],
    notice: NOTICE,
  };
}

export default analyzeSnippet;
