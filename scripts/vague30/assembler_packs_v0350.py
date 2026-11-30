#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DES PACKS v0.35.0 (la vague 30 close aux six axes — l'écart du
complet CLOS) : soumission, présentation, complet.

Patron : l'assemblage v0.34.0 (le patron v0310/v0320 reconduit) — mêmes rôles,
les contenus de L'ÉCART depuis v0.34.0 (les Entrées 477 à 485 du worklog). La
porte de génération v350 (V1..V7 + L1..L32 + 23/23 mutations) doit être VERTE
avant l'assemblage (le refus ferme aux assembleurs).

- soumission  : les quatre pièces au patron v0310 (le LISEZMOI MIS À JOUR de l'écart
                clos, le manuscrit v0.33.0 reconduit, le manifeste des empreintes
                v0.35.0, le rapport de vérification v0.35.0) ;
- présentation : le pack-v350 entier (les trois pièces reconduites + la preuves et la
                présentation régénérées + leurs descriptions + le manifeste + le
                rapport) ;
- complet     : chaque entrée du complet v0.34.0 SERVIE depuis l'arbre courant quand
                le chemin y vit, sinon reprise TELLE QUELLE (les ateliers d'ère),
                plus LA CLÔTURE DE L'ÉCART (les 233 pièces du complément v0340 : le
                linter vague20, la sceau-I et ses quatorze arbres d'intention, les
                sources du registre de provenance, STATUTS-EN-ATTENTE.md, le témoin
                RFC 3161 de l'époque v0.34.0, kit_bascule.py — L'ÉCART INTÉGRAL,
                comblé au pack même), plus LES AJOUTS DE L'ÉCART v0.35.0 (les six
                ateliers w30, le kit dev v1.4.0, les pousseurs, la participation
                v1.3.0 assemblée, le relevé des kits, les plans-vague30, l'ARCHIVE
                des instructions, pack-v350, scripts/vague30, les pièces racines de
                l'écart) ;
- MANIFESTE-PACKS-v0.35.0.json : les trois packs, bytes/sha256/md5.

La participation v1.3.0 N'EST PAS RÉASSEMBLÉE (elle est prête à l'Entrée 484 ;
le minting au poste du maître — le pousseur mis à jour porte les deux flux).

Aucun contenu réécrit : les pièces du pack-v350 sont copiées telles quelles ;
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
PACK = R / "pack-v350"
OUT = R / "depot-zenodo-v0350"
EDITION = "v0.35.0"
DATE_ED = "1er décembre 2026"
DESCRIPTION = f"pièce de l'édition {EDITION} (la vague 30 close aux six axes, {DATE_ED}).\n"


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
        "TRIADE_preuves_et_calculs_v0.35.0.pdf": PACK / "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.35.0.pdf",
        "TRIADE_presentation_v0350.pdf": PACK / "5-presentation/TRIADE_presentation_v0350.pdf",
    }
    for nom, chemin in pieces.items():
        if sha(chemin) != attendu[nom]:
            raise SystemExit(f"ROUGE provenance : {nom} != manifeste — assemblage refusé")
    print(f"[provenance] 5/5 VERT — les pièces égalent le manifeste {EDITION}")


def apparat():
    """les copies d'apparat : le plan de la vague 30 à plans-vague30/, les
    description.txt des pièces régénérées (la preuves et la présentation) au pack."""
    plans = R / "plans-vague30"
    plans.mkdir(exist_ok=True)
    for f in sorted(R.glob("PLAN-W30*.md")):
        shutil.copy2(f, plans / f.name)
    n_plans = len(list(plans.iterdir()))
    for d in ("4-preuves-calculs", "5-presentation"):
        (PACK / d / "description.txt").write_text(DESCRIPTION, encoding="utf-8")
    print(f"[apparat] plans-vague30/ : {n_plans} plan ; description.txt des DEUX pièces "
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
    chemin = OUT / "TRIADE_presentation_v0350.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, str(f.relative_to(R)))
    print(f"[présentation] {chemin.name} — {len(zipfile.ZipFile(chemin).namelist())} entrées, "
          f"{chemin.stat().st_size} o")
    return chemin


# LA CLÔTURE DE L'ÉCART du complet v0.34.0 (l'Entrée 484) : les 233 pièces du
# complément v0340, servies de l'arbre courant — L'ÉCART INTÉGRAL, comblé au pack même.
CLOTURE_DIR = [
    # le linter vague20 et l'ancrage de transparence (la porte les importe)
    "scripts/vague20",
    # la sceau de l'Intention et ses QUATORZE arbres (m0..m8, tls13, loupe, demo, terrain, v06)
    "m0", "m1", "m2", "m3", "m4", "m5", "m6", "m7", "m8",
    "tls13", "loupe", "demo", "terrain", "v06",
    # les sources du registre de provenance (les cinq resultats d'ateliers, le ghash,
    # le corpus v2.1) + le tableau descendant
    "atelier-ajouter-v2-pgodgk35l", "atelier-ajouter-v3-5nwnwoceo",
    "atelier-ajouter-v4-842vqyy1k", "atelier-ajouter-v5-yfkpml1j2",
    "atelier-gabarits-o5apue194", "atelier-ghash-agrege-h1mz2sr8s",
    "depot-zenodo-corpus-v21", "replication-v17",
    # le recompte du banc (C10)
    "atelier-w17-patch-a-chaud",
]
CLOTURE_FICHIER = [
    # le registre des statuts que le linter lit (C16)
    "STATUTS-EN-ATTENTE.md",
    # le LISEZMOI du complément (l'écart nommé, la voie du geste) — posé à la racine
    "LISEZMOI-COMPLEMENT.txt",
    # le témoin RFC 3161 de l'époque v0.34.0 (l'ancre de V6 d'antan)
    "atelier-w20-sec/temoin-epoch-v0.34.0.json",
    "atelier-w20-sec/temoin-epoch-v0.34.0.tsq",
    "atelier-w20-sec/temoin-epoch-v0.34.0.tsr",
    # le manifeste de l'écart nommé (la dette de v0.34.x, close ici)
    "MANIFESTE-ECART-v034x.md",
]

# LES AJOUTS DE L'ÉCART v0.35.0 (la vague 30 vécue + les kits + la clôture de la vague)
AJOUTS_DIR = [
    # les six ateliers de la vague 30
    "atelier-w30memoire", "atelier-w30vaes512opt", "atelier-w30tempsconstant",
    "atelier-w30replication", "atelier-w30famille", "atelier-w30cout",
    # le kit développeur v1.4.0
    "atelier-kit-dev-v140",
    # les pousseurs (la voie du minting au poste du maître)
    "atelier-pousseur-zenodo-v100", "atelier-pousseur-zenodo-v0340",
    "atelier-pousseur-suite-480",
    # la participation v1.3.0 assemblée + le relevé des kits
    "atelier-participation-v130", "atelier-releve-kits-478",
    # la clôture de la vague : les instructions archivées
    "ARCHIVE/instructions_vague30_20261130",
    # la présente édition
    "pack-v350", "scripts/vague30", "plans-vague30",
]
AJOUTS_FICHIER = ["EMPREINTES-PLANS-VAGUE30.txt",
                  f"LISEZMOI-livrables-{EDITION}.txt"]


def complet():
    """Le complet = chaque entrée du complet v0.34.0 SERVIE depuis l'arbre
    courant quand le chemin y vit, sinon reprise TELLE QUELLE du v0.34.0
    (les ateliers d'ère), plus LA CLÔTURE DE L'ÉCART + LES AJOUTS DE L'ÉCART."""
    base = R / "depot-zenodo-v0340" / "TRIADE_complet_v0.34.0.zip"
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
        for d in CLOTURE_DIR + AJOUTS_DIR:
            p = R / d
            if not p.exists():
                continue
            for f in p.rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts and ".git" not in f.parts:
                    ajouts.append(f)
        for nom in CLOTURE_FICHIER + AJOUTS_FICHIER:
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
          f"({servis} servies de l'arbre, {repris} reprises du v0.34.0, "
          f"{nouveaux} ajouts de la clôture et de l'écart, {dedoublonne} doublons "
          f"hérités résorbés), {chemin.stat().st_size} o")
    return chemin


def verifie(soum, pres, comp):
    """chaque archive testée, chaque entrée relue, les cinq pièces du pack
    recoupées au manifeste, la soumission recoupée aux sources, LA CLÔTURE
    recoupée au manifeste du complément (chaque pièce de l'écart nommé vit au
    complet — l'écart intégral CLOS)."""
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
                if n.startswith("pack-v350/") and n.rsplit("/", 1)[-1] in attendu:
                    if hashlib.sha256(donnees).hexdigest() != attendu[n.rsplit("/", 1)[-1]]:
                        raise SystemExit(f"ROUGE empreinte : {n}")
            if controle == "soumission":
                for f in (OUT / "src").iterdir():
                    if z.read(f.name) != f.read_bytes():
                        raise SystemExit(f"ROUGE soumission != source : {f.name}")
            if controle == "présentation" and len(noms) != 12:
                raise SystemExit(f"ROUGE présentation : {len(noms)} entrées != 12")
        print(f"[vérification] {chemin.name} — testzip OK, entrées relues, empreintes recoupées")
    # LA CLÔTURE : chaque pièce du complément v0340 vit au complet v0.35.0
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
        print(f"[clôture] {len(attendus)}/{len(attendus)} VERT — chaque pièce de l'écart "
              "nommé (le complément v0340) vit au complet — L'ÉCART INTÉGRAL CLOS")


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
    (OUT / "MANIFESTE-PACKS-v0.35.0.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[manifeste] MANIFESTE-PACKS-v0.35.0.json — {len(man['packs'])} packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
