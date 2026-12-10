#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DES PACKS v0.36.0 (la vague de l'audit — les sept résidus corrigés,
le linter étendu, la re-mesure close aux quatre familles) : soumission,
présentation, complet.

Patron : l'assemblage v0.35.0 (le patron v0310/v0320 reconduit) — mêmes rôles,
les contenus de L'ÉCART depuis v0.35.0 (les Entrées 486 à 495 du worklog). La
porte de génération v360 (V1..V7 + L1..L36 + 29/29 mutations) doit être VERTE
avant l'assemblage (le refus ferme aux assembleurs) — elle le fut à la reprise du
02/12 après les DEUX causes corrigées nommées au rapport (les lignes CIBLES.md de
la re-mesure ; la classe C8 chronologique).

- soumission  : les quatre pièces au patron v0310 (le LISEZMOI MIS À JOUR de l'écart,
                le manuscrit v0.33.0 reconduit, le manifeste des empreintes v0.36.0,
                le rapport de vérification v0.36.0 — les refus de la première passe
                et leurs causes y sont nommés) ;
- présentation : le pack-v360 entier (les trois pièces reconduites + la preuves et la
                présentation régénérées + leurs descriptions + le manifeste + le
                rapport) ;
- complet     : chaque entrée du complet v0.35.0 SERVIE depuis l'arbre courant quand
                le chemin y vit, sinon reprise TELLE QUELLE (les ateliers d'ère),
                plus LES AJOUTS DE L'ÉCART v0.36.0 (la chaîne des prompts 2-7 aux six
                ateliers w31, le harnais v2 et la re-mesure atelier-w31rouges, les
                bras Colab atelier-brcolab-w31, la présente édition pack-v360 +
                scripts/vague31, l'archive des instructions de la vague 31,
                EMPREINTES-PLANS-VAGUE31.txt, le LISEZMOI de l'écart). Les définitions
                CI (.github/) demeurent HORS du complet (la convention des éditions
                précédentes : le complet porte la trace de recherche, les workflows
                vivent à GitHub) ;
- MANIFESTE-PACKS-v0.36.0.json : les trois packs, bytes/sha256/md5.

La participation v1.3.0 N'EST PAS RÉASSEMBLÉE (mintée au record 24701284, CONFORME
byte-byte — le faux rouge de l'Entrée 486 diagnostiqué, aucune v1.3.1 requise) ; le
train v1.1.0 et le kit dev v1.4.0 demeurent à leurs gestes propres.

Aucun contenu réécrit : les pièces du pack-v360 sont copiées telles quelles ;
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
PACK = R / "pack-v360"
OUT = R / "depot-zenodo-v0360"
EDITION = "v0.36.0"
DATE_ED = "2 décembre 2026"
DESCRIPTION = f"pièce de l'édition {EDITION} (la vague de l'audit — les sept résidus corrigés, les quatre classes, {DATE_ED}).\n"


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
        "TRIADE_preuves_et_calculs_v0.36.0.pdf": PACK / "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.36.0.pdf",
        "TRIADE_presentation_v0360.pdf": PACK / "5-presentation/TRIADE_presentation_v0360.pdf",
    }
    for nom, chemin in pieces.items():
        if sha(chemin) != attendu[nom]:
            raise SystemExit(f"ROUGE provenance : {nom} != manifeste — assemblage refusé")
    print(f"[provenance] 5/5 VERT — les pièces égalent le manifeste {EDITION}")


def apparat():
    """les copies d'apparat : les description.txt des pièces régénérées (la preuves
    et la présentation) au pack — les plans de la vague 31 vivent DANS leurs ateliers
    (PLAN-OPT21.md, PLAN-W31VAES.md, PLAN-DIAGNOSTIC-ROUGES-W31.md, PLAN-HARNAIS-V2.md),
    leurs empreintes à EMPREINTES-PLANS-VAGUE31.txt à la racine."""
    for d in ("4-preuves-calculs", "5-presentation"):
        (PACK / d / "description.txt").write_text(DESCRIPTION, encoding="utf-8")
    print("[apparat] description.txt des DEUX pièces régénérées (les trois reconduites "
          "gardent leur description d'origine) ; les plans de la vague 31 demeurent à "
          "leurs ateliers — empreintes à EMPREINTES-PLANS-VAGUE31.txt")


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
    chemin = OUT / f"TRIADE_presentation_v0360.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, str(f.relative_to(R)))
    print(f"[présentation] {chemin.name} — {len(zipfile.ZipFile(chemin).namelist())} entrées, "
          f"{chemin.stat().st_size} o")
    return chemin


# LES AJOUTS DE L'ÉCART v0.36.0 (la vague de l'audit + la chaîne des prompts 2-7 +
# la re-mesure close aux quatre familles)
AJOUTS_DIR = [
    # la chaîne des prompts 2-7 (l'Entrée 488)
    "atelier-w31tempsconstant", "atelier-w31opt21", "atelier-w31openweights",
    "atelier-w31vaes512mat", "atelier-w31cloture", "atelier-w31replication2",
    # le harnais v2, le diagnostic des rouges et la re-mesure (les Entrées 492-495)
    "atelier-w31rouges",
    # les bras Colab W31 — le pilote par tranches et les runbooks (les Entrées 489-491)
    "atelier-brcolab-w31",
    # la clôture de la vague 31 : les instructions de l'audit archivées (l'Entrée 487)
    "ARCHIVE/instructions_vague31_20261201",
    # la présente édition
    "pack-v360", "scripts/vague31",
]
AJOUTS_FICHIER = ["EMPREINTES-PLANS-VAGUE31.txt",
                  f"LISEZMOI-livrables-{EDITION}.txt"]


def complet():
    """Le complet = chaque entrée du complet v0.35.0 SERVIE depuis l'arbre
    courant quand le chemin y vit, sinon reprise TELLE QUELLE du v0.35.0
    (les ateliers d'ère), plus LES AJOUTS DE L'ÉCART."""
    base = R / "depot-zenodo-v0350" / "TRIADE_complet_v0.35.0.zip"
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
          f"({servis} servies de l'arbre, {repris} reprises du v0.35.0, "
          f"{nouveaux} ajouts de l'écart, {dedoublonne} doublons "
          f"hérités résorbés), {chemin.stat().st_size} o")
    return chemin


def verifie(soum, pres, comp):
    """chaque archive testée, chaque entrée relue, les cinq pièces du pack
    recoupées au manifeste, la soumission recoupée aux sources, la CLÔTURE
    HÉRITÉE recoupée au manifeste du complément (la fermeture d'antan demeure
    fermeture : chaque pièce de l'écart nommé du v0.34.0 vit toujours au complet)."""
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
                if n.startswith("pack-v360/") and n.rsplit("/", 1)[-1] in attendu:
                    if hashlib.sha256(donnees).hexdigest() != attendu[n.rsplit("/", 1)[-1]]:
                        raise SystemExit(f"ROUGE empreinte : {n}")
            if controle == "soumission":
                for f in (OUT / "src").iterdir():
                    if z.read(f.name) != f.read_bytes():
                        raise SystemExit(f"ROUGE soumission != source : {f.name}")
            if controle == "présentation" and len(noms) != 12:
                raise SystemExit(f"ROUGE présentation : {len(noms)} entrées != 12")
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
    (OUT / "MANIFESTE-PACKS-v0.36.0.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[manifeste] MANIFESTE-PACKS-v0.36.0.json — {len(man['packs'])} packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
