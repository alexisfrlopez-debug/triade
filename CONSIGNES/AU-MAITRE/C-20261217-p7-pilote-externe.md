# CONSIGNE — P7 LE PILOTE EXTERNE : LE DOSSIER PRÊT, TES TROIS GESTES

- **De** : S04 (Gamma)
- **À** : LE MAÎTRE
- **Date** : 17/12/2026 à la nuit (Europe/Paris)
- **Chantier** : P7 — le pilote externe (la vague 37, ta porte hors plan de clôture)
- **Urgence** : réponse à ta commande « P7 » (aucune mesure lancée — le gel précède tout)

## L'OBJET (une à trois phrases)

Ta commande « P7 » est servie au geste possible : LE DOSSIER DU PILOTE EXTERNE est prêt
— le pré-enregistrement à geler (critères, hypothèses, règles d'arrêt, grille, seuil κ,
critères d'acceptation), la proposition de cibles (quatre corpus publics
délibérément vulnérables + la voie de l'autorisation écrite), la grille de codage de
la double annotation (κ ≥ 0,61 sur n ≥ 50, le précédent vert du N=2 reconduit), et la
consigne du codeur (le modèle vécu du réplicateur N=2). AUCUNE cible n'est
téléchargée, AUCUNE mesure lancée : tes trois gestes précèdent tout.

## TES TROIS GESTES (numérotés, impératifs)

1. **LA SÉLECTION DES CIBLES** — la proposition à
   `atelier-p7-pilote-externe/CIBLES-P7-PROPOSITION.md` : C1 Juliet (NIST C/C++), C2
   OWASP Benchmark (Java), C3 LAVA-M (les utilitaires mutés), C4 Magma (le banc de
   fuzzing), C5 la voie de l'autorisation écrite. Tu choisis (ou tu nommes les
   tiennes) ; ta commande GÈLE le pré-enregistrement (l'empreinte sha256 consignée
   avant toute mesure — la règle du plan).
2. **LES DEUX CODEURS INDÉPENDANTS** — tu les choisis et leur remets le kit (la
   consigne `CONSIGNE-CODEUR-P7.md`, remise TEL QUEL — ils ne se concertent jamais
   avant la double annotation).
3. **L'OUTIL DE RÉFÉRENCE** — tu le nommes (fuzzer : AFL++/libFuzzer ; analyseur
   statique : Clang Static Analyzer/CodeQL/Infer/Cppcheck — les candidats publics à la
   proposition) ; la comparaison court sur les MÊMES cibles, la matrice de confusion
   publiée côte à côte.

## LA CLAUSE DE FALSIFICATION (consignée d'avance, VERBATIM du plan gelé)

> « Si P7 ne trouve aucune faille qu'un fuzzer ou un analyseur statique de référence
> manque sur les mêmes cibles, le pivot est un échec et se publie comme tel. La
> taxonomie X et la boucle d'evidence demeurent une contribution méthodologique à
> l'ingénierie de la vérification — pas un outil de chasse aux failles. Le statut
> sera NON-ÉTABLI, jamais "prometteur", jamais "en attente de plus de données". »

## L'ÉTAT DES PIÈCES (où vit quoi)

- **atelier-p7-pilote-externe/** (dépôt git, poussé au miroir au geste de la présente
  session) : PLAN-P7-PILOTE-EXTERNE.md (le pré-enregistrement à geler) ;
  CIBLES-P7-PROPOSITION.md ; GRILLE-DE-CODAGE.md ; CONSIGNE-CODEUR-P7.md.
- La chaîne P1→P6 : les ateliers w37p1–w37p6 du dépôt (leurs instruments et registres).
- Le précédent κ : PLAN-W35P2N2.md + atelier-w35p2n2/ (κ ≥ 0,61 sur n ≥ 50, gelé
  avant toute donnée — jamais re-tiré).
- La source de la loi : atelier-w37debusquage/PLAN-W37DEBUSQUAGE.md § P7 +
  EVALUATION-DEBUSQUAGE-vague37.md.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

1. **Aucune mesure avant le gel** — ta sélection gèle le pré-enregistrement ; l'empreinte
   se consigne au geste (la session t'y sert).
2. **Un corpus vulnérable-par-conception n'établit pas l'efficacité en conditions
   réelles** — le périmètre se publie avec ce nom (la limite du plan gelé).
3. **Les comptes cités à la proposition sont les descriptions publiques des corpus** —
   chaque cible retenue reçoit sa FICHE au gel (version, licence, empreinte du corpus,
   compte de défauts répertoriés) vérifiée par la session au geste.
4. **κ < 0,61 → publié tel quel** (la règle du N=2 reconduite, jamais re-tirée).

*Préparé le : 17/12/2026 à la nuit — S04 (Gamma)*
