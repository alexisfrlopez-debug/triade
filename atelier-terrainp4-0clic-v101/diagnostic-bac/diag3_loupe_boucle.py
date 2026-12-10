#!/usr/bin/env python3
"""DIAGNOSTIC 3 — QUI peut faire sortir la boucle ? (la chaîne Destroy→PostQuit).

Le terrain : le moteur mourut code 0 — la SEULE sortie-0 (0x5d79) exige que
GetMessageW rende <= 0 : un WM_QUIT dans la file. PostQuitMessage (slot 0x31c8)
n'est appelé que... par QUI ? Et DestroyWindow (0x31c0) : la destruction
enchaîne WM_DESTROY → loupe-18 → PostQuitMessage → WM_QUIT → exit 0 — LA MORT
MUETTE ET PROPRE exactement observée au terrain.

Le présent recense, au désassemblage du binaire :
  1. TOUT appel [rip] aux slots DestroyWindow (0x31c0) et PostQuitMessage
     (0x31c8), avec le bloc d'appartenance ;
  2. le corps DÉSASSEMBLÉ de loupe-18 (0x6740 — quitter), loupe-11 (0x5180 —
     défilement : WM_SIZE/WM_VSCROLL/WM_MOUSEWHEEL) et loupe-10 (0x4b00 —
     peinture) : les branches qui mènent à la destruction ;
  3. la table des blocs (les bornes) pour situer chaque appelant.
La pièce demeure INTACTE — lecture seule.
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

md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64)


def off_depuis_rva(rva):
    for va, vsz, rptr, rsz in SECTIONS.values():
        if va <= rva < va + max(vsz, rsz):
            return rptr + (rva - va)
    return None


# les blocs du domaine (les adresses scellées — la notation de loupe-09)
BLOCS = [
    (0x13c0, 0x1440, "libc-07-memset"),
    (0x15c0, 0x1640, "win-03-boucle"),
    (0x4040, 0x4080, "loupe-00-aide (le trancheur de ligne de commande)"),
    (0x4080, 0x4400, "loupe-01-ouvrir"),
    (0x4400, 0x47c0, "loupe-02-lire"),
    (0x47c0, 0x4b00, "loupe-03-fermer"),
    (0x4b00, 0x5180, "loupe-10-peinture"),
    (0x5180, 0x5400, "loupe-11-defilement"),
    (0x5400, 0x5800, "loupe-12-aller"),
    (0x5800, 0x5c00, "loupe-13-recherche"),
    (0x5c00, 0x6080, "loupe-09-ecran (WinMain+WndProc)"),
    (0x6080, 0x6240, "loupe-15-curseur"),
    (0x6240, 0x6500, "loupe-14-suivant"),
    (0x6500, 0x6740, "loupe-16-saisie"),
    (0x6740, 0x6a00, "loupe-17-sauver ??"),
    (0x6a00, 0x7000, "loupe-18-quitter ??"),
    (0x7000, 0xE000, "(la suite du domaine)"),
]


def bloc_de(rva):
    for d, f, nom in BLOCS:
        if d <= rva < f:
            return nom
    return "?"


print("=" * 78)
print("1. TOUT LES APPELS [rip] à DestroyWindow (0x31c0) / PostQuitMessage (0x31c8) :")
cible_int = 0
for nom_sec in (".text", ".text2"):
    va, vsz, rptr, rsz = SECTIONS[nom_sec]
    o1, o2 = off_depuis_rva(va), off_depuis_rva(va + vsz)
    for ins in md.disasm(data[o1:o2], va):
        if ins.mnemonic == "call" and "qword ptr [rip" in ins.op_str:
            try:
                disp = int(ins.op_str.split("rip")[1].split("]")[0]
                           .strip().replace(" ", ""), 16)
            except ValueError:
                continue
            slot = ins.address + ins.size + disp
            if slot in (0x31c0, 0x31c8):
                nom_f = ("DestroyWindow" if slot == 0x31c0
                         else "PostQuitMessage")
                cible_int += 1
                print(f"  @ {ins.address:#06x} [{bloc_de(ins.address)}] -> {nom_f}")
if cible_int == 0:
    print("  (AUCUN)")

print("=" * 78)
print("2. loupe-18 (0x6740) — LE CORPS (WM_CLOSE/WM_DESTROY) :")
o1 = off_depuis_rva(0x6740)
for ins in md.disasm(data[o1:o1 + 0xC0], 0x6740):
    print(f"  {ins.address:#06x}: {ins.mnemonic:8} {ins.op_str}")

print("=" * 78)
print("3. loupe-11-defilement (0x5180) — les 96 premiers octets :")
o1 = off_depuis_rva(0x5180)
for ins in md.disasm(data[o1:o1 + 0x60], 0x5180):
    print(f"  {ins.address:#06x}: {ins.mnemonic:8} {ins.op_str}")

print("=" * 78)
print("4. loupe-10-peinture (0x4b00) — les 96 premiers octets :")
o1 = off_depuis_rva(0x4b00)
for ins in md.disasm(data[o1:o1 + 0x60], 0x4b00):
    print(f"  {ins.address:#06x}: {ins.mnemonic:8} {ins.op_str}")
