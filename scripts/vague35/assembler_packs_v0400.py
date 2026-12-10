#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DES PACKS v0.40.0 (la vague 35 la suite — l'édition de la
requalification : le prompt P1 + les verdicts neufs de la vague) :
soumission, présentation, complet.

Patron : l'assemblage v0.39.0. La porte de génération v0400 (V1..V7 +
L1..L40 + 35/35 mutations) et la porte des valeurs V1..V7 sont VERTES avant
l'assemblage (le refus ferme aux assembleurs).

- complet : chaque entrée du complet v0.39.0 SERVIE depuis l'arbre courant
  quand le chemin y vit, sinon reprise TELLE QUELLE (les ateliers d'ère),
  plus LES AJOUTS DE L'ÉCART v0.40.0 (les sept ateliers de la vague 35 suite,
  la cérémonie d'ère, la présente édition, les empreintes des plans VAGUE35B,
  le LISEZMOI). Les définitions CI (.github/) demeurent HORS du complet.
- MANIFESTE-PACKS-v0.40.0.json : les trois packs, bytes/sha256/md5.

LE DOI v0.40.0 FUT RÉSERVÉ AVANT COMPILATION (10.5281/zenodo.24875436, le
brouillon né du record v0.39.0) : la publication au geste de la même session."""
import hashlib
import json
import pathlib
import re
import shutil
import sys
import zipfile

R = pathlib.Path(__file__).resolve().parents[2]
PACK = R / "pack-v400"
OUT = R / "depot-zenodo-v0400"
EDITION = "v0.40.0"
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
        "TRIADE_manuscrit_noyau_v0.40.0.pdf": PACK / "1-manuscrit/TRIADE_manuscrit_noyau_v0.40.0.pdf",
        "TRIADE_annexes_v0.40.0.pdf": PACK / "1-manuscrit/TRIADE_annexes_v0.40.0.pdf",
        "Protocole_TRIADE_v0.15.20_Specification.pdf": PACK / "2-specification/Protocole_TRIADE_v0.15.20_Specification.pdf",
        "Livre_du_Coffre_TRIADE_CF1-CF3_v1.19.pdf": PACK / "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.19.pdf",
        "TRIADE_preuves_et_calculs_v0.40.0.pdf": PACK / "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.40.0.pdf",
        "TRIADE_presentation_v0400.pdf": PACK / "5-presentation/TRIADE_presentation_v0400.pdf",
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
              PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.40.0.pdf",
              PACK / "1-manuscrit" / "TRIADE_annexes_v0.40.0.pdf",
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
    chemin = OUT / f"TRIADE_presentation_v0400.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, str(f.relative_to(R)))
    print(f"[présentation] {chemin.name} — {len(zipfile.ZipFile(chemin).namelist())} entrées, "
          f"{chemin.stat().st_size} o")
    return chemin


# LES AJOUTS DE L'ÉCART v0.40.0 (la vague 35 la suite : la requalification +
# les verdicts neufs + la cérémonie d'ère)
AJOUTS_DIR = [
    # la vague 35 suite — les ateliers des prompts 3-8 (l'Entrée 537)
    "atelier-w35p3add", "atelier-w35p4vaes", "atelier-w35p5murs",
    "atelier-w35p6e2e", "atelier-w35p7garde", "atelier-w35p8transfer",
    # la requalification (le prompt P1 — la présente édition)
    "atelier-w35p1requal",
    # la cérémonie d'ère VAES512 ZMM (les Entrées 540-541)
    "atelier-ceremonie-ere-v200",
    # la présente édition
    "pack-v400", "scripts/vague35", "scripts/spec_v200", "scripts/livre_v22",
]
AJOUTS_FICHIER = ["EMPREINTES-PLANS-VAGUE35B.txt",
                  "PLAN-W35P1REQUAL.md",
                  "PLAN-W35P2N2.md",
                  "PLAN-W35P5KITS.md",
                  "PLAN-W35P8RL.md",
                  f"LISEZMOI-livrables-{EDITION}.txt"]
INTERMÉDIARES = {".aux", ".log", ".out", ".bbl", ".blg", ".synctex.gz"}


def _est_intermédiaire(f):
    return f.suffix in INTERMÉDIARES or f.name.endswith(".synctex.gz")


def complet():
    """Le complet = chaque entrée du complet v0.39.0 SERVIE depuis l'arbre
    courant quand le chemin y vit, sinon reprise TELLE QUELLE du v0.39.0
    (les ateliers d'ère), plus LES AJOUTS DE L'ÉCART (les intermédiaires de
    compilation exclus — les sources et pièces demeurent)."""
    base = R / "depot-zenodo-v0390" / "TRIADE_complet_v0.39.0.zip"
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
          f"({servis} servies de l'arbre, {repris} reprises du v0.39.0, "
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
                if n.startswith("pack-v400/") and n.rsplit("/", 1)[-1] in attendu:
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
    # L'ÉCART v0.40.0 RECOUPÉ : les pièces de la vague 35 la suite vivent au complet
    for piece_ecart in (
            "atelier-w35p1requal/recomposition.json",
            "atelier-w35p1requal/table_operandes.py",
            "atelier-w35p1requal/porte_frontiere_v400.py",
            "atelier-w35p1requal/TRIADE_manuscrit_noyau_v0.40.0.pdf",
            "atelier-w35p3add/PLAN-W35P3ADD.md",
            "atelier-w35p5murs/CONSIGNE-MAITRE.txt",
            "atelier-w35p5murs/paires/CF3-v3e-paire-12.spthy",
            "atelier-w35p8transfer/PROTOCOLE-RL.md",
            "atelier-ceremonie-ere-v200/preuves-ceremonie/MANIFESTE-ere.txt",
            "pack-v400/1-manuscrit/TRIADE_manuscrit_noyau_v0.40.0.pdf",
            "pack-v400/4-preuves-calculs/TRIADE_preuves_et_calculs_v0.40.0.pdf",
            "scripts/vague35/porte_generation_v0400.py",
            "scripts/vague35/generer_pieces_v0400.py",
            "scripts/spec_v200/Protocole_TRIADE_v0.15.20_Specification.pdf",
            "scripts/livre_v22/Livre_du_Coffre_TRIADE_CF1-CF3_v1.19.pdf"):
        if piece_ecart not in set(zipfile.ZipFile(comp).namelist()):
            raise SystemExit(f"ROUGE écart v0.40.0 : {piece_ecart} absente du complet")
    print("[écart v0.40.0] les pièces de la vague 35 la suite vivent au complet — recoupé")
    # LE REMÈDE AUX JETONS RECOUPÉ : les fichiers jetons v0.40.0 vivent à l'arbre
    for jeton in ("atelier-w20-sec/temoin-epoch-v0.40.0.tsr",
                  "atelier-w20-sec/temoin-epoch-v0.40.0.tsq",
                  "atelier-w20-sec/temoin-epoch-v0.40.0.json"):
        if not (R / jeton).is_file():
            raise SystemExit(f"ROUGE jetons : {jeton} absent de l'arbre — le remède exige "
                             "les fichiers au même geste que le journal")
    print("[jetons v0.40.0] les trois fichiers du témoin vivent à l'arbre — "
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
    (OUT / "MANIFESTE-PACKS-v0.40.0.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[manifeste] MANIFESTE-PACKS-v0.40.0.json — {len(man['packs'])} packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
