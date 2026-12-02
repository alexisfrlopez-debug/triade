# RAPPORT-CORRECTIONS-T5 — LES QUATRE FAUTES DU RUN DU 03/12 NOMMÉES ET CORRIGÉES AUX SOURCES (03/12/2026)

> LA PAROLE DU MAÎTRE : « campagne cout w32 s'est déco au bout de 2h de
> l'environnement d'execution » + « la campagne oracle w32 court toujours mais
> toutes les lignes affichent 0 lignes au journal — la dernière : (vide) ».
> Les QUATRE fautes nommées ci-dessous, corrigées aux sources, **validées au
> bac au 1,5B CPU réel** ; le coffre et le dépôt à jour.

## 1. LE DIAGNOSTIC — les quatre fautes (les symptômes du maître expliqués)

1. **LA GRAMMAIRE INTOLÉRANTE AUX BLANCS** (la faute n°9 — cout) : le
   compilateur llguidance NU compile le schéma D264 avec
   `whitespace_flexible=False` — la grammaire exige les séparateurs
   canoniques `", "` et `": "` EXACTEMENT et refuse tout blanc ailleurs.
   Le modèle répond en JSON **INDENTÉ** — son premier token est « `{\n` » —
   le matcher client le refuse (« token "{\n" doesn't satisfy the grammar;
   byte '\n' fails parse »), la complétion est ROUGE
   **GRAMMAIRE-REFUSÉ** en masse : 13/18 loupes à l'essai CLI du 02/12,
   15+ au run du maître du 03/12. CORRIGÉ : `JsonCompiler(
   whitespace_flexible=True)` — les blancs libres ENTRE les jetons, le
   schéma demeurant strict (const, bornes, champs fermés) : les violations
   réelles RESTENT refusées (vérifié sur 3 cas).
2. **LA PERTE À LA COUPURE DU BORD** (la faute n°10 — cout) : la pièce
   `resultats-jambe-e-*.json` n'était écrite qu'à la FIN — les 2 h du run
   du maître PERDUES à la déconnexion. CORRIGÉ : LE CHECKPOINT — chaque
   loupe jugée SAUVEGARDÉE (checkpoint-jambe-e-*.json) ; au relancement la
   jambe REPREND là où elle était (temperature 0, déterminisme), la reprise
   COMPTÉE à la pièce.
3. **LE JOURNAL MUET** (la faute n°11 — oracle) : les prints du pilote SANS
   flush + le lancement SANS `-u` → campagne.log restait VIDE des heures
   (le tampon de 8 Kio ne se vidait qu'à la fin) : le « 0 lignes — la
   dernière : (vide) » du maître. CORRIGÉ : tous les prints au FLUSH +
   `python3 -u` + PYTHONUNBUFFERED ; la cellule 6 BIS lit désormais LE
   VRAI JOURNAL d'usage (journal-regeneration.jsonl : une ligne PAR appel,
   **les erreurs AUSSI**) + la sortie de la campagne ; ET LA VEILLE : 45 min
   sans progrès → les dernières lignes AFFICHÉES (jamais le silence).
4. **LA PERTE À LA COUPURE DU BORD** (la faute n°12 — oracle) : même
   cause que la n°10 — la pièce n'était écrite qu'à la fin. CORRIGÉ : LE
   CHECKPOINT — chaque constante et chaque oracle SAUVÉS, la reprise au
   relancement, la reprise comptée à la pièce.

## 2. LA PREUVE AU BAC (le 1,5B CPU réel, GGUF ModelScope recoupé
cc324af0… byte-byte — le même serving b12894 prébâti au --cache-reuse 50)

**LA CAMPAGNE COUT, AVANT/APRÈS** (même modèle, même grille, même ordre) :
- le 02/12 (la grammaire d'antan) : **5/18 vertes** · nominal 5540,2 ·
  effectif 1615,8 · 88 appels · 13 loupes GRAMMAIRE-REFUSÉ ;
- le 03/12 (la grammaire corrigée) : **13/18 vertes** · nominal 1719,8 ·
  effectif 597,6 · **44 appels** (la MOITIÉ du quota) · **zéro**
  GRAMMAIRE-REFUSÉ (les 5 ROUGE restants sont des SCHÉMA-VIOLÉ du juge —
  la frontière honnête du 1,5B) ; le gate VIVANTE (schema_ok ✓ · témoins
  cached 205 → 217).
- LA COUPURE VÉCUE À MÊME L'ESSAI : l'essai du bac court par tranches de
  ~8 min (l'environnement du labo coupe aussi) — le checkpoint a gardé
  l'acquis, chaque relance a REPRIS ; la pièce rendue, le checkpoint ôté.

**LA CAMPAGNE ORACLE** : la pièce rendue **128 constantes + 18 oracles**
avec UNE COUPURE RÉELLE en cours de run — la tranche 1 close au milieu de
la phase 2 (le checkpoint : 128 constantes + 6 oracles SAUVÉS), la
relance « LA REPRISE ARMÉE » a sauté l'acquis et fini les 12 oracles
restants ; LA PIÈCE CONFRONTÉE au dépôt : **0/128 constantes · 2 vecteurs
verts** — la frontière connue et inchangée du 1,5B local (l'essai porte la
MÉCANIQUE : journal visible, checkpoint, reprise ; la mesure conforme
demeure au geste T4). Le journal d'usage : 146 lignes ; la panne du
serving JOURNALISÉE (l'URLError écrite — le journal jamais muet).

**LA MÉCANIQUE AU BOUCHON** (le faux serving aux complétions JSON
indentées — le format exact qui faisait échouer la grammaire d'antan) :
jambe e : coupure à 22 s → 6 loupes au checkpoint → reprise → pièce,
0 GRAMMAIRE-REFUSÉ ; pilote : 149 lignes visibles en 12 s, coupure,
reprise, pièce ; l'erreur URLError journalisée.

## 3. LES LIVRAISONS (le coffre et le dépôt à jour)

- **LE KIT COUT v2** (TRIADE_kit_cout_w32.zip, 11 691 o, sha256
  **113c1633…**) : grammaire whitespace_flexible + jambe_e au checkpoint ;
  mis au coffre EN PLACE à l'ID épinglé 184JPB7… RECOPÉ byte-byte.
- **LE KIT ORACLE v3** (TRIADE_kit_oracle_w32.zip, 18 540 o, sha256
  **8a05ba5e…**) : le pilote au flush/checkpoint/erreurs journalisées ;
  mis au coffre EN PLACE à l'ID épinglé 1OhPD86b… RECOPÉ byte-byte.
- **LES DEUX NOTEBOOKS VIVANTES RÉGÉNÉRÉS** (cellules 6/6 BIS corrigées :
  `python3 -u` + PYTHONUNBUFFERED, le poll au VRAI journal d'usage + la
  sortie de campagne, LA VEILLE de 45 min, l'annonce du checkpoint, les
  épingles sha des kits v2/v3) : cout 35 494 o sha256 2778c06f… · oracle
  34 123 o sha256 5680c2ee… — au /livrables EN PLACE aux IDs épinglés
  (1fONO47a… · 1ATDcPjZ…) RECOPÉS byte-byte ; les AVEUGLES régénérés au
  dépôt.
- **LE DÉPÔT** : les kits et générateurs corrigés, les manifestes mis aux
  nouveaux sha, le présent rapport et les pièces d'essai à
  atelier-w32essai-cli/, l'Entrée 504 au worklog, le bloc au REPRISE —
  commis et poussés au GitHub.

## 4. AU MAÎTRE — la conduite qui ne brûle plus le quota

Reprendre les VIVANTES du /livrables (elles sont en place aux mêmes IDs)
puis « Tout exécuter ». **Les coupures de l'environnement ne perdent plus
rien** : après une déconnexion, rouvrir le notebook, ré-exécuter les
cellules 1 → 6 : la cellule 5 relance le serving, la cellule 6 relance la
campagne **QUI REPREND au checkpoint là où elle était** ; la cellule 6 BIS
affiche le journal d'usage en direct (une ligne par appel, les erreurs
aussi) et la VEILLE sonne si 45 min passent sans progrès. Le run fini rend
sa pièce, le checkpoint disparaît.
