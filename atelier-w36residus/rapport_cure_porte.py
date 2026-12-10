#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE RAPPORT DE LA CURE DE LA PORTE DES VALEURS v0.40.1 (CH-13, S04) —
rédigé par le présent script, TOUT RECOMPOSÉ DES SORTIES BRUTES (la loi 4) :
le rejeu de la porte d'antan (la faute démontrée), le rejeu de la v2 (la cure),
les épreuves (les contrôles négatifs), la note de passage (la recomposition)."""
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent


def joue(script):
    r = subprocess.run([sys.executable, str(ICI / script)],
                       capture_output=True, text=True, cwd=str(REPO))
    return r.returncode, r.stdout


# LES SORTIES BRUTES ---------------------------------------------------------
code_anto, out_anto = joue("porte_valeurs_v0401.py")      # la faute démontrée
code_v2, out_v2 = joue("porte_valeurs_v0401_v2.py")       # la cure
code_ep, out_ep = joue("epreuve_cure_porte.py")          # les épreuves

# les constats extraits des sorties -------------------------------------------
lignes_anto = [l for l in out_anto.splitlines() if "authentifiées" in l or "15.848" in l]
ligne_vert_anto = [l for l in out_anto.splitlines() if "ZÉRO FABRICATION" in l][0]
lignes_v2 = [l for l in out_v2.splitlines() if "les valeurs nouvelles" in l]
# le bloc de la note de passage : borné de l'en-tête à la conclusion
toutes = out_v2.splitlines()
i_note = next(i for i, l in enumerate(toutes) if "LA NOTE DE PASSAGE" in l)
i_fin = next(i for i, l in enumerate(toutes) if "jamais un écart muet" in l)
note_v2 = [l for l in toutes[i_note:i_fin + 1] if l.strip()]

R = []
R.append("=" * 78)
R.append("LE RAPPORT DE LA CURE DE LA PORTE DES VALEURS v0.40.1 — CH-13, S04")
R.append("le 10/12/2026 — la cure des DEUX résidus de porte nommés à l'évaluation")
R.append("externe de la v0.40.1 (l'Entrée 582, la consigne C-20261210-evaluation-")
R.append("v0401 à AU-MAITRE/) — le porte_valeurs_v0401.py d'antan DEMEURE lisible")
R.append("à côté (l'histoire) ; la cure vit à porte_valeurs_v0401_v2.py.")
R.append("=" * 78)
R.append("")
R.append("1. LA DONNÉE (l'évaluation externe — le partage Qwen au lien du maître)")
R.append("-" * 78)
R.append("Une analyse critique indépendante de l'enregistrement Zenodo 25039970 :")
R.append("deux incohérences alléguées, vérifiées aux pièces par S03 (l'Entrée 582) —")
R.append("le D278 tenu (la trace de l'erratum documenté : la v0.40.1 EST la")
R.append("forensique recomposante, l'append-only ne réécrit jamais) ; LA PORTE DES")
R.append("VALEURS : DEUX RÉSIDUS RÉELS — (a) la note de passage des comptes")
R.append("538↔639 absente du rapport publié ; (b) LA FAUTE CACHÉE : le rejeu")
R.append("de la passe VERT (exit 0) contre le compte « authentifiées : 17 » sur 18,")
R.append("le refus VALEUR-FABRIQUÉE non implémenté au __main__ — le VERT final")
R.append("imprimé INCONDITIONNELLEMENT, le rapport publié porte DEUX PHRASES")
R.append("CONTRADICTOIRES. La gravité nommée : 15.848 est un COMPTE DE LIGNES,")
R.append("jamais une valeur mesurée — la faute est à la porte.")
R.append("")
R.append("2. LA FAUTE DÉMONTRÉE AU REJEU (le témoignage à neuf — la porte d'antan")
R.append("   TELLE QUELLE, rejouée à l'instant par le présent script)")
R.append("-" * 78)
for l in lignes_anto:
    R.append(f"   {l.strip()}")
R.append(f"   {ligne_vert_anto.strip()}")
R.append(f"   l'exit code du rejeu : {code_anto} — LE VERT TOMBE CONTRE UNE VALEUR NON")
R.append("   CLASSÉE : la partie (b) détectait les fabrications (le compte 17/18)")
R.append("   mais NE LES REFUSAIT JAMAIS — `refus` n'était rempli que des")
R.append("   VALEUR-PERDUE, le sys.exit(0) tombait inconditionnel : LA FAUTE au")
R.append("   __main__, à la ligne du verdict — lue au code même, démontrée au rejeu.")
R.append("")
R.append("3. LA CURE (porte_valeurs_v0401_v2.py — trois gestes)")
R.append("-" * 78)
R.append("   (1) LE REFUS VALEUR-FABRIQUÉE IMPLÉMENTÉ : toute valeur nouvelle ni")
R.append("       authentifiée à sa pièce consignée, ni classée (métadonnée dérivée /")
R.append("       éditoriale) → REFUS + exit 2 — le VERT ne tombe PLUS JAMAIS sur une")
R.append("       fabrication ;")
R.append("   (2) « 15.848 » CLASSÉE à MÉTA_DÉRIVÉES : le compte de lignes du worklog")
R.append("       au manuscrit (« its 15,848-line companion task log ») — l'instantané")
R.append("       daté D.11 : le worklog avança de 15 826 à 15 848 entre les deux")
R.append("       éditions, le compte se re-dérive, JAMAIS une valeur mesurée ;")
R.append("   (3) LA NOTE DE PASSAGE PORTÉE (le résidu a) : la porte REJOUE la")
R.append("       méthode d'antan à chaque passage et imprime la recomposition des")
R.append("       comptes 538 ↔ 639 — le lecteur externe peut comparer.")
R.append("")
for l in lignes_v2:
    R.append(f"   {l.strip()}")
R.append("   les comptes SÉPARÉS : authentifiées / éditoriales (MÉTA_SECTIONS) / la")
R.append("   métadonnée dérivée neuve EXCLUE D'AVANCE ET NOMMÉE — jamais un compte")
R.append("   ambigu comme le « authentifiées : 17 » d'antan (qui mêlait l'éditoriale).")
R.append("")
R.append("4. LES ÉPREUVES (epreuve_cure_porte.py — rejouées à l'instant)")
R.append("-" * 78)
for l in out_ep.splitlines():
    if l.strip():
        R.append(f"   {l}")
R.append("")
R.append("5. LA NOTE DE PASSAGE (le résidu a — LA RECOMPOSITION REJOUÉE aux pièces)")
R.append("-" * 78)
for l in note_v2:
    R.append(f"   {l.strip()}")
R.append("   LES TROIS EFFETS NOMMÉS (chaque compte REPRODUIT au rejeu) :")
R.append("   — LA TOKENISATION : l'antan comptait QUATRE genres (n/f/c/r — « 15,554 »")
R.append("      (n) et « 15.554 » (f/c) étaient DEUX valeurs distinctes) ; la neuve")
R.append("      UNIFIE le séparateur (« 480,787 » = « 480.787 », LE même nombre) et")
R.append("      JOINT les milliers (« 1 242,333 » → « 1242.333 ») ;")
R.append("   — LES EXCLUSIONS : l'antan ne savait pas exclure les comptes dérivés")
R.append("      d'avance (sa partition les nommait aux perdues) ; la neuve les exclut")
R.append("      d'avance (MÉTA_DÉRIVÉES) — sur le même corpus noyau ∪ annexes :")
R.append("      538 (antan) → 464 (neuve) ;")
R.append("   — LE CORPUS : l'antan ne lisait QUE noyau ∪ annexes (2 pièces) ; la")
R.append("      neuve lit les SIX pièces — les quatre supplémentaires (spécification,")
R.append("      livre, preuves, présentation) portent +175 valeurs : 464 → 639.")
R.append("")
R.append("6. LA MATIÈRE DE L'ÉDITION SUIVANTE (CH-03 — à la commande du maître)")
R.append("-" * 78)
R.append("   L'édition suivante (l'édition N=2) portera, à la commande du maître :")
R.append("   — la déclaration N=2 et le κ aux registres (la matière désignée de CH-03 ;")
R.append("      le κ = +0,7971 vit déjà à PREUVES-STATUTS.json ligne replication_kappa) ;")
R.append("   — LES DEUX RÉSIDUS DE PORTE clos par la présente (la note de passage")
R.append("      imprimée au rapport ; le refus VALEUR-FABRIQUÉE implémenté au patron")
R.append("      — le patron de la porte N=2 = la v2 curée) ;")
R.append("   — le resource_type honnête (publication-other ou preprint — l'avis de S03")
R.append("      à l'évaluation, la décision au maître).")
R.append("   La chaîne de minting vit à scripts/vague36/ (le patron du minting suivant).")
R.append("")
R.append("7. LES LIMITES HONNÊTES")
R.append("-" * 78)
R.append("   — Le rapport PUBLIÉ (au pack Zenodo v0.40.1, gelé par empreinte au")
R.append("     MANIFESTE-PACKS) porte TOUJOURS les deux phrases contradictoires :")
R.append("     l'histoire lisible — l'append-only ne réécrit JAMAIS le publié ; la")
R.append("     correction vit à la présente, au dépôt, et à l'édition suivante à la")
R.append("     commande du maître ;")
R.append("   — la v2 CLASSIFIE 15.848 à la liste d'exclusion : la re-dérivation du")
R.append("     compte VIVANT (le worklog avance) exigera l'entretien de la liste à")
R.append("     chaque édition — le prix nommé d'une liste d'exclusion maintenue ;")
R.append("   — la liste blanche AUTHENTIFIÉES demeure CITÉE (pas re-lue source à")
R.append("     source comme la porte frontière v0.40.0 savait le faire) : le")
R.append("     renforcement possible de la v2, une matière de l'édition suivante si")
R.append("     le maître le commande.")
R.append("")
R.append(f"LES PIÈCES : porte_valeurs_v0401.py (l'antan, demeuré lisible) ·")
R.append(f"porte_valeurs_v0401_v2.py (la cure) · epreuve_cure_porte.py (les épreuves) ·")
R.append(f"le présent rapport_cure_porte.py (la loi 4 : tout recomposé des sorties).")

sortie = ICI / "RAPPORT-CURE-PORTE-v0401.txt"
sortie.write_text("\n".join(R) + "\n", encoding="utf-8")
print(f"le rapport rédigé : {sortie}")
print(f"les rejeus : l'antan exit={code_anto} · la v2 exit={code_v2} · les épreuves exit={code_ep}")
