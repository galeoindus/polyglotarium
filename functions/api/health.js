/**
 * Cloudflare Pages Function — GET /api/health
 *
 * Shape matches the `/api/health` branch of the Rust worker in src/lib.rs,
 * with the service name switched to the Pages deployment. The two OpenRouter
 * key slots are reported as a COUNT only; the secret values are never echoed,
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

export async function onRequestGet(context) {
  const env = (context && context.env) || {};
  return json({
    ok: true,
    service: SERVICE,
    version: VERSION,
    features: ['snippet-analysis', 'language-catalog'],
    ai: {
      workers_ai: Boolean(env.AI),
      openrouter_keys_configured: openrouterKeysConfigured(env),
    },
  });
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

/** Any other method: 404 JSON, matching the Rust router's /api/* fallback. */
export async function onRequest() {
  return json({ error: 'API route not found.' }, 404);
}
