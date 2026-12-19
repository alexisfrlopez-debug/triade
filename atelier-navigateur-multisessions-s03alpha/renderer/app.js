'use strict';

/*
 * Zeta - interface (processus de rendu)
 * Toutes les actions passent par window.zeta (voir preload.js) ;
 * l'etat complet est pousse par le processus principal (state:sync).
 *
 * v1.2.0 : renommage rapide des sessions (crayon au survol des puces de la
 * page de demarrage, badge de session cliquable, dialogue dedie).
 * v2.0.0 : reglages par session (veille, privee, TOR/proxy avec liste libre
 * auto-actualisee), coffre de mots de passe par session (verrouillable ou
 * non), fenetres d'applications externes integrees en onglets (Windows),
 * menu contextuel par onglet (renommer la session, reglages, coffre).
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

const EMBED_EXTS = ['.exe', '.lnk', '.bat', '.cmd', '.pif'];

let state = {
  tabs: [], sessions: [], bookmarks: [], activeTabId: null,
  settings: {}, platform: '', appVersion: '', appName: 'Zeta',
  vaultStates: {}, proxies: { fetchedAt: 0, count: 0 },
  embedAvailable: false, embedPickActive: false
};
let settingsOpen = false;
let importOpen = false;
let renamingSessionId = null;
let renameTargetId = null;
let lastActiveTabId = null;
let importSourcesCache = null;
let importBusy = {};
let importStatus = {};

/* v2.0.0 */
let sessionSettingsId = null;   // id de la session dont on affiche les reglages
let vaultSessionId = null;      // id de la session du coffre affiche
let vaultEntries = null;        // cache des entrees du coffre affiche
let vaultStatus = '';           // message ephemerе du coffre
let vaultEditing = false;       // vrai quand le formulaire modifie une entree
let embedOpen = false;          // overlay « integrer une application »
let embedWindowsCache = null;   // liste des fenetres ouvertes
let embedBusy = false;
let proxyEntriesCache = null;   // page courante de la liste de proxys libres
let proxyBusy = false;
let proxyTestResults = {};      // url -> { ok, ms }
let ctxMenuState = null;        // { items, x, y } du menu contextuel
let pickCandidate = null;       // fenetre visee en mode capture
let revealedTimers = new Map(); // entryId -> timeout d'affichage temporaraire
let revealedEntries = new Set(); // entryId affiches en clair pour 10 s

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
  if (tab.kind === 'embed') {
    if (!tab.embed) return tab.title || 'Application';
    return tab.title || 'Fenetre integree';
  }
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
function gearSvg() {
  return '<svg width="11" height="11" viewBox="0 0 16 16"><circle cx="8" cy="8" r="2.6" fill="none" stroke="currentColor" stroke-width="1.3"/><path d="M8 2 v2 M8 12 v2 M2 8 h2 M12 8 h2 M3.8 3.8 l1.4 1.4 M10.8 10.8 l1.4 1.4 M12.2 3.8 l-1.4 1.4 M5.2 10.8 l-1.4 1.4" stroke="currentColor" stroke-width="1.3"/></svg>';
}
function windowSvg() {
  return '<svg width="11" height="11" viewBox="0 0 16 16"><rect x="1.5" y="2.5" width="13" height="9" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path d="M4 14 h8" stroke="currentColor" stroke-width="1.4"/></svg>';
}

function overlayOpen() {
  return settingsOpen || importOpen || !!sessionSettingsId || !!vaultSessionId || embedOpen;
}

function generatePassword(len) {
  const chars = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789!@#$%&*+-=?';
  let out = '';
  const rand = new Uint32Array(len || 16);
  crypto.getRandomValues(rand);
  for (let i = 0; i < (len || 16); i += 1) out += chars[rand[i] % chars.length];
  return out;
}

/* ------------------------------------------------------------------ */
/* Menu contextuel generique                                           */
/* ------------------------------------------------------------------ */

function showCtxMenu(items, x, y) {
  ctxMenuState = { items, x, y };
  renderCtxMenu();
}

function closeCtxMenu() {
  if (!ctxMenuState) return;
  ctxMenuState = null;
  $('#ctx-menu').classList.add('hidden');
}

function renderCtxMenu() {
  const el = $('#ctx-menu');
  if (!ctxMenuState) { el.classList.add('hidden'); return; }
  el.innerHTML = '';
  for (const it of ctxMenuState.items) {
    if (it.sep) {
      const sep = document.createElement('div');
      sep.className = 'ctx-sep';
      el.appendChild(sep);
      continue;
    }
    const btn = document.createElement('button');
    btn.className = 'ctx-item' + (it.danger ? ' danger' : '');
    btn.disabled = !!it.disabled;
    btn.textContent = it.label;
    btn.addEventListener('click', () => {
      const act = it.action;
      closeCtxMenu();
      if (act) act();
    });
    el.appendChild(btn);
  }
  el.classList.remove('hidden');
  const maxX = window.innerWidth - el.offsetWidth - 8;
  const maxY = window.innerHeight - el.offsetHeight - 8;
  el.style.left = Math.max(8, Math.min(ctxMenuState.x, maxX)) + 'px';
  el.style.top = Math.max(8, Math.min(ctxMenuState.y, maxY)) + 'px';
}

/* ------------------------------------------------------------------ */
/* Rendu                                                               */
/* ------------------------------------------------------------------ */

function render() {
  if (state.activeTabId !== lastActiveTabId) {
    lastActiveTabId = state.activeTabId;
    settingsOpen = false;
    if (sessionSettingsId) sessionSettingsId = null;
  }
  document.body.classList.toggle('mac', state.platform === 'darwin');
  document.body.classList.toggle('win32', state.platform === 'win32');

  const barVisible = !!state.settings.bookmarksBarVisible;
  document.documentElement.style.setProperty(
    '--chrome-h', (BASE_CHROME_H + (barVisible ? BOOKMARKS_BAR_H : 0)) + 'px'
  );

  renderTabs();
  renderToolbar();
  renderBookmarksBar();
  renderNewtab();
  renderEmbedStartpage();
  renderSettings();
  renderSessionSettings();
  renderVault();
  renderEmbedOverlay();
  renderImport();
  renderError();
  renderPickBanner();
}

function renderTabs() {
  const strip = $('#tabs');
  strip.innerHTML = '';
  for (const tab of state.tabs) {
    const ses = tab.kind === 'web' ? sessionById(tab.sessionId) : null;
    const dotColor = ses ? ses.color : '#8b5cf6';
    const el = document.createElement('div');
    el.className = 'tab' +
      (tab.id === state.activeTabId ? ' active' : '') +
      (tab.hibernated ? ' hibernated' : '') +
      (tab.kind === 'embed' ? ' embed-tab' : '');
    el.title = (tab.kind === 'embed'
      ? 'Fenetre d\'application — fermer l\'onglet la rend independante'
      : (ses ? ses.name + ' - ' : '') + (tab.url || 'Nouvelle page'));

    let fav;
    if (tab.kind === 'embed') {
      fav = '<span class="fav-window" title="Fenetre integree">' + windowSvg() + '</span>';
    } else if (tab.favicon) {
      fav = '<img class="fav-img" src="' + escapeHtml(tab.favicon) + '" alt="">';
    } else {
      fav = '<span class="fav-letter" style="background:' + dotColor + '">' + (tab.isNewTab ? '+' : 'T') + '</span>';
    }

    el.innerHTML =
      (tab.kind === 'web' ? '<span class="tab-dot" style="background:' + dotColor + '"></span>' : '') +
      '<span class="tab-fav">' + fav + '</span>' +
      '<span class="tab-title">' + escapeHtml(tabLabel(tab)) + '</span>' +
      (tab.loading ? '<span class="spinner"></span>' : '') +
      '<button class="tab-close" title="' +
      (tab.kind === 'embed' ? 'Detacher la fenetre (elle reste ouverte)' : 'Fermer l\'onglet') + '">' + svgX() + '</button>';

    el.addEventListener('click', (e) => {
      if (e.target.closest('.tab-close')) return;
      window.zeta.activateTab(tab.id);
    });
    el.addEventListener('auxclick', (e) => {
      if (e.button === 1) window.zeta.closeTab(tab.id);
    });
    el.addEventListener('contextmenu', (e) => {
      e.preventDefault();
      showCtxMenu(tabContextItems(tab), e.clientX, e.clientY);
    });
    el.querySelector('.tab-close').addEventListener('click', (e) => {
      e.stopPropagation();
      window.zeta.closeTab(tab.id);
    });
    strip.appendChild(el);
  }
}

function tabContextItems(tab) {
  const items = [];
  if (tab.kind === 'web') {
    const ses = sessionById(tab.sessionId);
    items.push({ label: 'Renommer la session' + (ses ? ' (« ' + ses.name + ' »)' : ''), action: () => openRenameDialog(tab.sessionId), disabled: !ses });
    items.push({ label: 'Reglages de la session...', action: () => openSessionSettings(tab.sessionId), disabled: !ses });
    items.push({ label: 'Coffre de mots de passe...', action: () => openVault(tab.sessionId), disabled: !ses });
    items.push({ sep: true });
    items.push({ label: 'Fermer l\'onglet', danger: true, action: () => window.zeta.closeTab(tab.id) });
  } else {
    if (tab.embedRelaunch) {
      items.push({ label: 'Relancer « ' + tab.embedRelaunch.split(/[\\/]/).pop() + ' »', action: () => window.zeta.embedLaunch(tab.embedRelaunch, tab.id) });
    }
    if (tab.embed) {
      items.push({ label: 'Detacher la fenetre (l\'application reste ouverte)', action: () => window.zeta.embedDetach(tab.id) });
    }
    items.push({ sep: true });
    items.push({ label: 'Fermer l\'onglet', danger: true, action: () => window.zeta.closeTab(tab.id) });
  }
  return items;
}

function renderToolbar() {
  const at = activeTab();
  const isWeb = !!(at && (at.kind === 'web'));
  const hasPage = !!(isWeb && !at.isNewTab);
  $('#btn-back').disabled = !(isWeb && at.canGoBack);
  $('#btn-fwd').disabled = !(isWeb && at.canGoForward);
  $('#btn-reload').disabled = !hasPage;

  const addr = $('#address');
  addr.disabled = !isWeb;
  if (document.activeElement !== addr) {
    addr.value = hasPage ? (at.url || '') : '';
  }

  const badge = $('#session-badge');
  const ses = isWeb ? sessionById(at.sessionId) : null;
  if (ses) {
    badge.classList.remove('hidden');
    badge.querySelector('.dot').style.background = ses.color;
    badge.querySelector('.name').textContent = ses.name;
    badge.title = 'Session "' + ses.name + '" — cliquer pour le menu (renommer, reglages, coffre)';
  } else {
    badge.classList.add('hidden');
  }

  const vaultBtn = $('#btn-vault');
  const vState = ses ? state.vaultStates[ses.id] : null;
  vaultBtn.classList.toggle('hidden', !ses);
  if (vState) {
    const on = vState.exists && (vState.unlocked || !vState.locked);
    vaultBtn.classList.toggle('active-btn', !!on);
    vaultBtn.title = 'Coffre de la session "' + ses.name + '" (' +
      (vState.exists ? (vState.locked ? (vState.unlocked ? 'deverrouille' : 'verrouille') : 'sans mot de passe') : 'vide') +
      ') — Ctrl+Maj+P';
  }

  $('#btn-embed').classList.toggle('hidden', !state.embedAvailable);
  $('#btn-bm-add').disabled = !hasPage;

  const starBtn = $('#btn-bm-add');
  const starred = !!(hasPage && state.bookmarks.some((b) => b.url === at.url));
  starBtn.classList.toggle('starred', starred);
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
    label.addEventListener('click', () => { window.zeta.openInBestTab(b.url); });
    const del = document.createElement('button');
    del.className = 'bm-x';
    del.title = 'Retirer ce favori';
    del.innerHTML = svgX();
    del.addEventListener('click', (e) => { e.stopPropagation(); window.zeta.removeBookmark(b.id); });
    item.appendChild(label);
    item.appendChild(del);
    wrap.appendChild(item);
  }
}

function renderNewtab() {
  const at = activeTab();
  const nt = $('#newtab');
  if (!at || at.kind !== 'web' || !at.isNewTab || overlayOpen()) { nt.classList.add('hidden'); return; }
  nt.classList.remove('hidden');

  const chips = $('#nt-sessions');
  chips.innerHTML = '';
  for (const s of state.sessions) {
    const selected = at.sessionId === s.id;
    const chip = document.createElement('div');
    chip.className = 'chip' + (selected ? ' selected' : '');

    const main = document.createElement('button');
    main.type = 'button';
    main.className = 'chip-main';
    main.title = 'Rouvrir "' + s.name + '" dans un nouvel onglet';
    const flags = [];
    if (s.options) {
      if (s.options.private) flags.push('privee');
      if (s.options.proxy && s.options.proxy.mode !== 'none') flags.push(s.options.proxy.mode === 'tor' ? 'TOR' : 'proxy');
    }
    main.innerHTML = '<span class="dot" style="background:' + s.color + '"></span>' +
      '<span class="chip-name">' + escapeHtml(s.name) +
      (flags.length ? ' <span class="chip-flags">' + escapeHtml(flags.join(', ')) + '</span>' : '') +
      '</span>';
    main.addEventListener('click', () => { window.zeta.newTab(s.id); });

    const ren = document.createElement('button');
    ren.type = 'button';
    ren.className = 'chip-rename';
    ren.title = 'Renommer la session "' + s.name + '"';
    ren.innerHTML = pencilSvg();
    ren.addEventListener('click', (e) => { e.stopPropagation(); openRenameDialog(s.id); });

    const gear = document.createElement('button');
    gear.type = 'button';
    gear.className = 'chip-rename';
    gear.title = 'Reglages de "' + s.name + '" (veille, privee, TOR/proxy, coffre)';
    gear.innerHTML = gearSvg();
    gear.addEventListener('click', (e) => { e.stopPropagation(); openSessionSettings(s.id); });

    chip.addEventListener('dblclick', () => { openRenameDialog(s.id); });
    chip.addEventListener('contextmenu', (e) => {
      e.preventDefault();
      showCtxMenu([
        { label: 'Ouvrir dans un nouvel onglet', action: () => window.zeta.newTab(s.id) },
        { label: 'Renommer...', action: () => openRenameDialog(s.id) },
        { label: 'Reglages de la session...', action: () => openSessionSettings(s.id) },
        { label: 'Coffre de mots de passe...', action: () => openVault(s.id) },
        { sep: true },
        { label: 'Supprimer la session...', danger: true, action: () => sessionAction(s, 'delete') }
      ], e.clientX, e.clientY);
    });
    chip.appendChild(main);
    chip.appendChild(ren);
    chip.appendChild(gear);
    chips.appendChild(chip);
  }
  const addChip = document.createElement('button');
  addChip.type = 'button';
  addChip.className = 'chip add';
  addChip.textContent = '+ Nouvelle session';
  addChip.addEventListener('click', async () => { await window.zeta.newSession(); });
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
      window.zeta.navigate(at.id, link.url, null);
    });
    grid.appendChild(b);
  }
}

/* Page affichee par un onglet d'application dont la fenetre n'est pas la
 * (typiquement au redemarrage : la fenetre doit etre relancee). */
function renderEmbedStartpage() {
  const at = activeTab();
  const el = $('#embed-startpage');
  if (!at || at.kind !== 'embed' || at.embed || overlayOpen()) { el.classList.add('hidden'); return; }
  el.classList.remove('hidden');
  const base = at.embedRelaunch ? at.embedRelaunch.split(/[\\/]/).pop() : 'l\'application';
  $('#emb-sp-title').textContent = base.replace(/\.(exe|lnk|bat|cmd|pif)$/i, '');
  $('#emb-sp-sub').textContent = at.embedRelaunch
    ? 'La fenetre integree n\'est pas ouverte pour le moment. Relancez-la : elle redeviendra un onglet.'
    : 'La fenetre integree n\'existe plus. Vous pouvez fermer cet onglet sans risque.';
  $('#btn-emb-sp-relaunch').classList.toggle('hidden', !at.embedRelaunch);
  $('#btn-emb-sp-relaunch').onclick = () => { window.zeta.embedLaunch(at.embedRelaunch, at.id); };
  $('#btn-emb-sp-close').onclick = () => { window.zeta.closeTab(at.id); };
}

function renderSettings() {
  const overlay = $('#settings');
  if (!settingsOpen || overlayOpen() && !settingsOpen) { /* gere par overlayOpen */ }
  if (!settingsOpen) { overlay.classList.add('hidden'); return; }
  overlay.classList.remove('hidden');

  $('#set-hibernate').checked = !!state.settings.hibernationEnabled;
  const delay = String(state.settings.hibernateAfterMin || 10);
  const select = $('#set-hibernate-delay');
  if ([...select.options].some((o) => o.value === delay)) select.value = delay;
  const vLock = String(state.settings.vaultAutoLockMin || 15);
  const vSel = $('#set-vault-autolock');
  if ([...vSel.options].some((o) => o.value === vLock)) vSel.value = vLock;

  const list = $('#sessions-list');
  list.innerHTML = '';
  for (const s of state.sessions) {
    const count = state.tabs.filter((t) => t.kind === 'web' && t.sessionId === s.id).length;
    const opts = s.options || {};
    const flags = [];
    if (opts.private) flags.push('privee');
    if (opts.proxy && opts.proxy.mode === 'tor') flags.push('TOR');
    else if (opts.proxy && opts.proxy.mode === 'free') flags.push('proxy libre');
    else if (opts.proxy && opts.proxy.mode === 'custom') flags.push('proxy perso');
    if (opts.hibernateEnabled === false) flags.push('jamais en veille');
    const row = document.createElement('div');
    row.className = 'session-row';
    row.innerHTML =
      '<span class="dot" style="background:' + s.color + '"></span>' +
      (renamingSessionId === s.id
        ? '<input class="rename" value="' + escapeHtml(s.name) + '">'
        : '<span class="session-name">' + escapeHtml(s.name) +
        (flags.length ? ' <span class="muted">(' + escapeHtml(flags.join(', ')) + ')</span>' : '') + '</span>') +
      '<span class="muted">' + count + ' onglet' + (count > 1 ? 's' : '') + '</span>' +
      '<div class="session-actions">' +
      '<button data-act="open" class="link-btn">Ouvrir</button>' +
      '<button data-act="rename" class="link-btn">Renommer</button>' +
      '<button data-act="settings" class="link-btn">Reglages</button>' +
      '<button data-act="vault" class="link-btn">Coffre</button>' +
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
          window.zeta.renameSession(s.id, name);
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
    'Zeta ' + (state.appVersion || '2.0.0') + ' (ex-Triade) — navigateur leger multi-sessions optimise pour z.ai et Google Drive.';
}

async function sessionAction(s, act) {
  if (act === 'open') {
    settingsOpen = false;
    window.zeta.newTab(s.id);
  } else if (act === 'rename') {
    renamingSessionId = s.id;
    render();
  } else if (act === 'settings') {
    settingsOpen = false;
    openSessionSettings(s.id);
  } else if (act === 'vault') {
    settingsOpen = false;
    openVault(s.id);
  } else if (act === 'duplicate') {
    settingsOpen = false;
    const res = await window.zeta.duplicateSession(s.id);
    if (res && res.ok) {
      alert('Session dupliquee : ' + s.name + ' (copie)\n' +
        res.copied + ' fichiers copies' +
        (res.copyErrors ? ' (' + res.copyErrors + ' fichiers occupes non copies - fermez les onglets de cette session et reessayez pour une copie integrale)' : ''));
    } else if (res && res.error) {
      alert('Duplication impossible : ' + res.error);
    }
  } else if (act === 'clear') {
    if (confirm('Supprimer cookies et stockage de la session "' + s.name + '" ?\n' +
      'Vous serez deconnecte des sites ouverts dans cette session.')) {
      window.zeta.clearSession(s.id);
    }
  } else if (act === 'delete') {
    if (confirm('Supprimer la session "' + s.name + '" et fermer ses onglets ?\n' +
      'Les donnees de connexion et le coffre de cette session seront effaces du disque.')) {
      window.zeta.deleteSession(s.id);
    }
  }
}

/* ---------------- Renommage rapide d'une session ---------------- */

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

/* ---------------- Reglages d'une session (v2.0.0) ---------------- */

function openSessionSettings(sessionId) {
  const s = sessionById(sessionId);
  if (!s) return;
  sessionSettingsId = s.id;
  vaultSessionId = null;
  embedOpen = false;
  importOpen = false;
  settingsOpen = false;
  proxyTestResults = {};
  loadProxyEntries(false);
  render();
}

function loadProxyEntries(force) {
  if (force || !proxyEntriesCache) {
    proxyBusy = true;
    renderSessionSettings();
    window.zeta.proxiesGet(0, 60).then((res) => {
      proxyEntriesCache = res;
      proxyBusy = false;
      renderSessionSettings();
    }).catch(() => { proxyBusy = false; renderSessionSettings(); });
  }
}

function renderSessionSettings() {
  const overlay = $('#session-settings');
  const s = sessionSettingsId ? sessionById(sessionSettingsId) : null;
  if (!s || vaultSessionId) { overlay.classList.add('hidden'); return; }
  overlay.classList.remove('hidden');

  $('#ss-name').textContent = s.name;
  $('#ss-dot').style.background = s.color;
  $('#ss-title').textContent = 'Reglages de la session « ' + s.name + ' »';
  const o = s.options || { hibernateEnabled: true, private: false, proxy: { mode: 'none' } };

  $('#ss-hibernate').checked = o.hibernateEnabled !== false;
  $('#ss-private').checked = !!o.private;
  const mode = (o.proxy && o.proxy.mode) || 'none';
  const radio = { none: '#ss-proxy-none', tor: '#ss-proxy-tor', free: '#ss-proxy-free', custom: '#ss-proxy-custom' }[mode] || '#ss-proxy-none';
  $(radio).checked = true;
  $('#ss-tor-port').value = (o.proxy && o.proxy.torPort) || 9050;
  $('#ss-rotate').checked = !!(o.proxy && o.proxy.autoRotate);
  $('#ss-custom-proxy').value = (o.proxy && o.proxy.customProxy) || '';

  // Etat du coffre + info liste de proxys
  const vState = state.vaultStates[s.id];
  $('#ss-vault-state').textContent = vState
    ? ('Coffre : ' + (vState.exists
      ? (vState.locked ? (vState.unlocked ? 'deverrouille' : 'VERROUILLE') : 'sans mot de passe')
      : 'aucune entree') + ' — ' + vState.entries + ' entree(s).')
    : 'Coffre : inconnu.';

  const sel = $('#ss-free-proxy');
  sel.innerHTML = '';
  if (!proxyEntriesCache) {
    const opt = document.createElement('option');
    opt.textContent = proxyBusy ? 'Chargement de la liste...' : 'Liste non chargee';
    sel.appendChild(opt);
  } else {
    if (!proxyEntriesCache.entries.length) {
      const opt = document.createElement('option');
      opt.textContent = '(liste vide — cliquez sur « Rafraichir la liste »)';
      sel.appendChild(opt);
    }
    const current = (o.proxy && o.proxy.freeProxy) || '';
    let hasCurrent = false;
    for (const e of proxyEntriesCache.entries) {
      const opt = document.createElement('option');
      const t = proxyTestResults[e.url];
      opt.value = e.url;
      opt.textContent = e.url +
        (e.lastTest ? (e.lastTest.ok ? ' — test OK (' + e.lastTest.ms + ' ms)' : ' — HS') : '') +
        (t ? (t.ok ? ' — retest OK (' + t.ms + ' ms)' : ' — retest HS') : '');
      if (e.url === current) { hasCurrent = true; }
      sel.appendChild(opt);
    }
    if (current && !hasCurrent) {
      const opt = document.createElement('option');
      opt.value = current;
      opt.textContent = current + ' (choisi hors liste)';
      sel.appendChild(opt);
    }
    sel.value = current || (proxyEntriesCache.entries[0] ? proxyEntriesCache.entries[0].url : '');
  }

  const info = [];
  const ageMin = state.proxies.fetchedAt ? Math.round((Date.now() - state.proxies.fetchedAt) / 60000) : null;
  info.push('Liste libre : ' + (state.proxies.count || 0) + ' proxys' +
    (ageMin !== null ? ' — derniere mise a jour il y a ' + (ageMin < 1 ? 'moins d\'une' : ageMin) + ' min' : '') +
    ' (rafraichie automatiquement toutes les 6 h).');
  if (mode === 'free' && !(o.proxy && o.proxy.freeProxy)) info.push('Aucun proxy choisi pour l\'instant : choisissez-en un.');
  if (mode === 'tor') info.push('Veillez a ce que le Navigateur TOR (ou le service tor) tourne en arriere-plan.');
  info.push('Chaque session a sa propre connexion : une session en directe, une en TOR, une via un proxy libre.');
  $('#ss-proxy-info').textContent = info.join(' ');
}

/* ---------------- Coffre de mots de passe (v2.0.0) ---------------- */

async function openVault(sessionId) {
  const s = sessionById(sessionId);
  if (!s) return;
  vaultSessionId = s.id;
  sessionSettingsId = null;
  embedOpen = false;
  importOpen = false;
  settingsOpen = false;
  vaultEditing = false;
  vaultStatus = '';
  vaultEntries = null;
  render();
  await reloadVaultEntries();
}

function closeVault() {
  vaultSessionId = null;
  vaultEntries = null;
  vaultEditing = false;
  render();
}

async function reloadVaultEntries() {
  if (!vaultSessionId) return;
  const res = await window.zeta.vaultList(vaultSessionId);
  vaultEntries = (res && res.ok) ? res : (res || { ok: false, error: 'erreur' });
  renderVault();
}

function renderVault() {
  const overlay = $('#vault');
  const s = vaultSessionId ? sessionById(vaultSessionId) : null;
  if (!s) { overlay.classList.add('hidden'); return; }
  overlay.classList.remove('hidden');

  $('#v-title').textContent = 'Coffre de « ' + s.name + ' »';
  const vState = state.vaultStates[s.id] || {};
  const locked = !!(vState.exists && vState.locked && !vState.unlocked);

  $('#v-locked-view').classList.toggle('hidden', !locked);
  $('#v-open-view').classList.toggle('hidden', locked);
  if (locked) {
    $('#v-locked-msg').textContent =
      'Ce coffre est protege par un mot de passe maitre. Le mot de passe de la session « ' + s.name +
      ' » est demande pour lister, remplir ou copier ses entrees.';
    return;
  }

  $('#v-lock-state').textContent =
    vState.exists
      ? (vState.locked ? 'Deverrouille (auto-verrouillage apres ' + (state.settings.vaultAutoLockMin || 15) + ' min d\'inactivite)' : 'Sans mot de passe maitre — acces direct, chiffre sur le disque')
      : 'Coffre vide — ajoutez votre premiere entree ci-dessous.';

  const wrap = $('#v-entries');
  wrap.innerHTML = '';
  if (vaultEntries && vaultEntries.ok && vaultEntries.entries.length) {
    const at = activeTab();
    const tabHost = (at && at.kind === 'web' && at.url) ? hostOf(at.url) : '';
    for (const e of vaultEntries.entries) {
      const row = document.createElement('div');
      row.className = 'v-entry';
      const matchHost = e.url && tabHost && hostOf(e.url) === tabHost;
      const revealed = revealedEntries.has(e.id);
      row.innerHTML =
        '<div class="v-main">' +
        '<div class="v-title">' + escapeHtml(e.title || '(sans nom)') + '</div>' +
        '<div class="v-sub">' + escapeHtml(e.login || '') + (e.url ? ' — ' + escapeHtml(e.url) : '') + '</div>' +
        (revealed ? '<div class="v-reveal" id="v-reveal-' + escapeHtml(e.id) + '"></div>' : '') +
        '</div>' +
        '<div class="v-actions">' +
        '<button data-a="fill" class="btn small" title="' + (matchHost ? 'Remplir le formulaire de cette page' : 'Ouvrir le site dans cette session puis revenir') + '"' + (matchHost ? '' : ' disabled') + '>Remplir</button>' +
        '<button data-a="copyuser" class="btn small">Copier identifiant</button>' +
        '<button data-a="copypass" class="btn small">Copier mot de passe</button>' +
        '<button data-a="reveal" class="btn small">Afficher 10 s</button>' +
        '<button data-a="edit" class="btn small">Modifier</button>' +
        '<button data-a="delete" class="btn small">Supprimer</button>' +
        '</div>';
      if (revealed) {
        window.zeta.vaultReveal(vaultSessionId, e.id).then((res) => {
          const el = $('#v-reveal-' + e.id);
          if (el && res && res.ok) el.textContent = res.password;
        });
      }
      row.querySelectorAll('button').forEach((btn) => {
        btn.addEventListener('click', () => vaultEntryAction(s, e, btn.dataset.a));
      });
      wrap.appendChild(row);
    }
  } else {
    const hint = document.createElement('p');
    hint.className = 'hint';
    hint.textContent = (vaultEntries && vaultEntries.error)
      ? 'Coffre illisible : ' + vaultEntries.error
      : 'Aucune entree. Les identifiants enregistres ici vivent dans le coffre de cette session seulement.';
    wrap.appendChild(hint);
  }

  $('#v-form-title').textContent = vaultEditing ? 'Modifier l\'entree' : 'Ajouter une entree';
  $('#btn-v-cancel-edit').classList.toggle('hidden', !vaultEditing);
  if (vaultStatus) {
    const hint = document.createElement('p');
    hint.className = 'hint';
    hint.id = 'v-status';
    hint.textContent = vaultStatus;
    wrap.appendChild(hint);
  }
}

async function vaultEntryAction(s, entry, action) {
  if (action === 'fill') {
    const at = activeTab();
    const res = await window.zeta.vaultFill(at.id, entry.id);
    vaultStatus = (res && res.ok) ? 'Remplissage envoye a la page.' : ('Remplissage impossible : ' + ((res && (res.error || res.why)) || 'page sans champ de mot de passe'));
    vaultSessionId = null; // laisser la page visible apres remplissage
    render();
    return;
  }
  if (action === 'copyuser' || action === 'copypass') {
    const res = await window.zeta.vaultCopy(s.id, entry.id, action === 'copyuser' ? 'login' : 'password');
    vaultStatus = (res && res.ok)
      ? (action === 'copyuser' ? 'Identifiant copie' : 'Mot de passe copie') + ' — presse-papiers vide dans 15 s.'
      : 'Copie impossible : ' + ((res && res.error) || 'coffre verrouille');
    reloadVaultEntries();
    return;
  }
  if (action === 'reveal') {
    revealedEntries.add(entry.id);
    const t = setTimeout(() => { revealedEntries.delete(entry.id); renderVault(); }, 10000);
    revealedTimers.set(entry.id, t);
    renderVault();
    return;
  }
  if (action === 'edit') {
    vaultEditing = true;
    $('#v-entry-id').value = entry.id;
    $('#v-entry-title').value = entry.title || '';
    $('#v-entry-url').value = entry.url || '';
    $('#v-entry-login').value = entry.login || '';
    $('#v-entry-password').value = '';
    $('#v-entry-notes').value = entry.notes || '';
    $('#v-entry-password').placeholder = 'Mot de passe (laisser vide = inchangé)';
    renderVault();
    return;
  }
  if (action === 'delete') {
    if (confirm('Supprimer l\'entree « ' + (entry.title || entry.login || 'sans nom') + ' » du coffre ?')) {
      await window.zeta.vaultDelete(s.id, entry.id);
      vaultStatus = 'Entree supprimee.';
      reloadVaultEntries();
    }
  }
}

/* ---------------- Fenetres externes en onglets (v2.0.0) ---------------- */

function openEmbedOverlay() {
  embedOpen = true;
  sessionSettingsId = null;
  vaultSessionId = null;
  importOpen = false;
  settingsOpen = false;
  render();
  refreshEmbedWindows();
}

function refreshEmbedWindows() {
  embedBusy = true;
  renderEmbedOverlay();
  window.zeta.embedWindows().then((res) => {
    embedWindowsCache = res;
    embedBusy = false;
    renderEmbedOverlay();
  }).catch(() => { embedBusy = false; renderEmbedOverlay(); });
}

function renderEmbedOverlay() {
  const overlay = $('#embed');
  if (!embedOpen) { overlay.classList.add('hidden'); return; }
  overlay.classList.remove('hidden');

  const wrap = $('#emb-windows');
  wrap.innerHTML = '';
  if (!embedWindowsCache) {
    wrap.innerHTML = '<p class="hint">Analyse des fenetres ouvertes...</p>';
  } else if (!embedWindowsCache.ok) {
    wrap.innerHTML = '<p class="hint">Integration indisponible : ' + escapeHtml(embedWindowsCache.error || '?') + '</p>';
  } else if (!embedWindowsCache.windows.length) {
    wrap.innerHTML = '<p class="hint">Aucune fenetre integrable detectee. Fermez le panneau, visez une autre fenetre.</p>';
  } else {
    for (const w of embedWindowsCache.windows) {
      const row = document.createElement('div');
      row.className = 'emb-row';
      row.innerHTML =
        '<div class="emb-main"><div class="emb-title">' + escapeHtml(w.title) + '</div>' +
        '<div class="emb-exe">' + escapeHtml(w.exe || 'pid ' + w.pid) + '</div></div>' +
        '<button class="btn small v-int">Integrer</button>';
      row.querySelector('.v-int').addEventListener('click', () => {
        embedOpen = false;
        render();
        window.zeta.embedAttach(w.tid);
      });
      wrap.appendChild(row);
    }
  }
  $('#emb-list-status').textContent = embedBusy
    ? 'Analyse en cours...'
    : (embedWindowsCache && embedWindowsCache.ok ? embedWindowsCache.windows.length + ' fenetre(s) ouverte(s)' : '');
}

function renderPickBanner() {
  const banner = $('#pick-banner');
  if (!state.embedPickActive) {
    banner.classList.add('hidden');
    pickCandidate = null;
    return;
  }
  banner.classList.remove('hidden');
  $('#pick-text').textContent = pickCandidate
    ? ('Cible : « ' + (pickCandidate.title || 'sans titre') + ' » — cliquez pour integrer (Echap pour annuler)')
    : 'Survolez la fenetre a integrer, puis cliquez dessus...';
}

function embedDropFiles(files) {
  if (!state.embedAvailable) return;
  const paths = [];
  for (const f of files) {
    const p = window.zeta.pathForFile(f);
    if (p && EMBED_EXTS.some((ext) => p.toLowerCase().endsWith(ext))) paths.push(p);
  }
  if (!paths.length) return;
  embedOpen = false;
  render();
  for (const p of paths) window.zeta.embedLaunch(p, null);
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
      const res = await window.zeta.importCookies(sessionId, src.id);
      if (res && res.ok) setImpStatus(src.id, res.note || 'termine', res.imported ? 'ok' : 'warn');
      else setImpStatus(src.id, (res && res.error) || 'echec', 'err');
    } else {
      const res = await window.zeta.importBookmarks(src.id);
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
    importSourcesCache = await window.zeta.importSources();
  } catch (err) {
    importSourcesCache = [];
  }
  renderImport();
}

function renderError() {
  const at = activeTab();
  const banner = $('#error-banner');
  if (at && at.kind === 'web' && at.lastError && !at.isNewTab) {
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
  state = await window.zeta.get();
  render();

  window.zeta.onState((next) => { state = next; render(); });
  window.zeta.onFocusAddress(() => { const a = $('#address'); a.focus(); a.select(); });
  window.zeta.onOpenImport(() => { openImportOverlay(); });
  window.zeta.onOpenSettings(() => { settingsOpen = true; sessionSettingsId = null; vaultSessionId = null; render(); });
  window.zeta.onOpenHelp(() => { settingsOpen = true; render(); });
  window.zeta.onOpenSessionMenu(() => { sessionBadgeMenu(); });
  window.zeta.onOpenSessionSettings(() => {
    const at = activeTab();
    if (at && at.sessionId) openSessionSettings(at.sessionId);
  });
  window.zeta.onOpenVault(() => {
    const at = activeTab();
    if (at && at.sessionId) openVault(at.sessionId);
  });
  window.zeta.onEmbedLaunchDialog(() => { openEmbedOverlay(); });
  window.zeta.onEmbedPickList(() => { openEmbedOverlay(); });
  window.zeta.onEmbedPickStart(() => { window.zeta.embedPickStart(); });
  window.zeta.onEmbedCandidate((candidate) => { pickCandidate = candidate; renderPickBanner(); });

  $('#btn-newtab').addEventListener('click', () => {
    const at = activeTab();
    window.zeta.newTab(at && at.kind === 'web' ? at.sessionId : null);
  });
  $('#btn-back').addEventListener('click', () => {
    const at = activeTab(); if (at) window.zeta.tabAction(at.id, 'back');
  });
  $('#btn-fwd').addEventListener('click', () => {
    const at = activeTab(); if (at) window.zeta.tabAction(at.id, 'forward');
  });
  $('#btn-reload').addEventListener('click', () => {
    const at = activeTab(); if (at) window.zeta.tabAction(at.id, 'reload');
  });

  const address = $('#address');
  address.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') {
      const at = activeTab();
      if (at && at.kind === 'web' && address.value.trim()) {
        window.zeta.navigate(at.id, address.value, null);
        address.blur();
      }
    }
  });

  $('#btn-bm-add').addEventListener('click', async () => {
    const at = activeTab();
    if (!at || at.kind !== 'web' || at.isNewTab) return;
    const existing = state.bookmarks.find((b) => b.url === at.url);
    if (existing) await window.zeta.removeBookmark(existing.id);
    else await window.zeta.addBookmarkCurrent();
  });
  $('#btn-bm-toggle').addEventListener('click', () => { window.zeta.toggleBookmarksBar(); });

  $('#btn-newsession').addEventListener('click', () => { window.zeta.newSession(); });
  $('#btn-vault').addEventListener('click', () => {
    const at = activeTab();
    if (at && at.sessionId) openVault(at.sessionId);
  });
  $('#btn-embed').addEventListener('click', () => { openEmbedOverlay(); });
  $('#btn-settings').addEventListener('click', () => { settingsOpen = !settingsOpen; if (settingsOpen) { sessionSettingsId = null; vaultSessionId = null; embedOpen = false; } render(); });
  $('#btn-close-settings').addEventListener('click', () => { settingsOpen = false; render(); });
  $('#btn-open-import').addEventListener('click', () => { openImportOverlay(); });

  $('#btn-import').addEventListener('click', () => { openImportOverlay(); });
  $('#btn-close-import').addEventListener('click', () => { importOpen = false; render(); });
  $('#btn-imp-rescan').addEventListener('click', async () => {
    importSourcesCache = null;
    renderImport();
    importSourcesCache = await window.zeta.importSources();
    renderImport();
  });
  $('#btn-imp-open-session').addEventListener('click', () => {
    const sessionId = $('#imp-session').value;
    if (sessionId) { importOpen = false; window.zeta.newTab(sessionId); }
  });
  $('#btn-imp-txt').addEventListener('click', async () => {
    const sessionId = $('#imp-session').value;
    if (!sessionId) return;
    const out = $('#imp-txt-result');
    out.textContent = 'Import en cours...';
    const res = await window.zeta.importCookiesFile(sessionId);
    if (res && res.canceled) { out.textContent = ''; return; }
    if (res && res.ok) { out.textContent = res.note || 'termine'; out.className = 'hint'; }
    else { out.textContent = (res && res.error) || 'echec'; out.className = 'hint imp-err'; }
  });

  $('#nt-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const at = activeTab();
    const input = $('#nt-address');
    if (at && at.kind === 'web' && input.value.trim()) {
      window.zeta.navigate(at.id, input.value, null);
      input.value = '';
    }
  });

  $('#set-hibernate').addEventListener('change', (e) => {
    window.zeta.setSettings({ hibernationEnabled: e.target.checked });
  });
  $('#set-hibernate-delay').addEventListener('change', (e) => {
    window.zeta.setSettings({ hibernateAfterMin: parseInt(e.target.value, 10) });
  });
  $('#set-vault-autolock').addEventListener('change', (e) => {
    window.zeta.setSettings({ vaultAutoLockMin: parseInt(e.target.value, 10) });
  });
  $('#btn-add-session').addEventListener('click', () => { window.zeta.newSession(); });

  // v1.2.0 : renommage rapide — badge de session + dialogue dedie.
  $('#session-badge').addEventListener('click', () => { sessionBadgeMenu(); });
  $('#btn-close-rename').addEventListener('click', () => { closeRenameDialog(); });
  $('#btn-rename-cancel').addEventListener('click', () => { closeRenameDialog(); });
  $('#rename-overlay').addEventListener('click', (e) => {
    if (e.target.id === 'rename-overlay') closeRenameDialog();
  });
  $('#rename-form').addEventListener('submit', (e) => {
    e.preventDefault();
    const s = sessionById(renameTargetId);
    const name = $('#rename-input').value.trim();
    if (s && name) window.zeta.renameSession(s.id, name);
    closeRenameDialog();
  });

  $('#btn-retry').addEventListener('click', () => {
    const at = activeTab(); if (at) window.zeta.tabAction(at.id, 'reload');
  });

  $('#wc-min').addEventListener('click', () => window.zeta.windowControl('minimize'));
  $('#wc-max').addEventListener('click', () => window.zeta.windowControl('maximize'));
  $('#wc-close').addEventListener('click', () => window.zeta.windowControl('close'));

  /* v2.0.0 : reglages de session */
  $('#btn-close-session-settings').addEventListener('click', () => { sessionSettingsId = null; render(); });
  $('#session-settings').addEventListener('click', (e) => {
    if (e.target.id === 'session-settings') { sessionSettingsId = null; render(); }
  });
  $('#ss-hibernate').addEventListener('change', (e) => {
    if (sessionSettingsId) window.zeta.sessionOptions(sessionSettingsId, { hibernateEnabled: e.target.checked });
  });
  $('#ss-private').addEventListener('change', (e) => {
    if (!sessionSettingsId) return;
    if (e.target.checked) {
      const s = sessionById(sessionSettingsId);
      const go = confirm('Passer « ' + (s ? s.name : '') + ' » en navigation privee ?\n' +
        'Les cookies et le stockage vivront en RAM (effaces a la fermeture de Zeta) ; ' +
        'la partition disque actuelle est conservee et reviendra si vous repassez en normal.');
      if (go) window.zeta.sessionOptions(sessionSettingsId, { private: true });
      else e.target.checked = false;
    } else {
      window.zeta.sessionOptions(sessionSettingsId, { private: false });
    }
  });
  const proxyRadioChange = () => {
    if (!sessionSettingsId) return;
    const mode = document.querySelector('input[name="ss-proxy"]:checked');
    if (!mode) return;
    const patch = { proxy: { mode: mode.value } };
    if (mode.value === 'tor') patch.proxy.torPort = parseInt($('#ss-tor-port').value, 10) || 9050;
    if (mode.value === 'free') patch.proxy.freeProxy = $('#ss-free-proxy').value || '';
    if (mode.value === 'custom') patch.proxy.customProxy = $('#ss-custom-proxy').value.trim();
    window.zeta.sessionOptions(sessionSettingsId, patch);
  };
  document.querySelectorAll('input[name="ss-proxy"]').forEach((r) => r.addEventListener('change', proxyRadioChange));
  $('#ss-tor-port').addEventListener('change', proxyRadioChange);
  $('#ss-custom-proxy').addEventListener('change', proxyRadioChange);
  $('#ss-free-proxy').addEventListener('change', () => {
    if (sessionSettingsId) {
      window.zeta.sessionOptions(sessionSettingsId, { proxy: { freeProxy: $('#ss-free-proxy').value } });
    }
  });
  $('#ss-rotate').addEventListener('change', (e) => {
    if (sessionSettingsId) window.zeta.sessionOptions(sessionSettingsId, { proxy: { autoRotate: e.target.checked } });
  });
  $('#btn-ss-proxies-refresh').addEventListener('click', async () => {
    proxyEntriesCache = null;
    proxyBusy = true;
    renderSessionSettings();
    await window.zeta.proxiesRefresh();
    loadProxyEntries(false);
  });
  $('#btn-ss-proxies-test').addEventListener('click', async () => {
    if (!proxyEntriesCache || !proxyEntriesCache.entries.length) return;
    proxyBusy = true;
    renderSessionSettings();
    const urls = proxyEntriesCache.entries.slice(0, 12).map((e) => e.url);
    const res = await window.zeta.proxiesTest(urls);
    proxyBusy = false;
    if (res && res.results) {
      for (const r of res.results) proxyTestResults[r.url] = { ok: r.ok, ms: r.ms };
    }
    renderSessionSettings();
  });
  $('#btn-ss-open-vault').addEventListener('click', () => {
    if (sessionSettingsId) openVault(sessionSettingsId);
  });

  /* v2.0.0 : coffre */
  $('#btn-close-vault').addEventListener('click', () => { closeVault(); });
  $('#vault').addEventListener('click', (e) => {
    if (e.target.id === 'vault') closeVault();
  });
  $('#v-unlock-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const res = await window.zeta.vaultUnlock(vaultSessionId, $('#v-unlock-input').value);
    $('#v-unlock-input').value = '';
    if (res && res.ok) {
      await reloadVaultEntries();
      // recharger l'etat (vaultStates) via state sync arrive juste apres
      setTimeout(() => { render(); }, 100);
    } else {
      $('#v-locked-msg').textContent = 'Echec : ' + ((res && res.error) || 'mot de passe incorrect');
    }
  });
  $('#btn-v-lock').addEventListener('click', async () => {
    await window.zeta.vaultLock(vaultSessionId);
    vaultEntries = null;
    render();
    setTimeout(() => { render(); }, 100);
  });
  $('#btn-v-mana-lock').addEventListener('click', () => {
    $('#v-mana-view').classList.toggle('hidden');
  });
  $('#btn-v-mana-cancel').addEventListener('click', () => { $('#v-mana-view').classList.add('hidden'); });
  $('#v-mana-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    const s = sessionById(vaultSessionId);
    const cur = $('#v-mana-current').value;
    const nw = $('#v-mana-new').value;
    const nw2 = $('#v-mana-new2').value;
    if (nw && nw !== nw2) { alert('Les deux mots de passe ne concordent pas.'); return; }
    const patch = nw ? { newPassword: nw } : { remove: true, currentPassword: cur };
    const res = await window.zeta.vaultSetLock(vaultSessionId, patch);
    if (res && res.ok) {
      $('#v-mana-view').classList.add('hidden');
      $('#v-mana-current').value = ''; $('#v-mana-new').value = ''; $('#v-mana-new2').value = '';
      vaultStatus = nw ? 'Mot de passe maitre defini.' : 'Mot de passe maitre retire.';
      await reloadVaultEntries();
      setTimeout(() => { render(); }, 100);
    } else {
      alert('Impossible : ' + ((res && res.error) || 'erreur'));
    }
  });
  $('#v-entry-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    if (!vaultSessionId) return;
    const entry = {
      id: $('#v-entry-id').value || undefined,
      title: $('#v-entry-title').value.trim(),
      url: $('#v-entry-url').value.trim(),
      login: $('#v-entry-login').value.trim(),
      password: $('#v-entry-password').value,
      notes: $('#v-entry-notes').value.trim()
    };
    if (!entry.title && !entry.url && !entry.login) return;
    const res = await window.zeta.vaultUpsert(vaultSessionId, entry);
    if (res && res.ok) {
      vaultStatus = vaultEditing ? 'Entree modifiee.' : 'Entree enregistree dans le coffre de cette session.';
      vaultEditing = false;
      $('#v-entry-id').value = '';
      $('#v-entry-title').value = ''; $('#v-entry-url').value = '';
      $('#v-entry-login').value = ''; $('#v-entry-password').value = '';
      $('#v-entry-notes').value = '';
      $('#v-entry-password').placeholder = 'Mot de passe';
      await reloadVaultEntries();
      setTimeout(() => { render(); }, 100);
    } else {
      alert('Enregistrement impossible : ' + ((res && res.error) || 'coffre verrouille'));
    }
  });
  $('#btn-v-cancel-edit').addEventListener('click', () => {
    vaultEditing = false;
    $('#v-entry-id').value = '';
    $('#v-entry-title').value = ''; $('#v-entry-url').value = '';
    $('#v-entry-login').value = ''; $('#v-entry-password').value = '';
    $('#v-entry-notes').value = '';
    renderVault();
  });
  $('#btn-v-generate').addEventListener('click', () => {
    $('#v-entry-password').value = generatePassword(16);
    $('#v-entry-password').type = 'text';
    setTimeout(() => { $('#v-entry-password').type = 'password'; }, 4000);
  });

  /* v2.0.0 : integration de fenetres externes */
  $('#btn-close-embed').addEventListener('click', () => { embedOpen = false; render(); });
  $('#embed').addEventListener('click', (e) => {
    if (e.target.id === 'embed') { embedOpen = false; render(); }
  });
  $('#btn-emb-refresh').addEventListener('click', () => { refreshEmbedWindows(); });
  $('#btn-emb-pick').addEventListener('click', () => {
    embedOpen = false;
    render();
    window.zeta.embedPickStart();
  });
  $('#emb-file').addEventListener('change', (e) => {
    const f = e.target.files && e.target.files[0];
    e.target.value = '';
    if (!f) return;
    const p = window.zeta.pathForFile(f);
    if (p) {
      embedOpen = false;
      render();
      window.zeta.embedLaunch(p, null);
    }
  });
  $('#btn-pick-cancel').addEventListener('click', () => { window.zeta.embedPickCancel(); });

  const tabstrip = $('#tabstrip');
  tabstrip.addEventListener('dragover', (e) => {
    if (state.embedAvailable && e.dataTransfer && [...(e.dataTransfer.types || [])].includes('Files')) {
      e.preventDefault();
    }
  });
  tabstrip.addEventListener('drop', (e) => {
    if (!state.embedAvailable || !e.dataTransfer) return;
    e.preventDefault();
    embedDropFiles(e.dataTransfer.files);
  });

  document.addEventListener('click', (e) => {
    if (ctxMenuState && !e.target.closest('#ctx-menu')) closeCtxMenu();
  });
  document.addEventListener('contextmenu', (e) => {
    if (ctxMenuState && !e.target.closest('#ctx-menu') && !e.target.closest('#tabs') && !e.target.closest('.chip') && !e.target.closest('#session-badge')) {
      closeCtxMenu();
    }
  });

  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      if (state.embedPickActive) { window.zeta.embedPickCancel(); return; }
      closeCtxMenu();
      if (importOpen) { importOpen = false; render(); }
      else if (settingsOpen) { settingsOpen = false; render(); }
      else if (sessionSettingsId) { sessionSettingsId = null; render(); }
      else if (vaultSessionId) { closeVault(); }
      else if (embedOpen) { embedOpen = false; render(); }
      else if (renameTargetId) { closeRenameDialog(); }
    }
  });
}

function sessionBadgeMenu() {
  const at = activeTab();
  if (!at || at.kind !== 'web' || !at.sessionId) return;
  const s = sessionById(at.sessionId);
  if (!s) return;
  const rect = $('#session-badge').getBoundingClientRect();
  showCtxMenu([
    { label: 'Renommer la session...', action: () => openRenameDialog(s.id) },
    { label: 'Reglages de la session...', action: () => openSessionSettings(s.id) },
    { label: 'Coffre de mots de passe...', action: () => openVault(s.id) },
    { sep: true },
    { label: 'Nouvel onglet dans cette session', action: () => window.zeta.newTab(s.id) }
  ], rect.left, rect.bottom + 6);
}

init();
