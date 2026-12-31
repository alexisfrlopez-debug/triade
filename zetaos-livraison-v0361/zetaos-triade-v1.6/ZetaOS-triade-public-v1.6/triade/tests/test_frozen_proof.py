"""Les vecteurs gelés de la preuve d'inclusion — la référence épingle ses propres preuves, ses refus et ses verdicts, que le Rust rend aussi · the inclusion proof's frozen vectors — the reference pins its own proofs, its refusals and its verdicts, which the Rust returns too.

FR — Écrits une fois par la référence (`tools/gen-proof-fixtures.py`, graine d'essai publique, graine retirée) : un journal de trois
segments (deux scellés, le dernier ouvert) ; la preuve de chacune des cinq entrées scellées ; le refus d'une entrée hors segment
scellé ; douze preuves retouchées (charge retouchée, clef qui n'est pas la bonne, signature retirée ou qui ne se décode pas,
hachage de manifeste retouché, pas de chemin retouché ou absent, manifeste absent ou sans son précédent, entrée absente ou privée
d'un champ) et le genre de leurs fautes. La référence s'y épingle : une preuve forgée ne lève jamais KeyError, TypeError ni
ValueError — la faute se nomme, comme le lecteur Rust la nomme.
EN — Written once by the reference (`tools/gen-proof-fixtures.py`, public trial seed, seed removed): a journal of three segments
(two sealed, the last open); the proof of each of the five sealed entries; the refusal of an entry outside a sealed segment;
twelve retouched proofs (a retouched payload, the key that is not the right one, a signature removed or that does not decode, a
retouched manifest hash, a retouched or absent path, an absent manifest or one without its predecessor, an absent entry or one
stripped of a field) and the kind of their faults. The reference pins itself there: a forged proof never raises KeyError, TypeError
nor ValueError — the fault is named, as the Rust reader names it.
"""
import json
import os
import shutil
import tempfile
import unittest

from triade import crypto
from triade.journal import Journal, JournalError, canonical_json
try:
    from tests.test_differential import _kind      # `python3 -m unittest discover -s tests -t .` depuis triade/ · from triade/
except ImportError:                               # `python3 -m unittest tests.test_frozen_proof`
    from test_differential import _kind

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURES = os.path.join(ROOT, "..", "conformity", "fixtures", "proof")


def _vectors():
    with open(os.path.join(FIXTURES, "vectors.json"), encoding="utf-8") as fh:
        return json.load(fh)


def _verdict(proof, key):
    return sorted(_kind(e) for e in Journal.verify_proof(proof, key).errors)


def _key(v, case):
    """La clef qui juge le cas, telle que le vecteur la nomme · the key judging the case, as the vector names it."""
    return bytes.fromhex(v["other_pubkey"] if case.get("key") == "other" else v["pubkey"])


class FrozenProofVectors(unittest.TestCase):
    """Les vecteurs gelés sont ceux de la référence, aujourd'hui · the frozen vectors are the reference's, today."""

    def test_01_no_seed_inside_the_frozen_home(self):
        self.assertEqual(sorted(os.listdir(os.path.join(FIXTURES, "home", "keys"))), ["identity.pub"])
        self.assertFalse(os.path.exists(os.path.join(FIXTURES, "home", "journal", ".lock")))

    def test_02_the_reference_produces_the_frozen_proofs_today(self):
        v = _vectors()
        self.assertEqual(crypto.ed25519_publickey(bytes(range(32))).hex(), v["pubkey"], "the public key is the trial seed's · la clef publique est celle de la graine d'essai")
        self.assertEqual(sorted(v["proofs"], key=int), ["1", "2", "3", "4", "5"])
        # une copie du domicile gelé : ouvrir le journal y pose un verrou, et le domicile gelé ne change pas · a copy of the frozen home:
        # opening the journal lays a lock there, and the frozen home does not change
        work = tempfile.mkdtemp(prefix="triade-proof-")
        try:
            home = os.path.join(work, "home")
            shutil.copytree(os.path.join(FIXTURES, "home"), home)
            self._proofs_today(v, home)
        finally:
            shutil.rmtree(work, ignore_errors=True)

    def _proofs_today(self, v, home):
        with Journal(home) as j:
            for seq, want in sorted(v["proofs"].items(), key=lambda kv: int(kv[0])):
                self.assertEqual(canonical_json(j.proof(int(seq))), canonical_json(want), "proof %s differs from the frozen vector · diffère du vecteur gelé" % seq)
            for seq, msg in sorted(v["refused"].items(), key=lambda kv: int(kv[0])):
                self.assertIsNotNone(msg, "entry %s must be refused · doit être refusé" % seq)
                with self.assertRaises(JournalError, msg="entry %s must be refused · doit être refusé" % seq) as caught:
                    j.proof(int(seq))
                self.assertIn("not in a sealed segment", str(caught.exception))

    def test_03_the_reference_judges_the_retouched_proofs_as_recorded(self):
        v = _vectors()
        pub = bytes.fromhex(v["pubkey"])
        self.assertEqual(len(v["cases"]), 17, "five valid proofs and twelve retouched ones · cinq preuves valides et douze retouchées")
        self.assertEqual([c["name"] for c in v["cases"] if c.get("key") == "other"], ["wrong-key"])
        valid = 0
        for case in v["cases"]:
            got = _verdict(case["proof"], _key(v, case))
            self.assertEqual(got, case["kinds"], "%s: fault kinds differ from the record · les genres de faute diffèrent du relevé" % case["name"])
            valid += not case["kinds"]
        self.assertEqual(valid, 5)
        self.assertEqual(_verdict(v["proofs"]["2"], bytes.fromhex(v["pubkey"])), [], "a valid proof holds · une preuve valide tient")

    def test_04_a_forged_proof_never_raises_a_bare_fault(self):
        """Une preuve forgée nomme ses fautes : jamais KeyError, TypeError, ValueError · a forged proof names its faults: never KeyError, TypeError, ValueError."""
        v = _vectors()
        pub = bytes.fromhex(v["pubkey"])
        forged = [{}, {"entry": {}}, {"entry": v["proofs"]["2"]["entry"]}, {"entry": {}, "manifest": {}},
                  {"entry": dict(v["proofs"]["2"]["entry"], prev=1), "manifest": dict(v["proofs"]["2"]["manifest"], hash=1, sig=None, seg="x", prev_manifest=2)}]
        for proof in forged:
            try:
                rep = Journal.verify_proof(proof, pub)
            except (KeyError, TypeError, ValueError) as exc:
                self.fail("a bare fault is raised on a forged proof · une faute nue se lève sur une preuve forgée: %r" % exc)
            self.assertFalse(rep.ok, "a forged proof is never held · une preuve forgée ne tient jamais")


if __name__ == "__main__":
    unittest.main()
