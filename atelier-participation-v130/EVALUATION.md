# Évaluer TRIADE en six commandes (+ la réplication)

Après avoir extrait `TRIADE_complet_v0.34.0.zip` PUIS déposé le contenu de
`complement-v0340/` à la racine du dépôt extrait (`cp -r complement-v0340/* .`
— l'écart nommé : l'archive ne porte ni le linter vague20, ni la sceau-I et
ses arbres, ni les sources du registre de provenance) :

| # | Commande | Résultat attendu |
|---|---|---|
| 1 | `python3 scripts/vague29/porte_generation_v340.py` | `V1..V7 + L1..L32` tout VERT — les cinq pièces recoupées aux empreintes |
| 2 | `python3 scripts/vague29/porte_generation_v340.py --controle-negatif` | `23/23` — vingt-trois mutations, vingt-trois refus nommés |
| 3 | `python3 scripts/vague17/provenance_tableaux.py --verifier` | `CONFORME — chaque ligne se recompose depuis sa source canonique` (12 lignes) |
| 4 | `python3 scripts/vague17/provenance_tableaux.py --controle-negatif` | `4/4` — valeur, ratio, compte, statut refusés |
| 5 | `python3 scripts/vague18/garde_prescriptif.py --scan` | `2 consigne(s) active(s) hors liste` — README.txt et vague15/PLAN-6KBFRPN7K.md, les pièces d'archive du complet : la liste blanche les REFUSE, aucun geste ne s'en suit |
| 6 | `python3 v06/sceau_I.py verifier` | `14 arbres VERTS` — la clé déposée réelle (cérémonie hors-ligne, D87) |

La septième, SANS extraction du complet — le kit de réplication vit dans ce
pack (`kits/kit-replication/`) :

| # | Commande | Résultat attendu |
|---|---|---|
| 7 | `python3 kits/kit-replication/annotateur-fl/calculateur_kappa.py` | `VERT` — les quatre accords exacts (+1,0000 · −1,0000 · +0,4000 · +0,6400 à n=50) et la garde de taille |

Chaque commande fut vécue au bac de génération AVANT l'assemblage du présent
pack (le 01/12/2026) : c'est la discipline du projet — jamais une commande
annoncée sans preuve. `pack-v340/rapport_verification_v0.34.0.txt` (dans le
complet) porte les preuves détaillées de la porte.

**Aller plus loin — la réplication** : `kits/kit-replication/GUIDE-PAS-A-PAS.md`
mène M0'-M2' en moins de cinq jours (l'installation et la course de l'oracle —
la graine 20261201, volume réduit : 6 156 cas verts, empreinte
c82fa518152c9e59 — ; vos notations http-01..08 ; le juge, les coûts, la
double annotation à κ ≥ 0,61 sur n ≥ 50). Le modèle de rapport :
`kits/kit-replication/MODELE-RAPPORT-REPLICATION.md`.

**Ce que ces commandes ne prouvent pas** : aucune exécution au métal nu, aucune
ancre TPM réelle — ces gestes vivent aux kits de terrain (le coffre Drive, à
l'INDEX-DOI) ; la campagne LLM du protocole vit aux packs v0.34.0 et au TRAIN
v1.1.0 — le présent pack ne la rejoue pas. La réplication ne prouve pas le
coffre (les cérémonies demeurent celles du développeur original) et la limite
N=1 ne se lève qu'au N=2 : DEUX réplicateurs indépendants, pas un seul.
