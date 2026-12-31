"""Épreuves du journal : chaîne, réécriture, réordonnancement, retrait, troncature,
écritures coupées à tout octet, scellement signé, ancrage externe, concurrence,
mort brutale (SIGKILL), budget volumétrique.

Trials of the journal: chain, rewriting, reordering, removal, truncation, torn
writes at every byte, signed sealing, external anchoring, concurrency, brutal
death (SIGKILL), volume budget.
"""
import json
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from concurrent.futures import ProcessPoolExecutor

from triade import crypto
from triade.journal import Journal, JournalError, PayloadError, ZERO, canonical_json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _writer(home, n, type_):
    j = Journal(home, fsync="always")
    with j:
        for i in range(n):
            j.append(type_, {"i": i})


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix="triade-test-")
        self.home = os.path.join(self.dir, "home")
        self.j = Journal(self.home, max_entries=50, max_bytes=1 << 20)

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)


class TestCanonical(Base):
    def test_canonical_is_unique(self):
        self.assertEqual(canonical_json({"b": 1, "a": [1, {"é": "à"}]}), '{"a":[1,{"é":"à"}],"b":1}')
        self.assertEqual(canonical_json({"a": 1, "b": 2}), canonical_json({"b": 2, "a": 1}))
        with self.assertRaises(PayloadError):
            canonical_json({"f": 1.5})
        with self.assertRaises(PayloadError):
            canonical_json({1: "x"})
        with self.assertRaises(PayloadError):
            canonical_json({"s": {1, 2}})


class TestChain(Base):
    def test_append_and_verify(self):
        with self.j:
            for i in range(30):
                e = self.j.append("test", {"i": i})
                self.assertEqual(e.seq, i + 1)
        rep = self.j.verify()
        self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(rep.entries, 30)
        self.assertEqual(rep.head_seq, 30)

    def test_prev_links(self):
        with self.j:
            a = self.j.append("a")
            b = self.j.append("b")
        self.assertEqual(a.prev, ZERO)
        self.assertEqual(b.prev, a.hash)

    def test_rewrite_entry_detected(self):
        with self.j:
            self.j.append("a", {"secret": "un"})
            self.j.append("b")
        path = self.j._segment_path(1)
        data = open(path, "rb").read().replace(b'"un"', b'"deux"')
        open(path, "wb").write(data)
        rep = self.j.verify()
        self.assertFalse(rep.ok)
        self.assertTrue(any("hash mismatch" in e for e in rep.errors), rep.errors)

    def test_remove_entry_detected(self):
        with self.j:
            for i in range(5):
                self.j.append("t", {"i": i})
        path = self.j._segment_path(1)
        lines = open(path, "rb").read().split(b"\n")
        del lines[2]
        open(path, "wb").write(b"\n".join(lines))
        rep = self.j.verify()
        self.assertFalse(rep.ok)
        self.assertTrue(any("expected" in e or "prev mismatch" in e for e in rep.errors), rep.errors)

    def test_reorder_detected(self):
        with self.j:
            for i in range(5):
                self.j.append("t", {"i": i})
        path = self.j._segment_path(1)
        lines = [l for l in open(path, "rb").read().split(b"\n") if l]
        lines[1], lines[2] = lines[2], lines[1]
        open(path, "wb").write(b"\n".join(lines) + b"\n")
        rep = self.j.verify()
        self.assertFalse(rep.ok)

    def test_truncate_tail_detected_by_anchor(self):
        with self.j:
            for i in range(5):
                self.j.append("t", {"i": i})
        anchor = self.j.anchor()
        path = self.j._segment_path(1)
        lines = [l for l in open(path, "rb").read().split(b"\n") if l]
        open(path, "wb").write(b"\n".join(lines[:3]) + b"\n")
        # sans ancre, une queue tronquée est une fin légitime · without an anchor, a truncated tail is a legitimate end
        self.assertTrue(self.j.verify().ok)
        # avec l'ancre externe, la troncature est nommée · with the external anchor, truncation is named
        rep = self.j.verify(against_head=(anchor["head_seq"], anchor["head_hash"]))
        self.assertFalse(rep.ok)
        self.assertTrue(any("truncated" in e for e in rep.errors), rep.errors)

    def test_full_rewrite_detected_by_pubkey(self):
        with self.j:
            for i in range(60):
                self.j.append("t", {"i": i})
        pub = self.j.public_key()
        rep = self.j.verify(expected_pubkey=pub)
        self.assertTrue(rep.ok)
        self.assertEqual(rep.sealed, 1)
        # un journal ENTIER réécrit sous une autre clé, posé à la place de l'original :
        # seul le souvenir de la clé publique (ancré hors de la machine) le dit
        other = os.path.join(self.dir, "other")
        with Journal(other, max_entries=50) as k:
            for i in range(60):
                k.append("t", {"i": i})
        shutil.rmtree(self.j.jdir)
        shutil.copytree(k.jdir, self.j.jdir)
        shutil.rmtree(self.j.kdir)
        shutil.copytree(k.kdir, self.j.kdir)
        rep = Journal(self.home).verify()
        self.assertTrue(rep.ok, "sans la clé publique ancrée, le journal réécrit se croit intact")
        rep = Journal(self.home).verify(expected_pubkey=pub)
        self.assertFalse(rep.ok)
        self.assertTrue(any("signature invalid" in e for e in rep.errors), rep.errors)

    def test_sealed_file_rewrite_detected(self):
        with self.j:
            for i in range(60):
                self.j.append("t", {"i": i})
        path = self.j._segment_path(1)
        os.chmod(path, 0o644)
        data = open(path, "rb").read().replace(b'"i":1', b'"i":7')
        open(path, "wb").write(data)
        rep = self.j.verify()
        self.assertFalse(rep.ok)
        self.assertTrue(any("sealed file digest mismatch" in e for e in rep.errors), rep.errors)

    def test_sealed_segment_is_read_only(self):
        with self.j:
            for i in range(50):
                self.j.append("t")
        path = self.j._segment_path(1)
        self.assertEqual(os.stat(path).st_mode & 0o222, 0)
        m = self.j.manifests()[0]
        self.assertEqual(m["entries"], 50)
        self.assertEqual(m["algo"], "ed25519")
        pub = crypto.ed25519_publickey(open(os.path.join(self.j.kdir, "identity.seed"), "rb").read())
        self.assertTrue(crypto.ed25519_verify(pub, bytes.fromhex(m["hash"]), bytes.fromhex(m["sig"])))

    def test_manifest_chain(self):
        with self.j:
            for i in range(150):
                self.j.append("t", {"i": i})
        ms = self.j.manifests()
        self.assertEqual(len(ms), 3)
        self.assertEqual(ms[0]["prev_manifest"], ZERO)
        self.assertEqual(ms[1]["prev_manifest"], ms[0]["hash"])
        self.assertEqual(ms[2]["prev_manifest"], ms[1]["hash"])
        rep = self.j.verify()
        self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(rep.head_seq, 150)
        self.assertEqual(rep.segments, 4)  # trois scellés + le segment actif vide

    def test_unsigned_mode(self):
        home = os.path.join(self.dir, "unsigned")
        j = Journal(home, sign=False)
        with j:
            j.append("a")
            j.seal()
        self.assertIsNone(j.public_key())
        self.assertNotIn("sig", j.manifests()[0])
        self.assertTrue(j.verify().ok)
        self.assertFalse(j.verify().signed)

    def test_floats_and_bad_types_rejected(self):
        with self.j:
            with self.assertRaises(PayloadError):
                self.j.append("t", {"f": 1.0})
            with self.assertRaises(PayloadError):
                self.j.append("")
            with self.assertRaises(PayloadError):
                self.j.append("t", [1])


class TestTornWrites(Base):
    def test_torn_tail_at_every_offset(self):
        """Une coupure à tout octet de la dernière entrée : le journal reste intègre,
        l'entrée coupée n'existe pas, la suivante reprend à la suite."""
        with self.j:
            for i in range(4):
                self.j.append("t", {"i": i})
        path = self.j._segment_path(1)
        good = open(path, "rb").read()
        last_line_start = good.rfind(b"\n", 0, len(good) - 1) + 1
        for cut in range(last_line_start + 1, len(good)):
            open(path, "wb").write(good[:cut])
            j2 = Journal(self.home, max_entries=50)
            torn = []
            j2.on_torn = torn.append
            with j2:
                e = j2.append("after")
            self.assertEqual(e.seq, 4, "cut at %d" % cut)
            self.assertEqual(sum(torn), cut - last_line_start)
            self.assertTrue(j2.verify().ok)

    def test_torn_write_in_the_middle_is_an_error(self):
        with self.j:
            for i in range(4):
                self.j.append("t", {"i": i})
        path = self.j._segment_path(1)
        lines = [l for l in open(path, "rb").read().split(b"\n") if l]
        lines[1] = lines[1][:20]
        open(path, "wb").write(b"\n".join(lines) + b"\n")
        self.assertFalse(self.j.verify().ok)

    def test_no_fsync_mode_still_recovers(self):
        home = os.path.join(self.dir, "nofsync")
        j = Journal(home, fsync="never")
        with j:
            j.append("a")
            j.append("b")
        open(j._segment_path(1), "ab").write(b'{"seq":3,"ts":"x"')
        with Journal(home) as k:
            self.assertEqual(k.append("c").seq, 3)
        self.assertTrue(Journal(home).verify().ok)


def _crash_writer(home, ready_file):
    j = Journal(home, fsync="always")
    with j:
        open(ready_file, "w").close()
        i = 0
        while True:
            j.append("t", {"i": i, "pad": "x" * 300})
            i += 1


class TestCrash(Base):
    def test_sigkill_during_writes(self):
        ready = os.path.join(self.dir, "ready")
        code = "import sys; sys.path.insert(0, %r); from tests.test_journal import _crash_writer; _crash_writer(sys.argv[1], sys.argv[2])" % ROOT
        proc = subprocess.Popen([sys.executable, "-c", code, self.home, ready])
        for _ in range(200):
            if os.path.exists(ready):
                break
            time.sleep(0.05)
        time.sleep(0.5)
        proc.send_signal(signal.SIGKILL)
        proc.wait()
        j = Journal(self.home)
        rep = j.verify()
        self.assertTrue(rep.ok, rep.errors)
        self.assertGreater(rep.entries, 0)
        with j:
            e = j.append("after-crash")
        self.assertEqual(e.seq, rep.head_seq + 1)
        self.assertTrue(j.verify().ok)


def _concurrent(home, n):
    j = Journal(home, lock_timeout=30)
    with j:
        for i in range(n):
            j.append("w", {"w": os.getpid(), "i": i})


class TestConcurrency(Base):
    def test_two_writers_interleave_consistently(self):
        with ProcessPoolExecutor(2) as ex:
            list(ex.map(_concurrent, [self.home, self.home], [40, 40]))
        rep = self.j.verify()
        self.assertTrue(rep.ok, rep.errors)
        self.assertEqual(rep.entries, 80)
        seqs = [o["seq"] for o in self.j.iter_entries()]
        self.assertEqual(seqs, list(range(1, 81)))

    def test_lock_timeout(self):
        with self.j:
            k = Journal(self.home, lock_timeout=0.2)
            t0 = time.monotonic()
            with self.assertRaises(JournalError):
                k.lock()
            self.assertLess(time.monotonic() - t0, 5)


class TestBudget(Base):
    def test_volume_budget(self):
        """Le budget se mesure : entrées à la seconde, octets par entrée."""
        home = os.path.join(self.dir, "bench")
        j = Journal(home, fsync="never", max_entries=10_000)
        n = 2000
        t0 = time.monotonic()
        with j:
            for i in range(n):
                j.append("system.gesture", {"i": i, "type": "install", "name": "package-%d" % i})
        dt = time.monotonic() - t0
        size = sum(os.path.getsize(os.path.join(j.jdir, f)) for f in os.listdir(j.jdir) if f.startswith("seg-"))
        per_entry = size / n
        self.assertGreater(n / dt, 500)
        self.assertLess(per_entry, 400)
        self.assertTrue(j.verify().ok)


if __name__ == "__main__":
    unittest.main()
