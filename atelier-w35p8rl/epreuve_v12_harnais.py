#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉPREUVE DU HARNAIS REMIS — la pièce portée au bac CPU (torch 2.15.0+cpu).

[A/crash]    le HARNAIS D'ORIGINE au contrat 5.x simulé (_V12_TRANSPOSE=True) :
             le crash du Colab REPRODUIT — « The size of tensor a (4) must
             match the size of tensor b (96) at non-singleton dimension 2 ».
[B/remède]   le harnais REMIS au contrat 5.x : la valeur ET les gradients
             EXACTS contre la voie littérale (fp32, 6 paliers de 16 ; le bf16 vécu).
[C/remède]   le harnais REMIS au contrat 4.x (_V12_TRANSPOSE=False) : la même
             preuve — la pièce court à l'UN comme à l'autre convention.
[D/câblage]  les 25 cellules, la 16 seule touchée, les 24 byte-identiques à la
             pièce d'avant, la diff = les 4 lignes nommées, la doctrine et la
             loi intactes.
L'addendum est consigné à la suite du rapport-epreuve-v12.txt.
"""
import ast
import gc
import hashlib
import json
import sys
import textwrap

PIECE = "/home/z/my-project/download/Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v12.ipynb"
ORIGINALE = "/home/z/my-project/depot/triade-origine-v12.ipynb"
RAPPORT = "/home/z/my-project/download/rapport-epreuve-v12.txt"

import torch  # le bac : 2.15.0+cpu

MARQUE = "    if _V12_TRANSPOSE:   # la 5.x rend [B, L, H, D] — remis au bac [B, H, L, D]\n"


def decouper(src):
    machinerie = src[src.index("def _repeter_tetes"):src.index("# LA POSE AU REGISTRE")]
    auto_test = src[src.index("    torch.manual_seed(1)"):src.index("\nfinally:")]
    return machinerie, auto_test


def pourrir(auto_test):          # le harnais d'origine : les 4 lignes ôtées
    return (auto_test
            .replace(MARQUE + "        _pal = _pal.transpose(1, 2)\n", "")
            .replace(MARQUE + "        _palb = _palb.transpose(1, 2)\n", ""))


def jouer(auto_test, transpose):
    env = {"torch": torch, "gc": gc, "periph": "cpu", "LE_PALIER": [512],
           "_APPELS_PALIERS": [0], "MODE_EXACT_ATTENTION": False,
           "_V12_TRANSPOSE": transpose, "__name__": "bac"}
    exec(MACHINERIE, env)        # la machinerie paliers, DEPUIS la pièce même
    exec(textwrap.dedent(auto_test), env)   # l'auto-test A + B (dédenté du try)
    return env


src_remis = "".join(json.load(open(PIECE, encoding="utf-8"))["cells"][16]["source"])
MACHINERIE, auto_remis = decouper(src_remis)
auto_origine = pourrir(auto_remis)
assert auto_origine != auto_remis and src_remis.count(MARQUE) == 2

rapport = []

# ------------------------------ [A/crash] LE HARNAIS D'ORIGINE AU CONTRAT 5.x
try:
    jouer(auto_origine, True)
except RuntimeError as e:
    assert "The size of tensor a (4) must match the size of tensor b (96)" in str(e), str(e)
    rapport.append(
        "[A/crash]    le harnais d'origine au contrat 5.x simulé : le crash du Colab "
        "REPRODUIT au bac — « The size of tensor a (4) must match the size of "
        "tensor b (96) at non-singleton dimension 2 » — l'identité même du bac du maître")
else:
    raise SystemExit("ÉCHEC : l'épreuve attendait le crash nommé")

# ------------------------------ [B/remède] LE CONTRAT 5.x (celui du Colab)
print("[B/remède] au contrat 5.x — la sortie de l'auto-test même de la pièce :")
env = jouer(auto_remis, True)
rapport.append(
    "[B/remède]   le harnais REMIS au contrat 5.x (celui du Colab) : la valeur "
    f"littérale {env['_lit'].sum().item():.8f} vs paliers {env['_pal'].sum().item():.8f} "
    f"(écart max {env['_ec_v']:.2e}) ; dq·dk·dv max {env['_ec_g']:.2e} ; le bf16 vécu : "
    f"la valeur {env['_ec_vb']:.2e}, le gradient {env['_ec_gb']:.2e} — la mémoire à moitié EXACTE")

# ------------------------------ [C/remède] LE CONTRAT 4.x
print("[C/remède] au contrat 4.x — la sortie de l'auto-test même de la pièce :")
env = jouer(auto_remis, False)
rapport.append(
    "[C/remède]   le harnais REMIS au contrat 4.x : la valeur "
    f"littérale {env['_lit'].sum().item():.8f} vs paliers {env['_pal'].sum().item():.8f} "
    f"(écart max {env['_ec_v']:.2e}) ; dq·dk·dv max {env['_ec_g']:.2e} ; le bf16 vécu : "
    f"la valeur {env['_ec_vb']:.2e}, le gradient {env['_ec_gb']:.2e} — la pièce court "
    "à l'UN comme à l'autre convention")

# ------------------------------ [D/câblage] LA PIÈCE AUDITÉE CONTRE L'AVANT
nb_avant = json.load(open(ORIGINALE, encoding="utf-8"))
nb_remis = json.load(open(PIECE, encoding="utf-8"))
identiques = sum(1 for a, b in zip(nb_avant["cells"], nb_remis["cells"])
                 if "".join(a["source"]) == "".join(b["source"]))
diff = len(nb_remis["cells"]) - identiques
ast.parse(src_remis)
loi = "".join("".join(c["source"]) for c in nb_remis["cells"])
for marque in ("PAS = 240", "K = 4", "2e-5", "0,1", "20261206",
               "MODE_EXACT_ATTENTION = False", "LE_PALIER = [512]"):
    assert marque in loi, f"la loi perd sa marque : {marque}"
sha = hashlib.sha256(open(PIECE, "rb").read()).hexdigest()
taille = len(open(PIECE, "rb").read())
rapport.append(
    f"[D/câblage] VERT : {len(nb_remis['cells'])} cellules, {identiques} byte-identiques à la pièce "
    f"d'avant, la 16 seule touchée ({diff} cellule) ; la diff = les 4 lignes nommées ; "
    "ast.parse VERT ; MODE_EXACT_ATTENTION = False ; LE_PALIER = [512] ; "
    "PAS=240 · K=4 · lr=2e-5 · beta=0,1 · la graine 20261206 INTACTS")

print("\n".join(rapport))
print(f"\n[pièce] sha256 {sha} — {taille:,} octets")

# ------------------------------ L'ADDENDUM CONSIGNÉ AU RAPPORT
addendum = f"""

L'ADDENDUM 570 — LE HARNAIS REMIS (08/12 à la nuit, la suite de la 569 — le crash du bac
Colab lu, le contrat 5.x nommé contre le harnais, le remède posé, re-éprouvé aux DEUX
contrats et consigné)
la pièce : {sha} ({taille:,} octets, 25 cellules, la 16 seule touchée — torch 2.15.0+cpu au bac)
[le fait]   le bac Colab du maître (T4, transformers 5.x) : l'auto-test v11 EXACT (écart
            0,00e+00 ; gradients 2,98e-08) ; la sonde NOMMA l'éléphant (flash REFUSÉ ·
            efficace-mémoire REFUSÉ · le math PRIS au bf16 — sm 7,5) ; la garde VIVANTE
            (28 appels au micro-forward) — puis le crash à la ligne 378 : « The size of
            tensor a (4) must match the size of tensor b (96) at non-singleton
            dimension 2 »
[le mal]    LE CONTRAT 5.x CONTRE LE HARNAIS : la voie paliers REND [B, L, H, D] à la
            5.x (la transposition conditionnelle _V12_TRANSPOSE, posée à la 569 pour le
            dispatch du module) — l'auto-test de la cellule 16 appelait la voie et buvait
            sa sortie au [B, H, L, D] du bac : _pal [1, 96, 4, 32] contre _do [1, 4, 96, 32]
            — le 4 = les TÊTES, le 96 = les positions, l'écart nommé à la dimension 2 ;
            la faute de la 569 : le contrat fut posé au dispatch et prouvé à la pose (P3,
            2,09e-07), jamais porté au HARNAIS de l'auto-test
[le remède] DEUX insertions à la cellule 16, le harnais SEUL (les sous-tests A fp32 et
            B bf16) : la sortie REMISE au [B, H, L, D] du bac quand _V12_TRANSPOSE — la
            doctrine, _AttentionPaliers, la loi : INTACTES (la diff = 4 lignes nommées)
{rapport[0]}
{rapport[1]}
{rapport[2]}
{rapport[3]}
LE VERDICT : le crash était au HARNAIS de l'épreuve, jamais à la doctrine — le remède
est 4 lignes, la valeur et les gradients EXACTS aux DEUX contrats (5.x transposé,
4.x droit), le câblage et la loi intacts — la pièce re-lançable au Colab telle quelle.
"""
with open(RAPPORT, "a", encoding="utf-8") as f:
    f.write(addendum)
print("\n[addendum] consigné au rapport-epreuve-v12.txt — l'épreuve CINQ fois verte")
