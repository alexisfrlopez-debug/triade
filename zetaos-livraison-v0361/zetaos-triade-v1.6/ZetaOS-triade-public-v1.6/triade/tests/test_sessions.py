"""Épreuves des sessions IA : chiffrement au journal, effacement par destruction de
clé (droit à l'effacement sans réécriture), reprise vérifiable, enveloppe à phrase
secrète, export chiffré côté client, catalogues complets.

Trials of the AI sessions: encryption at the journal, erasure by key destruction
(the right to erasure without rewriting), verifiable resume, passphrase envelope,
client-side encrypted export, complete catalogues.
"""
import json
import os
import shutil
import tempfile
import unittest

from triade import backup, crypto
from triade.i18n import CATALOG, t
from triade.journal import Journal
from triade.sessions import KeyDestroyed, SessionError, SessionStore, WrongPassphrase


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="triade-sess-")
        self.home = os.path.join(self.dir, "home")
        self.j = Journal(self.home)
        self.store = SessionStore(self.j)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class TestSessions(Base):
    def test_turns_are_ciphertext_only(self):
        self.store.setup_file()
        sid = self.store.create("s1", "titre")
        self.store.append_turn(sid, "user", "mon secret est ici")
        raw = open(self.j._segment_path(1), "rb").read()
        self.assertNotIn(b"mon secret", raw)  # seul le titre (métadonnée, comme un nom de fichier) est en clair · only the title (metadata, like a file name) is in the clear
        turns = self.store.read(sid)
        self.assertEqual(turns[0]["text"], "mon secret est ici")
        self.assertEqual(turns[0]["role"], "user")

    def test_resume_replays_and_verifies(self):
        self.store.setup_file()
        sid = self.store.create("s1")
        self.store.append_turn(sid, "user", "a")
        self.store.append_turn(sid, "assistant", "b")
        self.store.checkpoint(sid, {"model": "m", "ctx": 2})
        self.store.append_turn(sid, "user", "c")
        r = self.store.resume(sid)
        self.assertTrue(r["verified"])
        self.assertEqual([x["text"] for x in r["turns"]], ["a", "b", "c"])
        self.assertEqual(r["state"], {"model": "m", "ctx": 2})
        self.assertEqual(r["last_checkpoint_seq"], 4)  # created=1, a=2, b=3, checkpoint=4
        self.assertEqual(r["replayed_to"], 5)
        self.assertEqual(r["head_hash"], self.j.head()[1])

    def test_resume_detects_tampering(self):
        self.store.setup_file()
        sid = self.store.create("s1")
        self.store.append_turn(sid, "user", "a")
        path = self.j._segment_path(1)
        raw = open(path, "rb").read()
        # un octet du chiffré modifié : l'étiquette échoue, le hachage aussi
        lines = raw.split(b"\n")
        obj = json.loads(lines[1])
        ct = bytearray(bytes.fromhex(obj["payload"]["ct"]))
        ct[0] ^= 1
        obj["payload"]["ct"] = bytes(ct).hex()
        lines[1] = json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        open(path, "wb").write(b"\n".join(lines))
        self.assertFalse(self.j.verify().ok)
        with self.assertRaises(crypto.InvalidTag):
            self.store.resume("s1")

    def test_destroy_shreds_but_keeps_chain(self):
        self.store.setup_file()
        a = self.store.create("a")
        b = self.store.create("b")
        self.store.append_turn(a, "user", "secret A")
        self.store.append_turn(b, "user", "secret B")
        before = self.j.verify()
        seq = self.store.destroy(a)
        after = self.j.verify()
        self.assertTrue(after.ok, after.errors)
        self.assertEqual(after.entries, before.entries + 1)
        self.assertFalse(os.path.exists(os.path.join(self.store.keys_dir, "a.wrapped")))
        with self.assertRaises(KeyDestroyed):
            self.store.resume("a")
        # l'autre session demeure lisible · the other session stays readable
        self.assertEqual(self.store.read(b)[0]["text"], "secret B")
        lst = {s["sid"]: s for s in self.store.list()}
        self.assertEqual(lst["a"]["key"], "destroyed")
        self.assertEqual(lst["a"]["turns"], 1)
        self.assertEqual(lst["b"]["key"], "present")
        # les métadonnées ne portent jamais de clair · metadata never holds plaintext
        self.assertNotIn("secret", json.dumps(lst))
        with self.assertRaises(KeyDestroyed):
            self.store.destroy("a")

    def test_passphrase_envelope(self):
        self.store.setup_passphrase("phrase correcte")
        sid = self.store.create("s")
        self.store.append_turn(sid, "user", "x")
        self.store.lock()
        with self.assertRaises(WrongPassphrase):
            self.store.unlock(passphrase="fausse")
        self.store.unlock(passphrase="phrase correcte")
        self.assertEqual(self.store.read(sid)[0]["text"], "x")
        self.assertEqual(self.store.kek_source, "passphrase")

    def test_file_envelope_outside_journal(self):
        path = os.path.join(self.dir, "elsewhere", "kek.bin")
        os.makedirs(os.path.dirname(path))
        self.store.setup_file(path)
        sid = self.store.create("s")
        self.store.append_turn(sid, "user", "x")
        self.store.lock()
        self.store.unlock(kek_file=path)
        self.assertEqual(self.store.read(sid)[0]["text"], "x")
        # sans l'enveloppe, rien ne se lit · without the envelope, nothing reads
        self.store.lock()
        os.remove(path)
        with self.assertRaises(SessionError):
            self.store.unlock()

    def test_wrong_key_cannot_unwrap(self):
        self.store.setup_file()
        sid = self.store.create("s")
        self.store.append_turn(sid, "user", "x")
        self.store.lock()
        kek_path = os.path.join(self.j.kdir, "kek.bin")
        os.remove(kek_path)
        self.store.setup_file(kek_path)  # une autre enveloppe
        with self.assertRaises(KeyDestroyed):
            self.store.read(sid)

    def test_invalid_ids_and_roles(self):
        self.store.setup_file()
        with self.assertRaises(SessionError):
            self.store.create("../evil")
        sid = self.store.create("ok-1")
        with self.assertRaises(Exception):
            self.store.append_turn(sid, "intruder", "x")


class TestBackup(Base):
    def test_export_roundtrip_plain_and_encrypted(self):
        self.store.setup_file()
        sid = self.store.create("s")
        self.store.append_turn(sid, "user", "x")
        with self.j:
            for i in range(20):
                self.j.append("t", {"i": i})
        plain = os.path.join(self.dir, "export.plain")
        res = backup.export_journal(self.j, plain, None)
        self.assertFalse(res["encrypted"])
        ex = backup.read_export(plain)
        self.assertEqual(len(ex["entries"]), 22)
        enc = os.path.join(self.dir, "export.enc")
        res = backup.export_journal(self.j, enc, "la phrase")
        self.assertTrue(res["encrypted"])
        self.assertNotIn(b'"type":"t"', open(enc, "rb").read())
        with self.assertRaises(ValueError):
            backup.read_export(enc, None)
        with self.assertRaises(crypto.InvalidTag):
            backup.read_export(enc, "mauvaise")
        ex2 = backup.read_export(enc, "la phrase")
        self.assertEqual(ex2["entries"], ex["entries"])
        # l'ancre de l'export se vérifie contre le journal · the export's anchor verifies against the journal
        self.assertTrue(backup.verify_export_anchor(enc, self.j, "la phrase")["ok"])
        with self.j:
            self.j.append("t")
        # une entrée ajoutée depuis : l'ancre reste vérifiable (append-only)
        self.assertTrue(backup.verify_export_anchor(enc, self.j, "la phrase")["ok"])

    def test_export_anchor_detects_truncation(self):
        self.store.setup_file()
        with self.j:
            for i in range(10):
                self.j.append("t", {"i": i})
        enc = os.path.join(self.dir, "export.enc")
        backup.export_journal(self.j, enc, "p")
        path = self.j._segment_path(1)
        lines = [l for l in open(path, "rb").read().split(b"\n") if l]
        open(path, "wb").write(b"\n".join(lines[:5]) + b"\n")
        res = backup.verify_export_anchor(enc, Journal(self.home), "p")
        self.assertFalse(res["ok"])


class TestI18n(unittest.TestCase):
    def test_every_key_in_both_languages(self):
        for key, (fr, en) in CATALOG.items():
            self.assertTrue(fr, key)
            self.assertTrue(en, key)
            self.assertEqual(fr.count("%s"), en.count("%s"), key)

    def test_fallback_never_raw(self):
        self.assertEqual(t("verify.ok", "fr", 1, 2, 3), "Journal intègre : 1 entrées, 2 segments scellés, tête 3")
        self.assertEqual(t("verify.ok", "en", 1, 2, 3), "Journal intact: 1 entries, 2 sealed segments, head 3")
        self.assertEqual(t("unknown.key", "fr"), "unknown.key")

    def test_detect(self):
        os.environ["LANG"] = "en_US.UTF-8"
        try:
            from triade.i18n import detect_lang
            self.assertEqual(detect_lang(), "en")
            self.assertEqual(detect_lang("fr"), "fr")
            self.assertEqual(detect_lang("zz"), "fr")
        finally:
            os.environ.pop("LANG")


if __name__ == "__main__":
    unittest.main()
