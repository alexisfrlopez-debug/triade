'use strict';

/*
 * Zeta - preload
 * Expose une API sure au processus de rendu (contextBridge).
 * Aucune capacite Node n'est donnee aux pages web : les onglets web
 * ne chargent jamais ce preload (seule l'interface locale le fait).
 */

const { contextBridge, ipcRenderer, webUtils } = require('electron');

contextBridge.exposeInMainWorld('zeta', {
  get: () => ipcRenderer.invoke('state:get'),

  onState: (callback) => {
    const listener = (_event, state) => callback(state);
    ipcRenderer.on('state:sync', listener);
    return () => ipcRenderer.removeListener('state:sync', listener);
  },

  /* Chemin reel d'un fichier lache (File.path n'existe plus depuis Electron 32) */
  pathForFile: (file) => {
    try { return webUtils.getPathForFile(file); } catch (err) { return ''; }
  },

  /* ---------------- Notifications main -> UI ---------------- */

  onFocusAddress: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:focus-address', listener);
    return () => ipcRenderer.removeListener('ui:focus-address', listener);
  },
  onOpenImport: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:open-import', listener);
    return () => ipcRenderer.removeListener('ui:open-import', listener);
  },
  onOpenSettings: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:open-settings', listener);
    return () => ipcRenderer.removeListener('ui:open-settings', listener);
  },
  onOpenHelp: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:open-help', listener);
    return () => ipcRenderer.removeListener('ui:open-help', listener);
  },
  onOpenSessionMenu: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:open-session-menu', listener);
    return () => ipcRenderer.removeListener('ui:open-session-menu', listener);
  },
  onOpenSessionSettings: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:open-session-settings', listener);
    return () => ipcRenderer.removeListener('ui:open-session-settings', listener);
  },
  onOpenVault: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:open-vault', listener);
    return () => ipcRenderer.removeListener('ui:open-vault', listener);
  },
  onEmbedCandidate: (callback) => {
    const listener = (_event, candidate) => callback(candidate);
    ipcRenderer.on('ui:embed-candidate', listener);
    return () => ipcRenderer.removeListener('ui:embed-candidate', listener);
  },
  onEmbedLaunchDialog: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:embed-launch-dialog', listener);
    return () => ipcRenderer.removeListener('ui:embed-launch-dialog', listener);
  },
  onEmbedPickList: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:embed-pick-list', listener);
    return () => ipcRenderer.removeListener('ui:embed-pick-list', listener);
  },
  onEmbedPickStart: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:embed-pick-start', listener);
    return () => ipcRenderer.removeListener('ui:embed-pick-start', listener);
  },

  /* ---------------- Onglets et sessions ---------------- */

  newTab: (sessionId) => ipcRenderer.invoke('tab:new', { sessionId }),
  closeTab: (tabId) => ipcRenderer.invoke('tab:close', { tabId }),
  activateTab: (tabId) => ipcRenderer.invoke('tab:activate', { tabId }),
  navigate: (tabId, url, sessionId) => ipcRenderer.invoke('tab:navigate', { tabId, url, sessionId }),
  tabAction: (tabId, action) => ipcRenderer.invoke('tab:action', { tabId, action }),
  openInBestTab: (url) => ipcRenderer.invoke('tab:open', { url }),

  newSession: (name) => ipcRenderer.invoke('session:new', { name }),
  renameSession: (id, name) => ipcRenderer.invoke('session:rename', { id, name }),
  sessionOptions: (id, patch) => ipcRenderer.invoke('session:options', { id, patch }),
  duplicateSession: (id) => ipcRenderer.invoke('session:duplicate', { id }),
  clearSession: (id) => ipcRenderer.invoke('session:clear', { id }),
  deleteSession: (id) => ipcRenderer.invoke('session:delete', { id }),

  /* ---------------- Favoris et import ---------------- */

  addBookmarkCurrent: () => ipcRenderer.invoke('bookmarks:add-current'),
  addBookmark: (title, url) => ipcRenderer.invoke('bookmarks:add', { title, url }),
  removeBookmark: (id) => ipcRenderer.invoke('bookmarks:remove', { id }),
  toggleBookmarksBar: () => ipcRenderer.invoke('bookmarks:toggle-bar'),

  importSources: () => ipcRenderer.invoke('import:sources'),
  importCookies: (sessionId, sourceId) => ipcRenderer.invoke('import:cookies', { sessionId, sourceId }),
  importCookiesFile: (sessionId) => ipcRenderer.invoke('import:cookies-file', { sessionId }),
  importBookmarks: (sourceId) => ipcRenderer.invoke('import:bookmarks', { sourceId }),

  /* ---------------- Proxys libres ---------------- */

  proxiesGet: (offset, limit) => ipcRenderer.invoke('proxies:get', { offset, limit }),
  proxiesRefresh: () => ipcRenderer.invoke('proxies:refresh'),
  proxiesTest: (urls) => ipcRenderer.invoke('proxies:test', { urls }),

  /* ---------------- Fenetres externes en onglets ---------------- */

  embedWindows: () => ipcRenderer.invoke('embed:windows'),
  embedAttach: (tid) => ipcRenderer.invoke('embed:embed', { tid }),
  embedLaunch: (filePath, tabId) => ipcRenderer.invoke('embed:launch', { path: filePath, tabId }),
  embedPickStart: () => ipcRenderer.invoke('embed:pick-start'),
  embedPickCancel: () => ipcRenderer.invoke('embed:pick-cancel'),
  embedDetach: (tabId) => ipcRenderer.invoke('embed:detach', { tabId }),

  /* ---------------- Coffre de mots de passe ---------------- */

  vaultList: (sessionId) => ipcRenderer.invoke('vault:list', { sessionId }),
  vaultUnlock: (sessionId, password) => ipcRenderer.invoke('vault:unlock', { sessionId, password }),
  vaultLock: (sessionId) => ipcRenderer.invoke('vault:lock', { sessionId }),
  vaultSetLock: (sessionId, patch) => ipcRenderer.invoke('vault:set-lock', { sessionId, patch }),
  vaultUpsert: (sessionId, entry) => ipcRenderer.invoke('vault:upsert', { sessionId, entry }),
  vaultDelete: (sessionId, entryId) => ipcRenderer.invoke('vault:delete', { sessionId, entryId }),
  vaultCopy: (sessionId, entryId, field) => ipcRenderer.invoke('vault:copy', { sessionId, entryId, field }),
  vaultReveal: (sessionId, entryId) => ipcRenderer.invoke('vault:reveal', { sessionId, entryId }),
  vaultFill: (tabId, entryId) => ipcRenderer.invoke('vault:fill', { tabId, entryId }),
  vaultAutolock: (minutes) => ipcRenderer.invoke('vault:autolock', { minutes }),

  /* ---------------- Reglages, fenetre, devtools ---------------- */

  setSettings: (patch) => ipcRenderer.invoke('settings:set', patch || {}),
  windowControl: (action) => ipcRenderer.invoke('window:control', { action }),
  devTools: () => ipcRenderer.invoke('app:devtools')
});
