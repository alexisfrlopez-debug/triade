# LE DOSSIER DE DÉCISION DE CH-02 — LES SIX GESTES MATÉRIELS (la vague 35, prompt 5)
*(R7 du plan de coordination de la clôture — assemblé par S02-Beta, le 10/12/2026 au soir, à la commande du maître « clore tous les chantiers » ; la clôture n'exécute qu'à TA décision consignée — le plan § 3 : « la clôture exige sa décision ; les gestes matériels ne se commandent pas à distance »)*

**L'OBJET** : CH-02 porte les six gestes matériels du mur formel et des mesures. La
clôture honnête exige **TA décision** : exécuter les gestes 2 à 6 (à ta main, tes
machines, ton silicium), ou clôturer sur l'état consigné (ce qui ne fut pas vécu
consigné comme non vécu — la C43). Le présent dossier te donne l'état EXACT de chaque
geste, son kit, son coût, et ce que chaque option engage.

---

## LES SIX GESTES — L'ÉTAT EXACT (à jour au 10/12/2026 au soir)

| Geste | L'état | Le kit | Le coût | Ce qui reste à TA main |
|---|---|---|---|---|
| **1. La machine 25,5 Go (les dix paires)** | **VÉCU le 06/12** (l'Entrée 553) : 0/10 INCOMPLETE au budget 600 s — LA FRONTIÈRE GAGNE SON POINT, publié tel quel (la doctrine v0.39.0) ; la composition n'a pas couru (la règle SI 10/10) | TRIADE_kit_geste1_machine_0clic_v110.zip au /livrables [215 115 o, 8e12ac49… — le moteur byte-byte du v100 vécu, la GUI 0 clic] + le repli .bat | — (vécu) | RIEN — le geste vécut et se consigna |
| **2. Le RV64 physique (fence.i)** | **NON EXÉCUTÉ** ; le statut : « non prouvé sur silicium — le terrain M7 fut l'émulation TCG, jamais revendiqué » (la réserve instrumentale D149 nommée) ; la démo de labo VERTE sur pièces (M7-b/c : Entrées 152/153) | le kit `riscv/` au dépôt : le SCELLÉ corpus 0.8.0-rc.1 [ec343b4e…] + le démonstrateur [e57fc74b…] + le scénario scenario-m7d.py + LISEZMOI-KIT-M7D.md | **la carte RISC-V 64 : ~100 €** (l'achat en ta main) + une séance : flasher, la séquence scratch + fence.i, la mesure d'invalidation effective | l'achat de la carte, le run au silicium, la consignation (PREUVES-STATUTS à la clé fence_i) |
| **3. Le compteur NV (TPM/RPMB)** | le simulateur **12/12 VÉCU** [atelier-w18-hetetznth] ; **RESTE le run matériel** : les quatre refus nommés (ANCRE-PERDUE · SCELAGE-NON-ENREGISTRÉ · …) + le nominal + les invariants | le runbook au dépôt [atelier-w18-hetetznth + le prompt 6 de la clôture matérielle orchestrée, atelier-w31cloture/] | une séance à TA machine portant TPM/RPMB réel | le run au silicium réel, la consignation (la clé nv) |
| **4. dudect n ≥ 10 par N ∈ {60, 200, 400} sur ≥ 2 machines** | **2 runs · 1 machine VÉCUS** ; **RESTE la seconde machine et le n ≥ 10** | TRIADE_kit_dudect_0clic_v110.zip au /livrables [193 565 o, 49a70553… — le runbook V193 porté en moteur : n=10 × N{60,200,400} × les QUATRE cibles, le split verbatim, l'agrégateur INTACT] + le repli .bat | des séances aux DEUX machines (la seconde surtout) | les runs à chaque machine, le dépôt des sorties, l'agrégation (la clé dudect) |
| **5. La bascule concurrente métal nu** | le kit **PRÉ-ENREGISTRÉ VÉCU** [atelier-w19-metal] ; **RESTE le run** : 7 états + rendez-vous + 5 aléas (D261), ≥ 2 machines, 30 cas | le kit au dépôt [atelier-w19-metal + atelier-w31cloture/] | des séances aux DEUX machines | le run, la consignation (la clé metal) |
| **6. La loupe T0→T7+S0 à la 3ᵉ machine** | **RESTE le passage complet** (T0→T7 + S0 au complet — le contrat fonctionnel prouvé au labo, jamais à la 3ᵉ machine) | la pièce `loupe/loupe.exe` au dépôt + le harnais `loupe/` (le T0→T7 vécut VERT au labo — Entrées 213-215 et suivantes) ; le kit terrain P4 au /livrables porte la même pièce [c1115105…] | une séance à LA 3ᵉ MACHINE (trois machines au total pour la mesure) | le passage complet à la machine, la consignation (les statuts loupe) |

**LE FIL DES GESTES** : seul le geste 2 exige un ACHAT (~100 €) ; les gestes 3-6
n'exigent que TON TEMPS aux machines que tu désignes (le geste 4 : deux machines ;
le geste 5 : deux machines ; le geste 6 : une troisième machine) ; le geste 1 est vécu
et clos sur son verdict honnête. **AUCUN de ces gestes ne se commande à distance** —
nul run, nul silicium, jamais touché par une session (la règle de l'ère).

## LES DEUX OPTIONS (la décision à consigner)

**OPTION A — EXÉCUTER LES GESTES 2 À 6** : à ta commande, séance par séance, dans
l'ordre que tu veux (le geste 2 d'abord : la carte ~100 € — ou tout autre d'abord) ;
chaque geste livré met à jour PREUVES-STATUTS.json depuis les pièces (jamais un
statut tapé à la main) ; CH-02 demeure EN ATTENTE DU MAÎTRE jusqu'au dernier geste,
puis se clôt sur l'état complet vécu. **CE QUE ÇA CHANGE** : la réserve instrumentale
D149 tombe pour fence_i (le silicium prouvé) ; les clés nv/metal/dudect/loupe passent
de « EN ATTENTE » à leurs verdicts réels ; l'édition qui suivra portera les mesures.

**OPTION B — LA CLÔTURE HONNÊTE SUR L'ÉTAT CONSIGNÉ** : CH-02 se clôt sur ce qui vécut
— le geste 1 (0/10 INCOMPLETE, la frontière gagne son point, la composition non
courue) — et les gestes 2-6 se consignent **NON EXÉCUTÉS, jamais revendiqués** (la C43 :
un écart est un écart, jamais habillé). **CE QUE ÇA CHANGE** : la réserve D149 DEMEURE
nommée à fence_i (« le terrain M7 fut l'émulation TCG, jamais revendiqué ») ; les
clés nv (« run matériel EN ATTENTE »), metal (« run EN ATTENTE »), dudect (« n≥10 ×
≥2 machines EN ATTENTE ») demeurent les attestations honnêtes d'attente ; le manuscrit
continue de porter l'instrumental reserve telle quelle (déjà le cas — rien à réécrire).
La réouverture reste possible à tout geste futur (la relais à PRENEUR-DE-CH-02/).

**UNE OPTION MIXTE demeure** (le plan la permet) : clôturer maintenant, exécuter plus
tard — tout geste matériel vécu après la clôture rouvrira le chantier, vivra son
Entrée, et le refermera sur l'état complété (append-only, jamais réécrit).

## OÙ VIT QUOI

- **Le présent dossier** : à la racine du dépôt git ET à la racine du coffre Drive ;
  la consigne C-20261210-decision-ch02 à `AU-MAITRE/` (les deux bords) le porte à ton
  attention.
- **La fiche du chantier** : `CHANTIERS/CH-02.md` ; **la consigne d'antan du kit** :
  `atelier-w35p5murs/CONSIGNE-MAÎTRE.txt` (les six gestes pas à pas) ; **le plan gelé**
  : `atelier-w35p5murs/PLAN-W35P5MURS.md` [45bb83c2…].
- **Les kits** : les deux zips 0-clic v110 au /livrables du coffre (gestes 1 et 4) ;
  le kit w35p5 [TRIADE_kit_gestes_materiels_w35p5.zip, 70d2d23a…] ; `riscv/` et
  `loupe/` au dépôt ; les ateliers w18-hetetznth (NV) et w19-metal (bascule).
- **Les statuts vivants** : `PREUVES-STATUTS.json` [les clés tamarin · proverif · nv ·
  metal · dudect · fence_i — dérivés des pièces, jamais tapés].
- **Les entrées d'histoire** : la 552 (le kit w35p5 livré), la 553 (le geste 1 vécu),
  la 576 (les exe GUI 0-clic des gestes 1 et 4).

---

*Le labo ne touche jamais le matériel ni tes machines : chacun de ces gestes vit à
TA main, les sorties brutes consignées et les empreintes recoupées à ton retour.
Ta décision consignée (au chat ou à la boîte AU-MAITRE/) ouvre la clôture de CH-02.*
