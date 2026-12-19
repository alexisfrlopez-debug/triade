'use strict';

/*
 * Zeta - proxylist.js : liste de proxys libres, auto-actualisee en fond de tache.
 *
 * SOURCES (multi-fallback, tout echec d'une source est silencieux) :
 *   - TheSpeedX/PROXY-List (http + socks5)
 *   - monosans/proxy-list (http + socks5, rafraichi toutes les 10 min)
 *   - proxyscrape API (http + socks5)
 *   - proxifly/free-proxy-list (tous protocoles, format scheme://host:port)
 *
 * STOCKAGE : <userData>/proxy-list.json { fetchedAt, entries: [...] },
 * lu au demarrage ; rafraichissement toutes les 6 h + a la demande.
 * TEST : latence via net.request d'Electron sur http://www.gstatic.com/generate_204
 * avec une partition dediee par slot (concu pour marcher reellement).
 *
 * Le module est testable hors Electron : les analyseurs sont purs, seul
 * testProxies() touche electron (requiert lazy pour rester importable sous node).
 */

const https = require('https');
const path = require('path');
const fs = require('fs');

const SOURCES = [
  { name: 'thespeedx-http', url: 'https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/http.txt', proto: 'http' },
  { name: 'thespeedx-socks5', url: 'https://raw.githubusercontent.com/TheSpeedX/PROXY-List/master/socks5.txt', proto: 'socks5' },
  { name: 'monosans-http', url: 'https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/http.txt', proto: 'http' },
  { name: 'monosans-socks5', url: 'https://raw.githubusercontent.com/monosans/proxy-list/main/proxies/socks5.txt', proto: 'socks5' },
  { name: 'proxyscrape-http', url: 'https://api.proxyscrape.com/v2/?request=displayproxies&protocol=http&timeout=10000&country=all&ssl=all&anonymity=all', proto: 'http' },
  { name: 'proxyscrape-socks5', url: 'https://api.proxyscrape.com/v2/?request=displayproxies&protocol=socks5&timeout=10000&country=all', proto: 'socks5' },
  { name: 'proxifly-all', url: 'https://raw.githubusercontent.com/proxifly/free-proxy-list/main/proxies/all/data.txt', proto: 'auto' }
];

const REFRESH_H = 6;
const MAX_ENTRIES = 3000;
const TEST_URL = 'http://www.gstatic.com/generate_204';
const TEST_TIMEOUT_MS = 9000;

let store = { fetchedAt: 0, entries: [] };
let storePath = null;
let timer = null;
let fetching = false;

function init(dirProvider) {
  storePath = path.join(dirProvider(), 'proxy-list.json');
  try {
    if (fs.existsSync(storePath)) {
      const raw = JSON.parse(fs.readFileSync(storePath, 'utf8'));
      if (raw && Array.isArray(raw.entries)) store = { fetchedAt: raw.fetchedAt || 0, entries: raw.entries };
    }
  } catch (err) { /* fichier illisible : liste vide */ }
}

/* ---------------- Analyseur (pur, testable) ---------------- */

const RE_LINE = /^\s*(\d{1,3}(?:\.\d{1,3}){3}):(\d{1,5})\s*$/;
const RE_SCHEME = /^\s*(socks5h?|socks4a?|https?|connect):\/\/(\d{1,3}(?:\.\d{1,3}){3}):(\d{1,5})\s*$/i;

function parseLines(text, proto) {
  const out = [];
  if (typeof text !== 'string') return out;
  const push = (proto2, host, portStr) => {
    const port = parseInt(portStr, 10);
    if (!(port >= 1 && port <= 65535)) return;
    out.push({ proto: proto2, host, port });
  };
  for (const line of text.split(/\r?\n/)) {
    let m = line.match(RE_SCHEME);
    if (m) {
      push(m[1].toLowerCase().replace('socks5h', 'socks5').replace('socks4a', 'socks4').replace('connect', 'http'), m[2], m[3]);
      continue;
    }
    m = line.match(RE_LINE);
    if (m) push(proto, m[1], m[2]);
  }
  return out;
}

function dedupe(entries) {
  const seen = new Set();
  const out = [];
  for (const e of entries) {
    const key = e.proto + '://' + e.host + ':' + e.port;
    if (seen.has(key)) continue;
    seen.add(key);
    out.push({ proto: e.proto, host: e.host, port: e.port, url: key, lastTest: null });
  }
  return out;
}

function interleave(lists) {
  // Melange equitable des sources : on prend a tour de role, limite globale.
  const out = [];
  const max = Math.max(...lists.map((l) => l.length), 0);
  for (let i = 0; i < max; i += 1) {
    for (const l of lists) if (l[i]) out.push(l[i]);
    if (out.length >= MAX_ENTRIES) return out;
  }
  return out;
}

/* ---------------- Recherche reseau ---------------- */

function fetchText(url, timeoutMs) {
  return new Promise((resolve, reject) => {
    const req = https.get(url, { timeout: timeoutMs, headers: { 'User-Agent': 'Zeta/2.0 (+github proxy lists)' } }, (res) => {
      if (res.statusCode && res.statusCode >= 300) {
        res.resume();
        reject(new Error('HTTP ' + res.statusCode));
        return;
      }
      let data = '';
      res.setEncoding('utf8');
      res.on('data', (c) => { data += c; if (data.length > 4 * 1024 * 1024) req.destroy(); });
      res.on('end', () => resolve(data));
    });
    req.on('timeout', () => req.destroy(new Error('timeout')));
    req.on('error', (err) => reject(err));
  });
}

async function refreshNow() {
  if (fetching) return { ok: false, busy: true };
  fetching = true;
  const lists = [];
  const results = await Promise.all(SOURCES.map(async (src) => {
    try {
      const text = await fetchText(src.url, 15000);
      return parseLines(text, src.proto === 'auto' ? 'http' : src.proto);
    } catch (err) { return []; }
  }));
  results.forEach((l) => { if (l.length) lists.push(l); });
  const merged = dedupe(interleave(lists)).slice(0, MAX_ENTRIES);
  if (merged.length) {
    const previous = new Map(store.entries.map((e) => [e.url, e]));
    store = {
      fetchedAt: Date.now(),
      entries: merged.map((e) => {
        const old = previous.get(e.url);
        return old ? { ...e, lastTest: old.lastTest } : e;
      })
    };
    persist();
  }
  fetching = false;
  return { ok: !!merged.length, count: store.entries.length, sources: lists.length };
}

function persist() {
  try {
    fs.mkdirSync(path.dirname(storePath), { recursive: true });
    fs.writeFileSync(storePath, JSON.stringify(store));
  } catch (err) { /* meilleur effort */ }
}

function startBackgroundLoop(onUpdate) {
  if (timer) clearInterval(timer);
  const tick = async (force) => {
    const staleMs = Date.now() - (store.fetchedAt || 0);
    if (force || !store.entries.length || staleMs > REFRESH_H * 3600000) {
      const res = await refreshNow();
      if (onUpdate) onUpdate(res);
    }
  };
  tick(true); // premier chargement au demarrage
  timer = setInterval(() => tick(false), 30 * 60000); // verification toutes les 30 min
  if (timer.unref) timer.unref();
}

function getList() {
  return { fetchedAt: store.fetchedAt, entries: store.entries };
}

function findEntry(proxyUrl) {
  return store.entries.find((e) => e.url === proxyUrl) || null;
}

function nextWorkingProxy(afterUrl) {
  const entries = store.entries;
  let start = 0;
  if (afterUrl) {
    const idx = entries.findIndex((e) => e.url === afterUrl);
    if (idx >= 0) start = idx + 1;
  }
  for (let i = start; i < entries.length; i += 1) {
    const e = entries[i];
    if (!e.lastTest || e.lastTest.ok) return e;
  }
  for (const e of entries) if (!e.lastTest || e.lastTest.ok) return e;
  return entries[start % Math.max(entries.length, 1)] || null;
}

/* ---------------- Test des proxys (Electron net) ---------------- */

async function testProxies(proxyUrls, concurrency) {
  const { session, net } = require('electron');
  const slots = Math.max(1, Math.min(concurrency || 6, 8));
  const urls = (Array.isArray(proxyUrls) ? proxyUrls : getList().entries.slice(0, 20).map((e) => e.url))
    .filter((u) => typeof u === 'string' && u.length).slice(0, 24);
  const out = [];
  let cursor = 0;

  async function slotWorker(slotIndex) {
    const ses = session.fromPartition('zeta-proxytest-' + slotIndex);
    while (cursor < urls.length) {
      const url = urls[cursor++];
      const entry = findEntry(url) || { url };
      const started = Date.now();
      const res = await testOne(ses, url);
      const lastTest = { ok: !!res.ok, ms: res.ok ? (Date.now() - started) : null, testedAt: Date.now(), error: res.ok ? null : res.error };
      if (store.entries.includes(entry)) entry.lastTest = lastTest;
      out.push({ url, ...lastTest });
    }
    try { await ses.clearCache(); } catch (err) { /* secours */ }
  }

  await Promise.all(Array.from({ length: slots }, (_, i) => slotWorker(i)));
  persist();
  return { tested: out.length, results: out };
}

function testOne(ses, proxyUrl) {
  return new Promise((resolve) => {
    let settled = false;
    const done = (ok, error) => {
      if (settled) return;
      settled = true;
      try { clearTimeout(handle); } catch (e) { /* secours */ }
      resolve({ ok, error: error || null });
    };
    let handle;
    (async () => {
      try {
        await ses.setProxy({ mode: 'fixed_servers', proxyRules: proxyUrl, proxyBypassRules: '<local>' });
      } catch (err) { done(false, 'setProxy'); return; }
      let req;
      try {
        req = net.request({ url: TEST_URL, session: ses, useSessionCookies: false });
      } catch (err) { done(false, 'net.request'); return; }
      handle = setTimeout(() => { try { req.abort(); } catch (e) { /* secours */ } done(false, 'timeout'); }, TEST_TIMEOUT_MS);
      req.on('response', (res) => {
        const ok = res.statusCode >= 200 && res.statusCode < 400;
        res.resume();
        res.on('end', () => done(ok, ok ? null : 'HTTP ' + res.statusCode));
      });
      req.on('error', (err) => done(false, (err && err.code) || 'erreur'));
      try { req.end(); } catch (err) { done(false, 'end'); }
    })();
  });
}

module.exports = {
  init, refreshNow, startBackgroundLoop, getList, findEntry, nextWorkingProxy,
  testProxies, parseLines, dedupe, interleave, SOURCES, REFRESH_H
};
