'use strict';

/*
 * Triade Browser - processus principal (Electron)
 * Navigateur leger multi-sessions optimise pour z.ai et Google Drive.
 *
 * Principe cle : chaque « session » possede une partition Chromium persistante
 * (persist:triade-<id>), donc ses propres cookies, localStorage et cache.
 * Les onglets sont rattaches a une session ; plusieurs onglets peuvent partager
 * la meme session (meme compte) ou utiliser des sessions distinctes.
 *
 * Optimisations « legerete » :
 *   - une seule fenetre / une seule barre d'onglets (fini les fenetres Chrome multiples) ;
 *   - hibernation automatique des onglets en arriere-plan (le renderer est detruit,
 *     l'URL memorisee, l'onglet se reveille au clic, la connexion est conservee) ;
 *   - throttling natif des onglets en arriere-plan par Chromium ;
 *   - aucune extension chargee, aucun service additionnel.
 */

const { app, BrowserWindow, Menu, session, ipcMain, dialog, WebContentsView } = require('electron');
const path = require('path');
const fs = require('fs');
const crypto = require('crypto');

const APP_NAME = 'Triade';
// Hauteur de l'interface locale : titlebar(36) + tabstrip(40) + toolbar(44).
// A garder en phase avec la variable --chrome-h de renderer/styles.css.
const CHROME_H = 120;
const SESSION_COLORS = ['#4f8cff', '#37c978', '#a78bfa', '#ff9f43', '#f472b6', '#22d3ee', '#f97316', '#84cc16'];

let mainWindow = null;
let hibernationTimer = null;
let activeTabId = null;

const tabs = new Map();     // id -> objet onglet
const sessions = new Map(); // id -> { id, name, color }
const downloadHandled = new Set(); // sessionId -> gestionnaire will-download pose

let settings = {
  hardwareAcceleration: true,   // desactiver si le pilote GPU pose probleme (redemarrage requis)
  hibernationEnabled: true,
  hibernateAfterMin: 10
};

app.setName(APP_NAME);

/* ------------------------------------------------------------------ */
/* Persistance (registre des sessions + reglages)                      */
/* ------------------------------------------------------------------ */

const userDataDir = () => app.getPath('userData');
const sessionsFile = () => path.join(userDataDir(), 'sessions.json');
const settingsFile = () => path.join(userDataDir(), 'settings.json');

function loadSettings() {
  try {
    if (fs.existsSync(settingsFile())) {
      const raw = JSON.parse(fs.readFileSync(settingsFile(), 'utf8'));
      if (raw && typeof raw === 'object') settings = Object.assign(settings, raw);
    }
  } catch (err) { /* profil illisible : valeurs par defaut */ }
  if (settings.hardwareAcceleration === false) app.disableHardwareAcceleration();
}

function saveSettings() {
  try {
    fs.mkdirSync(userDataDir(), { recursive: true });
    fs.writeFileSync(settingsFile(), JSON.stringify(settings, null, 2));
  } catch (err) { /* mieux vaut continuer sans sauvegarder que planter */ }
}

function loadSessions() {
  try {
    if (fs.existsSync(sessionsFile())) {
      const arr = JSON.parse(fs.readFileSync(sessionsFile(), 'utf8'));
      if (Array.isArray(arr) && arr.length) {
        arr.forEach((s) => sessions.set(s.id, s));
        return;
      }
    }
  } catch (err) { /* registre illisible : on repart de la session 1 */ }
  createSession('Session 1', true);
}

function saveSessions() {
  try {
    fs.mkdirSync(userDataDir(), { recursive: true });
    fs.writeFileSync(sessionsFile(), JSON.stringify([...sessions.values()], null, 2));
  } catch (err) { /* idem */ }
}

function createSession(name, silent) {
  const id = crypto.randomBytes(4).toString('hex');
  const color = SESSION_COLORS[sessions.size % SESSION_COLORS.length];
  const s = { id, name: name || 'Session ' + (sessions.size + 1), color };
  sessions.set(id, s);
  saveSessions();
  if (!silent) syncState();
  return s;
}

/* Journal d'erreurs local (diagnostic) */
process.on('uncaughtException', (err) => {
  try {
    fs.appendFileSync(
      path.join(userDataDir(), 'error.log'),
      new Date().toISOString() + ' - ' + ((err && err.stack) ? err.stack : String(err)) + '\n'
    );
  } catch (e) { /* dernier recours muet */ }
});

/* ------------------------------------------------------------------ */
/* Onglets                                                             */
/* ------------------------------------------------------------------ */

function firstSessionId() {
  if (!sessions.size) createSession('Session 1', true);
  return sessions.keys().next().value;
}

function activeSessionId() {
  const t = tabs.get(activeTabId);
  return (t && t.sessionId) || null;
}

function makeTab(sessionId) {
  const id = crypto.randomBytes(4).toString('hex');
  const tab = {
    id,
    sessionId: sessionId || null,
    isNewTab: true,        // etat « nouvelle page » : aucune vue, pas d'URL
    hibernated: false,
    hibernatedUrl: null,
    view: null,
    title: 'Nouvelle page',
    url: '',
    favicon: '',
    loading: false,
    canGoBack: false,
    canGoForward: false,
    lastError: null,
    lastActiveAt: Date.now()
  };
  tabs.set(id, tab);
  return tab;
}

function normalizeUrl(input) {
  if (typeof input !== 'string') return null;
  const value = input.trim();
  if (!value) return null;
  if (/^https?:\/\//i.test(value)) return value;
  if (/^[\w-]+(\.[\w-]+)+(:\d+)?([\/?#].*)?$/.test(value)) return 'https://' + value;
  return 'https://www.google.com/search?q=' + encodeURIComponent(value);
}

/* ------------------------------------------------------------------ */
/* Vues web (WebContentsView)                                          */
/* ------------------------------------------------------------------ */

function ensureView(tab, url) {
  if (!mainWindow) return null;
  if (!tab.sessionId) tab.sessionId = firstSessionId();
  if (tab.view) return tab.view;

  const view = new WebContentsView({
    webPreferences: {
      partition: 'persist:triade-' + tab.sessionId,
      sandbox: true,
      nodeIntegration: false,
      contextIsolation: true
    }
  });
  tab.view = view;
  tab.hibernated = false;
  view.setBackgroundColor('#10131a');
  mainWindow.contentView.addChildView(view);
  registerDownloadHandler(tab.sessionId);
  attachTabEvents(tab);
  if (url) { tab.isNewTab = false; view.webContents.loadURL(url); }
  layoutViews();
  return view;
}

function registerDownloadHandler(sessionId) {
  // Sans gestionnaire will-download, Electron annule silencieusement les
  // telechargements (piege classique). On enregistre donc chaque fichier
  // directement dans le dossier Telechargements de l'utilisateur.
  if (downloadHandled.has(sessionId)) return;
  downloadHandled.add(sessionId);
  const ses = session.fromPartition('persist:triade-' + sessionId);
  ses.on('will-download', (_event, item) => {
    try {
      const dir = app.getPath('downloads');
      const base = item.getFilename() || ('fichier-' + Date.now());
      let target = path.join(dir, base);
      let n = 1;
      while (fs.existsSync(target)) target = path.join(dir, String(n++) + '-' + base);
      item.setSavePath(target);
    } catch (err) { /* comportement par defaut en secours */ }
  });
}

function attachTabEvents(tab) {
  const wc = tab.view.webContents;

  // Les liens target=_blank s'ouvrent dans un nouvel onglet de la meme session.
  wc.setWindowOpenHandler(({ url }) => {
    const opened = makeTab(tab.sessionId);
    activeTabId = opened.id;
    navigateTab(opened, url, tab.sessionId);
    return { action: 'deny' };
  });

  wc.on('did-start-loading', () => { tab.loading = true; syncState(); });
  wc.on('did-stop-loading', () => { tab.loading = false; refreshNavState(tab); syncState(); });
  wc.on('did-navigate', () => { tab.isNewTab = false; tab.hibernated = false; refreshNavState(tab); syncState(); });
  wc.on('did-navigate-in-page', () => { refreshNavState(tab); syncState(); });
  wc.on('page-title-updated', (_e, title) => { if (title) { tab.title = title; syncState(); } });
  wc.on('page-favicon-updated', (_e, icons) => {
    if (icons && icons.length) { tab.favicon = icons[icons.length - 1]; syncState(); }
  });
  wc.on('did-fail-load', (_e, errorCode, errorDescription, validatedURL, isMainFrame) => {
    if (isMainFrame) { tab.lastError = { code: errorCode, desc: errorDescription, url: validatedURL }; syncState(); }
  });
  wc.on('render-process-gone', () => {
    if (tab.view && tab.view.webContents === wc) {
      const url = tab.url || '';
      dropView(tab);
      if (url) { tab.hibernated = true; tab.hibernatedUrl = url; }
      else { tab.isNewTab = true; }
      syncState();
    }
  });
}

function refreshNavState(tab) {
  if (!tab.view) return;
  try {
    const wc = tab.view.webContents;
    tab.url = wc.getURL();
    tab.canGoBack = wc.canGoBack();
    tab.canGoForward = wc.canGoForward();
  } catch (err) { /* vue deja detruite */ }
}

function dropView(tab) {
  if (!tab.view) return;
  const view = tab.view;
  tab.view = null;
  try { mainWindow.contentView.removeChildView(view); } catch (err) { /* fenetre fermee */ }
  try {
    const wc = view.webContents;
    if (wc && !wc.isDestroyed()) {
      if (typeof wc.destroy === 'function') wc.destroy();
      else if (typeof wc.close === 'function') wc.close();
    }
  } catch (err) { /* secours */ }
}

function layoutViews() {
  if (!mainWindow) return;
  const size = mainWindow.getContentSize();
  const w = size[0];
  const h = Math.max(0, size[1] - CHROME_H);
  for (const tab of tabs.values()) {
    if (!tab.view) continue;
    const visible = tab.id === activeTabId && !tab.isNewTab;
    tab.view.setVisible(visible);
    if (visible) tab.view.setBounds({ x: 0, y: CHROME_H, width: w, height: h });
  }
}

/* ------------------------------------------------------------------ */
/* Actions                                                             */
/* ------------------------------------------------------------------ */

function navigateTab(tab, rawUrl, sessionId) {
  if (!tab) return;
  if (sessionId && !tab.sessionId) tab.sessionId = sessionId;
  if (!tab.sessionId) tab.sessionId = firstSessionId();
  const url = normalizeUrl(rawUrl);
  if (!url) return;
  tab.isNewTab = false;
  tab.hibernated = false;
  tab.hibernatedUrl = null;
  tab.lastError = null;
  if (tab.view) {
    try { tab.view.webContents.loadURL(url); }
    catch (err) { dropView(tab); ensureView(tab, url); }
  } else {
    ensureView(tab, url);
  }
  syncState();
}

function newTabAction(sessionId) {
  const t = makeTab(sessionId || activeSessionId() || firstSessionId());
  activeTabId = t.id;
  layoutViews();
  syncState();
}

function newSessionAction(name) {
  const s = createSession(name);
  const t = makeTab(s.id);
  activeTabId = t.id;
  syncState();
  return s;
}

function closeTab(tabId) {
  const tab = tabs.get(tabId);
  if (!tab) return;
  const order = [...tabs.keys()];
  const myIndex = order.indexOf(tabId);
  dropView(tab);
  tabs.delete(tabId);
  order.splice(myIndex, 1);
  if (activeTabId === tabId) {
    if (order.length) { activateTab(order[Math.min(myIndex, order.length - 1)]); return; }
    const fresh = makeTab(firstSessionId());
    activeTabId = fresh.id;
  }
  syncState();
}

function activateTab(tabId) {
  const tab = tabs.get(tabId);
  if (!tab) return;
  activeTabId = tabId;
  tab.lastActiveAt = Date.now();
  if (tab.hibernated) {
    tab.hibernated = false;
    if (tab.hibernatedUrl) ensureView(tab, tab.hibernatedUrl);
    else { tab.isNewTab = true; tab.url = ''; }
    tab.hibernatedUrl = null;
  }
  if (tab.view) { try { tab.view.webContents.focus(); } catch (err) { /* secours */ } }
  layoutViews();
  syncState();
}

function performTabAction(action, tabId) {
  const tab = tabs.get(tabId);
  if (!tab || !tab.view) return;
  try {
    const wc = tab.view.webContents;
    if (action === 'back' && wc.canGoBack()) { tab.lastError = null; wc.goBack(); }
    else if (action === 'forward' && wc.canGoForward()) { tab.lastError = null; wc.goForward(); }
    else if (action === 'reload') { tab.lastError = null; wc.reload(); }
    else if (action === 'stop') wc.stop();
  } catch (err) { /* vue detruite entre-temps */ }
}

function cycleTab(step) {
  const order = [...tabs.keys()];
  if (order.length < 2) return;
  const idx = order.indexOf(activeTabId);
  activateTab(order[(idx + step + order.length) % order.length]);
}

function devToolsAction() {
  const t = tabs.get(activeTabId);
  if (t && t.view) {
    try { t.view.webContents.openDevTools({ mode: 'detach' }); return; } catch (err) { /* secours */ }
  }
  if (mainWindow) mainWindow.webContents.openDevTools({ mode: 'detach' });
}

function aboutAction() {
  if (!mainWindow) return;
  dialog.showMessageBox(mainWindow, {
    type: 'info',
    title: 'A propos de Triade',
    message: 'Triade Browser ' + app.getVersion(),
    detail: 'Navigateur leger multi-sessions optimise pour z.ai et Google Drive.\n\n' +
      'Chaque session possede ses propres cookies et son stockage isole. ' +
      'Les onglets en arriere-plan sont mis en veille pour liberer la memoire.',
    buttons: ['Fermer'],
    defaultId: 0
  });
}

/* ------------------------------------------------------------------ */
/* Hibernation des onglets en arriere-plan                             */
/* ------------------------------------------------------------------ */

function startHibernationLoop() {
  if (hibernationTimer) clearInterval(hibernationTimer);
  hibernationTimer = setInterval(() => {
    if (!settings.hibernationEnabled) return;
    const delayMs = Math.max(1, settings.hibernateAfterMin) * 60000;
    const now = Date.now();
    let changed = false;
    for (const tab of tabs.values()) {
      if (!tab.view || tab.id === activeTabId || tab.loading) continue;
      if (now - tab.lastActiveAt > delayMs) {
        refreshNavState(tab);
        dropView(tab);
        tab.hibernated = true;
        tab.hibernatedUrl = tab.url || tab.hibernatedUrl;
        changed = true;
      }
    }
    if (changed) syncState();
  }, 20000);
}

/* ------------------------------------------------------------------ */
/* Synchronisation d'etat vers l'interface                             */
/* ------------------------------------------------------------------ */

function statePayload() {
  return {
    platform: process.platform,
    appVersion: app.getVersion(),
    activeTabId,
    settings: Object.assign({}, settings),
    sessions: [...sessions.values()].map((s) => ({ id: s.id, name: s.name, color: s.color })),
    tabs: [...tabs.values()].map((t) => ({
      id: t.id,
      sessionId: t.sessionId,
      title: t.title,
      url: t.url,
      favicon: t.favicon,
      loading: t.loading,
      isNewTab: t.isNewTab,
      hibernated: t.hibernated,
      canGoBack: t.canGoBack,
      canGoForward: t.canGoForward,
      lastError: t.lastError
    }))
  };
}

function syncState() {
  if (mainWindow && !mainWindow.isDestroyed()) {
    try { mainWindow.webContents.send('state:sync', statePayload()); } catch (err) { /* secours */ }
  }
}

/* ------------------------------------------------------------------ */
/* IPC                                                                 */
/* ------------------------------------------------------------------ */

ipcMain.handle('state:get', () => statePayload());

ipcMain.handle('tab:new', (_e, payload) => {
  newTabAction(payload && payload.sessionId);
  return activeTabId;
});

ipcMain.handle('tab:close', (_e, payload) => { closeTab(payload && payload.tabId); return true; });
ipcMain.handle('tab:activate', (_e, payload) => { activateTab(payload && payload.tabId); return true; });

ipcMain.handle('tab:navigate', (_e, payload) => {
  const tab = tabs.get(payload && payload.tabId);
  if (tab) navigateTab(tab, payload.url, payload.sessionId);
  return true;
});

ipcMain.handle('tab:action', (_e, payload) => {
  performTabAction(payload && payload.action, payload && payload.tabId);
  return true;
});

ipcMain.handle('session:new', (_e, payload) => {
  const s = newSessionAction(payload && payload.name);
  return { sessionId: s.id, tabId: activeTabId };
});

ipcMain.handle('session:rename', (_e, payload) => {
  const s = sessions.get(payload && payload.id);
  if (s) {
    s.name = String(payload.name || '').slice(0, 40) || s.name;
    saveSessions();
    syncState();
  }
  return true;
});

ipcMain.handle('session:clear', async (_e, payload) => {
  const s = sessions.get(payload && payload.id);
  if (s) {
    const ses = session.fromPartition('persist:triade-' + s.id);
    try { await ses.clearStorageData({}); } catch (err) { /* secours */ }
    try { await ses.clearCache(); } catch (err) { /* secours */ }
  }
  syncState();
  return true;
});

ipcMain.handle('session:delete', async (_e, payload) => {
  const s = sessions.get(payload && payload.id);
  if (!s) return false;
  for (const t of [...tabs.values()]) {
    if (t.sessionId === s.id) closeTab(t.id);
  }
  const ses = session.fromPartition('persist:triade-' + s.id);
  try { await ses.clearStorageData({}); } catch (err) { /* secours */ }
  sessions.delete(s.id);
  downloadHandled.delete(s.id);
  if (!tabs.size) {
    const fresh = makeTab(firstSessionId());
    activeTabId = fresh.id;
  }
  saveSessions();
  syncState();
  return true;
});

ipcMain.handle('settings:set', (_e, payload) => {
  const patch = payload || {};
  if (typeof patch.hibernationEnabled === 'boolean') settings.hibernationEnabled = patch.hibernationEnabled;
  if (typeof patch.hibernateAfterMin === 'number') {
    settings.hibernateAfterMin = Math.min(240, Math.max(1, Math.round(patch.hibernateAfterMin)));
  }
  saveSettings();
  syncState();
  return true;
});

ipcMain.handle('window:control', (_e, payload) => {
  if (!mainWindow) return false;
  const action = payload && payload.action;
  if (action === 'minimize') mainWindow.minimize();
  else if (action === 'maximize') { if (mainWindow.isMaximized()) mainWindow.unmaximize(); else mainWindow.maximize(); }
  else if (action === 'close') mainWindow.close();
  return true;
});

ipcMain.handle('app:devtools', () => { devToolsAction(); return true; });

ipcMain.handle('app:focus-address', () => {
  if (mainWindow) mainWindow.webContents.send('ui:focus-address');
  return true;
});

/* ------------------------------------------------------------------ */
/* Menu (francais)                                                     */
/* ------------------------------------------------------------------ */

function buildMenu() {
  const isMac = process.platform === 'darwin';
  const template = [];

  if (isMac) {
    template.push({
      label: app.getName(),
      submenu: [
        { label: 'A propos de Triade', click: aboutAction },
        { type: 'separator' },
        { role: 'quit', label: 'Quitter' }
      ]
    });
  }

  template.push({
    label: 'Fichier',
    submenu: [
      { label: 'Nouvel onglet', accelerator: 'CmdOrCtrl+T', click: () => newTabAction() },
      { label: 'Nouvel onglet (nouvelle session)', accelerator: 'CmdOrCtrl+Shift+N', click: () => newSessionAction() },
      { type: 'separator' },
      { label: "Fermer l'onglet", accelerator: 'CmdOrCtrl+W', click: () => closeTab(activeTabId) },
      { type: 'separator' },
      { label: 'Quitter', accelerator: 'CmdOrCtrl+Q', click: () => app.quit() }
    ]
  });

  template.push({
    label: 'Edition',
    submenu: [
      { role: 'undo', label: 'Annuler' },
      { role: 'redo', label: 'Retablir' },
      { type: 'separator' },
      { role: 'cut', label: 'Couper' },
      { role: 'copy', label: 'Copier' },
      { role: 'paste', label: 'Coller' },
      { role: 'selectAll', label: 'Tout selectionner' }
    ]
  });

  template.push({
    label: 'Affichage',
    submenu: [
      { label: 'Precedent', accelerator: 'Alt+Left', click: () => performTabAction('back', activeTabId) },
      { label: 'Suivant', accelerator: 'Alt+Right', click: () => performTabAction('forward', activeTabId) },
      { label: 'Recharger', accelerator: 'CmdOrCtrl+R', click: () => performTabAction('reload', activeTabId) },
      {
        label: 'Recharger (sans cache)',
        accelerator: 'CmdOrCtrl+Shift+R',
        click: () => {
          const t = tabs.get(activeTabId);
          if (t && t.view) { try { t.view.webContents.reloadIgnoringCache(); } catch (err) { /* secours */ } }
        }
      },
      { type: 'separator' },
      {
        label: 'Plein ecran',
        accelerator: 'F11',
        click: () => { if (mainWindow) mainWindow.setFullScreen(!mainWindow.isFullScreen()); }
      },
      { label: 'Outils de developpement', accelerator: 'F12', click: devToolsAction }
    ]
  });

  template.push({
    label: 'Onglet',
    submenu: [
      { label: 'Onglet suivant', accelerator: 'Ctrl+Tab', click: () => cycleTab(1) },
      { label: 'Onglet precedent', accelerator: 'Ctrl+Shift+Tab', click: () => cycleTab(-1) },
      { type: 'separator' },
      {
        label: "Barre d'adresse",
        accelerator: 'CmdOrCtrl+L',
        click: () => { if (mainWindow) mainWindow.webContents.send('ui:focus-address'); }
      }
    ]
  });

  if (!isMac) {
    template.push({
      label: 'Aide',
      submenu: [{ label: 'A propos de Triade', click: aboutAction }]
    });
  }

  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

/* ------------------------------------------------------------------ */
/* Fenetre principale                                                  */
/* ------------------------------------------------------------------ */

function createWindow() {
  const isMac = process.platform === 'darwin';
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 820,
    minHeight: 560,
    frame: !isMac,
    titleBarStyle: isMac ? 'hidden' : undefined,
    trafficLightPosition: isMac ? { x: 12, y: 11 } : undefined,
    thickFrame: process.platform === 'win32',
    backgroundColor: '#0e1116',
    show: false,
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false
    }
  });

  mainWindow.loadFile(path.join(__dirname, 'renderer', 'index.html'));
  mainWindow.once('ready-to-show', () => mainWindow.show());

  mainWindow.on('resize', () => layoutViews());
  mainWindow.on('closed', () => {
    mainWindow = null;
    tabs.forEach((t) => { t.view = null; });
    tabs.clear();
    activeTabId = null;
  });

  // Onglet initial (etat « nouvelle page »)
  const initial = makeTab(firstSessionId());
  activeTabId = initial.id;
  layoutViews();

  // Mode test sans intervention humaine : TRIADE_SMOKE=1 npm run smoke
  if (process.env.TRIADE_SMOKE === '1') {
    setTimeout(() => { console.log('TRIADE_SMOKE_OK'); app.exit(0); }, 4000);
  }
}

/* ------------------------------------------------------------------ */
/* Cycle de vie                                                        */
/* ------------------------------------------------------------------ */

loadSettings();

app.whenReady().then(() => {
  loadSessions();
  buildMenu();
  createWindow();
  startHibernationLoop();
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
