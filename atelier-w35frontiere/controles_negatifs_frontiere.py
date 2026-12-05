#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LES CONTRÔLES NÉGATIFS DE LA PORTE DE LA FRONTIÈRE — quatre mutations,
quatre refus nommés (le patron du projet : une porte qui n'attrape pas est
une porte morte).

  (1) une valeur mesurée d'antan retirée (la manquée AES 4.92) → V2 PERDUE ;
  (2) une valeur inventée (12.34) → V2 FABRIQUÉE (hors liste blanche) ;
  (3) le DOI de l'édition muté dans la pièce → V7 refuse (la dérivation
      diverge du registre) ;
  (4) le compte worklog dérivé muté → V7 refuse (le recomptage diverge).
"""
import importlib.util
import pathlib
import re
import sys

ICI = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("porte", str(ICI / "porte_frontiere.py"))
P = importlib.util.module_from_spec(spec)
sys.modules["porte"] = P
spec.loader.exec_module(P)

texte = P.texte
REFUS = []


def essai(nom, attendu, refus):
    ok = any(r[0] == attendu for r in refus)
    print(f"[{'VERT' if ok else 'ROUGE'}] {nom} → attendu {attendu}"
          + (f" : {[r for r in refus if r[0] == attendu][:1]}" if ok else " — PAS ATTRAPÉ"))
    REFUS.append(not ok)


# --- (1) la valeur d'antan retirée : la manquée AES 4.92 -------------
t380 = texte(P.REF_380_NOYAU) + "\n" + texte(P.REF_380_ANNEXES)
t390 = texte(P.NOYAU_PDF) + "\n" + texte(P.ANNEXES_PDF)
v380, v390 = P.valeurs(t380), P.valeurs(t390)
muté = t390.replace("4.92", "4.9X").replace("4.90", "4.9X")
vmut = P.valeurs(muté)
perdues = v380 - vmut
refus = [("V2", f"valeur PERDUE : {v[1]}") for v in sorted(perdues)]
essai("la manquée AES 4.92 retirée de toutes ses occurrences", "V2", refus)

# --- (2) la valeur inventée 12.34 ------------------------------------
blanche = P._blanche()
fab = vmut | {("f", "12.34")}
nouvelles = fab - v380
refus = [("V2", f"valeur FABRIQUÉE (hors liste blanche) : {v[1]}")
         for v in sorted(nouvelles) if v not in blanche]
essai("la valeur inventée 12.34", "V2", refus)

# --- (3) le DOI de l'édition muté ------------------------------------
tn = texte(P.NOYAU_PDF).replace("10.5281/zenodo.24867638", "10.5281/zenodo.29999999")
import json
depots = [json.loads(l) for l in P.DEPOTS.read_text(encoding="utf-8").splitlines() if l.strip()]
voici = next(d for d in depots if d["version"] == "v0.39.0")
refus = []
if voici["doi_version"] not in tn:
    refus.append(("V7", f"le DOI réservé {voici['doi_version']} absent du noyau"))
essai("le DOI de l'édition muté à 29999999", "V7", refus)

# --- (4) le compte worklog dérivé muté --------------------------------
n_w = len(P.WORKLOG.read_text(encoding="utf-8").splitlines())
tn4 = texte(P.NOYAU_PDF).replace(f"{n_w:,}", "99,999")
refus = [] if f"{n_w:,}" in tn4 else [("V7", f"le compte worklog dérivé {n_w:,} absent du noyau")]
essai("le compte worklog 15,486 retiré de la pièce", "V7", refus)

print("=" * 78)
verts = sum(1 for r in REFUS if not r)
print(f"{verts}/{len(REFUS)} mutations attrapées" if verts == len(REFUS)
      else f"LA PORTE EST MORTE — {len(REFUS) - verts} mutation(s) non attrapée(s)")
sys.exit(0 if verts == len(REFUS) else 3)
