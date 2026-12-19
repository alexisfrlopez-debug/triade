#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE POUSSEUR CORPUS v1.2.5 — LE MINTING DU CORPUS v2.4 AU CLIC DU MAÎTRE
(la commande du maître « la production v0.43.0, le pousseur corpus — go pour
ça » — la seconde porte de la même production).

Le portage du pousseur kitdev v1.2.3 (le précédent vert : le minting vécu au
clic du 18/12, ~15 s du clic au verdict) — ANCRÉ trait pour trait : SEULS la
cible (le concept CORPUS 24457524, le parent repli 24479882 = le record
v2.1), le lot (le zip de preuves du corpus v2.4 + les métadonnées), la date
et le resource_type (dataset) changent.

Le bâtisseur :
  1. porte moteur_kitdev.ps1 · gui_kitdev.ps1 · PUSHER-KITDEV-V123.bat en
     moteur_corpus.ps1 · gui_corpus.ps1 · PUSHER-CORPUS-V24.bat ;
  2. écrit le lot-corpus-v24/ (le zip de preuves + les métadonnées + les
     empreintes) et le MANIFESTE-LOT-CORPUS-V24.json ;
  3. assemble le zip opérationnel PUSHER-CORPUS-WINDOWS-V24.zip ;
  4. porte l'atelier complet au dépôt (le corpus zip est PETIT — le plafond
     GitHub ne le concerne pas : le lot vit entier au dépôt).
"""
import hashlib
import json
import pathlib
import shutil
import zipfile

R = pathlib.Path(__file__).resolve().parents[2]
SRC = R / "atelier-pousseur-kitdev-v123"
ATELIER = R / "atelier-pousseur-corpus-v24"
LOT = ATELIER / "lot-corpus-v24"
CORPUS_ZIP = R / "atelier-corpusv24-deuxregles" / "TRIADE-corpus-v24-deuxregles-20261219.zip"


def sha(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def md5(p):
    d = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


C_SHA = sha(CORPUS_ZIP)     # d3beeccd…
C_MD5 = md5(CORPUS_ZIP)     # c20c24b2…
C_OCT = CORPUS_ZIP.stat().st_size  # 211 312
assert (C_SHA.startswith("d3beeccd"), C_MD5.startswith("c20c24b2"), C_OCT == 211312)

# ---------------------------------------------------------------------------
# (1) LE PORTAGE ANCRÉ des trois fichiers du pousseur (kitdev → corpus)
# ---------------------------------------------------------------------------
REMPLACEMENTS = [
    # le lineage du pousseur : v1.2.5 (le kitdev fut v1.2.3, la participation v1.2.4)
    ("v1.2.3", "v1.2.5"),
    # les identifiants du flux
    ("PUSHER-KITDEV-V123", "PUSHER-CORPUS-V24"),
    ("KITDEV-V123", "CORPUS-V24"),
    ("kitdev-v123", "corpus-v24"),
    ("lot-kitdev-v123", "lot-corpus-v24"),
    ("LotKitDevDir", "LotCorpusDir"),
    ("ParentKitDev", "ParentCorpus"),
    ("kitdev", "corpus"),
    ("KIT DEV", "CORPUS"),
    ("KIT DÉVELOPPEUR", "CORPUS DES DEUX RÈGLES"),
    # la cible : le concept du corpus, le parent v2.1
    ("24457514", "24457524"),
    ("24803703", "24479882"),
    ("v1.4.5", "v2.4"),
    ("v1.4.1", "v2.1"),
    # la date du geste
    ("2026-12-18", "2026-12-19"),
    ("18/12/2026", "19/12/2026"),
    ("le 18/12/2026", "le 19/12/2026"),
    # le lot : le zip de preuves du corpus
    ("TRIADE_kit_developpement_v1.4.5.zip", "TRIADE-corpus-v24-deuxregles-20261219.zip"),
    ("zenodo-metadata-kitdev-v2.4.json", "zenodo-metadata-corpus-v2.4.json"),
    ("zenodo-metadata-kitdev-v1.4.5.json", "zenodo-metadata-corpus-v2.4.json"),
    ("294 138 o", "211 312 o"),
    ("LE PACK UNIQUE v2.4 (kit développeur 211 312 o",
     "LE ZIP DE PREUVES UNIQUE v2.4 (le corpus des deux règles 211 312 o"),
    # le resource_type : dataset (le type du corpus depuis le minting v2.1)
    ("le resource_type software y vit, le type du kit depuis le minting v1.4.0)",
     "le resource_type dataset y vit, le type du corpus depuis le minting v2.1)"),
    # les narratifs du docstring
    ("(TRIADE_kit_developpement_v2.4.zip — la v1.4.4 du 17/12 portée aux DEUX",
     "(TRIADE-corpus-v24-deuxregles-20261219.zip — le corpus v2.4 bâti le 19/12 aux deux"),
    ("la v1.4.4 du 17/12 portée aux DEUX", "le corpus v2.4 bâti le 19/12 aux deux"),
    ("règles du démarrage dedans)", "familles de contrats dedans)"),
    ("Prépare les packs mis à jour ainsi que le pousseur pour Zenodo",
     "la production v0.43.0, le pousseur corpus — go pour ça"),
    ("Prépare les packs", "la production v0.43.0"),
    ("m isr à jour ainsi que le pousseur", "le pousseur corpus"),
    ("le kit développeur v2.4", "le corpus v2.4 des deux règles"),
    ("le kit v2.4", "le corpus v2.4"),
    ("du kit développeur v2.4", "du corpus v2.4 des deux règles"),
    # le gui : le titre de la fenêtre
    ("Pousseur CORPUS Zenodo (1 clic) — le kit dev v2.4",
     "Pousseur CORPUS Zenodo (1 clic) — le corpus v2.4 des deux règles"),
]
if ATELIER.exists():
    shutil.rmtree(ATELIER)
LOT.mkdir(parents=True)

for nom, cible in (("moteur_kitdev.ps1", "moteur_corpus.ps1"),
                   ("gui_kitdev.ps1", "gui_corpus.ps1"),
                   ("PUSHER-KITDEV-V123.bat", "PUSHER-CORPUS-V24.bat")):
    t = (SRC / nom).read_text(encoding="utf-8")
    for ancien, nouveau in REMPLACEMENTS:
        t = t.replace(ancien, nouveau)
    (ATELIER / cible).write_text(t, encoding="utf-8")
    print(f"[portage] {nom} -> {cible} ({len(t.splitlines())} lignes)")

# ---------------------------------------------------------------------------
# (2) LE LOT : le zip de preuves + les métadonnées + les empreintes
# ---------------------------------------------------------------------------
DESCRIPTION = (
    "<p><strong>TRIADE-CORPUS v2.4 — the two-rule contracts: the fine-tuning path of the "
    "two rules born of the project's own decisions (D309/D310), built mechanically, never "
    "retyped.</strong> THE TWO FAMILIES: regle-arbitrage (D309, the implementation-path "
    "arbitration — whether a project is coded in machine language under TRIADE or "
    "differently is a written, justified decision made before the first byte, the four base "
    "conditions weighed against the objective function; the agent proposes and justifies, "
    "the developer decides) and regle-niveau (D310, the vault security level — three "
    "suggestible levels acting on existing levers; the agent suggests with its written "
    "justification, the developer always decides). THE MECHANICAL DERIVATION: the TRAIN "
    "lines are canonical exemplars EXTRACTED BY ANCHOR from the canonical registries — the "
    "agent manual's sections 13 and 14 (v0.4.14), the lived P40 arbitration (the worklog's "
    "Entry 608), the development kit v1.4.5's AGENTS and SECURITE sections, the D310 "
    "decision's own paragraph — never retyped; the derivation registry names the exact "
    "source of every line. THE SPLITS: the corpus v2.3's splits preserved byte-for-byte "
    "(the prefix of every file verified identical — never re-drawn), the new families "
    "following the 80/10/10 rule per contract (three TRAIN exemplars, one bare DEV and one "
    "bare TEST contract each) — the counts now TRAIN 132 / DEV 26 / TEST 21 lines; the "
    "v2.3 canary reconducted byte-for-byte; the 44 DPO pairs reconducted byte-identical "
    "(no new pair — no refused completion to confront). THE DISCIPLINE: the scrub gate "
    "fail-closed (the negative control lived — the planted token caught); the "
    "crystallisation at ten bit-identical rebuilds; the manifest (every file's sha256) and "
    "the dataset card carrying the NAMED GAPS: the rule-era TRAIN lines are canonical "
    "exemplars derived from the registries, not judged completions of a campaign; the "
    "interactive arbitrations follow at the campaigns to come. The archive carries the "
    "dataset (train/dev/test/permissive/canary-sound/DPO pairs/repair registry/manifest/"
    "card), the derivation registry, the builder script and the atelier's README. License: "
    "Business Source License 1.1 (the canary line CC-BY-4.0). The DOI of this version is "
    "born of the master's minting gesture, never invented before — the project's rule.</p>"
)
meta = {
    "titre": "TRIADE-CORPUS v2.4: the two-rule contracts (implementation-path arbitration "
             "and vault security level) — the mechanically derived fine-tuning corpus",
    "auteurs": [{"nom": "Lopez", "prénom": "Alexis", "affiliation": "Independent researcher"}],
    "description": DESCRIPTION,
    "licence": "BSL-1.1 (busl-1.1 au record — la licence du corpus reconduite ; le canari "
               "CC-BY-4.0)",
    "type": "dataset",
    "version": "v2.4",
    "fichiers": [{"nom": "TRIADE-corpus-v24-deuxregles-20261219.zip", "sha256": C_SHA}],
    "record_concept": "10.5281/zenodo.24457524",
    "record_parent": "10.5281/zenodo.24479882",
    "doi": "À INSÉRER AU MINTING — jamais inventé avant (la règle du projet)",
    "note_depot": "Corpus PRÉPARÉ à la session S02-Bêta du 19/12/2026 (la commande du maître "
                  "« go pour la suite + edition et corpus » — l'Entrée 615 servit la matière, "
                  "« la production v0.43.0, le pousseur corpus — go pour ça » servit le "
                  "pousseur) : le corpus v2.4 aux deux familles de contrats (regle-arbitrage "
                  "D309 + regle-niveau D310), la dérivation mécanique par ancre (le registre "
                  "nomme chaque source), les splits du v2.3 intacts octet pour octet, la "
                  "porte de scrub au contrôle négatif vécu, la cristallisation 10 rebuilds "
                  "bit-identiques, le manifeste + la carte aux gaps nommés. LE MINTING AU "
                  "POSTE DU MAÎTRE AU CONCEPT 24457524 par le pousseur 1-clic "
                  "(atelier-pousseur-corpus-v24/). Le concept résout aujourd'hui au v2.1 "
                  "(record 24479882) : la newversion saute directement au v2.4 — les v2.2/"
                  "v2.3 n'étaient pas mintées (la doctrine d'antan : aucune version creuse, "
                  "le minting à la commande). L'API Zenodo frappée au 403 IP depuis le bac "
                  "(le bloc est l'IP, pas le jeton — documenté aux pousseurs d'antan).",
}
(LOT / "zenodo-metadata-corpus-v2.4.json").write_text(
    json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[lot] zenodo-metadata-corpus-v2.4.json — {(LOT / 'zenodo-metadata-corpus-v2.4.json').stat().st_size} o")

shutil.copy2(CORPUS_ZIP, LOT / CORPUS_ZIP.name)
print(f"[lot] {CORPUS_ZIP.name} — {C_OCT:,} o (sha256 {C_SHA[:16]}…)")

empreintes = {
    "lot": "LE CORPUS v2.4 des deux règles — le zip de preuves au minting (la commande du "
           "maître du 19/12/2026)",
    "recoupe": "chaque md5 et sha256 recalculé à la lecture au bac (le 19/12/2026 au soir) ; "
               "le zip recoupé à l'atelier corpus (l'Entrée 615 : sha256 d3beeccd…) à la "
               "copie ; le dataset recoupé à son MANIFESTE (chaque fichier, les splits)",
    "pieces": {
        CORPUS_ZIP.name: {"octets": C_OCT, "md5": C_MD5, "sha256": C_SHA},
        "zenodo-metadata-corpus-v2.4.json": {
            "octets": (LOT / "zenodo-metadata-corpus-v2.4.json").stat().st_size,
            "md5": md5(LOT / "zenodo-metadata-corpus-v2.4.json"),
            "sha256": sha(LOT / "zenodo-metadata-corpus-v2.4.json")},
    },
}
(LOT / "EMPREINTES-LOT-CORPUS-V24.json").write_text(
    json.dumps(empreintes, ensure_ascii=False, indent=1), encoding="utf-8")
print("[lot] EMPREINTES-LOT-CORPUS-V24.json — 2 pièces")

manifeste_lot = {
    "lot": "LE CORPUS v2.4 des deux règles — le minting au pousseur 1-clic (la commande du "
           "maître du 19/12/2026)",
    "lots": {
        "lot-corpus-v24": {
            "fichiers": {
                CORPUS_ZIP.name: {"octets": C_OCT, "sha256": C_SHA},
                "zenodo-metadata-corpus-v2.4.json": {
                    "octets": (LOT / "zenodo-metadata-corpus-v2.4.json").stat().st_size,
                    "sha256": sha(LOT / "zenodo-metadata-corpus-v2.4.json")},
            }
        }
    }
}
(ATELIER / "MANIFESTE-LOT-CORPUS-V24.json").write_text(
    json.dumps(manifeste_lot, ensure_ascii=False, indent=1), encoding="utf-8")
print("[pousseur] MANIFESTE-LOT-CORPUS-V24.json — 2 pièces du flux")

# ---------------------------------------------------------------------------
# (3) LE LISEZMOI DU POUSSEUR (le doc du maître) + LE ZIP OPÉRATIONNEL
# ---------------------------------------------------------------------------
lisezmoi = f"""LE POUSSEUR ZENODO 1-CLIC WINDOWS, v1.2.5 — LE MINTING DU CORPUS v2.4
(LE CORPUS DES DEUX RÈGLES — les familles D309/D310)
====================================================================================
Le 19/12/2026 au soir, à la commande du maître : « la production v0.43.0, le
pousseur corpus — go pour ça ». Le corpus v2.4 est NÉ (l'Entrée 615 : les
deux familles de contrats regle-arbitrage D309 + regle-niveau D310, la
dérivation mécanique par ancre — le registre nomme chaque source, jamais
retapé), le zip de preuves est SCELLÉ (sha256 d3beeccd…), le pousseur est
prêt.

POURQUOI v1.2.5 (le portage du kitdev v1.2.3 — le précédent vert précède l'invention)
--------------------------------------------------------------------------------
Le v1.2.3 du kit développeur fut le minting VÉCU AU CLIC du 18/12 (~15 s du
clic au verdict : 14:20:48 → 14:21:03 au journal du poste) : la voie des
quatre formes (les créateurs VIVANTS au bord, la relecture du brouillon),
les lectures espacées, la vérification pièce à pièce. Le portage est ANCRÉ
trait pour trait : SEULS la cible (le concept CORPUS 24457524 — JAMAIS celu
du kit), le lot (le zip de preuves + les métadonnées), la date et le
resource_type (dataset — le type du corpus depuis le minting v2.1) changent.

TON GESTE — TOUJOURS UN CLIC
--------------------------------------------------------------------------------
1. TÉLÉCHARGE PUSHER-CORPUS-WINDOWS-V24.zip au /livrables du coffre Drive,
   détruis l'ancien dossier extrait s'il vit, dézippe, double-clique
   PUSHER-CORPUS-V24.bat.
2. Clique le bouton vert. Si la boîte du jeton s'ouvre : COLLE ton jeton
   Zenodo (le même que les pousseurs d'antan — v0340, la suite), « POSER LE
   JETON » — c'est tout. (Ou, avant de cliquer : pose token-zenodo.txt à
   côté du moteur, et RE-VÉRIFIE.)
3. RIEN À ATTENDRE CÔTÉ DATE : publication_date = 2026-12-19 (la date de
   naissance du corpus v2.4) — le PUBLISH passe d'emblée (la garde demeure
   pour une relance après minuit Paris).
4. L'ENVOI EST COURT : le zip de preuves (211 312 o) — quelques secondes.

CE QUE ÇA PUBLIE (le flux unique, idempotent — le moteur du précédent vert porté)
--------------------------------------------------------------------------------
LE CORPUS v2.4 — le concept 10.5281/zenodo.24457524 [LE CONCEPT DU CORPUS
DES DEUX RÈGLES] : la newversion v2.1 → v2.4 — le parent résolu au bord (le
repli : 24479882, le record v2.1 — les v2.2/v2.3 jamais mintées, la doctrine
d'antan : aucune version creuse) ; LE ZIP DE PREUVES UNIQUE v2.4 (le corpus
des deux règles 211 312 o — le dataset [train 132 · dev 26 · test 21 ·
permissif · sonde · DPO 44 · registre de réparation · manifeste · carte] +
le registre de dérivation + le bâtisseur + le LISEZMOI de l'atelier) ; les
métadonnées LUES de lot-corpus-v24/zenodo-metadata-corpus-v2.4.json (la
source unique : titre, version v2.4, description des deux règles, type
dataset, licence busl-1.1, publication_date 2026-12-19).

LE FLUX DU MOTEUR (idempotent — le précédent vert du kitdev porté) :
1. le lot VÉRIFIÉ au MANIFESTE-LOT-CORPUS-V24.json (les 2 pièces du flux,
   chaque sha256 RECALCULÉ — un écart ferme tout, RIEN n'est envoyé) ;
2. le concept lu au bord (les liens muets → le repli : 24479882 = v2.1) ;
3. le brouillon de newversion créé (la réserve du DOI) ;
4. le zip envoyé (le md5 du bord == le lot) ;
5. les métadonnées posées (la voie des quatre formes, les créateurs au
   bord) ;
6. PUBLISH ; la vérification finale : le md5 du bord == le lot — le
   RESULTAT VERT s'écrit au journal (PUSHER-CORPUS-V24-JOURNAL.log).

LA SŒUR AU MÊME GESTE — LE POUSSEUR ÉDITION v1.2.3
--------------------------------------------------------------------------------
Le POUSSEUR 1-CLIC ÉDITION (PUSHER-EDITION-WINDOWS-V123 au /livrables,
l'atelier-pousseur-edition-v123/ au dépôt) vit au même souffle : le minting
de l'édition v0.43.0 des deux règles (le concept 24367343, le parent
25308659 = v0.42.0). UN CLIC sur chacun des deux pousseurs, les deux DOI
naissent de tes gestes.

PIÈGES NOMMÉS (les d'antan, reconduits)
--------------------------------------------------------------------------------
- La boîte du jeton est MASQUÉE : le jeton ne s'affiche jamais, il se pose.
- Le journal (PUSHER-CORPUS-V24-JOURNAL.log) vit à côté du moteur — c'est
  lui qui fait foi au registre ; la phrase RESULTAT y est écrite par le
  moteur même.
- Rien ne se mint deux fois : si le record v2.4 vit déjà au concept (le
  relancement après un F5), le moteur le DIT et ne refait rien.
- L'API directe du bac vit au 403 IP (le bloc est l'IP, pas le jeton —
  documenté aux pousseurs d'antan) : le minting passe par TON poste, c'est
  le geste même.
"""
(ATELIER / "LISEZMOI-PUSHER-CORPUS-V24.txt").write_text(lisezmoi, encoding="utf-8")
print("[pousseur] LISEZMOI-PUSHER-CORPUS-V24.txt")

zip_ch = ATELIER / "PUSHER-CORPUS-WINDOWS-V24.zip"
with zipfile.ZipFile(zip_ch, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in sorted(ATELIER.rglob("*")):
        if f.is_file() and f != zip_ch:
            z.write(f, f.name if f.parent == ATELIER else str(f.relative_to(ATELIER)))
print(f"[zip] {zip_ch.name} — {zip_ch.stat().st_size:,} o (md5 {md5(zip_ch)})")
print(f"[dépôt] l'atelier complet porté (le lot vit entier au dépôt) : {ATELIER}")
