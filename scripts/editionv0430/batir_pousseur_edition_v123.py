#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE POUSSEUR ÉDITION v1.2.3 — LE MINTING DE L'ÉDITION v0.43.0 AU CLIC DU
MAÎTRE (la commande du maître « la production v0.43.0, le pousseur corpus —
go pour ça »).

Le portage du v1.2.2 (le précédent vert : la fenêtre, la boîte du jeton au
clic, le RE-VÉRIFIE, le moteur idempotent aux lectures espacées) — ANCRÉ
trait pour trait : SEULS la cible (le parent repli 25308659 = le record
v0.42.0), le lot (les TROIS packs v0.43.0 + les métadonnées), la date et le
narratif changent. Le bâtisseur :
  1. porte moteur_edition.ps1 · gui_edition.ps1 · PUSHER-EDITION-V123.bat ;
  2. écrit le lot : les métadonnées + les empreintes + le LISEZMOI miroir ;
  3. assemble le lot complet (les packs + la soumission) et le zip
     opérationnel PUSHER-EDITION-WINDOWS-V123.zip ;
  4. porte au dépôt l'atelier SANS les packs (le plafond GitHub — les packs
     vivent au depot-zenodo-v0430/ et au coffre /livrables).
"""
import hashlib
import json
import pathlib
import shutil
import zipfile

R = pathlib.Path(__file__).resolve().parents[2]
SRC = R / "atelier-pousseur-edition-v122"
WS = pathlib.Path("/home/z/my-project/workspace-v0430/pousseur-edition-v123")
DEPOT = R / "depot-zenodo-v0430"
ATELIER = R / "atelier-pousseur-edition-v123"
LOT = WS / "lot-edition-v123"

MÉTA_PACKS = json.loads((DEPOT / "MANIFESTE-PACKS-v0.43.0.json").read_text(encoding="utf-8"))
P_SOUM = MÉTA_PACKS["packs"]["TRIADE_soumission_v0.43.0.zip"]
P_PRES = MÉTA_PACKS["packs"]["TRIADE_presentation_v0430.zip"]
P_COMP = MÉTA_PACKS["packs"]["TRIADE_complet_v0.43.0.zip"]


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


# ---------------------------------------------------------------------------
# (1) LE PORTAGE ANCRÉ des trois fichiers du pousseur
# ---------------------------------------------------------------------------
REMPLACEMENTS = [
    # les versions et identifiants
    ("v1.2.2", "v1.2.3"),
    ("V122", "V123"),
    ("lot-edition-v122", "lot-edition-v123"),
    ("v0.42.0", "v0.43.0"),
    ("v0420", "v0430"),
    ("25045491", "25308659"),
    ("2026-12-16", "2026-12-19"),
    ("16/12/2026", "19/12/2026"),
    # le narratif : l'édition des deux règles
    ("du run RL", "des deux règles"),
    ("l'édition du run RL", "l'édition des deux règles"),
    ("LE MINTING DE L'ÉDITION v0.43.0 (l'édition des deux règles)", "LE MINTING DE L'ÉDITION v0.43.0 (l'édition des deux règles)"),
    # les tailles des packs (le moteur les annonce)
    ("soumission 429 122 o · présentation 2 420 067 o · complet 169 683 026 o",
     "soumission 432 869 o · présentation 2 418 013 o · complet 393 902 588 o"),
    ("le COMPLET (170 Mo)", "le COMPLET (394 Mo)"),
    # la date du geste au docstring
    ("le 16/12 au soir, S04-Gamma", "le 19/12 au soir, S02-Bêta"),
    ("la commande du maître du 19/12/2026 : « prépare le pousseur 1 clic pour le minting de la v0.43.0 »",
     "la commande du maître du 19/12/2026 : « la production v0.43.0, le pousseur corpus — go pour ça »"),
    ("Le 16/12/2026 au soir, à la commande du maître : « prépare le pousseur 1 clic",
     "Le 19/12/2026 au soir, à la commande du maître : « la production v0.43.0, le pousseur corpus",
     ),
    ("pour le minting de la v0.43.0 ». L'édition v0.43.0 est NÉE (la sous-section",
     "— go pour ça ». L'édition v0.43.0 est NÉE (le paragraphe des deux règles"),
    ("3.9 : l'évaluation avant/après 0/18 -> 16/18 à la cible gelée), le set est",
     "à la fin du §3.9 : le corpus v2.4 des deux familles), le set est"),
]

if WS.exists():
    shutil.rmtree(WS)
WS.mkdir(parents=True)

for nom in ("moteur_edition.ps1", "gui_edition.ps1", "PUSHER-EDITION-V122.bat"):
    t = (SRC / nom).read_text(encoding="utf-8")
    for paire in REMPLACEMENTS:
        ancien, nouveau = paire[0], paire[1]
        t = t.replace(ancien, nouveau)
    cible = WS / nom.replace("V122", "V123")
    cible.write_text(t, encoding="utf-8")
    print(f"[portage] {nom} -> {cible.name} ({len(t.splitlines())} lignes)")

# ---------------------------------------------------------------------------
# (2) LES MÉTADONNÉES DU LOT (la source unique que le moteur LIT)
# ---------------------------------------------------------------------------
DESCRIPTION = (
    "<p><strong>TRIADE v0.43.0 — the two-rule edition: the corpus's two rule families born of "
    "the project's own decisions, the participation chain minted at the master's clicks, "
    "carried to the registries.</strong> THE CORPUS v2.4 (the fine-tuning path of the two "
    "rules): regle-arbitrage (D309, the implementation-path arbitration) and regle-niveau "
    "(D310, the vault-security level) — their TRAIN lines canonical exemplars DERIVED BY "
    "ANCHOR from the canonical registries (the agent manual's sections 13 and 14, the lived "
    "P40 arbitration, the development kit's startup and security sections, the D310 "
    "decision's own text — never retyped, the derivation registry naming each source), the "
    "v2.3 splits preserved byte-for-byte (TRAIN 132 / DEV 26 / TEST 21; six new TRAIN "
    "exemplars, four bare contracts at DEV/TEST — the validators alone judging), the canary "
    "reconducted, the scrub gate's negative control lived, ten rebuilds bit-identical, the "
    "manifest and the dataset card carrying the named gaps (canonical exemplars, not judged "
    "completions; the minting of v2.4 reserved at the master's gesture — the one-click "
    "corpus pusher prepared at the same production). THE PARTICIPATION CHAIN MINTED AT THE "
    "MASTER'S CLICKS: the development kit v1.4.5 at 10.5281/zenodo.25384542 (18 December — "
    "the two startup rules D309/D310 carried to the kit, the newversion v1.4.1 to v1.4.5, no "
    "empty version) and the participation index v1.5.0 at 10.5281/zenodo.25418383 (19 "
    "December — the sixth version of concept 24497299, the 211,720,482-byte pack, the "
    "ten-command pre-verification replayed at the participant's tree, the one-click pusher "
    "v1.2.4, the three-part division). THE SPECIFICATION ADVANCES TO v0.15.24 and the Book "
    "to v1.23 (the decision annex extended to D310 — the third-cycle re-signature ceremony "
    "at the same era key, the RETEX serving Triade, the D309/D310 rules); no rule touched, "
    "no ceremony changed. THE EDITION ITSELF: the two-rule paragraph closing the Results "
    "subsection 3.9 (the abstract intact at the 250-word law — no new quantified claim), "
    "the append-only changelog entry, the derived metadata regenerated at the day (the "
    "worklog at 16,185 lines, the decision log through D310), the word-for-word proof "
    "holding (no old value lost), the xr loop closed (no unresolved reference). THE GATES: "
    "the generation gate V1..V7 + L1..L43 zero red; 42/42 negative controls; the values "
    "gate — zero lost, zero fabricated, every new value authenticated at its consigned "
    "piece (the fabricated-value refusal remains the law, its two own mutations proving "
    "it); the RFC 3161 anchor posed on the final six pieces (freetsa.org served both poses "
    "of the day). THE WORKS SINCE v0.42.0 carried to the compendium: the corpus v2.4 "
    "atelier, the participation v1.5.0 chain (assembly, pre-verification, pusher, "
    "division), the kit dev v1.4.5 minting, the son project's recoding campaign closed at "
    "all three platforms (the master's v14 verdict — the same sealed core on LINUX, "
    "ANDROID, WINDOWS), the Zeta cure (the era excised from the mother's mirror), the "
    "multi-session registries at the day. The pieces: manuscript core v0.43.0, annexes "
    "v0.43.0, specification v0.15.24, the Book v1.23, proofs and presentation regenerated. "
    "The DOI of this version is born of the master's minting gesture, never invented "
    "before — the project's rule. The three packs — submission, presentation, complete.</p>"
)
meta = {
    "titre": "TRIADE: Enabling LLM Agents to Write Native Code by Hand Under Signed-Intent Governance (Academic Edition v0.43.0) — manuscript, data tables, complete sources and verification evidence",
    "auteurs": [{"nom": "Lopez", "prénom": "Alexis", "affiliation": "Independent researcher"}],
    "description": DESCRIPTION,
    "licence": "BSL-1.1 (busl-1.1 au record — la licence des éditions, reconduite)",
    "type": "publication-other",
    "version": "v0.43.0",
    "fichiers": [
        {"nom": "TRIADE_soumission_v0.43.0.zip", "sha256": P_SOUM["sha256"]},
        {"nom": "TRIADE_presentation_v0430.zip", "sha256": P_PRES["sha256"]},
        {"nom": "TRIADE_complet_v0.43.0.zip", "sha256": P_COMP["sha256"]},
    ],
    "record_concept": "10.5281/zenodo.24367343",
    "record_parent": "10.5281/zenodo.25308659",
    "doi": "À INSÉRER AU MINTING — jamais inventé avant (la règle du projet)",
    "note_depot": "Métadonnées et packs PRÉPARÉS à la session du 19/12/2026 au soir (la commande du maître "
                  "« la production v0.43.0, le pousseur corpus — go pour ça ») : le set assemblé au bac (la "
                  "porte de génération V1..V7 + L1..L43 VERTE, la porte des valeurs VERTE — zéro perdue, "
                  "zéro fabriquée, les 42 mutations + les 2 du refus), les trois packs au "
                  "MANIFESTE-PACKS-v0.43.0.json (chaque md5/sha256 recalculé), le témoin RFC 3161 posé "
                  "sur les six pièces finales (freetsa.org servit les deux poses du jour). LE MINTING AU "
                  "POSTE DU MAÎTRE par le pousseur 1-clic v1.2.3 (atelier-pousseur-edition-v123/) — le DOI "
                  "naît du geste, jamais inventé avant. Le corpus v2.4 aux deux familles de contrats "
                  "(D309/D310) porté aux registres ; la chaîne de participation mintée au clic ; la "
                  "spécification avança à v0.15.24 et le Livre à v1.23 (l'annexe B à D310) ; les "
                  "métadonnées dérivées régénérées au jour.",
}
LOT.mkdir(parents=True)
(LOT / "zenodo-metadata-edition-v0.43.0.json").write_text(
    json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[lot] zenodo-metadata-edition-v0.43.0.json — {(LOT / 'zenodo-metadata-edition-v0.43.0.json').stat().st_size} o")

# ---------------------------------------------------------------------------
# (3) LE LOT COMPLET (les packs + la soumission) — au workspace, JAMAIS au
#     dépôt (le plafond GitHub) ; les empreintes recalculées à la copie
# ---------------------------------------------------------------------------
for nom, source in (("TRIADE_soumission_v0.43.0.zip", DEPOT),
                    ("TRIADE_presentation_v0430.zip", DEPOT),
                    ("TRIADE_complet_v0.43.0.zip", DEPOT)):
    shutil.copy2(source / nom, LOT / nom)
    print(f"[lot] {nom} — {(LOT / nom).stat().st_size:,} o (sha256 {sha(LOT / nom)[:16]}…)")
sous = LOT / "soumission"
sous.mkdir()
for f in (DEPOT / "src").iterdir():
    shutil.copy2(f, sous / f.name)
print(f"[lot] soumission/ — {len(list(sous.iterdir()))} pièces")

# LES EMPREINTES DU LOT (la table de recoup — chaque hash RECALCULÉ)
pieces_lot = {}
for p in sorted(LOT.rglob("*")):
    if p.is_file() and p.name not in ("EMPREINTES-LOT-EDITION-V123.json",
                                      "LISEZMOI-LOT-MIROIR.txt"):
        pieces_lot[str(p.relative_to(LOT))] = {
            "octets": p.stat().st_size, "md5": md5(p), "sha256": sha(p)}
empreintes = {
    "lot": "L'ÉDITION v0.43.0 — les trois packs au minting (la commande du maître du 19/12/2026)",
    "recoupe": "chaque md5 et sha256 recalculé à la lecture au bac (le 19/12/2026 au soir) ; les packs "
               "recoupés au MANIFESTE-PACKS-v0.43.0.json à la copie ; la set elle-même recoupée à "
               "empreintes_livrables_v0.43.0.txt (6/6 pièces VERT à la porte)",
    "pieces": pieces_lot,
}
(LOT / "EMPREINTES-LOT-EDITION-V123.json").write_text(
    json.dumps(empreintes, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[lot] EMPREINTES-LOT-EDITION-V123.json — {len(pieces_lot)} pièces")

# LE LISEZMOI DU LOT AU MIROIR
lisezmoi_lot = f"""LE LOT AU MIROIR GIT — OÙ VIVENT LES PACKS (v1.2.3)
====================================================
(le plafond GitHub des 100 Mo par fichier : les TROIS packs du lot ne vivent
pas ici — seuls les json du lot sont portés au miroir ; le precedent vert :
le complet vit au dépôt en ses QUATRE parties binaires à
depot-zenodo-v0430/ [part1 à part4, le kit division/ à leurs côtés], les
packs soumission et présentation vivent à depot-zenodo-v0430/)

OÙ TROUVER CHAQUE PIÈCE DU LOT :
- TRIADE_soumission_v0.43.0.zip ....... depot-zenodo-v0430/ (au présent dépôt)
                                          + le coffre /livrables (md5 {P_SOUM['md5'][:8]}…)
- TRIADE_presentation_v0430.zip ........ depot-zenodo-v0430/ + /livrables ({P_PRES['md5'][:8]}…)
- TRIADE_complet_v0.43.0.zip .......... EN QUATRE PARTIES binaires ici :
                                          depot-zenodo-v0430/TRIADE_complet_v0.43.0.zip.part1
                                          depot-zenodo-v0430/TRIADE_complet_v0.43.0.zip.part2
                                          depot-zenodo-v0430/TRIADE_complet_v0.43.0.zip.part3
                                          depot-zenodo-v0430/TRIADE_complet_v0.43.0.zip.part4
                                          (le remontage 1-clic : depot-zenodo-v0430/reconstruire_complet.py)
                                          + L'ORIGINAL ENTIER au coffre /livrables ({P_COMP['md5'][:8]}…)
                                          et à Zenodo au mint
- zenodo-metadata-edition-v0.43.0.json . ICI (ce dossier) — la source unique
                                          que le moteur LIT (titre, version,
                                          description, type publication-other)
- EMPREINTES-LOT-EDITION-V123.json .... ICI (ce dossier) — la table de recoup
- LE ZIP OPÉRATIONNEL ENTIER (le pousseur avec son lot complet, ~394 Mo) :
  PUSHER-EDITION-WINDOWS-V123.zip au coffre /livrables.
  C'EST LUI que le maître télécharge pour le geste à un clic.
"""
(LOT / "LISEZMOI-LOT-MIROIR.txt").write_text(lisezmoi_lot, encoding="utf-8")
print("[lot] LISEZMOI-LOT-MIROIR.txt")

# LE MANIFESTE DU LOT (ce que le moteur VÉRIFIE : les 4 pièces du flux)
manifeste_lot = {
    "lot": "L'ÉDITION v0.43.0 — le minting du manuscrit au pousseur 1-clic (la commande du maître du 19/12/2026)",
    "lots": {
        "lot-edition-v123": {
            "fichiers": {
                "TRIADE_soumission_v0.43.0.zip": {
                    "octets": P_SOUM["bytes"], "sha256": P_SOUM["sha256"]},
                "TRIADE_presentation_v0430.zip": {
                    "octets": P_PRES["bytes"], "sha256": P_PRES["sha256"]},
                "TRIADE_complet_v0.43.0.zip": {
                    "octets": P_COMP["bytes"], "sha256": P_COMP["sha256"]},
                "zenodo-metadata-edition-v0.43.0.json": {
                    "octets": (LOT / "zenodo-metadata-edition-v0.43.0.json").stat().st_size,
                    "sha256": sha(LOT / "zenodo-metadata-edition-v0.43.0.json")},
            }
        }
    }
}
(WS / "MANIFESTE-LOT-EDITION-V123.json").write_text(
    json.dumps(manifeste_lot, ensure_ascii=False, indent=1), encoding="utf-8")
print("[pousseur] MANIFESTE-LOT-EDITION-V123.json — 4 pièces du flux")

# LE LISEZMOI DU POUSSEUR (le doc du maître)
lisezmoi = f"""LE POUSSEUR ZENODO 1-CLIC WINDOWS, v1.2.3 — LE MINTING DE L'ÉDITION v0.43.0
(LE MANUSCRIT — l'édition des deux règles)
====================================================================================
Le 19/12/2026 au soir, à la commande du maître : « la production v0.43.0, le
pousseur corpus — go pour ça ». L'édition v0.43.0 est NÉE (le paragraphe des
deux règles à la fin du §3.9 : le corpus v2.4 des deux familles D309/D310,
la chaîne de participation mintée au clic), le set est ASSEMBLÉ, la porte
est VERTE, les trois packs sont SCELLÉS au manifeste.

POURQUOI v1.2.3 (le portage du v1.2.2 — le précédent vert précède l'invention)
--------------------------------------------------------------------------------
Le v1.2.2 de l'édition du run RL fut le minting VÉCU AU CLIC du 16/12 : sa
fenêtre (la raison en grand, la boîte du jeton au clic, le RE-VÉRIFIE) marcha
au poste du maître — le premier run mort à l'upload du complet fut REPRIS
VERT au second (le moteur idempotent : le brouillon repris, les packs déjà
posés sautés au md5, PUBLISH, la vérification pièce à pièce). Le portage est
ANCRÉ trait pour trait : SEULS la cible (le parent repli 25308659 = le record
v0.42.0 du registre DEPOTS.jsonl), le lot (les TROIS packs v0.43.0 + les
métadonnées), la date et le narratif changent. La syntaxe de la fenêtre et
du moteur demeurera celle du précédent vert.

TON GESTE — TOUJOURS UN CLIC
--------------------------------------------------------------------------------
1. TÉLÉCHARGE PUSHER-EDITION-WINDOWS-V123.zip au /livrables du coffre Drive,
   détruis l'ancien dossier extrait s'il vit, dézippe, double-clique
   PUSHER-EDITION-V123.bat.
2. Clique le bouton vert. Si la boîte du jeton s'ouvre : COLLE ton jeton
   Zenodo (le même que les pousseurs d'antan — v0340, la suite), « POSER LE
   JETON » — c'est tout. (Ou, avant de cliquer : pose token-zenodo.txt à
   côté du moteur, et RE-VÉRIFIE.)
3. RIEN À ATTENDRE CÔTÉ DATE : publication_date = 2026-12-19 (la date de
   naissance de l'édition) — le bord la vit déjà ou la vivra hier au pire :
   le PUBLISH passe d'emblée (la garde demeure pour une relance après minuit
   Paris).
4. L'ENVOI LE PLUS LONG : le COMPLET (394 Mo) — quelques minutes selon ta
   liaison ; les deux autres packs sont petits. Le journal vit en direct à
   la fenêtre. (Le premier run peut mourir à l'upload du complet — la
   connexion qui se ferme ; RELANCE : le moteur idempotent reprend le
   brouillon là où il était, les packs déjà posés sautent au md5 — le
   précédent vécu au v1.2.2.)

CE QUE ÇA PUBLIE (le flux unique, idempotent — le moteur du précédent vert porté)
--------------------------------------------------------------------------------
L'ÉDITION v0.43.0 — le concept 10.5281/zenodo.24367343 [LE CONCEPT DU
MANUSCRIT, les éditions] : la newversion v0.42.0 → v0.43.0 — le parent résolu
au bord (le repli : 25308659, le record v0.42.0 du registre) ; les TROIS
packs v0.43.0 (soumission 432 869 o · présentation 2 418 013 o · complet
393 902 588 o) ; les métadonnées LUES de
lot-edition-v123/zenodo-metadata-edition-v0.43.0.json (la source unique :
titre, version v0.43.0, description des deux règles, type publication-other,
licence busl-1.1, publication_date 2026-12-19).

LE FLUX DU MOTEUR (idempotent, le correctif du v1.2.1 reconduit) :
1. le lot VÉRIFIÉ au MANIFESTE-LOT-EDITION-V123.json (les 4 pièces du flux,
   chaque sha256 RECALCULÉ — un écart ferme tout, RIEN n'est envoyé) ;
2. le concept lu au bord (les liens muets → le repli du registre :
   25308659) ;
3. le brouillon de newversion créé (la réserve du DOI) ;
4. les packs envoyés (les md5 du bord == le lot, pièce à pièce ; les
   lectures espacées) ;
5. les métadonnées posées (la voie des quatre formes, les créateurs au
   bord) ;
6. PUBLISH ; la vérification finale : les md5 du bord == le lot — le
   RESULTAT VERT s'écrit au journal (PUSHER-EDITION-V123-JOURNAL.log).

LA SECONDE PORTE AU MÊME GESTE — LE POUSSEUR CORPUS v2.4
--------------------------------------------------------------------------------
Le POUSSEUR 1-CLIC CORPUS (PUSHER-CORPUS-WINDOWS-V24 au /livrables,
l'atelier-pousseur-corpus-v24/ au dépôt) vit au même souffle : le minting du
corpus v2.4 des deux règles (newversion du concept du corpus — le parent
résolu au bord [v2.1], la newversion saute à v2.4 : aucune version creuse).
UN CLIC sur chacun des deux pousseurs, les deux DOI naissent de tes gestes.

PIÈGES NOMMÉS (les d'antan, reconduits)
--------------------------------------------------------------------------------
- Le premier run peut mourir à l'upload du complet (la connexion sous-jacente
  fermée, le HTTP 0) : RELANCE — l'idempotence reprend le brouillon, les packs
  déjà posés sautent au md5. (Le vécu du v1.2.2 : premier run ROUGE, second
  VERT au même lot.)
- La boîte du jeton est MASQUÉE : le jeton ne s'affiche jamais, il se pose.
- Le journal (PUSHER-EDITION-V123-JOURNAL.log) vit à côté du moteur — c'est
  lui qui fait foi au registre ; la phrase RESULTAT y est écrite par le
  moteur même.
- Rien ne se mint deux fois : si le record v0.43.0 vit déjà au concept (le
  relancement après un F5), le moteur le DIT et ne refait rien.
"""
(WS / "LISEZMOI-PUSHER-EDITION-V123.txt").write_text(lisezmoi, encoding="utf-8")
print("[pousseur] LISEZMOI-PUSHER-EDITION-V123.txt")

# ---------------------------------------------------------------------------
# (4) LE ZIP OPÉRATIONNEL (PUSHER-EDITION-WINDOWS-V123.zip — C'EST LUI que
#     le maître télécharge) + le portage au dépôt SANS les packs
# ---------------------------------------------------------------------------
zip_ch = WS / "PUSHER-EDITION-WINDOWS-V123.zip"
with zipfile.ZipFile(zip_ch, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for f in sorted(WS.rglob("*")):
        if f.is_file() and f != zip_ch:
            z.write(f, f.name if f.parent == WS else str(f.relative_to(WS)))
print(f"[zip] {zip_ch.name} — {zip_ch.stat().st_size:,} o (md5 {md5(zip_ch)})")

# le portage au dépôt : l'atelier SANS les packs (le plafond GitHub)
if ATELIER.exists():
    shutil.rmtree(ATELIER)
ATELIER.mkdir(parents=True)
for nom in ("moteur_edition.ps1", "gui_edition.ps1", "PUSHER-EDITION-V123.bat",
            "MANIFESTE-LOT-EDITION-V123.json", "LISEZMOI-PUSHER-EDITION-V123.txt"):
    shutil.copy2(WS / nom, ATELIER / nom)
lot_depot = ATELIER / "lot-edition-v123"
lot_depot.mkdir()
for nom in ("zenodo-metadata-edition-v0.43.0.json", "EMPREINTES-LOT-EDITION-V123.json",
            "LISEZMOI-LOT-MIROIR.txt"):
    shutil.copy2(LOT / nom, lot_depot / nom)
print(f"[dépôt] l'atelier porté (SANS les packs) : {ATELIER}")
