(function () {
  var root = document.documentElement;
  root.classList.add('js');

  /* ---------------------------------------------------------------- theme */
  var saved = null;
  try { saved = window.localStorage.getItem('pg-theme'); } catch (e) { /* storage can be disabled */ }
  if (saved === 'dark' || saved === 'light') root.setAttribute('data-theme', saved);

  /* Keep the browser chrome in step with the page: a light page under a dark
     status bar is the most visible theme mismatch on a phone. */
  var themeMeta = document.querySelector('meta[name="theme-color"]');
  function syncThemeColour() {
    if (!themeMeta) return;
    themeMeta.setAttribute('content', root.getAttribute('data-theme') === 'light' ? '#f2f6fb' : '#070b14');
  }
  syncThemeColour();

  document.querySelectorAll('.theme-toggle').forEach(function (b) {
    function syncThemeState() { b.setAttribute('aria-pressed', root.getAttribute('data-theme') === 'dark' ? 'true' : 'false'); }
    syncThemeState();
    b.addEventListener('click', function () {
      var now = root.getAttribute('data-theme');
      var next = now === 'dark' ? 'light' : (now === 'light' ? 'dark' : (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'light' : 'dark'));
      root.setAttribute('data-theme', next);
      syncThemeState();
      syncThemeColour();
      try { window.localStorage.setItem('pg-theme', next); } catch (e) { /* theme still works for this page */ }
    });
  });

  /* No scroll-reveal: content is visible from the first paint. */

  /* The app shell and the anchor offset need the header's real height: it
     wraps to a second and third row on narrow screens. */
  (function measureHeader() {
    var head = document.querySelector('.site-head');
    if (!head) return;
    function apply() {
      var h = head.offsetHeight;
      if (h) document.documentElement.style.setProperty('--head-h', h + 'px');
    }
    apply();
    window.addEventListener('resize', apply);
    window.addEventListener('orientationchange', apply);
  })();


  /* ------------------------------------------------------- language filter */
  var filter = document.getElementById('langFilter');
  if (filter) {
    var cards = [].slice.call(document.querySelectorAll('#langGrid .lang-card'));
    var empty = document.getElementById('langEmpty');
    filter.addEventListener('input', function () {
      var q = filter.value.trim().toLowerCase(), shown = 0;
      cards.forEach(function (c) {
        var hit = c.textContent.toLowerCase().indexOf(q) > -1;
        c.style.display = hit ? '' : 'none'; if (hit) shown++;
      });
      if (empty) empty.hidden = shown > 0;
    });
  }

  /* ----------------------------------------------------------- rule filter */
  var ruleFilter = document.getElementById('ruleFilter');
  if (ruleFilter) {
    var rows = [].slice.call(document.querySelectorAll('table.rules tbody tr'));
    var ruleEmpty = document.getElementById('ruleEmpty');
    ruleFilter.addEventListener('input', function () {
      var q = ruleFilter.value.trim().toLowerCase(), shown = 0;
      rows.forEach(function (r) {
        var hit = r.textContent.toLowerCase().indexOf(q) > -1;
        r.style.display = hit ? '' : 'none'; if (hit) shown++;
      });
      if (ruleEmpty) ruleEmpty.hidden = shown > 0;
      document.querySelectorAll('.modules .module').forEach(function (m) {
        var any = [].slice.call(m.querySelectorAll('tbody tr')).some(function (r) { return r.style.display !== 'none'; });
        m.style.display = any ? '' : 'none';
      });
    });
  }

  /* ------------------------------------------------------------ copy buttons */
  document.querySelectorAll('.doc-body pre, .module pre').forEach(function (pre) {
    var wrap = document.createElement('div');
    wrap.className = 'code-block';
    pre.parentNode.insertBefore(wrap, pre);
    wrap.appendChild(pre);
    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'copy';
    btn.textContent = 'Copy';
    var live = document.createElement('span');
    live.className = 'sr-only';
    live.setAttribute('role', 'status');
    live.setAttribute('aria-live', 'polite');
    wrap.appendChild(live);
    btn.addEventListener('click', function () {
      var text = pre.innerText;
      var done = function () {
        btn.textContent = 'Copied'; btn.classList.add('done');
        live.textContent = 'Code copied to the clipboard';
        setTimeout(function () { btn.textContent = 'Copy'; btn.classList.remove('done'); }, 1400);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(function () { fallback(text, done); });
      } else { fallback(text, done); }
    });
    wrap.appendChild(btn);
  });

  function fallback(text, done) {
    var ta = document.createElement('textarea');
    ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
    document.body.appendChild(ta); ta.select();
    try { document.execCommand('copy'); done(); } catch (e) { /* nothing */ }
    document.body.removeChild(ta);
  }

  /* ---------------------------------------------------------------- palette */
  var panel = document.getElementById('searchPanel');
  var input = document.getElementById('searchInput');
  var list = document.getElementById('searchResults');
  var prefix = location.pathname.indexOf('/', 1) === -1 ? '.' : '..';
  var index = null, active = -1, visible = [], indexError = false, lastFocus = null;
  var searchButtons = [].slice.call(document.querySelectorAll('.search-open'));

  function loadIndex() {
    if (index) return Promise.resolve(index);
    return fetch(prefix + '/data/library.json').catch(function (error) { throw error; })
      .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
      .then(function (d) {
        if (!d || !Array.isArray(d.items) || (d.version && d.version !== 2)) throw new Error('Invalid search index');
        index = d.items.filter(function (it) { return it && typeof it.t === 'string' && typeof it.href === 'string' && typeof it.k === 'string'; });
        indexError = false; return index;
      })
      .catch(function () { index = []; indexError = true; return index; });
  }

  var TYPES = { lang: 'language', pb: 'playbook', rule: 'rule', tool: 'tool', doc: 'doc', eval: 'eval' };

  function parseQuery(q) {
    var m = q.match(/^(lang|pb|playbook|rule|tool|doc|eval):\s*(.*)$/i);
    if (m) {
      var k = m[1].toLowerCase().replace('playbook', 'pb');
      return { type: k, text: m[2].trim().toLowerCase() };
    }
    return { type: null, text: q.trim().toLowerCase() };
  }

  function tokens(text) {
    return (String(text || '').toLowerCase().match(/[a-z0-9_+#.-]+/g) || []).filter(function (token) { return token.length > 1 || /^[+#]$/.test(token); });
  }

  function score(item, text) {
    var title = (item.t || '').toLowerCase();
    var desc = (item.d || '').toLowerCase();
    var heading = (item.h || '').toLowerCase();
    var body = (item.x || '').toLowerCase();
    var tags = (item.tags || []).join(' ').toLowerCase();
    var terms = tokens(text);
    if (!terms.length) return 1;
    var total = 0;
    for (var i = 0; i < terms.length; i++) {
      var term = terms[i], points = 0;
      if (title === term) points = 18;
      else if (title.indexOf(term) !== -1) points = 12;
      else if (heading.indexOf(term) !== -1) points = 9;
      else if (desc.indexOf(term) !== -1) points = 7;
      else if (tags.indexOf(term) !== -1) points = 6;
      else if (body.indexOf(term) !== -1) points = 2;
      if (!points) return 0; // AND matching avoids unrelated partial results.
      total += points;
    }
    if (title === text) total += 45;
    else if (title.indexOf(text) === 0) total += 22;
    else if (title.indexOf(text) !== -1) total += 12;
    if (desc.indexOf(text) !== -1) total += 5;
    if (body.indexOf(text) !== -1) total += 4;
    return total;
  }

  function makeExcerpt(item, query) {
    var body = String(item.x || '').replace(/\s+/g, ' ').trim();
    if (!body) return '';
    var terms = tokens(query);
    var low = body.toLowerCase(), at = -1;
    for (var i = 0; i < terms.length; i++) {
      var hit = low.indexOf(terms[i]);
      if (hit !== -1 && (at === -1 || hit < at)) at = hit;
    }
    if (at === -1) return body.slice(0, 190) + (body.length > 190 ? '…' : '');
    var start = Math.max(0, at - 72), end = Math.min(body.length, at + 150);
    var excerpt = body.slice(start, end);
    return (start ? '…' : '') + excerpt + (end < body.length ? '…' : '');
  }

  function render(q) {
    var parsed = parseQuery(q), terms = parsed.text;
    var items = (index || []).filter(function (it) {
      if (parsed.type && it.k !== parsed.type) return false;
      return score(it, terms) > 0;
    }).sort(function (a, b) {
      var delta = score(b, terms) - score(a, terms);
      return delta || String(a.t).localeCompare(String(b.t));
    }).slice(0, 14);

    visible = items;
    active = items.length ? 0 : -1;
    clear(list);
    if (!items.length) {
      var empty = el('li', 'palette-empty');
      if (indexError) {
        empty.textContent = 'Search could not load the local index. Reload the page and try again.';
      } else if (!terms) {
        empty.textContent = 'Start typing to search the indexed document text.';
      } else {
        empty.appendChild(document.createTextNode('No result contains every search term. Try fewer words or a scope such as '));
        empty.appendChild(el('b', null, 'lang:rust'));
        empty.appendChild(document.createTextNode(' or '));
        empty.appendChild(el('b', null, 'rule:credential'));
        empty.appendChild(document.createTextNode('.'));
      }
      list.appendChild(empty);
      announce(indexError ? 'Search index unavailable' : 'No results');
      if (input) input.removeAttribute('aria-activedescendant');
      return;
    }
    items.forEach(function (it, i) {
      var li = document.createElement('li');
      li.setAttribute('role', 'option');
      li.id = 'sr-opt-' + i;
      li.setAttribute('aria-selected', i === 0 ? 'true' : 'false');
      if (i === 0) li.className = 'is-active';
      if (i === 0 && input) input.setAttribute('aria-activedescendant', li.id);
      var a = document.createElement('a');
      a.href = prefix + it.href;
      a.appendChild(el('span', 'p-type', TYPES[it.k] || it.k));
      a.appendChild(el('span', 'p-title', it.t));
      a.appendChild(el('span', 'p-sub', it.d || ''));
      var excerpt = makeExcerpt(it, terms);
      if (excerpt) a.appendChild(el('span', 'p-excerpt', excerpt));
      li.appendChild(a);
      list.appendChild(li);
    });
    announce(items.length + (items.length === 1 ? ' result' : ' results'));
  }

  function announce(message) {
    var status = document.getElementById('searchStatus');
    if (status) status.textContent = message;
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== null && text !== undefined) n.textContent = text;
    return n;
  }

  function clear(node) { while (node.firstChild) node.removeChild(node.firstChild); }

  function escapeHtml(s) {
    return String(s === null || s === undefined ? '' : s).replace(/[&<>"]/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c];
    });
  }

  function move(delta) {
    if (!visible.length) return;
    var lis = list.querySelectorAll('li');
    if (active > -1 && lis[active]) { lis[active].classList.remove('is-active'); lis[active].setAttribute('aria-selected', 'false'); }
    active = (active + delta + visible.length) % visible.length;
    if (lis[active]) {
      lis[active].classList.add('is-active');
      lis[active].setAttribute('aria-selected', 'true');
      lis[active].scrollIntoView({ block: 'nearest' });
      if (input) input.setAttribute('aria-activedescendant', lis[active].id || '');
    }
  }

  var pageShell = [].slice.call(document.querySelectorAll('.site-head, #main, .site-foot'));

  function setBackgroundInert(on) {
    pageShell.forEach(function (node) {
      if (on) node.setAttribute('inert', '');
      else node.removeAttribute('inert');
    });
    document.body.style.overflow = on ? 'hidden' : '';
  }

  function openPalette(event) {
    if (!panel) return;
    lastFocus = event && event.currentTarget ? event.currentTarget : document.activeElement;
    panel.hidden = false;
    setBackgroundInert(true);
    searchButtons.forEach(function (b) { b.setAttribute('aria-expanded', 'true'); });
    input.value = '';
    input.focus();
    loadIndex().then(function () { render(''); });
  }
  function closePalette() {
    if (panel) panel.hidden = true;
    setBackgroundInert(false);
    searchButtons.forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
    if (lastFocus && typeof lastFocus.focus === 'function') lastFocus.focus();
  }

  searchButtons.forEach(function (b) { b.addEventListener('click', openPalette); });
  document.querySelectorAll('.search-close').forEach(function (b) { b.addEventListener('click', closePalette); });
  if (panel) panel.addEventListener('click', function (e) { if (e.target === panel) closePalette(); });

  document.addEventListener('keydown', function (e) {
    var typing = /^(INPUT|TEXTAREA)$/.test(document.activeElement.tagName);
    if ((e.key === 'k' || e.key === 'K') && (e.metaKey || e.ctrlKey)) { e.preventDefault(); openPalette(); return; }
    if (e.key === '/' && !typing) { e.preventDefault(); openPalette(); return; }
    if (panel && !panel.hidden) {
      if (e.key === 'Escape') { e.preventDefault(); closePalette(); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); move(1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); move(-1); }
      else if (e.key === 'Enter' && visible[active]) { window.location.href = prefix + visible[active].href; }
      else if (e.key === 'Tab') {
        var focusable = [input].concat([].slice.call(panel.querySelectorAll('a[href],button:not([disabled])')));
        if (!focusable.length) { e.preventDefault(); return; }
        var first = focusable[0], last = focusable[focusable.length - 1];
        if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
      }
    }
  });

  if (input) {
    input.addEventListener('input', function () {
      if (!index) { loadIndex().then(function () { render(input.value); }); return; }
      render(input.value);
    });
  }

  /* ---------------------------------------------------------------- router */
  var routerInput = document.getElementById('routerInput');
  if (routerInput) {
    var out = document.getElementById('routerOut');
    var state = { symptom: null, lang: null };

    var SYMPTOMS = [
      { id: 'error', label: 'An error or stack trace', pb: 'debugging-playbook', also: 'error-message-decoder', step: 'Paste the last frame and the first line your code appears on. The traceback’s last frame is the symptom, not the cause.' },
      { id: 'test', label: 'A failing test', pb: 'testing-strategy', step: 'Read the assertion, not the summary: what value did it get, and what did it expect?' },
      { id: 'slow', label: 'Slow or hot', pb: 'performance-profiling', step: 'Measure before you change anything. A profile you have not taken is a guess.' },
      { id: 'memory', label: 'Memory or a leak', pb: 'concurrency-and-memory', step: 'Watch residency over time, not one sample. A leak is a trend.' },
      { id: 'race', label: 'A race or deadlock', pb: 'concurrency-and-memory', step: 'Write down the two interleavings that produce the bug before you change a lock.' },
      { id: 'security', label: 'A secret or a vulnerability', pb: 'security-and-secrets', step: 'Rotate first. Deleting the file does not revoke the key.' },
      { id: 'review', label: 'Review this change', pb: 'ai-era-code-review', also: 'defect-taxonomy', step: 'Check the APIs exist, the error paths are real, and the tests would fail if the code were reverted.' },
      { id: 'archive', label: 'An unknown repo or ZIP', pb: 'zip-and-repo-forensics', also: 'cloning-and-studying-codebase', step: 'Unpack somewhere disposable, then read the manifest before any source.' },
      { id: 'apk', label: 'An Android APK', pb: 'apk-analysis', step: 'Start with the manifest: permissions, exported components, then secrets in resources.' },
      { id: 'port', label: 'Port to another language', pb: 'porting-between-languages', step: 'Port the tests first; they are the specification you cannot argue with.' },
      { id: 'build', label: 'It will not build', pb: 'build-systems-and-toolchains', step: 'Find the project’s own command. Your favourite global one is not the project’s.' }
    ];

    var KEYWORDS = [
      [/traceback|stack ?trace|exception|segfault|panic|error code|unhandled|crash/i, 'error'],
      [/test|assert|flaky|failing/i, 'test'],
      [/slow|latency|hot ?path|cpu|throughput|n\+1/i, 'slow'],
      [/memory|leak|oom|residen|heap|gc pause/i, 'memory'],
      [/race|deadlock|thread|concurren|async|mutex|lock/i, 'race'],
      [/secret|password|credential|api ?key|cve|injection|xss|vulnerab/i, 'security'],
      [/review|pull request|diff|pr\b/i, 'review'],
      [/\.zip|\.tar|archive|unknown repo|codebase/i, 'archive'],
      [/\.apk|android/i, 'apk'],
      [/port to|rewrite in|migrate to|convert to/i, 'port'],
      [/build|compile|cmake|gradle|maven|dependency|install/i, 'build']
    ];

    function guessSymptom(text) {
      for (var i = 0; i < KEYWORDS.length; i++) { if (KEYWORDS[i][0].test(text)) return KEYWORDS[i][1]; }
      return null;
    }

    function guessLang(text) {
      if (!index) return null;
      var low = text.toLowerCase();
      var hits = index.filter(function (it) { return it.k === 'lang' && it.href.indexOf('#') === -1; });
      for (var i = 0; i < hits.length; i++) {
        var name = hits[i].t.split(' — ')[0].toLowerCase();
        if (name && low.indexOf(name) > -1) return hits[i];
      }
      return null;
    }

    function renderRouter(text) {
      var symptomId = state.symptom || (text ? guessSymptom(text) : null);
      var symptom = SYMPTOMS.filter(function (s) { return s.id === symptomId; })[0];
      var lang = state.lang ? null : (text ? guessLang(text) : null);
      var langHref = state.lang || (lang ? lang.href : null);
      var langName = state.lang ? state.lang.split('/').pop().replace('.html', '') : (lang ? lang.t.split(' — ')[0] : null);

      clear(out);
      if (!symptom && !langHref) {
        out.appendChild(el('p', null, 'Paste an error, a task, or a file name above — or pick a symptom below.'));
        return;
      }
      if (symptom) {
        var h3 = el('h3', null, 'Start here: ');
        var a1 = el('a', null, symptom.pb);
        a1.href = prefix + '/playbooks/' + symptom.pb + '.html';
        h3.appendChild(a1);
        if (symptom.also) {
          h3.appendChild(document.createTextNode(' + '));
          var a2 = el('a', null, symptom.also);
          a2.href = prefix + '/playbooks/' + symptom.also + '.html';
          h3.appendChild(a2);
        }
        out.appendChild(h3);
        out.appendChild(el('p', null, symptom.step));
      }
      if (langHref) {
        var p2 = el('p');
        p2.appendChild(el('b', null, 'Language in play: '));
        var a3 = el('a', null, langName + ' reference');
        a3.href = langHref.charAt(0) === '/' ? prefix + langHref : langHref;
        p2.appendChild(a3);
        p2.appendChild(document.createTextNode(' — open its Toolchain and Top defects sections first.'));
        out.appendChild(p2);
      }
      var p3 = el('p', 'muted', 'Then run the scanner before you change anything: ');
      p3.appendChild(el('code', null, 'python3 skills/coding-master/scripts/py/cm_scan.py .'));
      out.appendChild(p3);
    }

    loadIndex().then(function () { renderRouter(''); });

    var go = document.getElementById('routerGo');
    if (go) go.addEventListener('click', function () { state.symptom = null; state.lang = null; renderRouter(routerInput.value); });
    routerInput.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { state.symptom = null; state.lang = null; renderRouter(routerInput.value); }
    });

    document.querySelectorAll('[data-symptom]').forEach(function (b) {
      b.addEventListener('click', function () {
        state.symptom = b.getAttribute('data-symptom');
        document.querySelectorAll('[data-symptom]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        renderRouter('');
      });
    });
    document.querySelectorAll('[data-lang]').forEach(function (b) {
      b.addEventListener('click', function () {
        state.lang = b.getAttribute('data-lang');
        document.querySelectorAll('[data-lang]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        renderRouter('');
      });
    });
  }

  /* --------------------------------------------------------- agent exporter */
  var exportForm = document.getElementById('exportForm');
  if (exportForm) {
    var outEl = document.getElementById('exportOut');
    var build = function () {
      var picked = [].slice.call(exportForm.querySelectorAll('input[type=checkbox][data-lang]:checked')).map(function (c) { return c.getAttribute('data-lang'); });
      var wantTool = exportForm.querySelector('[data-opt="tool"]').checked;
      var wantReview = exportForm.querySelector('[data-opt="review"]').checked;
      var wantSecurity = exportForm.querySelector('[data-opt="security"]').checked;
      var lines = ['# Project coding rules', '', 'Generated from Polyglotarium (https://polyglotarium.pages.dev).', ''];
      if (picked.length) {
        lines.push('## Stack', '', picked.join(', '), '');
        lines.push('For each language above, read its reference before writing code: toolchain commands, idioms, top defects, debugging recipe and review checklist.', '');
      }
      lines.push('## Before you say a change is done', '');
      lines.push('1. The build and test command is the project’s own, not a global default.');
      lines.push('2. Every claim is verified by running something, or it is labelled unverified.');
      lines.push('3. Report what you changed, what you checked, and what you did not check.');
      lines.push('');
      if (wantSecurity) {
        lines.push('## Security', '', '- No secret, token or key in source. Load it from the environment.');
        lines.push('- Rotate a leaked key first; deleting the file does not revoke it.');
        lines.push('- Parameterise every query; never concatenate input into SQL or a shell command.');
        lines.push('');
      }
      if (wantReview) {
        lines.push('## Review checklist', '', '- Does every called API exist in the installed version?');
        lines.push('- Does every error path do something, or is it swallowed?');
        lines.push('- Would each new test fail if the code were reverted?');
        lines.push('- Is anything environment-specific baked in?');
        lines.push('');
      }
      if (wantTool) {
        lines.push('## Verify with the scanner', '', '```bash');
        lines.push('python3 skills/coding-master/scripts/py/cm_scan.py .');
        lines.push('python3 skills/coding-master/scripts/py/sutra.py skills/coding-master/language/sutra/rules/*.sutra --root . --fail-on high');
        lines.push('```', '');
      }
      outEl.textContent = lines.join('\n');
    };
    exportForm.addEventListener('change', build);
    exportForm.addEventListener('input', build);
    build();
    var dl = document.getElementById('exportDownload');
    if (dl) dl.addEventListener('click', function () {
      var blob = new Blob([outEl.textContent], { type: 'text/markdown' });
      var a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = 'AGENTS.md';
      document.body.appendChild(a); a.click(); document.body.removeChild(a);
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 2000);
    });
    var cp = document.getElementById('exportCopy');
    if (cp) cp.addEventListener('click', function () {
      navigator.clipboard.writeText(outEl.textContent).then(function () { cp.textContent = 'Copied'; setTimeout(function () { cp.textContent = 'Copy'; }, 1400); });
    });
  }

  /* ------------------------------------------------------------ service worker */
  if ('serviceWorker' in navigator && location.protocol === 'https:') {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('/sw.js').catch(function () { /* offline support is optional */ });
    });
  }
})();
