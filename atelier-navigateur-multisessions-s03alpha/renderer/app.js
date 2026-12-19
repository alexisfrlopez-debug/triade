'use strict';

/*
 * Triade Browser - interface (processus de rendu)
 * Toutes les actions passent par window.triade (voir preload.js) ;
 * l'etat complet est pousse par le processus principal (state:sync).
 * v1.2.0 : renommage rapide des sessions (crayon au survol des puces de la
 * page de demarrage, badge de session cliquable, dialogue dedie).
 */

const $ = (sel) => document.querySelector(sel);

const BASE_CHROME_H = 120;    // a garder en phase avec BASE_CHROME_H de main.js
const BOOKMARKS_BAR_H = 36;   // a garder en phase avec BOOKMARKS_BAR_H de main.js

const QUICK_LINKS = [
  { label: 'z.ai - Chat', url: 'https://chat.z.ai/', tile: 'Z', color: '#5b6cff' },
  { label: 'Google Drive', url: 'https://drive.google.com/', tile: 'D', color: '#1a73e8' },
  { label: 'Google Docs', url: 'https://docs.google.com/document/u/0/', tile: 'W', color: '#4285f4' },
  { label: 'Gmail', url: 'https://mail.google.com/', tile: 'M', color: '#ea4335' }
];

let state = {
  tabs: [], sessions: [], bookmarks: [], activeTabId: null,
  settings: {}, platform: '', appVersion: ''
};
let settingsOpen = false;
let importOpen = false;
let renamingSessionId = null;
let renameTargetId = null;       // v1.2.0 : session visee par le dialogue de renommage
let lastActiveTabId = null;
let importSourcesCache = null;   // [{ id, kind, browser, name, hasCookies, hasBookmarks }]
let importBusy = {};             // sourceId -> true pendant un import
let importStatus = {};           // sourceId -> { text, cls } persiste entre les rendus

function impDomId(sourceId) {
  return String(sourceId).replace(/[^a-zA-Z0-9_-]/g, '');
}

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
function hostOf(url) {
  try { return new URL(url).hostname; } catch (e) { return url; }
}
function svgX() {
  return '<svg width="9" height="9" viewBox="0 0 10 10"><path d="M1 1 L9 9 M9 1 L1 9" stroke="currentColor" stroke-width="1.4"/></svg>';
}
function pencilSvg() {
  return '<svg width="11" height="11" viewBox="0 0 16 16"><path d="M2.6 13.4 l0.5 -2.5 8 -8 2 2 -8 8 z M10.4 3.4 l1.6 -1.6 2 2 -1.6 1.6" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg>';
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

  const barVisible = !!state.settings.bookmarksBarVisible;
  document.documentElement.style.setProperty(
    '--chrome-h', (BASE_CHROME_H + (barVisible ? BOOKMARKS_BAR_H : 0)) + 'px'
  );

  renderTabs();
  renderToolbar();
  renderBookmarksBar();
  renderNewtab();
  renderSettings();
  renderImport();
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
    badge.title = 'Session "' + ses.name + '" - cliquer pour renommer';
  } else {
    badge.classList.add('hidden');
  }

  // Etoile : pleine (or) si la page courante est deja un favori
  const starBtn = $('#btn-bm-add');
  const starred = !!(at && !at.isNewTab && state.bookmarks.some((b) => b.url === at.url));
  starBtn.classList.toggle('starred', starred);
  starBtn.disabled = !hasPage;
  starBtn.title = starred ? 'Retirer des favoris' : 'Ajouter cette page aux favoris (Ctrl+D)';

  $('#btn-bm-toggle').classList.toggle('active-btn', !!state.settings.bookmarksBarVisible);
}

function renderBookmarksBar() {
  const bar = $('#bm-bar');
  if (!state.settings.bookmarksBarVisible) { bar.classList.add('hidden'); return; }
  bar.classList.remove('hidden');

  const wrap = $('#bm-items');
  wrap.innerHTML = '';
  if (!state.bookmarks.length) {
    const hint = document.createElement('span');
    hint.className = 'bm-hint';
    hint.textContent = 'Aucun favori : cliquez sur l\'etoile de la barre d\'outils (Ctrl+D) ou sur Importer...';
    wrap.appendChild(hint);
    return;
  }
  for (const b of state.bookmarks) {
    const item = document.createElement('div');
    item.className = 'bm-item';
    item.title = b.url;
    const label = document.createElement('button');
    label.className = 'bm-link';
    label.innerHTML = '<svg width="11" height="11" viewBox="0 0 16 16"><path d="M4 3 h8 v10 L8 10 L4 13 Z" fill="currentColor"/></svg>' +
      '<span>' + escapeHtml(b.title || hostOf(b.url)) + '</span>';
    label.addEventListener('click', () => { window.triade.openInBestTab(b.url); });
    const del = document.createElement('button');
    del.className = 'bm-x';
    del.title = 'Retirer ce favori';
    del.innerHTML = svgX();
    del.addEventListener('click', (e) => { e.stopPropagation(); window.triade.removeBookmark(b.id); });
    item.appendChild(label);
    item.appendChild(del);
    wrap.appendChild(item);
  }
}

function renderNewtab() {
  const at = activeTab();
  const nt = $('#newtab');
  if (!at || !at.isNewTab || settingsOpen || importOpen) { nt.classList.add('hidden'); return; }
  nt.classList.remove('hidden');

  const chips = $('#nt-sessions');
  chips.innerHTML = '';
  for (const s of state.sessions) {
    const selected = at.sessionId === s.id;
    // v1.2.0 : la puce devient une capsule a deux zones — ouvrir (zone
    // principale) et renommer (crayon au survol ; double-clic et clic droit aussi).
    const chip = document.createElement('div');
    chip.className = 'chip' + (selected ? ' selected' : '');

    const main = document.createElement('button');
    main.type = 'button';
    main.className = 'chip-main';
    main.title = 'Rouvrir "' + s.name + '" dans un nouvel onglet';
    main.innerHTML = '<span class="dot" style="background:' + s.color + '"></span>' +
      '<span class="chip-name">' + escapeHtml(s.name) + '</span>';
    main.addEventListener('click', () => { window.triade.newTab(s.id); });

    const ren = document.createElement('button');
    ren.type = 'button';
    ren.className = 'chip-rename';
    ren.title = 'Renommer la session "' + s.name + '"';
    ren.innerHTML = pencilSvg();
    ren.addEventListener('click', (e) => { e.stopPropagation(); openRenameDialog(s.id); });

    chip.addEventListener('dblclick', () => { openRenameDialog(s.id); });
    chip.addEventListener('contextmenu', (e) => { e.preventDefault(); openRenameDialog(s.id); });
    chip.appendChild(main);
    chip.appendChild(ren);
    chips.appendChild(chip);
  }
  const addChip = document.createElement('button');
  addChip.type = 'button';
  addChip.className = 'chip add';
  addChip.textContent = '+ Nouvelle session';
  addChip.addEventListener('click', async () => { await window.triade.newSession(); });
  chips.appendChild(addChip);

  const grid = $('#nt-links');
  grid.innerHTML = '';
  for (const link of QUICK_LINKS) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'qlink';
    b.title = 'Ouvrir dans la session "' + (sessionById(at.sessionId) ? sessionById(at.sessionId).name : '') + '"';
    b.innerHTML =
      '<span class="ql-tile" style="background:' + link.color + '">' + link.tile + '</span>' +
      '<span class="ql-label">' + escapeHtml(link.label) + '</span>';
    b.addEventListener('click', () => {
      // L'onglet courant est vierge : il garde sa session (celle de la puce cliquee)
      window.triade.navigate(at.id, link.url, null);
    });
    grid.appendChild(b);
  }
}

function renderSettings() {
  const overlay = $('#settings');
  if (!settingsOpen || importOpen) { overlay.classList.add('hidden'); return; }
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
      '<button data-act="open" class="link-btn">Ouvrir</button>' +
      '<button data-act="rename" class="link-btn">Renommer</button>' +
      '<button data-act="duplicate" class="link-btn">Dupliquer</button>' +
      '<button data-act="clear" class="link-btn">Vider</button>' +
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
    'Triade Browser ' + (state.appVersion || '1.2.0') +
    ' - navigateur leger multi-sessions optimise pour z.ai et Google Drive.';
}

async function sessionAction(s, act) {
  if (act === 'open') {
    settingsOpen = false;
    window.triade.newTab(s.id);
  } else if (act === 'rename') {
    renamingSessionId = s.id;
    render();
  } else if (act === 'duplicate') {
    settingsOpen = false;
    const res = await window.triade.duplicateSession(s.id);
    if (res && res.ok) {
      alert('Session dupliquee : ' + s.name + ' (copie)\n' +
        res.copied + ' fichiers copies' +
        (res.copyErrors ? ' (' + res.copyErrors + ' fichiers occupes non copies - fermez les onglets de cette session et reessayez pour une copie integrale)' : ''));
    }
  } else if (act === 'clear') {
    if (confirm('Supprimer cookies et stockage de la session "' + s.name + '" ?\n' +
      'Vous serez deconnecte des sites ouverts dans cette session.')) {
      window.triade.clearSession(s.id);
    }
  } else if (act === 'delete') {
    if (confirm('Supprimer la session "' + s.name + '" et fermer ses onglets ?\n' +
      'Les donnees de connexion associees seront effacees du disque.')) {
      window.triade.deleteSession(s.id);
    }
  }
}

/* ---------------- Renommage rapide d'une session (v1.2.0) ---------------- */

function openRenameDialog(sessionId) {
  const s = sessionById(sessionId);
  if (!s) return;
  renameTargetId = s.id;
  $('#rename-current').textContent = s.name;
  $('#rename-dot').style.background = s.color;
  const input = $('#rename-input');
  input.value = s.name;
  input.maxLength = 40;
  $('#rename-overlay').classList.remove('hidden');
  input.focus();
  input.select();
}

function closeRenameDialog() {
  renameTargetId = null;
  $('#rename-overlay').classList.add('hidden');
}

/* ---------------- Page d'import ---------------- */

function renderImport() {
  const overlay = $('#import');
  if (!importOpen) { overlay.classList.add('hidden'); return; }
  overlay.classList.remove('hidden');

  const sel = $('#imp-session');
  const previous = sel.value;
  sel.innerHTML = '';
  for (const s of state.sessions) {
    const opt = document.createElement('option');
    opt.value = s.id;
    opt.textContent = s.name;
    sel.appendChild(opt);
  }
  if (previous && sessionById(previous)) sel.value = previous;

  const box = $('#imp-sources');
  if (!importSourcesCache) {
    box.innerHTML = '<p class="hint">Analyse en cours...</p>';
    return;
  }
  box.innerHTML = '';
  if (!importSourcesCache.length) {
    box.innerHTML = '<p class="hint">Aucun profil de navigateur detecte dans les emplacements habituels.</p>';
    return;
  }
  for (const src of importSourcesCache) {
    const row = document.createElement('div');
    row.className = 'imp-row';
    const busy = !!importBusy[src.id];
    row.innerHTML =
      '<div class="imp-name"><span class="imp-dot" data-kind="' + escapeHtml(src.kind) + '"></span>' +
      '<div><div class="imp-title">' + escapeHtml(src.browser) + ' <span class="muted">' + escapeHtml(src.name) + '</span></div>' +
      '<div class="imp-status' + (importStatus[src.id] && importStatus[src.id].cls ? ' ' + importStatus[src.id].cls : '') +
      '" id="imp-status-' + impDomId(src.id) + '">' +
      (busy ? 'import en cours...' : (importStatus[src.id] ? escapeHtml(importStatus[src.id].text) : '')) +
      '</div></div></div>' +
      '<div class="imp-actions">' +
      '<button data-kind="cookies"' + (src.hasCookies ? '' : ' disabled') + '>Cookies</button>' +
      '<button data-kind="bookmarks"' + (src.hasBookmarks ? '' : ' disabled') + '>Favoris</button>' +
      '</div>';
    row.querySelectorAll('.imp-actions button').forEach((btn) => {
      btn.disabled = busy || btn.disabled;
      btn.addEventListener('click', () => importFromSource(src, btn.dataset.kind));
    });
    box.appendChild(row);
  }
}

function setImpStatus(sourceId, text, cls) {
  importStatus[sourceId] = { text: text || '', cls: cls || '' };
  const el = $('#imp-status-' + impDomId(sourceId));
  if (el) {
    el.textContent = text || '';
    el.className = 'imp-status' + (cls ? ' ' + cls : '');
  }
}

async function importFromSource(src, kind) {
  const sessionId = $('#imp-session').value;
  if (!sessionId) return;
  importBusy[src.id] = true;
  renderImport();
  try {
    if (kind === 'cookies') {
      const res = await window.triade.importCookies(sessionId, src.id);
      if (res && res.ok) setImpStatus(src.id, res.note || 'termine', res.imported ? 'ok' : 'warn');
      else setImpStatus(src.id, (res && res.error) || 'echec', 'err');
    } else {
      const res = await window.triade.importBookmarks(src.id);
      if (res && res.ok) {
        setImpStatus(src.id, res.added + ' favori' + (res.added > 1 ? 's' : '') + ' ajoute' +
          (res.added > 1 ? 's' : '') + ' (' + res.total + ' lus)', 'ok');
      } else setImpStatus(src.id, (res && res.error) || 'echec', 'err');
    }
  } catch (err) {
    setImpStatus(src.id, 'erreur pendant l\'import', 'err');
  } finally {
    delete importBusy[src.id];
    renderImport();
  }
}

async function openImportOverlay() {
  importOpen = true;
  settingsOpen = false;
  importStatus = {};
  render();
  try {
    importSourcesCache = await window.triade.importSources();
  } catch (err) {
    importSourcesCache = [];
  }
  renderImport();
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
  window.triade.onOpenImport(() => { openImportOverlay(); });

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

  $('#btn-bm-add').addEventListener('click', async () => {
    const at = activeTab();
    if (!at || at.isNewTab) return;
    const existing = state.bookmarks.find((b) => b.url === at.url);
    if (existing) await window.triade.removeBookmark(existing.id);
    else await window.triade.addBookmarkCurrent();
  });
  $('#btn-bm-toggle').addEventListener('click', () => { window.triade.toggleBookmarksBar(); });

  $('#btn-newsession').addEventListener('click', () => { window.triade.newSession(); });

  $('#btn-settings').addEventListener('click', () => { settingsOpen = !settingsOpen; render(); });
  $('#btn-close-settings').addEventListener('click', () => { settingsOpen = false; render(); });
  $('#btn-open-import').addEventListener('click', () => { openImportOverlay(); });

  $('#btn-import').addEventListener('click', () => { openImportOverlay(); });
  $('#btn-close-import').addEventListener('click', () => { importOpen = false; render(); });
  $('#btn-imp-rescan').addEventListener('click', async () => {
    importSourcesCache = null;
    renderImport();
    importSourcesCache = await window.triade.importSources();
    renderImport();
  });
  $('#btn-imp-open-session').addEventListener('click', () => {
    const sessionId = $('#imp-session').value;
    if (sessionId) { importOpen = false; window.triade.newTab(sessionId); }
  });
  $('#btn-imp-txt').addEventListener('click', async () => {
    const sessionId = $('#imp-session').value;
    if (!sessionId) return;
    const out = $('#imp-txt-result');
    out.textContent = 'Import en cours...';
    const res = await window.triade.importCookiesFile(sessionId);
    if (res && res.canceled) { out.textContent = ''; return; }
    if (res && res.ok) { out.textContent = res.note || 'termine'; out.className = 'hint'; }
    else { out.textContent = (res && res.error) || 'echec'; out.className = 'hint imp-err'; }
  });

  $('#nt-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const at = activeTab();
    const input = $('#nt-address');
    if (at && input.value.trim()) {
      window.triade.navigate(at.id, input.value, null);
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

  // v1.2.0 : renommage rapide — badge de session cliquable + dialogue dedie.
  $('#session-badge').addEventListener('click', () => {
    const at = activeTab();
    if (at && at.sessionId) openRenameDialog(at.sessionId);
  });
  $('#btn-close-rename').addEventListener('click', () => { closeRenameDialog(); });
  $('#btn-rename-cancel').addEventListener('click', () => { closeRenameDialog(); });
  $('#rename-overlay').addEventListener('click', (e) => {
    if (e.target.id === 'rename-overlay') closeRenameDialog();
  });
  $('#rename-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const s = sessionById(renameTargetId);
    const name = $('#rename-input').value.trim();
    if (s && name) window.triade.renameSession(s.id, name);
    closeRenameDialog();
  });

  $('#btn-retry').addEventListener('click', () => {
    const at = activeTab(); if (at) window.triade.tabAction(at.id, 'reload');
  });

  $('#wc-min').addEventListener('click', () => window.triade.windowControl('minimize'));
  $('#wc-max').addEventListener('click', () => window.triade.windowControl('maximize'));
  $('#wc-close').addEventListener('click', () => window.triade.windowControl('close'));

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (importOpen) { importOpen = false; render(); }
      else if (settingsOpen) { settingsOpen = false; render(); }
      else if (renameTargetId) { closeRenameDialog(); }
    }
  });
}

init();
