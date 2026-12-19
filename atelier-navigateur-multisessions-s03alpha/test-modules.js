'use strict';

/* Zeta - tests unitaires des modules purs (node seul, sans Electron).
 * Usage : npm run test:modules
 * vault.js et proxylist.js sont conçus pour marcher hors Electron ;
 * embed.js se contente de rendre ses gardes hors Windows. */

const assert = require('assert');
const path = require('path');
const fs = require('fs');
const os = require('os');

const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'zeta-test-'));
process.env.ZETA_TEST_TMP = tmp;

const vault = require('./vault');
const proxylist = require('./proxylist');
const embed = require('./embed');

vault.init(() => tmp);
proxylist.init(() => tmp);

let n = 0;
function ok(name) { n += 1; console.log('  OK', name); }

// ---- Coffre ----
vault.upsertEntry('s1', { title: 'Banque', url: 'https://b.fr', login: 'u', password: 'p1' });
let lst = vault.listEntries('s1', {});
ok('s1 a 1 entree : ' + lst.entries.length);
assert.strictEqual(lst.entries[0].password, '', 'masque par defaut');
let r = vault.listEntries('s1', { withPasswords: true });
assert.strictEqual(r.entries[0].password, 'p1');
ok('withPasswords=true dechiffre');
const sl = vault.setLock('s1', { newPassword: 'motdepasse1' });
assert.ok(sl.ok && sl.locked);
// le coffre reste deverrouille dans la session (cle en memoire)...
assert.strictEqual(vault.state('s1').unlocked, true);
ok('coffre verrouille, session ouverte');
// ...puis se referme au verrouillage manuel
vault.lock('s1');
assert.strictEqual(vault.state('s1').unlocked, false);
ok('verrouillage manuel');
assert.ok(!vault.unlock('s1', 'faux').ok);
assert.ok(vault.unlock('s1', 'motdepasse1').ok);
ok('unlock mot de passe correct');
const dec = vault.getDecrypted('s1', vault.listEntries('s1', {}).entries[0].id);
assert.strictEqual(dec.password, 'p1');
ok('dechiffrement apres unlock');
vault.upsertEntry('s1', { title: 'Z', url: 'https://z.ai', login: 'u2', password: 'p2' });
assert.strictEqual(vault.listEntries('s1', {}).entries.length, 2);
ok('ajout possible apres unlock');
const rm = vault.setLock('s1', { remove: true, currentPassword: 'motdepasse1' });
assert.ok(rm.ok && !rm.locked);
ok('retrait du mot de passe maitre');
assert.strictEqual(vault.listEntries('s1', {}).entries.length, 2);
ok('entrees conservees apres retrait du verrou');
// voie « coffre verrouille + mot de passe actuel » : on reverrouille, puis on
// change le mot de passe sans deverrouillage prealable — les entrees suivent.
vault.setLock('s1', { newPassword: 'motdepasse2' });
vault.lock('s1');
const changed = vault.setLock('s1', { newPassword: 'motdepasse3', currentPassword: 'motdepasse2' });
assert.ok(changed.ok, 'changement de mot de passe coffre ferme');
assert.ok(vault.unlock('s1', 'motdepasse3').ok, 'nouveau mot de passe actif');
assert.strictEqual(vault.listEntries('s1', {}).entries.length, 2, 'entrees conservees au changement');
ok('changement de mot de passe a froid, entrees conservees');
vault.removeVault('s1');
assert.strictEqual(vault.state('s1').exists, false);
ok('suppression du coffre');
// ---- Liste de proxys ----
const p1 = proxylist.parseLines('1.2.3.4:8080\nbogus\n5.6.7.8:3128\n', 'http');
assert.strictEqual(p1.length, 2);
ok('parseLines ip:port');
const p2 = proxylist.parseLines('socks5://1.1.1.1:1080\nhttp://2.2.2.2:80\n3.3.3.3:9\n', 'http');
assert.strictEqual(p2.length, 3);
assert.strictEqual(p2[0].proto, 'socks5');
ok('parseLines scheme://');
const dd = proxylist.dedupe([...p1, ...p1, ...p2]);
assert.strictEqual(dd.length, 5);
ok('dedoublonnage');
const il = proxylist.interleave([['a1', 'a2'], ['b1']]);
assert.deepStrictEqual(il, ['a1', 'b1', 'a2']);
ok('entrelacement equitable');

// ---- Gardes integration ----
if (process.platform !== 'win32') {
  assert.strictEqual(embed.available(), false);
  assert.strictEqual(embed.listWindows().ok, false);
  assert.strictEqual(embed.embedByTid(null, 42, {}).ok, false);
  assert.strictEqual(embed.detachAll().ok, true);
  assert.strictEqual(embed.pickStart(null, null, null, null).ok, false);
  ok('gardes embed hors Windows');
} else {
  ok('embed natif : gardes sautes sous Windows');
}

console.log('TEST_MODULES_OK (' + n + ' assertions)');
fs.rmSync(tmp, { recursive: true, force: true });
