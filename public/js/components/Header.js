// Sidebar / topbar navigation with URL-backed views and accessible mobile drawer.
import { $, state } from '../store.js';
import { hydrateIcons } from '../icons.js';

const VIEWS = new Set([
  'dashboard', 'code-lab', 'repo-scanner', 'language-packs',
  'defect-library', 'knowledge', 'owl-chat', 'certificate',
]);

function viewFromLocation() {
  const value = window.location.hash.replace(/^#/, '').trim();
  return VIEWS.has(value) ? value : 'dashboard';
}

export function showView(name, options = {}) {
  if (!VIEWS.has(name)) return false;
  const { history = 'push', scroll = true } = options;
  state.view = name;
  document.querySelectorAll('.view').forEach((view) => {
    const active = view.id === `view-${name}`;
    view.classList.toggle('active', active);
    view.setAttribute('aria-hidden', String(!active));
  });
  document.querySelectorAll('.nav-item').forEach((button) => {
    const active = button.dataset.view === name;
    button.classList.toggle('active', active);
    if (active) button.setAttribute('aria-current', 'page');
    else button.removeAttribute('aria-current');
  });
  const crumb = $('page-crumb');
  if (crumb) crumb.textContent = name.replaceAll('-', ' ').toUpperCase();
  document.title = `${name.replaceAll('-', ' ')} · MasterCode Owl`;

  const nextHash = `#${name}`;
  if (history !== 'none' && window.location.hash !== nextHash) {
    if (history === 'replace') window.history.replaceState({ view: name }, '', nextHash);
    else window.history.pushState({ view: name }, '', nextHash);
  }

  closeMobileMenu();
  document.dispatchEvent(new CustomEvent('view:shown', { detail: name }));
  if (scroll) {
    const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
  }
  return true;
}

function closeMobileMenu() {
  const sidebar = $('sidebar');
  const menu = $('mobile-menu');
  sidebar?.classList.remove('open');
  menu?.setAttribute('aria-expanded', 'false');
  menu?.setAttribute('aria-label', 'Open navigation');
}

export function initHeader() {
  hydrateIcons(document);
  document.querySelectorAll('[data-view]').forEach((button) => {
    button.addEventListener('click', () => showView(button.dataset.view));
  });
  document.querySelectorAll('[data-go]').forEach((button) => {
    button.addEventListener('click', () => showView(button.dataset.go));
  });
  document.querySelector('[data-view-link="dashboard"]')?.addEventListener('click', (event) => {
    event.preventDefault();
    showView('dashboard');
  });

  const menu = $('mobile-menu');
  const sidebar = $('sidebar');
  menu?.addEventListener('click', () => {
    const open = sidebar.classList.toggle('open');
    menu.setAttribute('aria-expanded', String(open));
    menu.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
  });
  document.addEventListener('click', (event) => {
    if (!sidebar?.classList.contains('open')) return;
    if (sidebar.contains(event.target) || menu?.contains(event.target)) return;
    closeMobileMenu();
  });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && sidebar?.classList.contains('open')) {
      closeMobileMenu();
      menu?.focus();
    }
  });
  const syncFromLocation = () => {
    const name = viewFromLocation();
    if (name !== state.view) showView(name, { history: 'none' });
  };
  window.addEventListener('hashchange', syncFromLocation);
  window.addEventListener('popstate', syncFromLocation);

  // Preserve direct links and browser reloads. The current path remains intact;
  // only the hash identifies which workspace panel is visible.
  showView(viewFromLocation(), { history: 'none', scroll: false });
}
