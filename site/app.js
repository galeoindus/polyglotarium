/* Polyglotarium — browser UI. Data is inlined at build time; no network calls. */

(function () {
  'use strict';

  const DATA = window.PACK_DATA;
  const T = new Polyglot.Translator(DATA);
  const inv = DATA.devanagari;
  const lex = T.lex;

  const $ = (s) => document.querySelector(s);
  const $$ = (s) => Array.from(document.querySelectorAll(s));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // ---------------------------------------------------------------- concept bridge
  const CONCEPTS = new Map(DATA.concepts.concepts.map(c => [c.id, c]));
  const WORD = { en: new Map(), hi: new Map() };
  const BY_CONCEPT = new Map();
  for (const row of DATA.enConcepts.entries) WORD.en.set(row.en.toLowerCase(), row);
  for (const row of DATA.hiConcepts.entries) WORD.hi.set(row.hi, row);
  for (const [code, map] of Object.entries(WORD)) {
    for (const [word, row] of map) {
      if (!BY_CONCEPT.has(row.concept)) BY_CONCEPT.set(row.concept, {});
      BY_CONCEPT.get(row.concept)[code] = word;
    }
  }
  const hasBridge = (a, b) => [a, b].every(c => WORD[c] && WORD[c].size);

  function bridgeWord(word, src, tgt) {
    const clean = word.replace(/[^\w\u0900-\u097F-]/g, '').toLowerCase();
    const cands = [clean];
    for (const s of ['ों', 'ें', 'े', 'ी', 'ा', 's', 'es', 'ed', 'ing']) {
      if (clean.endsWith(s) && clean.length > s.length + 1) cands.push(clean.slice(0, -s.length));
    }
    for (const c of cands) {
      const row = WORD[src].get(c);
      if (row) {
        const other = BY_CONCEPT.get(row.concept) || {};
        if (other[tgt]) return other[tgt];
      }
    }
    return null;
  }

  function bridgeText(text, src, tgt) {
    const words = text.trim().split(/\s+/).filter(Boolean);
    const out = [];
    const unknown = [];
    for (const w of words) {
      const hit = bridgeWord(w, src, tgt);
      if (hit) out.push(hit); else { unknown.push(w); out.push(w); }
    }
    return { text: out.join(' '), coverage: (words.length - unknown.length) / Math.max(words.length, 1), unknown };
  }

  // ---------------------------------------------------------------- tabs
  function showTab(name) {
    $$('.tab').forEach(t => t.classList.toggle('active', t.dataset.tab === name));
    $$('.panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + name));
    if (location.hash.slice(1) !== name) history.replaceState(null, '', '#' + name);
  }
  $$('.tab').forEach(t => t.addEventListener('click', () => showTab(t.dataset.tab)));

  // ---------------------------------------------------------------- translate
  let dirMode = 'auto';
  let gender = 'm';
  const input = $('#input');
  const out = $('#out');

  const detect = (text) => {
    const letters = [...text].filter(c => /\p{L}/u.test(c));
    if (!letters.length) return 'en';
    const dev = letters.filter(c => c >= '\u0900' && c <= '\u097F').length;
    return dev / letters.length >= 0.4 ? 'hi' : 'en';
  };

  function run() {
    const text = input.value.trim();
    out.textContent = '';
    $('#roman').textContent = '';
    $('#notes').innerHTML = '';
    if (!text) return;

    let src = dirMode === 'auto' ? detect(text) : dirMode;
    const pair = $('#pair-select').value;
    let tgt = src === 'en' ? 'hi' : 'en';
    if (pair && pair !== 'en-hi') {
      const [a, b] = pair.split('-');
      if (src === a) tgt = b; else if (src === b) tgt = a; else { src = a; tgt = b; }
    }

    const notes = [];
    let result;
    if ((src === 'en' && tgt === 'hi') || (src === 'hi' && tgt === 'en')) {
      result = T.translate(text, { src, tgt, gender, roman: true });
      $('#engine-pill').textContent = 'sentence engine';
    } else if (hasBridge(src, tgt)) {
      const b = bridgeText(text, src, tgt);
      result = { text: b.text, roman: '', notes: [], unknowns: b.unknown };
      notes.push(`concept bridge · coverage ${(b.coverage * 100).toFixed(0)}% · word order not reordered for this pair`);
      $('#engine-pill').textContent = 'concept bridge';
    } else {
      out.textContent = '—';
      notes.push('this pair has no pack yet; see the Languages tab');
      $('#engine-pill').textContent = 'no pack';
      $('#notes').innerHTML = notes.map(n => `<div class="note">${esc(n)}</div>`).join('');
      return;
    }

    out.textContent = result.text;
    out.setAttribute('lang', tgt === 'en' ? 'en' : 'hi');
    $('#roman').textContent = result.roman || '';
    const bits = [...notes, ...result.notes].map(n => `<div class="note">${esc(n)}</div>`);
    if (result.unknowns && result.unknowns.length) bits.push(`<div class="note warn">unknown: ${esc(result.unknowns.join(', '))}</div>`);
    $('#notes').innerHTML = bits.join('');
  }

  $('#go').addEventListener('click', run);
  input.addEventListener('input', () => { clearTimeout(input._t); input._t = setTimeout(run, 200); });
  $$('#pair-seg button').forEach(b => b.addEventListener('click', () => {
    dirMode = b.dataset.src;
    $$('#pair-seg button').forEach(x => x.classList.toggle('on', x === b));
    run();
  }));
  $$('#gender-seg button').forEach(b => b.addEventListener('click', () => {
    gender = b.dataset.gender;
    $$('#gender-seg button').forEach(x => x.classList.toggle('on', x === b));
    run();
  }));
  $$('.sample').forEach(b => b.addEventListener('click', () => { input.value = b.textContent; run(); }));

  // ---------------------------------------------------------------- script
  const SCRIPT = [
    ['vowels', 'vowels'], ['matras', 'matras'], ['consonants', 'consonants'], ['nukta', 'nukta'],
    ['signs', 'signs'], ['conjuncts', 'conjuncts'], ['numerals', 'numerals'], ['punctuation', 'punctuation']
  ];
  $('#script-chips').innerHTML = SCRIPT.map(([k, label], i) =>
    `<button class="chip${i === 0 ? ' on' : ''}" data-script="${k}">${label}</button>`).join('');

  const table = (head, rows) => `<div class="tw"><table><thead><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr></thead>
    <tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;

  function renderScript(kind) {
    const rows = inv[kind] || [];
    let body;
    if (kind === 'vowels') body = table(['letter', 'IAST', 'name', 'English', 'example'],
      rows.map(v => [`<b>${v.char}</b>`, v.iast, v.name, v.name_en, `${v.example} — ${v.meaning}`]));
    else if (kind === 'matras') body = table(['matra', 'IAST', 'name', 'on क'],
      rows.map(m => [`<b>${m.char}</b>`, m.iast || '—', m.name, m.on_ka]));
    else if (kind === 'consonants') body = table(['letter', 'IAST', 'place', 'manner', 'voice', 'example'],
      rows.map(c => [`<b>${c.char}</b>`, c.iast, c.place, c.manner, c.voiced ? 'voiced' : 'unvoiced', `${c.example} — ${c.meaning}`]));
    else if (kind === 'nukta') body = table(['letter', 'IAST', 'from', 'example'],
      rows.map(n => [`<b>${n.char}</b>`, n.iast, n.derivation, `${n.example} — ${n.meaning}`]));
    else if (kind === 'signs') body = table(['sign', 'name', 'English', 'function'],
      rows.map(s => [`<b>${s.char}</b>`, s.name, s.name_en || '', s.function]));
    else if (kind === 'conjuncts') body = table(['cluster', 'parts', 'IAST', 'example'],
      rows.map(c => [`<b>${c.char}</b>`, c.parts.join(' + '), c.iast, `${c.example} — ${c.meaning}`]));
    else if (kind === 'numerals') body = table(['digit', 'value', 'name', 'English'],
      rows.map(n => [`<b>${n.char}</b>`, n.value, n.name_hi, n.name_en]));
    else body = table(['sign', 'name', 'English', 'use'],
      rows.map(p => [p.char, p.name_hi, p.name_en || '', p.use]));
    $('#script-body').innerHTML = body;
    $$('#script-chips .chip').forEach(c => c.classList.toggle('on', c.dataset.script === kind));
  }
  $$('#script-chips .chip').forEach(c => c.addEventListener('click', () => renderScript(c.dataset.script)));

  // ---------------------------------------------------------------- dictionary
  function renderDict(q) {
    q = (q || '').trim().toLowerCase();
    if (!q) { $('#dict-body').innerHTML = '<p class="empty">Type a word in either script.</p>'; return; }
    const rows = [];
    for (const e of lex.entries) {
      if (String(e.en).toLowerCase().includes(q) || e.hi.includes(q)) {
        rows.push(`<div class="card"><div class="row"><b>${esc(e.en)}</b><span class="arrow">→</span>
          <b class="hi">${esc(e.hi)}</b><span class="pill">${esc(e.pos)}${e.gender ? ' · ' + e.gender : ''}</span></div>
          <div class="sub">${e.plural ? 'plural ' + esc(e.plural) : ''}${e.root ? ' · root ' + esc(e.root) : ''}
          ${e.tags && e.tags.length ? ' · ' + e.tags.map(t => `<span class="pill">${esc(t)}</span>`).join(' ') : ''}</div></div>`);
      }
      if (rows.length > 50) break;
    }
    $('#dict-body').innerHTML = rows.join('') || '<p class="empty">No entry. Try Concepts or Idioms.</p>';
  }
  $('#dict-input').addEventListener('input', e => renderDict(e.target.value));

  // ---------------------------------------------------------------- concepts
  function renderConcepts(q) {
    q = (q || '').trim().toLowerCase();
    const rows = [...CONCEPTS.values()].filter(c => !q || c.id.includes(q) || c.gloss.toLowerCase().includes(q)).slice(0, 60);
    $('#concept-body').innerHTML = rows.length ? table(['concept', 'gloss', 'हिन्दी', 'English'],
      rows.map(c => {
        const forms = BY_CONCEPT.get(c.id) || {};
        return [`<code>${esc(c.id)}</code>`, esc(c.gloss), `<b class="hi">${esc(forms.hi || '—')}</b>`, esc(forms.en || '—')];
      })) : '<p class="empty">No concept matched.</p>';
  }
  $('#concept-input').addEventListener('input', e => renderConcepts(e.target.value));

  // ---------------------------------------------------------------- idioms
  function renderIdioms(q) {
    q = (q || '').trim().toLowerCase();
    const rows = DATA.idioms.idioms.filter(r => !q || r.hi.includes(q) || r.roman.toLowerCase().includes(q)
      || r.meaning.toLowerCase().includes(q) || r.english.toLowerCase().includes(q));
    $('#idiom-body').innerHTML = rows.map(r => `
      <div class="card">
        <div class="row"><b class="hi big">${esc(r.hi)}</b><span class="pill">${esc(r.kind)}</span></div>
        <div class="sub">${esc(r.roman)}</div>
        <dl>
          <dt>शब्दार्थ</dt><dd>${esc(r.literal)}</dd>
          <dt>अर्थ</dt><dd>${esc(r.meaning)}</dd>
          <dt>English</dt><dd>${esc(r.english)}</dd>
          <dt>उदाहरण</dt><dd class="hi">${esc(r.example_hi)}<br><span class="sub">${esc(r.example_en)}</span></dd>
          <dt class="anarth">अनर्थ</dt><dd class="anarth">${esc(r.anarth)}</dd>
        </dl>
      </div>`).join('') || '<p class="empty">No idiom matched.</p>';
  }
  $('#idiom-input').addEventListener('input', e => renderIdioms(e.target.value));

  // ---------------------------------------------------------------- meanings
  function renderMeanings() {
    const m = DATA.meanings;
    const poly = m.polysemy.map(r => `
      <div class="card">
        <div class="row"><b class="hi big">${esc(r.word)}</b><span class="pill">${esc(r.roman)}</span></div>
        ${r.senses.map(s => `<div class="sub"><b>${esc(s.en)}</b> — when ${esc(s.when)}</div>`).join('')}
        <div class="hi" style="margin-top:6px">${esc(r.example_hi)}</div>
        <div class="sub">${esc(r.example_en)}</div>
        <div class="anarth" style="margin-top:6px"><b>अनर्थ</b> ${esc(r.anarth)}</div>
      </div>`).join('');
    $('#meanings-body').innerHTML = `
      <h2 style="margin-top:22px">One word, several meanings</h2>${poly}
      <h2 style="margin-top:26px">Kinship — what English collapses</h2>
      ${table(['हिन्दी', 'English says', 'precisely', 'अनर्थ'], m.kinship.map(r =>
        [`<b class="hi">${esc(r.hi)}</b>`, esc(r.english_collapse), esc(r.precise), esc(r.anarth)]))}
      <h2 style="margin-top:26px">Traps</h2>
      ${table(['हिन्दी', 'wrong', 'right', 'why'], m.traps.map(r =>
        [`<b class="hi">${esc(r.hi)}</b>`, esc(r.wrong), esc(r.right), esc(r.why)]))}`;
  }

  // ---------------------------------------------------------------- names
  function renderNames(q) {
    q = (q || '').trim().toLowerCase();
    const parts = [];
    for (const [key, group] of Object.entries(DATA.names)) {
      if (key === 'flat' || typeof group !== 'object' || Array.isArray(group)) continue;
      const rows = Object.entries(group).filter(([en, hi]) => !q || en.includes(q) || hi.includes(q));
      if (!rows.length) continue;
      parts.push(`<h2 style="margin-top:20px">${esc(key)}</h2>` +
        table(['English', 'हिन्दी'], rows.map(([en, hi]) => [esc(en), `<b class="hi">${esc(hi)}</b>`])));
    }
    $('#names-body').innerHTML = parts.join('') || '<p class="empty">Nothing matched.</p>';
  }
  $('#names-input').addEventListener('input', e => renderNames(e.target.value));

  // ---------------------------------------------------------------- languages
  function renderLanguages() {
    const langs = DATA.languages.languages;
    const withPack = langs.filter(l => l.pack).length;
    $('#language-metrics').innerHTML = [
      [langs.length, 'languages registered'], [withPack, 'with a pack'],
      [DATA.concepts.concepts.length, 'concepts'], [Object.keys(DATA.names.flat || {}).length, 'names']
    ].map(([v, k]) => `<div class="metric"><b>${v}</b><span>${k}</span></div>`).join('');

    $('#language-body').innerHTML = table(
      ['code', 'language', 'script', 'family', 'speakers', 'status'],
      langs.map(l => [`<code>${esc(l.code)}</code>`, `${esc(l.name)} <span class="hi">${esc(l.native)}</span>`,
        esc(l.script), esc(l.family),
        l.native_speakers_millions ? l.native_speakers_millions + 'M' : '—',
        `<span class="pill">${esc(l.status)}</span>`])) +
      `<p class="sub" style="margin-top:10px">Source: ${esc(DATA.languages.source)}</p>`;
  }

  // ---------------------------------------------------------------- boot
  const stats = [
    ['script rows', ['vowels', 'matras', 'consonants', 'nukta', 'signs', 'conjuncts', 'numerals', 'punctuation']
      .reduce((n, k) => n + (inv[k] || []).length, 0)],
    ['concepts', DATA.concepts.concepts.length],
    ['idioms', DATA.idioms.idioms.length],
    ['names', Object.keys(DATA.names.flat || {}).length],
    ['languages', DATA.languages.languages.length]
  ];
  $('#stats').innerHTML = stats.map(([k, v]) => `<div class="stat"><b>${v}</b>${k}</div>`).join('');

  // pair selector: en-hi is the sentence engine, everything else the bridge
  const pairs = [['en-hi', 'English ⇄ हिन्दी (sentence engine)']];
  if (hasBridge('hi', 'en')) pairs.push(['hi-en', 'same pair, other direction']);
  $('#pair-select').innerHTML = pairs.map(([v, label]) => `<option value="${v}">${label}</option>`).join('');

  renderScript('vowels');
  renderDict('');
  renderConcepts('');
  renderIdioms('');
  renderMeanings();
  renderNames('');
  renderLanguages();
  run();

  const hash = location.hash.slice(1);
  if (hash) showTab(hash);
})();
