#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sonde_volatils.py — LA SONDE D'ABI CALLER-SAVED (X4, P2, CH-08) : LA RÈGLE
DURE ET L'INVENTAIRE DU PÉRIMÈTRE.

La classe X4 (D38) : « dimensions relues dans des registres volatils après
l'appel : un retour de syscall écrit RFLAGS dans r11 ». Le harnais du
domaine rend ses shims par « rax posé, rip lu, rsp avancé » — les volatils
SURVIVENT au labo ; le terrain les détruit selon la feuille.

LA RÈGLE DURE — la lecture d'un volatile dont la destruction est GARANTIE
PAR SPÉCIFICATION au point d'appel : la famille syscall écrit r11 (le
RFLAGS) et rcx (l'adresse de retour utilisateur) PAR L'ABI MÊME — lire
l'un des deux après un appel de cette famille est le défaut X4 AVANT le
terrain (le m2 d'antan : les dimensions dans r11, le syscall les écrasa).
Le domaine loupe ne vit AUCUN syscall (l'IAT seule) : la règle est armée,
verte par vacuité — elle attrapera la cible qui l'utilisera.

L'INVENTAIRE DU PÉRIMÈTRE — chaque lecture d'un volatile À TRAVERS un
appel dont la feuille PEUT préserver (les feuilles IAT du domaine : la
pièce scellée lit r11 à travers SetScrollInfo et vit — le terrain l'a
prouvé deux fois, la survie dépend de la bénignité de la feuille) : la
sonde la NOMME, la publie, ne la compte PAS comme défaut. L'exposition
nommée est le résultat : la surface X4 de la pièce, site par site.

LA FALSIFICATION (falsifications_sondes.py) : le défaut historique
réintroduit — une dimension relue dans un volatile garanti-écrit après un
appel de la famille syscall simulée au bloc — LA RÈGLE DURE LA NOMME ;
l'inventaire croît du site réintroduit. L'ARTEFACT SCELLÉ INTACT.
"""

import argparse
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.dirname(ICI)
sys.path.insert(0, ICI)
from audit_msx64_v2 import SLOTS, corps_notation, charger_desasm  # noqa: E402

VOLATILS = {"rcx": "rcx", "ecx": "rcx", "cl": "rcx",
            "rdx": "rdx", "edx": "rdx", "dl": "rdx",
            "r8": "r8", "r8d": "r8", "r8b": "r8",
            "r9": "r9", "r9d": "r9", "r9b": "r9",
            "r10": "r10", "r10d": "r10",
            "r11": "r11", "r11d": "r11", "r11b": "r11"}

# les registres DÉTRUITS PAR SPÉCIFICATION selon la famille d'appel
CLOBBER_PAR_FAMILLE = {
    "syscall": {"r11", "rcx"},     # r11 = RFLAGS, rcx = l'adresse de retour
    "IAT": set(),                  # selon la feuille (le périmètre, pas la règle)
}

RE_CALLIAT = re.compile(r"^call\s+qword\s+ptr\s+\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")
RE_CALLDIR = re.compile(r"^call\s+(0x[0-9a-f]+)$")
RE_MOV = re.compile(r"^mov\s+(\S+)\s*,\s*(\S+)$")
RE_MOVZX = re.compile(r"^(movzx|movsx|movsxd)\s+(\S+)\s*,\s*(\S+)$")
RE_LEA = re.compile(r"^lea\s+(\S+)\s*,\s*\[(.+)\]$")
RE_DEUX = re.compile(r"^(add|sub|and|or|xor|imul)\s+(\S+)\s*,\s*(\S+)$")
RE_CMP = re.compile(r"^(cmp|test)\s+(\S+)\s*,\s*(\S+)$")
RE_UN = re.compile(r"^(inc|dec|not|neg)\s+(\S+)$")
RE_PUSH = re.compile(r"^push\s+(\S+)$")
RE_POP = re.compile(r"^pop\s+(\S+)$")
RE_JMP_CIBLE = re.compile(r"^j\w*\s+(0x[0-9a-f]+)$")
RE_SYSCALL = re.compile(r"^(syscall|sysenter|int\s+0x80|sysret)$")


def regs_dans(texte):
    out = set()
    for m in re.finditer(r"\b([ere][a-z]{1,3}\d?[a-z]?|r\d{1,2}[dwb]?)\b", texte):
        reg = m.group(1)
        if reg in VOLATILS or reg in ("rax", "rbx", "rsp", "rbp", "rsi", "rdi",
                                      "r12", "r13", "r14", "r15"):
            out.add(reg)
    return out


def canonique(reg):
    return VOLATILS.get(reg, {"eax": "rax", "ebx": "rbx", "esp": "rsp",
                              "ebp": "rbp", "esi": "rsi", "edi": "rdi"}.get(reg, reg))


def sonder_bloc(nom, piece=None, inventaire=None):
    piece = piece or os.path.join(DEPOT, "loupe", "loupe.exe")
    corps = corps_notation(os.path.join(DEPOT, "loupe", "notation", f"{nom}.asm"))
    desasm = charger_desasm(piece, SLOTS[nom][0], len(corps))
    constats = []

    # LES ENTRÉES DE FONCTION : le début, les cibles d'appel interne, les
    # adresses prises par lea (les callbacks) — à chacune, l'état d'entrée
    # ABI : les arguments rcx/rdx/r8/r9 VIVANTS, r10/r11 détruits
    entrees = {0: "l'entrée du bloc"}
    for addr, taille, mnemo, ops in desasm:
        t = f"{mnemo} {ops}"
        m = RE_CALLDIR.match(t)
        if m:
            entrees.setdefault(int(m.group(1), 16), f"le sous-programme à {m.group(1)}")
        m = re.match(r"^lea\s+r\w+\s*,\s*\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$", t)
        if m:
            disp = int(m.group(2), 0) * (1 if m.group(1) == "+" else -1)
            cible = addr + taille + disp
            entrees.setdefault(cible, f"le callback à {cible:#x}")

    etat = {}           # registre canonique → ("vivant", def_addr) | ("détruit", famille)
    def remise_a_zero():
        return {"rcx": ("vivant", 0), "rdx": ("vivant", 0),
                "r8": ("vivant", 0), "r9": ("vivant", 0),
                "r10": ("détruit", "entrée"), "r11": ("détruit", "entrée")}

    etat = remise_a_zero()
    for addr, taille, mnemo, ops in desasm:
        t = f"{mnemo} {ops}"
        if addr in entrees and addr != desasm[0][0]:
            etat = remise_a_zero()
        if mnemo in ("syscall", "sysenter", "sysret") or t.strip() == "int 0x80":
            for r in CLOBBER_PAR_FAMILLE["syscall"]:
                etat[r] = ("détruit", "syscall")
            continue
        if mnemo == "call":
            if RE_CALLIAT.match(t):
                for r in VOLATILS.values():
                    etat[r] = ("détruit", "IAT")
            elif RE_CALLDIR.match(t):
                for r in VOLATILS.values():
                    etat[r] = ("détruit", "interne")
            continue
        if mnemo == "ExitProcess" or (mnemo == "call" and "0x2c96" in ops):
            break
        if mnemo in ("ret", "jmp") or RE_JMP_CIBLE.match(t):
            continue
        # les lectures et écritures
        lus, ecrits = set(), set()
        m = RE_MOV.match(t)
        if m:
            dst, src = m.group(1), m.group(2)
            ecrits |= regs_dans(dst.split()[0]) if not dst.startswith(("dword", "qword", "word", "byte", "[")) else regs_dans(dst)
            lus |= regs_dans(src)
            lus |= regs_dans(dst)
        m = RE_MOVZX.match(t)
        if m:
            ecrits |= regs_dans(m.group(2).split()[0])
            lus |= regs_dans(m.group(3))
        m = RE_LEA.match(t)
        if m:
            ecrits |= regs_dans(m.group(1).split()[0])
            lus |= regs_dans(m.group(2))
        m = RE_DEUX.match(t)
        if m:
            lus |= regs_dans(m.group(2)) | regs_dans(m.group(3))
            ecrits |= regs_dans(m.group(2).split()[0])
        m = RE_CMP.match(t)
        if m:
            lus |= regs_dans(m.group(2)) | regs_dans(m.group(3))
        m = RE_UN.match(t)
        if m:
            lus |= regs_dans(m.group(2))
            ecrits |= regs_dans(m.group(2).split()[0])
        m = RE_PUSH.match(t)
        if m:
            lus |= regs_dans(m.group(1))
        m = RE_POP.match(t)
        if m:
            ecrits |= regs_dans(m.group(1))

        # LA LECTURE d'un volatile DÉTRUIT
        for reg in lus:
            c = canonique(reg)
            if c in VOLATILS.values() and c in etat:
                st, famille = etat[c]
                if st == "détruit":
                    ecrits_canon = {canonique(e) for e in ecrits}
                    if c in ecrits_canon:
                        continue
                    ligne = (f"[{nom}] 0x{addr:x} : {t} — le volatile {c} lu "
                             f"à travers un appel {famille}")
                    if famille in ("syscall",):
                        constats.append(
                            f"[{nom}] 0x{addr:x} : {t} — LECTURE-VOLATIL-"
                            f"DÉTRUIT-PAR-SPÉCIFICATION ({c} : la famille "
                            f"{famille} l'écrit par l'ABI même — la valeur lue "
                            f"est celle que l'appelé y laissa : la classe X4, "
                            f"D38, le m2 d'antan)")
                    elif inventaire is not None:
                        inventaire.append(ligne)
        # les écritures rémunèrent
        for e in ecrits:
            c = canonique(e)
            if c in VOLATILS.values():
                etat[c] = ("vivant", addr)
    return constats


def sonder(piece=None):
    constats, inventaire = [], []
    for nom in sorted(SLOTS):
        constats.extend(sonder_bloc(nom, piece, inventaire))
    return constats, inventaire


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--piece", default=os.path.join(DEPOT, "loupe", "loupe.exe"))
    ap.add_argument("--inventaire", action="store_true",
                    help="publier l'inventaire du périmètre (la surface X4)")
    args = ap.parse_args()
    constats, inventaire = sonder(args.piece)
    if args.inventaire:
        print("L'INVENTAIRE DU PÉRIMÈTRE X4 (les lectures à travers les feuilles "
              "bénignes — la survie dépend de la feuille, le terrain le prouva) :")
        for l in inventaire:
            print(f"  exposition {l}")
    for c in constats:
        print(f"  DÉFAUT {c}")
    print(f"\nBILAN : {len(constats)} DÉFAUT(s) dur · {len(inventaire)} exposition(s) "
          f"nommée(s) au périmètre")
    return 1 if constats else 0


if __name__ == "__main__":
    sys.exit(main())
