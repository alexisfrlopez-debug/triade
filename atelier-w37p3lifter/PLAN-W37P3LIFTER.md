# PLAN-W37P3LIFTER — LE CHANTIER CH-09, P3 « L'ENTRÉE ARBITRAIRE » (la vague 37 « Débusquage »)

> Pré-enregistré AVANT toute mesure de la présente — le hash sha256 consigné au
> rapport-p3.txt AVANT le premier run. La vague : PLAN-W37DEBUSQUAGE.md (gelé à
> EMPREINTES-PLANS-VAGUE37.txt) ; le prompt P3 : EVALUATION-DEBUSQUAGE-vague37.md.

## 1. L'OBJET (une à trois phrases)

Le lifter validé (atelier-lifter-hrbdfy6i4 : 942 encodages zéro divergence, 7 769
mutants confrontés, 155 divergences TOUTES hors vocabulaire) accepte un binaire
qui n'est pas un bloc scellé TRIADE : L'ADAPTATEUR charge une entrée arbitraire
(octets x86-64), la garde vérifie AU CHARGEMENT chaque instruction contre le
DOMAINE VALIDÉ (les classes mnémonique × forme normalisée des blocs — 71 classes),
toute classe non modélisée → REFUS NOMMÉ (jamais une approximation silencieuse),
le tout consigné au REGISTRE DES REFUS.

## 2. LES GESTES (numérotés, la lettre du prompt P3)

1. Reprendre le lifter validé SANS LE TOUCHER (soundness_lifter.py importé en
   lecture — ensembles_declares, Oracle, confronter ; la table d'augmentation
   A1–A17 inchangée).
2. LE DOMAINE : les 71 classes (mnémonique × forme normalisée) des lignes de
   blocs de soundness_registres.csv — la même normalisation que garde_domaine.py
   (les registres abstraits, [ptr] → mem, xmm → xmm, le reste immédiat) ; recoup
   avant tout run : garde_domaine.py rejoué (attendu : 71 classes, 0 divergence
   DANS le domaine, 155 hors — VERT).
3. L'ADAPTATEUR (adaptateur.py) : `charger_octets`/`charger_bloc` — le décodage
   capstone à adresse donnée ; un trou de décodage → REFUS DÉCODAGE-IMPOSSIBLE ;
   la PREMIÈRE instruction d'une classe hors domaine → REFUS CLASSE-NON-
   MODÉLISÉE (l'entrée entière refusée, RIEN n'est exécuté — la garde vit AU
   CHARGEMENT, l'oracle n'existe pas dans ce code-là) ; l'entrée acceptée → le
   MODÈLE LEVÉ (par instruction : adresse, octets, classe, ensembles déclarés
   lectures/écritures/memops).
4. LE REGISTRE DES REFUS (registre_refus.jsonl, append-only) : une ligne par
   refus — l'horodatage Paris, le nom de l'entrée, son sha256, la première
   instruction refusée (adresse, octets, mnémonique, forme, classe), le motif,
   la garde AU_CHARGEMENT. Le compte de refus se publie AVEC le périmètre.
5. LE VOCABULAIRE ne s'étend QUE PAR DÉCISION NOMMÉE (decisions_vocabulaire.jsonl,
   append-only) : `etendre` exige une décision portant la confrontation à zéro
   divergence — AUCUNE EXTENSION À LA PRÉSENTE (le mécanisme vit, inutilisé ;
   le domaine demeure les 71 classes).
6. LE REJEU (rejeu_p3.py) : (a) les 942 encodages rejoués par l'adaptateur →
   zéro divergence exigée ; (b) les 7 769 mutants rejoués — les in-domaine
   confrontés (zéro divergence exigée), les hors-domaine REFUSÉS AU CHARGEMENT
   (consignés au registre) ; LES 155 DIVERGENTES TOUTES HORS VOCABULAIRE exigé ;
   (c) LE PASSAGE ENTRÉE ARBITRAIRE : les 46 blocs du corpus (16 couverts +
   30 non couverts) chargés par l'adaptateur — les acceptés levés, leurs
   encodages inconnus confrontés (zéro divergence exigée), les refusés nommés
   au registre ; le périmètre publié avec son compte de refus.

## 3. LES CONTRÔLES NÉGATIFS (la lettre du prompt)

- CN1 : une instruction délibérément non modélisée (rdtsc, 0f31 — l'artefact
  non déterministe nommé au rapport d'origine) injectée EN TÊTE de tls13-01 →
  REFUS AU CHARGEMENT (pas à l'exécution) : l'adaptateur doit refuser la
  PREMIÈRE instruction, nommer la classe, consigner au registre — et AUCUNE
  confrontation/exécution ne doit exister dans le geste (le refus précède le
  levage, structuralement).
- CN2 : un hook d'écriture muté (le modèle d'ensemble altéré d'UNE instruction —
  le retrait d'une écriture déclarée) → la divergence ATTRAPÉE AU DIFF
  (« écriture observée non déclarée ») ; la cible : l'instruction d'origine de
  la campagne (tls13-04 mov rax, qword ptr [rbx + 0x68]) ; la variante lecture
  jouée en sus.

## 4. LA VÉRIFICATION APRÈS MODIFICATION (les critères, gelés ici)

1. garde_domaine.py rejoué : 71 classes, dans=0, hors=155, VERT.
2. Les 942 encodages : zéro divergence par le chemin de l'adaptateur.
3. Les 7 769 mutants : in-domaine zéro divergence ; hors-domaine refusés au
   chargement ; les 155 divergentes toutes hors vocabulaire.
4. Le passage arbitraire : chaque bloc du corpus ACCEPTÉ ou REFUSÉ, le compte
   exact publié ; les encodages inconnus des acceptés confrontés à zéro
   divergence.
5. CN1 refus au chargement ; CN2 divergence attrapée au diff.
6. Code retour 0 si et seulement si tous les critères tiennent.

## 5. LES LIMITES NOMMÉES (la lettre du prompt, gelée ici)

- LA SOUNDNESS EST DÉCLARÉE SUR LES CLASSES MODÉLISÉES SEULEMENT (les 71) ;
- AUCUNE REVENDICATION DE DÉSASSEMBLAGE GÉNÉRIQUE — l'adaptateur refuse, il
  n'approxime jamais ;
- le périmètre de couverture se publie AVEC SON COMPTE DE REFUS ;
- le domaine se prolonge uniquement par décision nommée à zéro divergence —
  aucune extension à la présente ;
- un refus est un REFUS : il ne dit RIEN de la faille éventuelle du code refusé
  (il dit que le modèle ne le porte pas — la limite du modèle, nommée).
