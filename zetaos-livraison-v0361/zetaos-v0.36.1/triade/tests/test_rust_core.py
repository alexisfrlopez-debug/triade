"""Épreuves croisées : le cœur Rust (`triade-rs`) contre l'implantation Python de référence.
La suite gelée tenue par Rust ; un journal écrit par Python, vérifié pareil par les deux ;
la preuve d'une entrée produite par l'un, vérifiée par l'autre ; cinq altérations nommées
pareil. Sans le binaire Rust sur la machine, l'épreuve se saute, dite.

Crossed trials: the Rust core (`triade-rs`) against the Python reference implementation.
The frozen suite held by Rust; a journal written by Python, verified alike by both; one
entry's proof produced by either, verified by the other; five alterations named alike.
Without the Rust binary on the machine, the trial skips, stated.
"""
import json
import os
import shutil
import subprocess
import tempfile
import stat
import unittest

from triade.journal import Journal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BINARY = None
for _profile in ("release", "debug"):
    _p = os.path.join(ROOT, "..", "triade-rs", "target", _profile, "triade-rs")
    if os.path.isfile(_p) and os.access(_p, os.X_OK):
        BINARY = os.path.abspath(_p)
        break
WHY = "le binaire triade-rs n'est pas construit sur cette machine (cargo build --release dans triade-rs/) · the triade-rs binary is not built on this machine (cargo build --release in triade-rs/)"


def _run(*args, home=None):
    p = subprocess.run([BINARY, *args], capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout, p.stderr


@unittest.skipUnless(BINARY, WHY)
class TestRustCore(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="triade-rs-x-")
        cls.home = os.path.join(cls.d, "home")
        j = Journal(cls.home, max_entries=20)
        with j:
            j.ensure_identity()
            for i in range(5):
                j.append("act", {"i": i})
            j.seal()
            from triade.sessions import SessionStore
            store = SessionStore(j)
            store.setup_file()
            store.unlock()
            sid = store.create("s-x")
            store.append_turn(sid, "user", "Bonjour")
            store.destroy(sid)
            for i in range(6, 9):
                j.append("act", {"i": i})
            j.seal()
            j.append("act", {"i": 9})
            cls.manifest_hash = j.manifests()[-1]["hash"]
        cls.pub = open(os.path.join(cls.home, "keys", "identity.pub"), "rb").read().hex()
        cls.python = Journal(cls.home).verify().as_dict()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def test_01_the_frozen_suite_is_held_by_rust(self):
        rc, out, _ = _run("conformity", "--vectors", os.path.join(ROOT, "..", "conformity", "vectors"))
        v = json.loads(out)
        self.assertEqual(rc, 0, v)
        self.assertTrue(v["ok"])
        self.assertEqual(v["failures"], [])
        self.assertGreaterEqual(v["total"], 40)

    def test_02_both_implementations_verify_a_python_journal_alike(self):
        rc, out, _ = _run("verify", "--home", self.home)
        r = json.loads(out)
        self.assertEqual(rc, 0, r)
        for k in ("ok", "entries", "segments", "sealed", "head_seq", "head_hash", "last_manifest_hash", "signed", "errors"):
            self.assertEqual(r[k], self.python[k], k)
        self.assertEqual(r["last_manifest_hash"], self.manifest_hash)

    def test_03_proofs_cross_over_and_a_forged_one_fails(self):
        rc, out, _ = _run("proof", "--home", self.home, "--seq", "3")
        self.assertEqual(rc, 0)
        rs_proof = json.loads(out)
        from triade.journal import canonical_json
        py_proof = Journal(self.home).proof(3)
        self.assertEqual(canonical_json(rs_proof), canonical_json(py_proof))
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "p.json")
            # la preuve de Python, vérifiée par Rust · Python's proof, verified by Rust
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(canonical_json(py_proof) + "\n")
            rc, out, _ = _run("verify-proof", "--proof", path, "--pubkey", self.pub)
            self.assertTrue(json.loads(out)["ok"])
            self.assertEqual(rc, 0)
            rc, out, _ = _run("verify-proof", "--proof", path, "--pubkey", "00" * 32)
            self.assertFalse(json.loads(out)["ok"])
            self.assertEqual(rc, 1)
            forged = json.loads(json.dumps(py_proof))
            forged["entry"]["payload"]["i"] = 99
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(canonical_json(forged) + "\n")
            rc, out, _ = _run("verify-proof", "--proof", path, "--pubkey", self.pub)
            self.assertFalse(json.loads(out)["ok"])
            self.assertTrue(any("hash mismatch" in e for e in json.loads(out)["errors"]))

    def test_04_alterations_are_named_alike(self):
        import re
        from triade.journal import JournalError

        def flip(path, n):
            # l'altération garde le caractère HEXADÉCIMAL : un « a » ou un « f » basculé devenait non hexadécimal, et les
            # deux voies ne lisaient pas pareil (le binaire s'arrête à l'erreur de lecture, la voie Python cascade) — l'épreuve
            # était vraie 14 fois sur 16 · the alteration keeps the character HEXADECIMAL: a flipped "a" or "f" turned
            # non-hexadecimal, and the two routes read it differently (the binary stops at the read error, the Python
            # route cascades) — the trial was true 14 times out of 16
            b = bytearray(open(path, "rb").read())
            b[n] ^= 1
            if chr(b[n]) not in "0123456789abcdef":
                b[n] ^= 3
            open(path, "wb").write(b)

        def seg_of(msg):
            m = re.search(r"seg-(\d+)|seg (\d+)", msg)
            return (m.group(1) or m.group(2)).lstrip("0") if m else None

        def kind(msg):
            for word in ("malformed line", "malformed entry hash", "hash mismatch", "prev mismatch", "Merkle root",
                         "digest mismatch", "bounds mismatch", "signature invalid", "prev_manifest mismatch", "seq ", "writable", "unsealed"):
                if word.lower() in msg.lower():
                    return word
            return msg[:30]

        def truncate(t):
            path = os.path.join(t, "journal", "seg-00000002.jl")
            os.truncate(path, os.path.getsize(path) - 200)

        cases = {
            "sealed": lambda t: flip(os.path.join(t, "journal", "seg-00000001.jl"), 40),
            "entry": lambda t: flip(os.path.join(t, "journal", "seg-00000003.jl"), 30),
            "truncate": truncate,
            "manifest": lambda t: flip(os.path.join(t, "journal", "manifests.jl"), 60),
        }
        for name, alter in cases.items():
            with tempfile.TemporaryDirectory() as td:
                t = os.path.join(td, "home")
                shutil.copytree(self.home, t)
                for dirpath, _dirs, files in os.walk(t):
                    for f in files:
                        os.chmod(os.path.join(dirpath, f), 0o600)
                alter(t)
                for seg in ("seg-00000001.jl", "seg-00000002.jl"):
                    os.chmod(os.path.join(t, "journal", seg), 0o444)
                rc, out, err = _run("verify", "--home", t)
                self.assertEqual(rc, 1, name)
                try:
                    python = Journal(t).verify().as_dict()
                except JournalError as exc:
                    # un fichier de manifestes illisible : les deux refusent sans rapport
                    # an unreadable manifest file: both refuse without a report
                    self.assertEqual(out, "", name)
                    self.assertIn("manifests.jl", err, name)
                    self.assertIn("manifests.jl", str(exc), name)
                    continue
                try:
                    r = json.loads(out)
                except ValueError:
                    # le binaire refuse sans rapport quand Python en rend un : la cause se lit dans sa stderr
                    # the binary refuses without a report where Python gives one: the cause is read in its stderr
                    self.fail("%s — le binaire ne rend aucun rapport · the binary gives no report ; stderr: %s" % (name, err.strip()[:400]))
                self.assertFalse(r["ok"], name)
                self.assertFalse(python["ok"], name)
                self.assertEqual(len(r["errors"]), len(python["errors"]), name)
                for re_, pe in zip(r["errors"], python["errors"]):
                    # la même faute, au même segment — le mot de la faute, pas sa phrase
                    # the same fault, at the same segment — the fault's word, not its sentence
                    self.assertEqual(seg_of(re_), seg_of(pe), (name, re_, pe))
                    self.assertEqual(kind(re_), kind(pe), (name, re_, pe))

    def test_05_rust_never_reads_the_signing_seed(self):
        # le domicile sans graine ni enveloppe : Rust vérifie quand même, la clé publique seule
        # the home without seed nor envelope: Rust still verifies, the public key alone
        with tempfile.TemporaryDirectory() as td:
            t = os.path.join(td, "home")
            shutil.copytree(self.home, t)
            for name in ("identity.seed", "kek.bin"):
                os.remove(os.path.join(t, "keys", name))
            shutil.rmtree(os.path.join(t, "keys", "sessions"))
            rc, out, _ = _run("verify", "--home", t)
            self.assertEqual(rc, 0, out)
            self.assertTrue(json.loads(out)["signed"])

    def test_06_a_format_1_journal_is_refused_by_name(self):
        with tempfile.TemporaryDirectory() as td:
            os.makedirs(os.path.join(td, "journal"))
            with open(os.path.join(td, "journal", "FORMAT"), "w") as fh:
                fh.write("TRIADE-1\n")
            rc, _, err = _run("verify", "--home", td)
            self.assertEqual(rc, 1)
            self.assertIn("format 1", err)


def _rs(*args, inp=None):
    p = subprocess.run([BINARY, *args], capture_output=True, text=True, input=inp, timeout=600)
    return p.returncode, p.stdout, p.stderr


@unittest.skipUnless(BINARY, WHY)
class TestRustWrites(unittest.TestCase):
    """La voie d'écriture Rust croisée avec la référence : Rust écrit, Python vérifie ; les scellés, les
    preuves, les sessions, les effacements et les exportations passent d'une voie à l'autre ; un même
    domicile altéré reçoit le même verdict des deux côtés.
    The Rust write path crossed with the reference: Rust writes, Python verifies; seals, proofs,
    sessions, erasures and exports cross from either route; the same altered home receives the same
    verdict on both sides."""

    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="triade-rs-w-")
        self.addCleanup(shutil.rmtree, self.d, ignore_errors=True)
        self.home = os.path.join(self.d, "rs-home")
        rc, out, err = _rs("init", "--home", self.home)
        self.assertEqual(rc, 0, err)
        self.pub = json.loads(out)["public_key"]
        self.assertEqual(self.pub, open(os.path.join(self.home, "keys", "identity.pub"), "rb").read().hex())

    def _append(self, home, type_, payload, stream=None):
        a = ["append", "--home", home, "--type", type_, "--json", json.dumps(payload, ensure_ascii=False)]
        if stream:
            a += ["--stream", stream]
        rc, out, err = _rs(*a)
        self.assertEqual(rc, 0, err)
        return json.loads(out)

    def _py_dict(self, home):
        return Journal(home).verify().as_dict()

    def _same_verdict(self, home):
        rc, out, err = _rs("verify", "--home", home)
        r = json.loads(out)
        python = self._py_dict(home)
        for k in ("ok", "entries", "segments", "sealed", "head_seq", "head_hash", "last_manifest_hash", "signed"):
            self.assertEqual(r[k], python[k], k)
        # la même faute, au même segment — le mot de la faute, pas sa phrase (les messages Rust sont bilingues)
        # the same fault, at the same segment — the fault's word, not its sentence (Rust messages are bilingual)
        self.assertEqual(len(r["errors"]), len(python["errors"]), (r["errors"], python["errors"]))
        words = ("no public key is known", "hash mismatch", "prev mismatch", "digest mismatch", "Merkle root", "bounds mismatch", "seq ", "writable", "unsealed")
        for re_, pe in zip(r["errors"], python["errors"]):
            self.assertEqual([w for w in words if w in re_], [w for w in words if w in pe], (re_, pe))
        return r

    def test_01_rust_writes_and_seals_python_verifies_every_layer(self):
        from triade import crypto, merkle
        self._append(self.home, "system.gesture", {"i": 1, "name": "paquet-é", "ok": True, "note": "€ \u2028"})
        self._append(self.home, "system.gesture", {"i": 2}, stream="ai:s-1")
        self._append(self.home, "system.gesture", {"i": 3, "n": {"z": [1, None, "a"], "\U0001D11E": 1, "\uffff": 2}})
        rc, out, err = _rs("seal", "--home", self.home, "--reason", "manuel")
        self.assertEqual(rc, 0, err)
        m = json.loads(out)
        self.assertEqual(sorted(m), sorted(["v", "seg", "first_seq", "last_seq", "first_hash", "last_hash", "entries", "bytes", "sha256",
                                            "sealed_at", "reason", "prev_manifest", "merkle_root", "hash", "sig", "algo"]))
        self.assertEqual((m["v"], m["seg"], m["first_seq"], m["last_seq"], m["entries"], m["reason"], m["algo"]), (2, 1, 1, 3, 3, "manuel", "ed25519"))
        self.assertEqual(m["prev_manifest"], "0" * 64)
        pub = bytes.fromhex(self.pub)
        self.assertTrue(crypto.ed25519_verify(pub, bytes.fromhex(m["hash"]), bytes.fromhex(m["sig"])))
        hashes = [o["hash"] for o in Journal(self.home)._read_entries(os.path.join(self.home, "journal", "seg-00000001.jl"))]
        self.assertEqual(merkle.root_of(hashes).hex(), m["merkle_root"])
        self.assertEqual(stat.S_IMODE(os.stat(os.path.join(self.home, "journal", "seg-00000001.jl")).st_mode), 0o444)
        self.assertEqual(open(os.path.join(self.home, "journal", "FORMAT"), "rb").read(), b"TRIADE-2\n")
        # après le scellement, l'entrée suivante enchaîne sur le dernier hachage scellé · after the seal, the next entry chains onto the sealed hash
        e = self._append(self.home, "after", {})
        self.assertEqual((e["seq"], e["prev"]), (4, m["last_hash"]))
        python = self._py_dict(self.home)
        self.assertTrue(python["ok"], python["errors"])
        self.assertEqual((python["entries"], python["sealed"], python["head_seq"]), (4, 1, 4))
        self.assertEqual(self._same_verdict(self.home)["ok"], True)

    def test_02_python_writes_rust_verifies_identically(self):
        home = os.path.join(self.d, "py-home")
        j = Journal(home)
        with j:
            j.ensure_identity()
            for i in range(5):
                j.append("act", {"i": i, "texte": "é€"})
            j.seal()
            j.append("act", {"i": 5})
        self.assertEqual(self._same_verdict(home)["ok"], True)

    def test_03_proofs_cross_in_both_directions(self):
        self._append(self.home, "act", {"i": 1})
        self._append(self.home, "act", {"i": 2})
        rc, out, err = _rs("seal", "--home", self.home)
        self.assertEqual(rc, 0, err)
        rc, out, err = _rs("proof", "--home", self.home, "--seq", "2")
        self.assertEqual(rc, 0, err)
        rs_proof = json.loads(out)
        from triade.journal import canonical_json
        py_proof = Journal(self.home).proof(2)
        self.assertEqual(canonical_json(rs_proof), canonical_json(py_proof))
        # la preuve de Rust, vérifiée par Python · Rust's proof, verified by Python
        rep = Journal.verify_proof(rs_proof, bytes.fromhex(self.pub))
        self.assertTrue(rep.ok, rep.errors)
        self.assertFalse(Journal.verify_proof(rs_proof, bytes.fromhex("00" * 32)).ok)
        # la preuve de Python, vérifiée par Rust · Python's proof, verified by Rust
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "p.json")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(canonical_json(py_proof) + "\n")
            rc, out, err = _rs("verify-proof", "--proof", path, "--pubkey", self.pub)
            self.assertEqual(rc, 0, err)
            self.assertTrue(json.loads(out)["ok"])

    def test_04_the_same_mutated_home_gets_the_same_verdict(self):
        self._append(self.home, "act", {"i": 1})
        self._append(self.home, "act", {"i": 2})
        rc, _, err = _rs("seal", "--home", self.home)
        self.assertEqual(rc, 0, err)
        self._append(self.home, "act", {"i": 3, "pad": "x" * 40})
        for name, seg in (("sealed", "seg-00000001.jl"), ("active", "seg-00000002.jl")):
            t = os.path.join(self.d, "mut-" + name)
            shutil.copytree(self.home, t)
            path = os.path.join(t, "journal", seg)
            b = bytearray(open(path, "rb").read())
            n = 40 if name == "sealed" else 30
            b[n] ^= 1
            if chr(b[n]) not in "0123456789abcdef":
                b[n] ^= 3
            os.chmod(path, 0o644)
            open(path, "wb").write(b)
            if name == "sealed":
                os.chmod(path, 0o444)
                self._append(t, "after", {})
            python = self._py_dict(t)
            rc, out, err = _rs("verify", "--home", t)
            r = json.loads(out)
            self.assertEqual(rc, 1, name)
            self.assertFalse(r["ok"], name)
            self.assertFalse(python["ok"], name)
            self.assertEqual(len(r["errors"]), len(python["errors"]), (name, r["errors"], python["errors"]))
            words = ("hash mismatch", "prev mismatch", "digest mismatch", "Merkle root", "seq ")
            for re_, pe in zip(r["errors"], python["errors"]):
                self.assertEqual([w for w in words if w in re_], [w for w in words if w in pe], (name, re_, pe))
        self.assertIn("digest mismatch", " ".join(self._py_dict(os.path.join(self.d, "mut-sealed"))["errors"]))

    def test_05_a_torn_tail_written_by_rust_is_removed_and_told(self):
        for i in range(4):
            self._append(self.home, "act", {"i": i, "pad": "x" * 40})
        path = os.path.join(self.home, "journal", "seg-00000001.jl")
        good = open(path, "rb").read()
        start = good.rfind(b"\n", 0, len(good) - 1) + 1
        for cut in (start + 1, (start + len(good)) // 2, len(good) - 1):
            open(path, "wb").write(good[:cut])
            e = self._append(self.home, "after", {})
            self.assertEqual((e["seq"], e["torn_bytes"]), (4, cut - start), cut)
            self.assertEqual(self._py_dict(self.home)["ok"], True)
            open(path, "wb").write(good)

    def test_06_sessions_cross_in_both_directions(self):
        from triade.sessions import SessionStore
        rc, out, err = _rs("session", "create", "--home", self.home, "--sid", "s-x", "--title", "Titre é")
        self.assertEqual(rc, 0, err)
        rc, _, err = _rs("session", "turn", "--home", self.home, "--sid", "s-x", "--role", "user", "--text", "Bonjour €")
        self.assertEqual(rc, 0, err)
        st = SessionStore(Journal(self.home))
        st.unlock()
        self.assertEqual([t["text"] for t in st.read("s-x")], ["Bonjour €"])
        self.assertEqual(st.title("s-x"), "Titre é")
        raw = open(os.path.join(self.home, "journal", "seg-00000001.jl"), "rb").read()
        self.assertNotIn("Bonjour".encode(), raw)
        self.assertNotIn("Titre".encode(), raw)
        home = os.path.join(self.d, "py-home")
        j = Journal(home)
        st = SessionStore(j)
        st.setup_file()
        st.unlock()
        st.create("s-y", "python")
        st.append_turn("s-y", "assistant", "texte python")
        rc, out, err = _rs("session", "resume", "--home", home, "--sid", "s-y")
        self.assertEqual(rc, 0, err)
        r = json.loads(out)
        self.assertEqual((r["turn_count"], r["turns"][0]["text"], r["verified"]), (1, "texte python", True))
        rc, out, err = _rs("session", "list", "--home", home)
        self.assertEqual(json.loads(out)[0]["title"], "python")

    def test_07_erasure_replays_across_both_routes(self):
        from triade import backup
        from triade.sessions import KeyDestroyed, SessionStore
        # A : Rust crée et efface, Python exporte et restaure · Rust creates and erases, Python exports and restores
        rc, _, err = _rs("session", "create", "--home", self.home, "--sid", "s-e")
        self.assertEqual(rc, 0, err)
        rc, _, err = _rs("session", "turn", "--home", self.home, "--sid", "s-e", "--text", "à effacer")
        self.assertEqual(rc, 0, err)
        export = os.path.join(self.d, "rs.bin")
        backup.export_journal(Journal(self.home), export)
        old_keys = os.path.join(self.d, "old-keys")
        shutil.copytree(os.path.join(self.home, "keys"), old_keys)
        rc, out, err = _rs("session", "destroy", "--home", self.home, "--sid", "s-e")
        self.assertEqual(rc, 0, err)
        cert = [o for o in Journal(self.home).iter_entries() if o["type"] == "session.key.destroyed"][0]["payload"]
        self.assertEqual(sorted(cert), sorted(["sid", "key_fingerprint", "method", "key_filesystem", "residue_risk", "bytes", "destroyed_at"]))
        self.assertEqual((cert["method"], cert["bytes"]), ("overwrite-then-unlink", 60))
        from triade import fsinfo
        risk = fsinfo.erasure_risk(os.path.join(self.home, "keys", "sessions"))
        self.assertEqual((cert["key_filesystem"], cert["residue_risk"]), (risk["filesystem"], risk["residue"]))
        fresh = os.path.join(self.d, "fresh")
        res = backup.restore_export(export, fresh, keys_dir=old_keys, tombstones_from=Journal(self.home))
        self.assertTrue(res["verified"], res["errors"])
        self.assertEqual([r["sid"] for r in res["tombstones_replayed"]], ["s-e"])
        self.assertFalse(os.path.exists(os.path.join(old_keys, "sessions", "s-e.wrapped")))
        st = SessionStore(Journal(fresh))
        st.unlock(kek_file=os.path.join(old_keys, "kek.bin"))
        with self.assertRaises(KeyDestroyed):
            st.resume("s-e")
        rc, _, err = _rs("session", "resume", "--home", fresh, "--sid", "s-e", "--kek-file", os.path.join(old_keys, "kek.bin"))
        self.assertEqual(rc, 4, err)
        # B : Python crée et efface, Rust exporte et restaure · Python creates and erases, Rust exports and restores
        home = os.path.join(self.d, "py-home")
        j = Journal(home)
        st = SessionStore(j)
        st.setup_file()
        st.unlock()
        st.create("s-f", "python")
        st.append_turn("s-f", "user", "des mots")
        rc, _, err = _rs("export", "--home", home, "--out", os.path.join(self.d, "py.bin"))
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(backup.read_export(os.path.join(self.d, "py.bin"))["entries"]), 2)
        old_keys = os.path.join(self.d, "old-keys-2")
        shutil.copytree(os.path.join(home, "keys"), old_keys)
        st.destroy("s-f")
        fresh = os.path.join(self.d, "fresh-2")
        rc, out, err = _rs("restore", "--from", os.path.join(self.d, "py.bin"), "--to", fresh, "--keys", old_keys, "--home", home)
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["tombstones_replayed"], [{"sid": "s-f", "destroyed_at_seq": 3}])
        self.assertFalse(os.path.exists(os.path.join(old_keys, "sessions", "s-f.wrapped")))
        self.assertEqual(self._same_verdict(fresh)["ok"], True)
        st = SessionStore(Journal(fresh))
        st.unlock(kek_file=os.path.join(old_keys, "kek.bin"))
        with self.assertRaises(KeyDestroyed):
            st.resume("s-f")
        rc, _, err = _rs("session", "resume", "--home", fresh, "--sid", "s-f", "--kek-file", os.path.join(old_keys, "kek.bin"))
        self.assertEqual(rc, 4, err)

    def test_08_exports_cross_plain_and_encrypted(self):
        from triade import backup
        self._append(self.home, "act", {"i": 1})
        rc, _, err = _rs("seal", "--home", self.home)
        self.assertEqual(rc, 0, err)
        self._append(self.home, "act", {"i": 2})
        plain = os.path.join(self.d, "plain.bin")
        rc, out, err = _rs("export", "--home", self.home, "--out", plain)
        self.assertEqual(rc, 0, err)
        self.assertEqual(json.loads(out)["entries"], 2)
        ex = backup.read_export(plain)
        self.assertEqual((len(ex["entries"]), len(ex["manifests"]), ex["anchor"]["head_seq"]), (2, 1, 2))
        header = json.loads(open(plain, "rb").read()[len(backup.MAGIC):].split(b"\n", 1)[0])
        self.assertIs(header["keys_included"], False)
        self.assertIs(header["encrypted"], False)
        fresh = os.path.join(self.d, "fresh-plain")
        res = backup.restore_export(plain, fresh)
        self.assertTrue(res["verified"], res["errors"])
        # sans clé, les deux voies disent la même faute ; avec la clé attendue (l'ancre), la référence vérifie
        # keyless, both routes name the same fault; with the expected key (the anchor's), the reference verifies
        keyless = self._same_verdict(fresh)
        self.assertEqual((keyless["ok"], keyless["signed"], len(keyless["errors"])), (False, True, 1))
        self.assertIn("no public key is known", keyless["errors"][0])
        self.assertTrue(Journal(fresh).verify(expected_pubkey=bytes.fromhex(self.pub)).ok)
        enc = os.path.join(self.d, "enc.bin")
        rc, _, err = _rs("export", "--home", self.home, "--out", enc, "--encrypt", inp="la phrase\n")
        self.assertEqual(rc, 0, err)
        self.assertEqual(len(backup.read_export(enc, "la phrase")["entries"]), 2)
        with self.assertRaises(Exception):
            backup.read_export(enc, "fausse")
        self.assertNotIn(b"paquet", open(enc, "rb").read())
        home = os.path.join(self.d, "py-home")
        with Journal(home) as jh:
            jh.append("act", {"i": 1})
        pexp = os.path.join(self.d, "py-plain.bin")
        backup.export_journal(Journal(home), pexp)
        rc, out, err = _rs("restore", "--from", pexp, "--to", os.path.join(self.d, "fresh-py"))
        self.assertEqual((rc, json.loads(out)["verified"]), (0, True), err)
        penc = os.path.join(self.d, "py-enc.bin")
        backup.export_journal(Journal(home), penc, "la phrase")
        rc, out, err = _rs("restore", "--from", penc, "--to", os.path.join(self.d, "fresh-py-enc"), inp="la phrase\n")
        self.assertEqual((rc, json.loads(out)["verified"]), (0, True), err)
        rc, _, _ = _rs("restore", "--from", os.path.join(self.d, "fresh-py"), "--to", os.path.join(self.d, "nowhere"))
        self.assertEqual(rc, 1)
