// Sidebar / topbar navigation: view switching, breadcrumb, mobile menu.
import { $, state } from '../store.js';
import { hydrateIcons } from '../icons.js';

export function showView(name) {
  state.view = name;
  document.querySelectorAll('.view').forEach((v) => v.classList.toggle('active', v.id === `view-${name}`));
  document.querySelectorAll('.nav-item').forEach((b) => b.classList.toggle('active', b.dataset.view === name));
  const crumb = $('page-crumb');
  if (crumb) crumb.textContent = name.replaceAll('-', ' ').toUpperCase();
  $('sidebar')?.classList.remove('open');
  document.dispatchEvent(new CustomEvent('view:shown', { detail: name }));
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

export function initHeader() {
  hydrateIcons(document);
  document.querySelectorAll('[data-view]').forEach((b) => b.addEventListener('click', () => showView(b.dataset.view)));
  document.querySelectorAll('[data-go]').forEach((b) => b.addEventListener('click', () => showView(b.dataset.go)));
  document.querySelector('[data-view-link="dashboard"]')?.addEventListener('click', (e) => {
    e.preventDefault();
    showView('dashboard');
  });
  $('mobile-menu')?.addEventListener('click', () => $('sidebar').classList.toggle('open'));
}
