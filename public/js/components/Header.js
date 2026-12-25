// Sidebar / topbar navigation: view switching, breadcrumb, mobile menu.
import { $, state } from '../store.js';
import { hydrateIcons } from '../icons.js';

export function showView(name) {
  state.view = name;
  document.querySelectorAll('.view').forEach((v) => v.classList.toggle('active', v.id === `view-${name}`));
  document.querySelectorAll('.nav-item').forEach((b) => {
    const on = b.dataset.view === name;
    b.classList.toggle('active', on);
    if (on) b.setAttribute('aria-current', 'page');
    else b.removeAttribute('aria-current');
  });
  const crumb = $('page-crumb');
  if (crumb) crumb.textContent = name.replaceAll('-', ' ').toUpperCase();
  document.title = `${name.replaceAll('-', ' ')} · MasterCode Owl`;
  $('sidebar')?.classList.remove('open');
  $('mobile-menu')?.setAttribute('aria-expanded', 'false');
  document.dispatchEvent(new CustomEvent('view:shown', { detail: name }));
  const reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
}

export function initHeader() {
  hydrateIcons(document);
  document.querySelectorAll('[data-view]').forEach((b) => b.addEventListener('click', () => showView(b.dataset.view)));
  document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', () => showView(b.dataset.go)));
  document.querySelector('[data-view-link="dashboard"]')?.addEventListener('click', (e) => {
    e.preventDefault();
    showView('dashboard');
  });
  const menu = $('mobile-menu');
  const sidebar = $('sidebar');
  menu?.addEventListener('click', () => {
    const open = sidebar.classList.toggle('open');
    menu.setAttribute('aria-expanded', String(open));
    menu.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && sidebar?.classList.contains('open')) {
      sidebar.classList.remove('open');
      menu?.setAttribute('aria-expanded', 'false');
      menu?.focus();
    }
  });
}
