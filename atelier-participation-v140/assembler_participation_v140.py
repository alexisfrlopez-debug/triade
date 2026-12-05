#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — L'ASSEMBLAGE DU PACK DE PARTICIPATION v1.4.0 (la commande du maître
« go prompt 7. concernant les autres packs zenodo (training, corpus, developper,
et participation) fais les mises à jour si nécessaire » — la mise à jour
NÉCESSAIRE : l'INDEX-DOI de la v1.3.0 pointait l'édition v0.34.0 et le kit dev
v1.4.0 [tous deux supersédés : v0.39.0 · v1.4.1], le kit de réplication porté
était le v1.0.0 d'antan).

Le pack réunit : les cinq kits (complet/présentation/soumission v0.39.0, kit
développeur v1.4.1, train v1.1.0), le kit de réplication autonome v1.0.1 (202
pièces), CONTRIBUTING reconduit byte-byte de la v1.3.0, EVALUATION réécrite aux
HUIT COMMANDES VÉCUES AU BAC À LA PRÉSENTE SESSION (la porte v390 V1..V7+L1..L39
VERT · 31/31 négatifs · la provenance CONFORME · 4/4 · le scan prescriptif 2
consignes hors liste · le sceau-I 14 arbres · le κ VERT · LA GARDE DE RELEASE
VERTE [le prompt 7 de la vague 35 mécanisé : jetons RFC 3161 v0.38.0/v0.39.0
vérifiés hors ligne, la liste prescriptive tenue, 5/5 négatifs]) — et LE
COMPLÉMENT v0.39.0 : l'écart NOMMÉ (l'instantané du complet ne porte ni les
jetons d'ancre v0.38.0/v0.39.0, ni la garde de release, ni les 95 plans
prescrits à leurs chemins canoniques) comblé pour que les HUIT commandes
coulent chez le participant.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import zipfile

BAC = pathlib.Path("/home/z/my-project")
DEPOT = BAC / "triade-repo"
PACK = BAC / "work/participation-v140/pack/participation-v14"
V130 = DEPOT / "atelier-participation-v130"

ZIPS = [
    ("TRIADE_complet_v0.39.0.zip", DEPOT / "depot-zenodo-v0390/TRIADE_complet_v0.39.0.zip",
     "07be762853770b5544c8c6e2a5961fb731638da3e4ac84c8315034b10e634531"),
    ("TRIADE_presentation_v0390.zip", DEPOT / "depot-zenodo-v0390/TRIADE_presentation_v0390.zip",
     "fd755901e604425c29f93a14bd50c9492456b85388215fab03616f1ce2d6b6a1"),
    ("TRIADE_soumission_v0.39.0.zip", DEPOT / "depot-zenodo-v0390/TRIADE_soumission_v0.39.0.zip",
     "45753029bd2d4d288c0f7a5bd4ea6fafb7baeeecb51786cdec5af6bf7f3d7f8f"),
    ("TRIADE_kit_developpement_v1.4.1.zip", DEPOT / "atelier-w32temoin/TRIADE_kit_developpement_v1.4.1.zip",
     "ebf33a76d41ad7f9b68a3839cf7cf6816a4d38e3bbd033ce27282c97db5b6d1c"),
    ("TRIADE_train_v1.1.0.zip", DEPOT / "atelier-depot-zenodo-train-v11/TRIADE_train_v1.1.0.zip",
     "7b1632164f137afe8af271f68fb6655e820f30ec1ea7d44e95dc04b2861ece83"),
]
KIT_REPL = DEPOT / "atelier-w34passant/TRIADE_kit_replication_v1.0.1.zip"
KIT_REPL_SHA = "b07ce9c2dc0220cbb524fb9f6f10bb26b4466c8bda3b5d7eb189067f75e585f2"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def arbre_fichiers(base):
    return sorted(p for p in base.rglob("*") if p.is_file())


# ── 1 · la toile, les cinq kits recoupés, le kit de réplication v1.0.1 ──
if PACK.parent.exists():
    shutil.rmtree(PACK.parent)
(PACK / "kits").mkdir(parents=True)
print("[1] la toile : participation-v14/kits/")
for nom, src, att in ZIPS:
    assert sha256(src) == att, f"EMPREINTE-DIVERGENTE : {nom}"
    shutil.copyfile(src, PACK / "kits" / nom)
    print(f"    {nom} — {src.stat().st_size} o — sha256 {att[:16]}… VERT")
assert sha256(KIT_REPL) == KIT_REPL_SHA, "EMPREINTE-DIVERGENTE : kit de réplication v1.0.1"
with zipfile.ZipFile(KIT_REPL) as z:
    assert z.testzip() is None
    z.extractall(PACK / "kits/kit-replication")
n_kit = len(arbre_fichiers(PACK / "kits/kit-replication"))
assert n_kit == 202, f"le kit de réplication v1.0.1 : {n_kit} pièces (attendu 202)"
print(f"[2] kits/kit-replication/ — {n_kit} pièces (la v1.0.1 — 228 entrées zip, répertoires compris ; l'épreuve du passant close)")

# ── 3 · CONTRIBUTING reconduit byte-byte de la v1.3.0 ──
shutil.copyfile(V130 / "CONTRIBUTING.md", PACK / "CONTRIBUTING.md")
assert sha256(PACK / "CONTRIBUTING.md") == sha256(V130 / "CONTRIBUTING.md")
print("[3] CONTRIBUTING.md — reconduit byte-byte de la v1.3.0")

# ── 4 · le complément v0.39.0 (l'écart nommé, comblé) ──
C = PACK / "complement-v0390"
C.mkdir()
COPIES = []
for edition in ("v0.38.0", "v0.39.0"):
    for ext in ("json", "tsq", "tsr"):
        COPIES.append((DEPOT / f"atelier-w20-sec/temoin-epoch-{edition}.{ext}",
                       pathlib.Path(f"atelier-w20-sec/temoin-epoch-{edition}.{ext}")))
COPIES.append((DEPOT / "scripts/vague35/garde_release.py",
               pathlib.Path("scripts/vague35/garde_release.py")))
# les plans prescrits de la liste blanche, à leurs chemins canoniques (la racine) :
# l'instantané du complet ne les porte qu'épars (vague15/, plans-vague18/…)
lignes = (DEPOT / "SOURCES-PRESCRIPTIVES.txt").read_text(encoding="utf-8").splitlines()
prescrits = [l.split("  ")[0].strip() for l in lignes
             if "  " in l and not l.startswith("#") and l.split("  ")[0].strip() != "REPRISE_PROJET.md"]
for p in prescrits:
    COPIES.append((DEPOT / p, pathlib.Path(p)))
for src, rel in COPIES:
    dst = C / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)

# la liste blanche du pack : RÉGÉNÉRÉE à l'arbre du pack (l'acte délibéré de
# l'assemblage) — l'entrée REPRISE épingle L'INSTANTANÉ DU COMPLET v0.39.0
# (jamais l'état vivant du dépôt), les plans à leurs empreintes gelées
with zipfile.ZipFile(DEPOT / "depot-zenodo-v0390/TRIADE_complet_v0.39.0.zip") as z:
    sha_reprise_instantane = hashlib.sha256(z.read("REPRISE_PROJET.md")).hexdigest()
entete = [l for l in lignes if l.startswith("#")]
nouveaux = []
for l in lignes:
    if not l or l.startswith("#"):
        continue
    chemin = l.split("  ")[0].strip()
    if chemin == "REPRISE_PROJET.md":
        nouveaux.append(f"REPRISE_PROJET.md  {sha_reprise_instantane}")
    else:
        nouveaux.append(f"{chemin}  {sha256(C / chemin)}")
texte = "\n".join(entete + [""] + nouveaux) + "\n"
(C / "SOURCES-PRESCRIPTIVES.txt").write_text(texte, encoding="utf-8")
h_liste = hashlib.sha256(texte.encode()).hexdigest()
(C / "SOURCES-PRESCRIPTIVES.etat.json").write_text(json.dumps({
    "sha256": h_liste,
    "pose_le": "06/12/2026 (l'assemblage du pack participation v1.4.0)",
    "acte": ("la liste RÉGÉNÉRÉE à l'acte délibéré de l'assemblage v1.4.0 : chaque empreinte "
             "recomptée de l'arbre du pack (le complet v0.39.0 extrait + le complément-v0390 ; "
             "l'entrée REPRISE épingle l'instantané du complet, jamais l'état vivant du dépôt)"),
    "dette": "la cérémonie d'ère de la clé hors-ligne (Ed25519) — NOMMÉE À LA NAISSANCE",
}, indent=1), encoding="utf-8")
n_comp = len(arbre_fichiers(C))
print(f"[4] complement-v0390/ — {n_comp} pièces (l'écart nommé, comblé) — la liste du pack "
      f"régénérée ({len(nouveaux)} entrées, sha {h_liste[:16]}…)")

# ── 5 · le LISEZMOI du complément ──
(C / "LISEZMOI-COMPLEMENT.txt").write_text("""LE COMPLÉMENT v0.39.0 — L'ÉCART NOMMÉ, COMBLÉ
================================================

L'instantané du TRIADE_complet_v0.39.0.zip ne porte pas tout ce que la HUITIÈME
commande d'évaluation (la garde de release — le prompt 7 de la vague 35)
exige — l'écart NOMMÉ :

  - atelier-w20-sec/temoin-epoch-v0.38.0.{json,tsq,tsr} et
    temoin-epoch-v0.39.0.{json,tsq,tsr}
                                — les jetons RFC 3161 des DEUX dernières
                                  éditions mintées : l'instantané du complet
                                  fut servi AVANT leur pose sur les pièces
                                  finales (la leçon de la vague 34 : les
                                  jetons se consignent au même geste — le
                                  complet suit au geste suivant) ;
  - scripts/vague35/garde_release.py
                                — la garde de release fail-closed elle-même
                                  (née à la session de la frontière, après
                                  l'assemblage du complet) ;
  - les 95 plans prescrits à leurs chemins canoniques (la racine) —
                                  l'instantané les porte épars (vague15/,
                                  plans-vague18/…) ; la liste blanche les
                                  prescrit à la racine ;
  - SOURCES-PRESCRIPTIVES.txt + .etat.json — la liste blanche RÉGÉNÉRÉE à
                                  l'arbre du pack (l'acte délibéré de
                                  l'assemblage v1.4.0 ; l'entrée REPRISE
                                  épingle l'instantané du complet, jamais
                                  l'état vivant du dépôt ; la dette d'ère
                                  Ed25519 demeure NOMMÉE).

LE GESTE (une fois, après l'extraction du complet) : déposez le présent
dossier à la racine du dépôt extrait :

    cp -r complement-v0390/* .

les chemins se posent seuls — puis les HUIT commandes de EVALUATION.md
coulent. Les empreintes de chaque pièce du complément : MANIFESTE-COMPLEMENT.txt
à la racine du pack.
""", encoding="utf-8")

# ── 6 · les pièces de tête du pack ──
(PACK / "README-PARTICIPER.md").write_text("""# Participer à TRIADE — pack v1.4.0

Le pack réunit ce qu'il faut pour **évaluer** le protocole, y **contribuer** et
le **répliquer** : le complet v0.39.0 (l'édition de LA FRONTIÈRE — 4 273
entrées : la courbe du mur formel à quatre tailles jusqu'à 82 Gio, la partition
valeurs/statuts, le noyau IMRAD et sa pièce compagne), la présentation v0390,
la soumission v0.39.0, le kit développeur v1.4.1, le pack d'entraînement
v1.1.0 et LE KIT DE RÉPLICATION AUTONOME v1.0.1 (l'Axe 1 de l'évaluation :
lever la limite N=1 par réplication externe — le guide pas-à-pas M0'-M2' en
moins de cinq jours, l'application cible M3-HTTP, le calculateur κ de Cohen
autotesté, le modèle de rapport append-only — 202 pièces). Les DOI stables
sont dans `INDEX-DOI.md` ; les commandes d'évaluation dans `EVALUATION.md` ;
la checklist de contribution dans `CONTRIBUTING.md`.

**LE COMPLÉMENT v0.39.0** (`complement-v0390/`) : l'instantané du complet ne
porte ni les jetons RFC 3161 des éditions v0.38.0/v0.39.0, ni la garde de
release, ni les 95 plans prescrits à leurs chemins canoniques (l'écart nommé
— l'instantané fut servi avant la pose des jetons) ; le présent pack les
porte pour que les HUIT commandes coulent : déposez `complement-v0390/` à la
racine du dépôt extrait (`cp -r complement-v0390/* .`), les chemins se posent
seuls.
""", encoding="utf-8")

(PACK / "EVALUATION.md").write_text("""# Évaluer TRIADE en huit commandes (+ la réplication)

Après avoir extrait `TRIADE_complet_v0.39.0.zip` PUIS déposé le contenu de
`complement-v0390/` à la racine du dépôt extrait (`cp -r complement-v0390/* .`
— l'écart nommé : l'instantané ne porte ni les jetons d'ancre v0.38.0/v0.39.0,
ni la garde de release, ni les 95 plans prescrits à leurs chemins canoniques) :

| # | Commande | Résultat attendu |
|---|---|---|
| 1 | `python3 scripts/vague35/porte_generation_v0390.py` | `V1..V7 + L1..L39` tout VERT — les six pièces recoupées aux empreintes, l'ancrage RFC 3161 v0.39.0 vérifié hors ligne |
| 2 | `python3 scripts/vague35/porte_generation_v0390.py --controle-negatif` | `31/31` — trente-et-une mutations, trente-et-un refus nommés |
| 3 | `python3 scripts/vague17/provenance_tableaux.py --verifier` | `CONFORME — chaque ligne se recompose depuis sa source canonique` (12 lignes) |
| 4 | `python3 scripts/vague17/provenance_tableaux.py --controle-negatif` | `4/4` — valeur, ratio, compte, statut refusés |
| 5 | `python3 scripts/vague18/garde_prescriptif.py --scan` | `2 consigne(s) active(s) hors liste` — README.txt et vague15/PLAN-6KBFRPN7K.md, les pièces d'archive du complet : la liste blanche les REFUSE, aucun geste ne s'en suit |
| 6 | `python3 v06/sceau_I.py verifier` | `14 arbres VERTS` — la clé déposée réelle (cérémonie hors-ligne, D87) |
| 7 | `python3 scripts/vague35/garde_release.py` | `LA GARDE EST VERTE` — les jetons RFC 3161 des éditions v0.38.0 et v0.39.0 présents, vérifiés hors ligne (openssl), le témoin recoupe les pièces du pack, la liste prescriptive tenue |
| 8 | `python3 scripts/vague35/garde_release.py --negatifs` | `5/5` — le jeton retiré, le jeton muté, la liste modifiée sans signature, la source à l'empreinte mutée, le dump non zéroïsé : tous REFUSÉS nommément (le test de restauration v0.38.0 : `--rejouer-v0380`) |

La neuvième, SANS extraction du complet — le kit de réplication vit dans ce
pack (`kits/kit-replication/`, la v1.0.1 — 202 pièces) :

| # | Commande | Résultat attendu |
|---|---|---|
| 9 | `python3 kits/kit-replication/annotateur-fl/calculateur_kappa.py` | `VERT` — les quatre accords exacts (+1,0000 · −1,0000 · +0,4000 · +0,6400 à n=50) et la garde de taille |

Chaque commande fut vécue au bac de génération AVANT l'assemblage du présent
pack (le 06/12/2026, la session du prompt 7) : c'est la discipline du projet —
jamais une commande annoncée sans preuve. `pack-v390/rapport_verification_v0.39.0.txt`
(dans le complet) porte les preuves détaillées de la porte ; l'autotest du
présent pack (l'assemblage) re-déplie et re-vérifie les kits, les manifestes
et le κ.

**Aller plus loin — la réplication** : `kits/kit-replication/GUIDE-PAS-A-PAS.md`
mène M0'-M2' en moins de cinq jours (l'installation et la course de l'oracle —
la graine 20261201, volume réduit : 6 156 cas verts, empreinte
c82fa518152c9e59 — ; vos notations http-01..08 ; le juge, les coûts, la
double annotation à κ ≥ 0,61 sur n ≥ 50). Le modèle de rapport :
`kits/kit-replication/MODELE-RAPPORT-REPLICATION.md`.

**Ce que ces commandes ne prouvent pas** : aucune exécution au métal nu, aucune
ancre TPM réelle — ces gestes vivent aux kits de terrain (le coffre Drive, à
l'INDEX-DOI) ; la campagne LLM du protocole vit aux packs v0.39.0 et au TRAIN
v1.1.0 — le présent pack ne la rejoue pas. La réplication ne prouve pas le
coffre (les cérémonies demeurent celles du développeur original) et la limite
N=1 ne se lève qu'au N=2 : DEUX réplicateurs indépendants, pas un seul.
""", encoding="utf-8")

(PACK / "INDEX-DOI.md").write_text("""# Les identifiants du projet (6 décembre 2026)

| Œuvre | Concept | Version courante |
|---|---|---|
| Protocole TRIADE (manuscrit, spécification, Livre, preuves, présentation) | 10.5281/zenodo.24367343 | v0.39.0 — DOI de version 10.5281/zenodo.24867638 (la 22e) |
| Corpus v2.1 (127/24/19 triples, 48 paires DPO) | 10.5281/zenodo.24457524 | 10.5281/zenodo.24479882 |
| Pack d'entraînement TRIADE-TRAIN | 10.5281/zenodo.24495491 | v1.1.0 — DOI de version 10.5281/zenodo.24701223 |
| Kit développeur | 10.5281/zenodo.24457514 | v1.4.1 — DOI de version 10.5281/zenodo.24803703 |
| Pack de participation (ce pack) | 10.5281/zenodo.24497299 | v1.4.0 (DOI de version à la publication) |

Le concept résout toujours sur la dernière version ; le DOI de version est immuable.
Le pack v1.3.0 demeure au record 10.5281/zenodo.24701284.
""", encoding="utf-8")

# ── 7 · les manifestes ──
lignes = ["# Manifeste du pack participation v1.4.0", ""]
for nom, _, att in ZIPS:
    lignes.append(f"- `{nom}` — {(PACK / 'kits' / nom).stat().st_size} o — sha256 {att}")
lignes.append(f"- `kit-replication/` — le kit de réplication autonome v1.0.1 ({n_kit} pièces) — "
              "les empreintes à `MANIFESTE-KIT-REPLICATION.txt`")
lignes.append(f"- `complement-v0390/` — l'écart du complet v0.39.0 comblé ({n_comp} pièces) — "
              "les empreintes à `MANIFESTE-COMPLEMENT.txt`")
(PACK / "MANIFESTE.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")

man_kit = [f"# Les empreintes du kit de réplication v1.0.1 ({n_kit} pièces) — sha256"]
for p in arbre_fichiers(PACK / "kits/kit-replication"):
    man_kit.append(f"{sha256(p)}  {p.relative_to(PACK / 'kits/kit-replication')}")
(PACK / "MANIFESTE-KIT-REPLICATION.txt").write_text("\n".join(man_kit) + "\n", encoding="utf-8")

man_comp = ["# Les empreintes du complément v0.39.0 — sha256 (chemins relatifs au pack)"]
for p in arbre_fichiers(C):
    man_comp.append(f"{sha256(p)}  {p.relative_to(PACK)}")
(PACK / "MANIFESTE-COMPLEMENT.txt").write_text("\n".join(man_comp) + "\n", encoding="utf-8")
print(f"[7] les manifestes : 5 zips · {n_kit} pièces de réplication · {n_comp} pièces de complément")

# ── 8 · le zip ──
SORTIE = PACK.parent.parent / "TRIADE_participer_v1.4.0.zip"
racine = PACK.parent
with zipfile.ZipFile(SORTIE, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(racine.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(racine).as_posix())
TAILLE = SORTIE.stat().st_size
SHA = sha256(SORTIE)
print(f"[8] TRIADE_participer_v1.4.0.zip — {TAILLE:,} o — sha256 {SHA}")

# ── 9 · l'autotest final : dézipper et recouper ──
TEST = PACK.parent / "autotest"
with zipfile.ZipFile(SORTIE) as z:
    assert z.testzip() is None
    z.extractall(TEST)
for nom, _, att in ZIPS:
    assert sha256(TEST / "participation-v14/kits" / nom) == att, nom
lues = (TEST / "participation-v14/MANIFESTE-KIT-REPLICATION.txt").read_text().splitlines()[1:]
for l in lues:
    h, rel = l.split("  ", 1)
    assert sha256(TEST / "participation-v14/kits/kit-replication" / rel) == h, rel
lues = (TEST / "participation-v14/MANIFESTE-COMPLEMENT.txt").read_text().splitlines()[1:]
for l in lues:
    h, rel = l.split("  ", 1)
    assert sha256(TEST / "participation-v14" / rel) == h, rel
r = subprocess.run(["python3", "annotateur-fl/calculateur_kappa.py"],
                   cwd=TEST / "participation-v14/kits/kit-replication",
                   capture_output=True, text=True, timeout=120)
assert "VERT" in r.stdout, r.stdout + r.stderr
print(f"[9] AUTOTEST VERT — le zip relu : 5 kits byte-byte, {n_kit}+{n_comp} empreintes recoupées, le κ VERT")

json.dump({"taille": TAILLE, "sha256": SHA, "md5": hashlib.md5(open(SORTIE, "rb").read()).hexdigest(),
           "pieces": 5 + 1 + n_kit + n_comp,
           "liste_blanche_pack_sha": h_liste,
           "reprise_instantane_sha": sha_reprise_instantane},
          open(BAC / "work/participation-v140/constat.json", "w"), indent=1)
print(f"[constat] {TAILLE:,} o · sha256 {SHA} — écrit à work/participation-v140/constat.json")
