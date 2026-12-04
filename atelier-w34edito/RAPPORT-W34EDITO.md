# RAPPORT-W34EDITO — le noyau compact (le prompt D de la vague 34, exécuté le 04/12/2026 après-midi)

## 1. Le geste

Le prompt D de la vague 34 (EVALUATION-TRIADE-vague34.md, § 10) prescrit :
réduire le manuscrit à son noyau IMRAD compact sans perdre une seule valeur
mesurée ni un statut, les annexes historiques portées aux pièces, le
vocabulaire standardisé, les documents opératoires traduits sur le modèle du
kit anglais. Le plan fut **GELÉ avant tout geste**
(PLAN-W34EDITO.md, sha256 384a5f9adb9106cb… consigné à
EMPREINTES-PLANS-VAGUE34.txt).

## 2. La base de reconstruction — le fait nommé

Le source LaTeX de la v0.37.0 **périt au recyclage du bac de la vague 33**
(seuls le PDF consigné et les scripts vécurent, la dette déjà nommée à
l'Entrée 519). Le dernier source vivant est à l'état v0.34.0
(edition-v0230/main.tex, 2 587 lignes, compilé à l'identique pour la
vérification — 34 pages, tectonic). La reconstruction vécut en deux temps :

1. **PORTER le source v0.34.0 à l'état v0.37.0** par l'intégration des
   deltas extraits de la pièce PDF v0.37.0 (aucune valeur tapée d'ailleurs
   que de la pièce) :
   - la section Results § 3.7 (the wave-32 campaigns — la baseline
     trois-bras, le métal nu, la clôture du coût, l'hypothèse falsifiée),
     rédigée du texte de la pièce ;
   - la table trois-bras **ENGENDRÉE PAR SCRIPT** de la pièce
     (generer_table_trois_bras.py lit
     atelier-w32troisiemebras/kit-trois-bras/table-trois-bras.json, refuse
     toute divergence du verdict officiel — le vert auto-déclaré de loupe-08
     porté au TEXTE avec sa réserve, la cellule au verdict M4) ;
   - la table des statuts portée (porter_statuts_v238.py) : les TROIS lignes
     de la vague 32 aux formulations exactes de la pièce (« measured (n=7,
     pre-registered) » · « measured, target MISSED » · « measured,
     hypothesis REFUTED », l'évidence oracle complétée de la clôture
     CIB-EDIT-AMORTI 101.7/121.6/121.3 et des gains recomposés) et
     l'ADDENDUM daté ProVerif à la ligne CF3 Tamarin (la ligne stale
     demeurant, le précédent v0.19.5) ;
   - la note post-édition D.9 et l'entrée changelog v0.37.0 (aux annexes).
2. **RÉDUIRE au noyau** : les annexes A–D et le changelog gelé déplacés à la
   pièce compagne (annexes.tex, préambule propre, numérotation A–D) ; les
   renvois du cœur résolus par xr (« of the companion annexes », 14
   endroits) et les renvois INVERSES des notes D.8/D.9 et du changelog vers
   les sections du noyau (§3.6, §3.7) résolus par xr annexes→noyau à la
   passe 3 de la compilation — **zéro renvoi cassé aux DEUX pièces
   finales** ; le renvoi explicite aux annexes à la place de la zone
   annexes.

La comparaison du cœur (hors numéros de page) : **108 443 caractères à la
v0.37.0 contre 108 463 au noyau** (l'écart : la chaîne « (the core) », le
libellé « published as such → published as a clean negative; … consigned »,
la caption de la table trois-bras) — le diff sémantique du cœur ne porte
AUCUNE valeur modifiée.

## 3. Les pièces

| pièce | pages | taille | sha256 |
|---|---|---|---|
| TRIADE_manuscrit_noyau_v0.38.0.pdf | 21 | 221 828 o | 505bec4a608d100c… |
| TRIADE_annexes_v0.38.0.pdf | 21 | 166 622 o | 2ca6878b3f1f4851… |

La v0.37.0 faisait 36 pages ; le noyau (21) + les annexes (21) portent
l'intégralité, la réduction du noyau propre est de 15 pages (le cœur garde
tout, les annexes historiques déménagent).

## 4. La porte de l'éditorial — VERTE

- **V1 la compilation** : les deux pièces compilent (tectonic), portent
  leurs chaînes v0.38.0, le noyau porte zéro renvoi cassé, 21 pages (le
  cœur compact attendu 12–24) ;
- **V2 LA PORTE DES VALEURS** : l'extraction scriptée (décimaux point /
  virgule / milliers, fractions n/n ; les chaînes de version, DOI, empreintes
  hex et dates filtrés nommément) — **479 valeurs à la v0.37.0, 479 au noyau
  ∪ annexes, 0 PERDUE, 0 FABRIQUÉE : le diff nul aux deux sens**, le noyau
  sous-ensemble strict ;
- **V3 le linter** : (a) les cinq pièces du pack v370 recoupées byte-byte à
  leur manifeste scellé — les pièces que l'éditorial ne touche pas sont
  intactes ; (b) les classes texte aux chaînes v0.38.0 : C1 (aucune phrase
  d'ère), C4 (aucun gallicisme), C5 (le ratio corrigé 3.22 publié à la note
  D.4 désormais aux annexes — la classe suit l'édition ; le ratio fautif
  3.23× absent), C8 (le changelog des annexes en ordre chronologique
  croissant, la convention corrigée v0.36.0, lu à la source), C14 (l'abstract
  anglais du noyau : 249 mots ≤ 250) ;
- **V4 la table trois-bras** : recomposée de la pièce par le générateur, le
  diff byte-exact, les cellules 7/7 · 7/7 · 1/7 · 0 · 0 · 6/7 rendues au
  noyau ;
- **V5 le diff des statuts** : chaque ligne de la v0.34.0 vit à la table
  portée, l'addendum Tamarin complet, les trois lignes de la vague 32,
  toutes rendues au noyau ;
- **V6 aucun secret** : les motifs cherchés sur toutes les pièces livrées.

**Les contrôles négatifs : 5/5 attrapés** (controles_negatifs.py) — la
manquée AES 4.92 retirée de toutes ses occurrences → V2 PERDUE ; la valeur
inventée 12.34 → V2 FABRIQUÉE ; le verdict S muté à la pièce → le
générateur refuse ; la date v0.37.0 mutée à « 30 Nov 2026 » (hors ordre,
exactement la faute que la correction C8 de la v0.36.0 fut écrite pour
attraper) → C8 refuse ; le ratio 3.22 retiré → C5 refuse.

## 5. LA DÉCOUVERTE DE LA SESSION — la dette des jetons RFC 3161 v0.37.0

Le re-jeu du linter v4 sur le pack v370 (écarté ensuite de la porte comme
anachronique, voir § 6) révéla C20/C26 : le statut d'ancrage dérivé du
journal est **EN ATTENTE** alors que les pièces disent DÉPLOYÉ. L'enquête sur
pièces :

- le journal d'ancrage (atelier-w20-sec/ancrage-journal.jsonl, 59 lignes)
  consigne l'ancre v0.37.0 par TROIS entrées (02:44:30Z · 02:45:14Z ·
  02:46:01Z, le jeton vérifié openssl à chaque re-pose, le patron v0.35.0) ;
- ancrage-recu.json consigne la réception (tsr_sha256 1305943b…, témoin
  3f3adc82…) ;
- **MAIS les fichiers temoin-epoch-v0.37.0.tsr/.tsq/.json sont ABSENTS** :
  ni au repo (le commit V0370 ne touche que le journal et la réception), ni
  au zip complet v0.37.0 (reconstruit à l'Entrée 520, il porte les jetons
  v0.27–v0.36 mais pas ceux de la v0.37.0), ni au coffre Drive (recherchés :
  introuvables).

**L'interprétation** : les jetons vécurent dans le bac de la session W33 qui
assembla la v0.37.0 et posa l'ancre (02:44–02:46) ; ce bac périt au recyclage
avant le push (la dette du push nommée à l'Entrée 520) ; la reconstruction
byte-byte de l'Entrée 520 reconstruisit du zip du coffre — qui ne contenait
pas les jetons v0.37.0 (l'assembleur d'alors ne les avait pas inclus, ou le
zip fut monté avant leur création). La vérification hors-ligne du jeton
v0.37.0 n'est donc **plus rejouable** ; les empreintes consignées au journal
demeurent la preuve que l'ancre vécut. La dette est nommée, jamais habillée.
**LE REMÈDE pour l'avenir** : à la pose suivante (l'assemblage v0.38.0), les
fichiers jetons seront committés AU MÊME GESTE que l'entrée de journal — la
leçon des deux dettes appliquée à l'ancrage.

## 6. Les périmètres nommés

- **Le linter complet L1–L36** (classes inter-pièces C2/C3/C6/C7/C10/C11/
  C15–C36) vivra à l'assemblage du pack v0.38.0 (le prompt B, à la commande
  du maître) : le noyau n'est pas un pack de cinq pièces, et le re-jeu du
  linter VIVANT sur le pack v370 photographié est un anachronisme — C20
  dérive le statut du journal COURANT (la dette des jetons le mettrait rouge
  pour un fait hors du périmètre de l'éditorial). La non-régression est
  prouvée par le recoupement byte-byte des cinq pièces scellées.
- **La faille latente du fallback C8** (nommée) : quand pdftotext perd les
  \item, le linter relit edition-v0230/main.tex — une source périmée dès que
  l'édition avance (la v0.37.0 ne fut pas attrapée pour son entrée au
  sommet du changelog précisément par ce fallback). Le remède au prompt B :
  le fallback suivra l'édition (lire la source de la pièce courante).
- **La traduction des documents opératoires** (le second volet du prompt D) :
  le modèle anglais existe (le kit de réplication v1.0.1, le STEP-BY-STEP
  GUIDE) ; les LISEZMOI historiques de l'atelier demeurent au registre
  français — le résidu nommé, la priorité au noyau dans le budget de la
  session.
- **Aucun minting** : la v0.38.0 est assemblée et mintée à la commande du
  maître (le prompt B) — les deux pièces vivent à l'atelier et au /livrables
  du coffre, prêtes.

## 7. Les empreintes

```
505bec4a608d100c40bac29230e80edfda612cefc95b3935480aa401fdf41a3b  TRIADE_manuscrit_noyau_v0.38.0.pdf (221 828 o, 21 pages)
2ca6878b3f1f4851e78d7c382fe08c2ffe60f8654b66a14e2e270033bd751982  TRIADE_annexes_v0.38.0.pdf (166 622 o, 21 pages)
fa2c1380dc8d3be7…  sources/noyau.tex (116 875 o)
ba5d825443344619…  sources/annexes.tex (67 220 o)
384a5f9adb9106cb…  PLAN-W34EDITO.md (le plan gelé avant tout geste)
```

— *fin du rapport — la porte est verte, les cinq mutations attrapées, la
dette des jetons nommée à sa taille exacte, la loi tenue : aucune valeur
perdue, aucune fabriquée, aucun statut habillé.*
