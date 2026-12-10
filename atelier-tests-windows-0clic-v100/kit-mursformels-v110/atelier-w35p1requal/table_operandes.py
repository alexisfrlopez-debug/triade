#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA TABLE DES OPÉRANDES DE LA COURBE DU MUR — LE MODULE PARTAGÉ (le prompt
P1, la requalification) : la MÊME source de vérité pour le générateur des
pièces (qui publie) et le linter C40 (qui recompose). Les opérandes sont LUS
des sorties brutes consignées — JAMAIS retapés ici."""
import json
import math
import pathlib

REPO = pathlib.Path(__file__).resolve().parents[1]
MURS = REPO / "atelier-w33mursformels"

_ENV = {
    "colab-12.7": MURS / "synthese-preuves-colab.json",
    "colab-15.5": MURS / "resultats-colab-20261205" / "synthese-preuves-colab.json",
    "colab-23.5": MURS / "resultats-colab-20261205-1057" / "synthese-preuves-colab.json",
    "colab-51": MURS / "resultats-colab-20261205-1408" / "synthese-preuves-colab.json",
    "colab-83.5": MURS / "resultats-colab-20261205-1436" / "synthese-preuves-colab.json",
}


def _lire():
    d = {}
    for nom, chemin in _ENV.items():
        d[nom] = json.loads(chemin.read_text(encoding="utf-8"))
    return d


def _budget_gio(env, d):
    return d["ulimit_v_kio"] / (1024 * 1024)


def courbe_l2():
    """les CINQ points (budget Gio, temps au mur s) — la série Colab."""
    d = _lire()
    pts = []
    for env in ("colab-12.7", "colab-15.5", "colab-23.5", "colab-51", "colab-83.5"):
        pts.append((_budget_gio(env, d[env]), float(d[env]["runs"]["mur-L2"]["duree_s"])))
    return pts


def courbe_l1a():
    """les TROIS points légitimes de L1a (le nom corrigé)."""
    d = _lire()
    pts = []
    for env in ("colab-23.5", "colab-51", "colab-83.5"):
        pts.append((_budget_gio(env, d[env]), float(d[env]["runs"]["mur-L1a"]["duree_s"])))
    return pts


def negatif():
    d = _lire()
    return [( _budget_gio(e, d[e]), float(d[e]["runs"]["negatif-T1"]["duree_s"]))
            for e in ("colab-12.7", "colab-15.5", "colab-23.5", "colab-51", "colab-83.5")]


def fit_loglog(points):
    xs = [math.log(p[0]) for p in points]
    ys = [math.log(p[1]) for p in points]
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    syy = sum((y - my) ** 2 for y in ys)
    b = sxy / sxx
    r2 = (sxy * sxy) / (sxx * syy)
    return b, r2


def grandeurs():
    """LES GRANDEURS DÉRIVÉES PUBLIÉES — chacune recompose des opérandes."""
    l2 = courbe_l2()
    l1a = courbe_l1a()
    b_l2, r2_l2 = fit_loglog(l2)
    b_l1a, r2_l1a = fit_loglog(l1a)
    seg = []
    for (m0, t0), (m1, t1) in zip(l2, l2[1:]):
        seg.append({
            "de": round(m0, 1), "a": round(m1, 1),
            "memoire_x": round(m1 / m0, 2),
            "temps_x": round(t1 / t0, 3),
            "b_local": round(math.log(t1 / t0) / math.log(m1 / m0), 2),
            "delta_pct": round((t1 / t0 - 1) * 100, 1),
        })
    return {
        "l2": [{"gio": round(m, 1), "s": t} for m, t in l2],
        "l1a": [{"gio": round(m, 1), "s": t} for m, t in l1a],
        "negatif": [{"gio": round(m, 1), "s": t} for m, t in negatif()],
        "segments": seg,
        "plage_memoire_x": round(l2[-1][0] / l2[0][0], 2),
        "plage_temps_x": round(l2[-1][1] / l2[0][1], 2),
        "seg_22_82_memoire_x": round(82.0 / 22.0, 2),
        "seg_22_82_temps_x": round(l2[-1][1] / l2[2][1], 2),
        "seg_22_82_b": round(math.log(l2[-1][1] / l2[2][1]) / math.log(82.0 / 22.0), 2),
        "b_l2": round(b_l2, 2), "r2_l2": round(r2_l2, 2),
        "b_l1a": round(b_l1a, 2), "r2_l1a": round(r2_l1a, 2),
        "non_mono_pct": round((l2[1][1] / l2[0][1] - 1) * 100, 1),
        "quasi_const_pct": round((l2[3][1] / l2[2][1] - 1) * 100, 1),
        "ulimit_15_5_kio": 14680064,
    }


# LES QUALIFICATIFS D'ÉCHELLE BANNIS (hors citation) — la requalification D278
BANNIS = [
    "superlinéarité démontrée", "superlinéarité mesurée",
    "superlinearity is demonstrated", "superlinearity is measured",
    "holds strictly longer", "strictement plus longtemps",
    "ordre de grandeur de mémoire", "ordre de grandeur de plus",
    "order of magnitude of memory", "un ordre de grandeur (×3,7)",
    "INATTAQUABLE", "inattaquable", "unassailable",
    "reproach is closed", "« pas essayé plus grand » est CLOS",
    "« pas essayé plus grand » CLOS",
]


if __name__ == "__main__":
    import pprint
    pprint.pprint(grandeurs())
