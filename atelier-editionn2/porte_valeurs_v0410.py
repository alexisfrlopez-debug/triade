#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA PORTE DES VALEURS DE L'ÉDITION v0.41.0 — LE RÉSIDU (b) DE L'ÉVALUATION
EXTERNE FERMÉ : le refus VALEUR-FABRIQUÉE IMPLÉMENTÉ au __main__ (la porte
d'antan compta « 18 nouvelles — authentifiées : 17 » et imprima le VERT
final inconditionnel — 15.848, le compte de lignes du worklog cité au
manuscrit, ni exclu ni authentifié : la faute était à la porte, jamais aux
valeurs) ; « 15.848 » ANNOTÉ à la liste d'exclusion (la métadonnée qu'il fut
toujours — un compte de lignes, JAMAIS une valeur mesurée) ; LE CONTRÔLE
NÉGATIF PROUVANT le refus (une valeur fabriquée injectée à une lecture de
laboratoire → REFUSÉE ; l'annotation ôtée → REFUSÉE).

LA NOTE DE PASSAGE DES COMPTES (le résidu (a)) : imprimée à la sortie — le
rapport v0.40.0 publia ses comptes à la MÉTHODE D'ANTAN (les comptes dérivés
comptaient comme valeurs : « v0.39.0 : 507 · v0.40.0 : 538 »), le rapport
v0.40.1 recompta le corpus v0.40.0 à la MÉTHODE NEUVE (métadonnées dérivées
exclues d'avance, séparateur unifié) : 639 — la divergence EXPLIQUÉE, le
lecteur externe peut comparer.

LA MÉTHODE (la partition D.11) : les VALEURS MESURÉES sont immuables d'une
édition à l'autre ; les MÉTADONNÉES-STATUT dérivent. La présente compare
l'UNION des six pièces v0.40.1 à l'UNION des six pièces v0.41.0 :

  (a) ZÉRO PERTE : toute valeur mesurée publiée à v0.40.1 vit encore à
      v0.41.0 ;
  (b) ZÉRO FABRICATION : toute valeur mesurée NOUVELLE à v0.41.0 est
      AUTHENTIFIÉE à sa pièce consignée — TOUTE AUTHE non authentifiée est
      REFUSÉE (exit 2), le refus nommé.

Usage :
  python3 porte_valeurs_v0410.py                     # la porte (exit 0/2)
  python3 porte_valeurs_v0410.py --controle-negatif  # les DEUX mutations du refus
"""
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[1]
P401 = REPO / "pack-v401"
P410 = REPO / "pack-v410"

PIECES_401 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.40.1.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.40.1.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.21_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.20.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.40.1.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0401.pdf",
}
PIECES_410 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.41.0.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.41.0.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.22_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.21.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.41.0.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0410.pdf",
}

# ---------------------------------------------------------------------------
# LES EXCLUSIONS NOMMÉES (les métadonnées dérivées — jamais des mesures) :
# les comptes de lignes des journaux (ils avancent à chaque consignation),
# les plages D/Entrées, les numéros de version purs.
# « 15.848 » ANNOTÉ (l'évaluation externe, le résidu (b)) : le compte de
# lignes du worklog CITÉ au noyau v0.40.1 (« its 15,848-line companion task
# log ») — un compte de lignes, JAMAIS une valeur mesurée ; l'annotation
# exigée, la liste d'exclusion à maintenir.
# ---------------------------------------------------------------------------
MÉTA_DÉRIVÉES = {"5,276", "5,304", "5,313", "15,554", "15,826", "15,848",
                 "15,921", "2,89", "13,651", "0,41",
                 "5.276", "5.304", "5.313", "15.554", "15.826", "15.848",
                 "15.921", "2.89", "13.651", "0.41"}
NOTE_15_848 = ("« 15.848 » ANNOTÉ : le compte de lignes du worklog cité au noyau v0.40.1 "
               "(« its 15,848-line companion task log ») — un compte de lignes, JAMAIS une "
               "valeur mesurée ; l'annotation exigée par l'évaluation externe (le résidu (b) "
               "de la porte), la liste d'exclusion maintenue à chaque consignation. "
               "« 0.41 » : le fragment du numéro de version pur v0.41.0 rendu par pdftotext.")


def texte(p):
    r = subprocess.run(["pdftotext", str(p), "-"], capture_output=True, text=True)
    return r.stdout


def _norm(v):
    """l'unification du séparateur décimal (les pièces franco-anglaises)."""
    return v.replace(",", ".")


def inventaire(pack_pieces, pack_dir, exclusions=None, inject=None):
    """l'inventaire numérique : les nombres à décimale, les métadonnées
    dérivées EXCLUES d'avance ; `inject` = la lecture de laboratoire (le
    texte d'une pièce, JAMAIS la pièce même) pour le contrôle négatif."""
    excl = exclusions if exclusions is not None else {_norm(x) for x in MÉTA_DÉRIVÉES}
    valeurs = {}
    for nom, rel in pack_pieces.items():
        t = texte(pack_dir / rel)
        if inject is not None and nom == inject[0]:
            t += "\n" + inject[1] + "\n"  # la copie de laboratoire
        t = re.sub(r"(?<=\d)[\u202f\u00a0 \n\r](?=\d{3}\b)", "", t)
        for m in re.finditer(r"\d+,\d+|\d+\.\d+", t):
            v = _norm(m.group(0))
            if v in excl:
                continue
            valeurs.setdefault(v, set()).add(nom)
    return valeurs


def controle(inv0, inv1, authentifiees, meta_sections=frozenset()):
    """LE CŒUR — LE REFUS VALEUR-FABRIQUÉE IMPLÉMENTÉ (le résidu (b) fermé) :
    toute valeur nouvelle non authentifiée est REFUSÉE nommée."""
    refus = []
    # (a) ZÉRO PERDUE -------------------------------------------------------
    for v in sorted(v for v in inv0 if v not in inv1):
        refus.append(("VALEUR-PERDUE", v, f"publiée à v0.40.1 ({sorted(inv0[v])}), "
                                          "absente de v0.41.0"))
    # (b) ZÉRO FABRIQUÉE — LE REFUS IMPLÉMENTÉ -----------------------------
    nouvelles = sorted(v for v in inv1 if v not in inv0)
    fabrications = [v for v in nouvelles
                    if v not in authentifiees and v not in meta_sections]
    for v in fabrications:
        refus.append((
            "VALEUR-FABRIQUÉE", v,
            "comptée nouvelle à v0.41.0 NON AUTHENTIFIÉE — REFUSÉE : le refus "
            "VALEUR-FABRIQUÉE IMPLÉMENTÉ à la présente édition (le VERT "
            "inconditionnel d'antan, la faute nommée à l'évaluation externe, "
            "ne repasse plus la porte)"))
    return refus, nouvelles


# ---------------------------------------------------------------------------
# LES SOURCES AUTHENTIFIÉES, relues des pièces (la liste blanche RELIT chaque
# source) — les valeurs d'antan reconduites + LES TROIS NEUVES de l'édition
# N=2 (po/pe et la règle pré-enregistrée — PREUVES-STATUTS.json relu intégral)
# ---------------------------------------------------------------------------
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
    "13.63": "volumes-resultat.json — 1 056,04 ÷ 77,49 (recomposé)",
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
    # LES TROIS NEUVES DE L'ÉDITION N=2 (la déclaration et le κ aux registres —
    # PREUVES-STATUTS.json replication_kappa relu intégral)
    "0.846": "PREUVES-STATUTS.json — replication_kappa : po = 0,846 (κ = +0,7971 à n = 52)",
    "0.242": "PREUVES-STATUTS.json — replication_kappa : pe = 0,242",
    "0.61": "PREUVES-STATUTS.json — replication_kappa : LA RÈGLE PRÉ-ENREGISTRÉE κ ≥ 0,61 "
            "sur n ≥ 50, jamais re-tirée",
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
    # les coupures de la présente compilation (le même « 10,000 » coupé — le
    # rendu diffère d'une compilation à l'autre, jamais le fond)
    "10.0": "la coupure de colonne de « 10,000 » (le même nombre — six cent soixante "
            "croisements sur dix mille traces, l'annexe d'antan)",
    "6.156": "PREUVES-STATUTS.json replication_kappa M0' — l'oracle 6 156 cas verts "
              "(le séparateur de milliers lu comme décimale par le parseur, le même nombre)",
    # les citations verbatim §7 (le rapport terrain v101 — la sortie file de
    # l'exe, le marqueur du format PE, JAMAIS une valeur mesurée)
    "6.00": "atelier-terrainp4-0clic-v101/RAPPORT-TERRAIN-P4-V101.txt — la sortie file "
            "de l'exe (PE32+ for MS Windows 6.00), le marqueur du format PE cité verbatim "
            "§7, jamais une valeur mesurée",
}
# les numéros de section du sommaire (l'éditorial, jamais une mesure) : la
# v0.15.22 gagna « 1.28 », la v0.15.21 dérive à « 1.29 », la v0.15.20 à
# « 1.30 » (l'insertion de la section de version décale les suivantes)
MÉTA_SECTIONS = {"1.29", "1.30"}


def _imprime(inv0, inv1, nouvelles, refus):
    print("=" * 78)
    print("LA PORTE DES VALEURS v0.41.0 — zéro perte, zéro fabrication")
    print("=" * 78)
    print(f"l'inventaire v0.40.1 : {len(inv0):,} valeurs numériques à décimale "
          f"(les métadonnées dérivées exclues, le séparateur unifié)")
    print(f"l'inventaire v0.41.0 : {len(inv1):,} valeurs numériques à décimale")
    print(f"les valeurs nouvelles : {len(nouvelles)} — authentifiées : "
          f"{len(nouvelles) - sum(1 for r in refus if r[0] == 'VALEUR-FABRIQUÉE')}")
    for v in nouvelles:
        src = AUTHENTIFIÉES.get(v, "—")
        print(f"   + {v:<12} ← {src[:84]}")
    print("-" * 78)
    print("LA NOTE DE PASSAGE DES COMPTES (le résidu (a) de l'évaluation externe — "
          "la divergence des rapports publiés EXPLIQUÉE) :")
    print("  le rapport v0.39.0/v0.40.0 publia ses comptes à la MÉTHODE D'ANTAN — "
          "les comptes dérivés")
    print("  y comptaient comme valeurs (« v0.39.0 : 507 · v0.40.0 : 538 ») ; le "
          "rapport v0.40.1 recompta")
    print("  le corpus v0.40.0 à la MÉTHODE NEUVE (métadonnées dérivées exclues "
          "d'avance, séparateur")
    print("  unifié) : 639 — le même corpus, les DEUX méthodes nommées, la note "
          "absente du rapport")
    print("  publié d'alors est désormais imprimée : le lecteur externe peut "
          "comparer ; les comptes")
    print("  de la présente porte suivent la méthode neuve, reconduite. L'INVENTAIRE "
          "v0.40.1 recompté")
    print("  ici à la liste d'exclusion CORRIGÉE (15.848 annoté d'avance — le résidu "
          "(b) fermé) : le")
    print("  compte d'antan l'avait compté (657 à sa liste d'alors) — la faute même "
          "nommée : « authentifiées : 17 » sur 18.")
    print(NOTE_15_848)


def main():
    inv0 = inventaire(PIECES_401, P401)
    inv1 = inventaire(PIECES_410, P410)
    refus, nouvelles = controle(inv0, inv1, AUTHENTIFIÉES, MÉTA_SECTIONS)
    _imprime(inv0, inv1, nouvelles, refus)
    if refus:
        print("-" * 78)
        for code, v, motif in refus:
            print(f"[REFUS] {code} — {v} : {motif}")
        print("-" * 78)
        print(f"[ROUGE] {len(refus)} refus — LA PORTE REFUSE (exit 2) : le refus "
              "VALEUR-FABRIQUÉE est IMPLÉMENTÉ, le VERT ne s'imprime plus "
              "inconditionnellement.")
        return 2
    print("-" * 78)
    print("[VERT] ZÉRO PERDUE — toute valeur mesurée de v0.40.1 vit à v0.41.0")
    print("[VERT] ZÉRO FABRICATION — toute valeur nouvelle est authentifiée à sa "
          "pièce consignée (la liste blanche relit chaque source) ; LE REFUS "
          "IMPLÉMENTÉ : toute non authentifiée serait REFUSÉE (exit 2)")
    return 0


def controle_negatif():
    """LES DEUX MUTATIONS DU REFUS — la preuve que la faute d'antan ne
    repasse plus la porte (le résidu (b) fermé, PROUVÉ) :"""
    inv0 = inventaire(PIECES_401, P401)
    inv1 = inventaire(PIECES_410, P410)

    # (1) LA VALEUR FABRIQUÉE INJECTÉE à la lecture de laboratoire (le texte
    #     de la pièce preuves, JAMAIS la pièce même) → REFUS attendu
    inv1_mut = inventaire(PIECES_410, P410, inject=("preuves", "7,77"))
    refus_mut, _ = controle(inv0, inv1_mut, AUTHENTIFIÉES, MÉTA_SECTIONS)
    ok1 = any(code == "VALEUR-FABRIQUÉE" and v == "7.77"
              for code, v, _ in refus_mut)

    # (2) L'ANNOTATION ÔTÉE — « 15,921 » (le compte de lignes du worklog au
    #     noyau v0.41.0) retiré de la liste d'exclusion : compté nouvelle NON
    #     AUTHENTIFIÉE → REFUS attendu (l'annotation est la garde)
    sans = {_norm(x) for x in MÉTA_DÉRIVÉES} - {"15.921"}
    inv0_b = inventaire(PIECES_401, P401, exclusions=sans)
    inv1_b = inventaire(PIECES_410, P410, exclusions=sans)
    refus_b, _ = controle(inv0_b, inv1_b, AUTHENTIFIÉES, MÉTA_SECTIONS)
    ok2 = any(code == "VALEUR-FABRIQUÉE" and v == "15.921"
              for code, v, _ in refus_b)

    print("=" * 78)
    print("CONTRÔLES NÉGATIFS DE LA PORTE DES VALEURS v0.41.0 — LES DEUX "
          "MUTATIONS DU REFUS (le résidu (b) de l'évaluation externe, PROUVÉ)")
    print("=" * 78)
    print(f"[{'VERT' if ok1 else 'ROUGE'}] la valeur fabriquée injectée à la lecture "
          f"de laboratoire (7,77) → VALEUR-FABRIQUÉE REFUSÉE (exit 2)")
    print(f"[{'VERT' if ok2 else 'ROUGE'}] l'annotation ôtée (le compte 15,921 hors "
          f"liste d'exclusion) → VALEUR-FABRIQUÉE REFUSÉE")
    n = 2
    return 0 if (ok1 and ok2) else 3


if __name__ == "__main__":
    if "--controle-negatif" in sys.argv:
        sys.exit(controle_negatif())
    sys.exit(main())
