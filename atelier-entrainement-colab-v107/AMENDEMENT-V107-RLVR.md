# AMENDEMENT-V107-RLVR — L'ÉTAPE RLVR AJOUTÉE AU KIT (la boucle au juge au bord)

**29/11/2026 — rédigé au labo sur le gel du plan (PLAN-V107-RLVR.md, sha256
f9de8914e851fc950cc60a809833c82d4650507a6baa0f2b0fc8d493e6c33d21, le commit
git b60ae23359 AVANT toute mesure — la loi du plan gelé).** Le présent
amendement AJOUTE l'étape RLVR au kit v1063 (les ONZE pièces byte-byte) et
nomme TOUS les gestes du séquenceur — le précédent du v1065 tenu (« LE
SÉQUENCEUR SEUL ÉVOLUE — les TROIS scripts Python demeurent BYTE-BYTE »).

## 1. L'ÉTAPE AJOUTÉE : triade_rlvr.py (LA BOUCLE AU JUGE)

LA RECETTE (le plan gelé § 3, la lettre) : générer → juger → récompenser la
réponse conforme AU SCHEMA.

- **LE JUGE** : le harnais de la batterie LUI-MÊME — le kit v102 (l'ID épinglé
  `1eEBGMND8d9pB2-41ybyXmoNpTdg-pkRz`, sha256 `60962d74a06476b5746112d66ac94edfdf5f8b19d475cda30f5efe7e05d431b7`,
  recoupé AU COFFRE avant la marche) ; les fonctions VERBATIM du moteur
  (moteur_campagne.py INTACT au manifeste du kit) : `prompt_tache` /
  `prompt_ajouter` (les gabarits), `valider` + `expander` (la validation
  client, le round-trip keystone↔capstone), `valider_schema_client` + la boucle
  du juge D264 (`expandeur_add.py` INTACT à `9fc325e2…` — JUGE-MODIFIÉ le
  refus au chargement) ;
- **LA BASE** : adapter-dpo-v1 — le continu du run v1066, porté par LA
  GÉNÉALOGIE (le § 2 ci-dessous) ;
- **LE CORPUS** : les 18 tâches ÉDITER (taches-edition.json, l'ordre du
  fichier gelé) + les 18 pointeurs AJOUTER (les fixtures du juge D264, la
  graine 20261124 — jamais re-tirées) ; L'OVERLAP NOMMÉ (le plan gelé § 3,
  l'Entrée 462) : les cibles d'éval SONT le corpus d'entraînement —
  l'affinage apprend la NOTATION, l'éval mesure les ÉDITS ; le journal porte
  la colonne EXACT (l'expansion == la ligne canonique ET l'offset == l'attendu)
  À CÔTÉ du verdict de l'instrument, jamais à sa place ;
- **LA GÉNÉRATION** : K=4 échantillons par tâche et par ronde, AU GRÉ
  (température 0,8, top-p 0,95, ≤ 320 jetons, l'enveloppe de chat du modèle
  — tt.enveloppe VERBATIM), JAMAIS le masque de bits : la politique doit
  APPRENDRE la forme, le juge la mesure ; la graine CONSIGNÉE par tâche et
  par ronde (20261129 + 10000·ronde + index ; + 100000 pour la passe de
  réparation) — le gré reproductible ;
- **LA RÉPARATION** (la lettre du protocole OPT-16/D264) : une tâche sans
  gagnant a UNE passe de réparation (le refus EXACT réinjecté au prompt,
  K=2 échantillons, UNE seule) ;
- **LA RÉCOMPENSE** : le verdict du juge (VERT = conforme au schéma, la
  réponse devient la matière) ; PARMI LES GAGNANTS JUGÉS, LE PLUS COURT
  devient l'exemple SFT (la cible CIB-EDIT-AMORTI ≤ 150 nommée par le plan
  gelé § 2 — le choix CONSIGNÉ, jamais caché) ;
- **LES PAS** : 2 RONDES de [générer → juger → 1 époque SFT des gagnants]
  (lr 1,5e-5 cosinus, lot 1×4, la perte sur la réponse seule — la machinerie
  `logp_completion`/`boucle_pas`/`fabrique_calendrier` de triade_train.py
  BYTE-BYTE importée) ; PUIS les CONTRE-EXEMPLES : les PAIRES NÉES DU JUGE
  (choisie = le gagnant le plus court, rejetée = le refus de la MÊME tâche à
  la MÊME ronde) — 1 époque DPO (β = 0,1, lr 5,0e-5, la référence = la
  politique à L'OUVERTURE du pas, les log-probs de référence TOUS calculés
  avant le premier pas d'optimiseur — l'instrument à l'ouverture −ln(0,5)
  exigé) ;
- **LES ADAPTATEURS POSÉS** : adapter-rlvr-r1, adapter-rlvr-r2 (les
  intermédiaires) puis adapter-rlvr-v1 (le final — le pas des
  contre-exemples inclus).

## 2. LA GÉNÉALOGIE DE LA BASE (la cellule du notebook, AVANT le lancement)

Le PEFT adapter-dpo-v1 ne vivait qu'au bord perdu du run v1066 ; la pièce
consignée est LE F16 EXACT (adapter-dpo-v1-lora.gguf, 80 767 776 o, sha256
`db257b09b93a97de1711686d859988bc7d162bdd8f321297be0f5f7da25cda73`, au /test
du coffre ET au repo HuggingFace). LA GÉNÉALOGIE : la conversion inverse
GGUF LoRA → répertoire PEFT (392 tenseurs = 28 couches × 7 projections × 2,
le mapping `blk.{i}.attn_q.weight.lora_a` → `…self_attn.q_proj.lora_A.weight`
et ses sept), les valeurs F16 EXACTES montées au fp32 (les maîtres de
l'optimiseur — le terrain.12), adapter_config.json (r=16, α=32 → l'échelle
2,0 AU RUNTIME, JAMAIS cuite — la même que la fusion, l'audit écart 0,0) ;
SIX témoins relus du safetensors ÉCRIT et confrontés au GGUF (byte-byte,
0 élément divergent) ; au chargement vivant, triade_rlvr.py recoupe encore
six témoins du modèle chargé contre la pièce (écart 0.0 — GÉNÉALOGIE-ROUGE
le refus). La conversion est UNE CELLULE du notebook (numpy pur — aucun
torch requis), sa source vérifiée au labo sur la pièce même.

## 3. LE SÉQUENCEUR ÉVOLUÉ (lanceur.sh — les changements NOMMÉS)

- n°1 : ETAPE-0 porte AUSSI les dépendances du juge (llguidance, tokenizers,
  keystone-engine, capstone) — le juge vit au bord ;
- n°2 : ETAPE-2 = triade_rlvr.py (le SFT+DPO du v1063 n'y court PAS : la base
  est le continu, le plan gelé § 3) ;
- n°3 : ETAPE-2B NOUVELLE : LA PIÈCE — adapter-rlvr-v1 converti au GGUF LoRA
  par convert_lora_to_gguf.py (llama.cpp au commit consigné à la config ;
  JAMAIS --lora-scaled : l'échelle vit au runtime) PUIS TÉLÉVERSÉ au /test du
  coffre par triade_coffre.py (BYTE-BYTE) — LA LOI DU PLAN GELÉ § 4 : l'œuvre
  téléversée AVANT l'éval ; le manifeste du retour (coffre-manifeste-gguf-v1.json)
  porte l'ID Drive — la cellule LA BATTERIE (v108) y lit l'ID épinglé et tire
  la pièce AU COFFRE (la relecture intégrale, la recoupe sha256 byte-byte) ;
- n°4 : ETAPE-3 (LA FUSION) ABSENTE v107, NOMMÉE : triade_fusion_gguf.py
  demeure au bord BYTE-BYTE mais ne court PAS — il fusionne ADAPT =
  adapter-dpo-v1 sous le NOM_BASE « Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1 »
  (l'identité du run v1066 : les noms sont la loi, jamais mensongers) ; la
  fusion du v107 attend LA COMMANDE DU MAÎTRE (la montée HF v2 suit la
  batterie v108 — la chaîne § 6 du plan gelé) ;
- n°5 : le zip des pièces (v1065 n°3 reconduit) porte les pièces RLVR
  (rapport-rlvr-v1.txt, journal-rlvr-v1.json, config, manifeste du retour) +
  les adaptateurs adapter-rlvr-*.

## 4. LES GARDES RECONDUITES (le plan gelé § 4)

- LA CANE NOYAU-SALE : le pic CUDA du processus mesuré AVANT la marche
  (> 512 Mio = NOYAU-SALE, le refus — le redémarrage d'abord) ;
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True au lanceur (le terrain.12) ;
- LE CANARI avant CHAQUE phase (avant chaque ronde) : les QUATRE mutants du
  juge D264 REFUSÉS AU PREMIER TOUR (la classe nommée à la première
  conversion — ID-INCONNU et EXPANSION-DIVERGENTE sont réparés ensuite par le
  protocole même : la réparation est le dessein, le refus du premier tour est
  le canari) + les DEUX violations d'édition (op hors enum, offset hors
  plage — SCHÉMA-VIOLÉ) ; une violation passée = CANARI-INFIDÈLE, la session
  invalidée fail-closed ;
- LE MANIFESTE DU JUGE recoupé AU CHARGEMENT (mc.manifeste — les 25 pièces
  byte-byte, JUGE-MODIFIÉ le refus) ;
- EXEMPLE-LONG-OOM / MAX_DUR : le refus nommé (les séquences v107 sont
  courtes, ≤ ~700 jetons — la garde demeure, jamais retirée) ;
- LA COMPARAISON : la ligne de référence = LA POST v1067 (17/18 · 14/18 ·
  64/128) — AUCUNE re-mesure de la ligne, la batterie v108 suit sur le MÊME
  instrument (kit v102 INTACT, le mode B au nprobs 64, bartowski Q6_K + le
  --lora de la pièce, l'échelle 2,0 au runtime).

## 5. L'INVENTAIRE (les sha256 des pièces nouvelles)

(le manifeste du kit v107 porte la table intégrale — les ONZE pièces du v1063
byte-byte + le plan gelé + le présent amendement)
