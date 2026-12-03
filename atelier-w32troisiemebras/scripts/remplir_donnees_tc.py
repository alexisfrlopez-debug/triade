#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""remplir_donnees_tc.py — LA TABLE T/C DES LEDGERS D'ANTAN (le kit trois-bras,
prompt F de la vague 32). AUCUNE valeur tapée : chaque vert lu du livre
(reception-357/livraisons.csv), chaque M2 recomposé du journal de SA pièce,
la source nommée au champ. Le script REFUSE toute divergence d'inventaire."""
import collections
import csv
import json
import pathlib
import sys

REPO = pathlib.Path("/home/z/my-project/work/triade-repo")
KIT = REPO / "atelier-w32troisiemebras" / "kit-trois-bras"

LIVRAISONS = REPO / "scripts/campagne_d204/reception-357/livraisons.csv"
J_D210 = REPO / ("scripts/campagne_d204/unite-16-T-d210/kit/"
                 "kit-unite-04-d210-20261118-v3/journal-tokens-d210.jsonl")
J_BASELINE = REPO / "atelier-baseline-20261117/preuves-baseline/journal_tokens.jsonl"
J_V150 = REPO / "scripts/preuves_v150/comparaison_resultats/journal_tokens.jsonl"


def lire_csv_diese(chemin):
    with open(chemin, encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader((l for l in f if not l.startswith("#")))]


def agreger(chemin):
    agg = collections.OrderedDict()
    for line in open(chemin, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        d = json.loads(line)
        k = (d["bras"], d["tache"])
        a = agg.setdefault(k, {"appels": 0, "tokens": 0})
        a["appels"] += 1
        a["tokens"] += d["prompt_tokens"] + d["completion_tokens"]
    return agg


liv = lire_csv_diese(LIVRAISONS)
d210 = agreger(J_D210)
base = agreger(J_BASELINE)
v150 = agreger(J_V150)

# (unité bras-S, tache au livre, source M2, source des verts)
UNITES = [
    ("loupe-01-ouvrir", "loupe-01",
     ("scripts/preuves_v150/comparaison_resultats/journal_tokens.jsonl", v150, "loupe-01")),
    ("loupe-02-lire", "loupe-02",
     ("scripts/campagne_d204/unite-16-T-d210/kit/kit-unite-04-d210-20261118-v3/journal-tokens-d210.jsonl", d210, "loupe-02")),
    ("loupe-05-sha256", "loupe-05",
     ("atelier-baseline-20261117/preuves-baseline/journal_tokens.jsonl", base, "loupe-05-baseline")),
    ("loupe-08-ligne", "loupe-08",
     ("scripts/campagne_d204/unite-16-T-d210/kit/kit-unite-04-d210-20261118-v3/journal-tokens-d210.jsonl", d210, "loupe-08")),
    ("loupe-13-recherche", "loupe-13",
     ("scripts/campagne_d204/unite-16-T-d210/kit/kit-unite-04-d210-20261118-v3/journal-tokens-d210.jsonl", d210, "loupe-13")),
    ("loupe-16-saisie", "loupe-16",
     ("scripts/campagne_d204/unite-16-T-d210/kit/kit-unite-04-d210-20261118-v3/journal-tokens-d210.jsonl", d210, "loupe-16")),
    ("application", "app", None),
]

unites = []
for id_s, tache_livre, m2 in UNITES:
    lignes = [l for l in liv if l["tache"] == tache_livre]
    if not lignes:
        sys.exit(f"ROUGE : aucune ligne au livre pour {tache_livre}")
    vert = {}
    for bras in ("T", "C"):
        # le vert d'un bras = AU MOINS une livraison VERTE de ce bras (le
        # livre compte les itérations ; l'unité est verte au bras dès qu'une
        # livraison verte existe — la convention du plan trois bras)
        lv = [l for l in lignes if l["bras"] == bras]
        vert[bras] = any(l["verdict"] == "VERT" for l in lv)
        if not lv:
            sys.exit(f"ROUGE : {tache_livre} sans livraisons au bras {bras}")
    if m2 is None:
        # l'application : les pièces scellées PRÉ-EXISTAIENT (passeur.exe /
        # passeur-c.dll gravées v0.2) — la campagne D204 n'a couru que les
        # kits terrain : M2 NON MESURÉ, la source des verts seule nommée
        src = ("scripts/campagne_d204/reception-357/livraisons.csv "
               f"(T-app-it3/it4 VERT · C-app-it3 VERT) ; M2 NON INSTRUMENTÉ : "
               "les pièces scellées pré-existaient à la campagne "
               "(passeur.exe 4a7229e7… / passeur-c.dll fe4ddfc9…), aucun "
               "appel de construction — l'écart nommé, jamais habillé")
        unites.append({"id": id_s,
                       "T": {"vert": vert["T"], "tokens": None},
                       "C": {"vert": vert["C"], "tokens": None},
                       "source": src})
        continue
    chemin_m2, agg, tache_m2 = m2
    toks = {}
    for bras in ("T", "C"):
        a = agg.get((bras, tache_m2))
        if a is None:
            sys.exit(f"ROUGE : {tache_m2} × {bras} absent du journal {chemin_m2}")
        toks[bras] = a["tokens"]
    src = (f"{chemin_m2} (M2 : bras {tache_m2} T {toks['T']} / C {toks['C']} "
           "tokens recomposés) ; scripts/campagne_d204/reception-357/"
           "livraisons.csv (les verts : " +
           " · ".join(f"{l['livraison']} {l['verdict']}" for l in lignes) + ")")
    unites.append({"id": id_s,
                   "T": {"vert": vert["T"], "tokens": toks["T"]},
                   "C": {"vert": vert["C"], "tokens": toks["C"]},
                   "source": src})

doc = {"note": ("LES DONNÉES T/C DES LEDGERS D'ANTAN — remplies PAR SCRIPT "
                "(scripts/remplir_donnees_tc.py au bac de la campagne) : les "
                "verts LUS du livre reception-357/livraisons.csv, les M2 "
                "RECOMPOSÉS des journaux bruts d'usage (aucune valeur tapée), "
                "les sources nommées au champ — la réconciliation refuse "
                "toute valeur sans source"),
       "unites": unites}
(KIT / "donnees-bras-TC.json").write_text(
    json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
print("[remplir_donnees_tc] la table T/C portée :")
for u in unites:
    t = u["T"]["tokens"] if u["T"]["tokens"] is not None else "n/a"
    c = u["C"]["tokens"] if u["C"]["tokens"] is not None else "n/a"
    print(f"  {u['id']:20s} T={'VERT' if u['T']['vert'] else 'ROUGE'} ({t}) "
          f"· C={'VERT' if u['C']['vert'] else 'ROUGE'} ({c})")
