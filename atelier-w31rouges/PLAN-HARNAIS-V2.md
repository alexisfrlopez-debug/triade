# PLAN-HARNAIS-V2 — LA SOLUTION DES ROUGES W31, LUE SUR PIÈCES
(la commande du maître, 02/12/2026 : « il faudrait trouver une solution pour que les
résultats rouge soient vert » — gelé AVANT la re-mesure ; le diagnostic et la preuve
vivante qui précèdent sont les pièces qui fondent chaque lever, citées une à une)

## 1. Ce que la solution ne fait JAMAIS (la loi reconduite)

- AUCUNE cible re-tirée (CIB-EDIT-FAISAB ≥ 15/18 · CIB-EDIT-AMORTI ≤ 150 ·
  CIB-ADD-STRUC ≥ 15/18 demeurent, mot pour mot) ;
- AUCUN verdict v1 modifié : les runs clos W31 (qwen14b 18/18 · qwen7b · sftdpo ·
  tierce courant) demeurent publiés TELS QUELS — la re-mesure v2 publie CÔTÉ À
  CÔTÉ, jamais à la place ;
- le juge D264 INCHANGÉ : valider/expander importés de campagne_opt16.py, jamais
  recopiés ni touchés (sha256 consigné aux contrôles) ; les quatre refus
  fail-closed demeurent, le mutant refusé l'est encore (contrôle n° 2-4).

## 2. La cause lue sur pièces (le diagnostic du 02/12, le bras GLM au bac)

Le harnais v1 journalisait le refus par SON NOM seul — la réponse brute était
JETÉE : la cause des rouges était invisible. Le pilote instrumenté
(diagnostic_rouges.py, trois tâches rouges du bras GLM) l'a lue :

- **C1 L'OFFSET-NOMBRE** — le modèle rend le NOMBRE DE LIGNES comme offset
  (166 pour 166 lignes · 47 pour 47) alors que la plage valide est 0..N-1 ;
  LE SRC EST EXACT (« mov r8d, 0 », « je 0x4997 » rendus caractère pour
  caractère) — loupe-17-sauver ROUGE 3 tours à l'offset 166 (0..165),
  loupe-07-cumul ROUGE 3 tours à l'offset 47 (0..46) ;
- **C2 LE GABARIT COPIÉ** — au comprimé, le tour 1 rend le schéma-template
  verbatim (« dst »: « <bloc> ») : le gabarit non instancié ;
- **la sémantique du vérifieur, MESURÉE** — loupe-03-fermer passa à l'offset
  40 ≠ 35 (la ligne fautive) : TOUT offset valide passe SI le src est exacte —
  les rouges C1/C2 sont des échecs de CONFORMITÉ AU PROTOCOLE, pas d'édition.

## 3. Les quatre levers de la v2 (chacun fondé sur une pièce)

| lever | le changement | la pièce qui le fonde |
|---|---|---|
| **L1 la plage au gabarit** | l'offset porte sa borne DANS le gabarit JSON (« offset »: <l'index 0..N-1>) et l'en-tête nomme « N N'EST PAS un offset valide — N est le NOMBRE de lignes » | C1 : le modèle rendait N, la plage n'était nommée nulle part où il émet |
| **L2 le gabarit instancié** | le dst porte le nom du bloc, la consigne d'instanciation explicite (jamais les mots <bloc>, <i>, <ligne>) | C2 : « dst »: « <bloc> » copié au tour 1 du comprimé |
| **L3 la réparation qui nomme la cause** | le tour de réparation dit l'erreur exacte (« ton offset est le NOMBRE DE LIGNES, pas un index » / « ton dst est le gabarit non instancié ») et, pour le src fautif, donne l'attendu AU PROPRE — SANS l'ellipse «…» dans les guillemets d'antan | C1/C2 + le piège d'antan nommé (jamais prouvé fauteur, simplement ôté) |
| **L4 la journalisation complète** | chaque tour journalise la réponse brute ET le refus nommé + détaillé | la pièce manquante : les rouges W31 Qwen sont ILLISIBLES aujourd'hui — la re-mesure v2 se LIRA |

## 4. La preuve vivante (le bac, 02/12, le bras GLM — le même bord que la v1)

Les trois tâches rouges re-courues au harnais v2 (grille_v2.py --pilote-rouges,
resultats-v2-glm-pilotage.json) :

| tâche | v1 (la campagne d'antan) | v2 (le pilotage du jour) |
|---|---|---|
| loupe-17-sauver standard | ROUGE 3 tours (offset 166) | **VERT 1 tour** (offset 11, 478p+39c) |
| loupe-07-cumul comprimé | ROUGE 3 tours (gabarit puis offset 47) | **VERT 1 tour** (offset 16, 245p+35c) |
| loupe-03-fermer comprimé | VERT au tour 2 (après le refus gabarit) | **VERT 1 tour** (offset 31, 299p+36c) |

3/3 VERT AU PREMIER TOUR — les réparations ne furent même pas consommées. La
porte des contrôles négatifs : **10/10 VERTE** (controles-negatifs-v2.json) —
le mutant offset-nombre REFUSÉ encore, le mutant gabarit REFUSÉ encore, le
mutant src-ancien REFUSÉ encore, l'honnête accepté, le rejeu byte-byte.

## 5. La re-mesure (le protocole, à la commande du maître)

Par famille (sftdpo LA PRIORITÉ · qwen7b · qwen14b · tierce quand il clos),
au Colab au même bord que W31 (le T4, le GGUF épinglé, --cache-reuse, la pièce
double) : la grille canonique INTÉGRALE au harnais v2 — standard × 18 ·
comprimé × 18 · H7 stratifié × 18 (grille_v2.py) PUIS les jambes OPT-21
(jambes_v2.py : a standard · c cache · b grammaire · d combinée). La pièce au
/test : journal-v2-<famille>.jsonl (LES RÉPONSES BRUTES, la cause lisible) +
resultats-v2-<famille>.json + resultats-jambes-v2-<famille>.json. Le verdict
publié côte à côte : v1 (les pièces d'antan) vs v2, le Fisher de faisabilité,
les deux amortis (nominal · effectif). LE RUNBOOK : RUNBOOK-REMESURE-W31.md.

## 6. Les cibles (ce que les pièces PORTENT déjà, la porte le dira)

- **CIB-EDIT-FAISAB ≥ 15/18** : les jambes b/d W31 (v1, les pièces au /test)
  ONT mesuré la faisabilité sous décodage contraint AU SERVING — sftdpo 17/18 ·
  qwen7b 16/18 · qwen14b 18/18 (le gate schema_ok VIVANT aux trois) : la mesure
  existe, la porte (porte_cibles_w31rouges.py) porte la ligne — TENUE aux
  trois familles mesurées ;
- **CIB-EDIT-AMORTI ≤ 150** : l'amorti EFFECTIF (le cached_tokens déduit du
  usage natif — la voie pré-enregistrée OPT-21 §5 : « seul le discount du cache
  peut combler ») — sftdpo c/d 61,4/62,8 · qwen7b 79,4/83,4 · qwen14b 47,0 :
  ≤ 150 AUX TROIS ; l'amorti nominal (452,0-645,1) manqué — LES DEUX publiés
  côte à côte par la porte, la cible jamais re-tirée ;
- **CIB-ADD-STRUC ≥ 15/18** : hors du périmètre W31 (l'opération ajouter) — la
  dette demeure nommée, jamais habillée ;
- **les blocs rouges** (loupe-06-md5 partout · loupe-03-fermer · loupe-14-suivant
  · les comprimés) : la re-mesure v2 les attaque aux causes lues ; loupe-06-md5
  (rouge profond aux deux 7B, toutes jambes) sera LU pour la première fois (L4).

## 7. Le levier v3 PRÉ-ENREGISTRÉ (conditionnel, JAMAIS activé sans pièce)

SI la re-mesure v2 journalise la classe **H1 ORTHOGRAPHE-BASE** au src (0xFFFF
contre 0xffff · 65535 contre 0xffff · 0x2f contre 47 — les octets assemblés
IDENTIQUES, la chaîne différente), ALORS le levier v3 s'ouvre À LA COMMANDE DU
MAÎTRE : le verdict à l'équivalence d'octets (keystone : les octets de src ==
les octets de l'attendu → VERT-OCTETS, le verdict chaîne publié à côté) — la
classe « l'encodage équivalent » vit déjà au corpus (loupe-07 : jz→je, les
mêmes octets). CE SERAIT UN VERDICT NOUVEAU, pas un habillage : un plan v3
gelé, une décision du maître, jamais un re-jeu silencieux.

(02/12/2026, gelé avant la re-mesure — le diagnostic, la porte 10/10 et la
preuve vivante 3/3 sont les pièces fondatrices, au présent atelier)
