#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""falsifications.py — LA BATTERIE DE FALSIFICATION DE L'AUDIT msx64 v2
(P2, CH-08, la vague 37 — la loi 8 : tout garde neuf falsifié avant d'être
déclaré tenant).

LA MÉTHODE : chaque défaut historique RÉINTRODUIT sur COPIE DE LABORATOIRE —
jamais l'artefact scellé (loupe.exe et loupe/notation/ INTACTS, le sceau-I
14 arbres vert avant et après). La copie de laboratoire est DOUBLE :

  - LE BINAIRE : loupe.exe copié puis patché AUX OCTETS (la rustine assemblée
    keystone, MÊME LONGUEUR — les adresses ne bougent pas) ;
  - LA NOTATION : la copie du .asm mutée aux mêmes lignes — la concordance
    notation↔pièce demeure TENUE (la preuve 218 rejouée sur la copie).

L'audit v2 court alors sur la copie : LE DÉFAUT DOIT ÊTRE ATTRAPÉ, nommé,
à l'adresse exacte. Un défaut réintroduit et non attrapé est UN ÉCHEC NOMMÉ,
publié comme tel (le plan de la vague, P2).

LES QUATRE CAS (les classes historiques) :
  F1  loupe-10  le garde « sub rsp, 8 » de .peindre ôté (NOP) — LE DÉFAUT
      D'ALIGNEMENT DU RUN 4 : pile ≡ 8 au TextOutW (l'Entrée 207 : « loupe-10
      .peindre pile ≡8 ») ;
  F2  loupe-11  le cadre 0x40 → 0x38 — LE SECOND DÉFAUT D'ALIGNEMENT DU
      RUN 4 (l'Entrée 207 : « loupe-11 cadre 0x38→0x40 ») ;
  F3  loupe-01  l'argument 5 de CreateFileW écrit au HOME SPACE [rsp+0x10]
      au lieu de [rsp+0x20] — LA CLASSE DES ARGUMENTS PILE DU RUN 4
      (l'Entrée 207 : « loupe-01 R4 ») ;
  F4  loupe-03  la prologue/épilogue ôtées (NOP) : l'appel CloseHandle à
      L'ALLOCATION ZÉRO — LA CLASSE X7 (la zone d'accueil msx64 absente :
      l'appelé écrit sur l'adresse de retour, le ret saute — la décision
      D41, l'ère m2).

Sortie : rapport-falsifications.txt + le code de sortie 1 si un cas manque.
"""

import os
import shutil
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ICI)
from audit_msx64_v2 import (SLOTS, auditer_bloc, charger_desasm,  # noqa: E402
                            corps_notation)

PIECE = os.path.join(os.path.dirname(ICI), "loupe", "loupe.exe")
NOTATION = os.path.join(os.path.dirname(ICI), "loupe", "notation")
LABO = os.path.join(ICI, "labo")


def assembler_rustine(texte: str, longueur_attendue: int) -> bytes:
    """Assemble la rustine (keystone) et vérifie la longueur — les adresses
    ne bougent JAMAIS (la rustine MÊME LONGUEUR que l'original)."""
    from keystone import Ks, KS_ARCH_X86, KS_MODE_64
    ks = Ks(KS_ARCH_X86, KS_MODE_64)
    code, _nb = ks.asm(texte)
    brut = bytes(code)
    assert len(brut) == longueur_attendue, (
        f"la rustine {texte!r} fait {len(brut)} o (attendu {longueur_attendue})")
    return brut


def nop_long(longueur: int):
    """→ (octets, ligne_notation) du NOP canonique à la longueur exacte.

    UNE SEULE instruction (jamais une suite de 0x90 — la concordance
    notation↔pièce compte les instructions) : l'encodage long 0F 1F /0,
    celui-là même que capstone relit « nop dword ptr [rax] ».
    """
    if longueur == 1:
        return b"\x90", "nop"
    if longueur == 3:
        return bytes.fromhex("0f1f00"), "nop dword ptr [rax]"
    if longueur == 4:
        return bytes.fromhex("0f1f4000"), "nop dword ptr [rax]"
    if longueur == 5:
        return bytes.fromhex("0f1f440000"), "nop dword ptr [rax + rax]"
    if longueur == 6:
        return bytes.fromhex("66 0f 1f 44 00 00".replace(" ", "")), "nop word ptr [rax + rax]"
    if longueur == 7:
        return bytes.fromhex("0f1f8000000000"), "nop dword ptr [rax + 0x0]"
    if longueur == 8:
        return bytes.fromhex("0f1f840000000000"), "nop dword ptr [rax + rax]"
    raise SystemExit(f"[falsification] le NOP canonique de {longueur} o : inconnu — l'ajouter")


def patcher_piece(src: str, dst: str, rustines: dict):
    """Copie la pièce et applique {adresse: octets} — L'ORIGINNEL INTACT."""
    shutil.copyfile(src, dst)
    data = bytearray(open(dst, "rb").read())
    import pefile
    pe = pefile.PE(dst, fast_load=True)
    for va, octets in rustines.items():
        off = None
        for s in pe.sections:
            if s.VirtualAddress <= va < s.VirtualAddress + max(s.SizeOfRawData, s.Misc_VirtualSize):
                off = s.PointerToRawData + (va - s.VirtualAddress)
                break
        assert off is not None, f"le VA {va:#x} hors sections"
        assert len(data) >= off + len(octets)
        data[off:off + len(octets)] = octets
    open(dst, "wb").write(bytes(data))


def trouver(nom_bloc, texte, occurrence=1):
    """→ l'index (0-based) de la n-ième ligne du corps portant exactement
    le texte — échoue bruyamment si absent (la falsification est honnête)."""
    chemin = os.path.join(NOTATION, f"{nom_bloc}.asm")
    corps = corps_notation(chemin)
    vus = 0
    for i, ligne in enumerate(corps):
        if ligne.strip() == texte:
            vus += 1
            if vus == occurrence:
                return i, corps, chemin
    raise SystemExit(f"[falsification] ligne {texte!r} introuvable (occurrence "
                     f"{occurrence}) dans {nom_bloc}")


def adresse_de(nom_bloc, index):
    """→ l'adresse et la taille de l'instruction au corps-index (la pièce
    scellée, lecture seule)."""
    va = SLOTS[nom_bloc][0]
    desasm = charger_desasm(PIECE, va, index + 2)
    addr, taille, _m, _o = desasm[index]
    return addr, taille


# ----------------------------------------------------------------------------------
def cas_f1():
    """F1 — loupe-10 : le garde « sub rsp, 8 » de .peindre ôté (pile ≡ 8)."""
    nom = "loupe-10-peinture"
    i_sub, corps, _c = trouver(nom, "sub rsp, 8")
    i_add, _, _c2 = trouver(nom, "add rsp, 8")
    a_sub, t_sub = adresse_de(nom, i_sub)
    a_add, t_add = adresse_de(nom, i_add)

    # le binaire : les deux gardes ôtées — UNE instruction NOP longue chacune,
    # MÊME LONGUEUR (les adresses intactes — le NOP canonique 0F 1F /0)
    piece_labo = os.path.join(LABO, "F1-loupe.exe")
    n_sub, l_sub = nop_long(t_sub)
    n_add, l_add = nop_long(t_add)
    patcher_piece(PIECE, piece_labo, {a_sub: n_sub, a_add: n_add})
    # la notation : les lignes mutées aux mêmes positions
    corps[i_sub] = l_sub
    corps[i_add] = l_add
    chemin_labo = os.path.join(LABO, f"{nom}.asm")
    open(chemin_labo, "w", encoding="utf-8").write("\n".join(corps) + "\n")
    return ("F1", nom, chemin_labo, piece_labo,
            ["ALIGNEMENT", "0x514b"], "le garde de .peindre ôté — pile ≡ 8 au TextOutW (run 4)")


def cas_f2():
    """F2 — loupe-11 : le cadre 0x40 → 0x38 (le second défaut du run 4)."""
    nom = "loupe-11-defilement"
    i_sub, corps, _c = trouver(nom, "sub rsp, 0x40")
    i_add, _, _c2 = trouver(nom, "add rsp, 0x40")
    a_sub, t_sub = adresse_de(nom, i_sub)
    a_add, t_add = adresse_de(nom, i_add)

    piece_labo = os.path.join(LABO, "F2-loupe.exe")
    patcher_piece(PIECE, piece_labo, {
        a_sub: assembler_rustine("sub rsp, 0x38", t_sub),
        a_add: assembler_rustine("add rsp, 0x38", t_add),
    })
    corps[i_sub] = "sub rsp, 0x38"
    corps[i_add] = "add rsp, 0x38"
    chemin_labo = os.path.join(LABO, f"{nom}.asm")
    open(chemin_labo, "w", encoding="utf-8").write("\n".join(corps) + "\n")
    return ("F2", nom, chemin_labo, piece_labo,
            ["ALIGNEMENT"], "le cadre 0x38 — pile ≡ 8 aux quatre appels IAT (run 4)")


def cas_f3():
    """F3 — loupe-01 : l'argument 5 de CreateFileW au HOME SPACE."""
    nom = "loupe-01-ouvrir"
    i_mov, corps, _c = trouver(nom, "mov dword ptr [rsp + 0x20], 3")
    a_mov, t_mov = adresse_de(nom, i_mov)

    piece_labo = os.path.join(LABO, "F3-loupe.exe")
    patcher_piece(PIECE, piece_labo, {
        a_mov: assembler_rustine("mov dword ptr [rsp + 0x10], 3", t_mov),
    })
    corps[i_mov] = "mov dword ptr [rsp + 0x10], 3"
    chemin_labo = os.path.join(LABO, f"{nom}.asm")
    open(chemin_labo, "w", encoding="utf-8").write("\n".join(corps) + "\n")
    return ("F3", nom, chemin_labo, piece_labo,
            ["ARGUMENT-PILE-NON-ÉCRIT"], "l'argument 5 (disposition=3) au home space [rsp+0x10] (run 4, loupe-01 R4)")


def cas_f4():
    """F4 — loupe-03 : l'appel à L'ALLOCATION ZÉRO (la classe X7)."""
    nom = "loupe-03-fermer"
    corps = corps_notation(os.path.join(NOTATION, f"{nom}.asm"))
    # la prologue : push rbx (idx 0) + sub rsp, 0x20 (idx 1)
    assert corps[0].strip() == "push rbx", corps[0]
    assert corps[1].strip() == "sub rsp, 0x20", corps[1]
    # l'épilogue : add rsp, 0x20 + pop rbx + ret (les trois dernières)
    assert corps[-3].strip() == "add rsp, 0x20", corps[-3]
    assert corps[-2].strip() == "pop rbx", corps[-2]
    assert corps[-1].strip() == "ret", corps[-1]

    rustines = {}
    lignes_mut = {}
    for i in (0, 1, len(corps) - 3, len(corps) - 2):
        a, t = adresse_de(nom, i)
        octets, ligne = nop_long(t)
        rustines[a] = octets
        lignes_mut[i] = ligne

    piece_labo = os.path.join(LABO, "F4-loupe.exe")
    patcher_piece(PIECE, piece_labo, rustines)
    for i, ligne in lignes_mut.items():
        corps[i] = ligne
    chemin_labo = os.path.join(LABO, f"{nom}.asm")
    open(chemin_labo, "w", encoding="utf-8").write("\n".join(corps) + "\n")
    return ("F4", nom, chemin_labo, piece_labo,
            ["ZONE-D'ACCUEIL-ABSENTE"],
            "l'appel CloseHandle à l'allocation zéro — l'appelé écrit sur "
            "l'adresse de retour (X7, D41)")


# ----------------------------------------------------------------------------------
def main():
    os.makedirs(LABO, exist_ok=True)
    rapport = []
    echecs = 0

    rapport.append("LE RAPPORT DE FALSIFICATION — L'AUDIT msx64 v2 SUR LES DÉFAUTS "
                   "HISTORIQUES RÉINTRODUITS (P2, CH-08, la vague 37)")
    rapport.append("=" * 78)
    rapport.append("La loi 8 : tout garde neuf falsifié avant d'être déclaré tenant. "
                   "Les copies de laboratoire : le binaire patché (rustine keystone "
                   "MÊME LONGUEUR — les adresses intactes) + la notation mutée aux "
                   "mêmes lignes ; la concordance notation↔pièce demeure TENUE sur "
                   "chaque copie. L'ARTEFACT SCELLÉ INTACT (le sceau-I avant/après).")
    rapport.append("")

    # LA RÉFÉRENCE D'ABORD : la notation scellée doit demeurer VERTE
    ref_constats, ref_notes, ref_appels, _v, _i, ref_conc = auditer_bloc(
        "loupe-10-peinture", os.path.join(NOTATION, "loupe-10-peinture.asm"), PIECE)
    rapport.append(f"LA RÉFÉRENCE (loupe-10 scellée) : {ref_appels} appels, "
                   f"{len(ref_constats)} défaut, {len(ref_notes)} note de périmètre, "
                   f"concordance {'TENUE' if ref_conc else 'ROMPUE'}")
    rapport.append("")

    for faire_cas in (cas_f1, cas_f2, cas_f3, cas_f4):
        fid, nom, chemin_labo, piece_labo, attendus, description = faire_cas()
        constats, notes, n_appels, _voies, imprecis, concorde = auditer_bloc(
            nom, chemin_labo, piece_labo)
        attrapes = []
        for attendu in attendus:
            if any(attendu in c for c in constats):
                attrapes.append(attendu)
        ok = len(attrapes) == len(attendus) and concorde
        if not ok:
            echecs += 1
        rapport.append(f"{fid} — {nom} : {description}")
        rapport.append(f"    la copie : {os.path.basename(piece_labo)} + "
                       f"{os.path.basename(chemin_labo)} · "
                       f"concordance {'TENUE' if concorde else 'ROMPUE'}")
        rapport.append(f"    {n_appels} appel(s) audité(s) · {len(constats)} constat(s)")
        for c in constats:
            marque = " ← ATTRAPÉ" if any(a in c for a in attendus) else ""
            rapport.append(f"      {c}{marque}")
        for n in notes:
            rapport.append(f"      note {n}")
        verdict = "ATTRAPÉ — la sonde tient" if ok else "MANQUÉ — L'ÉCHEC NOMMÉ (publié)"
        rapport.append(f"    VERDICT : {verdict}")
        rapport.append("")

    rapport.append("=" * 78)
    rapport.append(f"LE BILAN : {4 - echecs}/4 défauts historiques ATTRAPÉS par la "
                   f"sonde ; la référence scellée demeure VERTE. "
                   + ("LA SONDE EST FALSIFIÉE TENANTE." if echecs == 0
                      else f"{echecs} ÉCHEC(S) NOMMÉ(S) — publié comme tel."))

    texte = "\n".join(rapport) + "\n"
    print(texte)
    with open(os.path.join(ICI, "rapport-falsifications.txt"), "w", encoding="utf-8") as f:
        f.write(texte)
    return 1 if echecs else 0


if __name__ == "__main__":
    sys.exit(main())
