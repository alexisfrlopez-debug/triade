# PLAN-W32TEMOIN — LE TÉMOIN DUDECT INÉLIMINABLE + LA RÉPLICATION ARM64 (le prompt B
# de l'évaluation du 02/12, la vague 32 — la vérification sur pièces d'abord)

> GELÉ AVANT TOUTE DONNÉE : sha256 consigné à EMPREINTES-PLANS-VAGUE32.txt et
> commit poussé AVANT tout geste. Le protocole pré-enregistré
> PRE-ENREGISTREMENT-REBATTERIE.txt (W31) RECONDUIT — AUCUNE cible re-tirée.

## 1. L'ÉTAT SUR PIÈCES (la vérification d'abord — jamais l'exécution aveugle)

Le prompt B commande : corriger le témoin fautif (accumulation volatile +
valeur consommée), le protocole n≥10 par N∈{60,200,400} aux trois machines,
fréquence et affinité consignées, ordre entrelacé, warm-up, publier
Welch/bootstrap/KS avec genre et opérandes.

**LA VÉRIFICATION** : la vague 31 (l'Entrée 488, le prompt 2 de l'évaluation
du 01/12) A DÉJÀ VÉCU l'intégralité du protocole — atelier-w31tempsconstant/ :
- LE TÉMOIN INÉLIMINABLE : batterie_tc.c aux TROIS tenons (l'accumulation
  volatile puits_temoin + la valeur consommée au return + le puits publié au
  flux stderr — la pièce puits-temoin-*.txt par machine) ;
- LES TROIS MACHINES : bac VM (|t| 64 · 93 · 177 aux N=60/200/400) · runner
  x86-64 bare metal (|t| 23 · 57 · 101) · runner arm64 bare metal (|t| 48 ·
  134 · 313) — LE TÉMOIN ATTRAPÉ PARTOUT (|t|>5), la porte de contrôle
  positif OUVERTE aux trois machines ;
- LE PROTOCOLE : n=10 par N, l'ordre N=60→200→400, l'entrelacé, le cœur
  épinglé, l'empreinte CPU par machine, le warm-up du pilote ;
- LES STATS : Welch (le t, le p, Holm sur la famille des 18 crypto) ·
  l'IC bootstrap 95 % sur la différence des moyennes · KS ÉTIQUETÉ (ks_D,
  ks_p — la leçon de l'audit : jamais un « KS 0,968 » sans son genre) · TOST
  (marge ε = 1 % de la médiane A) · la puissance ;
- LA RÉPLICATION ARM64 : le signal marginal d'antan (sha256 N=400, |t|=5,29 à
  la vague 30) RE-MESURÉ : |t|=2,87 — NON REPRODUIT, publié tel quel (la
  convention : jamais deux conclusions d'un seul |t| marginal).

LA CONSÉQUENCE : le prompt B est DÉJÀ VÉCU SUR PIÈCES — la présente porte la
vérification (le rejeu des stats depuis les CSV bruts, zéro valeur tapée), la
table de correspondance prompt ↔ pièces, et LE RESTE NOMMÉ ci-dessous.

## 2. LE RESTE NOMMÉ (ce que la présente ferme réellement)

1. **LA COPIE DU KIT DÉVELOPPEUR v1.4.0 PORTE L'ANCIEN TÉMOIN** — la pièce
   atelier-kit-dev-v140/kit-dev/scripts/w30-ateliers/batterie_tc.c porte le
   témoin d'antan (le `(void)acc` élagable à -O2) ; la source corrigée vit à
   atelier-w31tempsconstant/batterie_tc.c. Le kit v1.4.0 est MINTÉ (record
   24701233) — la correction vit à une v1.4.1 À LA DÉCISION DU MAÎTRE (le lot
   assemblé au présent atelier, le minting au pousseur). Le dépôt lui-même est
   déjà sain (les ateliers w30/w31 portent le témoin inéliminable byte-byte).
2. **LE REJEU DES STATS** : les stats des trois machines RECOMPOSÉES depuis
   les CSV bruts au bac (le script stats_tc.py, la graine 20261201 nommée) —
   la vérification que le rapport publié se recompose des pièces.
3. **LA TABLE DE CORRESPONDANCE** : chaque élément du prompt B ↔ sa pièce
   W31 (le rapport de la présente) — la réponse à l'évaluateur SUR PIÈCES,
   jamais en affirmation vide.

## 3. Ce que la présente NE fait PAS

- AUCUNE nouvelle mesure temps constant (le protocole W31 est clos, les pièces
  au dépôt et au pack v0.36.0 ; une re-mesure sans cause nommée serait un
  re-tirage déguisé) ;
- le témoin du kit v1.4.0 minté JAMAIS retouché en place (le record est
  publié, immuable par dessein — la v1.4.1 est la voie).

## 4. Les livrables

atelier-w32temoin/ : le présent plan, la vérification (le rejeu des stats,
3/3 machines recomposées), la table prompt ↔ pièces, le kit dev v1.4.1 ASSEMBLÉ
(la batterie corrigée portée, les autres pièces reconduites byte-byte, le
manifeste et le LISEZMOI à l'écart nommé) — le minting À LA COMMANDE du maître
(le lot pousseur).
