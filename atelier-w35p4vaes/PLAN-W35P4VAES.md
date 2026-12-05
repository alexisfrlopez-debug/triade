# PLAN-W35P4VAES — LE COULOIR AES VAES512 ENTRELACÉ PROFOND, GUIDÉ LLVM-MCA (le prompt 4 de la vague 35)

**Gelé par hash AVANT toute génération et toute mesure. sha256 consigné au
journal et au commit AVANT le premier geste. Les cibles sont pré-enregistrées,
falsifiables, JAMAIS re-tirées.**

## 1. L'objectif

Réduire l'écart AES-256-GCM notation vs OpenSSL EVP sur métal nu par la
**profondeur d'entrelacement** — le levier nommé par l'analyse (llvm-mca : le
plafond 130 cycles est STRUCTUREL, l'entrelacement est le seul moyen de
l'approcher), la voie prescrite par le prompt 4 de la vague 35.

## 2. Les cibles pré-enregistrées (falsifiables, jamais re-tirées)

1. **CIB-AES-512-INTER (NOUVELLE, intermédiaire)** : ≤ 1,5 × EVP à contexte
   posé, AU MÉTAL (le runner x86-64 GitHub, la convention W32 : deux sessions
   de cinq passes entrelacées, n=20 par passe, 4 096 octets, chaque pièce à
   son process frais, l'ordre roté, l'empreinte CPU consignée avant tout).
2. **CIB-AES-512 (≤ 1,05 × EVP) DEMEURE** ce qu'elle est — MANQUÉE à
   4,92×/4,90× (métal W32) — jamais re-tirée ; la présente campagne publie la
   mesure TELLE QUELLE, tenue ou manquée, avec l'écart exact.

## 3. La transformation nommée (PIPE-MCA)

LA SOURCE : la variante ctr4-kar8-unroll1 (W31VAES512MAT, 4/4 portes vertes,
mesurée au métal W32 : 438,1/429,1 ns — la référence « avant »). La
transformation est PROGRAMMATIQUE (generateur_mca.py — la convention W31 : la
variante DÉRIVÉE par transformation nommée, jamais une réécriture libre) :

- **LE SPLIT DU MACRO** : FRAPPE4 est scindé en AES4 (la ligne de compteur,
  les 15 frappes vaesenc/vaesenclast, le ⊕ clair, les stores) et GHASH4 (la
  réflexion des nibbles, les trois vpclmulqdq, la pile lo/hi) — les DEUX
  moitiés SEMANTIQUEMENT IDENTIQUES à la source, la frontière entre elles
  seule change ;
- **LE PIPELINE EXPLICITE** : le corps de pli devient AES4(frappe A) →
  AES4(frappe B) → GHASH4(frappe A) → GHASH4(frappe B) — les AES de la
  frappe B précèdent les GHASH de la frappe A dans le flux, l'entrelacement
  AES-then-GHASH rend l'indépendance EXPLICITE au moteur hors-ordre (le
  OOO ne doit plus deviner deux macros loin) ;
- **LES REGISTRES FRAIS** : la frappe B vit en zmm20-23 (jamais touchés par
  le GHASH ni par la source — vérifié au contrat des registres), le GHASH
  garde ses registres de travail zmm6-17, la LIGNE zmm0 et la TABLE zmm5 ne
  quittent jamais leurs registres ;
- **LA LIGNE DE COMPTEUR INTACTE** : la chaîne vpshufb/vpaddd de zmm0 garde
  l'ordre EXACT de la source (la sémantique CTR est inchangée, seul
  l'entrelacement des blocs indépendants change).

## 4. Le guide llvm-mca (analyse structurelle seulement, aucun chiffre de
   performance hors labo)

1. L'AVANT : llvm-mca 19.1.7 sur le corps de boucle de la source ctr4 (le
   modèle znver4 — le plus proche disponible ; le znver5 n'est pas modélisé
   dans 19.1.7) — Block RThroughput, la pression par port, le goulot NOMMÉ.
2. L'APRÈS : la même analyse sur la variante dérivée — la prédiction
   CONFRONTÉE DANS LES DEUX SENS : la pression AES (FP0/FP1) doit rester, la
   longueur du chemin critique par pli doit diminuer ou être nommée
   inchangée ;
3. AUCUN chiffre llvm-mca ne se publie comme mesure de performance — la
   mesure vit au métal (le runner), l'analyse ne guide QUE la
   transformation.

## 5. Les portes (une pièce sans ses portes NE SE MESURE PAS — la règle W31)

1. **CAVP 20/20** : les vecteurs dorés NIST reconduits INTACTS (aucun
   nouveau tirage), l'octet pour octet, le tag compris ;
2. **PARITÉ FIPS 197 DU SCHEDULE 256/256** (NOUVELLE, l'exigence du prompt
   4) : l'expansion de clé du pilote confrontée au vecteur canonique FIPS 197
   appendice C.3 (AES-256) PUIS à 256 clés aléatoires contre
   AES_set_encrypt_key d'OpenSSL — chaque clé de ronde rk[0..14] octet pour
   octet ;
3. **ROUNDTRIP** : le chiffre déchiffré par EVP, l'identité + le tag ;
4. **SESSION** : la convention recoupée octet pour octet ;
5. **MUTANT REFUSÉ** : la mutation pointée (la première frappe de ronde
   0x040 → 0x048, la convention W31) doit être ATTRAPÉE au premier vecteur —
   une porte aveugle est une porte morte ;
6. **LA BORNE FAIL-CLOSED** : le compteur hors bornes refusé (r15 ≥ 8 → rax
   = -2, le garde-fou d'antan reconduit — vérifié au contrôle négatif
   COMPTEUR-HORS-BORNES) ;
7. **LES SCELLÉS INTACTS** : la notation ymm 7911d03f… INTACTE, le v1
   scellé INTACT, le sceau-I 14/14 avant et après ; les marges vierges, R4/R7
   préservés, AUCUN scellé touché.

## 6. Les mesures

1. **AU BAC** (le silicium Intel Xeon VAES512 du bac — l'ARTEFACT VM
   ~75× D'ANTAN DOCUMENTÉ : la boucle serrée throttlée, JAMAIS une mesure de
   métal nu) : l'avant/après ctr4 → ctr4-mca AU MÊME JOUR, le même process,
   la même convention par-appel (n=20, la pré-boucle d'état rapide, l'EVP
   re-mesuré au même volume) — la comparaison STRUCTURELLE seulement (le
   gain relatif, jamais un absolu publié comme métal) ;
2. **AU MÉTAL** (le runner x86-64 GitHub — la voie W32) : le workflow
   triade-w35-vaes512.yml, workflow_dispatch, l'étiquette AUTOTEST-DISTANT,
   le lanceur étendu (l'empreinte CPU → la construction → LES PORTES au
   silicium de la mesure → les deux sessions de cinq passes, l'ordre roté
   v2 → ctr4 → ctr4-mca → C → EVP → l'analyse recomposée) — la CIBLE
   CIB-AES-512-INTER y vit.

## 7. L'étape de vérification après la campagne (consolidée sur pièces)

1. La recompilation fraîche des pièces au silicium de la mesure, les portes
   re-passées LÀ (jamais héritées du bac) ;
2. L'analyse RECOMPOSÉE PAR SCRIPT (zéro valeur tapée) : médianes, étendues,
   ratios — chaque ratio recomposé de ses opérandes non arrondis ;
3. llvm-mca re-exécuté sur la pièce finale, la prédiction confrontée dans
   les deux sens ;
4. LE VERDICT TEL QUEL : si CIB-AES-512-INTER est manquée, elle est publiée
   manquée avec l'écart exact et la cause nommée ; CIB-AES-512 (≤ 1,05×)
   demeure ce qu'elle est (manquée d'antan) — aucune cible re-tirée.

## 8. Les pièces livrées

`PLAN-W35P4VAES.md` (ce plan, gelé) · `generateur_mca.py` (la transformation
nommée) · `variante-ctr4-mca/` (couloir.S dérivé, couloir.c reconduit,
couloir_mut.S, le pilote) · `parite_fips197.c` (la porte 256/256) ·
`porte_ctr4mca.py` (les portes 1-6, la pièce portes-ctr4mca.json) ·
`mca-avant.txt` · `mca-apres.txt` (les analyses structurelles) ·
`mesure-bac.txt` (l'avant/après au bac, l'artefact VM nommé) · le workflow
`triade-w35-vaes512.yml` + le lanceur métal étendu · `rapport-w35p4vaes.txt`.
