# REGISTRE DES CIBLES — la seule autorité (D276, la vague 26)

Une ligne par cible. Aucune cible n'est re-tirée ni ajustée ici : les verdicts sont PORTÉS
tels qu'ils ont été publiés. Toute pièce qui énonce un verdict de cible le prend d'ici ; la
classe C25 refuse tout écart.

| id | sujet exact | périmètre de mesure | cible | mesuré | verdict | décision | campagne |
|----|-------------|---------------------|-------|--------|---------|----------|----------|
| CIB-ADD-COUT-4500 | coût tokens d'UN changement « ajouter » validé | budget `usage` natif, n=18, graine 20261117, ordre jamais re-tiré | ≤ 4 500 tokens | 4 604 (médiane) | MANQUÉE (de 104) | D248/D264 | 5ᵉ campagne add |
| CIB-ADD-FAISAB | faisabilité d'un « ajouter » épinglé | mêmes 18 tâches, juge inchangé | ≥ 15/18 verts | 5/18 | MANQUÉE | D248 | 5ᵉ campagne add |
| CIB-ADD-STRUC | faisabilité d'un « ajouter » épinglé, décodage contraint | schema JSON fermé, boucle de réparation ≤ 3 tours | ≥ 15/18 | — | EN ATTENTE (SERVING-ABSENT — la sonde du 26/11 : le bord accepte response_format et n'applique pas le schéma ; le harnais est prêt, atelier-w27decco) | D264 | D264 |
| CIB-ADD-RATIO | ratio ajouter/éditer | 2 200 / 674 tokens médians | ≤ 3,0 | 3,264 | MANQUÉE (de 0,264) | D31/D34 | campagne ratio |
| CIB-EDIT-BUDGET | coût tokens d'UN changement « éditer » validé | budget `usage` natif | ≤ 3 000 | 674 (adopté, TPL-EDIT-v1 OPT-14) | TENUE | D31/D34 | campagne ratio |
| CIB-LOC-BUDGET | coût tokens d'UNE localisation | budget `usage` natif | ≤ 64 | 51 M1 (HISTORIQUE-DATÉ) vs 627 adopté / 1 053 pointeur-seul | TENUE (HISTORIQUE-DATÉ) | D31/D34 | M1 |
| CIB-ORACLE-T | temps du moteur d'oracle natif | T < 10 s, n ≥ 5, graine, chronomètre monotone | T < 10 s | 0,266 s (médiane n=5, la session des 235 vecteurs, graine 20261124) | TENUE (vague 27, atelier-w27vaes : mmap 0xC000 re-prouvé, la classification 235/235 == jumeau, le digeste 81/81) | D264 | ATT-ORACLE |
| CIB-HARNAIS-200 | vecteurs d'oracle exécutables | 235 exécutables sur 320 produits | ≥ 200/235 | 95/235 (vague 23, le contexte standard) ; 229/235 à la carte dérivée de la carte C (vague 28, atelier-w28harnais : la carte mémoire dérivée MÉCANIQUEMENT du manifeste-52 — le voisinage des blocs PORTEURS à leurs RVA réelles, l'IAT aux adresses de l'image, les globaux en pages zéro ; la console du jumeau LIGNE-IDENTIQUE 81/81, aucune régression des 95 ; les six tls-06 refusés DEPASSEMENT — le gate du RIP : un arrêt au timeout n'est jamais un OK — l'écart vs P3 nommé par classe) | TENUE (la carte dérivée, jamais re-tirée) | D273 | harnais à carte dérivée |
| CIB-AES-105 | AES-GCM, couloir VAES/VPCLMULQDQ | 4 Kio, cœur épinglé, n=20, ratio contre OpenSSL EVP au même volume | ≤ 1,05 × EVP | 5,66 × EVP (vague 27) ; 1,41 × par appel / 2,68 × à contexte posé (vague 28, atelier-w28vaes : le portage C à 1 012 ns, le schedule de notation à 1 082 ns, l'écart notation-vs-C 1,07 × AU PROFIT DU C — le résidu structurel nommé : le chemin EVP est VAES512 zmm, la notation gelée est ymm) | MANQUÉE (deux campagnes, la cible jamais re-tirée ; la porte verte d'abord aux deux) | D273 | couloir VAES |
| CIB-AES-ENTRELACE | AES-GCM, couloir CTR×GHASH ENTRELACÉ (AVX2/AES-NI) — **hors sujet de CIB-AES-105** | 4 Kio, cœur épinglé, n=20 | (aucune cible propre) | 0,7271 c/B ; 2 978,2 cycles ; 1,26 × EVP | HORS SUJET (mesuré, sans cible relative) | D273 | couloir entrelacé |
| CIB-DIFF-PLANCHER | plancher irréductible d'UN diff réel | diff réel 27,5 tokens | (plancher, pas une cible) | 24,5 × le diff ; 2,89 × le diff après OPT-16 (la médiane 79,5) | REPÈRE | D275/OPT-16 | campagne tokens |
| CIB-VOL-REGIME | régime du moteur natif GÉNÉRALISÉ aux volumes complets (12 000 cas/bloc critique) | le pilote C au même volume (le même code de bloc appelé directement, gcc -O2), horloges internes symétriques, n=9 médianes | ≤ 5 × C | 4,56 × C (régime chaud 109,5 µs vs pilote 24,0 µs ; le bout-en-bout 77 × C et le committé 1 056 × C publiés pareil ; l'ordre de grandeur vs l'oracle vivant : 123 ×) | TENUE (vague 28, atelier-w28harnais : la cible pré-enregistrée au plan gelé) | OPT-20/D264 | moteur_volumes |
| CIB-EDIT-OPT16 | coût tokens d'UN changement « éditer » par DIFF STRUCTURÉ (le schéma fermé D264 étendu) | budget `usage` natif, n=18, graine 20261117, ordre jamais re-tiré, boucle ≤ 3 tours | ≤ 150 tokens (médiane sur 18) | 79,5 (médiane sur 18 ; 79 sur les vertes 9/18) ; LE COÛT PAR CHANGEMENT VALIDÉ, ÉCHECS AMORTIS : 1 896 tokens natifs (17 061 ÷ 9 vertes, n=9/18 — la décomposition prompt 15 519 / réponse 1 542, decomposition-opt16.json) | TENUE (vague 28, atelier-w28opt16 : le ratio plancher 2,89× ; l'arbitrage médiane/faisabilité CONSIGNED — 79,5 contre 674 ACHETÉ par 9/18, les deux lignes publiées côte à côte) | OPT-16/D264 | OPT-16 |
| CIB-VOL-SESSION | l'ouverture de session — le md5+sha256 du témoin 196 609 o par les blocs scellés (loupe-01, la session née entière) | le moteur natif, l'ouverture seule horlogée (le montage hors temps), n=5 passes médiane | ≤ 1 s | 1 263,7 µs (0,001 264 s, la marge ×791) — la référence jumeau re-mesurée au présent bac : 9,836 s (le « ~10 s » du p8-m4 confirmé, l'écart ×7 782 vendu au chemin natif) ; les condensés recoupés à hashlib byte-byte, le rejeu bit-identique | TENUE (vague 29, atelier-w29moteur : l'image loupe extraite du harnais aux octets mêmes, les six feuilles kernel32 en amorces natives ; CIB-VOL-REGIME inchangée) | OPT-20/D264 | moteur_52 |
| CIB-AES-512 | AES-256-GCM, le couloir VAES512 zmm (l'ère nouvelle — QUATRE blocs par vAESENC) | 4 Kio, cœur épinglé, n=20, chaque pièce à son process (l'artefact du bac nommé : la boucle serrée throttlée, la pré-boucle empirique, la même convention aux deux côtés), la porte CAVP 20/20 d'abord | ≤ 1,05 × EVP à contexte posé | 3,66 × (524,8/143,4) le portage C [vague 29] ; 3,65 × (525,0/143,6) le portage C [vague 30] ; 5,30 × (760,5/143,4) le schedule v1 [vague 29] ; 4,24 × (609,5/143,6) LE SCHEDULE v2 [vague 30 — la médiane des cinq passes de la session dédiée, le correctif de l'audit du 01/12] ; l'EVP zmm d'OpenSSL 3.5.7 au plafond de l'ère : 143,4/143,6 ns à contexte posé (0,035 ns/octet — l'unité corrigée) | MANQUÉE (vague 29 à 5,30×, vague 30 à 4,24× — atelier-w30vaes512opt : CIB-AES-105 DEMEURE manquée et datée, jamais re-tirée ; l'écart notation-vs-C 1,16× au profit du C au même jour, la convention de médiane nommée au rapport) | D273/plan W29VAES512, atelier-w30vaes512opt | ère VAES512 |
| CIB-EDIT-FAISAB | la faisabilité de l'éditer structuré SOUS DÉCODAGE CONTRAINT | les 18 tâches à la graine 20261117 reconduite, l'ordre jamais re-tiré, la grammaire compilée du schéma fermé | ≥ 15/18 | — (la faisabilité courante hors contrainte : 9/18 ; le test exact de Fisher 9/18 vs 18/18 : p = 0,001 033 — la perte significative quantifiée à w29cout) ; LES JAMBES AU SERVING VIVANT (le kit w31openweights, les pièces au /test, le gate schema_ok — le run W31 clos au 01/12) : qwen14b b 18/18 · qwen7b b 16/18 · sftdpo b 17/18 — la contrainte AU DÉCODAGE (response_format json_schema du llama-server), la même grille, la même graine, l'ordre jamais re-tiré | TENUE (≥ 15/18 aux familles mesurées : qwen14b b 18/18 · qwen7b b 16/18 · sftdpo b 17/18 — les jambes b/d au serving, le run W31 ; la tierce à sa clôture, jamais déclarée tenue sur la famille non mesurée) | OPT-16/D264 | w29cout/w29decco |
| CIB-EDIT-AMORTI | le coût par changement validé, ÉCHECS AMORTIS, sous contrainte | le budget usage natif, la somme des tours et tentatives ÷ vertes | ≤ 150 tokens | — (l'amorti courant hors contrainte : 1 895,67 (17 061 ÷ 9), l'IC bootstrap 95 % [1 514,67 ; 2 263,22]) ; LES BRAS DU BAC VÉCUS au 01/12 (atelier-w31opt21, le bord SERVING-ABSENT — gate-opt21.json : le schéma n'y est pas appliqué, JAMAIS la contrainte au décodage) : standard 11/18 · amorti 1510,8 · IC [899,3 ; 2825,4] ; grammaire-client-seul 7/18 · amorti 1019,9 · IC [645,3 ; 2388,0] · Fisher p = 0,317539 — la médiane prompt PAR APPEL au journal : 366 (le plancher structurel, encore tenu) ; LES JAMBES COLAB W31 (les pièces au /test du 01/12 — CHAQUE PAIRE : l'amorti NOMINAL / l'amorti EFFECTIF, le cached_tokens déduit du usage natif, la voie pré-enregistrée au plan OPT-21 §5) : qwen14b d 452,0/47,0 · qwen7b d 641,1/79,4 · sftdpo d 541,5/62,8 | TENUE À L'AMORTI EFFECTIF (le discount de préfixe du usage natif — max 79,4 ≤ 150 aux 3 mesures citées) · MANQUÉE AU NOMINAL (max 641,1 > 150) — les DEUX lectures publiées côte à côte, la cible jamais re-tirée, la voie prévue au plan OPT-21 §5 (« seul le discount du cache peut combler ») | OPT-16/D264 | w29cout/w29decco + w31opt21 |

## Les ères des budgets — la colonne périmètre rendue visible (vague 27)

Un verdict TENUE cite la mesure du périmètre courant ou porte l'étiquette HISTORIQUE-DATÉ.
Les ères, côte à côte (D222/D241/D251 — les canons de la table canonique des budgets) :

| opération | ère M1 (historique, datée) | pointeur-seul | contenu seul | ADOPTÉ (périmètre courant) |
|-----------|-----------------------------|---------------|--------------|-----------------------------|
| localiser | 51 | 1 053 | 580 | 627 (hiérarchique, D222) |
| éditer | 719 | — | 2 143 | 674 (TPL-EDIT-v1, OPT-14) ; 79,5 par diff structuré (OPT-16, la médiane sur 18 — une convention À PART : la boucle de réparation ≤ 3 tours comprise, 9/18 verts) |
| ajouter | 1 088 | — | 3 510 | 2 200 (squelette, OPT-14) |

La cible de CIB-LOC-BUDGET (≤ 64) fut posée à l'ère M1 : sa mesure TENUE (51) est celle de
cette ère, étiquetée HISTORIQUE-DATÉ ; le périmètre courant mesure 627 (le pointeur-seul
valut 1 053 avant le localiser-hiérarchique). CIB-EDIT-BUDGET tient sur la mesure ADOPTÉE
(674) : aucune étiquette ne s'impose.

## Décisions de lecture

- **Le sujet de CIB-AES-105 est le couloir VAES à écrire**, pas le couloir entrelacé : celui-ci
  est MESURÉ (1,26 × EVP) et ne porte aucune cible relative. Son verdict contre 1,05 × n'est donc
  pas « manqué » — il est **hors sujet**, et le dire ainsi n'est pas une indulgence : la cible a
  été pré-enregistrée pour une autre pièce de code.
- **Les trois cibles « ajouter » ne sont pas contradictoires, elles sont à trois étages** : le
  budget de l'opération (CIB-ADD-COUT-4500, la campagne qui a tourné), la faisabilité
  (CIB-ADD-FAISAB), et la faisabilité sous décodage contraint (CIB-ADD-STRUC, jamais exécutée).
  Aucune ne remplace l'autre ; une seule est mesurée.
- **CIB-HARNAIS-200** reste la cible du harnais par bloc : le contexte générique l'a manquée
  (95 < 200), la cause est nommée (carte d'adresses absente).
