# PLAN-W35P5MURS — LA DÉCOMPOSITION SUPPLÉMENTAIRE DU MUR FORMEL + LES KITS
MATÉRIELS (le prompt 5 de la vague 35)

**Gelé par hash. L'EXPLORATION du générateur (la dérivation des dix
modèles-paires) précéda le gel — nommé, jamais caché ; le gel précède TOUT
run de vérification et TOUTE mesure. Les cibles ne sont pas re-tirées :
INCOMPLETE demeure INCOMPLETE (la frontière EST le résultat — la doctrine
v0.39.0).**

## 1. L'objectif

Convertir les lignes EN ATTENTE en preuves — le prompt 5 : (a) tenter la
décomposition de lemmes supplémentaire pour rester sous 12,7 Go (le mur
Tamarin L1a/L2) ; (b) les kits matériels prêts AU GESTE DU MAÎTRE (fence.i
RV64, compteur NV, dudect n≥10 × ≥2 machines, bascule concurrente, Loupe
3ᵉ machine) ; (c) dériver les statuts de PREUVES-STATUTS.json depuis les
pièces.

## 2. La décomposition par sous-ensembles d'éléments détenus (la stratégie
   nommée par le prompt)

LA SOURCE : CF3-v3d.spthy (la décomposition d'antan : L1a au mur, L1c et L2a
vérifiés). LA DÉRIVATION (generateur_paires.py, programmatique) : DIX
modèles-paires CF3-v3e-paire-ij.spthy — dans chaque paire {i,j}, seules les
DEUX positions restent fuitables (PartSurMedia émis pour i,j seulement à la
migration CF1→CF2) ; les huit reconstitutions exigeant une position retirée
sont MORTES DE FAIT ; le lemme-paire [use_induction] :

    lemma l1e_paire_ij [use_induction]:
      "All p #n #k. PhraseVivante(p) @ #n & K(p) @ #k ==> F"

— l'impossibilité À DEUX PARTS (la garde PhraseVivante reconduite de L1a
EXCLUT les parts elles-mêmes : une part fuitée est sujette à K, ce n'est pas
une phrase — la première formulation sans garde fut FALSIFIÉE en 2 pas par
K(x1), la faute nommée au rapport, corrigée à la garde).

LA COMPOSITION (l'argument consigné, le lemme vit au kit du maître) : la
conjointe des dix impossibilités-paires ⇒ dans le modèle entier, K(une
phrase) exige ≥ 3 parts tenues ⇒ l'unique source de Out(phrase) est une
règle de reconstitution (chacune en exige trois) ⇒ L1a. Le sous-ensemble
EST un espace strictement plus petit que l'essai direct (deux fuites
possibles contre cinq) : la décomposition attaque l'explosion de la
recherche arrière à sa cause.

## 3. Le vécu au bac (honnête, le mur est le résultat)

- LA CHAÎNE VIVANTE AU BAC : Tamarin 1.12.0 + Maude 3.4 installés en espace
  utilisateur (binaire statique + paquets dpkg -x, la procédure consignée) ;
  LE REJEU L3 : « absence_de_destruction_par_corruption : verified (1122
  steps) » — LE VERDICT ET LE COMPTE DE PAS IDENTIQUES au publié v0.39.0
  (la sixième environment : bac 29,7 s → Colab 46,96 s → A100 → … → bac
  W35). LA FRONTIÈRE SE RECOMPOSE.
- LE LEMME-PAIRE 12 AU MUR DU BAC : exit 251 (la signature mémoire de
  Tamarin) sous ulimit -v 3,5 Gio — le bac 4 Gio ne franchit pas même le
  sous-espace ; les neuf paires restantes sont ISOMORPHES par symétrie des
  positions (l'argument consigné, chaque paire courue au geste du maître —
  jamais une symétrie habillée en preuve).
- INCOMPLETE DEMEURE INCOMPLETE : la décomposition est LA VOIE livrée au
  maître (la machine 25,5 Go ou le Colab 12,7 Go), pas un verdict déclaré.

## 4. Le kit du maître (le geste qui lève)

1. LA MACHINE 25,5 Go (ou le Colab 12,7 Go) : courir les DIX paires
   (consigne : `for ij in 12 13 14 15 23 24 25 34 35 45 : tamarin-prover
   --prove --lemma=l1e_paire_$ij CF3-v3e-paire-$ij.spthy`, budget 600 s,
   ulimit -v RAM−1,5 Gio, chaque sortie brute consignée) ; si les dix
   vérifient : LA COMPOSITION courue au modèle entier (le lemme L1a
   original + l'argument) ; si une paire bute : la frontière gagne son
   point, publiée telle quelle.
2. LES KITS MATÉRIELS (les consignes d'antan, prêts — le geste du maître
   uniquement, le labo ne touche jamais le matériel réel) : fence.i sur
   RV64 physique (le kit riscv/ du dépôt) ; le compteur NV (TPM/RPMB —
   quatre refus nommés + nominal + invariants) ; dudect n ≥ 10 par
   N ∈ {60, 200, 400} × ≥ 2 machines, fréquence fixée, affinité cœur,
   témoin signé (le protocole pré-enregistré) ; la bascule concurrente
   (7 états + rendez-vous + 5 aléas D261) ; Loupe T0→T7+S0 sur 3ᵉ machine.
   AUCUN de ces gestes ne se simule au bac (la loi : un autotest POSIX
   n'éprouve que le mécanisme, jamais la machine).
3. LA DÉRIVATION DES STATUTS : la ligne Tamarin L3 de PREUVES-STATUTS.json
   porte le rejeu W35 (la sixième environment) ; la ligne L1 porte la
   décomposition-paires EN ATTENTE AU GESTE ; les lignes matérielles
   demeurent EN ATTENTE (le registre STATUTS-EN-ATTENTE.md).

## 5. Les pièces livrées

`PLAN-W35P5MURS.md` (gelé) · `generateur_paires.py` · `paires/
CF3-v3e-paire-ij.spthy` (×10) · `rejeu-L3-bac.txt` (le rejeu vécu) ·
`mur-paire12-bac.txt` (le mur du sous-espace, exit 251) ·
`CONSIGNE-MAITRE.txt` (le geste) · `rapport-w35p5murs.txt`.
