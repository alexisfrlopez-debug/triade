#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE PORTAGE DE LA PORTE DES VALEURS : porte_valeurs_v0420.py ->
porte_valeurs_v0430.py (le patron v0420 transformé — les renommages P410/P420
→ P420/P430 ordonnés, les pièces aux versions v0.43.0, les comptes annotés
16.185/5.417, le contrôle négatif à l'annotation du jour).
Usage : python3 scripts/editionv0430/porter_la_porte_valeurs_v0430.py
"""
import pathlib

SRC = pathlib.Path(__file__).resolve().parents[1] / "editionv0420" / "porte_valeurs_v0420.py"
DST = pathlib.Path(__file__).resolve().parent / "porte_valeurs_v0430.py"

t = SRC.read_text(encoding="utf-8")

# --- (1) LES RENOMMAGES ORDONNÉS : P410→P420, P420→P430 (les anciens indices
#         glissent d'un cran : l'inventaire ANCIEN de la v0.43.0 est le pack
#         v420, le NEUF le pack v430)
t = t.replace("P410", "P__A__")
t = t.replace("P420", "P430")
t = t.replace("P__A__", "P420")
t = t.replace('P420 = REPO / "pack-v410"', 'P420 = REPO / "pack-v420"')
t = t.replace('P430 = REPO / "pack-v420"', 'P430 = REPO / "pack-v430"')
t = t.replace("PIECES_410", "PIECES__A__")
t = t.replace("PIECES_420", "PIECES_430")
t = t.replace("PIECES__A__", "PIECES_420")

# --- (2) LES PIÈCES : l'ANCIEN inventaire = les v0.42.0, le NEUF = les v0.43.0
t = t.replace('''PIECES_420 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.41.0.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.41.0.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.22_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.21.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.41.0.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0410.pdf",
}''', '''PIECES_420 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.42.0.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.42.0.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.23_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.42.0.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0420.pdf",
}''')
t = t.replace('''PIECES_430 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.42.0.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.42.0.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.23_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.42.0.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0420.pdf",
}''', '''PIECES_430 = {
    "manuscrit": "1-manuscrit/TRIADE_manuscrit_noyau_v0.43.0.pdf",
    "annexes": "1-manuscrit/TRIADE_annexes_v0.43.0.pdf",
    "specification": "2-specification/Protocole_TRIADE_v0.15.24_Specification.pdf",
    "livre": "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.23.pdf",
    "preuves": "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.43.0.pdf",
    "presentation": "5-presentation/TRIADE_presentation_v0430.pdf",
}''')

# --- (3) L'EN-TÊTE : l'édition des deux règles
t = t.replace('''"""LA PORTE DES VALEURS DE L'ÉDITION v0.42.0 — L'ÉDITION DU RUN RL : le
refus VALEUR-FABRIQUÉE RECONDUIT (implémenté à l'édition N=2, le résidu
(b) de l'évaluation externe fermé — il demeure LA LOI de la porte) ;
« 15.953 » et « 5.347 » ANNOTÉS à la liste d'exclusion (les comptes de
lignes des journaux cités au noyau v0.42.0 — des comptes de lignes,
JAMAIS des valeurs mesurées ; la liste d'exclusion maintenue à chaque
consignation) ; « 0.42 » le fragment du numéro de version pur rendu par
pdftotext ; LE CONTRÔLE NÉGATIF PROUVANT LE REFUS (une valeur fabriquée
injectée à une lecture de laboratoire -> REFUSÉE ; l'annotation ôtée ->
REFUSÉE).''', '''"""LA PORTE DES VALEURS DE L'ÉDITION v0.43.0 — L'ÉDITION DES DEUX RÈGLES : le
refus VALEUR-FABRIQUÉE RECONDUIT (implémenté à l'édition N=2, le résidu
(b) de l'évaluation externe fermé — il demeure LA LOI de la porte) ;
« 16.185 » et « 5.417 » ANNOTÉS à la liste d'exclusion (les comptes de
lignes des journaux cités au noyau v0.43.0 — des comptes de lignes,
JAMAIS des valeurs mesurées ; la liste d'exclusion maintenue à chaque
consignation) ; « 0.43 » le fragment du numéro de version pur rendu par
pdftotext ; LE CONTRÔLE NÉGATIF PROUVANT LE REFUS (une valeur fabriquée
injectée à une lecture de laboratoire -> REFUSÉE ; l'annotation ôtée ->
REFUSÉE).''')
t = t.replace('''  (a) ZÉRO PERDUE : toute valeur mesurée publiée à v0.41.0 vit encore à
      v0.42.0 ;
  (b) ZÉRO FABRICATION : toute valeur mesurée NOUVELLE à v0.42.0 est
      AUTHENTIFIÉE à sa pièce consignée — TOUTE AUTRE non authentifiée est
      REFUSÉE (exit 2), le refus nommé. LES NEUVES DU RUN RL : les
      médianes de l'évaluation avant/après (eval-avant.json /
      eval-apres.json du pack du train v1.2.0), l'horloge cumulée
      (rapport-rl-v1.json), le rapport des paramètres LoRA recomptés
      (0,132 %) — chaque source relue.''', '''  (a) ZÉRO PERDUE : toute valeur mesurée publiée à v0.42.0 vit encore à
      v0.43.0 ;
  (b) ZÉRO FABRICATION : toute valeur mesurée NOUVELLE à v0.43.0 est
      AUTHENTIFIÉE à sa pièce consignée — TOUTE AUTRE non authentifiée est
      REFUSÉE (exit 2), le refus nommé. LES NEUVES DE L'ÉDITION DES DEUX
      RÈGLES : les comptes du corpus v2.4 (le manifeste du dataset, la
      pièce consignée de l'Entrée 615) et les valeurs citées des extraits
      verbatim §7 (chaque source relue) — chaque source relue.''')
t = t.replace('''Usage :
  python3 porte_valeurs_v0420.py                     # la porte (exit 0/2)
  python3 porte_valeurs_v0420.py --controle-negatif  # les DEUX mutations du refus
"""''', '''Usage :
  python3 porte_valeurs_v0430.py                     # la porte (exit 0/2)
  python3 porte_valeurs_v0430.py --controle-negatif  # les DEUX mutations du refus
"""''')

# --- (4) LES EXCLUSIONS NOMMÉES : les comptes du jour + le fragment de version
t = t.replace('''MÉTA_DÉRIVÉES = {"5,276", "5,304", "5,313", "15,554", "15,826", "15,848",
                 "15,921", "15,953", "15,955", "5,347", "5,396", "2,89", "13,651",
                 "0,41", "0,42", "1,4",
                 "5.276", "5.304", "5.313", "15.554", "15.826", "15.848",
                 "15.921", "15.953", "15.955", "5.347", "5.396", "2.89", "13.651",
                 "0.41", "0.42", "1.4"}''', '''MÉTA_DÉRIVÉES = {"5,276", "5,304", "5,313", "15,554", "15,826", "15,848",
                 "15,921", "15,953", "15,955", "5,347", "5,396", "2,89", "13,651",
                 "16,185", "5,417", "0,41", "0,42", "0,43", "1,4",
                 "5.276", "5.304", "5.313", "15.554", "15.826", "15.848",
                 "15.921", "15.953", "15.955", "5.347", "5.396", "2.89", "13.651",
                 "16.185", "5.417", "0.41", "0.42", "0.43", "1.4"}''')
t = t.replace('''NOTE_COMPTES = ("« 15.953 », « 5.347 », « 15.955 » et « 5.396 » ANNOTÉS : les comptes de "
                "lignes des journaux cités au noyau v0.42.0 et à son rapport de contrôle (le "
                "worklog 15 953 lignes à la naissance de l'édition, 15 955 au jour du geste du "
                "minting ; le journal des décisions 5 347 à la naissance, 5 396 au geste — les "
                "métadonnées dérivées avancent à chaque consignation, le geste du minting "
                "régénère au jour) — des comptes de lignes, JAMAIS des valeurs mesurées ; la "
                "liste d'exclusion maintenue à chaque consignation (la loi posée à l'édition "
                "N=2). « 0.42 » : le fragment du numéro de version pur v0.42.0 rendu par "
                "pdftotext ; « 1.4 » : le fragment du kit v1.4.x cité verbatim au preuves §7.")''', '''NOTE_COMPTES = ("« 16.185 » et « 5.417 » ANNOTÉS : les comptes de lignes des journaux cités "
                "au noyau v0.43.0 et à son rapport de contrôle (le worklog 16 185 lignes, "
                "l'Entrée 615 ; le journal des décisions 5 417 lignes, D1–D310 — les "
                "métadonnées dérivées régénérées au jour de la génération, elles avancent à "
                "chaque consignation) — des comptes de lignes, JAMAIS des valeurs mesurées ; la "
                "liste d'exclusion maintenue à chaque consignation (la loi posée à l'édition "
                "N=2). « 0.43 » : le fragment du numéro de version pur v0.43.0 rendu par "
                "pdftotext ; « 1.4 » : le fragment du kit v1.4.x cité verbatim au preuves §7.")''')

# --- (5) LES ÉTIQUETTES D'ÉDITION (les inv0/inv1 de v0.42.0/v0.43.0)
for a, b in [
    ('refus.append(("VALEUR-PERDUE", v, f"publiée à v0.41.0 ({sorted(inv0[v])}), "\n                                          "absente de v0.42.0"))',
     'refus.append(("VALEUR-PERDUE", v, f"publiée à v0.42.0 ({sorted(inv0[v])}), "\n                                          "absente de v0.43.0"))'),
    ('"comptée nouvelle à v0.42.0 NON AUTHENTIFIÉE — REFUSÉE : le refus "',
     '"comptée nouvelle à v0.43.0 NON AUTHENTIFIÉE — REFUSÉE : le refus "'),
    ('print("LA PORTE DES VALEURS v0.42.0 — zéro perte, zéro fabrication")',
     'print("LA PORTE DES VALEURS v0.43.0 — zéro perte, zéro fabrication")'),
    ('print(f"l\'inventaire v0.41.0 : {len(inv0):,} valeurs numériques à décimale "',
     'print(f"l\'inventaire v0.42.0 : {len(inv0):,} valeurs numériques à décimale "'),
    ('print(f"l\'inventaire v0.42.0 : {len(inv1):,} valeurs numériques à décimale")',
     'print(f"l\'inventaire v0.43.0 : {len(inv1):,} valeurs numériques à décimale")'),
    ('print("[VERT] ZÉRO PERDUE — toute valeur mesurée de v0.41.0 vit à v0.42.0")',
     'print("[VERT] ZÉRO PERDUE — toute valeur mesurée de v0.42.0 vit à v0.43.0")'),
    ('print("CONTRÔLES NÉGATIFS DE LA PORTE DES VALEURS v0.42.0 — LES DEUX "',
     'print("CONTRÔLES NÉGATIFS DE LA PORTE DES VALEURS v0.43.0 — LES DEUX "'),
]:
    if t.count(a) != 1:
        raise SystemExit(f"[porter-valeurs] ANCRE : {t.count(a)} occurrence(s) — {a[:70]}")
    t = t.replace(a, b)

# --- (6) LE CONTRÔLE NÉGATIF : l'annotation du jour (16.185, l'Entrée 615)
t = t.replace('''    # (2) L'ANNOTATION ÔTÉE — « 15,955 » (le compte de lignes du worklog au
    #     noyau v0.42.0 au jour du geste du minting) retiré de la liste
    #     d'exclusion : compté nouvelle NON AUTHENTIFIÉE -> REFUS attendu
    #     (l'annotation est la garde)
    sans = {_norm(x) for x in MÉTA_DÉRIVÉES} - {"15.955"}
    inv0_b = inventaire(PIECES_420, P420, exclusions=sans)
    inv1_b = inventaire(PIECES_430, P430, exclusions=sans)
    refus_b, _ = controle(inv0_b, inv1_b, AUTHENTIFIÉES, MÉTA_SECTIONS)
    ok2 = any(code == "VALEUR-FABRIQUÉE" and v == "15.955"
              for code, v, _ in refus_b)''', '''    # (2) L'ANNOTATION ÔTÉE — « 16.185 » (le compte de lignes du worklog au
    #     noyau v0.43.0 au jour de la génération, l'Entrée 615) retiré de la
    #     liste d'exclusion : compté nouvelle NON AUTHENTIFIÉE -> REFUS
    #     attendu (l'annotation est la garde)
    sans = {_norm(x) for x in MÉTA_DÉRIVÉES} - {"16.185"}
    inv0_b = inventaire(PIECES_420, P420, exclusions=sans)
    inv1_b = inventaire(PIECES_430, P430, exclusions=sans)
    refus_b, _ = controle(inv0_b, inv1_b, AUTHENTIFIÉES, MÉTA_SECTIONS)
    ok2 = any(code == "VALEUR-FABRIQUÉE" and v == "16.185"
              for code, v, _ in refus_b)''')
t = t.replace('''    print(f"[{'VERT' if ok2 else 'ROUGE'}] l'annotation ôtée (le compte 15,955 hors "
          f"liste d'exclusion) -> VALEUR-FABRIQUÉE REFUSÉE")''', '''    print(f"[{'VERT' if ok2 else 'ROUGE'}] l'annotation ôtée (le compte 16,185 hors "
          f"liste d'exclusion) -> VALEUR-FABRIQUÉE REFUSÉE")''')

DST.write_text(t, encoding="utf-8")
print(f"[porter-valeurs] la porte des valeurs portée : {DST}")
print(f"[porter-valeurs] taille : {len(t.splitlines())} lignes")
