# LE RUNBOOK SFTDPO — LE MODÈLE FINE-TUNÉ v2 (Triade-SFT-DPO-RLVR-v2) — LA PRIORITÉ : LES QUATRE LIGNES MANQUÉES
(le prompt 4 de la vague 31 ; le présent runbook est AUTONOME : une session
neuve le lit et conduit le run au complet — le contexte vit ici et au dépôt)

## 0 · CE QUE LE RUN MESURE (l'objectif, la loi)

LES QUATRE LIGNES manquées publiées sur le modèle fine-tuné v2 : ÉDITER · AJOUTER (CIB-ADD-STRUC ≥ 15/18 — le v109 rendit 14/18) · AMORTI (CIB-EDIT-AMORTI ≤ 150 — le v109 rendit 426,6) · FAMILLE ; les jambes OPT-21 au même serving (a standard · b grammaire · c cache par bloc, cached_tokens · d combinés) sont LA VOIE des objectifs — le plan gelé PLAN-OPT21.md §5, la pièce du kit.

La grille : les 18 tâches d'édition OPT-16 à la graine 20261117, l'ordre
canonique JAMAIS re-tiré, le schéma fermé D264, la boucle ≤ 3 tours, le
budget `usage` natif journalisé — la mécanique du dépôt git importée
byte-byte (le kit au /livrables du coffre, l'empreinte ÉPINGLÉE :
sha256 4a52f1d464b866b31fd9ef03f8eed62c317e6434748fb6f8a57ccaa747fc9704, id Drive 1Vg-5ObQBs43GbciE2anxwBXenSz3QORo). Le modèle servi :
bartowski/Qwen2.5-Coder-7B-Instruct-GGUF · Q6_K (6,25 Gio) ; adapter-rlvr-v2-lora.gguf (161 Mo) du repo HuggingFace PUBLIC aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-RLVR-v2 — sha256 659a673e604d… (ÉPINGLÉ, recoupé au chargement) ; le serving : la base Q6_K + --lora de la pièce, JAMAIS --lora-scaled (l'échelle 2.0 au runtime, alpha 32 / r 16).

## 1 · LA VOIE CLI (la sandbox conduit, PAR TRANCHES — la voie première)

LA LEÇON DU BAC : les processus d'arrière-plan MEURENT au bac — le run ne vit
pas d'un trait local. Le runtime Colab (assigné au nbh persistant,
work/bras-colab-w31/nbh-sftdpo.txt) vit ENTRE les tranches, la campagne
court DÉTACHÉE AU BORD, et chaque verbe du pilote fait UN geste borné
(≤ ~9 min — la fenêtre du bac).

LES PRÉREQUIS au labo (une session neuve les vérifie AVANT tout geste) :
```
1. le dépôt cloné :       python3 scripts/git_clone.py   (→ /home/z/my-project/depot)
2. les jetons au labo :    work/jeton_colab.json (le jeton Colab — rafraîchi par le
                          pilote lui-même ; si absent : le pilote le dit JETON-COLAB-ABSENT,
                          la commande du maître « consentement » y pourvoit, une fois)
                          work/tokens/oauth_token_relais.json (le relais Drive)
3. les notebooks bâtis :  work/bras-colab-w31/Campagne-BrasColab-W31-sftdpo-VIVANTE.ipynb
                          (les HUIT cellules autonomes à fichiers d'état)
```
LE PILOTE : depot/atelier-brcolab-w31/pilote_bras_colab.py — les verbes, dans
l'ordre (chaque tranche bornée par --minutes, la vague T4 tentée DEDANS, chaque
refus NOMMÉ au journal work/bras-colab-w31/journal-pilote-sftdpo.jsonl) :
```
cd /home/z/my-project
python3 depot/atelier-brcolab-w31/pilote_bras_colab.py lancer   --famille sftdpo --minutes 8.8
python3 depot/atelier-brcolab-w31/pilote_bras_colab.py servir    --famille sftdpo --minutes 8.8
python3 depot/atelier-brcolab-w31/pilote_bras_colab.py campagne  --famille sftdpo --minutes 8.8
python3 depot/atelier-brcolab-w31/pilote_bras_colab.py poller    --famille sftdpo --minutes 8.5
python3 depot/atelier-brcolab-w31/pilote_bras_colab.py clore     --famille sftdpo --minutes 8.8
```
· « lancer » — LA VAGUE T4 (chaque refus nommé ; si la tranche close sans
  assignation : RELANCE « lancer », la vague reprend — la vague GPU du bord
  peut durer des heures, les relances sont la voie) + le notebook porté + les
  cellules 1-3 (le poste, les deps, le kit au coffre) ;
· « servir » — les cellules 4-5 : le GGUF (la pièce lora pour la famille
  fine-tunée) + le serving llama.cpp (--cache-reuse + la porte de parole) ;
· « campagne » — la cellule 6 : LE LANCEUR DÉTACHÉ au bord (secondes) ;
· « poller » — le journal de la campagne lu au bord (le verdict ENCOURS/FINI/
  ROUGE ; reprendre « poller » autant de tranches que la campagne dure) ;
· « clore » — les cellules 7-8 (LE RETOUR au /test du coffre + le bilan) + LE
  RAPATRIE au labo + LA DÉSASSIGNATION (l'hygiène).
La cellule 6 BIS (L'ATTENTE) est sautée par le pilote — elle vit au notebook
pour le run à la main.

## 2 · LA VOIE À LA MAIN (le maître conduit — le notebook VIVANT)

Le notebook vit au /livrables du coffre Drive :
**Campagne-BrasColab-W31-sftdpo-VIVANTE.ipynb** (id Drive 1uDK9LhxsJWQOQRMfsOrge4Ngu5MX-5R3, sha256 ddf5d391e79838a9…).
La voie : ouvrir le notebook depuis le Drive (Open with Colab), le runtime
**GPU (T4 ou mieux)** au sélecteur — **Exécution → Tout exécuter** — C'EST
TOUT : le kit se tire lui-même au coffre (le relais embarqué), la campagne
court détachée au bord, LA CELLULE 6 BIS VEILLE à sa fin, les preuves
montent SEULES au /test du coffre (recops byte-byte) et le rapport du poste y
va avec. Le T4 gratuit porte le bras (le budget tenu au v100→v105 le prouva :
12,8-13,3 Gio < 14,56 Gio).

LE TPU ? **NOMMÉ IMPOSSIBLE** : llama.cpp n'a pas de backend TPU (le GGUF
sert sur CUDA ou CPU — jamais sur le TPU du bord) ; un serving TPU exigerait
un autre moteur (HF + PyTorch-XLA) et casserait le protocole gelé (le budget
usage natif du kit). Les voies vivantes : **T4 · L4 · A100** (le sélecteur de
runtime, la garde GPU de la cellule 1 accepte tout CUDA) ou le bord CPU
(lent, la campagne y vit en heures — jamais conseillé pour la v2 Q6_K).

## 3 · LA VÉRIFICATION (le bac recompose — zéro valeur tapée)

Les pièces attendues au /test du coffre (la cellule 7 les dépose) :
`preuves-openweights-sftdpo-*.zip` (le zip : resultats-sftdpo.json +
manifeste-sftdpo.json + journal-crossfamille-openweights.jsonl + journal-
campagne.txt + resultats-jambes-sftdpo.json + gate-jambes-sftdpo.json +
journal-jambes-sftdpo.jsonl + l'horloge) et `rapport-poste-w31-sftdpo-*
.txt`. La recomposition au labo :
```
python3 scripts/recomposer_bras_colab.py --famille sftdpo
```
— le taux aux 18 · les médianes · les tours · l'IC bootstrap 95 % (graine
20261201) · LE FISHER EXACT contre le bras GLM (le canon 17/18 vs 7/18 →
p = 0,000 945 rejoué AVANT tout rapport) · le contraste H7 · le drift du
canary. Les jambes : resultats-jambes-sftdpo.json porte les QUATRE bras
(a/b/c/d) avec amorti NOMINAL et EFFECTIF (le cache déduit) + les Fisher
(a) vs (c) et (b) vs (d) — la recomposition de la table des lignes.

## 4 · LA LOI (jamais habillée)

· fail-closed partout : un refus est NOMMÉ (GPU-ABSENT, KIT-DIVERGENT,
  BORD-MUET, CAMPAGNE-ROUGE, JAMBES-PIÈCE-ABSENTE…) et ARRÊTE la marche —
  jamais contourné silencieusement ;
· AUCUN chiffre fabriqué au bac : tout se recompose des pièces (le Fisher,
  l'IC, les médianes) ; le canon se rejoue avant tout rapport ;
· l'échec d'une famille est une DONNÉE (le 7B instruct PEUT échouer aux
  OPT-16 plus que le bras GLM — publié TEL QUEL) ;
· le /test du coffre n'est JAMAIS touché par un geste du bac — la cellule 7
  du bord seule y dépose ; le labo y LIT ;
· le dépôt git public ne porte AUCUN identifiant — les jetons vivent au labo ;
· la cible ≤ 150 JAMAIS re-tirée ; la graine 20261201 du bootstrap consignée ;
· les registres (worklog + REPRISE + OU-TROUVER) reçoivent l'entrée du run au
  git push qui suit — le coffre est PATCHÉ au jeton relais.

## 5 · L'ÉTAT DU RUN (les tranches vécues — tenir à jour en conduisant)

À remplir par la session qui conduit (chaque tranche une ligne, l'horloge à
l'appui — jamais réécrites) :
```
[ ] lancer   — vécu à __:__Z · vague passée à la tentative __
[ ] servir   — vécu à __:__Z · le GGUF Q6_K (6,25 Gio) · le serving sain au port __
[ ] campagne — vécu à __:__Z · le pid du lanceur détaché __
[ ] poller   — vécu de __:__Z à __:__Z (les tranches __ à __) · code final __
[ ] clore    — vécu à __:__Z · les pièces __ · la désassignation VERT
[ ] la recomposition au bac : vécue à __:__Z · les lignes __
```
