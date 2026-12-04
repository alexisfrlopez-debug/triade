#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""puissance_fisher.py — LA PUISSANCE DU FISHER T×S NOMMÉE (le prompt C :
« la table T/C/S n=7 publiée avec le Fisher et sa puissance nommée »).

Sous l'alternative observée (p_T = 7/7 = 1,0 ; p_S = 1/7 ≈ 0,1429), la
puissance du Fisher exact bilatéral à α = 0,05 pour n_T = n_S = 7 :
P(rejet | T ~ Bin(7, 1,0), S ~ Bin(7, 0,1429)) — T est certain à 7/7, le
rejet dépend du S observé ; chaque k de S donne sa table (7, 0, k, 7-k) et
son p ; la puissance = Σ P(S=k) sur les k au p ≤ α.
"""
import math

def fisher_exact(a, b, c, d):
    n, k, p1 = a + b + c + d, a + b, a + c
    def prob(x):
        return math.comb(p1, x) * math.comb(n - p1, k - x) / math.comb(n, k)
    tot = sum(prob(x) for x in range(max(0, k - (n - p1)), min(k, p1) + 1))
    return sum(prob(x) for x in range(max(0, k - (n - p1)), min(k, p1) + 1)
               if prob(x) <= prob(a) * (1 + 1e-9)) / tot

ALPHA = 0.05
pS = 1 / 7
lignes = []
puissance = 0.0
for k in range(8):
    p = fisher_exact(7, 0, k, 7 - k)
    pk = math.comb(7, k) * pS**k * (1 - pS)**(7 - k)
    rejete = p <= ALPHA
    if rejete:
        puissance += pk
    lignes.append((k, p, pk, rejete))

print("k(S verts) | p Fisher | P(S=k) | rejet à α=0,05")
for k, p, pk, r in lignes:
    print(f"    {k}      |  {p:.4f}   | {pk:.4f} | {'OUI' if r else 'non'}")
print(f"\nLA PUISSANCE NOMMÉE : {puissance:.3f} sous l'alternative observée "
      f"(p_T = 1,0 · p_S = {pS:.4f}, n = 7 par bras)")
print(f"Le seuil de rejet : le Fisher rejette S ≤ 2 (p = "
      f"{fisher_exact(7, 0, 2, 5):.4f} à S = 2) ; S = 3 ne rejette pas "
      f"(p = {fisher_exact(7, 0, 3, 4):.4f})")
