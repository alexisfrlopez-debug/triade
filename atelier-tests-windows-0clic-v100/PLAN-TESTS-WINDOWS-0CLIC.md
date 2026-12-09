# PLAN GELÉ — LES TESTS WINDOWS EN .EXE GUI 0 CLIC (v100)

> LA COMMANDE DU MAÎTRE (le 09/12/2026 au soir, le chat S02, TELLE QUELLE) :
> « pour les tests windows, fais des .exe GUI 0 clic ». Le présent plan gèle
> LE LIVRABLE avant toute construction — les empreintes des pièces d'antan
> recoupées, jamais re-tirées ; le patron des exe console v100/v200 reconduit
> au GUI ; le .bat demeure LE REPLI ÉPROUVÉ dans chaque kit.

## 1. LE PÉRIMÈTRE (les tests windows du maître — les trois en attente au poste)

1. **LE GESTE 1 MACHINE** (CH-02, le kit geste1-0clic-v100 vécu à l'Entrée 553 :
   le moteur AUTONOME vécut au poste du maître — 23,5 Gio, WSL, la chaîne
   tamarin 1.12.0 + maude 3.5.1, les dix paires INCOMPLETE au budget 600 s,
   la composition ne courut pas) → **LE KIT v110 : l'exe passe à LA GUI**.
2. **LE DUDECT** (le geste 4 des six gestes matériels / la vague 36 P7 : le kit
   V193 vérifié — dudect_v150.c SCELLÉ, agregateur_dudect.py fail-closed,
   REGLE-JUGEMENT.txt, les cibles manifestées ; le runbook de SEPT gestes
   manuels au poste) → **LE KIT v110 : UN MOTEUR NEUF porte le runbook,
   l'exe GUI le lance**.
3. **LES MURS FORMELS** (la vague 36 P2 : le kit formal-walls v100 — les DIX
   paires CF3-v3e byte-identiques, la composition aux cinq tailles prescrites,
   le rejeu L3, l'analyseur bootstrap ; le runbook de CINQ gestes manuels) →
   **LE KIT v110 : UN MOTEUR NEUF porte le runbook, l'exe GUI le lance**.

## 2. LE PATRON GUI 0 CLIC (la source réutilisable — TRIADE-0CLIC-GUI.c)

- **LA FENÊTRE, PAS LA CONSOLE** : subsystem WINDOWS (jamais console) — le
  journal en direct (EDIT read-only, police à chasse fixe, ascenseurs), la
  ligne d'état (la phase + l'heure), le verdict au terme.
- **0 CLIC** : l'auto-démarrage AU LANCEMENT (aucun bouton, aucune question —
  la loi 0 clic de l'Entrée 450) ; au terme le dossier du kit s'ouvre
  LUI-MÊME (l'explorer) et la fenêtre NOMME l'endroit du zip de preuves.
- **LE JOURNAL EN DIRECT** : le moteur lancé en FILS, stdout+stderr lus en
  tuyau, décodés UTF-8 (CP_UTF8 → l'EDIT en Unicode), LES SÉQUENCES ANSI
  STRIPPÉES ; `python3 -u` AU LANCEUR (le moteur JAMAIS touché — l'octet du
  moteur demeure byte-byte).
- **FAIL-CLOSED NOMMÉ** : WSL absent, Python absent, pièces manquantes —
  le message NOMMÉ dans la fenêtre, JAMAIS un plantage muet.
- **LA COMPILATION** : zig cc 0.17.1 (le paquet pip ziglang — la voie du
  patron v200), cible x86_64-windows-gnu, PE32+ **GUI**.
- **LA LIMITATION NOMMÉE RECONDUITE** : pas de Windows au bac — l'exe ne fut
  PAS exécuté ici ; la logique est celle du .bat, LE .BAT DEMEURE LE REPLI.

## 3. LES MOTEURS (stdlib seule, zéro pip — la loi des moteurs du projet)

- **geste1** : `moteur_geste1.py` BYTE-BYTE du v100 (vécu au poste — AUCUN
  octet touché).
- **dudect** : `moteur_dudect.py` NEUF — les pièces V193 byte-byte au
  manifeste fail-closed ; le moteur porte LE RUNBOOK : le constat des
  empreintes → la compilation (gcc -O2, l'empreinte du binaire consignée) →
  le constat CPU (le modèle, le gouverneur, la fréquence — consigné AVANT
  tout run) → n = 10 runs × N ∈ {60, 200, 400} × les QUATRE cibles à
  l'affinité fixée (taskset), chaque run SON dossier
  runs/machine-\<ID\>/\<cible\>/N\<N\>/run\<NN\>/journal-dudect-\*.csv → LE
  SCELLÉ (le journal append-only, la synthèse JSON, le témoin à signer) + LE
  ZIP du retour au dossier du kit. L'AGRÉGATION et la SIGNATURE restent AU
  RETOUR du maître (jamais fabriquées au poste — la règle du kit V193).
- **murs-formels** : `moteur_formalwalls.py` NEUF — les pièces du kit v100
  byte-byte ; le moteur porte LE RUNBOOK : le constat → LA CHAÎNE (la
  procédure geste1 reconduite : tamarin 1.12.0 épinglé + maude en cascade,
  zéro sudo) → LES DIX PAIRES (lemme l1e_paire_\<ij\>, budget 600 s chacune)
  → LA COMPOSITION aux CINQ TAILLES prescrites (ulimit -v aux quotients 2²⁰
  consignés : 11 744 051 · 14 680 064 · 23 068 672 · 51 904 512 · 85 983 232
  Kio — les tailles au-delà de la RAM physique NOMMÉES, jamais habillées) →
  LE REJEU L3 (le verdict LU de la sortie, jamais typé) → LE RUNS-JSON pour
  l'analyseur bootstrap → LE SCELLÉ + LE ZIP.

## 4. LES GARDES

- AUCUNE pièce d'antan retouchée : les empreintes recoupées au constat de
  chaque kit (fail-closed, l'écart nommé) ; le mesureur dudect SCELLÉ et
  l'agrégateur INTACTS byte-byte.
- AUCUN VERDICT FABRIQUÉ : INCOMPLETE publié INCOMPLETE (la doctrine
  v0.39.0) ; les verdicts LUS des sorties, jamais typés.
- AUCUN CHIFFRE RÉEL AU BAC : le SMOKE éprouve LE MÉCANISME SEUL (la loi de
  l'Entrée 552 reconduite) — jamais un verdict de machine.
- LA GARDE scan_secrets.py AU COMMIT ; aucun jeton dans les kits, jamais.

## 5. L'ÉPREUVE AU BAC (le mécanisme seul)

1. La compilation des exe : PE32+ **GUI** vérifié (file), les empreintes
   consignées à NOTE-COMPILATION.txt.
2. Le constat manifeste de chaque kit AU ZIP DÉPLIÉ (l'épreuve au zip livré,
   jamais à l'atelier seul — la loi du v100 reconduite).
3. LE SMOKE moteur_dudect : la compilation réelle au bac + UN run N=60 à UNE
   cible en MODE SMOKE NOMMÉ (jamais un verdict).
4. LE SMOKE moteur_formalwalls : la chaîne bâtie au bac + LE REJEU L3
   (attendu VERIFIED ~31 s au bac — le mécanisme), une paire au budget 30 s.
5. La relecture exe ↔ .bat : la même logique pas à pas (le .bat régénéré
   par kit, épreuvé au bac Linux par la voie .sh quand elle existe).

## 6. LA LIVRAISON

Les TROIS zips au coffre /livrables (le jeton relais — la voie de la 554) ;
l'atelier au dépôt (les sources exe, les moteurs, les empreintes, les
rapports d'épreuve) ; LA CONSIGNE AU MAÎTRE (le geste : déziper →
double-cliquer → attendre → rapporter les zips de preuves AU COFFRE) ; le
battement au tableau ; l'Entrée au worklog à la clôture SOUS VERROU.

## 7. LES PIÈGES NOMMÉS

- Le double-clic de l'exe : le dossier de l'exe est le dossier du kit (le
  patron v200 — l'antislash final ôté pour wslpath).
- L'UTF-8 du moteur sous WSL : `-u` au lanceur (le tampon Python tuerait le
  journal en direct sinon).
- Les séquences ANSI au moteur : STRIPPÉES au lecteur de la fenêtre.
- Le RAM seuil du geste 1 : le moteur REFUSE sous 11 Gio visibles (le plan
  v100 reconduit — jamais un mur FAUX).
- Les tailles de composition au-delà de la RAM : le moteur les NOMME et ne
  les cache pas (la frontière est le résultat honnête).
