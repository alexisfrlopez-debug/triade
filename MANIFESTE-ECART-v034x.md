# LE MANIFESTE DE L'ÉCART v0.34.x — ce que la prochaine édition devra porter

**29/11/2026 — rédigé au labo sur l'ordre du maître (« pousse la feuille de route
post entrainement », la suite de l'Entrée 461/469).** La dernière édition
PRODUITE demeure **v0.33.1** (26/11 21:23Z, W28CORRIGE, commit fe0f6f6) ; la
chaîne v0.32.0/v0.33.0/v0.33.1 attend la commande du maître ; la dernière
MINTÉE demeure **v0.31.0** (record Zenodo 24545339). Ce manifeste consigne
**L'ÉCART INTÉGRAL** que l'édition v0.34.x devra porter — aucune pièce oubliée,
l'inventaire vérifiable au worklog du dépôt (les Entrées 440 à 470).

---

## 1. L'ÉCART DEPUIS v0.33.1 (l'inventaire intégral)

1. **LA VAGUE 29 CLOSE** (l'Entrée 442) — les SIX ateliers exécutés :
   `w29cout` · `w29decco` · `w29expandeur` · `w29famille` · `w29moteur` ·
   `w29vaes512` (les plans gelés PLAN-W29*.md au dépôt, les rapports aux
   ateliers).
2. **LES ATELIERS COLAB v100 → v105** (les Entrées 443-459) — le kit
   campagne 0-clic (la GUI retirée, le retour au coffre automatique, les deux
   bords CPU/GPU), **LES DIX TERRAINS** (1 : la fenêtre d'autorisation →
   10 : le format « probs »→« top_logprobs » à b12823), le pilote
   google-colab-cli, **LE PILOTE ENCHAÎNÉ** (le runtime exécute le notebook
   lui-même — nbconvert détaché, le bac renouvelle le bail et observe), le
   kit poste v100→v102 (le moteur bivalent).
3. **LA CAMPAGNE 105 CLOSE — LA LIGNE DE BASE** (l'Entrée 459) : ÉDITER
   17/18 (CIB-EDIT-FAISAB TENUE, médiane 43) · AJOUTER 14/18
   (CIB-ADD-STRUC MANQUÉE) · FAMILLE 64/128 (MD5 T 64/64 · SHA-256 K 0/64) ·
   le canari refusé au masque — contre le 0/18 · 0/18 · 0/128 du v104.
   Preuves : preuves-campagne-20261128T104037Z.zip au /test du coffre.
4. **LE KIT D'ENTRAÎNEMENT v106 → v1063 + LES TERRAINS 11/12/13** (les
   Entrées 460-464) : QLoRA SFT sur les verts du corpus v2.1 (NF4 fp16, r16
   α32 dropout 0,05 aux sept projections, lr 1,5e-5 cosine, 3 époques,
   batch 1×4, la perte sur la réponse seule) ; le terrain.11
   (logits_to_keep + la CE par tronçons — la copie fp32 des logits pleins
   décomposée) ; le terrain.12 (l'autocast fp16 du pas — le chemin fp32 de
   peft décomposé, la preuve au bac en quatre passes) ; le terrain.13 (le
   repli du plan § 7 : l'exclusion NOMMÉE de ajouter-v3-i26111705-t1 seul,
   la marche 48 pas / 12 pas d'optimiseur).
5. **LES NOTEBOOKS v1061 → v1066** (les Entrées 460-467) : la cane
   fail-closed NOYAU-SALE, la VIVANTE → la MANUELLE, **LA ROUTE COFFRE PAR
   L'API** (le fait du compte Colab autre — aucun montage Drive, le jeton
   relais, le veilleur resumable par morceaux de 64 Mio prouvé au bac, la
   reprise réécrite).
6. **LE RUN v1066 — LE PREMIER MODÈLE ENTRAÎNÉ AVEC TRIADE** (l'Entrée
   467 portée) : le continu SFT→DPO (le corpus v2.1 : 127 lignes, 48 paires
   DPO, les gates 1/2/3), la fusion (échelle 2,0, AUDIT écart 0,0), **LES
   GGUF au /test du coffre** (Q6_K 6 254 199 456 o sha256 2e295360… · Q4_K_M
   4 683 074 208 o sha256 e78af51a… + le manifeste) — le run au compte du
   GPU gratuit, les sorties console au /test/Training.
7. **LA PIÈCE LORA + LA BATTERIE POST v1067 — LA VALIDATION** (l'Entrée
   468 portée + **L'ENTRÉE 469**) : adapter-dpo-v1-lora.gguf (le f16 exact,
   l'échelle au runtime) ; LA BATTERIE POST CONDUITE DEPUIS LE BAC (le
   pilote enchaîné reconduit, la VM triade-batterie, LA LOI 0 CLIC TENUE) :
   **LA LIGNE EXACTE DE LA PRÉ** — ÉDITER 17/18 (médiane 42,5) · AJOUTER
   14/18 · FAMILLE 64/128 · LE CANARI REFUSÉ AU MASQUE ; la comparaison
   consignée (rapport-comparaison-v1067.txt au /test) ; les preuves
   preuves-campagne-20261129T092918Z.zip (sha256 86b88b29…).
8. **LE REGISTRE RÉPARÉ** (l'Entrée 469) : les Entrées 466-468 citées par
   les pièces, jamais consignées (la session les écrivit perdit son
   contexte) — la substance portée SUR PIÈCES à l'Entrée 469.
9. **LE REPO HUGGINGFACE — L'EXIGENCE 2 DE LA FEUILLE DE ROUTE PORTÉE**
   (l'Entrée 470) : `aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1`
   PUBLIC — les DEUX quants GGUF + l'adaptateur LoRA + la carte du modèle +
   les manifestes de provenance (11,02 Go au total, les empreintes
   recoupées au manifeste du coffre avant la montée).

## 2. LES TROIS PACKS DE L'ÉDITION v0.34.x (la chaîne consignée)

- **LE PACK COMPLET** (TRIADE_complet_v0.34.x.zip) : le manuscrit, la
  spécification, le Livre du Coffre, les preuves et calculs, la
  présentation — les ÉCARTS ci-dessus portés aux chapitres respectifs.
- **LE PACK SOUMISSION** (TRIADE_soumission_v0.34.x.zip) : la version
  article (l'IMRaD de la vague 28 + la campagne d'entraînement vécue : la
  méthode, les terrains 1→13, la ligne de base 105, le run v1066, la
  batterie pré/post, la comparaison).
- **LE PACK PRÉSENTATION** (TRIADE_presentation_v034x.zip) : les diapos
  portant la mesure (la batterie), le premier modèle entraîné, le repo
  HuggingFace.

## 3. TRIADE-TRAIN v1.1.0 (la montée de l'œuvre séparée)

Le pack d'entraînement LLM TRIADE-TRAIN v1.0.0 (record 24495492) attend sa
montée **v1.1.0** : **LES QUATRE SCRIPTS** (triade_train.py ·
triade_fusion_gguf.py · triade_coffre.py · lanceur.sh — byte-byte le kit
v1063) **+ LE NOTEBOOK v1066** (la route coffre par API) + le bilan des
terrains 11/12/13 + la recette DPO vécue (48 paires, les gates) + la
référence au repo HuggingFace (l'artefact publié).

## 4. LA VOIE DE MINTING (la loi du terrain, inchangée)

La voie API Zenodo demeure **FRAPPÉE AU 403 IP depuis le bac** (mesurée à
l'Entrée 461, re-testée le 29/11 au audit du v1066) — le token est HORS DE
CAUSE. **LE POUSSEUR AU POSTE DU MAÎTRE DEMEURE LA SEULE VOIE DE MINTING** :
les packs générés au coffre (le /livrables), le maître les tire et les
monte à Zenodo (la chaîne des records : DEPOTS.jsonl au dépôt — 13 entrées,
la dernière v0.31.0 = 24545339). Le pousseur-zenodo-v100 (l'atelier au
dépôt) prépare la commande.

## 5. L'ORDRE PROPOSÉ (à la commande du maître)

1. La génération v0.34.x au labo (les trois packs + le TRIADE-TRAIN v1.1.0)
   — les empreintes consignées, les LISEZMOI-livrables-v0.34.x posés.
2. La vérification (le rapport_verification_v0.34.x.txt — la recoupe de
   chaque pièce).
3. Le dépôt au /livrables du coffre.
4. LE MINTING PAR LE MAÎTRE au poste (la voie API morte depuis le bac).
