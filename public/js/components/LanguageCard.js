// Language pack cards and the v2 pack detail dialog (modules, pitfalls, tooling).
import { $, esc } from '../store.js';
import { renderPackIcon, renderIcon } from '../icons.js';
import { renderCodeDiff } from './CodeDiffViewer.js';

function packCard(pack) {
  const mods = pack.modules || [];
  const pits = pack.securityPitfalls || [];
  const deep = pack.detailLevel === 'deep';
  const badges = [
    `<span class="pack-badge${deep ? ' deep' : ''}">${deep ? renderIcon('badgeCheck') : renderIcon('fileCode')}${deep ? 'Full coverage' : 'Baseline coverage'}</span>`,
    mods.length ? `<span class="pack-badge">${mods.length} MODULES</span>` : '',
    pits.length ? `<span class="pack-badge">${pits.length} RULES</span>` : '',
  ].join('');
  return `<article class="language-card pack-card" tabindex="0" role="button" data-pack-id="${esc(pack.id)}" aria-haspopup="dialog" aria-label="Open ${esc(pack.name)} pack details">
    <div class="language-card-top">
      <span class="family">${esc((pack.family || '-').toUpperCase())}</span>
      <span class="pack-icon">${renderPackIcon(pack.iconSvgId)}</span>
    </div>
    <h3>${esc(pack.name)} <small>${esc(pack.version === 'starter' ? 'starter' : pack.version)}</small></h3>
    <div class="extensions">.${esc((pack.extensions || []).join(' · .'))}</div>
    <p>${esc(pack.overview?.summary || '')}</p>
    <div class="tool-list"><b>TOOLS</b> · ${esc((pack.recommendedTools || []).join(' · '))}</div>
    <div class="pack-badges">${badges}</div>
  </article>`;
}

function packDetailHtml(pack) {
  const overview = pack.overview || {};
  const cards = [
    ['EXECUTION MODEL', overview.executionModel],
    ['MEMORY MANAGEMENT', overview.memoryManagement],
    ['PARADIGMS', (pack.paradigms || []).length ? pack.paradigms.join(' · ') : 'Catalog entry'],
    ['USE CASES', (overview.primaryUseCases || []).join(' · ')],
  ]
    .filter(([, v]) => v)
    .map(([k, v]) => `<article><b>${k}</b>${esc(v)}</article>`)
    .join('');

  const tooling = pack.tooling || {};
  const tools = [
    ['Linters', tooling.linters],
    ['Security scanners', tooling.securityScanners],
    ['Package managers', tooling.packageManagers],
  ]
    .filter(([, v]) => v && v.length)
    .map(([k, v]) => `<article><b>${k.toUpperCase()}</b>${esc(v.join(' · '))}</article>`)
    .join('');

  const modules = (pack.modules || [])
    .map(
      (m) => `<section class="pack-module">
        <h4>${esc(m.title)}<span class="difficulty ${esc(m.difficulty)}">${esc(m.difficulty)}</span></h4>
        <p>${esc(m.explanation)}</p>
        <ul>${(m.bestPractices || []).map((b) => `<li>${esc(b)}</li>`).join('')}</ul>
        ${renderCodeDiff(m.codeExample)}
      </section>`
    )
    .join('');

  const pitfalls = (pack.securityPitfalls || [])
    .map(
      (p) => `<article class="pack-pitfall">
        <div class="pitfall-head"><span class="defect-id">${esc(p.ruleId)}</span><span class="severity ${esc(String(p.severity || '').toLowerCase())}">${esc(p.severity)}</span><span class="pack-badge">${esc(p.cwe)}</span></div>
        <h4>${esc(p.title)}</h4>
        <p><b>Vulnerable:</b> <code>${esc(p.vulnerablePattern)}</code></p>
        <p><b>Secure fix:</b> <code>${esc(p.secureFix)}</code></p>
      </article>`
    )
    .join('');

  const families = (pack.commonDefectFamilies || []).length
    ? `<p class="line-ref"><b>Common defect families:</b> ${esc(pack.commonDefectFamilies.join(' · '))}</p>`
    : '';

  return `<div class="pack-dialog-head">
      <div><span class="eyebrow">LANGUAGE PACK · ${esc((pack.detailLevel || 'catalog').toUpperCase())} · ${esc(pack.version === 'starter' ? 'starter profile' : 'v' + pack.version)}</span><h2 id="pack-dialog-title">${esc(pack.name)}</h2>
      <p class="line-ref">${esc(pack.studyTopics || overview.summary)}</p></div>
      <button type="button" class="pack-dialog-close" data-pack-close aria-label="Close pack details">Close ✕</button>
    </div>
    <div class="pack-dialog-body">
      <div class="pack-overview">${cards}</div>
      ${tools ? `<div class="pack-overview">${tools}</div>` : ''}
      ${families}
      ${modules ? `<h3>Deep-dive modules (${pack.modules.length})</h3>${modules}` : '<p class="line-ref">This is a catalog-level profile: it carries the tooling, defect families and study topics. Deep-dive modules exist for Python, Rust, JavaScript, TypeScript, Go, C++, Java, SQL and Bash.</p>'}
      ${pitfalls ? `<h3>Security pitfalls (${pack.securityPitfalls.length})</h3>${pitfalls}` : ''}
    </div>`;
}

export function openPackDialog(pack) {
  const dialog = $('pack-dialog');
  if (!dialog || !pack) return;
  try {
    $('pack-dialog-content').innerHTML = packDetailHtml(pack);
  } catch (err) {
    console.error('pack detail failed', err);
    return;
  }
  dialog.setAttribute('aria-labelledby', 'pack-dialog-title');
  dialog.showModal();
  const title = dialog.querySelector('#pack-dialog-title');
  if (title) {
    title.setAttribute('tabindex', '-1');
    title.focus();
  }
  dialog.querySelector('[data-pack-close]')?.addEventListener('click', () => dialog.close());
}

export function renderLanguageCards(packs, onOpen) {
  const grid = $('language-grid');
  if (!grid) return;
  grid.innerHTML = packs.map(packCard).join('') || '<div class="loading-state">No language profiles match this search.</div>';
  grid.querySelectorAll('[data-pack-id]').forEach((card) => {
    const open = () => onOpen(packs.find((p) => p.id === card.dataset.packId));
    card.addEventListener('click', open);
    card.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        open();
      }
    });
  });
}

const packDialog = $('pack-dialog');
if (packDialog) {
  packDialog.addEventListener('click', (e) => {
    if (e.target === packDialog) packDialog.close();
  });
  packDialog.addEventListener('close', () => {
    const content = $('pack-dialog-content');
    if (content) content.innerHTML = '';
  });
}
