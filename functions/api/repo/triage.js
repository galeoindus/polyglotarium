// Cloudflare Pages Function: POST /api/repo/triage
// Proxies a reviewer triage decision to the isolated runner service.
// Mirrors the runner contract in runner/main.py:
//   POST /triage  { fingerprint, verdict, rationale, expires_at? }  -> 200 { ok, fingerprint, verdict, message }
// The bearer token never leaves this function.

const NOT_ENABLED =
  'Repository scanning is not enabled. Deploy the isolated runner and set ANALYSIS_RUNNER_URL and ANALYSIS_RUNNER_TOKEN.';
const VERDICTS = new Set(['needs-review', 'false-positive', 'accepted-risk', 'confirmed']);
const FINGERPRINT_PATTERN = /^[0-9a-f]{64}$/; // runner: re.fullmatch(r"[0-9a-f]{64}", fingerprint)
const DATE_PATTERN = /^\d{4}-\d{2}-\d{2}$/;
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
  const base = raw.replace(/\/+$/, '');
  if (!/^https:\/\//i.test(base)) return null;
  return { base, token };
}

function isValidDate(value) {
  if (!DATE_PATTERN.test(value)) return false;
  const [y, m, d] = value.split('-').map((part) => Number(part));
  const date = new Date(Date.UTC(y, m - 1, d));
  return date.getUTCFullYear() === y && date.getUTCMonth() === m - 1 && date.getUTCDate() === d;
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

  const fingerprint = typeof body.fingerprint === 'string' ? body.fingerprint.trim() : '';
  if (!FINGERPRINT_PATTERN.test(fingerprint)) {
    return fail(400, 'Fingerprint must be a 64-character lowercase SHA-256 hex digest.');
  }

  const verdict = typeof body.verdict === 'string' ? body.verdict.trim() : '';
  if (!VERDICTS.has(verdict)) {
    return fail(400, 'Unsupported triage verdict. Use one of: needs-review, false-positive, accepted-risk, confirmed.');
  }

  const rationale = typeof body.rationale === 'string' ? body.rationale.trim() : '';
  if (rationale.length < 20 || rationale.length > 1500) {
    return fail(400, 'A review rationale between 20 and 1500 characters is required.');
  }

  let expiresAt = null;
  if (body.expires_at !== undefined && body.expires_at !== null && body.expires_at !== '') {
    if (typeof body.expires_at !== 'string' || !isValidDate(body.expires_at.trim())) {
      return fail(400, 'expires_at must use YYYY-MM-DD.');
    }
    expiresAt = body.expires_at.trim();
  }

  const payload = { fingerprint, verdict, rationale };
  if (expiresAt !== null) payload.expires_at = expiresAt;

  let upstream;
  try {
    upstream = await fetch(`${runner.base}/triage`, {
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
