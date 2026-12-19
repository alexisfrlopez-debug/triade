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
 * v1.1.0 :
 *   - correction : un onglet vierge peut maintenant changer de session
 *     (auparavant seul la session 1 s'ouvrait depuis la page de demarrage) ;
 *   - duplication et suppression reelle (dossier de partition) d'une session ;
 *   - barre de favoris affichable/masquable, ajout, suppression, import ;
 *   - import de cookies et favoris depuis Chrome, Edge, Brave, Vivaldi,
 *     Opera, Firefox et fichiers cookies.txt (voir importers.js).
 *
 * v1.2.0 :
 *   - restauration au demarrage : les onglets ouverts a la fermeture, l'onglet
 *     actif et la position/taille de la fenetre reviennent au prochain lancement
 *     (onglets d'arriere-plan restaures en veille, reveilles au clic) ;
 *   - renommage des sessions plus accessible : crayon au survol des puces de la
 *     page de demarrage, double-clic, badge de session cliquable, dialogue dedie ;
 *   - configuration electron-builder : exe d'installation (NSIS) + exe portable.
 *
 * Optimisations « legerete » :
 *   - une seule fenetre / une seule barre d'onglets ;
 *   - hibernation automatique des onglets en arriere-plan ;
 *   - throttling natif des onglets en arriere-plan par Chromium ;
 *   - aucune extension chargee, aucun service additionnel.
 */

const { app, BrowserWindow, Menu, session, ipcMain, dialog, WebContentsView, screen } = require('electron');
const path = require('path');
const fs = require('fs');
const crypto = require('crypto');
const importers = require('./importers');

const APP_NAME = 'Triade';
// Hauteur de l'interface locale : titlebar(36) + tabstrip(40) + toolbar(44).
// A garder en phase avec le calcul du meme nom dans renderer/app.js (BASE_CHROME_H).
const BASE_CHROME_H = 120;
const BOOKMARKS_BAR_H = 36;
const SESSION_COLORS = ['#4f8cff', '#37c978', '#a78bfa', '#ff9f43', '#f472b6', '#22d3ee', '#f97316', '#84cc16'];

let mainWindow = null;
let hibernationTimer = null;
let activeTabId = null;

const tabs = new Map();       // id -> objet onglet
const sessions = new Map();    // id -> { id, name, color }
const bookmarks = new Map();  // id -> { id, title, url, addedAt }
const downloadHandled = new Set(); // sessionId -> gestionnaire will-download pose
let scannedSources = null;     // dernier resultat de listSources() (cache import)

let settings = {
  hardwareAcceleration: true,   // desactiver si le pilote GPU pose probleme (redemarrage requis)
  hibernationEnabled: true,
  hibernateAfterMin: 10,
  bookmarksBarVisible: true
};

app.setName(APP_NAME);

/* ------------------------------------------------------------------ */
/* Persistance (registre des sessions, favoris, reglages)              */
/* ------------------------------------------------------------------ */

const userDataDir = () => app.getPath('userData');
const sessionsFile = () => path.join(userDataDir(), 'sessions.json');
const settingsFile = () => path.join(userDataDir(), 'settings.json');
const bookmarksFile = () => path.join(userDataDir(), 'bookmarks.json');
const partitionDir = (id) => path.join(userDataDir(), 'Partitions', 'triade-' + id);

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

function loadBookmarks() {
  try {
    if (fs.existsSync(bookmarksFile())) {
      const arr = JSON.parse(fs.readFileSync(bookmarksFile(), 'utf8'));
      if (Array.isArray(arr)) arr.forEach((b) => { if (b && b.url) bookmarks.set(b.id || b.url, b); });
      return;
    }
  } catch (err) { /* favoris illisibles : barre vide */ }
}

function saveBookmarks() {
  try {
    fs.mkdirSync(userDataDir(), { recursive: true });
    fs.writeFileSync(bookmarksFile(), JSON.stringify([...bookmarks.values()], null, 2));
  } catch (err) { /* idem */ }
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

/* ------------------------------------------------------------------ */
/* Persistance de la session de travail : onglets + fenetre (v1.2.0)  */
/* ------------------------------------------------------------------ */

const tabsStateFile = () => path.join(userDataDir(), 'tabs-state.json');
let windowBounds = null;        // { x, y, width, height, maximized }
let tabsSaveTimer = null;

function readTabsState() {
  try {
    if (!fs.existsSync(tabsStateFile())) return null;
    const raw = JSON.parse(fs.readFileSync(tabsStateFile(), 'utf8'));
    return (raw && typeof raw === 'object') ? raw : null;
  } catch (err) { return null; }   // fichier illisible : demarrage vierge
}

function tabsSnapshot() {
  if (mainWindow && !mainWindow.isDestroyed()) windowBounds = currentBounds();
  return {
    version: 2,
    savedAt: Date.now(),
    window: windowBounds,
    tabs: [...tabs.values()].map((t) => ({
      sessionId: t.sessionId,
      url: t.isNewTab ? '' : (t.url || t.hibernatedUrl || ''),
      isNewTab: !!t.isNewTab,
      active: t.id === activeTabId,
      title: t.isNewTab ? '' : (t.title || ''),
      favicon: t.isNewTab ? '' : (t.favicon || '')
    }))
  };
}

function saveTabsState() {
  try {
    fs.mkdirSync(userDataDir(), { recursive: true });
    fs.writeFileSync(tabsStateFile(), JSON.stringify(tabsSnapshot(), null, 2));
  } catch (err) { /* persistance best effort, jamais bloquante */ }
}

function scheduleTabsSave() {
  if (tabsSaveTimer) clearTimeout(tabsSaveTimer);
  tabsSaveTimer = setTimeout(() => { tabsSaveTimer = null; saveTabsState(); }, 600);
}

function currentBounds() {
  if (!mainWindow || mainWindow.isDestroyed()) return windowBounds;
  try {
    // getNormalBounds : taille « normale » meme quand la fenetre est maximisee.
    const b = mainWindow.getNormalBounds();
    return { x: b.x, y: b.y, width: b.width, height: b.height, maximized: mainWindow.isMaximized() };
  } catch (err) { return windowBounds; }
}

/* Position sauvegardee refusee si la fenetre serait invisible (ecran
 * debranche) ou de taille absurde : on retombe sur la taille par defaut. */
function sanitizeWindowBounds(b) {
  if (!b || typeof b !== 'object') return null;
  const x = Math.round(Number(b.x));
  const y = Math.round(Number(b.y));
  const width = Math.round(Number(b.width));
  const height = Math.round(Number(b.height));
  if (![x, y, width, height].every(Number.isFinite)) return null;
  if (width < 820 || height < 560) return null;
  try {
    const displays = screen.getAllDisplays();
    if (displays && displays.length) {
      const visible = displays.some((d) => {
        const a = d.workArea;
        return x < a.x + a.width && x + width > a.x && y < a.y + a.height && y + height > a.y;
      });
      if (!visible) return null;
    }
  } catch (err) { /* pas d'info ecran : on tente la position quand meme */ }
  return { x, y, width, height, maximized: !!b.maximized };
}

/* Rejoue la session de travail sauvegardee. Les onglets d'arriere-plan sont
 * recres en veille (aucune vue, aucune memoire) et se rechargent au clic ;
 * seul l'onglet actif charge sa page immediatement.
 * Renvoie le nombre d'onglets restaures (0 = rien a restaurer). */
function applyTabsState(saved) {
  const list = (saved && Array.isArray(saved.tabs))
    ? saved.tabs.filter((st) => st && st.sessionId && sessions.has(st.sessionId))
    : [];
  if (!list.length) return 0;
  const ids = [];
  let activeIdx = -1;
  list.forEach((st, i) => {
    const t = makeTab(st.sessionId);
    ids.push(t.id);
    if (st.active) activeIdx = i;
    const url = (typeof st.url === 'string') ? st.url.trim() : '';
    if (st.isNewTab || !url) return;      // onglet « nouvelle page » : restaure vierge
    t.isNewTab = false;
    t.url = url;
    t.hibernatedUrl = url;
    t.title = (typeof st.title === 'string' && st.title) || url;
    if (typeof st.favicon === 'string' && st.favicon) t.favicon = st.favicon;
    t.hibernated = true;                  // en veille jusqu'au premier clic
  });
  const pick = (activeIdx >= 0 && activeIdx < ids.length) ? ids[activeIdx] : ids[ids.length - 1];
  activateTab(pick);                      // reveille et charge l'onglet actif
  return ids.length;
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

function chromeHeightNow() {
  return BASE_CHROME_H + (settings.bookmarksBarVisible ? BOOKMARKS_BAR_H : 0);
}

function layoutViews() {
  if (!mainWindow) return;
  const size = mainWindow.getContentSize();
  const w = size[0];
  const top = chromeHeightNow();
  const h = Math.max(0, size[1] - top);
  for (const tab of tabs.values()) {
    if (!tab.view) continue;
    const visible = tab.id === activeTabId && !tab.isNewTab;
    tab.view.setVisible(visible);
    if (visible) tab.view.setBounds({ x: 0, y: top, width: w, height: h });
  }
}

/* ------------------------------------------------------------------ */
/* Actions                                                             */
/* ------------------------------------------------------------------ */

function navigateTab(tab, rawUrl, sessionId) {
  if (!tab) return;
  // CORRECTIF v1.1.0 : un onglet encore en « nouvelle page » peut recevoir
  // n'importe quelle session. Avant, la session n'etait prise en compte que
  // si l'onglet n'en avait pas encore : l'onglet initial etait pre-affecte
  // a la session 1, donc tout s'ouvrait dedans quoi qu'on choisisse.
  if (sessionId && sessions.has(sessionId) && (tab.isNewTab || !tab.sessionId)) {
    tab.sessionId = sessionId;
  }
  if (!tab.sessionId) tab.sessionId = firstSessionId();
  const url = normalizeUrl(rawUrl);
  if (!url) return;
  tab.isNewTab = false;
  tab.url = url;   // pose l'URL tout de suite : la sauvegarde v1.2.0 n'attend pas l'evenement asynchrone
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
  return t;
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

/* Ouvre une URL au meilleur endroit : l'onglet vierge courant s'il y en a
 * un, sinon un nouvel onglet dans la session active (utilise par les favoris). */
function openInBestTabAction(rawUrl) {
  const url = normalizeUrl(rawUrl);
  const current = tabs.get(activeTabId);
  if (url && current && current.isNewTab) {
    navigateTab(current, url, null);
    return activeTabId;
  }
  const t = makeTab(current ? current.sessionId : null);
  activeTabId = t.id;
  if (url) navigateTab(t, url, null);
  else layoutViews();
  return t.id;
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
/* Sessions : duplication et suppression reelle                       */
/* ------------------------------------------------------------------ */

/* Copie recursive « au meilleur effort » : un fichier verrouille par le
 * navigateur ne fait pas echouer toute la copie, il est juste compte. */
async function copyDirBestEffort(src, dst) {
  let files = 0;
  let errors = 0;
  async function walk(from, to) {
    await fs.promises.mkdir(to, { recursive: true });
    const entries = await fs.promises.readdir(from, { withFileTypes: true });
    for (const ent of entries) {
      const f = path.join(from, ent.name);
      const t = path.join(to, ent.name);
      if (ent.isDirectory()) await walk(f, t);
      else if (ent.isFile()) {
        try { await fs.promises.copyFile(f, t); files++; } catch (err) { errors++; }
      }
    }
  }
  try {
    await walk(src, dst);
  } catch (err) { errors++; }
  return { files, errors };
}

function flushCookies(sessionId) {
  return new Promise((resolve) => {
    try {
      const ses = session.fromPartition('persist:triade-' + sessionId);
      if (ses.cookies && typeof ses.cookies.flushStore === 'function') {
        ses.cookies.flushStore(() => resolve());
        setTimeout(resolve, 1500); // garde-fou : jamais bloque par un flush lent
        return;
      }
    } catch (err) { /* secours */ }
    resolve();
  });
}

async function duplicateSessionAction(id) {
  const src = sessions.get(id);
  if (!src) return { ok: false, error: 'session inconnue' };

  const name = (src.name + ' (copie)').slice(0, 40);
  const created = { id: crypto.randomBytes(4).toString('hex'), name, color: src.color };
  sessions.set(created.id, created);
  saveSessions();

  await flushCookies(src.id);
  const srcDir = partitionDir(src.id);
  const dstDir = partitionDir(created.id);
  let copied = { files: 0, errors: 0 };
  if (fs.existsSync(srcDir)) copied = await copyDirBestEffort(srcDir, dstDir);

  const tab = makeTab(created.id);
  activeTabId = tab.id;
  layoutViews();
  syncState();
  return { ok: true, sessionId: created.id, tabId: tab.id, copied: copied.files, copyErrors: copied.errors };
}

async function deleteSessionAction(id) {
  const s = sessions.get(id);
  if (!s) return false;
  for (const t of [...tabs.values()]) {
    if (t.sessionId === s.id) closeTab(t.id);
  }
  const ses = session.fromPartition('persist:triade-' + s.id);
  try { await ses.clearStorageData({}); } catch (err) { /* secours */ }
  sessions.delete(s.id);
  downloadHandled.delete(s.id);
  // v1.1.0 : suppression reelle du dossier de partition (la v1.0.0 ne vidait
  // que les donnees, le dossier restait sur disque).
  try {
    fs.rmSync(partitionDir(s.id), { recursive: true, force: true, maxRetries: 3, retryDelay: 400 });
  } catch (err) { /* fichiers encore ouverts par Chromium : nettoyage au prochain demarrage */ }
  if (!tabs.size) {
    const fresh = makeTab(firstSessionId());
    activeTabId = fresh.id;
  }
  saveSessions();
  syncState();
  return true;
}

/* ------------------------------------------------------------------ */
/* Favoris                                                            */
/* ------------------------------------------------------------------ */

function bookmarkByUrl(url) {
  for (const b of bookmarks.values()) if (b.url === url) return b;
  return null;
}

function addBookmarkAction(title, url) {
  const clean = String(url || '').trim();
  if (!/^https?:\/\//i.test(clean)) return { ok: false, existed: false };
  const existing = bookmarkByUrl(clean);
  if (existing) {
    if (title) existing.title = String(title).slice(0, 120);
    saveBookmarks();
    syncState();
    return { ok: true, existed: true };
  }
  const b = {
    id: crypto.randomBytes(4).toString('hex'),
    title: String(title || clean).slice(0, 120),
    url: clean,
    addedAt: Date.now()
  };
  bookmarks.set(b.id, b);
  saveBookmarks();
  syncState();
  return { ok: true, existed: false };
}

function addBookmarkCurrentAction() {
  const t = tabs.get(activeTabId);
  if (!t || t.isNewTab || !t.url) return { ok: false, reason: 'no-page' };
  return addBookmarkAction(t.title, t.url);
}

function removeBookmarkAction(id) {
  const existed = bookmarks.delete(id);
  if (existed) { saveBookmarks(); syncState(); }
  return existed;
}

function importBookmarksAction(items) {
  const list = Array.isArray(items) ? items : [];
  let added = 0;
  for (const item of list) {
    const url = item && typeof item.url === 'string' ? item.url.trim() : '';
    if (!/^https?:\/\//i.test(url)) continue;
    if (bookmarkByUrl(url)) continue;
    const b = {
      id: crypto.randomBytes(4).toString('hex'),
      title: String((item && item.title) || url).slice(0, 120),
      url,
      addedAt: Date.now()
    };
    bookmarks.set(b.id, b);
    added++;
  }
  if (added) { saveBookmarks(); syncState(); }
  return { added, total: list.length };
}

function toggleBookmarksBarAction() {
  settings.bookmarksBarVisible = !settings.bookmarksBarVisible;
  saveSettings();
  layoutViews();
  syncState();
  return settings.bookmarksBarVisible;
}

/* ------------------------------------------------------------------ */
/* Import depuis d'autres navigateurs                                  */
/* ------------------------------------------------------------------ */

function findSource(sourceId) {
  if (!scannedSources) scannedSources = importers.listSources();
  return scannedSources.find((s) => s.id === sourceId) || null;
}

async function importCookiesAction(sessionId, sourceId) {
  if (!sessions.has(sessionId)) return { ok: false, error: 'session cible inconnue' };
  const source = findSource(sourceId);
  if (!source) return { ok: false, error: 'source introuvable (relancez l\'analyse)' };
  let read;
  if (source.kind === 'chromium') read = await importers.readChromiumCookies(source);
  else read = await importers.readFirefoxCookies(source);
  const ses = session.fromPartition('persist:triade-' + sessionId);
  const { ok, fail } = await importers.applyCookies(ses, read.cookies);
  const appBound = read.appBound || 0;
  const parts = [];
  parts.push(ok + ' cookie' + (ok > 1 ? 's' : '') + ' importes');
  if (fail) parts.push(fail + ' en echec');
  if (appBound) parts.push(appBound + ' ignores (chiffrement renforce du navigateur : passez par un export cookies.txt)');
  if (read.note) parts.push('note : ' + read.note);
  return {
    ok: true,
    imported: ok,
    failed: fail,
    appBound,
    note: parts.join(' - ')
  };
}

async function importCookiesFileAction(sessionId) {
  if (!sessions.has(sessionId)) return { ok: false, error: 'session cible inconnue' };
  const res = await dialog.showOpenDialog(mainWindow, {
    title: 'Choisir un fichier cookies.txt exporte',
    filters: [{ name: 'cookies.txt', extensions: ['txt'] }],
    properties: ['openFile']
  });
  if (res.canceled || !res.filePaths.length) return { canceled: true };
  let content;
  try { content = fs.readFileSync(res.filePaths[0], 'utf8'); }
  catch (err) { return { ok: false, error: 'fichier illisible' }; }
  const cookies = importers.parseCookiesTxt(content);
  if (!cookies.length) return { ok: false, error: 'aucun cookie reconnu dans le fichier' };
  const ses = session.fromPartition('persist:triade-' + sessionId);
  const { ok, fail } = await importers.applyCookies(ses, cookies);
  return { ok: true, imported: ok, failed: fail, note: ok + ' cookies importes depuis ' + path.basename(res.filePaths[0]) };
}

async function importBookmarksFromSource(sourceId) {
  const source = findSource(sourceId);
  if (!source) return { ok: false, error: 'source introuvable (relancez l\'analyse)' };
  let items = [];
  if (source.kind === 'chromium') items = importers.readChromiumBookmarks(source);
  else items = await importers.readFirefoxBookmarks(source);
  const result = importBookmarksAction(items);
  return { ok: true, added: result.added, total: result.total };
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
    bookmarks: [...bookmarks.values()].map((b) => ({ id: b.id, title: b.title, url: b.url, addedAt: b.addedAt })),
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
  // v1.2.0 : chaque changement d'etat rafraichit la sauvegarde debouclee
  // (ecrite aussi immediatement a la fermeture de la fenetre).
  scheduleTabsSave();
}

/* ------------------------------------------------------------------ */
/* IPC                                                                 */
/* ------------------------------------------------------------------ */

ipcMain.handle('state:get', () => {
  scannedSources = null; // l'interface vient de demarrer : prochaine analyse a neuf
  return statePayload();
});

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

ipcMain.handle('tab:open', (_e, payload) => openInBestTabAction(payload && payload.url));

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

ipcMain.handle('session:duplicate', (_e, payload) => duplicateSessionAction(payload && payload.id));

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

ipcMain.handle('session:delete', (_e, payload) => deleteSessionAction(payload && payload.id));

ipcMain.handle('bookmarks:add-current', () => addBookmarkCurrentAction());
ipcMain.handle('bookmarks:add', (_e, payload) => addBookmarkAction(payload && payload.title, payload && payload.url));
ipcMain.handle('bookmarks:remove', (_e, payload) => ({ removed: removeBookmarkAction(payload && payload.id) }));
ipcMain.handle('bookmarks:toggle-bar', () => ({ visible: toggleBookmarksBarAction() }));

ipcMain.handle('import:sources', () => {
  scannedSources = importers.listSources();
  return scannedSources;
});

ipcMain.handle('import:cookies', (_e, payload) =>
  importCookiesAction(payload && payload.sessionId, payload && payload.sourceId));

ipcMain.handle('import:cookies-file', (_e, payload) => importCookiesFileAction(payload && payload.sessionId));

ipcMain.handle('import:bookmarks', (_e, payload) => importBookmarksFromSource(payload && payload.sourceId));

ipcMain.handle('settings:set', (_e, payload) => {
  const patch = payload || {};
  if (typeof patch.hibernationEnabled === 'boolean') settings.hibernationEnabled = patch.hibernationEnabled;
  if (typeof patch.hibernateAfterMin === 'number') {
    settings.hibernateAfterMin = Math.min(240, Math.max(1, Math.round(patch.hibernateAfterMin)));
  }
  if (typeof patch.bookmarksBarVisible === 'boolean') {
    settings.bookmarksBarVisible = patch.bookmarksBarVisible;
    layoutViews();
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
    label: 'Favoris',
    submenu: [
      { label: 'Ajouter cette page aux favoris', accelerator: 'CmdOrCtrl+D', click: () => { addBookmarkCurrentAction(); } },
      { label: 'Afficher / masquer la barre de favoris', accelerator: 'CmdOrCtrl+B', click: () => { toggleBookmarksBarAction(); } },
      { type: 'separator' },
      {
        label: 'Importer depuis un autre navigateur...',
        click: () => { if (mainWindow) mainWindow.webContents.send('ui:open-import'); }
      }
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
  // v1.2.0 : on reprend la position/taille de la fermeture precedente.
  const saved = readTabsState();
  const bounds = sanitizeWindowBounds(saved && saved.window);

  const options = {
    width: bounds ? bounds.width : 1400,
    height: bounds ? bounds.height : 900,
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
  };
  if (bounds) { options.x = bounds.x; options.y = bounds.y; }
  const iconPath = path.join(__dirname, 'build', 'icon.ico');
  try { if (fs.existsSync(iconPath)) options.icon = iconPath; } catch (err) { /* icone facultative */ }

  mainWindow = new BrowserWindow(options);
  mainWindow.loadFile(path.join(__dirname, 'renderer', 'index.html'));
  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    if (bounds && bounds.maximized) mainWindow.maximize();
  });

  mainWindow.on('resize', () => { layoutViews(); windowBounds = currentBounds(); scheduleTabsSave(); });
  mainWindow.on('move', () => { windowBounds = currentBounds(); scheduleTabsSave(); });
  // v1.2.0 : sauvegarde immediate a la fermeture (onglets + position/taille).
  mainWindow.on('close', () => {
    if (tabsSaveTimer) { clearTimeout(tabsSaveTimer); tabsSaveTimer = null; }
    windowBounds = currentBounds();
    saveTabsState();
  });
  mainWindow.on('closed', () => {
    mainWindow = null;
    tabs.forEach((t) => { t.view = null; });
    tabs.clear();
    activeTabId = null;
  });

  // v1.2.0 : restauration de la session de travail precedente ;
  // a defaut (premier lancement, fichier illisible), onglet vierge comme avant.
  if (!applyTabsState(saved)) {
    const initial = makeTab(firstSessionId());
    activeTabId = initial.id;
  }
  layoutViews();

  // Mode test sans intervention humaine : TRIADE_SMOKE=1 npm run smoke
  if (process.env.TRIADE_SMOKE === '1') {
    setTimeout(() => { console.log('TRIADE_SMOKE_OK'); app.exit(0); }, 4000);
  } else if (process.env.TRIADE_SMOKE === '2') {
    runSelfTest().catch((err) => {
      console.error('TRIADE_SMOKE2_FAIL: ' + ((err && err.message) || err));
      try { app.exit(1); } catch (e2) { process.exit(1); }
    });
  }
}

/* Autotest interne (TRIADE_SMOKE=2) : verifie en conditions reelles les
 * points sensibles — regression « seule la session 1 s'ouvre », favoris,
 * cookies, duplication, suppression, et depuis la v1.2.0 la persistance
 * de la session de travail (onglets + fenetre). */
async function runSelfTest() {
  const assert = require('assert');
  const steps = [];
  const NO_NET = 'https://127.0.0.1:9/'; // URL locale sans reseau

  // 1. Regression v1.1.0 : un onglet vierge doit accepter la session choisie.
  const s2 = createSession('Autotest-2', true);
  const t = makeTab(null);
  activeTabId = t.id;
  navigateTab(t, NO_NET, s2.id);
  assert.strictEqual(t.sessionId, s2.id, 'onglet vierge => session choisie');
  assert.strictEqual(t.isNewTab, false, 'navigation effective');
  steps.push('navigate-change-session');

  // 2. Un onglet deja charge ne change PAS de session (ses cookies vivent dedans).
  const s3 = createSession('Autotest-3', true);
  navigateTab(t, NO_NET + 'encore', s3.id);
  assert.strictEqual(t.sessionId, s2.id, 'onglet charge => session conservee');
  steps.push('navigate-keep-session-loaded');

  // 3. Favoris : ajout, dedoublonnage par URL, mise a jour du titre.
  const add1 = addBookmarkAction('Z', 'https://chat.z.ai/');
  assert.ok(add1.ok && !add1.existed, 'premier ajout');
  const add2 = addBookmarkAction('Z-bis', 'https://chat.z.ai/');
  assert.ok(add2.existed, 'URL existante => pas de doublon');
  assert.strictEqual(bookmarkByUrl('https://chat.z.ai/').title, 'Z-bis', 'titre mis a jour');
  const imp = importBookmarksAction([
    { title: 'D', url: 'https://drive.google.com/' },
    { title: 'Z', url: 'https://chat.z.ai/' },
    { title: 'mauvais', url: 'pas-une-url' }
  ]);
  assert.strictEqual(imp.added, 1, 'import favoris dedoublonne');
  steps.push('bookmarks-add-dedupe-import');

  // 4. Bascule de la barre de favoris : la hauteur du chrome suit.
  const hWith = chromeHeightNow();
  settings.bookmarksBarVisible = false;
  const hWithout = chromeHeightNow();
  assert.strictEqual(hWith - hWithout, BOOKMARKS_BAR_H, 'hauteur reduite quand la barre est masquee');
  settings.bookmarksBarVisible = true;
  steps.push('bookmarks-bar-toggle');

  // 5. cookies.txt : analyse puis ecriture relue via l'API cookies.
  const parsed = importers.parseCookiesTxt('# commentaire\n.z.ai\tTRUE\t/\tTRUE\t2000000000\ttok\tv1\n');
  assert.strictEqual(parsed.length, 1, '1 cookie reconnu');
  const sesObj = session.fromPartition('persist:triade-' + s2.id);
  const applied = await importers.applyCookies(sesObj, parsed);
  assert.strictEqual(applied.ok, 1, 'ecriture cookie reussie');
  const stored = await sesObj.cookies.get({ name: 'tok' });
  assert.strictEqual(stored.length, 1, 'cookie relu depuis la partition');
  assert.strictEqual(stored[0].value, 'v1', 'valeur coherente');
  steps.push('cookies-parse-apply-readback');

  // 6. Duplication de session : nouvelle session, dossier copie, onglet ouvert.
  const dup = await duplicateSessionAction(s2.id);
  assert.ok(dup.ok, 'duplication reussie');
  assert.ok(sessions.has(dup.sessionId), 'session dupliquee enregistree');
  assert.ok(fs.existsSync(partitionDir(dup.sessionId)), 'dossier partition copie');
  steps.push('session-duplicate');

  // 7. Suppression : session ET dossier de partition effaces.
  await flushCookies(dup.sessionId);
  const deleted = await deleteSessionAction(dup.sessionId);
  assert.ok(deleted, 'suppression reussie');
  assert.ok(!sessions.has(dup.sessionId), 'session retiree du registre');
  assert.ok(!fs.existsSync(partitionDir(dup.sessionId)), 'dossier partition supprime');
  steps.push('session-delete-folder');

  // 8. Nettoyage.
  closeTab(t.id);
  for (const id of [s2.id, s3.id]) if (sessions.has(id)) await deleteSessionAction(id);
  removeBookmarkAction(bookmarkByUrl('https://chat.z.ai/').id);
  removeBookmarkAction(bookmarkByUrl('https://drive.google.com/').id);

  // 9. v1.2.0 : persistance de la session de travail (onglets + fenetre).
  const s9 = createSession('Autotest-9', true);
  const t9 = makeTab(s9.id);
  activeTabId = t9.id;
  navigateTab(t9, NO_NET + 'persist', s9.id);
  saveTabsState();
  const saved = readTabsState();
  assert.ok(saved && Array.isArray(saved.tabs), 'etat onglets sauvegarde sur disque');
  assert.ok(saved.tabs.some((st) => st.sessionId === s9.id && st.url === NO_NET + 'persist' && st.active === true),
    'onglet actif marque dans l\'etat sauvegarde');
  assert.ok(saved.window && Number.isFinite(saved.window.width), 'bornes fenetre sauvegardees');
  const restoredCount = applyTabsState({
    tabs: [
      { sessionId: s9.id, url: NO_NET + 'persist', active: true },
      { sessionId: s9.id, url: NO_NET + 'veille' }
    ]
  });
  assert.strictEqual(restoredCount, 2, 'deux onglets restaures');
  const activeRestored = tabs.get(activeTabId);
  assert.ok(activeRestored && activeRestored.id !== t9.id, 'onglet actif restaure distinct');
  assert.strictEqual(activeRestored.hibernated, false, 'onglet actif sorti de veille');
  assert.ok(activeRestored.view, 'vue creee pour l\'onglet actif');
  assert.strictEqual(activeRestored.url, NO_NET + 'persist', 'url de l\'onglet actif restauree');
  const other = [...tabs.values()].find((x) => x.id !== activeRestored.id && x.sessionId === s9.id && x.hibernated);
  assert.ok(other && other.hibernatedUrl === NO_NET + 'veille' && !other.view,
    'onglet d\'arriere-plan garde en veille, sans vue ni memoire');
  for (const id of [...tabs.keys()]) {
    const x = tabs.get(id);
    if (x && x.sessionId === s9.id) closeTab(id);
  }
  await deleteSessionAction(s9.id);
  steps.push('tabs-state-persist-restore');

  console.log('TRIADE_SMOKE2_OK ' + steps.join(' | '));
  app.exit(0);
}

/* ------------------------------------------------------------------ */
/* Cycle de vie                                                        */
/* ------------------------------------------------------------------ */

loadSettings();
loadBookmarks();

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
