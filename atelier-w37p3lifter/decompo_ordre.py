#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""decompo_ordre.py — LE SENS DE LA COMBINAISON (la caractérisation) : la
poison fut décomposée en {2933 mov fs, [rbx] ; 5470 mov cs, [rcx-0x5b2]} —
l'ORDRE du rejeu compte-t-il, et la DOUBLE écriture d'un MÊME sélecteur ?

Les cinq tests (chacun sur oracle NEUF, la cible confrontée à la fin) :
  canonique   [2933, 5470]  — l'ordre du CSV (la poison prouvée, contrôle) ;
  inversé     [5470, 2933]  — l'ordre contraire ;
  double FS   [2933, 2933]  — le même sélecteur deux fois ;
  double CS   [5470, 5470]  — l'autre sélecteur deux fois ;
  ré-écrit    [2933, 5470, 2933] — FS, CS, puis FS à nouveau.

Le journal : decompo-log.txt (append)."""
from __future__ import annotations

import csv
import pathlib
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

REPO = pathlib.Path("/home/z/my-project/depot")
LIFT = REPO / "atelier-lifter-hrbdfy6i4"
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(LIFT))

import adaptateur as AD          # noqa
import soundness_lifter as SL    # noqa
from adaptateur import Refus     # noqa

LOG = open(ICI / "decompo-log.txt", "a", encoding="utf-8")


def log(*a):
    ligne = " ".join(str(x) for x in a)
    print(ligne, flush=True)
    LOG.write(ligne + "\n")
    LOG.flush()


def horodatage():
    return datetime.now(ZoneInfo('Europe/Paris')).strftime('%d/%m/%Y %H:%M:%S')


rows = list(csv.reader(open(LIFT / "soundness_registres.csv", encoding="utf-8"),
                       delimiter="\t"))
seq = [r for r in rows[1:]]
CIBLE = 6051

ad = AD.Adaptateur(registre="/tmp/decompo-registre.jsonl")


def charger(r2):
    return AD.Adaptateur.charger_octets(ad, f"rejeu:{r2[0]}@{r2[1]}",
                                        bytes.fromhex(r2[2]))


TESTS = [
    ("le canonique [2933, 5470] — l'ordre du CSV", [2933, 5470]),
    ("l'inversé [5470, 2933]", [5470, 2933]),
    ("le double FS [2933, 2933]", [2933, 2933]),
    ("le double CS [5470, 5470]", [5470, 5470]),
    ("le ré-écrit [2933, 5470, 2933] — FS, CS, FS", [2933, 5470, 2933]),
]

log("=" * 72)
log(f"LE SENS DE LA COMBINAISON — les cinq tests d'ordre — {horodatage()}")
for nom, indices in TESTS:
    o = SL.Oracle()
    rejouees = 0
    for i in indices:
        try:
            m = charger(seq[i])
        except Refus:
            continue
        AD.Adaptateur.confronter_modele(ad, m, o)
        rejouees += 1
    res = SL.confronter(next(SL.CS.disasm(bytes.fromhex(seq[CIBLE][2]), SL.CODE)), o)
    log(f"    {nom} : {'REPRODUIT' if res[0] else 'propre'} "
        f"({len(res[0])} div., {rejouees} rejouée(s))")
log(f"— fin des tests d'ordre — {horodatage()}")
