/* Cross-check the browser Sutra engine against the same cases the Python engine runs.
 *
 *   node tools/test-sutra.js
 *
 * It parses the shipped rule files, checks the rule count, and runs every case in
 * language/sutra/tests/cases.json. Any disagreement is a bug in the JS port.
 */
const fs = require('fs');
const path = require('path');
const Sutra = require('./sutra.js');

const ROOT = path.join(__dirname, '..');
const RULES_DIR = path.join(ROOT, 'skills/coding-master/language/sutra/rules');
const CASES = path.join(ROOT, 'skills/coding-master/language/sutra/tests/cases.json');

let rules = [];
const errors = [];
for (const name of fs.readdirSync(RULES_DIR).filter((n) => n.endsWith('.sutra')).sort()) {
  const text = fs.readFileSync(path.join(RULES_DIR, name), 'utf8');
  const parsed = Sutra.parse(text, name);
  rules = rules.concat(parsed.rules);
  errors.push(...parsed.errors);
}

let failed = 0;
const expectCount = Number(process.env.EXPECT_RULES || 91);
if (errors.length) {
  console.error('parse errors:\n  ' + errors.join('\n  '));
  failed += errors.length;
}
if (rules.length !== expectCount) {
  console.error(`rule count: expected ${expectCount}, parsed ${rules.length}`);
  failed++;
}

const byName = new Map();
for (const r of rules) { byName.set(r.name, r); byName.set(r.id, r); }

const cases = JSON.parse(fs.readFileSync(CASES, 'utf8'));
for (const c of cases) {
  const rule = byName.get(c.rule);
  if (!rule) { console.error(`missing rule ${c.rule}`); failed++; continue; }
  const env = {
    path: 'example.' + (c.ext || 'txt'),
    file: 'example',
    text: c.line,
    line: c.line,
    code: Sutra.maskCode(c.line, c.lang || ''),
  };
  const fired = Sutra.evaluate(rule.predicate, env);
  const want = (c.expect || 'match') === 'match';
  if (fired !== want) {
    console.error(`FAIL ${rule.id}: expected ${want ? 'match' : 'clean'} for ${JSON.stringify(c.line)}`);
    failed++;
  }
}

// a whole-file run, to prove scan() works end to end.
// The sample is assembled from parts so this file is not itself a credential
// finding when the pack scans its own tools.
const SAMPLE_LINES = [
  'API_KEY = "' + 'sk_live_' + '9f8a7b6c5d4e3f21' + '"',
  'try:',
  '    pass',
  'except:',
  '    pass',
];
const findings = Sutra.scan(rules, SAMPLE_LINES.join('\n'), { language: 'python', ext: 'py' });
if (!findings.some((f) => f.rule === 'hardcoded_credential')) {
  console.error('scan(): the credential rule did not fire on the sample');
  failed++;
}
if (!findings.some((f) => f.rule === 'bare_except')) {
  console.error('scan(): the bare-except rule did not fire on the sample');
  failed++;
}

console.log(`${rules.length} rules, ${cases.length} cases, ${findings.length} findings in the sample — ${failed ? failed + ' failed' : 'ok'}`);
process.exit(failed ? 1 : 0);
