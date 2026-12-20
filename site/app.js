/* Polyglotarium v5 — offline UI. No remote translation API or model is called. */
(function () {
  'use strict';
  const DATA = window.PACK_DATA;
  const LANG_REG = window.LANGUAGE_REGISTRY || {languages:[]};
  const LANGS = LANG_REG.languages || [];
  const CONCEPTS = window.CONCEPT_DATA || {concepts:[],lexicalizations:[]};
  const T = new Polyglot.Translator(DATA);
  const inv = DATA.devanagari;
  const lex = T.lex;
  const $ = s => document.querySelector(s);
  const $$ = s => Array.from(document.querySelectorAll(s));
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const byCode = code => LANGS.find(x => x.code === code);
  const label = lang => lang ? `${lang.name} · ${lang.nativeName}` : 'Unknown';
  const isReady = lang => !!(lang && lang.translationEnabled);

  // Navigation
  function showTab(name) {
    $$('.tab').forEach(t => t.classList.toggle('active', t.dataset.tab === name));
    $$('.panel').forEach(p => p.classList.toggle('active', p.id === 'panel-' + name));
    if (location.hash.slice(1) !== name) history.replaceState(null, '', '#' + name);
  }
  $$('.tab').forEach(t => t.addEventListener('click', () => showTab(t.dataset.tab)));

  // Themes: a saved explicit preference, with a real system option.
  const themeSelect = $('#theme-select');
  const media = window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null;
  function applyTheme(value) {
    const resolved = value === 'system' ? (media && media.matches ? 'dark' : 'light') : value;
    document.documentElement.dataset.theme = resolved;
    document.documentElement.style.colorScheme = ['dark','midnight'].includes(resolved) ? 'dark' : 'light';
    if (themeSelect && themeSelect.value !== value) themeSelect.value = value;
    try { localStorage.setItem('polyglotarium-theme', value); } catch (_) {}
  }
  let initialTheme = 'system';
  try { initialTheme = localStorage.getItem('polyglotarium-theme') || 'system'; } catch (_) {}
  applyTheme(initialTheme);
  if (themeSelect) themeSelect.addEventListener('change', () => applyTheme(themeSelect.value));
  if (media && media.addEventListener) media.addEventListener('change', () => {
    let pref='system'; try { pref=localStorage.getItem('polyglotarium-theme') || 'system'; } catch (_) {}
    if (pref === 'system') applyTheme('system');
  });

  // Translation controls. Auto-detection is script-based and intentionally conservative.
  const input = $('#tx-input'), output = $('#tx-output'), romanEl = $('#tx-roman'), notesEl = $('#tx-notes');
  const srcSel = $('#tx-source'), tgtSel = $('#tx-target');
  function detect(text) {
    const chars = [...String(text)].filter(c => /\p{L}/u.test(c));
    if (!chars.length) return 'en';
    const ranges = [
      ['hi', /[\u0900-\u097F]/u], ['bn', /[\u0980-\u09FF]/u], ['pa', /[\u0A00-\u0A7F]/u],
      ['gu', /[\u0A80-\u0AFF]/u], ['or', /[\u0B00-\u0B7F]/u], ['ta', /[\u0B80-\u0BFF]/u],
      ['te', /[\u0C00-\u0C7F]/u], ['kn', /[\u0C80-\u0CFF]/u], ['ml', /[\u0D00-\u0D7F]/u],
      ['ar', /[\u0600-\u06FF]/u], ['ru', /[\u0400-\u04FF]/u], ['zh', /[\u3400-\u9FFF]/u],
      ['ja', /[\u3040-\u30FF]/u], ['ko', /[\uAC00-\uD7AF]/u]
    ];
    for (const [code, rx] of ranges) if (chars.filter(c => rx.test(c)).length / chars.length > .25) return code;
    return 'en';
  }
  function fillLanguageSelects() {
    const opts = LANGS.map(l => `<option value="${esc(l.code)}">${esc(l.name)} — ${esc(l.nativeName)}</option>`).join('');
    srcSel.innerHTML = `<option value="auto">Auto-detect language</option>${opts}`;
    tgtSel.innerHTML = opts;
    srcSel.value = 'auto'; tgtSel.value = 'hi';
  }
  function setStatus(message, kind) {
    const el = $('#tx-status'); if (!el) return;
    el.textContent = message;
    el.dataset.kind = kind || 'info';
  }
  function updateLabels(src, tgt) {
    const s = byCode(src), t = byCode(tgt);
    $('#source-label').textContent = src === 'auto' ? 'Auto-detect' : s ? `${s.name} · ${s.nativeName}` : src;
    $('#target-label').textContent = t ? `${t.name} · ${t.nativeName}` : tgt;
    input.setAttribute('lang', src === 'auto' ? 'und' : src);
    output.setAttribute('lang', tgt || 'und');
    input.dir = (byCode(src) && byCode(src).direction.startsWith('rtl')) ? 'rtl' : 'ltr';
    output.dir = (byCode(tgt) && byCode(tgt).direction.startsWith('rtl')) ? 'rtl' : 'ltr';
    const genderOption = $('#speaker-gender');
    if (genderOption) genderOption.closest('.option-group').style.display = [src,tgt].some(c => c === 'hi') ? '' : 'none';
  }
  function renderResult(res) {
    output.textContent = res.text || '';
    romanEl.textContent = res.roman || '';
    $('#output-count').textContent = `${(res.text || '').length} chars`;
    const bits = [`<span class="pill">${esc(res.src)} → ${esc(res.tgt)}</span>`];
    (res.notes || []).forEach(n => bits.push(`<div class="note">${esc(n)}</div>`));
    if (res.unknowns && res.unknowns.length) bits.push(`<div class="note warn">Unmatched words: ${esc(res.unknowns.join(', '))}</div>`);
    if (res.segments && res.segments.length > 1) bits.push(`<div class="note">Processed ${res.segments.length} sentence segments.</div>`);
    notesEl.innerHTML = bits.join('');
  }
  function runTranslate() {
    const raw = input.value || '';
    $('#tx-char-count').textContent = `${raw.length.toLocaleString()} / 5,000`;
    if (raw.length > 5000) { setStatus('Please keep the input within 5,000 characters.', 'warning'); return; }
    if (!raw.trim()) { output.textContent=''; romanEl.textContent=''; notesEl.innerHTML=''; setStatus('Enter text to begin.', 'info'); return; }
    let src = srcSel.value;
    if (src === 'auto') src = detect(raw);
    let tgt = tgtSel.value;
    if (srcSel.value === 'auto' && src === tgt) { tgt = src === 'hi' ? 'en' : 'hi'; tgtSel.value = tgt; }
    updateLabels(srcSel.value, tgt);
    if (src === tgt) { output.textContent = raw; romanEl.textContent=''; notesEl.innerHTML='<div class="note">Source and target are the same language.</div>'; setStatus('Choose two different languages.', 'warning'); return; }
    if (!((src === 'en' && tgt === 'hi') || (src === 'hi' && tgt === 'en'))) {
      output.textContent = '';
      romanEl.textContent = '';
      notesEl.innerHTML = `<div class="note warn">This pair is registered, but its translation engine is not yet enabled. This pack currently contains a source-traceable research structure—not a validated translator. No third-party model or API is used as a fallback.</div>`;
      setStatus(`${label(byCode(src))} → ${label(byCode(tgt))}: research pack only; translation not enabled.`, 'warning');
      return;
    }
    try {
      const gender = $('#speaker-gender').value || 'm';
      const res = T.translate(raw.trim(), {src, tgt, gender, roman:true});
      renderResult(res);
      setStatus(`Translated with the local ${src.toUpperCase()} ⇄ ${tgt.toUpperCase()} reference engine.`, 'success');
    } catch (err) {
      output.textContent=''; romanEl.textContent='';
      notesEl.innerHTML=`<div class="note warn">${esc(err && err.message ? err.message : 'Translation could not be completed.')}</div>`;
      setStatus('Translation error. Check the input and try again.', 'error');
    }
  }
  fillLanguageSelects();
  $('#tx-go').addEventListener('click', runTranslate);
  input.addEventListener('input', runTranslate);
  srcSel.addEventListener('change', runTranslate);
  tgtSel.addEventListener('change', runTranslate);
  $('#speaker-gender').addEventListener('change', runTranslate);
  $('#tx-swap').addEventListener('click', () => {
    const s = srcSel.value === 'auto' ? detect(input.value) : srcSel.value;
    const t = tgtSel.value;
    srcSel.value = t; tgtSel.value = s;
    runTranslate();
  });
  $('#tx-clear').addEventListener('click', () => { input.value=''; runTranslate(); input.focus(); });
  $('#tx-paste').addEventListener('click', async () => {
    try { input.value = await navigator.clipboard.readText(); runTranslate(); input.focus(); }
    catch (_) { setStatus('Clipboard read is unavailable in this browser. Paste directly into the text box.', 'warning'); }
  });
  $('#tx-copy').addEventListener('click', async () => {
    const text = output.textContent || '';
    if (!text) return setStatus('There is no translation to copy yet.', 'warning');
    try { await navigator.clipboard.writeText(text); setStatus('Translation copied.', 'success'); }
    catch (_) { setStatus('Clipboard access is unavailable. Select and copy the result manually.', 'warning'); }
  });
  $('#tx-speak').addEventListener('click', () => {
    const text = output.textContent || '';
    if (!text || !('speechSynthesis' in window)) return setStatus('Speech output is not supported in this browser.', 'warning');
    speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = tgtSel.value;
    speechSynthesis.speak(utter);
  });
  $$('.sample').forEach(b => b.addEventListener('click', () => {
    input.value = b.textContent.trim();
    const c = detect(input.value); srcSel.value = c; tgtSel.value = c === 'hi' ? 'en' : 'hi'; runTranslate();
  }));

  // Language registry with status and source notes.
  function readinessClass(l) { return l.translationEnabled ? 'ready' : (l.status === 'scaffold_with_legacy_data' ? 'scaffold' : 'research'); }
  function renderLanguages() {
    const q = ($('#language-search').value || '').trim().toLowerCase();
    const filter = $('#language-filter').value;
    const items = LANGS.filter(l => {
      const text = [l.name,l.nativeName,l.code,l.script,l.family,l.summary].join(' ').toLowerCase();
      return (!q || text.includes(q)) && (filter === 'all' || readinessClass(l) === filter);
    });
    $('#language-count').textContent = `${items.length} / ${LANGS.length} languages`;
    $('#language-list').innerHTML = items.map(l => `<button class="card language-card" data-code="${esc(l.code)}" type="button">
      <div class="card-head"><b>${esc(l.name)}</b><span class="pill">${esc(l.code)}</span></div>
      <div class="language-native">${esc(l.nativeName)}</div>
      <div class="card-body">${esc(l.script)} · ${esc(l.family)}</div>
      <span class="status ${l.translationEnabled?'live':'seed'}">${l.translationEnabled?'Reference translator active':l.status==='scaffold_with_legacy_data'?'Legacy scaffold + research':'Research structure only'}</span>
    </button>`).join('') || '<p class="hint">No languages match this search.</p>';
    $$('#language-list [data-code]').forEach(b => b.addEventListener('click', () => showLanguageDetail(b.dataset.code)));
  }
  function showLanguageDetail(code) {
    const l = byCode(code); if (!l) return;
    const g = l.grammar || {};
    const notes = Array.isArray(g.notes) ? g.notes : [];
    const source = l.wikipediaUrl || '';
    const local = l.localWikipediaUrl || '';
    const packStatus = l.translationEnabled ? 'Bounded reference translation active' : 'Research scaffold — not translation-enabled';
    $('#language-detail').hidden = false;
    $('#language-detail').innerHTML = `<div class="detail-top"><div><span class="eyebrow">Language pack · ${esc(l.code)}</span><h3>${esc(l.name)} <span class="language-native">${esc(l.nativeName)}</span></h3><p>${esc(l.summary)}</p></div><button class="tool-btn" id="close-language-detail">Close</button></div>
      <div class="detail-grid">
        <div><span>Writing system</span><b>${esc(l.script)}</b></div><div><span>Language family</span><b>${esc(l.family)}</b></div><div><span>Basic word order</span><b>${esc(l.wordOrder)}</b></div><div><span>Direction</span><b>${esc(l.direction)}</b></div><div><span>Pack status</span><b>${esc(packStatus)}</b></div><div><span>Module architecture</span><b>29 modules · 1 pack</b></div>
      </div>
      <h4>Grammar research notes</h4><div class="detail-grid">
        ${[['Word order',g.word_order],['Gender',g.gender],['Number',g.number],['Case marking',g.case],['Verb system',g.verbs],['Adpositions',g.adpositions],['Pronouns',g.pronouns]].map(([k,v])=>`<div><span>${esc(k)}</span><b>${esc(v || 'Not yet researched')}</b></div>`).join('')}
      </div>
      ${notes.length?`<h4>Language-specific observations</h4><ul>${notes.map(n=>`<li>${esc(n)}</li>`).join('')}</ul>`:''}
      <h4>Wikipedia sources & source quality</h4><p class="subtle">${esc(l.sourceQuality || 'Source quality not assessed')}</p><p><b>${esc((l.nativeArticleAudit||{}).status||'not assessed')}</b> — ${esc((l.nativeArticleAudit||{}).note||'No local-language source audit note.')}</p><div class="source-links">${source?`<a href="${esc(source)}" target="_blank" rel="noopener">Grammar / language overview ↗</a>`:''}${local?`<a href="${esc(local)}" target="_blank" rel="noopener">${l.localWikipediaLanguage===l.code?'Native-language article':'Additional edition article ('+esc(l.localWikipediaLanguage||'other')+')'} ↗</a>`:''}</div>
      <p class="subtle">These are paraphrased research leads, not a complete grammar. All rules, paradigms, exceptions, dialects, example sentences and translation behavior require editorial and native-speaker validation.</p>`;
    $('#close-language-detail').addEventListener('click', () => { $('#language-detail').hidden=true; });
    $('#language-detail').scrollIntoView({behavior:'smooth',block:'nearest'});
  }
  $('#language-search').addEventListener('input', renderLanguages);
  $('#language-filter').addEventListener('change', renderLanguages);

  // Concept bridge, explicitly a small demo seed.
  function renderConcepts() {
    const q = ($('#concept-search').value || '').trim().toLowerCase();
    const rows = (CONCEPTS.concepts || []).filter(c => `${c.id} ${c.gloss_en}`.toLowerCase().includes(q));
    const lexRows = CONCEPTS.lexicalizations || [];
    $('#concepts-body').innerHTML = rows.map(c => {
      const entries = lexRows.filter(x => x.concept_id === c.id);
      return `<article class="card concept-card"><div class="card-head"><b>${esc(c.gloss_en)}</b><span class="pill">${esc(c.id)}</span></div>
        <div class="concept-lex">${entries.map(e=>`<div><b>${esc(e.language)}</b><span>${esc(e.lemma)}</span><small>${esc(e.pos || '')}${e.gloss?' · '+esc(e.gloss):''}</small></div>`).join('') || '<p class="hint">No lexicalizations stored yet.</p>'}</div></article>`;
    }).join('') || '<p class="hint">No concept matches.</p>';
  }
  $('#concept-search').addEventListener('input', renderConcepts);

  // Tables and script explorer
  function table(head, rows) {
    return `<div class="tablewrap"><table><thead><tr>${head.map(h=>`<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r=>`<tr>${r.map(c=>`<td>${c == null ? '—' : c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  }
  const SCRIPT_TABS = [['vowels','स्वर · vowels'],['matras','मात्राएँ · matras'],['consonants','व्यंजन · consonants'],['nukta','नुक़्ता · nukta'],['signs','संकेत · signs'],['conjuncts','संयुक्ताक्षर · conjuncts'],['numerals','अंक · numerals'],['punctuation','विराम · punctuation']];
  $('#script-tabs').innerHTML = SCRIPT_TABS.map(([k,n],i)=>`<button class="subtab${i===0?' active':''}" data-script="${k}">${n}</button>`).join('');
  function scriptTable(kind) {
    const rows = inv[kind] || [];
    if(kind==='vowels') return table(['अक्षर','IAST','नाम','English','Place','Example'],rows.map(v=>[`<b>${esc(v.char)}</b>`,esc(v.iast),esc(v.name),esc(v.name_en),`${esc(v.backness)}, ${esc(v.length)}`,`${esc(v.example)} — ${esc(v.meaning)}`]));
    if(kind==='matras') return table(['मात्रा','IAST','नाम','क के साथ'],rows.map(m=>[`<b>${esc(m.char)}</b>`,esc(m.iast||'—'),esc(m.name),esc(m.on_ka)]));
    if(kind==='consonants') return table(['अक्षर','IAST','स्थान','प्रकार','घोष','उदाहरण'],rows.map(c=>[`<b>${esc(c.char)}</b>`,esc(c.iast),esc(c.place),esc(c.manner),c.voiced?'voiced':'unvoiced',`${esc(c.example)} — ${esc(c.meaning)}`]));
    if(kind==='nukta') return table(['अक्षर','IAST','बना','उदाहरण'],rows.map(n=>[`<b>${esc(n.char)}</b>`,esc(n.iast),esc(n.derivation),`${esc(n.example)} — ${esc(n.meaning)}`]));
    if(kind==='signs') return table(['चिह्न','नाम','English','कार्य'],rows.map(s=>[`<b>${esc(s.char)}</b>`,esc(s.name),esc(s.name_en||''),esc(s.function)]));
    if(kind==='conjuncts') return table(['संयुक्ताक्षर','घटक','IAST','उदाहरण'],rows.map(c=>[`<b>${esc(c.char)}</b>`,esc((c.parts||[]).join(' + ')),esc(c.iast),`${esc(c.example)} — ${esc(c.meaning)}`]));
    if(kind==='numerals') return table(['अंक','मान','नाम','English'],rows.map(n=>[`<b>${esc(n.char)}</b>`,esc(n.value),esc(n.name_hi),esc(n.name_en)]));
    return table(['चिह्न','नाम','English','प्रयोग'],rows.map(p=>[esc(p.char),esc(p.name_hi),esc(p.name_en||''),esc(p.use)]));
  }
  function renderScript(kind) { $('#script-body').innerHTML=scriptTable(kind); $$('.subtab').forEach(b=>b.classList.toggle('active',b.dataset.script===kind)); }
  $$('#script-tabs .subtab').forEach(b=>b.addEventListener('click',()=>renderScript(b.dataset.script)));

  // Dictionary, idioms, polysemy and names
  function searchDict(q) {
    q=q.trim().toLowerCase(); const box=$('#dict-results');
    if(!q){box.innerHTML='<p class="hint">Type a word in English or Devanagari.</p>';return;}
    const out=[];
    for(const e of lex.entries){if(String(e.en).toLowerCase().includes(q)||String(e.hi).includes(q)){out.push(`<div class="card"><div class="card-head"><b>${esc(e.en)}</b> <span class="arrow">→</span> <b class="hi">${esc(e.hi)}</b><span class="pill">${esc(e.pos)}${e.gender?' · '+esc(e.gender):''}</span></div><div class="card-body">${e.plural?'plural: <b>'+esc(e.plural)+'</b>':''}${e.root?' · root: <b>'+esc(e.root)+'</b>':''}</div></div>`);} if(out.length>60)break;}
    for(const e of lex.reverse){if(String(e.hi).includes(q)||String(e.en).toLowerCase().includes(q)){if(lex.entries.some(f=>f.hi===e.hi&&String(f.en).toLowerCase()===String(e.en).toLowerCase()))continue;out.push(`<div class="card"><div class="card-head"><b class="hi">${esc(e.hi)}</b> <span class="arrow">→</span> <b>${esc(e.en)}</b><span class="pill">${esc(e.pos||'')}</span></div><div class="card-body">${esc(e.roman||'')}${e.note?' · '+esc(e.note):''}</div></div>`);}if(out.length>90)break;}
    box.innerHTML=out.join('')||'<p class="hint">No entry. Try the idiom or meanings tab.</p>';
  }
  $('#dict-input').addEventListener('input',e=>searchDict(e.target.value));
  function renderIdioms(q) {
    q=(q||'').trim().toLowerCase();const rows=DATA.idioms.idioms.filter(r=>!q||r.hi.includes(q)||r.roman.toLowerCase().includes(q)||r.meaning.toLowerCase().includes(q)||r.english.toLowerCase().includes(q));
    $('#idiom-count').textContent=`${rows.length} of ${DATA.idioms.idioms.length}`;
    $('#idiom-list').innerHTML=rows.map(r=>`<div class="card idiom"><div class="card-head"><b class="hi big">${esc(r.hi)}</b><span class="pill">${esc(r.kind)}</span></div><div class="roman">${esc(r.roman)}</div><dl><dt>शब्दार्थ</dt><dd>${esc(r.literal)}</dd><dt>अर्थ</dt><dd>${esc(r.meaning)}</dd><dt>English</dt><dd>${esc(r.english)}</dd><dt>उदाहरण</dt><dd class="hi">${esc(r.example_hi)}<br><span class="en">${esc(r.example_en)}</span></dd><dt class="anarth">अनर्थ</dt><dd class="anarth">${esc(r.anarth)}</dd></dl></div>`).join('');
  }
  $('#idiom-input').addEventListener('input',e=>renderIdioms(e.target.value));
  function renderMeanings() {
    const m=DATA.meanings;
    const poly=m.polysemy.map(r=>`<div class="card"><div class="card-head"><b class="hi big">${esc(r.word)}</b><span class="pill">${esc(r.roman)}</span></div><div class="senses">${r.senses.map(s=>`<div><b>${esc(s.en)}</b> <span class="when">when ${esc(s.when)}</span></div>`).join('')}</div><div class="ex hi">${esc(r.example_hi)}</div><div class="ex en">${esc(r.example_en)}</div><div class="anarth"><b>अनर्थ</b> ${esc(r.anarth)}</div></div>`).join('');
    $('#meanings-body').innerHTML=`<h3>One Hindi word, several English words <span class="count">${m.polysemy.length}</span></h3>${poly}<h3>One English word, several Hindi relations <span class="count">${m.kinship.length}</span></h3>${table(['हिन्दी','English says','Precisely','अनर्थ'],m.kinship.map(r=>[`<b class="hi">${esc(r.hi)}</b>`,esc(r.english_collapse),esc(r.precise),esc(r.anarth)]))}<h3>Traps — where word-for-word translation is wrong <span class="count">${m.traps.length}</span></h3>${table(['हिन्दी','Wrong','Right','Why'],m.traps.map(r=>[`<b class="hi">${esc(r.hi)}</b>`,esc(r.wrong),esc(r.right),esc(r.why)]))}`;
  }
  function renderNames(q) {
    q=(q||'').trim().toLowerCase();const groups=DATA.names,parts=[];
    for(const key of Object.keys(groups)){if(['flat','note','schema'].includes(key)||typeof groups[key]!=='object')continue;const rows=Object.entries(groups[key]).filter(([en,hi])=>!q||en.toLowerCase().includes(q)||hi.includes(q));if(rows.length)parts.push(`<h3>${esc(key)}</h3>`+table(['English','हिन्दी'],rows.map(([en,hi])=>[esc(en),`<b class="hi">${esc(hi)}</b>`])));}
    $('#names-body').innerHTML=parts.join('')||'<p class="hint">Nothing matched.</p>';
  }
  $('#names-input').addEventListener('input',e=>renderNames(e.target.value));

  // Initial counts and first render
  const stats={script:['vowels','matras','consonants','nukta','signs','conjuncts','numerals','punctuation'].reduce((n,k)=>n+(inv[k]||[]).length,0),concepts:(CONCEPTS.concepts||[]).length,idioms:DATA.idioms.idioms.length,names:Object.keys(DATA.names.flat||{}).length};
  $('#hero-metrics').innerHTML=[['Languages',LANGS.length],['Pack modules',29],['Concept seeds',stats.concepts],['Hindi idioms',stats.idioms]].map(([k,v])=>`<div class="metric"><b>${v}</b><span>${esc(k)}</span></div>`).join('');
  renderLanguages();renderConcepts();renderScript('vowels');searchDict('');renderIdioms('');renderMeanings();renderNames('');runTranslate();
  const hash=location.hash.slice(1);if(hash && $('#panel-'+hash))showTab(hash);
})();
