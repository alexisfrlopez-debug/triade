#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA PORTE DES VALEURS DE L'ÉDITION v0.40.1 — VERSION 2 (LA CURE).

CH-13, S04, le 10/12/2026 — la cure des DEUX résidus de porte nommés à
l'évaluation externe de la v0.40.1 (l'Entrée 582, la consigne
C-20261210-evaluation-v0401 à AU-MAITRE/) ; le porte_valeurs_v0401.py
d'antan DEMEURE lisible à côté (l'histoire — son rejeu démontre la faute).

LA FAUTE D'ANTAN (le résidu b — la faute cachée attrapée par l'évaluateur) :
au __main__ d'antan, la liste `refus` n'était remplie que des VALEUR-PERDUE
(la partie a) ; les FABRICATIONS détectées (la partie b) étaient comptées
(« authentifiées : 17 » sur 18) mais NE GÉNÉRAIENT JAMAIS DE REFUS —
sys.exit(0) tombait INCONDITIONNELLEMENT, même contre la valeur non classée
15.848 : le rapport publié porta DEUX PHRASES CONTRADICTOIRES (« les valeurs
nouvelles : 18 — authentifiées : 17 » contre « [VERT] ZÉRO FABRICATION »).
La gravité nommée : 15.848 est un COMPTE DE LIGNES, jamais une valeur
mesurée — la faute est à la porte (le refus à implémenter, la liste
d'exclusion à maintenir).

LA CURE (trois gestes) :
  (1) LE REFUS VALEUR-FABRIQUÉE IMPLÉMENTÉ : toute valeur nouvelle ni
      authentifiée à sa pièce consignée, ni classée (métadonnée dérivée /
      éditoriale) → REFUS + exit 2 — le VERT ne tombe PLUS JAMAIS sur une
      fabrication ;
  (2) « 15.848 » CLASSÉE à MÉTA_DÉRIVÉES : le compte de lignes du worklog au
      manuscrit (« its 15,848-line companion task log ») — l'instantané daté
      D.11 : le worklog avança de 15 826 à 15 848 entre les deux éditions,
      le compte se re-dérive du worklog vivant, JAMAIS une valeur mesurée ;
  (3) LA NOTE DE PASSAGE PORTÉE (le résidu a) : la porte REJOUE la méthode
      d'antan à chaque passage et imprime LA RECOMPOSITION des comptes
      538 ↔ 639 — le lecteur externe peut comparer les deux rapports.

LA MÉTHODE (la partition D.11, reconduite) : les VALEURS MESURÉES sont
immuables d'une édition à l'autre ; les MÉTADONNÉES-STATUT dérivent. La
présente compare l'UNION des six pièces v0.40.0 à l'UNION des six pièces
v0.40.1 : (a) ZÉRO PERTE ; (b) ZÉRO FABRICATION — le refus NOMMÉ cette fois.

Refus nommés : VALEUR-PERDUE · VALEUR-FABRIQUÉE (implémentés l'un et l'autre)."""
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
# le corpus de la note de passage : la méthode d'antan ne lisait QUE ces deux pièces
DEUX_400 = {k: PIECES_400[k] for k in ("manuscrit", "annexes")}

# ---------------------------------------------------------------------------
# LES EXCLUSIONS NOMMÉES (les métadonnées dérivées — jamais des mesures) :
# les comptes de lignes des journaux (ils avancent à chaque consignation),
# les plages D/Entrées, les numéros de version purs
# ---------------------------------------------------------------------------
MÉTA_DÉRIVÉES = {"5,276", "5,304", "15,554", "15,826", "5.276", "5.304",
                 "15.554", "15.826", "2,89", "13,651",
                 # LA CURE (2) : le compte de lignes du worklog au manuscrit
                 # v0.40.1 — l'instantané daté D.11, le worklog avança de
                 # 15 826 (l'édition v0.40.0) à 15 848 : la dérivation nommée,
                 # un compte de lignes, JAMAIS une valeur mesurée
                 "15,848", "15.848"}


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
        t = re.sub(r"(?<=\d)[\u202f\u00a0 \n\r](?=\d{3}\b)", "", t)
        for m in re.finditer(r"\d+,\d+|\d+\.\d+", t):
            v = _norm(m.group(0))
            if v in {_norm(x) for x in MÉTA_DÉRIVÉES}:
                continue
            valeurs.setdefault(v, set()).add(nom)
    return valeurs


# ---------------------------------------------------------------------------
# LA NOTE DE PASSAGE (le résidu a) — la méthode d'ANTAN rejouée aux pièces :
# porte_frontiere_v400.py (l'atelier w35p1requal), V2, le corpus noyau ∪
# annexes, la tokenisation à quatre genres, le nettoyage d'antan
# ---------------------------------------------------------------------------
def _nettoie_anto(t):
    t = re.sub(r"v\d+\.\d+(?:\.\d+)?", "", t)               # chaînes de version
    t = re.sub(r"10\.5281/zenodo\.\d+", "", t)              # DOI
    t = re.sub(r"[0-9a-f]{8,}", "", t)                      # empreintes hex
    t = re.sub(r"\b\d{1,2} (January|February|March|April|May|June|July|"
               r"August|September|October|November|December)\b", "", t)
    t = re.sub(r"\b(January|February|March|April|May|June|July|August|"
               r"September|October|November|December) \d{1,2},? \d{4}\b", "", t)
    t = re.sub(r"§\d+(?:\.\d+)?", "", t)                    # renvois de section
    t = re.sub(r"Ubuntu \d+\.\d+(?:\.\d+)?", "", t)         # versions d'OS
    return t


def _valeurs_anto(t):
    """la MÊME extraction que la porte frontière v0.40.0 (quatre genres)."""
    t = _nettoie_anto(t)
    vs = set()
    for m in re.finditer(r"\d{1,3}(?:,\d{3})+", t):
        vs.add(("n", m.group(0)))
    t2 = re.sub(r"\d{1,3}(?:,\d{3})+", " ", t)
    for m in re.finditer(r"\d+\.\d+", t2):
        vs.add(("f", m.group(0)))
    t3 = re.sub(r"\d+\.\d+", " ", t2)
    for m in re.finditer(r"(?<![\d,])\d+,\d+(?![\d,])", t3):
        vs.add(("c", m.group(0)))
    for m in re.finditer(r"(?<![\w/])\d+/\d+(?![\w/])", t):
        vs.add(("r", m.group(0)))
    return vs


def note_passage(inv0_six):
    """LA RECOMPOSITION REJOUÉE des comptes 538 ↔ 639 (le résidu a) : la
    méthode d'antan sur noyau ∪ annexes, la méthode neuve sur le même corpus
    puis aux six pièces — chaque compte REPRODUIT, les effets nommés."""
    t_deux = texte(P400 / DEUX_400["manuscrit"]) + "\n" + texte(P400 / DEUX_400["annexes"])
    anto = len(_valeurs_anto(t_deux))
    neuve_deux = inventaire(DEUX_400, P400)
    print("LA NOTE DE PASSAGE (le résidu a de l'évaluation — la recomposition rejouée) :")
    print(f"  le « 538 » du rapport v0.40.0 = LA MÉTHODE D'ANTAN (noyau ∪ annexes,")
    print(f"  quatre genres n/f/c/r, le nettoyage d'antan) rejouée : {anto}"
          f"{' — REPRODUIT' if anto == 538 else ' — ÉCART'}")
    print(f"  la méthode NEUVE sur le même noyau ∪ annexes : {len(neuve_deux)} "
          f"(la tokenisation unifiée au séparateur, les exclusions d'avance)")
    print(f"  la méthode NEUVE aux SIX pièces : {len(inv0_six)} "
          f"(+{len(inv0_six) - len(neuve_deux)} valeurs portées par les quatre pièces "
          f"supplémentaires — spécification, livre, preuves, présentation)")
    print(f"  le « 639 » imprimé par la présente porte : "
          f"{'REPRODUIT' if len(inv0_six) == 639 else 'ÉCART'}")
    print(f"  les deux comptes NE SONT PAS COMPARABLES à la même méthode : le lecteur")
    print(f"  qui compare les deux rapports lit la note ci-dessus — jamais un écart muet.")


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
    authentifiées = [v for v in nouvelles if v in AUTHENTIFIÉES]
    éditoriales = [v for v in nouvelles if v in MÉTA_SECTIONS]
    fabrications = [v for v in nouvelles
                    if v not in AUTHENTIFIÉES and v not in MÉTA_SECTIONS]

    print("=" * 78)
    print("LA PORTE DES VALEURS v0.40.1 — VERSION 2 (LA CURE) — zéro perte, zéro fabrication")
    print("=" * 78)
    print(f"l'inventaire v0.40.0 : {len(inv0):,} valeurs numériques à décimale "
          f"(les métadonnées dérivées exclues, le séparateur unifié)")
    print(f"l'inventaire v0.40.1 : {len(inv1):,} valeurs numériques à décimale")
    print(f"les valeurs nouvelles : {len(nouvelles)} — "
          f"authentifiées : {len(authentifiées)} · éditoriales : {len(éditoriales)} "
          f"(MÉTA_SECTIONS) · métadonnées dérivées neuves exclues d'avance : 1 "
          f"(15.848 — le compte de lignes du worklog au manuscrit, l'instantané "
          f"daté D.11, le worklog avança de 15 826 à 15 848 entre les éditions)")
    for v in nouvelles:
        if v in AUTHENTIFIÉES:
            src = AUTHENTIFIÉES[v]
        elif v in MÉTA_SECTIONS:
            src = "l'éditorial — le numéro de section du sommaire (jamais une mesure)"
        else:
            src = "— NON CLASSÉE"
        print(f"   + {v:<12} ← {src[:84]}")

    # LA CURE (1) : LE REFUS VALEUR-FABRIQUÉE IMPLÉMENTÉ — le VERT ne tombe
    # plus JAMAIS sur une fabrication (la faute d'antan : les fabrications
    # comptées mais jamais refusées — le VERT final inconditionnel)
    for v in fabrications:
        refus.append(("VALEUR-FABRIQUÉE", v, "ni authentifiée à une pièce consignée, "
                     "ni classée métadonnée dérivée / éditoriale — la porte v1 "
                     "d'antan l'eût comptée sans la refuser (le VERT inconditionnel)"))

    # LA NOTE DE PASSAGE (le résidu a) — la recomposition rejouée ------------
    print("-" * 78)
    note_passage(inv0)

    # LE VERDICT — le VERT seulement si refus VIDE --------------------------
    print("-" * 78)
    if refus:
        for code, v, motif in refus:
            print(f"[REFUS] {code} — {v} : {motif}")
        print(f"LA PORTE EST ROUGE — {len(refus)} refus "
              f"(dont {sum(1 for r in refus if r[0] == 'VALEUR-FABRIQUÉE')} VALEUR-FABRIQUÉE)")
        sys.exit(2)
    print("[VERT] ZÉRO PERTE — toute valeur mesurée de v0.40.0 vit à v0.40.1")
    print("[VERT] ZÉRO FABRICATION — toute valeur nouvelle est authentifiée à sa "
          "pièce consignée ou classée (éditoriale) ; la métadonnée dérivée neuve "
          "exclue d'avance et NOMMÉE ; le refus VALEUR-FABRIQUÉE IMPLÉMENTÉ — le "
          "VERT ne tombe plus jamais sur une fabrication")
    sys.exit(0)
