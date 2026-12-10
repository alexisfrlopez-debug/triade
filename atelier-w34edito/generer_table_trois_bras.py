#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""GÉNÉRATION DE LA TABLE TROIS-BRAS DE LA PIÈCE (le prompt D de la vague 34).

La table trois-bras du manuscrit est ENGENDRÉE PAR SCRIPT de la pièce
consacrée (atelier-w32troisiemebras/kit-trois-bras/table-trois-bras.json) —
jamais tapée à la main (la loi du plan gelé W34EDITO, article 4).

Le générateur lit la pièce, en recompose les cellules et rend le bloc LaTeX ;
l'égalité est vérifiable : les cellules rendues égalent les champs de la pièce
(le test V4 de la porte re-rend la table et confronte les octets).
"""
import json
import pathlib
import sys

PIECE = pathlib.Path(__file__).resolve().parents[1] / \
    "atelier-w32troisiemebras/kit-trois-bras/table-trois-bras.json"
SORTIE = pathlib.Path(__file__).resolve().parent / "sources/donnees/table-trois-bras.tex"


def cellule(num, den):
    """Rend « n/7 » de la pièce — les verts par bras."""
    return f"{num}/{den}"


def generer():
    piece = json.loads(PIECE.read_text(encoding="utf-8"))
    verts = piece["verts"]
    echappes = [e for e in piece["echappes"] if e["bras"] == "S"]
    t, c, s = verts["T"], verts["C"], verts["S"]
    den = 7
    # la cellule rend le VERDICT M4 OFFICIEL : les échappés à la vérification
    # propre sont les SIX rouges nommés ; la septième entrée de la pièce est
    # loupe-08, le vert AUTO-DÉCLARÉ (le juge faux-positif — l'observation
    # centrale de la campagne, portée au TEXTE de §3.7 avec sa réserve, la
    # cellule demeurant au verdict officiel du harnais de test).
    faux_vert = [e for e in echappes if "la ligne finale des verts" in e["nomme"]]
    rouges = [e for e in echappes if e not in faux_vert]
    esc_t, esc_c, esc_s = den - t, den - c, den - s
    assert len(faux_vert) == 1, (
        f"la pièce doit porter l'unique faux vert (loupe-08), {len(faux_vert)} trouvé(s)")
    assert len(rouges) == esc_s, (
        f"la pièce porte {len(rouges)} échappés rouges S, la cellule en rend {esc_s}")
    assert esc_s == 6 and s == 1, "le verdict S attendu : 1/7 validé, 6/7 échappés"
    bloc = [
        "% Table trois-bras — ENGENDRÉE PAR SCRIPT de la pièce",
        "% (atelier-w32troisiemebras/kit-trois-bras/table-trois-bras.json) —",
        "% jamais tapée à la main (le plan W34EDITO, article 4).",
        "\\begin{table}[ht]",
        "\\centering",
        "\\caption{The pre-registered three-arm campaign (plan hash 15352d74$\\ldots$, "
        "stratified order, seed 20261202, stop rule D207 fired at the term of the "
        "suite): validated deliveries (M4) and escapes at each arm's own "
        "verification, $n{=}7$ units per arm.}\\label{tab:troisbras}",
        "\\begin{tabular}{@{}lccc@{}}",
        "\\toprule",
        " & \\textbf{T (notation)} & \\textbf{C (compiled)} & \\textbf{S (standard)} \\\\",
        "\\midrule",
        f"Validated deliveries (M4) & {cellule(t, den)} & {cellule(c, den)} & {cellule(s, den)} \\\\",
        f"Escapes at own verification & {esc_t} & {esc_c} & {esc_s}/{den} \\\\",
        "\\bottomrule",
        "\\end{tabular}",
        "\\end{table}",
    ]
    texte = "\n".join(bloc) + "\n"
    SORTIE.write_text(texte, encoding="utf-8")
    # le rendu de contrôle : les cellules rendues égalent la pièce
    rendu = {
        "T": f"{t}/{den}", "C": f"{c}/{den}", "S": f"{s}/{den}",
        "escapes_S": f"{esc_s}/{den}",
    }
    return rendu


if __name__ == "__main__":
    rendu = generer()
    print("Table trois-bras engendrée de la pièce :", rendu)
    print("Pièce :", PIECE.name)
    print("Sortie :", SORTIE)
    sys.exit(0)
