#!/usr/bin/env python3
"""DIAGNOSTIC 2 — la carte des SORTIES de loupe.exe (la pièce lue, jamais touchée).

Le terrain (le maître, 10/12/2026) : le moteur meurt code 0, sans fenêtre visible.
L'asm de loupe-09 (WinMain) ne connaît que DEUX sorties par ExitProcess :
0x5d79 (xor ecx,ecx — APRÈS la boucle) et 0x5da0 (mov ecx,1 — la vitrine
impossible E1/E2). Le présent RECOUPE au désassemblage du binaire même :

  1. TOUT call [rip] visant le slot ExitProcess (0x3110) — et l'argument posé
     dans ecx juste avant (xor ecx,ecx = 0 ; mov ecx,1 = 1) ;
  2. TOUT appel direct (E8 rel32) à la boucle win-03 (0x15c0) — ses appelants ;
  3. le désassemblage effectif de WinMain (0x5c00..0x5d80) et de la boucle
     (0x15c0..0x1640) — les octets font foi contre la notation ;
  4. le prologue de loupe-01 (0x4080) — la session, ses refus.
Sortie : le tableau des sorties — où vit la mort code 0.
"""
import struct

import capstone

CHEMIN = "/home/z/my-project/bac/atelier-terrainp4-0clic-v101/kit-terrainp4-v101/loupe.exe"
data = open(CHEMIN, "rb").read()

e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
coff = e_lfanew + 4
machine, nsec, _t, _p, _n, szopt = struct.unpack_from("<HHIIIH", data, coff)
opt = coff + 20
secs = opt + szopt
SECTIONS = {}
for i in range(nsec):
    off = secs + 40 * i
    nom = data[off:off + 8].rstrip(b"\0").decode()
    vsz, va, rsz, rptr = struct.unpack_from("<IIII", data, off + 8)
    SECTIONS[nom] = (va, vsz, rptr, rsz)

SLOT_EXITPROCESS = 0x3110
BOUCLE = 0x15c0

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)
md.detail = True


def off_depuis_rva(rva):
    for va, vsz, rptr, rsz in SECTIONS.values():
        if va <= rva < va + max(vsz, rsz):
            return rptr + (rva - va)
    return None


def desassemble(rva_debut, rva_fin):
    """Liste d'instructions (rva, taille, mnémonique, op_str) sur une plage RVA."""
    o1 = off_depuis_rva(rva_debut)
    o2 = off_depuis_rva(rva_fin)
    out = []
    for ins in md.disasm(data[o1:o2], rva_debut):
        out.append((ins.address, ins.size, ins.mnemonic, ins.op_str))
    return out


# --- 1. les sites appelant ExitProcess ----------------------------------------
print("=" * 78)
print("1. TOUT LES APPELS à ExitProcess (slot 0x3110) — l'argument dans ecx :")
sites_sortie = []
for nom_sec in (".text", ".text2"):
    va, vsz, rptr, rsz = SECTIONS[nom_sec]
    codes = desassemble(va, va + vsz)
    # index par rva pour regarder en arrière
    contexte = {ins[0]: i for i, ins in enumerate(codes)}
    for i, (rva, taille, mn, ops) in enumerate(codes):
        cible = None
        if mn == "call" and ops.startswith("qword ptr [rip"):
            try:
                disp = int(ops.split("rip")[1].split("]")[0].strip().replace(" ", ""), 16)
            except ValueError:
                continue
            slot = rva + taille + disp
            if slot == SLOT_EXITPROCESS:
                cible = "ExitProcess"
        if cible:
            # les six instructions précédentes : l'argument posé dans ecx
            avant = codes[max(0, i - 6):i]
            arg = "?"
            for rva_a, _t_a, mn_a, ops_a in reversed(avant):
                if mn_a == "xor" and ops_a in ("ecx, ecx",):
                    arg = "0 (xor ecx,ecx)"
                    break
                if mn_a == "mov" and ops_a.startswith("ecx, "):
                    arg = ops_a
                    break
                if mn_a in ("pop", "ret", "jmp", "call") :
                    break
            sites_sortie.append((rva, arg))
            print(f"  @ {rva:#06x} : ExitProcess(ecx <- {arg})")
            for rva_a, _t_a, mn_a, ops_a in avant:
                print(f"      {rva_a:#06x}: {mn_a:8} {ops_a}")

if not sites_sortie:
    print("  (aucun)")

# --- 2. les appelants de la boucle win-03 --------------------------------------
print("=" * 78)
print(f"2. TOUT LES APPELS DIRECTS à la boucle win-03 ({BOUCLE:#x}) :")
appelants = []
for nom_sec in (".text", ".text2"):
    va, vsz, rptr, rsz = SECTIONS[nom_sec]
    o1, o2 = off_depuis_rva(va), off_depuis_rva(va + vsz)
    for i in range(o1, o2 - 5):
        if data[i] == 0xE8:
            rva_site = None
            for vaa, vsza, rptra, rsza in SECTIONS.values():
                if rptra <= i < rptra + rsza:
                    rva_site = vaa + (i - rptra)
            if rva_site is None:
                continue
            rel = struct.unpack_from("<i", data, i + 1)[0]
            if rva_site + 5 + rel == BOUCLE:
                appelants.append(rva_site)
                print(f"  @ {rva_site:#06x} : call {BOUCLE:#x}")
if not appelants:
    print("  (aucun)")

# --- 3. WinMain et la boucle, les octets font foi -------------------------------
print("=" * 78)
print("3. LA BOUCLE win-03 DÉSASSEMBLÉE (0x15c0..0x1640) :")
for rva, t, mn, ops in desassemble(0x15c0, 0x1640):
    print(f"  {rva:#06x}: {mn:8} {ops}")

print("=" * 78)
print("4. LA SORTIE DE WinMain (0x5d40..0x5db0) :")
for rva, t, mn, ops in desassemble(0x5d40, 0x5db0):
    print(f"  {rva:#06x}: {mn:8} {ops}")

print("=" * 78)
print("5. LE PROLOGUE DE loupe-01 (0x4080..0x4100) — la session :")
for rva, t, mn, ops in desassemble(0x4080, 0x4100):
    print(f"  {rva:#06x}: {mn:8} {ops}")
