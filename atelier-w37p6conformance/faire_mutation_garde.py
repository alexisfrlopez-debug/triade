#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""faire_mutation_garde.py — LE CONTRÔLE NÉGATIF P6 : la copie de laboratoire
du modèle v153 avec LA GARDE D'ANTAN RESTAURÉE (la mutation d'UN point).

LE GESTE (le prompt P6) : « le garde annulé par l'extension, restauré en
mutation, doit être attrapé » — l'extension 5ey7gmjra annula la moitié de
garde « phase == "canonique" » de la règle falsifie_conteneur (la garde v150
était trap_ok ∧ canonique ; la garde v153 est trap_ok seul). La présente
RESTAURE la garde d'antan SUR COPIE DE LABORATOIRE (jamais l'artefact
atelier-cf3-5ey7gmjra/modele_invariant_v153.py — la loi de la falsification
sur copies de labo, jamais l'artefact scellé) : la campagne rejouée contre
la copie mutée DOIT attraper la classe des 660 — la preuve que la campagne
n'est pas vacueuse et que la frontière tient à la garde exactement.
"""
from __future__ import annotations

import hashlib
import pathlib
import difflib

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
V153 = REPO / "atelier-cf3-5ey7gmjra" / "modele_invariant_v153.py"
LABO = ICI / "labo"
SORTIE = LABO / "modele_v153_garde_mutee.py"

GARDE_V153 = """            # L'EXTENSION 5ey7gmjra : la garde devient trap_ok SEUL — la
            # falsification PROUVÉE détruit LOCALEMENT aux DEUX phases (la
            # session ouverte comprise : la sentinelle concrète court sur
            # le canonique du conteneur, pas sur le brouillon de session)
            if trap_ok:
                return avec(detruit=True)
            return None"""

GARDE_MUTÉE = """            # LA MUTATION DE LABORATOIRE (P6, le contrôle négatif) : la
            # garde d'antan v0.15.0 RESTAURÉE sur la copie de labo — trap_ok
            # ET phase canonique — JAMAIS l'artefact v153 (la loi des copies
            # de laboratoire, jamais l'original)
            if trap_ok and phase == "canonique":
                return avec(detruit=True)
            return None"""


def main() -> int:
    LABO.mkdir(exist_ok=True)
    source = V153.read_text(encoding="utf-8")
    assert source.count(GARDE_V153) == 1, "la garde v153 doit être unique"
    muté = source.replace(GARDE_V153, GARDE_MUTÉE)
    # l'en-tête de la copie de labo nommée
    muté = muté.replace(
        '"""modele_invariant_v153.py — LE MODÈLE FORMEL NON BORNÉ DE CF3, ÉTENDU :',
        '"""modele_v153_garde_mutee.py — LA COPIE DE LABORATOIRE du v153, la '
        'garde d\'antan RESTAURÉE\n(le contrôle négatif P6 de '
        'w37p6conformance — la mutation d\'UN point sur copie, l\'artefact '
        'v153 INTACT) :', 1)
    SORTIE.write_text(muté, encoding="utf-8")

    h_src = hashlib.sha256(V153.read_bytes()).hexdigest()
    h_mut = hashlib.sha256(SORTIE.read_bytes()).hexdigest()
    print(f"v153 (l'artefact)   sha256 {h_src}")
    print(f"copie mutée (labo)  sha256 {h_mut}")
    diff = list(difflib.unified_diff(
        source.splitlines(), muté.splitlines(),
        fromfile="modele_invariant_v153.py", tofile="labo/modele_v153_garde_mutee.py",
        lineterm=""))
    print("\n".join(diff))
    print(f"\nLA MUTATION GRAVÉE : {SORTIE}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
