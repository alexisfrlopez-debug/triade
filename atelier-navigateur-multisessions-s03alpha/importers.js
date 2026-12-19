'use strict';

/*
 * Triade Browser - importateurs (module du processus principal, sans Electron).
 *
 * Lit cookies et favoris des autres navigateurs installes sur la machine :
 *   - famille Chromium (Chrome, Edge, Brave, Vivaldi, Opera) :
 *       favoris = fichier Bookmarks (JSON, toujours lisible) ;
 *       cookies = base SQLite, valeurs chiffrees AES-256-GCM dont la cle
 *                 est protegee par DPAPI (dechiffree via PowerShell, Windows).
 *                 Les cookies « v20 » (chiffrement renforce app-bound, Chrome
 *                 127+ sur Windows) ne sont PAS dechiffrables : ils sont
 *                 comptes et signales, jamais devines.
 *   - Firefox : cookies en clair dans cookies.sqlite, favoris dans places.sqlite.
 *   - secours universel : fichier cookies.txt (format Netscape) exporte
 *     depuis le navigateur source via une extension d'export.
 *
 * Hygiene : aucune valeur de cookie n'est journalisee ni exposee hors du
 * processus ; les mots de passe des autres navigateurs ne sont jamais lus.
 */

const fs = require('fs');
const path = require('path');
const os = require('os');
const crypto = require('crypto');
const { execFile } = require('child_process');

/* Difference en microsecondes entre l'epoque Chromium (1601) et Unix (1970). */
const CHROMIUM_EPOCH_US = 11644473600000000;

let sqlPromise = null;

/* sql.js (SQLite compile en WASM) : aucun module natif, aucun script
 * d'installation, fonctionne partout ou tourne Node. */
function getSql() {
  if (!sqlPromise) {
    sqlPromise = (async () => {
      const initSqlJs = require('sql.js');
      const distDir = path.dirname(require.resolve('sql.js'));
      return initSqlJs({ locateFile: (f) => path.join(distDir, f) });
    })().catch((err) => {
      sqlPromise = null;
      throw err;
    });
  }
  return sqlPromise;
}

/* ------------------------------------------------------------------ */
/* Utilitaires SQLite                                                  */
/* ------------------------------------------------------------------ */

/* Ouvre une copie memoire du fichier SQLite (jamais le fichier original :
 * evite les verrous du navigateur source et les lectures a chaud). */
async function openSqliteCopy(srcPath) {
  const tmp = path.join(os.tmpdir(), 'triade-import-' + crypto.randomBytes(6).toString('hex') + '.sqlite');
  await fs.promises.copyFile(srcPath, tmp);
  try {
    const SQL = await getSql();
    const db = new SQL.Database(fs.readFileSync(tmp));
    return {
      db,
      cleanup: () => { try { fs.unlinkSync(tmp); } catch (err) { /* temp oublie au pire */ } }
    };
  } catch (err) {
    try { fs.unlinkSync(tmp); } catch (e2) { /* secours */ }
    throw err;
  }
}

function queryAll(db, sql) {
  const result = db.exec(sql);
  if (!result.length) return [];
  const columns = result[0].columns;
  return result[0].values.map((row) => {
    const obj = {};
    columns.forEach((c, i) => { obj[c] = row[i]; });
    return obj;
  });
}

/* ------------------------------------------------------------------ */
/* Detection des navigateurs installes                                */
/* ------------------------------------------------------------------ */

function chromiumRoots() {
  const roots = [];
  const local = process.env.LOCALAPPDATA || null;
  const roaming = process.env.APPDATA || null;
  const home = os.homedir();

  if (process.platform === 'win32' && local) {
    roots.push({ browser: 'Google Chrome', dir: path.join(local, 'Google', 'Chrome', 'User Data') });
    roots.push({ browser: 'Microsoft Edge', dir: path.join(local, 'Microsoft', 'Edge', 'User Data') });
    roots.push({ browser: 'Brave', dir: path.join(local, 'BraveSoftware', 'Brave-Browser', 'User Data') });
    roots.push({ browser: 'Vivaldi', dir: path.join(local, 'Vivaldi', 'User Data') });
    if (roaming) roots.push({ browser: 'Opera', dir: path.join(roaming, 'Opera Software', 'Opera Stable'), single: true });
  } else if (process.platform === 'darwin') {
    const as = path.join(home, 'Library', 'Application Support');
    roots.push({ browser: 'Google Chrome', dir: path.join(as, 'Google', 'Chrome') });
    roots.push({ browser: 'Brave', dir: path.join(as, 'BraveSoftware', 'Brave-Browser') });
    roots.push({ browser: 'Vivaldi', dir: path.join(as, 'Vivaldi') });
    roots.push({ browser: 'Firefox (macOS)', dir: path.join(as, 'Firefox'), firefoxRoot: true });
  } else {
    const cfg = path.join(home, '.config');
    roots.push({ browser: 'Google Chrome', dir: path.join(cfg, 'google-chrome') });
    roots.push({ browser: 'Chromium', dir: path.join(cfg, 'chromium') });
    roots.push({ browser: 'Microsoft Edge', dir: path.join(cfg, 'microsoft-edge') });
    roots.push({ browser: 'Brave', dir: path.join(cfg, 'BraveSoftware', 'Brave-Browser') });
    roots.push({ browser: 'Vivaldi', dir: path.join(cfg, 'vivaldi') });
    roots.push({ browser: 'Opera', dir: path.join(cfg, 'opera'), single: true });
    roots.push({ browser: 'Firefox', dir: path.join(home, '.mozilla', 'firefox'), firefoxRoot: true });
  }
  return roots;
}

function firefoxProfiles(rootDir) {
  const out = [];
  try {
    for (const entry of fs.readdirSync(rootDir, { withFileTypes: true })) {
      if (entry.isDirectory() && /\.default/i.test(entry.name)) {
        out.push(path.join(rootDir, entry.name));
      }
    }
  } catch (err) { /* dossier absent */ }
  return out;
}

function chromiumProfiles(root) {
  const out = [];
  if (!fs.existsSync(root.dir)) return out;
  if (root.single) {
    const cookies = [path.join(root.dir, 'Network', 'Cookies'), path.join(root.dir, 'Cookies')]
      .find((f) => fs.existsSync(f)) || null;
    const bookmarks = path.join(root.dir, 'Bookmarks');
    if (cookies || fs.existsSync(bookmarks)) {
      out.push({ profileDir: root.dir, userDataRoot: root.dir, name: 'Profil principal', browser: root.browser });
    }
    return out;
  }
  let cache = {};
  try {
    const localState = JSON.parse(fs.readFileSync(path.join(root.dir, 'Local State'), 'utf8'));
    cache = (localState.profile && localState.profile.info_cache) || {};
  } catch (err) { /* noms bruts en secours */ }
  try {
    const dirs = fs.readdirSync(root.dir, { withFileTypes: true })
      .filter((d) => d.isDirectory() && /^(Default|Profile \S+)$/.test(d.name))
      .map((d) => d.name);
    dirs.sort((a, b) => (a === 'Default' ? -1 : b === 'Default' ? 1 : a.localeCompare(b)));
    for (const dirName of dirs) {
      const profileDir = path.join(root.dir, dirName);
      const cookies = [path.join(profileDir, 'Network', 'Cookies'), path.join(profileDir, 'Cookies')]
        .find((f) => fs.existsSync(f)) || null;
      const bookmarks = path.join(profileDir, 'Bookmarks');
      if (!cookies && !fs.existsSync(bookmarks)) continue;
      out.push({
        profileDir,
        userDataRoot: root.dir,
        name: (cache[dirName] && cache[dirName].name) || dirName,
        browser: root.browser
      });
    }
  } catch (err) { /* dossier illisible */ }
  return out;
}

/* Renvoie la liste des sources importables :
 * [{ id, kind, browser, name, profileDir, userDataRoot,
 *    cookiesPath, hasCookies, bookmarksPath, hasBookmarks }] */
function listSources() {
  const sources = [];
  for (const root of chromiumRoots()) {
    if (root.firefoxRoot) {
      for (const dir of firefoxProfiles(root.dir)) {
        const cookiesPath = path.join(dir, 'cookies.sqlite');
        const bookmarksPath = path.join(dir, 'places.sqlite');
        if (!fs.existsSync(cookiesPath) && !fs.existsSync(bookmarksPath)) continue;
        sources.push({
          id: 'ff:' + dir,
          kind: 'firefox',
          browser: 'Firefox',
          name: path.basename(dir),
          profileDir: dir,
          userDataRoot: dir,
          cookiesPath: fs.existsSync(cookiesPath) ? cookiesPath : null,
          hasCookies: fs.existsSync(cookiesPath),
          bookmarksPath: fs.existsSync(bookmarksPath) ? bookmarksPath : null,
          hasBookmarks: fs.existsSync(bookmarksPath)
        });
      }
      continue;
    }
    for (const p of chromiumProfiles(root)) {
      const bookmarksPath = path.join(p.profileDir, 'Bookmarks');
      sources.push({
        id: 'chr:' + p.profileDir,
        kind: 'chromium',
        browser: p.browser,
        name: p.name,
        profileDir: p.profileDir,
        userDataRoot: p.userDataRoot,
        cookiesPath: p.cookies || null,
        hasCookies: !!p.cookies,
        bookmarksPath: fs.existsSync(bookmarksPath) ? bookmarksPath : null,
        hasBookmarks: fs.existsSync(bookmarksPath)
      });
    }
  }
  return sources;
}

/* ------------------------------------------------------------------ */
/* Dechiffrement Chromium (Windows)                                    */
/* ------------------------------------------------------------------ */

/* CryptUnprotectData via PowerShell : la cle os_crypt du Local State est
 * un blob DPAPI propre a l'utilisateur Windows, aucun mot de passe requis. */
function dpapiUnprotectBase64(b64) {
  return new Promise((resolve, reject) => {
    if (process.platform !== 'win32') {
      reject(new Error('DPAPI disponible uniquement sur Windows'));
      return;
    }
    const script =
      'Add-Type -AssemblyName System.Security;' +
      "$b=[Convert]::FromBase64String('" + b64 + "');" +
      "$o=[Security.Cryptography.ProtectedData]::Unprotect($b,$null,[Security.Cryptography.DataProtectionScope]::CurrentUser);" +
      '[Console]::Write([Convert]::ToBase64String($o))';
    execFile(
      'powershell.exe',
      ['-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-Command', script],
      { maxBuffer: 16 * 1024 * 1024, windowsHide: true },
      (err, stdout, stderr) => {
        if (err) reject(err);
        else if (!stdout || !/^[A-Za-z0-9+/=]+$/.test(String(stdout).trim())) {
          reject(new Error('reponse DPAPI invalide' + (stderr ? ' (' + String(stderr).slice(0, 120) + ')' : '')));
        } else resolve(Buffer.from(String(stdout).trim(), 'base64'));
      }
    );
  });
}

async function getChromiumKey(userDataRoot) {
  const localStatePath = path.join(userDataRoot, 'Local State');
  const localState = JSON.parse(fs.readFileSync(localStatePath, 'utf8'));
  const encKeyB64 = localState && localState.os_crypt && localState.os_crypt.encrypted_key;
  if (!encKeyB64) throw new Error('cle os_crypt absente du Local State');
  const blob = Buffer.from(encKeyB64, 'base64');
  const PREFIX = Buffer.from('DPAPI', 'latin1');
  if (!blob.slice(0, 5).equals(PREFIX)) throw new Error('format de cle inattendu');
  const key = await dpapiUnprotectBase64(blob.slice(5).toString('base64'));
  if (!key || key.length !== 32) throw new Error('cle AES de longueur inattendue');
  return key;
}

/* Blob v10/v11 : [3 octets de prefix][nonce 12][chiffre][tag 16]. */
function decryptAesGcm(key, blob) {
  const nonce = blob.slice(3, 15);
  const data = blob.slice(15, blob.length - 16);
  const tag = blob.slice(blob.length - 16);
  const decipher = crypto.createDecipheriv('aes-256-gcm', key, nonce);
  decipher.setAuthTag(tag);
  return Buffer.concat([decipher.update(data), decipher.final()]).toString('utf8');
}

function chromiumExpiryToUnix(v) {
  const n = Number(v);
  if (!n || n <= 0) return null;
  const unix = (n - CHROMIUM_EPOCH_US) / 1000000;
  return unix > 0 ? unix : null;
}

function mapChromiumSameSite(v) {
  const n = Number(v);
  if (n === 0) return 'no_restriction';
  if (n === 1) return 'lax';
  if (n === 2) return 'strict';
  return 'unspecified';
}

function mapFirefoxSameSite(v) {
  const n = Number(v);
  if (n === 0) return 'no_restriction';
  if (n === 1) return 'lax';
  if (n === 2) return 'strict';
  return 'unspecified';
}

/* ------------------------------------------------------------------ */
/* Lecture des cookies                                                 */
/* ------------------------------------------------------------------ */

/* Resultat : { cookies: [...], appBound, failed } */
async function readChromiumCookies(source) {
  if (!source || !source.cookiesPath) return { cookies: [], appBound: 0, failed: 0, note: 'aucun fichier cookies' };
  const { db, cleanup } = await openSqliteCopy(source.cookiesPath);
  try {
    const rows = queryAll(
      db,
      'SELECT host_key, name, encrypted_value, value, path, is_secure, is_httponly, expires_utc, samesite FROM cookies'
    );
    let key = null;
    let keyError = '';
    if (process.platform === 'win32') {
      try { key = await getChromiumKey(source.userDataRoot); }
      catch (err) { keyError = String((err && err.message) || err); }
    } else {
      keyError = 'dechiffrement Chromium non supporte hors Windows';
    }
    const cookies = [];
    let appBound = 0;
    let failed = 0;
    for (const r of rows) {
      let value = null;
      const blob = r.encrypted_value ? Buffer.from(r.encrypted_value) : null;
      if (blob && blob.length > 15) {
        const prefix = blob.slice(0, 3).toString('latin1');
        if (prefix === 'v10' || prefix === 'v11') {
          if (!key) { failed++; continue; }
          try { value = decryptAesGcm(key, blob); } catch (err) { failed++; continue; }
        } else if (prefix === 'v20') {
          appBound++;
          continue;
        } else {
          failed++;
          continue;
        }
      } else if (typeof r.value === 'string' && r.value.length) {
        value = r.value;
      } else {
        continue;
      }
      cookies.push({
        host: String(r.host_key || ''),
        name: String(r.name || ''),
        value,
        path: String(r.path || '/'),
        secure: !!r.is_secure,
        httpOnly: !!r.is_httponly,
        expirationDate: chromiumExpiryToUnix(r.expires_utc),
        sameSite: mapChromiumSameSite(r.samesite)
      });
    }
    const note = key ? '' : (keyError || '');
    return { cookies, appBound, failed, note };
  } finally { cleanup(); }
}

async function readFirefoxCookies(source) {
  if (!source || !source.cookiesPath) return { cookies: [], failed: 0, note: 'aucun fichier cookies' };
  const { db, cleanup } = await openSqliteCopy(source.cookiesPath);
  try {
    const rows = queryAll(
      db,
      'SELECT host, name, value, path, isSecure, isHttpOnly, expiry, sameSite FROM moz_cookies'
    );
    const cookies = [];
    for (const r of rows) {
      if (!r.host || r.name == null) continue;
      cookies.push({
        host: String(r.host),
        name: String(r.name),
        value: String(r.value == null ? '' : r.value),
        path: String(r.path || '/'),
        secure: !!r.isSecure,
        httpOnly: !!r.isHttpOnly,
        expirationDate: Number(r.expiry) > 0 ? Number(r.expiry) : null,
        sameSite: mapFirefoxSameSite(r.sameSite)
      });
    }
    return { cookies, failed: 0, note: '' };
  } finally { cleanup(); }
}

/* Format Netscape : domain \t flag \t path \t secure \t expiry \t name \t value */
function parseCookiesTxt(content) {
  const text = String(content).replace(/^\uFEFF/, '');
  const out = [];
  for (const rawLine of text.split(/\r?\n/)) {
    let line = rawLine;
    let httpOnly = false;
    if (line.startsWith('#HttpOnly_')) { httpOnly = true; line = line.slice('#HttpOnly_'.length); }
    if (!line) continue;
    if (line.startsWith('#') || line.startsWith('//')) continue;
    const parts = line.split('\t');
    if (parts.length < 7) continue;
    const host = parts[0];
    const cookiePath = parts[2] || '/';
    const secure = String(parts[3]).toUpperCase() === 'TRUE';
    const expiry = Number(parts[4]);
    const name = parts[5];
    const value = parts.slice(6).join('\t');
    if (!host || !name) continue;
    out.push({
      host,
      name,
      value,
      path: cookiePath,
      secure,
      httpOnly,
      expirationDate: expiry > 0 ? expiry : null,
      sameSite: 'unspecified'
    });
  }
  return out;
}

/* ------------------------------------------------------------------ */
/* Ecriture dans une session Triade                                    */
/* ------------------------------------------------------------------ */

/* Applique les cookies via l'API officielle Electron (session.cookies.set).
 * meme restriction : un cookie SameSite=None doit etre Secure, sinon
 * Chromium refuse l'ecriture - on le degrade en « unspecified » plutôt
 * que de le perdre. */
async function applyCookies(ses, cookies) {
  let ok = 0;
  let fail = 0;
  const list = Array.isArray(cookies) ? cookies : [];
  const CONCURRENCY = 40;
  let index = 0;
  async function worker() {
    while (index < list.length) {
      const c = list[index++];
      try {
        const host = String(c.host || '').trim();
        if (!host || !c.name) { fail++; continue; }
        const scheme = c.secure ? 'https' : 'http';
        const bareHost = host.replace(/^\./, '');
        const options = {
          url: scheme + '://' + bareHost + (c.path || '/'),
          name: String(c.name),
          value: String(c.value == null ? '' : c.value),
          domain: host,
          path: c.path || '/',
          secure: !!c.secure,
          httpOnly: !!c.httpOnly,
          sameSite: c.sameSite === 'no_restriction' && !c.secure ? 'unspecified' : (c.sameSite || 'unspecified')
        };
        if (c.expirationDate && c.expirationDate > 0) options.expirationDate = c.expirationDate;
        await ses.cookies.set(options);
        ok++;
      } catch (err) { fail++; }
    }
  }
  await Promise.all(Array.from({ length: Math.min(CONCURRENCY, Math.max(1, list.length)) }, worker));
  return { ok, fail };
}

/* ------------------------------------------------------------------ */
/* Favoris                                                            */
/* ------------------------------------------------------------------ */

function walkChromiumBookmarks(node, out) {
  if (!node || typeof node !== 'object') return;
  if (node.type === 'url' && typeof node.url === 'string' && /^https?:/i.test(node.url)) {
    out.push({ title: String(node.name || node.url), url: node.url });
  } else if (Array.isArray(node.children)) {
    for (const child of node.children) walkChromiumBookmarks(child, out);
  }
}

function readChromiumBookmarks(source) {
  if (!source || !source.bookmarksPath) return [];
  try {
    const data = JSON.parse(fs.readFileSync(source.bookmarksPath, 'utf8'));
    const out = [];
    if (data && data.roots) {
      for (const key of Object.keys(data.roots)) walkChromiumBookmarks(data.roots[key], out);
    }
    return out;
  } catch (err) { return []; }
}

async function readFirefoxBookmarks(source) {
  if (!source || !source.bookmarksPath) return [];
  const { db, cleanup } = await openSqliteCopy(source.bookmarksPath);
  try {
    const rows = queryAll(
      db,
      "SELECT b.title AS title, p.url AS url FROM moz_bookmarks b " +
      "JOIN moz_places p ON b.fk = p.id " +
      "WHERE b.type = 1 AND p.url LIKE 'http%'"
    );
    return rows.map((r) => ({ title: String(r.title || r.url), url: String(r.url) }));
  } finally { cleanup(); }
}

module.exports = {
  listSources,
  readChromiumCookies,
  readFirefoxCookies,
  readChromiumBookmarks,
  readFirefoxBookmarks,
  parseCookiesTxt,
  applyCookies,
  decryptAesGcm,
  chromiumExpiryToUnix,
  mapChromiumSameSite,
  mapFirefoxSameSite
};
