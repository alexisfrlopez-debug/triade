'use strict';

/*
 * Zeta - vault.js : coffre de mots de passe PAR SESSION.
 *
 * Chaque session possede son propre coffre dans <userData>/Vaults/<id>.json.
 * Deux modes :
 *   - SANS mot de passe (pratique) : les entrees sont chiffrees avec une cle
 *     aleatoire stockee DANS le fichier - isole les sessions entre elles mais
 *     ne protege pas contre un acces direct au disque (le dit honnetement).
 *   - AVEC mot de passe (verrouille) : la cle derivee du mot de passe maitre
 *     par scrypt (N=16384, r=8, p=1) ; le coffre s'ouvre par unlock(), la cle
 *     reste en memoire seulement, auto-verrouillage apres inactivite.
 *
 * Chiffrement : AES-256-GCM (iv aleatoire 96 bits, tag 128 bits).
 * Le module est pur Node (crypto + fs) : testable sur toutes les plateformes.
 */

const path = require('path');
const fs = require('fs');
const crypto = require('crypto');

const SCRYPT_N = 16384;
const SCRYPT_R = 8;
const SCRYPT_P = 1;
const KEY_LEN = 32;
const DEFAULT_AUTOLOCK_MIN = 15;

let userDataDir = () => '.';
let vaultsDir = null;

function vaultsPath() {
  if (!vaultsDir) vaultsDir = path.join(userDataDir(), 'Vaults');
  return vaultsDir;
}

/** A appeler une fois depuis main.js avec () => app.getPath('userData'). */
function init(dirProvider) {
  userDataDir = dirProvider;
}

const unlockedCache = new Map(); // sessionId -> { key: Buffer, at: number }
let autoLockMin = DEFAULT_AUTOLOCK_MIN;

function vaultFile(sessionId) {
  return path.join(vaultsPath(), sessionId.replace(/[^a-zA-Z0-9_-]/g, '') + '.json');
}

function readVault(sessionId) {
  try {
    const f = vaultFile(sessionId);
    if (!fs.existsSync(f)) return null;
    const raw = JSON.parse(fs.readFileSync(f, 'utf8'));
    return (raw && typeof raw === 'object') ? raw : null;
  } catch (err) { return null; }
}

function writeVault(sessionId, vault) {
  const dir = vaultsPath();
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(vaultFile(sessionId), JSON.stringify(vault, null, 2));
}

function deriveKey(password, kdf) {
  return crypto.scryptSync(String(password), Buffer.from(kdf.salt, 'hex'),
    KEY_LEN, { N: kdf.N || SCRYPT_N, r: kdf.r || SCRYPT_R, p: kdf.p || SCRYPT_P, maxmem: 128 * SCRYPT_N * SCRYPT_R * 2 });
}

function encryptJson(key, obj) {
  const iv = crypto.randomBytes(12);
  const cipher = crypto.createCipheriv('aes-256-gcm', key, iv);
  const ct = Buffer.concat([cipher.update(JSON.stringify(obj), 'utf8'), cipher.final()]);
  return { iv: iv.toString('hex'), ct: ct.toString('hex'), tag: cipher.getAuthTag().toString('hex') };
}

function decryptJson(key, blob) {
  const decipher = crypto.createDecipheriv('aes-256-gcm', key, Buffer.from(blob.iv, 'hex'));
  decipher.setAuthTag(Buffer.from(blob.tag, 'hex'));
  const pt = Buffer.concat([decipher.update(Buffer.from(blob.ct, 'hex')), decipher.final()]);
  return JSON.parse(pt.toString('utf8'));
}

function newVault(locked) {
  const vault = { version: 1, locked: !!locked, kdf: null, data: null, wrappedKey: null };
  const entries = [];
  if (locked) {
    vault.kdf = { salt: crypto.randomBytes(16).toString('hex'), N: SCRYPT_N, r: SCRYPT_R, p: SCRYPT_P };
  } else {
    const key = crypto.randomBytes(KEY_LEN);
    vault.wrappedKey = key.toString('base64');
    vault.data = encryptJson(key, entries);
  }
  return vault;
}

function keyFor(sessionId, vault) {
  const cached = unlockedCache.get(sessionId);
  if (cached) return cached.key;
  if (!vault.locked && vault.wrappedKey) return Buffer.from(vault.wrappedKey, 'base64');
  return null;
}

/* ------------------------------------------------------------------ */
/* API                                                                 */
/* ------------------------------------------------------------------ */

function state(sessionId) {
  const vault = readVault(sessionId);
  if (!vault) {
    return { exists: false, locked: false, unlocked: false, entries: 0, autoLockMin };
  }
  const unlocked = vault.locked ? unlockedCache.has(sessionId) : true;
  let count = 0;
  try {
    const key = keyFor(sessionId, vault);
    if (key) count = decryptJson(key, vault.data).length;
  } catch (err) { /* entrees illisibles */ }
  return { exists: true, locked: !!vault.locked, unlocked, entries: count, autoLockMin };
}

function unlock(sessionId, password) {
  const vault = readVault(sessionId);
  if (!vault) return { ok: false, error: 'coffre inexistant' };
  if (!vault.locked) return { ok: true, already: true };
  try {
    const key = deriveKey(password, vault.kdf);
    const entries = decryptJson(key, vault.data); // leve si mot de passe faux
    unlockedCache.set(sessionId, { key, at: Date.now() });
    return { ok: true, entries: entries.length };
  } catch (err) {
    return { ok: false, error: 'mot de passe incorrect' };
  }
}

function lock(sessionId) {
  unlockedCache.delete(sessionId);
  return true;
}

/** Liste des entrees. Mots de passe MASQUES si demandes (toujours depuis l'UI). */
function listEntries(sessionId, opts) {
  const vault = readVault(sessionId);
  if (!vault) return { ok: true, entries: [] };
  const key = keyFor(sessionId, vault);
  if (!key) return { ok: true, locked: true, entries: [] };
  let entries;
  try { entries = decryptJson(key, vault.data); }
  catch (err) { return { ok: false, error: 'entrees illisibles' }; }
  const masked = !(opts && opts.withPasswords === true);
  return {
    ok: true,
    entries: entries.map((e) => ({
      id: e.id, title: e.title, url: e.url, login: e.login,
      notes: e.notes || '',
      password: masked ? '' : String(e.password || ''),
      hasPassword: !!e.password,
      createdAt: e.createdAt, updatedAt: e.updatedAt
    }))
  };
}

function sanitizeEntry(payload) {
  return {
    id: (payload && payload.id) || crypto.randomBytes(4).toString('hex'),
    title: String((payload && payload.title) || 'Sans titre').slice(0, 120),
    url: String((payload && payload.url) || '').slice(0, 500),
    login: String((payload && payload.login) || '').slice(0, 200),
    password: String((payload && payload.password) || '').slice(0, 2000),
    notes: String((payload && payload.notes) || '').slice(0, 2000),
    createdAt: (payload && payload.createdAt) || Date.now(),
    updatedAt: Date.now()
  };
}

function withEntries(sessionId, key, vault, mutate) {
  const entries = decryptJson(key, vault.data);
  const res = mutate(entries);
  if (res === false) return { ok: false, error: 'entree introuvable' };
  vault.data = encryptJson(key, entries);
  writeVault(sessionId, vault);
  return { ok: true, count: entries.length };
}

function upsertEntry(sessionId, payload) {
  let vault = readVault(sessionId);
  if (!vault) {
    // Premier ajout : le coffre nait en mode sans mot de passe (verrouillable
    // ensuite par setLock). Tout ajout sur coffre verrouille echoue plus bas.
    vault = newVault(false);
    writeVault(sessionId, vault);
  }
  const key = keyFor(sessionId, vault);
  if (!key) return { ok: false, error: 'coffre verrouille' };
  const entry = sanitizeEntry(payload);
  if (payload && payload.id) {
    return withEntries(sessionId, key, vault, (entries) => {
      const idx = entries.findIndex((e) => e.id === payload.id);
      if (idx < 0) return false;
      entries[idx] = entry;
    });
  }
  return withEntries(sessionId, key, vault, (entries) => {
    entries.push(entry);
  });
}

function deleteEntry(sessionId, entryId) {
  const vault = readVault(sessionId);
  if (!vault) return { ok: false, error: 'coffre inexistant' };
  const key = keyFor(sessionId, vault);
  if (!key) return { ok: false, error: 'coffre verrouille' };
  return withEntries(sessionId, key, vault, (entries) => {
    const idx = entries.findIndex((e) => e.id === entryId);
    if (idx < 0) return false;
    entries.splice(idx, 1);
  });
}

/** Entree DECHIFFREE pour le remplissage (jamais rendue a l'UI telle quelle). */
function getDecrypted(sessionId, entryId) {
  const vault = readVault(sessionId);
  if (!vault) return null;
  const key = keyFor(sessionId, vault);
  if (!key) return null;
  try {
    const entries = decryptJson(key, vault.data);
    return entries.find((e) => e.id === entryId) || null;
  } catch (err) { return null; }
}

/** Copie d'un champ vers le presse-papiers avec effacement differe. */
function copyForClipboard(value, timeoutMs) {
  const { clipboard } = require('electron');
  clipboard.writeText(String(value));
  setTimeout(() => {
    try { if (clipboard.readText() === String(value)) clipboard.writeText(''); } catch (err) { /* secours */ }
  }, timeoutMs || 15000);
}

/* ------------------------------------------------------------------ */
/* Verrouillage : definir / changer / retirer le mot de passe maitre   */
/* ------------------------------------------------------------------ */

function setLock(sessionId, payload) {
  let vault = readVault(sessionId);
  if (!vault) {
    // Coffre inexistant : on le cree vide, sans mot de passe, puis on applique
    // la demande ci-dessous (aucune entree a proteger, aucune perte possible).
    vault = newVault(false);
  }

  // Cle de lecture courante : memoire (deverrouille) > cle stockee (sans
  // mot de passe) > derivation par le mot de passe actuel fourni.
  let key = null;
  const cached = unlockedCache.get(sessionId);
  if (cached) key = cached.key;
  else if (!vault.locked && vault.wrappedKey) key = Buffer.from(vault.wrappedKey, 'base64');
  else if (vault.locked) {
    const cur = payload && payload.currentPassword ? String(payload.currentPassword) : '';
    if (!cur) return { ok: false, error: 'coffre verrouille : mot de passe actuel requis' };
    try {
      key = deriveKey(cur, vault.kdf);
      decryptJson(key, vault.data); // echec => mot de passe incorrect
    } catch (err) {
      return { ok: false, error: 'mot de passe incorrect' };
    }
  }

  let entries = [];
  try { entries = key ? decryptJson(key, vault.data) : []; }
  catch (err) { return { ok: false, error: 'entrees illisibles' }; }

  if (payload && payload.remove) {
    const fresh = crypto.randomBytes(KEY_LEN);
    vault.locked = false;
    vault.kdf = null;
    vault.wrappedKey = fresh.toString('base64');
    vault.data = encryptJson(fresh, entries);
    unlockedCache.delete(sessionId);
    writeVault(sessionId, vault);
    return { ok: true, locked: false };
  }

  const password = String((payload && payload.newPassword) || '');
  if (password.length < 4) return { ok: false, error: 'mot de passe trop court (4 caracteres minimum)' };
  const kdf = { salt: crypto.randomBytes(16).toString('hex'), N: SCRYPT_N, r: SCRYPT_R, p: SCRYPT_P };
  const newKey = deriveKey(password, kdf);
  vault.locked = true;
  vault.kdf = kdf;
  vault.wrappedKey = null;
  vault.data = encryptJson(newKey, entries);
  unlockedCache.set(sessionId, { key: newKey, at: Date.now() });
  writeVault(sessionId, vault);
  return { ok: true, locked: true };
}

function verifyPassword(vault, password) {
  try {
    decryptJson(deriveKey(password, vault.kdf), vault.data);
    return true;
  } catch (err) { return false; }
}

/* ------------------------------------------------------------------ */
/* Auto-verrouillage                                                   */
/* ------------------------------------------------------------------ */

function setAutoLockMin(minutes) {
  autoLockMin = Math.max(0, Math.min(240, Math.round(Number(minutes) || 0)));
  return autoLockMin;
}

function getAutoLockMin() { return autoLockMin; }

/** A appeler periodiquement (main) : verrouille les coffres inactifs. Rend
 * la liste des sessions verrouillees a chaud pour l'interface. */
function sweepAutoLock() {
  const freshly = [];
  const limit = Date.now() - autoLockMin * 60000;
  for (const [sessionId, cached] of unlockedCache) {
    if (cached.at <= limit) {
      unlockedCache.delete(sessionId);
      freshly.push(sessionId);
    }
  }
  return freshly;
}

function touch(sessionId) {
  const cached = unlockedCache.get(sessionId);
  if (cached) cached.at = Date.now();
}

function removeVault(sessionId) {
  unlockedCache.delete(sessionId);
  try {
    const f = vaultFile(sessionId);
    if (fs.existsSync(f)) fs.rmSync(f, { force: true });
    return true;
  } catch (err) { return false; }
}

/* Fichier du coffre (pour tests) */
function vaultFilePath(sessionId) { return vaultFile(sessionId); }

module.exports = {
  init, state, unlock, lock, listEntries, upsertEntry, deleteEntry,
  getDecrypted, copyForClipboard, setLock, setAutoLockMin, getAutoLockMin,
  sweepAutoLock, touch, removeVault, newVault, writeVault, readVault,
  vaultFilePath
};
