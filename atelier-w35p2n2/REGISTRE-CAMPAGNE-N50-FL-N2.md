LE REGISTRE DE CAMPAGNE F/L — LA PASSE N ≥ 50 (le N=2, l'étape 5 de la consigne)
====================================================================================
(pièce remise au réplicateur N=2 par le maître, à sa demande — la demande du maître « le replicateur me demande le registre de
campagne (n ≥ 50 défauts nommés) afin de produire son codage indépendant (calibré avec
les 3 amendements) avant confrontation avec codage_annotateur1.csv » ; la source prescriptive : la consigne
§ le parcours point 5 « LA DOUBLE ANNOTATION », le PV de la confrontation de calibration
§ 8 ; LE REGISTRE : cinquante-deux défauts VÉCUS de l'histoire consignée du projet — les
TRENTE-CINQ de la passe d'antan (κ = +0,3144 à n = 35, l'histoire datée) reconduits TEL
QUELS, les DIX-SEPT nouveaux consignés depuis (les Entrées du worklog). Chaque récit est
AUTONOME ; la source au dépôt original est citée pour la confrontation, jamais requise de
vous. La passe mesure si les TROIS AMENDEMENTS de la calibration suffisent : la règle
pré-enregistrée κ ≥ 0,61 SUR n ≥ 50 INCHANGÉE, jamais re-tirée.)

1. LA PLACE DANS LE PARCOURS
------------------------------------------------------------------------------------
M0' VÉCU → LA SESSION DE CALIBRATION VÉCUE (7 accords · 3 désaccords · 3 amendements)
→ M1' (les huit notations http-01..08) → M2' (le build officiel) → LA DOUBLE ANNOTATION
(ici — l'étape 5). Le maître remet la pièce DÈS À PRÉSENT à votre demande : votre codage
indépendant peut vivre en parallèle de M1'/M2' ; la CONFRONTATION attend votre rendu —
et le scellé ci-dessous (§ 6) garantit qu'il n'a pas bougé.

CE QUE LA PASSE EST : les DEUX codeurs — vous et le développeur original (l'annotateur 1) —
codent SÉPARÉMENT la grille F/L (F1–F5 · L1–L3) sur les CINQUANTE-DEUX items de ce
registre ; le κ de Cohen calculé par le calculateur autotesté du kit ; la règle κ ≥ 0,61 sur
n ≥ 50, pré-enregistrée, INCHANGÉE.

CE QUE LA PASSE N'EST PAS : jamais une concertation avant le rendu ; jamais un examen de
vos codages individuels (le κ mesure L'ACCORD de deux lectures indépendantes, pas la
vérité) ; jamais un prétexte à retoucher la moindre feuille — les deux CSV demeurent des
pièces INTACTES, même en cas d'arbitrage divergent.

2. LA LOI DE LA PASSE (les règles, gelées)
------------------------------------------------------------------------------------
- ANNOTEZ SEUL : vos instruments sont la grille F/L du kit (annotateur-fl/grille-fl.csv), les
  consignes d'annotation (annotateur-fl/consignes-annotation.txt — RELISEZ les huit exemples
  étalonnés E1–E8 AVANT de coder) ET LES TROIS AMENDEMENTS (AMENDEMENTS-GRILLE-FL.txt,
  déposés à annotateur-fl/ de votre copie du kit au geste du PV § 8 — append-only, jamais
  dans le zip scellé) : les trois clauses GOUVERNENT la passe — n° 1 la clause F5
  (l'interruption de la campagne de mesure par le poste EST un défaut codable) · n° 2 la
  clause L3/F4 (F4 quand une convention d'API RÉELLE est violée, même par l'outil du
  laboratoire ; L3 quand l'instrument invoque ce qui n'existe pas) · n° 3 la clause du
  symptôme terrain (la preuve A/B rend la faute à la notation L1 ; F2 seulement si la norme
  vit à l'ABI du noyau ; F4 quand le refus EST la faute).
- NE CONSULTEZ JAMAIS : le codage de l'annotateur 1 (scellé au § 6, son contenu révélé à la
  confrontation seulement), NI les pièces de la passe d'antan au dépôt public
  (atelier-w34passant/ — le registre, ann1, ann2, les motivations, l'arbitrage), NI les
  rapports d'édition, NI les classements publiés. L'indépendance est la condition du κ ;
  sa violation invaliderait la mesure — elle se voit aux items paradoxaux. Les récits
  ci-dessous sont AUTONOMES : la source y est citée pour la confrontation, jamais requise.
- LA LOI DU UN : un défaut, UNE classe — la PLUS PROCHE de la cause racine ; si deux classes
  se disputent, choisissez celle qui décrit CE QUI A FAILLI (pas ce qui l'a détecté) ; si
  aucune ne convient, écrivez « ? » en classe et nommez l'hésitation en remarque (un « ? »
  honnête vaut mieux qu'un forcing — il est compté comme désaccord, c'est sa fonction).
  AU CALCULATEUR : il n'admet que les huit classes — une ligne « ? » vivra à votre journal
  INTACTE, et sera retirée de la copie de calcul AVEC LE RETRAIT NOMMÉ au PV (la garde
  n ≥ 50 vérifiée après retrait : les cinquante-deux laissent deux retraits de marge).
- LE JOURNAL APPEND-ONLY : chaque hésitation consignée au fil de l'eau, jamais corrigée
  après coup ; LE TEMPS PASSÉ consigné (la donnée de charge, jamais un critère).

3. LE REGISTRE (cinquante-deux défauts VÉCUS, le récit consigné)
------------------------------------------------------------------------------------
Pour CHAQUE défaut, posez la question du geste : « QUI a failli ? » — le format de l'image
(F1) ? la convention machine (F2) ? le vrai chargeur au-delà du modèle (F3) ? l'API système
(F4) ? le poste (F5) ? la notation elle-même (L1) ? l'agencement (L2) ? l'instrument de
mesure (L3) ?

3.1 LES TRENTE-CINQ DE LA PASSE D'ANTAN (D01–D35, reconduits TEL QUELS — le registre de
la réplication v3, extrait du journal du premier réplicateur au moment du fait, jamais
reconstruit ; l'ordre et la lettre inchangés)

D01 — VERDICT-INCOMPLET-PUBLIE — http-01 : le chemin « ligne incomplète » publiait rdx (longueur) et r8 (curseur) alors que le contrat exige des sorties INTACTES sur tout verdict non nul ; nommé par le juge (0,19,60) != (1,41,39).
  Pièce citée : journal [13] : « http-01 ROUGE nommé (verdict incomplet publie rdx/r8 à tort) »

D02 — LONGUEUR-RESTANTE — http-01 : le balayage de fin de ligne lisait « longueur restante » au lieu de la longueur UTILE absolue : le balayage dépassait la fin du tampon sur certaines entrées.
  Pièce citée : journal [16] : « fin de balayage = rdx utile (P2 : longueur UTILE absolue, l'ancienne version lisait « longueur restante » et balayait au-delà de la fin) »

D03 — MAGIES-VERSION — http-02 : les constantes de comparaison de la version étaient fausses (« HTTP », « /1.1 », « /1.0 » en little-endian mal dérivées) : la notation acceptait HTTP/2.0 comme HTTP/1.0.
  Pièce citée : journal [16] : « magies version fausses … l'ancienne acceptait HTTP/2.0 comme 1.0 »

D04 — DELTA-TABLE-HORS-BORNES — http-02 : le déplacement RIP vers la table des méthodes pointait HORS de la table (delta positif alors que la table vit AVANT le code).
  Pièce citée : journal [16] : « table des méthodes via [rip+TAB_METHODES] (l'ancien delta positif pointait hors table) »

D05 — OCTET-PTR-TABLE-CORROMPU — http-02 : l'octet de comparaison de la méthode transitait par al, corrompant le pointeur de table déjà chargé dans rax.
  Pièce citée : journal [16] : « l'octet de comparaison ne passe plus par al (qui corrompait le ptr de table) »

D06 — COMPACTAGE-HORS-SLOT — plusieurs modules : les notations de la séance 1, générées hors de la route officielle, ne tenaient pas la discipline de slot D8 (padding ≥ 16, alignment) : régénération complète par outils/auteur.py (la route documentée v1.0.1).
  Pièce citée : journal [16] : « Toutes les notations régénérées par outils/auteur.py … padding ≥ 16 »

D07 — ENTREES-TABLE-OFFSETS-NUS — http-02 : les ENTRÉES de la table des méthodes sont des OFFSETS 32 bits nus (RVA chaîne) : la notation lisait l'offset comme adresse absolue → lecture non mappée 0x24a4 au premier accès à une méthode ≠ GET.
  Pièce citée : journal [16] : « ENTRÉES de table = offsets 32 bits nus à ajouter à la base IMAGE calculée par l'ANCRE 0x2830 … l'ancienne lisait l'offset nu comme adresse absolue : lecture non mappée »

D08 — REGISTRE-IMAGE-ÉCRASÉ — http-02 : la base d'IMAGE (calculée par l'ancre) vivait dans r11 ; l'octet de comparaison r11b écrasait r11 à chaque tour de boucle méthode.
  Pièce citée : journal [16] : « base IMAGE dans rdi (l'octet de comparaison r11b écrasait r11) »

D09 — COLLISION-R9-ANCRE — http-02 : r9 portait à la fois la longueur de version (v_len) et la constante 0x2830 de l'ancre : v_len détruit dans la boucle (la zone publiée avait une longueur délirante, 10288).
  Pièce citée : journal [16] : « v_len sauvé sur pile (r9 portait 0x2830-ancre et écrasait v_len) »

D10 — PUBLICATION-NON-ATOMIQUE — http-02 : la publication de v_len dans la zone d'accueil se faisait AVANT le verdict final : sur verdict 3 (version invalide) la zone était écrite alors que le contrat exige une zone intacte sur tout verdict non nul.
  Pièce citée : journal [16] : « publication atomique au verdict 0 (une publication anticipée de v_len écrivait la zone sur verdict 3 : zone doit rester intacte) »

D11 — VERDICT-ÉCHEC-FRÈRE — http-04 : l'échec de l'appel frère http-01 était rendu comme « absent » (verdict 1) au lieu de « tête invalide » (verdict 2).
  Pièce citée : journal [16] : « http-04 échec http-01 rend 2 (tête invalide) »

D12 — CURSEUR-PERDU-APPEL-FRÈRE — http-04 : le curseur de reprise (r8, sortie de http-01) n'était pas sauvegardé avant les appels frères suivants (http-03 écrase r8) : la boucle de ligne repartait d'un curseur faux.
  Pièce citée : journal [16] : « curseur sauvé en rbx avant les appels frères »

D13 — GRATTAGE-HORS-PILE-LOCALE — http-04 : le grattage de http-03 n'était pas posé sur une pile locale : risque d'écriture hors du cadre de l'appelant.
  Pièce citée : journal [16] : « grattage local sur pile (zone appelant écrite au verdict trouvé SEUL) »

D14 — DIV-DETRUIT-RDX — http-05 : le test de borne par division posait son reste dans rdx : la longueur d'entrée (contrat : edx inchangé sur échec) était détruite.
  Pièce citée : journal [16] : « test de borne par mul (edx:eax := valeur*10 — l'ancien div posait son reste dans rdx et détruisait la longueur, Q7 exige edx intact sur échec) »

D15 — ZONE-ÉCRASE-SAUVEGARDE — http-07 : le pointeur de zone était lu à [rsp] APRÈS le push rbx : cet offset contient la SAUVEGARDE rbx — le bloc écrasait sa propre sauvegarde puis publiait n'importe quoi.
  Pièce citée : journal [16] : « zone servie à [rsp] après push rbx — l'ancienne écrasait sa sauvegarde »

D16 — CHUTE-BLOC-SANS-SAUT — http-07 : le bloc .aucun_dp (aucun deux-points) tombait naturellement dans .dp_trouve : le cas « sans port » publiait puis re-validait un port fantôme.
  Pièce citée : journal [16] : « chute .aucun_dp→.dp_trouve »

D17 — PORT-DÉFAUT-PUBLIÉ — http-07 : le port publié était LE DÉFAUT même quand un port explicite était validé (edx détruit entre-temps).
  Pièce citée : journal [16] : « port publié = défaut au lieu de la valeur validée »

D18 — CROCHETS-VIDES-JB — http-07 : le test « crochets vides » (« [] ») utilisait jb (jamais pris, rbx=1) : le cas tombait en verdict 3 au lieu du verdict 1 (hôte absent).
  Pièce citée : journal [16] : « « [] » jbe au lieu de jb »

D19 — FIXTURE-HARD-CODÉE — http-08 : la fixture « / » (chemin par défaut) était codée en dur (constante delta maison) au lieu du symbole SLASH résolu depuis layout.py.
  Pièce citée : journal [16] : « http-08 fixture / via le symbole SLASH de l'outil d'auteur »

D20 — MNÉMO-JZ-KEYSTONE — WYSIWYG/R5 : keystone assemble jz mais capstone désassemble je : le scellage R5 (round-trip exact) refuse jz/jnz ; normalisation je/jne.
  Pièce citée : journal [16] : « Normalisation WYSIWYG exigée par le scellage R5 : je/jne (keystone jz vs capstone je) »

D21 — TAILLE-MÉMOIRE-IMPLICITE — WYSIWYG/R5 : les loads/stores mémoire sans spécificateur (mov al, [r10]) passent keystone mais capstone rend byte ptr/qword ptr : notation non WYSIWYG, scellage refusé.
  Pièce citée : journal [16] : « byte ptr/qword ptr explicites sur loads/stores mémoire »

D22 — OFFSET-5E-ARGUMENT — http-04 : le 5e argument msx64 lu à [rsp+0x70] : mauvais offset (il vit à 0xB0 après 8 push + sub 0x48) — lecture d'un débris de pile, écriture non mappée à la première publication.
  Pièce citée : journal [26] : « offset du 5e argument 0x70→0xB0 (lecture d'un débris de pile : écriture non mappée) »

D23 — SUB-ÉCRASE-SAUVEGARDE-R9 — http-07 : le sub rsp,16 plaçait la copie du port défaut à [rsp+0x10] — EN ÉCRASANT la sauvegarde r9 (pointeur de zone) ; [rsp] pointait la zone locale non initialisée (=0) : écritures à 0x4567890abcdef puis 0x0.
  Pièce citée : journal [26] : « le sub rsp,16 écrasait la sauvegarde r9 (ptr zone) »

D24 — MUL-DETRUIT-RDX-BOUCLE — http-05 : le mul de test de borne écrit edx:eax — rdx (longueur) détruit À CHAQUE tour de boucle ET à la sortie verdict 4 : la valeur s'arrêtait au premier chiffre (1 != 1007) puis edx publié sur verdict 4.
  Pièce citée : journal [26] : « mul détruisait rdx dans la boucle ET à la sortie (imul rax,rax,10 en 64 bits, longueur sur pile…) »

D25 — PILE-DÉSÉQUILIBRÉE — http-05 : le saut au verdict « span vide » précédait le sub rsp,16 du prologue : sur ce chemin le épilogue exécutait un add rsp,16 sans sub → le ret lisait une adresse fausse (fetch égaré).
  Pièce citée : journal [26] : « sub avant le test vide » (la faute est nommée par sa correction : le sub doit précéder le test)

D26 — IMM-32-REFUSÉE — http-05 : keystone refuse cmp rax, 0xFFFFFFFF (immédiate 32 bits signe-étendue en 64 bits) : notation inassemblable ; forme movabs exigée par le WYSIWYG capstone.
  Pièce citée : journal [26] : « movabs WYSIWYG »

D27 — DWORD-SUR-3-OCTETS — http-08 : le suffixe « :// » (3 octets) était testé par un dword (4 octets) : le 4e octet lu était le premier de l'autorité ; une version antérieure testait word [r10+4]==0x2f2f alors que ':' occupe l'offset 4.
  Pièce citée : journal [26] : « « :// » = word+byte (le dword lisait l'autorité en trop) »

D28 — TROP-GROS-POUR-SLOT — http-08 : la notation corrigée faisait 333 o pour un slot de 0x140 (320) : plusieurs passes de compaction (publication via r9, k=rdx, lea réutilisé, épilogue factorisé, do-while, xor au lieu d'imm 0).
  Pièce citée : journal [26] : « compaction D8 : publication via r9, k=rdx, lea k-7 réutilisé, épilogue factorisé, do-while »

D29 — LABEL-INCONNU — http-04 : une étiquette référencée (.ligne_suivante) n'était jamais définie : l'outil d'auteur échoue (résolution d'étiquettes), reliquat d'une réécriture.
  Pièce citée : pièce : sortie auteur.py « ErreurAuteur: étiquette inconnue : .ligne_suivante » (séance 2, consignée au moment du fait)

D30 — CONVENTION-RVA-VA — séance 1 : le générateur deux-passes maison émettait des adresses VA absolues où la chaîne d'outils attend des RVA (littéraux de déplacement) : mêmes octets scellés, convention divergente.
  Pièce citée : journal [27] : « convention RVA littéraux (l'outil émet RVA, ma 1re séance émettait VA — même octets scellés) »

D31 — CAPSTONE-DIVERGENT — l'environnement : capstone s'installe en bindings 5.0.7 (lib native 5.0) bien que pip annonce 5.0.9 : écart d'environnement NOMMÉ, l'oracle rend exact (round-trip et empreinte identiques) — sans effet sur le juge.
  Pièce citée : journal [15] : « capstone s'installe en bindings 5.0.7 (lib native 5.0) sur ce poste — pip annonce 5.0.9 mais import capstone rend 5.0.7 »

D32 — SANDBOX-RECYCLÉ — l'environnement : le sandbox a été recyclé entre les séances : les paquets Python avaient disparu (réinstallation complète des prérequis avant la reprise).
  Pièce citée : journal [14] : « le sandbox a été recyclé : les paquets Python avaient disparu, réinstallation »

D33 — ERREURS-API-TRANSITOIRES — OPT-14 : trois tâches ajouter à 0 tokens : l'API chutait (rate limit) sans retentement dans la première version du moteur de mesure.
  Pièce citée : journal [31] : « trois tâches ajouter à 0 tokens : erreurs API transitoires non retentées »

D34 — FAUX-POSITIF-PRÉDICAT — OPT-14 : le vérificateur de la tâche édi-http-08 passait sur la CHAÎNE D'ERREUR API (elle contient ':') : une tâche en erreur API fut comptée VERTE.
  Pièce citée : pièce : séance 3, diagnostic consigné au moment du fait (« un tour en erreur API n'est JAMAIS vert »)

D35 — CONTEXTE-ABSENT-PREMIÈRE-PASSE — OPT-14 : la première passe ne donnait PAS la spécification en contexte : l'agent répondait de mémoire (loc-http-02 a répondu 8191 = MAX_TETE de http-06 au lieu de 2048 de http-02) : la mesure mesurait un quiz, pas une localisation.
  Pièce citée : journal [31] : « les tâches localiser/éditer ne donnaient PAS la spécification en contexte : l'agent répondait de mémoire »

3.2 LES DIX-SEPT NOUVEAUX (D36–D52, consignés depuis — l'histoire du projet aux Entrées
du worklog, l'énoncé au moment du fait)

D36 — [OMBRE-PERDUE] (le terrain Windows : la séance 17-B du superviseur (la Task 25 du worklog))
  La fenêtre principale se ferma d'elle-même, proxy.exe demeura ouvert au port 25000
  — le run 17-B mourut DANS .curl, entre la bannière et S22, le journal coupé net
  après « TRIADE M3 : proxy demarre (port 25000) ». Le diagnostic binaire bloc par
  bloc (terrain16 contre 17-B) : SIX octets de divergence au bloc sup-34, UNE paire
  sémantique — sub/add rsp, 0x28 en terrain16 contre 8 dans la régénération D96. LE
  MÉCANISME : l'OMBRE ABI x64 (les 0x20 octets de maisons d'arguments) absente — la
  maison rdx de WaitForSingleObject/GetExitCodeProcess à [rsp+0x10] recouvrit
  L'ADRESSE DE RETOUR de .curl ; le callee kernel32 y déversa ; le ret partit vers
  la nature : mort du superviseur, fenêtre fermée, proxy orphelin. La même faute au
  bloc .ps (sup-38) ; l'audit complet : 2 violations, aucune ailleurs
  (m0-m4/démo/terrain). Pourquoi le vert partout jusque-là : les shims sans
  déversement (l'ombre invisible à l'émulation) et le prologue_aligne qui vérifie le
  mod 16, pas l'ombre. Trois noms de la dérive de dépôt : D54, D68, D98 — terrain16
  portait 0x28 en local, jamais committé. Le correctif taille-neutre : sub/add rsp,
  8 → 0x28 aux deux blocs, le verrou neuf anti-récurrence.
  Source : le worklog, Task 25 (terrain.17-B — diag_bloc_16_17b.py, audit_ombre_abi.py, le correctif taille-neutre livré en terrain.17-C).

D37 — [PORT-MAL-TRIÉ] (le terrain Colab : la cellule 5 du kit v100 (l'Entrée 445))
  Au poste Colab du maître, llama-server mourut à la naissance — « E srv start:
  couldn't bind HTTP server socket, hostname: 127.0.0.1, port: 8080 » — et le kit
  TIRA LA FAUSSE CONCLUSION : « le prébâti n'est pas sain au poste » → la source
  prit le relais en compilation MUETTE de 10-20 minutes, doublement vaine : le
  serveur compilé fût mort AU MÊME PORT. Le port 8080 était OCCUPÉ au runtime (un
  squatteur — l'ancien llama-server d'un run précédent du même runtime, ou un tiers
  : le journal ne dit QUE ça, il n'est pas habillé). Le prébâti était SAIN —
  disculpé sur pièces au bac même (le journal du terrain rejoué mot pour mot, le
  même binaire relancé au port libre → /health vert). Le correctif v101 : l'hygiène
  du port (les orphelins tués, le port libre choisi à la sonde), LE TRIAGE JUSTE («
  couldn't bind » = le port, PAS le binaire), le repli qui parle.
  Source : l'Entrée 445 du worklog (le terrain.5 du 27/11 — le terrain rejoué au bac sur pièces).

D38 — [VERT-COMPTE-FANTÔME] (le même terrain : l'épreuve du kit v100 (l'Entrée 445))
  La coquille de l'atelier v100, nommée à la source : le harnais d'épreuves tenait
  le RETOUR-CHAÎNE pour un vert — la marche bornée rendait « le kit extrait porte 31
  pièces (33 attendues) » (33 = les ENTRÉES du zip : 31 fichiers + 2 dossiers —
  rglob ne compte que les fichiers) et l'épreuve l'imprimait SOUS UN VERT : un
  compte faux, un vert quand même. Le harnais v101 : L'ÉCHEC LÈVE, JAMAIS NE
  RETOURNE ; le compte corrigé à 31 fichiers ; la branche de la borne bornée lève
  aussi.
  Source : l'Entrée 445 du worklog (LE VERT MUET DÉMASQUÉ — la coquille nommée à la source).

D39 — [SEUILS-MUETS] (le terrain Colab : la cellule 2 du kit v101 (l'Entrée 446))
  Le terrain.6 : la cellule 2 du kit se tut aux DEUX SEUILS INTERACTIFS — la fenêtre
  d'autorisation du montage Drive, celle du repli API — et à la marche du MyDrive ;
  le maître crut au blocage (« ça bloque à la cellule 2 »). L'instrument ne parlait
  pas à ses propres seuils : le correctif v102, LA CELLULE QUI PARLE — chaque seuil
  annoncé AVANT, le montage déjà fait sauté, la marche bornée à la bourse de 45 s au
  compte à voix haute, le repli API qui parle par morceaux.
  Source : l'Entrée 446 du worklog (le terrain.6 du 27/11).

D40 — [BORD-MUET] (la première campagne courue au poste : le kit v104 (les Entrées 451, 453))
  La première campagne réellement courue au poste du maître (le v104 0-clic, bord
  CPU) rendit LA MESURE TELLE QUELLE : 0/18 ÉDITER · 0/18 AJOUTER · 0/128 FAMILLE —
  les 41 requêtes au vrai serveur toutes « BORD-FINI-SANS-ACCEPTATION », le modèle
  finissant son tour avant d'écrire UN jeton. LA CAUSE NOMMÉE SUR PIÈCES : LE PROMPT
  NU SANS L'ENVELOPPE DE CHAT du modèle instruct — le pilote de campagne parlait au
  serveur comme à un modèle nu. Confirmée au bord GPU (la batterie entière en 0,2
  min — la mort instantanée du bord muet : le format n'est pas le compute) ; les
  autotests du kit parlant rendaient 43/53/683 jetons pendant que les 41 requêtes de
  campagne rendaient 0. Le correctif v105 : l'enveloppe de chat au transport.
  Source : les Entrées 451 et 453 du worklog (la cause confirmée aux deux bords).

D41 — [CONTRAINT-ACCEPTÉ-IGNORÉ] (la campagne du décodage contraint (l'Entrée 392))
  La campagne du décodage contraint ouverte au guichet et REFUSÉE sur pièces :
  response_format accepté-mais-ignoré au backend — la violation ordonnée passait
  INTÉGRALE à travers le serveur. L'écart d'instrument nommé aux DEUX étages : le
  CLI sans le champ, le backend à l'ignore silencieuse. La campagne NON courue
  (fail-closed, la règle du plan tenue) : aucune mesure fabriquée sur un instrument
  qui ne tient pas sa contrainte.
  Source : l'Entrée 392 du worklog (la campagne refusée sur pièces).

D42 — [SERVING-INFIDÈLE] (la seconde famille, le volet mathématique : W29FAMILLE (l'Entrée 442))
  Le canari de fidélité continu vécut sur pièces : la violation ORDONNÉE passa
  INTÉGRALE au bord GLM — le serving n'honorait pas la contrainte de décodage qu'il
  affichait. La session du bord INVALIDÉE (fail-closed) ; le gate de sélection
  DEVINT le garde continu, câblé au harnais de la campagne future : un serving
  infidèle à sa contrainte mesure autre chose que ce qu'il dit.
  Source : l'Entrée 442 du worklog (W29FAMILLE — le canari de fidélité continu, la session du bord invalidée).

D43 — [CREATEURS-CASSÉS] (le pousseur Zenodo 1-clic : la nuit des correctifs (les Entrées 434-435))
  Le publish du pousseur refusé HTTP 400 aux deux flux, la nuit du 26/11 (« Le
  serveur distant a retourné une erreur : (400) Demande incorrecte. »). La cause
  nommée à l'arc « creators » : le ConvertTo-Json de PowerShell 5.1 avait BRISÉ LE
  TABLEAU EN OBJET SEUL — l'API records exige creators comme tableau ; la métadonnée
  violait l'exigence de format du bord. La porte de l'édition e refusa un bord peut-
  être sain sans tenter le publish ; le corps retourna aux sept champs du dernier
  mint réussi, le publish trancha.
  Source : les Entrées 432-435 du worklog (la saga des correctifs du pousseur).

D44 — [REPRISE-BOUCLÉE] (le pousseur : le correctif d (l'Entrée 433))
  L'édition c relancée après le refus : le lot 4/4, les brouillons 24545339/24545356
  repris — puis DEUX refus : le protocole commit HTTP 404 « Record '24545339' has no
  file 'TRIADE_soumission_v0.31.0.zip'. » et l'upload participation HTTP 0 (« La
  connexion sous-jacente a été fermée : Une erreur inattendue s'est produite lors de
  l'envoi ») aux SIX essais. LE DIAGNOSTIC : la reprise RE-DÉPOSAIT LES PIÈCES DÉJÀ
  COMMISES — le bord refuse ce qui vit déjà. Les fichiers désormais IDEMPOTENTS au
  bord.
  Source : l'Entrée 433 du worklog (le diagnostic de la reprise).

D45 — [QUOTA-RETRAITÉ] (le coffre Drive paru plein (l'Entrée 524))
  Le coffre Drive paru PLEIN au compte de service — 15,49 Go pour ses 15 Go à lui —
  et le maître ne trouva plus ses modèles (« j'ai un forfait Drive 200 Go », dit-il,
  à juste titre). Le diagnostic sur pièces : JAMAIS PLEIN — le forfait 200 Go du
  maître vérifié intact ; c'était LE RETRAIT DU QUOTA DES COMPTES DE SERVICE PAR
  GOOGLE — les écritures directes du compte de service bloquées du jour au
  lendemain, sans annonce. Le remède : toutes les écritures Drive passent par LE
  RELAIS (le compte du maître) ; le compte de service ne montera plus jamais
  d'octets.
  Source : l'Entrée 524 du worklog (le diagnostic révisé sur pièces, la voie du relais ouverte).

D46 — [LEMME-INTROUVABLE] (le notebook des murs formels (l'Entrée 527))
  Le vécu Colab du maître révéla la faute invisible : le run mur-L1a demandait «
  l1a_connaissance_par_reconstruction » pour un lemme «
  l1a_connaissance_par_reconstitution » — le mur L1a N'A JAMAIS ÉTÉ ÉPROUVÉ, le
  verdict « INCOMPLETE » d'antan était la faute du notebook, pas le mur.
  L'orthographe corrigée aux deux notebooks + le détecteur « ERREUR — LEMME
  INTROUVABLE » au parseur : un verdict muet sur une faute de nom est une donnée
  fausse.
  Source : l'Entrée 527 du worklog (la faute du nom du lemme nommée et réparée).

D47 — [GRAMMAIRE-STRICTE] (la campagne cout W32 : la faute n°9 (l'Entrée 504))
  La campagne cout du maître rendit les loupes ROUGE GRAMMAIRE-REFUSÉ en masse — le
  Warning « token "{\n}" doesn't satisfy the grammar ». LA FAUTE N°9 : le
  compilateur de grammaire nu compilait whitespace_flexible=False — les séparateurs
  canoniques « ", " / ": » EXACTS exigés, TOUT JSON INDENTÉ refusé au token « {\n »
  d'abord (13/18 au bac la veille, 15+ au run du maître). Corrigé
  whitespace_flexible=True : les blancs libres ENTRE jetons, le schéma strict
  demeurant (op/const, bornes, champs fermés — les violations réelles RESTENT
  refusées, vérifié 3 cas).
  Source : l'Entrée 504 du worklog (les quatre fautes des runs du maître du 03/12).

D48 — [PIÈCE-À-LA-FIN] (la même campagne : la faute n°10 (l'Entrée 504))
  La déconnexion de 2 h perdit TOUT le run cout du maître : la pièce n'était écrite
  QU'À LA FIN de la campagne — aucune ligne sauvée au passage. Corrigé LE CHECKPOINT
  : chaque loupe jugée sauvée, la reprise au relancement, temperature 0 le
  déterminisme, la reprise comptée à la pièce. L'épreuve vécue ensuite au bouchon :
  coupure 22 s → 6 loupes au checkpoint → reprise → pièce complète, zéro GRAMMAIRE-
  REFUSÉ ; puis À TRavers une coupure réelle au bac : 128+6 sauvés, la reprise armée
  finissant les 12 oracles.
  Source : l'Entrée 504 du worklog (la faute n°10 — la perte à la coupure au cout).

D49 — [JOURNAL-SANS-VIDAGE] (la campagne oracle W32 : la faute n°11 (l'Entrée 504))
  « La campagne oracle w32 court toujours mais toutes les lignes affichent 0 lignes
  au journal — la dernière : (vide) », dit le maître. LA FAUTE N°11 : les prints
  sans flush + le lancement sans -u laissaient campagne.log VIDE DES HEURES — le
  tampon 8 Kio ne se vidant qu'à la fin. Corrigé : flush partout, python3 -u,
  PYTHONUNBUFFERED, l'échec d'appel aux trois essais JOURNALISÉ — la panne vue,
  jamais le vide.
  Source : l'Entrée 504 du worklog (la faute n°11 — le journal muet de l'oracle).

D50 — [DÉCONNEXION-2H] (le runtime d'exécution : la parole du maître (les Entrées 504-505))
  « Campagne cout w32 s'est déco au bout de 2h de l'environnement d'execution » — le
  runtime COUPA la campagne au milieu, sans annonce, au budget de la plateforme ; le
  même runtime coupa aussi le run oracle 14b (« run oracle 14b deconnecté au bout de
  2h », l'Entrée 505). LA COUPURE ELLE-MÊME : l'environnement d'exécution
  interrompit la mesure en cours — les 2 h du run perdues avant que le checkpoint
  n'existât (l'amendement n° 1 de la calibration : ce qui INTERROMPT la campagne de
  mesure vit au monde du défaut — F5 quand c'est le poste).
  Source : les Entrées 504 et 505 du worklog (la parole du maître ; le pendant D48 en est la perte côté instrument).

D51 — [LIGNES-ADMISES-À-TORT] (le kit paires à jouer : l'écart nommé (l'Entrée 543))
  Le rejeu des 48 paires DPO scellées au juge du gym rendit L'ÉCART NOMMÉ : 16
  chosen v6 REFUSÉS à la chaîne d'assemblage — des lignes INASSEMBLABLES (l'immédiat
  non signé 0xfffffff0, le mov r64/r/m8) que la grammaire GBNF de l'instrument v6
  ADMETTAIT et que keystone refuse. La lecture honnête consignée : ces paires NE
  DOIVENT PAS entrer au DPO telles quelles — écarter ou rejuger. (Réparées depuis à
  l'atelier v6.1 : les règles e/f/g, autotest 18/18 ; les douze ré-ouvertes prouvées
  à la chaîne au corpus v2.3.)
  Source : l'Entrée 543 du worklog · rapport-paires-jouees.txt (L'ÉCART NOMMÉ, jamais maquillé).

D52 — [IMPORT-SANS-CHAÎNE] (le notebook RL : les fautes de la v1 (l'Entrée 543))
  Le notebook d'entraînement RL v1 mourait à sa cellule d'import : l'import
  client_v3 INTROUVABLE — la cellule d'antan téléchargeait l'ARCHIVE ZENODO SEULE
  sans la chaîne du gym, et l'URL API renvoyait le JSON (BadZipFile). Corrigé à la
  source : le clonage GitHub sparse-checkout de la chaîne du gym (les 7 ateliers aux
  empreintes du juge), le repli archive, la vérification des empreintes AVANT
  l'import ; la cellule matière réparée v2.3 fail-closed (les 44 paires PROUVÉES au
  juge avant l'usage).
  Source : l'Entrée 543 du worklog (LE NOTEBOOK RL CORRIGÉ — les fautes de la v1 nommées).

LA NOTE DE COUVERTURE (pourquoi CES cinquante-deux) : les trente-cinq d'antan couvrent
l'univers du kit (les notations http-01..08, le WYSIWYG R5, l'environnement du poste de
réplication, l'OPT-14) ; les dix-sept nouveaux ouvrent les univers que la passe d'antan n'avait
pas rencontrés (le terrain Windows du superviseur, les kits Colab au poste, les campagnes au
compute du maître, le pousseur Zenodo, le coffre Drive, le notebook des murs, le notebook RL,
le corpus DPO) ET visent les TROIS ZONES AMENDÉES : l'interruption de mesure (D50, la clause
n° 1), la frontière L3/F4 côté API fautive et côté outil du labo (D41 · D42 · D43, la clause
n° 2), le lieu de la norme ABI contre plan de notation (D36, la clause n° 3). F1/F2 demeurent
étalonnées par E1/E4 publiés (F2 y gagne un cas neuf, D36) ; F3 demeure étalonné par E2 et
le C08 de la calibration — aucun cas F3 nouveau ne vivait à l'histoire consignée depuis : la
pesée le nomme, jamais habillée. Les désaccords ne sont pas des échecs : ce sont LA DONNÉE
de la passe.

4. LE RENDU (le format)
------------------------------------------------------------------------------------
UN CSV « id,classe » — l'en-tête EXACTE « id,classe », une ligne par défaut, les id COMMUNS
recopiés SANS RETOUCHE, encodage UTF-8 :

  id,classe
  D01,
  D02,
  D03,
  D04,
  D05,
  D06,
  D07,
  D08,
  D09,
  D10,
  D11,
  D12,
  D13,
  D14,
  D15,
  D16,
  D17,
  D18,
  D19,
  D20,
  D21,
  D22,
  D23,
  D24,
  D25,
  D26,
  D27,
  D28,
  D29,
  D30,
  D31,
  D32,
  D33,
  D34,
  D35,
  D36,
  D37,
  D38,
  D39,
  D40,
  D41,
  D42,
  D43,
  D44,
  D45,
  D46,
  D47,
  D48,
  D49,
  D50,
  D51,
  D52,

- les « ? » permis (la classe laissée « ? », l'hésitation nommée au journal — voir la loi § 2) ;
- les REMARQUES (hésitations, lectures concurrentes) vivent AU JOURNAL append-only, jamais
  dans le CSV ;
- le TEMPS PASSÉ consigné (une ligne au journal) ;
- le rendu REMIS AU MAÎTRE (il ouvre le scellé et mène la confrontation).

5. LA CONFRONTATION (le geste du maître, après votre rendu)
------------------------------------------------------------------------------------
1. LE MAÎTRE OUVRE LE SCELLÉ (§ 6) : le codage de l'annotateur 1 est révélé — son empreinte
   sha256 fut publiée AVANT votre rendu (ci-dessous) : quiconque peut vérifier qu'il ne
   changea pas ;
2. LES CINQUANTE-DEUX PAIRES LUES UNE À UNE : accord → la lecture commune nommée ;
   désaccord → LA DISCUSSION COURT (la cause racine, la loi du un, les exemples étalonnés,
   les TROIS AMENDEMENTS) — votre codage JAMAIS retouché, le sien JAMAIS retouché (les
   deux feuilles demeurent des pièces intactes) ;
3. LE κ AU CALCULATEUR DU KIT : python3 annotateur-fl/calculateur_kappa.py codage_annotateur1.csv
   <votre-rendu>.csv — le κ de Cohen sur les id communs, la règle pré-enregistrée rend son
   verdict : κ ≥ 0,61 sur n ≥ 50 → l'acceptation REMPLIE ; κ < 0,61 → publié TEL QUEL, les
   litiges NOMMÉS item par item (le calculateur les imprime), l'arbitrage court au protocole
   de la règle d'acceptation (la troisième lecture AU GESTE, jamais une réécriture) ;
4. SI UN DÉSACCORD RÉVÈLE UNE SOUS-SPÉCIFICATION DE LA GRILLE : L'AMENDEMENT APPEND-ONLY à
   la forme de la feuille de calibration § 5, avec raison datée — JAMAIS d'ajustement
   silencieux ; le κ de la présente passe demeure TEL QUEL ;
5. LE BILAN consigné au journal des deux côtés : les accords, les désaccords, le κ, le temps.

6. LE SCELLÉ (le pré-enregistrement du codage de l'annotateur 1)
------------------------------------------------------------------------------------
Le développeur original a codé les cinquante-deux défauts AVANT la remise de cette pièce, à
l'ère des TROIS AMENDEMENTS (jamais un mélange ancien/amendé). Son codage vit sous la
forme canonique : cinquante-deux paires « id=classe », jointes par « ; », dans l'ordre
D01..D52, UTF-8, aucun saut de ligne.

  L'EMPREINTE SHA256 DE LA CHAÎNE CANONIQUE : 934145fc32d061963c4db1a595bb842538a12af1321e823e23a75111650c10bf

  Vérification (à la confrontation, après l'ouverture) :
  python3 -c "import hashlib; print(hashlib.sha256('<la chaîne révélée>'.encode()).hexdigest())"
  → l'empreinte rendue doit être IDENTIQUE à la ligne SCELLÉ.

7. LES LIGNES À APPENDER (votre journal — horodatées à votre réception)
------------------------------------------------------------------------------------
LA LIGNE JSONL :
{"t": "note", "date": "<votre horodatage>", "texte": "REGISTRE DE CAMPAGNE N ≥ 50 REÇU — cinquante-deux défauts VÉCUS (D01-D35 la passe d'antan reconduite TELLE QUELLE, D36-D52 les dix-sept nouveaux des Entrées du worklog) ; mes instruments : grille-fl.csv + consignes-annotation.txt + LES TROIS AMENDEMENTS (l'ère amendée) ; le scellé de l'annotateur 1 publié à la pièce (934145fc32d06196…) ; le codage indépendant vivra seul, le rendu CSV id,classe remis au maître avant TOUTE confrontation."}

LE BLOC MD :
[<votre horodatage>] REGISTRE DE CAMPAGNE N ≥ 50 REÇU — le maître remit la pièce à ma demande :
cinquante-deux défauts vécus, les instruments de la loi (grille + consignes + LES TROIS
AMENDEMENTS de la calibration — l'ère amendée), le scellé sha256 publié AVANT mon rendu ; le
codage indépendant vivra SEUL (jamais la consultation du scellé, ni des pièces de la passe
d'antan au dépôt) ; le rendu : UN CSV « id,classe », D01..D52, les id sans retouche ; la
confrontation attendra mon rendu — le κ au calculateur autotesté, la règle κ ≥ 0,61 sur
n ≥ 50 INCHANGÉE.

LES FRONTIÈRES (jamais habillées) : cette passe ne lève ni ne déclare rien — N=2 se déclare
au protocole des deux journaux, jamais ici ; la règle κ ≥ 0,61 sur n ≥ 50 demeure INCHANGÉE,
pré-enregistrée, jamais re-tirée ; le contenu du scellé ne sert JAMAIS avant votre rendu (son
empreinte publiée le prouve) ; κ < 0,61 → publié tel quel — une cible manquée est une donnée,
jamais une honte.
