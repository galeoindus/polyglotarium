/**
 * Cloudflare Pages Function — POST /api/analyze
 *
 * Request body: { "code": string, "language"?: string }
 * Response: the same JSON object the Rust handler in src/lib.rs returns
 * (language, findings[], summary{}, engine, rule_coverage[],
 * implemented_rule_count, catalog_rule_count, notice).
 *
 * Validation order matches the Rust handler:
 *   400  empty/whitespace-only code (or a body that is not JSON / not an object)
 *   413  snippet larger than 30,000 bytes
 */

import { analyzeSnippet } from '../_lib/rules.js';

const MAX_CODE_BYTES = 30000;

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

/**
 * Rust's `String::len()` counts UTF-8 bytes, so the limit is enforced in bytes
 * here too (identical to `.length` for ASCII source).
 */
function utf8ByteLength(text) {
  return new TextEncoder().encode(text).length;
}

export async function onRequestPost(context) {
  let body;
  try {
    body = await context.request.json();
  } catch {
    return json({ error: 'Request body must be valid JSON.' }, 400);
  }
  if (body === null || typeof body !== 'object' || Array.isArray(body)) {
    return json({ error: 'Request body must be a JSON object with a code field.' }, 400);
  }

  const { code, language } = body;
  if (typeof code !== 'string' || code.trim().length === 0) {
    return json({ error: 'Paste code before starting an analysis.' }, 400);
  }
  if (utf8ByteLength(code) > MAX_CODE_BYTES) {
    return json({ error: 'Snippet is too large. Limit: 30,000 bytes.' }, 413);
  }
  const lang = typeof language === 'string' ? language : '';

  return json(analyzeSnippet(code, lang));
}

export async function onRequestOptions() {
  return new Response(null, { status: 204, headers: CORS_HEADERS });
}

/** Any other method (GET, PUT, ...): 404 JSON, matching the Rust /api/* fallback. */
export async function onRequest() {
  return json({ error: 'API route not found.' }, 404);
}
