#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stats_tc.py — L'ANALYSE STATISTIQUE DE LA BATTERIE TEMPS CONSTANT (W30).

La convention dudect reconduite : le t de Welch sur les cycles par classe,
le seuil |t|>5 ; l'IC bootstrap 95 % sur la différence des moyennes ;
le Kolmogorov-Smirnov sur les distributions. Entrée : le CSV
(primitif,N,run,classe,cycles) des runs du bac et des runners ; sortie : le
tableau des verdicts par primitif × N (le JSON + la console).
"""
import csv
import json
import sys

import numpy as np
from scipy import stats


def welch_t(a, b):
    if len(a) < 2 or len(b) < 2:
        return 0.0
    t = stats.ttest_ind(a, b, equal_var=False)
    return float(t.statistic)


def ic_bootstrap_diff(a, b, n=2000, graine=20261201):
    rng = np.random.default_rng(graine)
    diffs = np.empty(n)
    for i in range(n):
        da = rng.choice(a, size=len(a), replace=True)
        db = rng.choice(b, size=len(b), replace=True)
        diffs[i] = da.mean() - db.mean()
    return float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))


def analyser(chemin_csv, machine):
    donnees = {}
    with open(chemin_csv, newline="") as fh:
        for row in csv.reader(fh):
            if not row or row[0].startswith("primitif"):
                continue
            p, n, run, classe, cycles = row[0], int(row[1]), int(row[2]), int(row[3]), int(row[4])
            donnees.setdefault((p, n), {0: [], 1: []})[classe].append(cycles)

    rapport = {"machine": machine, "lignes": []}
    for (p, n), classes in sorted(donnees.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        a, b = np.array(classes[0], dtype=float), np.array(classes[1], dtype=float)
        t = welch_t(a, b)
        bas, haut = ic_bootstrap_diff(a, b)
        ks = stats.ks_2samp(a, b)
        verdict = "DÉPENDANCE (|t|>5)" if abs(t) > 5 else "SOUS LE SEUIL"
        ligne = {"primitif": p, "N": n, "nA": len(a), "nB": len(b),
                 "mediane_A": float(np.median(a)), "mediane_B": float(np.median(b)),
                 "welch_t": round(t, 2), "ic95_diff": [round(bas, 1), round(haut, 1)],
                 "ks_stat": round(float(ks.statistic), 4), "ks_p": round(float(ks.pvalue), 4),
                 "verdict": verdict}
        rapport["lignes"].append(ligne)
        print(f"{machine:12s} {p:14s} N={n:3d}  |t|={abs(t):7.2f}  "
              f"IC95[{bas:8.1f}, {haut:8.1f}]  KS={float(ks.statistic):.4f}  → {verdict}")
    return rapport


if __name__ == "__main__":
    chemin = sys.argv[1] if len(sys.argv) > 1 else "mesures.csv"
    machine = sys.argv[2] if len(sys.argv) > 2 else "bac"
    r = analyser(chemin, machine)
    with open(f"stats-{machine}.json", "w", encoding="utf-8") as fh:
        json.dump(r, fh, ensure_ascii=False, indent=1)
    print(f"[écrit] stats-{machine}.json — {len(r['lignes'])} lignes")
