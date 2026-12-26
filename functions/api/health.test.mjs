import test from 'node:test';
import assert from 'node:assert/strict';
import { onRequestGet } from './health.js';

const originalFetch = globalThis.fetch;

test('health reports scanner as not configured without URL and token', async () => {
  const response = await onRequestGet({ env: {} });
  const data = await response.json();
  assert.equal(response.status, 200);
  assert.equal(data.ok, true);
  assert.equal(data.repository_scanner.state, 'not-configured');
  assert.equal(data.repository_scanner.reachable, false);
});

test('health probes the owned runner and reports installed analyzer inventory', async () => {
  globalThis.fetch = async (url, options) => {
    assert.equal(url, 'https://scanner.example/health');
    assert.equal(options.headers.Authorization, 'Bearer private-test-token');
    return new Response(JSON.stringify({
      ok: true,
      service: 'mastercode-owl-runner',
      version: '0.4.0',
      max_queued_scans: 10,
      installed_scanners: { semgrep: true, trivy: true, gitleaks: false },
    }), { status: 200, headers: { 'Content-Type': 'application/json' } });
  };
  try {
    const response = await onRequestGet({ env: {
      ANALYSIS_RUNNER_URL: 'https://scanner.example/',
      ANALYSIS_RUNNER_TOKEN: 'private-test-token',
    } });
    const data = await response.json();
    assert.equal(data.repository_scanner.state, 'partial');
    assert.equal(data.repository_scanner.reachable, true);
    assert.deepEqual(data.repository_scanner.missing_scanners, ['gitleaks']);
    assert.equal(JSON.stringify(data).includes('private-test-token'), false);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('health never reports an unknown analyzer inventory as fully online', async () => {
  globalThis.fetch = async () => new Response(JSON.stringify({ ok: true }), { status: 200 });
  try {
    const response = await onRequestGet({ env: {
      ANALYSIS_RUNNER_URL: 'https://scanner.example',
      ANALYSIS_RUNNER_TOKEN: 'private-test-token',
    } });
    const data = await response.json();
    assert.equal(data.repository_scanner.reachable, true);
    assert.equal(data.repository_scanner.state, 'partial');
    assert.match(data.repository_scanner.message, /did not report an analyzer inventory/);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('health distinguishes runner authentication failure', async () => {
  globalThis.fetch = async () => new Response('unauthorized', { status: 401 });
  try {
    const response = await onRequestGet({ env: {
      ANALYSIS_RUNNER_URL: 'https://scanner.example',
      ANALYSIS_RUNNER_TOKEN: 'wrong-token',
    } });
    const data = await response.json();
    assert.equal(data.repository_scanner.state, 'authentication-error');
  } finally {
    globalThis.fetch = originalFetch;
  }
});
