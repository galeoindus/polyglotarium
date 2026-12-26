/**
 * Cloudflare Pages Function — GET /api/health
 *
 * This is the active health endpoint for the Cloudflare Pages deployment.
 * The parallel Rust Worker is a separate deployment. OpenRouter key slots
 * are reported as a COUNT only; secret values are never echoed,
 * logged, or placed in any header.
 *
 * Optional bindings/vars read here:
 *   env.AI                    Workers AI binding (presence only)
 *   env.OPENROUTER_API_KEY_1  secret, slot 1
 *   env.OPENROUTER_API_KEY_2  secret, slot 2
 */

const SERVICE = 'mastercode-owl-pages';
const VERSION = '0.4.0';

const CORS_HEADERS = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
  'Access-Control-Allow-Headers': 'Content-Type, Authorization',
  'X-Content-Type-Options': 'nosniff',
  'Referrer-Policy': 'strict-origin-when-cross-origin',
};

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      ...CORS_HEADERS,
    },
  });
}

/** Number of OpenRouter key slots that hold a non-empty value. Never returns the values. */
function openrouterKeysConfigured(env) {
  const names = ['OPENROUTER_API_KEY_1', 'OPENROUTER_API_KEY_2', 'OPENROUTER_API_KEY'];
  let count = 0;
  for (const name of names) {
    const value = env ? env[name] : undefined;
    if (typeof value === 'string' && value.trim().length > 0) count += 1;
  }
  return count;
}

async function repositoryRunnerStatus(env) {
  const base = typeof env.ANALYSIS_RUNNER_URL === 'string' ? env.ANALYSIS_RUNNER_URL.trim().replace(/\/+$/, '') : '';
  const token = typeof env.ANALYSIS_RUNNER_TOKEN === 'string' ? env.ANALYSIS_RUNNER_TOKEN.trim() : '';
  const configured = Boolean(base && token && /^https:\/\//i.test(base));
  if (!configured) {
    return {
      configured: false,
      reachable: false,
      state: 'not-configured',
      message: 'The isolated scanner is not connected. Configure the Pages project runner URL and token.',
      installed_scanners: {},
      missing_scanners: [],
    };
  }

  try {
    const timeout = typeof AbortSignal !== 'undefined' && AbortSignal.timeout
      ? AbortSignal.timeout(4500)
      : undefined;
    const response = await fetch(`${base}/health`, {
      method: 'GET',
      headers: { Accept: 'application/json', Authorization: `Bearer ${token}` },
      signal: timeout,
    });
    if (!response.ok) {
      return {
        configured: true,
        reachable: false,
        state: response.status === 401 || response.status === 403 ? 'authentication-error' : 'unavailable',
        message: `The scanner health endpoint returned HTTP ${response.status}. Check runner access and its token.`,
        installed_scanners: {},
        missing_scanners: [],
      };
    }

    const data = await response.json();
    if (!data || data.ok !== true) throw new Error('Unexpected runner health response');
    const installed = data.installed_scanners && typeof data.installed_scanners === 'object'
      ? data.installed_scanners
      : {};
    const names = Object.keys(installed);
    const availableCount = names.filter((name) => installed[name] === true).length;
    const missing = names.filter((name) => installed[name] !== true);
    return {
      configured: true,
      reachable: true,
      state: !names.length || missing.length ? 'partial' : 'online',
      message: names.length
        ? `${availableCount} of ${names.length} scanner tools are installed.`
        : 'The scanner service is reachable, but it did not report an analyzer inventory.',
      service: data.service || 'mastercode-owl-runner',
      version: data.version || null,
      installed_scanners: installed,
      missing_scanners: missing,
      max_source_bytes: Number(data.max_source_bytes) || null,
      max_queued_scans: Number(data.max_queued_scans) || null,
      scan_concurrency: Number(data.scan_concurrency) || null,
    };
  } catch (error) {
    return {
      configured: true,
      reachable: false,
      state: 'unreachable',
      message: 'The runner URL is configured, but the service could not be reached. Check HTTPS, reverse-proxy access, DNS and runner health.',
      installed_scanners: {},
      missing_scanners: [],
    };
  }
}

export async function onRequestGet(context) {
  const env = (context && context.env) || {};
  const repository_scanner = await repositoryRunnerStatus(env);
  return json({
    ok: true,
    service: SERVICE,
    version: VERSION,
    features: ['snippet-analysis', 'language-catalog', 'repository-scanner-status'],
    ai: {
      workers_ai: Boolean(env.AI),
      openrouter_keys_configured: openrouterKeysConfigured(env),
    },
    repository_scanner,
  });
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

/** Any other method: 404 JSON, matching the Rust router's /api/* fallback. */
export async function onRequest() {
  return json({ error: 'API route not found.' }, 404);
}
