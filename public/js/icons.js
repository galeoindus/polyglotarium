// Crisp inline SVG icon registry (Lucide-style, 24x24, currentColor).
// Replaces the old bitmap/font glyphs. The owl logo and favicon are brand
// assets and are NOT part of this registry - they are locked in brand/brand-lock.json.

const svg = (body, size = 18) =>
  `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${body}</svg>`;

export const ICONS = {
  dashboard: svg('<rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/><rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>'),
  codeLab: svg('<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>'),
  repoScanner: svg('<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>'),
  layers: svg('<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/>'),
  bugAlert: svg('<path d="m8 2 1.88 1.88"/><path d="M14.12 3.88 16 2"/><path d="M9 7.13v-1a3.003 3.003 0 1 1 6 0v1"/><path d="M12 20c-3.3 0-6-2.7-6-6v-3a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v3c0 3.3-2.7 6-6 6"/><path d="M12 20v-9"/>'),
  bookOpen: svg('<path d="M2 3h6a4 4 0 0 1 4 4v14a3 3 0 0 0-3-3H2z"/><path d="M22 3h-6a4 4 0 0 0-4 4v14a3 3 0 0 1 3-3h7z"/>'),
  sparkles: svg('<path d="m12 3-1.9 5.8a2 2 0 0 1-1.3 1.3L3 12l5.8 1.9a2 2 0 0 1 1.3 1.3L12 21l1.9-5.8a2 2 0 0 1 1.3-1.3L21 12l-5.8-1.9a2 2 0 0 1-1.3-1.3Z"/>'),
  award: svg('<circle cx="12" cy="8" r="6"/><path d="M15.477 12.89 17 22l-5-3-5 3 1.523-9.11"/>'),
  shieldCheck: svg('<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/><path d="m9 12 2 2 4-4"/>'),
  copy: svg('<rect width="14" height="14" x="8" y="8" rx="2" ry="2"/><path d="M4 16c-1.1 0-2-.9-2-2V4c0-1.1.9-2 2-2h10c1.1 0 2 .9 2 2"/>'),
  search: svg('<circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/>'),
  menu: svg('<line x1="4" y1="12" x2="20" y2="12"/><line x1="4" y1="6" x2="20" y2="6"/><line x1="4" y1="18" x2="20" y2="18"/>'),
  sun: svg('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>'),
  moon: svg('<path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>'),
};

// Language pack badge icons, keyed by pack.iconSvgId.
export const PACK_ICONS = {
  'icon-python': svg('<path d="M12 2c-3 0-3 1.3-3 3v2h3v1H7c-2 0-3 1.3-3 3v2c0 2 1 3 3 3h1v-2c0-1.6 1.4-3 3-3h4c1.6 0 3-1.4 3-3V5c0-1.7-1.3-3-3-3z"/><circle cx="9.5" cy="4.5" r=".6" fill="currentColor"/>'),
  'icon-rust': svg('<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3"/><path d="M12 4v2M12 18v2M4 12h2M18 12h2M6.3 6.3l1.4 1.4M16.3 16.3l1.4 1.4M17.7 6.3l-1.4 1.4M7.7 16.3l-1.4 1.4"/>'),
  'icon-javascript': svg('<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M10 9v5a2 2 0 0 1-4 0M14 15c.5.7 1.2 1 2 1 1.2 0 2-.6 2-1.5 0-2-4-1.3-4-3.2 0-.9.8-1.5 1.9-1.5.7 0 1.4.3 1.8.8"/>'),
  'icon-typescript': svg('<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M8 10h5M10.5 10v7M14 16.5c.5.7 1.2 1 2 1 1.2 0 2-.6 2-1.5 0-2-4-1.3-4-3.2 0-.9.8-1.5 1.9-1.5.7 0 1.4.3 1.8.8"/>'),
  'icon-go': svg('<path d="M4 9h5M3 12h4M4 15h5"/><ellipse cx="15" cy="12" rx="6" ry="5"/><circle cx="13" cy="11" r=".7" fill="currentColor"/><circle cx="17" cy="11" r=".7" fill="currentColor"/>'),
  'icon-cpp': svg('<path d="M12 3 4 7v10l8 4 8-4V7z"/><path d="M9 11a2.5 2.5 0 1 1 0 3M14 12h4M16 10v4"/>'),
  'icon-java': svg('<path d="M5 17c3 1.5 8 1.5 12 0M7 13c2.5 1 7 1 10 0M8 9c2 .8 5 .8 7 0"/><path d="M12 3c1.5 2-1 3-1 5 0 1 1 2 2 2"/>'),
  'icon-sql': svg('<ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v6c0 1.7 3.1 3 7 3s7-1.3 7-3V6"/><path d="M5 12v6c0 1.7 3.1 3 7 3s7-1.3 7-3v-6"/>'),
  'icon-bash': svg('<rect x="3" y="4" width="18" height="16" rx="2"/><path d="m7 9 3 3-3 3M13 15h4"/>'),
  'icon-generic': svg('<path d="m8 6-6 6 6 6M16 6l6 6-6 6"/>'),
};

export function renderIcon(name) {
  return ICONS[name] || ICONS.codeLab;
}

export function renderPackIcon(iconSvgId) {
  return PACK_ICONS[iconSvgId] || PACK_ICONS['icon-generic'];
}

/** Fill every [data-icon] placeholder in the DOM with its SVG. */
export function hydrateIcons(root = document) {
  root.querySelectorAll('[data-icon]').forEach((el) => {
    el.innerHTML = renderIcon(el.dataset.icon);
  });
}
