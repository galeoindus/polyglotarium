// Shared application state and tiny fetch/DOM helpers.
export const state = {
  view: 'dashboard',
  languages: [],
  documents: [],
  packs: [],
  rules: [],
  chatBusy: false,
  repoJobId: null,
  repoPollTimer: null,
  repoReport: null,
  repoPollToken: 0,
  repoPollStartedAt: 0,
  systemHealth: null,
};

export const $ = (id) => document.getElementById(id);

export const esc = (s) =>
  String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export function toast(message) {
  const el = $('toast');
  if (!el) return;
  el.textContent = message;
  el.classList.add('show');
  clearTimeout(toast.timer);
  toast.timer = setTimeout(() => el.classList.remove('show'), 3200);
}

export async function getJson(url) {
  const r = await fetch(url, { headers: { Accept: 'application/json' } });
  const ct = r.headers.get('content-type') || '';
  if (!ct.includes('application/json')) {
    const err = new Error('The API is not available on this deployment.');
    err.code = 'NO_API';
    err.status = r.status;
    throw err;
  }
  const data = await r.json().catch(() => null);
  if (!data) throw new Error('The server returned a malformed response.');
  if (!r.ok) {
    const msg = data.error || data.detail || `${r.status} ${r.statusText}`;
    const err = new Error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    err.status = r.status;
    throw err;
  }
  return data;
}

export async function postJson(url, body) {
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(body),
  });
  const ct = r.headers.get('content-type') || '';
  if (!ct.includes('application/json')) {
    const err = new Error('The API is not available on this deployment.');
    err.code = 'NO_API';
    throw err;
  }
  const data = await r.json().catch(() => null);
  if (!data) throw new Error('The server returned a malformed response.');
  if (!r.ok) {
    const msg = data.error || data.detail || `${r.status} ${r.statusText}`;
    const err = new Error(typeof msg === 'string' ? msg : JSON.stringify(msg));
    err.status = r.status;
    throw err;
  }
  return data;
}
