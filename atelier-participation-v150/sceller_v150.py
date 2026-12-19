#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE SCELLAGE DU PACK DE PARTICIPATION v1.5.0 (le 19/12/2026,
S02-Bêta) : EVALUATION.md rédigée aux VERDICTS VÉCUS (preverifier_v150.py —
la pré-vérification à l'arbre du participant rejoué), les TROIS manifestes,
le zip TRIADE_participer_v1.5.0.zip, l'AUTOTEST (le re-dépliage du zip :
les cinq kits recoupés byte-byte, les manifestes du kit de réplication et du
complément recoupés pièce à pièce, LE κ REJOUÉ et LA GARDE REJOUÉE depuis le
zip même) et le constat.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import zipfile

BAC = pathlib.Path("/home/z/my-project")
ATELIER = BAC / "atelier/participation-v150"
PACK = ATELIER / "pack/participation-v15"
RACINE = PACK.parent
SORTIE = ATELIER / "TRIADE_participer_v1.5.0.zip"
VERDICTS = json.load(open(ATELIER / "preverification/verdicts.json", encoding="utf-8"))
ETAT = json.load(open(ATELIER / "etat_assemblage.json", encoding="utf-8"))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def arbre_fichiers(base):
    return sorted(p for p in base.rglob("*") if p.is_file())


n_comp = len(arbre_fichiers(PACK / "complement-v0420"))
n_kit = ETAT["n_kit"]

# ── 7 · EVALUATION.md — aux verdicts vécus de la pré-vérification ────────────
(PACK / "EVALUATION.md").write_text("""# Évaluer TRIADE en dix commandes (+ le test de restauration)

Après avoir extrait `TRIADE_complet_v0.42.0.zip` PUIS déposé le contenu de
`complement-v0420/` à la racine du dépôt extrait (`cp -r complement-v0420/* .`
— l'écart nommé : l'instantané ne porte ni les ancres RFC 3161 des éditions
v0.38.0→v0.42.0, ni la série colab-51 du mur L2 que le linter CLAIM-SCALE
recompose, ni les 110 chemins prescrits à leurs chemins canoniques) :

| # | Commande | Résultat attendu |
|---|---|---|
| 1 | `python3 scripts/editionv0420/porte_generation_v0420.py` | `V1..V7 + L1..L43` tout VERT — les six pièces recoupées aux empreintes, l'ancrage RFC 3161 v0.42.0 vérifié hors ligne |
| 2 | `python3 scripts/editionv0420/porte_generation_v0420.py --controle-negatif` | `42/42` — quarante-deux mutations, quarante-deux refus nommés |
| 3 | `python3 scripts/editionv0420/porte_valeurs_v0420.py` | `ZÉRO PERDUE — ZÉRO FABRICATION` — les valeurs nouvelles authentifiées à leur pièce consignée, le refus valeur-fabriquée reconduit (exit 2) |
| 4 | `python3 scripts/vague17/provenance_tableaux.py --verifier` | `CONFORME — chaque ligne se recompose depuis sa source canonique` (12 lignes) |
| 5 | `python3 scripts/vague17/provenance_tableaux.py --controle-negatif` | `4/4` — valeur, ratio, compte, statut refusés |
| 6 | `python3 scripts/vague18/garde_prescriptif.py --scan` | `SCAN : 4 consigne(s) active(s) hors liste — 111 sources autorisées` (README.txt · le journal S02 · la consigne PRENEUR-DE-CH-02 · vague15/PLAN-6KBFRPN7K.md — les pièces d'archive du complet : la liste blanche les REFUSE, aucun geste ne s'en suit ; le code de sortie 3 EST le compte rendu du scan, pas un échec) |
| 7 | `python3 v06/sceau_I.py verifier` | `14 arbres VERTS` — la clé déposée réelle (cérémonie hors-ligne, D87) |
| 8 | `python3 scripts/vague35/garde_release.py` | `LA GARDE EST VERTE` — les ancres RFC 3161 des éditions v0.41.0 et v0.42.0 présentes et vérifiées hors ligne (openssl), les témoins recoupent les pièces de leur pack, la liste prescriptive tenue au mode non-régression (l'état consigné du complément) |
| 9 | `python3 scripts/vague35/garde_release.py --negatifs` | `5/5` — le jeton retiré, le jeton muté, la liste modifiée sans signature, la source à l'empreinte mutée, le dump non zéroïsé : tous REFUSÉS nommément |

La dixième, SANS extraction du complet — le kit de réplication vit dans ce
pack (`kits/kit-replication/`, la v1.0.1 reconduite byte-byte — 202 pièces) :

| # | Commande | Résultat attendu |
|---|---|---|
| 10 | `python3 kits/kit-replication/annotateur-fl/calculateur_kappa.py` | `VERT` — les quatre accords exacts (+1,0000 · −1,0000 · +0,4000 · +0,6400 à n=50) et la garde de taille |

LE TEST DE RESTAURATION (le bonus du précédent, la même commande) :
`python3 scripts/vague35/garde_release.py --rejouer-v0380` →
`[VERT] openssl ts -verify : OK — les jetons v0.38.0 REJOUABLES`.

Chaque commande fut vécue au bac AVANT le scellage du présent pack (le
19/12/2026, la session S02-Bêta — LA PRÉ-VÉRIFICATION À L'ARBRE DU
PARTICIPANT REJOUÉ : le complet extrait + le complément posé, les dix verdicts
consignés à `rapport-v150.txt` de l'atelier) ET à la génération de l'édition
v0.42.0 (le 16/12/2026, S04-Gamma — `pack-v420/RAPPORT-VERIFICATION-v0420.txt`
dans le complet porte les preuves détaillées de la porte et de ses mutations) :
c'est la discipline du projet — jamais une commande annoncée sans preuve.
L'autotest du scellage re-déplie le zip et re-vérifie les kits, les manifestes,
LE κ ET LA GARDE depuis le zip même.

**Aller plus loin — la réplication** : `kits/kit-replication/GUIDE-PAS-A-PAS.md`
mène M0'-M2' en moins de cinq jours (l'installation et la course de l'oracle —
la graine 20261201, volume réduit : 6 156 cas verts, empreinte
c82fa518152c9e59 — ; vos notations http-01..08 ; le juge, les coûts, la
double annotation à κ ≥ 0,61 sur n ≥ 50). Le modèle de rapport :
`kits/kit-replication/MODELE-RAPPORT-REPLICATION.md`. L'erratume du kit
(`ERRATUM-KIT-REPLICATION-v1.0.1.md` à la racine du dépôt git et du coffre
Drive) fait foi : la liste parenthétique fautive du LISEZMOI se lit « 800
chacun » pour http-01..03 — le kit et tous ses porteurs demeurent
byte-identiques.

**Ce que ces commandes ne prouvent pas** : aucune exécution au métal nu, aucune
ancre TPM réelle — ces gestes vivent aux kits de terrain (le coffre Drive, à
l'INDEX-DOI) ; la campagne LLM du protocole vit aux packs v0.42.0 et au TRAIN
v1.2.0 — le présent pack ne la rejoue pas. La réplication ne prouve pas le
coffre (les cérémonies demeurent celles du développeur original) et la limite
N=1 ne se lève qu'au N=2 : DEUX réplicateurs indépendants, pas un seul.
""", encoding="utf-8")
print(f"[7] EVALUATION.md — les DIX commandes aux verdicts vécus (rapport-v150.txt)")

# ── 8 · les manifestes ───────────────────────────────────────────────────────
ZIPS = [
    ("TRIADE_complet_v0.42.0.zip", 169683026,
     "8f9c926b2ce165e77db14c8e723f9cb1a7a62251d9bac0ee84599351a80afebe"),
    ("TRIADE_presentation_v0420.zip", 2420067,
     "bd026ea38c86e96ff558dea814b9b95d712e4e0da72cacc5af44f5e68973b898"),
    ("TRIADE_soumission_v0.42.0.zip", 429122,
     "388ed3a7d96db2890db47a52355c2ae6696c83c8af01d2112eaa47172a01742e"),
    ("TRIADE_kit_developpement_v1.4.5.zip", 294138,
     "5d48fa37418511fe8a8d988976fa07f20d658019a10fe1f697e0c679ba5d54c8"),
    ("TRIADE_train_v1.2.0.zip", 39579854,
     "4d301236a8d7ebea81d59095c33bfd140669ff1dd84526f44b9e7841eb41d9bb"),
]
lignes = ["# Manifeste du pack participation v1.5.0", ""]
for nom, octets, att in ZIPS:
    lignes.append(f"- `{nom}` — {octets:,} o — sha256 {att}")
lignes.append(f"- `kit-replication/` — le kit de réplication autonome v1.0.1 RECONDUIT BYTE-BYTE "
              f"({n_kit} pièces — la loi de l'erratume) — les empreintes à `MANIFESTE-KIT-REPLICATION.txt`")
lignes.append(f"- `complement-v0420/` — l'écart du complet v0.42.0 comblé ({n_comp} pièces : les "
              f"ancres RFC 3161 de six époques, la série colab-51 du mur L2, les 110 prescrits, "
              f"la liste régénérée) — les empreintes à `MANIFESTE-COMPLEMENT.txt`")
(PACK / "MANIFESTE.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")

man_kit = [f"# Les empreintes du kit de réplication v1.0.1 ({n_kit} pièces) — sha256"]
for p in arbre_fichiers(PACK / "kits/kit-replication"):
    man_kit.append(f"{sha256(p)}  {p.relative_to(PACK / 'kits/kit-replication')}")
(PACK / "MANIFESTE-KIT-REPLICATION.txt").write_text("\n".join(man_kit) + "\n", encoding="utf-8")

man_comp = ["# Les empreintes du complément v0.42.0 — sha256 (chemins relatifs au pack)"]
for p in arbre_fichiers(PACK / "complement-v0420"):
    man_comp.append(f"{sha256(p)}  {p.relative_to(PACK)}")
(PACK / "MANIFESTE-COMPLEMENT.txt").write_text("\n".join(man_comp) + "\n", encoding="utf-8")
print(f"[8] les manifestes : 5 zips · {n_kit} pièces de réplication · {n_comp} pièces de complément")

# ── 9 · le zip ───────────────────────────────────────────────────────────────
if SORTIE.exists():
    SORTIE.unlink()
with zipfile.ZipFile(SORTIE, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for p in sorted(RACINE.rglob("*")):
        if p.is_file():
            z.write(p, p.relative_to(RACINE).as_posix())
TAILLE = SORTIE.stat().st_size
SHA = sha256(SORTIE)
MD5 = hashlib.md5(open(SORTIE, "rb").read()).hexdigest()
print(f"[9] TRIADE_participer_v1.5.0.zip — {TAILLE:,} o — sha256 {SHA}")

# ── 10 · l'autotest : dézipper, recouper, rejouer le κ et la garde ──────────
TEST = ATELIER / "autotest"
if TEST.exists():
    shutil.rmtree(TEST)
TEST.mkdir()
with zipfile.ZipFile(SORTIE) as z:
    assert z.testzip() is None
    z.extractall(TEST)
T = TEST / "participation-v15"
for nom, octets, att in ZIPS:
    assert sha256(T / "kits" / nom) == att, nom
lues = (T / "MANIFESTE-KIT-REPLICATION.txt").read_text().splitlines()[1:]
for l in lues:
    h, rel = l.split("  ", 1)
    assert sha256(T / "kits/kit-replication" / rel) == h, rel
lues = (T / "MANIFESTE-COMPLEMENT.txt").read_text().splitlines()[1:]
for l in lues:
    h, rel = l.split("  ", 1)
    assert sha256(T / rel) == h, rel
print(f"[10a] le zip relu : testzip OK, 5 kits byte-byte, {n_kit}+{n_comp} empreintes recoupées")

r = subprocess.run(["python3", "kits/kit-replication/annotateur-fl/calculateur_kappa.py"],
                   cwd=str(T), capture_output=True, text=True, timeout=300)
kappa_vert = "VERT" in r.stdout
assert kappa_vert, r.stdout + r.stderr
print("[10b] le κ REJOUÉ depuis le zip — VERT")

# la garde rejugée depuis le zip même : le complet extrait du zip + le
# complément extrait du zip, posé — l'arbre du participant au complet
ARBRE = ATELIER / "autotest-garde"
if ARBRE.exists():
    shutil.rmtree(ARBRE)
ARBRE.mkdir()
with zipfile.ZipFile(T / "kits/TRIADE_complet_v0.42.0.zip") as z:
    z.extractall(ARBRE)
for src in (T / "complement-v0420").rglob("*"):
    if src.is_file():
        dst = ARBRE / src.relative_to(T / "complement-v0420")
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dst)
r = subprocess.run(["python3", "scripts/vague35/garde_release.py"],
                   cwd=str(ARBRE), capture_output=True, text=True, timeout=600)
garde_verte = "LA GARDE EST VERTE" in r.stdout
assert garde_verte, r.stdout + r.stderr
print("[10c] la GARDE REJOUÉE depuis le zip même (le complet du zip + le complément du zip) — VERTE")
print("      " + [l for l in r.stdout.splitlines() if "LA GARDE EST VERTE" in l][0][:120])

json.dump({"taille": TAILLE, "sha256": SHA, "md5": MD5,
           "pieces": 5 + 1 + n_kit + n_comp + 5,
           "n_kit": n_kit, "n_complement": n_comp,
           "liste_blanche_pack_sha": ETAT["liste_blanche_pack_sha"],
           "reprise_instantane_sha": ETAT["reprise_instantane_sha"],
           "preverification": {k: {"commande": v["commande"], "code": v["code"]}
                               for k, v in VERDICTS.items()},
           "autotest": {"kappa": "VERT", "garde": "VERTE"}},
          open(ATELIER / "constat.json", "w"), indent=1)
print(f"\n[constat] {TAILLE:,} o · sha256 {SHA} · md5 {MD5} — écrit à constat.json")
print("LE SCELLAGE EST VERT.")
