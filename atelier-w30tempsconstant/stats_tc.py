#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""stats_tc.py — L'ANALYSE STATISTIQUE DE LA BATTERIE TEMPS CONSTANT (W30 → W31).

La convention dudect reconduite : le t de Welch sur les cycles par classe,
le seuil |t|>5 ; l'IC bootstrap 95 % sur la différence des moyennes ;
le Kolmogorov-Smirnov sur les distributions (la statistique D, le genre
toujours étiqueté — la leçon de l'audit du 01/12 : jamais un « KS 0,968 »
sans son genre).

[LE CORRECTIF DU PROMPT 2, le 01/12 — LA RE-BATTERIE W31 :] QUATRE tenons
nouveaux, pré-enregistrés à PRE-ENREGISTREMENT-REBATTERIE.txt AVANT toute
re-mesure :

  (1) LA PORTE DE CONTRÔLE POSITIF PAR MACHINE — le témoin fautif
      INÉLIMINABLE doit dépasser |t|>5 SUR CHAQUE MACHINE avant toute
      interprétation d'absence ; une machine sans témoin vivant est
      étiquetée NON-INTERPRÉTABLE, JAMAIS verte ;
  (2) LE TOST D'ÉQUIVALENCE à marge pré-enregistrée (ε = 1 % de la médiane
      A du primitif×N) — deux tests unilatéraux sur la différence des
      moyennes, la p-valeur TOST = max(p1, p2) ;
  (3) LA CORRECTION DE MULTIPICITÉ HOLM sur la famille confirmatoire
      (les 6 primitives crypto × 3 N = 18 tests par machine, le témoin
      HORS famille — il est le contrôle positif, pas un test) ;
  (4) LA PUISSANCE du test Welch à l'effet observé (t non central, n
      effectif) — publiée, jamais tournée ;

  (5) L'AGRÉGATEUR STRICT — tout run manquant REFUSE : nA == nB ==
      runs×N exigé par (primitif, N), le refus nommé, l'analyse stoppée.

Entrée : le CSV (primitif,N,run,classe,cycles) des runs du bac et des
runners ; sortie : le tableau des verdicts par primitif × N (le JSON +
la console). AUCUN statut tapé : tout verdict DÉRIVE des pièces.
"""
import csv
import json
import sys

import numpy as np
from scipy import stats

RUNS_ATTENDUS = 10            # le protocole pré-enregistré : n=10 runs par N
FAMILLE_CRYPTO = ("sha256", "md5", "hmac-sha256", "hkdf-sha256",
                  "x25519", "aes-256-gcm")   # la famille confirmatoire (18 tests)
TEMOIN = "temoin-fautif"      # le contrôle positif — HORS famille Holm


def welch_t(a, b):
    if len(a) < 2 or len(b) < 2:
        return 0.0
    t = stats.ttest_ind(a, b, equal_var=False)
    return float(t.statistic)


def welch_p(a, b):
    if len(a) < 2 or len(b) < 2:
        return 1.0
    t = stats.ttest_ind(a, b, equal_var=False)
    return float(t.pvalue)


def ic_bootstrap_diff(a, b, n=2000, graine=20261201):
    rng = np.random.default_rng(graine)
    diffs = np.empty(n)
    for i in range(n):
        da = rng.choice(a, size=len(a), replace=True)
        db = rng.choice(b, size=len(b), replace=True)
        diffs[i] = da.mean() - db.mean()
    return float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5))


def tost_p(a, b, marge):
    """LE TOST D'ÉQUIVALENCE — deux tests unilatéraux à marge ±ε pré-enregistrée.

    H0₋ : diff ≤ −ε  ;  H0₊ : diff ≥ +ε. Équivalence si les deux rejetées :
    p_TOST = max(p₋, p₊) < 0,05. Le t de Welch par côté (variances inégales).
    """
    if len(a) < 2 or len(b) < 2:
        return 1.0, {}
    va, vb = np.var(a, ddof=1), np.var(b, ddof=1)
    na, nb = len(a), len(b)
    se = np.sqrt(va / na + vb / nb)
    if se == 0:
        return 1.0, {}
    diff = a.mean() - b.mean()
    ddl = (va / na + vb / nb) ** 2 / ((va / na) ** 2 / (na - 1)
                                      + (vb / nb) ** 2 / (nb - 1))
    t_moins = (diff + marge) / se          # H0₋ : diff = −ε
    t_plus = (diff - marge) / se           # H0₊ : diff = +ε
    p_moins = 1.0 - stats.t.cdf(t_moins, ddl)   # rejet si diff >> −ε
    p_plus = stats.t.cdf(t_plus, ddl)           # rejet si diff << +ε
    return float(max(p_moins, p_plus)), {
        "marge": round(marge, 1), "diff": round(float(diff), 1),
        "p_moins": round(float(p_moins), 6), "p_plus": round(float(p_plus), 6)}


def holm(p_values):
    """LA CORRECTION DE HOLM — p ajustés, la famille ordonnée, pas à pas.

    p_(1) ≤ … ≤ p_(m) ; p_adj_(i) = max sur j≤i de (m − j + 1)·p_(j),
    plafonné à 1, monotone. Retourne les p ajustés DANS L'ORDRE D'ENTRÉE.
    """
    m = len(p_values)
    ordre = sorted(range(m), key=lambda i: p_values[i])
    adj = [0.0] * m
    courant = 0.0
    for rang, idx in enumerate(ordre):
        val = (m - rang) * p_values[idx]
        courant = max(courant, val)
        adj[idx] = min(1.0, courant)
    return adj


def puissance_t(a, b):
    """LA PUISSANCE du Welch à l'effet observé — le t non central.

    ncp = d·sqrt(nA·nB/(nA+nB)) avec d de Cohen (l'effet observé, le
    signe près) ; puissance = P(|T| > 5) sous T ~ nct(ncp, ddl) — le seuil
    |t|>5 LA convention de détection (jamais 1,96 : la porte dudect).
    """
    if len(a) < 3 or len(b) < 3:
        return None
    na, nb = len(a), len(b)
    sa, sb = np.std(a, ddof=1), np.std(b, ddof=1)
    sp = np.sqrt((na - 1) * sa ** 2 + (nb - 1) * sb ** 2) / np.sqrt(na + nb - 2)
    if sp == 0:
        return None
    d = abs((a.mean() - b.mean()) / sp)
    ncp = d * np.sqrt(na * nb / (na + nb))
    va, vb = np.var(a, ddof=1), np.var(b, ddof=1)
    ddl = (va / na + vb / nb) ** 2 / ((va / na) ** 2 / (na - 1)
                                      + (vb / nb) ** 2 / (nb - 1))
    return float(1.0 - stats.nct.cdf(5.0, ddl, ncp)
                 + stats.nct.cdf(-5.0, ddl, ncp))


def analyser(chemin_csv, machine):
    donnees = {}
    with open(chemin_csv, newline="") as fh:
        for row in csv.reader(fh):
            if not row or row[0].startswith("primitif"):
                continue
            p, n, run, classe, cycles = (row[0], int(row[1]), int(row[2]),
                                         int(row[3]), int(row[4]))
            donnees.setdefault((p, n), {0: [], 1: []})[classe].append(cycles)

    # (5) L'AGRÉGATEUR STRICT — tout run manquant REFUSÉ, nommé, l'analyse stoppée
    manquants = []
    for (p, n), classes in sorted(donnees.items()):
        attendu = RUNS_ATTENDUS * n
        if len(classes[0]) != attendu or len(classes[1]) != attendu:
            manquants.append(f"{p} N={n}: nA={len(classes[0])} nB={len(classes[1])}"
                             f" (attendu {attendu}={RUNS_ATTENDUS}×{n})")
    if manquants:
        print(f"[REFUS] {machine} — RUNS MANQUANTS, l'agrégateur refuse :")
        for m in manquants:
            print(f"        {m}")
        return {"machine": machine, "refus": "RUNS-MANQUANTS", "details": manquants}

    # (1) LA PORTE DE CONTRÔLE POSITIF — le témoin doit VIVRE sur la machine
    temoin_vivant = False
    temoin_lignes = []
    for (p, n), classes in sorted(donnees.items()):
        if p != TEMOIN:
            continue
        a, b = (np.array(classes[0], dtype=float),
                np.array(classes[1], dtype=float))
        t = welch_t(a, b)
        if abs(t) > 5:
            temoin_vivant = True
        temoin_lignes.append({"N": n, "welch_t": round(t, 2)})
    controle = ("VIVANT (|t|>5)" if temoin_vivant
                else "MORT (|t|≤5) — LA MACHINE EST NON-INTERPRÉTABLE")

    # (3) LA FAMILLE CONFIRMATOIRE — les 18 tests crypto, Holm par machine
    famille = [(p, n) for (p, n) in sorted(donnees) if p in FAMILLE_CRYPTO]
    ps = [welch_p(np.array(donnees[k][0], dtype=float),
                  np.array(donnees[k][1], dtype=float)) for k in famille]
    padj = holm(ps) if ps else []

    rapport = {"machine": machine,
               "controle_positif_temoin": controle,
               "temoin_t": temoin_lignes,
               "lignes": []}
    idx_famille = 0
    for (p, n), classes in sorted(donnees.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        a, b = (np.array(classes[0], dtype=float),
                np.array(classes[1], dtype=float))
        t = welch_t(a, b)
        bas, haut = ic_bootstrap_diff(a, b)
        ks = stats.ks_2samp(a, b)
        marge = 0.01 * float(np.median(a))       # (2) ε = 1 % de la médiane A
        p_tost, detail_tost = tost_p(a, b, marge)
        equiv = p_tost < 0.05
        pu = puissance_t(a, b)
        # LE VERDICT — DÉRIVÉ, jamais tapé : sans témoin vivant, RIEN n'est vert
        if not temoin_vivant and p != TEMOIN:
            verdict = "NON-INTERPRÉTABLE (témoin mort — la porte du contrôle positif)"
        elif p == TEMOIN:
            verdict = "TÉMOIN VIVANT (|t|>5)" if abs(t) > 5 else "TÉMOIN MORT"
        elif abs(t) > 5:
            verdict = "DÉPENDANCE (|t|>5)"
        else:
            verdict = ("ÉQUIVALENT (TOST, marge 1 %)" if equiv
                       else "SOUS LE SEUIL (non équivalent TOST, |t|≤5)")
        ligne = {"primitif": p, "N": n, "nA": len(a), "nB": len(b),
                 "mediane_A": float(np.median(a)), "mediane_B": float(np.median(b)),
                 "welch_t": round(t, 2), "ic95_diff": [round(bas, 1), round(haut, 1)],
                 "ks_D": round(float(ks.statistic), 4), "ks_p": round(float(ks.pvalue), 4),
                 "tost_p": round(p_tost, 6), "tost_marge_epsilon": round(marge, 1),
                 "equivalence_tost": equiv,
                 "verdict": verdict}
        if p in FAMILLE_CRYPTO:
            ligne["p_holm"] = round(padj[idx_famille], 8)
            idx_famille += 1
        if pu is not None:
            ligne["puissance_seuil5"] = round(pu, 4)
        rapport["lignes"].append(ligne)
        ph = ligne.get("p_holm")
        print(f"{machine:18s} {p:14s} N={n:3d}  |t|={abs(t):7.2f}  "
              f"IC95[{bas:8.1f}, {haut:8.1f}]  KS-D={float(ks.statistic):.4f}"
              + (f"  pHolm={ph:.2e}" if ph is not None else "")
              + (f"  TOSTp={p_tost:.3f}" if p != TEMOIN else "")
              + (f"  puiss={pu:.3f}" if pu is not None else "")
              + f"  → {verdict}")
    return rapport


if __name__ == "__main__":
    chemin = sys.argv[1] if len(sys.argv) > 1 else "mesures.csv"
    machine = sys.argv[2] if len(sys.argv) > 2 else "bac"
    r = analyser(chemin, machine)
    with open(f"stats-{machine}.json", "w", encoding="utf-8") as fh:
        json.dump(r, fh, ensure_ascii=False, indent=1)
    print(f"[écrit] stats-{machine}.json — contrôle positif : "
          f"{r['controle_positif_temoin']}")
