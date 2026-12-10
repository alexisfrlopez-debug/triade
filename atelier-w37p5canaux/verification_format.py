#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verification_format.py — LA COMPATIBILITÉ AU JOURNAL RÉEL DU MESUREUR
SCELLÉ (P5, l'atelier w37p5canaux).

LA QUESTION : l'adjudicateur réutilisable lit-il LE FORMAT QUE LE MESUREUR
SCELLÉ dudect_v150 ÉCRIT VRAIMENT ? Le journal réel (celui du kit W36, la
preuve du laboratoire) porte LES QUATRE CIBLES dans UN SEUL csv — la pièce
du dépôt scripts/kits_mesure_v150/kit_dudect/journal-dudect-1794418703.csv
(58 364 o, l'exécution POSIX du bac, l'Entrée 261). La présente vérifie LA
FORME SEULE : chaque cible y donne N lignes « fixe » et N « aleatoire »
entières, lues par lire_journal de l'adjudicateur.

AUCUN CHIFFRE DE MESURE N'EST PRODUIT ICI (la règle W36 : l'autotest prouve
le MÉCANISME, la mesure appartient au poste du maître) — ni t, ni p, ni
verdict : la vérification s'arrête à la FORME (les comptes de lignes et les
cycles entiers), c'est écrit dans l'ORDRE du code.

Usage : python3 verification_format.py [chemin-du-journal]   (défaut : la
pièce du dépôt)
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from adjudicateur_canaux import lire_journal  # noqa: E402

DEFAUT = os.path.join("..", "scripts", "kits_mesure_v150", "kit_dudect",
                      "journal-dudect-1794418703.csv")
CIBLES_REELLES = ["tls13-02", "tls13-13", "tls13-16", "tls13-17"]
N_ATTENDU = 200  # le journal réel est un run à N=200


def main() -> int:
    chemin = sys.argv[1] if len(sys.argv) > 1 else DEFAUT
    if not os.path.isfile(chemin):
        chemin = os.path.join(os.path.dirname(os.path.abspath(__file__)), DEFAUT)
    if not os.path.isfile(chemin):
        print(f"PIÈCE ABSENTE — {chemin} : le journal réel du mesureur scellé "
              "est requis (la pièce du dépôt)")
        return 2
    ok = True
    print("=== LA COMPATIBILITÉ AU JOURNAL RÉEL DU MESUREUR SCELLÉ "
          "(la forme seule — aucun chiffre de mesure) ===")
    print(f"pièce : {chemin}")
    for cible in CIBLES_REELLES:
        try:
            fixes, aleas = lire_journal(chemin, cible, N_ATTENDU)
            bon = len(fixes) == N_ATTENDU and len(aleas) == N_ATTENDU \
                and all(isinstance(c, int) for c in fixes + aleas)
            print(f"  {cible:<9} : {len(fixes)} fixes / {len(aleas)} "
                  f"aléatoires, cycles entiers -> "
                  f"{'LU' if bon else 'ÉCART'}")
            ok &= bon
        except ValueError as exc:
            print(f"  {cible:<9} : REFUS — {exc}")
            ok = False
    print(f"[compatibilité] {'VERT' if ok else 'ROUGE'} — l'adjudicateur lit "
          "le format multi-cibles du mesureur scellé TEL QUEL (les journaux "
          "mono-cible du W36 demeurent admis : les deux conventions cohabitent)")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
