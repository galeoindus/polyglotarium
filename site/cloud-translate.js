(() => {
  const panel = document.querySelector('#panel-translate');
  if (!panel || panel.dataset.cloudReady) return;
  panel.dataset.cloudReady = '1';
  const card = document.createElement('section');
  card.className = 'card';
  card.style.marginTop = '22px';
  card.innerHTML = `
    <div class="card-head"><strong>☁️ Cloud multilingual translator</strong><span class="pill">Cloudflare Workers AI</span></div>
    <p class="card-body">Use this for multilingual pairs beyond the local English–Hindi reference engine. Text is sent to your configured Worker endpoint.</p>
    <label class="card-body" for="cloud-api">Worker API URL</label>
    <input id="cloud-api" type="url" value="/api" placeholder="https://your-worker.workers.dev/api" style="width:100%;margin:5px 0 12px;padding:9px;border-radius:9px;background:var(--panel2);border:1px solid var(--line);color:var(--ink)">
    <div class="controls" style="margin:6px 0">
      <select id="cloud-source" aria-label="Source language"><option value="en">English</option></select>
      <span class="arrow">→</span>
      <select id="cloud-target" aria-label="Target language"><option value="hi">Hindi</option></select>
      <button class="btn" id="cloud-go">Translate in cloud</button>
    </div>
    <div id="cloud-output" style="min-height:56px;white-space:pre-wrap;padding:12px;border-radius:10px;background:var(--panel2);border:1px solid var(--line)">Cloud result will appear here.</div>
    <p id="cloud-status" class="card-body" aria-live="polite">Loading supported language catalogue…</p>`;
  panel.append(card);
  const $ = s => card.querySelector(s);
  const api = () => $('#cloud-api').value.trim().replace(/\/$/, '');
  const source = $('#cloud-source'), target = $('#cloud-target');
  async function loadLanguages() {
    try {
      const response = await fetch(`${api()}/languages`);
      if (!response.ok) throw new Error(`Language API returned ${response.status}`);
      const data = await response.json();
      const available = data.languages.filter(x => x.translationSupported);
      const options = available.map(x => `<option value="${String(x.code).replace(/[^a-z0-9-]/gi,'')}">${escapeHtml(x.name)} (${escapeHtml(x.nativeName)})</option>`).join('');
      source.innerHTML = options; target.innerHTML = options;
      source.value = 'en'; target.value = 'hi';
      $('#cloud-status').textContent = `${available.length} model-language options shown from ${data.count} Wikimedia language records. Catalog: ${data.source}.`;
    } catch (error) {
      $('#cloud-status').textContent = `Could not load languages: ${error.message}. Check that the Worker is deployed and the API URL is correct.`;
    }
  }
  function escapeHtml(value) { return String(value).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c])); }
  $('#cloud-go').addEventListener('click', async () => {
    const text = document.querySelector('#tx-input')?.value.trim() || '';
    if (!text) { $('#cloud-status').textContent = 'Enter text in the main input first.'; return; }
    const button = $('#cloud-go'); button.disabled = true; button.textContent = 'Translating…';
    $('#cloud-output').textContent = 'Working…';
    try {
      const response = await fetch(`${api()}/translate`, {method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({text,source:source.value,target:target.value})});
      const data = await response.json();
      if (!response.ok) throw new Error(data.message || data.error || `Request failed (${response.status})`);
      $('#cloud-output').textContent = data.translation;
      $('#cloud-status').textContent = `Translated with ${data.model} · ${data.provider}. Review important or sensitive translations before use.`;
    } catch (error) { $('#cloud-output').textContent = 'Translation unavailable.'; $('#cloud-status').textContent = error.message; }
    finally { button.disabled = false; button.textContent = 'Translate in cloud'; }
  });
  $('#cloud-api').addEventListener('change', loadLanguages);
  loadLanguages();
})();
