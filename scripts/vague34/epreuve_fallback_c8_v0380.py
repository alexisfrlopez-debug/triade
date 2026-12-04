#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉPREUVE AD HOC DE LA CORRECTION DU FALLBACK C8 (le 04/12/2026, l'assemblage
v0.38.0 — au patron de la correction C26 de la v0.37.0 : l'épreuve vécut à la
correction même).

La correction : le fallback C8 relit la SOURCE DE L'ÉDITION COURANTE (les
annexes de l'atelier w34edito) au lieu de la source d'antan edition-v0230
périmée. L'épreuve en trois temps :
  (1) l'état courant passe (C8 vert) ;
  (2) la date du changelog MUTÉE À LA SOURCE (v0.37.0 → « 30 Nov 2026 », hors
      ordre après la v0.36.0 du 2 décembre) → C8 REFUSE ;
  (3) la source restaurée → C8 vert derechef.
La source n'est JAMAIS laissée mutée : la sauvegarde réécrite à la fin, l'empreinte
recoupée.
"""
import importlib.util
import pathlib
import shutil
import sys

R = pathlib.Path(__file__).resolve().parents[2]
SRC = R / "atelier-w34edito" / "sources" / "annexes.tex"
SAUVE = SRC.read_bytes()

spec = importlib.util.spec_from_file_location("linter_v4", str(R / "scripts/vague20/linter_v4.py"))
L = importlib.util.module_from_spec(spec)
spec.loader.exec_module(L)


def c8_refus(textes):
    r = L.verifie(textes, None, L.recompte_banc(), R / "pack-v380")
    return [x for x in r if x[0] == "C8"]


try:
    # (1) l'état courant : C8 vert
    base = L.charge(R / "pack-v380")
    r1 = c8_refus(base)
    print(f"[(1)] état courant : {'C8 VERT' if not r1 else 'C8 ROUGE inattendu : ' + str(r1)}")

    # (2) la mutation À LA SOURCE : v0.37.0 (4 Dec 2026) → (30 Nov 2026), hors ordre
    #     après la v0.36.0 du 2 décembre
    mut = SAUVE.decode("utf-8").replace(
        "\\item v0.37.0 (4 Dec 2026)", "\\item v0.37.0 (30 Nov 2026)", 1)
    SRC.write_text(mut, encoding="utf-8")
    t2 = L.charge(R / "pack-v380")   # pdftotext perd les \item → le fallback relit la source
    r2 = c8_refus(t2)
    ok2 = bool(r2)
    print(f"[(2)] date mutée à la source (30 Nov 2026, hors ordre) : "
          f"{'C8 REFUSE — ' + r2[0][2] if ok2 else 'C8 ADMIS À TORT (rouge)'}")

    # (3) la source restaurée : C8 vert derechef
    SRC.write_bytes(SAUVE)
    t3 = L.charge(R / "pack-v380")
    r3 = c8_refus(t3)
    ok3 = not r3
    print(f"[(3)] source restaurée : {'C8 VERT' if ok3 else 'C8 ROUGE inattendu : ' + str(r3)}")

    vert = (not r1) and ok2 and ok3
    print(f"L'ÉPREUVE AD HOC DU FALLBACK C8 : {'3/3 VERT — la source courante est bien celle que la porte relit' if vert else 'ROUGE'}")
    sys.exit(0 if vert else 3)
finally:
    SRC.write_bytes(SAUVE)
