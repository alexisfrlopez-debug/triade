"""Les domiciles d'identité gelés — la référence épingle son propre verdict sur seize journaux que le Rust relit aussi · the frozen identity homes — the reference pins its own verdict over sixteen journals the Rust reads too.

FR — Seize domiciles écrits une fois par la référence (`tools/gen-identity-fixtures.py`, graine d'essai publique, graine
retirée), verdict consigné à côté de chacun : aucun, lié (genesis, rotation, deux segments), révoqué (avant et après rotation), non lié
(rotation sans autorisation, autorisation inconnue, signataire autre, rotation avant genesis, seconde genèse, autorisation d'une autre
clef, autorisation effacée par la rotation, signature rompue), journal altéré. L'oracle se voit ainsi épinglé sur les mêmes données
gelées que le port Rust : une évolution de la règle doit consciemment régénérer les domiciles, jamais les contredire en silence.
EN — Sixteen homes written once by the reference (the generation script at the project root, public trial seed, seed removed), verdict
recorded beside each: none, linked (genesis, rotation, two segments), revoked (before and after rotation), unlinked (rotation without
authorization, unknown authorization, another signer, rotation before genesis, second genesis, another key's authorization, authorization
cleared by the rotation, broken signature), altered journal. The oracle is thus pinned on the same frozen data as the Rust port: a change
in the rule must consciously regenerate the homes, never contradict them silently.
"""
import json
import os
import unittest

from triade import identity

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXTURES = os.path.join(ROOT, "..", "conformity", "fixtures", "identity")


def _homes():
    return sorted(d for d in os.listdir(FIXTURES) if os.path.isdir(os.path.join(FIXTURES, d)))


def _sealed(home):
    """Les segments scellés, lus aux manifestes · the sealed segments, read from the manifests."""
    out = []
    path = os.path.join(home, "journal", "manifests.jl")
    if not os.path.exists(path):       # un domicile sans scellement · a home without sealing
        return out
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if line.strip():
                out.append(os.path.join(home, "journal", "seg-%08d.jl" % json.loads(line)["seg"]))
    return out


class FrozenIdentityHomes(unittest.TestCase):
    """Le verdict consigné est celui de la référence, aujourd'hui · the recorded verdict is the reference's, today."""

    def test_01_sixteen_homes_no_seed_inside(self):
        homes = _homes()
        self.assertEqual(len(homes), 16, homes)
        for name in homes:
            keys = os.listdir(os.path.join(FIXTURES, name, "keys"))
            self.assertEqual(keys, ["identity.pub"], "%s keeps its public key only · ne garde que sa clef publique" % name)

    def test_02_the_reference_renders_the_recorded_verdict_today(self):
        for name in _homes():
            home = os.path.join(FIXTURES, name)
            with open(os.path.join(home, "expected.json"), encoding="utf-8") as fh:
                expected = json.load(fh)
            modes = {}
            try:
                # le dépôt ne garde que le bit d'exécution : les segments scellés redeviennent illisibles en écriture ·
                # the repository keeps only the execution bit: the sealed segments become read-only again
                for seg in _sealed(home):
                    modes[seg] = os.stat(seg).st_mode & 0o777
                    os.chmod(seg, 0o444)
                got = identity.continuity(home)
            finally:
                for seg, mode in modes.items():
                    os.chmod(seg, mode)
            for key in ("verdict", "identity", "errors", "trail", "journal_verified", "public_key"):
                self.assertEqual(got[key], expected[key], "%s: %s differs from the recorded verdict · diffère du verdict consigné" % (name, key))

    def test_03_the_verdicts_cover_every_state_and_fault(self):
        verdicts, faults = {}, set()
        for name in _homes():
            with open(os.path.join(FIXTURES, name, "expected.json"), encoding="utf-8") as fh:
                e = json.load(fh)
            verdicts[name] = e["verdict"]
            faults.update(f.split(": ", 1)[-1].split(" · ")[0] for f in e["errors"])
        self.assertEqual(sorted(set(verdicts.values())), ["linked", "none", "revoked", "unlinked"])
        self.assertEqual(verdicts["linked-journal-altered"], "linked")
        self.assertFalse(json.load(open(os.path.join(FIXTURES, "linked-journal-altered", "expected.json"), encoding="utf-8"))["journal_verified"])
        for named in ("a second genesis", "no identity precedes it", "no prior authorization", "signed by another key", "does not hold for signed_by"):
            self.assertTrue(any(named in f for f in faults), "%s is not named by any frozen home · n'est nommée par aucun domicile gelé" % named)


if __name__ == "__main__":
    unittest.main()
