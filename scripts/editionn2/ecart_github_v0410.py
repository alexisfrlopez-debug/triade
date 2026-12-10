#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉCART GITHUB porté aux registres : le complet v0.41.0 (112,47 Mio)
dépasse le plafond des 100 Mo — le dépôt git ne le porte pas ; il vit au
coffre et à Zenodo. La phrase portée au worklog (584), à la consigne
AU-MAITRE, à l'OU-TROUVER et au REGISTRE-GROS-FICHIERS."""
import pathlib

R = pathlib.Path(__file__).resolve().parents[2]

PHRASE_WL = (" ; L'ÉCART GITHUB NOMMÉ : LE COMPLET v0.41.0 (117 934 241 o = 112,47 Mio) DÉPASSE LE "
             "PLAFOND GITHUB des 100 Mo par fichier — LE PREMIER de l'histoire du dépôt (la v0.40.1 "
             "passa à 99,0 Mio juste sous la limite) : le dépôt git LE PORTE PAS (gitignore dédié), "
             "il vit au COFFRE /livrables [id Drive 1m50advKy1NU8IATT9RB3mikPAp9B1JgC, md5 "
             "f66430e110fa3875f082a3f15ed7e661, recoupé] ET À ZENODO [le DOI 10.5281/zenodo.25045491, "
             "la pièce première du mint] ; le dépôt git porte le MANIFESTE-PACKS + les deux autres "
             "packs + la chaîne de reconstruction entière")

p = R / "worklog.md"
t = p.read_text(encoding="utf-8")
anc = "La garde secrets À LA MAIN : 0 détection.\n"
i = t.rfind(anc)
if i >= 0 and "L'ÉCART GITHUB NOMMÉ" not in t[t.rfind("## Entrée 584"):]:
    t = t[:i + len(anc) - 1] + PHRASE_WL + "\n" + t[i + len(anc) - 1:]
    p.write_text(t, encoding="utf-8")
    print("[écart] worklog.md : la phrase portée à la 584")
else:
    print("[écart] worklog.md : la phrase déjà portée ou l'ancre absente")

p = R / "CONSIGNES" / "AU-MAITRE" / "C-20261210-minting-v0410.md"
t = p.read_text(encoding="utf-8")
anc = "## L'ÉCART NOMMÉ (à votre commande)"
if anc in t:
    t = t.replace(anc, """## L'ÉCART GITHUB (le plafond des 100 Mo)

- **Le complet v0.41.0 (117 934 241 o = 112,47 Mio) dépasse le plafond GitHub** des 100 Mo par
  fichier — le premier de l'histoire du dépôt (la v0.40.1 passa à 99,0 Mio juste sous la limite) :
  le dépôt git ne le porte pas (gitignore dédié) ; il vit **au coffre /livrables** [id Drive
  1m50advKy1NU8IATT9RB3mikPAp9B1JgC, md5 f66430e110fa3875f082a3f15ed7e661, recoupé] **et à
  Zenodo** [le DOI 10.5281/zenodo.25045491 — la pièce première du mint] ; le dépôt git porte le
  manifeste + les deux autres packs + la chaîne de reconstruction entière.

""" + anc, 1)
    p.write_text(t, encoding="utf-8")
    print("[écart] la consigne : le paragraphe porté")
else:
    print("[écart] la consigne : l'ancre absente")

p = R / "OU-TROUVER-LES-LIVRABLES.md"
t = p.read_text(encoding="utf-8")
anc = "complet 117 934 241 o — 4 977 entrées, MANIFESTE-PACKS-v0.41.0.json aux empreintes ;"
if anc in t:
    t = t.replace(anc, anc + " LE COMPLET DÉPASSE LE PLAFOND GITHUB des 100 Mo — le dépôt git ne le porte pas (il vit ici au /livrables et à Zenodo ;", 1)
    p.write_text(t, encoding="utf-8")
    print("[écart] l'OU-TROUVER : la mention portée")
else:
    print("[écart] l'OU-TROUVER : l'ancre absente")

p = R / "REGISTRE-GROS-FICHIERS.md"
t = p.read_text(encoding="utf-8")
anc = "L'ÉDITION COURANTE — l'édition N=2 v0.41.0 [identique au dépôt depot-zenodo-v0410/ ;"
if anc in t:
    t = t.replace(anc, "L'ÉDITION COURANTE — l'édition N=2 v0.41.0 [LE DÉPÔT GIT NE LE PORTE PAS — 112,47 Mio > le plafond GitHub des 100 Mo, le premier de l'histoire ; identique au dépôt depot-zenodo-v0410/ ;", 1)
    p.write_text(t, encoding="utf-8")
    print("[écart] le registre § 1 : la mention portée")
else:
    print("[écart] le registre : l'ancre absente")
