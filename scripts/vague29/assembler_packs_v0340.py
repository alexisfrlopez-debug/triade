#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DES PACKS v0.34.0 (la chaîne d'entraînement vécue) : soumission, présentation, complet.

Patron : l'assemblage v0.33.1 (le patron v0310/v0320 reconduit) — mêmes rôles, les
contenus de L'ÉCART depuis v0.33.1 (le manifeste MANIFESTE-ECART-v034x.md). La porte
de génération v340 (V1..V7 + L1..L32 + 23/23 mutations) doit être VERTE avant
l'assemblage (le refus ferme aux assembleurs).

- soumission  : les quatre pièces au patron v0310 (le LISEZMOI MIS À JOUR de l'écart
                soldé, le manuscrit v0.33.0 reconduit, le manifeste des empreintes
                v0.34.0, le rapport de vérification v0.34.0) ;
- présentation : le pack-v340 entier (les trois pièces reconduites + la preuves et la
                présentation régénérées + leurs descriptions + le manifeste + le
                rapport) ;
- complet     : chaque entrée du complet v0.33.1 SERVIE depuis l'arbre courant quand
                le chemin y vit, sinon reprise TELLE QUELLE (les ateliers d'ère),
                plus LES AJOUTS DE L'ÉCART (les six ateliers w29 + plans-vague29, les
                six ateliers campagne-colab v100→v105 + le pilote, les quatre
                ateliers d'entraînement v106/v107/v1071/v109, la batterie v108, les
                mesures v108/v109, le dépôt TRIADE-TRAIN v1.1.0, pack-v340,
                scripts/vague29, les pièces racines de l'écart) ;
- MANIFESTE-PACKS-v0.34.0.json : les trois packs, bytes/sha256/md5.

La participation v1.2.0 N'EST PAS RÉASSEMBLÉE (elle est publiée au record
24545356 ; une v1.3.0 — qui porterait les packs v0.34.0 — attend la commande
du maître : l'écart est nommé au LISEZMOI, pas habillé).

Aucun contenu réécrit : les pièces du pack-v340 sont copiées telles quelles ;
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
PACK = R / "pack-v340"
OUT = R / "depot-zenodo-v0340"
EDITION = "v0.34.0"
DATE_ED = "1er décembre 2026"
DESCRIPTION = f"pièce de l'édition {EDITION} (la chaîne d'entraînement vécue, {DATE_ED}).\n"


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


def recoup_manifeste():
    """la provenance avant tout geste : les cinq pièces == le manifeste."""
    attendu = {}
    for ligne in (PACK / f"empreintes_livrables_{EDITION}.txt").read_text(
            encoding="utf-8").splitlines():
        m = re.match(r"^([0-9a-f]{64})\s+(.+)$", ligne.strip())
        if m:
            attendu[m.group(2)] = m.group(1)
    pieces = {
        "TRIADE_manuscrit_v0.33.0.pdf": PACK / "1-manuscrit/TRIADE_manuscrit_v0.33.0.pdf",
        "Protocole_TRIADE_v0.15.18_Specification.pdf": PACK / "2-specification/Protocole_TRIADE_v0.15.18_Specification.pdf",
        "Livre_du_Coffre_TRIADE_CF1-CF3_v1.17.pdf": PACK / "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.17.pdf",
        "TRIADE_preuves_et_calculs_v0.34.0.pdf": PACK / "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.34.0.pdf",
        "TRIADE_presentation_v0340.pdf": PACK / "5-presentation/TRIADE_presentation_v0340.pdf",
    }
    for nom, chemin in pieces.items():
        if sha(chemin) != attendu[nom]:
            raise SystemExit(f"ROUGE provenance : {nom} != manifeste — assemblage refusé")
    print(f"[provenance] 5/5 VERT — les pièces égalent le manifeste {EDITION}")


def apparat():
    """les copies d'apparat : les plans de la vague 29 à plans-vague29/, les
    description.txt des pièces régénérées (la preuves et la présentation) au pack."""
    plans = R / "plans-vague29"
    plans.mkdir(exist_ok=True)
    for f in sorted(R.glob("PLAN-W29*.md")):
        shutil.copy2(f, plans / f.name)
    n_plans = len(list(plans.iterdir()))
    for d in ("4-preuves-calculs", "5-presentation"):
        (PACK / d / "description.txt").write_text(DESCRIPTION, encoding="utf-8")
    print(f"[apparat] plans-vague29/ : {n_plans} plans ; description.txt des DEUX pièces "
          "régénérées (les trois reconduites gardent leur description d'origine)")


def soumission():
    tmp = OUT / "src"
    if tmp.exists():
        shutil.rmtree(tmp)
    tmp.mkdir(parents=True)
    for f in (R / f"LISEZMOI-livrables-{EDITION}.txt",
              next((PACK / "1-manuscrit").glob("TRIADE_manuscrit_v*.pdf")),
              PACK / f"empreintes_livrables_{EDITION}.txt",
              PACK / f"rapport_verification_{EDITION}.txt"):
        shutil.copy2(f, tmp / f.name)
    chemin = OUT / f"TRIADE_soumission_{EDITION}.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(tmp.iterdir()):
            z.write(f, f.name)
    print(f"[soumission] {chemin.name} — 4 entrées, {chemin.stat().st_size} o")
    return chemin


def presentation():
    chemin = OUT / "TRIADE_presentation_v0340.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, str(f.relative_to(R)))
    print(f"[présentation] {chemin.name} — {len(zipfile.ZipFile(chemin).namelist())} entrées, "
          f"{chemin.stat().st_size} o")
    return chemin


AJOUTS_DIR = [
    # l'écart de la vague 29
    "atelier-w29cout", "atelier-w29decco", "atelier-w29expandeur",
    "atelier-w29famille", "atelier-w29moteur", "atelier-w29vaes512",
    "plans-vague29",
    # la campagne Colab v100 → v105 et son pilote
    "atelier-campagne-colab-v100", "atelier-campagne-colab-v101",
    "atelier-campagne-colab-v102", "atelier-campagne-colab-v103",
    "atelier-campagne-colab-v104", "atelier-campagne-colab-v105",
    "atelier-pilote-campagne-v105",
    # la chaîne d'entraînement vécue
    "atelier-entrainement-colab-v106", "atelier-entrainement-colab-v107",
    "atelier-entrainement-colab-v1071", "atelier-entrainement-colab-v109",
    "atelier-batterie-v108",
    "mesure-batterie-v108", "mesure-batterie-v109",
    # le dépôt du pack d'entraînement et la montée HF v2
    "atelier-depot-zenodo-train-v11",
    # la présente édition
    "pack-v340", "scripts/vague29",
]
AJOUTS_FICHIER = ["EMPREINTES-PLANS-VAGUE29.txt", "MANIFESTE-ECART-v034x.md",
                  "PLAN-V107-RLVR.md", "PLAN-V107-RLVR-PROJETE.md",
                  f"LISEZMOI-livrables-{EDITION}.txt"]


def complet():
    """Le complet = chaque entrée du complet v0.33.1 SERVIE depuis l'arbre
    courant quand le chemin y vit, sinon reprise TELLE QUELLE du v0.33.1
    (les ateliers d'ère), plus LES AJOUTS DE L'ÉCART."""
    base = R / "depot-zenodo-v0331" / "TRIADE_complet_v0.33.1.zip"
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
            if rel in vus:            # déjà servi de l'arbre au passage de la base — jamais deux fois
                continue
            z.write(f, rel)
            nouveaux += 1
    total = servis + repris + nouveaux
    print(f"[complet] {chemin.name} — {total} entrées uniques "
          f"({servis} servies de l'arbre, {repris} reprises du v0.33.1, "
          f"{nouveaux} ajouts de l'écart, {dedoublonne} doublons hérités résorbés), "
          f"{chemin.stat().st_size} o")
    return chemin


def verifie(soum, pres, comp):
    """chaque archive testée, chaque entrée relue, les cinq pièces du pack
    recoupées au manifeste, la soumission recoupée aux sources."""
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
                if n.startswith("pack-v340/") and n.rsplit("/", 1)[-1] in attendu:
                    if hashlib.sha256(donnees).hexdigest() != attendu[n.rsplit("/", 1)[-1]]:
                        raise SystemExit(f"ROUGE empreinte : {n}")
            if controle == "soumission":
                for f in (OUT / "src").iterdir():
                    if z.read(f.name) != f.read_bytes():
                        raise SystemExit(f"ROUGE soumission != source : {f.name}")
            if controle == "présentation" and len(noms) != 12:
                raise SystemExit(f"ROUGE présentation : {len(noms)} entrées != 12")
        print(f"[vérification] {chemin.name} — testzip OK, entrées relues, empreintes recoupées")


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
    (OUT / "MANIFESTE-PACKS-v0.34.0.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[manifeste] MANIFESTE-PACKS-v0.34.0.json — {len(man['packs'])} packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
