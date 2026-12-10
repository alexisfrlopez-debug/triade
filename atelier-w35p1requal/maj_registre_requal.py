#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MISE À JOUR DU REGISTRE DES PREUVES — LA REQUALIFICATION (le prompt P1,
geste 2bis) : les lignes L1a/L2/négatif requalifiées, AUCUNE valeur mesurée
touchée (les durées, plafonds, verdicts et budgets demeurent octet pour
octet) ; l'opérande dérivé fautif (14,3 → 14,0 Gio) corrigé ET NOMMÉ (D278).
Chaque remplacement EST ANCRÉ (refus si l'ancre manque ou n'est pas unique)."""
import json
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[1]
REG = REPO / "PREUVES-STATUTS.json"

d = json.loads(REG.read_text(encoding="utf-8"))
tam = d["tamarin"]
FAITS = []


def remplace(txt, ancien, nouveau, nom):
    if ancien not in txt:
        raise SystemExit(f"[registre] ANCRE INTROUVABLE — {nom}")
    if txt.count(ancien) != 1:
        raise SystemExit(f"[registre] ANCRE NON UNIQUE — {nom}")
    FAITS.append(nom)
    return txt.replace(ancien, nouveau)


# --- (1) la ligne L2 : l'opérande recomposé + le segment nommé --------------
tam["verdicts"]["L2"] = remplace(
    tam["verdicts"]["L2"],
    "(contre 617,98 s à 14,3 Gio) — le mur superlinéaire",
    "(contre 617,98 s à 14,0 Gio — l'opérande RECOMPOSÉ de la sortie brute à la "
    "requalification D278 : ulimit -v = 14 680 064 Kio = 14,0 Gio exactement, le "
    "« 14,3 Gio » d'antan fut la glisse de transcription, NOMMÉE) — le segment "
    "14,0 → 22,0 localement super-linéaire (b = 1,18), la plage GLOBALE "
    "sous-linéaire (b = 0,47)",
    "L2 l'opérande 14,0 recomposé")

# --- (2) la ligne L2 : la courbe à cinq tailles requalifiée -----------------
tam["verdicts"]["L2"] = remplace(
    tam["verdicts"]["L2"],
    "LA COURBE DU MUR À CINQ TAILLES [4 → 14,3 → 22,0 → 49,5 → 82,0 Gio] : la "
    "superlinéarité démontrée sur un ordre de grandeur de plus (×3,7 la mémoire, "
    "×1,65 le temps tenu), le mur tient à toute taille éprouvée — la voie 3 (les "
    "murs acceptés comme résultat) RENFORCÉE ET INATTAQUABLE, le reproche « pas "
    "essayé plus grand » CLOS",
    "LA COURBE DU MUR À CINQ TAILLES [11,2 → 14,0 → 22,0 → 49,5 → 82,0 Gio] — "
    "LA LECTURE REQUALIFIÉE (D278, les opérandes en main) : le temps-au-mur "
    "CROISSANT GLOBALEMENT (×2,70 sur la plage ×7,32 en mémoire), NON MONOTONE au "
    "point 14,0 Gio (−4,3 % contre 11,2 Gio : « plus de mémoire tient "
    "strictement plus longtemps » est FAUX à ce point), QUASI CONSTANT de 22,0 à "
    "49,5 Gio (+0,8 %), la croissance SOUS-LINÉAIRE à rendements décroissants "
    "(l'ajustement log-log aux cinq points : T ~ M^0,47, R² = 0,87) ; le segment "
    "22,0 → 82,0 : ×3,73 la mémoire pour ×1,66 le temps (exposant local 0,38) — "
    "×3,7 N'EST PAS un ordre de grandeur, la plage complète ×7,3 non plus ; le "
    "mur tient à toute taille ÉPROUVÉE (murs virtuels posés par le notebook, "
    "ulimit -v = RAM − 1,5 Gio) — structurel au-delà du périmètre éprouvé : NON "
    "REVENDIQUÉ ; la voie 3 (les murs acceptés comme résultat) RENFORCÉE AU "
    "PÉRIMÈTRE ÉPROUVÉ, le reproche « pas essayé plus grand » TRAITÉ AU "
    "PÉRIMÈTRE ÉPROUVÉ (82,0 Gio, l'ordinal A100 troisième — une machine "
    "au-delà demeure non éprouvée)",
    "L2 la courbe requalifiée")

# --- (3) la ligne L1a : le « structurel » borné au périmètre éprouvé --------
tam["decomposition_v3d"]["L1a"] = remplace(
    tam["decomposition_v3d"]["L1a"],
    "— l'étage connaissance dépasse VRAIMENT 82 Gio : le mur n'est pas une "
    "artefact de taille, il est structurel",
    "— l'étage connaissance dépasse VRAIMENT 82 Gio : le mur tient à toute "
    "taille ÉPROUVÉE (22,0 · 49,5 · 82,0 Gio, les trois runs légitimes ; "
    "l'ajustement aux trois points T ~ M^0,25, R² = 0,97) — structurel au-delà "
    "du périmètre éprouvé : NON REVENDIQUÉ (aucun run sans plafond volontaire "
    "ne sépare le mur de l'outil du mur du problème — la requalification D278)",
    "L1a le structurel borné")

# --- (4) la ligne du négatif : l'opérande recomposé -------------------------
tam["negatif"] = remplace(
    tam["negatif"],
    "la profondeur 4 atteinte (contre 3 à 14,3 Gio)",
    "la profondeur 4 atteinte (contre 3 à 14,0 Gio — l'opérande recomposé, D278)",
    "négatif l'opérande 14,0")

# --- (5) la ligne de statut : la courbe requalifiée -------------------------
tam["statut"] = remplace(
    tam["statut"],
    "LA COURBE DU MUR À CINQ TAILLES [bac 4 Gio → Colab 14,3 → 22,0 → 49,5 → "
    "82,0 Gio] : la superlinéarité démontrée sur un ordre de grandeur — le mur "
    "tient à toute taille éprouvée, y compris AU-DELÀ de la VM 64 Go conseillée "
    "à l'Entrée 531 : la voie 3 (publier la frontière comme le résultat honnête "
    "de la campagne) RENFORCÉE",
    "LA COURBE DU MUR À CINQ TAILLES [11,2 → 14,0 → 22,0 → 49,5 → 82,0 Gio — "
    "les murs virtuels Colab ; le bac 4 Gio à part, l'écart d'environnement "
    "nommé] : LA LECTURE REQUALIFIÉE (D278) — le temps-au-mur croissant "
    "globalement (×2,70 sur la plage ×7,32), non monotone au point 14,0 Gio "
    "(−4,3 %), quasi constant de 22,0 à 49,5 Gio (+0,8 %), la croissance "
    "sous-linéaire à rendements décroissants (T ~ M^0,47, R² = 0,87) — le mur "
    "tient à toute taille ÉPROUVÉE, y compris AU-DELÀ de la VM 64 Go conseillée "
    "à l'Entrée 531 (82,0 Gio vécu, l'ordinal A100 troisième — le périmètre "
    "éprouvé, jamais « CLOS ») : la voie 3 (publier la frontière comme le "
    "résultat honnête de la campagne) RENFORCÉE AU PÉRIMÈTRE ÉPROUVÉ",
    "statut la courbe requalifiée")

# --- la garde : aucune valeur mesurée touchée -------------------------------
for attendu in ("645,686", "617,98", "1 053,744", "1 062,643", "1 745,01",
                "572,393", "668,247", "805,461", "368,689", "686,736",
                "1 242,333", "1 802,212", "14 680 064"):
    assert attendu in json.dumps(tam, ensure_ascii=False), f"valeur perdue : {attendu}"
for banni in ("superlinéarité démontrée", "INATTAQUABLE", "un ordre de grandeur de plus"):
    assert banni not in json.dumps(tam, ensure_ascii=False), f"le banni vit : {banni}"

REG.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print("[registre] requalifié :")
for f in FAITS:
    print("  -", f)
print("[registre] la garde : 13 valeurs mesurées vérifiées présentes, "
      "3 qualificatifs bannis absents")
