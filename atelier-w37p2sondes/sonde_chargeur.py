#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""sonde_chargeur.py — LA SONDE DE SÉMANTIQUE DU CHARGEUR (X1, P2, CH-08).

La classe X1 (D35) : « le chargeur réel résout ailleurs que le code
n'appelle — call 0 au premier appel réseau ». Le modèle d'environnement du
harnais PARSE l'image, il ne la CHARGE JAMAIS : les quatre faits du
chargeur vécus aux runs 1, 7, 9 et 11 ([SONDE-EXE]) sont invisibles à
l'émulation. La sonde les vérifie AUX OCTETS de la pièce, AVANT le terrain :

  C1  BASERELOC PRÉSENT si DYNAMICBASE — le run 1 : l'image ASLR sans
      table de rélocation, le VRAI chargeur refusa 0xc000007b avant tout
      geste (le harnais, lui, parse et passe) ;
  C2  LES OFT AU PAS DWORD — le run 9 : [OFT-QWORD] les quatre tables
      OriginalFirstThunk écrites au pas de QWORD, le chargeur marchait au
      pas DWORD — la première cause de TOUTES les morts de la cascade ;
  C3  LES PLAGES FT SÉPARÉES PAR NULL — le run 7 : [D54-QUATRIEME] quatre
      plages FirstThunk contiguës sans séparateur NULL : la marche déborte
      d'une plage dans l'autre ;
  C4  FIRSTTHUNK = LES SLOTS APPELÉS — le verrou D35 : chaque slot IAT que
      le code appelle doit vivre DANS une plage déclarée au chargeur (le
      slot hors résolution reste NULL au chargement : call 0 — la faille
      du premier appel réseau d'antan ; le faux négatif [SONDE-EXE] du
      run 11 : le chargeur de BIBLIOTHÈQUE ne résout JAMAIS les imports
      d'un EXE — l'EXE se résout lui-même, la sonde regarde LES SIENNES).

LA FALSIFICATION (la loi 8, exécutée par falsifications_sondes.py) : chaque
fait réintroduit sur COPIE DE LABORATOIRE de la pièce — la table BASERELOC
vidée, l'OFT étirée au pas QWORD, le séparateur rempli, un appel pointé
hors plages — la sonde doit NOMMER chaque défaut. L'ARTEFACT SCELLÉ INTACT.

Usage : python3 sonde_chargeur.py [--piece CHEMIN] [--slots-appels FICHIER.json]
Sortie : les constats + le bilan ; code de sortie 1 si DÉFAUT.
"""

import argparse
import json
import os
import struct
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.dirname(ICI)
sys.path.insert(0, os.path.join(DEPOT, "loupe"))
import layout  # noqa: E402  (le plan D7/D35 : les feuilles DÉCLARÉES)

# le compte DÉCLARÉ par dll (le plan — la vérité ; la marche est l'octet)
DECLAREES = {"kernel32.dll": len(layout.IAT_KERNEL32),
             "user32.dll": len(layout.IAT_USER32),
             "gdi32.dll": len(layout.IAT_GDI32)}


def lire_pieces(piece):
    """→ (pe_structures via pefile, octets bruts)."""
    import pefile
    pe = pefile.PE(piece)
    data = open(piece, "rb").read()
    return pe, data


def rva_vers_off(pe, rva):
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + max(s.SizeOfRawData, s.Misc_VirtualSize):
            return s.PointerToRawData + (rva - s.VirtualAddress)
    return None


def descripteurs_bruts(pe, data):
    """→ [(dll, oft, ft, n)] — la table de descripteurs lue AUX OCTETS
    (jamais le re-parse de pefile : un séparateur rempli le fait taire —
    la sonde doit voir ce que le CHARGEUR voit, pas ce que l'outil veut)."""
    dd = pe.OPTIONAL_HEADER.DATA_DIRECTORY
    rva_import = dd[1].VirtualAddress
    taille = dd[1].Size
    off = rva_vers_off(pe, rva_import)
    out = []
    i = 0
    while off is not None and i * 20 + 20 <= taille:
        oft, _td, _fw, rva_nom, ft = struct.unpack_from("<5I", data, off + i * 20)
        if oft == 0 and ft == 0 and rva_nom == 0:
            break
        off_nom = rva_vers_off(pe, rva_nom)
        dll = "?"
        if off_nom is not None:
            fin = data.find(b"\x00", off_nom)
            dll = data[off_nom:fin].decode(errors="replace")
        # le compte de feuilles : la marche DWORD de l'OFT
        off_oft = rva_vers_off(pe, oft)
        n = 0
        if off_oft is not None:
            while True:
                (dw,) = struct.unpack_from("<I", data, off_oft + 4 * n)
                if dw == 0 or n > 512:
                    break
                n += 1
        out.append((dll, oft, ft, n))
        i += 1
    return out


def sonder(piece, slots_appeles=None, rapports=None):
    constats, notes = [], []
    pe, data = lire_pieces(piece)
    dd = pe.OPTIONAL_HEADER.DATA_DIRECTORY
    dllchars = pe.OPTIONAL_HEADER.DllCharacteristics
    dynamibase = bool(dllchars & 0x40)

    # --- C1 : BASERELOC présent si DYNAMICBASE -----------------------------
    basereloc_taille = dd[5].Size
    if dynamibase and basereloc_taille == 0:
        constats.append("C1 BASERELOC-ABSENTE : DYNAMICBASE posé sans table de "
                        "rélocation — le VRAI chargeur refuse (0xc000007b, le run 1) "
                        "là où le harnais parse et passe")
    elif not dynamibase and basereloc_taille > 0:
        notes.append("C1 note : table BASERELOC présente sans DYNAMICBASE (inerte)")
    else:
        notes.append(f"C1 VERT : DYNAMICBASE={'posé' if dynamibase else 'absent'}, "
                     f"BASERELOC {basereloc_taille} o")

    # --- C2/C3/C4 : les descripteurs lus AUX OCTETS ------------------------
    # LA PLAGE FT d'un descripteur : de son FirstThunk au premier qword NULL
    # (les séparateurs D54 — indépendant de la marche OFT) ; LA MARCHE : le
    # compte de DWORDs non nuls à l'OFT (ce que le chargeur résout).
    plages_ft = []          # (debut, fin, dll) — la plage FT au NULL
    plages_resolues = []    # (debut, fin, dll) — ft + 8×marche (les slots remplis)
    marches = {}            # dll+ft → la marche DWORD
    for dll, oft, ft, _n in descripteurs_bruts(pe, data):
        off = rva_vers_off(pe, ft)
        fin_plage = ft
        if off is not None:
            i = 0
            while True:
                (q,) = struct.unpack_from("<Q", data, off + 8 * i)
                if q == 0 or i > 512:
                    break
                i += 1
            fin_plage = ft + 8 * i
        plages_ft.append((ft, fin_plage, dll))

        # C2 : la marche DWORD de l'OFT
        off = rva_vers_off(pe, oft)
        if off is None:
            constats.append(f"C2 OFT-ILLISIBLE : la table de {dll} à {oft:#x} "
                            f"hors sections")
            marches[(dll, ft)] = 0
            continue
        marche = 0
        while marche < 4096:
            (dw,) = struct.unpack_from("<I", data, off + 4 * marche)
            if dw == 0:
                break
            marche += 1
        marches[(dll, ft)] = marche
        plages_resolues.append((ft, ft + 8 * marche, dll))

        if slots_appeles:
            indices = [(s - ft) // 8 for s in slots_appeles
                       if ft <= s < fin_plage]
            besoin = (max(indices) + 1) if indices else 0
            if marche < besoin:
                constats.append(f"C2 OFT-PAS-QWORD : la marche DWORD de la table "
                                f"de {dll} (FT {ft:#x}) s'arrête à {marche} feuilles "
                                f"— le code en appelle jusqu'à l'indice {besoin - 1} "
                                f"(des zéros entrelacés : l'étirement QWORD du run 9, "
                                f"le chargeur ne résout que les premières — les slots "
                                f"restent NULL, call 0)")
            else:
                notes.append(f"C2 VERT : la marche DWORD de {dll} (FT {ft:#x}) "
                             f"traverse {marche} feuilles — le code appelle "
                             f"jusqu'à l'indice {(besoin - 1) if besoin else '—'}")

    # C3 : les plages FT séparées par NULL (le qword entre deux plages)
    plages_ft.sort()
    for (d1, f1, dll1), (d2, f2, dll2) in zip(plages_ft, plages_ft[1:]):
        if d2 > f1:
            off = rva_vers_off(pe, f1)
            sep = struct.unpack_from("<Q", data, off)[0] if off is not None else None
            if sep != 0:
                constats.append(f"C3 FT-SANS-SÉPARATEUR : le qword à {f1:#x} entre "
                                f"{dll1} et {dll2} vaut {sep if sep is None else hex(sep)} "
                                f"— la marche déborde d'une plage dans l'autre "
                                f"(le run 7, [D54-QUATRIEME])")
            else:
                notes.append(f"C3 VERT : NULL à {f1:#x} entre {dll1} et {dll2}")
        elif d2 < f1:
            constats.append(f"C3 FT-CHEVAUCHÉES : {dll1} [{d1:#x}..{f1:#x}) et "
                            f"{dll2} [{d2:#x}..{f2:#x}) se chevauchent")

    # C4 : chaque slot appelé vit dans une plage RÉSOLUE (ft + 8×marche —
    # au-delà de la marche, le slot demeure NULL au chargement : call 0)
    if slots_appeles:
        for slot in sorted(slots_appeles):
            couvert = any(d <= slot < f for d, f, _dll in plages_resolues)
            if not couvert:
                constats.append(f"C4 SLOT-HORS-RÉSOLUTION : le slot {slot:#x} appelé "
                                f"par le code vit HORS des plages résolues (la marche "
                                f"OFT ne l'atteint pas) — il reste NULL au chargement : "
                                f"call 0 à la première invocation (la classe X1, D35)")
        n_couverts = sum(1 for s in slots_appeles
                         if any(d <= s < f for d, f, _ in plages_resolues))
        notes.append(f"C4 {n_couverts}/{len(slots_appeles)} slot(s) appelé(s) "
                     f"dans les plages résolues")

    if rapports is not None:
        rapports.extend(constats)
    return constats, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--piece", default=os.path.join(DEPOT, "loupe", "loupe.exe"))
    ap.add_argument("--slots-appels", default=os.path.join(ICI, "slots-appels.json"),
                    help="le fichier des slots IAT appelés (collectés par la sonde d'ABI)")
    args = ap.parse_args()

    slots = None
    if os.path.exists(args.slots_appels):
        slots = json.load(open(args.slots_appels))
    constats, notes = sonder(args.piece, slots)
    for n in notes:
        print(f"  {n}")
    for c in constats:
        print(f"  DÉFAUT {c}")
    print(f"\nBILAN : {len(constats)} DÉFAUT(s)")
    return 1 if constats else 0


if __name__ == "__main__":
    sys.exit(main())
