"""Le lanceur d'épreuves du cœur TRIADE · the TRIADE core's trial runner.

    python3 tests/run.py                     la voie de la machine (bibliothèque si posée)
    python3 tests/run.py --backend python    la voie Python pur, choisie explicitement
    python3 tests/run.py --json FICHIER      écrit le résultat structuré (pour le manifeste)

The trial runner: the machine's route (the library if laid); the pure-Python
route, chosen explicitly; a structured result for the manifest.
"""
import argparse
import io
import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

from triade import crypto  # noqa: E402


class Collector(unittest.TextTestResult):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.passed, self.failed, self.errs, self.skips = [], [], [], []

    def addSuccess(self, test):
        super().addSuccess(test)
        self.passed.append(test.id())

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.failed.append(test.id())

    def addError(self, test, err):
        super().addError(test, err)
        self.errs.append(test.id())

    def addSkip(self, test, reason):
        self.skips.append({"id": test.id(), "reason": reason})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", default="auto")
    ap.add_argument("--json", dest="out")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    crypto.set_backend(a.backend)
    suite = unittest.defaultTestLoader.discover(HERE, pattern="test_*.py")
    stream = io.StringIO()
    t0 = time.monotonic()
    res = unittest.TextTestRunner(stream=stream, verbosity=2 if not a.quiet else 0, resultclass=Collector).run(suite)
    elapsed = time.monotonic() - t0
    summary = {"backend": crypto.BACKEND, "run": res.testsRun, "passed": len(res.passed), "failed": len(res.failed),
               "errors": len(res.errors), "skipped": res.skips, "duration_s": round(elapsed, 3),
               "failed_ids": res.failed + res.errs, "python": sys.version.split()[0]}
    if a.out:
        # les identifiants seuls entrent au JSON (la liste brute d'unittest tient des tuples, non sérialisables) ;
        # le journal des épreuves va à côté — une erreur se lit ainsi par son nom et sa trace
        # only the ids enter the JSON (unittest's raw list holds tuples, not serialisable); the trials' log goes
        # beside it — an error is thus read by its name and its traceback
        with open(a.out, "w", encoding="utf-8") as fh:
            json.dump(summary, fh, indent=1, sort_keys=True)
            fh.write("\n")
        with open(a.out + ".log", "w", encoding="utf-8") as fh:
            fh.write(stream.getvalue())
    if not a.quiet:
        sys.stdout.write(stream.getvalue())
    print("== TRIADE %s : %d réussies · passed, %d échecs · failed, %d erreurs · errors, %d sautées · skipped ==" %
          (crypto.BACKEND, summary["passed"], summary["failed"], summary["errors"], len(res.skips)))
    return 0 if res.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
