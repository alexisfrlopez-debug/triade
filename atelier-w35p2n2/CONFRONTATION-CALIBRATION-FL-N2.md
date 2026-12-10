LA CONFRONTATION DE LA SESSION DE CALIBRATION F/L — LE PV DU MAÎTRE (le N=2)
====================================================================================
(le rendu du réplicateur reçu le 2026-12-06T04:20:30Z — calibration_ann2.csv,
79 o, LA PIÈCE INTACTE ; le scellé ouvert et vérifié le 2026-12-06T04:42Z ;
la source prescriptive : la consigne § le parcours point 3 « AVANT TOUT
CODAGE — LA SESSION DE CALIBRATION », la feuille CALIBRATION-10CAS-FL-N2.md
§ 5, le patron du scellé § 3. Les DEUX feuilles demeurent des pièces
intactes — JAMAIS retouchées, ni l'une ni l'autre.)

0. LA VÉRIFICATION DU RENDEU (la forme, d'abord)
--------------------------------------------------------------------------------
- le CSV : l'en-tête EXACTE « id,classe », dix lignes C01..C10, les id
  COMMUNS recopiés SANS RETOUCHE, UTF-8, 79 octets — CONFORME ;
- le « ? » de C04 : permis par la loi de la feuille (la classe laissée « ? »,
  l'hésitation nommée au journal : hors grille technique / F5 / L3) —
  CONFORME ; il compte comme désaccord (sa fonction : diriger la discussion) ;
- les hésitations : au journal append-only du réplicateur (C03 · C04 · C07 ·
  C09 · C10), JAMAIS dans le CSV — CONFORME ;
- le temps passé consigné (~2 min) — CONFORME ;
- les instruments seuls : grille-fl.csv + consignes-annotation.txt (les
  exemples étalonnés E1–E8 y vivent) — attesté au journal du réplicateur.

1. L'OUVERTURE DU SCELLÉ (l'empreinte, devant témoin)
--------------------------------------------------------------------------------
LA CHAÎNE CANONIQUE RÉVÉLÉE (dix paires « id=classe », l'ordre C01..C10) :

  C01=L1;C02=L1;C03=L2;C04=F5;C05=L3;C06=L3;C07=F4;C08=F3;C09=L1;C10=F4

LE SHA256 RECALCULÉ (la commande de la pièce scellée § 0) :

  849fc0a874c6949005e2fcff86e8d653e3bdc57b5cf97983c45f5acaff856535

  == LA LIGNE SCELLÉE publiée § 6 de la feuille de session AVANT le rendu —
  IDENTIQUE : le codage du développeur original n'a pas changé, la
  confrontation est honnête.

2. LA RECONDUCTION AU BAC (les allégations M0' du réplicateur recoupées)
--------------------------------------------------------------------------------
Le maître a REJOUÉ sur SA machine (Debian 13 trixie · Python 3.12.16 — une
TROISIÈME machine indépendante : le bac de génération, le poste WSL2 du
réplicateur [Python 3.14.4], le bac du maître) :
- L'ORACLE à la graine 20261201, volume 'reduit' : total_cas 6 156 ·
  empreinte c82fa518152c9e59 · les blocs VERBATIM (http-01..03 : 800 chacun ·
  http-04 : 600 · http-05..06 : 800 · http-07..08 : 600 · http-09 : 200 ·
  tcp-13 : 120 · http-10 : 25 · http-11 : 6 · http-12 : 4 · falsification :
  2 défauts injectés détectés) — IDENTIQUE au journal du réplicateur,
  IDENTIQUE à la référence publiée de la consigne § 1 ; l'empreinte tient
  même à capstone 5.0.7 au bac du maître contre 5.0.9 au poste du
  réplicateur — la reproduction est ROBUSTE aux versions mineures ;
- L'AUTOTEST κ : VERT — les quatre accords exacts (+1,0000 · −1,0000 ·
  +0,4000 · +0,6400 à n=50) et la garde de taille n=10 refusée — IDENTIQUE ;
- L'ÉCART AU GUIDE nommé par le réplicateur (le LISEZMOI annonce 400 cas
  pour http-01..03, l'oracle réel en exécute 800 chacun, le total 6 156
  tient) : VÉRIFIÉ VRAI au bac — la faute de documentation du LISEZMOI est
  CONSIGNÉE ; le kit GELÉ demeure (le zip scellé 1c20d64c… jamais retouché ;
  l'erratum vivra à la révision future du kit, jamais dans le zip).
Les allégations M0' du réplicateur sont TOUTES reproduites : son journal
fait foi.

3. LES DIX PAIRES LUES UNE À UNE (la table — recomposée des deux pièces
brutes par le recalcul du bac, zéro valeur typée à la main)
--------------------------------------------------------------------------------
  cas   le récit             le scellé (maître)   le rendu (réplicateur)   verdict
  C01   [CHEMIN-PUBLIÉ]      L1                   L1                       ACCORD
  C02   [HORS-BORNÉ]         L1                   L1                       ACCORD
  C03   [SLOT-DÉPASSÉ]       L2                   L2                       ACCORD
  C04   [SESSION-COUPÉE]     F5                   ?                        DÉSACCORD
  C05   [SONDE-PYTHON]       L3                   L3                       ACCORD
  C06   [T0-PÉRIMÉ]          L3                   L3                       ACCORD
  C07   [CORBEILLE-VIDE]     F4                   L3                       DÉSACCORD
  C08   [SONDE-EXE]          F3                   F3                       ACCORD
  C09   [ÉMISSION-REFUSÉE]   L1                   F2                       DÉSACCORD
  C10   [RÉCEPTION-COUPÉE]   F4                   F4                       ACCORD

  LES COMPTES : 7 accords (C01 · C02 · C03 · C05 · C06 · C08 · C10) ·
  3 désaccords (C04 · C07 · C09) · accord brut 7/10. Le κ JAMAIS calculé —
  n = 10 < 50, la garde du calculateur le refuse ELLE-MÊME (la session
  n'est pas un examen : aucun seuil, aucune note, aucun verdict).

4. LES SEPT ACCORDS (nommés)
--------------------------------------------------------------------------------
  C01 → L1  la sémantique du bloc contredit son contrat de couche I : le cas
      incomplet a des champs DÉFINIS, publier rdx/r8 est la faute de la
      notation elle-même ; le round-trip vert ne prouve que les octets,
      jamais la sémantique. (La lecture L2 fut envisagée au scellé —
      l'accord vint sans discussion : l'enregistrement du chemin vit AU
      CONTRAT de http-01, pas à l'agencement entre blocs.)
  C02 → L1  le piège E5 À L'ENDROIT : DÉTECTÉ par le harnais (l'émulateur
      interrompt et nomme l'adresse), CAUSÉ par la notation (un crash sur
      entrée hostile est l'ABSENCE du comportement défini — chaque octet non
      fiable a un comportement au contrat). Pas L3 : l'instrument n'a fait
      que crier la faute d'un autre.
  C03 → L2  LA FRONTIÈRE HISTORIQUE — celle que l'arbitrage d'antan partagea
      7/7 — S'ACCORDA : le réplicateur hésita (L2 contre F1/L1, consigné au
      journal) puis tint L2 ; le contrat violé est le PLAN D'ORCHESTRATION
      (les slots D8 de BLOCS_M3, la place dans l'image), la logique du bloc
      était saine. La clause proposée au scellé § 2 (L1 la sémantique du
      bloc / L2 le plan d'orchestration) NE S'ÉCRIT PAS : nul désaccord ne
      la motive (la loi) — elle vit désormais aux lectures communes.
  C05 → L3  la sonde appela une fonction INEXISTANTE (ctypes.SetLastError) :
      l'instrument se brise de lui-même ; la pièce fut acquittée sur pièces
      (l'autopsie, le simulateur). Le contrepoint E3 (F4) écarté à juste
      titre par les deux lectures — cet accord ANCRE le bord L3 de la
      frontière que C07 disputera.
  C06 → L3  le scénario de laboratoire portait un littéral périmé (le bandeau
      « dev.12 » à l'ère 0.1.1) : L3 PUR, l'ancre attendue — aucune porte
      touchée, le résidu divulgué non compté.
  C08 → F3  LA CAUSE RACINE contre la CONSÉQUENCE-FRUIT : le vrai chargeur
      ne résout JAMAIS les imports d'un EXE — l'aveuglement de la sonde en
      est la conséquence, jamais la racine. L'accord vécut sur la
      sous-spécification que le scellé tenait pour « la plus probable de
      toute la grille » (le même récit [SONDE-EXE] aux rangées F3 ET L3 de
      la grille) : la tension DORMANTE ne fut pas révélée — nul amendement
      ne naît d'un accord (la loi) ; le candidat demeure au scellé si la
      passe n ≥ 50 le réveille.
  C10 → F4  le refus nommé -7 REPRODUIT IDENTIQUE ×2 : une LIMITE DE L'API
      (F4), pas un état du poste — la REPRODUCTIBILITÉ fait la différence
      (le contrepoint E8 : la vitrine morte JAMAIS reproduite ailleurs, F5).
      Le réplicateur hésita (F4 contre F5, consigné) puis tint F4 : la
      clause de reproductibilité se vécut SANS être écrite — nul désaccord,
      nul amendement (la loi).

5. LES TROIS DÉSACCORDS (la discussion court — la cause racine, la loi du
un, les exemples étalonnés ; les deux codages demeurent INTACTS)
--------------------------------------------------------------------------------
C04 [SESSION-COUPÉE] — le maître F5 · le réplicateur « ? » (hésitation
  nommée : hors grille technique / F5 poste-ressources / L3 harnais).
  QUI a failli ? Rien de la pièce (les pièces portaient l'état entier, la
  reprise vécut aux séances suivantes), rien du scénario, rien de l'API :
  LE POSTE — la machine lente (une minute la suite contre 0,07 s pour 800
  cas au bac de génération), le budget temps de la séance qui COUPA la
  mesure au milieu. La réponse à « hors grille » : ce qui INTERROMPT ou
  fausse la campagne de mesure vit au monde du défaut — les sept suites non
  courues, M2' non atteint : un effet MESURABLE sur la campagne, comme les
  runs tierce machine de la rangée F5. La réponse à L3 : l'instrument ne se
  brisa pas — il courut LENTEMENT ; la lenteur est au poste, pas au harnais.
  Le précédent E8 (la vitrine morte par le journal d'événements → F5) : le
  propre du poste. Le « ? » honnête fit sa fonction : il nomma le SILENCE
  de la grille — un événement du poste qui coupe la mesure y était-il
  codable ? → L'AMENDEMENT N° 1 l'écrit.

C07 [CORBEILLE-VIDE] — le maître F4 · le réplicateur L3 (hésitation F4
  nommée : « exigence d'API »).
  Le PATCH au corps vide est un no-op DOCUMENTÉ de l'API Drive — le corps
  doit porter {"trashed": true} ; RIEN n'était corbeillé, les doublons
  demeuraient aux deux index. Ce qui a failli : la MÉCONNAISSANCE de
  l'exigence de format, pas la structure de l'instrument. Le précédent E3
  ([FREE-SANS-TYPE] → F4) : un appel correct dans son principe qui violait
  le typage d'une API RÉELLE lut F4 — MÊME quand l'appelant fautif était
  la sonde ctypes du labo ; la classe décrit LE MONDE de la faute (la
  convention d'API), jamais l'EMPLOYÉ qui la commit. Le contre-bord est
  ancré par l'accord C05 : là, la sonde invoquait ce qui N'EXISTE PAS (L3
  pur) ; ici, l'API existe, son exigence est documentée, l'appel la viola
  (F4). La frontière L3/F4 vivait à l'implicite — le désaccord la nomma.
  → L'AMENDEMENT N° 2 l'écrit.

C09 [ÉMISSION-REFUSÉE] — le maître L1 · le réplicateur F2 (hésitations
  F4/L1 nommées : « erratum de notation »).
  La preuve A/B est DÉFINITOIRE : le journal du run 5 == celui du run 4
  MOINS la ligne « sys-05 rend -6 », horodatements exceptés, sur le MÊME
  noyau (Win11 26300) ; l'artefact seul changea — LES TROIS OCTETS de
  l'erratum n° 9 (la pose canonique 0x68, buf à +8) ; la réparation de la
  notation TUA le refus : le ClientHello 119 o partit par le VRAI afd.sys,
  le suspect générationnel éliminé sur pièces (le même -6 aux deux
  générations). La faute vivait AU PLAN de la notation (l'erratum la nomme
  une faute de NOTATION) ; le terrain ne fit que le RÉVÉLER. Les deux
  contrepoints : F4 (le refus nommé -6) — la règle des pièges : un refus
  nommé est F4 quand le refus EST la faute ; ici le refus est la
  MANIFESTATION, la faute est la pose (aucune lecture F4 ne survit à l'A/B
  : la réparation ne fut pas du système). F2 (la convention d'appel) — la
  lecture tient SI la norme violée vit à l'ABI du NOYAU et NON au contrat
  de couche I de la notation ; ici la pose canonique vivait AU PLAN de la
  notation (l'erratum la consigne comme écart au plan). La frontière est
  LE LIEU DE LA NORME — l'amendement l'écrit. → L'AMENDEMENT N° 3.

6. LES AMENDEMENTS (append-only, datés — la forme de la feuille § 5 ; la
pièce intégrale vit auprès de ce PV : AMENDEMENTS-GRILLE-FL.txt)
--------------------------------------------------------------------------------
AMENDEMENT N° 1 — date : 2026-12-06T04:42Z (UTC)
  révélé par le désaccord sur : C04 · motivé par : le « ? » du réplicateur
  (hors grille / F5 / L3) contre le F5 du développeur original
  la sous-spécification : la grille ne disait pas si un ÉVÉNEMENT du poste
  qui INTERROMPT la campagne de mesure (machine lente, budget temps de
  séance) est un défaut codable — la lecture « aucun défaut, un simple
  événement » demeurait ouverte.
  le texte ajouté à la grille (la clause F5) : « ce qui INTERROMPT ou
  fausse la campagne de mesure vit au monde du défaut : F5 quand c'est le
  poste (machine, budget temps, environnement) — la coupure de séance y
  vit ; un "simple événement" qui coupe la mesure EST un défaut du monde
  F5, jamais un hors-grille. »
  la raison datée : la session de calibration du N=2 (2026-12-06) —
  l'annotateur neuf s'arrêta au « ? » faute de la clause ; l'original
  codait F5 sur le précédent E8 sans que la règle de l'interruption fût
  écrite.
  conséquence : le κ de la passe courante demeure TEL QUEL ; l'amendement
  vit à la passe suivante.

AMENDEMENT N° 2 — date : 2026-12-06T04:42Z (UTC)
  révélé par le désaccord sur : C07 · motivé par : le L3 « outillage du
  labo » du réplicateur contre le F4 de l'original ; l'accord C05 (L3 pur)
  ancre l'autre bord
  la sous-spécification : la frontière L3/F4 quand l'APPELANT fautif est
  l'outil du laboratoire lui-même — la faute vit-elle au monde violé (la
  convention d'API) ou à l'employé qui la faussa (l'instrument) ?
  le texte ajouté à la grille (la clause L3/F4) : « F4 quand une convention
  d'API RÉELLE est violée par l'appel (exigence de format, typage, code
  d'erreur documenté) — MÊME quand l'appelant fautif est l'outil du
  laboratoire (le précédent E3 [FREE-SANS-TYPE]) ; L3 quand l'instrument
  invoque ce qui N'EXISTE PAS ou se brise de lui-même (fonction inexistante,
  compteur fautif, scénario périmé) ; la classe décrit LE MONDE de la
  faute, jamais l'employé qui la commit. »
  la raison datée : la session de calibration du N=2 (2026-12-06) — le
  PATCH au corps vide (no-op documenté) lut L3 « script du labo » chez
  l'annotateur neuf ; l'original tenait F4 sur le précédent E3 ; la clause
  écrit la règle que les deux lectures suivaient déjà sans qu'elle vécût à
  la grille.
  conséquence : le κ de la passe courante demeure TEL QUEL ; l'amendement
  vit à la passe suivante.

AMENDEMENT N° 3 — date : 2026-12-06T04:42Z (UTC)
  révélé par le désaccord sur : C09 · motivé par : le F2 « pile/ABI » du
  réplicateur (hésitations F4/L1 nommées) contre le L1 de l'original
  la sous-spécification : la frontière L1/F2/F4 quand une faute de la
  notation se VOIT en refus nommé du réel — où vit la classe quand le
  symptôme (le refus -6 du vrai noyau) et la cause (la pose non canonique
  au plan de la notation) habitent des mondes différents ?
  le texte ajouté à la grille (la clause du symptôme terrain) : « quand la
  RÉPARATION de la notation (la preuve A/B, noyau inchangé) TUE le refus
  du réel, la faute vit à la notation (L1) — le refus nommé est la
  MANIFESTATION, jamais la faute ; F2 tient seulement si la norme violée
  vit à l'ABI du NOYAU et non au contrat de couche I de la notation ; F4
  tient quand le refus EST la faute (aucune réparation de la notation ne
  le tue). »
  la raison datée : la session de calibration du N=2 (2026-12-06) —
  l'erratum n° 9 (la pose 0x68, buf à +8) lut F2 « convention d'appel »
  chez l'annotateur neuf ; l'original tenait L1 : la pose canonique vivait
  au plan de la notation, l'A/B des trois octets (les Entrées 184–188) est
  définitoire — la classe décrit la CAUSE RACINE, le symptôme se consigne
  en remarque.
  conséquence : le κ de la passe courante demeure TEL QUEL ; l'amendement
  vit à la passe suivante.

7. LE BILAN DE SESSION (consigné des deux côtés)
--------------------------------------------------------------------------------
- LES COMPTES : 7 accords · 3 désaccords · 3 amendements append-only ·
  0 retouche (les deux feuilles intactes).
- LE DIAGNOSTIC — la réponse à la question de la calibration : les trois
  désaccords tombèrent EXACTEMENT aux trois zones pré-cartographiées au
  scellé § 2 (l'événement contre le défaut · la frontière L3/F4 · le
  symptôme terrain d'une faute de notation) ET NULLE PART AILLEURS : la
  frontière L1/L2 historique (C03, l'arbitrage d'antan 7/7) s'accorda, la
  cause/conséquence (C08 — la « plus probable » du scellé) s'accorda, la
  reproductibilité F4/F5 (C10) s'accorda. La cause du κ d'antan
  (+0,3144 à n = 35) tient à la GRILLE SOUS-SPÉCIFIÉE aux trois silences —
  non à un désaccord systématique : les lectures s'alignent partout où la
  grille parle, elles divergent exactement là où elle se tait. Les trois
  amendements écrivent les trois silences ; la passe n ≥ 50 mesurera si
  cela suffit (κ ≥ 0,61, la règle pré-enregistrée INCHANGÉE).
- L'INDÉPENDANCE : attestée par la divergence même (un annotateur qui eût
  consulté le scellé n'eût ni rendu « ? » à C04, ni F2 à C09) et par le
  scellé vérifié byte-byte — l'empreinte publiée avant le rendu n'a pas
  bougé.
- LES TEMPS : le réplicateur ~2 min ; le maître ~15 min (la vérification
  du rendu, l'ouverture du scellé, la reconduction au bac, les trois
  amendements).
- Le κ JAMAIS calculé ici (n = 10 < 50 — la garde du calculateur) ; la
  session n'est pas un examen.

8. LA SUITE — M1' COMMENCE (les réponses du maître aux questions en
attente, le point d'arrêt du 2026-12-06T03:22:02Z levé)
--------------------------------------------------------------------------------
1. M1' : LES HUIT NOTATIONS http-01..08 — le guide § M1' (deux journées) ;
   la discipline : la notation scellée au round-trip EXACT (R5), l'oracle
   juge chaque module SEUL avant l'intégration, chaque refus NOMMÉ.
   RAPPEL DU GUIDE § 2 : la solution de référence (notation/*.asm,
   proxy.exe) ne se regarde QU'APRÈS avoir écrit les siens.
2. Le registre de campagne n ≥ 50 et le codage_annotateur1.csv : la
   consigne § 5 les exige à L'ÉTAPE 5 (la double annotation, APRÈS M2') —
   ils seront remis à cette heure, pas avant ; leur absence du kit
   autonome est CONFORME au parcours (le point d'arrêt est levé sur la
   forme : le kit n'avait pas à les porter).
3. La mesure du coût tokens (M2' § 2) : la grille OPT-14 veut le budget
   « usage » natif ; si l'environnement n'expose pas de compteur natif par
   tour, mesurer par les meilleurs moyens disponibles (tiktoken vit aux
   prérequis du kit) et NOMMER L'ÉCART avec son périmètre (la loi : tout
   écart nommé, jamais un mélange d'ères).
4. L'amendement de la grille : la pièce AMENDEMENTS-GRILLE-FL.txt vit
   auprès de ce PV — déposez-la à annotateur-fl/ de VOTRE copie du kit
   (append-only, JAMAIS dans le zip scellé) ; vos futures annotations du
   registre n ≥ 50 en profitent ; le κ de la passe se calculera sur les
   annotations de SON époque (jamais un mélange ancien/amendé).

9. LES LIGNES À APPENDER (le journal du réplicateur — horodatées à votre
réception)
--------------------------------------------------------------------------------
LA LIGNE JSONL :
{"t": "note", "date": "<votre horodatage>", "texte": "CONFRONTATION F/L — le scellé ouvert par le maître, l'empreinte vérifiée (849fc0a8… == la ligne publiée) : 7 accords (C01·C02·C03·C05·C06·C08·C10), 3 désaccords (C04 F5/? · C07 F4/L3 · C09 L1/F2) — les trois aux zones pré-cartographiées ; 3 amendements append-only à la grille (n° 1 F5 interruption de mesure · n° 2 frontière L3/F4 · n° 3 symptôme terrain L1/F2/F4) déposés à annotateur-fl/ ; mon codage INTACT, le sien INTACT ; M1' OUVERT (les huit notations http-01..08)."}

LE BLOC MD :
[<votre horodatage>] CONFRONTATION F/L — le maître ouvrit le scellé devant
témoin (sha256 recalculé IDENTIQUE à la ligne publiée avant mon rendu) ;
les dix paires lues une à une : SEPT ACCORDS (C01 L1 · C02 L1 · C03 L2 — la
frontière historique s'accorda — · C05 L3 · C06 L3 · C08 F3 · C10 F4) et
TROIS DÉSACCORDS (C04 : mon « ? » contre F5 · C07 : mon L3 contre F4 ·
C09 : mon F2 contre L1) — chacun DISCUTÉ sur la cause racine et les
exemples étalonnés, AUCUN codage retouché ; TROIS AMENDEMENTS append-only
nés des trois désaccords (F5 l'interruption de mesure · la frontière L3/F4
· le symptôme terrain L1/F2/F4) ; le bilan consigné des deux côtés ; M1'
COMMENCE.

LES FRONTIÈRES (jamais habillées) : les deux feuilles INTACTES ; la règle
κ ≥ 0,61 sur n ≥ 50 INCHANGÉE, pré-enregistrée, jamais re-tirée ; ce PV ne
lève ni ne déclare rien — N=2 se déclare au protocole des deux journaux,
jamais ici ; le contenu du scellé ne servit JAMAIS avant le rendu
(l'empreinte publiée le prouve byte-byte).
