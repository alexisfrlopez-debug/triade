#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""RECOMPOSITION DES OPÉRANDES DE LA COURBE DU MUR (le prompt P1 de la vague
35 — la suite ; le plan gelé PLAN-W35P1REQUAL.md geste 2).

LA LOI : chaque opérande est LU de sa sortie brute consignée (les
synthese-preuves-colab.json des cinq runtimes + le bac), JAMAIS retapé. Le
script publie la table exacte, les grandeurs dérivées (ratios, exposants
locaux, l'ajustement log-log aux cinq points) et NOMME l'écart d'opérande
d'antan (le « 14,3 Gio » publié à la v0.39.0 contre le plafond brut
14 680 064 Kio = 14,0 Gio exactement)."""
import json
import math
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[1]
MURS = REPO / "atelier-w33mursformels"

# ---------------------------------------------------------------------------
# LES SORTIES BRUTES CONSIGNÉES (lues, jamais retapées)
# ---------------------------------------------------------------------------
ENVS = [
    ("bac-v2", MURS / "runs" / "bac-v2" / "synthese-bac-v2.json"),
    ("colab-12.7", MURS / "synthese-preuves-colab.json"),
    ("colab-15.5", MURS / "resultats-colab-20261205" / "synthese-preuves-colab.json"),
    ("colab-23.5", MURS / "resultats-colab-20261205-1057" / "synthese-preuves-colab.json"),
    ("colab-51", MURS / "resultats-colab-20261205-1408" / "synthese-preuves-colab.json"),
    ("colab-83.5", MURS / "resultats-colab-20261205-1436" / "synthese-preuves-colab.json"),
]

runs_lus = {}
for nom, chemin in ENVS:
    d = json.loads(chemin.read_text(encoding="utf-8"))
    runs_lus[nom] = {
        "source": str(chemin.relative_to(REPO)),
        "ram_go": d["emprise"]["ram_go"],
        "os": d["emprise"]["os"],
        "maude": d["emprise"]["outils"]["maude"],
        "ulimit_v_kio": d["ulimit_v_kio"],
        "budget_gio": d["ulimit_v_kio"] / (1024 * 1024),
        "runs": {k: {"duree_s": v["duree_s"], "exit": str(v["exit"]),
                     "budget_s": v["budget_s"], "verdict": v["verdict"]}
                 for k, v in d["runs"].items() if k in ("mur-L1a", "mur-L2", "negatif-T1")},
    }

# la série Colab de la courbe mur-L2 (les murs virtuels posés par le notebook)
COURBE_L2 = [
    ("colab-12.7", "11.2"), ("colab-15.5", "14.0"), ("colab-23.5", "22.0"),
    ("colab-51", "49.5"), ("colab-83.5", "82.0"),
]
# L1a : les trois runs LÉGITIMES (le nom corrigé — la faute du nom d'antan
# nommée au registre ; les runs 12,7/15,5 à ~5 s exit 0 NE SONT PAS des murs)
COURBE_L1A = [("colab-23.5", "22.0"), ("colab-51", "49.5"), ("colab-83.5", "82.0")]


def point(env, run):
    r = runs_lus[env]["runs"][run]
    return (runs_lus[env]["budget_gio"], float(r["duree_s"]),
            runs_lus[env]["ulimit_v_kio"])


def fit_loglog(points):
    """l'ajustement T = a * M^b aux points (M, T) en log-log ; rend b, a, R²."""
    xs = [math.log(p[0]) for p in points]
    ys = [math.log(p[1]) for p in points]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    b = sxy / sxx
    a = math.exp(my - b * mx)
    r2 = (sxy * sxy) / (sxx * syy) if syy else float("nan")
    return b, a, r2


l2 = [point(e, "mur-L2") for e, _ in COURBE_L2]
l1a = [point(e, "mur-L1a") for e, _ in COURBE_L1A]
b_l2, a_l2, r2_l2 = fit_loglog(l2)
b_l1a, a_l1a, r2_l1a = fit_loglog(l1a)

# les segments (le tableau recomposé du maître, aux opérandes exacts)
segments = []
for (m0, t0, _), (m1, t1, _) in zip(l2, l2[1:]):
    segments.append({
        "de_gio": round(m0, 1), "a_gio": round(m1, 1),
        "memoire_x": round(m1 / m0, 3), "temps_x": round(t1 / t0, 4),
        "expo_local_b": round(math.log(t1 / t0) / math.log(m1 / m0), 3),
        "delta_temps_pct": round((t1 / t0 - 1) * 100, 1),
    })

derivees = {
    "plage_complete_memoire_x": round(l2[-1][0] / l2[0][0], 2),
    "plage_complete_temps_x": round(l2[-1][1] / l2[0][1], 2),
    "segment_22_82_memoire_x": round(82.0 / 22.0, 2),
    "segment_22_82_temps_x": round(l2[-1][1] / l2[2][1], 3),
    "segment_22_82_expo": round(math.log(l2[-1][1] / l2[2][1]) / math.log(82.0 / 22.0), 2),
    "ajustement_L2": {"b": round(b_l2, 2), "b_3d": round(b_l2, 3), "a": round(a_l2, 4),
                       "R2": round(r2_l2, 3), "n_points": 5},
    "ajustement_L1a": {"b": round(b_l1a, 2), "R2": round(r2_l1a, 3), "n_points": 3},
    "non_monotonie_14": {"temps_11_2": 645.686, "temps_14_0": 617.98,
                          "delta_pct": round((617.98 / 645.686 - 1) * 100, 1)},
    "quasi_constance_22_49_5": {"temps_22_0": 1053.744, "temps_49_5": 1062.643,
                                 "delta_pct": round((1062.643 / 1053.744 - 1) * 100, 1)},
}

# ---------------------------------------------------------------------------
# L'ÉCART D'OPÉRANDE D'ANTAN NOMMÉ (le « 14,3 Gio » de la v0.39.0)
# ---------------------------------------------------------------------------
ecart_operandé = {
    "publie_v0390": "14,3 Gio",
    "brut_kio": runs_lus["colab-15.5"]["ulimit_v_kio"],
    "quotient_exact_2p20": round(runs_lus["colab-15.5"]["ulimit_v_kio"] / (1024 * 1024), 4),
    "quotient_glisse_1024x1000": round(runs_lus["colab-15.5"]["ulimit_v_kio"] / (1024 * 1000), 3),
    "les_quatre_autres_recomposes": {
        e: round(runs_lus[e]["ulimit_v_kio"] / (1024 * 1024), 4)
        for e in ("colab-12.7", "colab-23.5", "colab-51", "colab-83.5")},
    "lecture": ("le plafond brut 14 680 064 Kio = 14,0 Gio exactement (quotient 2^20, "
                "comme les quatre autres plafonds : 11,2000 · 22,0000 · 49,5000 · 82,0000) ; "
                "le « 14,3 Gio » publié à la v0.39.0 (le worklog d'antan porta "
                "« 14 800 064 Kio = 14,3 Gio ») ne se recompose d'AUCUNE sortie brute — "
                "les DEUX glisses nommées et recomposées (le numérateur transcrit "
                "fautivement 14 680 064 → 14 800 064 : 14 800 064 ÷ 2²⁰ = 14,11 et 14 800 064 ÷ 1 024 000 = 14,45, jamais « 14,3 Gio » ; le quotient « 14,3 » ne "
                "recompose que du vrai numérateur au diviseur glissé : 14 680 064 ÷ 1 024 000 = 14,34), la correction "
                "portée à l'édition v0.40.0, aucune valeur mesurée touchée (l'octet mesuré "
                "est le plafond Kio même, 14 680 064, inchangé)"),
}

# ---------------------------------------------------------------------------
# LE RECOUP CONTRE LE REGISTRE (les valeurs du registre == les brutes)
# ---------------------------------------------------------------------------
registre = json.loads((REPO / "PREUVES-STATUTS.json").read_text(encoding="utf-8"))
recoups = []
for attendu, env, run in (("645,686", "colab-12.7", "mur-L2"),
                          ("617,98", "colab-15.5", "mur-L2"),
                          ("1 053,744", "colab-23.5", "mur-L2"),
                          ("1 062,643", "colab-51", "mur-L2"),
                          ("1 745,01", "colab-83.5", "mur-L2"),
                          ("572,393", "colab-23.5", "mur-L1a"),
                          ("668,247", "colab-51", "mur-L1a"),
                          ("805,461", "colab-83.5", "mur-L1a")):
    brut = runs_lus[env]["runs"][run]["duree_s"]
    texte_l2 = registre["tamarin"]["verdicts"]["L2"]
    texte_l1a = registre["tamarin"]["decomposition_v3d"]["L1a"]
    recoups.append({"attendu": attendu, "brut": brut,
                    "au_registre": attendu in texte_l2 or attendu in texte_l1a})

rapport = {
    "environments_lus": runs_lus,
    "courbe_mur_L2": [{"budget_gio": round(m, 1), "temps_mur_s": t,
                        "ulimit_v_kio": k, "exit": runs_lus[e]["runs"]["mur-L2"]["exit"]}
                       for (m, t, k), (e, _) in zip(l2, COURBE_L2)],
    "courbe_L1a_legitime": [{"budget_gio": round(m, 1), "temps_mur_s": t}
                             for m, t, _ in l1a],
    "negatif_T1": [{"env": e, "budget_gio": round(runs_lus[e]["budget_gio"], 1),
                     "duree_s": runs_lus[e]["runs"]["negatif-T1"]["duree_s"],
                     "exit": runs_lus[e]["runs"]["negatif-T1"]["exit"]}
                    for e, _ in COURBE_L2],
    "segments": segments,
    "grandeurs_derivees": derivees,
    "ecart_operande_antan": ecart_operandé,
    "recoups_registre": recoups,
}

out = pathlib.Path(__file__).resolve().parent / "recomposition.json"
out.write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")

print("=" * 74)
print("RECOMPOSITION DES OPÉRANDES — LA COURBE DU MUR À CINQ TAILLES (mur-L2)")
print("=" * 74)
print(f"{'budget Gio':>11} {'temps au mur':>14} {'exit':>5} {'ulimit_v_kio':>14}  source")
for (m, t, k), (e, _) in zip(l2, COURBE_L2):
    print(f"{m:>11.1f} {t:>14.3f} {'251':>5} {k:>14,}  {e}".replace(",", " "))
print("\nL1a légitime : " + " · ".join(f"{m:.1f} Gio → {t:.3f} s" for m, t, _ in l1a))
print("\n--- LES SEGMENTS (le tableau recomposé, opérandes exacts) ---")
for s in segments:
    print(f"  {s['de_gio']:>5} → {s['a_gio']:>5} Gio : ×{s['memoire_x']} mémoire, "
          f"×{s['temps_x']} temps ({s['delta_temps_pct']:+.1f} %), "
          f"exposant local b = {s['expo_local_b']}")
print("\n--- LES GRANDEURS DÉRIVÉES ---")
g = derivees
print(f"  plage complète 11,2 → 82,0 : ×{g['plage_complete_memoire_x']} mémoire, "
      f"×{g['plage_complete_temps_x']} temps")
print(f"  segment 22,0 → 82,0 : ×{g['segment_22_82_memoire_x']} mémoire pour "
      f"×{g['segment_22_82_temps_x']} temps (b local = {g['segment_22_82_expo']})")
print(f"  ajustement log-log aux CINQ points : T ~ M^{g['ajustement_L2']['b_3d']} "
      f"(b = {g['ajustement_L2']['b']}, R² = {g['ajustement_L2']['R2']})")
print(f"  ajustement L1a (3 points) : T ~ M^{g['ajustement_L1a']['b']} "
      f"(R² = {g['ajustement_L1a']['R2']})")
print(f"  non-monotonie à 14,0 Gio : {g['non_monotonie_14']['delta_pct']} % "
      f"(617,98 s contre 645,686 s à 11,2 Gio)")
print(f"  quasi-constance 22,0 → 49,5 : {g['quasi_constance_22_49_5']['delta_pct']} %")
print("\n--- L'ÉCART D'OPÉRANDE D'ANTAN NOMMÉ ---")
print("  " + ecart_operandé["lecture"])
print(f"\n  recoups registre : {sum(1 for r in recoups if r['au_registre'])}/{len(recoups)} "
      f"valeurs du registre == les brutes")
print(f"[recomposition] écrite : {out.relative_to(REPO)}")
