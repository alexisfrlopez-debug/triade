# PLAN-W36ROOFLINE — LE PLANCHER STRUCTUREL DU COULOIR AES ET L'ENTRELACEMENT PROFOND (le prompt P3 de l'évaluation vague 36)

*(plan PRÉ-ENREGISTRÉ — le hash consigné à EMPREINTES-PLANS-VAGUE36.txt AVANT toute donnée neuve ; la cible CIB-AES-512-INTER ≤ 1,5 × EVP à contexte posé INCHANGÉE, jamais re-tirée)*

## 1. LA QUESTION

Les cibles AES successives (≤ 1,05 × puis l'intermédiaire ≤ 1,5 × EVP) sont MANQUÉES (4,92×/4,90× au métal vague 32 ; 4,29×/4,12× PIPE-MCA vague 35) — **mais AUCUN PLANCHER STRUCTUREL N'EST PUBLIÉ** : on ne sait pas si la cible est *structurellement atteignable*. La méthodologie existe déjà pour les tokens (le plancher 24,5× éditer, le ratio au plancher publié) : la présente l'applique au silicium.

## 2. LE GESTE 1 — LE PLANCHER THÉORIQUE (au bac, AVANT toute mesure)

Publier le **plancher structurel du couloir AES-256-GCM 4 Kio au Zen 5** comme TABLE GÉNÉRÉE (opérandes non arrondis) :

1. **LE DÉBIT THÉORIQUE vaesenc zmm** — les paramètres du modèle Znver5 à llvm-mca 19.1.7 (l'outil DÉJÀ consigné au dépôt : la prédiction 1057→868 cycles de la vague 35 fut produite par lui) : les ressources par port (le port-5 38,70 %, le port-0 23,08 % — la répartition CONSIGNÉE du rapport w35p4vaes), la latence et l'initiation de vaesenc/vaesdec/vaesencdec au modèle Znver5 ;
2. **LES CYCLES MINIMUM pour 64 groupes de 4 blocs × 15 rondes** (4 Kio = 64 blocs AES-256, la ronde compte 14 + final) : la borne inférieure = le max des ressources par port (le port critique), exprimé en cycles non arrondis ;
3. **LE PLANCHER GHASH vpclmulqdq SÉPARÉ** (le même modèle : la latence/throughput de vpclmulqdq, la réduction de Montgomery) ;
4. **LA DISTANCE AU PLANCHER de chaque pièce mesurée** (EVP 100,7/100,2 · le schedule v2 495,7/490,8 · le portage C 425,1/411,6 · ctr4-mca 401,6/400,1 — les opérandes d'analyse-metal.json et du rapport w35p4vaes, JAMAIS retapés) : « la pièce X est à Y % du plancher théorique ».

**LA RÈGLE D'HONNÊTETÉ** : les paramètres du modèle SONT ceux de llvm-mca 19.1.7 (un modèle, jamais le silicium) — le plancher théorique est une PRÉDICTION, la distance au plancher une LECTURE DE MODÈLE. Toute divergence modèle/silicium est NOMMÉE, jamais habillée (l'écart llvm-mca/mesure de la vague 35 : −17,9 % prédit, −11,1 % mesuré, publié côte à côte).

## 3. LE GESTE 2 — LA VARIANTE ctr8-zmm (et ctr16 si les registres le permettent)

**L'ÉCRITURE** (le bac) : la variante ctr8-zmm — les clés de ronde **hoistées en registres hors boucle** (32 registres zmm disponibles : 15 clés + 8 groupes de données), les **chaînes de dépendance vaesenc entrelacées sur 8 groupes**, le GHASH **agrégé par Karatsuba** (la voie d'antan du couloir — atelier-w29vaes512), **aucun appel par bloc**. La ctr16 si le compte de registres le permet (15 clés + 16 groupes = 31 ≤ 32 : ÉCRIRE et laisser le compilateur/llncm trancher, la contrainte NOMMÉE).

**LE SCREENING llvm-mca AVANT TOUTE MESURE** (la prédiction consignée : la voie de la vague 35, la même discipline) — jamais mesurer d'abord.

## 4. LA MESURE (au métal — le poste du maître, EPYC 9V45)

**LES PORTES D'ABORD** (le protocole de la vague 35 reconduit) : parité FIPS 197 256/256, les vecteurs CAVP, les mutants refusés au premier vecteur — AUCUNE mesure publiée avant les portes vertes.
**PUIS n=20, DEUX SESSIONS, l'ordre roté, la fréquence fixée et l'empreinte CPU consignées** (la convention d'analyse-metal.json — la même).

## 5. LA RÈGLE DES CIBLES (pré-enregistrée)

- **CIB-AES-512-INTER ≤ 1,5 × EVP INCHANGÉE, jamais re-tirée** ;
- si le plancher publié (geste 1) montre que ≤ 1,5 × est STRUCTURELLEMENT INATTEIGNABLE, **proposer un amendement motivé en décision append-only, SANS L'APPLIQUER** (l'évaluateur : « l'amendement pré-enregistré de cible devient justifiable — jamais re-tiré en silence ») ;
- toute cible manquée DEMEURE publiée telle quelle (la loi du registre).

## 6. L'ÉPREUVE AVANT TOUTE PUBLICATION

1. portes vertes avant toute mesure ; 2. recomposer chaque ratio et chaque gain des opérandes non arrondis ; 3. confronter prédiction llvm-mca et mesure (l'écart nommé) ; 4. rejouer la parité byte-byte ; 5. mettre à jour CIBLES.md (la ligne intégrale porte la mesure, la tête se recompose — C38/C42) ; 6. les deux lectures (prédiction/mesure) publiées côte à côte.
