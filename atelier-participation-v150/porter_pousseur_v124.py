#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE PORTAGE DU POUSSEUR v1.2.4 (la PARTICIPATION v1.5.0) : les trois
pièces du v1.2.3 (le minting du kit dev v1.4.5, le clic vécu du maître du
18/12) portées ANCRÉES trait pour trait — SEULS la cible (le concept
PARTICIPATION 24497299, le parent repli 24871564), le lot (le pack v1.5.0 +
les métadonnées), la date (2026-12-19) et le resource_type (publication-other,
LU du json du lot) changent — PLUS LES DEUX CORRECTIFS DU PORTAGE, nommés :

  1. LA LIGNE DU CLIC : la gui du v1.2.3 lançait le moteur sous le nom
     -LotEditionDir (le résidu du portage v122 — le moteur du v1.2.2
     s'appelait moteur_edition.ps1 et avait ce paramètre ; le moteur v1.2.3
     ne le connaît pas) : la ligne porte désormais -LotParticipationDir, le
     paramètre même du moteur v1.2.4 ;
  2. LE COMPTE DU LOT : la gui du v1.2.3 disait « 4/4 » (le résidu du v122 :
     le lot ÉDITION portait quatre pièces) — le manifeste du lot porte DEUX
     pièces (le pack + les métadonnées) : « 2/2 ».

Chaque remplacement est APPROUVÉ PAR SON COMPTE (la méthode du portage v1.2.3 :
« 24 ancres vérifiées au moteur, 23 à la gui ») ; aucun résidu kitdev ne
survit (l'assertion finale).
"""
import hashlib
import json
import pathlib
import zipfile

BAC = pathlib.Path("/home/z/my-project")
DEPOT = BAC / "triade-git"
V123 = DEPOT / "atelier-pousseur-kitdev-v123"
ATELIER = BAC / "atelier/participation-v150/pousseur-v124"
LOT = ATELIER / "lot-participation-v124"
PACK_ZIP = BAC / "atelier/participation-v150/TRIADE_participer_v1.5.0.zip"
CONSTAT = json.load(open(BAC / "atelier/participation-v150/constat.json", encoding="utf-8"))


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def md5(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def porte(src, dst, remplacements, interdits):
    texte = (src).read_text(encoding="utf-8-sig")
    n_ancres = 0
    for ancien, neuf, compte in remplacements:
        vus = texte.count(ancien)
        assert vus == compte, f"ANCRE {ancien[:60]!r} : {vus} occurrence(s), attendu {compte}"
        texte = texte.replace(ancien, neuf)
        n_ancres += 1
    for mot in interdits:
        assert mot not in texte, f"RÉSIDU {mot!r} dans {dst.name}"
    dst.write_text(texte, encoding="utf-8-sig")  # UTF-8 AVEC BOM (le piège 5.1)
    return n_ancres


# ══════════════════════════════════════════════════ 1. LE MOTEUR ═════════════
ENTETE_MOTEUR = """# moteur_participation.ps1 — TRIADE : le moteur de publication Zenodo du POUSSEUR
# PARTICIPATION (le minting du pack de participation v1.5.0, à la commande du
# maître du 19/12/2026 : « la PARTICIPATION (l'INDEX-DOI) attend ta commande —
# le DOI est en main … ok pour tout ça, go » — l'étape 3 de la chaîne consensée
# de l'INVENTAIRE-PACKS-20261218.txt : la mise à jour de l'INDEX vit après le
# DOI né, le précédent v1.4.0 assemblé après le minting v0.39.0).
# POUSSEUR v1.2.4 (le 19/12/2026, S02-Bêta) : portage à l'atelier du v1.2.3 (le
# minting du kit dev v1.4.5, le clic vécu du maître du 18/12 : RESULTAT|kitdev|
# VERT|10.5281/zenodo.25384542|25384542) — le moteur v1.2.2 CORRIGÉ du dépôt
# (la garde files.entries tuée du faux rouge + les lectures espacées) porté
# trait pour trait ; SEULS la cible (le concept PARTICIPATION 24497299, le
# parent repli 24871564), le lot (le pack v1.5.0 + les métadonnées), la date
# (2026-12-19) et le resource_type (publication-other, LU du json du lot)
# changent — PLUS le correctif du portage nommé au LISEZMOI : la gui du v1.2.3
# lançait le moteur sous le nom de paramètre -LotEditionDir (le résidu du port
# v122) : la ligne du clic du v1.2.4 porte -LotParticipationDir, le paramètre
# même du présent moteur.
#   LA PARTICIPATION v1.5.0 — le concept 10.5281/zenodo.24497299 [LE CONCEPT DU
#   PACK DE PARTICIPATION — JAMAIS celui du manuscrit, du kit, du train ni du
#   corpus] : LE PARENT RÉSOLU AU BORD (le concept relu, son record le plus
#   récent ancre la newversion — jamais un numéro inventé ; le repli = 24871564,
#   le record v1.4.0 consigné au registre DEPOTS.jsonl) ; les métadonnées LUES
#   de lot-participation-v124/zenodo-metadata-participation-v1.5.0.json
#   (aucune transcription à la main, la source unique — le resource_type
#   publication-other y vit, le type de la participation depuis le minting
#   v1.3.0) ; LE PACK UNIQUE (TRIADE_participer_v1.5.0.zip — 211 720 482 o :
#   les cinq kits courants {édition v0.42.0 · kit dev v1.4.5 · train v1.2.0},
#   la réplication v1.0.1 reconduite byte-byte, le complément v0420,
#   l'INDEX-DOI porté aux DOI du jour — LA CAUSE : le DOI du kit v1.4.5 né du
#   geste du maître du 18/12, désormais en main).
# HORS du lot (la doctrine : jamais un DOI minté sans la commande explicite) :
# l'édition (la spécification v0.15.24 future À SA COMMANDE), le kit dev v1.4.5
# (minté hier), le train, le corpus — inchangés, non republiés (aucune version
# creuse). Le jeton est lu du fichier token-zenodo.txt POSÉ PAR LE MAÎTRE à
# côté du moteur — jamais copié par le labo, jamais affiché, jamais écrit
# ailleurs.
# Portage du moteur_suite.ps1 (l'éprouvé de l'Entrée 480, lui-même l'édition g du
# 26/11 — la voie des quatre formes de creators, l'idempotence entière, les
# reprises 5xx à six essais, TLS 1.2) trait pour trait : newversion -> fichiers ->
# metadonnées -> PUBLISH -> verification md5. LES durcissements reconduits :
#   1. LE NETTOYAGE : toute pièce du brouillon HORS du lot (l'ancienne pièce du
#      parent — la voie du navigateur dit « Retirer l'ancien fichier ») est
#      retirée avant publication ;
#   2. les métadonnées LUES du json du lot (la source unique) ;
#   3. LE PARENT RÉSOLU AU BORD (le durcissement du v0360).
# La garde UTC : publication_date 2026-12-19 — le bord vit déjà le 19/12 UTC, le
# PUBLISH passe d'emblée (la garde demeure pour une relance après minuit Paris).
# Idempotent ENTIÈREMENT : interrompu ? RELANCE — le brouillon vivant est repris,
# les pièces conformes sautées, une version déjà publiée sautée (DEJA).
# usage : powershell -NoProfile -ExecutionPolicy Bypass -File moteur_participation.ps1 [-DryRun]
#         [-BrouillonParticipation <id>]
"""

MOTEUR_REMPLACEMENTS = [
    ("[string]$LotKitDevDir = (Join-Path $PSScriptRoot 'lot-kitdev-v123'),",
     "[string]$LotParticipationDir = (Join-Path $PSScriptRoot 'lot-participation-v124'),", 1),
    ("$Journal     = (Join-Path $PSScriptRoot 'PUSHER-KITDEV-V123-JOURNAL.log'),",
     "$Journal     = (Join-Path $PSScriptRoot 'PUSHER-PARTICIPATION-V124-JOURNAL.log'),", 1),
    ("[int]$BrouillonKitDev = 0,", "[int]$BrouillonParticipation = 0,", 1),
    ("$DatePub = '2026-12-18'", "$DatePub = '2026-12-19'", 1),
    ("MANIFESTE-LOT-KITDEV-V123.json", "MANIFESTE-LOT-PARTICIPATION-V124.json", 2),
    ("$LotsChemins = @{ 'lot-kitdev-v123' = $LotKitDevDir }",
     "$LotsChemins = @{ 'lot-participation-v124' = $LotParticipationDir }", 1),
    ("foreach ($lotNom in @('lot-kitdev-v123')) {",
     "foreach ($lotNom in @('lot-participation-v124')) {", 1),
    ("RESULTAT|kitdev|", "RESULTAT|participation|", 1),
    ("Ecrire 'LE LOT — les deux pièces du flux (le pack du kit + les métadonnées), empreintes vérifiées au manifeste :'",
     "Ecrire 'LE LOT — les deux pièces du flux (le pack de participation + les métadonnées), empreintes vérifiées au manifeste :'", 1),
    ("— démarrage du moteur KIT DEV (DryRun = {1}) =====",
     "— démarrage du moteur PARTICIPATION (DryRun = {1}) =====", 1),
    ("Ecrire '  KIT DEV : le concept 10.5281/zenodo.24457514 (LE CONCEPT DU KIT DÉVELOPPEUR)'",
     "Ecrire '  LA PARTICIPATION : le concept 10.5281/zenodo.24497299 (LE CONCEPT DU PACK DE PARTICIPATION)'", 1),
    ("Ecrire '            -> v1.4.5 — le parent résolu au bord (le repli = 24803703, le record v1.4.1 du registre)'",
     "Ecrire '            -> v1.5.0 — le parent résolu au bord (le repli = 24871564, le record v1.4.0 du registre)'", 1),
    ("Ecrire '  LE PACK UNIQUE v1.4.5 (kit développeur 294 138 o — les deux règles du démarrage dedans)'",
     "Ecrire '  LE PACK UNIQUE v1.5.0 (participation 211 720 482 o — les cinq kits courants + la réplication + le complément + l INDEX-DOI aux DOI du jour)'", 1),
    ("Ecrire '  — les anciennes pièces du parent (les kits d antan au record v1.4.1) retirées au nettoyage'",
     "Ecrire '  — l ancienne pièce du parent (le pack v1.4.0 au record 24871564) retirée au nettoyage'", 1),
    ("Ecrire '  les métadonnées LUES de lot-kitdev-v123/zenodo-metadata-kitdev-v1.4.5.json (la source unique —'",
     "Ecrire '  les métadonnées LUES de lot-participation-v124/zenodo-metadata-participation-v1.5.0.json (la source unique —'", 1),
    ("Ecrire '  le resource_type software y vit, le type du kit depuis le minting v1.4.0)'",
     "Ecrire '  le resource_type publication-other y vit, le type de la participation depuis le minting v1.3.0)'", 1),
    ("la garde UTC : publication_date {0} — la date de naissance du kit v1.4.5 ; le bord la vit déjà",
     "la garde UTC : publication_date {0} — la date de naissance du pack v1.5.0 ; le bord la vit déjà", 1),
    ("Ecrire '  HORS du lot : le train, la participation, l édition (manuscrit), le corpus (inchangés — aucune version creuse).'",
     "Ecrire '  HORS du lot : l édition (la spécification v0.15.24 À SA COMMANDE), le kit dev v1.4.5 (minté hier), le train, le corpus (inchangés — aucune version creuse).'", 1),
    ("    @{ Nom = 'kitdev'; Concept = 24457514; Version = 'v1.4.5' }",
     "    @{ Nom = 'participation'; Concept = 24497299; Version = 'v1.5.0' }", 1),
    ("Le repli : 24803703, le record v1.4.1 consigné au DEPOTS.jsonl.",
     "Le repli : 24871564, le record v1.4.0 consigné au DEPOTS.jsonl.", 1),
    ("$ParentKitDev = 24803703", "$ParentParticipation = 24871564", 1),
    ('-Uri "$Api/records/24457514"', '-Uri "$Api/records/24497299"', 1),
    ("[concept 24457514]", "[concept 24497299]", 4),
    ("# ------------------------------------------------- le flux visé : kit dev",
     "# ------------------------------------- le flux visé : la participation", 1),
    ("$KitDevMeta = Get-Content -LiteralPath (Join-Path $LotKitDevDir 'zenodo-metadata-kitdev-v1.4.5.json') -Raw -Encoding UTF8 | ConvertFrom-Json",
     "$ParticipationMeta = Get-Content -LiteralPath (Join-Path $LotParticipationDir 'zenodo-metadata-participation-v1.5.0.json') -Raw -Encoding UTF8 | ConvertFrom-Json", 1),
    ("if ($AFaire['kitdev']) {", "if ($AFaire['participation']) {", 1),
    ("    $f = @((Join-Path $LotKitDevDir 'TRIADE_kit_developpement_v1.4.5.zip'))",
     "    $f = @((Join-Path $LotParticipationDir 'TRIADE_participer_v1.5.0.zip'))", 1),
    ("        $sortie['kitdev'] = Publier-Flux -NomFlux 'kitdev' -Ancien $ParentKitDev `",
     "        $sortie['participation'] = Publier-Flux -NomFlux 'participation' -Ancien $ParentParticipation `", 1),
    ("            -BrouillonId $BrouillonKitDev -Titre ([string]$KitDevMeta.titre) `",
     "            -BrouillonId $BrouillonParticipation -Titre ([string]$ParticipationMeta.titre) `", 1),
    ("            -Description ([string]$KitDevMeta.description) -Chemins $f `",
     "            -Description ([string]$ParticipationMeta.description) -Chemins $f `", 1),
    ("            -TypeRessource ([string]$KitDevMeta.type)",
     "            -TypeRessource ([string]$ParticipationMeta.type)", 1),
    ("    } catch { Ecrire \"  ROUGE — $($_.Exception.Message)\"; $sortie['kitdev'] = $null }",
     "    } catch { Ecrire \"  ROUGE — $($_.Exception.Message)\"; $sortie['participation'] = $null }", 1),
    ("} else { Ecrire '  (le kit développeur v1.4.5 déjà publié — sauté)' }",
     "} else { Ecrire '  (la participation v1.5.0 déjà publiée — sautée)' }", 1),
    ("Ecrire 'FIN — VERT. Dis-le au bac : la chaîne complète suivra (DEPOTS.jsonl à l entrée kit dev v1.4.5, livrables du coffre, OU-TROUVER, miroirs, worklog).'",
     "Ecrire 'FIN — VERT. Dis-le au bac : la chaîne complète suivra (DEPOTS.jsonl à l entrée participation v1.5.0, le zip au /livrables du coffre, OU-TROUVER, miroirs, worklog).'", 1),
    ("-Version ([string]$KitDevMeta.version) `",
     "            -Version ([string]$ParticipationMeta.version) `", 1),
    ("$ParentKitDev", "$ParentParticipation", 5),
]

# ════════════════════════════════════════════════════ 2. LA GUI ══════════════
ENTETE_GUI = """# gui_participation.ps1 — TRIADE : le pousseur PARTICIPATION Zenodo 1-clic (interface Windows Forms, v1.2.4).
# PARTICIPATION v1.2.4 (le 19/12/2026, S02-Bêta) : portage du v1.2.3 éprouvé (le minting
# du kit dev v1.4.5, le clic vécu du maître du 18/12) — SEULS la cible (le concept
# PARTICIPATION 24497299), le lot, la date et les textes changent. LES DEUX CORRECTIFS
# DU PORTAGE, nommés :
#   1. LA LIGNE DU CLIC : le v1.2.3 lançait le moteur sous le nom -LotEditionDir (le
#      résidu du portage v122 — le moteur v1.2.2 s'appelait moteur_edition.ps1 et
#      avait ce paramètre ; le moteur du v1.2.3 ne le connaît pas) : le v1.2.4 porte
#      -LotParticipationDir, le paramètre même du moteur v1.2.4 ;
#   2. LE COMPTE DU LOT : le v1.2.3 disait « 4/4 » (le résidu du v122 : le lot
#      ÉDITION portait quatre pièces) — le manifeste porte DEUX pièces (le pack +
#      les métadonnées) : « 2/2 ».
# Le v1.2.1 d'antan portait :
#   1. la ligne d'état vivait SOUS le bord visible de la fenêtre (la taille donnée
#      était la taille EXTÉRIEURE — le bas de la fenêtre coupait la raison) :
#      ClientSize désormais, la raison VIT EN GRAND juste au-dessus du bouton ;
#   2. LE JETON NE COUPE PLUS LE CLIC : s'il manque, une boîte masquée te le
#      demande AU CLIC, le pose en token-zenodo.txt (UTF-8 sans BOM) à côté du
#      moteur, puis le geste part — fin du piège « token-zenodo.txt absent,
#      mal nommé ou vide » ;
#   3. les écarts du lot NOMMÉS pièce par pièce (manquant / écart d'empreinte /
#      hors manifeste / illisible) dans la raison en grand ;
#   4. un bouton RE-VÉRIFIE : pose le jeton ou réextrait le pack pendant que la
#      fenêtre vit, puis RE-VÉRIFIE sans relancer.
# Le moteur reconduit : la voie des quatre formes de creators, l'idempotence
# entière, le nettoyage, le parent résolu au bord ; le journal est suivi en
# direct ; le jeton est lu de token-zenodo.txt par le moteur (jamais affiché).
"""

GUI_REMPLACEMENTS = [
    ("[string]$LotKitDevDir = (Join-Path $PSScriptRoot 'lot-kitdev-v123'),",
     "[string]$LotParticipationDir = (Join-Path $PSScriptRoot 'lot-participation-v124'),", 1),
    ("[string]$Journal   = (Join-Path $PSScriptRoot 'PUSHER-KITDEV-V123-JOURNAL.log'),",
     "[string]$Journal   = (Join-Path $PSScriptRoot 'PUSHER-PARTICIPATION-V124-JOURNAL.log'),", 1),
    ("[string]$Manifeste = (Join-Path $PSScriptRoot 'MANIFESTE-LOT-KITDEV-V123.json')",
     "[string]$Manifeste = (Join-Path $PSScriptRoot 'MANIFESTE-LOT-PARTICIPATION-V124.json')", 1),
    ("$Moteur = Join-Path $PSScriptRoot 'moteur_kitdev.ps1'",
     "$Moteur = Join-Path $PSScriptRoot 'moteur_participation.ps1'", 1),
    ("$form.Text = 'TRIADE — Pousseur KIT DEV Zenodo (1 clic) — le kit développeur v1.4.5 — pousseur v1.2.3'",
     "$form.Text = 'TRIADE — Pousseur PARTICIPATION Zenodo (1 clic) — le pack de participation v1.5.0 — pousseur v1.2.4'", 1),
    ("[void](Nouv-Etiquette 'PUBLIER LE KIT DÉVELOPPEUR v1.4.5 — LE MINTING DES DEUX PORTES DU DÉMARRAGE, LE GESTE À UN CLIC' 15 10 920 24 13.5 -Gras $BleuNuit)",
     "[void](Nouv-Etiquette 'PUBLIER LE PACK DE PARTICIPATION v1.5.0 — LA MISE À JOUR DE L''INDEX-DOI AUX DOI COURANTS, LE GESTE À UN CLIC' 15 10 920 24 13.5 -Gras $BleuNuit)", 1),
    ("[void](Nouv-Etiquette 'Le lot pousse LE KIT v1.4.5 ENTIER : la v1.4.4 du 17/12 reconduite + LES DEUX RÈGLES DU DÉMARRAGE (l''arbitrage du chemin d''implémentation D309 · le niveau de sécurité du coffre-fort suggéré/décidé D310 — AGENTS.md, SECURITE.md § 12, C0 étape 8, config coffre.niveau) — LE PACK UNIQUE au manifeste.' 15 36 920 30 9.5 $GrisFonce)",
     "[void](Nouv-Etiquette 'Le lot pousse LE PACK v1.5.0 ENTIER : les CINQ KITS COURANTS (édition v0.42.0 · kit dev v1.4.5 · train v1.2.0 · présentation · soumission) + la réplication v1.0.1 reconduite byte-byte + le complément v0420 + L''INDEX-DOI porté aux DOI du jour — LE PACK UNIQUE au manifeste.' 15 36 920 30 9.5 $GrisFonce)", 1),
    ("[void](Nouv-Etiquette 'La porte est VERTE au bac : l''hygiène du kit VERT (34 fichiers scannés) · le contrôle des fins de lignes TOUT VERT (30 fichiers) · le dégonflage du zip byte-byte VERT · le geste est documentaire (aucun script touché, les ONZE contrôles de la v1.4.4 demeurent).' 15 67 920 18 9.5 $GrisFonce)",
     "[void](Nouv-Etiquette 'La pré-vérification est VERTE au bac : les DIX COMMANDES vécues à l''arbre du participant rejoué (porte V1..V7+L1..L43 · 42/42 mutations · valeurs zéro perdue zéro fabriquée · provenance CONFORME · sceau 14 arbres · LA GARDE VERTE · 5/5 négatifs · le κ VERT) · l''autotest du scellage rejugé depuis le zip même.' 15 67 920 18 9.5 $GrisFonce)", 1),
    ("[void](Nouv-Etiquette 'La garde UTC : publication_date 2026-12-18 — la date de naissance du kit v1.4.5 : le bord la vit déjà ou la vivra hier au pire, le PUBLISH passe d''emblée (la garde demeure après minuit Paris).' 15 86 920 18 9.5 $GrisFonce)",
     "[void](Nouv-Etiquette 'La garde UTC : publication_date 2026-12-19 — la date de naissance du pack v1.5.0 : le bord la vit déjà ou la vivra hier au pire, le PUBLISH passe d''emblée (la garde demeure après minuit Paris).' 15 86 920 18 9.5 $GrisFonce)", 1),
    ("[void](Nouv-Etiquette 'Reconduit du v1.2.2 : si le jeton manque, LE CLIC DEMEURE — une boîte masquée te demandera ton jeton Zenodo au clic et le posera en token-zenodo.txt à côté du moteur. Et toute raison de blocage s''affiche EN GRAND, juste au-dessus du bouton.' 15 105 920 30 9.5 $OrangeFonce)",
     "[void](Nouv-Etiquette 'Reconduit du v1.2.3 : si le jeton manque, LE CLIC DEMEURE — une boîte masquée te demandera ton jeton Zenodo au clic et le posera en token-zenodo.txt à côté du moteur. Et toute raison de blocage s''affiche EN GRAND, juste au-dessus du bouton.' 15 105 920 30 9.5 $OrangeFonce)", 1),
    ("[void](Nouv-Etiquette 'LE LOT — quatre pièces (les trois packs + les métadonnées), empreintes vérifiées au manifeste au chargement :' 15 136 920 18 10 -Gras $BleuNuit)",
     "[void](Nouv-Etiquette 'LE LOT — deux pièces (le pack + les métadonnées), empreintes vérifiées au manifeste au chargement :' 15 136 920 18 10 -Gras $BleuNuit)", 1),
    ("[void](Nouv-Etiquette 'LE KIT DÉVELOPPEUR — le concept 10.5281/zenodo.24457514 : v1.4.1 → v1.4.5 — LE PACK UNIQUE v1.4.5 (le kit porte les DEUX RÈGLES du démarrage) — le parent résolu au bord (le repli : 24803703, le record v1.4.1).' 15 326 920 32 9.5 $GrisFonce)",
     "[void](Nouv-Etiquette 'LA PARTICIPATION — le concept 10.5281/zenodo.24497299 : v1.4.0 → v1.5.0 — LE PACK UNIQUE v1.5.0 (l''INDEX-DOI porté aux DOI courants : édition v0.42.0 · kit v1.4.5 · train v1.2.0) — le parent résolu au bord (le repli : 24871564, le record v1.4.0).' 15 326 920 32 9.5 $GrisFonce)", 1),
    ("[void](Nouv-Etiquette 'Le train, la participation, le kit dev, le corpus : INCHANGÉS — aucune version creuse (la doctrine). Jamais un DOI minté sans la commande explicite. Le resource_type honnête : publication-other (le json du lot le porte).' 15 359 920 18 9.5 $GrisFonce)",
     "[void](Nouv-Etiquette 'L''édition (la spécification v0.15.24 À SA COMMANDE), le kit dev v1.4.5 (minté hier), le train, le corpus : INCHANGÉS — aucune version creuse (la doctrine). Jamais un DOI minté sans la commande explicite. Le resource_type honnête : publication-other (le json du lot le porte).' 15 359 920 18 9.5 $GrisFonce)", 1),
    ("$bouton.Text = 'PUBLIER LE KIT DÉVELOPPEUR v1.4.5 SUR ZENODO — 1 CLIC'",
     "$bouton.Text = 'PUBLIER LE PACK DE PARTICIPATION v1.5.0 SUR ZENODO — 1 CLIC'", 1),
    ("'LE CLIC EST COUPÉ — moteur_kitdev.ps1 introuvable à côté de gui_kitdev.ps1 : le pack est incomplet. Retélécharge le zip du /livrables du coffre, détruis le dossier, réextrait ENTIER, puis RE-VÉRIFIE.'",
     "'LE CLIC EST COUPÉ — moteur_participation.ps1 introuvable à côté de gui_participation.ps1 : le pack est incomplet. Retélécharge le zip du /livrables du coffre, détruis le dossier, réextrait ENTIER, puis RE-VÉRIFIE.'", 1),
    ("$statut.Text = 'moteur_kitdev.ps1 introuvable — le clic est désactivé.'",
     "$statut.Text = 'moteur_participation.ps1 introuvable — le clic est désactivé.'", 1),
    ("'LOT VÉRIFIÉ 4/4 BYTE-BYTE — JETON ABSENT", "'LOT VÉRIFIÉ 2/2 BYTE-BYTE — JETON ABSENT", 1),
    ("'Lot vérifié 4/4 byte-byte. Le jeton manque", "'Lot vérifié 2/2 byte-byte. Le jeton manque", 1),
    ("'PRÊT — lot vérifié 4/4 byte-byte, jeton posé", "'PRÊT — lot vérifié 2/2 byte-byte, jeton posé", 1),
    ("New-Object System.Windows.Forms.ListViewItem('MANIFESTE-LOT-KITDEV-V123.json — MANQUANT OU ILLISIBLE (pack incomplet)')",
     "New-Object System.Windows.Forms.ListViewItem('MANIFESTE-LOT-PARTICIPATION-V124.json — MANQUANT OU ILLISIBLE (pack incomplet)')", 1),
    ("$script:EcartsNoms += 'MANIFESTE-LOT-KITDEV-V123.json (manquant)'",
     "$script:EcartsNoms += 'MANIFESTE-LOT-PARTICIPATION-V124.json (manquant)'", 1),
    ("            @{ lot = 'lot-kitdev-v123'; dir = $LotKitDevDir }",
     "            @{ lot = 'lot-participation-v124'; dir = $LotParticipationDir }", 1),
    # ── LE CORRECTIF DU PORTAGE : la ligne du clic (le résidu -LotEditionDir du v122) ──
    ("$a = \"-NoProfile -ExecutionPolicy Bypass -File \"\"$Moteur\"\" -LotEditionDir \"\"$LotEditionDir\"\" -TokenFile \"\"$TokenFile\"\" -Journal \"\"$Journal\"\"\"",
     "$a = \"-NoProfile -ExecutionPolicy Bypass -File \"\"$Moteur\"\" -LotParticipationDir \"\"$LotParticipationDir\"\" -TokenFile \"\"$TokenFile\"\" -Journal \"\"$Journal\"\"\"", 1),
    ("$statut.Text = 'EN COURS — newversion, les trois fichiers, métadonnées, PUBLISH, vérification md5… (l''envoi du COMPLET de 170 Mo est le plus long — quelques minutes selon ta liaison)'",
     "$statut.Text = 'EN COURS — newversion, le pack, métadonnées, PUBLISH, vérification md5… (l''envoi du PACK de 202 Mo est le plus long — quelques minutes selon ta liaison)'", 1),
    ("            if ($l -like 'RESULTAT|kitdev|*') {", "            if ($l -like 'RESULTAT|participation|*') {", 1),
    ("            if ($l -like 'DEJA|kitdev|*') { $vtr = 'DÉJÀ PUBLIÉ (sauté)' }",
     "            if ($l -like 'DEJA|participation|*') { $vtr = 'DÉJÀ PUBLIÉ (sauté)' }", 1),
    ("$msg = \"LE KIT DÉVELOPPEUR v1.4.5 : $vtr`r`n`r`n\" +",
     "$msg = \"LA PARTICIPATION v1.5.0 : $vtr`r`n`r`n\" +", 1),
    ("'DIS-LE AU BAC : la chaîne complète suivra (DEPOTS.jsonl à l entrée kit dev v1.4.5, livrables du coffre,' + \"`r`n\" +",
     "'DIS-LE AU BAC : la chaîne complète suivra (DEPOTS.jsonl à l entrée participation v1.5.0, le zip au /livrables du coffre,' + \"`r`n\" +", 1),
    ("$msg = \"LE KIT DÉVELOPPEUR v1.4.5 : le moteur s'est arrêté AVANT le bord (code 2 : lot ou jeton refusé).\" + \"`r`n`r`n\" +",
     "$msg = \"LA PARTICIPATION v1.5.0 : le moteur s'est arrêté AVANT le bord (code 2 : lot ou jeton refusé).\" + \"`r`n`r`n\" +", 1),
    ("'TRIADE — publication Zenodo (le minting du kit développeur v1.4.5)', 'OK', 'Information')",
     "'TRIADE — publication Zenodo (le minting du pack de participation v1.5.0)', 'OK', 'Information')", 1),
]

# ═════════════════════════════════════════════════════ 3. LE BAT ═════════════
BAT_REMPLACEMENTS = [
    ("rem TRIADE - Pousseur KIT DEV v1.2.3 - le clic unique (le minting du kit développeur v1.4.5).",
     "rem TRIADE - Pousseur PARTICIPATION v1.2.4 - le clic unique (le minting du pack de participation v1.5.0).", 1),
    ("rem pousse LE KIT DÉVELOPPEUR v1.4.5 (le concept 10.5281/zenodo.24457514).",
     "rem pousse LE PACK DE PARTICIPATION v1.5.0 (le concept 10.5281/zenodo.24497299).", 1),
    ("rem v1.2.3 : le portage du pousseur ÉDITION v1.2.2 (l'éprouvé du minting v0.42.0\r\nrem vécu à ton poste) - seule la cible change : le concept KIT DÉVELOPPEUR.",
     "rem v1.2.4 : le portage du pousseur KIT DEV v1.2.3 (l'éprouvé du minting v1.4.5\r\nrem vécu à ton poste le 18/12) - seule la cible change : le concept PARTICIPATION.", 1),
    ("title TRIADE - Pousseur KIT DEV v1.2.3 (1 clic)", "title TRIADE - Pousseur PARTICIPATION v1.2.4 (1 clic)", 1),
    ("-File \"%~dp0gui_kitdev.ps1\"", "-File \"%~dp0gui_participation.ps1\"", 1),
    ("ou lis PUSHER-KITDEV-V123-JOURNAL.log.", "ou lis PUSHER-PARTICIPATION-V124-JOURNAL.log.", 1),
]

INTERDITS = ["kitdev", "KitDev", "KIT DEV", "KITDEV", "24457514", "24803703",
             "kit_developpement", "lot-kitdev", "PUSHER-KITDEV", "MANIFESTE-LOT-KITDEV",
             "zenodo-metadata-kitdev", "2026-12-18", "v1.4.1"]
# les interdits ne courent que sur le CORPS porté et ne portent QUE les
# identités de l'ancienne cible : les citations historiques de versions
# demeurent légitimes (le kit dev v1.4.5 « minté hier » à la ligne HORS du
# lot, le « Reconduit du v1.2.3 » de la gui — les faits nommés, jamais
# habillés).

if ATELIER.exists():
    import shutil
    shutil.rmtree(ATELIER)
LOT.mkdir(parents=True)

# ── les trois pièces portées : les contrôles d'abord, l'écriture ensuite ──
src_m = (V123 / "moteur_kitdev.ps1").read_text(encoding="utf-8-sig")
corps_m = src_m[src_m.index("param("):]
porte_m = 0
for ancien, neuf, compte in MOTEUR_REMPLACEMENTS:
    vus = corps_m.count(ancien)
    assert vus == compte, f"MOTEUR ANCRE {ancien[:60]!r} : {vus}, attendu {compte}"
    corps_m = corps_m.replace(ancien, neuf)
    porte_m += 1
for mot in INTERDITS:
    assert mot not in corps_m, f"MOTEUR RÉSIDU {mot!r}"
(ATELIER / "moteur_participation.ps1").write_text(
    ENTETE_MOTEUR + "\n" + corps_m, encoding="utf-8-sig")  # UTF-8 AVEC BOM (le piège 5.1)
print(f"[moteur] moteur_participation.ps1 — {porte_m} ancres vérifiées, 0 résidu au corps, BOM posé")

src_g = (V123 / "gui_kitdev.ps1").read_text(encoding="utf-8-sig")
corps_g = src_g[src_g.index("param("):]
porte_g = 0
for ancien, neuf, compte in GUI_REMPLACEMENTS:
    vus = corps_g.count(ancien)
    assert vus == compte, f"GUI ANCRE {ancien[:60]!r} : {vus}, attendu {compte}"
    corps_g = corps_g.replace(ancien, neuf)
    porte_g += 1
for mot in INTERDITS:
    assert mot not in corps_g, f"GUI RÉSIDU {mot!r}"
(ATELIER / "gui_participation.ps1").write_text(
    ENTETE_GUI + "\n" + corps_g, encoding="utf-8-sig")
print(f"[gui] gui_participation.ps1 — {porte_g} ancres vérifiées, 0 résidu au corps, BOM posé")

src_b = (V123 / "PUSHER-KITDEV-V123.bat").read_bytes().decode("utf-8-sig")  # CRLF préservés
porte_b = 0
for ancien, neuf, compte in BAT_REMPLACEMENTS:
    vus = src_b.count(ancien)
    assert vus == compte, f"BAT ANCRE {ancien[:60]!r} : {vus}, attendu {compte}"
    src_b = src_b.replace(ancien, neuf)
    porte_b += 1
INTERDITS_BAT = [m for m in INTERDITS if m not in ("v1.2.3", "v1.4.5", "v1.4.1", "KIT DEV")]
for mot in INTERDITS_BAT:
    assert mot not in src_b, f"BAT RÉSIDU {mot!r}"
dst_b = ATELIER / "PUSHER-PARTICIPATION-V124.bat"
dst_b.write_bytes(b"\xef\xbb\xbf" + src_b.encode("utf-8"))  # BOM + CRLF intégral conservé
print(f"[bat] PUSHER-PARTICIPATION-V124.bat — {porte_b} ancres vérifiées, CRLF intégral, BOM posé")
# ── le lot : le pack + les métadonnées + les empreintes ──
shutil.copyfile(PACK_ZIP, LOT / "TRIADE_participer_v1.5.0.zip")
META = {
    "titre": "TRIADE Participation Pack v1.5.0: the five current kits (edition v0.42.0, developer kit v1.4.5, training pack v1.2.0), evaluation, contribution and replication",
    "auteurs": [{"nom": "Lopez", "prénom": "Alexis", "affiliation": "Independent researcher"}],
    "description": "<p><strong>TRIADE Participation Pack v1.5.0 — the INDEX-DOI update that follows the master's minting gesture.</strong> The v1.4.0's INDEX-DOI pointed at the superseded editions (edition v0.39.0, developer kit v1.4.1, training pack v1.1.0); the present pack carries the five current kits: the complete edition v0.42.0 (the RL-run edition — 5,325 entries: the before/after evaluation 0/18 to 16/18 carried to the manuscript's section 3.9, specification v0.15.23, the Book v1.22), the presentation v0420, the submission v0.42.0, the developer kit v1.4.5 (the two startup gates D309/D310: implementation-path arbitration and vault security level), and the training pack v1.2.0 (the LoRA r16/alpha32 adapter and its before/after evaluations). THE INDEX-DOI now resolves every concept to its current version and DOI: edition v0.42.0 (10.5281/zenodo.25308659, the 26th), developer kit v1.4.5 (10.5281/zenodo.25384542 — born of the master's 18/12 minting gesture, the cause of this update), training pack v1.2.0 (10.5281/zenodo.25292918), corpus v2.1 — the five concepts verified against the public edge on 19/12/2026. The replication kit v1.0.1 (202 pieces) is carried BYTE-IDENTICAL — the erratum law: never a byte of the sealed zips touched. The complement-v0420 fills the named gap of the complete's snapshot: the RFC 3161 anchors of editions v0.38.0 through v0.42.0 (the release guard's law), the colab-51 wall series that the CLAIM-SCALE linter class recomposes, and the 110 prescribed sources at their canonical paths with the regenerated whitelist. The ten evaluation commands were lived at the bac before sealing (generation gate V1..V7 + L1..L43, 42/42 negative controls, zero values lost and zero fabricated, provenance CONFORME, prescriptive scan, the I-seal 14 trees, the release guard GREEN over v0.41.0/v0.42.0 with 5/5 negatives, the kappa calculator GREEN, the v0.38.0 restoration test); the sealing autotest re-deploys the zip and replays the kappa AND the guard from the zip itself. License: Business Source License 1.1. The DOI of this version is born of the master's minting gesture, never invented before — the project's rule.</p>",
    "licence": "BSL-1.1 (busl-1.1 au record — la licence de la participation reconduite du parent v1.4.0)",
    "type": "publication-other",
    "version": "v1.5.0",
    "fichiers": [{"nom": "TRIADE_participer_v1.5.0.zip", "sha256": CONSTAT["sha256"]}],
    "record_concept": "10.5281/zenodo.24497299",
    "record_parent": "10.5281/zenodo.24871564",
    "doi": "À INSÉRER AU MINTING — jamais inventé avant (la règle du projet)",
    "note_depot": "Pack PRÉPARÉ à la session S02-Bêta du 19/12/2026 (la commande du maître au chat : « la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main ; l'édition (spécification v0.15.24, annexe B à D310) et le corpus (les contrats des deux règles) à leurs commandes propres — ok pour tout ça, go » — l'étape 3 de la chaîne consensée de l'INVENTAIRE-PACKS-20261218) : la mise à jour NÉCESSAIRE — l'INDEX doit porter le DOI du kit v1.4.5 né du geste du maître du 18/12 (le précédent : la participation v1.4.0 assemblée après le minting v0.39.0, l'Entrée 539) ; le zip assemblé au bac, la PRÉ-VÉRIFICATION aux DIX COMMANDES vécue à l'arbre du participant rejoué (rapport-v150.txt), l'AUTOTEST du scellage rejugé depuis le zip même (le κ VERT, la garde VERTE) ; le minting au poste du maître AU CONCEPT 24497299 par le pousseur 1-clic v1.2.4 (atelier-pousseur-participation-v124/). Le concept résout aujourd'hui au v1.4.0 (record 24871564) : la newversion monte au v1.5.0. L'édition suivante et le corpus v2.3 demeurent À LEURS COMMANDES PROPRES — jamais une version creuse. L'API Zenodo frappée au 403 IP depuis le bac (le bloc est l'IP, pas le jeton — documenté aux pousseurs d'antan).",
}
(LOT / "zenodo-metadata-participation-v1.5.0.json").write_text(
    json.dumps(META, indent=4, ensure_ascii=False), encoding="utf-8")

EMPREINTES = {
    "lot": "LA PARTICIPATION v1.5.0 — le pack unique au minting (la commande du maître du 19/12/2026 : « la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main … ok pour tout ça, go »)",
    "recoupe": ("chaque md5 et sha256 recalculé à la lecture au bac (le 19/12/2026) ; le pack éprouvé à ses propres "
                "preuves avant scellage : la pré-vérification aux DIX COMMANDES vécue à l'arbre du participant rejoué "
                "(rapport-v150.txt : porte V1..V7+L1..L43 VERT · 42/42 mutations · valeurs zéro perdue zéro fabriquée · "
                "provenance CONFORME · 4/4 · scan prescriptif · sceau-I 14 arbres · LA GARDE VERTE · 5/5 négatifs · le κ "
                "VERT · le test de restauration v0.38.0 OK) ; l'autotest du scellage re-déplie le zip et REJUE le κ ET "
                "la garde depuis le zip même"),
    "pieces": {
        "TRIADE_participer_v1.5.0.zip": {
            "octets": CONSTAT["taille"], "md5": CONSTAT["md5"], "sha256": CONSTAT["sha256"]},
    },
}
(LOT / "EMPREINTES-LOT-PARTICIPATION-V124.json").write_text(
    json.dumps(EMPREINTES, indent=1, ensure_ascii=False), encoding="utf-8")

MANIFESTE = {
    "lot": ("LA PARTICIPATION v1.5.0 — le minting du pack au pousseur 1-clic (la commande du maître du 19/12/2026 : "
            "« la PARTICIPATION (l'INDEX-DOI) attend ta commande — le DOI est en main »)"),
    "lots": {"lot-participation-v124": {"fichiers": {
        "TRIADE_participer_v1.5.0.zip": {"octets": CONSTAT["taille"], "sha256": CONSTAT["sha256"]},
        "zenodo-metadata-participation-v1.5.0.json": {
            "octets": (LOT / "zenodo-metadata-participation-v1.5.0.json").stat().st_size,
            "sha256": sha256(LOT / "zenodo-metadata-participation-v1.5.0.json")},
    }}},
}
(ATELIER / "MANIFESTE-LOT-PARTICIPATION-V124.json").write_text(
    json.dumps(MANIFESTE, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"[lot] les trois pièces + le manifeste — le pack {CONSTAT['taille']:,} o, sha256 {CONSTAT['sha256'][:16]}…")

json.dump({"ancres": {"moteur": porte_m, "gui": porte_g, "bat": porte_b},
           "correctifs": ["-LotEditionDir -> -LotParticipationDir (la ligne du clic)",
                          "le compte du lot 4/4 -> 2/2 (le manifeste porte deux pièces)"]},
          open(ATELIER.parent / "constat_portage_v124.json", "w"), indent=1)
print(f"[constat] {porte_m}+{porte_g}+{porte_b} ancres — écrit à constat_portage_v124.json")
print("LE PORTAGE EST SCELLÉ EN ATTENTE DU LISEZMOI ET DU ZIP (build_pousseur_v124.py)")
