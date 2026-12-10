#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sonde_add.py — la sonde du ROUGE du rejeu : lequel des mutants `add`
diverge-t-il ? Re-confrontation ISOLÉE (oracle neuf) de chaque rangée
mutante `add` du registre de la campagne ; comparaison avec le verdict
d'antan (r[13]) ; si l'isolé diverge aussi → divergence intrinsèque à
l'encodage ; sinon → dépendance à l'ordre (l'état de l'oracle)."""
from __future__ import annotations

import csv
import pathlib
import sys

REPO = pathlib.Path("/home/z/my-project/depot")
LIFT = REPO / "atelier-lifter-hrbdfy6i4"
ICI = REPO / "atelier-w37p3lifter"
sys.path.insert(0, str(ICI))
sys.path.insert(0, str(LIFT))

import soundness_lifter as SL   # noqa

rows = list(csv.reader(open(LIFT / "soundness_registres.csv", encoding="utf-8"),
                       delimiter="\t"))
adds = [r for r in rows[1:] if r[0] == "MUTANT" and r[3] == "add"]
print(f"les rangées mutantes « add » : {len(adds)}")

oracle = SL.Oracle()
intrinsèques = []
for r in adds:
    ins = next(SL.CS.disasm(bytes.fromhex(r[2]), SL.CODE), None)
    assert ins is not None and ins.size == len(bytes.fromhex(r[2]))
    res = SL.confronter(ins, oracle)
    if res[0]:
        intrinsèques.append((r, res[0], res[1]))
        print(f"DIVERGENT ISOLÉ : forme={r[4]!r} octets={r[2]} "
              f"à l'adresse d'antan={r[1]}")
        print(f"   le verdict d'antan (r[13]) : {r[13]!r}")
        print(f"   les divergences neuves : {res[0]}")
        print(f"   les surdéclarations : {res[1]}")
        ld, ed = SL.ensembles_declares(ins)
        print(f"   DECLARÉ : lectures={sorted(ld)} écritures={sorted(ed)} "
              f"memops={[m[0] for m in ed] and 'voir csv'}")
        print(f"   le mnémonique capstone : {ins.mnemonic!r} ; "
              f"forme_normale={r[4]!r}")
print(f"--- {len(intrinsèques)} divergent(s) ISOLÉ(S) sur {len(adds)}")
if not intrinsèques:
    print("AUCUN : la divergence du rejeu est donc DÉPENDANTE DE L'ORDRE "
          "(l'état de l'oracle au moment de la confrontation)")
