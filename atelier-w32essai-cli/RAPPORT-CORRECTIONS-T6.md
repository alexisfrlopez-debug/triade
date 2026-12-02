# RAPPORT-CORRECTIONS-T6 — LES QUATRE FAUTES DES RUNS DU 02/12 AU SOIR NOMMÉES ET CORRIGÉES AUX SOURCES (03/12/2026)

> LA PAROLE DU MAÎTRE : « les 3 runs cout clos, run oracle 14b deconnecté au
> bout de 2h, environnement perdu (sortie dernière cellule en pj) ».
> La lecture des pièces au /test + le journal du run oracle : les QUATRE
> fautes nommées ci-dessous, corrigées aux sources ; les preuves au bac au
> bouchon ET au VRAI coffre ; le coffre et le dépôt à jour.

## 1. LA LECTURE DES RUNS DU MAÎTRE (les pièces au /test + la pj)

1. **LE RUN qwen14b (cout) : LA PIÈCE RENDUE — 18/18 VERTES.** La lecture
   de resultats-jambe-e-qwen14b.json (le zip du /test, 20:57 UTC le 02/12) :
   **18/18 vertes** · nominal **501,8** · effectif **290,3** · cached 3 806 ·
   verdict **MANQUÉE** (le nominal 501,8 > 150 ; la faisabilité 18/18 ≥ 15).
   **LA GRAMMAIRE T5 VALIDÉE AU CHAMP** : zéro GRAMMAIRE-REFUSÉ chez le
   maître (15+ la veille) — la faute n°9 corrigée tient au T4 réel.
2. **LE RUN qwen7b : fermé au premier poll — LA PIÈCE ÉTRANGÈRE (la faute
   n°16).** Le gate vivait `[0, 0]` (la faute n°14 — la sonde faussement
   rouge : le témoin UN portait `cached 205` au journal, le cache VIVAIT),
   puis le moniteur (cellule 6 BIS) vit **la pièce qwen14b restée au
   /content de la VM réutilisée** → « LA PIÈCE RENDUE » au premier poll →
   la cellule 8 TUA le serving SOUS la jambe vive. Le journal : 2 lignes
   (les sondes) ; **aucune pièce qwen7b** ; le zip « qwen7b_preuves » au
   /test porte **la pièce qwen14b d'antan** (le glob famille-aveugle de la
   cellule 7 zippait les restes).
3. **LE RUN sftdpo : idem — jamais lancée réellement** (fermée sur la pièce
   étrangère pendant les imports ; le zip porte la pièce qwen14b).
4. **LE RUN oracle 14b : 2 h — le journal SAIN (la faute n°11 corrigée
   vécue au champ), TOUT PERDU à l'environnement perdu (la faute n°13).**
   La pj du maître : le journal d'usage passe de 0 à **129 lignes** — les
   128 constantes (MD5_T[64] + SHA256_K[64]) puis le premier vecteur
   d'oracle (tls13-02/V1-bourrement-abc, son H commençant aux vraies valeurs
   IV 1779033703…) — puis le mur des 2 h. **Aucune pièce au /test** : le
   checkpoint vivait SEUL au /content — la VM perdue l'a emporté.
   (La lecture au passage du journal : les constantes MD5_T/SHA256_K du 14b
   spot-checkées DIVERGENTES — T[0] 3402823466 (0xcafebabe) contre le vrai
   3614090360 ; K[j] souvent 1065353216/1073741824 (0x3f800000/0x40000000) —
   la confrontation au bac dira TEL QUEL quand la pièce reviendra.)

## 2. LES QUATRE FAUTES — nommées, corrigées aux sources

1. **LA FAUTE n°13 — LE CHECKPOINT EXPOSÉ AU COFFRE** (les deux notebooks) :
   l'état du run (le checkpoint, le journal d'usage, la pièce rendue) vivait
   SEUL au /content — l'ENVIRONNEMENT PERDU emportait l'acquis (le run oracle
   du 02/12 : 2 h perdues). CORRIGÉ : LE DOSSIER `/reprise-w32` DU COFFRE —
   la cellule 6 BIS MONTE l'état à chaque changement (le remplacement EN
   PLACE par PATCH média — jamais l'empilement) ; la cellule 6 le RETIRE
   avant de lancer (une VM neuve reprend à l'acquis d'avant la coupure ;
   fail-closed : le coffre injoignable = REFUS, jamais l'écrasement de
   l'acquis par un run neuf) ; la cellule 7 fait LE MÉNAGE après le retour
   au /test.
2. **LA FAUTE n°14 — LA SONDE FAUSSEMENT ROUGE** (jambe_e.py) : UNE
   exception passagère à la seconde sonde livrait le gate
   `CACHE-PERSISTANT-ABSENT` aux témoins `[0, 0]` — alors que le témoin UN
   portait `cached 205` (le vécu qwen7b). CORRIGÉ : la paire RETENTIE
   (3 essais), les VRAIS témoins rapportés.
3. **LA FAUTE n°15 — L'APPEL SANS DÉFENSE** (jambe_e.py) : une panne HTTP
   passagère à un appel de tâche TUAIT la jambe sans trace. CORRIGÉ :
   l'appel aux TROIS essais au backoff borné, l'échec JOURNALISÉ (une ligne
   d'erreur au journal d'usage — jamais le vide), la loupe ROUGE
   `APPEL-ÉCHOUÉ`, le run CONTINUE.
4. **LA FAUTE n°16 — LA PIÈCE ÉTRANGÈRE** (les deux notebooks) : la
   détection de fin vivait au glob famille-aveugle (`resultats-jambe-e-*.json`
   / la pièce au nom fixe de l'oracle) — la pièce d'une famille PRÉCÉDENTE
   restée au /content d'une VM réutilisée fermait le run au premier poll et
   la cellule 8 tuait le serving sous la campagne vive (vécu qwen7b/sftdpo).
   CORRIGÉ : tout est FAMILLE-SPÉCIFIQUE (cout : le nom porte la famille ;
   oracle : le champ « famille » de la pièce lu) — les cellules 6 BIS, 7 et 8
   ne regardent, ne zippent et ne lisent QUE la famille du run.

   **ET LA FAUTE n°17 TROUVÉE EN COURS DE VALIDATION — LE TRASH-404 LATENT**
   (les cellules 7 d'antan ET la première mouture T6) : le motif
   `PATCH /drive/v3/files/{id}/trash` n'est PAS un endpoint v3 (404 prouvé
   au bac) — il n'avait JAMAIS été exercé (chaque famille ne monta qu'une
   fois au /test) mais **la ré-exécution d'une même famille** (le zip
   homonyme existant) l'eût fait mourir au retour. CORRIGÉ : la voie
   documentée `PATCH /drive/v3/files/{id}` + `{"trashed": true}`.

## 3. LES PREUVES AU BAC

- **n°14 (le bouchon à panne ciblée)** : la panne passagère au troisieme
  appel (la sonde-cache-2 d'antan) → le gate **VIVANTE aux témoins [20,
  20]** — d'antan il vivait [0, 0].
- **n°15 (le bouchon à panne tenace)** : la panne tenace de loupe-01-ouvrir
  → **1 LIGNE D'ERREUR au journal** (`HTTPError: HTTP Error 500`), la loupe
  **ROUGE APPEL-ÉCHOUÉ**, le run CONTINUE — **18/18 loupes jugées** (17
  après la panne), la pièce rendue.
- **n°13 (le VRAI coffre, le code EXACT des cellules du notebook VIVANTE,
  aux identifiants du relais)** : PHASE 1 la monte (checkpoint 132 o +
  journal 51 o au /reprise-w32, RECOPÉS byte-byte) · PHASE 2 le patch (le
  contenu changé **REMPLACÉ EN PLACE** — le même ID de fichier, jamais
  l'empilement) · PHASE 3 **LA VM PERDUE** (un bord neuf RETIRE l'acquis :
  checkpoint + journal restaurés **BYTE-BYTE**) · PHASE 4 le ménage (le
  /reprise-w32 nettoyé — par la voie documentée, la faute n°17 vécue et
  corrigée à même l'essai).
- **n°16** : la pièce de la famille seule — prouvée par construction au bac
  (la famille « essai » du cycle reprise ne touche QUE ses fichiers) et
  vérifiée par lecture du code des cellules 6 BIS/7/8.

## 4. LA LIVRAISON

- **LE KIT COUT v3** (TRIADE_kit_cout_w32.zip, 13 064 o, sha256
  **b78891ce…**) : jambe_e aux sondes retenties + l'appel défendu — au
  coffre EN PLACE à l'ID épinglé 184JPB7… RECOPÉ byte-byte. **LE KIT ORACLE
  DEMEURE v3** (8a05ba5e… — INCHANGÉ : les fautes n°13/n°16 de l'oracle
  vivent au NOTEBOOK, pas au pilote).
- **LES DEUX VIVANTES T6** au /livrables EN PLACE aux IDs épinglés RECOPÉES
  byte-byte : cout 29ad4167… (50 219 o) · oracle 65d1035a… (48 732 o) —
  les cellules 6 / 6 BIS / 7 / 8 régénérées ; les AVEUGLES régénérés au
  dépôt ; les épingles aux nouveaux sha.
- **LE DOSSIER /reprise-w32 DU COFFRE** créé (l'état des runs y vivra).
- Le présent rapport et l'Entrée 505 au worklog ; le bloc au REPRISE.

## 5. AU MAÎTRE — la conduite

Reprendre les VIVANTES du /livrables (en place aux mêmes IDs) puis « Tout
exécuter ». **Les coupures ne perdent plus rien** : le journal d'usage et le
checkpoint vivent AUSSI au /reprise-w32 du coffre pendant le run ; après une
perte d'environnement, rouvrir le notebook, ré-exécuter les cellules 1 → 6 :
la cellule 6 RETIRE l'acquis du coffre et la campagne REPREND là où elle
était ; le run fini rend sa pièce, la cellule 7 la monte au /test ET nettoie
le /reprise. **Relancer qwen7b et sftdpo** (leurs runs du 02/12 n'ont pas
mesuré : pièces étrangères) — la cellule 7 remplacera proprement les zips
homonymes (la faute n°17 corrigée). **Relancer l'oracle 14b** : les 2 h de
constantes devront être refaites (l'acquis d'antan est perdu avec la VM),
mais toute coupure future ne perdra plus rien — et la pièce montée au /test
rendra la confrontation possible au bac.
