#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE PORTAGE DU POUSSEUR : atelier-pousseur-rl-v121 (le moteur CORRIGÉ du
dépôt, la GUI v1.2.1, le bat) -> atelier-pousseur-edition-v122 (le minting de
l'ÉDITION v0.42.0 — la commande du maître « prépare le pousseur 1 clic pour le
minting de la v0.42.0 »).

LE PRÉCÉDENT VERT PRÉCÈDE L'INVENTION : le moteur éprouvé (la voie des quatre
formes de creators, l'idempotence, le nettoyage, le parent résolu au bord, LA
GARDE CORRIGÉE du faux rouge + les lectures espacées) est porté trait pour
trait — SEULS les noms, la cible (le concept ÉDITION 24367343, le parent
repli 25045491), le lot (les trois packs + les métadonnées), la date et le
resource_type (publication-other, LU du json) changent. Chaque remplacement
EST ANCRÉ ; ancre manquante = REFUS nommé."""
import pathlib
import sys

SRC = pathlib.Path("/home/z/my-project/travail/depot-triade/atelier-pousseur-rl-v121")
DST = pathlib.Path("/home/z/my-project/travail/depot-triade/atelier-pousseur-edition-v122")
DST.mkdir(parents=True, exist_ok=True)
FAITS = []


def remplace(t, ancien, nouveau, nom):
    if ancien not in t:
        print(f"[REFUS] ANCRE INTROUVABLE — {nom}")
        sys.exit(2)
    FAITS.append(nom)
    return t.replace(ancien, nouveau, 1)


def remplace_tout(t, ancien, nouveau, nom):
    n = t.count(ancien)
    if n == 0:
        print(f"[REFUS] ANCRE INTROUVABLE — {nom}")
        sys.exit(2)
    FAITS.append(f"{nom} ({n}x)")
    return t.replace(ancien, nouveau)


# ============================================================ LE MOTEUR =====
m = (SRC / "moteur_rl.ps1").read_text(encoding="utf-8-sig")

# (1) l'en-tête
m = remplace(m, "# moteur_rl.ps1 — TRIADE : le moteur de publication Zenodo du POUSSEUR RL (le minting\n"
                "# ÉDITION v1.2.1 (le 16/12 au soir, S03) : portage à l'atelier v1.2.1 — SEULS les noms\n"
                "# d'atelier changent (manifeste, journal, dossier du lot : v121). LE CODE DU GESTE EST\n"
                "# OCTET-POUR-OCTET LE MÊME que le moteur v120 réédité (BOM corrigé) — le lot (TRIADE_train\n"
                "# v1.2.0.zip, les métadonnées) DEMEURE aux empreintes du manifeste, inchangé.",
                "# moteur_edition.ps1 — TRIADE : le moteur de publication Zenodo du POUSSEUR ÉDITION (le minting\n"
                "# ÉDITION v1.2.2 (le 16/12 au soir, S04-Gamma) : portage à l'atelier v1.2.2 — le moteur\n"
                "# CORRIGÉ du dépôt (la garde files.entries tuée du faux rouge + les lectures espacées)\n"
                "# porté trait pour trait ; SEULS la cible (le concept ÉDITION 24367343, le parent repli\n"
                "# 25045491), le lot (les TROIS packs de l'édition + les métadonnées), la date et le\n"
                "# resource_type (publication-other, LU du json du lot) changent.",
                "l'en-tête du moteur (v1.2.2)")
m = remplace(m, "# du run RL-v1, à la commande du maître du 16/12/2026 : « ok prépare un pousseur\n"
                "# 1-clic pour le minting »).\n"
                "#   TRAIN v1.2.0 — le concept 10.5281/zenodo.24495491 [LE CONCEPT DU TRAIN, le\n"
                "#   correctif de l'Entrée 478 reconduit] : LE PARENT RÉSOLU AU BORD (le concept relu,\n"
                "#   son record le plus récent ancre la newversion — jamais un numéro inventé ; le\n"
                "#   repli = 24701223, le record v1.1.0 consigné au registre DEPOTS.jsonl) ; les\n"
                "#   métadonnées LUES de lot-rl-v121/zenodo-metadata-train-v1.2.0.json (aucune\n"
                "#   transcription à la main, la source unique) ; la pièce TRIADE_train_v1.2.0.zip\n"
                "#   (39 579 854 o — les sorties RL-v1 : l'adapter LoRA r16/α32, les évals avant\n"
                "#   0/18 / après 16/18 au plan gelé, les journaux du run et de la couveuse, le\n"
                "#   rapport, les empreintes du juge, les mots du mal).\n"
                "# HORS du lot (la doctrine : jamais un DOI minté sans la commande explicite) :\n"
                "# l'édition, la participation, le kit développeur, le corpus — inchangés,\n"
                "# non republiés (aucune version creuse) ; l'upload HuggingFace de l'adapter\n"
                "# attend SA commande propre ; la pièce reprise-rl/etat.pt demeure au Drive et au\n"
                "# /livrables (hors du pack). Le jeton est lu du fichier token-zenodo.txt POSÉ PAR\n"
                "# LE MAÎTRE à côté du moteur — jamais copié par le labo, jamais affiché, jamais\n"
                "# écrit ailleurs.",
                "# de l'édition v0.42.0, à la commande du maître du 16/12/2026 : « prépare le pousseur\n"
                "# 1 clic pour le minting de la v0.42.0 »).\n"
                "#   ÉDITION v0.42.0 — le concept 10.5281/zenodo.24367343 [LE CONCEPT DU MANUSCRIT,\n"
                "#   le concept des éditions] : LE PARENT RÉSOLU AU BORD (le concept relu,\n"
                "#   son record le plus récent ancre la newversion — jamais un numéro inventé ; le\n"
                "#   repli = 25045491, le record v0.41.0 consigné au registre DEPOTS.jsonl) ; les\n"
                "#   métadonnées LUES de lot-edition-v122/zenodo-metadata-edition-v0.42.0.json\n"
                "#   (aucune transcription à la main, la source unique — le resource_type\n"
                "#   publication-other y vit, le type honnête posé depuis l'édition N=2) ; les\n"
                "#   TROIS packs (TRIADE_soumission_v0.42.0.zip · TRIADE_presentation_v0420.zip ·\n"
                "#   TRIADE_complet_v0.42.0.zip — la set complète : le manuscrit noyau portant la\n"
                "#   sous-section 3.9, les annexes, la spécification v0.15.23, le Livre v1.22, les\n"
                "#   preuves et la présentation, le complet 169 683 026 o — la matière des travaux\n"
                "#   depuis v0.41.0 dedans).\n"
                "# HORS du lot (la doctrine : jamais un DOI minté sans la commande explicite) :\n"
                "# le train, la participation, le kit développeur, le corpus — inchangés,\n"
                "# non republiés (aucune version creuse). Le jeton est lu du fichier\n"
                "# token-zenodo.txt POSÉ PAR LE MAÎTRE à côté du moteur — jamais copié par le\n"
                "# labo, jamais affiché, jamais écrit ailleurs.",
                "l'en-tête du moteur (la cible édition)")

# (2) les paramètres
m = remplace(m, "    [string]$LotRlDir    = (Join-Path $PSScriptRoot 'lot-rl-v121'),",
                "    [string]$LotEditionDir = (Join-Path $PSScriptRoot 'lot-edition-v122'),",
                "le paramètre du lot (lot-edition-v122)")
m = remplace(m, "    [string]$Journal     = (Join-Path $PSScriptRoot 'PUSHER-RL-V121-JOURNAL.log'),",
                "    [string]$Journal     = (Join-Path $PSScriptRoot 'PUSHER-EDITION-V122-JOURNAL.log'),",
                "le paramètre du journal")
m = remplace(m, "    [int]$BrouillonTrain = 0,",
                "    [int]$BrouillonEdition = 0,",
                "le paramètre du brouillon")

# (3) le manifeste et le lot
m = remplace(m, "$CheminManifeste = Join-Path $PSScriptRoot 'MANIFESTE-LOT-RL-V121.json'",
                "$CheminManifeste = Join-Path $PSScriptRoot 'MANIFESTE-LOT-EDITION-V122.json'",
                "le manifeste du lot")
m = remplace(m, "    Ecrire 'ROUGE : MANIFESTE-LOT-RL-V121.json introuvable à côté du moteur.'",
                "    Ecrire 'ROUGE : MANIFESTE-LOT-EDITION-V122.json introuvable à côté du moteur.'",
                "le message du manifeste")
m = remplace(m, "$LotsChemins = @{ 'lot-rl-v121' = $LotRlDir }",
                "$LotsChemins = @{ 'lot-edition-v122' = $LotEditionDir }",
                "les chemins du lot")
m = remplace(m, "Ecrire 'LE LOT — les deux pièces du flux, empreintes vérifiées au manifeste :'",
                "Ecrire 'LE LOT — les quatre pièces du flux (les trois packs + les métadonnées), empreintes vérifiées au manifeste :'",
                "le message du lot")
m = remplace(m, "foreach ($lotNom in @('lot-rl-v121')) {",
                "foreach ($lotNom in @('lot-edition-v122')) {",
                "la boucle du lot")
m = remplace(m, "Ecrire '  2/2 OK — le lot est byte-byte conforme au manifeste.'",
                "Ecrire '  4/4 OK — le lot est byte-byte conforme au manifeste.'",
                "le message 4/4")

# (4) le dry-run
m = remplace(m, """    Ecrire 'DRY-RUN : le bord ne sera pas touché. Le plan :'
    Ecrire '  TRAIN : le concept 10.5281/zenodo.24495491 (LE CONCEPT DU TRAIN, le correctif de l Entrée 478)'
    Ecrire '          -> v1.2.0 — le parent résolu au bord (le repli = 24701223, le record v1.1.0 du registre)'
    Ecrire '  TRIADE_train_v1.2.0.zip (39 579 854 o, sha256 4d301236…) — l ancienne pièce du parent retirée (le nettoyage)'
    Ecrire '  les métadonnées LUES de lot-rl-v121/zenodo-metadata-train-v1.2.0.json (la source unique)'
    Ecrire ('  la garde UTC : publication_date {0} — le bord vit déjà ce jour UTC, le PUBLISH passe d emblée.' -f $DatePub)
    Ecrire '  HORS du lot : l édition, la participation, le kit dev, le corpus (inchangés — aucune version creuse) ;'
    Ecrire '                l upload HuggingFace de l adapter attend SA commande propre.'
    Ecrire 'DRY-RUN TERMINÉ — lot OK.'
    exit 0""",
                """    Ecrire 'DRY-RUN : le bord ne sera pas touché. Le plan :'
    Ecrire '  ÉDITION : le concept 10.5281/zenodo.24367343 (LE CONCEPT DU MANUSCRIT, les éditions)'
    Ecrire '            -> v0.42.0 — le parent résolu au bord (le repli = 25045491, le record v0.41.0 du registre)'
    Ecrire '  les TROIS packs v0.42.0 (soumission 429 122 o · présentation 2 420 067 o · complet 169 683 026 o)'
    Ecrire '  — les anciennes pièces du parent (les packs v0.41.0) retirées au nettoyage (la voie du navigateur)'
    Ecrire '  les métadonnées LUES de lot-edition-v122/zenodo-metadata-edition-v0.42.0.json (la source unique —'
    Ecrire '  le resource_type publication-other y vit, le type honnête de l édition N=2 reconduit)'
    Ecrire ('  la garde UTC : publication_date {0} — la date de naissance de l édition ; le bord la vit déjà' -f $DatePub)
    Ecrire '  ou la vivra hier au pire : le PUBLISH passe d emblée, la garde demeure après minuit Paris.'
    Ecrire '  HORS du lot : le train, la participation, le kit dev, le corpus (inchangés — aucune version creuse).'
    Ecrire 'DRY-RUN TERMINÉ — lot OK.'
    exit 0""",
                "le dry-run (le plan édition)")

# (5) le démarrage
m = remplace(m, "Ecrire (\"`n===== {0} — démarrage du moteur RL (DryRun = {1}) =====\" -f `",
                "Ecrire (\"`n===== {0} — démarrage du moteur ÉDITION (DryRun = {1}) =====\" -f `",
                "le message de démarrage")

# (6) la cible
m = remplace(m, "$Cibles = @(\n    @{ Nom = 'train'; Concept = 24495491; Version = 'v1.2.0' }\n)",
                "$Cibles = @(\n    @{ Nom = 'edition'; Concept = 24367343; Version = 'v0.42.0' }\n)",
                "la cible (le concept édition)")

# (7) le parent résolu au bord
m = remplace(m, """# ---------------------------------------- LE PARENT RÉSOLU AU BORD (v0360)
# le concept relu : son record le plus récent ancre la newversion — jamais un
# numéro inventé. Le repli : 24701223, le record v1.1.0 consigné au DEPOTS.jsonl.
$ParentTrain = 24701223
$rc = Invoke-Zenodo -Methode Get -Uri "$Api/records/24495491\"""",
                """# ---------------------------------------- LE PARENT RÉSOLU AU BORD (v0360)
# le concept relu : son record le plus récent ancre la newversion — jamais un
# numéro inventé. Le repli : 25045491, le record v0.41.0 consigné au DEPOTS.jsonl.
$ParentEdition = 25045491
$rc = Invoke-Zenodo -Methode Get -Uri "$Api/records/24367343\"""",
                "le parent résolu (le concept 24367343, le repli 25045491)")
m = remplace_tout(m, "            $ParentTrain = [int]$Matches[1]\n            Ecrire (\"  [concept 24495491] le parent résolu au bord : record {0}\" -f $ParentTrain)",
                "            $ParentEdition = [int]$Matches[1]\n            Ecrire (\"  [concept 24367343] le parent résolu au bord : record {0}\" -f $ParentEdition)",
                "le message du parent résolu")
m = remplace(m, '            Ecrire ("  [concept 24495491] liens.muets — le repli du registre : record {0}" -f $ParentTrain)',
                '            Ecrire ("  [concept 24367343] liens.muets — le repli du registre : record {0}" -f $ParentEdition)',
                "le message des liens muets")
m = remplace(m, '    } catch { Ecrire ("  [concept 24495491] lecture impossible — le repli du registre : record {0}" -f $ParentTrain) }',
                '    } catch { Ecrire ("  [concept 24367343] lecture impossible — le repli du registre : record {0}" -f $ParentEdition) }',
                "le message de la lecture impossible")
m = remplace(m, '    Ecrire ("  [concept 24495491] HTTP {0} — le repli du registre : record {1}" -f $rc.Code, $ParentTrain)',
                '    Ecrire ("  [concept 24367343] HTTP {0} — le repli du registre : record {1}" -f $rc.Code, $ParentEdition)',
                "le message du repli HTTP")

# (8) les métadonnées du lot
m = remplace(m, "$TrainMeta = Get-Content -LiteralPath (Join-Path $LotRlDir 'zenodo-metadata-train-v1.2.0.json') -Raw -Encoding UTF8 | ConvertFrom-Json",
                "$EditionMeta = Get-Content -LiteralPath (Join-Path $LotEditionDir 'zenodo-metadata-edition-v0.42.0.json') -Raw -Encoding UTF8 | ConvertFrom-Json",
                "les métadonnées lues du json du lot")

# (9) le flux
m = remplace(m, """if ($AFaire['train']) {
    $f = @((Join-Path $LotRlDir 'TRIADE_train_v1.2.0.zip'))
    try {
        $sortie['train'] = Publier-Flux -NomFlux 'train' -Ancien $ParentTrain `
            -BrouillonId $BrouillonTrain -Titre ([string]$TrainMeta.titre) `
            -Version ([string]$TrainMeta.version) `
            -Description ([string]$TrainMeta.description) -Chemins $f `
            -TypeRessource 'dataset'
    } catch { Ecrire "  ROUGE — $($_.Exception.Message)"; $sortie['train'] = $null }
} else { Ecrire '  (train déjà publié — sauté)' }""",
                """if ($AFaire['edition']) {
    $f = @((Join-Path $LotEditionDir 'TRIADE_soumission_v0.42.0.zip'),
           (Join-Path $LotEditionDir 'TRIADE_presentation_v0420.zip'),
           (Join-Path $LotEditionDir 'TRIADE_complet_v0.42.0.zip'))
    try {
        $sortie['edition'] = Publier-Flux -NomFlux 'edition' -Ancien $ParentEdition `
            -BrouillonId $BrouillonEdition -Titre ([string]$EditionMeta.titre) `
            -Version ([string]$EditionMeta.version) `
            -Description ([string]$EditionMeta.description) -Chemins $f `
            -TypeRessource ([string]$EditionMeta.type)
    } catch { Ecrire "  ROUGE — $($_.Exception.Message)"; $sortie['edition'] = $null }
} else { Ecrire '  (l édition v0.42.0 déjà publiée — sautée)' }""",
                "le flux (les trois packs, le type LU du json)")

# (10) la fin
m = remplace(m, "Ecrire 'FIN — VERT. Dis-le au bac : la chaîne complète suivra (DEPOTS.jsonl, livrables du coffre, OU-TROUVER, miroirs, worklog) — et l upload HuggingFace de l adapter attend SA commande propre.'",
                "Ecrire 'FIN — VERT. Dis-le au bac : la chaîne complète suivra (DEPOTS.jsonl à l entrée v0.42.0, livrables du coffre, OU-TROUVER, miroirs, worklog).'",
                "le message final")

(DST / "moteur_edition.ps1").write_text(m, encoding="utf-8-sig")
print(f"[moteur] moteur_edition.ps1 — {len(FAITS)} remplacements")

# ============================================================== LA GUI ======
g = (SRC / "gui_rl.ps1").read_text(encoding="utf-8-sig")
FAITS_G = []

def rg(t, ancien, nouveau, nom):
    global g
    g = remplace(t, ancien, nouveau, nom)

rg(g, "param(\n    [string]$LotRlDir  = (Join-Path $PSScriptRoot 'lot-rl-v121'),\n    [string]$TokenFile = (Join-Path $PSScriptRoot 'token-zenodo.txt'),\n    [string]$Journal   = (Join-Path $PSScriptRoot 'PUSHER-RL-V121-JOURNAL.log'),\n    [string]$Manifeste = (Join-Path $PSScriptRoot 'MANIFESTE-LOT-RL-V121.json')\n)",
       "param(\n    [string]$LotEditionDir = (Join-Path $PSScriptRoot 'lot-edition-v122'),\n    [string]$TokenFile = (Join-Path $PSScriptRoot 'token-zenodo.txt'),\n    [string]$Journal   = (Join-Path $PSScriptRoot 'PUSHER-EDITION-V122-JOURNAL.log'),\n    [string]$Manifeste = (Join-Path $PSScriptRoot 'MANIFESTE-LOT-EDITION-V122.json')\n)",
       "les paramètres de la GUI")
rg(g, "$Moteur = Join-Path $PSScriptRoot 'moteur_rl.ps1'",
       "$Moteur = Join-Path $PSScriptRoot 'moteur_edition.ps1'",
       "le moteur de la GUI")
rg(g, "$form.Text = 'TRIADE — Pousseur RL Zenodo (1 clic) — TRIADE-TRAIN v1.2.0 — pousseur v1.2.1'",
       "$form.Text = 'TRIADE — Pousseur ÉDITION Zenodo (1 clic) — l''édition v0.42.0 du run RL — pousseur v1.2.2'",
       "le titre de la fenêtre")
rg(g, "[void](Nouv-Etiquette 'PUBLIER TRIADE-TRAIN v1.2.0 — LE MINTING DU RUN RL-v1, LE GESTE À UN CLIC' 15 10 920 24 13.5 -Gras $BleuNuit)",
       "[void](Nouv-Etiquette 'PUBLIER L''ÉDITION v0.42.0 — LE MINTING DU MANUSCRIT (l''édition du run RL), LE GESTE À UN CLIC' 15 10 920 24 13.5 -Gras $BleuNuit)",
       "l'étiquette du titre")
rg(g, "[void](Nouv-Etiquette 'Le lot pousse : le run RL-v1 vécu — l''adapter LoRA (r16/α32, 224 tenseurs) · les évals avant 0/18 / après 16/18 au plan gelé (la cible pré-enregistrée ≥ 15/18 REMPLIE) · les journaux (240 pas, la couveuse) · le rapport · les empreintes du juge · les mots du mal.' 15 36 920 30 9.5 $GrisFonce)",
       "[void](Nouv-Etiquette 'Le lot pousse l''édition ENTIÈRE : le manuscrit noyau portant LA SOUS-SECTION 3.9 (l''évaluation avant/après 0/18 -> 16/18 à la cible gelée) · les annexes · la spécification v0.15.23 · le Livre v1.22 · les preuves · la présentation — les TROIS packs au manifeste.' 15 36 920 30 9.5 $GrisFonce)",
       "l'étiquette du contenu du lot")
rg(g, "[void](Nouv-Etiquette 'La pièce reprise-rl/etat.pt (121 Mo) DEMEURE au Drive et au /livrables — hors du pack. L''upload HuggingFace de l''adapter attend SA commande propre.' 15 67 920 18 9.5 $GrisFonce)",
       "[void](Nouv-Etiquette 'La porte est VERTE au bac : génération V1..V7 + L1..L43 zéro rouge · les 42 mutations · LA PORTE DES VALEURS 660 -> 676 zéro perdue, zéro fabriquée · le témoin RFC 3161 posé (freetsa revenu).' 15 67 920 18 9.5 $GrisFonce)",
       "l'étiquette des portes")
rg(g, "[void](Nouv-Etiquette 'La garde UTC : publication_date 2026-12-16 — le bord vit déjà ce jour UTC, le PUBLISH passe d''emblée (la garde demeure après minuit Paris).' 15 86 920 18 9.5 $GrisFonce)",
       "[void](Nouv-Etiquette 'La garde UTC : publication_date 2026-12-16 — la date de naissance de l''édition : le bord la vit déjà ou la vivra hier au pire, le PUBLISH passe d''emblée (la garde demeure après minuit Paris).' 15 86 920 18 9.5 $GrisFonce)",
       "l'étiquette de la garde UTC")
rg(g, "[void](Nouv-Etiquette 'NOUVEAU v1.2.1 : si le jeton manque, LE CLIC DEMEURE — une boîte masquée te demandera ton jeton Zenodo au clic et le posera en token-zenodo.txt à côté du moteur. Et toute raison de blocage s''affiche EN GRAND, juste au-dessus du bouton.' 15 105 920 30 9.5 $OrangeFonce)",
       "[void](Nouv-Etiquette 'Reconduit du v1.2.1 : si le jeton manque, LE CLIC DEMEURE — une boîte masquée te demandera ton jeton Zenodo au clic et le posera en token-zenodo.txt à côté du moteur. Et toute raison de blocage s''affiche EN GRAND, juste au-dessus du bouton.' 15 105 920 30 9.5 $OrangeFonce)",
       "l'étiquette du jeton au clic")
rg(g, "[void](Nouv-Etiquette 'LE LOT — deux pièces, empreintes vérifiées au manifeste au chargement :' 15 136 920 18 10 -Gras $BleuNuit)",
       "[void](Nouv-Etiquette 'LE LOT — quatre pièces (les trois packs + les métadonnées), empreintes vérifiées au manifeste au chargement :' 15 136 920 18 10 -Gras $BleuNuit)",
       "l'étiquette du lot")
rg(g, "$liste.Size = New-Object System.Drawing.Size(920, 96)",
       "$liste.Size = New-Object System.Drawing.Size(920, 148)",
       "la taille de la liste (4 pièces)")
rg(g, "[void](Nouv-Etiquette 'LA CIBLE ZENODO :' 15 256 920 18 10 -Gras $BleuNuit)",
       "[void](Nouv-Etiquette 'LA CIBLE ZENODO :' 15 308 920 18 10 -Gras $BleuNuit)",
       "l'étiquette de la cible (y=308)")
rg(g, "[void](Nouv-Etiquette 'TRIADE-TRAIN — le concept 10.5281/zenodo.24495491 (LE CONCEPT DU TRAIN, le correctif de l''Entrée 478) : v1.1.0 → v1.2.0 — TRIADE_train_v1.2.0.zip (39 579 854 o) — le parent résolu au bord (le repli : 24701223, le record v1.1.0).' 15 274 920 32 9.5 $GrisFonce)",
       "[void](Nouv-Etiquette 'L''ÉDITION DU MANUSCRIT — le concept 10.5281/zenodo.24367343 : v0.41.0 → v0.42.0 — LES TROIS PACKS v0.42.0 (soumission · présentation · complet) — le parent résolu au bord (le repli : 25045491, le record v0.41.0).' 15 326 920 32 9.5 $GrisFonce)",
       "l'étiquette du concept")
rg(g, "[void](Nouv-Etiquette 'L''édition, la participation, le kit dev, le corpus : INCHANGÉS — aucune version creuse (la doctrine). Jamais un DOI minté sans la commande explicite.' 15 307 920 18 9.5 $GrisFonce)",
       "[void](Nouv-Etiquette 'Le train, la participation, le kit dev, le corpus : INCHANGÉS — aucune version creuse (la doctrine). Jamais un DOI minté sans la commande explicite. Le resource_type honnête : publication-other (le json du lot le porte).' 15 359 920 18 9.5 $GrisFonce)",
       "l'étiquette de la doctrine")
rg(g, "$raison = Nouv-Etiquette 'VÉRIFICATION DU LOT EN COURS…' 15 328 920 36 10 -Gras $OrangeFonce",
       "$raison = Nouv-Etiquette 'VÉRIFICATION DU LOT EN COURS…' 15 380 920 36 10 -Gras $OrangeFonce",
       "la raison (y=380)")
rg(g, "$bouton.Text = 'PUBLIER TRIADE-TRAIN v1.2.0 SUR ZENODO — 1 CLIC'",
       "$bouton.Text = 'PUBLIER L''ÉDITION v0.42.0 SUR ZENODO — 1 CLIC'",
       "le texte du bouton")
rg(g, "$bouton.Location = New-Object System.Drawing.Point(15, 366)",
       "$bouton.Location = New-Object System.Drawing.Point(15, 418)",
       "la position du bouton (y=418)")
rg(g, "$reverif.Location = New-Object System.Drawing.Point(15, 416)",
       "$reverif.Location = New-Object System.Drawing.Point(15, 468)",
       "la position du re-vérifie (y=468)")
rg(g, "[void](Nouv-Etiquette 'LE JOURNAL DU MOTEUR (suivi en direct — la preuve de chaque geste) :' 15 446 920 18 10 -Gras $BleuNuit)",
       "[void](Nouv-Etiquette 'LE JOURNAL DU MOTEUR (suivi en direct — la preuve de chaque geste) :' 15 498 920 18 10 -Gras $BleuNuit)",
       "l'étiquette du journal (y=498)")
rg(g, "$rtb.Location = New-Object System.Drawing.Point(15, 464)\n$rtb.Size = New-Object System.Drawing.Size(920, 264)",
       "$rtb.Location = New-Object System.Drawing.Point(15, 516)\n$rtb.Size = New-Object System.Drawing.Size(920, 212)",
       "la zone du journal (y=516, h=212)")
rg(g, "$statut.Location = New-Object System.Drawing.Point(15, 732)",
       "$statut.Location = New-Object System.Drawing.Point(15, 732)",
       "la ligne d'état (inchangée)")
rg(g, "        $raison.Text = 'LE CLIC EST COUPÉ — moteur_rl.ps1 introuvable à côté de gui_rl.ps1 : le pack est incomplet. Retélécharge le zip du /livrables du coffre, détruis le dossier, réextrait ENTIER, puis RE-VÉRIFIE.'",
       "        $raison.Text = 'LE CLIC EST COUPÉ — moteur_edition.ps1 introuvable à côté de gui_edition.ps1 : le pack est incomplet. Retélécharge le zip du /livrables du coffre, détruis le dossier, réextrait ENTIER, puis RE-VÉRIFIE.'",
       "la raison du moteur absent")
rg(g, "        $statut.Text = 'moteur_rl.ps1 introuvable — le clic est désactivé.'",
       "        $statut.Text = 'moteur_edition.ps1 introuvable — le clic est désactivé.'",
       "le statut du moteur absent")
rg(g, "        $raison.Text = 'LOT VÉRIFIÉ 2/2 BYTE-BYTE — JETON ABSENT (token-zenodo.txt) : LE CLIC DEMEURE QUAND MÊME. La fenêtre te demandera ton jeton Zenodo dans une boîte masquée, le posera à côté du moteur, puis le geste partira.'",
       "        $raison.Text = 'LOT VÉRIFIÉ 4/4 BYTE-BYTE — JETON ABSENT (token-zenodo.txt) : LE CLIC DEMEURE QUAND MÊME. La fenêtre te demandera ton jeton Zenodo dans une boîte masquée, le posera à côté du moteur, puis le geste partira.'",
       "la raison du jeton absent (4/4)")
rg(g, "    $raison.Text = 'PRÊT — lot vérifié 2/2 byte-byte, jeton posé : UN CLIC fait le geste (idempotent : brouillon repris, publié sauté).'",
       "    $raison.Text = 'PRÊT — lot vérifié 4/4 byte-byte, jeton posé : UN CLIC fait le geste (idempotent : brouillon repris, publié sauté).'",
       "la raison du prêt (4/4)")
rg(g, "        $statut.Text = 'Lot vérifié 2/2 byte-byte. Le jeton manque — le clic te le demandera (ou pose token-zenodo.txt à côté du moteur, puis RE-VÉRIFIE).'",
       "        $statut.Text = 'Lot vérifié 4/4 byte-byte. Le jeton manque — le clic te le demandera (ou pose token-zenodo.txt à côté du moteur, puis RE-VÉRIFIE).'",
       "le statut du jeton absent")
rg(g, "        $it = New-Object System.Windows.Forms.ListViewItem('MANIFESTE-LOT-RL-V121.json — MANQUANT OU ILLISIBLE (pack incomplet)')",
       "        $it = New-Object System.Windows.Forms.ListViewItem('MANIFESTE-LOT-EDITION-V122.json — MANQUANT OU ILLISIBLE (pack incomplet)')",
       "l'item du manifeste absent")
rg(g, "        $script:EcartsNoms += 'MANIFESTE-LOT-RL-V121.json (manquant)'",
       "        $script:EcartsNoms += 'MANIFESTE-LOT-EDITION-V122.json (manquant)'",
       "l'écart du manifeste absent")
rg(g, "        $LesLots = @(\n            @{ lot = 'lot-rl-v121'; dir = $LotRlDir }\n        )",
       "        $LesLots = @(\n            @{ lot = 'lot-edition-v122'; dir = $LotEditionDir }\n        )",
       "les lots de la GUI")
rg(g, "    $statut.Text = 'EN COURS — newversion, fichiers, métadonnées, PUBLISH, vérification md5… (l''envoi du zip de 40 Mo est le plus long à charger)'",
       "    $statut.Text = 'EN COURS — newversion, les trois fichiers, métadonnées, PUBLISH, vérification md5… (l''envoi du COMPLET de 170 Mo est le plus long — quelques minutes selon ta liaison)'",
       "le statut en cours (le complet 170 Mo)")
rg(g, "    $a = \"-NoProfile -ExecutionPolicy Bypass -File \"\"$Moteur\"\" -LotRlDir \"\"$LotRlDir\"\" -TokenFile \"\"$TokenFile\"\" -Journal \"\"$Journal\"\"\"",
       "    $a = \"-NoProfile -ExecutionPolicy Bypass -File \"\"$Moteur\"\" -LotEditionDir \"\"$LotEditionDir\"\" -TokenFile \"\"$TokenFile\"\" -Journal \"\"$Journal\"\"\"",
       "la ligne de commande du moteur")
rg(g, "            if ($l -like 'RESULTAT|train|*') {",
       "            if ($l -like 'RESULTAT|edition|*') {",
       "le verdict RESULTAT")
rg(g, "            if ($l -like 'DEJA|train|*') { $vtr = 'DÉJÀ PUBLIÉE (sauté)' }",
       "            if ($l -like 'DEJA|edition|*') { $vtr = 'DÉJÀ PUBLIÉE (sautée)' }",
       "le verdict DEJA")
rg(g, "    $msg = \"TRIADE-TRAIN v1.2.0 : $vtr`r`n`r`n\" +\n        'Le DOI de version résout chez doi.org sous quelques minutes.' + \"`r`n\" +\n        'DIS-LE AU BAC : la chaîne complète suivra (DEPOTS.jsonl, livrables du coffre, OU-TROUVER, miroirs, worklog)' + \"`r`n\" +\n        '— et l upload HuggingFace de l adapter attend SA commande propre.'",
       "    $msg = \"L'ÉDITION v0.42.0 : $vtr`r`n`r`n\" +\n        'Le DOI de version résout chez doi.org sous quelques minutes.' + \"`r`n\" +\n        'DIS-LE AU BAC : la chaîne complète suivra (DEPOTS.jsonl à l entrée v0.42.0, livrables du coffre,' + \"`r`n\" +\n        'OU-TROUVER, miroirs, worklog).'",
       "le message final")
rg(g, "        $msg = \"TRIADE-TRAIN v1.2.0 : le moteur s'est arrêté AVANT le bord (code 2 : lot ou jeton refusé).\" + \"`r`n`r`n\" +",
       "        $msg = \"L'ÉDITION v0.42.0 : le moteur s'est arrêté AVANT le bord (code 2 : lot ou jeton refusé).\" + \"`r`n`r`n\" +",
       "le message du code 2")
rg(g, "[void][System.Windows.Forms.MessageBox]::Show($form, $msg, 'TRIADE — publication Zenodo (le minting RL-v1)', 'OK', 'Information')",
       "[void][System.Windows.Forms.MessageBox]::Show($form, $msg, 'TRIADE — publication Zenodo (le minting de l édition v0.42.0)', 'OK', 'Information')",
       "la boîte finale")
rg(g, "    $bouton.Text = 'REPRENDRE / RELANCER (idempotent)'",
       "    $bouton.Text = 'REPRENDRE / RELANCER (idempotent)'",
       "le bouton de reprise (inchangé)")

(DST / "gui_edition.ps1").write_text(g, encoding="utf-8-sig")
print(f"[gui] gui_edition.ps1 — {len(FAITS) - sum(1 for f in FAITS if '(y=' in f or 'inchangée' in f or 'inchangé' in f)} remplacements effectifs")

# =============================================================== LE BAT =====
b = (SRC / "PUSHER-RL-V121.bat").read_text(encoding="utf-8-sig")
b = b.replace("PUSHER-RL-V121", "PUSHER-EDITION-V122").replace("PUSHER RL", "PUSHER ÉDITION")
b = b.replace("le minting du run RL-v1", "le minting de l'édition v0.42.0")
b = b.replace("pousse TRIADE-TRAIN v1.2.0 (le concept 10.5281/zenodo.24495491)",
              "pousse L'ÉDITION v0.42.0 (le concept 10.5281/zenodo.24367343)")
b = b.replace("v1.2.1 : le bouton n'est plus jamais coupe pour un jeton absent - la fenetre",
              "v1.2.2 : le portage du pousseur v1.2.1 corrige - la fenetre")
b = b.replace("gui_rl.ps1", "gui_edition.ps1")
b = b.replace("moteur_rl.ps1", "moteur_edition.ps1")
(DST / "PUSHER-EDITION-V122.bat").write_text(b, encoding="utf-8-sig")
print("[bat] PUSHER-EDITION-V122.bat")

print(f"\n[total] {len(FAITS)} remplacements ancrés — le pousseur v1.2.2 porté : {DST}")
