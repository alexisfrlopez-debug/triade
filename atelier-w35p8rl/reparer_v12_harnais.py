#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE REMPÈCE DU HARNAIS v12 — le contrat 5.x contre l'auto-test, remis.

Le fait (le bac Colab du maître, 08/12 à la nuit) : la voie paliers rend
[B, L, H, D] à la transformers 5.x (la transposition conditionnelle _V12_TRANSPOSE,
posée à la 569 pour le dispatch du module) ; l'auto-test de la cellule 16 appelle
la voie et buvait sa sortie au [B, H, L, D] du bac — _pal [1, 96, 4, 32] ×
_do [1, 4, 96, 32] — le crash « tensor a (4) vs b (96) à la dimension 2 ».

Le remède : DEUX insertions à la cellule 16, le harnais SEUL (les sous-tests A
fp32 et B bf16) — la sortie REMISE au [B, H, L, D] du bac quand _V12_TRANSPOSE.
La doctrine, _AttentionPaliers, la loi : INTACTES (la diff = 4 lignes nommées).
"""
import ast
import json
import shutil
import sys

PIECE = "/home/z/my-project/download/Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v12.ipynb"
ORIGINALE = "/home/z/my-project/depot/triade-origine-v12.ipynb"      # la pièce d'avant, pour la diff
CORRIGEE = "/home/z/my-project/download/Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v12.ipynb"

INSERTION_A = (
    "    if _V12_TRANSPOSE:   # la 5.x rend [B, L, H, D] — remis au bac [B, H, L, D]\n"
    "        _pal = _pal.transpose(1, 2)\n"
)
INSERTION_B = (
    "    if _V12_TRANSPOSE:   # la 5.x rend [B, L, H, D] — remis au bac [B, H, L, D]\n"
    "        _palb = _palb.transpose(1, 2)\n"
)


def main():
    shutil.copyfile(CORRIGEE, ORIGINALE)                     # la pièce d'avant, intacte au depot
    nb = json.load(open(ORIGINALE, encoding="utf-8"))
    cell = nb["cells"][16]
    assert cell["cell_type"] == "code", "la cellule 16 n'est pas du code"
    src = "".join(cell["source"])

    # ------------------------------ LES DEUX POINTES DU REMÈDE
    ancien_a = ("    _pal = _attention_paliers(None, _qa, _ka, _va)[0]      "
                "# 6 paliers de 16\n    LE_PALIER[0] = _P_avant\n")
    nouveau_a = ("    _pal = _attention_paliers(None, _qa, _ka, _va)[0]      "
                 "# 6 paliers de 16\n" + INSERTION_A + "    LE_PALIER[0] = _P_avant\n")
    ancien_b = ("    _palb = _attention_paliers(None, _qb, _kb, _vb)[0]\n"
                "    LE_PALIER[0] = _P_avant\n")
    nouveau_b = ("    _palb = _attention_paliers(None, _qb, _kb, _vb)[0]\n"
                 + INSERTION_B + "    LE_PALIER[0] = _P_avant\n")

    for nom, ancien in (("A", ancien_a), ("B", ancien_b)):
        n = src.count(ancien)
        assert n == 1, f"le point {nom} du remède INTROUVABLE ou ambigu ({n} fois)"

    src_corr = src.replace(ancien_a, nouveau_a).replace(ancien_b, nouveau_b)

    # ------------------------------ LA DOCTRINE INTACTE, LA SYNTAXE VERTE
    reste = src_corr.replace(INSERTION_A, "").replace(INSERTION_B, "")
    assert reste == src, "la diff déborde les 4 lignes nommées — ABSTENTION"
    ast.parse(src_corr)
    for marque in ("MODE_EXACT_ATTENTION = False", "LE_PALIER = [512]",
                   "_AttentionPaliers.apply", 'torch.softmax(sc, dim=-1)'):
        assert marque in src_corr, f"la doctrine perd sa marque : {marque}"

    cell["source"] = src_corr.splitlines(keepends=True)
    with open(CORRIGEE, "w", encoding="utf-8") as f:
        json.dump(nb, f, ensure_ascii=False, indent=1)
        f.write("\n")

    # ------------------------------ LE BILAN NOMMÉ
    avant = open(ORIGINALE, "rb").read()
    apres = open(CORRIGEE, "rb").read()
    nb2 = json.load(open(CORRIGEE, encoding="utf-8"))
    identiques = sum(1 for i, c in enumerate(nb2["cells"])
                     if "".join(c["source"]) == "".join(json.load(
                         open(ORIGINALE, encoding="utf-8"))["cells"][i]["source"]))
    print(f"[harnais] la pièce AVANT {len(avant):,} o — APRÈS {len(apres):,} o")
    print(f"[harnais] {len(nb2['cells'])} cellules, {identiques} byte-identiques, "
          f"la 16 seule touchée")
    print("[harnais] la diff = les QUATRE lignes nommées (A fp32 + B bf16) — "
          "la doctrine INTACTE")


if __name__ == "__main__":
    sys.exit(main())
