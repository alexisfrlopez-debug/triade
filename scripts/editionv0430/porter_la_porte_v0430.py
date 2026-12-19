#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE PORTAGE DE LA PORTE : porte_generation_v0420.py -> porte_generation_v0430.py
(le patron v0420 transformé — chaque remplacement NOMMÉ, le reste octet pour
octet ; le précédent vert : porter_la_porte.py de l'ère v0420, lui-même porté
du porter de la v0410 — la chaîne des porteurs).
Usage : python3 scripts/editionv0430/porter_la_porte_v0430.py
"""
import pathlib

SRC = pathlib.Path(__file__).resolve().parents[1] / "editionv0420" / "porte_generation_v0420.py"
DST = pathlib.Path(__file__).resolve().parent / "porte_generation_v0430.py"

t = SRC.read_text(encoding="utf-8")

# (les remplacements ordonnés — chacun vérifié UNIQUE, sauf les génériques
#  versionnels nommés ci-dessous en tête)
GÉNÉRIQUES = [
    # le paquet et l'édition (5 occurrences : PACK, env, V6, prints)
    ('"pack-v420"', '"pack-v430"'),
    ('"empreintes_livrables_v0.42.0.txt"', '"empreintes_livrables_v0.43.0.txt"'),
    # la porte des valeurs du docstring (la référence d'antan corrigée au passage)
    ('porte_valeurs_v0410.py --controle-negatif', 'porte_valeurs_v0430.py --controle-negatif'),
]
REMPLACEMENTS = [
    # l'en-tête : l'édition
    ('"""LA PORTE DE GÉNÉRATION v0.42.0 — L\'ÉDITION DU RUN RL (la commande du maître\n« Evaluation avant/après au manuscrit de la publication » ; le linter EST la porte).',
     '''"""LA PORTE DE GÉNÉRATION v0.43.0 — L'ÉDITION DES DEUX RÈGLES (la commande du maître
« la production v0.43.0, le pousseur corpus — go pour ça » ; le linter EST la porte).'''),
    # V6 au docstring : l'autorité joignable (freetsa servit les deux poses)
    ('''  V6  l'ancrage de transparence (D267) — le témoin RFC 3161 v0.42.0 recoupé
      (posé sur les pièces finales AVANT le rapport : l'autorité joignable au geste,
      freetsa injoignable — l'écart nommé au reçu, la vérification hors
      ligne) ;''',
     '''  V6  l'ancrage de transparence (D267) — le témoin RFC 3161 v0.43.0 recoupé
      (posé sur les pièces finales AVANT le rapport : l'autorité joignable au geste —
      freetsa.org servit les DEUX poses de la présente, la vérification hors
      ligne) ;'''),
    # L1..L43 au docstring : l'édition des deux règles ne touche aucune règle
    ('''           CLAIM-SECURITY (reconduites TELLES QUELLES à l'édition N=2 —
           l'écart N=2 ne touche aucune règle du linter).''',
     '''           CLAIM-SECURITY (reconduites TELLES QUELLES à l'édition des deux règles —
           l'écart ne touche aucune règle du linter).'''),
    # les pièces (six) : les versions aux noms des fichiers
    ('"manuscrit": (PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.42.0.pdf", "v0.42.0"),',
     '"manuscrit": (PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.43.0.pdf", "v0.43.0"),'),
    ('"annexes": (PACK / "1-manuscrit" / "TRIADE_annexes_v0.42.0.pdf", "v0.42.0"),',
     '"annexes": (PACK / "1-manuscrit" / "TRIADE_annexes_v0.43.0.pdf", "v0.43.0"),'),
    ('"specification": (PACK / "2-specification" / "Protocole_TRIADE_v0.15.23_Specification.pdf", "v0.15.23"),',
     '"specification": (PACK / "2-specification" / "Protocole_TRIADE_v0.15.24_Specification.pdf", "v0.15.24"),'),
    ('"livre": (PACK / "3-coffre-fort" / "Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf", "v1.22"),',
     '"livre": (PACK / "3-coffre-fort" / "Livre_du_Coffre_TRIADE_CF1-CF3_v1.23.pdf", "v1.23"),'),
    ('"preuves": (PACK / "4-preuves-calculs" / "TRIADE_preuves_et_calculs_v0.42.0.pdf", "v0.42.0"),',
     '"preuves": (PACK / "4-preuves-calculs" / "TRIADE_preuves_et_calculs_v0.43.0.pdf", "v0.43.0"),'),
    ('"presentation": (PACK / "5-presentation" / "TRIADE_presentation_v0420.pdf", "v0.42.0"),',
     '"presentation": (PACK / "5-presentation" / "TRIADE_presentation_v0430.pdf", "v0.43.0"),'),
    # V6 : l'ancrage de la présente édition
    ('# V6 l\'ancrage de transparence (D267) — l\'ancre v0.42.0 (la présente)',
     '# V6 l\'ancrage de transparence (D267) — l\'ancre v0.43.0 (la présente)'),
    ('os.environ["TRIADE_EDITION"] = "v0.42.0"', 'os.environ["TRIADE_EDITION"] = "v0.43.0"'),
    ('"TRIADE_EDITION": "v0.42.0"})', '"TRIADE_EDITION": "v0.43.0"})'),
    ('print("[V6] ancrage vérifié — témoin RFC 3161 v0.42.0 recoupé (l\'autorité joignable au geste — "\n                  "freetsa injoignable, NOMMÉ au reçu ; la vérification hors ligne multi-CA, "\n                  "les fichiers jetons consignés au même geste que le journal)")',
     'print("[V6] ancrage vérifié — témoin RFC 3161 v0.43.0 recoupé (l\'autorité joignable au geste — "\n                  "freetsa.org servit les DEUX poses de la présente ; la vérification hors ligne multi-CA, "\n                  "les fichiers jetons consignés au même geste que le journal)")'),
    # le linter aux deux éditions (la porte lit la spec v0.15.24)
    ('refus.extend(L.controles_w25(textes, RACINE, "v0.42.0", "v0.15.23"))',
     'refus.extend(L.controles_w25(textes, RACINE, "v0.43.0", "v0.15.24"))'),
    ('r += list(L.controles_w25(t, RACINE, "v0.42.0", "v0.15.23"))',
     'r += list(L.controles_w25(t, RACINE, "v0.43.0", "v0.15.24"))'),
    # le rapport
    ('print("PORTE DE GÉNÉRATION v0.42.0 — V1..V7 + L1..L43 (le linter est la porte)")',
     'print("PORTE DE GÉNÉRATION v0.43.0 — V1..V7 + L1..L43 (le linter est la porte)")'),
    ('"V5 aucun secret · V6 ancrage v0.42.0 · V7 tableau")',
     '"V5 aucun secret · V6 ancrage v0.43.0 · V7 tableau")'),
    ('"CHANGELOG-ÉGAL-DATE · C42 REGISTRE-COUVERTURE · C43 CLAIM-SECURITY "\n          "reconduites TELLES QUELLES à l\'édition du run RL)")',
     '"CHANGELOG-ÉGAL-DATE · C42 REGISTRE-COUVERTURE · C43 CLAIM-SECURITY "\n          "reconduites TELLES QUELLES à l\'édition des deux règles)")'),
    # les commentaires de mutations (les chaînes v0.43.0)
    ('# --- LES QUATRE MUTATIONS DE LA VAGUE 36 (reconduites aux chaînes v0.42.0)',
     '# --- LES QUATRE MUTATIONS DE LA VAGUE 36 (reconduites aux chaînes v0.43.0)'),
    ('# --- les mutations des vagues précédentes, reconduites aux chaînes v0.42.0',
     '# --- les mutations des vagues précédentes, reconduites aux chaînes v0.43.0'),
    ('"aux chaînes v0.42.0 ; LA PORTE DES VALEURS porte ses deux mutations "',
     '"aux chaînes v0.43.0 ; LA PORTE DES VALEURS porte ses deux mutations "'),
    # LA MUTATION C41 (l'inversion du changelog) : l'ancre suit l'entrée neuve
    ('"• v0.41.0 (10 Dec 2026)",\n            "• v0.41.0 (5 Dec 2026)", 1)))',
     '"• v0.42.0 (16 Dec 2026)",\n            "• v0.42.0 (5 Dec 2026)", 1)))'),
    # LA MUTATION C37 (le DOI de l'édition muté) : la dernière mintée est v0.42.0
    ('t["manuscrit"].replace("the latest MINTED version is v0.41.0",\n                                            "the latest MINTED version is v0.31.0")',
     't["manuscrit"].replace("the latest MINTED version is v0.42.0",\n                                            "the latest MINTED version is v0.31.0")'),
    # LA MUTATION C37 (la plage D tronquée) : D1–D310 au noyau v0.43.0
    ('t["manuscrit"].replace("D1–D306", "D1–D269")',
     't["manuscrit"].replace("D1–D310", "D1–D269")'),
    # LA MUTATION C6 (le libellé de version) : la présentation porte v0.43.0
    ('_re.sub(r"Manuscrit\\s*\\n?\\s*v0\\.42\\.0", "Manuscrit\\n\\nv0.24.0",',
     '_re.sub(r"Manuscrit\\s*\\n?\\s*v0\\.43\\.0", "Manuscrit\\n\\nv0.24.0",'),
    # LA MUTATION C19 (la vague de titre injectée) : le titre du slide 1
    ('r"1\\. Le run RL v1", "1. La vague 36"',
     'r"1\\. La chaîne de participation", "1. La vague 36"'),
    # LA MUTATION C21 (le DOI inconnu) : le DOI v0.42.0 au noyau
    ('r"10\\.5281/zenodo\\.25045491", "10.5281/zenodo.99999999"',
     'r"10\\.5281/zenodo\\.25308659", "10.5281/zenodo.99999999"'),
    # LA MUTATION C22 (la version anglaise périmée) : v0.15.24 au noyau
    ('r"accompanied\\s+here\\s+is\\s+v0\\.15\\.23",\n        "accompanied here is v0.15.2 which this edition accompanies"',
     'r"accompanied\\s+here\\s+is\\s+v0\\.15\\.24",\n        "accompanied here is v0.15.2 which this edition accompanies"'),
]


def remplace(t, ancien, nouveau, nom, attendu=1):
    n = t.count(ancien)
    if n != attendu:
        raise SystemExit(f"[porter] ANCRE {nom} : {n} occurrence(s), {attendu} attendue(s)")
    return t.replace(ancien, nouveau)


for ancien, nouveau in GÉNÉRIQUES:
    attendu = t.count(ancien)
    if attendu == 0:
        raise SystemExit(f"[porter] GÉNÉRIQUE INTROUVABLE — {ancien[:60]}")
    t = t.replace(ancien, nouveau)
    print(f"[générique] {ancien[:48]}… ({attendu}×)")

for i, (ancien, nouveau) in enumerate(REMPLACEMENTS, 1):
    t = remplace(t, ancien, nouveau, f"#{i}")
    print(f"[remplacement #{i}] appliqué")

DST.write_text(t, encoding="utf-8")
print(f"[porter] la porte portée : {DST}")
print(f"[porter] taille : {len(t.splitlines())} lignes")
