#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DES PACKS v0.43.0 — L'ÉDITION DES DEUX RÈGLES (la commande du
maître au chat « la production v0.43.0, le pousseur corpus — go pour ça ») :
soumission, présentation, complet.

Patron : l'assemblage v0.42.0 (assembler_packs_v0420.py). La porte de
génération v0.43.0 (V1..V7 + L1..L43 + 42 mutations) et la porte des
valeurs (zéro perte, zéro fabrication — LE REFUS VALEUR-FABRIQUÉE
RECONDUIT + ses deux mutations) sont VERTES avant l'assemblage (le refus
ferme aux assembleurs) ; la provenance des six pièces est recoupée au
manifeste AVANT tout geste.

- complet : chaque entrée du complet v0.42.0 SERVIE depuis l'arbre courant
  quand le chemin y vit, sinon reprise TELLE QUELLE (les ateliers d'ère),
  plus LES AJOUTS DE L'ÉCART v0.43.0 (LA MATIÈRE DES TRAVAUX DEPUIS : le
  corpus v2.4 des deux règles [l'atelier + le zip de preuves] ; la
  participation v1.5.0 [l'assemblage, la pré-vérification, le pousseur
  v1.2.4, la division en trois parties] ; le kit dev v1.4.5 [le pousseur
  v1.2.3, le minting au clic] ; les registres multi-sessions au jour ; la
  présente édition [pack-v430 + atelier-edition-v0430 +
  scripts/editionv0430]), le LISEZMOI. Les définitions CI (.github/)
  demeurent HORS du complet.
- MANIFESTE-PACKS-v0.43.0.json : les trois packs, bytes/sha256/md5.
- LE COMPLET v0.42.0 DE BASE est REMONTÉ de ses deux parties au dépôt si le
  zip entier n'y vit pas (le cat rend l'octet pour octet le md5 du
  MANIFESTE-PACKS-v0.42.0.json — le miroir de transport reconstruit, puis
  retiré au geste : le dépôt ne porte que les parties).

LE DOI v0.43.0 NAÎT DU GESTE (le brouillon de nouvelle version né du
record v0.42.0 au CLIC DU MAÎTRE sur le pousseur 1-clic v1.2.3) — jamais
inventé avant : la règle du projet."""
import hashlib
import json
import pathlib
import re
import shutil
import sys
import zipfile

R = pathlib.Path(__file__).resolve().parents[2]
PACK = R / "pack-v430"
OUT = R / "depot-zenodo-v0430"
EDITION = "v0.43.0"
DATE_ED = "19 décembre 2026"


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def md5(p):
    return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()


def _base_complet():
    """le complet v0.42.0 de base : le zip entier s'il vit, sinon REMONTÉ du
    cat de ses deux parties (le md5 recoupé au MANIFESTE-PACKS v0.42.0 — le
    miroir de transport reconstruit au geste, retiré après l'assemblage)."""
    entier = R / "depot-zenodo-v0420" / "TRIADE_complet_v0.42.0.zip"
    if entier.exists():
        return entier, False
    p1 = R / "depot-zenodo-v0420" / "TRIADE_complet_v0.42.0.zip.part1"
    p2 = R / "depot-zenodo-v0420" / "TRIADE_complet_v0.42.0.zip.part2"
    attendu = json.loads((R / "depot-zenodo-v0420" / "MANIFESTE-PACKS-v0.42.0.json")
                         .read_text(encoding="utf-8"))["packs"]["TRIADE_complet_v0.42.0.zip"]["md5"]
    entier.write_bytes(p1.read_bytes() + p2.read_bytes())
    obtenu = md5(entier)
    if obtenu != attendu:
        entier.unlink()
        raise SystemExit(f"[assemblage] ROUGE remontage : md5 {obtenu} != {attendu}")
    print(f"[remontage] le complet v0.42.0 reconstruit de ses deux parties — md5 {obtenu} VERT")
    return entier, True


def recoup_manifeste():
    """la provenance avant tout geste : les six pièces == le manifeste."""
    attendu = {}
    for ligne in (PACK / f"empreintes_livrables_{EDITION}.txt").read_text(
            encoding="utf-8").splitlines():
        m = re.match(r"^([0-9a-f]{64})\s+(.+)$", ligne.strip())
        if m:
            attendu[m.group(2)] = m.group(1)
    pieces = {
        "TRIADE_manuscrit_noyau_v0.43.0.pdf": PACK / "1-manuscrit/TRIADE_manuscrit_noyau_v0.43.0.pdf",
        "TRIADE_annexes_v0.43.0.pdf": PACK / "1-manuscrit/TRIADE_annexes_v0.43.0.pdf",
        "Protocole_TRIADE_v0.15.24_Specification.pdf": PACK / "2-specification/Protocole_TRIADE_v0.15.24_Specification.pdf",
        "Livre_du_Coffre_TRIADE_CF1-CF3_v1.23.pdf": PACK / "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.23.pdf",
        "TRIADE_preuves_et_calculs_v0.43.0.pdf": PACK / "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.43.0.pdf",
        "TRIADE_presentation_v0430.pdf": PACK / "5-presentation/TRIADE_presentation_v0430.pdf",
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
              PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.43.0.pdf",
              PACK / "1-manuscrit" / "TRIADE_annexes_v0.43.0.pdf",
              PACK / f"empreintes_livrables_{EDITION}.txt",
              PACK / "RAPPORT-VERIFICATION-v0430.txt"):
        shutil.copy2(f, tmp / f.name)
    chemin = OUT / f"TRIADE_soumission_{EDITION}.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(tmp.iterdir()):
            z.write(f, f.name)
    print(f"[soumission] {chemin.name} — 5 entrées (le manuscrit en deux fichiers), "
          f"{chemin.stat().st_size} o")
    return chemin


def presentation():
    chemin = OUT / f"TRIADE_presentation_v0430.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, str(f.relative_to(R)))
    print(f"[présentation] {chemin.name} — {len(zipfile.ZipFile(chemin).namelist())} entrées, "
          f"{chemin.stat().st_size} o")
    return chemin


# LES AJOUTS DE L'ÉCART v0.43.0 (LA MATIÈRE DES TRAVAUX DEPUIS v0.42.0 —
# la chaîne de participation, le corpus des deux règles, le kit, les
# registres au jour ; la présente édition)
AJOUTS_DIR = [
    # LE CORPUS v2.4 DES DEUX RÈGLES (l'Entrée 615 — la voie fine-tuning)
    "atelier-corpusv24-deuxregles",
    # LA CHAÎNE DE PARTICIPATION (l'assemblage + la pré-vérification)
    "atelier-participation-v150",
    # LES POUSSEURS 1-CLIC (le kitdev v1.2.3 — le minting au clic ; la
    # participation v1.2.4 — le minting au clic)
    "atelier-pousseur-kitdev-v123",
    "atelier-pousseur-participation-v124",
    # LA DIVISION DU PACK DE PARTICIPATION (le miroir de transport, 3 parties)
    "depot-participation-v15",
    # LA PRÉSENTE ÉDITION
    "pack-v430", "atelier-edition-v0430",
    "scripts/editionv0430",
    # LES REGISTRES MULTI-SESSIONS AU JOUR (les consignes/fiches/journaux depuis le 16/12)
    "CHANTIERS", "CONSIGNES", "SESSIONS",
]
AJOUTS_FICHIER = [
    # le kit développeur minté (v1.4.5 au dépôt)
    "TRIADE_kit_developpement_v1.4.5.zip",
    # l'inventaire des packs au jour (le relevé du 18/12)
    "INVENTAIRE-PACKS-20261218.txt",
    # le présent LISEZMOI
    f"LISEZMOI-livrables-{EDITION}.txt",
]
INTERMÉDIARES = {".aux", ".log", ".out", ".bbl", ".blg", ".synctex.gz"}


def _est_intermédiaire(f):
    return f.suffix in INTERMÉDIARES or f.name.endswith(".synctex.gz")


def complet(base):
    """Le complet = chaque entrée du complet v0.42.0 SERVIE depuis l'arbre
    courant quand le chemin y vit, sinon reprise TELLE QUELLE du v0.42.0
    (les ateliers d'ère), plus LES AJOUTS DE L'ÉCART (les intermédiaires de
    compilation exclus — les sources et pièces demeurent)."""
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
        EXCLUSIONS_DUPLICATA = set()  # aucune à l'écart v0.43.0 (le lot
        # participation ne porte pas le pack — la division le porte)
        for d in AJOUTS_DIR:
            p = R / d
            if not p.exists():
                continue
            for f in p.rglob("*"):
                if f.is_file() and "__pycache__" not in f.parts and ".git" not in f.parts \
                        and not _est_intermédiaire(f) \
                        and str(f.relative_to(R)) not in EXCLUSIONS_DUPLICATA:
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
          f"({servis} servies de l'arbre, {repris} reprises du v0.42.0, "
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
                if n.startswith("pack-v430/") and n.rsplit("/", 1)[-1] in attendu:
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
    # L'ÉCART v0.43.0 RECOUPÉ : la matière des travaux depuis vit au complet
    for piece_ecart in (
            # la présente édition
            "atelier-edition-v0430/TRIADE_manuscrit_noyau_v0.43.0.pdf",
            "atelier-edition-v0430/TRIADE_annexes_v0.43.0.pdf",
            "atelier-edition-v0430/construire_v0430.py",
            "atelier-edition-v0430/TRIADE_manuscrit_noyau_v0.42.0.pdf",
            "pack-v430/1-manuscrit/TRIADE_manuscrit_noyau_v0.43.0.pdf",
            "pack-v430/2-specification/Protocole_TRIADE_v0.15.24_Specification.pdf",
            "pack-v430/3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.23.pdf",
            "pack-v430/4-preuves-calculs/TRIADE_preuves_et_calculs_v0.43.0.pdf",
            "pack-v430/5-presentation/TRIADE_presentation_v0430.pdf",
            "pack-v430/RAPPORT-VERIFICATION-v0430.txt",
            "scripts/editionv0430/generer_pieces_v0430.py",
            "scripts/editionv0430/porte_valeurs_v0430.py",
            "scripts/editionv0430/porte_generation_v0430.py",
            "scripts/editionv0430/assembler_packs_v0430.py",
            # le corpus v2.4 des deux règles
            "atelier-corpusv24-deuxregles/LISEZMOI-ATELIER-CORPUS-V24.md",
            "atelier-corpusv24-deuxregles/TRIADE-corpus-v24-deuxregles-20261219.zip",
            "atelier-corpusv24-deuxregles/registre-derivation-v24.json",
            "atelier-corpusv24-deuxregles/dataset-v2.4/MANIFESTE.json",
            # la chaîne de participation
            "atelier-participation-v150/preverification/rapport-v150.txt",
            "atelier-pousseur-kitdev-v123/LISEZMOI-PUSHER-KITDEV-V123.txt",
            "atelier-pousseur-participation-v124/LISEZMOI-PUSHER-PARTICIPATION-V124.txt",
            "depot-participation-v15/MANIFESTE-DIVISION-v1.5.0.json",
            # le kit dev minté
            "TRIADE_kit_developpement_v1.4.5.zip",
            # les registres multi-sessions au jour
            "PROTOCOLE-SESSIONS-Z.md",
            "TABLEAU-DE-BORD.md",
            # le LISEZMOI du set
            "LISEZMOI-livrables-v0.43.0.txt",
    ):
        if piece_ecart not in set(zipfile.ZipFile(comp).namelist()):
            raise SystemExit(f"ROUGE écart v0.43.0 : {piece_ecart} absente du complet")
    print("[écart v0.43.0] la matière des travaux depuis v0.42.0 vit au complet — recoupé")
    # LES JETONS RECOUPÉS : les fichiers du témoin v0.43.0 vivent à l'arbre
    for jeton in ("atelier-w20-sec/temoin-epoch-v0.43.0.tsr",
                  "atelier-w20-sec/temoin-epoch-v0.43.0.tsq",
                  "atelier-w20-sec/temoin-epoch-v0.43.0.json"):
        if not (R / jeton).is_file():
            raise SystemExit(f"ROUGE jetons : {jeton} absent de l'arbre — le remède exige "
                             "les fichiers au même geste que le journal")
    print("[jetons v0.43.0] les trois fichiers du témoin vivent à l'arbre — "
          "prêts au commit au même geste que le journal")


def main():
    recoup_manifeste()
    OUT.mkdir(parents=True, exist_ok=True)
    base, remonte = _base_complet()
    try:
        soum = soumission()
        pres = presentation()
        comp = complet(base)
        verifie(soum, pres, comp)
    finally:
        if remonte:
            base.unlink()
            print("[remontage] le zip entier du v0.42.0 retiré du dépôt — "
                  "seules les PARTIES y demeurent (le miroir de transport)")
    man = {
        "edition": EDITION,
        "packs": {
            p.name: {"bytes": p.stat().st_size, "sha256": sha(p), "md5": md5(p)}
            for p in (soum, pres, comp)
        },
    }
    (OUT / "MANIFESTE-PACKS-v0.43.0.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[manifeste] MANIFESTE-PACKS-v0.43.0.json — {len(man['packs'])} packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
