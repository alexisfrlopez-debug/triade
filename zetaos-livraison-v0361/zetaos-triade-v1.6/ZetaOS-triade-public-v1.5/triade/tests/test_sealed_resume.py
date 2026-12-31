"""La reprise sur un domicile entièrement scellé — la première entrée du segment neuf enchaîne sur le dernier hachage scellé, jamais sur zéro ·
Resuming a fully sealed home — the first entry of the new segment chains onto the last sealed hash, never onto zero.

FR — Défaut de la référence relevé par la voie Rust (30/12/2026) : un processus neuf qui ouvrait un domicile dont tous les segments
étaient scellés enchaînait sur zéro, et le journal ne se vérifiait plus. L'épreuve garde le correctif.
EN — A reference defect found by the Rust route (30/12/2026): a new process opening a home whose every segment was sealed chained
onto zero, and the journal no longer verified. The trial keeps the fix.
"""
import os
import shutil
import tempfile
import unittest

from triade.journal import Journal, ZERO


class SealedResumeTrials(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="triade-sealed-resume-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_a_new_process_chains_onto_the_sealed_hash(self):
        home = os.path.join(self.tmp, "home")
        with Journal(home, fsync="never") as j:
            j.ensure_identity()
            j.append("trial.a", {"n": 1})
            j.seal()
            sealed_head = j.head()[1]
        self.assertNotEqual(sealed_head, ZERO)
        with Journal(home, fsync="never") as j:      # un processus neuf : tout est scellé, aucun segment actif · a new process: everything sealed, no active segment
            j.append("trial.b", {"n": 2})
            last = list(j.iter_entries())[-1]
            self.assertEqual(last["prev"], sealed_head)
        self.assertTrue(Journal(home, fsync="never").verify().ok)


if __name__ == "__main__":
    unittest.main()
