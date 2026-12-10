#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""instrument_v61.py — l'atelier réparer v6.1 (q7f3mz8wk).

L'INSTRUMENT CONTRAINT RÉPARÉ : la grammaire canonique de la notation
TPL-ADD (l'atelier 0J7YWZA2H, la vague 16) + LES TROIS RÈGLES
D'ENCODABILITÉ du plan gelé PLAN-REPARATION-V61.md § 2(B) — ce que
keystone/capstone refusent, la grammaire le refuse DÉSORMAIS à la
source :

  (e) L'IMMÉDIAT INEXTENSIBLE — and/or/xor/add/sub/cmp/test à
      destination r64 avec un immédiat ≥ 0x80000000 : REFUS (l'immédiat
      32 bits s'étend par signe au x86-64) ;
  (f) L'ALIGNEMENT PAR LA MÉMOIRE — mov dont un opérande est une
      mémoire à taille nommée : la taille du mot-clé s'accorde à la
      taille du registre de l'autre opérande ;
  (g) LA FORME CANONIQUE DU ROUND-TRIP — rep stosb/stosd/stosq se
      notent en la forme COMPLÈTE canonique de capstone (ex. « rep
      stosb byte ptr [rdi], al ») — la forme nue diverge.

LA CAUSE : trois cibles v6 du corpus v2.1 marquées VERT à la grammaire
furent refusées à la chaîne (« and r14, 0xfffffff0 » · « mov qword
ptr [rbx + 0x48], r13d » · « mov r12, byte ptr [rsp + 0x38] ») —
l'écart d'instrument nommé au manifeste v2.2, la réparation nommée au
plan v6.1.

LE PÉRIMÈTRE NOMMÉ : cette réparation ferme l'écart d'ENCODABILITÉ
(la grammaire admettait ce que keystone refuse). L'écart de règle
INVERSE — le juge accepte les définitions « LBL-xxx : » que la
grammaire canonique refuse (la trouvaille 0J7YWZA2H, 17/24) — demeure
HORS PÉRIMÈTRE : nommé, inchangé, jamais maquillé.
"""
from __future__ import annotations

import re

# --- les registres du domaine (l'énumération fermée — 0J7YWZA2H intact) ---
_GPR64 = ["rax", "rbx", "rcx", "rdx", "rsi", "rdi", "rbp", "rsp"] + [f"r{i}" for i in range(8, 16)]
_GPR32 = ["eax", "ebx", "ecx", "edx", "esi", "edi", "ebp", "esp"] + [f"r{i}d" for i in range(8, 16)]
_GPR8 = ["al", "bl", "cl", "dl", "sil", "dil", "bpl", "spl"] + [f"r{i}b" for i in range(8, 16)]
_XMM = [f"xmm{i}" for i in range(16)]
REGISTRES = set(_GPR64 + _GPR32 + _GPR8 + _XMM)

TAILLES_64 = set(_GPR64) | set(_XMM)
TAILLES_32 = set(_GPR32)
TAILLES_8 = set(_GPR8)

RE_IMMEDIAT = re.compile(r"^-?(0x[0-9a-fA-F]+|\d+)$")
RE_ID = re.compile(r"^(LBL|CST)-(\d{3})$")
RE_ETIQUETTE = re.compile(r"^[a-z][a-z0-9_]*$")
RE_MEMOIRE_AVEC_TAILLE = re.compile(r"^(qword|dword|word|byte) ptr \[(.+)\]$")
RE_MEMOIRE_NUE = re.compile(r"^\[(.+)\]$")

SAUTS = {"jmp", "je", "jne", "jz", "jnz", "ja", "jae", "jb", "jbe",
         "jg", "jge", "jl", "jle", "js", "jns"}
MNEMONIQUES = SAUTS | {"mov", "movzx", "movsx", "cmp", "test", "lea", "call", "ret",
                       "push", "pop", "add", "sub", "xor", "and", "or",
                       "inc", "dec", "neg", "not", "shl", "shr", "sar", "imul",
                       "mul", "div", "cqo", "cdq", "nop", "sete", "setne", "setg"}

# (e) les mnémoniques à immédiat signé-étendu — la destination r64 + un
#     immédiat ≥ 0x80000000 : l'encodage imm32 est IMPOSSIBLE
MNEMOS_IMM_ETENDU = {"and", "or", "xor", "add", "sub", "cmp", "test"}

# (f) la taille des mots-clés mémoire, en bits
TAILLE_MOTS = {"qword": 64, "dword": 32, "word": 16, "byte": 8}

# (g) les formes canoniques du round-trip (capstone) — la liste FERMÉE
FORMES_REP_CANONIQUES = {
    "rep stosb byte ptr [rdi], al",
    "rep stosd dword ptr [rdi], eax",
    "rep stosq qword ptr [rdi], rax",
}


def _est_operande_simple(texte: str):
    """registre | immediat | ID | etiquette-locale"""
    if texte in REGISTRES:
        return "registre"
    if RE_IMMEDIAT.match(texte):
        return "immediat"
    if RE_ID.match(texte):
        return "id"
    if RE_ETIQUETTE.match(texte):
        return "etiquette"
    return None


def _taille_bits(registre: str):
    if registre in TAILLES_64:
        return 64
    if registre in TAILLES_32:
        return 32
    if registre in TAILLES_8:
        return 8
    return None


def _valider_expression(expr: str):
    """L'intérieur des crochets : registre [*k] [+/- registre|immediat]."""
    m = re.match(r"^([a-z0-9]+)(?:\*(2|4|8))?(?:\s*([+-])\s*(.+))?$", expr.strip())
    if not m:
        return False, f"l'expression d'adressage « {expr} » n'est pas canonique"
    base, reste = m.group(1), m.group(4)
    if base not in REGISTRES:
        return False, f"« {base} » n'est pas un registre du domaine"
    if reste is not None and not _est_operande_simple(reste.strip()):
        return False, f"« {reste} » n'est pas un registre ni un immédiat"
    return True, "VERT"


def valider_ligne(ligne: str):
    """-> (ok, motif). TOUT refus est NOMMÉ à la cause."""
    texte = ligne.split(";")[0].strip()
    if not texte:
        return True, "(vide)"

    # (g) LA FORME CANONIQUE DU ROUND-TRIP — rep stosX
    if texte.startswith("rep "):
        if texte in FORMES_REP_CANONIQUES:
            return True, "forme canonique du round-trip"
        return False, ("INTERDIT (g) : « " + texte + " » n'est pas la forme "
                       "canonique du round-trip (capstone) — la forme nue "
                       "diverge (« rep stosb byte ptr [rdi], al »)")

    # la définition d'étiquette locale
    if texte.endswith(":"):
        nom = texte[:-1].strip()
        if not RE_ETIQUETTE.match(nom):
            return False, f"l'étiquette « {nom} » n'est pas un nom local minuscule"
        if nom.startswith(("lbl", "cst")):
            return False, (f"l'étiquette « {nom} » usurpe un ID du dictionnaire — "
                           f"les LBL-xxx ne se DÉFINISSENT pas")
        return True, "définition"

    parties = texte.split(None, 1)
    mnemo = parties[0].lower()
    reste = parties[1].strip() if len(parties) > 1 else ""
    if mnemo not in MNEMONIQUES:
        return False, f"« {mnemo} » n'est pas un mnémonique du domaine"

    if mnemo in SAUTS or mnemo == "call":
        cible = reste.strip()
        if not _est_operande_simple(cible):
            return False, f"la cible « {cible} » n'est ni un ID ni une étiquette"
        if mnemo in SAUTS and _est_operande_simple(cible) == "registre":
            return False, f"« {mnemo} » ne saute pas vers un registre"
        return True, "saut"

    if mnemo in ("ret", "nop", "cqo", "cdq"):
        return (True, "sans opérande") if not reste else (False, f"« {mnemo} » ne prend pas d'opérande")

    if not reste:
        return False, f"« {mnemo} » exige un opérande"

    operandes = [o.strip() for o in reste.split(",")]
    if len(operandes) > 2:
        return False, f"{len(operandes)} opérandes (deux au plus)"

    types = []
    for op in operandes:
        m = RE_MEMOIRE_AVEC_TAILLE.match(op)
        if m:
            ok, motif = _valider_expression(m.group(2))
            if not ok:
                return False, motif
            types.append(("memoire", m.group(1)))
            continue
        if RE_MEMOIRE_NUE.match(op):
            return False, (f"la mémoire NUE « {op} » est REFUSÉE — la taille doit être "
                           f"nommée (« qword ptr […] »)")
        t = _est_operande_simple(op)
        if not t:
            return False, f"« {op} » n'est ni un registre, ni une mémoire, ni un immédiat, ni un ID"
        types.append((t, None))

    # --- LES QUATRE INTERDITS DE FORME (0J7YWZA2H INTACTS) ---
    # (a) aucun cmp/test mémoire-à-mémoire
    if mnemo in ("cmp", "test"):
        nb_memoire = sum(1 for t, _ in types if t == "memoire")
        if nb_memoire > 1:
            return False, "INTERDIT (a) : un opérande mémoire AU PLUS par cmp/test"
    # (b) aucun movzx registre-64 vers registre-64
    if mnemo == "movzx":
        src = operandes[-1].strip()
        if src in TAILLES_64:
            return False, (f"INTERDIT (b) : movzx registre-64 → registre-64 "
                           f"« {src} » (la source doit être 32 bits ou moins)")
    # (c) aucun désalignement de taille dans mov registre-registre
    if mnemo == "mov" and len(types) == 2 and all(t == "registre" for t, _ in types):
        a, b = operandes[0].strip(), operandes[1].strip()
        ta, tb = _taille_bits(a), _taille_bits(b)
        if ta != tb:
            return False, (f"INTERDIT (c) : « mov {a}, {b} » désaligne les tailles "
                           f"({ta} vs {tb})")
    # (d) aucun symbole en clair
    for op in operandes:
        m = RE_MEMOIRE_AVEC_TAILLE.match(op)
        candidats = [m.group(2)] if m else [op]
        for c in candidats:
            c_sans_id = re.sub(r"\b(?:LBL|CST)-\d{3}\b", " ", c)
            for jeton in re.split(r"[\[\]\s+*]", c_sans_id):
                if jeton and not (jeton in REGISTRES or RE_IMMEDIAT.match(jeton)
                                  or RE_ID.match(jeton) or RE_ETIQUETTE.match(jeton)):
                    return False, (f"INTERDIT (d) : « {jeton} » est un symbole en clair — "
                                   f"la VALEUR NUMÉRIQUE ou l'ID du dictionnaire, rien d'autre")

    # --- LES TROIS RÈGLES D'ENCODABILITÉ v6.1 (le plan § 2(B)) ---
    # (e) L'IMMÉDIAT INEXTENSIBLE — destination r64, immédiat ≥ 0x80000000
    if mnemo in MNEMOS_IMM_ETENDU and len(operandes) == 2:
        dest, src = operandes[0].strip(), operandes[1].strip()
        if dest in TAILLES_64 and RE_IMMEDIAT.match(src):
            v = int(src, 0)
            if 0x80000000 <= v <= 0xFFFFFFFF:
                return False, ("INTERDIT (e) : « " + texte[:52] + " » — l'immédiat "
                               f"« {src} » (≥ 0x80000000) est INEXTENSIBLE pour un "
                               "opérande 64 bits (l'immédiat 32 bits s'étend par "
                               "signe au x86-64 — écris le registre 32 bits "
                               "« " + dest.replace('r', 'r', 1) + "d » ou la forme signée)")
    # (f) L'ALIGNEMENT PAR LA MÉMOIRE — mov : la taille nommée = la taille du registre
    if mnemo == "mov" and len(operandes) == 2:
        m0 = RE_MEMOIRE_AVEC_TAILLE.match(operandes[0])
        m1 = RE_MEMOIRE_AVEC_TAILLE.match(operandes[1])
        if m0 and not m1 and operandes[1].strip() in REGISTRES:
            tm, tr = TAILLE_MOTS[m0.group(1)], _taille_bits(operandes[1].strip())
            if tm != tr:
                return False, (f"INTERDIT (f) : « {texte[:52]} » — la mémoire "
                               f"{m0.group(1)} ({tm} bits) et le registre "
                               f"« {operandes[1].strip()} » ({tr} bits) "
                               "désalignent les tailles PAR LA MÉMOIRE")
        if m1 and not m0 and operandes[0].strip() in REGISTRES:
            tm, tr = TAILLE_MOTS[m1.group(1)], _taille_bits(operandes[0].strip())
            if tm != tr:
                return False, (f"INTERDIT (f) : « {texte[:52]} » — le registre "
                               f"« {operandes[0].strip()} » ({tr} bits) et la mémoire "
                               f"{m1.group(1)} ({tm} bits) désalignent les tailles "
                               "PAR LA MÉMOIRE (movzx/movsx est le mnémonique du "
                               "chargement étroit)")
    return True, "VERT"


def valider_corps(texte: str):
    """-> (ok, [(num_ligne, ligne, motif)]) — les refus NOMMÉS ligne par ligne."""
    refus = []
    for n, ligne in enumerate(texte.splitlines(), 1):
        ok, motif = valider_ligne(ligne)
        if not ok:
            refus.append((n, ligne, motif))
    return (not refus), refus


def autotest() -> int:
    print("=== L'AUTOTEST DE L'INSTRUMENT v6.1 (q7f3mz8wk) ===")
    tests = []

    # --- LES 8 CONTRÔLES D'ORIGINE (0J7YWZA2H INTACTS) ---
    vert = """
mov r12, qword ptr [rbx + 520]
cmp r13, 15
je LBL-005
mov r10d, dword ptr [rcx + 8]
call CST-002
boucle:
mov qword ptr [rcx + 16], rax
fin:
ret
""".strip()
    ok, refus = valider_corps(vert)
    print(f"  [1] le corps VALIDE (7 lignes)          : {'VERT' if ok else 'ROUGE'}")
    if not ok:
        for n, l, m in refus:
            print(f"        ligne {n} : {m}")
    tests.append(("corps valide", ok))

    originaux = [
        ("mov r12, [rsp+0x28]", "la mémoire NUE"),
        ("movzx rax, rcx", "INTERDIT (b)"),
        ("mov eax, rbx", "INTERDIT (c)"),
        ("cmp qword ptr [rbx + 528], qword ptr [rcx + 8]", "INTERDIT (a)"),
        ("mov rax, WM_PAINT", "n'est ni un registre"),
        ("jmp rax", "ne saute pas vers un registre"),
        ("LBL-004:", "n'est pas un nom local minuscule"),
    ]
    for i, (ligne, attendu) in enumerate(originaux, 2):
        ok_l, motif = valider_ligne(ligne)
        bon = (not ok_l) and (attendu in motif)
        print(f"  [{i}] {ligne[:44]:44s} → {'REFUSÉ' if not ok_l else 'ACCEPTÉ (défaut)'}")
        tests.append((f"origine {ligne[:24]}", bon))

    # --- LES QUATRE FORMES FAUTIVES (les rouges du corpus v2.1) ---
    fautives = [
        ("and r14, 0xfffffff0", "INTERDIT (e)"),
        ("mov qword ptr [rbx + 0x48], r13d", "INTERDIT (f)"),
        ("mov r12, byte ptr [rsp + 0x38]", "INTERDIT (f)"),
        ("rep stosb", "INTERDIT (g)"),
    ]
    print("  --- les formes fautives du corpus v2.1 : REFUSÉES DÉSORMAIS ---")
    n = len(tests) + 1
    for ligne, attendu in fautives:
        ok_l, motif = valider_ligne(ligne)
        bon = (not ok_l) and (attendu in motif)
        print(f"  [{n}] {ligne[:44]:44s} → {'REFUSÉ' if not ok_l else 'ACCEPTÉ (défaut !)'}")
        print(f"        {motif[:100]}")
        tests.append((f"fautive {ligne[:24]}", bon))
        n += 1

    # --- LES FORMES CORRIGÉES (le tableau du plan § 2(A)) : ADMISES ---
    corrigees = [
        "and r14d, 0xfffffff0",
        "mov qword ptr [rbx + 0x48], r13",
        "movzx r12, byte ptr [rsp + 0x38]",
        "rep stosb byte ptr [rdi], al",
        "and r14, -0x10",
        "mov rax, qword ptr [rbx + 0x48]",
    ]
    print("  --- les formes corrigées (le canonique) : ADMISES ---")
    for ligne in corrigees:
        ok_l, motif = valider_ligne(ligne)
        print(f"  [{n}] {ligne[:44]:44s} → {'VERT' if ok_l else 'REFUSÉ (défaut !)'}")
        if not ok_l:
            print(f"        {motif[:100]}")
        tests.append((f"corrigée {ligne[:24]}", ok_l))
        n += 1

    rendus = sum(1 for _, t in tests if t)
    print(f"  {rendus}/{len(tests)} contrôles rendus")
    return 0 if rendus == len(tests) else 1


if __name__ == "__main__":
    import sys
    sys.exit(autotest())
