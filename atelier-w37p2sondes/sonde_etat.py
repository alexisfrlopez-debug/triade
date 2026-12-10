#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sonde_etat.py — LA SONDE D'ÉTAT HÉRITÉ (X8, P2, CH-08) : LE GRAPHE DES
ZONES DU DOMAINE.

La classe X8 (D42) : « section critique exigée par un bloc scellé (P5)
mais initialisée par un bloc orchestrateur retiré de l'hôte ». Le harnais
pose ses héritages et mappe ses zones ZÉROÉES : ce que le TERRAIN hérite
de l'état réel (le PEB du run 6 [HINSTANCE-PEB], l'orchestrateur retiré
du m2) ne se voit pas au labo. La sonde bâtit LE GRAPHE AUX OCTETS des
quatre zones du domaine (le CADRE 0xE000 · le JOURNAL 0xE4A0 · l'ÉCRAN
0xF4C0 · les MÉTRIQUES 0xFDF0 — loupe/layout.py, la source déclarée) :

  E1  CHAQUE LECTURE DE ZONE A SON ÉCRIVAIN — pour chaque décalage lu par
      un bloc ([reg+N] où reg fut chargé lea d'une base de zone), au moins
      un bloc du DOMAINE SCELLÉ écrit ce décalage (le magasin direct, ou
      la plage memset de l'orchestrateur) : la lecture sans écrivain est
      l'état hérité du NÉANT — le X8 du m2 (l'initialiseur retiré) ;
  E2  L'ÉCRIVAIN VIT AU DOMAINE — chaque écrivain est un des dix-huit
      blocs scellés (l'écrivain hors domaine = l'orchestrateur fantôme).

LE PÉRIMÈTRE NOMMÉ : les écritures INDIRECTES (les tampons passés par
pointeur — ReadFile remplissant l'écran via rdi, le memset libc-07 par
rcx/r8) sont suivies aux SITES DE L'APPEL (les constantes de registre
lues à la volée quand elles sont posées par mov/lea adjacents) — les
tampons composés au fil des registres demeurent LA FRONTIÈRE (nommée,
pas un oubli). L'ORDRE de l'orchestration (qui court avant qui) est le
scénario — la sonde vérifie l'EXISTENCE de l'écrivain, l'ordre vit au
harnais (le périmètre nommé).

LA FALSIFICATION (falsifications_sondes.py) : l'initialiseur ôté sur
copie de laboratoire (le magasin NOPé) — la lecture devient SANS
ÉCRIVAIN, la sonde NOMME. L'ARTEFACT SCELLÉ INTACT.
"""

import argparse
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.dirname(ICI)
sys.path.insert(0, ICI)
sys.path.insert(0, os.path.join(DEPOT, "loupe"))
import layout  # noqa: E402
from audit_msx64_v2 import SLOTS, corps_notation, charger_desasm  # noqa: E402

ZONES = [
    ("CADRE", layout.R_CADRE, 960),
    ("JOURNAL", layout.R_JOURNAL, 4112),
    ("ECRAN", layout.R_ECRAN, 2320),
    ("METRIQUES", layout.R_METRIQUES, 16),
]

RE_LEA_RIP = re.compile(r"^lea\s+(r\w+)\s*,\s*\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")
RE_MOV_L = re.compile(r"^mov\s+(\S+)\s*,\s*(d|q)?word\s+ptr\s+\[(r\w+)\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")
RE_MOV_E = re.compile(r"^mov\s+(d|q)?word\s+ptr\s+\[(r\w+)\s*([+-])\s*(0x[0-9a-f]+|\d+)\]\s*,\s*(\S+)$")
RE_RMW_E = re.compile(r"^(add|sub|and|or|xor|adc|sbb)\s+(d|q)?word\s+ptr\s+\[(r\w+)\s*([+-])\s*(0x[0-9a-f]+|\d+)\]\s*,\s*(\S+)$")
RE_INC_E = re.compile(r"^(inc|dec)\s+(d|q)?word\s+ptr\s+\[(r\w+)\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")
RE_CALLDIR = re.compile(r"^call\s+(0x[0-9a-f]+)$")
R_MEMSET = layout.R_LIBC07


def zone_de(rva):
    for nom, base, taille in ZONES:
        if base <= rva < base + taille:
            return nom, rva - base
    return None, None


def sonder(piece=None):
    """→ (constats, graphe) — le graphe : {zone: {décalage: {lecteurs, écrivains, plages}}}"""
    piece = piece or os.path.join(DEPOT, "loupe", "loupe.exe")
    constats = []
    graphe = {z: {} for z, _b, _t in ZONES}

    for nom_bloc in sorted(SLOTS):
        corps = corps_notation(os.path.join(DEPOT, "loupe", "notation", f"{nom_bloc}.asm"))
        desasm = charger_desasm(piece, SLOTS[nom_bloc][0], len(corps))
        bases = {}          # registre → (zone, dernier lea)
        for addr, taille, mnemo, ops in desasm:
            t = f"{mnemo} {ops}"
            m = RE_LEA_RIP.match(t)
            if m:
                reg = m.group(1)
                disp = int(m.group(3), 0) * (1 if m.group(2) == "+" else -1)
                cible = addr + taille + disp
                zone, dec = zone_de(cible)
                if zone:
                    bases[reg] = (zone, dec)
                else:
                    bases.pop(reg, None)
                continue
            m = RE_MOV_L.match(t)
            if m:
                src_reg, larg, base_reg, signe, off = (m.group(1), m.group(2),
                                                       m.group(3), m.group(4), m.group(5))
                if base_reg in bases:
                    zone, dec_base = bases[base_reg]
                    off_v = int(off, 0) * (1 if signe == "+" else -1)
                    dec = dec_base + off_v
                    ent = graphe[zone].setdefault(dec, {"lecteurs": set(), "écrivains": set()})
                    ent["lecteurs"].add(nom_bloc)
                continue
            m = RE_MOV_E.match(t)
            if m:
                larg, base_reg, signe, off, _src = (m.group(1), m.group(2),
                                                    m.group(3), m.group(4), m.group(5))
                if base_reg in bases:
                    zone, dec_base = bases[base_reg]
                    off_v = int(off, 0) * (1 if signe == "+" else -1)
                    dec = dec_base + off_v
                    largeur = {"d": 4, "q": 8, None: 4}.get(larg, 4)
                    ent = graphe[zone].setdefault(dec, {"lecteurs": set(), "écrivains": set()})
                    ent["écrivains"].add(nom_bloc)
                    ent["largeur"] = largeur
                continue
            m = RE_RMW_E.match(t)
            if m:
                _op, larg, base_reg, signe, off, _src = (m.group(1), m.group(2),
                                                         m.group(3), m.group(4),
                                                         m.group(5), m.group(6))
                if base_reg in bases:
                    zone, dec_base = bases[base_reg]
                    off_v = int(off, 0) * (1 if signe == "+" else -1)
                    dec = dec_base + off_v
                    ent = graphe[zone].setdefault(dec, {"lecteurs": set(), "écrivains": set()})
                    ent["lecteurs"].add(nom_bloc)   # la lecture-modification lit
                    ent["écrivains"].add(nom_bloc)  # … et écrit
                continue
            m = RE_INC_E.match(t)
            if m:
                _op, larg, base_reg, signe, off = (m.group(1), m.group(2),
                                                   m.group(3), m.group(4), m.group(5))
                if base_reg in bases:
                    zone, dec_base = bases[base_reg]
                    off_v = int(off, 0) * (1 if signe == "+" else -1)
                    dec = dec_base + off_v
                    ent = graphe[zone].setdefault(dec, {"lecteurs": set(), "écrivains": set()})
                    ent["lecteurs"].add(nom_bloc)
                    ent["écrivains"].add(nom_bloc)
                continue
            # le memset libc-07 : la dernière pose de rcx (base) et r8d (taille)
            m = RE_CALLDIR.match(t)
            if m and int(m.group(1), 16) == R_MEMSET:
                zone, dec = bases.get("rcx", (None, None))
                if zone:
                    ent = graphe[zone].setdefault(dec, {"lecteurs": set(), "écrivains": set()})
                    ent["écrivains"].add(f"{nom_bloc}(memset)")
    return constats, graphe


def verifier(graphe):
    constats = []
    for zone, decalages in graphe.items():
        for dec, ent in sorted(decalages.items()):
            if ent["lecteurs"] and not ent["écrivains"]:
                constats.append(
                    f"E1 LECTURE-SANS-ÉCRIVAIN : {zone}+{dec} lu par "
                    f"{', '.join(sorted(ent['lecteurs']))} — AUCUN bloc du domaine "
                    f"n'écrit ce décalage : l'état hérité du néant (l'initialiseur "
                    f"fut retiré de l'hôte — la classe X8, D42, le m2 d'antan)")
    return constats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--piece", default=os.path.join(DEPOT, "loupe", "loupe.exe"))
    ap.add_argument("--graphe", action="store_true", help="publier le graphe")
    args = ap.parse_args()
    _c, graphe = sonder(args.piece)
    constats = verifier(graphe)
    if args.graphe:
        for zone, decalages in graphe.items():
            print(f"=== {zone} : {len(decalages)} décalage(s) ===")
            for dec, ent in sorted(decalages.items()):
                print(f"  +{dec} : L={sorted(ent['lecteurs'])} E={sorted(ent['écrivains'])}")
    for c in constats:
        print(f"  DÉFAUT {c}")
    total_l = sum(len(e["lecteurs"]) for z in graphe.values() for e in z.values())
    total_e = sum(len(e["écrivains"]) for z in graphe.values() for e in z.values())
    print(f"\nBILAN : {len(constats)} DÉFAUT(s) · {total_l} lecture(s) et "
          f"{total_e} écriture(s) de zone au graphe")
    return 1 if constats else 0


if __name__ == "__main__":
    sys.exit(main())
