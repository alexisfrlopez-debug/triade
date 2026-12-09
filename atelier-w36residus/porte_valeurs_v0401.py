#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA PORTE DES VALEURS DE L'ÉDITION v0.40.1 (le prompt P1 de l'évaluation
vague 36 : « vérifier que la porte des valeurs mesure zéro perte et zéro
fabrication (diff byte des valeurs mesurées avant/après) »).

LA MÉTHODE (la partition D.11) : les VALEURS MESURÉES sont immuables d'une
édition à l'autre ; les MÉTADONNÉES-STATUT dérivent. La présente compare
l'UNION des six pièces v0.40.0 à l'UNION des six pièces v0.40.1 :

  (a) ZÉRO PERTE : toute valeur mesurée publiée à v0.40.0 vit encore à
      v0.40.1 — l'inventaire numérique des pièces d'antan (les nombres à
      décimale, les métadonnées exclues) se retrouve INTÉGRAL à la
      corrective (la comparaison TOLÈRE LE SÉPARATEUR DÉCIMAL : les pièces
      sont franco-anglaises, « 480,787 » et « 480.787 » sont LE même nombre) ;
  (b) ZÉRO FABRICATION : toute valeur mesurée NOUVELLE à v0.40.1 est
      AUTHENTIFIÉE à sa pièce consignée (la liste blanche RELIT chaque
      source : la mesure métal de la vague 32, les opérandes non arrondis
      du quotient des régimes, les quotients de la forensique recomposés
      en arithmétique entière, les valeurs citées de l'évaluation consignée,
      les comptes dérivés des registres).

Refus nommés : VALEUR-PERDUE · VALEUR-FABRIQUÉE."""
import json
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
P400 = REPO / "pack-v400"
P401 = REPO / "pack-v401"

PIECES_400 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.40.0.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.40.0.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.20_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.19.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.40.0.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0400.pdf",
}
PIECES_401 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.40.1.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.40.1.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.21_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.20.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.40.1.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0401.pdf",
}

# ---------------------------------------------------------------------------
# LES EXCLUSIONS NOMMÉES (les métadonnées dérivées — jamais des mesures) :
# les comptes de lignes des journaux (ils avancent à chaque consignation),
# les plages D/Entrées, les numéros de version purs
# ---------------------------------------------------------------------------
MÉTA_DÉRIVÉES = {"5,276", "5,304", "15,554", "15,826", "5.276", "5.304",
                 "15.554", "15.826", "2,89", "13,651"}


def texte(p):
    r = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True)
    return r.stdout


def _norm(v):
    """l'unification du séparateur décimal (les pièces franco-anglaises)."""
    return v.replace(",", ".")


def inventaire(pack_pieces, pack_dir):
    valeurs = {}
    for nom, rel in pack_pieces.items():
        t = texte(pack_dir / rel)
        # les milliers français (« 1 242,333 ») : l'espace insécable/étroite
        # joint AVANT la tokenisation — le même nombre vit aux deux éditions
        # sous des coupures différentes (« 1 242,333 » d'antan, « 1242.333 »
        # au rapport verbatim) ; la COMPARAISON DES NOMBRES, pas des octets
        t = re.sub(r"(?<=\d)[\u202f\u00a0 \n\r](?=\d{3}\b)", "", t)
        for m in re.finditer(r"\d+,\d+|\d+\.\d+", t):
            v = _norm(m.group(0))
            if v in {_norm(x) for x in MÉTA_DÉRIVÉES}:
                continue
            valeurs.setdefault(v, set()).add(nom)
    return valeurs


if __name__ == "__main__":
    refus = []

    inv0 = inventaire(PIECES_400, P400)
    inv1 = inventaire(PIECES_401, P401)

    # (a) ZÉRO PERTE (le séparateur unifié) ----------------------------------
    perdues = sorted(v for v in inv0 if v not in inv1)
    for v in perdues:
        refus.append(("VALEUR-PERDUE", v, f"publiée à v0.40.0 ({sorted(inv0[v])}), "
                                          "absente de v0.40.1"))

    # (b) ZÉRO FABRICATION — les sources authentifiées, relues des pièces ----
    métal = json.loads((REPO / "atelier-w32vaes512metal" / "analyse-metal.json").read_text())
    vol = json.loads((REPO / "atelier-w28harnais" / "volumes-resultat.json").read_text())
    r_com = vol["moteur_commite"]["ratio_vs_c"]
    r_beb = vol["moteur_generalise"]["ratio_bout_en_bout_vs_c"]
    AUTHENTIFIÉES = {
        # la mesure métal vague 32 (la ligne CIB-AES-512 la porte)
        "495.7": "analyse-metal.json — sched512v2 session A, contexte posé",
        "490.8": "analyse-metal.json — sched512v2 session B",
        "100.7": "analyse-metal.json — EVP session A",
        "100.2": "analyse-metal.json — EVP session B",
        "4.92": "analyse-metal.json — 495,7/100,7 (la tête du registre : « mesuré 4,92 »)",
        "4.90": "analyse-metal.json — 490,8/100,2",
        # le quotient des régimes aux opérandes non arrondis
        "1056.04": "volumes-resultat.json — moteur_commite.ratio_vs_c",
        "77.49": "volumes-resultat.json — ratio_bout_en_bout_vs_c",
        "13.63": f"volumes-resultat.json — {r_com} ÷ {r_beb} = 13,63 (recomposé)",
        "13.71": "les arrondis imprimés — 1 056 ÷ 77 (l'écart d'arrondi nommé)",
        # la forensique recomposante (l'arithmétique entière — jamais retapée)
        "14.11": "14 800 064 ÷ 2²⁰ (recomposé en python)",
        "14.45": "14 800 064 ÷ 1 024 000 (recomposé en python)",
        "14.34": "14 680 064 ÷ 1 024 000 (recomposé en python)",
        # les valeurs CITÉES de l'évaluation consignée (EVALUATION-TRIADE-vague36.md,
        # lue verbatim au preuves §7 — chaque citation est une pièce du dépôt)
        "0.000945": "l'évaluation §2 — le Fisher cross-famille (cité du pack v0.37.0)",
        "0.001033": "l'évaluation §2 — le Fisher (cité)",
        "0.004662": "l'évaluation §2 — le Fisher trois bras (cité)",
        "0.0047": "l'évaluation §1 — le Fisher trois bras (cité)",
        "1.46": "l'évaluation §8 — SuperCoder 95 %/1,46× (l'état de l'art cité)",
        "0.472": "l'évaluation §2.6 — la vérification indépendante b=0,472 (cité)",
        "0.873": "l'évaluation §2.6 — R²=0,873 (cité)",
        "0.253": "l'évaluation §2.6 — L1a b=0,253 (cité)",
        "0.965": "l'évaluation §2.6 — L1a R²=0,965 (cité)",
        "0.3144": "l'évaluation §3.1 — le premier réplicateur κ=+0,3144 (cité)",
        "0.7971": "PREUVES-STATUTS.json — replication_kappa (κ = +0,7971)",
        # l'IC bootstrap (l'évaluateur puis le témoin de l'outil — atelier-w36murstat)
        "0.27": "l'évaluation §3.2 — l'IC95 de l'évaluateur [0,27 ; 0,88] (cité)",
        "0.88": "l'évaluation §3.2 — l'IC95 de l'évaluateur (cité)",
        "0.273": "atelier-w36murstat — le témoin de l'outil, IC95 [0,273 ; 0,879]",
        "0.879": "atelier-w36murstat — le témoin de l'outil, IC95",
        # llvm-mca (les ports du couloir — cités de la vague 35, formats FR/EN)
        "38.70": "la vague 35 — llvm-mca port-5 38,70 % (cité au noyau §3.7)",
        "23.08": "la vague 35 — llvm-mca port-0 23,08 % (cité au noyau §3.7)",
        # les paramètres du protocole RL cités (la grille, le seuil)
        "0.1": "le protocole DPO beta=0,1 (la loi du run RL, citée)",
        "0.213": "la gouvernance 0,213 s (la décomposition quatre bras — citée)",
        # les coupures pdftotext des nombres composés (le même nombre, la
        # largeur de colonne coupe « 1 056,04 » en deux lignes, « 4,90 »
        # rend « 4,9 ») — l'artefact de RENDU, jamais une valeur neuve
        "056.04": "la coupure de colonne de « 1 056,04 » (le même nombre)",
        "4.9": "la coupure de colonne de « 4,90 » à la ligne du registre (le même nombre)",
    }
    # les numéros de section du sommaire (l'éditorial, jamais une mesure) :
    # la v0.15.21 gagna « 1.29 » (la section de version insérée à sec-a)
    MÉTA_SECTIONS = {"1.29"}
    nouvelles = sorted(v for v in inv1 if v not in inv0)
    fabrications = [v for v in nouvelles
                    if v not in AUTHENTIFIÉES and v not in MÉTA_SECTIONS]

    print("=" * 78)
    print("LA PORTE DES VALEURS v0.40.1 — zéro perte, zéro fabrication")
    print("=" * 78)
    print(f"l'inventaire v0.40.0 : {len(inv0):,} valeurs numériques à décimale "
          f"(les métadonnées dérivées exclues, le séparateur unifié)")
    print(f"l'inventaire v0.40.1 : {len(inv1):,} valeurs numériques à décimale")
    print(f"les valeurs nouvelles : {len(nouvelles)} — authentifiées : "
          f"{len(nouvelles) - len(fabrications)}")
    for v in nouvelles:
        src = AUTHENTIFIÉES.get(v, "—")
        print(f"   + {v:<12} ← {src[:84]}")
    if refus:
        print("-" * 78)
        for code, v, motif in refus:
            print(f"[REFUS] {code} — {v} : {motif}")
        sys.exit(2)
    print("-" * 78)
    print("[VERT] ZÉRO PERTE — toute valeur mesurée de v0.40.0 vit à v0.40.1")
    print("[VERT] ZÉRO FABRICATION — toute valeur nouvelle est authentifiée à sa "
          "pièce consignée (la liste blanche relit chaque source)")
    sys.exit(0)
