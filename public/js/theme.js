// Theme controller for MasterCode Owl.
// Applies the active theme to <html data-theme="...">, persists the choice under
// localStorage key 'mco:theme', falls back to the OS preference
// (prefers-color-scheme: light) and announces every change with a
// 'theme:changed' CustomEvent on document. No build step, no dependencies.

const STORAGE_KEY = 'mco:theme';
const THEMES = ['dark', 'light'];
const LIGHT_QUERY = '(prefers-color-scheme: light)';

// Mirrors the attribute on <html> so getTheme() works before/without a DOM read.
let current = 'dark';

function isTheme(value) {
  return THEMES.indexOf(value) !== -1;
}

function readStored() {
  try {
    return localStorage.getItem(STORAGE_KEY);
  } catch (error) {
    return null; // private mode, disabled storage, non-browser context
  }
}

function writeStored(theme) {
  try {
    localStorage.setItem(STORAGE_KEY, theme);
  } catch (error) {
    /* persistence is best-effort; the applied theme still works for this page */
  }
}

function systemTheme() {
  if (typeof window === 'undefined' || typeof window.matchMedia !== 'function') return 'dark';
  return window.matchMedia(LIGHT_QUERY).matches ? 'light' : 'dark';
}

// Single write path: sets the attribute, optionally persists, optionally notifies.
function apply(theme, { persist = false, notify = true } = {}) {
  const next = isTheme(theme) ? theme : 'dark';
  const previous = current;
  current = next;

  if (typeof document !== 'undefined' && document.documentElement) {
    document.documentElement.dataset.theme = next;
  }
  if (persist) writeStored(next);
  if (notify) {
    document.dispatchEvent(
      new CustomEvent('theme:changed', { detail: { theme: next, previous } })
    );
  }
  return next;
}

/** Current theme: 'dark' | 'light'. */
export function getTheme() {
  return current;
}

/** Apply and persist a theme. Unknown values are ignored. */
export function setTheme(theme) {
  if (!isTheme(theme)) return current;
  return apply(theme, { persist: true });
}

/** Flip between dark and light and persist the result. */
export function toggleTheme() {
  return setTheme(current === 'dark' ? 'light' : 'dark');
}

/**
 * Resolve the starting theme (stored choice -> OS preference -> dark), apply it,
 * then keep following the OS preference for as long as the visitor has not
 * picked a theme explicitly. Returns the theme that was applied.
 */
export function initTheme() {
  const stored = readStored();
  const applied = apply(isTheme(stored) ? stored : systemTheme(), {
    persist: false,
    notify: true,
  });

  if (typeof window !== 'undefined' && typeof window.matchMedia === 'function') {
    const query = window.matchMedia(LIGHT_QUERY);
    const onSystemChange = (event) => {
      if (isTheme(readStored())) return; // an explicit choice wins over the OS
      apply(event.matches ? 'light' : 'dark', { persist: false, notify: true });
    };
    if (typeof query.addEventListener === 'function') {
      query.addEventListener('change', onSystemChange);
    } else if (typeof query.addListener === 'function') {
      query.addListener(onSystemChange); // older Safari
    }
  }
  return applied;
}
