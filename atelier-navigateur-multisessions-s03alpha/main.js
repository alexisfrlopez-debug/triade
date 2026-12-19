'use strict';

/*
 * Zeta (ex-Triade) Browser - processus principal (Electron)
 * Navigateur leger multi-sessions optimise pour z.ai et Google Drive.
 *
 * Principe cle : chaque « session » possede une partition Chromium persistante
 * (persist:triade-<id> — prefixe historique conserve pour garder les
 * connexions des sessions existantes), donc ses propres cookies, localStorage
 * et cache. Les onglets sont rattaches a une session ; plusieurs onglets
 * peuvent partager la meme session ou utiliser des sessions distinctes.
 *
 * v1.1.0 : correction du bug « seule la session 1 s'ouvre » ; duplication et
 *   suppression reelle d'une session ; barre de favoris ; import cookies et
 *   favoris depuis Chrome, Edge, Brave, Vivaldi, Opera, Firefox (importers.js).
 * v1.2.0 : restauration au demarrage (onglets + fenetre) ; renommage des
 *   sessions accessible (crayon, double-clic, badge, dialogue) ; config
 *   electron-builder (NSIS + portable).
 * v2.0.0 — l'ere ZETA :
 *   - l'application devient Zeta (nom, icone, %APPDATA%\Zeta avec migration
 *     automatique des donnees de %APPDATA%\Triade) ;
 *   - REGLAGES PAR SESSION : mise en veille auto ON/OFF, navigation privee
 *     (partition en memoire, rien sur le disque), connexion TOR ou proxy ;
 *   - LISTE DE PROXYS LIBRES auto-actualisee en fond de tache (proxylist.js,
 *     multi-sources, test de latence, bascule automatique en option) ;
 *   - FENETRES EXTERNES EN ONGLETS (embed.js, Windows) : glisser un .exe ou
 *     raccourci sur la barre d'onglets, choisir une fenetre ouverte, ou la
 *     capturer au clic — cmd, PowerShell, Anaconda, WhatsApp... deviennent
 *     des onglets (l'onglet rend la fenetre a la fermeture) ;
 *   - COFFRE DE MOTS DE PASSE PAR SESSION (vault.js) : chiffre AES-256-GCM,
 *     verrouillable par mot de passe maitre ou sans verrou, auto-verrouillage,
 *     remplissage des formulaires, copie ephemerе ;
 *   - renommage de la session depuis chaque onglet (menu contextuel) ;
 *   - autotest etendu (ZETA_SMOKE=2).
 *
 * Optimisations « legerete » (inchangees) : une seule fenetre, hibernation
 * des onglets en arriere-plan, throttling natif Chromium, aucune extension.
 */

const { app, BrowserWindow, Menu, session, ipcMain, dialog, WebContentsView, screen } = require('electron');
const path = require('path');
const fs = require('fs');
const crypto = require('crypto');
const importers = require('./importers');
const vault = require('./vault');
const proxylist = require('./proxylist');
const embed = require('./embed');

const APP_NAME = 'Zeta';
// Hauteur de l'interface locale : titlebar(36) + tabstrip(40) + toolbar(44).
// A garder en phase avec BASE_CHROME_H dans renderer/app.js.
const BASE_CHROME_H = 120;
const BOOKMARKS_BAR_H = 36;
const SESSION_COLORS = ['#4f8cff', '#37c978', '#a78bfa', '#ff9f43', '#f472b6', '#22d3ee', '#f97316', '#84cc16'];

let mainWindow = null;
let hibernationTimer = null;
let vaultSweepTimer = null;
let embedTitleTimer = null;
let activeTabId = null;

const tabs = new Map();       // id -> objet onglet
const sessions = new Map();    // id -> { id, name, color, options }
const bookmarks = new Map();  // id -> { id, title, url, addedAt }
const downloadHandled = new Set(); // partition -> gestionnaire will-download pose
let scannedSources = null;     // dernier resultat de listSources() (cache import)
const vaultStateCache = new Map();  // sessionId -> etat du coffre (pour statePayload)
const proxyFailStamps = new Map();  // sessionId -> [timestamps] des echecs proxy

let settings = {
  hardwareAcceleration: true,
  hibernationEnabled: true,
  hibernateAfterMin: 10,
  bookmarksBarVisible: true,
  vaultAutoLockMin: 15
};

app.setName(APP_NAME);

// Mode autotest : profil VIERGE a chaque passage (jamais les vraies donnees
// de l'utilisateur — sinon les restes d'un passage rate polluent le suivant).
const SMOKE_ENV = process.env.ZETA_SMOKE || process.env.TRIADE_SMOKE;
if (SMOKE_ENV) {
  const os = require('os');
  app.setPath('userData', path.join(os.tmpdir(), 'zeta-smoke-' + process.pid));
}

/* ------------------------------------------------------------------ */
/* Migration Triade -> Zeta : les donnees de l'ere precedente suivent.  */
/* ------------------------------------------------------------------ */

function migrateFromTriade() {
  try {
    const appData = app.getPath('appData');
    const oldDir = path.join(appData, 'Triade');
    const newDir = path.join(appData, 'Zeta');
    if (!fs.existsSync(oldDir) || fs.existsSync(newDir)) return;
    fs.mkdirSync(newDir, { recursive: true });
    const copyDir = (from, to) => {
      fs.mkdirSync(to, { recursive: true });
      for (const ent of fs.readdirSync(from, { withFileTypes: true })) {
        const f = path.join(from, ent.name);
        const t = path.join(to, ent.name);
        try {
          if (ent.isDirectory()) copyDir(f, t);
          else fs.copyFileSync(f, t);
        } catch (err) { /* fichier occupe : meilleur effort */ }
      }
    };
    let moved = 0;
    for (const name of ['sessions.json', 'settings.json', 'bookmarks.json', 'tabs-state.json', 'Partitions']) {
      const from = path.join(oldDir, name);
      if (!fs.existsSync(from)) continue;
      const to = path.join(newDir, name);
      if (name === 'Partitions') copyDir(from, to);
      else fs.copyFileSync(from, to);
      moved += 1;
    }
    fs.writeFileSync(path.join(newDir, 'MIGRE-DEPUIS-TRIADE.txt'),
      'Donnees migrees automatiquement de %APPDATA%\\Triade vers Zeta le ' + new Date().toISOString() +
      ' (' + moved + ' elements). Le dossier Triade est conserve tel quel.\n');
  } catch (err) { /* jamais bloquant */ }
}

/* ------------------------------------------------------------------ */
/* Persistance (registre des sessions, favoris, reglages)              */
/* ------------------------------------------------------------------ */

const userDataDir = () => app.getPath('userData');
const sessionsFile = () => path.join(userDataDir(), 'sessions.json');
const settingsFile = () => path.join(userDataDir(), 'settings.json');
const bookmarksFile = () => path.join(userDataDir(), 'bookmarks.json');
// Prefixe de partition historique : renomme en apparence seulement, les
// dossiers Physiques gardent leur nom pour ne pas perdre les connexions.
const partitionDir = (id) => path.join(userDataDir(), 'Partitions', 'triade-' + id);

function defaultOptions() {
  return {
    hibernateEnabled: true,   // mise en veille auto des onglets de cette session
    private: false,           // partition en memoire : rien sur le disque
    proxy: {
      mode: 'none',           // none | tor | free | custom
      torPort: 9050,          // SOCKS du service TOR local
      freeProxy: '',          // 'proto://host:port' pris dans la liste libre
      customProxy: '',        // regles Chromium au format proxyRules
      autoRotate: false       // bascule au proxy suivant si celui-ci tombe
    }
  };
}

function normalizeOptions(raw) {
  const def = defaultOptions();
  const o = Object.assign({}, def, raw && typeof raw === 'object' ? raw : {});
  const p = Object.assign({}, def.proxy, o.proxy && typeof o.proxy === 'object' ? o.proxy : {});
  if (typeof o.hibernateEnabled !== 'boolean') o.hibernateEnabled = def.hibernateEnabled;
  if (typeof o.private !== 'boolean') o.private = def.private;
  if (!['none', 'tor', 'free', 'custom'].includes(p.mode)) p.mode = 'none';
  p.torPort = Math.min(65535, Math.max(1, parseInt(p.torPort, 10) || 9050));
  if (typeof p.freeProxy !== 'string' || !/^(https?|socks5h?|socks4a?):\/\/\d{1,3}(?:\.\d{1,3}){3}:\d{1,5}$/.test(p.freeProxy)) {
    p.freeProxy = '';
  }
  if (typeof p.customProxy !== 'string' || p.customProxy.length > 400) p.customProxy = p.customProxy ? '' : '';
  if (typeof p.autoRotate !== 'boolean') p.autoRotate = false;
  o.proxy = p;
  return o;
}

function partitionFor(s) {
  // Navigation privee : partition SANS « persist: » = en memoire, effacee a la
  // fermeture ; sinon partition persistante (cookies conserves).
  return (s.options && s.options.private) ? ('triade-' + s.id) : ('persist:triade-' + s.id);
}

function applySessionProxy(s) {
  if (!s.options) return;
  try {
    const ses = session.fromPartition(partitionFor(s));
    const p = s.options.proxy;
    if (p.mode === 'tor') {
      ses.setProxy({ mode: 'fixed_servers', proxyRules: 'socks5://127.0.0.1:' + p.torPort, proxyBypassRules: '<local>' });
    } else if (p.mode === 'free' && p.freeProxy) {
      ses.setProxy({ mode: 'fixed_servers', proxyRules: p.freeProxy, proxyBypassRules: '<local>' });
    } else if (p.mode === 'custom' && p.customProxy) {
      ses.setProxy({ mode: 'fixed_servers', proxyRules: p.customProxy, proxyBypassRules: '<local>' });
    } else {
      ses.setProxy({ mode: 'system' });
    }
  } catch (err) { /* session pas prete : appliquee au prochain ensureView */ }
}

function applyAllProxies() {
  for (const s of sessions.values()) applySessionProxy(s);
}

function loadSettings() {
  try {
    if (fs.existsSync(settingsFile())) {
      const raw = JSON.parse(fs.readFileSync(settingsFile(), 'utf8'));
      if (raw && typeof raw === 'object') settings = Object.assign(settings, raw);
    }
  } catch (err) { /* profil illisible : valeurs par defaut */ }
  if (settings.hardwareAcceleration === false) app.disableHardwareAcceleration();
  if (Number.isFinite(settings.vaultAutoLockMin)) vault.setAutoLockMin(settings.vaultAutoLockMin);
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
        arr.forEach((s) => {
          s.options = normalizeOptions(s.options);
          sessions.set(s.id, s);
        });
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
  const s = { id, name: name || 'Session ' + (sessions.size + 1), color, options: defaultOptions() };
  sessions.set(id, s);
  saveSessions();
  applySessionProxy(s);
  if (!silent) syncState();
  return s;
}

function refreshVaultStates() {
  for (const id of sessions.keys()) vaultStateCache.set(id, vault.state(id));
}

/* ------------------------------------------------------------------ */
/* Persistance de la session de travail : onglets + fenetre           */
/* ------------------------------------------------------------------ */

const tabsStateFile = () => path.join(userDataDir(), 'tabs-state.json');
let windowBounds = null;
let tabsSaveTimer = null;

function readTabsState() {
  try {
    if (!fs.existsSync(tabsStateFile())) return null;
    const raw = JSON.parse(fs.readFileSync(tabsStateFile(), 'utf8'));
    return (raw && typeof raw === 'object') ? raw : null;
  } catch (err) { return null; }
}

function tabsSnapshot() {
  if (mainWindow && !mainWindow.isDestroyed()) windowBounds = currentBounds();
  return {
    version: 3,
    savedAt: Date.now(),
    window: windowBounds,
    tabs: [...tabs.values()].map((t) => {
      if (t.kind === 'embed') {
        const rec = t.embed ? embed.embeddedByTab(t.id) : null;
        return {
          kind: 'embed',
          sessionId: null,
          relaunch: rec ? rec.launchedPath : (t.embedRelaunch || null),
          title: rec ? rec.title : (t.title || 'Application'),
          active: t.id === activeTabId,
          isNewTab: false,
          url: ''
        };
      }
      return {
        kind: 'web',
        sessionId: t.sessionId,
        url: t.isNewTab ? '' : (t.url || t.hibernatedUrl || ''),
        isNewTab: !!t.isNewTab,
        active: t.id === activeTabId,
        title: t.isNewTab ? '' : (t.title || ''),
        favicon: t.isNewTab ? '' : (t.favicon || '')
      };
    })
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
    const b = mainWindow.getNormalBounds();
    return { x: b.x, y: b.y, width: b.width, height: b.height, maximized: mainWindow.isMaximized() };
  } catch (err) { return windowBounds; }
}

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

function applyTabsState(saved) {
  const list = (saved && Array.isArray(saved.tabs)) ? saved.tabs : [];
  if (!list.length) return 0;
  const ids = [];
  let activeIdx = -1;
  list.forEach((st, i) => {
    if (st && st.kind === 'embed') {
      // Onglet d'application externe : la fenetre elle-meme n'existe plus,
      // l'onglet revient en « relancer <programme> » si on connait l'exe.
      const t = makeEmbedPlaceholderTab(st.relaunch || null, st.title || 'Application');
      ids.push(t.id);
      if (st.active) activeIdx = i;
      return;
    }
    if (!(st && st.sessionId && sessions.has(st.sessionId))) return;
    const t = makeTab(st.sessionId);
    ids.push(t.id);
    if (st.active) activeIdx = i;
    const url = (typeof st.url === 'string') ? st.url.trim() : '';
    if (st.isNewTab || !url) return;
    t.isNewTab = false;
    t.url = url;
    t.hibernatedUrl = url;
    t.title = (typeof st.title === 'string' && st.title) || url;
    if (typeof st.favicon === 'string' && st.favicon) t.favicon = st.favicon;
    t.hibernated = true;
  });
  if (!ids.length) return 0;
  const pick = (activeIdx >= 0 && activeIdx < ids.length) ? ids[activeIdx] : ids[ids.length - 1];
  activateTab(pick);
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
  return (t && t.kind === 'web' && t.sessionId) || null;
}

function makeTab(sessionId) {
  const id = crypto.randomBytes(4).toString('hex');
  const tab = {
    id,
    kind: 'web',
    sessionId: sessionId || null,
    isNewTab: true,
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
    lastActiveAt: Date.now(),
    embed: null,          // fenetre externe integree : { tid }
    embedRelaunch: null   // chemin .exe/.lnk a relancer (onglet d'application)
  };
  tabs.set(id, tab);
  return tab;
}

function makeEmbedPlaceholderTab(launchPath, title) {
  const t = makeTab(null);
  t.kind = 'embed';
  t.isNewTab = false;
  t.embed = null;
  t.embedRelaunch = launchPath || null;
  t.url = '';
  const base = (title && String(title)) || (launchPath ? path.basename(String(launchPath)) : 'Application');
  t.title = base.replace(/\.(exe|lnk|bat|cmd)$/i, '') + ' — relancer ?';
  return t;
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
  if (tab.kind === 'embed') return null;
  if (!tab.sessionId) tab.sessionId = firstSessionId();
  if (tab.view) return tab.view;
  const s = sessions.get(tab.sessionId);
  const partition = s ? partitionFor(s) : ('persist:triade-' + tab.sessionId);
  applySessionProxy(s || { id: tab.sessionId, options: defaultOptions() });

  const view = new WebContentsView({
    webPreferences: {
      partition,
      sandbox: true,
      nodeIntegration: false,
      contextIsolation: true
    }
  });
  tab.view = view;
  tab.hibernated = false;
  view.setBackgroundColor('#10131a');
  mainWindow.contentView.addChildView(view);
  registerDownloadHandler(partition);
  attachTabEvents(tab);
  if (url) { tab.isNewTab = false; view.webContents.loadURL(url); }
  layoutViews();
  return view;
}

function registerDownloadHandler(partition) {
  // Sans gestionnaire will-download, Electron annule silencieusement les
  // telechargements (piege classique).
  if (downloadHandled.has(partition)) return;
  downloadHandled.add(partition);
  const ses = session.fromPartition(partition);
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

/* Bascule automatique : 2 echecs de chargement « proxy » en 5 minutes ->
 * passage au prochain proxy libre repute sain (si l'option est activee). */
function noteProxyFailure(sessionId, code) {
  const s = sessions.get(sessionId);
  if (!s || !s.options || s.options.proxy.mode !== 'free' || !s.options.proxy.autoRotate) return;
  const PROXY_CODES = ['ERR_PROXY_CONNECTION_FAILED', 'ERR_TUNNEL_CONNECTION_FAILED',
    'ERR_SOCKS_CONNECTION_FAILED', 'ERR_TIMED_OUT', 'ERR_NAME_NOT_RESOLVED',
    'ERR_CONNECTION_CLOSED', 'ERR_EMPTY_RESPONSE'];
  if (!PROXY_CODES.includes(code)) return;
  const now = Date.now();
  const stamps = (proxyFailStamps.get(sessionId) || []).filter((t) => now - t < 300000);
  stamps.push(now);
  proxyFailStamps.set(sessionId, stamps);
  if (stamps.length < 2) return;
  proxyFailStamps.set(sessionId, []);
  const next = proxylist.nextWorkingProxy(s.options.proxy.freeProxy);
  if (next && next.url && next.url !== s.options.proxy.freeProxy) {
    s.options.proxy.freeProxy = next.url;
    saveSessions();
    applySessionProxy(s);
    syncState();
  }
}

function attachTabEvents(tab) {
  const wc = tab.view.webContents;
  const ses = sessions.get(tab.sessionId);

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
    if (isMainFrame) {
      tab.lastError = { code: errorCode, desc: errorDescription, url: validatedURL };
      noteProxyFailure(tab.sessionId, errorCode);
      syncState();
    }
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
  const active = tabs.get(activeTabId);

  if (active && active.kind === 'embed' && active.embed) {
    // Onglet d'application externe : la fenetre integree occupe TOUT le
    // contenu, les vues web sont masquees, les autres fenetres cachees.
    for (const tab of tabs.values()) {
      if (tab.view) tab.view.setVisible(false);
    }
    embed.layout(mainWindow, active.embed.tid, { x: 0, y: top, width: w, height: h });
    return;
  }

  embed.layout(mainWindow, null, { x: 0, y: top, width: 0, height: 0 }); // masque les fenetres integrees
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
  if (!tab || tab.kind === 'embed') return;
  if (sessionId && sessions.has(sessionId) && (tab.isNewTab || !tab.sessionId)) {
    tab.sessionId = sessionId;
  }
  if (!tab.sessionId) tab.sessionId = firstSessionId();
  const url = normalizeUrl(rawUrl);
  if (!url) return;
  tab.isNewTab = false;
  tab.url = url;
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
  if (tab.kind === 'embed') {
    // Fermer l'onglet rend la fenetre a son independance (elle reste ouverte).
    embed.detachByTab(tabId);
  }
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
  if (tab.hibernated && tab.kind === 'web') {
    tab.hibernated = false;
    if (tab.hibernatedUrl) ensureView(tab, tab.hibernatedUrl);
    else { tab.isNewTab = true; tab.url = ''; }
    tab.hibernatedUrl = null;
  }
  if (tab.kind === 'web' && tab.view) { try { tab.view.webContents.focus(); } catch (err) { /* secours */ } }
  if (tab.kind === 'embed' && tab.sessionId) { vault.touch(tab.sessionId); }
  layoutViews();
  syncState();
}

function openInBestTabAction(rawUrl) {
  const url = normalizeUrl(rawUrl);
  const current = tabs.get(activeTabId);
  if (url && current && current.kind === 'web' && current.isNewTab) {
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
  if (!tab || tab.kind !== 'web' || !tab.view) return;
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
    title: 'A propos de Zeta',
    message: 'Zeta ' + app.getVersion() + ' (ex-Triade)',
    detail: 'Navigateur leger multi-sessions optimise pour z.ai et Google Drive.\n\n' +
      'Chaque session possede ses propres cookies et son stockage isole, ' +
      'ses reglages de veille, de navigation privee et de connexion (TOR ou proxy), ' +
      'et son coffre de mots de passe.\n' +
      'Sous Windows, glissez un programme ou une fenetre dans la barre d\'onglets ' +
      'pour l\'integrer comme un onglet.',
    buttons: ['Fermer'],
    defaultId: 0
  });
}

/* ------------------------------------------------------------------ */
/* Options par session (IPC session:options)                          */
/* ------------------------------------------------------------------ */

function setSessionOptionsAction(id, patch) {
  const s = sessions.get(id);
  if (!s) return { ok: false, error: 'session inconnue' };
  const beforePrivate = !!s.options.private;
  const o = JSON.parse(JSON.stringify(s.options)); // copie profonde
  if (!patch || typeof patch !== 'object') return { ok: false, error: 'patch invalide' };
  if (typeof patch.hibernateEnabled === 'boolean') o.hibernateEnabled = patch.hibernateEnabled;
  if (typeof patch.private === 'boolean') o.private = patch.private;
  if (patch.proxy && typeof patch.proxy === 'object') {
    const p = o.proxy;
    if (typeof patch.proxy.mode === 'string' && ['none', 'tor', 'free', 'custom'].includes(patch.proxy.mode)) p.mode = patch.proxy.mode;
    if (patch.proxy.torPort !== undefined) p.torPort = parseInt(patch.proxy.torPort, 10) || p.torPort;
    if (typeof patch.proxy.freeProxy === 'string') p.freeProxy = patch.proxy.freeProxy;
    if (typeof patch.proxy.customProxy === 'string') p.customProxy = patch.proxy.customProxy;
    if (typeof patch.proxy.autoRotate === 'boolean') p.autoRotate = patch.proxy.autoRotate;
  }
  s.options = normalizeOptions(o);
  saveSessions();
  applySessionProxy(s);

  if (s.options.private !== beforePrivate) {
    // Changement de partition (memoire <-> disque) : les vues vivantes de
    // cette session partent en veille ; le clic les rouvre dans la nouvelle
    // partition, avec un avertissement pour la navigation privee.
    for (const tab of tabs.values()) {
      if (tab.sessionId !== s.id || tab.kind !== 'web') continue;
      if (tab.view) {
        refreshNavState(tab);
        dropView(tab);
        tab.hibernated = true;
        tab.hibernatedUrl = tab.url || tab.hibernatedUrl;
        if (!tab.hibernatedUrl && tab.isNewTab) tab.hibernated = false;
      }
    }
    proxyFailStamps.delete(s.id);
  }
  syncState();
  return { ok: true, options: s.options };
}

/* ------------------------------------------------------------------ */
/* Sessions : duplication et suppression reelle                       */
/* ------------------------------------------------------------------ */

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
      const s = sessions.get(sessionId);
      const ses = session.fromPartition(s ? partitionFor(s) : ('persist:triade-' + sessionId));
      if (ses.cookies && typeof ses.cookies.flushStore === 'function') {
        ses.cookies.flushStore(() => resolve());
        setTimeout(resolve, 1500);
        return;
      }
    } catch (err) { /* secours */ }
    resolve();
  });
}

async function duplicateSessionAction(id) {
  const src = sessions.get(id);
  if (!src) return { ok: false, error: 'session inconnue' };
  if (src.options.private) return { ok: false, error: 'une session privee (memoire) ne se duplique pas : creez-la normalement' };

  const name = (src.name + ' (copie)').slice(0, 40);
  const created = {
    id: crypto.randomBytes(4).toString('hex'), name, color: src.color,
    options: defaultOptions()
  };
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
    if (t.kind === 'web' && t.sessionId === s.id) closeTab(t.id);
  }
  const ses = session.fromPartition(partitionFor(s));
  try { await ses.clearStorageData({}); } catch (err) { /* secours */ }
  sessions.delete(s.id);
  downloadHandled.delete(partitionFor(s));
  vaultStateCache.delete(s.id);
  vault.removeVault(s.id);
  try {
    fs.rmSync(partitionDir(s.id), { recursive: true, force: true, maxRetries: 3, retryDelay: 400 });
  } catch (err) { /* fichiers encore ouverts par Chromium */ }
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
  if (!t || t.kind !== 'web' || t.isNewTab || !t.url) return { ok: false, reason: 'no-page' };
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
  const ses = session.fromPartition(partitionFor(sessions.get(sessionId)));
  const { ok, fail } = await importers.applyCookies(ses, read.cookies);
  const appBound = read.appBound || 0;
  const parts = [];
  parts.push(ok + ' cookie' + (ok > 1 ? 's' : '') + ' importes');
  if (fail) parts.push(fail + ' en echec');
  if (appBound) parts.push(appBound + ' ignores (chiffrement renforce du navigateur : passez par un export cookies.txt)');
  if (read.note) parts.push('note : ' + read.note);
  return { ok: true, imported: ok, failed: fail, appBound, note: parts.join(' - ') };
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
  const ses = session.fromPartition(partitionFor(sessions.get(sessionId)));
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
/* Hibernation des onglets en arriere-plan (par session)               */
/* ------------------------------------------------------------------ */

function shouldHibernate(tab, now, delayMs) {
  if (tab.kind !== 'web' || !tab.view || tab.id === activeTabId || tab.loading) return false;
  const s = sessions.get(tab.sessionId);
  // Reglage global + reglage de la session : la session doit l'autoriser.
  if (!settings.hibernationEnabled) return false;
  if (s && s.options && s.options.hibernateEnabled === false) return false;
  return (now - tab.lastActiveAt > delayMs);
}

function startHibernationLoop() {
  if (hibernationTimer) clearInterval(hibernationTimer);
  hibernationTimer = setInterval(() => {
    const delayMs = Math.max(1, settings.hibernateAfterMin) * 60000;
    const now = Date.now();
    let changed = false;
    for (const tab of tabs.values()) {
      if (!shouldHibernate(tab, now, delayMs)) continue;
      refreshNavState(tab);
      dropView(tab);
      tab.hibernated = true;
      tab.hibernatedUrl = tab.url || tab.hibernatedUrl;
      changed = true;
    }
    if (changed) syncState();
  }, 20000);
}

/* ------------------------------------------------------------------ */
/* Coffre de mots de passe : remplissage dans l'onglet                 */
/* ------------------------------------------------------------------ */

function vaultFillAction(tabId, entryId) {
  const tab = tabs.get(tabId);
  if (!tab || tab.kind !== 'web' || !tab.view) return { ok: false, error: 'aucune page a remplir dans cet onglet' };
  const entry = vault.getDecrypted(tab.sessionId, entryId);
  if (!entry) return { ok: false, error: 'coffre verrouille ou entree inconnue' };
  vault.touch(tab.sessionId);
  const script =
    '(function(login, pass){' +
    '  var pws=[].slice.call(document.querySelectorAll("input[type=password]")).filter(function(el){return el.offsetParent!==null;});' +
    '  if(!pws.length) return {ok:false, why:"no-password-field"};' +
    '  var pw=pws[0]; var form=pw.closest("form"); var loginField=null;' +
    '  var cand=(form||document).querySelectorAll("input[type=text],input[type=email],input[type=tel],input:not([type])");' +
    '  for(var i=0;i<cand.length;i++){var el=cand[i]; if(el!==pw && el.offsetParent!==null){loginField=el;break;}}' +
    '  if(loginField){loginField.focus();loginField.value=login;loginField.dispatchEvent(new Event("input",{bubbles:true}));}' +
    '  pw.focus();pw.value=pass;pw.dispatchEvent(new Event("input",{bubbles:true}));' +
    '  return {ok:true};' +
    '})(' + JSON.stringify(String(entry.login || '')) + ',' + JSON.stringify(String(entry.password || '')) + ')';
  return tab.view.webContents.executeJavaScript(script, true)
    .then((res) => ({ ok: !!(res && res.ok), why: res && res.why }))
    .catch((err) => ({ ok: false, error: (err && err.message) || 'remplissage impossible' }));
}

function startVaultSweep() {
  if (vaultSweepTimer) clearInterval(vaultSweepTimer);
  vaultSweepTimer = setInterval(() => {
    const freshly = vault.sweepAutoLock();
    if (freshly.length) {
      refreshVaultStates();
      syncState();
    }
  }, 30000);
  if (vaultSweepTimer.unref) vaultSweepTimer.unref();
}

function startEmbedTitleLoop() {
  if (embedTitleTimer) clearInterval(embedTitleTimer);
  embedTitleTimer = setInterval(() => {
    if (!embed.available()) return;
    let changed = false;
    for (const info of embed.refreshTitles()) {
      const tab = tabs.get(info.tabId);
      if (tab && tab.kind === 'embed' && tab.embed && tab.title !== info.title) {
        tab.title = info.title;
        changed = true;
      }
    }
    if (changed) syncState();
  }, 2500);
  if (embedTitleTimer.unref) embedTitleTimer.unref();
}

/* ------------------------------------------------------------------ */
/* Synchronisation d'etat vers l'interface                             */
/* ------------------------------------------------------------------ */

function statePayload() {
  const proxies = proxylist.getList();
  const tabsArr = [...tabs.values()].map((t) => {
    const base = {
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
      lastError: t.lastError,
      kind: t.kind || 'web'
    };
    if (t.kind === 'embed') {
      const rec = t.embed ? embed.embeddedByTab(t.id) : null;
      base.embed = rec ? { title: rec.title, exe: rec.exe, tid: rec.tid } : null;
      base.embedRelaunch = t.embedRelaunch || null;
    }
    return base;
  });
  return {
    platform: process.platform,
    appVersion: app.getVersion(),
    appName: APP_NAME,
    activeTabId,
    settings: Object.assign({}, settings),
    sessions: [...sessions.values()].map((s) => ({ id: s.id, name: s.name, color: s.color, options: s.options })),
    vaultStates: Object.fromEntries([...sessions.keys()].map((id) => [id, vaultStateCache.get(id) || vault.state(id)])),
    bookmarks: [...bookmarks.values()].map((b) => ({ id: b.id, title: b.title, url: b.url, addedAt: b.addedAt })),
    proxies: { fetchedAt: proxies.fetchedAt, count: proxies.entries.length },
    embedAvailable: embed.available(),
    embedPickActive: embed.pickActive(),
    tabs: tabsArr
  };
}

function syncState() {
  if (mainWindow && !mainWindow.isDestroyed()) {
    try { mainWindow.webContents.send('state:sync', statePayload()); } catch (err) { /* secours */ }
  }
  scheduleTabsSave();
}

/* ------------------------------------------------------------------ */
/* IPC                                                                 */
/* ------------------------------------------------------------------ */

ipcMain.handle('state:get', () => {
  scannedSources = null;
  refreshVaultStates();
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

ipcMain.handle('session:options', (_e, payload) =>
  setSessionOptionsAction(payload && payload.id, payload && payload.patch));

ipcMain.handle('session:duplicate', (_e, payload) => duplicateSessionAction(payload && payload.id));

ipcMain.handle('session:clear', async (_e, payload) => {
  const s = sessions.get(payload && payload.id);
  if (s) {
    const ses = session.fromPartition(partitionFor(s));
    try { await ses.clearStorageData({}); } catch (err) { /* secours */ }
    try { await ses.clearCache(); } catch (err) { /* secours */ }
  }
  syncState();
  return true;
});

ipcMain.handle('session:delete', (_e, payload) => deleteSessionAction(payload && payload.id));

/* ---------------- Proxys libres ---------------- */

ipcMain.handle('proxies:get', (_e, payload) => {
  const list = proxylist.getList();
  const offset = (payload && Number(payload.offset)) || 0;
  const limit = Math.min(200, (payload && Number(payload.limit)) || 60);
  return {
    fetchedAt: list.fetchedAt,
    total: list.entries.length,
    entries: list.entries.slice(offset, offset + limit)
      .map((e) => ({ url: e.url, proto: e.proto, host: e.host, port: e.port, lastTest: e.lastTest || null }))
  };
});

ipcMain.handle('proxies:refresh', async () => {
  const res = await proxylist.refreshNow();
  syncState();
  return { ok: !!res.ok, count: res.count || 0, sources: res.sources || 0 };
});

ipcMain.handle('proxies:test', async (_e, payload) => {
  const urls = (payload && Array.isArray(payload.urls)) ? payload.urls : null;
  const res = await proxylist.testProxies(urls, 6);
  syncState();
  return res;
});

/* ---------------- Fenetres externes en onglets ---------------- */

ipcMain.handle('embed:windows', () => embed.listWindows());

ipcMain.handle('embed:embed', (_e, payload) => {
  if (!embed.available()) return { ok: false, error: 'integration disponible sous Windows uniquement' };
  const tid = payload && Number(payload.tid);
  if (!tid) return { ok: false, error: 'fenetre inconnue' };
  const t = makeEmbedPlaceholderTab(null, null);
  activeTabId = t.id;
  const res = embed.embedByTid(mainWindow, tid, { tabId: t.id });
  if (res.ok) {
    t.embed = { tid: res.tid };
    t.title = res.title || 'Fenetre integree';
    t.embedRelaunch = null;
    mainWindow.focus();
  } else {
    closeTab(t.id);
    return res;
  }
  layoutViews();
  syncState();
  return res;
});

ipcMain.handle('embed:launch', async (_e, payload) => {
  if (!embed.available()) return { ok: false, error: 'integration disponible sous Windows uniquement' };
  const filePath = payload && String(payload.path || '');
  if (!filePath) return { ok: false, error: 'chemin manquant' };
  let targetTab = null;
  if (payload.tabId && tabs.has(payload.tabId)) {
    targetTab = tabs.get(payload.tabId);
    if (targetTab.kind !== 'embed') targetTab = null;
  }
  if (!targetTab) {
    targetTab = makeEmbedPlaceholderTab(filePath, null);
    activeTabId = targetTab.id;
  } else {
    targetTab.embedRelaunch = filePath;
    targetTab.title = path.basename(filePath) + ' — lancement...';
  }
  layoutViews();
  syncState();
  const res = await embed.launchAndEmbed(mainWindow, filePath, { tabId: targetTab.id });
  if (res.ok) {
    targetTab.embed = { tid: res.tid };
    targetTab.title = res.title || path.basename(filePath);
    targetTab.embedRelaunch = filePath;
    mainWindow.focus();
  } else {
    targetTab.title = 'Echec d\'integration — ' + (res.error || '');
  }
  layoutViews();
  syncState();
  return res;
});

ipcMain.handle('embed:pick-start', () => {
  if (!embed.available()) return { ok: false, error: 'integration disponible sous Windows uniquement' };
  const res = embed.pickStart(mainWindow,
    (candidate) => {
      try { mainWindow.webContents.send('ui:embed-candidate', candidate); } catch (err) { /* secours */ }
    },
    (tid) => {
      const t = makeEmbedPlaceholderTab(null, null);
      activeTabId = t.id;
      const res2 = embed.embedByTid(mainWindow, tid, { tabId: t.id });
      if (res2.ok) {
        t.embed = { tid: res2.tid };
        t.title = res2.title || 'Fenetre integree';
        layoutViews();
        syncState();
      } else {
        closeTab(t.id);
      }
      try { mainWindow.webContents.send('ui:embed-candidate', { picked: res2.ok, title: res2.title || '' }); } catch (err) { /* secours */ }
      mainWindow.focus();
    },
    () => {
      try { mainWindow.webContents.send('ui:embed-candidate', null); } catch (err) { /* secours */ }
      syncState();
    });
  syncState();
  return res;
});

ipcMain.handle('embed:pick-cancel', () => { embed.pickStop(); syncState(); return { ok: true }; });

ipcMain.handle('embed:detach', (_e, payload) => {
  const tabId = payload && payload.tabId;
  const tab = tabs.get(tabId);
  if (!tab || tab.kind !== 'embed') return { ok: false, error: 'onglet inconnu' };
  closeTab(tabId); // fermer rend la fenetre a son independance
  return { ok: true };
});

/* ---------------- Coffre de mots de passe ---------------- */

function requireSession(sessionId) { return sessionId && sessions.has(sessionId) ? sessions.get(sessionId) : null; }

ipcMain.handle('vault:list', (_e, payload) => {
  const s = requireSession(payload && payload.sessionId);
  if (!s) return { ok: false, error: 'session inconnue' };
  vault.touch(s.id);
  const res = vault.listEntries(s.id, { withPasswords: false });
  refreshVaultStates();
  syncState();
  return res;
});

ipcMain.handle('vault:unlock', (_e, payload) => {
  const s = requireSession(payload && payload.sessionId);
  if (!s) return { ok: false, error: 'session inconnue' };
  const res = vault.unlock(s.id, payload && payload.password);
  refreshVaultStates();
  syncState();
  return res;
});

ipcMain.handle('vault:lock', (_e, payload) => {
  const s = requireSession(payload && payload.sessionId);
  if (!s) return { ok: false, error: 'session inconnue' };
  vault.lock(s.id);
  refreshVaultStates();
  syncState();
  return { ok: true };
});

ipcMain.handle('vault:set-lock', (_e, payload) => {
  const s = requireSession(payload && payload.sessionId);
  if (!s) return { ok: false, error: 'session inconnue' };
  const res = vault.setLock(s.id, payload && payload.patch);
  refreshVaultStates();
  syncState();
  return res;
});

ipcMain.handle('vault:upsert', (_e, payload) => {
  const s = requireSession(payload && payload.sessionId);
  if (!s) return { ok: false, error: 'session inconnue' };
  const res = vault.upsertEntry(s.id, payload && payload.entry);
  refreshVaultStates();
  return res;
});

ipcMain.handle('vault:delete', (_e, payload) => {
  const s = requireSession(payload && payload.sessionId);
  if (!s) return { ok: false, error: 'session inconnue' };
  const res = vault.deleteEntry(s.id, payload && payload.entryId);
  refreshVaultStates();
  return res;
});

ipcMain.handle('vault:copy', (_e, payload) => {
  const s = requireSession(payload && payload.sessionId);
  if (!s) return { ok: false, error: 'session inconnue' };
  const entry = vault.getDecrypted(s.id, payload && payload.entryId);
  if (!entry) return { ok: false, error: 'coffre verrouille ou entree inconnue' };
  const field = payload.field === 'login' ? 'login' : 'password';
  vault.touch(s.id);
  vault.copyForClipboard(entry[field] || '', 15000);
  return { ok: true, field };
});

ipcMain.handle('vault:reveal', (_e, payload) => {
  const s = requireSession(payload && payload.sessionId);
  if (!s) return { ok: false, error: 'session inconnue' };
  const entry = vault.getDecrypted(s.id, payload && payload.entryId);
  if (!entry) return { ok: false, error: 'coffre verrouille ou entree inconnue' };
  vault.touch(s.id);
  return { ok: true, password: String(entry.password || '') };
});

ipcMain.handle('vault:fill', (_e, payload) => vaultFillAction(payload && payload.tabId, payload && payload.entryId));

ipcMain.handle('vault:autolock', (_e, payload) => {
  const min = vault.setAutoLockMin(payload && payload.minutes);
  settings.vaultAutoLockMin = min;
  saveSettings();
  syncState();
  return { ok: true, minutes: min };
});

/* ---------------- Reglages et fenetre ---------------- */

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
  if (typeof patch.vaultAutoLockMin === 'number') {
    settings.vaultAutoLockMin = vault.setAutoLockMin(patch.vaultAutoLockMin);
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
        { label: 'A propos de Zeta', click: aboutAction },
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
    label: 'Session',
    submenu: [
      { label: 'Renommer la session de cet onglet', accelerator: 'CmdOrCtrl+Shift+R', click: () => { if (mainWindow) mainWindow.webContents.send('ui:open-session-menu'); } },
      { label: 'Parametres de la session...', click: () => { if (mainWindow) mainWindow.webContents.send('ui:open-session-settings'); } },
      { label: 'Coffre de mots de passe...', accelerator: 'CmdOrCtrl+Shift+P', click: () => { if (mainWindow) mainWindow.webContents.send('ui:open-vault'); } },
      { type: 'separator' },
      { label: 'Nouvelle session isolee', click: () => newSessionAction() }
    ]
  });

  const toolsMenu = {
    label: 'Outils',
    submenu: [
      { label: 'Importer depuis un autre navigateur...', click: () => { if (mainWindow) mainWindow.webContents.send('ui:open-import'); } },
      { label: 'Parametres', click: () => { if (mainWindow) mainWindow.webContents.send('ui:open-settings'); } }
    ]
  };
  if (process.platform === 'win32') {
    toolsMenu.submenu.push({ type: 'separator' });
    toolsMenu.submenu.push({ label: 'Integrer une fenetre d\'application en onglet', submenu: [
      { label: 'Lancer et integrer un programme...', click: () => { if (mainWindow) mainWindow.webContents.send('ui:embed-launch-dialog'); } },
      { label: 'Choisir une fenetre ouverte...', click: () => { if (mainWindow) mainWindow.webContents.send('ui:embed-pick-list'); } },
      { label: 'Capturer la fenetre au clic', click: () => { if (mainWindow) mainWindow.webContents.send('ui:embed-pick-start'); } }
    ] });
  }
  template.push(toolsMenu);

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
      submenu: [
        { label: 'A propos de Zeta', click: aboutAction },
        { label: 'Guide de Zeta (README)', click: () => { if (mainWindow) mainWindow.webContents.send('ui:open-help'); } }
      ]
    });
  }

  Menu.setApplicationMenu(Menu.buildFromTemplate(template));
}

/* ------------------------------------------------------------------ */
/* Fenetre principale                                                  */
/* ------------------------------------------------------------------ */

function createWindow() {
  const isMac = process.platform === 'darwin';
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
    title: 'Zeta',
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

  if (!applyTabsState(saved)) {
    const initial = makeTab(firstSessionId());
    activeTabId = initial.id;
  }
  layoutViews();

  // Mode test sans intervention humaine : ZETA_SMOKE=1 npm run smoke
  const smoke = process.env.ZETA_SMOKE || process.env.TRIADE_SMOKE;
  if (smoke === '1') {
    setTimeout(() => { console.log('ZETA_SMOKE_OK'); app.exit(0); }, 4000);
  } else if (smoke === '2') {
    runSelfTest().catch((err) => {
      console.error('ZETA_SMOKE2_FAIL: ' + ((err && err.message) || err));
      try { app.exit(1); } catch (e2) { process.exit(1); }
    });
  }
}

/* ------------------------------------------------------------------ */
/* Autotest interne (ZETA_SMOKE=2)                                     */
/* ------------------------------------------------------------------ */

async function runSelfTest() {
  const assert = require('assert');
  const steps = [];
  const NO_NET = 'https://127.0.0.1:9/';

  // 1. Regression v1.1.0 : un onglet vierge doit accepter la session choisie.
  const s2 = createSession('Autotest-2', true);
  const t = makeTab(null);
  activeTabId = t.id;
  navigateTab(t, NO_NET, s2.id);
  assert.strictEqual(t.sessionId, s2.id, 'onglet vierge => session choisie');
  assert.strictEqual(t.isNewTab, false, 'navigation effective');
  steps.push('navigate-change-session');

  // 2. Un onglet deja charge ne change PAS de session.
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
  const sesObj = session.fromPartition(partitionFor(s2));
  const applied = await importers.applyCookies(sesObj, parsed);
  assert.strictEqual(applied.ok, 1, 'ecriture cookie reussie');
  const stored = await sesObj.cookies.get({ name: 'tok' });
  assert.strictEqual(stored.length, 1, 'cookie relu depuis la partition');
  assert.strictEqual(stored[0].value, 'v1', 'valeur coherente');
  steps.push('cookies-parse-apply-readback');

  // 6. Duplication de session (non privee).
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

  // 8. v2.0 : options par session — normalisation, partitions, veille.
  const opts = normalizeOptions({ hibernateEnabled: 'x', private: 1, proxy: { mode: 'tor', torPort: 'abc', freeProxy: 'http://1.2.3.4:8080', autoRotate: true } });
  assert.strictEqual(opts.hibernateEnabled, true, 'hibernateEnabled mal typo => defaut');
  assert.strictEqual(opts.private, false, 'private non booleen => false');
  assert.strictEqual(opts.proxy.mode, 'tor', 'mode tor conserve');
  assert.strictEqual(opts.proxy.torPort, 9050, 'torPort invalide => defaut 9050');
  assert.strictEqual(opts.proxy.freeProxy, 'http://1.2.3.4:8080', 'proxy libre valide conserve');
  assert.strictEqual(opts.proxy.autoRotate, true, 'autoRotate conserve');
  const badOpts = normalizeOptions({ proxy: { mode: 'pas-un-mode', freeProxy: 'ftp://x' } });
  assert.strictEqual(badOpts.proxy.mode, 'none', 'mode inconnu => none');
  assert.strictEqual(badOpts.proxy.freeProxy, '', 'proxy libre invalide rejete');
  const sPriv = { id: 'abcd', name: 'X', color: '#fff', options: normalizeOptions({ private: true }) };
  assert.strictEqual(partitionFor(sPriv), 'triade-abcd', 'session privee => partition en memoire');
  assert.strictEqual(partitionFor(s2), 'persist:triade-' + s2.id, 'session normale => partition persistante');
  // la veille respecte le reglage de la session
  const tIdle = makeTab(s2.id);
  tIdle.lastActiveAt = Date.now() - 999999999;
  // simulacre de vue : assez vivant pour layoutViews, sans vrai renderer
  tIdle.view = { setVisible() {}, setBounds() {}, webContents: null };
  settings.hibernationEnabled = true;
  assert.strictEqual(shouldHibernate(tIdle, Date.now(), 1000), true, 'veille quand la session l\'autorise');
  const res2 = setSessionOptionsAction(s2.id, { hibernateEnabled: false });
  assert.ok(res2.ok && res2.options.hibernateEnabled === false, 'option veille desactivee');
  assert.strictEqual(shouldHibernate(tIdle, Date.now(), 1000), false, 'pas de veille quand la session refuse');
  setSessionOptionsAction(s2.id, { hibernateEnabled: true });
  steps.push('session-options-normalize-partition-hibernate');

  // 9. v2.0 : bascule privee => les vues de la session partent en veille.
  const tPriv = makeTab(s2.id);
  activeTabId = tPriv.id;
  navigateTab(tPriv, NO_NET, s2.id);
  assert.ok(tPriv.view, 'vue creee pour la navigation');
  const flip = setSessionOptionsAction(s2.id, { private: true });
  assert.ok(flip.ok && flip.options.private === true, 'bascule privee acceptee');
  assert.strictEqual(tPriv.view, null, 'vue detruite au passage en prive');
  assert.strictEqual(tPriv.hibernated, true, 'onglet passe en veille');
  assert.strictEqual(partitionFor(sessions.get(s2.id)), 'triade-' + s2.id, 'partition en memoire activee');
  setSessionOptionsAction(s2.id, { private: false });
  steps.push('session-private-toggle-recreate');

  // 10. v2.0 : coffre de mots de passe — aller-retour chiffre complet.
  const sV = 'vaulttest-' + crypto.randomBytes(3).toString('hex');
  sessions.set(sV, { id: sV, name: 'VaultTest', color: '#fff', options: defaultOptions() });
  vault.upsertEntry(sV, { title: 'Banque', url: 'https://banque.fr', login: 'user', password: 's3cret' });
  let lst = vault.listEntries(sV, { withPasswords: false });
  assert.ok(lst.ok && lst.entries.length === 1, 'entree ajoutee');
  assert.strictEqual(lst.entries[0].password, '', 'mot de passe masque a l\'UI');
  assert.strictEqual(lst.entries[0].hasPassword, true, 'presence de mot de passe signalee');
  const setL = vault.setLock(sV, { newPassword: 'motdepasse1' });
  assert.ok(setL.ok && setL.locked, 'coffre verrouille par mot de passe');
  // la session reste ouverte (cle en memoire), le verrouillage manuel referme :
  assert.strictEqual(vault.state(sV).unlocked, true, 'cle en memoire apres definition');
  vault.lock(sV);
  assert.strictEqual(vault.state(sV).unlocked, false, 'verrouille apres verrouillage manuel');
  const badU = vault.unlock(sV, 'faux');
  assert.ok(!badU.ok, 'mauvais mot de passe refuse');
  const goodU = vault.unlock(sV, 'motdepasse1');
  assert.ok(goodU.ok, 'bon mot de passe accepte');
  const dec = vault.getDecrypted(sV, vault.listEntries(sV, {}).entries[0].id);
  assert.strictEqual(dec.password, 's3cret', 'dechiffrement exact apres unlock');
  const rmLock = vault.setLock(sV, { remove: true });
  assert.ok(rmLock.ok && !rmLock.locked, 'verrou retire');
  vault.removeVault(sV);
  sessions.delete(sV);
  assert.strictEqual(vault.state(sV).exists, false, 'coffre supprime avec la session');
  steps.push('vault-roundtrip-encrypt-lock-unlock');

  // 11. v2.0 : analyseurs de la liste de proxys (sans reseau).
  const parsedHttp = proxylist.parseLines('1.2.3.4:8080\n5.6.7.8:3128\nbogus\n', 'http');
  assert.strictEqual(parsedHttp.length, 2, 'lignes ip:port reconnues');
  const parsedScheme = proxylist.parseLines('socks5://9.9.9.9:1080\nhttp://8.8.8.8:80\n1.1.1.1:9\n', 'http');
  assert.strictEqual(parsedScheme.length, 3, 'formats scheme:// et nu reconnus');
  assert.strictEqual(parsedScheme[0].proto, 'socks5', 'proto scheme conserve');
  const dd = proxylist.dedupe([...parsedHttp, ...parsedHttp]);
  assert.strictEqual(dd.length, 2, 'dedoublonnage par url');
  const il = proxylist.interleave([['a'], ['b', 'c']]);
  assert.deepStrictEqual(il, ['a', 'b', 'c'], 'entrelacement des sources');
  steps.push('proxylist-parsers');

  // 12. v2.0 : gardes du module d'integration (hors Windows).
  if (process.platform !== 'win32') {
    assert.strictEqual(embed.available(), false, 'embed indisponible hors Windows');
    const lw = embed.listWindows();
    assert.strictEqual(lw.ok, false, 'listWindows refuse proprement');
    assert.strictEqual(embed.detachAll().ok, true, 'detachAll reussi meme sans fenetres');
    const le = embed.embedByTid(null, 123, {});
    assert.strictEqual(le.ok, false, 'embed refuse proprement');
    steps.push('embed-guards-nonwin32');
  }

  // 13. Nettoyage.
  closeTab(t.id);
  for (const id of [s2.id, s3.id]) if (sessions.has(id)) await deleteSessionAction(id);
  removeBookmarkAction(bookmarkByUrl('https://chat.z.ai/').id);
  removeBookmarkAction(bookmarkByUrl('https://drive.google.com/').id);

  // 14. v1.2.0 : persistance de la session de travail (onglets + fenetre).
  const s9 = createSession('Autotest-9', true);
  const t9 = makeTab(s9.id);
  activeTabId = t9.id;
  navigateTab(t9, NO_NET + 'persist', s9.id);
  saveTabsState();
  const saved = readTabsState();
  assert.ok(saved && Array.isArray(saved.tabs), 'etat onglets sauvegarde sur disque');
  assert.ok(saved.tabs.some((st) => st.kind !== 'embed' && st.sessionId === s9.id && st.url === NO_NET + 'persist' && st.active === true),
    'onglet actif marque dans l\'etat sauvegarde');
  assert.ok(saved.window && Number.isFinite(saved.window.width), 'bornes fenetre sauvegardees');
  const restoredCount = applyTabsState({
    tabs: [
      { sessionId: s9.id, url: NO_NET + 'persist', active: true },
      { sessionId: s9.id, url: NO_NET + 'veille' },
      { kind: 'embed', relaunch: 'C:\\outils\\cmd.exe', title: 'Invite de commandes', active: false }
    ]
  });
  assert.strictEqual(restoredCount, 3, 'onglets web + embed restaures');
  const activeRestored = tabs.get(activeTabId);
  assert.strictEqual(activeRestored.hibernated, false, 'onglet actif sorti de veille');
  assert.strictEqual(activeRestored.url, NO_NET + 'persist', 'url de l\'onglet actif restauree');
  const embedPlaceholder = [...tabs.values()].find((x) => x.kind === 'embed');
  assert.ok(embedPlaceholder && embedPlaceholder.embedRelaunch === 'C:\\outils\\cmd.exe',
    'onglet d\'application restaure avec son chemin de relance');
  assert.ok(!embedPlaceholder.embed, 'pas de fenetre integree apres restauration (a relancer)');
  for (const id of [...tabs.keys()]) {
    const x = tabs.get(id);
    if (x && x.sessionId === s9.id) closeTab(id);
  }
  await deleteSessionAction(s9.id);
  steps.push('tabs-state-persist-restore-embed');

  console.log('ZETA_SMOKE2_OK ' + steps.join(' | '));
  app.exit(0);
}

/* ------------------------------------------------------------------ */
/* Cycle de vie                                                        */
/* ------------------------------------------------------------------ */

migrateFromTriade();
vault.init(() => app.getPath('userData'));
proxylist.init(() => app.getPath('userData'));
loadSettings();
loadBookmarks();

app.whenReady().then(() => {
  loadSessions();
  applyAllProxies();
  refreshVaultStates();
  buildMenu();
  createWindow();
  startHibernationLoop();
  startVaultSweep();
  startEmbedTitleLoop();
  // Liste de proxys libres : chargement de fond + rafraichissement periodique.
  proxylist.startBackgroundLoop(() => syncState());
  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

// Les fenetres integrees redeviennent independantes avant de quitter.
app.on('before-quit', () => {
  try { embed.detachAll(); } catch (err) { /* secours */ }
  try { embed.pickStop(); } catch (err) { /* secours */ }
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
