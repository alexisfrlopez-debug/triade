#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DES PACKS v0.38.0 (la vague 34 — l'épreuve du passant, le noyau
compact de l'éditorial, la dette des jetons nommée et son remède appliqué) :
soumission, présentation, complet.

Patron : l'assemblage v0.37.0 (le patron v0310/v0320 reconduit) — mêmes rôles,
les contenus de L'ÉCART depuis v0.37.0 (les Entrées 519 à 522 du worklog). La
porte de génération v0380 (V1..V7 + L1..L36 + 30/30 mutations) doit être VERTE
avant l'assemblage (le refus ferme aux assembleurs) — elle le fut au soir du
04/12 (les QUATRE corrections de l'assemblage nommées au rapport : la pièce
manuscrit lue à l'union noyau ∪ annexes ; le fallback C8 à la source courante,
l'épreuve ad hoc 3/3 ; les versions et titres aux sources de l'édition ; le
témoin d'ancrage aux six pièces).

- soumission  : les cinq pièces au patron v0310 étendu (le LISEZMOI MIS À JOUR
                de l'écart, le manuscrit EN DEUX FICHIERS [le noyau + sa pièce
                compagne, les pièces scellées de l'atelier-w34edito], le
                manifeste des empreintes v0.38.0, le rapport de vérification
                v0.38.0 — les corrections et le remède aux jetons y sont
                nommés) ;
- présentation : le pack-v380 entier (les six pièces + leurs descriptions + le
                manifeste + le rapport) ;
- complet     : chaque entrée du complet v0.37.0 SERVIE depuis l'arbre courant
                quand le chemin y vit, sinon reprise TELLE QUELLE (les ateliers
                d'ère), plus LES AJOUTS DE L'ÉCART v0.38.0 (l'atelier-w34passant
                [le zip du passant + le juge + le kit v1.0.1 et ses pièces],
                l'atelier-w34edito [les sources reproductibles du noyau], la
                présente édition pack-v380 + scripts/vague34, l'empreinte des
                plans de la vague 34, le LISEZMOI de l'écart, l'évaluation du
                projet). Les définitions CI (.github/) demeurent HORS du
                complet (la convention des éditions précédentes) ;
- MANIFESTE-PACKS-v0.38.0.json : les trois packs, bytes/sha256/md5.

La participation v1.3.0, le train v1.1.0, le kit dev v1.4.1 et le kit de
réplication v1.0.1 NE SONT PAS RÉASSEMBLÉS (mintés/publiés à leurs gestes
propres). AUCUN MINTING à cette assemblée : le geste est au maître.

Aucun contenu réécrit : les pièces du pack-v380 sont copiées telles quelles ;
les description.txt suivent le patron (62-86 octets de rôle, une ligne).
"""
import hashlib
import json
import pathlib
import re
import shutil
import sys
import zipfile

R = pathlib.Path(__file__).resolve().parents[2]
PACK = R / "pack-v380"
OUT = R / "depot-zenodo-v0380"
EDITION = "v0.38.0"
DATE_ED = "4 décembre 2026"
DESCRIPTION = f"pièce de l'édition {EDITION} (la vague 34 — l'épreuve du passant, le noyau compact, la dette des jetons, {DATE_ED}).\n"


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


def recoup_manifeste():
    """la provenance avant tout geste : les six pièces == le manifeste."""
    attendu = {}
    for ligne in (PACK / f"empreintes_livrables_{EDITION}.txt").read_text(
            encoding="utf-8").splitlines():
        m = re.match(r"^([0-9a-f]{64})\s+(.+)$", ligne.strip())
        if m:
            attendu[m.group(2)] = m.group(1)
    pieces = {
        "TRIADE_manuscrit_noyau_v0.38.0.pdf": PACK / "1-manuscrit/TRIADE_manuscrit_noyau_v0.38.0.pdf",
        "TRIADE_annexes_v0.38.0.pdf": PACK / "1-manuscrit/TRIADE_annexes_v0.38.0.pdf",
        "Protocole_TRIADE_v0.15.18_Specification.pdf": PACK / "2-specification/Protocole_TRIADE_v0.15.18_Specification.pdf",
        "Livre_du_Coffre_TRIADE_CF1-CF3_v1.17.pdf": PACK / "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.17.pdf",
        "TRIADE_preuves_et_calculs_v0.38.0.pdf": PACK / "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.38.0.pdf",
        "TRIADE_presentation_v0380.pdf": PACK / "5-presentation/TRIADE_presentation_v0380.pdf",
    }
    for nom, chemin in pieces.items():
        if sha(chemin) != attendu[nom]:
            raise SystemExit(f"ROUGE provenance : {nom} != manifeste — assemblage refusé")
    print(f"[provenance] 6/6 VERT — les pièces égalent le manifeste {EDITION}")


def apparat():
    (PACK / "4-preuves-calculs" / "description.txt").write_text(DESCRIPTION, encoding="utf-8")
    (PACK / "5-presentation" / "description.txt").write_text(DESCRIPTION, encoding="utf-8")
    (PACK / "1-manuscrit" / "description.txt").write_text(
        f"pièce de l'édition {EDITION} (l'éditorial — le noyau IMRAD compact et sa pièce compagne aux annexes, la porte des valeurs au diff nul, {DATE_ED}).\n",
        encoding="utf-8")
    print("[apparat] description.txt des pièces (le manuscrit EN DEUX FICHIERS de l'éditorial, "
          "la preuves et la présentation régénérées à l'écart v0.38.0)")


def soumission():
    tmp = OUT / "src"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    for f in (R / f"LISEZMOI-livrables-{EDITION}.txt",
              PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.38.0.pdf",
              PACK / "1-manuscrit" / "TRIADE_annexes_v0.38.0.pdf",
              PACK / f"empreintes_livrables_{EDITION}.txt",
              PACK / f"rapport_verification_{EDITION}.txt"):
        shutil.copy2(f, tmp / f.name)
    chemin = OUT / f"TRIADE_soumission_{EDITION}.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(tmp.iterdir()):
            z.write(f, f.name)
    print(f"[soumission] {chemin.name} — 5 entrées (le manuscrit en deux fichiers), "
          f"{chemin.stat().st_size} o")
    return chemin


def presentation():
    chemin = OUT / f"TRIADE_presentation_v0380.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, str(f.relative_to(R)))
    print(f"[présentation] {chemin.name} — {len(zipfile.ZipFile(chemin).namelist())} entrées, "
          f"{chemin.stat().st_size} o")
    return chemin


# LES AJOUTS DE L'ÉCART v0.38.0 (la vague 34 : l'épreuve du passant + l'éditorial
# + la dette des jetons + la reprise des registres)
AJOUTS_DIR = [
    # la vague 34 — l'épreuve du passant (le kit v1.0.1 et ses pièces, le zip du
    # passant TEL QUEL, le juge complété, l'annonce, le rapport des tableaux sauvé
    # du coffre à l'Entrée 522)
    "atelier-w34passant",
    # la vague 34 — l'éditorial (les sources reproductibles du noyau et de sa pièce
    # compagne, les cinq scripts, le pipeline, le plan gelé, le rapport)
    "atelier-w34edito",
    # la présente édition
    "pack-v380", "scripts/vague34",
]
AJOUTS_FICHIER = ["EMPREINTES-PLANS-VAGUE34.txt",
                  "EVALUATION-PROJET-v0380.md",
                  f"LISEZMOI-livrables-{EDITION}.txt"]


def complet():
    """Le complet = chaque entrée du complet v0.37.0 SERVIE depuis l'arbre
    courant quand le chemin y vit, sinon reprise TELLE QUELLE du v0.37.0
    (les ateliers d'ère), plus LES AJOUTS DE L'ÉCART."""
    base = R / "depot-zenodo-v0370" / "TRIADE_complet_v0.37.0.zip"
    chemin = OUT / f"TRIADE_complet_{EDITION}.zip"
    repris, servis, dedoublonne = 0, 0, 0
    with zipfile.ZipFile(base) as src, \
            zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        vus = set()
        for info in src.infolist():
            if info.filename.endswith("/") or info.filename in vus:
                if info.filename in vus:
                    dedoublonne += 1
                continue
            vus.add(info.filename)
            courant = R / info.filename
            if courant.is_file():
                z.write(courant, info.filename)
                servis += 1
            else:
                z.writestr(info.filename, src.read(info.filename))
                repris += 1
        ajouts = []
        for d in AJOUTS_DIR:
            p = R / d
            if not p.exists():
                continue
            for f in p.rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts and ".git" not in f.parts:
                    ajouts.append(f)
        for nom in AJOUTS_FICHIER:
            f = R / nom
            if f.is_file():
                ajouts.append(f)
        nouveaux = 0
        for f in sorted(set(ajouts)):
            rel = str(f.relative_to(R))
            if rel in vus:
                continue
            z.write(f, rel)
            nouveaux += 1
    total = servis + repris + nouveaux
    print(f"[complet] {chemin.name} — {total} entrées uniques "
          f"({servis} servies de l'arbre, {repris} reprises du v0.37.0, "
          f"{nouveaux} ajouts de l'écart, {dedoublonne} doublons "
          f"hérités résorbés), {chemin.stat().st_size} o")
    return chemin


def verifie(soum, pres, comp):
    attendu = {}
    for ligne in (PACK / f"empreintes_livrables_{EDITION}.txt").read_text(
            encoding="utf-8").splitlines():
        parts = ligne.split()
        if len(parts) == 2 and len(parts[0]) == 64:
            attendu[parts[1]] = parts[0]
    for chemin, controle in ((soum, "soumission"), (pres, "présentation"), (comp, "complet")):
        with zipfile.ZipFile(chemin) as z:
            if z.testzip() is not None:
                raise SystemExit(f"ROUGE testzip : {chemin.name}")
            noms = z.namelist()
            if len(noms) != len(set(noms)):
                raise SystemExit(f"ROUGE doublon d'entrées : {chemin.name}")
            for n in noms:
                donnees = z.read(n)
                if n.startswith("pack-v380/") and n.rsplit("/", 1)[-1] in attendu:
                    if hashlib.sha256(donnees).hexdigest() != attendu[n.rsplit("/", 1)[-1]]:
                        raise SystemExit(f"ROUGE empreinte : {n}")
            if controle == "soumission":
                for f in (OUT / "src").iterdir():
                    if z.read(f.name) != f.read_bytes():
                        raise SystemExit(f"ROUGE soumission != source : {f.name}")
            if controle == "présentation" and len(noms) != 13:
                raise SystemExit(f"ROUGE présentation : {len(noms)} entrées != 13")
        print(f"[vérification] {chemin.name} — testzip OK, entrées relues, empreintes recoupées")
    # LA CLÔTURE HÉRITÉE : chaque pièce du complément v0340 vit toujours au complet
    man_c = R / "atelier-participation-v130" / "MANIFESTE-COMPLEMENT.txt"
    if man_c.exists():
        chemins_complet = set(zipfile.ZipFile(comp).namelist())
        attendus = []
        for ligne in man_c.read_text(encoding="utf-8").splitlines():
            m = re.match(r"^([0-9a-f]{64})\s+(.+)$", ligne.strip())
            if m:
                attendus.append(m.group(2).replace("complement-v0340/", "", 1))
        manquants = [p for p in attendus if p not in chemins_complet]
        if manquants:
            raise SystemExit(f"ROUGE clôture : {len(manquants)} pièces du complément "
                             f"absentes du complet — ex. {manquants[:3]}")
        print(f"[clôture héritée] {len(attendus)}/{len(attendus)} VERT — la fermeture "
              "d'antan demeure : chaque pièce de l'écart nommé vit au complet")
    # LA REPRISE RECoupÉE : les pièces W33 restaurées vivent au complet
    for piece_reprise in ("atelier-w33mursformels/AMENDEMENT-PORT-PROVERIF.txt",
                          "atelier-w33kitrepl/TRIADE_kit_replication_v1.0.0.zip",
                          "atelier-w33mursformels/Campagne-MursFormels-0CLIC.ipynb"):
        if piece_reprise not in set(zipfile.ZipFile(comp).namelist()):
            raise SystemExit(f"ROUGE reprise : {piece_reprise} absente du complet")
    print("[reprise] les pièces W33 restaurées vivent au complet — recoupé")
    # L'ÉCART v0.38.0 RECoupÉ : les pièces de la vague 34 vivent au complet
    for piece_ecart in ("atelier-w34passant/TRIADE-replication-W30.zip",
                        "atelier-w34passant/TRIADE_kit_replication_v1.0.1.zip",
                        "atelier-w34edito/TRIADE_manuscrit_noyau_v0.38.0.pdf",
                        "atelier-w34edito/TRIADE_annexes_v0.38.0.pdf",
                        "atelier-w34edito/RAPPORT-W34EDITO.md",
                        "pack-v380/1-manuscrit/TRIADE_manuscrit_noyau_v0.38.0.pdf",
                        "scripts/vague34/porte_generation_v0380.py"):
        if piece_ecart not in set(zipfile.ZipFile(comp).namelist()):
            raise SystemExit(f"ROUGE écart v0.38.0 : {piece_ecart} absente du complet")
    print("[écart v0.38.0] les pièces de la vague 34 vivent au complet — recoupé")
    # LE REMÈDE AUX JETONS RECoupÉ : les fichiers jetons v0.38.0 vivent au dépôt
    # courant (l'arbre) — la leçon de la dette appliquée : ils seront committés au
    # même geste que l'entrée de journal
    for jeton in ("atelier-w20-sec/temoin-epoch-v0.38.0.tsr",
                  "atelier-w20-sec/temoin-epoch-v0.38.0.tsq",
                  "atelier-w20-sec/temoin-epoch-v0.38.0.json"):
        if not (R / jeton).is_file():
            raise SystemExit(f"ROUGE jetons : {jeton} absent de l'arbre — le remède exige "
                             "les fichiers au même geste que le journal")
    print("[jetons v0.38.0] les trois fichiers du témoin vivent à l'arbre — "
          "prêts au commit au même geste que le journal")


def main():
    recoup_manifeste()
    apparat()
    OUT.mkdir(parents=True, exist_ok=True)
    soum = soumission()
    pres = presentation()
    comp = complet()
    verifie(soum, pres, comp)
    man = {
        "edition": EDITION,
        "packs": {
            p.name: {"bytes": p.stat().st_size, "sha256": sha(p), "md5": md5(p)}
            for p in (soum, pres, comp)
        },
    }
    (OUT / "MANIFESTE-PACKS-v0.38.0.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[manifeste] MANIFESTE-PACKS-v0.38.0.json — {len(man['packs'])} packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
