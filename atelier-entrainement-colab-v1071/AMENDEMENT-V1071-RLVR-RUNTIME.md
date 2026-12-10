# AMENDEMENT-V1071 — LES LEÇONS DU PREMIER RUN VIVANT (le RLVR au bord, réparé)

**Le fait** : le premier run vivant de l'étape RLVR (2026-11-29T22:15:30Z, la vague
T4 prise au tireur) s'arrêta ROUGE à l'ETAPE-2 à 22:25:11Z —
`GÉNÉALOGIE-ROUGE : base_model.model.model.layers.0.mlp.down_proj.lora_A.weight
absent du modèle chargé` — alors que 40 370 176 jetons entraînables vivaient AU
MODÈLE (le journal au dossier du maître : lanceur.log, 14 849 o). Le bord mourut
dans la foulée (Colab reprit la VM) ; la vague revint à 22:36:43Z au premier
essai du tireur (gpu-t4-s-usw4a0…) et le run REPARTIT à 23:05:14Z par la voie du
pilote enchaîné. **Aucune recette, aucun hyperparamètre, aucune cible ne change**
(PLAN-V107-RLVR.md GELÉ, le commit b60ae23359 demeure la loi) — les sept leçons
ci-dessous sont des RÉPARATIONS D'IMPLÉMENTATION, le fail-closed tenu partout.

## 1 · LA RECOUPE GÉNÉALOGIQUE — LES TROIS LEÇONS (triade_rlvr.py)

- **La clé du FICHIER contre la clé du RUNTIME** (le rouge de 22:25Z, nommé au
  journal) : au runtime PEFT porte LE NOM DE L'ADAPTATEUR dans ses clés
  (`…lora_A.default.weight`) où le FICHIER (adapter_model.safetensors, la
  généalogie) écrit `…lora_A.weight`. Le témoin est désormais cherché PAR
  CORRESPONDANCE UNIQUE sur la clé runtime (…lora_A.<un seul nom>.weight) :
  zéro ou plusieurs clés = ROUGE — la garde n'est JAMAIS relâchée ; l'orthographe
  d'antan (sans segment) demeure lisible par la même correspondance.
- **Le défaut croisé de dispositifs** (le second rouge, 23:02Z : « Expected all
  tensors to be on the same device, cuda:0 and cpu ») : le continu vit AU GPU,
  les témoins GGUF AU CPU — le poids monté au CPU AVANT la soustraction ; la
  confrontation demeure BYTE-BYTE (le montage ne touche jamais une valeur).
- **Le canari écrit contre la tâche NUE** (le troisième rouge, 23:05Z :
  `KeyError: 'bloc'`) : le canari reçoit la tâche ENVELOPPÉE {genre, id, t,
  notation, empreinte, prompt} — la notation et l'empreinte PORTÉES par la tâche
  même (jamais relues), la violation vise le bloc de la tâche nue au champ 't'.
  Le canari demeure la violation ordonnée REFUSÉE, le juge jamais cru sur parole.

triade_rlvr.py : sha256 v107 (f472c889…) → **v1071
7df138cf2f1729367da54321f4d281db8bb685b5e5c69d426d4972f555b2f75b** ; épinglé à la
cellule LA RECOUPE (les CINQ shas) et au manifeste du kit.

## 2 · LA CELLULE GÉNÉALOGIE PORTE SA DÉPENDANCE (cellule LA GÉNÉALOGIE)

`ModuleNotFoundError: No module named 'gguf'` au premier tour piloté (22:44:16Z) :
la généalogie court AVANT l'ETAPE-0 du lanceur, la seule qui pip-installait. La
cellule installe DÉSORMAIS ELLE-MÊME ce qui manque (gguf, safetensors) — jamais
supposé, jamais différé. (Le run de 22:15Z avait passé la généalogie par la voie
DIRECTE de la session d'avant, qui pip-installait à la main — la voie du pilote
n'avait JAMAIS vécu.)

## 3 · LA DÉRIVE DE DÉPÔT — LE STAGE AU SAUT FINAL (la voie du pilote)

La recoupe de la cellule 4 nomma l'écart au premier tour piloté (22:47Z) : les
QUATRE stages (triade_train.py · triade_fusion_gguf.py · triade_coffre.py ·
lanceur.sh) portaient UN SAUT DE LIGNE FINAL EN TROP par rapport au corps épinglé
des cellules %%writefile (mesuré : triade_train ff19dc41… brut contre
9693580a… attendu ; la lignée du notebook est SAINNE, seul le staging déviait).
**LA CAUSE RACINE** : l'extracteur (`extraire_cellules_v107.py`) écrivait
`"\n".join(lignes[1:]) + "\n"` — le « + \n » doublait le saut final du corps.
L'extracteur est corrigé (plus d'ajout) ; les stages re-stagés BYTE-BYTE ; les
CINQ épingles recoupées VERT (9693580a… · 349b0d95… · c2c405b1… · 4b616c8c… ·
7df138cf…).

## 4 · LE VEILLEUR — LA PIÈCE VIDE (veilleur.py)

Les marqueurs ETAPE (fichiers de ZÉRO octet) ne montaient JAMAIS au Drive :
TÉLÉVERSEMENT-ROUGE à chaque reprise de 5 min (nommé au journal du run 22:15Z,
vécu AUSSI au v1066 — personne ne l'avait nommé). La boucle resumable ne court
pas pour zéro octet, la réponse finale ne vient jamais. La session est close
SANS CORPS (`Content-Range: bytes */0`) — **MESURÉ CONTRE LE VRAI DOSSIER du
maître** (la sonde marqueur-sonde-vide.txt monta, 200, size 0 o, puis fut mise à
la corbeille) : les marqueurs atteignent désormais le dossier. veilleur.py :
sha256 v1066 (78288293…) → **v1071 1a65887918a16547f616d72ce52c8451d79f0fa1f6164276b34d998e744c7ee3**.

## 5 · LA VOIE DU PILOTE — LE PREMIER PASSAGE VIVANT

Le run de 22:15Z était né de la voie DIRECTE (execs manuels + pip à la main +
lancement manuel du lanceur — les marqueurs CELLULE-* absents le disaient) ; la
voie du pilote enchaîné (pilote_tour_v107.py, la boucle idempotète) vivait son
PREMIER passage : les leçons 2 et 3 furent nommées par lui, aux marqueurs, au
journal — le dessein tenu (chaque écart nommé, jamais maquillé).

## 6 · LE JETON HF AU BORD (le débit, jamais bloquant)

Le jeton HuggingFace du maître (Hugginface.txt, éprouvé whoami VERT à l'Entrée
470) fut posé au bord à 22:44Z (hf-token.txt, 37 o — jamais affiché) : le modèle
de base se téléchargea AUTHENTIFIÉ (la voie anonyme d'antan : ~15-19 min vécus au
run de 22:15Z — le mécanisme v1065 n°1 reconduit, cette fois tenu).

## 7 · LA REPRISE TENUE (la loi des marqueurs)

La cellule LE LANCEMENT rouvrit la marche DEUX fois par son tri des marqueurs
(23:04Z, 23:07Z) : le marqueur ROUGE détruit, le lanceur relancé, l'ETAPE-0/1
sautées (leurs pièces au bord), l'ETAPE-2 reprise au modèle en cache. La marche
poursuivit à 23:08Z — la génération au gré, les jugements, le SFT de la ronde 1
(perte 0,1593 → 0,0717), la ronde 2 ouverte.

---

**Le gel demeure** : PLAN-V107-RLVR.md (b60ae23359) — le corps §1-§7 inchangé ;
les cibles §5 demeurent la loi. Le présent amendement est le certificat des
réparations d'implémentation du premier run vivant, chacune nommée au journal du
bord et mesurée AVANT la relance (la sonde de la pièce vide contre le vrai
dossier ; les cinq épingles recoupées VERT au bac avant la poussée).
