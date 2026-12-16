#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE PORTAGE DE LA PORTE : porte_generation_v0410.py -> porte_generation_v0420.py
(le patron v0410 transformé — chaque remplacement NOMMÉ, le reste octet pour octet).
Usage : python3 scripts/editionv0420/porte_generation_v0420.py  (la porte, V1..V7 + L1..L43)
        ... --controle-negatif                                     (les 42 mutations)
"""
import pathlib

SRC = pathlib.Path(__file__).resolve().parents[1] / "editionn2" / "porte_generation_v0410.py"
DST = pathlib.Path(__file__).resolve().parent / "porte_generation_v0420.py"

t = SRC.read_text(encoding="utf-8")

# (les remplacements ordonnés — chacun vérifié aux textes v0.42.0 au bac)
REMPLACEMENTS = [
    # l'en-tête : l'édition
    ('"""LA PORTE DE GÉNÉRATION v0.41.0 — L\'ÉDITION N=2 (la commande du maître\n« go édition suivante CH-03 » ; le linter EST la porte).',
     '''"""LA PORTE DE GÉNÉRATION v0.42.0 — L\'ÉDITION DU RUN RL (la commande du maître
« Evaluation avant/après au manuscrit de la publication » ; le linter EST la porte).'''),
    # le paquet et l'édition
    ('PACK = RACINE / "pack-v410"', 'PACK = RACINE / "pack-v420"'),
    ('MANIFESTE = PACK / "empreintes_livrables_v0.41.0.txt"',
     'MANIFESTE = PACK / "empreintes_livrables_v0.42.0.txt"'),
    ('os.environ["TRIADE_EDITION"] = "v0.41.0"', 'os.environ["TRIADE_EDITION"] = "v0.42.0"'),
    ('"manuscrit": (PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.41.0.pdf", "v0.41.0"),',
     '"manuscrit": (PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.42.0.pdf", "v0.42.0"),'),
    ('"annexes": (PACK / "1-manuscrit" / "TRIADE_annexes_v0.41.0.pdf", "v0.41.0"),',
     '"annexes": (PACK / "1-manuscrit" / "TRIADE_annexes_v0.42.0.pdf", "v0.42.0"),'),
    ('"preuves": (PACK / "4-preuves-calculs" / "TRIADE_preuves_et_calculs_v0.41.0.pdf", "v0.41.0"),',
     '"preuves": (PACK / "4-preuves-calculs" / "TRIADE_preuves_et_calculs_v0.42.0.pdf", "v0.42.0"),'),
    ('"presentation": (PACK / "5-presentation" / "TRIADE_presentation_v0410.pdf", "v0.41.0"),',
     '"presentation": (PACK / "5-presentation" / "TRIADE_presentation_v0420.pdf", "v0.42.0"),'),
    # V6 : l'ancrage de la présente édition
    ('# V6 l\'ancrage de transparence (D267) — l\'ancre v0.41.0 (la présente)',
     '# V6 l\'ancrage de transparence (D267) — l\'ancre v0.42.0 (la présente)'),
    ('                                 "TRIADE_EDITION": "v0.41.0"})',
     '                                 "TRIADE_EDITION": "v0.42.0"})'),
    ('        print("[V6] ancrage vérifié — témoin RFC 3161 v0.41.0 recoupé (Sectigo au geste — "',
     '        print("[V6] ancrage vérifié — témoin RFC 3161 v0.42.0 recoupé (l\'autorité joignable au geste — "'),
    # le linter aux deux éditions
    ('    refus.extend(L.controles_w25(textes, RACINE, "v0.41.0", "v0.15.22"))',
     '    refus.extend(L.controles_w25(textes, RACINE, "v0.42.0", "v0.15.22"))'),
    # le rapport
    ('    print("PORTE DE GÉNÉRATION v0.41.0 — V1..V7 + L1..L43 (le linter est la porte)")',
     '    print("PORTE DE GÉNÉRATION v0.42.0 — V1..V7 + L1..L43 (le linter est la porte)")'),
    ('          "V5 aucun secret · V6 ancrage v0.41.0 · V7 tableau")',
     '          "V5 aucun secret · V6 ancrage v0.42.0 · V7 tableau")'),
    ('          "CHANGELOG-ÉGAL-DATE · C42 REGISTRE-COUVERTURE · C43 CLAIM-SECURITY "\n          "reconduites TELLES QUELLES à l\'édition N=2)")',
     '          "CHANGELOG-ÉGAL-DATE · C42 REGISTRE-COUVERTURE · C43 CLAIM-SECURITY "\n          "reconduites TELLES QUELLES à l\'édition du run RL)")'),
    # la machinerie des mutations
    ('        r += list(L.controles_w25(t, RACINE, "v0.41.0", "v0.15.22"))',
     '        r += list(L.controles_w25(t, RACINE, "v0.42.0", "v0.15.22"))'),
    # --- LES QUATRE MUTATIONS DE LA VAGUE 36 (aux chaînes v0.42.0)
    ('    # --- LES QUATRE MUTATIONS DE LA VAGUE 36 (reconduites aux chaînes v0.41.0)',
     '    # --- LES QUATRE MUTATIONS DE LA VAGUE 36 (reconduites aux chaînes v0.42.0)'),
    ('    essai("l\'inversion du changelog à date égale (C41)", "C41", lambda t: t.__setitem__(\n'
     '        "manuscrit", t["manuscrit"].replace(\n'
     '            "• v0.39.0 (6 Dec 2026) — the frontier edition",\n'
     '            "• v0.41.0 (6 Dec 2026) — the frontier edition", 1)))',
     '    essai("l\'inversion du changelog à version double (C41)", "C41", lambda t: t.__setitem__(\n'
     '        "annexes", t["annexes"].replace(\n'
     '            "• v0.41.0 (10 Dec 2026)",\n'
     '            "• v0.42.0 (10 Dec 2026)", 1)))'),
    ('    essai("la note replacée hors rang (C41)", "C41", lambda t: t.__setitem__(\n'
     '        "manuscrit", t["manuscrit"].replace(\n'
     '            "Post-edition note (v0.31.0): one registry for targets",\n'
     '            "Post-edition note (v0.38.5): one registry for targets", 1)))',
     '    essai("la note replacée hors rang (C41)", "C41", lambda t: t.__setitem__(\n'
     '        "annexes", t["annexes"].replace(\n'
     '            "Post-edition note (v0.31.0)",\n'
     '            "Post-edition note (v0.38.5)", 1)))'),
    ('    essai("le ratio de fenêtre absent de la ligne (C42)", "C42", lambda t: t.__setitem__(\n'
     '        "manuscrit", _re.sub(r"gains 4\\.93×/4\\.09×/4\\.05× recomposed",\n'
     '                             "gains 3.93×/4.09×/4.05× recomposed",\n'
     '                             t["manuscrit"], count=1)))',
     '    essai("le ratio de fenêtre absent de la ligne (C42)", "C42", lambda t: t.__setitem__(\n'
     '        "manuscrit", _re.sub(r"gains 4\\.93×/4\\.09×/4.05× recomposed",\n'
     '                             "gains 3.93×/4.09×/4.05× recomposed",\n'
     '                             t["manuscrit"], count=1)))'),
    # --- les mutations d'antan reconduites aux chaînes v0.42.0
    ('    # --- les mutations des vagues précédentes, reconduites aux chaînes v0.41.0',
     '    # --- les mutations des vagues précédentes, reconduites aux chaînes v0.42.0'),
    ('    essai("le DOI de l\'édition muté (C37)", "C37", lambda t: t.__setitem__(\n'
     '        "manuscrit", t["manuscrit"].replace("the latest MINTED version is v0.40.1",\n'
     '                                            "the latest MINTED version is v0.31.0")))',
     '    essai("le DOI de l\'édition muté (C37)", "C37", lambda t: t.__setitem__(\n'
     '        "manuscrit", t["manuscrit"].replace("the latest MINTED version is v0.41.0",\n'
     '                                            "the latest MINTED version is v0.31.0")))'),
    ('    essai("la plage D tronquée au manuscrit (C37)", "C37", lambda t: t.__setitem__(\n'
     '        "manuscrit", t["manuscrit"].replace("D1–D288", "D1–D269")))',
     '    essai("la plage D tronquée au manuscrit (C37)", "C37", lambda t: t.__setitem__(\n'
     '        "manuscrit", t["manuscrit"].replace("D1–D305", "D1–D269")))'),
    ('    essai("libellé de version muté", "C6", lambda t: t.__setitem__(\n'
     '        "presentation", _re.sub(r"Manuscrit\\s*\\n?\\s*v0\\.41\\.0", "Manuscrit\\n\\nv0.24.0",\n'
     '                                 t["presentation"], count=1)))',
     '    essai("libellé de version muté", "C6", lambda t: t.__setitem__(\n'
     '        "presentation", _re.sub(r"Manuscrit\\s*\\n?\\s*v0\\.42\\.0", "Manuscrit\\n\\nv0.24.0",\n'
     '                                 t["presentation"], count=1)))'),
    ('    essai("vague de titre injectée", "C19", lambda t: _sub(\n'
     '        t, "presentation", r"1\\. L.édition N=2", "1. La vague 36"))',
     '    essai("vague de titre injectée", "C19", lambda t: _sub(\n'
     '        t, "presentation", r"1\\. Le run RL v1", "1. La vague 36"))'),
    ('    essai("DOI inconnu du registre", "C21", lambda t: _sub(\n'
     '        t, "manuscrit", r"10\\.5281/zenodo\\.25039970", "10.5281/zenodo.99999999"))',
     '    essai("DOI inconnu du registre", "C21", lambda t: _sub(\n'
     '        t, "manuscrit", r"10\\.5281/zenodo\\.25045491", "10.5281/zenodo.99999999"))'),
    # l'en-tête des contrôles négatifs
    ('    print("CONTRÔLES NÉGATIFS — QUARANTE-DEUX MUTATIONS, QUARANTE-DEUX REFUS NOMMÉS "\n'
     '          "(les 35 reconduites + les 4 de la vague 36 + les 3 de la vague 37 — "\n'
     '          "aux chaînes v0.41.0 ; LA PORTE DES VALEURS porte ses deux mutations "',
     '    print("CONTRÔLES NÉGATIFS — QUARANTE-DEUX MUTATIONS, QUARANTE-DEUX REFUS NOMMÉS "\n'
     '          "(les 35 reconduites + les 4 de la vague 36 + les 3 de la vague 37 — "\n'
     '          "aux chaînes v0.42.0 ; LA PORTE DES VALEURS porte ses deux mutations "'),
    # le V2 du docstring (les six pièces)
    ('  V6  l\'ancrage de transparence (D267) — le témoin RFC 3161 v0.41.0 recoupé\n'
     '      (posé sur les pièces finales AVANT le rapport : Sectigo au geste,',
     '  V6  l\'ancrage de transparence (D267) — le témoin RFC 3161 v0.42.0 recoupé\n'
     '      (posé sur les pièces finales AVANT le rapport : l\'autorité joignable au geste,'),
    ('Contrôles négatifs : les QUARANTE-DEUX mutations reconduites aux chaînes\nv0.41.0 (les 35 d\'antan + les 4 de la vague 36 + les 3 de la vague 37) —',
     'Contrôles négatifs : les QUARANTE-DEUX mutations reconduites aux chaînes\nv0.42.0 (les 35 d\'antan + les 4 de la vague 36 + les 3 de la vague 37) —'),
]

manques = []
for ancien, nouveau in REMPLACEMENTS:
    if ancien not in t:
        manques.append(ancien[:80])
    t = t.replace(ancien, nouveau, 1)

# l'en-tête du docstring : le reste des mentions d'édition (les commentaires internes)
t = t.replace('LA PORTE DES VALEURS (655 → 661, zéro perte, zéro fabrication', 'LA PORTE DES VALEURS (660 → 682, zéro perte, zéro fabrication', 1)

if manques:
    print("ANCRÉS INTROUVABLES (le patron a divergé) :")
    for m in manques:
        print("  -", m)
    raise SystemExit(2)

DST.write_text(t, encoding="utf-8")
print(f"[porte] {DST} — {len(REMPLACEMENTS)} remplacements portés, le reste octet pour octet")
