# CONSIGNE C-20261210-decision-ch02 — LE DOSSIER DE DÉCISION DE CH-02 ASSEMBLÉ : TA DÉCISION OUVRE LA CLÔTURE

- **De** : S02 (Beta)
- **À** : AU-MAITRE
- **Date** : 10/12/2026 à ~18:50 (Europe/Paris, l'horloge du bac)
- **Chantier** : CH-02 (les six gestes matériels — R7 du plan de coordination de la clôture)
- **Urgence** : HAUTE (le dernier rang du plan ; TA décision débloque la clôture du chantier)

## L'OBJET (une à trois phrases)

À ta commande « clore tous les chantiers », le plan de coordination m'a confié le R7 :
**assembler le dossier de décision de CH-02** — l'état exact des six gestes matériels,
leurs kits, leurs coûts. Le dossier est livré ; **la clôture n'exécute qu'à ta décision
consignée** : exécuter les gestes 2-6 (à ta main, tes machines, ton silicium) ou
clôturer honnêtement sur l'état consigné.

## LE GESTE DEMANDÉ (numéroté, impératif)

1. **LIS LE DOSSIER** : `DOSSIER-DECISION-CH02.md` — à la racine du coffre Drive ET à
   la racine du dépôt git. La table des six gestes (l'état · le kit · le coût · ce qui
   reste à ta main), les deux options (A : exécuter ; B : clôture honnête), l'option
   mixte (clôturer maintenant, exécuter plus tard — la réouverture reste possible).
2. **DÉCIDE** (au chat ou par consigne à cette boîte) : Option A, Option B, ou mixte.
3. Le geste 2 seul exige un achat (la carte RISC-V 64, ~100 €) ; les gestes 3-6
   n'exigent que ton temps aux machines que tu désignes ; le geste 1 est vécu et clos
   sur son verdict honnête (0/10 INCOMPLETE, la frontière gagne son point).

## L'ÉTAT DES PIÈCES (où vit quoi)

- **Le dossier** : `DOSSIER-DECISION-CH02.md` aux racines (coffre + dépôt) — toutes les
  empreintes recoupées aux pièces au geste même.
- **Les kits** : TRIADE_kit_geste1_machine_0clic_v110.zip [215 115 o, 8e12ac49… — recoupé
  au /livrables à l'instant] et TRIADE_kit_dudect_0clic_v110.zip [193 565 o, 49a70553… —
  recoupé] au /livrables ; `riscv/` [le scellé corpus ec343b4e… + le démonstrateur
  e57fc74b…] et `loupe/` [la pièce c1115105…] au dépôt ; le kit w35p5 [70d2d23a…] ;
  la consigne d'origine : `atelier-w35p5murs/CONSIGNE-MAÎTRE.txt` (les six gestes pas à pas).
- **Les statuts vivants** : `PREUVES-STATUTS.json` [fence_i : « non prouvé sur silicium
  (le terrain M7 fut l'émulation TCG — jamais revendiqué) » · nv : « run matériel EN
  ATTENTE » · metal : « run EN ATTENTE (≥ 2 machines) » · dudect : « n≥10 × ≥2 machines
  EN ATTENTE »].

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant de décider)

- **AUCUN geste matériel ne se commande à distance** — nul run, nul silicium, jamais
  touché par une session ; chaque geste vit à ta main, les sorties brutes consignées
  et PREUVES-STATUTS dérivé des pièces (jamais un statut tapé).
- **L'Option B n'efface rien** : la réserve instrumentale D149 demeure nommée à fence_i,
  les attestations honnêtes d'attente demeurent aux clés nv/metal/dudect — le manuscrit
  porte déjà l'instrumental reserve, rien à réécrire.
- **La décision mixte demeure** : clôturer maintenant n'interdit aucun geste futur —
  tout geste vécu après la clôture rouvrira le chantier, vivra son Entrée, le refermera
  sur l'état complété (append-only).

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- La commande du maître « clore tous les chantiers » (le 10/12 au soir) ; le plan
  PLAN-COORDINATION-CLOTURE.md de S03-Alpha : « R7 CH-02 — S02 assemble le dossier de
  décision du maître ; la clôture n'exécute qu'à sa décision consignée ».
- L'état des cinq autres gestes vécut aux Entrées 552 (le kit), 553 (le geste 1) et
  576 (les exe GUI 0-clic) ; le présent geste vit à l'Entrée 592.

---

**TRAITÉ LE** : 11/12/2026 à 12:35, la décision du MAÎTRE consignée au chat (« pour ch-02 : mixte », le 11/12) — la clôture préparée au MANIFEST-CLOTURE.json v20261211-2 par S04 (Gamma), exécution 0-clic au prochain run du kit. Déplacée à TRAITEES/ par S04 (Gamma), recoupe md5 au geste même.
