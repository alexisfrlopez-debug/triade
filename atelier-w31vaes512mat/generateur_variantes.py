#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generateur_variantes.py — LE GÉNÉRATEUR DES VARIANTES DE LA MATRICE W31VAES
(le prompt 5 ; le plan gelé PLAN-W31VAES.md sha256 consigné AVANT la présente
génération ; la source : couloir_sched512v2.S de w30vaes512opt, la version
5d2c7a4f… VERT 20/20 — JAMAIS retouchée : les variantes se DÉRIVENT par
transformation Nommée, la source intacte).

LES TRANSFORMATIONS (une par variante, chacune Nommée) :
  - ctr2-kar8-unroll1 : LA RÉFÉRENCE — le v2 reconduit byte-byte ;
  - ctr4 : l'axe A à 4 — la macro FRAPPE4 (quatre chaînes en vol), le
    compteur séquentiel préservé trait pour trait (vpshufb → vpaddd ×4) ;
  - kar2 : l'axe B à 2 — la REPLI après CHAQUE FRAPPE2 (deux voies par pli) ;
  - kar4 : l'axe B à 4 — la REPLI par PAIRE de frappes (quatre voies) ;
  - unroll2 : l'axe C à 2 — le corps de pli DOUBLÉ par itération (4 plis/tour) ;
  - unroll4 : l'axe C à 4 — le corps QUADRUPÉ (2 plis/itération... 8/2=4 plis).

LE MUTANT par variante : UNE mutation pointée (le premier offset de frappe
basculé 0x040 → 0x048 — le chiffre hors place), sa sha256 gravée AVANT
l'épreuve ; la porte --negatif-mutant DOIT le refuser.

Les QUATRE PORTES vivent à porte_variantes.py — une variante sans ses quatre
portes vertes ne se mesure JAMAIS (la règle du plan §3).
"""
import hashlib
import pathlib
import re
import shutil

ICI = pathlib.Path(__file__).resolve().parent
W30 = ICI.parents[0] / "atelier-w30vaes512opt"
SOURCE = W30 / "couloir_sched512v2.S"
C_PILOTE = W30 / "couloir_sched512v2.c"
VECTEURS = W30 / "vecteurs-dores-nist.json"

LOUPE = """    FRAPPE2 zmm1, zmm2, 0x000, 0x040, 0x600, 0x640      # les frappes 0/1
    FRAPPE2 zmm3, zmm4, 0x080, 0x0C0, 0x680, 0x6C0      # les frappes 2/3
    FRAPPE2 zmm1, zmm2, 0x100, 0x140, 0x700, 0x740      # les frappes 4/5
    FRAPPE2 zmm3, zmm4, 0x180, 0x1C0, 0x780, 0x7C0      # les frappes 6/7
    REPLI_INLINE                                          # la repli SANS appel, SANS stores
    add  r13, 512
    add  r14, 512
    inc  r15
    cmp  r15, 8
    jb   .boucle_pli"""

REFLECTION = """    vpandd   zmm6, \\a, [r10 + 0x8C0]          # M = 0x0F
    vpshufb  zmm6, zmm5, zmm6
    vpsrlw   zmm7, \\a, 4
    vpandd   zmm7, zmm7, [r10 + 0x8C0]
    vpshufb  zmm7, zmm5, zmm7
    vpsllw   \\a, zmm6, 4
    vpandd   \\a, \\a, [r10 + 0x900]            # MF0 = 0xF0
    vpord    \\a, \\a, zmm7
"""

PRODUIT = """    vmovdqu64 zmm8, [r10 + \\vb]             # le vb de la frappe
    vunpcklpd zmm6, \\a, \\a
    vunpckhpd zmm7, \\a, \\a
    vpxord    zmm6, zmm6, zmm7                # a01 doublé
    vunpcklpd zmm9, zmm8, zmm8
    vunpckhpd zmm10, zmm8, zmm8
    vpxord    zmm9, zmm9, zmm10               # b01 doublé
    vpclmulqdq zmm11, \\a, zmm8, 0x00           # l
    vpclmulqdq zmm12, \\a, zmm8, 0x11           # h
    vpclmulqdq zmm13, zmm6, zmm9, 0x00         # m
    vpxord    zmm13, zmm13, zmm11
    vpxord    zmm13, zmm13, zmm12             # m'
    vpslldq   zmm14, zmm13, 8
    vpxord    zmm16, zmm16, zmm11
    vpxord    zmm16, zmm16, zmm14             # la pile lo
    vpsrldq   zmm14, zmm13, 8
    vpxord    zmm17, zmm17, zmm12
    vpxord    zmm17, zmm17, zmm14             # la pile hi
"""


def frappe4_macro() -> str:
    """LA MACRO FRAPPE4 — quatre chaînes en vol, le compteur séquentiel
    préservé (vpshufb → vpaddd ×4, l'ordre exact du v2)."""
    lignes = [".macro FRAPPE4 a, b, c, d, off_a, off_b, off_c, off_d, "
              "vb_a, vb_b, vb_c, vb_d"]
    for r in "abcd":
        lignes += [f"    vpshufb  \\{r}, zmm0, [r10 + 0x840]",
                   f"    vpaddd   zmm0, zmm0, [r10 + 0x880]"]
    for r in "abcd":
        lignes.append(f"    vpxord   \\{r}, \\{r}, [r12]                # rk0")
    lignes.append(".irp OFF, 0x40, 0x80, 0xC0, 0x100, 0x140, 0x180, 0x1C0, "
                  "0x200, 0x240, 0x280, 0x2C0, 0x300, 0x340")
    for r in "abcd":
        lignes.append(f"    vaesenc  \\{r}, \\{r}, [r12 + \\OFF]")
    lignes.append(".endr")
    for r in "abcd":
        lignes.append(f"    vaesenclast \\{r}, \\{r}, [r12 + 0x380]")
    for r, o in zip("abcd", ["a", "b", "c", "d"]):
        lignes += [f"    vpxord   \\{r}, \\{r}, [r13 + \\off_{o}]     # ⊕ le clair",
                   f"    vmovdqu64 [r14 + \\off_{o}], \\{r}"]
    for r in "abcd":
        lignes.append(REFLECTION.replace("\\a", f"\\{r}").rstrip())
    for r, o in zip("abcd", ["a", "b", "c", "d"]):
        lignes.append(PRODUIT.replace("\\a", f"\\{r}").replace("\\vb", f"\\vb_{o}").rstrip())
    lignes.append(".endm")
    return "\n".join(lignes) + "\n"


def corps_ctr4() -> str:
    lignes = [".boucle_pli:",
           "    FRAPPE4 zmm1, zmm2, zmm3, zmm4, 0x000, 0x040, 0x080, 0x0C0, 0x600, 0x640, 0x680, 0x6C0  # les frappes 0..3",
           "    FRAPPE4 zmm1, zmm2, zmm3, zmm4, 0x100, 0x140, 0x180, 0x1C0, 0x700, 0x740, 0x780, 0x7C0  # les frappes 4..7",
           "    REPLI_INLINE",
           "    add  r13, 512",
           "    add  r14, 512",
           "    inc  r15",
           "    cmp  r15, 8",
           "    jb   .boucle_pli"]
    return "\n".join(lignes)


def derive(nom: str, transformation) -> str:
    """La transformation Nommée — le v2 source JAMAIS retouché, la copie dérivée."""
    base = SOURCE.read_text(encoding="utf-8")
    texte = transformation(base)
    entete = ("/* DÉRIVÉE DE LA MATRICE W31VAES — " + nom + " (le plan gelé "
              "PLAN-W31VAES.md ; la source couloir_sched512v2.S 5d2c7a4f… "
              "INTACTE, la transformation Nommée au générateur ; les QUATRE "
              "PORTES à porte_variantes.py AVANT toute mesure). */\n")
    return entete + texte


def t_reference(base):
    return base            # le v2 reconduit byte-byte (outre l'entête)


def t_kar2(base):
    corps = ("    FRAPPE2 zmm1, zmm2, 0x000, 0x040, 0x600, 0x640      # f0/f1\n"
             "    REPLI_INLINE\n"
             "    FRAPPE2 zmm3, zmm4, 0x080, 0x0C0, 0x680, 0x6C0      # f2/f3\n"
             "    REPLI_INLINE\n"
             "    FRAPPE2 zmm1, zmm2, 0x100, 0x140, 0x700, 0x740      # f4/f5\n"
             "    REPLI_INLINE\n"
             "    FRAPPE2 zmm3, zmm4, 0x180, 0x1C0, 0x780, 0x7C0      # f6/f7\n"
             "    REPLI_INLINE\n"
             "    add  r13, 512\n    add  r14, 512\n    inc  r15\n    cmp  r15, 8\n"
             "    jb   .boucle_pli")
    return base.replace(LOUPE, corps)


def t_kar4(base):
    corps = ("    FRAPPE2 zmm1, zmm2, 0x000, 0x040, 0x600, 0x640      # f0/f1\n"
             "    FRAPPE2 zmm3, zmm4, 0x080, 0x0C0, 0x680, 0x6C0      # f2/f3\n"
             "    REPLI_INLINE\n"
             "    FRAPPE2 zmm1, zmm2, 0x100, 0x140, 0x700, 0x740      # f4/f5\n"
             "    FRAPPE2 zmm3, zmm4, 0x180, 0x1C0, 0x780, 0x7C0      # f6/f7\n"
             "    REPLI_INLINE\n"
             "    add  r13, 512\n    add  r14, 512\n    inc  r15\n    cmp  r15, 8\n"
             "    jb   .boucle_pli")
    return base.replace(LOUPE, corps)


def t_unroll2(base):
    # le corps d'un pli (4 FRAPPE2 + REPLI + les 2 adds), répété DEUX fois
    corps_pli = "\n".join(LOUPE.split("\n")[:7])     # les 4 FRAPPE2 + REPLI + 2 adds
    corps2 = (".boucle_pli:\n" + corps_pli + "\n" + corps_pli + "\n"
              + "    inc  r15\n    cmp  r15, 4\n    jb   .boucle_pli")
    return base.replace(LOUPE, corps2)


def t_unroll4(base):
    corps_pli = "\n".join(LOUPE.split("\n")[:7])
    corps4 = (".boucle_pli:\n" + (corps_pli + "\n") * 4
              + "    inc  r15\n    cmp  r15, 2\n    jb   .boucle_pli")
    return base.replace(LOUPE, corps4)


def t_ctr4(base):
    # la macro FRAPPE4 insérée avant la REPLI_INLINE ; le corps réécrit
    macro = frappe4_macro() + "\n"
    base2 = base.replace("# ---- LA REPLI INLINÉE", macro + "# ---- LA REPLI INLINÉE")
    return base2.replace(LOUPE, corps_ctr4())


VARIANTES = {
    "ctr2-kar8-unroll1": t_reference,
    "ctr4-kar8-unroll1": t_ctr4,
    "ctr2-kar2-unroll1": t_kar2,
    "ctr2-kar4-unroll1": t_kar4,
    "ctr2-kar8-unroll2": t_unroll2,
    "ctr2-kar8-unroll4": t_unroll4,
}


def mutant_de(texte: str) -> str:
    """LA MUTATION POINTÉE : le premier 0x040 d'offset de frappe basculé à
    0x048 — le chiffre écrit hors place, la porte DOIT refuser."""
    return texte.replace("0x000, 0x040", "0x000, 0x048", 1)


def sha256_texte(t: str) -> str:
    return hashlib.sha256(t.encode("utf-8")).hexdigest()


def main():
    consigne = []
    for nom, tr in VARIANTES.items():
        dossier = ICI / f"variante-{nom}"
        dossier.mkdir(exist_ok=True)
        texte = derive(nom, tr)
        mut = mutant_de(texte)
        (dossier / "couloir.S").write_text(texte, encoding="utf-8")
        (dossier / "couloir_mut.S").write_text(mut, encoding="utf-8")
        shutil.copy(C_PILOTE, dossier / "couloir.c")
        shutil.copy(VECTEURS, dossier / "vecteurs-dores-nist.json")
        consigne.append(f"{sha256_texte(texte)[:16]}…  {sha256_texte(mut)[:16]}…  {nom}")
        print(f"[dérivée] {nom}: sha256 {sha256_texte(texte)[:16]}… · mutant {sha256_texte(mut)[:16]}…")
    (ICI / "CONSIGNE-VARIANTES.txt").write_text(
        "# LA CONSIGNE AVANT EXÉCUTION (la discipline d'antan) — sha256 des variantes\n"
        "# et de leurs mutants, GRAVÉS AVANT la première porte (la source v2\n"
        "# 5d2c7a4f… INTACTE, jamais retouchée)\n\n"
        + "\n".join(f"{sha256_texte(derive(n, t))}  couloir.S     variante-{n}" for n, t in VARIANTES.items())
        + "\n" + "\n".join(f"{sha256_texte(mutant_de(derive(n, t)))}  couloir_mut.S variante-{n}"
                           for n, t in VARIANTES.items()) + "\n",
        encoding="utf-8")
    print(f"[écrit] CONSIGNE-VARIANTES.txt — {len(VARIANTES)} variantes")


if __name__ == "__main__":
    main()
