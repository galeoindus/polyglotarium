/* Polyglotarium — browser UI.
 * All data is inlined at build time; nothing is fetched at run time.
 */

(function () {
  'use strict';

  const DATA = window.PACK_DATA;
  const T = new Polyglot.Translator(DATA);
  const inv = DATA.devanagari;
  const lex = T.lex;

  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // ------------------------------------------------------------ tabs
  function showTab(name) {
    $$('.tab').forEach(t => t.classList.toggle('active', t.dataset.tab === name));
    $$('.panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + name));
    if (location.hash.slice(1) !== name) history.replaceState(null, '', '#' + name);
  }
  $$('.tab').forEach(t => t.addEventListener('click', () => showTab(t.dataset.tab)));

  // ------------------------------------------------------------ translate
  const input = $('#tx-input');
  const output = $('#tx-output');
  const romanEl = $('#tx-roman');
  const notesEl = $('#tx-notes');
  const dirSel = $('#tx-dir');

  function detect(text) {
    const letters = [...text].filter(c => /\p{L}/u.test(c));
    if (!letters.length) return 'en';
    const dev = letters.filter(c => c >= '\u0900' && c <= '\u097F').length;
    return dev / letters.length >= 0.4 ? 'hi' : 'en';
  }

  function runTranslate() {
    const text = input.value.trim();
    if (!text) { output.textContent = ''; romanEl.textContent = ''; notesEl.innerHTML = ''; return; }
    let src = dirSel.value;
    if (src === 'auto') src = detect(text);
    const tgt = src === 'en' ? 'hi' : 'en';
    const gender = ($('input[name="gender"]:checked') || {}).value || 'm';
    const res = T.translate(text, { src, tgt, gender, roman: true });

    output.textContent = res.text;
    output.setAttribute('lang', tgt === 'hi' ? 'hi' : 'en');
    romanEl.textContent = res.roman || '';
    const bits = [];
    bits.push(`<span class="pill">${res.src} → ${res.tgt}</span>`);
    for (const n of res.notes) bits.push(`<div class="note">${esc(n)}</div>`);
    if (res.unknowns.length) bits.push(`<div class="note warn">unknown: ${esc(res.unknowns.join(', '))}</div>`);
    if (res.segments.length > 1) bits.push(`<div class="note">${res.segments.length} sentences</div>`);
    notesEl.innerHTML = bits.join('');
  }

  $('#tx-go').addEventListener('click', runTranslate);
  input.addEventListener('input', () => { clearTimeout(input._t); input._t = setTimeout(runTranslate, 220); });
  dirSel.addEventListener('change', runTranslate);
  $$('input[name="gender"]').forEach(r => r.addEventListener('change', runTranslate));
  $$('.sample').forEach(b => b.addEventListener('click', () => { input.value = b.textContent; runTranslate(); }));

  // ------------------------------------------------------------ script
  const SCRIPT_TABS = [
    ['vowels', 'स्वर · vowels'], ['matras', 'मात्राएँ · matras'],
    ['consonants', 'व्यंजन · consonants'], ['nukta', 'नुक़्ता · nukta'],
    ['signs', 'संकेत · signs'], ['conjuncts', 'संयुक्ताक्षर · conjuncts'],
    ['numerals', 'अंक · numerals'], ['punctuation', 'विराम · punctuation']
  ];
  const scriptTabsEl = $('#script-tabs');
  scriptTabsEl.innerHTML = SCRIPT_TABS.map(([k, label], i) =>
    `<button class="subtab${i === 0 ? ' active' : ''}" data-script="${k}">${label}</button>`).join('');

  function scriptTable(kind) {
    const rows = inv[kind] || [];
    if (kind === 'vowels') {
      return table(['अक्षर', 'IAST', 'नाम', 'English', 'Place', 'Example'],
        rows.map(v => [`<b>${v.char}</b>`, v.iast, v.name, v.name_en, `${v.backness}, ${v.length}`, `${v.example} — ${v.meaning}`]));
    }
    if (kind === 'matras') {
      return table(['मात्रा', 'IAST', 'नाम', 'क के साथ'],
        rows.map(m => [`<b>${m.char}</b>`, m.iast || '—', m.name, m.on_ka]));
    }
    if (kind === 'consonants') {
      return table(['अक्षर', 'IAST', 'स्थान', 'प्रकार', 'घोष', 'उदाहरण'],
        rows.map(c => [`<b>${c.char}</b>`, c.iast, c.place, c.manner,
          c.voiced ? 'voiced' : 'unvoiced', `${c.example} — ${c.meaning}`]));
    }
    if (kind === 'nukta') {
      return table(['अक्षर', 'IAST', 'बना', 'उदाहरण'],
        rows.map(n => [`<b>${n.char}</b>`, n.iast, n.derivation, `${n.example} — ${n.meaning}`]));
    }
    if (kind === 'signs') {
      return table(['चिह्न', 'नाम', 'English', 'कार्य'],
        rows.map(s => [`<b>${s.char}</b>`, s.name, s.name_en || '', s.function]));
    }
    if (kind === 'conjuncts') {
      return table(['संयुक्ताक्षर', 'घटक', 'IAST', 'उदाहरण'],
        rows.map(c => [`<b>${c.char}</b>`, c.parts.join(' + '), c.iast, `${c.example} — ${c.meaning}`]));
    }
    if (kind === 'numerals') {
      return table(['अंक', 'मान', 'नाम', 'English'],
        rows.map(n => [`<b>${n.char}</b>`, n.value, n.name_hi, n.name_en]));
    }
    return table(['चिह्न', 'नाम', 'English', 'प्रयोग'],
      rows.map(p => [p.char, p.name_hi, p.name_en || '', p.use]));
  }

  function table(head, rows) {
    return `<div class="tablewrap"><table><thead><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr></thead>
      <tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  }

  function renderScript(kind) {
    $('#script-body').innerHTML = scriptTable(kind);
    $$('.subtab').forEach(b => b.classList.toggle('active', b.dataset.script === kind));
  }
  $$('.subtab').forEach(b => b.addEventListener('click', () => renderScript(b.dataset.script)));

  // ------------------------------------------------------------ dictionary
  function searchDict(q) {
    q = q.trim().toLowerCase();
    const box = $('#dict-results');
    if (!q) { box.innerHTML = '<p class="hint">Type a word in English or Devanagari.</p>'; return; }
    const out = [];

    for (const e of lex.entries) {
      if (String(e.en).toLowerCase().includes(q) || e.hi.includes(q)) {
        out.push(`<div class="card">
          <div class="card-head"><b>${esc(e.en)}</b> <span class="arrow">→</span> <b class="hi">${esc(e.hi)}</b>
          <span class="pill">${esc(e.pos)}${e.gender ? ' · ' + e.gender : ''}</span></div>
          <div class="card-body">${e.plural ? `plural: <b>${esc(e.plural)}</b>` : ''}
          ${e.root ? ` · root: <b>${esc(e.root)}</b>` : ''}
          ${e.tags && e.tags.length ? ' · ' + e.tags.map(t => `<span class="tag">${esc(t)}</span>`).join(' ') : ''}</div>
        </div>`);
      }
      if (out.length > 60) break;
    }
    for (const e of lex.reverse) {
      if (e.hi.includes(q) || String(e.en).toLowerCase().includes(q)) {
        if (lex.entries.some(f => f.hi === e.hi && String(f.en).toLowerCase() === String(e.en).toLowerCase())) continue;
        out.push(`<div class="card">
          <div class="card-head"><b class="hi">${esc(e.hi)}</b> <span class="arrow">→</span> <b>${esc(e.en)}</b>
          <span class="pill">${esc(e.pos)}${e.gender ? ' · ' + e.gender : ''}</span></div>
          <div class="card-body">${esc(e.roman || '')}${e.note ? ' · ' + esc(e.note) : ''}</div>
        </div>`);
      }
      if (out.length > 90) break;
    }
    box.innerHTML = out.length ? out.join('') : '<p class="hint">No entry. Try the idiom tab or the meanings tab.</p>';
  }
  $('#dict-input').addEventListener('input', (e) => searchDict(e.target.value));

  // ------------------------------------------------------------ idioms
  function renderIdioms(q) {
    q = (q || '').trim().toLowerCase();
    const rows = DATA.idioms.idioms.filter(r => !q ||
      r.hi.includes(q) || r.roman.toLowerCase().includes(q) ||
      r.meaning.toLowerCase().includes(q) || r.english.toLowerCase().includes(q));
    $('#idiom-count').textContent = `${rows.length} of ${DATA.idioms.idioms.length}`;
    $('#idiom-list').innerHTML = rows.map(r => `
      <div class="card idiom">
        <div class="card-head"><b class="hi big">${esc(r.hi)}</b>
          <span class="pill">${esc(r.kind)}</span></div>
        <div class="roman">${esc(r.roman)}</div>
        <dl>
          <dt>शब्दार्थ</dt><dd>${esc(r.literal)}</dd>
          <dt>अर्थ</dt><dd>${esc(r.meaning)}</dd>
          <dt>English</dt><dd>${esc(r.english)}</dd>
          <dt>उदाहरण</dt><dd class="hi">${esc(r.example_hi)}<br><span class="en">${esc(r.example_en)}</span></dd>
          <dt class="anarth">अनर्थ</dt><dd class="anarth">${esc(r.anarth)}</dd>
        </dl>
      </div>`).join('');
  }
  $('#idiom-input').addEventListener('input', (e) => renderIdioms(e.target.value));

  // ------------------------------------------------------------ meanings
  function renderMeanings() {
    const m = DATA.meanings;
    const poly = m.polysemy.map(r => `
      <div class="card">
        <div class="card-head"><b class="hi big">${esc(r.word)}</b><span class="pill">${esc(r.roman)}</span></div>
        <div class="senses">${r.senses.map(s => `<div><b>${esc(s.en)}</b> <span class="when">when ${esc(s.when)}</span></div>`).join('')}</div>
        <div class="ex hi">${esc(r.example_hi)}</div>
        <div class="ex en">${esc(r.example_en)}</div>
        <div class="anarth"><b>अनर्थ</b> ${esc(r.anarth)}</div>
      </div>`).join('');
    const kin = table(['हिन्दी', 'English says', 'Precisely', 'अनर्थ'],
      m.kinship.map(r => [`<b class="hi">${esc(r.hi)}</b>`, esc(r.english_collapse), esc(r.precise), esc(r.anarth)]));
    const traps = table(['हिन्दी', 'Wrong', 'Right', 'Why'],
      m.traps.map(r => [`<b class="hi">${esc(r.hi)}</b>`, esc(r.wrong), esc(r.right), esc(r.why)]));
    $('#meanings-body').innerHTML = `
      <h3>One Hindi word, several English words <span class="count">${m.polysemy.length}</span></h3>
      ${poly}
      <h3>One English word, several Hindi relations <span class="count">${m.kinship.length}</span></h3>
      ${kin}
      <h3>Traps — where word-for-word translation is wrong <span class="count">${m.traps.length}</span></h3>
      ${traps}`;
  }

  // ------------------------------------------------------------ names
  function renderNames(q) {
    q = (q || '').trim().toLowerCase();
    const groups = DATA.names;
    const parts = [];
    for (const key of Object.keys(groups)) {
      if (key === 'flat' || key === 'note' || key === 'schema' || typeof groups[key] !== 'object') continue;
      const rows = Object.entries(groups[key]).filter(([en, hi]) => !q || en.includes(q) || hi.includes(q));
      if (!rows.length) continue;
      parts.push(`<h3>${key}</h3>` + table(['English', 'हिन्दी'],
        rows.map(([en, hi]) => [esc(en), `<b class="hi">${esc(hi)}</b>`])));
    }
    $('#names-body').innerHTML = parts.join('') || '<p class="hint">Nothing matched.</p>';
  }
  $('#names-input').addEventListener('input', (e) => renderNames(e.target.value));

  // ------------------------------------------------------------ boot
  const stats = {
    script: ['vowels','matras','consonants','nukta','signs','conjuncts','numerals','punctuation']
      .reduce((n, k) => n + (inv[k] || []).length, 0),
    words: lex.entries.length,
    reverse: lex.reverse.length,
    idioms: DATA.idioms.idioms.length,
    meanings: DATA.meanings.polysemy.length + DATA.meanings.kinship.length + DATA.meanings.traps.length,
    names: Object.keys(DATA.names.flat || {}).length
  };
  $('#stats').innerHTML = [
    ['script rows', stats.script], ['words en→hi', stats.words], ['words hi→en', stats.reverse],
    ['idioms', stats.idioms], ['meanings', stats.meanings], ['names', stats.names]
  ].map(([k, v]) => `<div class="stat"><b>${v}</b><span>${k}</span></div>`).join('');

  renderScript('vowels');
  searchDict('');
  renderIdioms('');
  renderMeanings();
  renderNames('');
  runTranslate();
  const hash = location.hash.slice(1);
  if (hash) showTab(hash);
})();
