#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA GARDE DE SYNTAXE DES NOTEBOOKS (atelier-w35p8rl) — née de la pêche
au lancement du 07/12/2026 : la ligne 36 de la cellule 8 du v5 portait
    print(f"[sorties] {SORTIES} — "
          ("AU DRIVE MONTÉ…" if _MONTE.is_dir() …))
la f-string IMMÉDIATEMENT suivie d'une parenthèse = UN APPEL DE LA
CHAÎNE — SyntaxWarning au compile (« 'str' object is not callable;
perhaps you missed a comma? »), TypeError au lancement. LA FAUTE EST
SYNTAXIQUEMENT VALIDE : ast.parse seul ne la voit JAMAIS. L'épreuve du
mécanisme, elle, est une TRANSPOSITION — elle n'exécute pas les
cellules : la coquille lui échappe toujours. LA PRÉSENTE GARDE :

  1. SyntaxError (ast.parse) de chaque cellule code ;
  2. SyntaxWarning au compile (missed comma, invalid escape…) ;
  3. LE MOTIF « chaîne appelée » : un noeud Call dont la fonction est
     un littéral Constant str / JoinedStr (f-string) — l'erreur exacte
     du lancement ;
  4. la souscription d'un littéral collé ("txt"[…]) — la même famille.

Usage :  python3 scan_syntaxe_notebooks.py [dossier]
Par défaut : le dossier de la présente (les notebooks de l'atelier).
À COURIR AVANT TOUTE LIVRAISON DE NOTEBOOK.
"""
import ast
import json
import pathlib
import sys
import warnings


def ligne(n):
    return getattr(n, "lineno", -1)


def detecter(source):
    """Les problèmes détectés dans une cellule code."""
    problemes = []
    try:
        arbre = ast.parse(source)
    except SyntaxError as e:
        return [(f"SyntaxError : {e.msg}", e.lineno or -1)]

    with warnings.catch_warnings():
        warnings.simplefilter("error")
        try:
            compile(source, "<cellule>", "exec")
        except SyntaxWarning as e:
            problemes.append((f"SyntaxWarning : {e.args[0] if e.args else e}", -1))
        except SyntaxError as e:
            problemes.append((f"SyntaxError(compile) : {e.msg}", e.lineno or -1))

    for noeud in ast.walk(arbre):
        if isinstance(noeud, ast.Call):
            f = noeud.func
            if isinstance(f, ast.Constant):
                problemes.append((
                    f"appel d'un littéral {type(f.value).__name__} : "
                    f"{repr(f.value)[:48]}… — virgule ou '+' manquant "
                    "avant la parenthèse ?", ligne(f)))
            elif isinstance(f, ast.JoinedStr):
                problemes.append((
                    "appel d'une f-string — virgule ou '+' manquant "
                    "avant la parenthèse ?", ligne(f)))
        elif isinstance(noeud, ast.Subscript):
            v = noeud.value
            if isinstance(v, ast.JoinedStr) or (
                    isinstance(v, ast.Constant) and isinstance(v.value, str)):
                problemes.append((
                    "souscription d'un littéral de chaîne (crochet collé ?)",
                    ligne(v)))
    return problemes


def scanner(dossier):
    total = 0
    for nb_chemin in sorted(dossier.glob("*.ipynb")):
        nb = json.loads(nb_chemin.read_text(encoding="utf-8"))
        trouves = []
        for i, cellule in enumerate(nb.get("cells", [])):
            if cellule.get("cell_type") != "code":
                continue
            src = "".join(cellule.get("source", []))
            if not src.strip():
                continue
            for message, ligne_pb in detecter(src):
                trouves.append((i, ligne_pb, message))
        statut = "PROPRE" if not trouves else f"{len(trouves)} PROBLÈME(S)"
        print(f"=== {nb_chemin.name} : {statut}")
        for i, ligne_pb, message in trouves:
            total += 1
            print(f"  cellule #{i} (ligne {ligne_pb} de la cellule) : {message}")
    print(f"\n[total] {total} problème(s)")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    dossier = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 \
        else pathlib.Path(__file__).resolve().parent
    sys.exit(scanner(dossier))
