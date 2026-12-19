'use strict';

/*
 * Zeta - embed.js : fenetres d'applications externes integrees en onglets.
 *
 * Mecanisme Win32 (par koffi, FFI sans compilation) :
 *   SetParent(fenetre, notre fenetre) + retrait des styles de cadre ->
 *   la fenetre devient une vraie fenetre enfant, positionnee exactement
 *   dans la zone de contenu de l'onglet actif.
 *
 * Trois facons d'integrer :
 *   1. glisser-deposer un .exe / .lnk / .bat / .cmd sur la barre d'onglets ;
 *   2. choisir une fenetre ouverte dans la liste (EnumWindows) ;
 *   3. mode « capturer au clic » : viser une fenetre, cliquer, elle entre.
 *
 * Identite des fenetres : l'id du thread d'interface (tid) sert de cle
 * numerique propre (les pointeurs koffi ne traversent pas l'IPC).
 *
 * LIMITES HONNETES : certaines applications (UWP / Windows Store, dont
 * certaines installations de WhatsApp) hebergent leurs fenetres dans
 * ApplicationFrameHost et refusent ou cassent le SetParent ; une fenetre
 * integree detachee au prochain demarrage (l'onglet note le programme
 * d'origine et propose de le relancer).
 *
 * Hors Windows : available = false, toutes les fonctions rendent { ok:false }.
 */

const WIN32 = (process.platform === 'win32');

const C = {
  GWL_STYLE: -16,
  GWL_EXSTYLE: -20,
  WS_POPUP: 0x80000000,
  WS_CHILD: 0x40000000,
  WS_CAPTION: 0x00C00000,
  WS_THICKFRAME: 0x00040000,
  WS_MINIMIZEBOX: 0x00020000,
  WS_MAXIMIZEBOX: 0x00010000,
  WS_SYSMENU: 0x00080000,
  SWP_NOZORDER: 0x0004,
  SWP_NOACTIVATE: 0x0010,
  SWP_FRAMECHANGED: 0x0020,
  SWP_SHOWWINDOW: 0x0040,
  SW_HIDE: 0,
  SW_SHOWNOACTIVATE: 4,
  SW_SHOWNORMAL: 1,
  GA_ROOT: 2,
  VK_LBUTTON: 0x01,
  VK_ESCAPE: 0x1B,
  PROCESS_QUERY_LIMITED_INFORMATION: 0x1000,
  HIGHBIT: 0x8000
};

let koffi = null;
let user32 = null;
let kernel32 = null;
let libError = null;
let enumCbHandle = null;

/* tid -> { handle, pid, title, exe } — registre rafraichi a chaque enumeration */
const registry = new Map();
/* tid -> { tabId, pid, exe, title, launchedPath, savedStyle, savedExStyle, savedRect, savedParent } */
const embedded = new Map();

function loadLibs() {
  if (koffi || libError) return !!koffi;
  try {
    koffi = require('koffi');
    user32 = koffi.load('user32.dll');
    kernel32 = koffi.load('kernel32.dll');
    declareFunctions();
    return true;
  } catch (err) {
    libError = (err && err.message) || String(err);
    return false;
  }
}

let fns = null;

function declareFunctions() {
  const EnumWindowsProc = koffi.proto('int32_t EnumWindowsProc(void *hwnd, void *lparam)');
  enumCbHandle = koffi.register((hwnd) => {
    try { collectWindow(hwnd); } catch (err) { /* ne jamais casser l'enum */ }
    return 1;
  }, koffi.pointer(EnumWindowsProc));

  const POINT = koffi.struct('POINT', { x: 'long', y: 'long' });
  const RECT = koffi.struct('RECT', { left: 'long', top: 'long', right: 'long', bottom: 'long' });

  fns = {
    EnumWindows: user32.func('EnumWindows', 'int32_t', ['void *cb', 'void *']),
    GetWindowTextW: user32.func('GetWindowTextW', 'int32_t', ['void *', 'void *', 'int32_t']),
    GetWindowTextLengthW: user32.func('GetWindowTextLengthW', 'int32_t', ['void *']),
    IsWindowVisible: user32.func('IsWindowVisible', 'int32_t', ['void *']),
    GetWindowThreadProcessId: user32.func('GetWindowThreadProcessId', 'int32_t', ['void *', 'void *']),
    SetParent: user32.func('SetParent', 'void *', ['void *', 'void *']),
    GetWindowLongPtrW: user32.func('GetWindowLongPtrW', 'int64_t', ['void *', 'int32_t']),
    SetWindowLongPtrW: user32.func('SetWindowLongPtrW', 'int64_t', ['void *', 'int32_t', 'int64_t']),
    SetWindowPos: user32.func('SetWindowPos', 'int32_t', ['void *', 'void *', 'int32_t', 'int32_t', 'int32_t', 'int32_t', 'uint32_t']),
    ShowWindow: user32.func('ShowWindow', 'int32_t', ['void *', 'int32_t']),
    GetCursorPos: user32.func('GetCursorPos', 'int32_t', ['_Out_ POINT *pt']),
    WindowFromPoint: user32.func('WindowFromPoint', 'void *', [POINT]),
    GetAncestor: user32.func('GetAncestor', 'void *', ['void *', 'uint32_t']),
    GetAsyncKeyState: user32.func('GetAsyncKeyState', 'int16_t', ['int32_t']),
    GetWindowRect: user32.func('GetWindowRect', 'int32_t', ['void *', '_Out_ RECT *rc']),
    SetForegroundWindow: user32.func('SetForegroundWindow', 'int32_t', ['void *']),
    OpenProcess: kernel32.func('OpenProcess', 'void *', ['uint32_t', 'int32_t', 'uint32_t']),
    QueryFullProcessImageNameW: kernel32.func('QueryFullProcessImageNameW', 'int32_t', ['void *', 'uint32_t', 'void *', 'void *']),
    CloseHandle: kernel32.func('CloseHandle', 'int32_t', ['void *'])
  };
}

function available() {
  return WIN32 && loadLibs();
}

function windowTitle(hwnd) {
  const len = fns.GetWindowTextLengthW(hwnd);
  if (len <= 0) return '';
  const buf = Buffer.alloc((len + 1) * 2);
  fns.GetWindowTextW(hwnd, buf, len + 1);
  return buf.toString('utf16le').replace(/\0.*$/s, '');
}

function windowPid(hwnd) {
  const buf = Buffer.alloc(4);
  fns.GetWindowThreadProcessId(hwnd, buf);
  return buf.readUInt32LE(0);
}

function windowThread(hwnd) {
  const buf = Buffer.alloc(4);
  const tid = fns.GetWindowThreadProcessId(hwnd, buf);
  return { tid, pid: buf.readUInt32LE(0) };
}

function processExe(pid) {
  if (!pid) return '';
  const h = fns.OpenProcess(C.PROCESS_QUERY_LIMITED_INFORMATION, 0, pid);
  if (!h) return '';
  try {
    const buf = Buffer.alloc(2048);
    const sizeBuf = Buffer.alloc(4);
    sizeBuf.writeUInt32LE(1024, 0);
    const ok = fns.QueryFullProcessImageNameW(h, 0, buf, sizeBuf);
    if (!ok) return '';
    const n = sizeBuf.readUInt32LE(0);
    return buf.toString('utf16le', 0, n * 2).replace(/\0.*$/s, '');
  } finally {
    fns.CloseHandle(h);
  }
}

let collectSeen = null;

function collectWindow(hwnd) {
  if (!collectSeen) return;
  if (!fns.IsWindowVisible(hwnd)) return;
  const { tid, pid } = windowThread(hwnd);
  if (pid === process.pid) return; // nos propres fenetres (UI Electron)
  const title = windowTitle(hwnd);
  if (!title) return;
  collectSeen.push({ handle: hwnd, tid, pid, title });
}

function enumerate() {
  if (!available()) return [];
  collectSeen = [];
  fns.EnumWindows(enumCbHandle, null);
  const list = collectSeen;
  collectSeen = null;
  registry.clear();
  for (const w of list) {
    registry.set(w.tid, w);
  }
  return list;
}

/* ---------------- API publiques ---------------- */

function listWindows() {
  if (!available()) return { ok: false, error: 'integration disponible sous Windows uniquement' };
  const list = enumerate()
    .map((w) => ({ tid: w.tid, pid: w.pid, title: w.title, exe: processExe(w.pid) }))
    .sort((a, b) => a.title.localeCompare(b.title));
  return { ok: true, windows: list };
}

function mainWindowHandleOf(win) {
  const buf = win.getNativeWindowHandle();
  // Buffer -> pointeur koffi : les 8 octets du Buffer contiennent le HWND.
  return koffi.decode(buf, 0, 'void *');
}

function embedByTid(win, tid, info) {
  if (!available()) return { ok: false, error: 'integration disponible sous Windows uniquement' };
  const w = registry.get(Number(tid));
  if (!w) return { ok: false, error: 'fenetre introuvable (rafraichissez la liste)' };
  if (embedded.has(w.tid)) return { ok: false, error: 'cette fenetre est deja integree' };
  try {
    const hwnd = w.handle;
    const savedStyle = fns.GetWindowLongPtrW(hwnd, C.GWL_STYLE);
    const savedExStyle = fns.GetWindowLongPtrW(hwnd, C.GWL_EXSTYLE);
    const rc = {};
    fns.GetWindowRect(hwnd, rc);
    const savedRect = { x: rc.left, y: rc.top, w: rc.right - rc.left, h: rc.bottom - rc.top };
    const mainHwnd = mainWindowHandleOf(win);
    const savedParent = fns.SetParent(hwnd, mainHwnd);
    let style = savedStyle;
    style &= ~C.WS_POPUP;                 // eslint-disable-line no-bitwise
    style |= C.WS_CHILD;                  // eslint-disable-line no-bitwise
    style &= ~(C.WS_CAPTION | C.WS_THICKFRAME | C.WS_MINIMIZEBOX | C.WS_MAXIMIZEBOX | C.WS_SYSMENU); // eslint-disable-line no-bitwise
    fns.SetWindowLongPtrW(hwnd, C.GWL_STYLE, style);
    fns.SetWindowPos(hwnd, null, 0, 0, 400, 300, C.SWP_NOZORDER | C.SWP_NOACTIVATE | C.SWP_FRAMECHANGED);
    fns.ShowWindow(hwnd, C.SW_SHOWNOACTIVATE);
    const rec = {
      tid: w.tid, handle: hwnd, tabId: info && info.tabId,
      pid: w.pid, exe: processExe(w.pid), title: w.title,
      launchedPath: (info && info.launchedPath) || null,
      savedStyle, savedExStyle, savedRect,
      savedParent: savedParent || null
    };
    embedded.set(w.tid, rec);
    return { ok: true, tid: w.tid, title: w.title, exe: rec.exe, pid: w.pid };
  } catch (err) {
    return { ok: false, error: (err && err.message) || 'erreur SetParent' };
  }
}

/** Rect est exprime en coordonnees CLIENT de la fenetre Zeta. */
function layout(win, visibleTid, rect) {
  if (!available()) return;
  for (const rec of embedded.values()) {
    try {
      if (rec.tid === visibleTid) {
        fns.SetWindowPos(rec.handle, null, Math.round(rect.x), Math.round(rect.y),
          Math.round(rect.w), Math.round(rect.h), C.SWP_NOZORDER | C.SWP_NOACTIVATE);
        if (rect.w > 0 && rect.h > 0) fns.ShowWindow(rec.handle, C.SW_SHOWNOACTIVATE);
      } else {
        fns.ShowWindow(rec.handle, C.SW_HIDE);
      }
    } catch (err) { /* fenetre disparue entre-temps */ }
  }
}

function detachByTid(tid, opts) {
  if (!available()) return { ok: true, detached: 0 };
  const rec = embedded.get(Number(tid));
  if (!rec) return { ok: true, detached: 0 };
  embedded.delete(rec.tid);
  try {
    fns.SetWindowLongPtrW(rec.handle, C.GWL_STYLE, rec.savedStyle);
    fns.SetWindowLongPtrW(rec.handle, C.GWL_EXSTYLE, rec.savedExStyle);
    const parent = rec.savedParent && rec.savedParent !== '0' ? rec.savedParent : null;
    try { fns.SetParent(rec.handle, parent); } catch (err) { /* fenetre fermee */ }
    fns.SetWindowPos(rec.handle, null, rec.savedRect.x, Math.max(0, rec.savedRect.y),
      Math.max(200, rec.savedRect.w), Math.max(120, rec.savedRect.h),
      C.SWP_NOZORDER | C.SWP_NOACTIVATE | C.SWP_SHOWWINDOW);
  } catch (err) { /* fenetre deja detruite : rien a restaurer */ }
  if (opts && opts.killPid && rec.pid && rec.pid !== process.pid) {
    try { process.kill(rec.pid); } catch (err) { /* deja parti */ }
  }
  return { ok: true, detached: 1 };
}

function detachAll() {
  let n = 0;
  for (const tid of [...embedded.keys()]) {
    detachByTid(tid);
    n += 1;
  }
  return { ok: true, detached: n };
}

function embeddedList() {
  const out = [];
  for (const rec of embedded.values()) {
    out.push({ tid: rec.tid, tabId: rec.tabId, pid: rec.pid, exe: rec.exe, title: rec.title, launchedPath: rec.launchedPath });
  }
  return out;
}

function embeddedByTab(tabId) {
  for (const rec of embedded.values()) if (rec.tabId === tabId) return rec;
  return null;
}

function detachByTab(tabId) {
  const rec = embeddedByTab(tabId);
  if (rec) return detachByTid(rec.tid);
  return { ok: true, detached: 0 };
}

function refreshTitles() {
  const out = [];
  for (const rec of embedded.values()) {
    try {
      const t = windowTitle(rec.handle);
      if (t && t !== rec.title) rec.title = t;
      out.push({ tid: rec.tid, tabId: rec.tabId, title: rec.title });
    } catch (err) { /* fenetre fermee */ }
  }
  return out;
}

/* ---------------- Mode « capturer au clic » ---------------- */

let pickTimer = null;
let prevLButton = false;
let pickCallbacks = null;

function pickStart(win, onCandidate, onPicked, onCancel) {
  if (!available()) return { ok: false, error: 'integration disponible sous Windows uniquement' };
  pickStop();
  prevLButton = false;
  pickCallbacks = { onCandidate, onPicked, onCancel };
  pickTimer = setInterval(() => {
    try {
      const pt = {};
      fns.GetCursorPos(pt);
      let hwnd = fns.WindowFromPoint({ x: pt.x, y: pt.y });
      if (!hwnd) return;
      hwnd = fns.GetAncestor(hwnd, C.GA_ROOT) || hwnd;
      const { tid, pid } = windowThread(hwnd);
      if (pid === process.pid) {
        if (pickCallbacks && pickCallbacks.onCandidate) pickCallbacks.onCandidate(null);
      } else if (pickCallbacks && pickCallbacks.onCandidate) {
        pickCallbacks.onCandidate({ tid, pid, title: windowTitle(hwnd), exe: processExe(pid) });
      }
      const esc = fns.GetAsyncKeyState(C.VK_ESCAPE) & C.HIGHBIT;
      if (esc) { pickStop(); if (pickCallbacks && pickCallbacks.onCancel) pickCallbacks.onCancel(); return; }
      const down = !!(fns.GetAsyncKeyState(C.VK_LBUTTON) & C.HIGHBIT);
      const pressed = down && !prevLButton;
      prevLButton = down;
      if (!pressed) return;
      if (pid === process.pid) return; // clic sur notre propre interface : ignore
      const w = registry.get(tid) || null;
      if (!w) {
        // la fenetre visee n'etait pas dans le registre : on l'y inscrit a la main
        registry.set(tid, { handle: hwnd, tid, pid, title: windowTitle(hwnd) });
      }
      pickStop();
      if (pickCallbacks && pickCallbacks.onPicked) pickCallbacks.onPicked(tid);
    } catch (err) { /* continuer a poller malgre tout */ }
  }, 150);
  if (pickTimer.unref) pickTimer.unref();
  return { ok: true };
}

function pickStop() {
  if (pickTimer) {
    clearInterval(pickTimer);
    pickTimer = null;
  }
  pickCallbacks = null;
}

function pickActive() { return !!pickTimer; }

/* ---------------- Lancement + integration ---------------- */

const { spawn } = require('child_process');

function resolveShortcut(lnkPath) {
  return new Promise((resolve) => {
    const { execFile } = require('child_process');
    const script = '$s=(New-Object -ComObject WScript.Shell).CreateShortcut($args[0]); ' +
      "Write-Output ($s.TargetPath + '|' + $s.Arguments + '|' + $s.WorkingDirectory)";
    execFile('powershell.exe', ['-NoProfile', '-NonInteractive', '-Command', script, lnkPath],
      { timeout: 8000, windowsHide: true }, (err, stdout) => {
        if (err || !stdout) return resolve(null);
        const [target, args, cwd] = String(stdout).trim().split('|');
        if (!target) return resolve(null);
        resolve({ target, args: args || '', cwd: cwd || undefined });
      });
  });
}

async function launchAndEmbed(win, filePath, info) {
  if (!available()) return { ok: false, error: 'integration disponible sous Windows uniquement' };
  const pathmod = require('path');
  const ext = pathmod.extname(filePath).toLowerCase();
  let cmd = filePath;
  let args = [];
  let cwd;
  let resolved = false;

  if (ext === '.lnk') {
    const r = await resolveShortcut(filePath);
    if (r && r.target) {
      cmd = r.target;
      args = r.args ? r.args.split(' ').filter(Boolean) : [];
      cwd = r.cwd;
      resolved = true;
    } else {
      cmd = 'cmd.exe';
      args = ['/c', 'start', '""', filePath];
    }
  } else if (ext === '.bat' || ext === '.cmd') {
    cmd = 'cmd.exe';
    args = ['/c', filePath];
  }

  const before = new Set(enumerate().map((w) => w.tid));
  let child = null;
  try {
    child = spawn(cmd, args, { cwd, detached: false, windowsHide: false });
  } catch (err) {
    return { ok: false, error: 'impossible de lancer : ' + ((err && err.message) || err) };
  }

  return new Promise((resolve) => {
    const startedAt = Date.now();
    const timer = setInterval(() => {
      const found = enumerate().find((w) => {
        if (before.has(w.tid)) return false;
        if (child && child.pid && w.pid === child.pid) return true;
        // .lnk non resolue (via start) : la premiere nouvelle fenetre fait foi
        if (resolved && child && child.pid && w.pid !== child.pid) return false;
        return true;
      });
      const timeout = Date.now() - startedAt > 25000;
      if (found || timeout) {
        clearInterval(timer);
        if (!found) {
          resolve({ ok: false, error: 'aucune fenetre apparue en 25 secondes' });
          return;
        }
        const res = embedByTid(win, found.tid, Object.assign({ launchedPath: filePath }, info || {}));
        if (res.ok) {
          try { fns.SetForegroundWindow(mainWindowHandleOf(win)); } catch (err) { /* secours */ }
        }
        resolve(res);
      }
    }, 300);
  });
}

module.exports = {
  available, listWindows, embedByTid, detachByTid, detachByTab, detachAll,
  layout, embeddedList, embeddedByTab, refreshTitles, pickStart, pickStop,
  pickActive, launchAndEmbed
};
