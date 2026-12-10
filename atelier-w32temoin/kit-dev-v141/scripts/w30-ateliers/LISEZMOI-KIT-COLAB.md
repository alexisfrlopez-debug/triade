# LE KIT COLAB DES BRAS OPEN-WEIGHTS — LA CAMPAGNE CROSS-FAMILLE (W30FAMILLE, l'Axe 2)

La commande du maître portait les familles : GLM/Z.ai (la famille vivante — le bras
mesuré au bac) · Qwen2.5-Coder (la famille entraînée — le GGUF au coffre) · une
open-weights tierce (CodeLlama-7B ou StarCoder2-7B). LE BAC NE PORTE PAS LES BRAS
LOURDS (2 vCPU) — les bras open-weights vivent AU COLAB du maître, le T4 gratuit
les porte (la campagne v100→v105 le prouva : le budget tenu au T4, 12,8-13,3 Gio).

## La voie (au Colab, ~20 minutes par bras)

1. Monter le Drive (les GGUF y vivent : Q4_K_M 4,7 Go — le Triade-SFT-DPO-RLVR-v2 ;
   pour la famille tierce : télécharger du HuggingFace le GGUG instruct correspondant
   — CodeLlama-7B-Instruct ou StarCoder2-7B, quantisation Q4_K_M) ;
2. Bâtir llama.cpp (la cellule unique : clone + cmake -DGGML_CUDA=ON + make -j) ;
3. Lancer le serveur : `./llama-server -m <gguf> --port 8000 -c 4096` —
   le serveur rend le champ `usage` (prompt/completion tokens) à CHAQUE appel :
   le budget `usage` natif du protocole vit au OpenAI-compatible endpoint ;
4. Exécuter la grille : `python3 grille_crossfamille.py --famille <nom>` avec
   la variable d'environnement `CROSSFAM_ENDPOINT=http://localhost:8000/v1`
   (le client ci-dessous), le journal `journal-crossfamille-<famille>.jsonl`
   AU DRIVE (append-only, la graine et l'ordre canonique reconduits) ;
5. RAPPORTER le journal au /test du Drive — le bac recomposera les tableaux
   (faisabilité, médianes, tours, l'IC bootstrap 95 % et le Fisher exact
   contre le bras GLM).

## Les mesures par famille (l'AXE 2 de l'évaluation)

- le taux de réussite aux 18 tâches (l'OPT-16, la graine 20261117, l'ordre
  jamais re-tiré) ;
- le coût tokens médian par changement validé (le budget `usage` natif) ;
- le nombre de tours de réparation ;
- la faisabilité avec l'IC bootstrap 95 % (la comparaison au bras GLM :
  Fisher exact) ;
- les EMPREINTES du modèle exact (tokenizer.json, config.json — l'évaluation
  l'exige : le checkpoint EXPOSÉ pour les open-weights, nommé à l'inverse
  du bord GLM).

## La frontière (jamais habillée)

Un modèle 7B instruct open-weights PEUT échouer aux tâches OPT-16 plus que
le bras GLM — le résultat sera publié TEL QUEL : la campagne cross-famille
mesure la CAPACITÉ DE CHAQUE FAMILLE à la notation, l'échec d'une famille
est une DONNÉE, pas un échec de la méthode (le harnais fail-closed rend son
verdict nommé par refus).
