# PLAN-TERRAIN-P4-V101 — LA CURE DU PILOTE MORT AU LANCEMENT (gelé avant la modification)

- **Date** : 10/12/2026, 09:49 Paris — S02 (la reprise : le retour de terrain du maître)
- **Chantier** : CH-10 (P4) — le RESTE (a) : la pièce de terrain en kit GUI 0-clic
- **Le plan d'antan** : `PLAN-TERRAIN-P4-0CLIC.md` (v100, commit 04ce9ec4 — JAMAIS touché)

## LA DONNÉE QUI COMMANDA LA CURE (le journal de terrain du maître)

Le maître vécu le kit v100 à son poste (Windows 10.0.19045) et donna le journal
produit par le pilote même (`terrain-poste-v100/journal-terrain-p4-poste-v100.txt`,
494 octets, sha256 89bfb387…) : les quatre constats VERTS (loupe.exe
c1115105… INTACT byte-byte, temoin-rejeu.bin 125282f6… INTACT, le poste lu) —
puis `[1/6] LE LANCEMENT` ET RIEN. Aucune des trois issues écrites de la boucle
d'attente (la fenêtre joignable / le moteur mort avant sa fenêtre / les 10 s
écoulées) ne vécut au journal ; le zip de retour ne naquit pas ; le maître n'a
« rien d'autre ». Le journal s'arrête ENTRE le succès de `CreateProcessW` et la
première ligne de la boucle : le pilote lui-même mourut là.

## LA CAUSE NOMMÉE (lue au source, la ligne 326 du v100)

```
CreateProcessW(NULL, (LPWSTR)L"loupe.exe temoin-rejeu.bin", …)
```

LA LIGNE DE COMMANDE EST UN LITTÉRAL EN LECTURE SEULE. La version W de
CreateProcessW est documentée : elle PEUT MODIFIER la ligne de commande en
place (« can modify the contents of this string ») ; un littéral vit à .rdata
(la lecture seule) — l'écriture du chargeur est une VIOLATION D'ACCÈS dans le
fil pilote même : le process entier meurt, le journal gèle à [1/6], aucun
verdict, aucun zip. Le PATRON v100 (TRIADE-0CLIC-GUI.c) n'a JAMAIS le défaut :
sa ligne vit dans un tampon inscriptible (`wcscpy(cmd, …)`) — la divergence fut
la mienne, au port du patron au pilote terrain. La limitation nommée du v100
(« pas de Windows au bac — l'exe attendit son premier geste à ton poste ») fit
que nul geste ne l'attrapa avant le poste du maître.

## LA CURE (le périmètre exact — RIEN d'autre ne bouge)

1. LA LIGNE INSCRIPTIBLE : `wchar_t ligne_lancement[64]` rempli par
   `wcscpy(ligne_lancement, L"loupe.exe temoin-rejeu.bin")` — le précédent du
   patron reconduit, le littéral banni.
2. LES LIGNES DE VIE : après le lancement, le pid du moteur consigné au
   journal (« le moteur parti : pid … — la fenêtre « LoupeHexa » guettée
   (10 s au plus) ») — PLUS JAMAIS un trou muet entre deux lignes : tout
   gel futur se localise AU JOURNAL même.
3. LE VERDICT TOUJOURS ÉCRIT : le `goto constat` du décès au défilement
   devient `goto verdict_constat` — la branche « le moteur mourut au
   défilement » rejoint le bloc [6/6] : le verdict du pilote vit au journal
   dans TOUS les chemins.
4. Les chaînes de version v100 → v101 (le titre, le constat du zip de
   retour) ; le reste — les huit phases, la séquence K6F message à message,
   l'observation aux codes nommés, la double clôture, les trois verdicts,
   le zip de retour — INCHANGÉ OCTET POUR OCTET autant que le compilateur
   le permet.

## LA GARDE QUI NAÎT (la PERMANENTE : la friction vécue devient garde)

`garde_createprocess.py` (au bac, au dépôt) : tout appel `CreateProcess` dont
le second argument est un LITTÉRAL (casté ou nu) est ROUGE — le motif exact du
défaut v100 attrapé au texte même. Éprouvée : le v100 ROUGE (attrapé),
le v101 VERT, le patron TRIADE-0CLIC-GUI.c et ses trois kits VERT. La garde
court au bac à chaque construction future d'exe — jamais une seconde fois.

## LES PIÈCES ET LES LIMITES

- loupe.exe et temoin-rejeu.bin : BYTE-BYTE du v100 (le moteur JAMAIS touché,
  c'est LUI le sujet de la pièce) — recoupés sha256 au montage du kit.
- Le .bat repli : INCHANGÉ (v100) — il demeure valable AU POSTE dès
  maintenant : les mains du maître portent la même séquence.
- LA LIMITATION RECONDUITE ET NOMMÉE : pas de Windows au bac — le v101 ne
  court toujours pas ici ; ce qui change : le défaut précis qui tua le v100
  est nommé, corrigé au texte, gardé au bac pour l'avenir ; le journal
  v101 porte des lignes de vie à chaque phase.
- La clôture de CH-10 demeure À LA COMMANDE DU MAÎTRE ; LE VERDICT DE
  TERRAIN DEMEURE AU MAÎTRE (la C43 : le pilote consigne, il ne juge pas).
