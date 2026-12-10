LE SCELLÉ DE LA SESSION DE CALIBRATION F/L — LE CODAGE DU DÉVELOPPEUR ORIGINAL
================================================================================
(PIÈCE DU MAÎTRE — À NE PAS REMETTRE AU RÉPLICATEUR AVANT SON RENDU ; le
complément de CALIBRATION-10CAS-FL-N2.md § 6 ; le codage fut posé et scellé
AVANT la remise de la feuille ; sa vérification : la chaîne canonique
ci-dessous, son sha256, la ligne SCELLÉ de la pièce remise — IDENTIQUES.)

0. LE SCELLÉ (la vérification, d'abord)
--------------------------------------------------------------------------------
LA CHAÎNE CANONIQUE (dix paires « id=classe », jointes par « ; », l'ordre
C01..C10, UTF-8, aucun saut de ligne) :

  C01=L1;C02=L1;C03=L2;C04=F5;C05=L3;C06=L3;C07=F4;C08=F3;C09=L1;C10=F4

SON SHA256 :

  849fc0a874c6949005e2fcff86e8d653e3bdc57b5cf97983c45f5acaff856535

  Vérification :
  python3 -c "import hashlib; s='C01=L1;C02=L1;C03=L2;C04=F5;C05=L3;C06=L3;C07=F4;C08=F3;C09=L1;C10=F4'; print(hashlib.sha256(s.encode()).hexdigest())"
  → doit rendre la ligne SCELLÉ de CALIBRATION-10CAS-FL-N2.md § 6, IDENTIQUE.

LA COUVERTURE (huit classes, la pesée) : L1 ×3 (C01 · C02 · C09) · L2 ×1
(C03) · L3 ×2 (C05 · C06) · F3 ×1 (C08) · F4 ×2 (C07 · C10) · F5 ×1 (C04) ;
F1 et F2 demeurent étalonnées par les exemples publiés E1/E4 — les dix cas
visent les zones où le signal d'antan vacilla (κ = +0,3144 à n = 35,
l'arbitrage L1/L2 partagé 7/7).

1. LE CODAGE ET SES MOTIVATIONS (dix lignes, la loi du un)
--------------------------------------------------------------------------------
C01 → L1  [CHEMIN-PUBLIÉ] — la sémantique du bloc contredit son contrat de
  couche I : le cas incomplet a des champs DÉFINIS, publier rdx/r8 est la
  faute de la notation elle-même. Le round-trip vert ne prouve que les
  octets — jamais la sémantique. (La lecture L2 « l'orchestration des
  champs de l'enregistrement » sera discutée : le labo tient que
  l'enregistrement du chemin vit AU CONTRAT de http-01, pas à
  l'agencement entre blocs.)

C02 → L1  [HORS-BORNÉ] — le piège E5 À L'ENDROIT : DÉTECTÉ par le harnais
  (l'émulateur interrompt et nomme l'adresse), CAUSÉ par la notation (un
  crash sur entrée hostile est l'ABSENCE du comportement défini — chaque
  octet non fiable a un comportement au contrat). Pas L3 : l'instrument
  n'a fait que CRIER la faute d'un autre.

C03 → L2  [SLOT-DÉPASSÉ] — la faute vit dans l'AGENCEMENT : la notation
  contre le plan de layout (D8, les slots de BLOCS_M3) ; la logique du
  bloc était saine, aucune entrée ne fut mal servie. LA FRONTIÈRE L1/L2
  (celle que l'arbitrage d'antan partagea 7/7) : le labo tient L2 quand le
  contrat violé est le PLAN D'ORCHESTRATION (la place dans l'image,
  l'ordre, les états partagés), L1 quand c'est la SÉMANTIQUE du bloc à
  l'entrée. Ce cas est le SONDAGE de cette frontière — le désaccord y est
  attendu, la discussion y tranchera la clause.

C04 → F5  [SESSION-COUPÉE] — le POSTE : la machine lente, le budget temps
  de la séance ; rien de la pièce, rien du scénario, rien de l'API. Le
  précédent E8 (la vitrine morte par le journal d'événements — la mort
  nommée par le système sur CE poste) : l'environnement d'exécution FAIT
  PARTIE du monde du défaut. La lecture « aucun défaut, un simple
  événement » est défendable — si le réplicateur la tient, la discussion
  nommera CE QUI DISTINGUE un événement d'un défaut (la réponse du labo :
  la mesure fut INTERROMPUE — un effet mesurable sur la campagne, comme
  les runs tierce machine de la grille F5).

C05 → L3  [SONDE-PYTHON] — la faute vit dans le code de l'INSTRUMENT
  lui-même : la sonde appela une fonction INEXISTANTE ; la pièce fut
  acquittée sur pièces (l'autopsie, le simulateur). LE CONTREPOINT E3
  ([FREE-SANS-TYPE] → F4) : là, un appel CORRECT DANS SON PRINCIPE violait
  le typage d'une API RÉELLE (une convention du système) ; ici, la cible
  n'EXISTAIT PAS — la faute est la CONSTRUCTION de la sonde. La clause à
  écrire si le désaccord le motive : F4 quand une convention d'API réelle
  est violée par l'appel ; L3 quand l'instrument invoque ce qui n'existe
  pas ou se brise de lui-même.

C06 → L3  [T0-PÉRIMÉ] — le SCÉNARIO DE LABORATOIRE portait un littéral
  périmé : l'instrument, pas la pièce (AUCUNE porte touchée, le résidu
  divulgué non compté). L3 PUR — « le scénario de laboratoire » vit dans la
  définition même de la classe ; l'accord est attendu ici, il ANCRE la
  lecture L3 avant les cas plus ambigus.

C07 → F4  [CORBEILLE-VIDE] — les EXIGENCES DE FORMAT de l'API : le PATCH au
  corps vide est un no-op DOCUMENTÉ, le corps doit porter {"trashed": true}.
  LE PRÉCÉDENT E3 : la convention de l'API code F4 MÊME quand la faute
  d'appel vit dans un outil du labo — ce qui a failli, c'est la
  méconnaissance de l'exigence de format, pas la structure de
  l'instrument. La lecture L3 (« le script du labo ») sera discutée : le
  labo tient F4 — la classe décrit le MONDE de la faute (la convention
  d'API), pas l'EMPLOYÉ qui la faussa.

C08 → F3  [SONDE-EXE] — ce que le VRAI chargeur fait que le scénario de
  laboratoire ne modélisait pas : la résolution des imports d'un EXE
  N'EXISTE PAS dans le monde modélisé — la règle des pièges E2 contre E1
  (le COMPORTEMENT au-delà du modèle est F3, pas F1). LA GRILLE ELLE-MÊME
  PORTE LA TENSION : sa rangée F3 cite [SONDE-EXE], sa rangée L3 cite « le
  faux négatif structurel de la sonde » — LE MÊME RÉCIT sous DEUX
  RANGÉES. Le labo tient F3 : la CAUSE RACINE est le comportement du
  chargeur réel ; l'aveuglement de la sonde en est la CONSÉQUENCE (le
  fruit, jamais la racine). SI le réplicateur tient L3, LA DISCUSSION
  DOIT COURIR — c'est la sous-spécification la plus probable de toute la
  grille : le cas où la conséquence-fruit vit dans une autre classe que
  la cause-racine. AMENDEMENT CANDIDAT : « la classe de la CAUSE RACINE
  l'emporte ; la conséquence dans l'instrument se consigne en remarque,
  jamais en classe » — et l'exemple L3 de la grille renommé pour porter
  le nom de l'instrument seul.

C09 → L1  [ÉMISSION-REFUSÉE] — le refus -6 était le SYMPTÔME terrain d'une
  faute de la NOTATION : la pose non canonique du buffer (l'erratum n° 9) ;
  la preuve A/B est DÉFINITOIRE — les trois octets de la réparation tuèrent
  le refus, le noyau inchangé, le suspect générationnel éliminé. Le labo
  tient L1 : la notation contredit son plan, le terrain ne fit que le
  RÉVÉLER. DEUX CONTREPOINTS seront discutés : F2 (la pose est la
  convention d'appel du vrai noyau — si la norme violée vit AU NOYAU et
  non au contrat de couche I, la lecture F2 tient) et F4 (le refus nommé
  -6 — la règle des pièges y répond : un refus nommé est F4 quand le
  refus EST la faute ; ici le refus est la MANIFESTATION, la faute est la
  pose). La clause à écrire si le désaccord le motive : la frontière
  L1/F2/F4 quand la faute de la notation se VOIT en refus du réel.

C10 → F4  [RÉCEPTION-COUPÉE] — le refus NOMMÉ (-7) rendu par l'API réelle à
  la première lecture : le code d'erreur du système, son comportement aux
  limites ; la pièce était PARFAITE et ÉMISE (le CH parti par le VRAI
  afd.sys) — le refus appartient à la chaîne réelle, pas à la notation, et
  il fut REPRODUIT IDENTIQUE ×2 (le passager transitoire éliminé : une
  structure, pas un accident). LE CONTREPOINT E8 (F5) : la vitrine morte
  par le journal d'événements fut F5 parce que JAMAIS REPRODUITE AILLEURS
  — le propre du poste ; ici la REPRODUCTIBILITÉ fait la différence : un
  refus nommé et reproductible est une LIMITE DE L'API (F4), un refus
  nommé et irrégulier est un ÉTAT DU POSTE (F5). AMENDEMENT CANDIDAT si
  le désaccord le motive : la clause de reproductibilité à la frontière
  F4/F5.

2. LES ZONES DE DISCORDEMMENT ATTENDUES (la carte, pour conduire la discussion)
--------------------------------------------------------------------------------
- LA FRONTIÈRE L1/L2 (C01 · C03) — celle que l'arbitrage d'antan partagea
  7/7 ; la clause proposée : L1 quand le contrat VIOLÉ est la sémantique du
  bloc à l'entrée ; L2 quand c'est le plan d'orchestration (slots, ordre,
  états partagés, agencement entre blocs) ;
- LA FRONTIÈRE L3/F4 (C05 · C07) — la clause proposée : F4 quand une
  convention d'API RÉELLE est violée ; L3 quand l'instrument se brise de
  lui-même (fonction inexistante, compteur fautif, scénario périmé) ;
- LA CAUSE CONTRE LA CONSÉQUENCE (C08) — la clause proposée : la classe de
  la cause racine l'emporte, la conséquence-fruit se consigne en remarque ;
- LE SYMPTÔME TERRAIN D'UNE FAUTE DE NOTATION (C09) — la clause proposée :
  quand la réparation de la notation tue le refus du réel, la faute vit à
  la notation ;
- LA FRONTIÈRE F4/F5 (C10) — la clause proposée : la reproductibilité fait
  F4, l'irrégularité du poste fait F5 ;
- L'ÉVÉNEMENT CONTRE LE DÉFAUT (C04) — la clause proposée : ce qui
  INTERROMPT ou fausse la campagne de mesure vit au monde du défaut (F5
  quand c'est le poste).

AUCUNE de ces clauses ne s'écrit SEULE : chacune naît d'un désaccord NOMMÉ,
motivé par l'item qui le révéla, daté — l'amendement append-only à la forme
de la pièce remise § 5. Si la session s'accorde sur tout, AUCUN amendement :
la grille tient telle quelle (ce serait aussi une donnée — la cause du
κ d'antan serait alors ailleurs : le désaccord systématique, pas la grille).

3. LE DÉROULÉ DE LA CONFRONTATION (le patron)
--------------------------------------------------------------------------------
1. VÉRIFIER LE SCELLÉ devant témoin (la commande § 0) — l'empreinte rendue
   == la ligne SCELLÉ de la pièce remise ;
2. LIRE les dix paires une à une (l'ordre C01..C10) : accord → nommé ;
   désaccord → la discussion court SUR L'ITEM (la cause racine, la loi du
   un, les exemples étalonnés) — chaque discussion consignée au journal ;
3. AMENDER append-only si une sous-spécification est révélée (jamais
   silencieux, jamais pour l'amour d'un κ plus haut) ;
4. CONSIGNER le bilan de session DES DEUX CÔTÉS (accords · désaccords ·
   amendements · le temps) — puis le réplicateur continue : M1' (les huit
   notations http-01..08, le guide du kit).

LES FRONTIÈRES : le codage du réplicateur JAMAIS retouché ; ce codage
JAMAIS retouché (les deux feuilles demeurent des pièces intactes) ; le κ
de la passe n ≥ 50 JAMAIS calculé sur des annotations retouchées ; la
règle κ ≥ 0,61 sur n ≥ 50 INCHANGÉE, pré-enregistrée ; N=2 se déclare au
protocole des deux journaux — jamais ici.
