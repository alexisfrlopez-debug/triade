# LE ETAT DES LIVRABLES — TRIADE (la vue complète du coffre)

> Né le 17/12/2026 à ~01:15 Paris (S04-Gamma), à la commande du maître « le ETAT DES
> LIVRABLES à ta demande » — la vue datée, complète, des livrables du coffre au moment du
> geste. La carte vivante demeure `OU-TROUVER-LES-LIVRABLES.md` (racine + Reprise + dépôt
> git) ; le présent état est la photographie au 17/12 à la nuit, après la supersession du
> set v0.41.0. Les empreintes citées viennent des manifestes recoupés (`empreintes_livrables`
> et `MANIFESTE-PACKS` au /livrables même) ; la source de vérité des mintings demeure
> `DEPOTS.jsonl` (27 entrées) et le worklog.

---

## 1. L'ÉDITION COURANTE — v0.42.0 (l'édition du run RL)

**MINTÉE : DOI 10.5281/zenodo.25308659** (le record 25308659, né du parent 25045491 ;
le concept **10.5281/zenodo.24367343** vit v0.42.0) — le clic du maître vécu la nuit du
16 au 17/12, le premier run du moteur ROUGE à l'upload du complet (HTTP 0 × 5) repris
VERT au second à l'idempotence déclarée.

### Les six pièces (au /livrables ; les sha256 recoupés 6/6 au manifeste)

| pièce | taille | sha256 (les huit premiers) |
|---|---|---|
| TRIADE_manuscrit_noyau_v0.42.0.pdf | 241 394 o | 827bc949 |
| TRIADE_annexes_v0.42.0.pdf | 183 496 o | ebc9a954 |
| Protocole_TRIADE_v0.15.23_Specification.pdf | 1 010 574 o | d460b3b4 |
| Livre_du_Coffre_TRIADE_CF1-CF3_v1.22.pdf | 847 939 o | 1db80a6f |
| TRIADE_preuves_et_calculs_v0.42.0.pdf | 183 370 o | 03054c51 |
| TRIADE_presentation_v0420.pdf | 79 618 o | 989bd5d3 |

### Les trois packs (scellés au manifeste, md5 recoupés au bord 6/6)

| pack | taille | md5 |
|---|---|---|
| TRIADE_soumission_v0.42.0.zip | 429 122 o | 9947565e |
| TRIADE_presentation_v0420.zip | 2 420 067 o | 87418e14 |
| TRIADE_complet_v0.42.0.zip | 169 683 026 o | f4ffd7c4 |

### La division et le pousseur (le miroir de transport)

- `TRIADE_complet_v0.42.0.zip.part1` + `.part2` (84 841 513 o chacun — la coupe binaire
  du plafond GitHub ; le remontage 1-clic : `REASSEMBLER-1CLIC.bat/.sh` +
  `reconstruire_complet.py` ; le cat des deux rend l'octet pour octet le md5 du
  manifeste) ; les mêmes pièces au `depot-zenodo-v0420/` du dépôt git.
- `PUSHER-EDITION-WINDOWS-V122.zip` (170 934 898 o, md5 7993c40e) — le pousseur 1-clic
  du minting vécu (le moteur idempotent éprouvé au rouge repris vert).
- Les compagnons : `LISEZMOI-livrables-v0.42.0.txt`, `empreintes_livrables_v0.42.0.txt`,
  `MANIFESTE-PACKS-v0.42.0.json`, `MANIFESTE-DIVISION-v0.42.0.json`,
  `RAPPORT-VERIFICATION-v0420.txt` (la porte de génération V1..V7 + L1..L43 zéro rouge,
  les 42 mutations 42/42, la porte des valeurs 660 → 676 zéro perdue zéro fabriquée).

## 2. LES MINTINGS ZENODO VIVANTS (la tête du registre — les 27 entrées à DEPOTS.jsonl)

| version | DOI | date |
|---|---|---|
| **v0.42.0** (l'édition du run RL) | **10.5281/zenodo.25308659** | 16/12/2026 |
| train v1.2.0 (les sorties RL-v1, 15 pièces) | 10.5281/zenodo.25292918 | 16/12/2026 |
| v0.41.0 (l'édition N=2, la déclaration et le κ) | 10.5281/zenodo.25045491 | 10/12/2026 |
| v0.40.1 (l'édition corrective vague 36) | 10.5281/zenodo.25039970 | 10/12/2026 |
| v0.40.0 | 10.5281/zenodo.24875436 | 06/12/2026 |
| participation v1.4.0 | 10.5281/zenodo.24871564 | 06/12/2026 |
| v0.39.0 → v0.19.0 (la lignée d'antan, 21 entrées) | 10.5281/zenodo.24867638 … 24367344 | 11/2026 |

Les concepts : **l'édition** 10.5281/zenodo.24367343 (vit v0.42.0) · **le train**
10.5281/zenodo.24495491 (vit v1.2.0). L'upload HuggingFace de l'adapter RL-v1 :
`aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-RL-v1` (public, la recoupe 7/7).

## 3. LE LOT livrables_supersedes_20261217 (la supersession vécue ce jour)

Le set v0.41.0 ENTIER (20 pièces : les six PDF, les trois packs, les deux parties, les
manifestes, le LISEZMOI, les empreintes, le rapport, le kit de division) déménagea du
/livrables au lot `livrables_supersedes_20261217` de l'ARCHIVE du coffre — la décision de
la session à la commande du maître (« supersession ou corbeille, à ta commande ») : le
précédent vert des lots 20261210/20261211 (append-only, rien supprimé, tout déplacé, les
md5 recoupés au geste — la carte au LISEZMOI du lot même). L'archive publiée demeure le
registre Zenodo 25045491 (résolu au DOI) ; le miroir git porte depot-zenodo-v0410/.
La corbeille fut refusée : jamais une pièce détruite au coffre.

## 4. LES LIVRABLES VIVANTS AU /livrables (le périmètre courant)

### La lignée RL (le run vécu, CH-01 clos)

- `Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v14.ipynb` (163 101 o) +
  `rapport-epreuve-v14.txt` — le notebook LANCÉ au compute du maître (le run v1 vécu).
- v15 « corrigé » (174 942 o) → v16 « médecin-couveuse » (209 309 o) → v17 « pharmacie »
  (238 522 o) → v18 « praticien » (270 201 o) → v19 « saignée » (284 165 o) — la campagne
  couveuse, chacune à son LISEZMOI (V16-MEDECIN-COUVEUSE · V17-LA-PHARMACIE ·
  V18-LE-PRATICIEN · V19-LA-SAIGNEE).
- `PUSHER-RL-WINDOWS-V120.zip` (39 613 855 o) et `V121.zip` (39 616 638 o) — les pousseurs
  1-clic du minting du train (le v121 au clic vécu).
- `etat.pt` (121 393 979 o) — l'état du run RL (le témoin du compute).
- le dossier `reprise-rl/` — les pièces de reprise du run (la zone du geste unique).

### Les kits au périmètre vivant

- `TRIADE_kit_terrain_p4_voie_v103.zip` (136 418 o) — CH-10 P4 LA VOIE (le .bat du
  verdict de terrain, 30 secondes) ; `…_instrument_v102.zip` (258 303 o) — l'instrument.
- `TRIADE_kit_qualification_portables_0clic_v103.zip` (19 680 o) — la qualification des
  portables (v103 courant).
- `TRIADE_kit_cloture_archivage_0clic_v100/v101/v102.zip` — la lignée de la
  clôture-archivage 0-clic (v102 courant).
- `TRIADE_kit_murs_formels_0clic_v110.zip` (234 808 o) + `TRIADE_kit_dudect_0clic_v110.zip`
  (193 565 o) — P5 les canaux auxiliaires (murs formels, dudect).
- `TRIADE_kit_geste1_machine_0clic_v110.zip` (215 115 o) — CH-02 le geste 1 (vécu
  INCOMPLETE 0/10, publié tel quel) ; `TRIADE_kit_gestes_materiels_w35p5.zip` (76 845 o) —
  les six gestes matériels (les gestes 2-6 au dossier de décision CH-02 clos).
- `TRIADE_kit_replication_v1.0.1.zip` (483 883 o — l'erratume documentaire vécu, le kit
  byte-identique) et `TRIADE_kit_replication_N2.zip` (466 651 o) +
  `CONSIGNE-REPLICATEUR-N2.md` — la réplication (le kit N=2 à la consigne du réplicateur).
- `TRIADE_kit_paires_a_jouer_v1.zip` (16 181 o) — les paires à jouer.
- `TRIADE_participer_v1.4.0.zip` (86 419 363 o) — la participation publique (le set
  minté à 24871564).
- `TRIADE_kit_developpement_v1.4.1.zip` (270 042 o) — le kit développeur v1.4.1 (les
  v1.4.2 et v1.4.3 vivent au coffre racine).

## 5. LES LIVRABLES AU COFFRE RACINE (hors /livrables, la tête)

- `TRIADE_kit_ceremonie_ere_ed25519_v110.zip` (**recalé à l'état courant par la présente
  session** — la mise au frais de la cérémonie CH-04 à la commande du maître ; sa clé
  d'ère D279 ressert, jamais une neuve).
- `TRIADE_kit_developpement_v1.4.2.zip` (266 840 o) et `v1.4.3.zip` (268 691 o) — le kit
  développeur courant (l'A6 : le cœur scellé sur Android).
- Les registres (tableau-vivant, worklog, REPRISE_PROJET, CHANTIERS-EN-COURS,
  OU-TROUVER-LES-LIVRABLES, REGISTRE-GROS-FICHIERS, WORKLOG-SYNTHESE, DEPOTS.jsonl au
  dépôt, CIBLES.md) — la carte complète à l'OU-TROUVER.

---

*Le présent état fut composé à la demande du maître (17/12/2026 à la nuit, S04-Gamma) ;
il vieillira au premier geste — la carte vivante demeure l'OU-TROUVER, la source de
vérité demeure le worklog.*
