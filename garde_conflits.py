#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""garde_conflits.py — LA GARDE DE MARQUEURS DE CONFLIT (S03, la vague 37,
née à la réparation du registre DECISIONS.md le 09/12/2026 — la consigne
PERMANENTE de l'amélioration continue de la coordination).

LA LEÇON VÉCUE : le merge aef731ad (la P2, CH-08) résolut le FOND du
conflit (la D286 de S02 prime, la mienne renumérotée D287) mais commita
les MARQUEURS mêmes (« ======= » et « >>>>>>> origin/main ») avec le
doublon de la D286 — le résidu vécut TROIS commits et un push au distant
avant d'être vu, parce qu'AUCUNE garde ne cherchait les marqueurs. La
présente garde est la cure : ELLE CHERCHE.

LA RÈGLE : aucun fichier suivi du dépôt ne porte de marqueur de conflit
git — une ligne «<<<<<<<», une ligne d'EXACTEMENT sept «=», une ligne
«>>>>>>>». Les séparateurs longs (les règles de jugement, les rapports)
sont ADMIS : la garde ne frappe que le MARQUEUR EXACT de git, jamais le
soulignement décoratif. Fail-closed : toute détection = code 1, la liste
nommée (fichier, ligne, le marqueur) ; zéro détection = code 0.

LES LIMITES NOMMÉES (C43) : la garde lit les fichiers TEXTE suivis (les
suffixes nommés ci-dessous), pas les binaires ; elle ne juge pas le FOND
d'une fusion (le doublon de fond — deux entrées identiques — se nomme à
la relecture, la garde ne fait pas de diff sémantique) ; elle ne remplace
pas le rejeu des recoupes md5 aux trois bords.

Usage :
  python3 garde_conflits.py            (la garde sur le dépôt)
  python3 garde_conflits.py --test     (le contrôle négatif : une fixture
                                        portant les TROIS marqueurs doit
                                        être ATTRAPÉE — la loi 8)
"""
from __future__ import annotations

import pathlib
import re
import sys
import tempfile

# Les marqueurs EXACTS de git (les décorations longues demeurent admises).
MARQUEUR_DEBUT = re.compile(r"^<{7}( |$)")          # « <<<<<<< » ou « <<<<<<< HEAD »
MARQUEUR_MILIEU = re.compile(r"^={7}$")             # EXACTEMENT sept « = »
MARQUEUR_FIN = re.compile(r"^>{7}( |$)")            # « >>>>>>> » ou « >>>>>>> origin/main »

SUFFIXES = {".md", ".txt", ".py", ".json", ".csv", ".tex", ".sh", ".bat",
            ".c", ".h", ".js", ".ts", ".yml", ".yaml", ".toml", ".ini",
            ".cfg", ".xml", ".html", ".css"}

RACINE = pathlib.Path(__file__).resolve().parent


def fichier_texte(chemin: pathlib.Path) -> bool:
    return chemin.suffix.lower() in SUFFIXES


def scanner(racine: pathlib.Path) -> list[tuple[str, int, str]]:
    """Retour la liste des détections (fichier relatif, n° de ligne, extrait)."""
    detections = []
    for chemin in sorted(racine.rglob("*")):
        if not chemin.is_file() or not fichier_texte(chemin):
            continue
        relatif = chemin.relative_to(racine)
        try:
            lignes = chemin.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for numero, ligne in enumerate(lignes, 1):
            if MARQUEUR_DEBUT.match(ligne) or MARQUEUR_MILIEU.match(ligne) \
                    or MARQUEUR_FIN.match(ligne):
                detections.append((str(relatif), numero, ligne[:60]))
    return detections


def controle_negatif() -> bool:
    """La loi 8 : la garde neuve est FALSIFIÉE avant d'être déclarée tenant —
    une fixture portant les TROIS marqueurs (et UN soulignement long admis)
    doit être ATTRAPÉE aux trois lignes, et la longue décoration IGNORÉE."""
    with tempfile.TemporaryDirectory() as tmp:
        racine = pathlib.Path(tmp)
        piece = racine / "fixture-conflit.md"
        piece.write_text(
            "titre de la fixture\n"
            "============================================================\n"
            "<<<<<<< HEAD\n"
            "la ligne de la branche locale\n"
            "=======\n"
            "la ligne du distant\n"
            ">>>>>>> origin/main\n",
            encoding="utf-8",
        )
        detections = scanner(racine)
        attendu = {("fixture-conflit.md", 3), ("fixture-conflit.md", 5),
                   ("fixture-conflit.md", 7)}
        vus = {(f, n) for f, n, _ in detections}
        ok = vus == attendu
        print("  la fixture aux TROIS marqueurs : "
              f"{len(vus)}/3 attrapés, le soulignement long "
              f"{'IGNORÉ' if ('fixture-conflit.md', 2) not in vus else 'ATTRAPÉ À TORT'}"
              f" -> {'OK' if ok else 'ÉCART'}")
        return ok


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--test":
        print("=== LE CONTRÔLE NÉGATIF DE LA GARDE DE CONFLIT (la loi 8) ===")
        ok = controle_negatif()
        print(f"[contrôle négatif] {'VERT' if ok else 'ROUGE'}")
        return 0 if ok else 2
    if len(sys.argv) != 1:
        print(__doc__)
        return 2
    detections = scanner(RACINE)
    if detections:
        print(f"REFUS — {len(detections)} marqueur(s) de conflit git au dépôt :")
        for fichier, numero, extrait in detections:
            print(f"  - {fichier}:{numero} : {extrait}")
        print("La fusion qui laisse ses marqueurs n'est pas une fusion : "
              "réparer AVANT tout push (le fond des deux vérités demeure, "
              "les marqueurs et les doublons partiels).")
        return 1
    print("VERT — aucun marqueur de conflit git au dépôt "
          f"({len(SUFFIXES)} suffixes texte scannés, les séparateurs longs admis).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
