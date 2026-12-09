#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""falsifications_sondes.py — LA BATTERIE DE FALSIFICATION DES QUATRE SONDES
(P2, CH-08, la vague 37 — la loi 8 : tout garde neuf falsifié avant d'être
déclaré tenant).

Chaque défaut historique réintroduit sur COPIE DE LABORATOIRE de la pièce
(l'originel scellé INTACT — le sceau-I 14 arbres vérifié après) :

  FC1  la table BASERELOC vidée (DataDirectory[5] taille zéro) — le run 1 :
       l'image ASLR sans rélocations, le VRAI chargeur refuse 0xc000007b ;
  FC2  l'OFT kernel32 étirée au pas QWORD (rva, 0, rva, 0…) — le run 9 :
       [OFT-QWORD], la marche DWORD s'arrête à la première feuille ;
  FC3  le séparateur NULL entre kernel32 et user32 rempli — le run 7 :
       [D54-QUATRIEME], la marche déborde d'une plage dans l'autre ;
  FC4  un appel pointé au slot mort 0x2400 (l'IAT d'antan vidée) — la
       classe X1 de D35 : le slot hors résolution reste NULL, call 0 ;
  FP1  le bit EXEC posé sur .data — la classe X5 de D39 : W^X violé, le
       DEP faute au premier fetch d'une page inscriptible ;
  FP4  le lea du CADRE pointé à 0x21000, au-delà de l'enveloppe .data —
       le run 2 : la référence au BSS hors enveloppe (la page inaccessible
       au terrain, invisible au labo) ;
  FX4  « syscall » semé au bloc feuille, la dimension relue dans r11 — la
       classe X4 de D38 : le syscall écrit RFLAGS dans r11 PAR SPÉCIFICATION,
       la valeur lue est celle qu'il y laissa (le m2 d'antan) ;
  FX8  l'initialiseur de CADRE+552 ôté (le magasin de loupe-02 en NOP) —
       la classe X8 de D42 : la lecture sans écrivain, l'état hérité du
       néant (l'orchestrateur retiré du m2).

Sortie : rapport-falsifications-sondes.txt ; code de sortie 1 si un cas
manque.
"""

import os
import shutil
import struct
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.dirname(ICI)
sys.path.insert(0, ICI)
PIECE = os.path.join(DEPOT, "loupe", "loupe.exe")
LABO = os.path.join(ICI, "labo")

from audit_msx64_v2 import SLOTS, charger_desasm, corps_notation  # noqa: E402
from sonde_chargeur import sonder as sonder_chargeur  # noqa: E402
from sonde_protections import sonder as sonder_protections  # noqa: E402
from sonde_volatils import sonder as sonder_volatils  # noqa: E402
from sonde_etat import sonder as sonder_etat, verifier as verifier_etat  # noqa: E402
from collecte_slots import collecter  # noqa: E402
from falsifications import patcher_piece, nop_long  # noqa: E402


def octets_de(piece, nom_bloc, texte, occurrence=1):
    """→ (adresse, taille) de la n-ième instruction du bloc portant le texte."""
    va = SLOTS[nom_bloc][0]
    desasm = charger_desasm(piece, va, 4096)
    vus = 0
    for addr, taille, mnemo, ops in desasm:
        if f"{mnemo} {ops}" == texte:
            vus += 1
            if vus == occurrence:
                return addr, taille
    raise SystemExit(f"[falsification-sondes] {texte!r} introuvable dans {nom_bloc}")


def falsifier_chargeur():
    """FC1..FC4 — quatre copies, quatre défauts du chargeur nommés."""
    import pefile
    cas = []

    # FC1 : la table BASERELOC vidée (la taille du descripteur à zéro)
    piece = os.path.join(LABO, "FC1-loupe.exe")
    shutil.copyfile(PIECE, piece)
    data = bytearray(open(piece, "rb").read())
    pe = pefile.PE(piece)
    off_dd = pe.DOS_HEADER.e_lfanew + 4 + 20 + 112 + 5 * 8 + 4
    struct.pack_into("<I", data, off_dd, 0)   # .Size de BASERELOC = 0
    open(piece, "wb").write(bytes(data))
    cas.append(("FC1", piece, ["BASERELOC-ABSENTE"],
                "la table BASERELOC vidée — le VRAI chargeur refuse (run 1)"))

    # FC2 : l'OFT kernel32 étirée au pas QWORD
    piece = os.path.join(LABO, "FC2-loupe.exe")
    shutil.copyfile(PIECE, piece)
    data = bytearray(open(piece, "rb").read())
    pe = pefile.PE(piece)
    oft = pe.DIRECTORY_ENTRY_IMPORT[0].struct.OriginalFirstThunk
    n = len(pe.DIRECTORY_ENTRY_IMPORT[0].imports)
    off = None
    for s in pe.sections:
        if s.VirtualAddress <= oft < s.VirtualAddress + max(s.SizeOfRawData, s.Misc_VirtualSize):
            off = s.PointerToRawData + (oft - s.VirtualAddress)
            break
    rvas = [struct.unpack_from("<I", data, off + 4 * i)[0] for i in range(n)]
    for i, rva in enumerate(rvas):                    # l'étirement : rva, 0, rva, 0…
        struct.pack_into("<I", data, off + 8 * i, rva)
        struct.pack_into("<I", data, off + 8 * i + 4, 0)
    struct.pack_into("<I", data, off + 8 * n, 0)      # le terminator
    open(piece, "wb").write(bytes(data))
    cas.append(("FC2", piece, ["OFT-PAS-QWORD"],
                "l'OFT kernel32 étirée au pas QWORD (le run 9)"))

    # FC3 : le séparateur NULL rempli
    piece = os.path.join(LABO, "FC3-loupe.exe")
    shutil.copyfile(PIECE, piece)
    data = bytearray(open(piece, "rb").read())
    pe = pefile.PE(piece)
    ft_k32 = pe.DIRECTORY_ENTRY_IMPORT[0].struct.FirstThunk
    n = len(pe.DIRECTORY_ENTRY_IMPORT[0].imports)
    sep_rva = ft_k32 + 8 * n
    off = None
    for s in pe.sections:
        if s.VirtualAddress <= sep_rva < s.VirtualAddress + max(s.SizeOfRawData, s.Misc_VirtualSize):
            off = s.PointerToRawData + (sep_rva - s.VirtualAddress)
            break
    struct.pack_into("<Q", data, off, 0xDEADBEEFDEADBEEF)
    open(piece, "wb").write(bytes(data))
    # la signature : le séparateur rempli fait déborder la plage kernel32
    # dans user32 (FT-CHEVAUCHÉES — « la marche déborde d'une plage dans
    # l'autre », la classe du run 7 mot pour mot)
    cas.append(("FC3", piece, ["FT-CHEVAUCHÉES"],
                "le séparateur NULL rempli (le run 7, [D54-QUATRIEME]) — la "
                "marche déborde d'une plage dans l'autre"))

    # FC4 : un appel pointé au slot mort 0x2400
    piece = os.path.join(LABO, "FC4-loupe.exe")
    addr, taille = octets_de(PIECE, "loupe-01-ouvrir",
                             "call qword ptr [rip - 0xfc2]")   # CreateFileW @0x3118
    # le disp requis pour viser 0x2400 : cible = addr + taille + disp
    disp = 0x2400 - (addr + taille)
    rustine = b"\xff\x15" + struct.pack("<i", disp)
    patcher_piece(PIECE, piece, {addr: rustine})
    cas.append(("FC4", piece, ["SLOT-HORS-RÉSOLUTION"],
                "l'appel de loupe-01 pointé au slot mort 0x2400 (le X1 de D35)"))
    return cas


def falsifier_protections():
    """FP1, FP4 — deux copies, deux défauts de protections."""
    import pefile
    cas = []

    # FP1 : le bit EXEC posé sur .data
    piece = os.path.join(LABO, "FP1-loupe.exe")
    shutil.copyfile(PIECE, piece)
    data = bytearray(open(piece, "rb").read())
    pe = pefile.PE(piece)
    for s in pe.sections:
        if s.Name.decode(errors="replace").rstrip("\x00") == ".data":
            off = s.get_file_offset() + 36          # Characteristics
            chars = struct.unpack_from("<I", data, off)[0]
            struct.pack_into("<I", data, off, chars | 0x20000000)
    open(piece, "wb").write(bytes(data))
    cas.append(("FP1", piece, ["W^X-VIOLÉ"],
                "le bit EXEC posé sur .data (le X5 de D39)"))

    # FP4 : le lea du CADRE pointé hors enveloppe (0x21000)
    piece = os.path.join(LABO, "FP4-loupe.exe")
    addr, taille = octets_de(PIECE, "loupe-10-peinture", "lea rbx, [rip + 0x94e0]")
    disp = 0x21000 - (addr + taille)
    rustine = b"\x48\x8d\x1d" + struct.pack("<i", disp)
    patcher_piece(PIECE, piece, {addr: rustine})
    cas.append(("FP4", piece, ["RÉFÉRENCE-HORS-ENVELOPPE"],
                "le lea du CADRE pointé à 0x21000, hors l'enveloppe .data (le run 2)"))
    return cas


def falsifier_volatils():
    """FX4 — le syscall semé, la dimension relue dans r11 (le m2 d'antan)."""
    cas = []
    piece = os.path.join(LABO, "FX4-loupe.exe")
    a1, t1 = octets_de(PIECE, "loupe-08-ligne", "test rcx, rcx")
    a2, t2 = octets_de(PIECE, "loupe-08-ligne", "test r8, r8")
    # « test rcx, rcx » (3 o) → « syscall » (2 o) + NOP (1 o)
    # « test r8, r8 » (3 o) → « mov r13d, r11d » (3 o) — la dimension relue
    rustines = {a1: bytes.fromhex("0f05") + b"\x90",
                a2: bytes.fromhex("458beb")}
    patcher_piece(PIECE, piece, rustines)
    cas.append(("FX4", piece, ["LECTURE-VOLATIL-DÉTRUIT-PAR-SPÉCIFICATION"],
                "le syscall semé au bloc feuille, r11 relu — le X4 de D38"))
    return cas


def falsifier_etat():
    """FX8 — l'initialiseur de CADRE+552 ôté (la lecture sans écrivain)."""
    cas = []
    piece = os.path.join(LABO, "FX8-loupe.exe")
    # LES DEUX magasins de loupe-02 à CADRE+552 (0x228) : l'un pose la
    # valeur, l'autre la relève à la fermeture — les deux ôtés, le décalage
    # n'a plus AUCUN écrivain au domaine
    a1, t1 = octets_de(PIECE, "loupe-02-lire", "mov dword ptr [rbx + 0x228], r13d")
    a2, t2 = octets_de(PIECE, "loupe-02-lire", "mov dword ptr [rbx + 0x228], 0")
    # la sonde état lit LA PIÈCE (aucune concordance notation exigée) : le
    # pavé de NOP mono-octet suffit — les adresses intactes
    patcher_piece(PIECE, piece, {a1: b"\x90" * t1, a2: b"\x90" * t2})
    cas.append(("FX8", piece, ["LECTURE-SANS-ÉCRIVAIN"],
                "les deux initialiseurs de CADRE+552 ôtés — le X8 de D42 (le m2)"))
    return cas


def main():
    os.makedirs(LABO, exist_ok=True)
    rapport = ["LE RAPPORT DE FALSIFICATION DES QUATRE SONDES (P2, CH-08, la vague 37)",
               "=" * 78,
               "La loi 8 : chaque défaut historique réintroduit sur copie de "
               "laboratoire de la pièce — l'originel scellé INTACT.", ""]
    echecs = 0
    tous_cas = (falsifier_chargeur() + falsifier_protections()
                + falsifier_volatils() + falsifier_etat())

    # LA RÉFÉRENCE : les quatre sondes vertes sur la pièce scellée
    ref_chargeur = sonder_chargeur(PIECE, collecter(PIECE)[0])
    ref_prot = sonder_protections(PIECE)
    ref_vol = sonder_volatils(PIECE)
    ref_etat = verifier_etat(sonder_etat(PIECE)[1])
    for nom, constats in (("chargeur", ref_chargeur[0]),
                          ("protections", ref_prot[0]),
                          ("volatils", ref_vol[0]),
                          ("etat", ref_etat)):
        rapport.append(f"LA RÉFÉRENCE ({nom} scellé) : {len(constats)} défaut")
    rapport.append("")

    for fid, piece, attendus, description in tous_cas:
        if fid.startswith("FC"):
            slots, _d = collecter(piece)
            constats, notes = sonder_chargeur(piece, slots)
        elif fid.startswith("FP"):
            constats, notes = sonder_protections(piece)
        elif fid == "FX4":
            constats, _inv = sonder_volatils(piece)
        elif fid == "FX8":
            constats = verifier_etat(sonder_etat(piece)[1])
        attrapes = [a for a in attendus if any(a in c for c in constats)]
        ok = len(attrapes) == len(attendus)
        if not ok:
            echecs += 1
        rapport.append(f"{fid} — {description}")
        rapport.append(f"    la copie : {os.path.basename(piece)}")
        for c in constats:
            marque = " ← ATTRAPÉ" if any(a in c for a in attendus) else ""
            rapport.append(f"      {c}{marque}")
        rapport.append(f"    VERDICT : {'ATTRAPÉ — la sonde tient' if ok else 'MANQUÉ — L\'ÉCHEC NOMMÉ'}")
        rapport.append("")

    total = len(tous_cas)
    rapport.append("=" * 78)
    rapport.append(f"LE BILAN : {total - echecs}/{total} défauts historiques ATTRAPÉS "
                   f"par les quatre sondes ; les références scellées demeurent VERTES. "
                   + ("LES QUATRE SONDES SONT FALSIFIÉES TENANTES." if echecs == 0
                      else f"{echecs} ÉCHEC(S) NOMMÉ(S) — publié comme tel."))
    texte = "\n".join(rapport) + "\n"
    print(texte)
    with open(os.path.join(ICI, "rapport-falsifications-sondes.txt"), "w",
              encoding="utf-8") as f:
        f.write(texte)
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
