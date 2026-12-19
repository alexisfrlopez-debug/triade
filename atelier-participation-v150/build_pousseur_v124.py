#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE LISEZMOI ET LE ZIP DU POUSSEUR v1.2.4 (la PARTICIPATION v1.5.0) :
le texte du maître (ton geste, ce que ça publie, ce que ça ne touche pas, le
journal attendu, le set poussé et ses preuves) puis
PUSHER-PARTICIPATION-WINDOWS-V124.zip au patron du v123 (STORED — les pièces
du lot vivent déjà compressées).
"""
import hashlib
import json
import pathlib
import zipfile

BAC = pathlib.Path("/home/z/my-project")
ATELIER = BAC / "atelier/participation-v150/pousseur-v124"
SORTIE = BAC / "atelier/participation-v150/PUSHER-PARTICIPATION-WINDOWS-V124.zip"
CONSTAT = json.load(open(BAC / "atelier/participation-v150/constat.json", encoding="utf-8"))

(ATELIER / "LISEZMOI-PUSHER-PARTICIPATION-V124.txt").write_text("""LE POUSSEUR ZENODO 1-CLIC WINDOWS, v1.2.4 — LE MINTING DU PACK DE PARTICIPATION v1.5.0
(l'INDEX-DOI porté aux DOI courants — la commande du maître du 19/12/2026)
====================================================================================
Le 19/12/2026, à la commande du maître au chat : « la PARTICIPATION (l'INDEX-DOI)
attend ta commande — le DOI est en main ; l'édition (spécification v0.15.24,
annexe B à D310) et le corpus (les contrats des deux règles) à leurs commandes
propres — ok pour tout ça, go ». L'étape 3 de la chaîne consensée de
l'INVENTAIRE-PACKS-20261218.txt : la mise à jour de l'INDEX vit après le DOI né
— LE DOI DU KIT v1.4.5 (10.5281/zenodo.25384542) est en main depuis ton clic du
18/12 ; le set est ASSEMBLÉ, la PRÉ-VÉRIFICATION aux DIX COMMANDES est VÉCUE à
l'arbre du participant rejoué, l'AUTOTEST du scellage a rejugé le κ ET la garde
depuis le zip même, le pack est SCELLÉ au manifeste.

POURQUOI v1.2.4 (le portage du v1.2.3 éprouvé — le précédent vert précède l'invention)
--------------------------------------------------------------------------------
Le v1.2.3 fut le minting VÉCU AU CLIC du kit dev v1.4.5 : RESULTAT|kitdev|VERT|
10.5281/zenodo.25384542|25384542 à ton poste le 18/12 (~15 s du clic au verdict).
Son moteur (la voie des quatre formes de creators, l'idempotence entière, le
nettoyage, le parent résolu au bord, la garde corrigée du faux rouge + les
lectures espacées) est porté ANCRÉ trait pour trait : 36 ancres vérifiées au
moteur, 30 à la gui, 6 au .bat — chaque remplacement approuvé par son compte,
AUCUN résidu de l'ancienne cible. SEULS changent : la cible (LE CONCEPT
PARTICIPATION 24497299 — JAMAIS celui du manuscrit, du kit, du train ni du
corpus), le lot (LE PACK UNIQUE v1.5.0 + les métadonnées), la date (2026-12-19)
et le resource_type (publication-other, LU du json du lot).

LES DEUX CORRECTIFS DU PORTAGE, NOMMÉS (trouvés à la relecture des sources,
jamais laissés muets) :
  1. LA LIGNE DU CLIC : la gui du v1.2.3 lançait le moteur sous le nom de
     paramètre -LotEditionDir — le résidu du portage v1.2.2 (le moteur
     d'alors, moteur_edition.ps1, avait ce paramètre ; celui du v1.2.3 ne le
     connaît pas). La ligne du clic du v1.2.4 porte -LotParticipationDir, le
     paramètre même du moteur v1.2.4 ;
  2. LE COMPTE DU LOT : la gui du v1.2.3 annonçait « 4/4 » — le résidu du
     v1.2.2 (le lot ÉDITION portait quatre pièces). Le manifeste du lot porte
     DEUX pièces (le pack + les métadonnées) : « 2/2 ».

TON GESTE — TOUJOURS UN CLIC
--------------------------------------------------------------------------------
1. TÉLÉCHARGE PUSHER-PARTICIPATION-WINDOWS-V124.zip au /livrables du coffre
   Drive, détruis l'ancien dossier extrait s'il vit, dézippe, double-clique
   PUSHER-PARTICIPATION-V124.bat.
2. Clique le bouton vert. Si la boîte du jeton s'ouvre : COLLE ton jeton
   Zenodo (le même que les pousseurs d'antan — v0340, la suite), « POSER LE
   JETON » — c'est tout. (Ou, avant de cliquer : pose token-zenodo.txt à
   côté du moteur, et RE-VÉRIFIE.)
3. RIEN À ATTENDRE CÔTÉ DATE : publication_date = 2026-12-19 (la date de
   naissance du pack v1.5.0) — le bord la vit déjà ou la vivra hier au pire :
   le PUBLISH passe d'emblée (la garde demeure pour une relance après minuit
   Paris).
4. L'ENVOI LE PLUS LONG : LE PACK (202 Mo) — quelques minutes selon ta
   liaison. Le journal vit en direct à la fenêtre.

CE QUE ÇA PUBLIE (le flux unique, idempotent — le moteur v1.2.3 porté)
--------------------------------------------------------------------------------
LA PARTICIPATION v1.5.0 — le concept 10.5281/zenodo.24497299 [LE CONCEPT DU
PACK DE PARTICIPATION] par newversion du PARENT RÉSOLU AU BORD (le concept
relu, son record le plus récent ; le repli consigné = 24871564, le record
v1.4.0 du registre DEPOTS.jsonl) :
LE PACK UNIQUE —
  lot-participation-v124\\TRIADE_participer_v1.5.0.zip ... 211 720 482 o
      (LES CINQ KITS COURANTS {complet v0.42.0 · présentation v0420 ·
      soumission v0.42.0 · kit dev v1.4.5 · train v1.2.0} + LE KIT DE
      RÉPLICATION v1.0.1 reconduit byte-byte {202 pièces, la loi de
      l'erratume} + LE COMPLÉMENT v0420 {147 pièces : les ancres RFC 3161
      de six époques, la série colab-51 du mur L2, les 110 prescrits, la
      liste régénérée} + L'INDEX-DOI PORTÉ AUX DOI DU JOUR — LA CAUSE de la
      mise à jour : le DOI du kit v1.4.5 né de ton geste du 18/12)
— l'ancienne pièce du parent (le pack v1.4.0 au record 24871564) RETIRÉE au
  nettoyage (la voie du navigateur « Retirer l'ancien fichier »), les
  métadonnées LUES du json du lot (aucune transcription à la main, la source
  unique — le resource_type PUBLICATION-OTHER y vit, le type de la
  participation depuis le minting v1.3.0), la licence busl-1.1 reconduite,
  le créateur Lopez, Alexis. LA VOIE DES QUATRE FORMES de creators,
  l'idempotence entière, les reprises 5xx à six essais, TLS 1.2, le
  nettoyage, le parent résolu au bord, LA GARDE corrigée du faux rouge + les
  lectures espacées : TOUT reconduit.

CE QUE ÇA NE TOUCHE PAS : l'édition (la spécification v0.15.24, l'annexe B à
D310 — À TA COMMANDE PROPRE), le kit dev v1.4.5 (minté hier), le train v1.2.0,
le corpus v2.1 — INCHANGÉS, non republiés (la doctrine : aucune version
creuse, jamais un DOI minté sans la commande explicite).

LE CONTENU DU PACK
--------------------------------------------------------------------------------
PUSHER-PARTICIPATION-V124.bat ... le clic unique (double-cliquer, la fenêtre
                             s'ouvre)
gui_participation.ps1 ........ la fenêtre (le v1.2.3 porté : la raison en
                             grand, la boîte du jeton au clic, la table du
                             lot aux empreintes, le journal en direct, le
                             RE-VÉRIFIE)
moteur_participation.ps1 ..... le moteur v1.2.3 porté ancré (le concept de la
                             participation, le pack unique, la date du pack)
MANIFESTE-LOT-PARTICIPATION-V124.json — les DEUX empreintes (vérifiées au
                             chargement : 2/2)
LISEZMOI-PUSHER-PARTICIPATION-V124.txt — le présent texte
lot-participation-v124\\ : TRIADE_participer_v1.5.0.zip ·
                           zenodo-metadata-participation-v1.5.0.json ·
                           EMPREINTES-LOT-PARTICIPATION-V124.json
[TON JETON] token-zenodo.txt — posé par la boîte au clic (ou par toi) —
                             donnée sensible, jamais copiée par le labo

BON À SAVOIR
--------------------------------------------------------------------------------
- Les deux scripts vivent en UTF-8 AVEC BOM (Windows PowerShell 5.1 lit alors
  correctement les accents — reconduit) ; le .bat porte son CRLF intégral (le
  piège 34 du kit même).
- Idempotent, ENTIÈREMENT : interrompu ? RELANCE (un clic) — le moteur
  reprend le brouillon vivant, saute la pièce déjà déposée conforme,
  RE-POSE les métadonnées puis, creators tenu, tente le PUBLISH. Une version
  déjà publiée est sautée (DEJA). Le journal :
  PUSHER-PARTICIPATION-V124-JOURNAL.log, à côté du moteur.
- Le bac éprouva le lot au manifeste (2/2 empreintes OK) et le json au
  parseur ; la fenêtre ne peut être montrée que sous Windows (Forms) : si
  l'apparence coince, le MOTEUR SEUL marche : powershell -NoProfile
  -ExecutionPolicy Bypass -File moteur_participation.ps1 (avec -DryRun pour
  tout voir sans toucher au bord ; -BrouillonParticipation <id> pour
  reprendre un brouillon par son numéro).
- Si un 403 «unusual traffic» apparaît CHEZ TOI (improbable : c'est l'IP du
  bac qui est bloquée — documenté) : attends une heure ou change de réseau,
  puis relance.

LE JOURNAL ATTENDU (si le bord tient creators — une des quatre formes) :
  [lot] les deux pièces — empreintes OK (2/2)
  [concept 24497299] le parent résolu au bord : record <id>
  [newversion] brouillon …
  [nettoyage] TRIADE_participer_v1.4.0.zip retiré du brouillon (pièce hors du lot — l'ancienne du parent)
  [fichier] TRIADE_participer_v1.5.0.zip déposé (211 720 482 o)
  [metadata] posées — creators VIVANT au bord (forme <la gagnante>, PUT HTTP 200)
  [lecture] brouillon relu — version v1.5.0 ; creators : tableau-vivant au bord
  [garde UTC] (rien — le bord vit déjà le 19/12 UTC ou mieux : la fenêtre est ouverte)
  [PUBLISH] record … — DOI 10.5281/…
  RESULTAT|participation|VERT|<doi>|<record>
  [vérification] VERT — les md5 du bord == le lot, pièce à pièce (les lectures espacées)
SI LE BORD REFUSE LES QUATRE FORMES :
  RESULTAT|participation|ROUGE|creators-non-posables|—
→ RENVOIE-MOI LE JOURNAL TEL QUEL (PUSHER-PARTICIPATION-V124-JOURNAL.log, à
  côté du moteur) : les diagnostiques porteront les métadonnées des deux
  portes — le geste suivant se décidera sur des faits.

LE SET POUSSÉ — CE QUE LE BAC VÉRIFIA AVANT LE SCELLAGE
--------------------------------------------------------------------------------
Le pack v1.5.0 assemblé au bac (S02-Bêta, le 19/12) : les SIX pièces
recoupées byte-byte aux empreintes canoniques (le complet/présentation/
soumission v0.42.0 au MANIFESTE-PACKS-v0.42.0.json du dépôt ; le kit dev
v1.4.5 au manifeste du minting du 18/12 ; le train v1.2.0 au
EMPREINTES-LOT-RL-V121.json ; la réplication v1.0.1 à la loi de l'erratume) ;
LA PRÉ-VÉRIFICATION aux DIX COMMANDES vécue à l'arbre du participant rejoué
(le complet extrait + le complément posé — rapport-v150.txt : la porte
V1..V7+L1..L43 VERT · 42/42 mutations · les valeurs zéro perdue zéro
fabriquée · la provenance CONFORME · 4/4 · le scan prescriptif · le sceau-I
14 arbres · LA GARDE VERTE sur v0.41.0/v0.42.0 · 5/5 négatifs · le κ VERT ·
le test de restauration v0.38.0 OK) ; l'AUTOTEST du scellage a re-déplié le
zip, recoupé les 202+147 empreintes des manifestes, REJOUÉ le κ ET LA GARDE
depuis le zip même ; les cinq concepts contre-vérifiés au bord public le
19/12 (l'édition v0.42.0 la 26e · la participation v1.4.0 · le kit v1.4.5 ·
le train v1.2.0 · le corpus v2.1). LE DOI DE LA v1.5.0 N'EST PAS RÉSERVÉ —
il naît de TON geste (la règle du projet : jamais inventé avant).

APRÈS LE MINTING — DIS-LE AU BAC : la chaîne complète suivra (DEPOTS.jsonl à
l'entrée participation v1.5.0, le zip au /livrables du coffre, OU-TROUVER,
les miroirs, le worklog). L'ÉDITION SUIVANTE (la spécification v0.15.24,
l'annexe B à D310) et LE CORPUS v2.3 (les contrats des deux règles)
demeurent À LEURS COMMANDES PROPRES.
""", encoding="utf-8")

# le zip au patron du v123 : STORED (le pack du lot vit déjà compressé)
if SORTIE.exists():
    SORTIE.unlink()
PIECES = [
    ATELIER / "LISEZMOI-PUSHER-PARTICIPATION-V124.txt",
    ATELIER / "MANIFESTE-LOT-PARTICIPATION-V124.json",
    ATELIER / "PUSHER-PARTICIPATION-V124.bat",
    ATELIER / "gui_participation.ps1",
    ATELIER / "moteur_participation.ps1",
    ATELIER / "lot-participation-v124/EMPREINTES-LOT-PARTICIPATION-V124.json",
    ATELIER / "lot-participation-v124/TRIADE_participer_v1.5.0.zip",
    ATELIER / "lot-participation-v124/zenodo-metadata-participation-v1.5.0.json",
]
with zipfile.ZipFile(SORTIE, "w", zipfile.ZIP_STORED) as z:
    for p in PIECES:
        z.write(p, p.name if p.parent == ATELIER else f"lot-participation-v124/{p.name}")

h = hashlib.sha256()
with open(SORTIE, "rb") as f:
    for b in iter(lambda: f.read(1 << 20), b""):
        h.update(b)
TAILLE = SORTIE.stat().st_size
MD5 = hashlib.md5(open(SORTIE, "rb").read()).hexdigest()
print(f"[zip] PUSHER-PARTICIPATION-WINDOWS-V124.zip — {TAILLE:,} o — sha256 {h.hexdigest()[:24]}… — md5 {MD5[:16]}…")

# la recoupe du zip : chaque pièce relue == sa source
with zipfile.ZipFile(SORTIE) as z:
    assert z.testzip() is None
    for p in PIECES:
        nom = p.name if p.parent == ATELIER else f"lot-participation-v124/{p.name}"
        assert z.read(nom) == p.read_bytes(), nom
print("[recoupe] le zip relu : 8/8 pièces byte-byte conformes à l'atelier")

json.dump({"taille": TAILLE, "sha256": h.hexdigest(), "md5": MD5, "pieces": 8},
          open(BAC / "atelier/participation-v150/constat_pousseur_v124.json", "w"), indent=1)
print("[constat] constat_pousseur_v124.json écrit — LE POUSSEUR EST PRÊT.")
