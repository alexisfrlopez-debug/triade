#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generateur_mca.py — LA TRANSFORMATION NOMMÉE PIPE-MCA (W35P4VAES, le
prompt 4 de la vague 35 ; le plan gelé PLAN-W35P4VAES.md sha256 c6333320…).

La source : la variante ctr4-kar8-unroll1 (W31VAES512MAT — 4/4 portes vertes,
la référence « avant » mesurée au métal W32). LA TRANSFORMATION EST
PROGRAMMATIQUE (la convention W31 : la variante dérivée par transformation
nommée, jamais une réécriture libre) :

1. LE SPLIT DU MACRO FRAPPE4 en AES4 (le compteur, les 15 frappes, le ⊕
   clair, les stores) et GHASH4 (la réflexion, les trois clmul, la pile) —
   les deux moitiés sémantiquement identiques à la source ;
2. LE PIPELINE EXPLICITE : AES4(A) → AES4(B) → GHASH4(A) → GHASH4(B) — la
   frappe B vit en zmm20-23 (registres frais) ;
3. LA LIGNE DE COMPTEUR INTACTE (l'ordre vpshufb/vpaddd de zmm0 inchangé).

Le mutant : la mutation pointée (la première ronde 0x40 → 0x48 — la
convention W31) appliquée à la pièce dérivée.
"""
import pathlib
import re
import shutil
import sys

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
SOURCE = R / "atelier-w31vaes512mat" / "variante-ctr4-kar8-unroll1"
CIBLE = ICI / "variante-ctr4-mca"


def split_macro(texte: str):
    """Scinde FRAPPE4 en AES4 et GHASH4 — les deux moitiés textuelles."""
    m = re.search(r"^\.macro FRAPPE4.*?^\.endm\b", texte, re.M | re.S)
    if not m:
        raise SystemExit("FRAPPE4 introuvable à la source")
    corps = m.group(0)
    lignes = corps.splitlines()
    # La frontière : la première ligne de la réflexion (« vpandd ... M = 0x0F »)
    # — tout ce qui précède (compteur, rounds, ⊕ clair, stores) = AES4 ;
    # tout ce qui suit (réflexion + clmul + pile) = GHASH4.
    idx_reflex = next(i for i, l in enumerate(lignes)
                      if "M = 0x0F" in l)
    aes4 = ["# ---- LA FRAPPE AES (la moitié chiffrement du FRAPPE4 scindé) -----"]
    aes4 += lignes[1:idx_reflex] + [".endm"]
    ghash4 = ["# ---- LA FRAPPE GHASH (la moitié hachage du FRAPPE4 scindé) ------"]
    ghash4 += lignes[idx_reflex:-1] + [".endm"]
    entete_aes = ".macro AES4 a, b, c, d, off_a, off_b, off_c, off_d\n"
    entete_ghash = (".macro GHASH4 a, b, c, d, off_a, off_b, off_c, off_d, "
                    "vb_a, vb_b, vb_c, vb_d\n")
    return (entete_aes + "\n".join(aes4[1:]),
            entete_ghash + "\n".join(ghash4[1:]))


def transformer():
    texte = (SOURCE / "couloir.S").read_text(encoding="utf-8")
    aes4, ghash4 = split_macro(texte)

    # La boucle : les DEUX FRAPPE4 du pli deviennent le pipeline explicite.
    boucle_avant = re.search(
        r"^\.boucle_pli:\n"
        r"\s*FRAPPE4 zmm1, zmm2, zmm3, zmm4, 0x000[^\n]*\n"
        r"\s*FRAPPE4 zmm1, zmm2, zmm3, zmm4, 0x100[^\n]*\n",
        texte, re.M)
    if not boucle_avant:
        raise SystemExit("la boucle de pli introuvable à la source")
    boucle_apres = (
        ".boucle_pli:\n"
        "    # LE PIPELINE EXPLICITE (PIPE-MCA) : les AES de la frappe B précèdent\n"
        "    # les GHASH de la frappe A dans le flux — l'indépendance AES/GHASH\n"
        "    # rendue EXPLICITE au moteur hors-ordre (le guide llvm-mca).\n"
        "    AES4   zmm1, zmm2, zmm3, zmm4, 0x000, 0x040, 0x080, 0x0C0\n"
        "    AES4   zmm20, zmm21, zmm22, zmm23, 0x100, 0x140, 0x180, 0x1C0\n"
        "    GHASH4 zmm1, zmm2, zmm3, zmm4, 0x000, 0x040, 0x080, 0x0C0, "
        "0x600, 0x640, 0x680, 0x6C0\n"
        "    GHASH4 zmm20, zmm21, zmm22, zmm23, 0x100, 0x140, 0x180, 0x1C0, "
        "0x700, 0x740, 0x780, 0x7C0\n"
    )
    texte2 = texte.replace(
        re.search(r"^\.macro FRAPPE4.*?^\.endm\b", texte, re.M | re.S).group(0),
        aes4 + "\n\n" + ghash4)
    # la boucle (avec sa doublure d'antan .boucle_pli: répétée — conservée
    # textuellement : la source porte la ligne deux fois, on remplace le bloc)
    texte2 = re.sub(
        r"^\.boucle_pli:\n(\.boucle_pli:\n)?\s*FRAPPE4 zmm1, zmm2, zmm3, zmm4, "
        r"0x000[^\n]*\n\s*FRAPPE4 zmm1, zmm2, zmm3, zmm4, 0x100[^\n]*\n",
        boucle_apres, texte2, count=1, flags=re.M)

    # le dossier de la variante
    CIBLE.mkdir(parents=True, exist_ok=True)
    (CIBLE / "couloir.S").write_text(texte2, encoding="utf-8")
    for piece in ("couloir.c", "vecteurs-dores-nist.json"):
        shutil.copy2(SOURCE / piece, CIBLE / piece)

    # le mutant : la mutation pointée (la convention W31 appliquée à la
    # pièce dérivée : le off_b de la PREMIÈRE invocation AES4 basculé
    # 0x040 → 0x048 — le chiffre hors place, la porte refuse au premier
    # vecteur)
    cible_mutation = ("AES4   zmm1, zmm2, zmm3, zmm4, "
                      "0x000, 0x040, 0x080, 0x0C0")
    mut = texte2.replace(
        cible_mutation,
        "AES4   zmm1, zmm2, zmm3, zmm4, 0x000, 0x048, 0x080, 0x0C0", 1)
    if mut == texte2:
        raise SystemExit("la mutation pointée n'a pas mordu")
    (CIBLE / "couloir_mut.S").write_text(mut, encoding="utf-8")
    print("la variante ctr4-mca dérivée (PIPE-MCA) + son mutant gravés")
    return 0


if __name__ == "__main__":
    sys.exit(transformer())
