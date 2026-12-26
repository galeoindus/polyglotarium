// Entry point: loads the catalogs, wires Code Lab, repo scanner, knowledge,
// chat and certificate views. Imported as an ES module from index.html.
import { $, esc, state, toast, getJson, postJson } from './store.js';
import { hydrateIcons } from './icons.js';
import { initHeader, showView } from './components/Header.js';
import { renderLanguageCards, openPackDialog } from './components/LanguageCard.js';
import { renderRuleCards } from './components/RuleInspector.js';
import { analyzeSnippet } from './engine.js';
import { renderMarkdown } from './markdown.js';
import { initTheme, getTheme, toggleTheme } from './theme.js';

initHeader();

const sampleCode = {
  javascript: `// Demonstration only: intentionally includes review findings.\nconst api_key = "DEMO_KEY_1234567890";\nfunction render(userInput) {\n  document.querySelector("#output").innerHTML = userInput;\n  console.log("rendered", userInput);\n  return eval(userInput);\n}\ntry { render(location.hash); } catch (error) { }`,
  python: `import pickle\nimport subprocess\n\nAPI_TOKEN = "DEMO_TOKEN_1234567890"\n\ndef load_user(blob):\n    try:\n        return pickle.loads(blob)\n    except:\n        print("failed")\n\ndef run(command):\n    subprocess.run(command, shell=True)`,
  rust: `fn lookup(input: &str) -> String {\n    let result = parse(input);\n    let value = result.unwrap();\n    unsafe {\n        // Review every unsafe operation and document invariants.\n    }\n    value\n}`,
  sql: `SELECT * FROM users WHERE name = '" + userInput + "';\n-- injected when userInput is not parameterised`,
};

/* ---------------- Code Lab ---------------- */
function updateCount() {
  $('char-count').textContent = `${$('code-input').value.length.toLocaleString()} chars`;
}

const COMMENT_PREFIX = {
  python: '#', ruby: '#', bash: '#', yaml: '#', toml: '#', perl: '#', r: '#', elixir: '#',
  powershell: '#', dockerfile: '#', terraform: '#', makefile: '#', nim: '#', crystal: '#',
  sql: '--', lua: '--', haskell: '--', ada: '--', vhdl: '--', plsql: '--', elm: '--',
  html: '<!--', xml: '<!--', css: '/*', c: '//', cpp: '//', csharp: '//', java: '//',
  javascript: '//', typescript: '//', go: '//', rust: '//', swift: '//', kotlin: '//',
  scala: '//', dart: '//', php: '//', solidity: '//', zig: '//', odin: '//',
};

function sampleFor(language) {
  if (sampleCode[language]) return { code: sampleCode[language], builtIn: true };
  const prefix = COMMENT_PREFIX[language] || '//';
  const close = prefix === '/*' ? ' */' : prefix === '<!--' ? ' -->' : '';
  const label = state.packs.find((p) => p.id === language)?.name || language;
  return { code: `${prefix} ${label}: paste your own ${label} code here to analyse it.${close}`, builtIn: false };
}

$('load-sample').addEventListener('click', () => {
  const language = $('code-language').value;
  const { code, builtIn } = sampleFor(language);
  $('code-input').value = code;
  updateCount();
  toast(builtIn
    ? 'Sample code loaded. It intentionally contains review findings.'
    : 'No built-in sample for this language - loaded a placeholder comment. Paste your own code.');
});
$('code-input').addEventListener('input', updateCount);

async function runAnalysis() {
  const code = $('code-input').value;
  const language = $('code-language').value;
  if (!code.trim()) return toast('Paste code or load the sample first.');
  if (code.length > 30000) return toast('Snippet is too large. Limit: 30,000 characters.');
  $('analyze-btn').disabled = true;
  $('load-sample').disabled = true;
  $('analyze-btn').textContent = 'Analyzing...';
  $('report-state').textContent = 'RUNNING';
  $('report-state').classList.remove('done');
  $('analysis-results').setAttribute('aria-busy', 'true');
  $('code-input').readOnly = true;
  $('analysis-results').innerHTML =
    '<div class="empty-state" role="status"><div class="empty-glyph">⌁</div><b>Analyzing source</b><p>Running the heuristic rules engine.</p></div>';
  try {
    let result;
    try {
      result = await postJson('/api/analyze', { code, language });
    } catch (err) {
      if (err.code !== 'NO_API') throw err;
      result = analyzeSnippet(code, language);
      result.engine = 'heuristic-v1 (in-browser)';
    }
    renderAnalysis(result);
    $('report-state').textContent = 'COMPLETE';
    $('report-state').classList.add('done');
    $('editor-hint').textContent = `${result.findings.length} finding(s) in ${result.language || language}.`;
  } catch (err) {
    $('analysis-results').innerHTML = `<div class="empty-state"><b>Analysis unavailable</b><p>${esc(err.message)}</p></div>`;
    $('report-state').textContent = 'ERROR';
    $('report-state').classList.remove('done');
    toast(err.message);
  } finally {
    $('analyze-btn').disabled = false;
    $('load-sample').disabled = false;
    $('analyze-btn').innerHTML = 'Analyze code <span>→</span>';
    $('analysis-results').removeAttribute('aria-busy');
    $('code-input').readOnly = false;
  }
}
$('analyze-btn').addEventListener('click', runAnalysis);
$('code-input').addEventListener('keydown', (e) => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
    e.preventDefault();
    runAnalysis();
  }
});

function renderAnalysis(data) {
  if (!data || typeof data !== 'object' || !data.summary || !Array.isArray(data.findings)) {
    throw new Error('Unexpected analysis response.');
  }
  const s = data.summary;
  const findings = data.findings;
  let html = `<div class="result-summary"><div class="summary-chip"><b>${s.total || 0}</b><span>TOTAL</span></div><div class="summary-chip"><b>${s.critical || 0}</b><span>CRITICAL</span></div><div class="summary-chip"><b>${s.high || 0}</b><span>HIGH</span></div><div class="summary-chip"><b>${(s.medium || 0) + (s.low || 0)}</b><span>MED / LOW</span></div></div>`;
  html += `<p class="line-ref">Engine: ${esc(data.engine ?? 'unknown')} · ${esc(data.notice ?? '')}<br>Active rules: ${esc(data.implemented_rule_count ?? '-')} / ${esc(data.catalog_rule_count ?? '-')} catalog entries<br>Configured rule coverage: ${esc((data.rule_coverage || []).join(', ') || 'none reported')}</p>`;
  if (!findings.length) {
    html += '<div class="empty-state"><b>No configured heuristic matched this snippet</b><p>This is not proof that the code is defect-free. Run native tools, tests and review.</p></div>';
  }
  findings.forEach((f) => {
    html += `<article class="finding ${esc(f.severity)}"><div class="finding-top"><b>${esc(f.title)}</b><span class="severity ${esc(f.severity)}">${esc(f.severity)}</span></div><p>${esc(f.message)}</p><div class="line-ref">${esc(f.rule)} · line ${f.line}, column ${f.column} · confidence ${esc(f.confidence)}</div><p class="fix"><b>Suggested remediation:</b> ${esc(f.recommendation)}</p></article>`;
  });
  $('analysis-results').innerHTML = html;
}

/* ---------------- Repository scanner ---------------- */
function stageLabel(stage) {
  const labels = {
    queued: 'Waiting in the scan queue',
    'partial-clone': 'Reading repository metadata',
    'materializing-selected-blobs': 'Fetching selected source files',
    'materializing-first-shard': 'Fetching the first source shard',
    'running-analyzers': 'Running security and quality analyzers',
    'waiting-for-scan-capacity': 'Waiting for scan capacity',
    'recovered-after-restart': 'Resuming after a runner restart',
    'finalizing-report': 'Finalizing the report',
    complete: 'Scan complete',
    failed: 'Scan failed',
    'recovery-failed': 'Recovery failed',
  };
  if (!stage) return 'Processing scan';
  if (labels[stage]) return labels[stage];
  const shard = /^analyzing-shard-(\d+)-of-(\d+)$/.exec(stage);
  if (shard) return `Running analyzers (shard ${shard[1]} of ${shard[2]})`;
  return stage;
}

function renderRepoProgress(job) {
  const pct = Math.max(0, Math.min(100, Number(job.progress) || 0));
  const elapsed = Math.max(0, Number(job.elapsed_ms) || 0);
  const elapsedLabel = elapsed
    ? `${Math.floor(elapsed / 60000)}m ${Math.floor((elapsed % 60000) / 1000)}s elapsed`
    : 'Starting';
  $('repo-output').innerHTML = `<div class="repo-progress"><div class="repo-progress-top"><div><span class="eyebrow">SCAN JOB ${esc(job.job_id || '')}</span><h3>${esc(stageLabel(job.stage))}</h3><p>${esc(job.status || 'running')} · ${pct}% · ${elapsedLabel}</p></div><div class="repo-spinner" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pct}" aria-label="Scan progress ${pct}%"></div></div><div class="repo-progress-track" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pct}"><span style="width:${pct}%"></span></div><p class="form-footnote">The isolated runner is working in the background. You can navigate away or reload; the job ID is retained for recovery. A runner restart may re-queue an interrupted scan, and no missing/failed analyzer is treated as a pass.</p></div>`;
}

function isPublicRepositoryUrl(value) {
  try {
    const url = new URL(value);
    const parts = url.pathname.replace(/^\/+|\/+$/g, '').split('/');
    return url.protocol === 'https:' && ['github.com', 'gitlab.com'].includes(url.hostname) &&
      !url.username && !url.password && !url.port && !url.search && !url.hash &&
      parts.length === 2 && /^[A-Za-z0-9_.-]{1,100}$/.test(parts[0]) && /^[A-Za-z0-9_.-]{1,104}$/.test(parts[1]);
  } catch {
    return false;
  }
}

function renderRepoReport(data) {
  state.repoReport = data;
  const s = data.summary || {};
  const inv = data.inventory || {};
  const tools = data.tools || [];
  const findings = data.findings || [];
  const bytes = (n) => {
    const v = Number(n) || 0;
    if (v >= 1024 ** 3) return `${(v / 1024 ** 3).toFixed(2)} GiB`;
    if (v >= 1024 ** 2) return `${(v / 1024 ** 2).toFixed(1)} MiB`;
    if (v >= 1024) return `${(v / 1024).toFixed(1)} KiB`;
    return `${v} B`;
  };
  let html = `<div class="repo-report-head"><div><span class="eyebrow">REPOSITORY ANALYSIS REPORT</span><h2>${esc(data.repository || 'Repository')}</h2><p>Branch: ${esc(data.branch || 'default')} · Commit: <code>${esc(String(data.commit_sha || '').slice(0, 12))}</code> · ${esc(data.profile || 'standard')} profile</p></div><button class="secondary-btn" id="download-repo-report" type="button">Export JSON ↓</button></div>`;
  html += `<div class="repo-metric-grid"><div><b>${Number(s.total) || 0}</b><span>FINDINGS</span></div><div><b>${Number(s.critical) || 0}</b><span>CRITICAL</span></div><div><b>${Number(s.high) || 0}</b><span>HIGH</span></div><div><b>${Number(inv.files_materialized) || 0}</b><span>FILES SCANNED</span></div><div><b>${bytes(inv.source_bytes_materialized)}</b><span>SOURCE MATERIALIZED</span></div></div>`;
  const skip = inv.files_skipped || {};
  const skipped = Object.values(skip).reduce((a, b) => a + Number(b || 0), 0);
  const partial = inv.partial_clone_effective ?? inv.partial_clone ?? false;
  html += `<div class="repo-coverage"><b>Coverage & limitations</b><p>Repository tree: ${bytes(inv.repository_tree_bytes)} · Source budget: ${bytes(inv.source_budget_bytes)} · Skipped files: ${skipped} · Partial clone: ${partial ? 'yes' : 'no'}</p><p>${esc(data.quality_notice || 'Findings require review; no findings do not prove safety.')}</p>`;
  if (inv.partial_clone_warning) html += `<p class="coverage-warning">${esc(inv.partial_clone_warning)}</p>`;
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
    html += `<button class="history-btn" type="button" data-history-index="${i}">Review history</button><div class="triage-history" data-history-content="${i}" hidden></div></article>`;
  });
  html += `<div class="repo-report-foot">${esc(data.execution_policy || '')}<br>${(data.limitations || []).map(esc).join(' · ')}</div>`;
  $('repo-output').innerHTML = html;
  $('download-repo-report')?.addEventListener('click', () => {
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `mastercode-owl-${(data.scan_id || 'report').slice(0, 12)}.json`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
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
      if (!host.hidden) {
        host.hidden = true;
        btn.textContent = 'Review history';
        return;
      }
      btn.disabled = true;
      btn.textContent = 'Loading history...';
      try {
        const result = await getJson(`/api/repo/triage/${encodeURIComponent(finding.fingerprint)}`);
        host.hidden = false;
        host.innerHTML =
          (result.events || [])
            .map(
              (event) =>
                `<div class="triage-history-row"><b>${esc(String(event.verdict || 'unknown').replaceAll('-', ' '))}</b><span>${esc(new Date(event.created_at).toLocaleString())}</span><p>${esc(event.rationale)}</p></div>`
            )
            .join('') || '<p>No review events yet.</p>';
        btn.textContent = 'Hide review history';
      } catch (err) {
        btn.textContent = 'Review history';
        toast(`Could not load review history: ${err.message}`);
      } finally {
        btn.disabled = false;
      }
    })
  );
}

function describeRepoError(err) {
  if (err.code === 'NO_API' || err.status === 404 || err.status === 405) {
    return {
      title: 'Repository scanning is not available on this deployment',
      body: 'The /api/repo endpoints are not served here. Deploy the Worker or the Pages Functions and set ANALYSIS_RUNNER_URL and ANALYSIS_RUNNER_TOKEN.',
    };
  }
  if (err.status === 503) {
    return { title: 'The runner is not configured', body: err.message };
  }
  if (err.status === 429) {
    return { title: 'The scan queue is full', body: `${err.message} Retry in a few minutes.` };
  }
  if (err.status === 400 || err.status === 422) {
    return { title: 'The repository could not be queued', body: err.message };
  }
  return { title: 'Runner request failed', body: err.message };
}

function setScannerButtonAvailable(available, busy = false) {
  const button = $('repo-submit');
  if (!button) return;
  button.disabled = !available || busy;
  button.innerHTML = busy
    ? 'Queueing scan…'
    : available
      ? 'Start scan <span>→</span>'
      : 'Scanner unavailable';
}

function setRepoConnectionStatus(scanner, apiAvailable = true) {
  const stateName = apiAvailable ? (scanner?.state || 'not-configured') : 'api-unavailable';
  const connected = apiAvailable && Boolean(scanner?.reachable);
  const partial = connected && (stateName === 'partial');
  const banner = $('repo-connection-banner');
  const title = $('repo-connection-title');
  const detail = $('repo-connection-detail');
  const badge = $('repo-runner-badge');
  if (banner) banner.dataset.state = stateName;
  if (badge) badge.dataset.state = stateName;

  const labels = {
    online: ['Scanner online', scanner?.message || 'The isolated runner is ready.'],
    partial: ['Scanner online · partial toolset', scanner?.message || 'Some analyzers are not installed. They will be reported as missing, not passed.'],
    'not-configured': ['Scanner setup required', scanner?.message || 'The repository analysis runner is not configured for this deployment.'],
    unreachable: ['Scanner cannot be reached', scanner?.message || 'The runner URL is configured but the health check failed.'],
    'authentication-error': ['Scanner authentication failed', scanner?.message || 'The Pages project token does not match the runner token.'],
    unavailable: ['Scanner service unavailable', scanner?.message || 'The runner returned an error during its health check.'],
    'api-unavailable': ['API gateway unavailable', 'The Pages API is not responding. Static knowledge and local snippet checks remain available.'],
  };
  const copy = labels[stateName] || labels.unavailable;
  if (title) title.textContent = copy[0];
  if (detail) detail.textContent = copy[1];
  if (badge) {
    const badgeText = badge.querySelector('span');
    if (badgeText) badgeText.textContent = connected ? (partial ? 'PARTIAL' : 'ONLINE') : 'OFFLINE';
  }
  setScannerButtonAvailable(connected);
  if (connected && scanner?.missing_scanners?.length) {
    const list = scanner.missing_scanners.join(', ');
    if (detail) detail.textContent += ` Missing tools: ${list}.`;
  }
  return connected;
}

function renderPlatformHealth(health) {
  state.systemHealth = health;
  const apiAvailable = Boolean(health?.ok);
  const scanner = health?.repository_scanner || null;
  const ai = health?.ai || {};
  const aiReady = Boolean(ai.workers_ai) || Number(ai.openrouter_keys_configured) > 0;
  const card = $('engine-status-card');
  const statusText = $('engine-status');
  if (card) card.dataset.state = apiAvailable && scanner?.reachable ? 'online' : apiAvailable ? 'degraded' : 'offline';
  if (statusText) {
    statusText.textContent = !apiAvailable
      ? 'API unavailable · local mode'
      : scanner?.reachable
        ? `API online · scanner ${scanner.state === 'partial' ? 'partial' : 'online'}`
        : 'API online · scanner offline';
  }
  const aiStatus = $('chat-ai-status');
  if (aiStatus) aiStatus.textContent = aiReady ? 'AI READY' : 'LOCAL MODE';
  setRepoConnectionStatus(scanner, apiAvailable);
  state.systemHealthCheckedAt = Date.now();
}

async function checkSystemHealth(options = {}) {
  const button = $('repo-check-btn');
  const previous = button?.textContent;
  if (button) {
    button.disabled = true;
    button.textContent = 'Checking…';
  }
  try {
    const health = await getJson('/api/health');
    renderPlatformHealth(health);
    if (!options.silent) toast('Platform and scanner health check completed.');
    return health;
  } catch (err) {
    renderPlatformHealth({ ok: false, repository_scanner: { state: 'api-unavailable' }, ai: {} });
    if (!options.silent) toast(`Health check failed: ${err.message}`);
    return null;
  } finally {
    if (button) {
      button.disabled = false;
      button.textContent = previous || 'Check again';
    }
  }
}

$('repo-check-btn')?.addEventListener('click', () => checkSystemHealth());

function scheduleRepoPoll(jobId, token, delayMs, retryAttempt = 0) {
  if (state.repoPollTimer) clearTimeout(state.repoPollTimer);
  state.repoPollTimer = setTimeout(() => pollRepoJob(jobId, token, retryAttempt), delayMs);
}

async function pollRepoJob(jobId, token, retryAttempt = 0) {
  state.repoJobId = jobId;
  try { sessionStorage.setItem('mco:lastRepoJobId', jobId); } catch { /* Storage may be disabled. */ }
  const started = state.repoPollStartedAt || Date.now();
  try {
    const job = await getJson(`/api/repo/jobs/${encodeURIComponent(jobId)}`);
    if (token !== state.repoPollToken) return;
    retryAttempt = 0;
    if (job.report) {
      if (state.repoPollTimer) clearTimeout(state.repoPollTimer);
      renderRepoReport(job.report);
      try { sessionStorage.removeItem('mco:lastRepoJobId'); } catch { /* Storage may be disabled. */ }
      state.repoJobId = null;
      return;
    }
    if (['queued', 'running'].includes(job.status)) {
      renderRepoProgress({ ...job, elapsed_ms: Date.now() - started });
      const elapsed = Date.now() - started;
      if (elapsed > 30 * 60 * 1000) {
        $('repo-output').insertAdjacentHTML('beforeend', '<p class="form-footnote">The scan is still running after 30 minutes. You can reload this page; the job ID is saved for recovery.</p>');
        return;
      }
      scheduleRepoPoll(jobId, token, 2500);
      return;
    }
    if (state.repoPollTimer) clearTimeout(state.repoPollTimer);
    $('repo-output').innerHTML = `<div class="repo-report"><b>Scan ${esc(job.status || 'stopped')}</b><p>${esc(job.error || job.stage || 'No report was produced.')}</p><p>This is a runner/job failure, not evidence that the repository is invalid or safe.</p></div>`;
    try { sessionStorage.removeItem('mco:lastRepoJobId'); } catch { /* Storage may be disabled. */ }
    state.repoJobId = null;
  } catch (err) {
    if (token !== state.repoPollToken) return;
    const recoverable = !err.status || err.status === 429 || err.status >= 500;
    if (recoverable && retryAttempt < 6) {
      const delay = Math.min(30000, 1500 * (2 ** retryAttempt));
      $('repo-output').innerHTML = `<div class="repo-progress"><div class="repo-progress-top"><div><span class="eyebrow">TEMPORARY CONNECTION ISSUE</span><h3>Reconnecting to scan job</h3><p>${esc(err.message)} · retry ${retryAttempt + 1} of 6</p></div><div class="repo-spinner" role="status" aria-label="Reconnecting"></div></div><div class="form-footnote">The scan may still be running on the analysis service. The dashboard will retry automatically.</div></div>`;
      scheduleRepoPoll(jobId, token, delay, retryAttempt + 1);
      return;
    }
    if (err.status === 404) {
      try { sessionStorage.removeItem('mco:lastRepoJobId'); } catch { /* Storage may be disabled. */ }
    }
    const d = describeRepoError(err);
    $('repo-output').innerHTML = `<div class="repo-report"><b>${esc(d.title)}</b><p>${esc(d.body)}</p><p>The saved job reference is ${esc(jobId)}.</p></div>`;
  }
}

$('repo-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  if ($('repo-submit').disabled) return toast('The repository scanner is not connected. Run the health check first.');
  const repo_url = $('repo-url').value.trim();
  const branch = $('repo-branch').value.trim() || undefined;
  const profile = $('repo-profile').value;
  if (!repo_url) return;
  if (!isPublicRepositoryUrl(repo_url)) {
    return toast('Enter a public GitHub or GitLab repository URL like https://github.com/owner/name');
  }
  if (state.repoPollTimer) clearTimeout(state.repoPollTimer);
  state.repoPollToken = (state.repoPollToken || 0) + 1;
  const token = state.repoPollToken;
  state.repoPollStartedAt = Date.now();
  try { sessionStorage.removeItem('mco:lastRepoJobId'); } catch { /* Storage may be disabled. */ }
  setScannerButtonAvailable(true, true);
  $('repo-form').setAttribute('aria-busy', 'true');
  $('repo-output').innerHTML =
    '<div class="empty-state"><b>Creating scan job</b><p>Validating repository and placing it in the isolated analysis queue.</p></div>';
  try {
    const job = await postJson('/api/repo/scan', { repo_url, branch, profile });
    if (!job.job_id) throw new Error(job.error || 'Runner did not return a job ID.');
    renderRepoProgress(job);
    await pollRepoJob(job.job_id, token);
  } catch (err) {
    const d = describeRepoError(err);
    $('repo-output').innerHTML = `<div class="repo-report"><b>${esc(d.title)}</b><p>${esc(d.body)}</p></div>`;
  } finally {
    $('repo-form').removeAttribute('aria-busy');
    setScannerButtonAvailable(Boolean(state.systemHealth?.repository_scanner?.reachable));
  }
});

/* ---------------- Lazy data loaders ---------------- */
// Heavy catalogs (language-pack-details.json ~119 KB, defect-rules.json ~46 KB) are
// fetched only when a view or the chat needs them - never during first paint.
const dataLoaders = { packs: null, rules: null };

async function ensurePacks() {
  if (state.packs.length) return state.packs;
  if (!dataLoaders.packs) {
    dataLoaders.packs = getJson('/knowledge/language-pack-details.json')
      .then((d) => {
        state.packs = d.packs || [];
        state.languages = state.packs;
        return state.packs;
      })
      .catch((err) => {
        dataLoaders.packs = null;
        throw err;
      });
  }
  return dataLoaders.packs;
}

async function ensureRules() {
  if (state.rules.length) return state.rules;
  if (!dataLoaders.rules) {
    dataLoaders.rules = getJson('/knowledge/defect-rules.json')
      .then((d) => {
        state.rules = d.rules || [];
        return state.rules;
      })
      .catch((err) => {
        dataLoaders.rules = null;
        throw err;
      });
  }
  return dataLoaders.rules;
}

/* ---------------- Language packs ---------------- */
function populateFamilies() {
  const sel = $('family-filter');
  if (!sel) return;
  const prev = sel.value;
  const families = [...new Set(state.packs.map((p) => p.family))].sort();
  sel.innerHTML =
    '<option value="all">All ecosystems</option>' + families.map((f) => `<option value="${esc(f)}">${esc(f)}</option>`).join('');
  sel.value = prev || 'all';
}
async function renderLanguages() {
  if (!$('language-grid')) return;
  try {
    await ensurePacks();
  } catch (err) {
    $('language-grid').innerHTML = `<div class="empty-state"><b>Language packs could not load</b><p>${esc(err.message)}</p></div>`;
    return;
  }
  populateFamilies();
  const q = ($('language-search')?.value || '').toLowerCase().replace(/(^|\s)\./g, '$1').trim();
  const family = $('family-filter')?.value || 'all';
  const rows = state.packs.filter((p) => {
    if (family !== 'all' && p.family !== family) return false;
    const hay = [
      p.name, p.family, p.version, p.studyTopics, p.overview?.summary,
      ...(p.paradigms || []), ...(p.extensions || []), ...(p.extensions || []).map((e) => '.' + e),
      ...(p.recommendedTools || []), ...(p.commonDefectFamilies || []),
      ...Object.values(p.tooling || {}).flat(),
    ].join(' ').toLowerCase();
    return q.split(/\s+/).filter(Boolean).every((w) => hay.includes(w));
  });
  $('language-count').textContent = `${rows.length} / ${state.packs.length} PROFILES`;
  renderLanguageCards(rows, openPackDialog);
}
$('language-search').addEventListener('input', renderLanguages);
$('family-filter').addEventListener('change', renderLanguages);

/* ---------------- Defect library ---------------- */
function populateDefectLanguages() {
  const select = $('defect-language');
  if (!select) return;
  const prev = select.value;
  const languages = [...new Set(state.rules.map((r) => r.language))].sort();
  select.innerHTML =
    '<option value="all">All languages</option>' + languages.map((l) => `<option value="${esc(l)}">${esc(l)}</option>`).join('');
  select.value = prev || 'all';
}
async function renderDefects() {
  if (!$('defect-grid')) return;
  try {
    await ensureRules();
  } catch (err) {
    $('defect-grid').innerHTML = `<div class="empty-state"><b>Defect rules could not load</b><p>${esc(err.message)}</p></div>`;
    return;
  }
  populateDefectLanguages();
  const q = ($('defect-search')?.value || '').toLowerCase().trim();
  const lang = $('defect-language')?.value || 'all';
  const sev = $('defect-severity')?.value || 'all';
  const rows = state.rules.filter(
    (r) =>
      (lang === 'all' || r.language === lang) &&
      (sev === 'all' || r.severity === sev) &&
      [r.id, r.language, r.family, r.severity, r.title, r.description, r.remediation, r.recommended_tool, r.implementation_status, r.confidence].join(' ').toLowerCase().includes(q)
  );
  $('defect-count').textContent = `${rows.length} / ${state.rules.length} RULES`;
  if (!rows.length) {
    $('defect-grid').innerHTML = '<div class="empty-state" style="grid-column:1/-1"><b>No defect rules match these filters</b><p>Try a different search or clear the filters.</p><button type="button" class="text-btn" id="defect-reset">Reset filters</button></div>';
    $('defect-reset')?.addEventListener('click', () => {
      $('defect-search').value = '';
      $('defect-language').value = 'all';
      $('defect-severity').value = 'all';
      renderDefects();
    });
    return;
  }
  $('defect-grid').innerHTML = renderRuleCards(rows);
}
$('defect-search').addEventListener('input', renderDefects);
$('defect-language').addEventListener('change', renderDefects);
$('defect-severity').addEventListener('change', renderDefects);

/* ---------------- Knowledge library ---------------- */
function renderKnowledge() {
  const q = ($('knowledge-search')?.value || '').toLowerCase().trim();
  const words = q.split(/\s+/).filter(Boolean);
  const docs = Array.isArray(state.documents) ? state.documents : [];
  const rows = docs.filter((d) => {
    const hay = [d.id, d.id.replace(/-/g, ' '), d.title, d.category, (d.tags || []).join(' '), d.text].join(' ').toLowerCase();
    return words.every((w) => hay.includes(w));
  });
  const count = $('knowledge-count');
  if (count) count.textContent = `Showing ${rows.length} of ${docs.length} documents`;
  $('knowledge-grid').innerHTML =
    rows
      .map(
        (d) => `<article class="knowledge-card"><span class="doc-tag">${esc((d.category || '').toUpperCase())} · ${esc(d.id)}</span><h3>${esc(d.title)}</h3><p>${esc(d.text.slice(0, 370))}...</p><a href="#owl-chat" data-chat-doc="${esc(d.id)}">ASK OWL ABOUT THIS ↗</a></article>`
      )
      .join('') || `<div class="empty-state" style="grid-column:1/-1"><b>No documents match</b><p>Try a single keyword such as rust, testing or injection.</p></div>`;
  document.querySelectorAll('[data-chat-doc]').forEach((a) =>
    a.addEventListener('click', (e) => {
      e.preventDefault();
      const doc = state.documents.find((d) => d.id === a.dataset.chatDoc);
      if (!doc) return toast('That document is no longer in the library.');
      showView('owl-chat');
      const box = $('chat-input');
      box.value = `Using document ${doc.id} - ${doc.title} - explain the key engineering practices and give me a practical checklist.`;
      box.focus();
    })
  );
}
$('knowledge-search').addEventListener('input', renderKnowledge);

/* ---------------- Owl AI chat ---------------- */
const STOPWORDS = new Set(['how', 'what', 'the', 'for', 'and', 'should', 'give', 'me', 'an', 'is', 'are', 'do', 'in', 'of', 'to', 'with', 'on', 'can', 'you', 'explain', 'it', 'this', 'that', 'a', 'i', 'my', 'about', 'from', 'or', 'be', 'use', 'using', 'best', 'practical', 'please']);

function packText(p) {
  const parts = [
    p.name, p.family, p.version, p.studyTopics, p.overview?.summary, p.overview?.executionModel, p.overview?.memoryManagement,
    ...(p.overview?.primaryUseCases || []), ...(p.paradigms || []), ...(p.extensions || []),
    ...(p.recommendedTools || []), ...(p.commonDefectFamilies || []),
    ...Object.values(p.tooling || {}).flat(),
    ...(p.modules || []).map((m) => `${m.title} ${m.explanation} ${(m.bestPractices || []).join(' ')}`),
    ...(p.securityPitfalls || []).map((x) => `${x.title} ${x.cwe} ${x.vulnerablePattern} ${x.secureFix}`),
  ];
  return parts.filter(Boolean).join(' ');
}

function retrieve(question) {
  const words = [...new Set(question.toLowerCase().split(/[^a-z0-9+#]+/).filter((w) => w.length > 1 && !STOPWORDS.has(w)))];
  if (!words.length) return [];
  const score = (hay) => words.reduce((n, w) => n + (hay.includes(w) ? 1 : 0), 0);
  const docs = state.documents.map((d) => ({
    score: score(`${d.title} ${d.category} ${(d.tags || []).join(' ')} ${d.text}`.toLowerCase()),
    chunk: { id: d.id, title: d.title, text: d.text, url: null },
  }));
  const packs = state.packs.map((p) => ({
    score: score(packText(p).toLowerCase()),
    chunk: {
      id: `language-${p.id}`,
      title: `${p.name} language profile`,
      text: `${p.name} (${p.family}). ${p.overview?.summary || p.studyTopics || ''} Tools: ${(p.recommendedTools || []).join(', ')}. Defect families: ${(p.commonDefectFamilies || []).join(', ')}.`,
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

function localAnswer(context, reason) {
  if (!context.length) {
    return `I could not reach the AI service (${reason}) and found no matching entry in the local knowledge library. Try a language name (Rust, Go, SQL), a defect family (SQL injection, secrets) or a document title from the Knowledge library.`;
  }
  const top = context.slice(0, 3);
  return `The AI service is unavailable (${reason}), so here is what the local knowledge library says.\n\n` +
    top.map((c, i) => `${i + 1}. ${c.title}\n${c.text.slice(0, 600)}`).join('\n\n') +
    '\n\nThis is retrieved documentation, not a generated answer.';
}

function sourceTarget(id) {
  if (id.startsWith('language-')) return { view: 'language-packs', input: 'language-search', value: id.slice('language-'.length) };
  if (/^[A-Z0-9]+(\.[A-Z0-9]+)+$/.test(id)) return { view: 'defect-library', input: 'defect-search', value: id };
  return { view: 'knowledge', input: 'knowledge-search', value: id };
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
  const body = document.createElement('div');
  body.className = 'message-text';
  if (role === 'assistant') {
    body.innerHTML = renderMarkdown(text);
  } else {
    body.textContent = text;
  }
  bubble.append(title, body);
  const list = Array.isArray(sources) ? sources.map((x) => (typeof x === 'string' ? { id: x, title: x } : x)) : [];
  if (list.length) {
    const src = document.createElement('div');
    src.className = 'message-sources';
    list.forEach((s) => {
      const a = document.createElement('a');
      a.textContent = s.title || s.id;
      if (s.url) {
        a.href = s.url;
        a.target = '_blank';
        a.rel = 'noopener noreferrer';
      } else {
        a.href = '#';
        a.addEventListener('click', (e) => {
          e.preventDefault();
          const t = sourceTarget(s.id || '');
          showView(t.view);
          const input = $(t.input);
          if (input) {
            input.value = t.value;
            input.dispatchEvent(new Event('input'));
          }
        });
      }
      src.appendChild(a);
    });
    bubble.appendChild(src);
  }
  wrap.append(avatar, bubble);
  $('chat-messages').appendChild(wrap);
  $('chat-messages').scrollTop = $('chat-messages').scrollHeight;
  return wrap;
}

async function sendChat(question) {
  if (state.chatBusy) return toast('Still answering the previous question...');
  if (!question.trim()) return;
  state.chatBusy = true;
  try {
    addMessage('user', question);
    // The heavy catalogs are lazy: make sure they are loaded before retrieval.
    await Promise.all([ensurePacks().catch(() => []), ensureRules().catch(() => [])]);
    const context = retrieve(question);
    if (!context.length) {
      addMessage('assistant', localAnswer([], 'no matching entry'));
      return;
    }
    addMessage('assistant', 'Searching the platform knowledge and preparing a grounded response...');
    const placeholder = $('chat-messages').lastElementChild;
    try {
      const data = await postJson('/api/chat', { question, context });
      placeholder.remove();
      addMessage('assistant', data.answer || localAnswer(context, 'empty answer'), data.sources || context.map((c) => ({ id: c.id, title: c.title })));
    } catch (err) {
      placeholder.remove();
      const reason = err.code === 'NO_API' ? 'the chat API is not deployed' : err.message;
      addMessage('assistant', localAnswer(context, reason), context.map((c) => ({ id: c.id, title: c.title })));
    }
  } finally {
    state.chatBusy = false;
  }
}
$('chat-form').addEventListener('submit', (e) => {
  e.preventDefault();
  if (state.chatBusy) return toast('Still answering the previous question...');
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
    if (state.chatBusy) return;
    $('chat-input').value = b.dataset.prompt;
    $('chat-form').requestSubmit();
  })
);
$('clear-chat').addEventListener('click', () => {
  $('chat-messages').innerHTML = '';
  addMessage('assistant', 'Chat cleared. Ask a new question and I will retrieve relevant platform documents.');
});

/* ---------------- Certificate studio ---------------- */
(function setDefaultCertDate() {
  const t = new Date();
  const iso = `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, '0')}-${String(t.getDate()).padStart(2, '0')}`;
  $('cert-date').value = iso;
  $('cert-date').max = iso;
})();
$('certificate-form').addEventListener('submit', (e) => {
  e.preventDefault();
  const name = $('cert-name').value.trim();
  const track = $('cert-track').value;
  const rawScore = $('cert-score').value.trim();
  const score = Number(rawScore);
  const date = $('cert-date').value;
  const d = new Date(`${date}T00:00:00`);
  if (!name || rawScore === '' || !Number.isFinite(score) || score < 0 || score > 100 || !date || Number.isNaN(d.getTime())) {
    return toast('Enter a valid name, score (0-100) and date.');
  }
  const id = `MCO-${d.getFullYear()}-${Math.random().toString(36).slice(2, 8).toUpperCase()}`;
  const nice = d.toLocaleDateString('en-IN', { year: 'numeric', month: 'long', day: 'numeric' });
  $('certificate-preview').innerHTML = `<div class="cert-placeholder"><div class="cert-ornament">✧</div><span>MASTER CODE OWL ACADEMY</span><h2>Certificate of Learning</h2><p>This certifies that</p><div class="cert-name">${esc(name)}</div><p>has completed the self-assessed learning track</p><b>${esc(track)}</b><p class="cert-meta">ASSESSMENT SCORE: ${esc(score)}% &nbsp; · &nbsp; COMPLETED ${esc(nice.toUpperCase())}</p><img src="/assets/owl-logo.png" alt="MasterCode Owl logo"><div class="cert-id">CERTIFICATE ID: ${esc(id)}<br>SELF-ASSESSMENT RECORD · NOT ACCREDITED</div><div class="cert-stamp">MASTER<br>CODE<br>OWL</div></div><button type="button" class="print-cert-btn" id="print-cert-btn">Print / Save as PDF ↗</button>`;
  toast('Certificate generated. Use the print control to save it as PDF.');
});
$('certificate-preview').addEventListener('click', (e) => {
  if (e.target.closest && e.target.closest('#print-cert-btn')) window.print();
});

/* ---------------- Theme toggle ---------------- */
function paintThemeToggle() {
  const btn = $('theme-toggle');
  if (!btn) return;
  const light = getTheme() === 'light';
  btn.innerHTML = `<span data-icon="${light ? 'moon' : 'sun'}"></span>`;
  hydrateIcons(btn);
  btn.setAttribute('aria-label', light ? 'Switch to dark theme' : 'Switch to light theme');
  btn.setAttribute('title', light ? 'Switch to dark theme' : 'Switch to light theme');
  btn.setAttribute('aria-pressed', String(light));
}
initTheme();
paintThemeToggle();
$('theme-toggle')?.addEventListener('click', () => {
  toggleTheme();
  paintThemeToggle();
});
document.addEventListener('theme:changed', paintThemeToggle);

/* ---------------- Boot ---------------- */
document.addEventListener('view:shown', (e) => {
  const name = e.detail;
  if (name === 'language-packs') renderLanguages();
  if (name === 'defect-library') renderDefects();
  if (name === 'knowledge') renderKnowledge();
  if (name === 'owl-chat') $('chat-input').focus();
  if (name === 'repo-scanner' && Date.now() - (state.systemHealthCheckedAt || 0) > 30000) checkSystemHealth({ silent: true });
});

// Run the lazy loader for a directly-linked hash view after the listener exists.
document.dispatchEvent(new CustomEvent('view:shown', { detail: state.view }));

async function init() {
  checkSystemHealth({ silent: true });
  try {
    const [kb, packIndex] = await Promise.all([
      getJson('/knowledge/index.json'),
      getJson('/knowledge/language-packs-index.json'),
    ]);
    state.documents = kb.documents || [];
    state.packIndex = packIndex.languages || [];
    $('code-language').innerHTML = state.packIndex.map((p) => `<option value="${esc(p.id)}">${esc(p.name)}</option>`).join('');
    $('code-language').value = 'javascript';
    $('stat-languages').textContent = state.packIndex.length;
    $('stat-docs').textContent = String(state.documents.length).padStart(2, '0');
    $('chat-source-status').textContent = `${state.documents.length} playbooks · ${state.packIndex.length} language packs indexed`;
    renderKnowledge();
    hydrateIcons(document);
    let savedJob = null;
    try { savedJob = sessionStorage.getItem('mco:lastRepoJobId'); } catch { /* Storage may be disabled. */ }
    if (savedJob) {
      state.repoPollToken = (state.repoPollToken || 0) + 1;
      state.repoPollStartedAt = Date.now();
      renderRepoProgress({ job_id: savedJob, stage: 'recovered-after-restart', status: 'running', progress: 0 });
      pollRepoJob(savedJob, state.repoPollToken);
    }
  } catch (err) {
    toast(`Knowledge files could not load: ${err.message}`);
  }
}

init();
