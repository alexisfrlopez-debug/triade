#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DES PACKS v0.39.0 (la vague 35 — l'édition de la frontière : la
voie 3 du maître + le prompt 1, la partition valeurs/statuts) : soumission,
présentation, complet.

Patron : l'assemblage v0.38.0 — mêmes rôles, les contenus de L'ÉCART depuis
v0.38.0 (les Entrées 534 à 536 du worklog). La porte de génération v0390
(V1..V7 + L1..L39 + 31/31 mutations) est VERTE avant l'assemblage (le refus
ferme aux assembleurs).

- soumission  : les cinq pièces au patron (le LISEZMOI de l'écart, le manuscrit
                EN DEUX FICHIERS [le noyau à la section 3.8 + sa pièce compagne
                à la note D.11], le manifeste des empreintes, le rapport de
                vérification) ;
- présentation : le pack-v390 entier (les six pièces + descriptions + le
                manifeste + le rapport) ;
- complet     : chaque entrée du complet v0.38.0 SERVIE depuis l'arbre courant
                quand le chemin y vit, sinon reprise TELLE QUELLE (les ateliers
                d'ère), plus LES AJOUTS DE L'ÉCART v0.39.0 (l'atelier-w33mursformels
                [le run A100 83,5 Go et ses sorties brutes], l'atelier-w35frontiere
                [les sources de l'édition, la porte, les contrôles négatifs], la
                présente édition pack-v390 + scripts/vague35 + scripts/spec_v190 +
                scripts/livre_v21, l'empreinte des plans de la vague 35,
                l'évaluation de la vague 35, le LISEZMOI). Les définitions CI
                (.github/) demeurent HORS du complet (la convention d'antan) ;
- MANIFESTE-PACKS-v0.39.0.json : les trois packs, bytes/sha256/md5.

La participation v1.3.0, le train v1.1.0, le kit dev v1.4.1 et le kit de
réplication v1.0.1 NE SONT PAS RÉASSEMBLÉS (mintés/publiés à leurs gestes
propres). LE DOI v0.39.0 FUT RÉSERVÉ AVANT COMPILATION (10.5281/zenodo.24867638,
le brouillon né du record v0.38.0) : la publication au geste de la même session.
"""
import hashlib
import json
import pathlib
import re
import shutil
import sys
import zipfile

R = pathlib.Path(__file__).resolve().parents[2]
PACK = R / "pack-v390"
OUT = R / "depot-zenodo-v0390"
EDITION = "v0.39.0"
DATE_ED = "6 décembre 2026"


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
        "TRIADE_manuscrit_noyau_v0.39.0.pdf": PACK / "1-manuscrit/TRIADE_manuscrit_noyau_v0.39.0.pdf",
        "TRIADE_annexes_v0.39.0.pdf": PACK / "1-manuscrit/TRIADE_annexes_v0.39.0.pdf",
        "Protocole_TRIADE_v0.15.19_Specification.pdf": PACK / "2-specification/Protocole_TRIADE_v0.15.19_Specification.pdf",
        "Livre_du_Coffre_TRIADE_CF1-CF3_v1.18.pdf": PACK / "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.18.pdf",
        "TRIADE_preuves_et_calculs_v0.39.0.pdf": PACK / "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.39.0.pdf",
        "TRIADE_presentation_v0390.pdf": PACK / "5-presentation/TRIADE_presentation_v0390.pdf",
    }
    for nom, chemin in pieces.items():
        if sha(chemin) != attendu[nom]:
            raise SystemExit(f"ROUGE provenance : {nom} != manifeste — assemblage refusé")
    print(f"[provenance] 6/6 VERT — les pièces égalent le manifeste {EDITION}")


def soumission():
    tmp = OUT / "src"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    for f in (R / f"LISEZMOI-livrables-{EDITION}.txt",
              PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.39.0.pdf",
              PACK / "1-manuscrit" / "TRIADE_annexes_v0.39.0.pdf",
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
    chemin = OUT / f"TRIADE_presentation_v0390.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, str(f.relative_to(R)))
    print(f"[présentation] {chemin.name} — {len(zipfile.ZipFile(chemin).namelist())} entrées, "
          f"{chemin.stat().st_size} o")
    return chemin


# LES AJOUTS DE L'ÉCART v0.39.0 (la vague 35 : la frontière + la partition)
AJOUTS_DIR = [
    # la vague 33 — la campagne des murs formels close à la frontière (le run
    # A100 83,5 Go, les sorties brutes aux HUIT runs, la synthèse, le notebook
    # 0-clic, le kit aux empreintes scellées)
    "atelier-w33mursformels",
    # la vague 35 — l'édition de la frontière (les sources reproductibles du
    # noyau et de sa pièce compagne, la porte V1..V7, les contrôles négatifs,
    # le plan gelé)
    "atelier-w35frontiere",
    # la présente édition
    "pack-v390", "scripts/vague35", "scripts/spec_v190", "scripts/livre_v21",
]
AJOUTS_FICHIER = ["EMPREINTES-PLANS-VAGUE35.txt",
                  "EVALUATION-TRIADE-vague35.md",
                  f"LISEZMOI-livrables-{EDITION}.txt"]
INTERMÉDIARES = {".aux", ".log", ".out", ".bbl", ".blg", ".synctex.gz"}


def _est_intermédiaire(f):
    return f.suffix in INTERMÉDIARES or f.name.endswith(".synctex.gz")


def complet():
    """Le complet = chaque entrée du complet v0.38.0 SERVIE depuis l'arbre
    courant quand le chemin y vit, sinon reprise TELLE QUELLE du v0.38.0
    (les ateliers d'ère), plus LES AJOUTS DE L'ÉCART (les intermédiaires de
    compilation exclus — les sources et pièces demeurent)."""
    base = R / "depot-zenodo-v0380" / "TRIADE_complet_v0.38.0.zip"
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
                if f.is_file() and "__pycache__" not in f.parts and ".git" not in f.parts \
                        and not _est_intermédiaire(f):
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
          f"({servis} servies de l'arbre, {repris} reprises du v0.38.0, "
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
                if n.startswith("pack-v390/") and n.rsplit("/", 1)[-1] in attendu:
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
    # LA REPRISE RECoupÉ : les pièces W33 restaurées vivent au complet
    for piece_reprise in ("atelier-w33mursformels/AMENDEMENT-PORT-PROVERIF.txt",
                          "atelier-w33kitrepl/TRIADE_kit_replication_v1.0.0.zip",
                          "atelier-w33mursformels/Campagne-MursFormels-0CLIC.ipynb"):
        if piece_reprise not in set(zipfile.ZipFile(comp).namelist()):
            raise SystemExit(f"ROUGE reprise : {piece_reprise} absente du complet")
    print("[reprise] les pièces W33 restaurées vivent au complet — recoupé")
    # L'ÉCART v0.39.0 RECoupÉ : les pièces de la vague 35 vivent au complet
    for piece_ecart in ("atelier-w33mursformels/resultats-colab-20261205-1436/synthese-preuves-colab.json",
                        "atelier-w33mursformels/resultats-colab-20261205-1436/runs/mur-L2.txt",
                        "atelier-w35frontiere/TRIADE_manuscrit_noyau_v0.39.0.pdf",
                        "atelier-w35frontiere/TRIADE_annexes_v0.39.0.pdf",
                        "atelier-w35frontiere/PLAN-W35FRONTIERE.md",
                        "pack-v390/1-manuscrit/TRIADE_manuscrit_noyau_v0.39.0.pdf",
                        "scripts/vague35/porte_generation_v0390.py",
                        "scripts/vague35/recomposer_tetes.py",
                        "scripts/spec_v190/Protocole_TRIADE_v0.15.19_Specification.pdf",
                        "scripts/livre_v21/Livre_du_Coffre_TRIADE_CF1-CF3_v1.18.pdf"):
        if piece_ecart not in set(zipfile.ZipFile(comp).namelist()):
            raise SystemExit(f"ROUGE écart v0.39.0 : {piece_ecart} absente du complet")
    print("[écart v0.39.0] les pièces de la vague 35 vivent au complet — recoupé")
    # LE REMÈDE AUX JETONS RECoupÉ : les fichiers jetons v0.39.0 vivent à l'arbre
    for jeton in ("atelier-w20-sec/temoin-epoch-v0.39.0.tsr",
                  "atelier-w20-sec/temoin-epoch-v0.39.0.tsq",
                  "atelier-w20-sec/temoin-epoch-v0.39.0.json"):
        if not (R / jeton).is_file():
            raise SystemExit(f"ROUGE jetons : {jeton} absent de l'arbre — le remède exige "
                             "les fichiers au même geste que le journal")
    print("[jetons v0.39.0] les trois fichiers du témoin vivent à l'arbre — "
          "prêts au commit au même geste que le journal")


def main():
    recoup_manifeste()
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
    (OUT / "MANIFESTE-PACKS-v0.39.0.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[manifeste] MANIFESTE-PACKS-v0.39.0.json — {len(man['packs'])} packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
