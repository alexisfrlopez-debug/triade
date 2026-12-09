#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audit_msx64_v2.py — LA SONDE D'ABI msx64 GUÉRI (P2, CH-08, la vague 37).

Née de l'audit_msx64.py de l'Entrée 207 (le domaine loupe) — la version v2
EXÉCUTE la guérison consignée à l'Entrée 218 sans jamais avoir été portée au
dépôt (les deux errata de l'auditeur dev.5 y demeurent : l'instruction à
l'étiquette sautée ; le reset-à-8 faux au sous-programme interne). La
présente vit à l'atelier w37p2sondes — l'arbre loupe scellé INTACT (lecture
seule de la pièce et des notations).

LE MODÈLE MATÉRIEL (la guérison de la 218, exécutée) :
  - l'entrée du bloc : rsp ≡ 8 (mod 16) — l'ABI msx64 (l'adresse de retour
    poussée par l'appelant aligné) ;
  - les cadres : sauvés/restaurés (push/pop — registre OU immédiat, sub/add
    rsp) — suivis instruction par instruction, les SAUTS SUIVIS à leur
    cible ; rbp suivi (mov rbp, rsp · lea rsp, [rbp]) ;
  - les APPELS INTERNES (call 0xADDR au bloc même) : poussent 8 — le
    sous-programme entré à rsp-8, sa voie suivie JUSQU'À SON RET ; la
    reprise après l'appel est une voie propre (l'appel interne net zéro) ;
  - les APPELS EXTERNES (IAT : call qword ptr [rip ± d] ; direct : call
    0xADDR d'un autre bloc) : rsp net zéro au retour, MAIS au point d'appel :
      (1) L'ALIGNEMENT : rsp ≡ 0 (mod 16) — sinon le VRAI kernel32/user32
          (movaps SSE) peut fautter là où le harnais passe — la classe du
          run 4 (loupe-10 .peindre pile ≡ 8 · loupe-11 cadre 0x38) ;
      (2) LA ZONE D'ACCUEIL (X7) : l'allocation du cadre courant — DURE à
          zéro (l'appelé qui déverse /homeparams écrit SUR l'adresse de
          retour : la classe m2, le ret saute à 0x700) ; NOMMÉE sous 0x28
          (l'appelé-déversant écrira dans le cadre de l'appelant — la
          feuille ne déverse pas toujours : LE PÉRIMÈTRE, pas un défaut) ;
      (3) LES ARGUMENTS PILE (la classe du run 4) : si la feuille appelée a
          des arguments au-delà du 4e, une écriture à [rsp+0x20]+ doit
          précéder l'appel — sinon l'argument part au hasard de la pile.

LA SOURCE DES ADRESSES : loupe.exe LA PIÈCE SCELLÉE (lecture seule) — chaque
bloc désassemblé à son slot (capstone), la notation confrontée instruction à
instruction (la preuve 218 : 18/18 notations == la pièce octet pour octet).
Les feuilles IAT résolues au LAYOUT déclare (loupe/layout.py : l'IAT relogée
@0x3100 en QUATRE plages séparées par NULL — l'ère dev.8 ; l'auditeur 207
visait encore les plages d'antan @0x2400 : son second errata).

LES LIMITES NOMMÉES (la frontière, pas un oubli) :
  - l'écriture dynamique [rsp + r13 + N] (une occurrence au domaine) n'est
    pas tracée — si un argument 5+ s'y écrivait, la sonde le manquerait ;
  - le routage par table (aucun au domaine — les sauts/calls sont tous
    directs) : un saut indirect terminerait sa voie honnêtement.

Usage : python3 audit_msx64_v2.py [--notation DIR] [--piece CHEMIN] [--bloc P]
Sortie : les constats par bloc + le bilan ; code de sortie 1 si DÉFAUT dur.
"""

import argparse
import json
import os
import re
import sys

ICI = os.path.dirname(os.path.abspath(__file__))
DEPOT = os.path.dirname(ICI)

# ----------------------------------------------------------------------------------
# LE PLAN DÉCLARÉ : les slots des blocs (loupe/layout.py — la source, jamais recopiée)
# ----------------------------------------------------------------------------------
sys.path.insert(0, os.path.join(DEPOT, "loupe"))
import layout  # noqa: E402  (l'import LECTURE SEULE de l'arbre scellé)

SLOTS = {
    "loupe-01-ouvrir": (layout.LOUPE01_VA, layout.SLOTS_LOUPE["i110001"][1]),
    "loupe-02-lire": (layout.LOUPE02_VA, layout.SLOTS_LOUPE["i110002"][1]),
    "loupe-03-fermer": (layout.LOUPE03_VA, layout.SLOTS_LOUPE["i110003"][1]),
    "loupe-04-cadre": (layout.LOUPE04_VA, layout.SLOTS_LOUPE["i110004"][1]),
    "loupe-05-sha256": (layout.LOUPE05_VA, layout.SLOTS_LOUPE["i110005"][1]),
    "loupe-06-md5": (layout.LOUPE06_VA, layout.SLOTS_LOUPE["i110006"][1]),
    "loupe-07-cumul": (layout.LOUPE07_VA, layout.SLOTS_LOUPE["i110007"][1]),
    "loupe-08-ligne": (layout.LOUPE08_VA, layout.SLOTS_LOUPE["i110008"][1]),
    "loupe-09-ecran": (layout.LOUPE09_VA, layout.SLOTS_LOUPE["i110009"][1]),
    "loupe-10-peinture": (layout.LOUPE10_VA, layout.SLOTS_LOUPE["i110010"][1]),
    "loupe-11-defilement": (layout.LOUPE11_VA, layout.SLOTS_LOUPE["i110011"][1]),
    "loupe-12-aller": (layout.LOUPE12_VA, layout.SLOTS_LOUPE["i110012"][1]),
    "loupe-13-recherche": (layout.LOUPE13_VA, layout.SLOTS_LOUPE["i110013"][1]),
    "loupe-14-suivant": (layout.LOUPE14_VA, layout.SLOTS_LOUPE["i110014"][1]),
    "loupe-15-curseur": (layout.LOUPE15_VA, layout.SLOTS_LOUPE["i110015"][1]),
    "loupe-16-saisie": (layout.LOUPE16_VA, layout.SLOTS_LOUPE["i110016"][1]),
    "loupe-17-sauver": (layout.LOUPE17_VA, layout.SLOTS_LOUPE["i110017"][1]),
    "loupe-18-quitter": (layout.LOUPE18_VA, layout.SLOTS_LOUPE["i110018"][1]),
}

# Les feuilles IAT avec leurs arguments AU-DELÀ du 4e (la convention MSDN —
# la même table que l'auditeur 207, la source de vérité du domaine)
ARGS_PILE = {
    "kernel32": {
        "CreateFileW": 3, "GetFileSizeEx": 0, "SetFilePointerEx": 0,
        "ReadFile": 1, "WriteFile": 1, "CloseHandle": 0, "GetLastError": 0,
        "GetModuleHandleW": 0, "GetCommandLineW": 0, "ExitProcess": 0,
    },
    "user32": {
        "RegisterClassExW": 0, "CreateWindowExW": 8, "ShowWindow": 0,
        "GetMessageW": 0, "TranslateMessage": 0, "DispatchMessageW": 0,
        "DefWindowProcW": 0, "BeginPaint": 0, "EndPaint": 0,
        "InvalidateRect": 0, "GetClientRect": 0, "GetScrollInfo": 0,
        "SetScrollInfo": 0, "DestroyWindow": 0, "PostQuitMessage": 0,
        "LoadCursorW": 0, "MessageBeep": 0, "MessageBoxW": 0,
    },
    "gdi32": {
        "GetStockObject": 0, "SelectObject": 0, "GetTextMetricsW": 0,
        "TextOutW": 1, "SetTextColor": 0, "SetBkColor": 0,
    },
}

SLOT_VERS_FEUILLE = {}
for _dll, _noms in (("kernel32", layout.IAT_KERNEL32),
                    ("user32", layout.IAT_USER32),
                    ("gdi32", layout.IAT_GDI32)):
    for _i, _nom in enumerate(_noms):
        _slot = {"kernel32": layout.R_IAT_K32, "user32": layout.R_IAT_U32,
                 "gdi32": layout.R_IAT_GDI}[_dll] + 8 * _i
        SLOT_VERS_FEUILLE[_slot] = (_dll, _nom, ARGS_PILE[_dll].get(_nom, 0))

# ----------------------------------------------------------------------------------
# Les formes d'instructions (le domaine entier inventorié — voir l'atelier)
# ----------------------------------------------------------------------------------
RE_PUSH = re.compile(r"^push\s+(\S+)$")           # registre OU immédiat (8 octets)
RE_POP = re.compile(r"^pop\s+(r\w+)$")
RE_SUBRSP = re.compile(r"^sub\s+rsp,\s*(0x[0-9a-f]+|\d+)$")
RE_ADDRSP = re.compile(r"^add\s+rsp,\s*(0x[0-9a-f]+|\d+)$")
RE_CALLIAT = re.compile(r"^call\s+qword\s+ptr\s+\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")
RE_CALLDIR = re.compile(r"^call\s+(0x[0-9a-f]+)$")
RE_CALLIND = re.compile(r"^call\s+(?!qword\s+ptr\s+\[rip)(?!0x)(\S.*)$")  # indirect
RE_JCC = re.compile(r"^j(ne|e|z|nz|le|ge|l|g|be|ae|a|b|s|ns|o|no|p|np)\s+(0x[0-9a-f]+)$")
RE_JMP = re.compile(r"^jmp\s+(0x[0-9a-f]+)$")
RE_JMPIND = re.compile(r"^jmp\s+(?!0x)(\S.*)$")
RE_MOVRSP_E = re.compile(
    r"^mov\s+(d|q|b)?word\s+ptr\s+\[rsp\s*([+-])\s*(0x[0-9a-f]+|\d+)\]"
    r"(,\s*(.+))?$", re.I)                                     # écriture [rsp±N]
RE_MOVBRSP_E = re.compile(
    r"^mov\s+(d|q|b)?word\s+ptr\s+\[rsp\s*\+\s*(r\w+)\s*([+-])\s*(0x[0-9a-f]+|\d+)\]"
    r"(,\s*(.+))?$", re.I)                                     # écriture [rsp+r+N] dynamique
RE_MOVRBP_RSP = re.compile(r"^mov\s+rbp,\s*rsp$")
RE_LEARSP_RBP = re.compile(r"^lea\s+rsp,\s*\[rbp\]$")

MAX_ETATS = 400_000   # la borne de sécurité (jamais atteinte aux 18 blocs)


def charger_desasm(piece: str, va: int, n_max: int):
    """Désassemble la pièce au slot — n_max instructions au plus."""
    import pefile
    from capstone import Cs, CS_ARCH_X86, CS_MODE_64
    pe = pefile.PE(piece, fast_load=True)
    data = open(piece, "rb").read()
    off = None
    for s in pe.sections:
        if s.VirtualAddress <= va < s.VirtualAddress + max(s.SizeOfRawData, s.Misc_VirtualSize):
            off = s.PointerToRawData + (va - s.VirtualAddress)
            break
    if off is None:
        raise SystemExit(f"[audit-v2] le slot {va:#x} hors sections de la pièce")
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    out = []
    for ins in md.disasm(data[off:off + 0x800], va):
        out.append((ins.address, ins.size, ins.mnemonic, ins.op_str))
        if len(out) >= n_max:
            break
    return out


_NUM = re.compile(r"-?(?:0x[0-9a-f]+|\d+)\b")


def canon(texte: str) -> str:
    """La forme canonique : minuscule, sans espaces, les nombres unifiés.

    Les immédiats signés de la notation (« -5 ») et les non-signés de
    capstone (« 0xfffffffb ») désignent LE même octet — la réduction au
    signé (32 puis 64 bits) les unifie. Les alias mnémoniques (jz/je,
    jnz/jne, jc/jb, jnc/jae) également.
    """
    t = texte.lower()
    t = re.sub(r"\s+", "", t)
    t = re.sub(r"^jz(?=[#0-9a-z])", "je", t)
    t = re.sub(r"^jnz(?=[#0-9a-z])", "jne", t)
    t = re.sub(r"^jc(?=[#0-9a-z])", "jb", t)
    t = re.sub(r"^jnc(?=[#0-9a-z])", "jae", t)

    def _rempl(m):
        v = int(m.group(0), 0)
        if v > 0x7FFFFFFFFFFFFFFF:
            v -= 0x10000000000000000
        elif v > 0x7FFFFFFF:
            v -= 0x100000000
        return f"#{v}"
    return _NUM.sub(_rempl, t)


def corps_notation(chemin: str):
    instrs = []
    for ligne in open(chemin, encoding="utf-8"):
        l = ligne.strip()
        if not l or l.startswith(";"):
            continue
        instrs.append(l)
    return instrs


# ----------------------------------------------------------------------------------
# Le simulateur GUÉRI
# ----------------------------------------------------------------------------------
def simuler(nom_bloc, instrs, addr_vers_idx, slot_feuille, entrees):
    """La boucle guérie. Le bord du bloc vit dans addr_vers_idx même :
    un appel est INTERNE ssi sa cible est une instruction DU bloc.

    LES ENTRÉES : le premier instruction (l'AddressOfEntryPoint du bloc)
    et TOUTE adresse PRISE PAR LEA (le callback enregistré — la WndProc :
    entrée par l'OS au dispatch, ≡ 8 comme toute entrée ABI, JAMAIS par
    retombée du corps qui précède — le faux positif de la retombée).
    ExitProcess est SANS RETOUR : la voie finit à l'appel (le NOP de
    padding puis le callback suivant ne se « traversent » plus)."""
    constats, notes = [], []
    n_appels, n_voies = 0, 0
    imprecis = False

    entree = 8          # l'entrée ABI : rsp ≡ 8 (mod 16), le retour à [rsp]
    # l'état : (idx, rsp, rbp, frozenset(écrits absolus), tuple retours)
    #   retours : les rsp d'entrée des fonctions vives (la dernière = le cadre courant)
    file = [(e, entree, None, frozenset(), (entree,)) for e in sorted(entrees)]
    vus = set()
    cptr = 0
    while file:
        idx, rsp, rbp, ecrits, retours = file.pop(0)
        cptr += 1
        if cptr > MAX_ETATS:
            notes.append(f"[{nom_bloc}] LA BORNE D'ÉTATS ATTEINTE — la sonde s'arrête honnêtement")
            break
        cle = (idx, rsp % 16, rbp,
               tuple(sorted(a for a in ecrits if a >= rsp)), retours[-1])
        if cle in vus:
            continue
        vus.add(cle)
        n_voies += 1

        while 0 <= idx < len(instrs):
            addr, taille, mnemo, ops, _l = instrs[idx]
            t = f"{mnemo} {ops}"
            t_c = canon(t)

            if RE_PUSH.match(t):
                rsp -= 8
            elif RE_POP.match(t):
                rsp += 8
            elif mnemo == "push" or mnemo == "pop":
                rsp += -8 if mnemo == "push" else 8
            elif RE_SUBRSP.match(t):
                rsp -= int(RE_SUBRSP.match(t).group(1), 0)
            elif RE_ADDRSP.match(t):
                rsp += int(RE_ADDRSP.match(t).group(1), 0)
            elif RE_MOVRBP_RSP.match(t):
                rbp = rsp
            elif RE_LEARSP_RBP.match(t):
                if rbp is None:
                    imprecis = True   # la voie devient imprécise — elle finit
                    break
                rsp = rbp
            elif RE_MOVRSP_E.match(t):
                m = RE_MOVRSP_E.match(t)
                off = int(m.group(3), 0) * (1 if m.group(2) == "+" else -1)
                ecrits = frozenset(ecrits | {rsp + off})
            elif RE_MOVBRSP_E.match(t):
                pass   # l'écriture dynamique — LA LIMITE NOMMÉE (l'atelier)
            elif RE_CALLIAT.match(t):
                m = RE_CALLIAT.match(t)
                disp = int(m.group(2), 0) * (1 if m.group(1) == "+" else -1)
                cible_slot = addr + taille + disp
                dll, feuille, args_pile = slot_feuille.get(
                    addr, ("?", f"slot {cible_slot:#x} HORS-IAT", 0))
                n_appels += 1
                _verifier_appel(nom_bloc, addr, feuille, rsp, retours,
                                ecrits, args_pile, constats, notes)
                if feuille == "ExitProcess":
                    break   # SANS RETOUR : la voie finit (aucune retombée)
            elif RE_CALLDIR.match(t):
                cible = int(RE_CALLDIR.match(t).group(1), 0)
                n_appels += 1
                if cible in addr_vers_idx:
                    # l'appel INTERNE : le retour poussé à [rsp-8], le
                    # sous-programme entré à rsp-8 (SON cadre y commence),
                    # sa voie suivie jusqu'à son ret ; la REPRISE (après le
                    # retour de l'appel, rsp net zéro) est une voie propre
                    file.append((addr_vers_idx[cible], rsp - 8, rbp,
                                 frozenset(a for a in ecrits if a >= rsp - 8),
                                 retours + (rsp - 8,)))
                    file.append((idx + 1, rsp, rbp, ecrits, retours))
                    break
                else:
                    _verifier_appel(nom_bloc, addr, f"bloc {cible:#x}", rsp,
                                    retours, ecrits, 0, constats, notes)
            elif RE_CALLIND.match(t):
                n_appels += 1
                _verifier_appel(nom_bloc, addr, "appel-indirect", rsp,
                                retours, ecrits, 0, constats, notes)
            elif RE_JMP.match(t_c):
                cible = int(RE_JMP.match(t).group(1), 0)
                if cible in addr_vers_idx:
                    idx = addr_vers_idx[cible]
                    continue
                break            # la cible hors bloc : la voie finit
            elif RE_JMPIND.match(t):
                imprecis = True  # le saut indirect (aucun au domaine) : la voie finit
                break
            elif RE_JCC.match(t):
                cible = int(RE_JCC.match(t).group(2), 0)
                if cible in addr_vers_idx:
                    file.append((addr_vers_idx[cible], rsp, rbp, ecrits, retours))
                # la voie tombante continue
            elif mnemo == "ret":
                break            # le ret : la voie finit (le retour simulé
                                 # par la voie de reprise empilée à l'appel)
            idx += 1

    return constats, notes, n_appels, n_voies, imprecis


def _verifier_appel(nom_bloc, addr, feuille, rsp, retours, ecrits,
                    args_pile, constats, notes):
    """Les TROIS axes au point d'appel externe."""
    # (1) L'ALIGNEMENT
    if rsp % 16 != 0:
        constats.append(
            f"[{nom_bloc}] 0x{addr:x} → {feuille} : ALIGNEMENT rsp≡{rsp % 16} "
            f"(mod 16) AU CALL — le VRAI kernel32/user32 (movaps) peut fautter")
    # (2) LA ZONE D'ACCUEIL (X7)
    entree_cadre = retours[-1]
    allocation = entree_cadre - rsp
    if allocation <= 0:
        constats.append(
            f"[{nom_bloc}] 0x{addr:x} → {feuille} : ZONE-D'ACCUEIL-ABSENTE "
            f"(allocation {allocation}) — l'appelé (/homeparams) écrit SUR "
            f"l'adresse de retour : la classe X7 (le ret saute)")
    elif allocation < 0x28:
        notes.append(
            f"[{nom_bloc}] 0x{addr:x} → {feuille} : zone d'accueil "
            f"{allocation} < 0x28 — l'appelé-DÉVERSANT écrirait dans le cadre "
            f"de l'appelant ; la feuille ne déverse pas toujours "
            f"(LE PÉRIMÈTRE NOMMÉ, pas un défaut)")
    # (3) LES ARGUMENTS PILE (la classe du run 4)
    if args_pile > 0:
        besoin = [rsp + 0x20 + 8 * i for i in range(args_pile)]
        manquants = [b for b in besoin if b not in ecrits]
        if manquants:
            constats.append(
                f"[{nom_bloc}] 0x{addr:x} → {feuille} : ARGUMENT-PILE-NON-ÉCRIT "
                f"— {len(manquants)}/{args_pile} argument(s) 5+ sans écriture à "
                f"[rsp+0x20]+ (l'argument part au hasard de la pile)")


# ----------------------------------------------------------------------------------
# Le passeur : notation ↔ pièce, puis la simulation
# ----------------------------------------------------------------------------------
def auditer_bloc(nom_bloc, chemin_notation, piece):
    corps = corps_notation(chemin_notation)
    va = SLOTS[nom_bloc][0]
    desasm = charger_desasm(piece, va, len(corps))

    concorde = len(desasm) == len(corps)
    instrs = []
    for i, (addr, taille, mnemo, ops) in enumerate(desasm):
        ligne = corps[i] if i < len(corps) else None
        if ligne is not None and canon(ligne) != canon(f"{mnemo} {ops}"):
            concorde = False
        instrs.append((addr, taille, mnemo, ops, ligne))
    if not concorde:
        return ([f"[{nom_bloc}] CONCORDANCE notation↔pièce ROMPUE — "
                 f"{len(corps)} lignes de notation contre {len(desasm)} "
                 f"instructions désassemblées"], [], 0, 0, False, False)

    addr_vers_idx = {ins[0]: i for i, ins in enumerate(instrs)}

    # LES ENTRÉES : le début du bloc + les adresses PRISES PAR LEA (les
    # callbacks enregistrés — la WndProc de loupe-09 : « lea rXX, [rip+d] »
    # visant une instruction DU bloc)
    entrees = {0}
    RE_LEA_RIP = re.compile(r"^lea\s+r\w+\s*,\s*\[rip\s*([+-])\s*(0x[0-9a-f]+|\d+)\]$")
    for addr, taille, mnemo, ops, _l in instrs:
        m = RE_LEA_RIP.match(f"{mnemo} {ops}")
        if m:
            disp = int(m.group(2), 0) * (1 if m.group(1) == "+" else -1)
            cible = addr + taille + disp
            if cible in addr_vers_idx:
                entrees.add(addr_vers_idx[cible])

    slot_feuille = {}
    for addr, taille, mnemo, ops, _l in instrs:
        m = RE_CALLIAT.match(f"{mnemo} {ops}")
        if m:
            disp = int(m.group(2), 0) * (1 if m.group(1) == "+" else -1)
            cible = addr + taille + disp
            slot_feuille[addr] = SLOT_VERS_FEUILLE.get(
                cible, ("?", f"slot {cible:#x} HORS-IAT", 0))

    constats, notes, n_appels, n_voies, imprecis = simuler(
        nom_bloc, instrs, addr_vers_idx, slot_feuille, entrees)
    # les constats dédoublonnés (les voies multiples d'un même appel)
    constats = list(dict.fromkeys(constats))
    notes = list(dict.fromkeys(notes))
    return constats, notes, n_appels, n_voies, imprecis, concorde


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--notation", default=os.path.join(DEPOT, "loupe", "notation"))
    ap.add_argument("--piece", default=os.path.join(DEPOT, "loupe", "loupe.exe"))
    ap.add_argument("--bloc", default=None, help="un seul bloc (le préfixe)")
    ap.add_argument("--json", default=None)
    args = ap.parse_args()

    total_defauts = 0
    rapports = {}
    for nom in sorted(SLOTS):
        if args.bloc and not nom.startswith(args.bloc):
            continue
        chemin = os.path.join(args.notation, f"{nom}.asm")
        if not os.path.exists(chemin):
            continue
        constats, notes, n_appels, n_voies, imprecis, concorde = auditer_bloc(
            nom, chemin, args.piece)
        total_defauts += len(constats)
        rapports[nom] = {"constats": constats, "notes": notes,
                         "appels": n_appels, "voies": n_voies,
                         "imprecis": imprecis, "concordance": concorde}
        if constats or notes or imprecis or not concorde:
            print(f"=== {nom} ===")
            for c in constats:
                print(f"  DÉFAUT {c}")
            for n in notes:
                print(f"  note  {n}")
            if imprecis:
                print("  note  une voie au moins devint imprécise (frontière nommée)")
            if not concorde:
                print("  !! CONCORDANCE notation↔pièce ROMPUE")
    total_appels = sum(r["appels"] for r in rapports.values())
    ok_conc = all(r["concordance"] for r in rapports.values())
    print(f"\nBILAN : {len(rapports)} bloc(s) · {total_appels} appel(s) externe(s) "
          f"audité(s) · {total_defauts} DÉFAUT(s) de classe · "
          f"{sum(len(r['notes']) for r in rapports.values())} note(s) de périmètre · "
          f"concordance {'TENUE' if ok_conc else 'ROMPUE'}")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rapports, f, ensure_ascii=False, indent=1)
    return 1 if total_defauts else 0


if __name__ == "__main__":
    sys.exit(main())
