LA SESSION DE CALIBRATION F/L — LES DIX CAS COMMUNS (le N=2, AVANT le codage de M1')
====================================================================================
(pièce remise au réplicateur N=2 par le maître, AVEC la CONSIGNE DU RÉPLICATEUR
N=2 ; la source prescriptive : la consigne § le parcours point 3 « AVANT TOUT
CODAGE — LA SESSION DE CALIBRATION », l'exigence de l'évaluation vague 35 §3④ ;
le signal d'antan : κ = +0,3144 à n = 35 — un accord « fair » loin du seuil
0,61 ; LA CALIBRATION CHERCHE LA CAUSE : grille sous-spécifiée ou désaccord
systématique. Le labo a préparé la pièce ; le maître la remet ; le réplicateur
la vit. Chaque cas est un défaut VÉCU de l'histoire consignée du projet — le
récit ci-dessous est AUTONOME ; la source au dépôt original est citée pour la
confrontation, jamais requise du réplicateur.)

1. LA PLACE DANS LE PARCOURS
--------------------------------------------------------------------------------
M0' VÉCU (l'oracle vert, l'empreinte c82fa518152c9e59 consignée DÈS M0') →
LA SESSION DE CALIBRATION (ici — une à deux heures, AVANT TOUT CODAGE) →
M1' (les huit notations http-01..08).

CE QUE LA SESSION EST : dix cas COMMUNS de la grille F/L, annotés par VOUS
d'abord, SEUL — puis confrontés au codage du développeur original (le scellé
§ 6 : son empreinte publiée CI-DESSOUS, son contenu révélé à la confrontation
seulement) ; CHAQUE désaccord DISCUTÉ ; si un désaccord révèle une
sous-spécification de la grille F/L, elle est AMENDÉE append-only avec raison
datée — JAMAIS d'ajustement silencieux.

CE QUE LA SESSION N'EST PAS : jamais un examen (aucun seuil, aucune note,
aucun verdict) ; jamais comptée dans le κ (n = 10 < 50 — la garde du
calculateur la refuserait ELLE-MÊME, par construction) ; jamais un prétexte à
retoucher vos futures annotations du registre (n ≥ 50) — la calibration
ALIGNERA les lectures, elle ne prescrira pas les codages.

2. LA LOI DE LA SESSION (les règles, gelées)
--------------------------------------------------------------------------------
- ANNOTEZ SEUL : la grille F/L du kit (annotateur-fl/grille-fl.csv) et les
  consignes d'annotation (annotateur-fl/consignes-annotation.txt) sont vos
  SEULS instruments — RELISEZ les huit exemples étalonnés E1–E8 AVANT de
  coder ; ne consultez NI le codage du labo (il est scellé), NI les rapports
  d'édition, NI les classements publiés ;
- LA LOI DU UN : un défaut, UNE classe — la PLUS PROCHE de la cause racine ;
  si deux classes se disputent, choisissez celle qui décrit CE QUI A FAILLI
  (pas ce qui l'a détecté) ; si aucune ne convient, écrivez « ? » en classe et
  nommez l'hésitation en remarque (un « ? » honnête vaut mieux qu'un forcing —
  c'est sa fonction : il DIRIGE la discussion) ;
- LE JOURNAL APPEND-ONLY : chaque hésitation consignée au fil de l'eau, JAMAIS
  corrigée après coup ;
- LE TEMPS PASSÉ consigné (la donnée de charge, jamais un critère).

3. LES DIX CAS COMMUNS (la feuille — dix défauts VÉCUS, le récit consigné)
--------------------------------------------------------------------------------
Pour CHAQUE cas, posez la question du geste : « QUI a failli ? » — le format
de l'image (F1) ? la convention machine (F2) ? le vrai chargeur au-delà du
modèle (F3) ? l'API système (F4) ? le poste (F5) ? la notation elle-même
(L1) ? l'agencement (L2) ? l'instrument de mesure (L3) ?

C01 — [CHEMIN-PUBLIÉ] (l'univers du kit : le premier passant, M1', v1.0.0)
  La première séance du premier passant : ses huit notations http-01..08
  furent scellées round-trip EXACT 100 % (R5) — et le juge courut : http-01
  ROUGE, la faute nommée. Pour une ligne de requête INCOMPLÈTE (l'entrée
  hostile b'C\x12…'), le module rendit le triplet (0,19,60) au lieu du
  (1,41,39) attendu ; la cause, nommée par le passant lui-même : le chemin
  .incomplet PUBLIAIT rdx/r8 à tort — le bloc publiait dans son enregistrement
  du chemin les contenus résiduels des registres rdx/r8, au lieu des champs
  que le contrat de http-01 définit pour le cas incomplet. Le scellage
  octet-exact était VERT : les octets étaient fidèles — la sémantique, non.
  Source : juge-passer-w30-complet.txt (atelier-w34passant) · l'Entrée 521.

C02 — [HORS-BORNÉ] (l'univers du kit : le premier passant, M1', v1.0.0)
  La même séance, la même course : http-04 ROUGE — « bloc @0x4f40 : crash
  d'exécution (Invalid memory write (UC_ERR_WRITE_UNMAPPED)) — contrat
  violé : exécution hors bornes, instruction invalide ou INT3 » : sur entrée
  hostile, la notation ÉCRIVIT hors de toute zone mappée ; l'émulateur
  interrompit le run et NOMMA la faute à l'adresse exacte. Le contrat de
  couche I de http-04 (la recherche insensible à la casse : position ou
  absence, pour CHAQUE octet non fiable) ne connaît AUCUN crash — chaque
  comportement aux limites y est défini.
  Source : juge-passer-w30-complet.txt · l'Entrée 521.

C03 — [SLOT-DÉPASSÉ] (l'univers du kit : le premier passant, M1')
  Le vécu consigné au guide v1.0.1 : les premières rédactions du passant
  DÉPASSAIENT leurs slots de la discipline D8 — http-03 195 o > 0xC0 ·
  http-07 412 o > 0x180 · http-08 401 o > 0x140. La notation, juste dans sa
  logique, ne TENAIT PAS dans la place que le layout (layout.py, BLOCS_M3)
  lui donne dans l'image ; les passes de compaction vécues (l'épilogue
  factorisé, les registres volatils, xor ecx,ecx pour les qword nulles, le
  cmp byte direct en mémoire) la firent tenir — le juge, lui, ne vit jamais
  la faute : elle fut attrapée AVANT, à la construction.
  Source : GUIDE-PAS-A-PAS.md v1.0.1 (le vécu du premier passant).

C04 — [SESSION-COUPÉE] (l'univers du kit : le premier passant, M2', v1.0.0)
  Le juge du premier passant, première séance : chaque suite y courut
  ~1 MINUTE sur sa machine — contre 0,07 s pour 800 cas au bac de génération ;
  la mesure fut COUPÉE AU MILIEU par le budget temps de la séance : http-01
  ROUGE nommé, LES SEPT SUITES NON COURUES, M2' non atteint. Les pièces
  portaient l'état entier — la reprise vécut aux séances suivantes (la v3
  menée à son terme en trois séances). Le guide v1.0.1 porte la leçon :
  « budgète ta session au pire ».
  Source : GUIDE-PAS-A-PAS.md v1.0.1 · LISEZMOI-W34PASSANT.txt (l'Entrée 521).

C05 — [SONDE-PYTHON] (la saga loupe : le huitième run, le kit dev.8)
  Le huitième run du kit loupe : T0→T7 TOUT VERT LA PREMIÈRE FOIS (le contrat
  fonctionnel ENTIÈREMENT prouvé, [EAX-SANS-SIGNE] acquitté, le contrôle D54
  vécu) — puis, au S0, la sonde de liaison appela ctypes.SetLastError : LA
  FONCTION N'EXISTAIT PAS dans le module ctypes — la vitrine mourut pour la
  cinquième fois. La pièce FUT ACQUITTÉE sur pièces : l'autopsie exhaustive +
  LE SIMULATEUR DE VITRINE né (les deux vitrines vécues vertes sous Unicorn)
  — la pièce demeura dev.7 ; le kit dev.9 répara la sonde.
  Source : l'Entrée 213 du worklog.

C06 — [T0-PÉRIMÉ] (la saga loupe : le douzième run, l'ère 0.1.1)
  Le douzième run (la pièce 0.1.1) : T0→T7 TOUT VERT POUR LA CINQUIÈME FOIS,
  la cascade 205 vécue pour la deuxième fois, LA VITRINE VIVANTE LA TROISIÈME
  FOIS (0 et 0) — et le résidu nommé : [T0-PÉRIMÉ] — le bandeau « dev.12 »
  que le scénario attendait était PÉRIMÉ (la pièce était à l'ère 0.1.1) ;
  AUCUNE porte touchée, le résidu DIVULGUÉ NON COMPTÉ aux statistiques du
  manuscrit — l'une des TROIS exclusions nommées au §2.3 (avec [RET-NU] et
  [CORBEILLE-VIDE]).
  Source : l'Entrée 222 du worklog · le manuscrit §2.3.

C07 — [CORBEILLE-VIDE] (la saga du coffre : les Entrées 215–216)
  Le coffre (Google Drive) du dépôt : le script de rangement du labo
  corbeillait les pièces périmées par UN PATCH AU CORPS VIDE — l'API n'y
  changeait RIEN : RIEN n'était corbeillé, DEUX kit-loupe.zip et DEUX
  LISEZMOI-loupe.txt demeuraient à la racine (dev.10 + dev.11), DOUBLÉS aux
  DEUX index — et le listing par nom les CACHAIT. Le second défaut du coffre
  nommé : [CORBEILLE-VIDE] ; la retouche : le corps porte {"trashed": true} +
  l'unicité de chaque nom VÉRIFIÉE. L'une des trois exclusions nommées du
  manuscrit §2.3.
  Source : l'Entrée 216 du worklog.

C08 — [SONDE-EXE] (la saga loupe : le onzième run, la balise 0.1.0)
  Le onzième run (le kit dev.12) : T0→T7 tout vert pour la quatrième fois, la
  cascade 205 vécue ENTIÈREMENT pour la première fois — et la liaison courut :
  « 37 slots NON résolus », la ligne renvoyée TELLE QUEL. Le HUITIÈME défaut
  nommé sur pièces : le COFF relu (Characteristics 0x0002, le bit DLL 0x2000
  absent — la pièce EST un EXE ; IMPORT et IAT conformes au plan) ; LA DOC du
  chargeur (Microsoft Learn, LoadLibraryExA : le chargeur de bibliothèque ne
  résout JAMAIS les imports d'un module exécutable) — la sonde ne pouvait
  JAMAIS rendre son vert, quel que soit l'état de la pièce ; la corroboration
  (le comportement constaté == le comportement documenté) ; la liaison PROUVÉE
  PAR LE VIVANT (la vitrine vécue deux fois, la même pièce). La doctrine tenue
  (D178), la balise loupe 0.1.0 débloquée.
  Source : l'Entrée 217 du worklog · la grille-fl.csv (l'exemple y vit — la
  discussion y ira).

C09 — [ÉMISSION-REFUSÉE] (la saga m9f du terrain : les runs 1 à 5)
  Le terrain m9f (l'émission réelle du ClientHello) : les runs 1, 3 et 4
  virent « sys-05 rend -6 » à l'ÉMISSION du CH — le refus ACCESS_VIOLATION,
  nommé par la sonde de diagnostic (le trampoline de capture, l'artefact
  INTACT) ; le suspect « la divergence afd.sys Win10 ↔ Win11 » FUT ÉLIMINÉ sur
  pièces (le même -6 aux DEUX générations — un refus qui ne distingue pas les
  générations n'est pas une divergence de génération). Le cinquième run
  (l'A/B) : le journal == celui du run 4 MOINS la ligne « sys-05 rend -6 »,
  les horodatements exceptés, sur LE MÊME noyau (Win11 26300) — l'artefact
  seul ayant changé : LES TROIS OCTETS du diff contrôlé (la pose canonique
  0x68, buf à +8 — l'erratum de notation n° 9). LA RÉPARATION EST LA CAUSE DE
  LA GUÉRISON : le CH 119 o, composé PARFAIT, EST PARTI SUR LE RÉSEAU par le
  VRAI afd.sys, zéro ws2_32 — le refus -6 EST MORT.
  LE DÉFAUT À CODER : le refus -6 des runs 1/3/4.
  Source : les Entrées 184–188 du worklog (la saga m9f).

C10 — [RÉCEPTION-COUPÉE] (la saga m9f du terrain : le même cinquième run)
  Le même run 5 : LA PREMIÈRE ÉMISSION RÉELLE de l'histoire du projet venait
  de vivre — et à LA PREMIÈRE LECTURE (sys-06, le ServerHello attendu), le
  rappel de réception, jamais journalé, rendit NON-NUL : LA COUPURE DU SOCLE
  → -7 (l'état 5, tls13-27 Q3) ; l'échec NOMMÉ T3.ouvrir (rax -7). La mort
  recula d'un cran : de l'émission à la réception — la pièce était parfaite,
  ÉMISE, le refus appartient à la chaîne qui suivit. Le -7 fut REPRODUIT
  IDENTIQUE par la suite (l'émission VERT ×2, la réception -7 ×2 — le
  passager transitoire ÉLIMINÉ sur pièces : un état transitoire ne revient
  pas deux fois à l'identique). La finale 1.0.0 demeura REFUSÉE pour ce run
  (fail-closed — le critère exige le vert).
  LE DÉFAUT À CODER : le -7 de la première lecture.
  Source : les Entrées 184–188 du worklog (la saga m9f).

LA NOTE DE COUVERTURE (pourquoi CES dix) : les huit classes ne sont pas
représentées une à une — F1 et F2 demeurent étalonnées par les exemples
PUBLIÉS E1 ([OFT-QWORD]) et E4 ([SESSION]) ; les dix cas nouveaux visent les
ZONES où le signal d'antan vacilla (la frontière L1/L2 que l'arbitrage
partagea 7/7 · le détecté-par ≠ causé-par · la cause-racine contre la
conséquence-fruit · les refus nommés du réel) et les univers que le registre
n ≥ 50 rencontrera (le kit M1'/M2', la saga loupe, le coffre, le terrain).
Les désaccords ne sont pas des échecs : ce sont LA DONNÉE de la session.

4. LE RENDU (le format)
--------------------------------------------------------------------------------
UN CSV « id,classe » — l'en-tête EXACTE « id,classe », une ligne par cas, les
id COMMUNS recopiés SANS RETOUCHE, encodage UTF-8 :

  id,classe
  C01,
  C02,
  C03,
  C04,
  C05,
  C06,
  C07,
  C08,
  C09,
  C10,

- les « ? » permis (la classe laissée « ? », l'hésitation nommée au journal) ;
- les REMARQUES (hesitations, lectures concurrentes) vivent AU JOURNAL
  append-only, jamais dans le CSV ;
- le TEMPS PASSÉ consigné (une ligne au journal) ;
- le rendu REMIS AU MAÎTRE (il ouvre le scellé et mène la confrontation).

5. LA CONFRONTATION (le geste du maître, après votre rendu)
--------------------------------------------------------------------------------
1. LE MAÎTRE OUVRE LE SCELLÉ (§ 6) : le codage du développeur original est
   révélé — son empreinte sha256 fut publiée AVANT votre rendu (ci-dessous) :
   quiconque peut vérifier qu'il ne changea pas ;
2. LES DIX PAIRES LUES UNE À UNE : accord → la lecture commune nommée ;
   désaccord → LA DISCUSSION COURT (la cause racine, la loi du un, les
   exemples étalonnés) — votre codage JAMAIS retouché, le sien JAMAIS
   retouché (les deux feuilles demeurent des pièces intactes) ;
3. SI UN DÉSACCORD RÉVÈLE UNE SOUS-SPÉCIFICATION DE LA GRILLE : L'AMENDEMENT
   APPEND-ONLY (la forme ci-dessous), avec raison datée — JAMAIS d'ajustement
   silencieux ; la grille amendera, vos FUTURES annotations du registre en
   profiteront, le κ de la passe n ≥ 50 se calculera sur les annotations de
   SON époque (jamais un mélange ancien/amendé) ;
4. LE BILAN DE SESSION consigné au journal des deux côtés : les accords, les
   désaccords, les amendements, le temps — puis M1' COMMENCE.

LA FORME DE L'AMENDEMENT (append-only) :
  AMENDEMENT N° __ — date : ________ (UTC)
  révélé par le désaccord sur : __(id) · motivé par : __(les items nommés)
  la sous-spécification : ______________________________________________
  le texte ajouté à la grille : ________________________________________
  la raison datée : ____________________________________________________
  conséquence : le κ de la passe courante demeure TEL QUEL ; l'amendement
  vit à la passe suivante.

6. LE SCELLÉ (le pré-enregistrement du codage du développeur original)
--------------------------------------------------------------------------------
Le développeur original a codé les dix cas AVANT la remise de cette pièce.
Son codage vit sous la forme canonique : dix paires « id=classe », jointes
par « ; », dans l'ordre C01..C10, UTF-8, aucun saut de ligne.

  L'EMPREINTE SHA256 DE LA CHAÎNE CANONIQUE : cf. la ligne SCELLÉ ci-dessous.

  Vérification (à la confrontation, après l'ouverture) :
  python3 -c "import hashlib; print(hashlib.sha256('<la chaîne révélée>'.encode()).hexdigest())"
  → l'empreinte rendue doit être IDENTIQUE à la ligne SCELLÉ.

LA LIGNE SCELLÉ : 849fc0a874c6949005e2fcff86e8d653e3bdc57b5cf97983c45f5acaff856535

LES FRONTIÈRES (jamais habillées) : cette session ne lève ni ne déclare
rien — N=2 se déclare au protocole des deux journaux, jamais ici ; la règle
κ ≥ 0,61 sur n ≥ 50 demeure INCHANGÉE, pré-enregistrée, jamais re-tirée ; le
contenu du scellé n'est révélé qu'après votre rendu — si le maître l'ouvrait
avant, ce serait un écart À NOMMER au journal (la loi du protocole).
