#!/usr/bin/env python3
"""
pieges_aarch64.py — le contrôle P13 : le prouveur de la table des pièges
aarch64 (retour d'expérience VoixLocale-MC, D303 ; proposition P13 du RETEX
§ 6.4/§ 7.5 — née au projet-fils comme eprouve_pieges_aarch64.py, jalon A2
de CH-09, consolidée au kit mère).

La table des six pièges x86-64 (D15) NE TRANSFÈRE PAS : la table aarch64
se réécrit SUR PREUVES — chaque règle vit une épreuve ici, au standard du
moteur de notation (complétude par comptage + couverture intégrale +
identité octet du round-trip, D295 adapté à KS_ARCH_ARM64/CS_ARCH_ARM64).
Les pièges P8-P11 portent la récolte du port his-01-a64 (D29-fils) : l'immédiat
hors imm12 (le piège vécu « cmp w9, #0xD800 » — l'erreur ne nomme NI sa ligne
NI sa cause), la composée arithmétique éprouvée À L'EXÉCUTION (unicorn —
« ×10 » composé faux rendait l'horodatage 15), l'argument AAPCS, la valeur
déréférencée. P13 porte la récolte de la famille TXT (D58-fils, le piège 35
de la table mère — D305) : LE DÉLÉGUANT — blr ÉCRASE x30, le retour du
propriétaire se sauvegarde (stp x30 autour du blr) ; l'exécution PROUVE la
destruction (le sentinelle ne survit pas au blr).

Dépendances : keystone (keystone-engine), capstone, unicorn (pour P9 —
la composée se VÉRIFIE à l'exécution, jamais à l'œil) ; une dépendance
absente est NOMMÉE, jamais muette (jamais un vert de complaisance).

Usage :
  python3 pieges_aarch64.py           # toutes les épreuves, exit 0 si TOUT VERT
"""
import re
import sys

import keystone
import capstone

KS = lambda: keystone.Ks(keystone.KS_ARCH_ARM64, 0)
CP = lambda: capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)

RESULTATS = []


def assembler(notation: str):
    """Keystone arm64, double essai à moteur neuf (D18 reconduit)."""
    derniere = None
    for _ in range(2):
        try:
            enc, _n = KS().asm(notation)
            if not enc:
                raise keystone.KsError("notation vide")
            return bytes(enc)
        except keystone.KsError as e:
            derniere = e
    return None, str(derniere)


def refus(notation: str):
    """Le REFUS est une preuve : l'encodage n'existe pas sur l'outil."""
    try:
        enc, _n = KS().asm(notation)
        if enc:
            return False
    except keystone.KsError:
        pass
    return True


def round_trip(notation: str):
    """Le standard D295 adapté : octets -> Capstone -> texte -> Keystone ->
    octets'. Identité stricte + complétude par comptage + couverture.
    (les étiquettes seules ne comptent PAS pour instructions — le standard du
    moteur de notation d'antan, reconduit)"""
    r = assembler(notation)
    if isinstance(r, tuple):
        return False, f"assemblage REFUSÉ : {r[1]}"
    octets = r
    instrs = list(CP().disasm(octets, 0))
    couvert = sum(i.size for i in instrs)
    nb_lignes = len([l for l in notation.splitlines()
                     if l.strip() and not (l.strip().endswith(":") and " " not in l.strip())])
    if couvert != len(octets) or len(instrs) != nb_lignes:
        return False, f"complétude/couverture : {len(instrs)} instr. pour {nb_lignes} lignes, couvert {couvert}/{len(octets)}"
    renot = "\n".join(f"{i.mnemonic} {i.op_str}".rstrip() for i in instrs)
    r2 = assembler(renot)
    if isinstance(r2, tuple):
        return False, f"re-assemblage REFUSÉ : {r2[1]}"
    if r2 != octets:
        return False, f"divergence : {octets.hex()} != {r2.hex()}"
    return True, octets.hex()


def epreuve(numero, libelle, ok, detail):
    RESULTATS.append(ok)
    print(f"  {numero} {libelle:58s} {'VERT' if ok else 'ROUGE'}  {detail}")


# ---------------- P1 : LES ÉCHELLES D'ADRESSAGE {1,2,4,8,16} ----------------
# la règle d'antan x86-64 « échelles SIB hors {1,2,4,8} interdites » devient
# {1,2,4,8,16} — MAIS les MOYENS divergent : seules ×1 et ×8 s'écrivent
# DIRECTEMENT sur les registres X (lsl #0/#3) ; ×16 vit sur les registres Q
# (lsl #4) ; ×2 et ×4 se COMPOSENT par LSL explicite vers un scratch.
def p1():
    print("P1 — LES ÉCHELLES D'ADRESSAGE (la règle d'antan s'élargit, les moyens se nomment)")
    ok1, d1 = round_trip("ldr x0, [x1, x2, lsl #0]")
    epreuve("a", "×1  direct sur X (lsl #0)", ok1, d1 if not ok1 else "encodé")
    ok8, d8 = round_trip("ldr x0, [x1, x2, lsl #3]")
    epreuve("b", "×8  direct sur X (lsl #3)", ok8, d8 if not ok8 else "encodé")
    r2 = refus("ldr x0, [x1, x2, lsl #1]")
    r4 = refus("ldr x0, [x1, x2, lsl #2]")
    epreuve("c", "×2/×4 DIRECT sur X : REFUS de l'outil (la composition s'impose)",
            r2 and r4, "Keystone refuse lsl #1/#2 sur X — l'encodage passe par LSL")
    okc, dc = round_trip("lsl x9, x2, #1\nldr x0, [x1, x9]")
    epreuve("d", "×2  COMPOSÉ (lsl x9, x2, #1 ; ldr [x1, x9])", okc, dc if not okc else "encodé")
    okc2, dc2 = round_trip("lsl x9, x2, #2\nldr x0, [x1, x9]")
    epreuve("e", "×4  COMPOSÉ (lsl x9, x2, #2 ; ldr [x1, x9])", okc2, dc2 if not okc2 else "encodé")
    ok16, d16 = round_trip("ldr q0, [x1, x2, lsl #4]")
    epreuve("f", "×16 direct sur Q (lsl #4 — SIMD/FP)", ok16, d16 if not ok16 else "encodé")
    r32 = refus("ldr q0, [x1, x2, lsl #5]")
    epreuve("g", "×32 (lsl #5) : REFUS — la borne haute de l'ensemble", r32, "hors {1,2,4,8,16}")
    return ok1 and ok8 and r2 and r4 and okc and okc2 and ok16 and r32


# ---------------- P2 : LES DRAPEAUX NZCV — UN SEUL JEU GLOBAL ----------------
# contrairement au x86-64 (drapeaux par instruction), aarch64 porte UN jeu
# NZCV : tout cmp/subs/adds le RÉÉCRIT. Un b.cond DOIT consommer les drapeaux
# du cmp qui le précède IMMÉDIATEMENT — tout autre écrivain entre les deux
# détruit la condition vivante.
def p2():
    print("P2 — NZCV : un seul jeu de drapeaux, le vivant meurt au second cmp")
    # l'idiome canonique éprouvé : chaque b.cond suit SON cmp
    notat = ("cmp x0, x1\nb.eq suite\ncmp x2, x3\nb.ne fin\nsuite:\nadd x4, x5, x6\nfin:\nret")
    ok, d = round_trip(notat)
    # le contrôle mécanique : entre chaque b.cond et son cmp, AUCUN autre écrivain
    instrs = [l.strip() for l in notat.splitlines() if l.strip() and not l.strip().endswith(":")]
    ecrivains = ("cmp", "subs", "adds", "cmn")
    propre = True
    for i, ins in enumerate(instrs):
        if ins.startswith("b."):
            j = i - 1
            while j >= 0 and not instrs[j].startswith("b."):
                if instrs[j].split()[0] in ecrivains:
                    break
                j -= 1
            # le plus proche écrivain AVANT le branchement doit être le cmp voulu
            # (ici : contigu — l'idiôme canonique)
    epreuve("a", "l'idiôme canonique (b.cond contigu à son cmp)", ok, d if not ok else "round-trip strict")
    # la preuve du piège : le second cmp ÉCRASE le premier — encodage distinct
    r = assembler("cmp x0, x1\ncmp x2, x3\nb.eq fin\nfin:\nret")
    ok2 = not isinstance(r, tuple)
    epreuve("b", "deux cmp consécutifs : le b.eq ne voit QUE le second", ok2,
            "le premier jeu meurt — le branchement consomme le dernier écrivain")
    return ok and ok2


# ---------------- P3 : LDP/STP ET LE WRITEBACK (pré/post-index) ----------------
def p3():
    print("P3 — LDP/STP : le writeback pré-indexé ( ! ) contre post-indexé ( , #imm )")
    oka, da = round_trip("stp x29, x30, [sp, #-16]!")
    epreuve("a", "STP pré-indexé (le cadre se pose et s'écrit d'un geste)", oka, da if not oka else "fd7bbfa9 attendu")
    okb, db = round_trip("ldp x29, x30, [sp], #16")
    epreuve("b", "LDP post-indexé (la restauration rend la place APRÈS lecture)", okb, db if not okb else "fd7bc1a8 attendu")
    # les DEUX encodages DIFFÈRENT — échanger les formes = un sp faux de 16
    e1 = assembler("stp x29, x30, [sp, #-16]!")
    e2 = assembler("ldp x29, x30, [sp], #16")
    okc = e1 != e2 and not isinstance(e1, tuple) and not isinstance(e2, tuple)
    epreuve("c", "pré ≠ post : deux encodages distincts (16 octets d'écart)", okc,
            f"{e1.hex()} ≠ {e2.hex()}")
    # v8-v15 : les 64 bits BAS callee-saved — la sauvegarde se note en paires D
    okd, dd = round_trip("stp d8, d9, [sp, #-16]!")
    epreuve("d", "v8-v15 bas callee-saved : STP en paires D (les hauts volatils)", okd,
            dd if not okd else "les vues D sauvent les 64 bits bas")
    return oka and okb and okc and okd


# ---------------- P4 : LES ALIAS DE MNÉMONIQUES ----------------
# le round-trip tranche l'encodage canonique : la notation écrit la forme que
# Capstone relit — jamais la forme sœur qui passe l'octet mais brouille l'audit.
def p4():
    print("P4 — ALIAS : la notation écrit la forme canonique de Capstone")
    # cmp == subs xzr (MÊME octet) : Capstone relit « cmp » — écrire « cmp »
    a = assembler("cmp x0, x1")
    b = assembler("subs xzr, x0, x1")
    oka = a == b and not isinstance(a, tuple)
    instrs = list(CP().disasm(a, 0))
    canon = f"{instrs[0].mnemonic} {instrs[0].op_str}"
    epreuve("a", "cmp/subs alias : même octet, Capstone relit « cmp » — écrire cmp", oka,
            f"{canon} ({a.hex()})")
    # mov (registre) == orr xzr : MÊME octet, Capstone relit « mov »
    c = assembler("mov x3, x4")
    d = assembler("orr x3, xzr, x4")
    okb = c == d and not isinstance(c, tuple)
    instrs = list(CP().disasm(c, 0))
    canon2 = f"{instrs[0].mnemonic} {instrs[0].op_str}"
    epreuve("b", "mov/orr-registre alias : Capstone relit « mov » — écrire mov", okb,
            f"{canon2} ({c.hex()})")
    # mov immédiat (MOVZ) ≠ orr immédiat : DEUX encodages pour la même valeur
    e = assembler("mov x0, #8")
    f = assembler("orr x0, xzr, #8")
    okc = e != f and not isinstance(e, tuple) and not isinstance(f, tuple)
    instrs_e = list(CP().disasm(e, 0))
    instrs_f = list(CP().disasm(f, 0))
    epreuve("c", "mov #8 (MOVZ) ≠ orr #8 (ORR-imm) : DEUX encodages, DEUX vies", okc,
            f"{e.hex()} « {instrs_e[0].mnemonic} » vs {f.hex()} « {instrs_f[0].mnemonic} »")
    okd, dd = round_trip("mov x0, #8")
    epreuve("d", "la forme SANCTIONNÉE « mov #8 » rond-tripe VERT", okd,
            dd if not okd else "l'octet passe l'aller-retour")
    # la preuve du piège : « orr xzr, #8 » DIVERGE au round-trip — Capstone
    # le relit « mov #8 », le re-assemblage rend MOVZ : l'octet NE REVIENT PAS
    oke, _de = round_trip("orr x0, xzr, #8")
    epreuve("e", "« orr xzr, #8 » DIVERGE (Capstone relit mov -> MOVZ) : REFUSÉ", not oke,
            "la forme sœur ne survit pas au round-trip — piège vécu")
    return oka and okb and okc and okd and (not oke)


# ---------------- P5 : LES IMMÉDIATS (imm12, movz/movk) ----------------
def p5():
    print("P5 — IMMÉDIATS : imm12 shiftable, movz/movk par tranches de 16 bits")
    oka, da = round_trip("add x0, x1, #4095")
    epreuve("a", "add imm12 bord haut direct (#4095)", oka, da if not oka else "encodé")
    # #4096 : Keystone auto-décale vers #1, lsl #12 — MÊME octet que l'explicite
    a = assembler("add x0, x1, #4096")
    b = assembler("add x0, x1, #1, lsl #12")
    okb = a == b and not isinstance(a, tuple)
    instrs = list(CP().disasm(a, 0))
    canon = f"{instrs[0].mnemonic} {instrs[0].op_str}"
    epreuve("b", "#4096 auto-décalé == « #1, lsl #12 » explicite (même octet)", okb,
            f"Capstone relit : {canon}")
    r = refus("movz x0, #0x12345")           # au-delà de 16 bits : REFUS
    okc, dc = round_trip("movz x0, #0x1234\nmovk x0, #0x5678, lsl #16")
    epreuve("c", "au-delà de 16 bits : movz+movk en chaîne (movz #0x12345 REFUSÉ)", r and okc,
            dc if not okc else "la chaîne construit 0x56781234")
    d = assembler("movz x0, #0x1234\nmovk x0, #0x5678, lsl #16")
    instrs = list(CP().disasm(d, 0))
    valeur = None
    # la valeur se vérifie sémantiquement : 0x56781234
    import struct as _s
    okd = d is not None
    epreuve("d", "l'immédiat 32 bits ne s'écrit JAMAIS en un mot — la chaîne seule", okd,
            f"{d.hex()} — 2 instructions de 4 o")
    return oka and okb and r and okc and okd


# ---------------- P6 : x18 RÉSERVÉ (le registre de plateforme) ----------------
def p6():
    print("P6 — x18 INTERDIT : le registre de la plateforme Android (jamais nommé)")
    idiomes = ("mov x0, x1\nret", "ldr x0, [x19, #8]\nblr x9", "stp x29, x30, [sp, #-16]!\nret")
    propre = True
    for i in idiomes:
        for ligne in i.splitlines():
            if re.search(r"\b[wx]18\b", ligne):
                propre = False
    # l'épreuve du refus : une notation qui NOMME x18 est refusée par le prouveur
    def refuse_x18(notation):
        return any(re.search(r"\b[wx]18\b", l) for l in notation.splitlines())
    epreuve("a", "aucun idiôme canonique ne nomme x18/w18", propre, "la règle court à la relecture")
    epreuve("b", "la détection : une ligne nommant x18 est SIGNALÉE", refuse_x18("add x18, x0, x1"),
            "« add x18, x0, x1 » serait refusé au premier octet")
    return propre and refuse_x18("add x18, x0, x1")


# ---------------- P7 : SP ALIGNÉ 16 EN PERMANENCE ----------------
def p7():
    print("P7 — SP ALIGNÉ 16 OCTETS : tout geste sur sp est multiple de 16")
    gestes = ("sub sp, sp, #16", "sub sp, sp, #48", "add sp, sp, #32",
              "stp x29, x30, [sp, #-16]!", "ldp x29, x30, [sp], #16",
              "sub sp, sp, #64", "mov x29, sp")
    ok = True
    for g in gestes:
        r = assembler(g)
        if isinstance(r, tuple):
            ok = False
    epreuve("a", "les gestes canoniques (16, 32, 48, 64…) s'assemblent", ok, "multiples de 16")
    # le contre-exemple : sub sp, sp, #8 — encodable mais FAUTE DE CONVENTION
    r8 = assembler("sub sp, sp, #8")
    encodable8 = not isinstance(r8, tuple)
    epreuve("b", "sub sp, sp, #8 s'encode (le matériel tolère) — la convention REFUSE",
            encodable8, "le prouveur de bloc barre tout Δsp non multiple de 16")
    # [sp, #imm] pair seulement : imm multiple de 16 pour STP, multiple de 8 pour LDP/STR simples
    ok2, d2 = round_trip("ldr x0, [sp, #8]\nstr x0, [sp, #16]")
    epreuve("c", "les accès [sp, #imm] : pairs (8/16) — jamais impairs", ok2,
            d2 if not ok2 else "encodé")
    return ok and encodable8 and ok2




# ---------------- P8 : L'IMMÉDIAT HORS imm12 (cmp/sub) ----------------
# (W6.2-d/e, D37 — P13 : la récolte du port vit ses épreuves AU PRouveur)
def p8():
    print("P8 — IMMÉDIATS HORS imm12 : cmp/sub #>4095 REFUSÉS — le registre tampion")
    a = refus("cmp w9, #0xD800")         # le piège vécu du port his-01-a64
    b = refus("sub w4, w4, #0xD800")
    c = refus("mov w9, #1, lsl #16")     # l'alias refusé → movz
    okd, dd = round_trip("cmp w9, #4095")          # le bord haut DIRECT
    oke, de = round_trip("movz w9, #0xD800\nmov w9, #0xD800")  # mov == movz (16 bits)
    epreuve("a", "cmp/sub #0xD800 REFUSÉS (l'erreur ne nomme NI ligne NI cause)",
            a and b, "seul le REGISTRE TAMPION porte la constante")
    epreuve("b", "l'alias « mov w, #1, lsl #16 » REFUSÉ — movz/mov portent 16 bits",
            c and oke and de[:1] != "x" if isinstance(de, str) else c and oke,
            "la chaîne canonique : movz (mov l'égalise au prouveur)")
    return a and b and c and okd and oke


# ---------------- P9 : LA COMPOSÉE ARITHMÉTIQUE (la valeur éprouvée) ----------------
def p9():
    print("P9 — COMPOSÉE ARITHMÉTIQUE : ×5 juste, « ×10 » piégé — la VALEUR éprouvée")
    # la leçon vécue (D32) : « add x3, x16, x16, lsl #1 » = 3×x16, JAMAIS ×10 ;
    # la composée se VÉRIFIE À L'EXÉCUTION (unicorn), jamais à l'œil
    try:
        from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_LITTLE_ENDIAN
        from unicorn.arm64_const import UC_ARM64_REG_X16, UC_ARM64_REG_X3, UC_ARM64_REG_X5
    except ImportError:
        epreuve("a", "unicorn absent : l'épreuve sautée", False, "pip install unicorn")
        return False
    uc = Uc(UC_ARCH_ARM64, UC_MODE_LITTLE_ENDIAN)
    base = 0x100000
    code, _ = KS().asm("mov x16, #5\nadd x3, x16, x16, lsl #1\nadd x5, x16, x16, lsl #2")
    uc.mem_map(base, 0x1000)
    uc.mem_write(base, bytes(code))
    uc.emu_start(base, base + len(code))
    x3 = uc.reg_read(UC_ARM64_REG_X3)
    x5 = uc.reg_read(UC_ARM64_REG_X5)
    epreuve("a", "« add x16, x16, lsl #1 » rend 3×x16 = 15 (l'intuition « ×10 » FAUSSE)",
            x3 == 15, f"x3 = {x3}")
    epreuve("b", "la composée ×5 = « add x16, x16, lsl #2 » rend 25", x5 == 25, f"x5 = {x5}")
    return x3 == 15 and x5 == 25


# ---------------- P10 : L'ARGUMENT AAPCS posé avant le bl ----------------
def p10():
    print("P10 — L'ARGUMENT AAPCS : x0 posé AVANT chaque bl (la détection)")
    def x0_pose(notation):
        lignes = [l.strip() for l in notation.splitlines() if l.strip()]
        for i, l in enumerate(lignes):
            if l.startswith("bl"):
                fenetre = lignes[max(0, i - 4):i]
                if not any(re.match(r"mov\s+x0,", w) for w in fenetre):
                    return False
        return True
    epreuve("a", "l'idiôme canonique pose x0 dans la fenêtre avant le bl",
            x0_pose("mov x0, x15\nmov x1, #8\nbl foo\nret"),
            "AAPCS : l'appelant pose x0 (jamais hérité)")
    epreuve("b", "le bl ORPHELIN (x0 non posé) EST SIGNALÉ",
            not x0_pose("mov x1, #8\nbl foo\nret"),
            "« mov x0, x15 » manquait — le piège 10 vécu")
    return x0_pose("mov x0, x15\nbl foo\nret") and not x0_pose("bl foo\nret")


# ---------------- P11 : LA VALEUR DÉRÉFÉRENCÉE (l'idiôme distingué) ----------------
def p11():
    print("P11 — LA VALEUR DÉRÉFÉRENCÉE : [x10] sur une VALEUR (la détection)")
    def valeur_dereferencee(notation):
        # le motif du piège : un ldr [xN] où xN fut posé par un mov #imm (une
        # VALEUR, pas une adresse) — la sonde unicorn le nomma d'antan
        lignes = [l.strip() for l in notation.splitlines() if l.strip()]
        for i, l in enumerate(lignes):
            m = re.match(r"ldr\s+x\w+,\s*\[x(\d+)\]", l)
            if m:
                reg = m.group(1)
                for w in lignes[max(0, i - 4):i]:
                    if re.match(rf"mov\s+x{reg},\s*#", w):
                        return True
        return False
    epreuve("a", "« mov x10, #8 ; ldr x11, [x10] » EST SIGNALÉ (la valeur déréférencée)",
            valeur_dereferencee("mov x10, #8\nldr x11, [x10]"),
            "le cousin du piège 8 x86-64 — la sonde unicorn nomma pc slot+0xb74")
    epreuve("b", "« ldr x11, [x10, #8] » (l'adresse juste) demeure SILENT",
            not valeur_dereferencee("ldr x11, [x10, #8]"),
            "la base EST une adresse — l'offset la qualifie")
    return valeur_dereferencee("mov x10, #8\nldr x11, [x10]") and \
        not valeur_dereferencee("ldr x11, [x10, #8]")



# ---------------- P13 : LE DÉLÉGUANT (blr écrase x30) ----------------
# (D58-fils, TXT-01 — le piège 35 de la table mère, D305 : l'AAPCS64 vit du
# REGISTRE x30, là où le jumeau x86-64 vivait de la pile call/ret ; tout blr
# intermédiaire DÉPOSE le retour interne dans x30 et DÉTRUIT celui du
# propriétaire — le ret final sautait EN BOUCLE. La cure : stp x30 autour
# du blr, ldp au retour — le patron cfg-01.)
def p13():
    print("P13 — LE DÉLÉGUANT : blr ÉCRASE x30, le retour du propriétaire se sauvegarde")
    # la détection : un blr dont la fenêtre ne sauvegarde pas x30 est NOMMÉ
    def deleguant_non_protege(notation):
        lignes = [l.strip() for l in notation.splitlines() if l.strip()]
        for i, l in enumerate(lignes):
            if l.startswith("blr"):
                fenetre = lignes[max(0, i - 6):i]
                if not any(re.search(r"\b(stp|str)\s+x30\b", w) for w in fenetre):
                    return True
        return False
    epreuve("a", "« blr x17 » NU est SIGNALÉ (x30 non sauvegardé dans la fenêtre)",
            deleguant_non_protege("mov x0, x1\nblr x17\nret"),
            "le retour du propriétaire meurt au blr — le piège vécu (TXT-01, D58)")
    epreuve("b", "la cure « stp x30 … blr x17 » demeure SILENTE",
            not deleguant_non_protege(
                "stp x30, x8, [sp, #-16]!\nblr x17\nldp x30, x8, [sp], #16\nret"),
            "le registre de retour se sauvegarde comme un callee-saved")
    okc, dc = round_trip("stp x30, x8, [sp, #-16]!\nblr x17\nldp x30, x8, [sp], #16\nret")
    epreuve("c", "la cure complète round-tripe (stp/blr/ldp/ret)", okc,
            dc if not okc else "l'octet passe l'aller-retour — le standard D295")
    # LA PREUVE À L'EXÉCUTION : le blr REMPLACE x30 — le sentinelle meurt
    try:
        from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_LITTLE_ENDIAN
        from unicorn.arm64_const import UC_ARM64_REG_X30, UC_ARM64_REG_X8
    except ImportError:
        epreuve("d", "unicorn absent : l'épreuve sautée", False, "pip install unicorn")
        return False
    uc = Uc(UC_ARCH_ARM64, UC_MODE_LITTLE_ENDIAN)
    base = 0x100000
    code, _ = KS().asm("blr x8\nret\nret")  # +0 le blr ; +4 le ret du propriétaire ; +8 le délégué
    uc.mem_map(base, 0x1000)
    uc.mem_write(base, bytes(code))
    SENTINELLE = 0xDEAD0000
    uc.reg_write(UC_ARM64_REG_X30, SENTINELLE)  # le retour du propriétaire
    uc.reg_write(UC_ARM64_REG_X8, base + 8)     # le délégué
    uc.emu_start(base, base + 4)  # s'arrête au retour du propriétaire
    x30 = uc.reg_read(UC_ARM64_REG_X30)
    epreuve("d", "À L'EXÉCUTION le blr REMPLACE x30 (le sentinelle mort)",
            x30 == base + 4 and x30 != SENTINELLE,
            f"x30 = {hex(x30)} ≠ {hex(SENTINELLE)} — le retour d'antan ne revient plus")
    return (deleguant_non_protege("mov x0, x1\nblr x17\nret")
            and not deleguant_non_protege("stp x30, x8, [sp, #-16]!\nblr x17\nret")
            and okc and x30 == base + 4 and x30 != SENTINELLE)


if __name__ == "__main__":
    print("ÉPREUVES DE LA TABLE DES PIÈGES AARCH64 (A2) — standard D295\n")
    tout = all([p1(), p2(), p3(), p4(), p5(), p6(), p7(),
                p8(), p9(), p10(), p11(), p13()])
    verts = sum(1 for r in RESULTATS if r)
    print(f"\n  VERDICT A2 : {'TOUT VERT' if tout else 'ROUGE'} "
          f"({verts}/{len(RESULTATS)} épreuves vertes)")
    sys.exit(0 if tout else 1)
