// Cloudflare Pages Function: POST /api/repo/scan
// Proxies a repository scan request to the isolated runner service.
// Mirrors the runner contract in runner/main.py:
//   POST /scan  { repo_url, branch?, profile, max_source_bytes? }  -> 202 { ok, job_id, ... }
// The bearer token never leaves this function.

const NOT_ENABLED =
  'Repository scanning is not enabled. Deploy the isolated runner and set ANALYSIS_RUNNER_URL and ANALYSIS_RUNNER_TOKEN.';
const PROFILES = new Set(['quick', 'standard', 'deep']);
const MIN_SOURCE_BYTES = 10 * 1024 * 1024; // runner: ge=10 MiB
const MAX_SOURCE_BYTES = 20 * 1024 * 1024 * 1024; // runner: le=20 GiB
const UPSTREAM_TIMEOUT_MS = 30000;

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Authorization',
  'Access-Control-Max-Age': '86400',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
};

function json(body, status) {
  return new Response(JSON.stringify(body), {
    status: status || 200,
    headers: Object.assign({ 'Content-Type': 'application/json; charset=utf-8' }, CORS_HEADERS),
  });
}

function fail(status, message) {
  return json({ error: message }, status);
}

function runnerBase(env) {
  const raw = env && typeof env.ANALYSIS_RUNNER_URL === 'string' ? env.ANALYSIS_RUNNER_URL.trim() : '';
  const token = env && typeof env.ANALYSIS_RUNNER_TOKEN === 'string' ? env.ANALYSIS_RUNNER_TOKEN.trim() : '';
  if (!raw || !token) return null;
  let base = raw.replace(/\/+$/, '');
  // The runner is reached over HTTPS only.
  if (!/^https:\/\//i.test(base)) return null;
  return { base, token };
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

export async function onRequestPost(context) {
  const { request, env } = context;

  const runner = runnerBase(env);
  if (!runner) return fail(503, NOT_ENABLED);

  let body;
  try {
    body = await request.json();
  } catch (err) {
    return fail(400, 'Request body must be valid JSON.');
  }
  if (!body || typeof body !== 'object' || Array.isArray(body)) {
    return fail(400, 'Request body must be a JSON object.');
  }

  // repo_url: required, HTTPS GitHub/GitLab public repository.
  const repoUrl = typeof body.repo_url === 'string' ? body.repo_url.trim() : '';
  if (!repoUrl) return fail(400, 'repo_url is required.');
  if (repoUrl.length < 12 || repoUrl.length > 500) {
    return fail(400, 'repo_url must be between 12 and 500 characters.');
  }
  let parsedRepo;
  try {
    parsedRepo = new URL(repoUrl);
  } catch {
    return fail(400, 'repo_url must be a valid HTTPS repository URL.');
  }
  if (
    parsedRepo.protocol !== 'https:' ||
    !['github.com', 'gitlab.com'].includes(parsedRepo.hostname) ||
    parsedRepo.username || parsedRepo.password || parsedRepo.port ||
    parsedRepo.search || parsedRepo.hash
  ) {
    return fail(400, 'Only clean HTTPS URLs for public github.com or gitlab.com repositories are accepted.');
  }
  const repoParts = parsedRepo.pathname.replace(/^\/+|\/+$/g, '').split('/');
  if (repoParts.length !== 2 || !/^[A-Za-z0-9_.-]{1,100}$/.test(repoParts[0]) || !/^[A-Za-z0-9_.-]{1,104}$/.test(repoParts[1])) {
    return fail(400, 'Expected a repository root URL like https://github.com/owner/name. Nested groups and file links are not supported.');
  }

  // branch: optional string, max 120 characters.
  let branch = null;
  if (body.branch !== undefined && body.branch !== null && body.branch !== '') {
    if (typeof body.branch !== 'string') return fail(400, 'branch must be a string.');
    branch = body.branch.trim();
    if (!branch) branch = null;
    else if (branch.length > 120 || branch.startsWith('-') || branch === '.' || branch === '..' || branch.startsWith('/') || branch.endsWith('/') || branch.includes('..') || branch.includes('//') || !/^[A-Za-z0-9._/-]{1,120}$/.test(branch)) {
      return fail(400, 'branch must be a valid branch or tag name of 120 characters or fewer.');
    }
  }

  // profile: optional, defaults to "standard".
  let profile = 'standard';
  if (body.profile !== undefined && body.profile !== null && body.profile !== '') {
    if (typeof body.profile !== 'string' || !PROFILES.has(body.profile.trim())) {
      return fail(400, 'profile must be one of: quick, standard, deep.');
    }
    profile = body.profile.trim();
  }

  // max_source_bytes: optional integer within the runner's accepted range.
  let maxSourceBytes = null;
  if (body.max_source_bytes !== undefined && body.max_source_bytes !== null && body.max_source_bytes !== '') {
    const n = typeof body.max_source_bytes === 'number' ? body.max_source_bytes : Number(body.max_source_bytes);
    if (!Number.isInteger(n) || n < MIN_SOURCE_BYTES || n > MAX_SOURCE_BYTES) {
      return fail(400, 'max_source_bytes must be an integer between 10485760 and 21474836480.');
    }
    maxSourceBytes = n;
  }

  const payload = { repo_url: repoUrl, branch, profile };
  if (maxSourceBytes !== null) payload.max_source_bytes = maxSourceBytes;

  let upstream;
  try {
    upstream = await fetch(`${runner.base}/scan`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Accept: 'application/json',
        Authorization: `Bearer ${runner.token}`,
      },
      body: JSON.stringify(payload),
      signal: typeof AbortSignal !== 'undefined' && AbortSignal.timeout ? AbortSignal.timeout(UPSTREAM_TIMEOUT_MS) : undefined,
    });
  } catch (err) {
    return fail(502, 'Could not reach the repository scanner service. Check ANALYSIS_RUNNER_URL and runner availability.');
  }

  const status = upstream.status;
  let text = '';
  try {
    text = await upstream.text();
  } catch (err) {
    return fail(502, 'The repository scanner returned an unreadable response.');
  }
  let parsed;
  try {
    parsed = JSON.parse(text);
  } catch (err) {
    return json({ error: 'The repository scanner returned a non-JSON response.' }, status || 502);
  }
  // The runner reports FastAPI validation/auth failures as {"detail": "..."}; surface that
  // text as "error" too so the UI (which reads data.error) shows the real reason.
  if (status >= 400 && parsed && typeof parsed === 'object' && !Array.isArray(parsed) && !parsed.error && typeof parsed.detail === 'string') {
    parsed.error = parsed.detail;
  }
  return json(parsed, status);
}
