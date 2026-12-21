/* sutra.js — the Sutra rule language, in the browser.
 *
 * A line-oriented parser and evaluator for the same rule files the Python
 * engine reads, so a rule can be tried in the page without a server, a build
 * step or WebAssembly. It covers the grammar the shipped rules use:
 *
 *   severity | language | category | message | fix | id | cwe | playbook
 *   when / and / or / unless  <subject> (matches /re/ | contains "s" | starts "s" | ends "s")
 *   when count matches /re/ (<|>|<=|>=|==|!=) N
 *
 * subjects: line, code (comments and string contents blanked), file, path, text
 */
(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) { module.exports = api; }
  else { root.Sutra = api; }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var LINE_COMMENTS = {
    python: ['#'], ruby: ['#'], shell: ['#'], r: ['#'], perl: ['#'], powershell: ['#'],
    elixir: ['#'], yaml: ['#'], toml: ['#'], nim: ['#'], crystal: ['#'],
    c: ['//'], cpp: ['//'], csharp: ['//'], java: ['//'], javascript: ['//'],
    typescript: ['//'], go: ['//'], rust: ['//'], swift: ['//'], kotlin: ['//'],
    scala: ['//'], dart: ['//'], php: ['//', '#'], objectivec: ['//'], zig: ['//'],
    groovy: ['//'], solidity: ['//'], vala: ['//'],
    sql: ['--'], lua: ['--'], haskell: ['--'], ada: ['--']
  };

  function maskCode(line, lang) {
    var markers = LINE_COMMENTS[lang] || ['//', '#'];
    var out = line.split('');
    var quote = null;
    for (var i = 0; i < line.length; i++) {
      var ch = line[i];
      if (quote) {
        if (ch === '\\' && i + 1 < line.length) { out[i] = ' '; out[i + 1] = ' '; i++; continue; }
        if (ch === quote) { quote = null; continue; }
        out[i] = ' ';
        continue;
      }
      if (ch === '"' || ch === "'" || ch === '`') { quote = ch; continue; }
      var hit = null;
      for (var m = 0; m < markers.length; m++) {
        if (line.startsWith(markers[m], i)) { hit = markers[m]; break; }
      }
      if (hit) {
        for (var j = i; j < line.length; j++) { out[j] = ' '; }
        break;
      }
    }
    return out.join('');
  }

  function regexOf(source, flags) {
    // The rules are written for Python's re: a leading (?i) inline flag is
    // translated into a JavaScript flag, everything else passes through.
    var inline = source.match(/^\(\?([aiLmsux]+)\)/);
    var extra = '';
    if (inline) {
      source = source.slice(inline[0].length);
      if (inline[1].indexOf('i') > -1) { extra += 'i'; }
      if (inline[1].indexOf('m') > -1) { extra += 'm'; }
      if (inline[1].indexOf('s') > -1) { extra += 's'; }
    }
    return new RegExp(source, (flags || '') + extra);
  }

  var RE_LITERAL = /^\/(.*)\/([gimsuy]*)$/;

  function parseOperand(raw) {
    raw = raw.trim();
    var m = raw.match(RE_LITERAL);
    if (m) { return { kind: 'regex', value: regexOf(m[1], m[2]) }; }
    var q = raw.match(/^"(.*)"$/);
    if (q) { return { kind: 'string', value: q[1] }; }
    var q2 = raw.match(/^'(.*)'$/);
    if (q2) { return { kind: 'string', value: q2[1] }; }
    return { kind: 'string', value: raw };
  }

  var TEST_RE = /^(line|code|file|path|text)\s+(not\s+)?(matches|contains|starts|ends)\s+(.+)$/;
  var COUNT_RE = /^count\s+(not\s+)?matches\s+(\/.*\/[gimsuy]*)\s*(<=|>=|==|!=|<|>)\s*(\d+)$/;

  function parseExpression(text) {
    text = text.trim();
    var cm = text.match(COUNT_RE);
    if (cm) {
      var lit = cm[2].match(RE_LITERAL);
      return {
        type: 'count',
        re: regexOf(lit[1], lit[2]),
        cmp: cm[3],
        n: parseInt(cm[4], 10),
        negate: !!cm[1]
      };
    }
    var tm = text.match(TEST_RE);
    if (!tm) { return null; }
    return {
      type: 'test',
      subject: tm[1],
      negate: !!tm[2],
      op: tm[3],
      operand: parseOperand(tm[4])
    };
  }

  function combine(op, left, right) {
    if (!left) { return right; }
    return { type: op, left: left, right: right };
  }

  function parse(text, filename) {
    var lines = String(text).replace(/\r\n/g, '\n').split('\n');
    var rules = [];
    var current = null;
    var defaults = { severity: 'med', language: '*' };
    var errors = [];

    for (var i = 0; i < lines.length; i++) {
      var raw = lines[i];
      var line = raw.trim();
      if (!line || line.startsWith('#')) { continue; }

      if (current === null) {
        var top = line.match(/^(\w+)\s+(.*)$/);
        if (top) {
          var key = top[1];
          var value = top[2].trim();
          if (key === 'severity' || key === 'language') {
            defaults[key] = unquote(value);
            continue;
          }
          if (key === 'rule') {
            var nameMatch = value.match(/^([A-Za-z0-9_]+)\s*\{$/);
            if (!nameMatch) { errors.push((filename || '') + ':' + (i + 1) + ': expected `rule name {`'); continue; }
            current = {
              name: nameMatch[1],
              id: nameMatch[1],
              severity: defaults.severity,
              language: defaults.language,
              message: '',
              fix: '',
              category: '',
              cwe: '',
              playbook: '',
              predicate: null,
              line: i + 1,
              source: filename || ''
            };
            continue;
          }
        }
        continue;
      }

      if (line === '}') {
        if (!current.predicate) {
          errors.push((filename || '') + ':' + current.line + ': rule `' + current.name + '` has no `when`');
        }
        rules.push(current);
        current = null;
        continue;
      }

      var head = line.match(/^(\w+)\s+(.*)$/);
      if (!head) { continue; }
      var k = head[1];
      var v = head[2].trim();

      if (k === 'when' || k === 'and' || k === 'or') {
        var expr = parseExpression(v);
        if (!expr) { errors.push((filename || '') + ':' + (i + 1) + ': cannot read the condition'); continue; }
        current.predicate = combine(k === 'when' ? null : (k === 'or' ? 'or' : 'and'), current.predicate, expr);
        continue;
      }
      if (k === 'unless') {
        var neg = parseExpression(v);
        if (!neg) { errors.push((filename || '') + ':' + (i + 1) + ': cannot read the unless clause'); continue; }
        current.predicate = combine('and', current.predicate, { type: 'not', inner: neg });
        continue;
      }
      if (k === 'message') { current.message = unquote(v); continue; }
      if (k === 'fix') { current.fix = unquote(v); continue; }
      if (k === 'severity') { current.severity = unquote(v); continue; }
      if (k === 'language') { current.language = unquote(v); continue; }
      if (k === 'category') { current.category = unquote(v); continue; }
      if (k === 'cwe') { current.cwe = unquote(v); continue; }
      if (k === 'playbook') { current.playbook = unquote(v); continue; }
      if (k === 'id') { current.id = unquote(v); continue; }
    }
    if (current) { errors.push((filename || '') + ':' + current.line + ': rule `' + current.name + '` is not closed'); }
    return { rules: rules, errors: errors };
  }

  function unquote(v) {
    var m = v.match(/^"(.*)"$/);
    return m ? m[1] : v;
  }

  function test(node, env) {
    var rawSubject = env[node.subject];
    var subject = rawSubject === null || rawSubject === undefined ? '' : String(rawSubject);
    var result;
    if (node.op === 'matches') { result = node.operand.value.test(subject); }
    else if (node.op === 'contains') { result = subject.indexOf(node.operand.value) > -1; }
    else if (node.op === 'starts') { result = subject.startsWith(node.operand.value); }
    else { result = subject.endsWith(node.operand.value); }
    return node.negate ? !result : result;
  }

  function evaluate(node, env) {
    if (!node) { return false; }
    if (node.type === 'test') { return test(node, env); }
    if (node.type === 'not') { return !evaluate(node.inner, env); }
    if (node.type === 'and') { return evaluate(node.left, env) && evaluate(node.right, env); }
    if (node.type === 'or') { return evaluate(node.left, env) || evaluate(node.right, env); }
    if (node.type === 'count') {
      var text = String(env.text || '');
      var count = 0;
      var m;
      node.re.lastIndex = 0;
      var global = node.re.global ? node.re : new RegExp(node.re.source, node.re.flags + 'g');
      while ((m = global.exec(text)) !== null) {
        count++;
        if (m.index === global.lastIndex) { global.lastIndex++; }
      }
      var r;
      switch (node.cmp) {
        case '<': r = count < node.n; break;
        case '>': r = count > node.n; break;
        case '<=': r = count <= node.n; break;
        case '>=': r = count >= node.n; break;
        case '==': r = count === node.n; break;
        default: r = count !== node.n;
      }
      return node.negate ? !r : r;
    }
    return false;
  }

  function scan(rules, source, options) {
    options = options || {};
    var lang = options.language || '';
    var fileName = options.file || 'example.' + (options.ext || 'txt');
    var lines = String(source).replace(/\r\n/g, '\n').split('\n');
    var findings = [];
    for (var r = 0; r < rules.length; r++) {
      var rule = rules[r];
      if (rule.language !== '*' && rule.language !== lang) { continue; }
      var fileEnv = { path: fileName, file: fileName, text: source, line: '', code: '' };
      if (ruleUsesLine(rule.predicate)) {
        for (var i = 0; i < lines.length; i++) {
          var env = {
            path: fileName, file: fileName, text: source,
            line: lines[i], code: maskCode(lines[i], lang)
          };
          if (evaluate(rule.predicate, env)) {
            findings.push({
              rule: rule.id, severity: rule.severity, line: i + 1,
              message: rule.message, fix: rule.fix, category: rule.category,
              snippet: lines[i].trim().slice(0, 160)
            });
            if (findings.length > 500) { return findings; }
          }
        }
      } else if (evaluate(rule.predicate, fileEnv)) {
        findings.push({
          rule: rule.id, severity: rule.severity, line: 1,
          message: rule.message, fix: rule.fix, category: rule.category,
          snippet: (lines[0] || '').trim().slice(0, 160)
        });
      }
    }
    return findings;
  }

  function ruleUsesLine(node) {
    if (!node) { return false; }
    if (node.type === 'test') { return node.subject === 'line' || node.subject === 'code'; }
    if (node.type === 'not') { return ruleUsesLine(node.inner); }
    if (node.type === 'and' || node.type === 'or') { return ruleUsesLine(node.left) || ruleUsesLine(node.right); }
    return false;
  }

  return {
    parse: parse,
    evaluate: evaluate,
    scan: scan,
    maskCode: maskCode,
    parseExpression: parseExpression
  };
});
