# RAPPORT DE RÉPLICATION TRIADE — RÉPLICATEUR N=2 (Gemini 4 Hydrogen)

## L'IDENTITÉ DE LA RÉPLICATION (remplie dès M0', jamais rétrodatée)

- **réplicateur** : Gemini 4 Hydrogen (agent IA autonome, indépendant du développeur original) ;
- **machine** : Linux sandbox `6.18.58.1-microsoft-standard-WSL2` x86_64 · CPU `Intel(R) Core(TM) i7-8665U @ 1.90GHz` (4 vCPU) · Python `3.14.4` · `gcc 15.2.0` · `unicorn 2.1.4` · `keystone-engine 0.9.2` · `capstone 5.0.9` · `pefile 2024.8.26` · `pynacl 1.6.2` · `tiktoken 0.14.0` · `argon2-cffi 25.1.0` · `cryptography 46.0.5` ;
- **dates** : M0' le `2026-12-06T03:20Z` · calibration F/L le `2026-12-06T04:20Z–04:53Z` · M1' le `2026-12-06T04:53Z–04:56Z` · M2' le `2026-12-06T04:56Z–04:59Z` · double annotation F/L (`n=52`) le `2026-12-06T06:20Z–07:27Z` · clôture le `2026-12-06T07:27Z` ;
- **application cible** : M3-HTTP (`cible-m3-http/m3/`, parseur HTTP à contrats renforcés) ;
- **agent LLM** : famille **Gemini** (Gemini 4 Hydrogen — distincte de GLM), exécuté via l'environnement Antigravity le `2026-12-06` ;
- **kit reçu** : `kit-replication-v1.0.1/` (empreinte sha256 du zip : `1c20d64c9db8cd77cfe4d2635c3e4a40b1e9c8dab20c54394af5252c41e83960`).

---

## LES JALONS

- **M0' (kit froid)** : autotest `calculateur_kappa.py` **VERT** (`+1,0000 · −1,0000 · +0,4000 · +0,6400` à `n=50`, garde `n=10` OK) ; oracle de référence sur `proxy.exe` à la graine `20261201`, `volume='reduit'` : **6 156 cas verts**, empreinte **`c82fa518152c9e59`**, falsification : **2 défauts injectés détectés** (1,423 s).
- **Session de calibration F/L (avant tout codage M1')** : 10 cas communs (`C01..C10`) annotés seul (`calibration_ann2.csv`) puis confrontés au scellé (`849fc0a874c6949005e2fcff86e8d653e3bdc57b5cf97983c45f5acaff856535`) : **7 accords, 3 désaccords** (`C04`, `C07`, `C09`), **3 amendements append-only** (`n° 1–3`) déposés à `annotateur-fl/AMENDEMENTS-GRILLE-FL.txt`.
- **M1' (notations `http-01..08`)** : rédigées en autonomie depuis la couche I (`m3/I/http-01..08*.md`) sans consulter `m3/notation/` ni désassembler `proxy.exe` ; round-trip R5 **100 %** sur les 8 modules (`470` instructions au total à la passe 1, `479` après refactorisation de `.chiffres_port` sur `http-07`), oracle structurel **PASS**, oracle différentiel **8/8 VERT** (`5 600/5 600` cas verts à graine `20261201`).
- **M2' (build officiel, conformité et coûts)** : `build_m3.py --graine 20261201 --volume reduit` dans la copie isolée `replique-m3/cible-m3-http/m3/` :
  - R5 **100 %** sur les 26 blocs embarqués (13 M3 + 13 héritages M0/M1/M2 octet-identiques R7, `1 333` instructions au total) ;
  - **536 verrous structurels PASS** ;
  - oracle différentiel : **6 156 cas verts**, empreinte **`c82fa518152c9e59`**, falsification détectée (confirmée également par injection d'1 octet corrompu à `0x4c00`) ;
  - `conformite_profil.py --graine 20261201` : passe 1 `160/161` (`e50007` sans assistant interne), passe 2 après extraction de `.chiffres_port` : **161/161 PASS ; VERTE** (fuzzing `10 000` cas `SANS CRASH` P1–P5 en 2,8 s) ;
  - `proxy-replique.exe` scellé (`19 456` o, sha256 `5d312adf1222b3d96bf92fb677f1537092a83c1ccfb5d9427d04126f972687e1`), carte génération 5 signée Ed25519 et verrou croisé R8 (`38` empreintes vérifiées) ;
  - coûts en tokens (`tiktoken cl100k_base`, `n=8`, écart de périmètre nommé ci-dessous) : **LOCALISER** médiane `45,0` (vs `627`) · **ÉDITER** médiane `939,5` (vs `674`) · **AJOUTER** médiane `2 217,5` (vs `2 200`).
- **Double annotation F/L (`n = 52`)** : codage indépendant de `D01..D52` sous l'ère des 3 amendements (`double_annotation_ann2.csv`), confronté au scellé vérifié (`934145fc32d061963c4db1a595bb842538a12af1321e823e23a75111650c10bf`) : **44 accords (84,6 %), 8 désaccords** (`D07`, `D19`, `D23`, `D24`, `D25`, `D30`, `D37`, `D44`), **κ = +0,7971** (`po = 0,846`, `pe = 0,242`, `n = 52`) → **ACCEPTÉ** (`κ ≥ 0,61 sur n ≥ 50`, acceptation D189 remplie) ; **3 amendements append-only supplémentaires** (`n° 4–6`) ajoutés pour les passes futures.

---

## LES TABLEAUX (sortie verbatim de `python3 kit-replication-v1.0.1/extraire_journal.py journal-replication.jsonl`)

```markdown
# LES TABLEAUX DU RAPPORT DE RÉPLICATION — recomposés du journal (zéro main)

## L'installation (M0')
| machine | python | unicorn | keystone |
|---|---|---|---|
| Linux sandbox 6.18.58.1-microsoft-standard-WSL2 x86_64 (Intel Core i7-8665U @ 1.90GHz) | 3.14.4 | 2.1.4 | 0.9.2 |

## LES COURSES DE L'ORACLE (les graines AVANT, les empreintes APRÈS)
| graine | volume | total_cas | empreinte |
|---|---|---|---|
| 20261201 | reduit | 6156 | c82fa518152c9e59 |
| 20261201 | reduit | 6156 | c82fa518152c9e59 |

## LES NOTATIONS (M1') — le round-trip et le verdict au juge
| module | round-trip | verdict |
|---|---|---|
| http-01-ligne | 19/19 (100%) | VERT (800/800 cas, graine 20261201, 57o/128o) |
| http-02-requete | 96/96 (100%) | VERT (800/800 cas, graine 20261201, 349o/512o) |
| http-03-entete | 51/51 (100%) | VERT (800/800 cas, graine 20261201, 139o/192o) |
| http-04-chercher | 74/74 (100%) | VERT (600/600 cas, graine 20261201, 236o/320o) |
| http-05-nombre | 38/38 (100%) | VERT (800/800 cas, graine 20261201, 108o/192o) |
| http-06-tete | 32/32 (100%) | VERT (800/800 cas, graine 20261201, 103o/192o) |
| http-07-autorite | 82/82 (100%) | VERT (600/600 cas, graine 20261201, 254o/384o) |
| http-08-cible | 78/78 (100%) | VERT (600/600 cas, graine 20261201, 253o/320o) |

**8/8 modules verts au juge.**

## LES COÛTS EN TOKENS (M2') — le budget `usage` natif
- n = 8 tâches · vertes 8/8 · la médiane 1042 tokens
- les budgets publiés du manuscrit (la comparaison) : localiser 627 · éditer 674 · ajouter 2 200 — TON écart est la donnée de réplication

## LA DOUBLE ANNOTATION (la grille F/L)
- n = 52 items · κ = 0.7971 → ACCEPTÉE (l'acceptation pré-enregistrée : κ ≥ 0,61 SUR n ≥ 50)

## LES NOTES DE PARCOURS (jamais rétrodatées)
- M0' OUVERTURE — réplicateur : Gemini 4 Hydrogen (famille Gemini, différente de GLM -> éligible N=2) ; machine : Linux sandbox 6.18.58.1-microsoft-standard-WSL2 x86_64, Intel Core i7-8665U @ 1.90GHz (4 vCPU) ; kit : kit-replication-v1.0.1/ (sha256 zip : 1c20d64c9db8cd77cfe4d2635c3e4a40b1e9c8dab20c54394af5252c41e83960).
- M0' AUTOTEST κ : python3 annotateur-fl/calculateur_kappa.py -> VERT (+1.0000, -1.0000, +0.4000, +0.6400 à n=50, garde n=10 OK).
- M0' ÉCART PRÉREQUIS : Python 3.14.4 + gcc 15.2.0 + argon2-cffi 25.1.0 + cryptography 46.0.5 présents, mais unicorn, keystone-engine, capstone, pefile, pynacl, tiktoken absents du Python système ; oracle_m3.py échoue avec ModuleNotFoundError: No module named 'unicorn'.
- M0' PRÉREQUIS INSTALLÉS : pip install --target .pydeps (car python3.14-venv/ensurepip absent du système — écart nommé) : unicorn 2.1.4, keystone-engine 0.9.2, capstone 5.0.9, pefile 2024.8.26, pynacl 1.6.2, tiktoken 0.14.0, gcc 15.2.0.
- M0' BLOQUANT PROTOCOLAIRE IDENTIFIÉ AVANT M1' : La consigne N=2 (§3) exige AVANT TOUT CODAGE une session de calibration sur 10 cas communs de la grille F/L confrontés au développeur original, et le §5 exige la double annotation sur n >= 50 items doubles (registre de campagne + codage annotateur 1). Or aucune de ces deux pièces (ni les 10 cas de calibration, ni le registre de campagne des >= 50 défauts, ni les annotations du développeur original) n'est présente dans kit-replication-v1.0.1.
- CALIBRATION F/L (AVANT M1') — 10 cas communs C01..C10 codés seul (~2 min), consignés dans calibration_ann2.csv (C01=L1, C02=L1, C03=L2, C04=?, C05=L3, C06=L3, C07=L3, C08=F3, C09=F2, C10=F4). Hésitations : C03 (L2 vs F1/L1 : dépassement de slot D8 avec logique juste), C04 (? vs F5/L3 : coupure par budget temps de séance sur machine lente), C07 (L3 vs F4/hors-grille : script Drive du labo omettant trashed=true), C09 (F2 vs F4/L1 : erratum notation n°9 buf à +8 causant -6 dans afd.sys), C10 (F4 vs F5 : coupure socle -7 reproductible à la réception). En attente d'ouverture du scellé par le maître pour confrontation.
- CONFRONTATION F/L — le scellé ouvert par le maître, l'empreinte vérifiée (849fc0a8… == la ligne publiée) : 7 accords (C01·C02·C03·C05·C06·C08·C10), 3 désaccords (C04 F5/? · C07 F4/L3 · C09 L1/F2) — les trois aux zones pré-cartographiées ; 3 amendements append-only à la grille (n° 1 F5 interruption de mesure · n° 2 frontière L3/F4 · n° 3 symptôme terrain L1/F2/F4) déposés à annotateur-fl/AMENDEMENTS-GRILLE-FL.txt ; mon codage INTACT, le sien INTACT ; M1' OUVERT (les huit notations http-01..08).
- M1' ACHEVÉ — 8/8 modules http-01..08 écrits depuis couche I (sans lecture des solutions de référence), R5 100 % sur tous (470 instructions), oracle structurel PASS, oracle différentiel VERT sur tous (5 600 cas verts à graine 20261201).
- M2' BUILD OFFICIEL (passe 1) : build_m3.py --graine 20261201 --volume reduit VERT — R5 100 % sur 26 blocs embarqués (13 M3 + 13 R7), 532 verrous structurels PASS, oracle différentiel 6 156 cas verts, falsification détectée, carte gen 5 scellée. Écart noté : conformite_profil.py 160/161 (e50007 http-07 sans assistant interne).
- M2' REPRISE http-07 (tour 2) : refactorisation de .valider_port en appel interne call .chiffres_port -> R5 91/91 = 100 % (277o/384o), build_m3.py --graine 20261201 --volume reduit VERT : R5 100 % sur 26 blocs (13 M3 = 1 333 instructions au total avec R7), 536 verrous structurels PASS (écart nommé vs 545 de la consigne et 524 du tableau de bord de référence : dépend du nombre d'instructions de nos notations), proxy-replique.exe scellé (sha256 5d312adf1222b3d96bf92fb677f1537092a83c1ccfb5d9427d04126f972687e1).
- M2' CONFORMITÉ PROFIL & FALSIFICATION : conformite_profil.py --graine 20261201 -> 161/161 PASS (VERTE, fuzzing 10 000 cas SANS CRASH P1-P5, 2.8s). Falsification manuelle sur proxy-replique.exe (corruption 1 octet @0x4c00) -> EchecOracle immédiat.
- M2' COÛTS TOKENS (ÉCART DE PÉRIMÈTRE NOMMÉ) : l'environnement d'agent n'expose pas le compteur usage natif par tour OPT-14. Mesure de repli par tiktoken cl100k_base (périmètre m1/budgets_tokens.py sur la carte M3 scellée, n=8 blocs http-01..08) : LOCALISER médiane 45,0 / moy 44,9 tok (vs 627 table canonique) ; ÉDITER médiane 939,5 / moy 917,9 tok (vs 674 table canonique) ; AJOUTER médiane 2 217,5 / moy 2 172,6 tok (vs 2 200 table canonique). En attente du registre de campagne n >= 50 et de codage_annotateur1.csv pour l'étape 5 (double annotation F/L).
- REGISTRE DE CAMPAGNE N ≥ 50 REÇU — cinquante-deux défauts VÉCUS (D01-D35 la passe d'antan reconduite TELLE QUELLE, D36-D52 les dix-sept nouveaux des Entrées du worklog) ; mes instruments : grille-fl.csv + consignes-annotation.txt + LES TROIS AMENDEMENTS (l'ère amendée) ; le scellé de l'annotateur 1 publié à la pièce (934145fc32d06196…) ; le codage indépendant vivra seul, le rendu CSV id,classe remis au maître avant TOUTE confrontation.
- DOUBLE ANNOTATION F/L — 52 items D01..D52 codés seul (~5 min) dans double_annotation_ann2.csv (ère des 3 amendements). Hésitations consignées au journal MD (D04 L1/L2, D11 L1/L2, D19 L2/L1, D22 F2/L1, D33 L3/F5, D37 F5/L3, D40 L3/F4, D41/D42 F4/L3, D44 F4/L3). Remis au maître pour ouverture du scellé et calcul du κ.
- CONFRONTATION DOUBLE ANNOTATION F/L — le scellé ouvert par le maître, l'empreinte vérifiée (934145fc… == la ligne publiée) : 44 accords, 8 désaccords (D07 F1/L1 · D19 F1/L2 · D23 F2/L1 · D24 F2/L1 · D25 F2/L1 · D30 F1/L3 · D37 L3/F5 · D44 L3/F4) ; LE κ AU CALCULATEUR : +0,7971 (po 0,846 · pe 0,242 · n = 52) — LA RÈGLE κ ≥ 0,61 REMPLIE, l'acceptation D189 REMPLIE (substantiel) ; 3 amendements append-only neufs (n° 4 le lieu de la norme violée · n° 5 le triage de l'événement · n° 6 le refus juste) déposés à annotateur-fl/AMENDEMENTS-GRILLE-FL.txt ; mon codage INTACT, le sien INTACT ; le rapport de réplication se ferme.
- CLÔTURE — durée totale vécue : < 1 jour (~4h07 temps horloge, bien sous le quota <= 5 jours) ; écarts nommés : (1) python3.14-venv/ensurepip absent -> pip install --target .pydeps ; (2) LISEZMOI-KIT-REPLICATION.txt mentionnait 400 cas pour http-01..03 vs 800 réels dans oracle_m3.py ; (3) 536 verrous structurels PASS sur nos notations vs 524 au tableau de bord du kit et 545 dans la consigne ; (4) conformite_profil.py 160/161 au tour 1 sur e50007 sans assistant interne -> 161/161 au tour 2 après extraction .chiffres_port ; (5) compteur usage natif OPT-14 indisponible dans l'environnement d'agent -> mesure de repli tiktoken cl100k_base sur la carte M3 scellée (n=8).

**LE JOURNAL : 36 événements — annotation 1 · cout 8 · installation 1 · notation 8 · note 16 · oracle 2**
```

---

## LES COÛTS TOKENS AUX TROIS PÉRIMÈTRES (M2')

| Périmètre | Mesure réplicateur (`tiktoken cl100k_base`, `n=8` blocs `http-01..08`) | Budget publié (table canonique OPT-14) | Écart (médiane) |
|---|---|---|---|
| **LOCALISER** (`frag-loc` ligne `[bloc]`) | médiane **45,0** · moyenne **44,9** (44–46) | `627` | **-582,0** |
| **ÉDITER** (`frag-loc + frag-con + notation/*.asm`) | médiane **939,5** · moyenne **917,9** (516–1 392) *(extracteur `vals[n//2]` : `1 042`)* | `674` | **+265,5** |
| **AJOUTER** (`I/*.md + notation/*.asm + frag-loc + frag-con + frag-prf`) | médiane **2 217,5** · moyenne **2 172,6** (1 504–2 819) | `2 200` | **+17,5** |

Détail par module (`replique-m3/mesure_couts_m3.py`) :
- `http-01-ligne` : LOCALISER `45` · ÉDITER `516` · AJOUTER `1 504`
- `http-02-requete` : LOCALISER `45` · ÉDITER `1 392` · AJOUTER `2 819`
- `http-03-entete` : LOCALISER `46` · ÉDITER `837` · AJOUTER `1 903`
- `http-04-chercher` : LOCALISER `46` · ÉDITER `1 042` · AJOUTER `2 215`
- `http-05-nombre` : LOCALISER `44` · ÉDITER `625` · AJOUTER `1 613`
- `http-06-tete` : LOCALISER `44` · ÉDITER `611` · AJOUTER `2 220`
- `http-07-autorite` : LOCALISER `45` · ÉDITER `1 154` · AJOUTER `2 402`
- `http-08-cible` : LOCALISER `44` · ÉDITER `1 166` · AJOUTER `2 705`

---

## LES ÉCARTS AU PROTOCOLE ORIGINAL (nommés au fil de l'eau)

1. **Environnement Python (`python3.14-venv`/`ensurepip` absent)** : installation des paquets requis via `pip install --target .pydeps` (autorisation réseau hors sandbox requise une fois pour `pip` et le téléchargement du dictionnaire `cl100k_base` de `tiktoken`). Aucun impact sur le code ou les verdicts.
2. **Documentation `LISEZMOI-KIT-REPLICATION.txt` vs `oracle_m3.py`** : le `LISEZMOI` annonce 400 cas pour `http-01..03` alors que `oracle_m3.py` exécute 800 cas chacun (pour le même total de **6 156** cas verts).
3. **Nombre de verrous structurels (`536` vs `524` / `545`)** : nos notations `http-01..08` totalisent **536 verrous structurels PASS** (contre `524` au tableau de bord du kit et `545` cités dans la consigne), car le décompte dépend du nombre exact d'instructions et de sauts dans chaque bloc.
4. **Assistant interne `http-07` (`conformite_profil.py`)** : au tour 1, `build_m3.py` était VERT mais `conformite_profil.py` rendait `160/161` (`e50007` sans assistant interne). Après extraction de `.chiffres_port` (tour 2), `conformite_profil.py` passe **161/161 PASS ; VERTE** (`10 000` cas fuzzés sans crash).
5. **Périmètre des coûts tokens (`tiktoken` vs `usage` natif OPT-14)** : l'environnement d'agent Antigravity n'expose pas le compteur brut `usage` de l'API par tour. Les mesures rapportées ci-dessus proviennent de `tiktoken cl100k_base` sur les artefacts réels de notre carte M3 scellée et nos notations (périmètre `m1/budgets_tokens.py`), et ne doivent pas être confondues avec l'ère `usage` natif d'OPT-14 (particulièrement visible sur `LOCALISER` : `45` tokens d'entrée `frag-loc` vs `627` en session OPT-14).
6. **Pièces de double annotation remises par étapes** : absentes du zip autonome à M0', remises par le maître au moment prévu du parcours (`calibration` avant M1', puis registre `n = 52` à l'étape 5) avec scellés SHA-256 vérifiés avant et après chaque rendu.

---

## PIÈCES JOINTES & FEUILLES BRUTES (intactes)

- **Journal append-only complet** : `JOURNAL-REPLICATEUR-Gemini4Hydrogen.md` et `journal-replication.jsonl`
- **Artefact compilé et scellé** : `replique-m3/proxy-replique.exe` (`sha256:5d312adf1222b3d96bf92fb677f1537092a83c1ccfb5d9427d04126f972687e1`), notations `replique-m3/notation/http-01..08*.asm` et brouillons `replique-m3/brouillons/http-01..08*.asm`
- **Calibration F/L (10 cas, feuilles intactes)** : `calibration_ann2.csv` (`C01=L1, C02=L1, C03=L2, C04=?, C05=L3, C06=L3, C07=L3, C08=F3, C09=F2, C10=F4`)
- **Double annotation F/L (`n = 52`, feuilles intactes AVANT concertation)** :
  - Annotateur 2 (réplicateur) : `double_annotation_ann2.csv`
  - Annotateur 1 (maître, scellé `934145fc32d061963c4db1a595bb842538a12af1321e823e23a75111650c10bf`) : `codage_annotateur1.csv`
  - Amendements append-only (`N° 1–6`) : `kit-replication-v1.0.1/annotateur-fl/AMENDEMENTS-GRILLE-FL.txt`

---

## LE VERDICT DE RÉPLICATION (la conclusion que les DONNÉES portent)

- **les jalons tenus** : M0' **TENU** (oracle `6 156` verts, `c82fa518152c9e59`) · calibration F/L **TENUE** (`7/10`, 3 amendements) · M1' **8/8 modules VERT** (`R5 100 %`, `5 600/5 600` cas) · M2' **TENU** (`build_m3.py` VERT, `536` verrous PASS, `6 156` cas verts, `c82fa518152c9e59`, `conformite_profil.py` `161/161` PASS, `proxy-replique.exe` scellé) · double annotation **TENUE** ;
- **les jours vécus** : **< 1 jour** (~4 h 07 min temps horloge, cible ≤ 5 jours tenue) ;
- **le κ** : **`+0,7971`** à **`n = 52`** (`po = 0,846`, `pe = 0,242` — règle pré-enregistrée `κ ≥ 0,61 sur n ≥ 50` **REMPLIE**, Landis-Koch substantiel) ;
- **le coût médian (`tiktoken`, écart nommé vs OPT-14)** : LOCALISER **`45,0`** tok (vs `627`) · ÉDITER **`939,5`** tok (vs `674`, écart `+265,5`) · AJOUTER **`2 217,5`** tok (vs `2 200`, écart `+17,5`) ;
- **la portée** : réplication indépendante réalisée par la famille **Gemini** (autre famille que GLM) ; la levée officielle de `N=1` vers `N=2` relève du geste du maître au registre des preuves du projet après consignation au coffre.
