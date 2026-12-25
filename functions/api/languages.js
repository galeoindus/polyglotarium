/**
 * Cloudflare Pages Function — GET /api/languages
 *
 * The full language catalog is published as a static asset of the site at
 * /knowledge/language-packs-index.json (60 packs, version 2.0). This endpoint
 * therefore points at that asset instead of duplicating the catalog inside a
 * Function: one source of truth, no subrequest on the request path.
 *
 * The Code Lab UI reads /knowledge/language-pack-details.json directly, so
 * nothing in the page depends on this route; it exists for API parity with the
 * Rust worker's /api/languages.
 */

const CATALOG_PATH = '/knowledge/language-packs-index.json';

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

export async function onRequestGet() {
  return json({
    ok: true,
    note: `see ${CATALOG_PATH}`,
    source: CATALOG_PATH,
  });
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

/** Any other method: 404 JSON, matching the Rust /api/* fallback. */
export async function onRequest() {
  return json({ error: 'API route not found.' }, 404);
}
