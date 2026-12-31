"""Épreuves du format v2 : JSON canonique RFC 8785, hachages à domaine séparé, marqueur
de format et refus des journaux v1, arbre de Merkle et divulgation sélective, titres de
session scellés, certificat d'effacement, restauration avec rejeu des destructions,
ancrage chez un registre de transparence (faux registre local, vraies clés).

Trials of format v2: RFC 8785 canonical JSON, domain-separated hashes, format marker
and refusal of v1 journals, Merkle tree and selective disclosure, sealed session
titles, erasure certificate, restoration with replay of destructions, anchoring at a
transparency log (a local mock log, real keys).
"""
import base64
import hashlib
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

from triade import anchor, backup, crypto, fsinfo, merkle
from triade.journal import FORMAT_MARKER, Journal, JournalError, PayloadError, canonical_json, entry_hash, manifest_hash
from triade.sessions import KeyDestroyed, SessionStore

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _home(prefix="triade-v2-"):
    d = tempfile.mkdtemp(prefix=prefix)
    return d, os.path.join(d, "home")


class TestJcs(unittest.TestCase):
    def test_rfc8785_sample(self):
        # RFC 8785 §3.2.2, la partie sans flottants · the float-free part
        sample = {"literals": [None, True, False], "string": "€$" + chr(15) + "\nA'B\"\\\\\"/"}
        self.assertEqual(canonical_json(sample), '{"literals":[null,true,false],"string":"€$\\u000f\\nA\'B\\"\\\\\\\\\\"/"}')

    def test_keys_sort_by_utf16_code_units(self):
        # Le tri suit les unités UTF-16 (ECMAScript), pas les points de code : la clé
        # astronomique (😀, paire de substituts D83D DE00) passe avant U+FB33.
        # Keys sort by UTF-16 code units (ECMAScript), not code points: the astral key
        # (😀, surrogate pair D83D DE00) comes before U+FB33.
        obj = {"€": 1, "\r": 1, "\ufb33": 1, "1": 1, "😀": 1, "\u0080": 1, "<": 1, "\ufffe": 1, "": 0, "aa": 2, "ab": 2, "a": 1}
        expected = '{"":0,"\\r":1,"1":1,"<":1,"a":1,"aa":2,"ab":2,"\x80":1,"€":1,"😀":1,"\ufb33":1,"\ufffe":1}'
        self.assertEqual(canonical_json(obj), expected)
        self.assertNotEqual(canonical_json(obj), json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")))

    def test_ijson_refusals(self):
        for bad in ({"f": 1.0}, {"i": 2 ** 53}, {"i": -(2 ** 53) - 1}, {"k": "\ud800"}, {1: "x"}):
            with self.assertRaises(PayloadError, msg=repr(bad)):
                canonical_json(bad)
        self.assertEqual(canonical_json({"i": 2 ** 53 - 1}), '{"i":9007199254740991}')

    def test_cross_check_with_ecmascript_canonicalizer(self):
        # L'échantillon de la RFC, en Node, par le canonicaliseur de l'annexe A · the RFC's sample under Node's Appendix A canonicalizer
        if not shutil.which("node"):
            self.skipTest("node absent")
        src = (
            "var canonicalize=function(o){var b='';(function s(x){if(x===null||typeof x!=='object'){b+=JSON.stringify(x);return;}"
            "if(Array.isArray(x)){b+='[';x.forEach(function(e,i){if(i)b+=',';s(e);});b+=']';return;}"
            "b+='{';var n=false;Object.keys(x).sort().forEach(function(p){if(n)b+=',';n=true;b+=JSON.stringify(p);b+=':';s(x[p]);});b+='}';})(o);return b;};"
            "process.stdout.write(canonicalize(JSON.parse(require('fs').readFileSync(0,'utf8'))));"
        )
        obj = {"€": "é", "\ufb33": "x", "😀": "y", "\r": "z", "1": "<>&", "n": [1, True, None, {"é": "à"}]}
        out = subprocess.run(["node", "-e", src], input=json.dumps(obj, ensure_ascii=False), capture_output=True, text=True, check=True).stdout
        self.assertEqual(canonical_json(obj), out)


class TestDomainSeparation(unittest.TestCase):
    def test_hashes_are_tagged(self):
        prev, body = "0" * 64, {"seq": 1, "ts": "t", "type": "x", "stream": "s", "prev": "0" * 64, "payload": {}}
        h = entry_hash(prev, body)
        bare = hashlib.sha256(prev.encode() + canonical_json(body).encode()).hexdigest()
        self.assertNotEqual(h, bare)
        self.assertEqual(h, crypto.domain_hash("entry", prev.encode() + canonical_json(body).encode()).hex())
        self.assertNotEqual(crypto.domain_hash("entry", b"d"), crypto.domain_hash("manifest", b"d"))
        self.assertNotEqual(crypto.domain_hash("entry", b"d"), crypto.domain_hash("entr", b"y\x00d"))  # le séparateur 0x00 empêche l'ambiguïté · the 0x00 separator prevents ambiguity
        self.assertEqual(manifest_hash(prev, body), crypto.domain_hash("manifest", prev.encode() + canonical_json(body).encode()).hex())

    def test_merkle_domains_differ_from_entries(self):
        self.assertNotEqual(merkle.leaf_hash("ab" * 32), merkle.node_hash(merkle.leaf_hash("ab" * 32), merkle.leaf_hash("cd" * 32)))
        self.assertEqual(len(merkle.empty_root()), 32)


class TestFormatMarker(unittest.TestCase):
    def test_new_journal_carries_the_marker(self):
        d, home = _home()
        try:
            j = Journal(home)
            with open(os.path.join(home, "journal", "FORMAT"), "rb") as fh:
                self.assertEqual(fh.read(), b"TRIADE-2\n")
            self.assertEqual(j.format_version(), 2)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_v1_journal_is_refused_by_name(self):
        # Un journal de format v1 (ni marqueur, ni racine de Merkle) se refuse, nommé —
        # jamais lu comme v2 ni « vérifié » à tort.
        # A format v1 journal (no marker, no Merkle root) is refused by name — never read
        # as v2 nor "verified" wrongly.
        d, home = _home()
        try:
            os.makedirs(os.path.join(home, "journal"), mode=0o700)
            line = json.dumps({"seq": 1, "ts": "t", "type": "x", "stream": "system", "prev": "0" * 64, "payload": {}, "hash": "f" * 64}, sort_keys=True, separators=(",", ":"))
            with open(os.path.join(home, "journal", "seg-00000001.jl"), "w") as fh:
                fh.write(line + "\n")
            with self.assertRaises(JournalError) as ctx:
                Journal(home)
            self.assertIn("format v1", str(ctx.exception))
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_foreign_manifest_version_is_refused(self):
        d, home = _home()
        try:
            j = Journal(home)
            with j:
                j.append("x", {"a": 1})
                j.seal()
            path = os.path.join(home, "journal", "manifests.jl")
            m = json.loads(open(path).read())
            m["v"] = 1
            with open(path, "w") as fh:
                fh.write(canonical_json(m) + "\n")
            with self.assertRaises(JournalError) as ctx:
                Journal(home).verify()
            self.assertIn("declares format 1", str(ctx.exception))
        finally:
            shutil.rmtree(d, ignore_errors=True)


class TestMerkleProofs(unittest.TestCase):
    def _sealed(self, n):
        d, home = _home()
        j = Journal(home, max_entries=max(n, 1))
        with j:
            for i in range(n):
                j.append("t", {"i": i})
            j.seal()
        return d, j

    def test_manifest_carries_merkle_root_and_every_entry_proves(self):
        for n in (1, 2, 3, 7, 8, 9, 33):
            d, j = self._sealed(n)
            try:
                m = j.manifests()[0]
                hashes = [o["hash"] for o in j.iter_entries()]
                self.assertEqual(m["merkle_root"], merkle.root_of(hashes).hex())
                pub = j.public_key()
                for seq in range(1, n + 1):
                    pr = j.proof(seq)
                    self.assertEqual(len(pr["merkle_path"]), (n - 1).bit_length() if n > 1 else 0)
                    rep = Journal.verify_proof(pr, pub)
                    self.assertTrue(rep.ok, rep.errors)
                    self.assertTrue(merkle.verify_proof(hashes[seq - 1], pr["merkle_path"], m["merkle_root"]))
            finally:
                shutil.rmtree(d, ignore_errors=True)

    def test_forged_entry_or_path_fails(self):
        d, j = self._sealed(9)
        try:
            pub = j.public_key()
            pr = j.proof(4)
            forged = json.loads(json.dumps(pr))
            forged["entry"]["payload"]["i"] = 999
            rep = Journal.verify_proof(forged, pub)
            self.assertFalse(rep.ok)
            self.assertTrue(any("hash mismatch" in e for e in rep.errors))
            forged2 = json.loads(json.dumps(pr))
            forged2["merkle_path"][0]["hash"] = "00" * 32
            self.assertFalse(Journal.verify_proof(forged2, pub).ok)
            self.assertFalse(Journal.verify_proof(pr, None).ok)  # sans clé attendue, la preuve n'est liée à personne · without an expected key, the proof binds to no one
            other = bytes.fromhex("11" * 32)
            self.assertFalse(Journal.verify_proof(pr, other).ok)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_proof_is_small_and_discloses_one_entry(self):
        d, j = self._sealed(64)
        try:
            pr = j.proof(40)
            self.assertLess(len(json.dumps(pr)), 2 * 1024 + len(json.dumps(pr["entry"])))
            self.assertNotIn('"i": 0,', json.dumps(pr))  # les autres entrées ne partent pas · the other entries do not leave
            self.assertEqual(pr["entry"]["seq"], 40)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_tampered_merkle_root_detected_at_verify(self):
        d, j = self._sealed(5)
        try:
            path = os.path.join(j.home, "journal", "manifests.jl")
            m = json.loads(open(path).read())
            m["merkle_root"] = "00" * 32
            open(path, "w").write(canonical_json(m) + "\n")
            rep = Journal(j.home).verify()
            self.assertFalse(rep.ok)
            self.assertTrue(any("Merkle" in e or "hash mismatch" in e for e in rep.errors))
        finally:
            shutil.rmtree(d, ignore_errors=True)


class TestSealThenReopen(unittest.TestCase):
    def test_append_after_reopening_a_just_sealed_journal(self):
        # Régression : le segment actif vide, ouvert dans un nouveau processus, enchaînait
        # sur zéro au lieu du dernier hachage scellé.
        # Regression: an empty active segment, opened in a new process, chained onto zero
        # instead of the last sealed hash.
        d, home = _home()
        try:
            j = Journal(home)
            with j:
                j.append("a", {"i": 1})
                j.append("b", {"i": 2})
                j.seal()
            j2 = Journal(home)  # un autre objet, comme un autre processus · another object, like another process
            with j2:
                e = j2.append("c", {"i": 3})
            self.assertEqual(e.prev, j.manifests()[0]["last_hash"])
            self.assertTrue(Journal(home).verify().ok)
        finally:
            shutil.rmtree(d, ignore_errors=True)


class TestSealedTitlesAndErasure(unittest.TestCase):
    def test_title_never_in_the_clear(self):
        d, home = _home()
        try:
            j = Journal(home)
            st = SessionStore(j)
            st.setup_file()
            st.unlock()
            sid = st.create("s-1", "Projet confidentiel")
            st.append_turn(sid, "user", "bonjour")
            raw = open(os.path.join(home, "journal", "seg-00000001.jl"), "rb").read()
            self.assertNotIn(b"Projet confidentiel", raw)
            self.assertEqual(st.title(sid), "Projet confidentiel")
            self.assertEqual(st.list()[0]["title"], "Projet confidentiel")
            st.lock()
            listed = st.list()[0]
            self.assertNotIn("title", listed)
            self.assertTrue(listed["title_sealed"])
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_erasure_certificate_names_the_medium(self):
        d, home = _home()
        try:
            j = Journal(home)
            st = SessionStore(j)
            st.setup_file()
            st.unlock()
            sid = st.create("s-2", "t")
            seq = st.destroy(sid)
            e = next(o for o in j.iter_entries() if o["seq"] == seq)
            p = e["payload"]
            self.assertEqual(e["type"], "session.key.destroyed")
            self.assertEqual(p["method"], "overwrite-then-unlink")
            self.assertEqual(p["bytes"], 60)
            self.assertIn(p["residue_risk"], ("none", "low", "copy-on-write", "flash", "unknown"))
            self.assertTrue(p["key_filesystem"])
            self.assertFalse(os.path.exists(os.path.join(home, "keys", "sessions", "s-2.wrapped")))
            with self.assertRaises(KeyDestroyed):
                st.resume(sid)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_fsinfo_reads_the_mount_table(self):
        info = fsinfo.erasure_risk("/")
        self.assertIn(info["residue"], ("none", "low", "copy-on-write", "flash", "unknown"))
        self.assertTrue(info["filesystem"])
        self.assertEqual(fsinfo.erasure_risk("/proc/self")["filesystem"], "proc")


class TestRestoreReplaysDestructions(unittest.TestCase):
    def test_restored_backup_keeps_an_erased_session_unreadable(self):
        # La boucle de suppression se ferme : un export ne porte jamais de clés ; une
        # clé revenue d'une sauvegarde ANTÉRIEURE à l'effacement est retirée au
        # restauration par rejeu du certificat de destruction.
        # The erasure loop closes: an export never carries keys; a key come back from a
        # backup OLDER than the erasure is removed at restoration by replaying the
        # destruction certificate.
        d, home = _home()
        try:
            j = Journal(home)
            st = SessionStore(j)
            st.setup_file()
            st.unlock()
            sid = st.create("s-3", "secret")
            st.append_turn(sid, "user", "des mots à effacer")
            with j:
                j.seal()
            export = os.path.join(d, "export.bin")
            backup.export_journal(j, export)
            self.assertNotIn(b"des mots", open(export, "rb").read())
            # une sauvegarde COMPLÈTE (clés comprises) prise avant l'effacement · a FULL backup (keys included) taken before the erasure
            old_keys = os.path.join(d, "old-keys")
            shutil.copytree(os.path.join(home, "keys"), old_keys)
            self.assertTrue(os.path.exists(os.path.join(old_keys, "sessions", "s-3.wrapped")))
            st.destroy(sid)
            with open(export, "rb") as fh:
                self.assertNotIn(b"identity.seed", fh.read())
                self.assertNotIn(b"kek.bin", fh.read())
            fresh = os.path.join(d, "fresh")
            res = backup.restore_export(export, fresh, keys_dir=old_keys, tombstones_from=j)
            self.assertTrue(res["verified"], res["errors"])
            self.assertEqual(res["tombstones_replayed"], [{"sid": "s-3", "destroyed_at_seq": res["tombstones_replayed"][0]["destroyed_at_seq"]}] if res["tombstones_replayed"] else [])
            self.assertFalse(os.path.exists(os.path.join(old_keys, "sessions", "s-3.wrapped")))
            # les entrées chiffrées restent, la chaîne se vérifie, le contenu est illisible
            # the encrypted entries stay, the chain verifies, the content is unreadable
            j2 = Journal(fresh)
            self.assertFalse(j2.has_private_key())  # aucune clé ne revient · no key comes back
            self.assertTrue(j2.verify(expected_pubkey=j.public_key()).ok)  # la clé publique attendue, hors de la sauvegarde · the expected key, off the backup
            st2 = SessionStore(j2)
            st2.unlock(kek_file=os.path.join(old_keys, "kek.bin"))
            with self.assertRaises(KeyDestroyed):
                st2.resume(sid)
            # restaurer au-dessus d'un journal non vide : refus · restoring over a non-empty journal: refused
            with self.assertRaises(JournalError):
                backup.restore_export(export, fresh)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_broken_export_chain_writes_nothing(self):
        d, home = _home()
        try:
            j = Journal(home)
            with j:
                j.append("a", {"x": 1})
                j.append("b", {"x": 2})
            export = os.path.join(d, "e.bin")
            backup.export_journal(j, export)
            data = open(export, "rb").read().replace(b'"x":1', b'"x":9', 1)
            open(export, "wb").write(data)
            target = os.path.join(d, "target")
            with self.assertRaises(JournalError):
                backup.restore_export(export, target)
            self.assertFalse(os.path.exists(os.path.join(target, "journal", "seg-00000001.jl")))
        finally:
            shutil.rmtree(d, ignore_errors=True)


# ---------------------------------------------------------------- le faux registre · the mock log
class _MockRekor:
    """Un registre Rekor local : API v1, preuves en hexadécimal (comme le registre public),
    clé ECDSA P-256 réelle, point de contrôle au format « note », estampilles signées.
    A local Rekor log: v1 API, hexadecimal proofs (like the public log), a real ECDSA
    P-256 key, a note-format checkpoint, signed entry timestamps."""

    def __init__(self):
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.hazmat.primitives import serialization
        self.priv = ec.generate_private_key(ec.SECP256R1())
        self.pem = self.priv.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()
        self.entries = []
        self.tree_id = "123456789"
        log = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _send(self, code, obj):
                body = obj.encode() if isinstance(obj, str) else json.dumps(obj).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path.startswith("/api/v1/log/publicKey"):
                    return self._send(200, json.dumps(log.pem))
                if self.path.startswith("/api/v1/log/proof"):
                    q = dict(p.split("=") for p in self.path.split("?")[1].split("&"))
                    first, second = int(q["firstSize"]), int(q["lastSize"])
                    return self._send(200, {"rootHash": log.root(second).hex(), "treeSize": second,
                                            "hashes": [h.hex() for h in log.consistency(first, second)]})
                if self.path.startswith("/api/v1/log/entries"):
                    q = dict(p.split("=") for p in self.path.split("?")[1].split("&"))
                    idx = int(q["logIndex"])
                    if idx >= len(log.entries):
                        return self._send(404, "not found")
                    return self._send(200, {log.uuid(idx): log.entry_response(idx)})
                if self.path.startswith("/api/v1/log"):
                    return self._send(200, {"treeID": log.tree_id, "treeSize": len(log.entries), "rootHash": log.root(len(log.entries)).hex(),
                                            "signedTreeHead": log.checkpoint(len(log.entries)), "inactiveShards": []})
                return self._send(404, "not found")

            def do_POST(self):
                n = int(self.headers.get("Content-Length", 0))
                payload = json.loads(self.rfile.read(n))
                canonical = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
                log.entries.append(canonical)
                idx = len(log.entries) - 1
                log.sth[idx] = (log.root(len(log.entries)), len(log.entries))
                return self._send(201, log.entry_response(idx, with_uuid=True))

        self.sth = {}
        self.server = http.server.HTTPServer(("127.0.0.1", 0), H)
        self.url = "http://127.0.0.1:%d" % self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    # RFC 6962 (SHA-256), en hexadécimal comme le registre public · in hexadecimal like the public log
    def leaf(self, i):
        return hashlib.sha256(b"\x00" + self.entries[i]).digest()

    def mth(self, lo, hi):
        """MTH de [lo, hi) par la définition récursive de la RFC · MTH of [lo, hi) by the RFC's recursive definition."""
        n = hi - lo
        if n == 1:
            return self.leaf(lo)
        k = 1 << ((n - 1).bit_length() - 1)  # la plus grande puissance de deux < n · the largest power of two < n
        return hashlib.sha256(b"\x01" + self.mth(lo, lo + k) + self.mth(lo + k, hi)).digest()

    def root(self, size):
        return self.mth(0, size) if size else hashlib.sha256(b"").digest()

    def path(self, index, size, lo=None):
        """Chemin d'inclusion par la construction récursive (indépendante du vérificateur) ·
        an inclusion path by the recursive construction (independent of the verifier)."""
        lo = 0 if lo is None else lo
        n = size - lo
        if n == 1:
            return []
        k = 1 << ((n - 1).bit_length() - 1)
        if index < lo + k:
            return self.path(index, lo + k, lo) + [self.mth(lo + k, size)]
        return self.path(index, size, lo + k) + [self.mth(lo, lo + k)]  # du bas vers le haut · bottom-up

    def consistency(self, first, second):
        """SUBPROOF selon RFC 9162 §2.1.4.1, par la définition récursive · SUBPROOF per RFC 9162 §2.1.4.1, by the recursive definition."""
        mth = self.mth

        def subproof(m, n, lo, b):
            if m == n:
                return [] if b else [mth(lo, lo + m)]
            k = 1
            while k * 2 < n:
                k *= 2
            if m <= k:
                return subproof(m, k, lo, b) + [mth(lo + k, lo + n)]
            return subproof(m - k, n - k, lo + k, False) + [mth(lo, lo + k)]

        def proof(m, n):
            if m == n:
                return []
            return subproof(m, n, 0, True)  # PROOF(m, D_n) = SUBPROOF(m, D_n, true) — RFC 9162 §2.1.4.1

        return proof(first, second)

    def checkpoint(self, size):
        text = "rekor.mock - %s\n%d\n%s\n" % (self.tree_id, size, base64.b64encode(self.root(size)).decode())
        der = self.priv.sign(text.encode(), ec_sha256())
        hint = hashlib.sha256(self.priv.public_key().public_bytes(serialization_der(), spki_format())).digest()[:4]
        return text + "\n— rekor.mock " + base64.b64encode(hint + der).decode() + "\n"

    def uuid(self, idx):
        return hashlib.sha256(self.leaf(idx)).hexdigest()

    def entry_response(self, idx, with_uuid=False):
        ip = {"logIndex": idx, "treeSize": len(self.entries), "rootHash": self.root(len(self.entries)).hex(),
              "hashes": [h.hex() for h in self.path(idx, len(self.entries))]}
        body = self.entries[idx]
        envelope = json.dumps({"body": base64.b64encode(body).decode(), "integratedTime": 1700000000 + idx, "logID": self.tree_id, "logIndex": idx},
                              sort_keys=True, separators=(",", ":")).encode()
        sig = self.priv.sign(envelope, ec_sha256())
        resp = {"body": base64.b64encode(body).decode(), "logIndex": idx, "integratedTime": 1700000000 + idx, "logID": self.tree_id,
                "verification": {"inclusionProof": ip, "signedEntryTimestamp": base64.b64encode(sig).decode()}}
        if with_uuid:
            resp["uuid"] = self.uuid(idx)
        return resp

    def stop(self):
        self.server.shutdown()
        self.server.server_close()


def ec_sha256():
    from cryptography.hazmat.primitives import hashes
    from cryptography.hazmat.primitives.asymmetric import ec
    return ec.ECDSA(hashes.SHA256())


def serialization_der():
    from cryptography.hazmat.primitives import serialization
    return serialization.Encoding.DER


def spki_format():
    from cryptography.hazmat.primitives import serialization
    return serialization.PublicFormat.SubjectPublicKeyInfo


class TestRekor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not anchor._EC:
            raise unittest.SkipTest("la bibliothèque cryptography est absente · the cryptography library is absent")
        cls.log = _MockRekor()
        cls.d, cls.home = _home()
        cls.j = Journal(cls.home, max_entries=4)
        with cls.j:
            for i in range(9):
                cls.j.append("act", {"i": i})
            cls.j.seal()
        cls.manifest = dict(cls.j.manifests()[-1])
        cls.manifest["pubkey"] = cls.j.public_key().hex()
        cls.j._load_keys()
        cls.seed = cls.j._seed

    @classmethod
    def tearDownClass(cls):
        cls.log.stop()
        shutil.rmtree(cls.d, ignore_errors=True)

    def test_01_submit_and_verify_end_to_end(self):
        receipt = anchor.rekor_submit(self.manifest, url=self.log.url, seed=self.seed)
        self.assertIn("logIndex", receipt)
        self.assertEqual(receipt["logIndex"], 0)
        res = anchor.rekor_verify(receipt, self.manifest["hash"], url=self.log.url, pem=self.log.pem)
        self.assertTrue(res["ok"], res)
        self.assertTrue(all(v is True for v in res["checks"].values()), res["checks"])

    def test_02_verify_after_the_log_grew_consistency_proof(self):
        # d'autres entrées arrivent, puis un second manifeste : la preuve de cohérence rattache l'ancienne racine
        # other entries arrive, then a second manifest: the consistency proof binds the old root
        anchor.rekor_submit(self.manifest, url=self.log.url, seed=self.seed)
        with self.j:
            for i in range(3):
                self.j.append("act2", {"i": i})
            self.j.seal()
        m2 = dict(self.j.manifests()[-1])
        m2["pubkey"] = self.j.public_key().hex()
        r2 = anchor.rekor_submit(m2, url=self.log.url, seed=self.seed)
        res2 = anchor.rekor_verify(r2, m2["hash"], url=self.log.url, pem=self.log.pem)
        self.assertTrue(res2["ok"], res2)
        r1 = anchor.rekor_submit(self.manifest, url=self.log.url, seed=self.seed)
        res1 = anchor.rekor_verify(r1, self.manifest["hash"], url=self.log.url, pem=self.log.pem)
        self.assertTrue(res1["ok"], res1)

    def test_03_wrong_manifest_or_forged_log_is_caught(self):
        receipt = anchor.rekor_submit(self.manifest, url=self.log.url, seed=self.seed)
        res = anchor.rekor_verify(receipt, "00" * 32, url=self.log.url, pem=self.log.pem)
        self.assertFalse(res["ok"])
        self.assertFalse(res["checks"]["hash_matches"])
        bad = dict(receipt)
        bad["logIndex"] = 999
        self.assertFalse(anchor.rekor_verify(bad, self.manifest["hash"], url=self.log.url, pem=self.log.pem)["ok"])
        # une autre clé dite « celle du registre » : le point de contrôle ne se vérifie plus
        # another key said to be "the log's": the checkpoint no longer verifies
        from cryptography.hazmat.primitives.asymmetric import ec
        other = ec.generate_private_key(ec.SECP256R1()).public_key().public_bytes(serialization_der(), spki_format())
        other_pem = "-----BEGIN PUBLIC KEY-----\n" + base64.encodebytes(other).decode() + "-----END PUBLIC KEY-----\n"
        res_other = anchor.rekor_verify(receipt, self.manifest["hash"], url=self.log.url, pem=other_pem)
        self.assertFalse(res_other["ok"])
        self.assertFalse(res_other["checks"]["checkpoint_signature"])

    def test_04_consistency_proof_verifier_against_independent_generator(self):
        log = self.log
        for first in (1, 2, 3, 5, 8, 13):
            for second in (first + 1, first + 2, first + 7):
                n = second
                while len(log.entries) < n:
                    log.entries.append(json.dumps({"kind": "filler", "n": len(log.entries)}, sort_keys=True).encode())
                proof = [h.hex() for h in log.consistency(first, n)]
                ok = anchor.verify_consistency(first, n, log.root(first), proof, log.root(n))
                self.assertTrue(ok, "consistency %d -> %d" % (first, n))
                if len(proof) > 1:
                    self.assertFalse(anchor.verify_consistency(first, n, log.root(first), proof[:-1], log.root(n)))

    def test_05_checkpoint_note_format(self):
        good = self.log.checkpoint(5)
        self.assertTrue(anchor.checkpoint(good, "rekor.mock", self.log.pem))
        self.assertFalse(anchor.checkpoint(good.replace("\n5\n", "\n6\n"), "rekor.mock", self.log.pem))
        self.assertFalse(anchor.checkpoint(good[:-10], "rekor.mock", self.log.pem))

    def test_06_inclusion_proof_tampering(self):
        receipt = anchor.rekor_submit(self.manifest, url=self.log.url, seed=self.seed)
        ip = receipt["verification"]["inclusionProof"]
        self.assertTrue(anchor.verify_inclusion(base64.b64decode(receipt["body"]), ip["logIndex"], ip["treeSize"], ip["hashes"], bytes.fromhex(ip["rootHash"])))
        hashes = list(ip["hashes"])
        hashes[0] = "00" * 32
        self.assertFalse(anchor.verify_inclusion(base64.b64decode(receipt["body"]), ip["logIndex"], ip["treeSize"], hashes, bytes.fromhex(ip["rootHash"])))

    def test_07_ed25519_spki_pem(self):
        pem = anchor.ed25519_public_pem(bytes.fromhex(self.manifest["pubkey"]))
        from cryptography.hazmat.primitives import serialization
        key = serialization.load_pem_public_key(pem.encode())
        self.assertEqual(key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw).hex(), self.manifest["pubkey"])


class TestCliV2(unittest.TestCase):
    def test_anchor_refused_inside_home_and_written_outside(self):
        d, home = _home()
        try:
            env = dict(os.environ, PYTHONPATH=ROOT)
            def cli(*a):
                return subprocess.run([sys.executable, "-m", "triade", "--home", home, *a], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(cli("init", "--allow-ephemeral").returncode, 0)
            cli("append", "x", "a=1")
            inside = os.path.join(home, "anchor.json")
            r = cli("anchor", "--out", inside)
            self.assertEqual(r.returncode, 2)
            self.assertIn("OUTSIDE", r.stderr)
            outside = os.path.join(d, "elsewhere", "anchor.json")
            self.assertEqual(cli("anchor", "--out", outside).returncode, 0)
            from triade.journal import Journal as _J
            # la tête de l'ancre est celle du journal (l'entrée identity.genesis entre désormais à la naissance) · the anchor's head is the journal's (the identity.genesis entry now enters at birth)
            self.assertEqual(json.load(open(outside))["head_seq"], _J(home).head()[0])
            self.assertEqual(json.load(open(outside))["public_key"], cli("key").stdout.strip())  # la clé voyage avec l'ancre · the key travels with the anchor
            # preuve d'inclusion en ligne de commande · an inclusion proof from the command line
            cli("seal")
            pf = os.path.join(d, "proof.json")
            pub = json.load(open(outside))["public_key"]
            self.assertEqual(cli("proof", "1", "--out", pf).returncode, 0)
            self.assertEqual(cli("verify-proof", pf, "--pubkey", pub).returncode, 0)
            self.assertNotEqual(cli("verify-proof", pf, "--pubkey", "00" * 32).returncode, 0)
            # un TIERS n'a aucun domicile : la preuve et la clé publique suffisent (défaut nommé en écrivant le quickstart
            # public : la référence exigeait un domicile) · a THIRD PARTY has no home: the proof and the public key are enough
            # (a fault named while writing the public quickstart: the reference demanded a home)
            nowhere = os.path.join(d, "no-such-home")
            third = subprocess.run([sys.executable, "-m", "triade", "--home", nowhere, "verify-proof", pf, "--pubkey", pub], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(third.returncode, 0, third.stderr)
            self.assertTrue(json.loads(third.stdout)["ok"])
            third_bad = subprocess.run([sys.executable, "-m", "triade", "--home", nowhere, "verify-proof", pf, "--pubkey", "00" * 32], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertNotEqual(third_bad.returncode, 0)
            # la voie Python pur se choisit explicitement, jamais par l'environnement · the pure route is chosen explicitly, never by the environment
            r = subprocess.run([sys.executable, "-m", "triade", "--backend", "python", "--home", home, "doctor"], cwd=ROOT, env=env, capture_output=True, text=True)
            out = json.loads(r.stdout)
            self.assertEqual(out["backend"], "python")
            self.assertFalse(out["constant_time"])
            self.assertTrue(any("temps constant" in w for w in out["warnings"]))
            r = subprocess.run([sys.executable, "-m", "triade", "--backend", "nonsense", "--home", home, "doctor"], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(r.returncode, 2)
        finally:
            shutil.rmtree(d, ignore_errors=True)

    def test_import_cli(self):
        d, home = _home()
        try:
            env = dict(os.environ, PYTHONPATH=ROOT)
            def cli(*a):
                return subprocess.run([sys.executable, "-m", "triade", "--home", home, *a], cwd=ROOT, env=env, capture_output=True, text=True)
            self.assertEqual(cli("init", "--allow-ephemeral").returncode, 0)
            cli("append", "x", "a=1")
            ex = os.path.join(d, "export.bin")
            self.assertEqual(cli("export", "--out", ex).returncode, 0)
            fresh = os.path.join(d, "fresh")
            r = cli("import", "--from", ex, "--to", fresh)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(json.loads(r.stdout)["verified"])
            self.assertFalse(os.path.exists(os.path.join(fresh, "keys", "identity.seed")))
        finally:
            shutil.rmtree(d, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
