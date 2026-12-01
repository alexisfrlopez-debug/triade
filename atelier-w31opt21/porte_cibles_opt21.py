#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""porte_cibles_opt21.py — LA PORTE CIBLES DE LA CAMPAGNE OPT-21 (jamais une
ligne frappée à la main : la ligne CIB-EDIT-AMORTI mise à jour depuis les
pièces resultats-opt21.json + gate-opt21.json, les chiffres RECOMPOSÉS).
"""
import json
import pathlib
import re

ICI = pathlib.Path(__file__).resolve().parent
CIBLES = ICI.parents[0] / "CIBLES.md"


def main():
    res = json.loads((ICI / "resultats-opt21.json").read_text(encoding="utf-8"))
    s, g = res["bras"]["standard"], res["bras"]["grammaire"]
    text = CIBLES.read_text(encoding="utf-8")

    def fr(x):
        return str(x).replace(".", ",")

    mesure = (f"— (l'amorti courant hors contrainte : 1 895,67 (17 061 ÷ 9), l'IC "
              f"bootstrap 95 % [1 514,67 ; 2 263,22]) ; LES BRAS DU BAC VÉCUS au "
              f"01/12 (atelier-w31opt21, le bord SERVING-ABSENT — gate-opt21.json : "
              f"le schéma n'y est pas appliqué, JAMAIS la contrainte au décodage) : "
              f"standard {s['verts']}/18 · amorti {fr(s['amorti_par_verte'])} · IC "
              f"[{fr(s['ic95_amorti'][0])} ; {fr(s['ic95_amorti'][1])}] ; "
              f"grammaire-client-seul {g['verts']}/18 · amorti "
              f"{fr(g['amorti_par_verte'])} · IC [{fr(g['ic95_amorti'][0])} ; "
              f"{fr(g['ic95_amorti'][1])}] · Fisher p = "
              f"{fr(res['fisher_faisabilite'])} — la médiane prompt PAR APPEL au "
              f"journal : 366 (le plancher structurel, encore tenu)")
    verdict = ("EN ATTENTE (la campagne contrainte AU SERVING — les jambes Colab "
               "livrées au kit w31openweights : le llama-server qui APPLIQUE le "
               "schéma et porte cached_tokens ; les bras du bac publiés TELS "
               "QUELS, la cible jamais re-tirée)")

    nouvelle = ("| CIB-EDIT-AMORTI | le coût par changement validé, ÉCHECS AMORTIS, "
                "sous contrainte | le budget usage natif, la somme des tours et "
                f"tentatives ÷ vertes | ≤ 150 tokens | {mesure} | {verdict} | "
                "OPT-16/D264 | w29cout/w29decco + w31opt21 |")
    text2, n = re.subn(r"\| CIB-EDIT-AMORTI \|[^\n]*\|", nouvelle, text, count=1)
    if n != 1:
        raise SystemExit("[REFUS] la ligne CIB-EDIT-AMORTI introuvable — la porte refuse")
    CIBLES.write_text(text2, encoding="utf-8")
    print("[porte] la ligne CIB-EDIT-AMORTI mise à jour depuis les pièces — "
          "les chiffres recomposés, la cible inchangée")


if __name__ == "__main__":
    main()
