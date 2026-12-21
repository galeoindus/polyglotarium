/* playground.js — the Sutra playground: code on the left, rule in the middle,
 * findings on the right, all evaluated in this page by sutra.js. */
(function () {
  'use strict';

  var codeEl = document.getElementById('playCode');
  if (!codeEl || !window.Sutra) { return; }

  var ruleEl = document.getElementById('playRuleText');
  var findingsEl = document.getElementById('playFindings');
  var countEl = document.getElementById('playCount');
  var metaEl = document.getElementById('playRuleMeta');
  var ruleSelect = document.getElementById('playRule');
  var exampleSelect = document.getElementById('playExample');
  var langSelect = document.getElementById('playLang');

  var rules = [];      // [{id, name, severity, language, message, text, file}]
  var examples = [];   // [{title, lang, bad, rule}]
  var timer = null;

  function fetchJson(path, label) {
    return fetch(path).catch(function (error) { throw new Error(label + ': ' + error.message); })
      .then(function (response) {
        if (!response.ok) { throw new Error(label + ': HTTP ' + response.status); }
        return response.json();
      });
  }

  function load() {
    Promise.all([
      fetchJson('../data/rules.json', 'Rules'),
      fetchJson('../data/diffs.json', 'Examples')
    ]).then(function (out) {
      rules = out[0] || [];
      examples = out[1] || [];
      fillRules();
      fillExamples();
      if (examples.length) { applyExample(0); } else { run(); }
    }).catch(function (error) {
      findingsEl.textContent = 'The playground could not load its local rule data. Reload the page, or browse the rule reference directly. ' + (error && error.message ? error.message : '');
      countEl.textContent = 'data unavailable';
      countEl.className = 'chip chip-mid';
    });
  }

  function fillRules() {
    var byLang = {};
    rules.forEach(function (r) {
      var group = r.language === '*' ? 'universal' : r.language;
      (byLang[group] = byLang[group] || []).push(r);
    });
    Object.keys(byLang).sort().forEach(function (group) {
      var og = document.createElement('optgroup');
      og.label = group;
      byLang[group].forEach(function (r) {
        var o = document.createElement('option');
        o.value = r.id;
        o.textContent = r.id + '  ·  ' + r.severity;
        og.appendChild(o);
      });
      ruleSelect.appendChild(og);
    });
  }

  function fillExamples() {
    examples.forEach(function (ex, i) {
      var o = document.createElement('option');
      o.value = String(i);
      o.textContent = ex.title + '  ·  ' + ex.lang;
      exampleSelect.appendChild(o);
    });
  }

  function applyExample(i) {
    var ex = examples[i];
    if (!ex) { return; }
    codeEl.value = ex.bad;
    if (langSelect) { langSelect.value = ex.lang || ''; }
    var match = rules.filter(function (r) { return r.id === ex.rule; })[0];
    if (match) {
      ruleSelect.value = match.id;
      ruleEl.value = match.text;
      metaEl.textContent = match.message;
    }
    run();
  }

  function currentLanguage() {
    if (langSelect && langSelect.value) { return langSelect.value; }
    var ex = examples[Number(exampleSelect.value)];
    return ex ? ex.lang : '';
  }

  function run() {
    var parsed = window.Sutra.parse(ruleEl.value || '', 'editor');
    if (parsed.errors.length) {
      findingsEl.textContent = parsed.errors.join('\n');
      countEl.textContent = 'rule error';
      countEl.className = 'chip chip-mid';
      return;
    }
    var lang = currentLanguage();
    var findings = window.Sutra.scan(parsed.rules, codeEl.value || '', {
      language: lang,
      ext: lang === 'javascript' ? 'js' : lang === 'python' ? 'py' : 'txt'
    });
    render(findings);
  }

  function render(findings) {
    while (findingsEl.firstChild) { findingsEl.removeChild(findingsEl.firstChild); }
    countEl.textContent = findings.length + (findings.length === 1 ? ' finding' : ' findings');
    countEl.className = 'chip ' + (findings.length ? 'chip-high' : 'chip-good');

    if (!findings.length) {
      var p = document.createElement('p');
      p.className = 'muted';
      p.textContent = 'Nothing matched. That means the rule did not describe this code — not that the code is clean.';
      findingsEl.appendChild(p);
      return;
    }
    findings.forEach(function (f) {
      var card = document.createElement('article');
      card.className = 'play-finding';
      var head = document.createElement('div');
      head.className = 'play-finding-head';
      var sev = document.createElement('span');
      sev.className = 'chip chip-' + (f.severity === 'high' ? 'high' : f.severity === 'med' ? 'mid' : 'low');
      sev.textContent = f.severity;
      var name = document.createElement('code');
      name.textContent = f.rule;
      var ln = document.createElement('span');
      ln.className = 'muted';
      ln.textContent = 'line ' + f.line;
      head.appendChild(sev); head.appendChild(name); head.appendChild(ln);
      card.appendChild(head);

      var msg = document.createElement('p');
      msg.textContent = f.message;
      card.appendChild(msg);
      if (f.fix) {
        var fix = document.createElement('p');
        fix.className = 'play-fix';
        var b = document.createElement('b');
        b.textContent = 'Fix: ';
        fix.appendChild(b);
        fix.appendChild(document.createTextNode(f.fix));
        card.appendChild(fix);
      }
      if (f.snippet) {
        var pre = document.createElement('pre');
        var code = document.createElement('code');
        code.textContent = f.snippet;
        pre.appendChild(code);
        card.appendChild(pre);
      }
      findingsEl.appendChild(card);
    });
  }

  function schedule() {
    clearTimeout(timer);
    timer = setTimeout(run, 220);
  }

  codeEl.addEventListener('input', schedule);
  ruleEl.addEventListener('input', schedule);
  if (langSelect) { langSelect.addEventListener('change', run); }
  exampleSelect.addEventListener('change', function () { applyExample(Number(exampleSelect.value)); });
  ruleSelect.addEventListener('change', function () {
    var picked = rules.filter(function (r) { return r.id === ruleSelect.value; })[0];
    if (picked) {
      ruleEl.value = picked.text;
      metaEl.textContent = picked.message;
      run();
    }
  });

  load();
})();
