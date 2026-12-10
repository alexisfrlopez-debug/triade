#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ANALYSEUR BOOTSTRAP DE LA COURBE DU MUR (le plan PLAN-W36MURSTAT — le
prompt P2 de l'évaluation vague 36, PRÉ-ENREGISTRÉ).

La même source de vérité que la requalification (atelier-w35p1requal/
table_operandes.py : les opérandes LUS des sorties brutes consignées, jamais
retapés). Le présent outil :

  (a) L'AJUSTEMENT LOG-LOG aux points fournis (l'estimation ponctuelle de b
      et R², la même formule que table_operandes.fit_loglog) ;
  (b) L'IC BOOTSTRAP 95 % SUR b — ≥ 10 000 rééchantillonnages des résidus,
      la graine consignée (20261209 par défaut), le rejeu à graine identique
      BIT-IDENTIQUE (l'épreuve du plan §5.2) ;
  (c) LES STATISTIQUES PAR POINT (médiane, min/max, variance inter-runs)
      quand plusieurs runs par taille sont fournis (le format multi-runs du
      plan §2 ; à la seule série d'antan — n=1 par point — les statistiques
      se réduisent à la valeur même, LA RÉSERVE NOMMÉE).

AUCUNE valeur mesurée n'est produite ici : l'outil LIT et DÉRIVE. La série
d'antan (cinq points, n=1 par taille) sert d'ÉPREUVE DE L'OUTIL (le témoin) —
le bootstrap n=1 par point est DÉGÉNÉRÉ (chaque point un unique run : les
paires (x, y) rééchantillonnées), l'IC qui en sort EST le diagnostic du
« faiblement déterminé » : l'évaluateur l'estima à ≈ [0,27 ; 0,88]."""
import argparse
import json
import math
import pathlib
import random
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
sys.path.insert(0, str(REPO / "atelier-w35p1requal"))
import table_operandes as to  # noqa: E402

GRAINE = 20261209
B = 10_000


def ajustement(points):
    return to.fit_loglog(points)


def bootstrap_ic(points, graine=GRAINE, b_reéchant=B):
    """l'IC percentile 95 % sur b — rééchantillonnage des PAIRES (x, y)
    avec remise, n=la série ; la graine consignée AVANT (le plan §3)."""
    rng = random.Random(graine)
    n = len(points)
    bs = []
    for _ in range(b_reéchant):
        tirage = [points[rng.randrange(n)] for _ in range(n)]
        try:
            b, _ = to.fit_loglog(tirage)
        except ZeroDivisionError:
            continue
        if math.isfinite(b):
            bs.append(b)
    bs.sort()
    lo = bs[int(0.025 * len(bs))]
    hi = bs[int(0.975 * len(bs)) - 1]
    return lo, hi, len(bs)


def stats_par_point(runs):
    """les statistiques par point du plan §3 : chaque entrée = la liste des
    runs indépendants à cette taille. n=1 : la valeur seule, la réserve nommée."""
    out = {}
    for gio, serie in runs.items():
        v = sorted(serie)
        n = len(v)
        med = v[n // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2
        var = sum((x - (sum(v) / n)) ** 2 for x in v) / n
        out[gio] = {"n": n, "médiane": round(med, 3), "min": v[0], "max": v[-1],
                    "variance": round(var, 4)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs-json", help="le format multi-runs du plan §2 : "
                    "{gio: [t1, t2, …]} — sinon la série d'antan (n=1, le témoin)")
    ap.add_argument("--graine", type=int, default=GRAINE)
    ap.add_argument("--b", type=int, default=B)
    a = ap.parse_args()

    if a.runs_json:
        runs = json.loads(pathlib.Path(a.runs_json).read_text(encoding="utf-8"))
        points = [(float(g), float(sum(v) / len(v))) for g, v in runs.items()]
        print("[w36murstat] LA SÉRIE MULTI-RUNS — les statistiques par point :")
        for gio, s in sorted(stats_par_point(runs).items(), key=lambda kv: float(kv[0])):
            print(f"   {gio} Gio : n={s['n']} · médiane {s['médiane']} s · "
                  f"[{s['min']} ; {s['max']}] · variance {s['variance']}")
    else:
        points = to.courbe_l2()
        print("[w36murstat] LA SÉRIE D'ANTAN (n=1 par taille — LE TÉMOIN DE L'OUTIL,")
        print("               la réserve nommée : le bootstrap des paires est dégénéré,")
        print("               l'IC large EST le diagnostic « faiblement déterminé »)")
        for gio, s in points:
            print(f"   {gio} Gio → {s} s")

    b, r2 = ajustement(points)
    print(f"\n[w36murstat] l'ajustement log-log : T ~ M^{round(b, 3)} (R² = {round(r2, 3)})")
    lo, hi, nb = bootstrap_ic(points, a.graine, a.b)
    print(f"[w36murstat] l'IC bootstrap 95 % sur b : [{round(lo, 3)} ; {round(hi, 3)}] "
          f"({nb:,} rééchantillonnages, la graine {a.graine})")

    # l'épreuve du plan §5.2 : LE REJEU À GRAINE IDENTIQUE — bit-identique
    lo2, hi2, _ = bootstrap_ic(points, a.graine, a.b)
    ok = (lo, hi) == (lo2, hi2)
    print(f"[w36murstat] le rejeu à graine identique : "
          f"{'BIT-IDENTIQUE ✓' if ok else 'DIVERGE — REFUS'}")
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
