#!/usr/bin/env python3
"""DIAGNOSTIC TERRAIN P4 v101 — pourquoi loupe.exe meurt avant sa fenêtre au vrai Windows.

La donnée du terrain (le maître, 10/12/2026, Windows 10.0.19045) : le moteur part
(pid 7564) puis meurt code 0, SANS fenêtre visible. Or l'asm du moteur (loupe-09,
WinMain) ne connaît que DEUX sorties : ExitProcess(0) APRÈS la boucle win-03, et
ExitProcess(1) après MessageBoxW (E1/E2 — la vitrine impossible). Code 0 == la
boucle SORTIT aussitôt == GetMessageW rendit <= 0 dès le premier appel.

La cause candidate : l'IAT. Le bac (le noyau) résout les 37 feuilles PAR LE PLAN ;
le VRAI chargeur marche la TABLE DE NOMS (OFT → IMAGE_IMPORT_BY_NAME). Si un slot
de la boucle (GetMessageW/TranslateMessage/DispatchMessageW — la « double entrée
démo », user32#2) porte le MAUVAIS nom, le vrai Windows lie une autre fonction :
TranslateMessage rend 0 → la boucle sort → ExitProcess(0) — la mort muette, sans
plantage, exactement le constat du terrain.

Le présent parse loupe.exe (byte-byte du kit v101) et recoupe :
  1. l'entrée (AddressOfEntryPoint) contre 0x5c00 (loupe-09, WinMain) ;
  2. SizeOfHeaders contre la fin de la table des sections (la leçon D50) ;
  3. les 4 plages d'import : noms, OFT, FirstThunk, le nom de CHAQUE slot ;
  4. les call sites réels du binaire (FF 15 disp32) : ceux de WinMain (loupe-09)
     et ceux de la boucle win-03 @0x15c0 — le slot visé contre le nom lié.
AUCUNE écriture au binaire — la pièce demeure intacte (lu, jamais touché).
"""
import struct
import sys

CHEMIN = "/home/z/my-project/bac/atelier-terrainp4-0clic-v101/kit-terrainp4-v101/loupe.exe"

data = open(CHEMIN, "rb").read()
print(f"loupe.exe : {len(data)} octets")

# --- en-têtes -----------------------------------------------------------------
assert data[:2] == b"MZ", "pas MZ"
e_lfanew = struct.unpack_from("<I", data, 0x3C)[0]
assert data[e_lfanew:e_lfanew + 4] == b"PE\0\0", "pas PE"
coff = e_lfanew + 4
machine, nsec, _tds, _psym, _nsym, szopt = struct.unpack_from("<HHIIIH", data, coff)
opt = coff + 20
magic = struct.unpack_from("<H", data, opt)[0]
rva_entree = struct.unpack_from("<I", data, opt + 16)[0]
szhdr = struct.unpack_from("<I", data, opt + 60)[0]
sousysteme = struct.unpack_from("<H", data, opt + 68)[0]
print(f"machine {machine:#x} magic {magic:#x} subsystem {sousysteme} (2=GUI)")
print(f"AddressOfEntryPoint : {rva_entree:#x}  (attendu 0x5c00 = loupe-09 WinMain)"
      f"  {'VERT' if rva_entree == 0x5c00 else 'ÉCART'}")
secs = opt + szopt
fin_table = secs + 40 * nsec
print(f"SizeOfHeaders {szhdr:#x} — fin de la table des sections {fin_table:#x}"
      f"  {'VERT' if szhdr >= fin_table else 'ÉCART (la leçon D50)'}")

sections = []
for i in range(nsec):
    off = secs + 40 * i
    nom = data[off:off + 8].rstrip(b"\0").decode()
    vsz, va, rsz, rptr = struct.unpack_from("<IIII", data, off + 8)
    sections.append((nom, va, vsz, rptr, rsz))
    print(f"  section {nom:8} va {va:#x} vsz {vsz:#x} ptr {rptr:#x} rsz {rsz:#x}")


def rva2off(rva):
    for nom, va, vsz, rptr, rsz in sections:
        if va <= rva < va + max(vsz, rsz, 0x1000):
            return rptr + (rva - va)
    return None


def lire_c(rva):
    o = rva2off(rva)
    fin = data.index(b"\0", o)
    return data[o:fin].decode()


# --- les plages d'import ------------------------------------------------------
dd = opt + 112
imports_rva, imports_sz = struct.unpack_from("<II", data, dd + 8)
print(f"\nIMPORTS rva {imports_rva:#x} taille {imports_sz}")

slots = {}          # rva du slot -> nom de la fonction liée par le vrai chargeur
plages = []         # (dll, oft_rva, ft_rva, [noms])
o = rva2off(imports_rva)
idx = 0
while True:
    oft, _tds, _fwd, nom_rva, ft = struct.unpack_from("<IIIII", data, o + 20 * idx)
    if oft == 0 and ft == 0 and nom_rva == 0:
        break
    dll = lire_c(nom_rva)
    # la marche au pas DWORD du chargeur (la leçon de l'Entrée 214) sur l'OFT
    noms = []
    off_oft = rva2off(oft)
    i = 0
    while True:
        entree = struct.unpack_from("<I", data, off_oft + 4 * i)[0]
        if entree == 0:
            break
        if entree & 0x80000000:
            noms.append(f"ordinal {entree & 0xFFFF}")
        else:
            hn = rva2off(entree)
            hint = struct.unpack_from("<H", data, hn)[0]
            nom_f = data[hn + 2:hn + 2 + 32].split(b"\0")[0].decode("latin1")
            noms.append((hint, nom_f))
        i += 1
    plages.append((dll, oft, ft, noms))
    print(f"  plage {dll}: OFT {oft:#x} FirstThunk {ft:#x} — {i} entrées")
    for j, n in enumerate(noms):
        slot_rva = ft + 8 * j
        if isinstance(n, tuple):
            slots[slot_rva] = n[1]
            print(f"    slot {slot_rva:#06x} <- hint {n[0]:#06x} {n[1]}")
        else:
            slots[slot_rva] = n
            print(f"    slot {slot_rva:#06x} <- {n}")
    idx += 1

total = sum(len(p[3]) for p in plages)
print(f"  TOTAL des feuilles : {total} (le plan : 37 = kernel32 10 + user32 18 + gdi32 6 + démo 3)")


# --- les call sites du binaire contre les slots ---------------------------------
def site_appel(rva_site):
    """FF 15 disp32 à rva_site -> le rva du slot visé."""
    o = rva2off(rva_site)
    assert data[o] == 0xFF and data[o + 1] == 0x15, \
        f"pas un call [rip] à {rva_site:#x} ({data[o]:#04x} {data[o+1]:#04x})"
    disp = struct.unpack_from("<i", data, o + 2)[0]
    return rva_site + 6 + disp


ATTENDUS = [
    ("WinMain GetModuleHandleW", 0x5c0d, "GetModuleHandleW"),
    ("WinMain GetCommandLineW", 0x5c16, "GetCommandLineW"),
    ("WinMain LoadCursorW", 0x5cbc, "LoadCursorW"),
    ("WinMain RegisterClassExW", 0x5cea, "RegisterClassExW"),
    ("WinMain CreateWindowExW", 0x5d4f, "CreateWindowExW"),
    ("WinMain ShowWindow", 0x5d6c, "ShowWindow"),
    ("WinMain ExitProcess(0)", 0x5d79, "ExitProcess"),
    ("WndProc MessageBoxW", 0x5d95, "MessageBoxW"),
    ("WndProc ExitProcess(1)", 0x5da0, "ExitProcess"),
    ("WndProc DefWindowProcW", 0x6019, "DefWindowProcW"),
    ("boucle GetMessageW", 0x15dd, "GetMessageW"),
    ("boucle TranslateMessage", 0x15ea, "TranslateMessage"),
    ("boucle DispatchMessageW", 0x15f3, "DispatchMessageW"),
]

print("\nLE RECOUP DES CALL SITES (le binaire fait foi) :")
rouge = 0
for nom_site, rva_site, attendu in ATTENDUS:
    try:
        slot = site_appel(rva_site)
    except AssertionError as e:
        print(f"  {nom_site:26} @ {rva_site:#06x} : {e}")
        rouge += 1
        continue
    lie = slots.get(slot, f"SLOT HORS PLAGE ({slot:#x})")
    verdict = "VERT" if lie == attendu else "ROUGE"
    if verdict == "ROUGE":
        rouge += 1
    print(f"  {nom_site:26} @ {rva_site:#06x} -> slot {slot:#06x} <- {lie!r}"
          f"  [{verdict}] (attendu {attendu})")

print(f"\nVERDICT DU DIAGNOSTIC : {'ROUGE × ' + str(rouge) if rouge else 'TOUT VERT'}")
sys.exit(0)
