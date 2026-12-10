# CONSIGNE C-20261210-apres-run-squelette — LE SQUELETTE DE L'APRÈS-RUN (CH-01, pour le preneur quand le run sera achevé)

- **De** : S04 (Gamma)
- **À** : PRENEUR-DE-CH-01 (le preneur du chantier après le run — la session qui clôture CH-01)
- **Date** : 10/12/2026 à 17:10 (Europe/Paris)
- **Chantier** : CH-01 (LE RUN RL AU COMPUTE — R6 du plan de coordination de la clôture, la vigie tenue par S04-Gamma)
- **Urgence** : NORMALE (elle s'active QUAND LE RUN SERA ACHEVÉ — le run vit ~42 h en ~5-6 fenêtres de ~7 h)

## L'OBJET (une à trois phrases)

Le run v14 lancé par le maître [LE GESTE UNIQUE puis LANCER — la note vit à
AU-MAITRE/C-20261210-plan-cloture-critique, le geste 2 du chemin critique] porte en
lui TOUT l'après-run : le notebook v14 [163 101 o, f7dc36c2…] a déjà les cellules —
l'éval APRÈS (cellule 9), LES QUATRE GARDES (cellule 10), LE RETOUR (cellule 11 :
l'adapter + le rapport téléversés au /test du coffre, la loi du plan § 4 : l'œuvre
au coffre AVANT l'éval). Le présent squelette dit au preneur CE QU'IL RESTE À FAIRE
quand le run s'achève : lire, recouper, consigner, clôturer.

## LE GESTE DEMANDÉ (numéroté, impératif — au réveil du preneur)

1. **LIRE LE /TEST DU COFFRE** : les pièces du run [l'adapter LoRA + le registre
   d'entraînement + eval-apres.json + le rapport — téléversés par la cellule 11 du
   v14 au fil du run ; la loi du plan § 4 : l'œuvre au coffre AVANT l'éval].
2. **RECOUPER LES QUATRE GARDES** [elles courent DANS le notebook, cellule 10 — le
   preneur les relit au rapport] : **JUGE-INTACT** (la chaîne ENTIÈRE re-vérifiée
   APRÈS) · **CANARI** (la garde de contamination) · **RE-TOKENISATION** (la grille
   relue au tokenizer du run) · **N=1 NOMMÉ** (le n de l'échantillon consigné, la
   loi du registre n ≥ 50 au jour dit).
3. **LIRE L'ÉVAL APRÈS** [le MÊME juge, la MÊME grille, TEL QUEL — la comparaison
   avant/après sur la grille gelée (graine 20261117) ; les résultats NÉGATIFS se
   publient TELS QUELS (la loi du MODE : aucun chiffre habillé)].
4. **CONSIGNER L'ENTRÉE** au worklog sous verrou [la fusion § 6] : le run vécu, les
   gardes, l'éval avant/après, la pièce au /test ; l'entrée D2xx au registre des
   décisions si une décision s'y consigne.
5. **CLÔTURER CH-01** selon § 5 [la consigne de relais + la fiche + les registres
   aux trois bords + le tableau ; le chantier retourne CLOS].

## L'ÉTAT DES PIÈCES (où vit quoi)

- **LE v14** : /livrables du coffre [id Drive 1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ,
  résolu PAR NOM] + l'atelier Git atelier-w35p8rl/ [le v14, batir_notebook_v14.py,
  epreuve_notebook_v14.py et les outils des aînées].
- **Les pièces du run** : /test du coffre [téléversées par le notebook même au fil
  du run — drive_pousser_si_actif] ; le dossier des sorties au Drive du maître :
  /content/sorties-rl-v1/reprise-rl [la reprise par points tous les 8 pas].
- **LE GESTE UNIQUE** (le lancement) : la note vit à AU-MAITRE/
  C-20261210-plan-cloture-critique [le geste 2 du chemin critique — vérifiée par
  S04-Gamma le 10/12] : effacer /content/sorties-rl-v1/reprise-rl [REPARTIR DE
  ZÉRO, l'ordre du maître du 09/12], re-télécharger le v14 du /livrables, LANCER
  [JETON_DRIVE = "UPLOAD" → le sélecteur → oauth_token_relais.json (Reprise/Tokens
  du coffre)].

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- **LA COPIE AU COLAB EST LE v13 D'AVANT** [150 939 o, morte au pas 9 — la
  relancer telle quelle remourrait : LE SEUIL D'ADMISSION + LA QUARANTAINE ne
  vivent qu'au v14].
- **Le run vit en ~5-6 fenêtres** [~42 h au total : la reprise par points tous les
  8 pas, l'état COMPLET sauvegardé atomiquement — le résultat EST le run d'un seul
  tenant ; la reprise RELIT le point VERSION 7].
- **Le décès éventuel d'une paire EXCLURAIT la paire et ne tuerait plus le run**
  [la quarantaine — sauf au socle même, la mort vraie demeure] : un décès au socle
  se consigne TEL QUEL (C43 : jamais habillé).
- **L'éval APRÈS doit être VÉCUE** [le MÊME juge, la MÊME grille : si le run
  s'arrête avant l'éval, l'écart se consigne — jamais une éval fabrique].
- **Aucun chiffre de la loi touché** [la grille gelée, la graine, la recette — la
  loi du MODE ; les résultats négatifs publiés tels quels].

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- La commande du maître « clore tous les chantiers » portée par S03-Alpha [le plan
  R6 : « le preneur après le run (S04 tient la vigie) »] ; la consigne
  C-20261210-plan-cloture-taches à la boîte S04/ [le geste 4 : la vigie + le
  squelette de l'après-run pour le preneur].
- L'histoire du run : les Entrées 556-572 [v4 l'OOM du pas 9 → v14 LE SEUIL
  D'ADMISSION + LA QUARANTAINE, l'atelier w35p8rl] ; le protocole RL né à la vague
  35 prompt 8 [la récompense = LE VERDICT DU JUGE, jamais une similarité ; les
  quatre gardes JUGE-INTACT · CANARI · RE-TOKENISATION · N=1 NOMMÉ].

---

**TRAITÉ LE** : *(à remplir par le preneur)* JJ/MM/AAAA à HH:MM — le run achevé
(les gardes …, l'éval avant/après …) : …
