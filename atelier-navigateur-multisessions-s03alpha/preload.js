'use strict';

/*
 * Triade Browser - preload
 * Expose une API sure au processus de rendu (contextBridge).
 * Aucune capacite Node n'est donnee aux pages web : les onglets web
 * ne chargent jamais ce preload (seule l'interface locale le fait).
 */

const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('triade', {
  get: () => ipcRenderer.invoke('state:get'),

  onState: (callback) => {
    const listener = (_event, state) => callback(state);
    ipcRenderer.on('state:sync', listener);
    return () => ipcRenderer.removeListener('state:sync', listener);
  },

  onFocusAddress: (callback) => {
    const listener = () => callback();
    ipcRenderer.on('ui:focus-address', listener);
    return () => ipcRenderer.removeListener('ui:focus-address', listener);
  },

  newTab: (sessionId) => ipcRenderer.invoke('tab:new', { sessionId }),
  closeTab: (tabId) => ipcRenderer.invoke('tab:close', { tabId }),
  activateTab: (tabId) => ipcRenderer.invoke('tab:activate', { tabId }),
  navigate: (tabId, url, sessionId) => ipcRenderer.invoke('tab:navigate', { tabId, url, sessionId }),
  tabAction: (tabId, action) => ipcRenderer.invoke('tab:action', { tabId, action }),

  newSession: (name) => ipcRenderer.invoke('session:new', { name }),
  renameSession: (id, name) => ipcRenderer.invoke('session:rename', { id, name }),
  clearSession: (id) => ipcRenderer.invoke('session:clear', { id }),
  deleteSession: (id) => ipcRenderer.invoke('session:delete', { id }),

  setSettings: (patch) => ipcRenderer.invoke('settings:set', patch || {}),
  windowControl: (action) => ipcRenderer.invoke('window:control', { action }),
  devTools: () => ipcRenderer.invoke('app:devtools')
});
