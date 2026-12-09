#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""collecte_slots.py — collecte les slots IAT APPELÉS par les dix-huit blocs
(l'entrée C4 de la sonde chargeur : FirstThunk = les slots appelés, D35).

Marche la pièce scellée (lecture seule) au slot de chaque bloc, résout chaque
« call qword ptr [rip ± d] » à son slot IAT, écrit l'ensemble à
slots-appels.json.
"""

import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from audit_msx64_v2 import SLOTS, corps_notation, charger_desasm  # noqa: E402

DEPOT = os.path.dirname(ICI)
RE_CALLIAT = re.compile(r"^call\s+qword\s+ptr\s+\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")


def collecter(piece=None):
    piece = piece or os.path.join(DEPOT, "loupe", "loupe.exe")
    slots = set()
    detail = {}
    for nom in sorted(SLOTS):
        corps = corps_notation(os.path.join(DEPOT, "loupe", "notation", f"{nom}.asm"))
        desasm = charger_desasm(piece, SLOTS[nom][0], len(corps))
        for addr, taille, mnemo, ops in desasm:
            m = RE_CALLIAT.match(f"{mnemo} {ops}")
            if m:
                disp = int(m.group(2), 0) * (1 if m.group(1) == "+" else -1)
                slot = addr + taille + disp
                slots.add(slot)
                detail.setdefault(slot, []).append(f"{nom}@{addr:#x}")
    return sorted(slots), detail


if __name__ == "__main__":
    slots, detail = collecter()
    out = os.path.join(ICI, "slots-appels.json")
    json.dump(slots, open(out, "w"))
    json.dump({hex(k): v for k, v in detail.items()},
              open(os.path.join(ICI, "slots-appels-detail.json"), "w"), indent=1)
    print(f"{len(slots)} slot(s) IAT appelé(s) par les 18 blocs → {out}")
    for s in slots:
        print(f"  {s:#x} : {len(detail[s])} appel(s)")
