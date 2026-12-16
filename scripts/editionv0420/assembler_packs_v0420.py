#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DES PACKS v0.42.0 — L'ÉDITION DU RUN RL (la commande du
maître « Evaluation avant/après au manuscrit de la publication » ; le
minting préparé au pousseur 1-clic) : soumission, présentation, complet.

Patron : l'assemblage v0.41.0 (assembler_packs_v0410.py). La porte de
génération v0.42.0 (V1..V7 + L1..L43 + 42 mutations) et la porte des
valeurs (660 -> 676, zéro perte, zéro fabrication — LE REFUS
VALEUR-FABRIQUÉE RECONDUIT + ses deux mutations) sont VERTES avant
l'assemblage (le refus ferme aux assembleurs) ; la provenance des six
pièces est recoupée au manifeste AVANT tout geste.

- complet : chaque entrée du complet v0.41.0 SERVIE depuis l'arbre courant
  quand le chemin y vit, sinon reprise TELLE QUELLE (les ateliers d'ère),
  plus LES AJOUTS DE L'ÉCART v0.42.0 (LA MATIÈRE DES TRAVAUX DEPUIS : la
  campagne couveuse v16–v19 et les notebooks v15–v19 ; la cérémonie de
  re-signature v110 ; les pousseurs RL v120/v121 — le minting du train
  vécu au clic du maître ; le kit développeur v1.4.1→v1.4.3 [l'A6 : le
  cœur sur Android] ; les registres multi-sessions au jour ; le RETEX
  VoixLocale-MC], la présente édition [pack-v420 + atelier-edition-v0420
  + scripts/editionv0420 + spec_v230 + livre_v25], le LISEZMOI).
  Les définitions CI (.github/) demeurent HORS du complet.
- MANIFESTE-PACKS-v0.42.0.json : les trois packs, bytes/sha256/md5.

LE DOI v0.42.0 NAÎT DU GESTE (le brouillon de nouvelle version né du
record v0.41.0 au CLIC DU MAÎTRE sur le pousseur 1-clic) — jamais inventé
avant : la règle du projet."""
import hashlib
import json
import pathlib
import re
import shutil
import sys
import zipfile

R = pathlib.Path(__file__).resolve().parents[2]
PACK = R / "pack-v420"
OUT = R / "depot-zenodo-v0420"
EDITION = "v0.42.0"
DATE_ED = "16 décembre 2026"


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
        "TRIADE_manuscrit_noyau_v0.42.0.pdf": PACK / "1-manuscrit/TRIADE_manuscrit_noyau_v0.42.0.pdf",
        "TRIADE_annexes_v0.42.0.pdf": PACK / "1-manuscrit/TRIADE_annexes_v0.42.0.pdf",
        "Protocole_TRIADE_v0.15.23_Specification.pdf": PACK / "2-specification/Protocole_TRIADE_v0.15.23_Specification.pdf",
        "Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf": PACK / "3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf",
        "TRIADE_preuves_et_calculs_v0.42.0.pdf": PACK / "4-preuves-calculs/TRIADE_preuves_et_calculs_v0.42.0.pdf",
        "TRIADE_presentation_v0420.pdf": PACK / "5-presentation/TRIADE_presentation_v0420.pdf",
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
              PACK / "1-manuscrit" / "TRIADE_manuscrit_noyau_v0.42.0.pdf",
              PACK / "1-manuscrit" / "TRIADE_annexes_v0.42.0.pdf",
              PACK / f"empreintes_livrables_{EDITION}.txt",
              PACK / "RAPPORT-VERIFICATION-v0420.txt"):
        shutil.copy2(f, tmp / f.name)
    chemin = OUT / f"TRIADE_soumission_{EDITION}.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(tmp.iterdir()):
            z.write(f, f.name)
    print(f"[soumission] {chemin.name} — 5 entrées (le manuscrit en deux fichiers), "
          f"{chemin.stat().st_size} o")
    return chemin


def presentation():
    chemin = OUT / f"TRIADE_presentation_v0420.zip"
    with zipfile.ZipFile(chemin, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for f in sorted(PACK.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts:
                z.write(f, str(f.relative_to(R)))
    print(f"[présentation] {chemin.name} — {len(zipfile.ZipFile(chemin).namelist())} entrées, "
          f"{chemin.stat().st_size} o")
    return chemin


# LES AJOUTS DE L'ÉCART v0.42.0 (LA MATIÈRE DES TRAVAUX DEPUIS v0.41.0 —
# la campagne RL vécue au compute, la cérémonie, le minting au clic, le
# kit A6, les registres au jour ; la présente édition)
AJOUTS_DIR = [
    # LA CAMPAGNE COUVEUSE (S03-Alpha, les 12–14/12 — les cures v16→v19)
    "atelier-couveuse-v16-s03alpha",
    "atelier-pharmacie-v17-s03alpha",
    "atelier-praticien-v18-s03alpha",
    "atelier-saignee-v19-s03alpha",
    # LA CÉRÉMONIE DE RE-SIGNATURE CH-04 (le 11/12 — D289)
    "atelier-ceremonie-resignature-v110",
    # LE MINTING DU TRAIN AU CLIC (le 16/12 — les pousseurs 1-clic v120/v121)
    "atelier-pousseur-rl-v120", "atelier-pousseur-rl-v121",
    # LE KIT DÉVELOPPEMENT A6 (le cœur sur Android, v1.4.1→v1.4.3)
    "kit-developpement-triade-v1.4.1",
    "kit-developpement-triade-v1.4.2",
    "kit-developpement-triade-v1.4.3",
    # LE RETEX VOIXLOCALE-MC (la campagne A7 — ses scripts au dépôt)
    "scripts/retex-vlmc",
    # LES REGISTRES MULTI-SESSIONS AU JOUR (les nouvelles consignes/fiches/journaux depuis le 10/12)
    "CHANTIERS", "CONSIGNES", "SESSIONS",
    # LA PRÉSENTE ÉDITION
    "pack-v420", "atelier-edition-v0420",
    "scripts/editionv0420", "scripts/spec_v230", "scripts/livre_v25",
]
AJOUTS_FICHIER = [
    # les plans gelés de la campagne RL
    "PLAN-W35P8RL.md", "PLAN-V107-RLVR.md", "PLAN-V107-RLVR-PROJETE.md",
    # les notebooks vécus (v15 la cure du mal-JIT → v19 la saignée) + leurs LISEZMOI
    "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v15.ipynb",
    "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-medecin-couveuse-v16.ipynb",
    "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-pharmacie-v17.ipynb",
    "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-praticien-v18.ipynb",
    "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-saignee-v19.ipynb",
    "LISEZMOI-V16-MEDECIN-COUVEUSE.md", "LISEZMOI-V17-LA-PHARMACIE.md",
    "LISEZMOI-V18-LE-PRATICIEN.md", "LISEZMOI-V19-LA-SAIGNEE.md",
    # la clôture 0-clic (l'ère des runs du kit au poste du maître)
    "MANIFEST-CLOTURE.json",
    # les kits développeur mintés depuis (v1.4.0/1.4.2/1.4.3 au dépôt)
    "TRIADE_kit_developpement_v1.4.0.zip",
    "TRIADE_kit_developpement_v1.4.2.zip",
    "TRIADE_kit_developpement_v1.4.3.zip",
    # le présent LISEZMOI
    f"LISEZMOI-livrables-{EDITION}.txt",
]
INTERMÉDIARES = {".aux", ".log", ".out", ".bbl", ".blg", ".synctex.gz"}


def _est_intermédiaire(f):
    return f.suffix in INTERMÉDIARES or f.name.endswith(".synctex.gz")


def complet():
    """Le complet = chaque entrée du complet v0.41.0 SERVIE depuis l'arbre
    courant quand le chemin y vit, sinon reprise TELLE QUELLE du v0.41.0
    (les ateliers d'ère), plus LES AJOUTS DE L'ÉCART (les intermédiaires de
    compilation exclus — les sources et pièces demeurent)."""
    base = R / "depot-zenodo-v0410" / "TRIADE_complet_v0.41.0.zip"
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
        # LE DUPLICATA NOMMÉ : le lot du pousseur v120 porte le MÊME
        # TRIADE_train_v1.2.0.zip que le lot v121 (byte-identique, 39,6 Mo) —
        # le complet ne porte pas deux fois la même archive : la pièce vit au
        # lot v121 (le minting VÉCU), le v120 entre sans son duplicata
        EXCLUSIONS_DUPLICATA = {"atelier-pousseur-rl-v120/lot-rl-v120/TRIADE_train_v1.2.0.zip"}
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
          f"({servis} servies de l'arbre, {repris} reprises du v0.41.0, "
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
                if n.startswith("pack-v420/") and n.rsplit("/", 1)[-1] in attendu:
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
    # L'ÉCART v0.42.0 RECOUPÉ : la matière des travaux depuis vit au complet
    for piece_ecart in (
            # la présente édition
            "atelier-edition-v0420/TRIADE_manuscrit_noyau_v0.42.0.pdf",
            "atelier-edition-v0420/TRIADE_annexes_v0.42.0.pdf",
            "atelier-edition-v0420/construire_v0420.py",
            "atelier-edition-v0420/RAPPORT-VERIFICATION-v0420.txt",
            "pack-v420/1-manuscrit/TRIADE_manuscrit_noyau_v0.42.0.pdf",
            "pack-v420/2-specification/Protocole_TRIADE_v0.15.23_Specification.pdf",
            "pack-v420/3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf",
            "pack-v420/4-preuves-calculs/TRIADE_preuves_et_calculs_v0.42.0.pdf",
            "pack-v420/RAPPORT-VERIFICATION-v0420.txt",
            "scripts/editionv0420/generer_pieces_v0420.py",
            "scripts/editionv0420/porte_valeurs_v0420.py",
            "scripts/editionv0420/porte_generation_v0420.py",
            "scripts/editionv0420/assembler_packs_v0420.py",
            "scripts/spec_v230/Protocole_TRIADE_v0.15.23_Specification.pdf",
            "scripts/livre_v25/Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf",
            # la campagne RL
            "PLAN-W35P8RL.md",
            "LISEZMOI-V19-LA-SAIGNEE.md",
            "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-saignee-v19.ipynb",
            # la cérémonie CH-04
            "atelier-ceremonie-resignature-v110/rapport-resignature-v110.txt",
            # le minting du train au clic
            "atelier-pousseur-rl-v121/lot-rl-v121/TRIADE_train_v1.2.0.zip",
            "atelier-pousseur-rl-v121/lot-rl-v121/zenodo-metadata-train-v1.2.0.json",
            # le kit A6
            "kit-developpement-triade-v1.4.3/README.md",
            "TRIADE_kit_developpement_v1.4.3.zip",
            # les registres multi-sessions au jour
            "PROTOCOLE-SESSIONS-Z.md",
            "TABLEAU-DE-BORD.md",
            # le LISEZMOI du set
            "LISEZMOI-livrables-v0.42.0.txt",
    ):
        if piece_ecart not in set(zipfile.ZipFile(comp).namelist()):
            raise SystemExit(f"ROUGE écart v0.42.0 : {piece_ecart} absente du complet")
    print("[écart v0.42.0] la matière des travaux depuis v0.41.0 vit au complet — recoupé")
    # LES JETONS RECOUPÉS : les fichiers du témoin v0.42.0 vivent à l'arbre
    for jeton in ("atelier-w20-sec/temoin-epoch-v0.42.0.tsr",
                  "atelier-w20-sec/temoin-epoch-v0.42.0.tsq",
                  "atelier-w20-sec/temoin-epoch-v0.42.0.json"):
        if not (R / jeton).is_file():
            raise SystemExit(f"ROUGE jetons : {jeton} absent de l'arbre — le remède exige "
                             "les fichiers au même geste que le journal")
    print("[jetons v0.42.0] les trois fichiers du témoin vivent à l'arbre — "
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
    (OUT / "MANIFESTE-PACKS-v0.42.0.json").write_text(
        json.dumps(man, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[manifeste] MANIFESTE-PACKS-v0.42.0.json — {len(man['packs'])} packs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
