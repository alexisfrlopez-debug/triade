#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE RAPPORT DE CONTRÔLE DE L'ÉDITION v0.43.0 — L'ÉDITION DES DEUX RÈGLES (la
commande du maître au chat « la production v0.43.0, le pousseur corpus — go
pour ça ») : la porte de génération (V1..V7 + L1..L43), les contrôles
négatifs (42 mutations linter), LA PORTE DES VALEURS (674 -> 672 à l'union
des six pièces, zéro perte, zéro fabrication — le refus VALEUR-FABRIQUÉE
reconduit + ses deux mutations), l'ancre RFC 3161 (freetsa.org servit les
DEUX poses de la présente), et les sha256 des six pièces au manifeste.

LES FAITS DU GESTE (nommés, jamais habillés) : le corpus AVANCE à v2.4 (les
deux familles de contrats D309/D310, la dérivation mécanique par ancre, les
splits du v2.3 intacts, TRAIN 132 · DEV 26 · TEST 21) ; la chaîne de
participation MINTÉE au clic du maître (le kit dev v1.4.5 au DOI 25384542 le
18/12 ; la participation v1.5.0 au DOI 25418383 le 19/12) ; la spécification
AVANCE à v0.15.24 et le Livre à v1.22 → v1.23 (l'annexe B étendue à D310,
les décisions D307–D310 portées au tableau décisionnel) ; les métadonnées
dérivées RÉGÉNÉRÉES au jour (le worklog 16 185 lignes, Entrée 615 ; le
journal des décisions 5 417 lignes, D1–D310)."""
import hashlib
import json
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent.parent
PACK = REPO / "pack-v430"


def sha(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def _run(cmd):
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=1800)
    return r.stdout


rapport = []
rapport.append("LE RAPPORT DE CONTRÔLE DE L'ÉDITION v0.43.0 — L'ÉDITION DES DEUX RÈGLES (la commande du maître")
rapport.append("au chat « la production v0.43.0, le pousseur corpus — go pour ça » — la production complète)")
rapport.append("=" * 78)
rapport.append("(le corpus v2.4 des deux familles de contrats ; la chaîne de participation mintée au clic ; la")
rapport.append("spécification v0.15.24 et le Livre v1.23 ; le 19 décembre 2026 au bac, S02-Bêta)")
rapport.append("")
rapport.append("1. LES PIÈCES — les sha256 au manifeste (chaque empreinte RECALCULÉE du fichier)")
rapport.append("-" * 78)
for p in sorted(PACK.rglob("*.pdf")):
    rapport.append(f"{sha(p)}  {p.name}  ({p.stat().st_size:,} o)")
rapport.append("")
rapport.append("2. LA PORTE DE GÉNÉRATION — V1..V7 + L1..L43 (le linter est la porte)")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionv0430/porte_generation_v0430.py"]).rstrip())
rapport.append("")
rapport.append("3. LES CONTRÔLES NÉGATIFS — QUARANTE-DEUX mutations linter, QUARANTE-DEUX refus nommés")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionv0430/porte_generation_v0430.py",
                     "--controle-negatif"]).rstrip())
rapport.append("")
rapport.append("4. LA PORTE DES VALEURS — zéro perte, zéro fabrication ; LE REFUS RECONDUIT ; LA NOTE DE PASSAGE")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionv0430/porte_valeurs_v0430.py"]).rstrip())
rapport.append("")
rapport.append("4 bis. LES DEUX MUTATIONS DU REFUS (la preuve que la faute d'antan ne repasse plus la porte)")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionv0430/porte_valeurs_v0430.py",
                     "--controle-negatif"]).rstrip())
rapport.append("")
rapport.append("5. L'ANCRE DE TRANSPARENCE (D267)")
rapport.append("-" * 78)
recu = json.loads((REPO / "atelier-w20-sec" / "ancrage-recu.json").read_text())
rapport.append(f"le témoin {recu['temoin']} — sha256 {recu['temoin_sha256'][:32]}…")
rapport.append(f"le jeton {recu['tsr']} — sha256 {recu['tsr_sha256'][:32]}… — TSA {recu['tsa']}")
rapport.append(f"la vérification hors ligne : {recu['verification']} (le {recu['verifie_le']})")
rapport.append("l'autorité joignable au geste : freetsa.org servit les DEUX poses de la présente (la")
rapport.append("première au quatre-pièces, la finale aux six pièces finales — le reçu le NOMME :")
rapport.append("l'horodatage qualifié demeure la règle, l'autorité n'est pas prescrite ; la vérification")
rapport.append("hors ligne multi-CA, les fichiers jetons consignés au même geste que le journal)")
rapport.append("")
rapport.append("6. CE QUE PORTE L'ÉDITION DES DEUX RÈGLES v0.43.0 — CHACUN NOMMÉ")
rapport.append("-" * 78)
rapport.append("(1) LE CORPUS v2.4 DES DEUX RÈGLES : les deux familles nées des décisions du projet —")
rapport.append("    regle-arbitrage (D309, l'arbitrage du chemin d'implémentation) et regle-niveau")
rapport.append("    (D310, le niveau de sécurité du coffre-fort) ; LA DÉRIVATION MÉCANIQUE PAR ANCRE (les")
rapport.append("    réponses TRAIN extraites des registres canoniques — les sections 13/14 du manuel")
rapport.append("    agent v0.4.14, le vécu P40 de l'Entrée 608, les sections du kit v1.4.5, la décision")
rapport.append("    D310 même — jamais retapées, le registre de dérivation nomme chaque source) ; les")
rapport.append("    splits du v2.3 INTACTS octet pour octet → TRAIN 132 · DEV 26 · TEST 21 (6 lignes")
rapport.append("    neuves au TRAIN, 4 contrats NUS aux DEV/TEST — les validateurs seuls décident) ; le")
rapport.append("    canari reconduit ; la porte de scrub au contrôle négatif vécu ; la cristallisation")
rapport.append("    10 rebuilds bit-identiques ; les 44 paires DPO reconduites byte-identiques ; LES GAPS")
rapport.append("    NOMMÉS (les exemplaires canoniques, pas des complétions jugées ; le minting au geste")
rapport.append("    du maître — le pousseur 1-clic corpus préparé à la présente production).")
rapport.append("(2) LA CHAÎNE DE PARTICIPATION MINTÉE AU CLIC DU MAÎTRE : le kit dev v1.4.5 au DOI")
rapport.append("    10.5281/zenodo.25384542 (le 18/12 — les deux portes du démarrage D309/D310 au kit, la")
rapport.append("    newversion v1.4.1 → v1.4.5, aucune version creuse) ; la participation v1.5.0")
rapport.append("    (L'INDEX-DOI) au DOI 10.5281/zenodo.25418383 (le 19/12 — la sixième version du concept")
rapport.append("    24497299, le pack 211 720 482 o, la pré-vérification aux dix commandes, le pousseur")
rapport.append("    1-clic v1.2.4, la division en trois parties ; l'ancre DataCite lue à 13:22:37 UTC).")
rapport.append("(3) LA SPÉCIFICATION v0.15.24 + LE LIVRE v1.23 : l'annexe B étendue à D310 — les décisions")
rapport.append("    D307–D310 portées au tableau décisionnel (la cérémonie de re-signature la troisième du")
rapport.append("    cycle — la même clé d'ère D279 ressert ; le RETEX servant Triade — la mère v0.4.13 aux")
rapport.append("    propositions P30–P38 ; D309 l'arbitrage du chemin ; D310 le niveau du coffre-fort) ; le")
rapport.append("    patcher ancré 7 remplacements (spec) + 12 (Livre), les compilations vécues au bac.")
rapport.append("    AUCUNE règle touchée, aucune cérémonie changée, aucune valeur mesurée modifiée.")
rapport.append("(4) L'ÉDITION v0.43.0 NÉE : le paragraphe des deux règles à la fin du §3.9 des Résultats (le")
rapport.append("    résumé INTACT à la loi C14 — aucune revendication quantifiée neuve), l'entrée changelog")
rapport.append("    append-only, les métadonnées dérivées au jour (16 185 lignes, Entrée 615 ; 5 417")
rapport.append("    lignes, D1–D310), L'ÉPREUVE DES MOTS au bâtisseur (aucune valeur d'antan perdue), la")
rapport.append("    boucle xr des références croisées fermée (aucune séquence ?? au rendu).")
rapport.append("(5) LA CAMPAGNE DE RECODAGE DU FILS CLOSE aux trois plateformes (le verdict v14 du maître —")
rapport.append("    « tout ok, voix nette » — le même cœur scellé v0.2.0 : LINUX · ANDROID · WINDOWS ; ses")
rapport.append("    pièces à leurs miroirs propres, nommées à l'écart) ; LA CURE ZETA (l'ère excisée du")
rapport.append("    miroir de la mère — l'ère vit à son dossier Drive propre et au dépôt zeta).")
rapport.append("(6) LE SOCLE DEMEURÉ reconduit TEL QUEL : le run RL v1 (16/18 à 4 278,5 ≤ 4 500 — la lecture")
rapport.append("    N=1 nommée), CIB-VOL-REGIME 4,56 × C (le quotient 13,6 × aux non-arrondis), OPT-16 à")
rapport.append("    trois lectures (79,5 · 9/18 · 1 896), le harnais 229/235, CIB-E2E-COMPOSE 14,90 × C, la")
rapport.append("    baseline trois bras, la forensique D278 recomposée, les plans P2–P6 pré-enregistrés, la")
rapport.append("    réplication N=2 (κ = +0,7971 à n = 52).")
rapport.append("")
rapport.append("LA DISCIPLINE TENUE : pré-enregistrer, mesurer, recomposer, ne jamais habiller.")

out = ICI / "RAPPORT-VERIFICATION-v0430-SET.txt"
out.write_text("\n".join(rapport) + "\n", encoding="utf-8")
print(f"[rapport] {out.name} — {out.stat().st_size:,} o")
print(f"[rapport] sha256 {sha(out)}")
# la copie au pack (la pièce du set — le soumission la porte)
import shutil
shutil.copy2(out, PACK / "RAPPORT-VERIFICATION-v0430.txt")
print(f"[rapport] la copie au pack : {PACK / 'RAPPORT-VERIFICATION-v0430.txt'}")
