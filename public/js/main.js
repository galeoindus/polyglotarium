// Entry point: loads the catalogs, wires Code Lab, repo scanner, knowledge,
// chat and certificate views. Imported as an ES module from index.html.
import { $, esc, state, toast, getJson, postJson } from './store.js';
import { hydrateIcons } from './icons.js';
import { initHeader, showView } from './components/Header.js';
import { renderLanguageCards, openPackDialog } from './components/LanguageCard.js';
import { renderRuleCards } from './components/RuleInspector.js';

initHeader();

const sampleCode = {
  javascript: `// Demonstration only: intentionally includes review findings.\nconst api_key = "DEMO_KEY_1234567890";\nfunction render(userInput) {\n  document.querySelector("#output").innerHTML = userInput;\n  console.log("rendered", userInput);\n  return eval(userInput);\n}\ntry { render(location.hash); } catch (error) { }`,
  python: `import pickle\nimport subprocess\n\nAPI_TOKEN = "DEMO_TOKEN_1234567890"\n\ndef load_user(blob):\n    try:\n        return pickle.loads(blob)\n    except:\n        print("failed")\n\ndef run(command):\n    subprocess.run(command, shell=True)`,
  rust: `fn lookup(input: &str) -> String {\n    let result = parse(input);\n    let value = result.unwrap();\n    unsafe {\n        // Review every unsafe operation and document invariants.\n    }\n    value\n}`,
  sql: `SELECT * FROM users WHERE name = '" + user_input + "';`,
};

/* ---------------- Code Lab ---------------- */
function updateCount() {
  $('char-count').textContent = `${$('code-input').value.length.toLocaleString()} chars`;
}
$('load-sample').addEventListener('click', () => {
  const lang = $('code-language').value;
  $('code-input').value = sampleCode[lang] || `// No built-in sample for ${lang}. Paste your own code here.`;
  updateCount();
  toast('Sample code loaded. It intentionally contains review findings.');
});
$('code-input').addEventListener('input', updateCount);
$('analyze-btn').addEventListener('click', async () => {
  const code = $('code-input').value;
  const language = $('code-language').value;
  if (!code.trim()) return toast('Paste code or load the sample first.');
  $('analyze-btn').disabled = true;
  $('analyze-btn').textContent = 'Analyzing...';
  $('report-state').textContent = 'RUNNING';
  $('analysis-results').innerHTML =
    '<div class="empty-state"><div class="empty-glyph">⌁</div><b>Analyzing source</b><p>Running the heuristic rules engine.</p></div>';
  try {
    const result = await postJson('/api/analyze', { code, language });
    renderAnalysis(result);
    $('report-state').textContent = 'COMPLETE';
    $('report-state').classList.add('done');
  } catch (err) {
    $('analysis-results').innerHTML = `<div class="empty-state"><b>Analysis unavailable</b><p>${esc(err.message)}</p></div>`;
    $('report-state').textContent = 'ERROR';
    toast(err.message);
  } finally {
    $('analyze-btn').disabled = false;
    $('analyze-btn').innerHTML = 'Analyze code <span>→</span>';
  }
});

function renderAnalysis(data) {
  const s = data.summary || {};
  const findings = data.findings || [];
  let html = `<div class="result-summary"><div class="summary-chip"><b>${s.total || 0}</b><span>TOTAL</span></div><div class="summary-chip"><b>${s.critical || 0}</b><span>CRITICAL</span></div><div class="summary-chip"><b>${s.high || 0}</b><span>HIGH</span></div><div class="summary-chip"><b>${(s.medium || 0) + (s.low || 0)}</b><span>MED / LOW</span></div></div>`;
  html += `<p class="line-ref">Engine: ${esc(data.engine)} · ${esc(data.notice)}<br>Active rules: ${esc(data.implemented_rule_count || 18)} / ${esc(data.catalog_rule_count || 94)} catalog entries<br>Configured rule coverage: ${esc((data.rule_coverage || []).join(', '))}</p>`;
  if (!findings.length) {
    html += '<div class="empty-state"><b>No configured heuristic matched this snippet</b><p>This is not proof that the code is defect-free. Run native tools, tests and review.</p></div>';
  }
  findings.forEach((f) => {
    html += `<article class="finding ${esc(f.severity)}"><div class="finding-top"><b>${esc(f.title)}</b><span class="severity ${esc(f.severity)}">${esc(f.severity)}</span></div><p>${esc(f.message)}</p><div class="line-ref">${esc(f.rule)} · line ${f.line}, column ${f.column} · confidence ${esc(f.confidence)}</div><p class="fix"><b>Suggested remediation:</b> ${esc(f.recommendation)}</p></article>`;
  });
  $('analysis-results').innerHTML = html;
}

/* ---------------- Repository scanner ---------------- */
function renderRepoProgress(job) {
  const labels = {
    queued: 'Waiting in the scan queue',
    'partial-clone': 'Reading repository metadata',
    'materializing-selected-blobs': 'Fetching selected source files',
    'running-analyzers': 'Running security and quality analyzers',
    complete: 'Scan complete',
    failed: 'Scan failed',
    'runner-restarted': 'Runner restarted',
  };
  const pct = Math.max(0, Math.min(100, Number(job.progress) || 0));
  $('repo-output').innerHTML = `<div class="repo-progress"><div class="repo-progress-top"><div><span class="eyebrow">SCAN JOB ${esc(job.job_id || '')}</span><h3>${esc(labels[job.stage] || job.stage || 'Processing scan')}</h3><p>${esc(job.status || 'running')} · ${pct}%</p></div><div class="repo-spinner" aria-label="Scan in progress"></div></div><div class="repo-progress-track"><span style="width:${pct}%"></span></div><p class="form-footnote">This is a background scan. Keep this page open to receive live status. A saved scan is re-queued from the beginning after a runner restart; it is never marked clean automatically.</p></div>`;
}

function renderRepoReport(data) {
  state.repoReport = data;
  const s = data.summary || {};
  const inv = data.inventory || {};
  const tools = data.tools || [];
  const findings = data.findings || [];
  const bytes = (n) => {
    const v = Number(n) || 0;
    if (v >= 1024 ** 3) return `${(v / 1024 ** 3).toFixed(2)} GB`;
    if (v >= 1024 ** 2) return `${(v / 1024 ** 2).toFixed(1)} MB`;
    if (v >= 1024) return `${(v / 1024).toFixed(1)} KB`;
    return `${v} B`;
  };
  let html = `<div class="repo-report-head"><div><span class="eyebrow">REPOSITORY ANALYSIS REPORT</span><h2>${esc(data.repository || 'Repository')}</h2><p>Branch: ${esc(data.branch || 'default')} · Commit: <code>${esc(String(data.commit_sha || '').slice(0, 12))}</code> · ${esc(data.profile || 'standard')} profile</p></div><button class="secondary-btn" id="download-repo-report" type="button">Export JSON ↓</button></div>`;
  html += `<div class="repo-metric-grid"><div><b>${Number(s.total) || 0}</b><span>FINDINGS</span></div><div><b>${Number(s.critical) || 0}</b><span>CRITICAL</span></div><div><b>${Number(s.high) || 0}</b><span>HIGH</span></div><div><b>${Number(inv.files_materialized) || 0}</b><span>FILES SCANNED</span></div><div><b>${bytes(inv.source_bytes_materialized)}</b><span>SOURCE MATERIALIZED</span></div></div>`;
  const skip = inv.files_skipped || {};
  const skipped = Object.values(skip).reduce((a, b) => a + Number(b || 0), 0);
  html += `<div class="repo-coverage"><b>Coverage & limitations</b><p>Repository tree: ${bytes(inv.repository_tree_bytes)} · Source budget: ${bytes(inv.source_budget_bytes)} · Skipped files: ${skipped} · Partial clone: ${inv.partial_clone ? 'yes' : 'no'}</p><p>${esc(data.quality_notice || 'Findings require review; no findings do not prove safety.')}</p>`;
  if (data.coverage?.source_budget_reached) html += `<p class="coverage-warning">Source budget reached. Some eligible files were not materialized; this is a partial scan.</p>`;
  if (data.coverage?.scanner_failures) html += `<p class="coverage-warning">${data.coverage.scanner_failures} analyzer(s) failed or timed out. Review each tool status; failed checks are not passes.</p>`;
  html += `</div><div class="repo-tools"><div class="panel-head"><div><b>Analyzer pipeline</b><small>STATUS IS REPORTED PER TOOL</small></div></div><div class="repo-tool-grid">`;
  tools.forEach((t) => {
    const st = t.status || 'unknown';
    html += `<div class="repo-tool-card"><div><b>${esc(t.name)}</b><span class="tool-status ${esc(st)}">${esc(st.replaceAll('-', ' '))}</span></div><p>${esc(t.detail || '')}</p><small>${Number(t.findings_count) || 0} findings · ${Number(t.duration_ms) || 0} ms</small></div>`;
  });
  html += `</div></div><div class="repo-findings-head"><div><b>Findings</b><small>${findings.length} shown · needs review by default</small></div></div>`;
  if (!findings.length) html += `<div class="empty-state"><b>No findings were emitted by the analyzers that completed.</b><p>This is not a security certificate. Check missing tools, scan coverage, test/build status and the commit under review.</p></div>`;
  findings.forEach((f, i) => {
    const status = f.status || 'needs-review';
    html += `<article class="repo-finding ${esc(f.severity)}"><div class="repo-finding-top"><div><span class="finding-rule">${esc(f.scanner)} · ${esc(f.rule_id)}</span><h4>${esc(f.title)}</h4></div><span class="severity ${esc(f.severity)}">${esc(f.severity)}</span></div><p>${esc(f.message)}</p><div class="repo-finding-meta"><span>${esc(f.path || 'path unavailable')}${f.line ? `:${Number(f.line)}` : ''}</span><span>confidence: ${esc(f.confidence || 'medium')}</span><span class="triage-state ${esc(status)}">${esc(status.replaceAll('-', ' '))}</span></div>`;
    if (f.triage_rationale) html += `<p class="triage-rationale"><b>Review note:</b> ${esc(f.triage_rationale)} ${f.triage_expires_at ? `· expires ${esc(f.triage_expires_at)}` : ''}</p>`;
    if (status === 'needs-review') html += `<button class="triage-btn" type="button" data-triage-index="${i}" data-triage-verdict="false-positive">Mark false positive</button>`;
    else html += `<button class="triage-btn" type="button" data-triage-index="${i}" data-triage-verdict="needs-review">Reopen for review</button>`;
    html += `<button class="history-btn" type="button" data-history-index="${i}">Review history</button><div class="triage-history" data-history-content="${i}" hidden></div>`;
    html += `<input type="hidden" data-fingerprint-index="${i}" value="${esc(f.fingerprint || '')}"></article>`;
  });
  html += `<div class="repo-report-foot">${esc(data.execution_policy || '')}<br>${(data.limitations || []).map(esc).join(' · ')}</div>`;
  $('repo-output').innerHTML = html;
  $('download-repo-report')?.addEventListener('click', () => {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `mastercode-owl-${(data.scan_id || 'report').slice(0, 12)}.json`;
    a.click();
    URL.revokeObjectURL(url);
  });
  document.querySelectorAll('[data-triage-index]').forEach((btn) =>
    btn.addEventListener('click', async () => {
      const i = Number(btn.dataset.triageIndex);
      const finding = findings[i];
      const verdict = btn.dataset.triageVerdict || 'false-positive';
      const reason =
        verdict === 'needs-review'
          ? 'Why should this finding be reopened? Include the new evidence (minimum 20 characters).'
          : 'Why is this finding a false positive? Include evidence (minimum 20 characters).';
      const rationale = window.prompt(reason);
      if (rationale === null) return;
      if (rationale.trim().length < 20) return toast('A review rationale of at least 20 characters is required.');
      btn.disabled = true;
      btn.textContent = 'Saving review...';
      try {
        await postJson('/api/repo/triage', { fingerprint: finding.fingerprint, verdict, rationale: rationale.trim() });
        finding.status = verdict;
        finding.triage_rationale = rationale.trim();
        renderRepoReport(data);
        toast(verdict === 'needs-review' ? 'Finding reopened for review.' : 'False-positive review saved.');
      } catch (err) {
        btn.disabled = false;
        btn.textContent = verdict === 'needs-review' ? 'Reopen for review' : 'Mark false positive';
        toast(`Could not save review: ${err.message}`);
      }
    })
  );
  document.querySelectorAll('[data-history-index]').forEach((btn) =>
    btn.addEventListener('click', async () => {
      const i = Number(btn.dataset.historyIndex);
      const finding = findings[i];
      const host = document.querySelector(`[data-history-content="${i}"]`);
      if (!host) return;
      btn.disabled = true;
      btn.textContent = 'Loading history...';
      try {
        const result = await getJson(`/api/repo/triage/${encodeURIComponent(finding.fingerprint)}`);
        host.hidden = false;
        host.innerHTML =
          (result.events || [])
            .map(
              (event) =>
                `<div class="triage-history-row"><b>${esc(event.verdict.replaceAll('-', ' '))}</b><span>${esc(new Date(event.created_at).toLocaleString())}</span><p>${esc(event.rationale)}</p></div>`
            )
            .join('') || '<p>No review events yet.</p>';
        btn.textContent = 'Refresh review history';
      } catch (err) {
        btn.textContent = 'Review history';
        toast(`Could not load review history: ${err.message}`);
      } finally {
        btn.disabled = false;
      }
    })
  );
}

async function pollRepoJob(jobId) {
  state.repoJobId = jobId;
  sessionStorage.setItem('mco:lastRepoJobId', jobId);
  try {
    const job = await getJson(`/api/repo/jobs/${encodeURIComponent(jobId)}`);
    if (job.report) {
      renderRepoReport(job.report);
      sessionStorage.removeItem('mco:lastRepoJobId');
      return;
    }
    if (['queued', 'running'].includes(job.status)) {
      renderRepoProgress(job);
      state.repoPollTimer = setTimeout(() => pollRepoJob(jobId), 2500);
      return;
    }
    $('repo-output').innerHTML = `<div class="repo-report"><b>Scan ${esc(job.status)}</b><p>${esc(job.error || job.stage || 'No report was produced.')}</p><p>This is a runner/job failure, not evidence that the repository is invalid or useless.</p></div>`;
    sessionStorage.removeItem('mco:lastRepoJobId');
  } catch (err) {
    $('repo-output').innerHTML = `<div class="repo-report"><b>Could not retrieve scan progress</b><p>${esc(err.message)}</p><p>The job may still be stored by the runner. Reload after checking runner connectivity.</p></div>`;
  }
}

$('repo-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const repo_url = $('repo-url').value.trim();
  const branch = $('repo-branch').value.trim() || undefined;
  const profile = $('repo-profile').value;
  if (!repo_url) return;
  if (state.repoPollTimer) clearTimeout(state.repoPollTimer);
  $('repo-submit').disabled = true;
  $('repo-submit').textContent = 'Queueing scan...';
  $('repo-output').innerHTML =
    '<div class="empty-state"><b>Creating scan job</b><p>Validating repository and placing it in the isolated analysis queue.</p></div>';
  try {
    const job = await postJson('/api/repo/scan', { repo_url, branch, profile });
    if (!job.job_id) throw new Error(job.error || 'Runner did not return a job ID.');
    renderRepoProgress(job);
    await pollRepoJob(job.job_id);
  } catch (err) {
    $('repo-output').innerHTML = `<div class="repo-report"><b>Runner not ready or request failed</b><p>${esc(err.message)}</p><p>This error does not mean the repository is useless. Deploy the runner and configure matching authentication secrets.</p></div>`;
  } finally {
    $('repo-submit').disabled = false;
    $('repo-submit').innerHTML = 'Start scan <span>→</span>';
  }
});

/* ---------------- Language packs ---------------- */
function populateFamilies() {
  const sel = $('family-filter');
  const families = [...new Set(state.packs.map((p) => p.family))].sort();
  sel.innerHTML =
    '<option value="all">All ecosystems</option>' + families.map((f) => `<option value="${esc(f)}">${esc(f)}</option>`).join('');
}
function renderLanguages() {
  const q = ($('language-search')?.value || '').toLowerCase().trim();
  const family = $('family-filter')?.value || 'all';
  const rows = state.packs.filter(
    (p) =>
      (family === 'all' || p.family === family) &&
      [p.name, p.family, p.version, p.studyTopics, ...p.extensions, ...p.recommendedTools, ...p.commonDefectFamilies]
        .join(' ')
        .toLowerCase()
        .includes(q)
  );
  $('language-count').textContent = `${rows.length} / ${state.packs.length} PROFILES`;
  renderLanguageCards(rows, openPackDialog);
}
$('language-search').addEventListener('input', renderLanguages);
$('family-filter').addEventListener('change', renderLanguages);

/* ---------------- Defect library ---------------- */
function populateDefectLanguages() {
  const select = $('defect-language');
  const languages = [...new Set(state.rules.map((r) => r.language))].sort();
  select.innerHTML =
    '<option value="all">All languages</option>' + languages.map((l) => `<option value="${esc(l)}">${esc(l)}</option>`).join('');
}
function renderDefects() {
  if (!$('defect-grid')) return;
  const q = ($('defect-search')?.value || '').toLowerCase().trim();
  const lang = $('defect-language')?.value || 'all';
  const sev = $('defect-severity')?.value || 'all';
  const rows = state.rules.filter(
    (r) =>
      (lang === 'all' || r.language === lang) &&
      (sev === 'all' || r.severity === sev) &&
      [r.id, r.language, r.family, r.title, r.description, r.remediation, r.recommended_tool].join(' ').toLowerCase().includes(q)
  );
  $('defect-count').textContent = `${rows.length} / ${state.rules.length} RULES`;
  $('defect-grid').innerHTML = renderRuleCards(rows);
}
$('defect-search').addEventListener('input', renderDefects);
$('defect-language').addEventListener('change', renderDefects);
$('defect-severity').addEventListener('change', renderDefects);

/* ---------------- Knowledge library ---------------- */
function renderKnowledge() {
  const q = ($('knowledge-search')?.value || '').toLowerCase().trim();
  const rows = state.documents.filter((d) => [d.title, d.category, d.tags.join(' '), d.text].join(' ').toLowerCase().includes(q));
  $('knowledge-grid').innerHTML =
    rows
      .map(
        (d) => `<article class="knowledge-card"><span class="doc-tag">${esc(d.category.toUpperCase())} · ${esc(d.id)}</span><h3>${esc(d.title)}</h3><p>${esc(d.text.slice(0, 370))}...</p><a href="#owl-chat" data-chat-doc="${esc(d.id)}">ASK OWL ABOUT THIS ↗</a></article>`
      )
      .join('') || '<div class="loading-state">No knowledge documents match.</div>';
  document.querySelectorAll('[data-chat-doc]').forEach((a) =>
    a.addEventListener('click', (e) => {
      e.preventDefault();
      const doc = state.documents.find((d) => d.id === a.dataset.chatDoc);
      showView('owl-chat');
      $('chat-input').value = `Explain the key engineering practices in ${doc.title} and give me a practical checklist.`;
      $('chat-input').focus();
    })
  );
}
$('knowledge-search').addEventListener('input', renderKnowledge);

/* ---------------- Owl AI chat ---------------- */
function retrieve(question) {
  const words = [...new Set(question.toLowerCase().split(/[^a-z0-9+#.-]+/).filter((w) => w.length > 2))];
  const score = (hay) => words.reduce((n, w) => n + (hay.includes(w) ? 1 : 0), 0);
  const docs = state.documents.map((d) => ({
    score: score(`${d.title} ${d.category} ${d.tags.join(' ')} ${d.text}`.toLowerCase()),
    chunk: { id: d.id, title: d.title, text: d.text, url: null },
  }));
  const packs = state.packs.map((p) => ({
    score: score(`${p.name} ${p.family} ${p.studyTopics} ${p.commonDefectFamilies.join(' ')} ${p.recommendedTools.join(' ')}`.toLowerCase()),
    chunk: {
      id: `language-${p.id}`,
      title: `${p.name} language profile`,
      text: `${p.name} (${p.family}). File extensions: ${p.extensions.join(', ')}. Recommended tools: ${p.recommendedTools.join(', ')}. Common defect families: ${p.commonDefectFamilies.join(', ')}. Study topics: ${p.studyTopics}`,
      url: null,
    },
  }));
  const defectDocs = state.rules.map((r) => ({
    score: score(`${r.id} ${r.language} ${r.family} ${r.title} ${r.description} ${r.remediation} ${r.recommended_tool}`.toLowerCase()),
    chunk: {
      id: r.id,
      title: r.title,
      text: `${r.title} (${r.language}, ${r.severity}). ${r.description} Remediation: ${r.remediation} Recommended tool: ${r.recommended_tool}. Implementation status: ${r.implementation_status}.`,
      url: null,
    },
  }));
  return [...docs, ...packs, ...defectDocs]
    .filter((x) => x.score > 0)
    .sort((a, b) => b.score - a.score)
    .slice(0, 7)
    .map((x) => x.chunk);
}

function addMessage(role, text, sources = []) {
  const wrap = document.createElement('div');
  wrap.className = `chat-message ${role}`;
  const avatar = document.createElement('div');
  avatar.className = 'message-avatar';
  avatar.textContent = role === 'assistant' ? '✧' : 'ME';
  const bubble = document.createElement('div');
  bubble.className = 'message-bubble';
  const title = document.createElement('b');
  title.textContent = role === 'assistant' ? 'MasterCode Owl' : 'You';
  const para = document.createElement('p');
  para.textContent = text;
  bubble.append(title, para);
  if (sources.length) {
    const src = document.createElement('div');
    src.className = 'message-sources';
    sources.forEach((s) => {
      const a = document.createElement('a');
      a.textContent = s.title || s.id;
      if (s.url) {
        a.href = s.url;
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
      } else {
        a.href = '#knowledge';
        a.addEventListener('click', (e) => {
          e.preventDefault();
          showView('knowledge');
        });
      }
      src.appendChild(a);
    });
    bubble.appendChild(src);
  }
  wrap.append(avatar, bubble);
  $('chat-messages').appendChild(wrap);
  $('chat-messages').scrollTop = $('chat-messages').scrollHeight;
}

async function sendChat(question) {
  if (state.chatBusy || !question.trim()) return;
  state.chatBusy = true;
  addMessage('user', question);
  const context = retrieve(question);
  addMessage('assistant', 'Searching the platform knowledge and preparing a grounded response...');
  const placeholder = $('chat-messages').lastElementChild;
  try {
    const data = await postJson('/api/chat', { question, context });
    placeholder.remove();
    addMessage('assistant', data.answer || 'No answer returned.', data.sources || context.map((c) => ({ id: c.id, title: c.title })));
  } catch (err) {
    placeholder.remove();
    addMessage(
      'assistant',
      `I could not reach the AI service: ${err.message}. The local knowledge library is still available under Knowledge library.`
    );
  } finally {
    state.chatBusy = false;
  }
}
$('chat-form').addEventListener('submit', (e) => {
  e.preventDefault();
  const q = $('chat-input').value.trim();
  $('chat-input').value = '';
  sendChat(q);
});
$('chat-input').addEventListener('keydown', (e) => {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    $('chat-form').requestSubmit();
  }
});
document.querySelectorAll('[data-prompt]').forEach((b) =>
  b.addEventListener('click', () => {
    $('chat-input').value = b.dataset.prompt;
    $('chat-form').requestSubmit();
  })
);
$('clear-chat').addEventListener('click', () => {
  $('chat-messages').innerHTML = '';
  addMessage('assistant', 'Chat cleared. Ask a new question and I will retrieve relevant platform documents.');
});

/* ---------------- Certificate studio ---------------- */
$('cert-date').value = new Date().toISOString().slice(0, 10);
$('certificate-form').addEventListener('submit', (e) => {
  e.preventDefault();
  const name = $('cert-name').value.trim();
  const track = $('cert-track').value;
  const score = Number($('cert-score').value);
  const date = $('cert-date').value;
  if (!name || score < 0 || score > 100 || !date) return toast('Enter a valid name, score and date.');
  const id = `MCO-${new Date(date).getFullYear()}-${Math.random().toString(36).slice(2, 8).toUpperCase()}`;
  const d = new Date(`${date}T00:00:00`);
  const nice = d.toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric' });
  $('certificate-preview').innerHTML = `<div class="cert-placeholder"><div class="cert-ornament">✧</div><span>MASTER CODE OWL ACADEMY</span><h2>Certificate of Learning</h2><p>This certifies that</p><div class="cert-name">${esc(name)}</div><p>has completed the self-assessed learning track</p><b>${esc(track)}</b><p class="cert-meta">ASSESSMENT SCORE: ${score}% &nbsp; · &nbsp; COMPLETED ${esc(nice.toUpperCase())}</p><img src="/assets/owl-logo.png" alt="MasterCode Owl logo"><div class="cert-id">CERTIFICATE ID: ${id}<br>SELF-ASSESSMENT RECORD · NOT ACCREDITED</div><div class="cert-stamp">MASTER<br>CODE<br>OWL</div></div><button type="button" class="print-cert-btn" id="print-cert-btn">Print / Save as PDF ↗</button>`;
  toast('Certificate generated. Use the print control to save it as PDF.');
});
$('certificate-preview').addEventListener('click', (e) => {
  if (e.target && e.target.id === 'print-cert-btn') window.print();
});

/* ---------------- Boot ---------------- */
document.addEventListener('view:shown', (name) => {
  if (name === 'language-packs') renderLanguages();
  if (name === 'knowledge') renderKnowledge();
  if (name === 'owl-chat') $('chat-input').focus();
});

async function init() {
  try {
    const health = await getJson('/api/health');
    $('engine-status').textContent = `API ${health.version} online`;
  } catch {
    $('engine-status').textContent = 'Static UI loaded · API unavailable';
  }
  try {
    const [kb, packs, defects] = await Promise.all([
      getJson('/knowledge/index.json'),
      getJson('/knowledge/language-pack-details.json'),
      getJson('/knowledge/defect-rules.json'),
    ]);
    state.documents = kb.documents || [];
    state.packs = packs.packs || [];
    state.languages = state.packs;
    state.rules = defects.rules || [];
    $('code-language').innerHTML = state.packs.map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
    $('code-language').value = 'javascript';
    $('stat-languages').textContent = state.packs.length;
    $('stat-docs').textContent = String(state.documents.length).padStart(2, '0');
    $('stat-defects').textContent = state.rules.length;
    $('chat-source-status').textContent = `${state.documents.length} playbooks · ${state.packs.length} language packs · ${state.rules.length} defect rules indexed`;
    $('chat-ai-status').textContent = 'BINDING CONFIGURABLE';
    renderKnowledge();
    renderLanguages();
    populateFamilies();
    populateDefectLanguages();
    renderDefects();
    hydrateIcons(document);
    const savedJob = sessionStorage.getItem('mco:lastRepoJobId');
    if (savedJob) pollRepoJob(savedJob);
  } catch (err) {
    toast(`Knowledge files could not load: ${err.message}`);
  }
}

init();
