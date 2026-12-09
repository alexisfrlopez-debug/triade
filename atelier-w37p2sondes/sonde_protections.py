#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sonde_protections.py — LA SONDE DE PROTECTIONS MÉMOIRE (X5, P2, CH-08).

La classe X5 (D39) : « phase de patch PAGE_READWRITE sans bit execute : DEP
permanent x64, le fetch suivant faute ». Le harnais mappe ses zones RWX
(mem_map sans permissions — Unicorn autorise tout) : les protections
réelles de l'image sont INVISIBLES à l'émulation. Le run 2 les vécut aussi
sous l'angle de l'enveloppe (« page hole 0x3000-0x4000 + massive BSS
outside the proven envelope » — le chargeur réel mappe aux tailles
DÉCLARÉES, les trous deviennent des pages inaccessibles). La sonde vérifie
AUX OCTETS :

  P1  W^X — AUCUNE section à la fois EXEC et WRITE (le DEP permanent x64 :
      le bit execute n'est jamais posé sur une page inscriptible) ;
  P2  LE FETCH DANS L'EXÉCUTABLE — chaque adresse d'instruction des blocs
      vit dans une section EXEC (un fetch hors EXEC = 0xC0000005 au premier
      passage — la mort du run 9 nommée par le journal d'événements) ;
  P3  L'ÉCRITURE DANS L'INSCRIPTIBLE — chaque référence de données en
      ÉCRITURE (les magasins rip-relatifs des notations) vise une section
      WRITE (les lectures : n'importe quelle section mappée) ;
  P4  L'ENVELOPPE — chaque référence de données vit DANS une section
      déclarée ([VA, VA + VirtualSize)) : la référence au-delà de la taille
      virtuelle (le BSS hors enveloppe du run 2) ou dans un trou de page
      fauttera au terrain, jamais au labo.

LA FALSIFICATION (falsifications_sondes.py) : sur COPIE DE LABORATOIRE — le
bit EXEC posé sur .data (la violation W^X), une référence pointée au-delà
de l'enveloppe — la sonde doit NOMMER. L'ARTEFACT SCELLÉ INTACT.
"""

import argparse
import os
import re
import struct
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.dirname(ICI)
sys.path.insert(0, ICI)
from audit_msx64_v2 import SLOTS, corps_notation, charger_desasm  # noqa: E402

SECTION_EXEC = 0x20000000
SECTION_WRITE = 0x80000000
SECTION_READ = 0x40000000

RE_LEA_RIP = re.compile(r"^lea\s+(r\w+)\s*,\s*\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")
RE_MOVM_RIP = re.compile(
    r"^mov\s+(d|q|b)?word\s+ptr\s+\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]"
    r"(,\s*(.+))?$", re.I)


def sections_de(pe):
    out = []
    for s in pe.sections:
        out.append({
            "nom": s.Name.decode(errors="replace").rstrip("\x00"),
            "va": s.VirtualAddress,
            "taille": max(s.Misc_VirtualSize, s.SizeOfRawData),
            "exec": bool(s.Characteristics & SECTION_EXEC),
            "write": bool(s.Characteristics & SECTION_WRITE),
        })
    return out


def dans_section(sections, rva, exec_=False, write=False):
    for s in sections:
        if s["va"] <= rva < s["va"] + s["taille"]:
            if exec_ and not s["exec"]:
                return ("HORS-EXEC", s)
            if write and not s["write"]:
                return ("HORS-WRITE", s)
            return ("OK", s)
    return ("HORS-SECTIONS", None)


def references_donnees(piece=None):
    """→ [(bloc, addr, rva_cible, écriture: bool)] — les références
    rip-relatives des dix-huit blocs (la pièce scellée, lecture seule)."""
    piece = piece or os.path.join(DEPOT, "loupe", "loupe.exe")
    refs = []
    for nom in sorted(SLOTS):
        corps = corps_notation(os.path.join(DEPOT, "loupe", "notation", f"{nom}.asm"))
        desasm = charger_desasm(piece, SLOTS[nom][0], len(corps))
        for addr, taille, mnemo, ops in desasm:
            t = f"{mnemo} {ops}"
            m = RE_LEA_RIP.match(t)
            if m:
                disp = int(m.group(3), 0) * (1 if m.group(2) == "+" else -1)
                refs.append((nom, addr, addr + taille + disp, False))
                continue
            m = RE_MOVM_RIP.match(t)
            if m and m.group(5) is not None:   # il y a une source : un MAGASIN
                disp = int(m.group(3), 0) * (1 if m.group(2) == "+" else -1)
                refs.append((nom, addr, addr + taille + disp, True))
            elif m:
                disp = int(m.group(3), 0) * (1 if m.group(2) == "+" else -1)
                refs.append((nom, addr, addr + taille + disp, False))
    return refs


def sonder(piece=None, refs=None):
    import pefile
    piece = piece or os.path.join(DEPOT, "loupe", "loupe.exe")
    pe = pefile.PE(piece)
    sections = sections_de(pe)
    constats, notes = [], []
    refs = refs if refs is not None else references_donnees(piece)

    # P1 : W^X
    for s in sections:
        if s["exec"] and s["write"]:
            constats.append(f"P1 W^X-VIOLÉ : la section {s['nom']} porte EXEC et "
                            f"WRITE — le DEP permanent x64 faute au premier fetch "
                            f"d'une page inscriptible (la classe X5, D39)")
    if not any(s["exec"] and s["write"] for s in sections):
        notes.append("P1 VERT : aucune section EXEC+WRITE (le W^X tenu sur "
                     + ", ".join(s["nom"] for s in sections) + ")")

    # P2 : le fetch dans l'exécutable
    for nom in sorted(SLOTS):
        va = SLOTS[nom][0]
        etat, s = dans_section(sections, va, exec_=True)
        if etat != "OK":
            constats.append(f"P2 FETCH-HORS-EXEC : le bloc {nom} à {va:#x} vit "
                            f"{'hors sections' if etat == 'HORS-SECTIONS' else 'dans ' + s['nom'] + ' sans EXEC'} "
                            f"— 0xC0000005 au premier passage terrain")
    fetch_ok = sum(1 for nom in SLOTS
                   if dans_section(sections, SLOTS[nom][0], exec_=True)[0] == "OK")
    notes.append(f"P2 {fetch_ok}/{len(SLOTS)} bloc(s) dans une section EXEC")

    # P3/P4 : les références de données
    n_ok = 0
    for nom, addr, rva, ecriture in refs:
        etat, s = dans_section(sections, rva)
        if etat == "HORS-SECTIONS":
            constats.append(f"P4 RÉFÉRENCE-HORS-ENVELOPPE : {nom} à {addr:#x} vise "
                            f"{rva:#x} — HORS de toute section déclarée (le trou de "
                            f"page / le BSS hors enveloppe du run 2 : la page "
                            f"inaccessible au terrain, invisible au labo)")
            continue
        if ecriture and not s["write"]:
            constats.append(f"P3 ÉCRITURE-HORS-WRITE : {nom} à {addr:#x} écrit à "
                            f"{rva:#x} dans {s['nom']} sans bit WRITE — l'écriture "
                            f"fautera au terrain")
            continue
        n_ok += 1
    notes.append(f"P3/P4 {n_ok}/{len(refs)} référence(s) de données dans "
                 f"l'enveloppe et la permission juste")

    return constats, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--piece", default=os.path.join(DEPOT, "loupe", "loupe.exe"))
    args = ap.parse_args()
    constats, notes = sonder(args.piece)
    for n in notes:
        print(f"  {n}")
    for c in constats:
        print(f"  DÉFAUT {c}")
    print(f"\nBILAN : {len(constats)} DÉFAUT(s)")
    return 1 if constats else 0


if __name__ == "__main__":
    sys.exit(main())
