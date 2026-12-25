/**
 * Tests for the client-side heuristic analyzer (public/js/engine.js).
 *
 * Run with:  node public/js/engine.test.mjs
 * (also works under `node --test public/js/engine.test.mjs`)
 *
 * The sample snippets are copied verbatim from the `sampleCode` map in
 * public/js/main.js. If main.js is reachable from this file, the tests also
 * assert that the embedded copies are still byte-identical to it, so the test
 * cannot silently drift from the Code Lab samples.
 */

import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

import { analyzeSnippet, normalizeLanguage, RULES } from './engine.js';

/* ---------- samples: copied from public/js/main.js `sampleCode` ---------- */

const SAMPLE_JAVASCRIPT = `// Demonstration only: intentionally includes review findings.
const api_key = "DEMO_KEY_1234567890";
function render(userInput) {
  document.querySelector("#output").innerHTML = userInput;
  console.log("rendered", userInput);
  return eval(userInput);
}
try { render(location.hash); } catch (error) { }`;

const SAMPLE_PYTHON = `import pickle
import subprocess

API_TOKEN = "DEMO_TOKEN_1234567890"

def load_user(blob):
    try:
        return pickle.loads(blob)
    except:
        print("failed")

def run(command):
    subprocess.run(command, shell=True)`;

/* ---------- helpers ---------- */

const rulesOf = (result) => result.findings.map((f) => f.rule);

function findRule(result, rule) {
  const hit = result.findings.find((f) => f.rule === rule);
  assert.ok(hit, `expected a ${rule} finding, got [${rulesOf(result).join(', ')}]`);
  return hit;
}

/** Locate public/js/main.js relative to this test file, if it is present. */
function locateMainJs() {
  const here = dirname(fileURLToPath(import.meta.url));
  const candidates = [
    resolve(here, 'main.js'),
    resolve(here, '../../public/js/main.js'),
    resolve(here, '../../../public/js/main.js'),
    resolve(process.cwd(), 'public/js/main.js'),
    '/scratch/work/repo/public/js/main.js',
  ];
  return candidates.find((p) => existsSync(p));
}

/* ---------- the four required proofs ---------- */

test('JS sample yields eval and innerHTML findings', () => {
  const result = analyzeSnippet(SAMPLE_JAVASCRIPT, 'javascript');

  assert.equal(result.language, 'javascript');

  const evalFinding = findRule(result, 'JS.SEC.001');
  assert.equal(evalFinding.severity, 'high');
  assert.equal(evalFinding.title, 'Dynamic eval usage');
  assert.equal(evalFinding.confidence, 'medium');
  assert.equal(evalFinding.line, 6, 'eval is on line 6 of the JS sample');
  assert.equal(evalFinding.column, 10, 'column is the 1-based start of `eval`');
  assert.equal(evalFinding.id, 'JS.SEC.001-6');

  const innerHtmlFinding = findRule(result, 'JS.SEC.002');
  assert.equal(innerHtmlFinding.severity, 'high');
  assert.equal(innerHtmlFinding.line, 4, 'innerHTML is on line 4 of the JS sample');

  // The sample also trips the generic secret rule, the console rule and the
  // empty catch handler — all of which lib.rs would report too.
  assert.ok(rulesOf(result).includes('MC.SECRET.001'));
  assert.ok(rulesOf(result).includes('JS.QUAL.001'));
  assert.ok(rulesOf(result).includes('JS.QUAL.002'));

  // Every finding carries the full contract, with a usable recommendation.
  for (const f of result.findings) {
    assert.deepEqual(
      Object.keys(f).sort(),
      [
        'column',
        'confidence',
        'id',
        'line',
        'message',
        'recommendation',
        'rule',
        'severity',
        'title',
      ]
    );
    assert.ok(f.message.length > 0 && f.recommendation.length > 0);
    assert.ok(f.line >= 1 && f.column >= 1);
  }
});

test('Python sample yields pickle, shell=True and bare except findings', () => {
  const result = analyzeSnippet(SAMPLE_PYTHON, 'python');

  assert.equal(result.language, 'python');

  const pickleFinding = findRule(result, 'PY.SEC.002');
  assert.equal(pickleFinding.severity, 'high');
  assert.equal(pickleFinding.line, 8, 'pickle.loads is on line 8');

  const shellFinding = findRule(result, 'PY.SEC.001');
  assert.equal(shellFinding.severity, 'high');
  assert.equal(shellFinding.line, 13, 'shell=True is on line 13');

  const bareExcept = findRule(result, 'PY.QUAL.001');
  assert.equal(bareExcept.severity, 'medium');
  assert.equal(bareExcept.line, 9, 'bare except is on line 9');

  // print() and the hard-coded token are also caught.
  assert.ok(rulesOf(result).includes('PY.QUAL.002'));
  assert.ok(rulesOf(result).includes('MC.SECRET.001'));

  // No JavaScript rules leak into a Python snippet.
  assert.ok(!rulesOf(result).some((r) => r.startsWith('JS.')));
});

test('an empty string yields zero findings', () => {
  for (const lang of ['javascript', 'python', 'rust', 'sql', '', undefined]) {
    const result = analyzeSnippet('', lang);
    assert.equal(result.findings.length, 0, `expected no findings for lang=${lang}`);
    assert.deepEqual(result.summary, {
      total: 0,
      critical: 0,
      high: 0,
      medium: 0,
      low: 0,
    });
    assert.equal(result.engine, 'heuristic-v1');
  }

  // Whitespace-only and non-string input behave the same way.
  assert.equal(analyzeSnippet('   \n\n\t ', 'javascript').findings.length, 0);
  assert.equal(analyzeSnippet(null, 'javascript').findings.length, 0);
  assert.equal(analyzeSnippet(undefined, 'javascript').findings.length, 0);
});

test('summary counts add up and findings are severity-sorted', () => {
  const rank = { critical: 0, high: 1, medium: 2, low: 3 };

  for (const [code, lang] of [
    [SAMPLE_JAVASCRIPT, 'javascript'],
    [SAMPLE_PYTHON, 'python'],
    ['const api_key = "abcdefghijklmnop"; eval(x); TODO', 'js'],
  ]) {
    const result = analyzeSnippet(code, lang);
    const { summary, findings } = result;

    assert.equal(summary.total, findings.length);
    assert.equal(
      summary.critical + summary.high + summary.medium + summary.low,
      summary.total,
      'severity buckets must sum to total'
    );

    for (const sev of ['critical', 'high', 'medium', 'low']) {
      assert.equal(
        summary[sev],
        findings.filter((f) => f.severity === sev).length,
        `summary.${sev} must match the findings`
      );
    }

    // critical > high > medium > low, never out of order.
    for (let i = 1; i < findings.length; i += 1) {
      assert.ok(
        rank[findings[i - 1].severity] <= rank[findings[i].severity],
        `findings out of severity order at index ${i}`
      );
    }

    // Findings are deduped by id (one per rule per line).
    const ids = findings.map((f) => f.id);
    assert.equal(new Set(ids).size, ids.length, 'finding ids must be unique');
  }
});

/* ---------- contract, normalisation and robustness ---------- */

test('response envelope matches the Worker contract', () => {
  const result = analyzeSnippet(SAMPLE_JAVASCRIPT, 'javascript');

  assert.equal(result.engine, 'heuristic-v1');
  assert.equal(result.implemented_rule_count, 18);
  assert.equal(result.catalog_rule_count, 94);
  assert.deepEqual(result.rule_coverage, [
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
  assert.match(result.notice, /heuristic/i);
  assert.equal(RULES.length, 18, 'exactly 18 rules are implemented');
  assert.equal(
    new Set(RULES.map((r) => r.rule)).size,
    18,
    'rule ids must be unique'
  );
});

test('language aliases normalise the way lib.rs does', () => {
  const cases = [
    ['js', 'javascript'],
    ['jsx', 'javascript'],
    ['JavaScript', 'javascript'],
    ['ts', 'typescript'],
    ['tsx', 'typescript'],
    ['typescript', 'typescript'],
    ['py', 'python'],
    ['PYTHON', 'python'],
    ['rs', 'rust'],
    ['rust', 'rust'],
    ['golang', 'go'],
    ['go', 'go'],
    ['c++', 'cpp'],
    ['cpp', 'cpp'],
    ['c#', 'csharp'],
    ['csharp', 'csharp'],
    ['Ruby', 'ruby'],
    ['', ''],
    [undefined, ''],
  ];
  for (const [input, expected] of cases) {
    assert.equal(normalizeLanguage(input), expected, `normalize(${input})`);
    assert.equal(analyzeSnippet('x', input).language, expected);
  }

  // TypeScript gets the JS/TS rule family.
  const ts = analyzeSnippet('eval(x); el.innerHTML = y;', 'ts');
  assert.ok(rulesOf(ts).includes('JS.SEC.001'));
  assert.ok(rulesOf(ts).includes('JS.SEC.002'));

  // Rules are gated by language: a Rust snippet does not report JS rules.
  const rs = analyzeSnippet('let v = x.unwrap();', 'rs');
  assert.deepEqual(rulesOf(rs), ['RS.REL.001']);
});

test('all 18 rules fire on their own language', () => {
  const samples = [
    ['MC.SECRET.001', 'const api_key = "abcdefgh12345";', 'javascript'], // gitleaks:allow - test fixture, not a credential
    ['MC.MAINT.001', '// TODO: fix this', 'javascript'],
    ['JS.SEC.001', 'eval(input);', 'javascript'],
    ['JS.SEC.002', 'node.innerHTML = html;', 'javascript'],
    ['JS.QUAL.001', 'console.debug(x);', 'javascript'],
    ['JS.QUAL.002', 'try { a(); } catch (e) {}', 'javascript'],
    ['PY.QUAL.001', 'except:', 'python'],
    ['PY.SEC.001', 'subprocess.run(cmd, shell=True)', 'python'],
    ['PY.SEC.002', 'pickle.loads(blob)', 'python'],
    ['PY.QUAL.002', 'print("hi")', 'python'],
    ['RS.REL.001', 'let v = x.unwrap();', 'rust'],
    ['RS.SEC.001', 'unsafe { do_it(); }', 'rust'],
    ['RS.SEC.002', 'let c = std::process::Command::new("ls");', 'rust'],
    ['SQL.SEC.001', 'SELECT * FROM users WHERE name = \'" + input + "\'', 'sql'],
    ['SQL.PERF.001', 'SELECT * FROM users', 'sql'],
    ['HTML.SEC.001', '<button onclick="go()">Go</button>', 'html'],
    ['CSS.MAINT.001', '.a { color: red !important; }', 'css'],
    ['GO.REL.001', 'if err != nil { }', 'go'],
  ];

  for (const [rule, code, lang] of samples) {
    const result = analyzeSnippet(code, lang);
    assert.ok(
      rulesOf(result).includes(rule),
      `${rule} should fire on: ${code} (got [${rulesOf(result).join(', ')}])`
    );
  }

  // Every rule in the catalog is covered by the table above.
  assert.equal(new Set(samples.map((s) => s[0])).size, 18);
});

test('hostile input never throws and stays fast (ReDoS safety)', () => {
  const hostile = [
    'a'.repeat(200_000),
    'SELECT ' + 'x'.repeat(100_000),
    'catch (' + 'a'.repeat(50_000) + ')) { ',
    'subprocess.run(' + 'x'.repeat(100_000),
    '"'.repeat(50_000) + '=' .repeat(50_000),
    'on' + 'a'.repeat(100_000) + '=',
    '\u0000\uFEFF\u202E'.repeat(1000),
    'if err != nil {'.repeat(5000),
    '{"a":' .repeat(10_000),
    'TODO'.repeat(20_000),
  ];

  const langs = ['javascript', 'python', 'rust', 'sql', 'html', 'css', 'go', 'unknown'];
  const started = Date.now();
  for (const code of hostile) {
    for (const lang of langs) {
      const result = analyzeSnippet(code, lang);
      assert.ok(Array.isArray(result.findings));
      assert.equal(result.summary.total, result.findings.length);
    }
  }
  const elapsed = Date.now() - started;
  assert.ok(elapsed < 10_000, `hostile input took ${elapsed}ms`);
});

test('samples in this test still match public/js/main.js', () => {
  const mainJs = locateMainJs();
  if (!mainJs) {
    // main.js is not shipped alongside the engine in this checkout.
    return;
  }
  const src = readFileSync(mainJs, 'utf8');
  const match = /const sampleCode = \{([\s\S]*?)\n\};/.exec(src);
  assert.ok(match, 'could not find `const sampleCode` in main.js');
  const sampleCode = new Function(`return ({${match[1]}});`)();

  assert.equal(
    SAMPLE_JAVASCRIPT,
    sampleCode.javascript,
    'SAMPLE_JAVASCRIPT is out of sync with public/js/main.js'
  );
  assert.equal(
    SAMPLE_PYTHON,
    sampleCode.python,
    'SAMPLE_PYTHON is out of sync with public/js/main.js'
  );

  // The Rust and SQL samples from main.js also analyse cleanly.
  const rust = analyzeSnippet(sampleCode.rust, 'rust');
  assert.ok(rulesOf(rust).includes('RS.REL.001'));
  assert.ok(rulesOf(rust).includes('RS.SEC.001'));
  const sql = analyzeSnippet(sampleCode.sql, 'sql');
  assert.ok(rulesOf(sql).includes('SQL.SEC.001'));
  assert.ok(rulesOf(sql).includes('SQL.PERF.001'));
});
