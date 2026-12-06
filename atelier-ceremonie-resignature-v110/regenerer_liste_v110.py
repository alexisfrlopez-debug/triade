#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
================================================================================
TRIADE — LE RÉGÉNÉRATEUR DE LA LISTE PRESCRIPTIVE (v110 — la re-signature)
================================================================================
LA COMMANDE DU MAÎTRE (le 06/12/2026 au soir) : « d'abord la re-signature ».
L'ACTE DÉLIBÉRÉ D262 reconduit : le manifeste SOURCES-PRESCRIPTIVES.txt se
régénère aux EMPREINTES COURANTES de l'arbre — les GLOBS et le format SONT
CEUX DE scripts/vague18/garde_prescriptif.py (la source de la loi), le
résultat vit À L'ATELIER (SOURCES-PRESCRIPTIVES.txt) — JAMAIS à la racine du
dépôt avant le retour de la signature : règle 4 de la cérémonie d'ère, LE
COMMIT PORTE LISTE + SIGNATURE ENSEMBLE (le labo ne signe jamais — D87/D183 ;
la liste régénérée sans signature casserait la garde : LISTE-NON-SIGNEE).

L'ÉCART QUE LA PRÉSENTE SOLDE (nommé depuis la 542) : la liste signée à la
550 gèle les empreintes prescrites à l'état 542 [REPRISE d6fafd2d…] tandis
que le fichier avança aux Entrées 543-552 — la régénération RECALÉE ici,
la re-signature à LA MÊME clé d'ère [la clé consignée D279, ac6be798…]
l'ACCOMPAGNE au kit v110.
================================================================================
"""

import hashlib
import pathlib
import sys

RACINE = pathlib.Path(__file__).resolve().parents[1]   # la racine du dépôt (l'atelier y vit directement)
ATELIER = pathlib.Path(__file__).resolve().parent
SORTIE = ATELIER / "SOURCES-PRESCRIPTIVES.txt"

# LES GLOBS DE LA LOI (scripts/vague18/garde_prescriptif.py — byte-byte la
# définition ; toute divergence ici serait une pièce fautive, nommée)
GLOBS = [
    "REPRISE_PROJET.md",
    "PLAN-*.md",
    "plans-vague18/PLAN-*.md",
    "docs/AMELIORATIONS.md",
    "docs/PROTOCOLE_TRIADE.md",
    "docs/FORMAT_CARTE.md",
    "kit-developpement-triade-v1.1.0/README.md",
    "kit-developpement-triade-v1.1.0/SECURITE.md",
    "kit-developpement-triade-v1.1.0/AGENTS.md",
    "kit-developpement-triade-v1.1.0/docs/GARANTIES.md",
    "kit-developpement-triade-v1.1.0/ceremonies/GUIDE_CEREMONIES.md",
]


def sha(p: pathlib.Path) -> str:
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            d.update(bloc)
    return d.hexdigest()


def sources() -> list[pathlib.Path]:
    vus = []
    for g in GLOBS:
        vus.extend(sorted(RACINE.glob(g)))
    return [p for p in vus if p.is_file()]


def main() -> int:
    pieces = sources()
    lignes = ["# SOURCES-PRESCRIPTIVES — les SEULS fichiers autorisés à prescrire un geste",
              "# (chemin relatif racine puis deux espaces puis sha256 ; régénéré par un acte délibéré)",
              ""]
    for p in pieces:
        lignes.append(f"{p.relative_to(RACINE)}  {sha(p)}")
    SORTIE.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"[v110] la liste régénérée : {len(pieces)} sources → {SORTIE}")
    print(f"[v110] sha256 {sha(SORTIE)}")

    # LE RECOUP : la divergence contre la liste SIGNÉE (celle de la racine) —
    # chaque écart NOMMÉ (attendu : REPRISE seule ; tout autre = l'écart
    # inattendu, à consigner AVANT le geste du maître)
    racine_liste = RACINE / "SOURCES-PRESCRIPTIVES.txt"
    anciennes = {}
    for l in racine_liste.read_text(encoding="utf-8").splitlines():
        if l and not l.startswith("#") and "  " in l:
            nom, h = l.split("  ", 1)
            anciennes[nom.strip()] = h.strip()
    nouvelles = {}
    for l in lignes:
        if l and not l.startswith("#") and "  " in l:
            nom, h = l.split("  ", 1)
            nouvelles[nom.strip()] = h.strip()
    changements = [n for n in nouvelles if nouvelles[n] != anciennes.get(n)]
    ajouts = [n for n in nouvelles if n not in anciennes]
    retraits = [n for n in anciennes if n not in nouvelles]
    print(f"[v110] le recoup contre la liste signée (l'état gelé à la 542) :")
    print(f"       {len(nouvelles)} sources (l'ancienne en portait {len(anciennes)})")
    for n in sorted(changements):
        print(f"       CHANGÉE  {n} : {anciennes.get(n, '(neuve)')[:16]}… → {nouvelles[n][:16]}…")
    for n in ajouts:
        print(f"       AJOUTÉE  {n}")
    for n in retraits:
        print(f"       RETIRÉE  {n}")
    if changements == ["REPRISE_PROJET.md"] and not ajouts and not retraits:
        print("[v110] [VERT] L'ÉCART ATTENDU — REPRISE seule : la régénération est")
        print("       conforme au diagnostic (la liste signée gelait l'état 542).")
        return 0
    print("[v110] [ÉCART INATTENDU — à consigner AVANT le geste du maître, jamais habillé]")
    return 5


if __name__ == "__main__":
    sys.exit(main())
