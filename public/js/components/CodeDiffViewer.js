// Side-by-side "vulnerable vs secure" code view used by language pack modules.
import { esc } from '../store.js';

export function renderCodeDiff(example) {
  if (!example) return '';
  return `<div class="code-diff">
    <figure class="bad"><figcaption>VULNERABLE</figcaption><pre><code>${esc(example.badCode)}</code></pre></figure>
    <figure class="good"><figcaption>SECURE</figcaption><pre><code>${esc(example.goodCode)}</code></pre></figure>
  </div>
  <p class="line-ref">${esc(example.rationale)}</p>`;
}
