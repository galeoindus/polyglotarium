import test from 'node:test';
import assert from 'node:assert/strict';
import { onRequestPost } from './scan.js';

const originalFetch = globalThis.fetch;

function request(body) {
  return {
    request: new Request('https://polyglotarium.pages.dev/api/repo/scan', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),
    env: {
      ANALYSIS_RUNNER_URL: 'https://scanner.example',
      ANALYSIS_RUNNER_TOKEN: 'scanner-test-secret',
    },
  };
}

test('scan rejects non-repository and ambiguous URLs before reaching the runner', async () => {
  let called = false;
  globalThis.fetch = async () => { called = true; return new Response('{}'); };
  try {
    for (const repo_url of [
      'https://github.com.evil.example/owner/repo',
      'https://github.com/owner/repo/tree/main',
      'https://github.com/owner/repo?redirect=1',
      'http://github.com/owner/repo',
    ]) {
      const response = await onRequestPost(request({ repo_url }));
      assert.equal(response.status, 400, repo_url);
    }
    assert.equal(called, false);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('scan rejects unsafe branch values', async () => {
  globalThis.fetch = async () => new Response('{"job_id":"unexpected"}', { status: 202 });
  try {
    const response = await onRequestPost(request({
      repo_url: 'https://github.com/openai/example',
      branch: '--upload-pack=malicious',
    }));
    assert.equal(response.status, 400);
  } finally {
    globalThis.fetch = originalFetch;
  }
});

test('scan forwards a validated public repository with the bearer token server-side', async () => {
  globalThis.fetch = async (url, options) => {
    assert.equal(url, 'https://scanner.example/scan');
    assert.equal(options.headers.Authorization, 'Bearer scanner-test-secret');
    const body = JSON.parse(options.body);
    assert.equal(body.repo_url, 'https://github.com/openai/example');
    assert.equal(body.branch, 'main');
    assert.equal(body.profile, 'quick');
    return new Response(JSON.stringify({ ok: true, job_id: 'job-123', status: 'queued' }), {
      status: 202,
      headers: { 'Content-Type': 'application/json' },
    });
  };
  try {
    const response = await onRequestPost(request({
      repo_url: 'https://github.com/openai/example',
      branch: 'main',
      profile: 'quick',
    }));
    const data = await response.json();
    assert.equal(response.status, 202);
    assert.equal(data.job_id, 'job-123');
    assert.equal(JSON.stringify(data).includes('scanner-test-secret'), false);
  } finally {
    globalThis.fetch = originalFetch;
  }
});
