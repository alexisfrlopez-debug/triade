"""Épreuve de la suite de conformité — l'oracle gelé du format 2 tient sur la référence.

Trials of the conformity suite — format 2's frozen oracle holds on the reference.
"""
import importlib.util
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _suite():
    spec = importlib.util.spec_from_file_location("conformity_run", os.path.join(ROOT, "conformity", "run.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestConformity(unittest.TestCase):
    def test_suite_holds_on_reference(self):
        # la suite gelée doit tenir sur la référence : tout écart nomme une évolution interdite
        # the frozen suite must hold on the reference: any divergence names a forbidden evolution
        fail = _suite().run()
        self.assertEqual(fail, [], "; ".join(fail))

    def test_chain_vectors_chain(self):
        # chaque prev enchaîne le hachage précédent, du générique au dernier
        # each prev chains the previous hash, from the genesis to the last
        v = _suite().load("chain.json")
        prev = v["genesis_prev"]
        for e in v["entries"]:
            self.assertEqual(e["prev"], prev)
            prev = e["hash"]

    def test_jcs_refusals_are_three(self):
        # trois refus exactement : flottant, entier hors ±(2^53−1), substitut isolé
        # exactly three refusals: float, integer beyond ±(2^53−1), lone surrogate
        cases = [c for c in _suite().load("jcs.json")["cases"] if "refuse" in c]
        self.assertEqual(sorted(c["refuse"] for c in cases), ["float", "int", "surrogate"])

    def test_merkle_proofs_verify(self):
        # chaque preuve gelée ramène à sa racine · each frozen proof leads back to its root
        for c in _suite().load("merkle.json")["cases"]:
            p = c["proof"]
            self.assertTrue(_suite().verify_proof(c["leaves"][p["index"]], p["path"], c["root"]))
