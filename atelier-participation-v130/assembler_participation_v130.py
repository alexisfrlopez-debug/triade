#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — L'ASSEMBLAGE DU PACK DE PARTICIPATION v1.3.0 (la suite à la
commande du maître « minting zenodo en cours, on enchaine sur la suite » —
la feuille de route de l'Entrée 478 : les packs v0.34.0 + le TRAIN v1.1.0 +
l'INDEX-DOI aux cinq concepts + le kit de réplication de l'Axe 1).

Le pack réunit : les cinq kits (complet/présentation/soumission v0.34.0,
kit développeur v1.4.0, train v1.1.0), le kit de réplication autonome (192
pièces), CONTRIBUTING reconduit byte-byte, EVALUATION réécrite aux COMMANDES
VÉCUES AU BAC (la présente session : porte v340 V1..V7+L1..L32 VERT, 23/23
négatifs, provenance CONFORME + 4/4, garde 2 consignes d'archive nommées
et refusées, sceau 14 arbres VERTS, κ VERT) — et LE COMPLÉMENT v0.34.0 :
l'écart NOMMÉ (le complet n'emporte ni le linter vague20, ni la sceau-I et
ses quatorze arbres d'intention, ni les sources du registre de provenance),
comblé pour que les six commandes coulent chez le participant."""
import hashlib
import json
import pathlib
import shutil
import subprocess
import zipfile

BAC = pathlib.Path("/home/z/my-project")
DEPOT = BAC / "depot"
PACK = BAC / "work/participation-v130/pack/participation-v13"
VERIF = BAC / "work/participation-v13/verif"
V120 = BAC / "work/participation-v13/v120/participation-v12"

ZIPS = [
    ("TRIADE_complet_v0.34.0.zip", DEPOT / "depot-zenodo-v0340/TRIADE_complet_v0.34.0.zip",
     "59e5e87cfbdae2c7cd9e5fb57bd5b3c1d548e920eac7f675e9e4015ac0ceea1a"),
    ("TRIADE_presentation_v0340.zip", DEPOT / "depot-zenodo-v0340/TRIADE_presentation_v0340.zip",
     "ec54ac7269dbe7be0fdb26f1880e26f3177ccddc6c9d19f43d56cffa1a00ed19"),
    ("TRIADE_soumission_v0.34.0.zip", DEPOT / "depot-zenodo-v0340/TRIADE_soumission_v0.34.0.zip",
     "567067bc087722059e896b28655007440cf4563950ed5639624860e0d35dc0f7"),
    ("TRIADE_kit_developpement_v1.4.0.zip", DEPOT / "atelier-kit-dev-v140/TRIADE_kit_developpement_v1.4.0.zip",
     "36c17f46242641729456c16cc382308912e999f6bf4e6becd833c301a7ccd82d"),
    ("TRIADE_train_v1.1.0.zip", DEPOT / "atelier-depot-zenodo-train-v11/TRIADE_train_v1.1.0.zip",
     "7b1632164f137afe8af271f68fb6655e820f30ec1ea7d44e95dc04b2861ece83"),
]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def arbre_fichiers(base):
    return sorted(p for p in base.rglob("*") if p.is_file())


# ── 1 · la toile vide, les cinq kits recoupés ──
if PACK.parent.exists():
    shutil.rmtree(PACK.parent)
(PACK / "kits").mkdir(parents=True)
print("[1] la toile : participation-v13/kits/")
for nom, src, att in ZIPS:
    assert sha256(src) == att, f"EMPREINTE-DIVERGENTE : {nom}"
    shutil.copyfile(src, PACK / "kits" / nom)
    print(f"    {nom} — {src.stat().st_size} o — sha256 {att[:16]}… VERT")

# ── 2 · le kit de réplication autonome (Axe 1, 192 pièces) ──
shutil.copytree(DEPOT / "atelier-w30replication/kit-replication",
                PACK / "kits/kit-replication")
n_kit = len(arbre_fichiers(PACK / "kits/kit-replication"))
assert n_kit == 192, f"le kit de réplication : {n_kit} pièces (attendu 192)"
print(f"[2] kits/kit-replication/ — {n_kit} pièces, autonome")

# ── 3 · CONTRIBUTING reconduit byte-byte ──
shutil.copyfile(V120 / "CONTRIBUTING.md", PACK / "CONTRIBUTING.md")
assert sha256(PACK / "CONTRIBUTING.md") == sha256(V120 / "CONTRIBUTING.md")
print("[3] CONTRIBUTING.md — reconduit byte-byte de la v1.2.0")

# ── 4 · le complément v0.34.0 (l'écart nommé, comblé) ──
C = PACK / "complement-v0340"
C.mkdir()
COPIES = [
    (DEPOT / "scripts/vague20", C / "scripts/vague20"),
    (DEPOT / "STATUTS-EN-ATTENTE.md", C / "STATUTS-EN-ATTENTE.md"),
    (DEPOT / "atelier-ajouter-v2-pgodgk35l/resultats_v2.jsonl",
     C / "atelier-ajouter-v2-pgodgk35l/resultats_v2.jsonl"),
    (DEPOT / "atelier-ajouter-v3-5nwnwoceo/resultats_v3.jsonl",
     C / "atelier-ajouter-v3-5nwnwoceo/resultats_v3.jsonl"),
    (DEPOT / "atelier-ajouter-v4-842vqyy1k/resultats_v4.jsonl",
     C / "atelier-ajouter-v4-842vqyy1k/resultats_v4.jsonl"),
    (DEPOT / "atelier-ajouter-v5-yfkpml1j2/resultats_v5.jsonl",
     C / "atelier-ajouter-v5-yfkpml1j2/resultats_v5.jsonl"),
    (DEPOT / "atelier-gabarits-o5apue194/resultats_gabarits.jsonl",
     C / "atelier-gabarits-o5apue194/resultats_gabarits.jsonl"),
    (DEPOT / "atelier-ghash-agrege-h1mz2sr8s/registres/ghash-agrege.json",
     C / "atelier-ghash-agrege-h1mz2sr8s/registres/ghash-agrege.json"),
    (DEPOT / "depot-zenodo-corpus-v21", C / "depot-zenodo-corpus-v21"),
    (DEPOT / "atelier-w17-patch-a-chaud/kit_bascule.py",
     C / "atelier-w17-patch-a-chaud/kit_bascule.py"),
    (DEPOT / "v06/sceau_I.py", C / "v06/sceau_I.py"),
    (DEPOT / "v06/sceau-I", C / "v06/sceau-I"),
    (DEPOT / "v06/I", C / "v06/I"),
    (VERIF / "replication-v17/TABLEAU-DESCENDANT.md",
     C / "replication-v17/TABLEAU-DESCENDANT.md"),
]
for a in ("m0", "m1", "m2", "m3", "m4", "m5", "m6", "m7", "m8",
          "tls13", "loupe", "demo", "terrain"):
    COPIES.append((DEPOT / a / "I", C / a / "I"))
for ext in ("json", "tsq", "tsr"):
    COPIES.append((DEPOT / f"atelier-w20-sec/temoin-epoch-v0.34.0.{ext}",
                   C / f"atelier-w20-sec/temoin-epoch-v0.34.0.{ext}"))
for src, dst in COPIES:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst)
    else:
        shutil.copyfile(src, dst)
n_comp = len(arbre_fichiers(C))
print(f"[4] complement-v0340/ — {n_comp} pièces (l'écart nommé, comblé)")

# ── 5 · le LISEZMOI du complément ──
(C / "LISEZMOI-COMPLEMENT.txt").write_text("""LE COMPLÉMENT v0.34.0 — L'ÉCART NOMMÉ, COMBLÉ
================================================

L'archive complète TRIADE_complet_v0.34.0.zip ne porte pas TOUT ce que ses
propres commandes d'évaluation exigent (l'écart des 550 pièces servies de
l'arbre vivant : les témoins du dépôt courant restèrent hors de l'archive) :

  - scripts/vague20/            — le linter v4 et l'ancrage de transparence
                                  que la porte v340 importe ;
  - v06/sceau_I.py + v06/sceau-I + les QUATORZE arbres d'intention
                                (m0..m8, tls13, loupe, demo, terrain, v06)
                                  — la sceau de l'Intention et son matériau ;
  - STATUTS-EN-ATTENTE.md       — le registre des statuts que le linter lit ;
  - les SIX sources d'ateliers + depot-zenodo-corpus-v21/ (les quatre split
                                  et ses cartes) — le registre de provenance
                                  se recompose de ses sources canoniques ;
  - atelier-w17-patch-a-chaud/kit_bascule.py — le recompte du banc (C10) ;
  - atelier-w20-sec/temoin-epoch-v0.34.0.{json,tsq,tsr} — le témoin RFC 3161
                                  de l'époque v0.34.0 (l'ancre de V6) ;
  - replication-v17/TABLEAU-DESCENDANT.md — le tableau descendant (régénérable
                                  par `provenance_tableaux.py --tableaux`).

LE GESTE (une fois, après l'extraction du complet) : déposez le présent
dossier à la racine du dépôt extrait :

    cp -r complement-v0340/* .

les chemins se posent seuls — puis les six commandes de EVALUATION.md coulent.
Les empreintes de chaque pièce du complément : MANIFESTE-COMPLEMENT.txt à la
racine du pack.
""", encoding="utf-8")

# ── 6 · les pièces de tête du pack ──
(PACK / "README-PARTICIPER.md").write_text("""# Participer à TRIADE — pack v1.3.0

Le pack réunit ce qu'il faut pour **évaluer** le protocole, y **contribuer** et
le **répliquer** : le complet v0.34.0 (dépôt et ateliers, 1 516 entrées), la
présentation v0340, la soumission v0.34.0, le kit développeur v1.4.0, le pack
d'entraînement v1.1.0 et LE KIT DE RÉPLICATION AUTONOME (l'Axe 1 de
l'évaluation : lever la limite N=1 par réplication externe — le guide
pas-à-pas M0'-M2' en moins de cinq jours, l'application cible M3-HTTP, le
calculateu κ de Cohen autotesté, le modèle de rapport append-only). Les DOI
stables sont dans `INDEX-DOI.md` ; les commandes d'évaluation dans
`EVALUATION.md` ; la checklist de contribution dans `CONTRIBUTING.md`.

**LE COMPLÉMENT v0.34.0** (`complement-v0340/`) : l'archive complète ne porte
ni le linter vague20, ni la sceau-I et ses quatorze arbres d'intention, ni les
sources du registre de provenance (l'écart nommé — les témoins du dépôt
courant restèrent hors de l'archive) ; le présent pack les porte pour que les
commandes d'évaluation coulent : déposez `complement-v0340/` à la racine du
dépôt extrait (`cp -r complement-v0340/* .`), les chemins se posent seuls.
""", encoding="utf-8")

(PACK / "EVALUATION.md").write_text("""# Évaluer TRIADE en six commandes (+ la réplication)

Après avoir extrait `TRIADE_complet_v0.34.0.zip` PUIS déposé le contenu de
`complement-v0340/` à la racine du dépôt extrait (`cp -r complement-v0340/* .`
— l'écart nommé : l'archive ne porte ni le linter vague20, ni la sceau-I et
ses arbres, ni les sources du registre de provenance) :

| # | Commande | Résultat attendu |
|---|---|---|
| 1 | `python3 scripts/vague29/porte_generation_v340.py` | `V1..V7 + L1..L32` tout VERT — les cinq pièces recoupées aux empreintes |
| 2 | `python3 scripts/vague29/porte_generation_v340.py --controle-negatif` | `23/23` — vingt-trois mutations, vingt-trois refus nommés |
| 3 | `python3 scripts/vague17/provenance_tableaux.py --verifier` | `CONFORME — chaque ligne se recompose depuis sa source canonique` (12 lignes) |
| 4 | `python3 scripts/vague17/provenance_tableaux.py --controle-negatif` | `4/4` — valeur, ratio, compte, statut refusés |
| 5 | `python3 scripts/vague18/garde_prescriptif.py --scan` | `2 consigne(s) active(s) hors liste` — README.txt et vague15/PLAN-6KBFRPN7K.md, les pièces d'archive du complet : la liste blanche les REFUSE, aucun geste ne s'en suit |
| 6 | `python3 v06/sceau_I.py verifier` | `14 arbres VERTS` — la clé déposée réelle (cérémonie hors-ligne, D87) |

La septième, SANS extraction du complet — le kit de réplication vit dans ce
pack (`kits/kit-replication/`) :

| # | Commande | Résultat attendu |
|---|---|---|
| 7 | `python3 kits/kit-replication/annotateur-fl/calculateur_kappa.py` | `VERT` — les quatre accords exacts (+1,0000 · −1,0000 · +0,4000 · +0,6400 à n=50) et la garde de taille |

Chaque commande fut vécue au bac de génération AVANT l'assemblage du présent
pack (le 01/12/2026) : c'est la discipline du projet — jamais une commande
annoncée sans preuve. `pack-v340/rapport_verification_v0.34.0.txt` (dans le
complet) porte les preuves détaillées de la porte.

**Aller plus loin — la réplication** : `kits/kit-replication/GUIDE-PAS-A-PAS.md`
mène M0'-M2' en moins de cinq jours (l'installation et la course de l'oracle —
la graine 20261201, volume réduit : 6 156 cas verts, empreinte
c82fa518152c9e59 — ; vos notations http-01..08 ; le juge, les coûts, la
double annotation à κ ≥ 0,61 sur n ≥ 50). Le modèle de rapport :
`kits/kit-replication/MODELE-RAPPORT-REPLICATION.md`.

**Ce que ces commandes ne prouvent pas** : aucune exécution au métal nu, aucune
ancre TPM réelle — ces gestes vivent aux kits de terrain (le coffre Drive, à
l'INDEX-DOI) ; la campagne LLM du protocole vit aux packs v0.34.0 et au TRAIN
v1.1.0 — le présent pack ne la rejoue pas. La réplication ne prouve pas le
coffre (les cérémonies demeurent celles du développeur original) et la limite
N=1 ne se lève qu'au N=2 : DEUX réplicateurs indépendants, pas un seul.
""", encoding="utf-8")

(PACK / "INDEX-DOI.md").write_text("""# Les identifiants du projet (1er décembre 2026)

| Œuvre | Concept | Version courante |
|---|---|---|
| Protocole TRIADE (manuscrit, spécification, Livre, preuves, présentation) | 10.5281/zenodo.24367343 | v0.34.0 (DOI de version à la publication) |
| Corpus v2.1 (127/24/19 triples, 48 paires DPO) | 10.5281/zenodo.24457524 | 10.5281/zenodo.24479882 |
| Pack d'entraînement TRIADE-TRAIN | 10.5281/zenodo.24495491 | v1.1.0 (DOI de version à la publication) |
| Kit développeur | 10.5281/zenodo.24457514 | v1.4.0 (DOI de version à la publication) |
| Pack de participation (ce pack) | 10.5281/zenodo.24497299 | v1.3.0 (DOI de version à la publication) |

Le concept résout toujours sur la dernière version ; le DOI de version est immuable.
Le pack v1.2.0 demeure au record 10.5281/zenodo.24545356.
""", encoding="utf-8")

# ── 7 · les manifestes ──
lignes = ["# Manifeste du pack participation v1.3.0", ""]
for nom, _, att in ZIPS:
    lignes.append(f"- `{nom}` — {(PACK / 'kits' / nom).stat().st_size} o — sha256 {att}")
lignes.append(f"- `kit-replication/` — le kit de réplication autonome ({n_kit} pièces) — "
              "les empreintes à `MANIFESTE-KIT-REPLICATION.txt`")
lignes.append(f"- `complement-v0340/` — l'écart du complet v0.34.0 comblé ({n_comp} pièces) — "
              "les empreintes à `MANIFESTE-COMPLEMENT.txt`")
(PACK / "MANIFESTE.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")

man_kit = ["# Les empreintes du kit de réplication (192 pièces) — sha256"]
for p in arbre_fichiers(PACK / "kits/kit-replication"):
    man_kit.append(f"{sha256(p)}  {p.relative_to(PACK / 'kits/kit-replication')}")
(PACK / "MANIFESTE-KIT-REPLICATION.txt").write_text("\n".join(man_kit) + "\n", encoding="utf-8")

man_comp = ["# Les empreintes du complément v0.34.0 — sha256 (chemins relatifs au pack)"]
for p in arbre_fichiers(C):
    man_comp.append(f"{sha256(p)}  {p.relative_to(PACK)}")
(PACK / "MANIFESTE-COMPLEMENT.txt").write_text("\n".join(man_comp) + "\n", encoding="utf-8")
print(f"[7] les manifestes : 5 zips · {n_kit} pièces de réplication · {n_comp} pièces de complément")

# ── 8 · le zip ──
SORTIE = PACK.parent.parent / "TRIADE_participer_v1.3.0.zip"
racine = PACK.parent
with zipfile.ZipFile(SORTIE, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(racine.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(racine).as_posix())
TAILLE = SORTIE.stat().st_size
SHA = sha256(SORTIE)
print(f"[8] TRIADE_participer_v1.3.0.zip — {TAILLE:,} o — sha256 {SHA}")

# ── 9 · l'autotest final : dézipper et recouper ──
TEST = PACK.parent / "autotest"
with zipfile.ZipFile(SORTIE) as z:
    assert z.testzip() is None
    z.extractall(TEST)
for nom, _, att in ZIPS:
    assert sha256(TEST / "participation-v13/kits" / nom) == att, nom
lues = (TEST / "participation-v13/MANIFESTE-KIT-REPLICATION.txt").read_text().splitlines()[1:]
for l in lues:
    h, rel = l.split("  ", 1)
    assert sha256(TEST / "participation-v13/kits/kit-replication" / rel) == h, rel
lues = (TEST / "participation-v13/MANIFESTE-COMPLEMENT.txt").read_text().splitlines()[1:]
for l in lues:
    h, rel = l.split("  ", 1)
    assert sha256(TEST / "participation-v13" / rel) == h, rel
r = subprocess.run(["python3", "annotateur-fl/calculateur_kappa.py"],
                   cwd=TEST / "participation-v13/kits/kit-replication",
                   capture_output=True, text=True, timeout=120)
assert "VERT" in r.stdout, r.stdout + r.stderr
print(f"[9] AUTOTEST VERT — le zip relu : 5 kits byte-byte, {n_kit}+{n_comp} empreintes recoupées, le κ VERT")

json.dump({"taille": TAILLE, "sha256": SHA,
           "pieces": 5 + 2 + n_kit + n_comp},
          open(BAC / "work/participation-v130/constat.json", "w"), indent=1)
print(f"[constat] {TAILLE:,} o · sha256 {SHA} — écrit à work/participation-v130/constat.json")
