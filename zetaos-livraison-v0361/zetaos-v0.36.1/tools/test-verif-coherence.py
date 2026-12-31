"""Le vérificateur doit échouer, non décorer — épreuves par mutation · the checker must fail, not decorate — trials by mutation.

    python3 -I tools/test-verif-coherence.py

FR — Chaque mutation change UN compte d'une pièce réelle (en mémoire, rien n'est écrit) : un compte faux dans une seule
langue, un compte faux dans les deux, un compte en lettres, un entier étranger lié à un mot de compte. Chaque mutation doit
produire au moins une divergence ; le texte intact n'en produit aucune. Si une mutation passe, le vérificateur décore.
EN — Every mutation changes ONE count of a real piece (in memory, nothing is written): a wrong count in one language only, a
wrong count in both, a count in words, a foreign integer bound to a count word. Every mutation must yield at least one
divergence; the intact text yields none. If a mutation passes, the checker decorates.
"""
import importlib.util
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("vcd", os.path.join(ROOT, "tools", "verif-coherence-docs.py"))
vcd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(vcd)

MUTATIONS = [
    ("docs/guide-de-presentation-v1.10.md", "(194)", "(193)", "un compte faux dans les deux langues · a wrong count in both languages"),
    ("docs/guide-de-presentation-v1.10.md", "**Les épreuves (194).**", "**Les épreuves (193).**", "un compte faux en français seul · a wrong count in French only"),
    ("docs/guide-de-presentation-v1.10.md", "175 épreuves tiennent aussi sur la voie Python pur", "176 épreuves tiennent aussi sur la voie Python pur", "la voie pure · the pure route"),
    ("docs/modele-de-menace-v1.4.md", "175 réussies et 19 sautées", "175 réussies et 18 sautées", "les sautées · the skips"),
    ("docs/dossier-de-conception-v1.10.md", "Quatre adversaires de référence, quatre réponses", "Trois adversaires de référence, quatre réponses", "les adversaires de référence · the reference adversaries"),
    ("docs/dossier-de-conception-v1.10.md", "Vingt-quatre risques nommés", "Vingt-huit risques nommés", "les risques, en lettres · the risks, in words"),
    ("README.md", "42 contrôles gelés, 24 contrôles adversariaux, 11 contrôles d'identité : 77 contrôles au total", "42 contrôles gelés, 24 contrôles adversariaux, 11 contrôles d'identité : 79 contrôles au total", "le total de la suite · the suite's total"),
    ("README.md", "11 contrôles d'identité", "9 contrôles d'identité", "la famille d'identité · the identity family"),
    ("triade-rs/README.md", "42 frozen checks, 24 adversarial checks, 11 identity checks: 77 checks in all", "42 frozen checks, 24 adversarial checks, 11 identity checks: 77 checks in all, 7 tools", "un entier étranger lié à un mot de compte · a foreign integer bound to a count word"),
    ("triade-rs/README.md", "42 frozen checks, 24 adversarial checks, 11 identity checks: 77 checks in all", "42 frozen checks, 24 adversarial checks, 11 identity checks: 77 checks in all, 5 x", "un entier sans raison · an integer without reason"),
    # ---- les défauts réels de la v1.10, que le vérificateur d'alors laissa passer · the real v1.10 defects the checker of then let through
    ("docs/dossier-de-conception-v1.10.md", "Version 1.10 of the document sharpens", "Version 1.6 of the document sharpens", "la version périmée du dossier en anglais, majuscule comprise · the stale document version in English, capital letter included"),
    ("docs/guide-de-presentation-v1.10.md", "dix-neuf sont sautées et dites", "une est sautée et dite", "« une est sautée » — le défaut vécu : un compte de un en lettres, loin de son mot · 'one is skipped' — the lived defect: a count of one in words, far from its word"),
    ("docs/guide-de-presentation-v1.10.md", "nineteen are skipped and stated", "one is skipped and stated", "« one is skipped » — le défaut vécu, en anglais · 'one is skipped' — the lived defect, in English"),
    ("docs/dossier-de-conception-v1.10.md", "| État à la Couche v1.3.0 |", "| État à la Couche v1.2.5 |", "l'état de la Couche sous une version périmée · the Layer's state under a stale version"),
    ("docs/dossier-de-conception-v1.10.md", "| State at Layer v1.3.0 |", "| State at Layer v1.2.5 |", "the Layer's state under a stale version, in English"),
    ("docs/dossier-de-conception-v1.10.md", "focus, diagnosis | v1.3.0 | Apache-2.0 |", "focus, diagnosis | v1.2.5 | Apache-2.0 |", "la pile anglaise restée en arrière · the English stack left behind"),
    ("docs/dossier-de-conception-v1.10.md", "`triade-rs` (0.1 à sa naissance, 0.2.1 depuis la troisième session", "`triade-rs` (0.1 à sa naissance, 0.1 depuis la troisième session", "triade-rs cité sous une version périmée · triade-rs cited under a stale version"),
    ("triade/SPEC-v2.md", "*Version 2.3.0 — 30 décembre 2026 (cinquième session", "*Version 2.2.0 — 30 décembre 2026 (cinquième session", "l'en-tête de la spécification contre le nom de son rendu (v2.3.0) · the specification's header against its rendering's name (v2.3.0)"),
]


def main() -> int:
    f = vcd.figures()
    with open(vcd.ALLOWED, encoding="utf-8") as fh:
        raw = json.load(fh)
    allowed = {k: v for k, v in raw.items() if not k.startswith("_")}
    passed, failed, results = 0, 0, []
    for piece, a, b, label in MUTATIONS:
        with open(os.path.join(ROOT, piece), encoding="utf-8") as fh:
            text = fh.read()
        problems = []
        vcd.check_piece(piece, text, f, problems, allowed)
        intact = len(problems)
        if a not in text:
            results.append(("KO", piece, label, "phrase absente · phrase absent: %r" % a))
            failed += 1
            continue
        problems = []
        vcd.check_piece(piece, text.replace(a, b), f, problems, allowed)
        ok = intact == 0 and len(problems) >= 1
        results.append(("OK" if ok else "KO", piece, label, "%d divergence(s) · divergence(s), intact %d" % (len(problems), intact)))
        passed, failed = passed + ok, failed + (not ok)
    for state, piece, label, detail in results:
        print("%s  %s — %s — %s" % (state, piece, label, detail))
    print("%d réussies · passed, %d échecs · failed" % (passed, failed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
