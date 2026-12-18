'use strict';

/*
 * Triade Browser - interface (processus de rendu)
 * Toutes les actions passent par window.triade (voir preload.js) ;
 * l'etat complet est pousse par le processus principal (state:sync).
 */

const $ = (sel) => document.querySelector(sel);

const QUICK_LINKS = [
  { label: 'z.ai - Chat', url: 'https://chat.z.ai/', tile: 'Z', color: '#5b6cff' },
  { label: 'Google Drive', url: 'https://drive.google.com/', tile: 'D', color: '#1a73e8' },
  { label: 'Google Docs', url: 'https://docs.google.com/document/u/0/', tile: 'W', color: '#4285f4' },
  { label: 'Gmail', url: 'https://mail.google.com/', tile: 'M', color: '#ea4335' }
];

let state = { tabs: [], sessions: [], activeTabId: null, settings: {}, platform: '', appVersion: '' };
let selectedSessionId = null;
let settingsOpen = false;
let renamingSessionId = null;
let lastActiveTabId = null;

function activeTab() {
  return state.tabs.find((t) => t.id === state.activeTabId) || null;
}
function sessionById(id) {
  return state.sessions.find((s) => s.id === id) || null;
}
function escapeHtml(value) {
  return String(value == null ? '' : value).replace(/[&<>"']/g, (c) => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));
}
function tabLabel(tab) {
  if (tab.isNewTab) return 'Nouvelle page';
  const base = tab.title || tab.url || '';
  return tab.hibernated ? base + ' (en veille)' : base;
}
function svgX() {
  return '<svg width="9" height="9" viewBox="0 0 10 10"><path d="M1 1 L9 9 M9 1 L1 9" stroke="currentColor" stroke-width="1.4"/></svg>';
}

/* ------------------------------------------------------------------ */
/* Rendu                                                               */
/* ------------------------------------------------------------------ */

function render() {
  if (state.activeTabId !== lastActiveTabId) {
    lastActiveTabId = state.activeTabId;
    settingsOpen = false;
  }
  document.body.classList.toggle('mac', state.platform === 'darwin');
  renderTabs();
  renderToolbar();
  renderNewtab();
  renderSettings();
  renderError();
}

function renderTabs() {
  const strip = $('#tabs');
  strip.innerHTML = '';
  for (const tab of state.tabs) {
    const ses = sessionById(tab.sessionId);
    const dotColor = ses ? ses.color : '#5a6270';
    const el = document.createElement('div');
    el.className = 'tab' +
      (tab.id === state.activeTabId ? ' active' : '') +
      (tab.hibernated ? ' hibernated' : '');
    el.title = (ses ? ses.name + ' - ' : '') + (tab.url || 'Nouvelle page');

    const fav = tab.favicon
      ? '<img class="fav-img" src="' + escapeHtml(tab.favicon) + '" alt="">'
      : '<span class="fav-letter" style="background:' + dotColor + '">' + (tab.isNewTab ? '+' : 'T') + '</span>';

    el.innerHTML =
      '<span class="tab-dot" style="background:' + dotColor + '"></span>' +
      '<span class="tab-fav">' + fav + '</span>' +
      '<span class="tab-title">' + escapeHtml(tabLabel(tab)) + '</span>' +
      (tab.loading ? '<span class="spinner"></span>' : '') +
      '<button class="tab-close" title="Fermer l\'onglet">' + svgX() + '</button>';

    el.addEventListener('click', (e) => {
      if (e.target.closest('.tab-close')) return;
      window.triade.activateTab(tab.id);
    });
    el.addEventListener('auxclick', (e) => {
      if (e.button === 1) window.triade.closeTab(tab.id);
    });
    el.querySelector('.tab-close').addEventListener('click', (e) => {
      e.stopPropagation();
      window.triade.closeTab(tab.id);
    });
    strip.appendChild(el);
  }
}

function renderToolbar() {
  const at = activeTab();
  const hasPage = !!(at && !at.isNewTab);
  $('#btn-back').disabled = !(at && at.canGoBack);
  $('#btn-fwd').disabled = !(at && at.canGoForward);
  $('#btn-reload').disabled = !hasPage;

  const addr = $('#address');
  if (document.activeElement !== addr) {
    addr.value = hasPage ? (at.url || '') : '';
  }

  const badge = $('#session-badge');
  const ses = at ? sessionById(at.sessionId) : null;
  if (ses) {
    badge.classList.remove('hidden');
    badge.querySelector('.dot').style.background = ses.color;
    badge.querySelector('.name').textContent = ses.name;
  } else {
    badge.classList.add('hidden');
  }
}

function renderNewtab() {
  const at = activeTab();
  const nt = $('#newtab');
  if (!at || !at.isNewTab || settingsOpen) { nt.classList.add('hidden'); return; }
  nt.classList.remove('hidden');

  if (!sessionById(selectedSessionId)) {
    selectedSessionId = at.sessionId && sessionById(at.sessionId)
      ? at.sessionId
      : (state.sessions[0] ? state.sessions[0].id : null);
  }

  const chips = $('#nt-sessions');
  chips.innerHTML = '';
  for (const s of state.sessions) {
    const chip = document.createElement('button');
    chip.type = 'button';
    chip.className = 'chip' + (s.id === selectedSessionId ? ' selected' : '');
    chip.innerHTML = '<span class="dot" style="background:' + s.color + '"></span>' + escapeHtml(s.name);
    chip.addEventListener('click', () => { selectedSessionId = s.id; renderNewtab(); });
    chips.appendChild(chip);
  }
  const addChip = document.createElement('button');
  addChip.type = 'button';
  addChip.className = 'chip add';
  addChip.textContent = '+ Nouvelle session';
  addChip.addEventListener('click', async () => {
    const res = await window.triade.newSession();
    selectedSessionId = res.sessionId;
  });
  chips.appendChild(addChip);

  const grid = $('#nt-links');
  grid.innerHTML = '';
  for (const link of QUICK_LINKS) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'qlink';
    b.innerHTML =
      '<span class="ql-tile" style="background:' + link.color + '">' + link.tile + '</span>' +
      '<span class="ql-label">' + escapeHtml(link.label) + '</span>';
    b.addEventListener('click', () => {
      window.triade.navigate(at.id, link.url, selectedSessionId);
    });
    grid.appendChild(b);
  }
}

function renderSettings() {
  const overlay = $('#settings');
  if (!settingsOpen) { overlay.classList.add('hidden'); return; }
  overlay.classList.remove('hidden');

  $('#set-hibernate').checked = !!state.settings.hibernationEnabled;
  const delay = String(state.settings.hibernateAfterMin || 10);
  const select = $('#set-hibernate-delay');
  if ([...select.options].some((o) => o.value === delay)) select.value = delay;

  const list = $('#sessions-list');
  list.innerHTML = '';
  for (const s of state.sessions) {
    const count = state.tabs.filter((t) => t.sessionId === s.id).length;
    const row = document.createElement('div');
    row.className = 'session-row';
    row.innerHTML =
      '<span class="dot" style="background:' + s.color + '"></span>' +
      (renamingSessionId === s.id
        ? '<input class="rename" value="' + escapeHtml(s.name) + '">'
        : '<span class="session-name">' + escapeHtml(s.name) + '</span>') +
      '<span class="muted">' + count + ' onglet' + (count > 1 ? 's' : '') + '</span>' +
      '<div class="session-actions">' +
      '<button data-act="open" class="link-btn">Ouvrir un onglet</button>' +
      '<button data-act="rename" class="link-btn">Renommer</button>' +
      '<button data-act="clear" class="link-btn">Vider les donnees</button>' +
      '<button data-act="delete" class="link-btn danger">Supprimer</button>' +
      '</div>';

    row.querySelectorAll('button').forEach((btn) => {
      btn.addEventListener('click', () => sessionAction(s, btn.dataset.act));
    });

    if (renamingSessionId === s.id) {
      const input = row.querySelector('input.rename');
      input.focus();
      input.select();
      input.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') {
          const name = input.value.trim() || s.name;
          renamingSessionId = null;
          window.triade.renameSession(s.id, name);
        } else if (e.key === 'Escape') {
          renamingSessionId = null;
          render();
        }
      });
      input.addEventListener('blur', () => { renamingSessionId = null; render(); });
    }
    list.appendChild(row);
  }

  $('#about-line').textContent =
    'Triade Browser ' + (state.appVersion || '1.0.0') +
    ' - navigateur leger multi-sessions optimise pour z.ai et Google Drive.';
}

function sessionAction(s, act) {
  if (act === 'open') {
    settingsOpen = false;
    window.triade.newTab(s.id);
  } else if (act === 'rename') {
    renamingSessionId = s.id;
    render();
  } else if (act === 'clear') {
    if (confirm('Supprimer cookies et stockage de la session "' + s.name + '" ?\n' +
      'Vous serez deconnecte des sites ouverts dans cette session.')) {
      window.triade.clearSession(s.id);
    }
  } else if (act === 'delete') {
    if (confirm('Supprimer la session "' + s.name + '" et fermer ses onglets ?\n' +
      'Les donnees de connexion associees seront effacees.')) {
      window.triade.deleteSession(s.id);
    }
  }
}

function renderError() {
  const at = activeTab();
  const banner = $('#error-banner');
  if (at && at.lastError && !at.isNewTab) {
    banner.classList.remove('hidden');
    $('#err-msg').textContent = (at.lastError.desc || '') + ' (' + at.lastError.code + ')';
  } else {
    banner.classList.add('hidden');
  }
}

/* ------------------------------------------------------------------ */
/* Evenements                                                          */
/* ------------------------------------------------------------------ */

async function init() {
  state = await window.triade.get();
  render();

  window.triade.onState((next) => { state = next; render(); });
  window.triade.onFocusAddress(() => { const a = $('#address'); a.focus(); a.select(); });

  $('#btn-newtab').addEventListener('click', () => {
    const at = activeTab();
    window.triade.newTab(at ? at.sessionId : null);
  });
  $('#btn-back').addEventListener('click', () => {
    const at = activeTab(); if (at) window.triade.tabAction(at.id, 'back');
  });
  $('#btn-fwd').addEventListener('click', () => {
    const at = activeTab(); if (at) window.triade.tabAction(at.id, 'forward');
  });
  $('#btn-reload').addEventListener('click', () => {
    const at = activeTab(); if (at) window.triade.tabAction(at.id, 'reload');
  });

  const address = $('#address');
  address.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      const at = activeTab();
      if (at && address.value.trim()) {
        window.triade.navigate(at.id, address.value, null);
        address.blur();
      }
    }
  });

  $('#btn-newsession').addEventListener('click', () => { window.triade.newSession(); });

  $('#btn-settings').addEventListener('click', () => { settingsOpen = !settingsOpen; render(); });
  $('#btn-close-settings').addEventListener('click', () => { settingsOpen = false; render(); });

  $('#nt-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const at = activeTab();
    const input = $('#nt-address');
    if (at && input.value.trim()) {
      window.triade.navigate(at.id, input.value, selectedSessionId);
      input.value = '';
    }
  });

  $('#set-hibernate').addEventListener('change', (e) => {
    window.triade.setSettings({ hibernationEnabled: e.target.checked });
  });
  $('#set-hibernate-delay').addEventListener('change', (e) => {
    window.triade.setSettings({ hibernateAfterMin: parseInt(e.target.value, 10) });
  });
  $('#btn-add-session').addEventListener('click', () => { window.triade.newSession(); });

  $('#btn-retry').addEventListener('click', () => {
    const at = activeTab(); if (at) window.triade.tabAction(at.id, 'reload');
  });

  $('#wc-min').addEventListener('click', () => window.triade.windowControl('minimize'));
  $('#wc-max').addEventListener('click', () => window.triade.windowControl('maximize'));
  $('#wc-close').addEventListener('click', () => window.triade.windowControl('close'));

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && settingsOpen) { settingsOpen = false; render(); }
  });
}

init();
