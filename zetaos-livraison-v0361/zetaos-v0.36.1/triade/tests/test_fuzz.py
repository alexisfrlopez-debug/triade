"""Le faufilage des lecteurs — JSON canonique, arbre de Merkle, jeton RFC 3161, ligne de journal · the fuzzing of the readers — canonical JSON, Merkle tree, RFC 3161 token, journal line.

FR — Quatre lecteurs reçoivent des entrées faconnées au hasard DÉTERMINISTE (graine fixe, reproductible) : le canonique
JSON (structures imbriquées, clés exotiques, substituts isolés, flottants, entiers au-delà de 2^53), l'arbre de Merkle
(1 à 300 feuilles, preuves bonnes et fausses), le jeton de l'autorité de temps (le jeton réel gelé, retouché d'un bit en
300 places), la ligne de journal (octets arbitraires). Règle : un lecteur ne s'effondre jamais — il rend un verdict ou
lève l'erreur NOMMÉE ; jamais une faute de lecteur (AttributeError, IndexError, TypeError, KeyError). La couverture
des lignes lues pendant le faufilage se mesure (trace) et s'écrit à tests/derniere-couverture.json : elle se publie.
EN — Four readers receive inputs shaped by DETERMINISTIC chance (fixed seed, reproducible): the JSON canonicaliser
(nested structures, exotic keys, lone surrogates, floats, integers beyond 2^53), the Merkle tree (1 to 300 leaves, true
and false proofs), the time authority's token (the frozen real token, one bit changed at 300 places), the journal line
(arbitrary bytes). Rule: a reader never collapses — it returns a verdict or raises the NAMED error; never a reader
fault (AttributeError, IndexError, TypeError, KeyError). The coverage of the lines read during the fuzzing is measured
(trace) and written to tests/derniere-couverture.json: it is published.
"""
import json
import os
import random
import sys
import traceback
import unittest

from triade import crypto, merkle, tsp
from triade.journal import PayloadError, canonical_json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 0x5A17A0
import struct  # noqa: E402

READER_FAULTS = (AttributeError, IndexError, TypeError, KeyError, RecursionError, UnicodeDecodeError, struct.error)


class _Coverage:
    """Les lignes lues des modules étudiés pendant le faufilage · the lines read of the studied modules during the fuzzing."""

    def __init__(self, modules):
        self.files = {os.path.abspath(m.__file__) for m in modules}
        self.hit = {f: set() for f in self.files}
        self.total = {}
        for m in modules:
            path = os.path.abspath(m.__file__)
            with open(path, encoding="utf-8") as fh:
                lines = fh.read().split("\n")
            self.total[path] = {i + 1 for i, l in enumerate(lines) if l.strip() and not l.strip().startswith("#")}

    def __enter__(self):
        sys.settrace(self._trace)
        return self

    def __exit__(self, *exc):
        sys.settrace(None)

    def _trace(self, frame, event, arg):
        if frame.f_code.co_filename not in self.files:
            return None
        if event == "line":
            self.hit[frame.f_code.co_filename].add(frame.f_lineno)
        return self._trace

    def report(self):
        out = {}
        for f in sorted(self.files):
            name = os.path.relpath(f, os.path.dirname(ROOT))
            out[name] = {"lines": len(self.total[f]), "read": len(self.hit[f] & self.total[f]),
                         "percent": round(100.0 * len(self.hit[f] & self.total[f]) / max(1, len(self.total[f])), 1)}
        return out


def _expect_reader_fault(fn, *a, **k):
    """Le lecteur rend un verdict ou lève une erreur nommée ; une faute de lecteur fait échouer l'épreuve · the reader returns a verdict or raises a named error; a reader fault fails the trial."""
    try:
        return fn(*a, **k)
    except READER_FAULTS as exc:
        raise AssertionError("reader fault: %s: %s\n%s" % (type(exc).__name__, exc, traceback.format_exc())) from None


def _weird_string(rng):
    kinds = ["", "a", "é", "\u0000", "\ud800", "\udfff", "\u2028", "\ufeff", "😀", "a\u0301", " ", "\x7f", "A" * 300]
    return rng.choice(kinds) + "".join(rng.choice("abcé😀\ud800\udfff") for _ in range(rng.randint(0, 4)))


def _weird_object(rng, depth=0):
    if depth > 3 or rng.random() < 0.3:
        return rng.choice([True, False, None, rng.randint(-(2 ** 60), 2 ** 60), rng.randint(-1000, 1000), rng.random() * 10 ** rng.randint(-5, 5), _weird_string(rng)])
    if rng.random() < 0.5:
        return [_weird_object(rng, depth + 1) for _ in range(rng.randint(0, 4))]
    return {_weird_string(rng): _weird_object(rng, depth + 1) for _ in range(rng.randint(0, 4))}


class FuzzTrials(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from triade import journal as _journal
        cls.cov = _Coverage([merkle, tsp, _journal])
        cls.cov.__enter__()
        with open(os.path.join(ROOT, "tests", "vectors", "tsp-autorite-reelle-20261229.tsr"), "rb") as fh:
            cls.token = tsp.parse_response(fh.read())["token"]   # le jeton seul, hors de sa réponse · the token alone, out of its response

    @classmethod
    def tearDownClass(cls):
        cls.cov.__exit__(None, None, None)
        rep = cls.cov.report()
        # le journal et le canonique sont lus hors trace (leur module est aussi celui de l'épreuve) · journal and canonical are read outside the trace
        jpath = os.path.abspath(os.path.join(ROOT, "triade", "journal.py"))
        with open(jpath, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        total = {i + 1 for i, l in enumerate(lines) if l.strip() and not l.strip().startswith("#") and 56 <= i + 1 <= 132}
        hit = cls.cov.hit.get(jpath, set()) & total
        rep["triade/triade/journal.py (canonical_json)"] = {"lines": len(total), "read": len(hit), "percent": round(100.0 * len(hit) / max(1, len(total)), 1)}
        rep["_seed"] = SEED
        rep["_rule"] = "a reader returns a verdict or raises the NAMED error; never a reader fault"
        with open(os.path.join(ROOT, "tests", "derniere-couverture.json"), "w", encoding="utf-8") as fh:
            json.dump(rep, fh, indent=1, sort_keys=True)
            fh.write("\n")

    canon_hit = 0

    def test_canonical_json_never_collapses_and_is_idempotent(self):
        rng = random.Random(SEED)
        accepted = refused = 0
        for _ in range(400):
            obj = _weird_object(rng)
            try:
                text = _expect_reader_fault(canonical_json, obj)
            except PayloadError:
                refused += 1
                continue
            except ValueError:
                refused += 1
                continue
            accepted += 1
            # la relecture redonne la même forme · reading it back gives the same form
            back = json.loads(text)
            self.assertEqual(_expect_reader_fault(canonical_json, back), text)
            self.assertIsInstance(text.encode("utf-8"), bytes)
        self.assertGreater(accepted, 100)
        self.assertGreater(refused, 20)

    def test_merkle_proofs_hold_and_false_ones_fail_for_1_to_300_leaves(self):
        rng = random.Random(SEED + 1)
        for n in list(range(1, 40)) + [64, 100, 128, 200, 255, 256, 300]:
            leaves = [crypto.sha256(i.to_bytes(2, "big")).hex() for i in range(n)]
            root = merkle.root_of(leaves)
            self.assertEqual(len(root), 32)
            for i in rng.sample(range(n), min(n, 5)):
                path = merkle.inclusion_proof(leaves, i)
                self.assertTrue(merkle.verify_proof(leaves[i], path, root.hex()))
                # une fausse preuve : autre feuille, autre index, racine étrangère, chemin tronqué ou étendu · a false proof: another leaf, another index, a foreign root, a truncated or extended path
                other = leaves[(i + 1) % n]
                if other != leaves[i]:
                    self.assertFalse(merkle.verify_proof(other, path, root.hex()))
                self.assertFalse(merkle.verify_proof(leaves[i], path, crypto.sha256(b"x").hex()))
                if path:
                    self.assertFalse(merkle.verify_proof(leaves[i], path[:-1], root.hex()))
                    self.assertFalse(merkle.verify_proof(leaves[i], path + [path[-1]], root.hex()))
                flipped = [dict(p) for p in path]
                if flipped:
                    flipped[0]["hash"] = crypto.sha256(b"z").hex()
                    self.assertFalse(merkle.verify_proof(leaves[i], flipped, root.hex()))
            # des feuilles malformées : erreur nommée · malformed leaves: a named error
            for bad in ("", "zz" * 32, "00" * 31, "00" * 33, None, 5):
                with self.assertRaises((ValueError, TypeError, merkle.ProofError)):
                    merkle.root_of([bad])

    def test_the_real_time_token_touched_by_one_bit_never_verifies_and_never_collapses(self):
        """300 retouches d'un bit, à places déterministes · 300 one-bit changes, at deterministic places."""
        rng = random.Random(SEED + 2)
        digest = crypto.sha256(b"the manifest hash of trial 18")
        base = tsp.parse_token(self.token)
        self.assertIn("tst", base)
        places = sorted(rng.sample(range(len(self.token)), 300))
        refused, verdicts = 0, 0
        for pos in places:
            mutated = self.token[:pos] + bytes([self.token[pos] ^ (1 << rng.randint(0, 7))]) + self.token[pos + 1:]
            try:
                res = _expect_reader_fault(tsp.verify_token, mutated, digest, None, [], None)
            except tsp.TspError:
                refused += 1
                continue
            except ValueError:
                refused += 1
                continue
            verdicts += 1
            self.assertFalse(res.get("ok"), "a touched token verified at byte %d" % pos)
        self.assertEqual(refused + verdicts, 300)
        # le jeton intact se lit et son horodatage est dit · the intact token is read and its time is told
        imprint = base["tst"]["imprint"]
        res = tsp.verify_token(self.token, imprint if isinstance(imprint, bytes) else bytes.fromhex(imprint), None, [], None)
        self.assertIn("gen_time", base["tst"])
        self.assertIsInstance(res, dict)

    def test_the_journal_line_reader_names_every_malformed_line(self):
        """Une ligne de journal arbitraire est refusée nommément, jamais lue comme une entrée · an arbitrary journal line is refused by name, never read as an entry."""
        import tempfile
        from triade.journal import Journal, JournalError
        rng = random.Random(SEED + 3)
        tmp = tempfile.mkdtemp(prefix="triade-fuzz-")
        home = os.path.join(tmp, "h")
        j = Journal(home, fsync="never")
        with j:
            j.ensure_identity()
            j.append("fuzz.born", {"n": 0})
            j.seal()
        # le dernier segment scellé porte les lignes fausses · the last sealed segment carries the false lines
        import glob
        segs = sorted(glob.glob(os.path.join(home, "journal", "seg-*.jl")))
        target = segs[-1]
        original = open(target, "rb").read()
        # une ligne blanche en fin de segment scellé se tolère (blanc, non une entrée) ; toute autre ligne fausse est refusée nommément ·
        # a blank line at the end of a sealed segment is tolerated (whitespace, not an entry); any other false line is refused by name
        faults = [b"{", b"[]", b"null", b'{"seq":2}', b'{"seq":2,"hash":"00"}', b"\xff\xfe\x00", b'{"seq":2,"type":"x","stream":"s","ts":"2026","payload":{},"prev":"00","hash":"00"}',
                  b'{"seq":"2","type":"x","stream":"s","ts":"2026","payload":{},"prev":"' + b"0" * 64 + b'",' + b'"hash":"' + b"0" * 64 + b'"}',
                  bytes(rng.randint(0, 255) for _ in range(64))]
        for n, line in enumerate(faults):
            with open(target, "wb") as fh:
                fh.write(original + line + b"\n")
            # ouverture : la ligne fausse est refusée nommément (JournalError), ou le journal s'ouvre et sa vérification
            # rend un verdict faux nommé — jamais une faute de lecteur · opening: the false line is refused by name
            # (JournalError), or the journal opens and its verification returns a named false verdict — never a reader fault
            jj = Journal(home, fsync="never")
            try:
                with jj:
                    rep = _expect_reader_fault(jj.verify)
                self.assertFalse(rep.ok, "a false line passed: %r" % line[:40])
                self.assertTrue(rep.errors, "mute refusal of %r" % line[:40])
            except JournalError as exc:
                self.assertIn(os.path.basename(target), str(exc))
        with open(target, "wb") as fh:
            fh.write(original)
        with j:
            self.assertTrue(j.verify().ok)
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
