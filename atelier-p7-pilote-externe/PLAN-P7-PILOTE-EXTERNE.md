# PLAN-P7 — LE PILOTE EXTERNE (la pré-enregistrement, la porte du maître)

> Né le 17/12/2026 à la nuit (S04-Gamma), à la commande du maître « P7 » — la réponse à la
> décision pendante de la consigne C-20261217-minting-v0420-vert (« P7 le pilote externe —
> les cibles et les deux codeurs »). Le présent dossier vit à l'ATELIER (jamais un fichier
> prescriptif : la liste SOURCES-PRESCRIPTIVES ne le connaît pas) ; il est UNE PROPOSITION —
> **la sélection des cibles, le choix des deux codeurs indépendants et l'outil de référence
> demeurent LES GESTES DU MAÎTRE** (la loi du plan gelé : « les kits à son geste »).
> La source de la loi : `atelier-w37debusquage/PLAN-W37DEBUSQUAGE.md` § P7 et
> `EVALUATION-DEBUSQUAGE-vague37.md` (la vague 37, gelée avant toute donnée).

---

## 1. L'OBJECTIF (le plan gelé, cité)

**Valider la méthode sur du code qui n'est pas celui de TRIADE.** La chaîne P1→P6 (le
noyau transféré · les sondes · l'entrée arbitraire · les chemins non exercés · les canaux
auxiliaires · la conformance générative — les ateliers w37, vécus) s'exécutera sur des
cibles EXTERNES ; chaque trouvaille ratée est le résultat, pas la honte.

## 2. LA CLAUSE DE FALSIFICATION (VERBATIM — le plan gelé, à recopier tel quel au gel du pré-enregistrement)

> « Si P7 ne trouve aucune faille qu'un fuzzer ou un analyseur statique de référence
> manque sur les mêmes cibles, le pivot est un échec et se publie comme tel. La taxonomie
> X et la boucle d'evidence demeurent une contribution méthodologique à l'ingénierie de la
> vérification — pas un outil de chasse aux failles. Le statut sera NON-ÉTABLI, jamais
> "prometteur", jamais "en attente de plus de données". »

## 3. LE PRÉ-ENREGISTREMENT (à GELER — empreinte sha256 consignée — AVANT toute mesure)

Champ par champ, la proposition de la session (le maître gèle ou amende AVANT le gel ;
après le gel, rien ne se re-tire) :

- **LES CRITÈRES DE SÉLECTION DES CIBLES** (la loi du plan gelé) : corpus publics
  délibérément vulnérables, OU code sous autorisation écrite. Toute autre cible → refus
  nommé `CIBLE-NON-AUTORISÉE`. Les critères opérationnels proposés : (a) public et
  redistribuable (licence libre ou domaine public) ; (b) les défauts y sont CONNUS ET
  RÉPERTORIÉS (la vérité terrain existe, la matrice de confusion se recompose des
  registres bruts) ; (c) le périmètre de la chaîne s'y tient (du binaire ou du source
  analysable par les instruments P1–P6) ; (d) la taille nommée (un budget par cible, la
  règle d'arrêt au § règles).
- **LES HYPOTHÈSES** : H1 — la chaîne P1→P6 exécutée sur les cibles externes trouve au
  moins une faille authentifiée qu'un outil de référence de même famille manque sur les
  MÊMES cibles (la comparaison EST la revendication). H0 — elle n'en trouve aucune :
  publié comme tel, le pivot NON-ÉTABLI (la clause au § 2).
- **LES RÈGLES D'ARRÊT** : n cibles à la sélection du maître (la proposition : 2 à 4
  corpus, un budget d'exécution nommé par cible) ; arrêt anticipé seulement sur : le
  budget épuisé, ou un instrument P1–P6 REFUSÉ au chargement de la cible (le refus nommé
  `CLASSE-NON-MODÉLISÉE` est un résultat, jamais un échec habillé) ; JAMAIS d'arrêt
  « parce que les résultats déplaisent ».
- **LA GRILLE DE CODAGE** : `GRILLE-DE-CODAGE.md` du présent atelier (les champs, la
  taxonomie X1–X8, la sévérité, l'atteignabilité, la pièce de preuve, le geste de
  reproduction).
- **LE SEUIL κ** : reconduit du précédent vert (la déclaration N=2, la vague 35 P2,
  gelée avant toute donnée) : **κ ≥ 0,61 sur n ≥ 50 items doubles — jamais re-tiré** ;
  κ < 0,61 → publié tel quel.
- **LES CRITÈRES D'ACCEPTATION** : (a) chaque trouvaille revendiquée porte sa pièce de
  preuve et son geste de reproduction ; (b) les deux contrôles négatifs verts (un défaut
  connu semé doit être trouvé ; un faux positif semé doit être refusé par le juge) ;
  (c) la matrice de confusion recomposée des registres bruts (chaîne contre outil de
  référence, côte à côte) ; (d) le rejeu indépendant possible aux graines consignées.

## 4. LA LOI DES CIBLES (le rappel opérationnel)

| voie | ce que c'est | statut |
|---|---|---|
| corpus publics délibérément vulnérables | les propositions chiffrées à `CIBLES-P7-PROPOSITION.md` | AUTORISÉE par la loi |
| code sous autorisation écrite | tout code privé reçu d'un tiers avec son autorisation consignée | AUTORISÉE, l'écrit au dossier |
| toute autre cible | le code d'autrui sans écrit, les systèmes tiers, le code en production d'un tiers | `CIBLE-NON-AUTORISÉE` — refus nommé |

## 5. LES GESTES DU MAÎTRE (sa porte, jamais substitution)

1. **LA SÉLECTION DES CIBLES** — il choisit dans la proposition (ou nomme les siennes,
   la loi au § 4) ; sa commande gèle le pré-enregistrement (l'empreinte consignée).
2. **LES DEUX CODEURS INDÉPENDANTS** — il les choisit et leur remet le kit (la consigne
   `CONSIGNE-CODEUR-P7.md` du présent atelier, le modèle du réplicateur N=2) ; les
   codeurs ne se concertent JAMAIS avant la double annotation.
3. **L'OUTIL DE RÉFÉRENCE** — il le nomme (fuzzer ou analyseur statique — les candidats
   proposés à la fiche des cibles) ; la comparaison court sur les MÊMES cibles.

## 6. L'ÉTAT DES PIÈCES (où vit quoi)

- le présent plan + la grille + la proposition de cibles + la consigne du codeur :
  `atelier-p7-pilote-externe/` (dépôt git, miroir Drive au coffre) ;
- la chaîne P1→P6 : les ateliers w37 (`atelier-w37p1noyau` … `atelier-w37p6conformance`)
  avec leurs LISEZMOI, leurs instruments et leurs registres ;
- la clause de falsification : `EVALUATION-DEBUSQUAGE-vague37.md` (gelée) ;
- le précédent κ : `PLAN-W35P2N2.md` + `atelier-w35p2n2/` (κ ≥ 0,61 sur n ≥ 50) ;
- la consigne au maître : `CONSIGNES/AU-MAITRE/C-20261217-p7-pilote-externe.md` (coffre).

## 7. LES PIÈGES NOMMÉS

1. **Un corpus vulnérable-par-conception n'établit pas l'efficacité en conditions
   réelles** — le périmètre se publie avec ce nom (la limite du plan gelé).
2. **N compte les cibles et les opérateurs et les familles** — la généralité ne se
   déclare jamais sur une seule famille mesurée (la loi des lectures, C25 d'antan).
3. **Le gel du pré-enregistrement précède TOUTE mesure** — aucune exécution sur cible
   avant l'empreinte consignée ; la session ne lance aucune mesure de sa propre main :
   l'exécution de la chaîne sur les cibles suit la sélection du maître.
4. **κ < 0,61 n'est pas un échec à cacher** — publié tel quel (la règle du N=2
   reconduite).
