# CIBLES-P7 — LA PROPOSITION (la sélection demeure le geste du maître)

> La loi du plan gelé (W37 § P7) : « Cibles : corpus publics délibérément vulnérables,
> ou code sous autorisation écrite. Toute autre → refus nommé. » Le présent document
> PROPOSE des candidates ; **le maître sélectionne** (sa commande gèle le
> pré-enregistrement). Chaque cible retenue reçoit au gel sa FICHE : version exacte,
> licence, empreinte du corpus, compte de défauts répertoriés, budget d'exécution —
> vérifiés par la session AVANT le gel (aucun compte ci-dessous n'est une mesure : les
> ordres de grandeur cités sont les descriptions publiques des corpus, à recouper à la
> fiche).

---

## 1. LES CANDIDATES (corpus publics délibérément vulnérables)

### C1 — LE JULIET TEST SUIT (NIST SAMATE, C/C++)

Le corpus de référence du NIST pour l'évaluation des analyseurs : un très grand nombre
de cas de test (des dizaines de milliers), chacun portant un défaut SEMÉ d'une classe
CWE nommée — la vérité terrain est le corpus même. Public (œuvre du gouvernement
américain, librement redistribuable). POURQUOI : la chaîne P3 (l'entrée arbitraire) et
P4 (les chemins non exercés) s'y exercent sur du binaire/source EXTERNE à TRIADE, à
vérité terrain connue — la matrice de confusion se recompose des registres bruts. LA
LIMITE (nommée) : vulnérable-par-conception — n'établit pas l'efficacité en conditions
réelles (la clause du plan).

### C2 — L'OWASP BENCHMARK (Java)

L'application web délibérément vulnérable de l'OWASP : des milliers de cas de test
étiquetés vrai/faux positifs, conçus PRÉCISÉMENT pour évaluer les outils d'analyse
statique (SAST) — chaque cas porte son étiquette de vérité. Open source (Apache 2.0).
POURQUOI : le second versant de la comparaison (l'analyseur statique de référence y a
ses propres résultats publiés — la comparaison à l'outil se tient sur les mêmes
cibles). LA LIMITE (nommée) : Java — le périmètre de la chaîne P3 (lifteur x86) ne
s'y porte pas ; la cible sert la comparaison SAST (les sondes P2, la grille).

### C3 — LE CORPUS LAVA-M (les utilitaires mutés)

Le corpus de LAVA (« Large-Scale Automated Vulnerability Addition ») : des utilitaires
GNU mutés de bugs injectés par automate, chaque bug répertorié (la vérité terrain est
la liste des injections). Public. POURQUOI : les défauts y sont réels dans le binaire
(non des modèles) — les chemins non exercés (P4) et l'adjudication (P5) s'y lisent sur
des exécutables du monde réel. LA LIMITE (nommée) : les bugs injectés par automate
peuvent différer des failles naturelles — publié comme tel.

### C4 — MAGMA (le banc de fuzzing)

Le corpus public de cibles de fuzzing : des projets open source réels avec des bugs
RÉELS répertoriés et reproductibles — la référence d'évaluation des fuzzers. Public.
POURQUOI : le versant fuzzer de la comparaison (l'outil de référence y a des résultats
publiés) ; les trouvailles de la chaîne s'y comparent à ce qu'un fuzzer y trouve.
LA LIMITE (nommée) : les bugs répertoriés sont déjà trouvés par les fuzzers — la
comparaison demande la lecture fine « qu'un outil de référence MANQUE sur les mêmes
cibles » (la clause de falsification, jamais habillée).

### C5 — LA VOIE DE L'AUTORISATION ÉCRITE (le code privé d'un tiers)

Tout code reçu d'un tiers avec son autorisation écrite consignée au dossier (l'écrit
vit au gel de la cible). AUCUN code d'autrui ne s'analyse sans écrit — la loi du plan.

## 2. LES CANDIDATS OUTILS DE RÉFÉRENCE (la comparaison, à sa commande)

| famille | candidats publics | le rôle |
|---|---|---|
| fuzzer | AFL++ (le fuzzer de référence maintenu) ; libFuzzer (LLVM) | la comparaison « qu'un fuzzer manque » |
| analyseur statique | Clang Static Analyzer (LLVM) ; CodeQL ; Infer ; Cppcheck | la comparaison « qu'un analyseur statique manque » |

Le maître NOMME l'outil (ou les deux familles) — la comparaison court sur les MÊMES
cibles que la chaîne P1→P6, la matrice de confusion publiée côte à côte.

## 3. LA PROPOSITION DE LA SESSION (un ordre, jamais une décision)

1. **Le socle** : une cible binaire (C1 Juliet C/C++ OU C3 LAVA-M — une seule pour
   commencer) + une cible de comparaison SAST (C2) OU fuzzer (C4), selon l'outil de
   référence que le maître nomme.
2. **Deux codeurs indépendants** à sa remise du kit (la consigne
   `CONSIGNE-CODEUR-P7.md`) — la double annotation κ ≥ 0,61 sur n ≥ 50.
3. **La falsification consignée d'avance** (la clause VERBATIM au plan du présent
   atelier) — si la chaîne ne trouve AUCUNE faille que l'outil de référence manque :
   le pivot est un échec, publié comme tel, le statut NON-ÉTABLI.

## 4. CE QUI N'EST PAS FAIT (l'honnêteté de la proposition)

- AUCUNE cible n'est téléchargée, AUCUNE mesure lancée (le gel précède toute mesure —
  la règle au plan § 3) ;
- les comptes de défauts et versions exactes vivront aux FICHES DE CIBLE au gel
  (vérifiés par la session au geste, jamais copiés d'ici) ;
- les ordres de grandeur cités sont les descriptions PUBLIQUES des corpus (à recouper
  à la fiche) — le présent document ne publie AUCUNE valeur mesurée.
