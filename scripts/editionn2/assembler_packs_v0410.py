#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DES PACKS v0.41.0 (L'ÉDITION N=2 — la commande du maître
« go édition suivante CH-03 » : la déclaration N=2 et le κ aux registres,
les deux résidus de la porte des valeurs corrigés, le resource_type
honnête) : soumission, présentation, complet.

Patron : l'assemblage v0.40.1 (assembler_packs_v0401.py). La porte de
génération v0.41.0 (V1..V7 + L1..L43 + 42 mutations) et la porte des
valeurs (655 → 661, zéro perte, zéro fabrication — LE REFUS
VALEUR-FABRIQUÉE IMPLÉMENTÉ + ses deux mutations) sont VERTES avant
l'assemblage (le refus ferme aux assembleurs) ; la provenance des six
pièces est recoupée au manifeste AVANT tout geste.

- complet : chaque entrée du complet v0.40.1 SERVIE depuis l'arbre courant
  quand le chemin y vit, sinon reprise TELLE QUELLE (les ateliers d'ère),
  plus LES AJOUTS DE L'ÉCART v0.41.0 (LA MATIÈRE DES TRAVAUX DEPUIS : le
  système multi-sessions [le protocole, le tableau, les fiches chantiers,
  les consignes, les journaux d'annexe], CH-12 P6 la conformance générative
  [atelier-w37p6conformance], les kits exe GUI [tests-windows 0-clic v100,
  terrain P4 v100/v101], la présente édition [pack-v410 + atelier-
  editionn2 + scripts/editionn2 + spec_v220 + livre_v24], le LISEZMOI).
  Les définitions CI (.github/) demeurent HORS du complet.
- MANIFESTE-PACKS-v0.41.0.json : les trois packs, bytes/sha256/md5.

LE DOI v0.41.0 NAÎT DU GESTE (le brouillon de nouvelle version né du
record v0.40.1) — jamais inventé avant : la règle du projet."""
import hashlib
import json
import pathlib
import re
import shutil
import sys
import zipfile

R = pathlib.Path(__file__).resolve().parents[2]
PACK = R / "pack-v410"
OUT = R / "depot-zenodo-v0410"
EDITION = "v0.41.0"
DATE_ED = "10 décembre 2026"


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
        "TRIADE_manuscrit_noyau_v0.41.0.pdf": PACK / "1-manuscrit/TRIADE_manuscrit_noyau_v0.41.0.pdf",
        "TRIADE_annexes_v0.41.0.pdf": PACK / "1-manuscrit/TRIADE_annexes_v0.41.0.pdf",
        "Protocole_TRIADE_v0.15.22_Specification.pdf": PACK / "2-specification/Protocole_TRIADE_v0.15.22_Specification.pdf",
        "Livre_du_Coffre_TRIADE_CF1-CF3_v1.21.pdf": PACK / "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.21.pdf",
        "TRIADE_preuves_et_calculs_v0.41.0.pdf": PACK / "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.41.0.pdf",
        "TRIADE_presentation_v0410.pdf": PACK / "5-presentation/TRIADE_presentation_v0410.pdf",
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
              PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.41.0.pdf",
              PACK / "1-manuscrit" / "TRIADE_annexes_v0.41.0.pdf",
              PACK / f"empreintes_livrables_{EDITION}.txt",
              PACK / "RAPPORT-VERIFICATION-v0410.txt"):
        shutil.copy2(f, tmp / f.name)
    chemin = OUT / f"TRIADE_soumission_{EDITION}.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(tmp.iterdir()):
            z.write(f, f.name)
    print(f"[soumission] {chemin.name} — 5 entrées (le manuscrit en deux fichiers), "
          f"{chemin.stat().st_size} o")
    return chemin


def presentation():
    chemin = OUT / f"TRIADE_presentation_v0410.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, str(f.relative_to(R)))
    print(f"[présentation] {chemin.name} — {len(zipfile.ZipFile(chemin).namelist())} entrées, "
          f"{chemin.stat().st_size} o")
    return chemin


# LES AJOUTS DE L'ÉCART v0.41.0 (LA MATIÈRE DES TRAVAUX DEPUIS v0.40.1 —
# le système multi-sessions, CH-12 P6, les kits exe GUI, la présente édition)
AJOUTS_DIR = [
    # CH-12 P6 — la conformance générative généralisée (S04, le 10/12)
    "atelier-w37p6conformance",
    # les kits exe GUI (le patron 0-clic à la commande du maître)
    "atelier-tests-windows-0clic-v100",
    "atelier-terrainp4-0clic-v100", "atelier-terrainp4-0clic-v101",
    # le système multi-sessions (les Entrées 575–582)
    "CHANTIERS", "CONSIGNES", "SESSIONS",
    # la présente édition
    "pack-v410", "atelier-editionn2", "scripts/editionn2",
    "scripts/spec_v220", "scripts/livre_v24",
]
AJOUTS_FICHIER = ["PROTOCOLE-SESSIONS-Z.md", "TABLEAU-DE-BORD.md",
                  "INSTRUCTION-DEMARRAGE-SESSION.txt",
                  f"LISEZMOI-livrables-{EDITION}.txt"]
INTERMÉDIARES = {".aux", ".log", ".out", ".bbl", ".blg", ".synctex.gz"}


def _est_intermédiaire(f):
    return f.suffix in INTERMÉDIARES or f.name.endswith(".synctex.gz")


def complet():
    """Le complet = chaque entrée du complet v0.40.1 SERVIE depuis l'arbre
    courant quand le chemin y vit, sinon reprise TELLE QUELLE du v0.40.1
    (les ateliers d'ère), plus LES AJOUTS DE L'ÉCART (les intermédiaires de
    compilation exclus — les sources et pièces demeurent)."""
    base = R / "depot-zenodo-v0401" / "TRIADE_complet_v0.40.1.zip"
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
          f"({servis} servies de l'arbre, {repris} reprises du v0.40.1, "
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
                if n.startswith("pack-v410/") and n.rsplit("/", 1)[-1] in attendu:
                    if hashlib.sha256(donnees).hexdigest() != attendu[n.rsplit("/", 1)[-1]]:
                        raise SystemExit(f"ROUGE empreinte : {n}")
            if controle == "soumission":
                for f in (OUT / "src").iterdir():
                    if z.read(f.name) != f.read_bytes():
                        raise SystemExit(f"ROUGE soumission != source : {f.name}")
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
    # L'ÉCART v0.41.0 RECOUPÉ : la matière des travaux depuis vit au complet
    for piece_ecart in (
            # la présente édition
            "atelier-editionn2/TRIADE_manuscrit_noyau_v0.41.0.pdf",
            "atelier-editionn2/TRIADE_annexes_v0.41.0.pdf",
            "atelier-editionn2/porte_valeurs_v0410.py",
            "atelier-editionn2/RAPPORT-VERIFICATION-v0410.txt",
            "pack-v410/1-manuscrit/TRIADE_manuscrit_noyau_v0.41.0.pdf",
            "pack-v410/4-preuves-calculs/TRIADE_preuves_et_calculs_v0.41.0.pdf",
            "pack-v410/RAPPORT-VERIFICATION-v0410.txt",
            "scripts/editionn2/generer_pieces_v0410.py",
            "scripts/editionn2/porte_generation_v0410.py",
            "scripts/spec_v220/Protocole_TRIADE_v0.15.22_Specification.pdf",
            "scripts/livre_v24/Livre_du_Coffre_TRIADE_CF1-CF3_v1.21.pdf",
            # le système multi-sessions
            "PROTOCOLE-SESSIONS-Z.md",
            "TABLEAU-DE-BORD.md",
            "CHANTIERS/CH-03.md",
            "CONSIGNES/AU-MAITRE/C-20261210-evaluation-v0401.md",
            "INSTRUCTION-DEMARRAGE-SESSION.txt",
            # CH-12 P6
            "atelier-w37p6conformance/rapport-p6.txt",
            "atelier-w37p6conformance/conformance_generative.py",
            # les kits exe GUI
            "atelier-tests-windows-0clic-v100/rapport-tests-windows-0clic.txt",
            "atelier-terrainp4-0clic-v100/PLAN-TERRAIN-P4-0CLIC.md",
            "atelier-terrainp4-0clic-v101/RAPPORT-TERRAIN-P4-V101.txt",
            "atelier-terrainp4-0clic-v101/TRIADE_kit_terrain_p4_0clic_v101.zip"):
        if piece_ecart not in set(zipfile.ZipFile(comp).namelist()):
            raise SystemExit(f"ROUGE écart v0.41.0 : {piece_ecart} absente du complet")
    print("[écart v0.41.0] la matière des travaux depuis v0.40.1 vit au complet — recoupé")
    # LE REMÈDE AUX JETONS RECOUPÉ : les fichiers jetons v0.41.0 vivent à l'arbre
    for jeton in ("atelier-w20-sec/temoin-epoch-v0.41.0.tsr",
                  "atelier-w20-sec/temoin-epoch-v0.41.0.tsq",
                  "atelier-w20-sec/temoin-epoch-v0.41.0.json"):
        if not (R / jeton).is_file():
            raise SystemExit(f"ROUGE jetons : {jeton} absent de l'arbre — le remède exige "
                             "les fichiers au même geste que le journal")
    print("[jetons v0.41.0] les trois fichiers du témoin vivent à l'arbre — "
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
    (OUT / "MANIFESTE-PACKS-v0.41.0.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[manifeste] MANIFESTE-PACKS-v0.41.0.json — {len(man['packs'])} packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
