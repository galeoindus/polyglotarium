// Defect rule cards (RuleInspector) - renders the 94-rule catalog.
import { esc } from '../store.js';
import { renderIcon } from '../icons.js';

export function renderRuleCards(rules) {
  if (!rules.length) return '<div class="loading-state">No defect rules match this filter.</div>';
  return rules
    .map(
      (r) => `<article class="defect-card">
        <div class="defect-card-top"><span class="defect-id">${esc(r.id)}</span><span class="severity ${esc(r.severity)}">${renderIcon(r.severity === 'critical' ? 'shieldAlert' : r.severity === 'high' ? 'alertTriangle' : r.severity === 'low' ? 'checkCircle' : 'info')}${esc(r.severity)}</span></div>
        <h3>${esc(r.title)}</h3>
        <div class="defect-meta">${esc(r.language)} · ${esc(r.family)}</div>
        <p>${esc(r.description)}</p>
        <p class="defect-fix"><b>Remediation:</b> ${esc(r.remediation)}</p>
        <div class="defect-bottom"><span>TOOL · ${esc(r.recommended_tool)}</span><span class="rule-confidence">${esc(r.confidence || '-')}</span><span class="rule-status ${r.implementation_status !== 'Catalog only' ? 'active' : ''}">${esc(r.implementation_status)}</span></div>
      </article>`
    )
    .join('');
}
