#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bissect_resume.py — LA REPRISE de la bissection (le script père fut tué
par le bac au milieu de la dichotomie, sans traceback) :
  usage : bissect_resume.py <lo> <hi> <idx_cible>
  <lo> point VRAI (la fenêtre [lo, idx) reproduit), <hi> point FAUX —
  la dichotomie continue, puis le test SEUL de la rangée candidate."""
from __future__ import annotations

import csv
import pathlib
import sys
import time

REPO = pathlib.Path("/home/z/my-project/depot")
LIFT = REPO / "atelier-lifter-hrbdfy6i4"
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(LIFT))

import adaptateur as AD     # noqa
import soundness_lifter as SL   # noqa
from adaptateur import Refus    # noqa

lo, hi, idx = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
rows = list(csv.reader(open(LIFT / "soundness_registres.csv", encoding="utf-8"),
                       delimiter="\t"))
seq = [r for r in rows[1:]]
r = seq[idx]                    # la rangée cible — add edx, eax (01c2)

LOG = open(ICI / "bissect-log.txt", "a", encoding="utf-8")


def log(*a):
    ligne = " ".join(str(x) for x in a)
    print(ligne, flush=True)
    LOG.write(ligne + "\n")
    LOG.flush()


def charger(r2):
    return AD.Adaptateur.charger_octets(ad, f"rejeu:{r2[0]}@{r2[1]}",
                                        bytes.fromhex(r2[2]))


ad = AD.Adaptateur(registre="/tmp/bissect-registre.jsonl")


def fenetre_reproduit(a, b, cible_r):
    """Rejoue seq[a:b] sur un oracle neuf, puis confronte la cible —
    TOUTE divergence compte."""
    o = SL.Oracle()
    for r2 in seq[a:b]:
        try:
            m = charger(r2)
        except Refus:
            continue
        ad.confronter_modele(m, o)
    res = SL.confronter(next(SL.CS.disasm(bytes.fromhex(cible_r[2]), SL.CODE)), o)
    return bool(res[0])


log(f"(C-SUITE) reprise : lo={lo} (VRAI), hi={hi} (FAUX), cible idx={idx}")
while hi - lo > 1:
    mid = (lo + hi) // 2
    t1 = time.time()
    rep = fenetre_reproduit(mid, idx, r)
    log(f"    dichotomie [{mid}, {idx}) — {time.time() - t1:.1f} s — "
        f"{'REPRODUIT' if rep else 'propre'}")
    if rep:
        lo = mid
    else:
        hi = mid
    log(f"        → lo={lo}, hi={hi}")

p = seq[lo]
solo = fenetre_reproduit(lo, lo + 1, r)
log(f"    la rangée {lo} est NÉCESSAIRE ([{lo}, {idx}) reproduit, "
    f"[{lo + 1}, {idx}) propre) ; SEULE elle "
    f"{'REPRODUIT' if solo else 'NE REPRODUIT PAS'} la divergence")
if solo:
    log(f"    LA RANGÉE EMPOISONNEUSE (nécessaire ET suffisante) : index {lo}")
else:
    log(f"    la poison exige une COMBINAISON — les rangées [{lo}, {idx}) :")
    for r2 in seq[lo:idx]:
        log(f"        {r2[0]} {r2[1]} {r2[2]} {r2[3]} {r2[4]}")
log(f"    LA RANGÉE candidate : bloc={p[0]!r} adresse={p[1]!r} octets={p[2]!r}")
log(f"        mnémonique={p[3]!r} forme={p[4]!r}")
log(f"        lectures déclarées={p[5]!r} ; écritures déclarées={p[7]!r} ; "
    f"mem_R={p[9]!r} mem_W={p[10]!r} ; essais={p[12]!r}")
log(f"        divergences d'antan={p[13]!r} ; surdéclarations={p[14]!r}")
LOG.close()
