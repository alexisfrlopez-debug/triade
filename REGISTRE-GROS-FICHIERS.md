# LE REGISTRE DES GROS FICHIERS — TRIADE

*(le registre des fichiers volumineux du projet — où ils vivent, leur taille, leur date ; né à l'Entrée 551 le 06/12/2026 à la commande du maître « éventuellement un fichier de registre pour les gros fichiers du projet » ; LE SEUIL : ≥ 100 000 octets au coffre Drive ; les tailles sont les octets bruts du quota Drive (quotaBytesUsed), les dates en UTC ; le dépôt GitHub est LA source — le coffre Drive en est le relais)*

## LES RÈGLES DE LECTURE (les trois notes d'antan, toujours vives)

- **La NOTE 263** : les fichiers à exe du coffre sont CACHÉS aux comptes non propriétaires (la quarantaine malware de Drive) — le relais OAuth du coffre `Tokens/` est la vue de référence ; JAMAIS conclure à une absence depuis le seul listing du compte de service.
- **La NOTE 267** : un listing de dossier peut RETARDER (~15 min parfois) — on CROISE les canaux (listing, recherche par nom, lecture directe) AVANT de conclure à une absence.
- **La NOTE 268** : une étiquette « tronquée » dans un texte ne se lit JAMAIS à l'œil (l'affichage avale « [m » suivi d'une lettre) — dump od ou comptage d'octets.

## 1. LES TRÈS GROS DU COFFRE (≥ 10 Mo)

| fichier | taille | emplacement | modifié (UTC) | note |
| --- | --- | --- | --- | --- |
| TRIADE_complet_v0.42.0.zip | 169 683 026 o (~162 Mo) | /livrables | 2026-12-16 | L'ÉDITION COURANTE — l'édition du run RL v0.42.0 [mintée au DOI 10.5281/zenodo.25308659 le 17/12 à la nuit au CLIC DU MAÎTRE sur le pousseur 1-clic ; PORTÉE AU DÉPÔT EN DEUX PARTIES (depot-zenodo-v0420/ — commit 1c8fa81 : part1 + part2 84 841 513 o chacune, le cat rend l'octet pour octet le md5 f4ffd7c4… ; la réparation 8f2ef83 : le ménage de l'automate rétabli à la fusion -s ours) ; 5 325 entrées ; le set v0.41.0 DEMEURE au /livrables — la corbeille à la commande du maître] |
| PUSHER-EDITION-WINDOWS-V122.zip | 170 934 898 o (~163 Mo) | /livrables | 2026-12-16 | LE POUSSEUR 1-CLIC du minting v0.42.0 (le moteur + la fenêtre + le lot entier — md5 7993c40e…, sha256 10b2342f… ; éprouvé au bac en dry-run 4/4 byte-byte, LE CLIC DU MAÎTRE vécut la nuit du 16 au 17/12 : le record 25308659, LE DOI 10.5281/zenodo.25308659) |
| cudart-prebati.tar.gz | 594 378 579 o (~567 Mo) | /livrables | 2026-12-01 | le CUDA runtime prébâti — l'ère GPU des notebooks W31/W32 (l'upload au Colab sans le pip) |
| triade-history-20261202.bundle | 471 434 848 o (~450 Mo) | TRIADE-sauvegarde-git/ | 2026-12-02 | LE BUNDLE GIT DU MIROIR — la tête à l'Entrée 502 (commit d71d82bb…) ; la régénération en dette outillée (l'Entrée 551 : la plage 502→551 pèse ~443 Mo, hors plafond du relais de session) |
| llama-bin-prebati.tar.gz | 229 221 738 o (~219 Mo) | /livrables | 2026-12-01 | les binaires llama.cpp prébâtis — le serving local des campagnes W31/W32 |
| TRIADE_complet_v0.41.0.zip | 117 934 241 o (~113 Mo) | /livrables | 2026-12-10 | l'édition N=2 v0.41.0 — L'HISTOIRE (supersédée par la v0.42.0 du 17/12 au DOI 10.5281/zenodo.25308659 ; la corbeille du set à la commande du maître) [PORTÉ AU DÉPÔT EN DEUX PARTIES le 10/12 (division/ — le complet 112,47 Mio excédait le plafond GitHub des 100 Mo, le premier de l'histoire ; part1 + part2 → cat → l'octet pour octet le md5 original f66430e1… ; LA RECOUPE CROISÉE INDÉPENDANTE S02 du 10/12 : dépôt ↔ coffre octet pour octet, le kit 1-clic exit 0 VERT) ; identique au dépôt depot-zenodo-v0410/ ; mintée au DOI 10.5281/zenodo.25045491 ; le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ; 4 977 entrées] |
| TRIADE_complet_v0.40.1.zip | 103 797 090 o (~99 Mo) | livrables_supersedes_20261210b | 2026-12-10 | la corrective v0.40.1 — l'histoire supersédée [mintée au DOI 10.5281/zenodo.25039970 ; le set v0.40.0 au lot livrables_supersedes_20261210] |
| TRIADE_participer_v1.4.0.zip | 86 419 363 o (~82 Mo) | /livrables | 2026-12-05 | le pack de participation v1.4.0 [identique au dépôt atelier-participation-v140/] |

## 2. LE COFFRE PAR EMPLACEMENT (100 Ko → 10 Mo)

### La racine du coffre (les registres et pièces courantes)

| fichier | taille | modifié (UTC) | note |
| --- | --- | --- | --- |
| TRIADE-corpus-v24-deuxregles-20261219.zip | 211 312 o | 2026-12-19 | LE ZIP DE PREUVES DU CORPUS v2.4 (l'Entrée 615 — les deux familles de contrats regle-arbitrage/regle-niveau, la voie fine-tuning des deux règles) [id 1DN863…, recoupe md5 VERT] |
| worklog.md | 2 112 821 o (état 550) → porté aux états 551-552 | 2026-12-06 | LA SOURCE DE VÉRITÉ du journal [id Drive 1xzimZP6yGHNZZfMiv5ThNI7rqEkld4V9] |
| OU-TROUVER-LES-LIVRABLES.md | 360 281 o (état 550) → porté aux états 551-552 | 2026-12-06 | la carte des livrables [id 14IQhq7V1qlDn4uEiryQwjGKDopmRawW4] |
| REPRISE_PROJET.md | 224 007 o (état 549) → porté aux blocs 550-552 | 2026-12-06 | le fichier de reprise [id 1unlmueFuYkWMN8o5adQkTW7Fe4oYgEqY] |
| TRIADE-corpus-v22-v23-20261206.zip | 500 509 o | 2026-12-06 | le corpus arbitré v2.2 + réparé v2.3 au coffre |
| TRIADE-continuite-multiprofils-0.9.0-20261105T115943Z.bin | 779 272 o | 2026-11-05 | le coffre de continuité multiprofils |
| TRIADE_manuscrit_v0.37.0.pdf | 314 644 o (DEUX copies à la racine) | 2026-12-04 | l'édition v0.37.0 au format pièce |
| TRIADE_kit_ceremonie_ere_v200.zip | 163 958 o | 2026-12-05 | le kit de cérémonie d'ère v2.0.0 (l'ère VAES512) |
| TRIADE_kit_ceremonie_ere_ed25519_v110.zip | 153 938 o | 2026-12-06 | LE KIT DE RE-SIGNATURE v110 (l'Entrée 552) : la liste régénérée 4322ffca… + l'exe RESIGNER-1CLIC + la garde de lignée — la clé d'ère de la 550 ressert |

### Le /livrables (les kits et pièces au maître)

| fichier | taille | modifié (UTC) | note |
| --- | --- | --- | --- |
| Protocole_TRIADE_v0.15.24_Specification.pdf | 1 014 340 o | 2026-12-19 | LA SPÉCIFICATION v0.15.24 (l'Entrée 615 — l'annexe B étendue à D310, la matière de la v0.43.0) [id 1Pzve1…] |
| Livre_du_Coffre_TRIADE_CF1-CF3_v1.23.pdf | 849 760 o | 2026-12-19 | LE LIVRE DU COFFRE v1.23 (l'Entrée 615 — la référence portée à v0.15.24) [id 1quC_o…] |
| PUSHER-PARTICIPATION-WINDOWS-V124.zip | 211 798 173 o | 2026-12-19 | LE POUSSEUR 1-CLIC DU MINTING PARTICIPATION v1.5.0 (l'Entrée 613 — livré au jeton relais, recoupé VERT md5 73c95d8f…) : le pack du lot y vit ENTIER (TRIADE_participer_v1.5.0.zip 211 720 482 o, md5 f354f612… — aussi au dépôt en ses trois parties à depot-participation-v15/) ; **LE CLIC VÉCU VERT LE 19/12 — DOI 10.5281/zenodo.25418383** (l'Entrée 614 : la lecture anonyme du bac recoupe le md5 du bord == le lot) |
| TRIADE_participer_v1.5.0.zip (dans le pousseur) | 211 720 482 o | 2026-12-19 | LE PACK DE PARTICIPATION v1.5.0 (l'Entrée 613) : les cinq kits courants + la réplication v1.0.1 + le complément v0420 + l'INDEX-DOI aux DOI courants — vit ENTIER dans le zip du pousseur, EN TROIS PARTIES au dépôt, et À ZENODO AU MINT VÉCU [DOI 10.5281/zenodo.25418383, record 25418383 — l'Entrée 614] |
| TRIADE_complet_v0.42.0.zip.part1 | 84 841 513 o | 2026-12-16 | LA PREMIÈRE MOITIÉ du complet v0.42.0 (LA DIVISION du 16/12 par l'automate — md5 a1262e87a20c1f67e57e171015460e82 ; le miroir de transport du dépôt depot-zenodo-v0420/, JAMAIS une nouvelle édition ; identique au dépôt)
| TRIADE_complet_v0.42.0.zip.part2 | 84 841 513 o | 2026-12-16 | LA SECONDE MOITIÉ du complet v0.42.0 (md5 307be765a99213528431a961d762909b ; le cat part1 part2 rend l'octet pour octet l'original md5 f4ffd7c4e864360fb77fdcfe910b9e06 — recoupé au bord)
| TRIADE_presentation_v0420.zip | 2 420 067 o | 2026-12-16 | le pack de présentation v0.42.0 (L'ÉDITION DU RUN RL) [minté au DOI 10.5281/zenodo.25308659]
| Protocole_TRIADE_v0.15.23_Specification.pdf | 1 010 574 o | 2026-12-16 | la spécification v0.15.23 (l'annexe B étendue à D306 — l'édition du run RL)
| Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf | 847 939 o | 2026-12-16 | le Livre du Coffre CF1-CF3 v1.22 (la référence portée à v0.15.23)
| TRIADE_manuscrit_noyau_v0.42.0.pdf | 241 394 o | 2026-12-16 | le manuscrit noyau v0.42.0 (la sous-section 3.9 : l'évaluation avant/après du run RL ; MIS À JOUR EN PLACE au geste du pousseur — le sha change, le fond demeure)
| TRIADE_annexes_v0.42.0.pdf | 183 496 o | 2026-12-16 | les annexes v0.42.0 (l'entrée changelog v0.42.0 append-only)
| TRIADE_preuves_et_calculs_v0.42.0.pdf | 183 370 o | 2026-12-16 | les preuves et calculs v0.42.0 (l'écart du run RL depuis v0.41.0 — lu du pack du train v1.2.0)
| TRIADE_presentation_v0420.pdf | 79 618 o | 2026-12-16 | la présentation v0420 (le run avant/après, l'édition, la matière des travaux, le socle, ce qui reste au maître)
| TRIADE_complet_v0.41.0.zip.part1 | 58 967 121 o | 2026-12-10 | LA PREMIÈRE MOITIÉ du complet v0.41.0 (LA DIVISION du 10/12, S03 à la commande du maître — md5 d897bd8f9ea5fc55f99f372a6eefbb26 ; le miroir de transport du dépôt depot-zenodo-v0410/, JAMAIS une nouvelle édition ; recoupe indépendante S02 : identique au dépôt octet pour octet) |
| TRIADE_complet_v0.41.0.zip.part2 | 58 967 120 o | 2026-12-10 | LA SECONDE MOITIÉ du complet v0.41.0 (md5 dcc80c76907553815399ffb86e2debdd ; le cat part1 part2 rend l'octet pour octet l'original md5 f66430e110fa3875f082a3f15ed7e661 — recoupé S02 aux deux bords) |
| TRIADE_presentation_v0410.zip | 2 387 781 o | 2026-12-10 | le pack de présentation v0.41.0 (L'ÉDITION N=2) [minté au DOI 10.5281/zenodo.25045491] |
| Protocole_TRIADE_v0.15.22_Specification.pdf | 1 007 613 o | 2026-12-10 | la spécification v0.15.22 (l'annexe B étendue à D288 — l'édition N=2) |
| Livre_du_Coffre_TRIADE_CF1-CF3_v1.21.pdf | 843 038 o | 2026-12-10 | le Livre du Coffre CF1-CF3 v1.21 (la référence portée à v0.15.22) |
| TRIADE_manuscrit_v0.33.0.pdf | 297 160 o | 2026-11-26 | l'édition v0.33.0 au format pièce |
| TRIADE_manuscrit_noyau_v0.41.0.pdf | 236 252 o | 2026-12-10 | le manuscrit noyau v0.41.0 (le corps INCHANGÉ de la v0.40.1 — l'épreuve mot à mot) |
| TRIADE_annexes_v0.41.0.pdf | 180 331 o | 2026-12-10 | les annexes v0.41.0 (l'entrée changelog N=2 append-only) |
| TRIADE_preuves_et_calculs_v0.41.0.pdf | 161 645 o | 2026-12-10 | les preuves et calculs v0.41.0 (l'écart N=2 depuis v0.40.1) |
| TRIADE_kit_geste1_machine_0clic_v100.zip | 210 011 o | 2026-12-06 | LE KIT DU GESTE MACHINE 0 CLIC (l'Entrée 552) : GESTE1-0CLIC.exe + le moteur autonome — les dix paires puis la composition, la chaîne se bâtit seule |
| TRIADE_kit_replication_v1.0.1.zip | 483 883 o | 2026-12-04 | le kit de réplication v1.0.1 (la version corrigée du v1.0.0) |
| TRIADE_kit_replication_N2.zip | 466 651 o | 2026-12-05 | le kit du réplicateur N=2 [195 entrées] |
| TRIADE_train_v1.1.0.zip | 343 598 o | 2026-12-01 | le pack d'entraînement v1.1.0 |
| TRIADE_kit_developpement_v1.4.5.zip | 294 138 o | 2026-12-18 | le kit développeur v1.4.5 MINTÉ au DOI 10.5281/zenodo.25384542 (l'Entrée 611 — le clic du maître sur le pousseur v1.2.3) : à la racine [id 1VEgA3A…] ET au /livrables [id 1tL1El7…], recoupé byte-byte au bac [md5 f10865a4…] ; les v1.4.4/v1.4.3/v1.4.2 à la racine demeurent non mintées (la doctrine : aucune version creuse) |
| TRIADE_kit_developpement_v1.4.1.zip | 270 042 o | 2026-12-03 | le kit développeur v1.4.1 |
| *(sous le seuil mais pièces de l'édition v0.42.0 : la soumission 429 122 o · le LISEZMOI 6 588 o · le RAPPORT-VERIFICATION 18 849 o · l'empreinte 930 o · le kit de division [reconstruire_complet.py 831 o · REASSEMBLER-1CLIC.bat 365 o · .sh 293 o · MANIFESTE-DIVISION 1 218 o] ; les six pièces sha256 6/6 VERT au manifeste, les packs + parties + pousseur md5 6/6 VERT au bord — la recoupe du bac au geste de la chaîne)* | | | |
| *(sous le seuil mais pièces de l'édition v0.41.0 : la soumission 419 887 o · le LISEZMOI 5 744 o · le RAPPORT-VERIFICATION 17 588 o · l'empreinte 901 o · le LISEZMOI-DIVISION-v0410 3 476 o (la coupe et le remontage — la recoupe S02 : identique au dépôt md5 602cf9d4…) ; les v0.40.1 supersédés au lot livrables_supersedes_20261210b)* | | | |

### Le miroir TRIADE-sauvegarde-git/

| fichier | taille | modifié (UTC) | note |
| --- | --- | --- | --- |
| triade-history-20261202.bundle | 471 434 848 o | 2026-12-02 | voir § 1 — LA RESTAURATION : `git clone triade-history-20261202.bundle` |
| OU-TROUVER-LES-LIVRABLES.md | 324 916 o (l'état du 02/12) → RÉGÉNÉRÉ à l'état 551 | 2026-12-02 | la copie miroir de la carte |
| DEPOTS.jsonl | 2 120 o (l'état du 02/12) → RÉGÉNÉRÉ | 2026-12-02 | la copie miroir du registre des dépôts |
| CIBLES.md | 13 948 o | 2026-12-05 | la copie miroir (à jour) |

### L'/archive (les notables ≥ 100 Ko — l'histoire conservée)

| fichier | taille | modifié (UTC) |
| --- | --- | --- |
| TRIADE_complet_v0.23.4.zip (DEUX copies) | 8 565 449 o | 2026-11-24 |
| TRIADE_presentation_v0.23.3.zip | 2 223 923 o | 2026-11-24 |
| worklog.md (l'archivé) | 2 109 312 o | 2026-12-06 |
| TRIADE_complet_v0.14.0.zip | 1 956 602 o | 2026-11-11 |
| TRIADE_complet_v0.13.0.zip | 1 912 851 o | 2026-11-11 |
| TRIADE_complet_v0.12.0.zip | 1 835 598 o | 2026-11-11 |
| TRIADE_complet_v0.11.0.zip | 1 824 926 o | 2026-11-11 |
| TRIADE_complet_v0.10.0.zip | 1 763 089 o | 2026-11-11 |
| TRIADE_soumission_v0.23.3.zip | 300 682 o | 2026-11-24 |
| Protocole_TRIADE_v0.5.0_Specification.pdf | 288 629 o | 2026-10-27 |
| TRIADE_soumission_v0.14.0.zip | 177 335 o | 2026-11-11 |
| TRIADE_soumission_v0.13.0.zip | 170 028 o | 2026-11-11 |
| TRIADE_soumission_v0.12.0.zip | 149 323 o | 2026-11-11 |
| TRIADE_soumission_v0.11.0.zip | 133 824 o | 2026-11-11 |
| TRIADE_soumission_v0.10.0.zip | 121 630 o | 2026-11-11 |

*(les /archive/test [la cérémonie Ed25519 : le kit 40 530 o, les preuves 8 796 o] et /replication [les cinq pièces de la réplique N=2, toutes < 20 Ko] demeurent SOUS le seuil — leurs pièces sont citées à l'OU-TROUVER)*

## 3. LE DÉPÔT GITHUB — alexisfrlopez-debug/triade (PUBLIC, D220)

**12 863 fichiers** à la tête 8f2ef83 (l'état du 16/12 au soir — la division du complet v0.42.0 y vécut [commit 1c8fa81], LA RÉPARATION du ménage de l'automate suit [8f2ef83 : l'arbre entier rétabli, 78 A + 11 M, zéro suppression] ; les parties v0.41.0 recoupées OCTET POUR OCTET par S02 le 10/12, le kit 1-clic exit 0 VERT ; les parties v0.42.0 par l'automate le 16/12 — le remontage == la source). Les plus gros (les packs Zenodo au dépôt dominent) :

| fichier au dépôt | taille |
| --- | --- |
| depot-zenodo-v0401/TRIADE_complet_v0.40.1.zip | 103 797 090 o |
| depot-zenodo-v0400/TRIADE_complet_v0.40.0.zip | 93 101 326 o |
| depot-zenodo-v0420/TRIADE_complet_v0.42.0.zip.part1 | 84 841 513 o |
| depot-zenodo-v0420/TRIADE_complet_v0.42.0.zip.part2 | 84 841 513 o |
| atelier-participation-v140/TRIADE_participer_v1.4.0.zip | 86 419 363 o |
| depot-zenodo-v0390/TRIADE_complet_v0.39.0.zip | 83 524 451 o |
| depot-zenodo-v0380/TRIADE_complet_v0.38.0.zip | 74 340 980 o |
| depot-zenodo-v0370/TRIADE_complet_v0.37.0.zip | 70 095 544 o |
| depot-zenodo-v0360/TRIADE_complet_v0.36.0.zip | 65 462 551 o |
| depot-zenodo-v0410/TRIADE_complet_v0.41.0.zip.part1 | 58 967 121 o |
| depot-zenodo-v0410/TRIADE_complet_v0.41.0.zip.part2 | 58 967 120 o |
| depot-zenodo-v0350/TRIADE_complet_v0.35.0.zip | 62 261 991 o |
| depot-zenodo-v0340/TRIADE_participer_v1.3.0.zip | 56 723 890 o |
| depot-zenodo-v0340/TRIADE_complet_v0.34.0.zip | 52 830 338 o |
| depot-zenodo-v0331/TRIADE_complet_v0.33.1.zip | 43 951 257 o |

## 4. ZENODO — LES DÉPÔTS PUBLIÉS (le 17/12/2026 à la nuit : L'ÉDITION v0.42.0 MINTÉE AU CLIC DU MAÎTRE sur le pousseur 1-clic ; le registre consigné de DEPOTS.jsonl demeure la source)

**LE MINTING v0.42.0 VÉCU la nuit du 16 au 17/12 AU CLIC DU MAÎTRE** sur PUSHER-EDITION-WINDOWS-V122.zip (le pousseur 1-clic v1.2.2, la commande du maître « prépare le pousseur 1 clic pour le minting de la v0.42.0 ») [le concept 24367343 MUEt au bord (HTTP 500) → LE REPLI DU REGISTRE : le parent 25045491 = v0.41.0 ; le premier run ROUGE — l'upload du complet mort HTTP 0 × 5, la connexion sous-jacente fermée — PUIS LE SECOND VERT AU MOTEUR IDEMPOTENT : le brouillon 25308659 repris, PUBLISH, **LE DOI 10.5281/zenodo.25308659**, LA VÉRIFICATION : les md5 du bord == le lot pièce à pièce ; doi.org résolu au bac] ; LE TRAIN v1.2.0 minté la veille au même poste [10.5281/zenodo.25292918, le concept TRAIN 24495491 vit v1.2.0 — l'adapter LoRA uploadé à HuggingFace le même soir] ; le concept édition À **v0.42.0** la dernière publiée. L'état ci-dessous demeure le registre CONSIGNÉ (DEPOTS.jsonl), vérifié au bord à chaque minting.

| version | DOI | date | note |
| --- | --- | --- | --- |
| v0.42.0 | 10.5281/zenodo.25308659 | 2026-12-16 | l'édition du run RL (l'avant/après 0/18 -> 16/18 à 4 278,5 tok portée à la sous-section 3.9 ; la spec v0.15.23, le Livre v1.22, la porte des valeurs 660 -> 676) — LE CLIC DU MAÎTRE au pousseur 1-clic v1.2.2 (le rang recelé au geste de la chaîne : la section vivait à l'ère v0.40.1, les rangs v0.41.0 et train v1.2.0 manquaient — l'écart nommé, soldé) — concept 10.5281/zenodo.24367343 |
| train v1.2.0 | 10.5281/zenodo.25292918 | 2026-12-16 | le pack du run RL v1 (l'adapter LoRA r16/α32 + les évals avant/après au plan gelé) — le clic du maître au pousseur v121, l'adapter uploadé à HF — concept 10.5281/zenodo.24495491 |
| v0.41.0 | 10.5281/zenodo.25045491 | 2026-12-10 | l'édition N=2 (la déclaration N=2 et le κ aux registres, les deux résidus corrigés, la spec v0.15.22, le Livre v1.21) — concept 10.5281/zenodo.24367343 |
| v0.40.1 | 10.5281/zenodo.25039970 | 2026-12-10 | l'édition corrective de la vague 36 (les six résidus de l'évaluation) + la classe C43 — le DOI réservé au geste (la commande du maître) — concept 10.5281/zenodo.24367343 |
| v0.40.0 | 10.5281/zenodo.24875436 | 2026-12-06 | l'édition de la requalification (D278) — concept 10.5281/zenodo.24367343 |
| participation v1.4.0 | 10.5281/zenodo.24871564 | 2026-12-06 | le prompt 7 + l'INDEX-DOI porté aux versions courantes |
| v0.39.0 | 10.5281/zenodo.24867638 | 2026-12-06 | la frontière publiée (la voie 3, la courbe du mur à quatre tailles) |
| v0.38.0 | 10.5281/zenodo.24865992 | 2026-12-05 | la vague 34 + les jetons RFC 3161 |
| kit dev v1.4.1 | 10.5281/zenodo.24803703 | 2026-12-04 | la batterie au témoin inéliminable (W31) — concept 24457514 |
| v0.37.0 | 10.5281/zenodo.24810408 | 2026-12-04 | la reprise (les packs d'antan périrent au bac) |
| v0.36.0 | 10.5281/zenodo.24741962 | 2026-12-02 | la vague 31 close |
| v0.35.0 | 10.5281/zenodo.24701234 | 2026-12-01 | la vague 30 close ; participation v1.3.0 = 24701284 |
| v0.34.0 | 10.5281/zenodo.24694311 | 2026-12-01 | train v1.1.0 = 24701223 ; supersédée le même jour |
| v0.31.0 | 10.5281/zenodo.24545339 | 2026-11-26 | les vagues 20-26 ; participation v1.2.0 = 24545356 |
| v0.26.0 | 10.5281/zenodo.24499428 | 2026-11-24 | kit v1.3.0 = 24499840, participation v1.1.0 = 24499847 |
| v0.25.0 | 10.5281/zenodo.24497211 | 2026-11-24 | la vague 18 |
| v0.23.3 | 10.5281/zenodo.24450872 | 2026-11-23 | la release de la vague 15 |
| v0.23.2 | 10.5281/zenodo.24442951 | 2026-11-22 | la corrective |
| v0.23.1 | 10.5281/zenodo.24442241 | 2026-11-22 | — |
| v0.23.0 | 10.5281/zenodo.24438614 | 2026-11-22 | la vague 13 |
| v0.22.1 | 10.5281/zenodo.24420007 | 2026-11-21 | — |
| v0.22.0 | 10.5281/zenodo.24407701 | 2026-11-20 | la vague 11 |
| v0.21.0 | 10.5281/zenodo.24397623 | 2026-11-20 | la vague 10 |
| v0.19.5 | 10.5281/zenodo.24382460 | 2026-11-20 | la clôture de la vague 7 |
| v0.19.4 | 10.5281/zenodo.24379173 | 2026-11-19 | — |
| v0.19.0 | 10.5281/zenodo.24367344 | 2026-11-19 | la première du concept édition |
| kit dev v1.0.0 | 10.5281/zenodo.24457515 | 2026-11-23 | concept 24457514 |
| corpus v1 | 10.5281/zenodo.24457525 | 2026-11-23 | concept 24457524 ; le corpus v2 au record 24463681 ; v2.1 au record 24479882 |

## 5. HUGGINGFACE — LES MODÈLES (recoupé VIVANT le 10/12/2026 au matin par S03 — l'API anonyme, l'outil inventaire_mintings.py au bac ; la recoupe d'antan du 06/12 à la mi-journée)

| dépôt | état | fichiers | téléchargements | dernière modif |
| --- | --- | --- | --- | --- |
| aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1 | public, non gated | 7 | 807 | 2026-11-29 |
| aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-RLVR-v2 | public, non gated | 4 [adapter-rlvr-v2-lora.gguf · manifeste-piece-lora-v2.json · README · .gitattributes] | 89 | 2026-11-30 |

## 6. LE MIROIR GIT DU COFFRE — LA RESTAURATION

- **Le plein** : `git clone triade-history-20261202.bundle` — restaure le dépôt ENTIER à l'état de l'Entrée 502 (journal, worklog, jalons, livrables — 471,4 Mo).
- **L'écart nommé (l'Entrée 551)** : le bundle demeure à la tête du 02/12 alors que le dépôt GitHub avança jusqu'à l'état 551 [la plage 502 → 551 : 1 407 fichiers neufs, ~443 Mo — les packs v0.39.0/v0.40.0/participer v1.4.0 dominent] ; la régénération du plein EXCÈDE le plafond d'upload du relais de la présente session (~8 Mo par geste) — ELLE ATTEND LE RELAIS COMPLET [le bac du maître, scripts/drive_sync.py]. **En attendant : le dépôt GitHub public est la source vivante** ; les fichiers de reprise du miroir (l'OU-TROUVER, DEPOTS.jsonl, les fichiers neufs) sont portés à la main.
- **La dette inscrite au chantier** : CHANTIERS-EN-COURS.md au CHANTIER 6.
