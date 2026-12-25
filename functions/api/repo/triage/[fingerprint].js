// Cloudflare Pages Function: GET /api/repo/triage/[fingerprint]
// Proxies review-history lookup to the isolated runner service.
// Mirrors the runner contract in runner/main.py:
//   GET /triage/{fingerprint}  -> 200 { ok, fingerprint, events: [...] }
// The bearer token never leaves this function.

const NOT_ENABLED =
  'Repository scanning is not enabled. Deploy the isolated runner and set ANALYSIS_RUNNER_URL and ANALYSIS_RUNNER_TOKEN.';
const FINGERPRINT_PATTERN = /^[0-9a-f]{64}$/; // runner: re.fullmatch(r"[0-9a-f]{64}", fingerprint)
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

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

export async function onRequestGet(context) {
  const { env, params } = context;

  const runner = runnerBase(env);
  if (!runner) return fail(503, NOT_ENABLED);

  const fingerprint = params && params.fingerprint !== undefined && params.fingerprint !== null ? String(params.fingerprint).trim() : '';
  if (!FINGERPRINT_PATTERN.test(fingerprint)) {
    return fail(400, 'Fingerprint must be a 64-character lowercase SHA-256 hex digest.');
  }

  let upstream;
  try {
    upstream = await fetch(`${runner.base}/triage/${encodeURIComponent(fingerprint)}`, {
      method: 'GET',
      headers: {
        Accept: 'application/json',
        Authorization: `Bearer ${runner.token}`,
      },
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
