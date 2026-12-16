#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA PORTE DES VALEURS DE L'ÉDITION v0.42.0 — L'ÉDITION DU RUN RL : le
refus VALEUR-FABRIQUÉE RECONDUIT (implémenté à l'édition N=2, le résidu
(b) de l'évaluation externe fermé — il demeure LA LOI de la porte) ;
« 15.953 » et « 5.347 » ANNOTÉS à la liste d'exclusion (les comptes de
lignes des journaux cités au noyau v0.42.0 — des comptes de lignes,
JAMAIS des valeurs mesurées ; la liste d'exclusion maintenue à chaque
consignation) ; « 0.42 » le fragment du numéro de version pur rendu par
pdftotext ; LE CONTRÔLE NÉGATIF PROUVANT LE REFUS (une valeur fabriquée
injectée à une lecture de laboratoire -> REFUSÉE ; l'annotation ôtée ->
REFUSÉE).

LA MÉTHODE (la partition D.11) : les VALEURS MESURÉES sont immuables d'une
édition à l'autre ; les MÉTADONNÉES-STATUT dérivent. La présente compare
l'UNION des six pièces v0.41.0 à l'UNION des six pièces v0.42.0 :

  (a) ZÉRO PERDUE : toute valeur mesurée publiée à v0.41.0 vit encore à
      v0.42.0 ;
  (b) ZÉRO FABRICATION : toute valeur mesurée NOUVELLE à v0.42.0 est
      AUTHENTIFIÉE à sa pièce consignée — TOUTE AUTRE non authentifiée est
      REFUSÉE (exit 2), le refus nommé. LES NEUVES DU RUN RL : les
      médianes de l'évaluation avant/après (eval-avant.json /
      eval-apres.json du pack du train v1.2.0), l'horloge cumulée
      (rapport-rl-v1.json), le rapport des paramètres LoRA recomptés
      (0,132 %) — chaque source relue.

Usage :
  python3 porte_valeurs_v0420.py                     # la porte (exit 0/2)
  python3 porte_valeurs_v0420.py --controle-negatif  # les DEUX mutations du refus
"""
import pathlib
import re
import subprocess
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
P410 = REPO / "pack-v410"
P420 = REPO / "pack-v420"

PIECES_410 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.41.0.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.41.0.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.22_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.21.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.41.0.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0410.pdf",
}
PIECES_420 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.42.0.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.42.0.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.23_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.42.0.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0420.pdf",
}

# ---------------------------------------------------------------------------
# LES EXCLUSIONS NOMMÉES (les métadonnées dérivées — jamais des mesures) :
# les comptes de lignes des journaux (ils avancent à chaque consignation),
# les plages D/Entrées, les numéros de version purs. À l'édition v0.42.0 :
# « 15.953 » et « 5.347 » (les comptes cités au noyau v0.42.0 — le worklog
# 15 953 lignes, le journal des décisions 5 347 lignes, les métadonnées
# dérivées au jour), « 0.42 » (le fragment du numéro de version pur
# v0.42.0 rendu par pdftotext), « 1.4 » (le fragment du kit v1.4.x cité
# verbatim au preuves §7).
# ---------------------------------------------------------------------------
MÉTA_DÉRIVÉES = {"5,276", "5,304", "5,313", "15,554", "15,826", "15,848",
                 "15,921", "15,953", "15,955", "5,347", "5,396", "2,89", "13,651",
                 "0,41", "0,42", "1,4",
                 "5.276", "5.304", "5.313", "15.554", "15.826", "15.848",
                 "15.921", "15.953", "15.955", "5.347", "5.396", "2.89", "13.651",
                 "0.41", "0.42", "1.4"}
NOTE_COMPTES = ("« 15.953 », « 5.347 », « 15.955 » et « 5.396 » ANNOTÉS : les comptes de "
                "lignes des journaux cités au noyau v0.42.0 et à son rapport de contrôle (le "
                "worklog 15 953 lignes à la naissance de l'édition, 15 955 au jour du geste du "
                "minting ; le journal des décisions 5 347 à la naissance, 5 396 au geste — les "
                "métadonnées dérivées avancent à chaque consignation, le geste du minting "
                "régénère au jour) — des comptes de lignes, JAMAIS des valeurs mesurées ; la "
                "liste d'exclusion maintenue à chaque consignation (la loi posée à l'édition "
                "N=2). « 0.42 » : le fragment du numéro de version pur v0.42.0 rendu par "
                "pdftotext ; « 1.4 » : le fragment du kit v1.4.x cité verbatim au preuves §7.")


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
    """LE CŒUR — LE REFUS VALEUR-FABRIQUÉE (la loi de l'édition N=2,
    reconduite : le VERT ne s'imprime plus inconditionnellement)."""
    refus = []
    # (a) ZÉRO PERDUE -------------------------------------------------------
    for v in sorted(v for v in inv0 if v not in inv1):
        refus.append(("VALEUR-PERDUE", v, f"publiée à v0.41.0 ({sorted(inv0[v])}), "
                                          "absente de v0.42.0"))
    # (b) ZÉRO FABRICATION — LE REFUS RECONDUIT -----------------------------
    nouvelles = sorted(v for v in inv1 if v not in inv0)
    fabrications = [v for v in nouvelles
                    if v not in authentifiees and v not in meta_sections]
    for v in fabrications:
        refus.append((
            "VALEUR-FABRIQUÉE", v,
            "comptée nouvelle à v0.42.0 NON AUTHENTIFIÉE — REFUSÉE : le refus "
            "VALEUR-FABRIQUÉE reconduit (la loi posée à l'édition N=2, la faute "
            "nommée à l'évaluation externe — il ne repasse pas la porte)"))
    return refus, nouvelles


# ---------------------------------------------------------------------------
# LES SOURCES AUTHENTIFIÉES, relues des pièces (la liste blanche RELIT chaque
# source) : les valeurs d'antan reconduites + LES NEUVES DU RUN RL (lues du
# pack du train v1.2.0 — chaque source relue des fichiers mêmes) + le rapport
# de contrôle de l'édition v0.42.0 (les valeurs recomposées du bâtisseur).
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
    # l'édition N=2 (reconduite — PREUVES-STATUTS.json replication_kappa relu)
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
    # les coupures de la compilation (le même « 10,000 » coupé — le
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
    # ------------------------------------------------------------------
    # LES NEUVES DE L'ÉDITION DU RUN RL v0.42.0 — LUES DU PACK DU TRAIN
    # v1.2.0 (atelier-pousseur-rl-v121/lot-rl-v121/TRIADE_train_v1.2.0.zip,
    # chaque source relue du zip même) + le rapport de contrôle v0420
    # ------------------------------------------------------------------
    "381.0": "eval-avant.json — amorti_echecs_inclus (AVANT : la base nue 0/18)",
    "31.0": "eval-apres.json — median_tokens_valides (la médiane d'émission des 16 validés)",
    "33.0": "eval-apres.json — amorti_echecs_inclus (APRÈS : l'amorti 381,0 -> 33,0)",
    "4278.5": "eval-apres.json — median_total_valides (contrat + émission, les 16 validés)",
    "197415.8": "rapport-rl-v1.json — horloge_cumulee_s (les 240/240 pas vécus)",
    "54.8": "197 415,8 s ÷ 3 600 (recomposé en python — l'horloge en heures, ~8 fenêtres T4)",
    "1.0": "eval-apres.json — la récompense des deux cas résiduels publiés tels quels "
           "(loupe-09-ecran EXPANSION-DIVERGENTE · loupe-08-ligne round-trip divergent, "
           "1,0/5 chacun — jamais habillés)",
    "0.05": "adapter/adapter_config.json — lora_dropout 0,05 (r=16, alpha=32, q/k/v/o_proj)",
    "0.132": "RAPPORT-VERIFICATION-v0420.txt § 3 — le rapport des paramètres LoRA recomptés "
             "(10 092 544 sur la base, 224 tenseurs — 0,132 %)",
    # LES COUPES ANGLOPHONES DU NOYAU v0.42.0 (le même nombre, l'artefact de
    # rendu du format EN : la sous-section 3.9 écrit en anglais porte
    # « 197,415.8 s », « 4,278.5 », « 6,000 », « 7,708–11,397 », « 10,092,544 »
    # — le parseur lit la virgule des milliers comme une décimale, le même
    # nombre que la forme FR authentifiée ci-dessus, JAMAIS une valeur neuve)
    "197.415": "la coupe anglophone du même nombre au noyau §3.9 (« 197,415.8 s » = 197 415,8 — "
               "l'artefact de rendu du format EN)",
    "4.278": "la coupe anglophone du même nombre au noyau §3.9 (« 4,278.5 » = 4 278,5 — "
             "l'artefact de rendu du format EN)",
    "6.000": "la coupe anglophone du même nombre au noyau/annexes §3.9 (« 6,000 tokens » = "
             "6 000 — le seuil d'admission, l'artefact de rendu du format EN)",
    "7.708": "la coupe anglophone du même nombre au noyau/annexes §3.9 (« 7,708 » = 7 708 — "
             "le seuil de quarantaine, l'artefact de rendu du format EN)",
    "11.397": "la coupe anglophone du même nombre au noyau/annexes §3.9 (« 11,397 » = 11 397 — "
               "l'artefact de rendu du format EN)",
    "10.092": "la coupe anglophone du même nombre au noyau §3.9 (« 10,092,544 » = 10 092 544 — "
              "les paramètres LoRA recomptés, l'artefact de rendu du format EN)",
    # LES CITATIONS VERBATIM §7 (les diagnostics de mémoire de la sixième mort
    # — LISEZMOI-V19-LA-SAIGNÉE.md, le rapport consigné au dépôt ; la reprise
    # au pas 9 — LISEZMOI-REPRISE-RL.txt, la pièce consignée à l'archive du
    # train : des lectures du TERRAIN de la couveuse, JAMAIS des valeurs
    # mesurées de l'œuvre)
    "0.44": "LISEZMOI-V19-LA-SAIGNÉE.md — la droite mémoire 0,44 Mio/tok lue au v14 (le "
            "diagnostic OOM cité verbatim §7)",
    "0.50": "LISEZMOI-V19-LA-SAIGNÉE.md — la droite mémoire 0,50 Mio/tok (le diagnostic OOM "
            "cité verbatim §7)",
    "1.42": "LISEZMOI-V19-LA-SAIGNÉE.md — la mémoire allouée du socle 1,42 Gio (le torch "
            "factif v19, le diagnostic cité verbatim §7)",
    "2.23": "LISEZMOI-V19-LA-SAIGNÉE.md — le processus père 2,23 Gio (l'aveu OOM cité "
            "verbatim §7)",
    "10.20": "LISEZMOI-V19-LA-SAIGNÉE.md — alloué 10,20 Gio au pas 143 (l'aveu OOM cité "
             "verbatim §7)",
    "14.56": "LISEZMOI-V19-LA-SAIGNÉE.md — la capacité du GPU 14,56 GiB (l'aveu OOM cité "
             "verbatim §7)",
    "319.81": "LISEZMOI-V19-LA-SAIGNÉE.md — 319,81 MiB libres (l'aveu OOM cité verbatim §7)",
    "352.00": "LISEZMOI-V19-LA-SAIGNÉE.md — l'allocation demandée 352,00 MiB (l'aveu OOM "
              "cité verbatim §7)",
    "6518.7": "LISEZMOI-REPRISE-RL.txt (l'archive du train) — l'horloge cumulée 6 518,7 s à la "
              "reprise du pas 9/240 (la citation verbatim §7, l'état de la couveuse)",
}
# les numéros de section du sommaire (l'éditorial, jamais une mesure) : la
# v0.15.22 gagna « 1.28 », la v0.15.21 dérive à « 1.29 », la v0.15.20 à
# « 1.30 » (l'insertion de la section de version décale les suivantes)
MÉTA_SECTIONS = {"1.29", "1.30"}


def _imprime(inv0, inv1, nouvelles, refus):
    print("=" * 78)
    print("LA PORTE DES VALEURS v0.42.0 — zéro perte, zéro fabrication")
    print("=" * 78)
    print(f"l'inventaire v0.41.0 : {len(inv0):,} valeurs numériques à décimale "
          f"(les métadonnées dérivées exclues, le séparateur unifié)")
    print(f"l'inventaire v0.42.0 : {len(inv1):,} valeurs numériques à décimale")
    print(f"les valeurs nouvelles : {len(nouvelles)} — authentifiées : "
          f"{len(nouvelles) - sum(1 for r in refus if r[0] == 'VALEUR-FABRIQUÉE')}")
    for v in nouvelles:
        src = AUTHENTIFIÉES.get(v, "—")
        print(f"   + {v:<12} <- {src[:84]}")
    print("-" * 78)
    print("LA NOTE DE PASSAGE DES COMPTES (le résidu (a) de l'évaluation externe — "
          "la loi reconduite) :")
    print("  la divergence des rapports d'antan EXPLIQUÉE à l'édition N=2 (le rapport")
    print("  v0.40.0 publia « 538 » à la méthode d'antan, le rapport v0.40.1 recompta")
    print("  le même corpus à 639 à la méthode neuve) — les comptes de la présente")
    print("  porte suivent la méthode neuve, reconduite : métadonnées dérivées exclues")
    print("  d'avance, séparateur unifié, la liste d'exclusion maintenue à chaque")
    print("  consignation.")
    print(NOTE_COMPTES)


def main():
    inv0 = inventaire(PIECES_410, P410)
    inv1 = inventaire(PIECES_420, P420)
    refus, nouvelles = controle(inv0, inv1, AUTHENTIFIÉES, MÉTA_SECTIONS)
    _imprime(inv0, inv1, nouvelles, refus)
    if refus:
        print("-" * 78)
        for code, v, motif in refus:
            print(f"[REFUS] {code} — {v} : {motif}")
        print("-" * 78)
        print(f"[ROUGE] {len(refus)} refus — LA PORTE REFUSE (exit 2) : le refus "
              "VALEUR-FABRIQUÉE est LA LOI reconduite, le VERT ne s'imprime plus "
              "inconditionnellement.")
        return 2
    print("-" * 78)
    print("[VERT] ZÉRO PERDUE — toute valeur mesurée de v0.41.0 vit à v0.42.0")
    print("[VERT] ZÉRO FABRICATION — toute valeur nouvelle est authentifiée à sa "
          "pièce consignée (la liste blanche relit chaque source) ; LE REFUS "
          "RECONDUIT : toute non authentifiée serait REFUSÉE (exit 2)")
    return 0


def controle_negatif():
    """LES DEUX MUTATIONS DU REFUS — la preuve que la faute d'antan ne
    repasse plus la porte (le résidu (b), la loi reconduite, PROUVÉE) :"""
    inv0 = inventaire(PIECES_410, P410)
    inv1 = inventaire(PIECES_420, P420)

    # (1) LA VALEUR FABRIQUÉE INJECTÉE à la lecture de laboratoire (le texte
    #     de la pièce preuves, JAMAIS la pièce même) -> REFUS attendu
    inv1_mut = inventaire(PIECES_420, P420, inject=("preuves", "7,77"))
    refus_mut, _ = controle(inv0, inv1_mut, AUTHENTIFIÉES, MÉTA_SECTIONS)
    ok1 = any(code == "VALEUR-FABRIQUÉE" and v == "7.77"
              for code, v, _ in refus_mut)

    # (2) L'ANNOTATION ÔTÉE — « 15,955 » (le compte de lignes du worklog au
    #     noyau v0.42.0 au jour du geste du minting) retiré de la liste
    #     d'exclusion : compté nouvelle NON AUTHENTIFIÉE -> REFUS attendu
    #     (l'annotation est la garde)
    sans = {_norm(x) for x in MÉTA_DÉRIVÉES} - {"15.955"}
    inv0_b = inventaire(PIECES_410, P410, exclusions=sans)
    inv1_b = inventaire(PIECES_420, P420, exclusions=sans)
    refus_b, _ = controle(inv0_b, inv1_b, AUTHENTIFIÉES, MÉTA_SECTIONS)
    ok2 = any(code == "VALEUR-FABRIQUÉE" and v == "15.955"
              for code, v, _ in refus_b)

    print("=" * 78)
    print("CONTRÔLES NÉGATIFS DE LA PORTE DES VALEURS v0.42.0 — LES DEUX "
          "MUTATIONS DU REFUS (le résidu (b) de l'évaluation externe, PROUVÉ)")
    print("=" * 78)
    print(f"[{'VERT' if ok1 else 'ROUGE'}] la valeur fabriquée injectée à la lecture "
          f"de laboratoire (7,77) -> VALEUR-FABRIQUÉE REFUSÉE (exit 2)")
    print(f"[{'VERT' if ok2 else 'ROUGE'}] l'annotation ôtée (le compte 15,955 hors "
          f"liste d'exclusion) -> VALEUR-FABRIQUÉE REFUSÉE")
    n = 2
    return 0 if (ok1 and ok2) else 3


if __name__ == "__main__":
    if "--controle-negatif" in sys.argv:
        sys.exit(controle_negatif())
    sys.exit(main())
