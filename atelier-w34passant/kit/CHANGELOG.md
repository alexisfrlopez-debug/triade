# CHANGELOG — le kit de réplication TRIADE

## v1.0.1 (2026-12-04) — l'épreuve du passant intégrée (cinq défauts du kit nommés, corrigés, re-testés)

La première session d'agent neutre (l'épreuve du passant, le prompt B du kit)
a vécu le guide sur une machine vierge et rendu les DEUX témoins EXACTS
(autotest κ VERT ; l'oracle à la graine 20261201 : 6 156 cas verts, empreinte
c82fa518152c9e59 — IDENTIQUE au bac de génération). L'autonomie du kit a tenu :
aucune étape n'exigea de connaissance externe. La session alla ensuite au-delà
de son périmètre M0' (elle rédigea les huit notations M1' et commença le juge)
et nomma cinq manques — chacun est un défaut du kit, corrigé ici
(documentation seule ; AUCUN code touché) :

1. **La route outillée de M1' n'était pas documentée** : le kit livre l'outil
   d'arithmétique d'adresses de l'auteur (`outils/auteur.py`) et le bâtisseur
   d'image (`build_m3.py`), mais le guide n'en parlait pas — le passant dut
   ré-inventer un générateur deux-passes. → § M1' documente désormais la route,
   le format des brouillons, les conventions d'adressage (RVA vs VA) et la
   table des slots.
2. **La discipline de slots D8 était implicite** — les premières rédactions du
   passant dépassèrent trois slots et durent être compactées. → § M1' porte la
   table des slots (layout.py) et les passes de compaction éprouvées.
3. **La commande du juge et ses durées manquaient** — le passant écrivit sa
   propre boucle de diagnostic et y perdit son budget de séance. → § M2' donne
   les commandes exactes (build / --verifier), le diagnostic par module avec
   timeout, et les durées mesurées (le bac : fractions de seconde par suite ;
   la machine du passant : ~1 min par suite).
4. **OPT-14 était décrit comme une grille, pas comme une campagne** — elle
   exige une boucle d'agent dédiée par tâche. → § M2' le dit.
5. **La nature multi-séances de la double annotation n'était pas énoncée** —
   ≥ 50 défauts VÉCUS s'accumulent le long du développement, jamais forcés. →
   § M2' le dit.

Re-test après correction (les deux témoins re-rendus sur le kit corrigé) :
autotest κ VERT (quatre accords exacts + la garde n ≥ 50) ; oracle à la
graine 20261201, volume réduit : 6 156 cas verts, empreinte c82fa518152c9e59 ;
proxy.exe reconstruit byte-identique (sha256 bf02769fa324ff79…) ; build
--verifier au volume réduit : R5 100 %, 524 verrous structurels, 6 156 cas
verts. Aucun fichier autre que les guides, le README, le présent CHANGELOG et
verification-w34/ ne change contre v1.0.0.

L'état du premier passant (publié tel quel, jamais habillé) : M0' EXACT ;
M1' 8/8 notations rédigées et scellées R5 100 % ; au juge (vérification
développeur, la mesure interrompue au budget complétée sur l'oracle
déterministe) : 2/8 verts (http-03, http-06), 6 rouges aux fautes nommées ;
M2' non atteint. La réplication N=2 demeure ouverte — le kit corrigé est la
voie.

## v1.0.0 (2026-12-04) — la publication initiale

Le kit de réplication autonome (la vague 33, le prompt B) : 198 fichiers —
la cible M3-HTTP (13 spécifications de couche I, l'oracle, la notation de
référence), l'annotateur F/L au calculateur κ autotesté, l'extracteur de
journal, le modèle de rapport, le prompt de l'agent neutre. Témoins :
autotest κ VERT ; oracle à la graine 20261201 : 6 156 cas verts, empreinte
c82fa518152c9e59.
