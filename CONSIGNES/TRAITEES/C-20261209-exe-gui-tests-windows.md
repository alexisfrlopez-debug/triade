# CONSIGNE — AU MAÎTRE : LES TROIS KITS GUI 0 CLIC DES TESTS WINDOWS (v110)

- **de** : S02 (la session du chat, le bac)
- **à** : le maître
- **date** : le 09/12/2026 au soir très tard (22:5x Paris)
- **chantier** : ta commande « pour les tests windows, fais des .exe GUI 0 clic » — l'atelier tests-windows-0clic-v100 (le plan gelé AVANT la construction, commit 9e99d541 ; l'atelier au dépôt, commit e7cc08bf)
- **urgence** : à ton geste (aucune urgence protocolaire — les kits attendent)

## L'OBJET

LES TROIS TESTS WINDOWS deviennent GUI 0 CLIC : LE DOUBLE-CLIC ouvre UNE
FENÊTRE (plus jamais une console), le journal du moteur y défile EN DIRECT,
tout est autonome — la loi 0 clic. Les exe sont des PE32+ GUI (zig cc 0.17.1,
la voie du patron v200) ; **la limitation nommée reconduite : pas de Windows
au bac, les exe attendent leur premier geste à ton poste, LES .BAT DEMEURENT
LES REPLIS ÉPROUVÉS** (le moteur porte tout le poids, la fenêtre suit).

## LES TROIS KITS AU COFFRE /livrables (recoupés byte-byte par re-téléchargement)

1. **TRIADE_kit_geste1_machine_0clic_v110.zip** (215 115 o, sha256 8e12ac49…)
   — le geste 1 machine : le moteur BYTE-BYTE du v100 (vécu à ton poste à la
   553), seul l'exe change (la GUI). La fenêtre : l'état vivant, l'heure
   écoulée, le journal au défilement, le dossier du kit s'ouvre au terme ;
   si tu fermes pendant le run, l'exe DEMANDE avant d'arrêter le moteur.
2. **TRIADE_kit_dudect_0clic_v110.zip** (193 565 o, sha256 49a70553…)
   — le geste 4 : LE RUNBOOK V193 PORTÉ EN MOTEUR (le constat fail-closed,
   la compilation du mesureur SCELLÉ depuis la source, l'empreinte CPU ET la
   fréquence consignées AVANT tout run, n=10 runs × N{60,200,400} × les
   QUATRE cibles, l'affinité posée par le mesureur même, le split verbatim à
   l'arborescence de l'agrégateur, le témoin, le scellé). LA MACHINE SE
   NOMME À SON EMPREINTE (m<6hex> du CPU + l'hôte) : déploie le MÊME zip sur
   la SECONDE machine, double-clique — les DEUX mailles vivront distinctes.
   Le turbo au BIOS reste À TA MAIN au témoin (illisible du WSL, nommé).
   L'AGRÉGATEUR SCELLÉ (byte-byte) n'est invoqué qu'aux DEUX machines
   (l'intervverrouillage ÉPROUVÉ au bac : il lit l'arbre du moteur et
   REFUSE avec les manques nommés).
3. **TRIADE_kit_murs_formels_0clic_v110.zip** (234 808 o, sha256 5d543f9b…)
   — la vague 36 P2 : LE RUNBOOK PORTÉ EN MOTEUR (la chaîne
   tamarin+maude reconduite, LES DIX PAIRES au budget 600 s, LA COMPOSITION
   aux CINQ TAILLES prescrites, LE REJEU L3, l'analyseur bootstrap). Les
   tailles au-delà de ta RAM (49,5 · 82,0 Gio) sont NOMMÉES au journal : le
   mur atteint est le mur PHYSIQUE — le datum se consigne avec son écart.
   Les pièces d'ajout : CF3-v3d.spthy, CF3-v3.spthy, table_operandes.py et
   les CINQ synthèses d'antan — TOUTES byte-byte, consignées au manifeste.

## LE GESTE (le pas-à-pas — le LISEZMOI de chaque kit le porte entier)

1. prendre le zip au /livrables (ou les liens du chat) ;
2. le déziper où tu veux (Téléchargements, par exemple) ;
3. DOUBLE-CLIQUER l'exe — LA FENÊTRE s'ouvre, le moteur part SEUL, attendre
   (geste 1 : 100 min à 4 h ; dudect : 10-30 min par machine ; murs-formels :
   1,5 à 3 h) ;
4. déposer le zip des preuves AU COFFRE (geste 1 : /archive/test ; les deux
   autres : /test) ; le dudect : la MÊME chose sur la SECONDE machine, puis
   SIGNER le témoin à la main au retour.

## L'ÉTAT DES PIÈCES

- l'atelier au dépôt : `atelier-tests-windows-0clic-v100/` (le plan, le
  rapport, sources-exe/ LE PATRON + les trois sources + la note de
  compilation, les trois kits dépliés, preuves-bac/ les épreuves) ;
- les épreuves au bac : LE MÉCANISME SEUL — les trois exe PE32+ GUI ; les
  trois constats au ZIP DÉPLIÉ 17/17 · 13/13 · 26/26 ; le SMOKE dudect (la
  compilation réelle du mesureur scellé + un run N60 aux QUATRE cibles + le
  split 4×121 lignes) ; l'intervverrouillage agrégateur (il REFUSE, les
  manques nommés) ; le SMOKE murs-formels (la chaîne bâtie + LE REJEU L3
  RÉEL : VERIFIED, 1 122 PAS, 31,3 s — le témoin d'antan exact + l'analyseur
  au témoin : exit 0, la série d'antan recomposée au chiffre) ; la garde
  scan_secrets : 0 détection sur 60 pièces ;
- AU COFFRE : les trois zips au /livrables (ids 1ZBD-yDV… · 124ceNx4… ·
  17v2DOu9…).

## LES PIÈGES NOMMÉS

- gcc requis UNE fois au WSL pour le dudect (`sudo apt install
  build-essential`) — le moteur le nomme s'il manque, il ne sudo jamais ;
- le seuil 11 Gio du geste 1 et des murs-formels : le .wslconfig nommé au
  journal si le WSL voit moins que la machine ;
- le t affiché au journal du dudect est L'AFFICHAGE du mesureur, jamais un
  verdict — l'agrégateur seul juge au retour des deux machines ;
- un run déjà scellé est SAUTÉ (la reprise à l'acquis) ; le manifeste ne
  liste jamais les sorties générées au geste.

## traité le

- (à la main du maître : la consigne vit AU-MAITRE/ jusqu'à son geste — les
  trois kits pris et vécus ; elle passera à TRAITEES/ à la clôture du cycle)

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : les trois exe GUI 0-clic livrés au /livrables (l’Entrée 576, zips recoupés byte-byte). Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.
