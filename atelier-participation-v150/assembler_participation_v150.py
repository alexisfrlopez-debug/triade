#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — L'ASSEMBLAGE DU PACK DE PARTICIPATION v1.5.0 (la commande du maître
du 19/12/2026 au chat : « la PARTICIPATION (l'INDEX-DOI) attend ta commande —
le DOI est en main ; l'édition (spécification v0.15.24, annexe B à D310) et le
corpus (les contrats des deux règles) à leurs commandes propres — ok pour tout
ça, go » — l'étape 3 de la chaîne consensée de l'INVENTAIRE-PACKS-20261218.txt).

LA MISE À JOUR NÉCESSAIRE, nommée : l'INDEX-DOI de la v1.4.0 pointait
l'édition v0.39.0 (24867638), le kit dev v1.4.1 (24803703) et le train v1.1.0
(24701223) — tous trois supersédés : v0.42.0 (25308659, le 16/12) · v1.4.5
(25384542, le 18/12 — LE DOI NÉ DU GESTE DU MAÎTRE, désormais en main) ·
v1.2.0 (25292918, le 16/12). Le précédent : la participation v1.4.0 assemblée
après le minting v0.39.0 (l'Entrée 539).

Le pack réunit : les cinq kits aux versions courantes (complet/présentation/
soumission v0.42.0, kit développeur v1.4.5, train v1.2.0), le kit de
réplication autonome v1.0.1 RECONDUIT BYTE-BYTE (202 pièces — la loi de
l'erratume : jamais un octet des zips scellés touché), CONTRIBUTING reconduit
byte-byte de la v1.3.0/v1.4.0, EVALUATION réécrite aux DIX COMMANDES VÉCUES,
INDEX-DOI porté aux DOI courants (les cinq concepts contre-vérifiés au bord
public le 19/12/2026) — et LE COMPLÉMENT v0.42.0 : l'écart NOMMÉ de
l'instantané du complet (les ancres RFC 3161 des éditions v0.38.0→v0.42.0
jamais entrées à atelier-w20-sec/ du zip, les 110 chemins prescrits épars,
la liste blanche) comblé pour que les commandes coulent chez le participant.

L'arbre prescriptif est servi de l'état HEAD du dépôt git (901bdbe — l'état
611 net, la cure S03 soldée) : chaque pièce recoupée à la liste vivante
SOURCES-PRESCRIPTIVES.txt avant la copie. L'entrée REPRISE épingle
L'INSTANTANÉ DU COMPLET v0.42.0 (jamais l'état vivant du dépôt).

EVALUATION.md, les manifestes, le zip et l'autotest vivent au geste suivant
(preverifier_v150.py puis sceller_v150.py) — la discipline du projet : les
commandes d'abord vécues, le texte ensuite, le scellage enfin.
"""
import hashlib
import json
import pathlib
import shutil
import subprocess
import zipfile

BAC = pathlib.Path("/home/z/my-project")
DEPOT = BAC / "triade-git"          # l'état HEAD 901bdbe (l'état 611 net)
ATELIER = BAC / "atelier/participation-v150"
PACK = ATELIER / "pack/participation-v15"
KITS = ATELIER / "kits"

ZIPS = [
    ("TRIADE_complet_v0.42.0.zip", KITS / "TRIADE_complet_v0.42.0.zip",
     "8f9c926b2ce165e77db14c8e723f9cb1a7a62251d9bac0ee84599351a80afebe", 169683026),
    ("TRIADE_presentation_v0420.zip", KITS / "TRIADE_presentation_v0420.zip",
     "bd026ea38c86e96ff558dea814b9b95d712e4e0da72cacc5af44f5e68973b898", 2420067),
    ("TRIADE_soumission_v0.42.0.zip", KITS / "TRIADE_soumission_v0.42.0.zip",
     "388ed3a7d96db2890db47a52355c2ae6696c83c8af01d2112eaa47172a01742e", 429122),
    ("TRIADE_kit_developpement_v1.4.5.zip", KITS / "TRIADE_kit_developpement_v1.4.5.zip",
     "5d48fa37418511fe8a8d988976fa07f20d658019a10fe1f697e0c679ba5d54c8", 294138),
    ("TRIADE_train_v1.2.0.zip", KITS / "TRIADE_train_v1.2.0.zip",
     "4d301236a8d7ebea81d59095c33bfd140669ff1dd84526f44b9e7841eb41d9bb", 39579854),
]
KIT_REPL = KITS / "TRIADE_kit_replication_v1.0.1.zip"
KIT_REPL_SHA = "b07ce9c2dc0220cbb524fb9f6f10bb26b4466c8bda3b5d7eb189067f75e585f2"
KIT_REPL_OCTETS = 483883
CONTRIBUTING_CHEMIN = "atelier-participation-v130/CONTRIBUTING.md"

# les époques d'ancre RFC 3161 portées par le complément : les DEUX que la
# garde garde selon sa loi (v0.41.0/v0.42.0, les deux dernières vivantes une
# fois les six posées), v0.39.0 (les négatifs), v0.38.0 (le test de
# restauration --rejouer-v0380) — et v0.40.0/v0.40.1 (nées entre les deux,
# l'écart complet nommé)
EPOCHS = ["v0.38.0", "v0.39.0", "v0.40.0", "v0.40.1", "v0.41.0", "v0.42.0"]


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def arbre_fichiers(base):
    return sorted(p for p in base.rglob("*") if p.is_file())


def blob_git(chemin):
    """les octets d'un fichier à l'état HEAD du dépôt (jamais l'arbre vivant)."""
    r = subprocess.run(["git", "-C", str(DEPOT), "show", f"HEAD:{chemin}"],
                       capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"HEAD:{chemin} introuvable au dépôt")
    return r.stdout


# ── 1 · la toile : les cinq kits recoupés, le kit de réplication v1.0.1 ──────
if PACK.parent.exists():
    shutil.rmtree(PACK.parent)
(PACK / "kits").mkdir(parents=True)
print("[1] la toile : participation-v15/kits/")
for nom, src, att, octets in ZIPS:
    assert sha256(src) == att and src.stat().st_size == octets, f"EMPREINTE-DIVERGENTE : {nom}"
    shutil.copyfile(src, PACK / "kits" / nom)
    print(f"    {nom} — {octets:,} o — sha256 {att[:16]}… VERT")
assert sha256(KIT_REPL) == KIT_REPL_SHA and KIT_REPL.stat().st_size == KIT_REPL_OCTETS, \
    "EMPREINTE-DIVERGENTE : kit de réplication v1.0.1"
with zipfile.ZipFile(KIT_REPL) as z:
    assert z.testzip() is None
    z.extractall(PACK / "kits/kit-replication")
n_kit = len(arbre_fichiers(PACK / "kits/kit-replication"))
assert n_kit == 202, f"le kit de réplication v1.0.1 : {n_kit} pièces (attendu 202)"
print(f"[2] kits/kit-replication/ — {n_kit} pièces (la v1.0.1 reconduite byte-byte : "
      "la loi de l'erratume, jamais un octet des scellés touché)")

# ── 3 · CONTRIBUTING reconduit byte-byte de la v1.3.0 (le blob HEAD) ─────────
contrib = blob_git(CONTRIBUTING_CHEMIN)
(PACK / "CONTRIBUTING.md").write_bytes(contrib)
assert sha256(PACK / "CONTRIBUTING.md") == hashlib.sha256(contrib).hexdigest()
print("[3] CONTRIBUTING.md — reconduit byte-byte de la v1.3.0 (le blob du dépôt)")

# ── 4 · le complément v0.42.0 (l'écart nommé, comblé) ────────────────────────
C = PACK / "complement-v0420"
C.mkdir()

# 4a. les ancres RFC 3161 des six époques (l'instantané du complet ne porte
#     que v0.27.0/v0.28.0/v0.34.0 à atelier-w20-sec/ — l'écart NOMMÉ)
temoins = {}
for ep in EPOCHS:
    for ext in ("json", "tsq", "tsr"):
        chemin = f"atelier-w20-sec/temoin-epoch-{ep}.{ext}"
        octets = blob_git(chemin)
        dst = C / chemin
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(octets)
        temoins[chemin] = {"octets": len(octets), "sha256": hashlib.sha256(octets).hexdigest()}
print(f"[4a] atelier-w20-sec/ — {len(temoins)} pièces d'ancre ({len(EPOCHS)} époques : "
      + " · ".join(EPOCHS) + ")")

# 4b. les 110 chemins prescrits à leurs chemins canoniques, servis de HEAD et
#     recoupés à la liste vivante AVANT la copie (l'instantané les porte épars :
#     vague15/, plans-vague18/… — la liste blanche les prescrit à la racine)
liste_vivante = (DEPOT / "SOURCES-PRESCRIPTIVES.txt").read_text(encoding="utf-8")
lignes = liste_vivante.splitlines()
entete = [l for l in lignes if l.startswith("#")]
prescrits = []
for l in lignes:
    if not l or l.startswith("#"):
        continue
    chemin, sha_att = l.split("  ")[0].strip(), l.split("  ")[1].strip()
    if chemin == "REPRISE_PROJET.md":
        continue
    octets = blob_git(chemin)
    sha_lu = hashlib.sha256(octets).hexdigest()
    assert sha_lu == sha_att, f"SOURCE-NON-PRESCRIPTIVE : {chemin} diverge de la liste vivante"
    dst = C / chemin
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(octets)
    prescrits.append((chemin, sha_att))
print(f"[4b] les {len(prescrits)} chemins prescrits — servis de HEAD (901bdbe), "
      "chacun recoupé à la liste vivante avant la copie")

# 4d. l'écart du linter C40 nommé, comblé : la série colab-51 du mur L2 —
#     atelier-w33mursformels/resultats-colab-20261205-1408/ (16 pièces) et son
#     zip — l'instantané du complet ne les porte pas (la table des opérandes du
#     module partagé la LIT : la synthèse nourrit la courbe L2 que la classe
#     CLAIM-SCALE recompose) ; servis de HEAD (l'état 611 net)
MURS_ECART = [
    "atelier-w33mursformels/TRIADE-murs-formels-colab-20261205-1408.zip",
    "atelier-w33mursformels/resultats-colab-20261205-1408/synthese-preuves-colab.json",
    "atelier-w33mursformels/resultats-colab-20261205-1408/kit/CF3-v3-amende.pv",
    "atelier-w33mursformels/resultats-colab-20261205-1408/kit/CF3-v3-negatif.spthy",
    "atelier-w33mursformels/resultats-colab-20261205-1408/kit/CF3-v3.pv",
    "atelier-w33mursformels/resultats-colab-20261205-1408/kit/CF3-v3.spthy",
    "atelier-w33mursformels/resultats-colab-20261205-1408/kit/CF3-v3d.spthy",
    "atelier-w33mursformels/resultats-colab-20261205-1408/kit/test_occ.spthy",
    "atelier-w33mursformels/resultats-colab-20261205-1408/runs/decomp-L1c.txt",
    "atelier-w33mursformels/resultats-colab-20261205-1408/runs/decomp-L2a.txt",
    "atelier-w33mursformels/resultats-colab-20261205-1408/runs/mur-L1a.txt",
    "atelier-w33mursformels/resultats-colab-20261205-1408/runs/mur-L2.txt",
    "atelier-w33mursformels/resultats-colab-20261205-1408/runs/negatif-T1.txt",
    "atelier-w33mursformels/resultats-colab-20261205-1408/runs/proverif-amende.txt",
    "atelier-w33mursformels/resultats-colab-20261205-1408/runs/rejeu-L3.txt",
    "atelier-w33mursformels/resultats-colab-20261205-1408/runs/temoins-occ.txt",
]
for chemin in MURS_ECART:
    octets = blob_git(chemin)
    dst = C / chemin
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(octets)
print(f"[4d] l'écart du linter C40 comblé — {len(MURS_ECART)} pièces de la série colab-51 "
      "(resultats-colab-20261205-1408/ + le zip) servies de HEAD")

# 4c. la liste blanche du pack : RÉGÉNÉRÉE à l'arbre du pack (l'acte délibéré
#     de l'assemblage) — l'entrée REPRISE épingle L'INSTANTANÉ DU COMPLET
#     v0.42.0, jamais l'état vivant du dépôt ; les plans à leurs empreintes
#     gelées (celles de la liste vivante — recoupées à la copie)
with zipfile.ZipFile(KITS / "TRIADE_complet_v0.42.0.zip") as z:
    sha_reprise_instantane = hashlib.sha256(z.read("REPRISE_PROJET.md")).hexdigest()
nouveaux = []
for l in lignes:
    if not l or l.startswith("#"):
        continue
    chemin = l.split("  ")[0].strip()
    if chemin == "REPRISE_PROJET.md":
        nouveaux.append(f"REPRISE_PROJET.md  {sha_reprise_instantane}")
    else:
        sha_att = l.split("  ")[1].strip()
        nouveaux.append(f"{chemin}  {sha_att}")
texte = "\n".join(entete + [""] + nouveaux) + "\n"
(C / "SOURCES-PRESCRIPTIVES.txt").write_text(texte, encoding="utf-8")
h_liste = hashlib.sha256(texte.encode()).hexdigest()
(C / "SOURCES-PRESCRIPTIVES.etat.json").write_text(json.dumps({
    "sha256": h_liste,
    "pose_le": "19/12/2026 (l'assemblage du pack participation v1.5.0)",
    "acte": ("la liste RÉGÉNÉRÉE à l'acte délibéré de l'assemblage v1.5.0 : les 110 chemins "
             "recoupés à la liste vivante du dépôt à l'état HEAD 901bdbe (l'état 611 net) ; "
             "l'entrée REPRISE épingle l'instantané du complet v0.42.0, jamais l'état vivant "
             "du dépôt ; la cérémonie d'ère (Ed25519) n'est pas vécue — la garde tient le mode "
             "non-régression : cette empreinte consignée EST l'état"),
    "dette": "la cérémonie d'ère de la clé hors-ligne (Ed25519) — NOMMÉE À LA NAISSANCE",
}, indent=1), encoding="utf-8")
print(f"[4c] SOURCES-PRESCRIPTIVES.txt régénérée ({len(nouveaux)} entrées, sha {h_liste[:16]}…) "
      f"+ l'état consigné — l'entrée REPRISE épinglée à l'instantané du complet "
      f"({sha_reprise_instantane[:16]}…)")

# ── 5 · le LISEZMOI du complément ────────────────────────────────────────────
(C / "LISEZMOI-COMPLEMENT.txt").write_text("""LE COMPLÉMENT v0.42.0 — L'ÉCART NOMMÉ, COMBLÉ
================================================

L'instantané du TRIADE_complet_v0.42.0.zip ne porte pas tout ce que les
commandes d'évaluation exigent — l'écart NOMMÉ :

  - atelier-w20-sec/temoin-epoch-v0.38.0/v0.39.0/v0.40.0/v0.40.1/v0.41.0/
    v0.42.0.{json,tsq,tsr}
                                — les ancres RFC 3161 des SIX éditions mintées
                                  depuis la frontière de l'instantané : son
                                  atelier-w20-sec/ s'arrête à v0.34.0 (les
                                  jetons récents ne sont jamais entrés au zip —
                                  la leçon de la vague 34 reconduite) ; la
                                  garde release couvre les DEUX dernières
                                  vivantes (v0.41.0/v0.42.0), ses négatifs
                                  vivent à v0.39.0, son test de restauration à
                                  v0.38.0 (--rejouer-v0380) ;
  - atelier-w33mursformels/resultats-colab-20261205-1408/ (16 pièces :
    la synthèse, le kit CF3-v3, les runs du mur) + le zip murs-formels
    de la série — LA SÉRIE COLAB-51 DU MUR L2 : l'instantané du complet
    ne la porte pas, or la table des opérandes du module partagé
    (atelier-w35p1requal/table_operandes.py) LA LIT — la classe CLAIM-SCALE
    (C40) du linter recompose la courbe L2 de sa synthèse : sans elle, la
    première commande meurt en FileNotFoundError ;
  - les 110 chemins prescrits à leurs chemins canoniques (la racine, docs/) —
                                  l'instantané les porte épars (vague15/,
                                  plans-vague18/…) ; la liste blanche les
                                  prescrit à leurs places ;
  - SOURCES-PRESCRIPTIVES.txt + .etat.json — la liste blanche RÉGÉNÉRÉE à
                                  l'arbre du pack (l'acte délibéré de
                                  l'assemblage v1.5.0 ; chaque empreinte
                                  recoupée à la liste vivante du dépôt à
                                  l'état 611 net ; l'entrée REPRISE épingle
                                  l'instantané du complet, jamais l'état vivant
                                  du dépôt ; la dette d'ère Ed25519 demeure
                                  NOMMÉE — l'état consigné tient la garde en
                                  mode non-régression).

CE QUE LE COMPLÉMENT NE PORTE PLUS (l'écart du v0390, comblé dans
l'instantané même) : scripts/vague35/garde_release.py — le complet v0.42.0
le porte à sa place canonique.

LE GESTE (une fois, après l'extraction du complet) : déposez le présent
dossier à la racine du dépôt extrait :

    cp -r complement-v0420/* .

les chemins se posent seuls — puis les DIX commandes de EVALUATION.md
coulent. Les empreintes de chaque pièce du complément :
MANIFESTE-COMPLEMENT.txt à la racine du pack.
""", encoding="utf-8")
print("[5] LISEZMOI-COMPLEMENT.txt")

# ── 6 · les pièces de tête du pack ───────────────────────────────────────────
(PACK / "README-PARTICIPER.md").write_text("""# Participer à TRIADE — pack v1.5.0

Le pack réunit ce qu'il faut pour **évaluer** le protocole, y **contribuer** et
le **répliquer** : le complet v0.42.0 (l'édition du RUN RL — 5 325 entrées : la
sous-section 3.9 des Résultats portant l'évaluation avant/après 0/18 → 16/18 au
plan gelé, la spécification v0.15.23, le Livre v1.22, la clôture héritée), la
présentation v0420, la soumission v0.42.0, le kit développeur v1.4.5 (LES DEUX
PORTES DU DÉMARRAGE : l'arbitrage du chemin d'implémentation D309, le niveau de
sécurité du coffre-fort D310), le pack d'entraînement v1.2.0 (l'adapter LoRA
r16/α32 et les évaluations avant/après du run) et LE KIT DE RÉPLICATION
AUTONOME v1.0.1 reconduit byte-byte (202 pièces — l'Axe 1 de l'évaluation :
lever la limite N=1 par réplication externe ; la loi de l'erratume : jamais un
octet des zips scellés touché). Les DOI stables sont dans `INDEX-DOI.md` ; les
commandes d'évaluation dans `EVALUATION.md` ; la checklist de contribution dans
`CONTRIBUTING.md`.

**LE COMPLÉMENT v0.42.0** (`complement-v0420/`) : l'instantané du complet ne
porte ni les ancres RFC 3161 des éditions v0.38.0→v0.42.0, ni la série
colab-51 du mur L2 que le linter CLAIM-SCALE recompose, ni les 110 chemins
prescrits à leurs places canoniques (l'écart nommé) ; le présent pack les
porte pour que les DIX commandes coulent : déposez `complement-v0420/` à la
racine du dépôt extrait (`cp -r complement-v0420/* .`), les chemins se posent
seuls.
""", encoding="utf-8")

(PACK / "INDEX-DOI.md").write_text("""# Les identifiants du projet (19 décembre 2026)

| Œuvre | Concept | Version courante |
|---|---|---|
| Protocole TRIADE (manuscrit, spécification, Livre, preuves, présentation) | 10.5281/zenodo.24367343 | v0.42.0 — DOI de version 10.5281/zenodo.25308659 (la 26e) |
| Corpus v2.1 (127/24/19 triples, 48 paires DPO) | 10.5281/zenodo.24457524 | 10.5281/zenodo.24479882 |
| Pack d'entraînement TRIADE-TRAIN | 10.5281/zenodo.24495491 | v1.2.0 — DOI de version 10.5281/zenodo.25292918 |
| Kit développeur | 10.5281/zenodo.24457514 | v1.4.5 — DOI de version 10.5281/zenodo.25384542 |
| Pack de participation (ce pack) | 10.5281/zenodo.24497299 | v1.5.0 (DOI de version à la publication) |

Le concept résout toujours sur la dernière version ; le DOI de version est immuable.
Le pack v1.4.0 demeure au record 10.5281/zenodo.24871564.

Les cinq concepts furent contre-vérifiés au bord public le 19/12/2026 (l'assemblage
du présent pack) : l'édition résout v0.42.0 (26 versions), la participation v1.4.0,
le kit développeur v1.4.5, le train v1.2.0, le corpus v2.1.
""", encoding="utf-8")
print("[6] README-PARTICIPER.md + INDEX-DOI.md (les cinq concepts aux DOI courants, "
      "contre-vérifiés au bord public le 19/12)")

json.dump({
    "n_kit": n_kit,
    "n_prescrits": len(prescrits),
    "temoins": temoins,
    "liste_blanche_pack_sha": h_liste,
    "reprise_instantane_sha": sha_reprise_instantane,
}, open(ATELIER / "etat_assemblage.json", "w"), indent=1)
print(f"\nLA TOILE EST MONTÉE : {PACK}")
print(f"    5 zips · {n_kit} pièces de réplication · {len(prescrits)} prescrits · "
      f"{len(temoins)} pièces d'ancre · CONTRIBUTING · README · INDEX-DOI")
print("    (EVALUATION.md, les manifestes, le zip et l'autotest vivent au scellage — "
      "preverifier_v150.py d'abord : les commandes vécues avant le texte)")
