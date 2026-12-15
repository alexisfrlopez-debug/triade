# LES CINQ AMÉLIORATIONS DE LA VAGUE 17 (D256–D260) — ET CE QU'ELLES CHANGENT

> Décidées le 24/11/2026 sur la commande du maître (« ok pour tes 5 suggestions »).
> Chacune est ACCOMPAGNÉE D'UN CONTRÔLE EXÉCUTABLE : une amélioration sans
> contrôle est un vœu. Les valeurs mesurées sont citées avec leur source.

## 1. La surface de gouvernance compressée par défaut (D256)

**Le constat mesuré.** 34 663 tokens par changement contre des budgets de
627/674/2 200 ; la forme compressée mesure 732 tokens (−97,9 %) — atelier
`couloirs-scelles-io3uh37cj`, Entrée 395.

**Le geste.** Un format canonique d'intention signée : version, opcode, empreinte
du contrat (8 o), longueur, corps, signature Ed25519 sur les octets canoniques.
Sur l'intention d'épreuve : 108 octets contre 154 pour l'équivalent JSON signé
(1,43× plus petit) ; un corps long paie le même en-tête de 11 octets.

**Le contrôle.** `scripts/vague17/gouvernance_compressee.py` — aller-retour,
signature, corps muté REFUSÉ, autre clé REFUSÉE, opcode inconnu REFUSÉ : 5/5.

## 2. Un seul juge : la grammaire devient la règle publiée (D257)

**Le constat mesuré.** Sur le corpus v2.1, le juge déclare 21 complétions vertes ;
la grammaire canonique TPL-ADD n'en accepte que **3** — 18 refus nommés :
13 étiquettes `LBL-xxx` que le contrat interdit, 3 mémoires nues sans taille,
1 mnémonique hors domaine, 1 autre étiquette.

**Le geste.** La grammaire est la règle ; toute campagne « contrainte » publie
les DEUX verdicts et l'écart. Une campagne qui ne le fait pas mesure un
changement de règle, pas un gain de modèle.

**Le contrôle.** `scripts/vague17/juge_grammaire.py` — rend `ÉCART NOMMÉ` (code 3)
tant que l'écart existe, `ALIGNÉ` (code 0) ensuite.

## 3. Le trampoline de huit octets, vérifié au build (D258)

**Le constat.** D253 : l'atomicité d'un magasin naturel s'arrête à huit octets ;
la promesse « 12 à 16 octets atomiques » était fausse.

**Le geste.** La forme courte (E9 rel32 + NOP, alignée 8) est la norme ; la forme
absolue de 12 octets n'est admise qu'avec `LOCK CMPXCHG16B` (CPUID) et un
emplacement aligné 16 ; tout le reste est refusé au build.

**Le contrôle.** `scripts/vague17/verifier_trampoline.py` — 7 cas, dont le
non-aligné, le remplissage non-NOP et la forme absolue sans CMPXCHG16B : 7/7.

## 4. Le témoin hors machine comme porte de release (D259)

**Le constat.** D254 : la restauration cohérente d'un couple binaire + état
échappe à toute ancre locale. Les témoins hors machine sont le seul remède.

**Le geste.** Avant toute release, un témoin consigné (carte papier, journal Git
poussé, ancre de transparence) doit attester : même édition, même empreinte,
époque ≥ celle de l'état, date non future. Sinon refus nommé.

**Le contrôle.** `scripts/vague17/temoin_fraicheur.py` — 6 cas ; la porte
d'édition le branche en **V6** et le déclare **EN ATTENTE** tant qu'aucun témoin
n'est consigné (jamais un vert de complaisance).

## 5. La performance en distance au plancher, les tableaux engendrés (D260)

**Le constat.** Les cibles en cycles absolus vieillissent avec la machine ; le
plancher de l'unité AES mesure 0,459 c/aesenc (4,59 c/bloc), le corps ent8@256
vit à 4,844 c/bloc — **1,055× le plancher**.

**Le geste.** Toute performance se publie en distance au plancher mesuré, à côté
des cycles ; et les tableaux se **engendrent** du registre de provenance
(12 lignes), à diff nul — plus de recopie manuelle.

**Le contrôle.** `provenance_tableaux.py --distance-plancher` (1,055×) et
`--tableaux` / `--tableaux-verifier` (le tableau descendant est identique au
registre, diff nul) ; la porte d'édition le branche en **V7**.

## Ce que ces cinq mesures ne règlent pas — nommé

- Le format compressé n'est pas encore dans la SPÉCIFICATION publiée : il entre
  à la prochaine édition (§ à écrire), avec le port du linter v2.
- L'alignement juge/grammaire exige de corriger 18 complétions du corpus ou la
  grammaire : le choix est un acte éditorial de la prochaine vague.
- Le témoin hors machine n'existe pas encore : la porte V6 reste EN ATTENTE
  jusqu'à la première consignation du maître.
- La distance au plancher n'est mesurée que sur les données d'époque (VM).

---

# LES HUIT AMÉLIORATIONS DU RETOUR D'EXPÉRIENCE VOIXLOCALE-MC (D290–D297)

> Décidées le 14/12/2026 sur la commande du maître : « je veux que tu
> implémentes dans Triade les propositions d'amélioration que tu as
> consignées dans RETOUR-EXPERIENCE-TRIADE.md ». La source : le premier
> recodage complet d'un moteur applicatif réel sous le protocole — 22 blocs,
> ~7 500 octets, 13 défauts attrapés — dont le retour d'expérience huit
> propositions. Comme la vague 17 : **chaque amélioration est accompagnée
> d'un contrôle exécutable — une amélioration sans contrôle est un vœu.**

## P1 — Le tableau des pièges de convention x86-64 (D290)

**Le constat mesuré.** Six pièges de REGISTRE, aucun n'était une erreur
d'ISA : chacun a coûté 20 à 60 minutes de chasse (prolongement par zéro du
`mov eax, -1`, argument AL détruit par `xor eax, eax`, slot de pile écrit
dword relu qword, échelle SIB ×12, aliasing 32/64 rdx/edx, borne de boucle
en registre volatile).

**Le geste.** Le tableau entre au manuel agent (§ 7.6, v0.4.1) : les six
pièges nommés, leur symptôme vécu, leur règle — le contrôle de rédaction
remplace la chasse.

**Le contrôle.** `scripts/retex-vlmc/pieges_convention.py --self-test`
(6/6 : chaque famille détectée, l'échantillon sain muet) ; contre le corpus
VoixLocale-MC, il nomme des candidats à trier — un linter à motifs, pas un
garde de build.

## P2 — La disposition mémoire contractuelle unique (D291)

**Le constat.** Trois défauts de structure (entrées de 12 octets parcourues
au pas de 8, identifiant de balise tronqué, zone hors bornes du segment RW)
ont la même cause racine : la géométrie mémoire vivait dans plusieurs têtes.

**Le geste.** Neuvième livrable de la fiche de profil (spécification § 16,
v0.16.0) : le tableau de disposition mémoire — bases, tailles d'entrées,
PAS des structures, bornes — source unique dont toute écriture et lecture
dérivent, refus de build sur écart.

**Le contrôle.** L'audit de traçabilité (déjà dans le protocole § 4.2) ;
la référence vécue : `voixlocale-mc/outils/manifeste.py` — D16 du
projet-fils, zéro re-liage en huit heures de débogage.

## P3 — La couverture de spécification mécanique (D292)

**Le constat.** Le défaut le plus profond de la session : un
fractionnement > 300 manquait à l'oracle ET au binaire — 15 000 cas
différentiels verts. La différentielle valide la conformité au modèle,
jamais la complétude du modèle.

**Le geste.** La règle de rédaction v0.15 (« chaque pre/post/invariant
relie au moins un vecteur ») devient contrôle v0.16 : la liaison exigence ↔
vecteur s'écrit DANS la spécification, l'audit la lit et refuse le build
sur exigence non reliée ou vecteur orphelin.

**Le contrôle.** `scripts/retex-vlmc/couverture_spec.py --self-test`
(2/2 : la spec couverte passe, la spec trouée nomme ses trous) ; contre le
corpus VoixLocale-MC il nomme exactement l'écart de discipline v0.15.

## P4 — Le recodage comme audit (D293)

**Le constat.** RoomEq a trouvé un défaut historique dans l'application
d'origine ; VoixLocale-MC en trouve trois autres (perte de données
silencieuse dans `sentenceRanges`, branche de repli morte, dépendance
Unicode non contractualisée).

**Le geste.** Le manuel agent (§ 6, v0.4.1) pose la règle : tout écart
entre la couche I écrite-avant-code et le comportement du programme
d'origine est un défaut à consigner avec sa classe T — livrable du recodage
au même titre que le binaire.

**Le contrôle.** La preuve par l'exemple : les trois défauts vitrine
consignés au journal des décisions du projet-fils, reliés à leur classe.

## P5 — La surface de la porte R10 (D294)

**Le constat.** La porte vérifie des empreintes en exécutant du code qu'elle
ne peut pas vérifier avant de l'exécuter ; un octet corrompu dans son
chemin la fait crasher avant tout arrêt propre ; une table descripteur
corrompue fait déréférencer des offsets insensés avant toute vérification.

**Le geste.** La spécification § 8.6 (v0.16.0) exige : (a) la porte
minuscule, paginée seule, son intégrité propre vérifiée PREMIÈRE (elle peut
hacher hors de sa page) ; (b) les entrées de table validées en bornes AVANT
déréférencement ; (c) les variantes R10-b (empreinte de manifeste contre
signature complète) déclarées dans la fiche du profil avec justification.

**Le contrôle.** La falsification — vécue trois fois au recodage, refus
propres nommés (71/71/72) ; la matrice R10 du dépôt reste la référence.

## P6 — Complétude et déterminisme du round-trip (D295)

**Le constat.** Keystone jette des lignes sans erreur dans certains états
(défaut ent-01 : un `call $+5` avalé) et tolère par intermittence des
opérandes invalides (échelle ×12) — deux heures de chasse à un « Invalid
operand » changeant d'humeur.

**Le geste.** Le manuel agent (§ 6, v0.4.1) : le round-trip inclut la
complétude par comptage (le désassemblage rend exactement autant
d'instructions que la notation en déclare) et l'outillage est exigé
déterministe (deux assemblages, moteurs neufs, octets identiques).

**Le contrôle.** `scripts/retex-vlmc/roundtrip_notation.py --self-test`
(3/3 : ligne jetée détectée, moteur instable écarté) ; le corpus VoixLocale-MC
passe 22/22 avec les deux contrôles actifs.

## P7 — Le traceur du kit de terrain (D296)

**Le constat.** Aucun gdb dans le bac ; deux défauts (slot de pile sale,
aliasing 32/64) n'ont pas cédé à l'analyse statique et ont cédé en 30
secondes chacun au traceur ptrace écrit en session (120 lignes).

**Le geste.** La spécification § 13.6 (v0.16.0) : le kit de terrain de
chaque profil embarque un traceur — voir les registres à l'instruction
fautive est la moitié du temps de débogage du code machine.

**Le contrôle.** `scripts/retex-vlmc/traceur_profil.c` — compilé, éprouvé
sur cible réelle (point d'arrêt, dump 16 registres, --peek configurable) ;
zéro dépendance.

## P8 — Le compteur de cristallisation instrumenté (D297)

**Le constat.** R6 (dix vérifications → immuable) était une consigne de
discipline ; la session l'a outillée (`carte.py cristalliser`) avec compteurs
persistés, faute de quoi la cristallisation se déclare, elle ne se prouve
pas.

**Le geste.** La spécification § 9 (v0.16.0) : le compteur vit dans frag-prf ;
tour vert = incrément, tour rouge = rien, seuil atteint = cristallisation par
fait de carte, pas par déclaration.

**Le contrôle.** `scripts/retex-vlmc/compteur_cristallisation.py
--self-test` (5/5 : tour rouge muet, plafonnement, immuabilisation refusée
sous le seuil).

## Ce que ces huit mesures ne règlent pas — nommé

- La vérification Ed25519 complète in-binary (R10-b complet) reste un
  chantier machine (~2 000 instructions) — l'écart est DÉCLARÉ, pas résolu.
- La couverture P3 exige que les corpus existants se réécrivent avec les
  liaisons explicites (le corpus VoixLocale-MC en est l'exemple typique :
  256 manquements nommés, à solder à la révision de contrat 0.2.0).
- Le linter P1 est à motifs : la vraie analyse de vivacité de registres
  reste à écrire si le besoin se mesure.

---

# LES AMÉLIORATIONS DU RESTE DE LA CAMPAGNE v0.2.0 — P14, P15, P16 + LE REX DU KIT (D302)

> Décidées le 15/12/2026 sur la commande du maître réitérée (« n'oublie pas de te
> servir des retours d'expérience des recodages pour corriger, améliorer et optimiser
> Triade »). Le manuel passe v0.4.9. Comme les vagues précédentes : chaque amélioration
> nommée avec sa référence vécue et son contrôle — les trois contrôles vivent déjà au
> projet-fils.

## P14 — La conformité de profil à deux lecteurs

**Le constat mesuré.** W4 vécut la conformité du build PE à QUATRE niveaux — la
structure relue À LA MAIN (le parseur de l'audit ne réutilisait PAS le constructeur),
corroborée par un SECOND lecteur (pefile), la disposition contractuelle (la table R10
comme carte de traçabilité), la géométrie partagée aux zones de divergence nommées
(115 728 o byte-identiques ELF↔PE). La leçon : la conformité s'inspecte, elle ne se
déclare pas — le vérificateur qui lit l'artefact avec les yeux du constructeur n'est pas
un vérificateur.

**Le geste.** La norme entre au manuel agent v0.4.9 (§ 6, gouvernance) : deux lecteurs
indépendants doivent dire la même chose, la table R10 sert de carte de traçabilité.

**Le contrôle.** `voixlocale-mc/outils/conformite_profil.py --profil pe64` — la
référence vécue, rejouable par profil.

## P15 — Le port par traduction importe l'oracle

**Le constat mesuré.** Le port his-01-a64 ne gagna AUCUN oracle neuf : test_his01_a64.py
IMPORTE celui du harnais x86-64 — et les quatre fautes du port (composée ×10 fausse,
argument x0 non posé, valeur de curseur déréférencée, immédiats hors imm12) furent toutes
attrapées par le rail, la moitié par la différentielle seule, INVISIBLES au round-trip.

**Le geste.** La règle entre au manuel v0.4.9 (§ 6) : la différentielle du port vit au
MÊME oracle que l'original ; réécrire l'oracle pour l'occasion est le moyen d'écrire le
défaut du port DANS l'oracle.

**Le contrôle.** L'import lui-même : `from test_his01 import Ref, …` — la source unique
se recoupe au premier run du port.

## P16 — Le harnais à terrain factice, patron nommé — et sa limite de classe

**Le constat mesuré.** Le patron v104 (la sonde d'entrée) fit vivre les chantiers à
frontière OS différée au bac ; W7-v2 vécut sa LIMITE : le terrain factice enregistrait
l'appel de NtCreateFile sans juger son chemin nu — le vrai noyau répond
STATUS_OBJECT_PATH_SYNTAX_BAD (RC 66) : le mécanisme vécut au bac, la sémantique jamais.

**Le geste.** Le patron entre au manuel v0.4.9 (§ 7.7, règle 4) — AVEC sa limite de
classe nommée : l'écart de classe se nomme à la livraison, la sémantique vit au terrain
du maître.

**Le contrôle.** Le .bat de diagnostic du kit W7-v2 (le décodage RC en toutes lettres,
le verdict.txt assuré même si l'exe meurt avant) — le diagnosticien nommé.

## Le REX du kit livré — le bit x de l'archive

**Le constat mesuré.** La clôture CH-07 : le premier essai du maître mourut au
« Permission denied (os error 13) » MÊME SOUS SUDO — le bit d'exécution perdu à
l'extraction du zip (le zip le porte : zipinfo rwxrwxr-x ; l'extracteur ne restitue pas
les permissions Unix ; un fichier sans AUCUN bit x refuse même root).

**Le geste.** La règle entre au manuel v0.4.9 (§ 7.7, règle de banc d) : le LU de tout
kit livrant un exécutable porte « chmod +x <exe> », JAMAIS sudo.

**Le contrôle.** Le kit lui-même : la consigne de clôture C-20261215-cloture-ch07 au
coffre (PRENEUR-DE-CH-07) — l'incident et sa cure consignés.

## Ce que cette vague ne règle pas — nommé

- P12 (la relecture des constantes contre leur source, au constructeur) demeure la
  prochaine extension du kit — la règle de rédaction vit déjà au piège 11 de la table.
- P13 (le scanner imm12 + la composée ×N au linter) vit au prouveur du projet-fils
  (eprouve_pieges_aarch64.py 35/35) ; son entrée au kit mère attend la consolidation.
- Le PDF formel de la spécification fut régénéré au geste même (RECTIFICATIF du
  présent cahier : build_pdf.sh servi — D302 compte aux sources du build, l'empreinte
  consignée n°67, sha256 69f537ad…, 56 pages) ; l'édition LaTeX propre du manuel agent
  (la table § 7.6 et le § 7.7 au corpus spec) attend sa vague.

---

# LES DEUX RESTES DU RETEX SERVIS — P12 ET P13 (D303)

> Décidées le 15/12/2026, à la commande du maître réitérée (« n'oublie pas de te servir
> des retours d'expérience des recodages pour corriger, améliorer et optimiser Triade »),
> après le rattrapage du RETEX du fils (les addendums § 9-§ 12, commit 72093c8 — la leçon
> de coordination : chaque vague rend ses addendums au geste même de sa clôture). Comme
> les vagues précédentes : chaque amélioration nommée avec sa référence vécue et son
> contrôle — les deux contrôles vivent au kit v1.4.2 et au dépôt (scripts/retex-vlmc/).

## P12 — La relecture des constantes contre leur source unique

**Le constat mesuré.** Le piège 11 vécut deux fois : HIS-01 écrivit son qword `{"text":`
dans le mauvais ordre d'octets ; FIL-02 vécut l'off-by-one du coupe-nom (9 écrit,
thetasym = 8) — chacun attrapé à la RELECTURE GUIDÉE, jamais par le round-trip ni la
différentielle : la constante copiée de tête est juste assez fausse pour passer.

**Le geste.** `constantes_source.py` : la table du manifeste (ou de toute source Python
de constantes — `NOM = valeur`, expressions arithmétiques simples, listes de valeurs ;
on PARSE, jamais d'exécution) est la source unique ; chaque littéral hexadécimal cité
au COMMENTAIRE d'une notation se recoupe à la table — DIRECT (nom), en LISTE (plan de
blocs), ou COMPOSÉ (base + offset nommé : `[r15 + 0x750008]` = ADR_GLOBALS + G_ARGV, la
convention du manifeste lui-même). Un non-tracé est un CANDIDAT DE RECOPIE DE TÊTE,
nommé pour la revue ; le code (littéraux hors commentaires) se joint par `--code`, le
seuil se règle (0x1000 par défaut — la géométrie interne de structure demeure à la
disposition contractuelle D291).

**Le contrôle.** `--self-test` 7/7 (la table, le tracé silencieux, le non-tracé nommé,
l'expression résolue, la composition, la liste, le code hors-scope par défaut, l'erreur
nommée) ; l'épreuve du réel sur le corpus VoixLocale-MC : 90 littéraux ≥ 0x1000 en
commentaires, 74 tracés (directs + composés + listes), **16 candidats nommés** — les
bornes Unicode qui vivent à la spec (0x10FFFF, 0xD800..0xDFFF), les sentinelles
(0xFFFFFFFF), les bornes de zones (0x220000, 0x760000), le reliquat d'un commentaire
d'incident d'antan (0x17440) — chacun se tranche à la revue : le linter nomme, la revue
trie.

## P13 — Le prouveur de la table des pièges aarch64, consolidé

**Le constat mesuré.** La table des pièges aarch64 (née au projet-fils à A2 de CH-09 :
`voixlocale-mc/docs/PIEGES-aarch64.md`, P1-P11) vivait au prouveur du fils
(eprouve_pieges_aarch64.py, 35/35) — sa consolidation au kit mère attendait ce geste :
la mère n'avait AUCUN contrôle du versant arm64.

**Le geste.** `pieges_aarch64.py` au kit (port du prouveur du fils, l'en-tête porte la
provenance) : la table se réécrit SUR PREUVES — chaque règle vit son épreuve au standard
du round-trip (complétude par comptage, couverture intégrale, identité octet, D295
adapté à KS/CS_ARCH_ARM64) : échelles d'adressage {1,2,4,8,16} et leurs moyens nommés ;
NZCV un seul jeu (le b.cond consomme le DERNIER écrivain) ; LDP/STP pré/post-indexé (deux
encodages distincts — 16 octets d'écart) ; alias canoniques de Capstone (cmp/mov, jamais
la forme sœur qui passe l'octet mais brouille l'audit) ; immédiats imm12 shiftables et
movz/movk par tranches de 16 bits ; x18 interdit ; SP aligné 16 ; **l'immédiat hors
imm12** (cmp/sub #>4095 REFUSÉS — le piège vécu du port : l'erreur ne nomme NI sa ligne
NI sa cause, seul le REGISTRE TAMPION porte la constante) ; **la composée arithmétique**
vérifiée À L'EXÉCUTION sur unicorn (« add x16, x16, lsl #1 » = 3×x16 — l'intuition « ×10 »
fausse rendait l'horodatage 15) ; l'argument AAPCS posé avant le bl ; la valeur
déréférencée distinguée de l'adresse.

**Le contrôle.** Rejoué au bac de consolidation : **TOUT VERT 35/35** (exit 0) ; les
dépendances se nomment (keystone-engine, capstone, unicorn pour la composée) — jamais
muètes, jamais un vert de complaisance.

## Le kit passe v1.4.2 — le RETEX P1-P16 vit entier

Sept contrôles au kit (`pieges_convention` 9/9, `couverture_spec` 2/2,
`roundtrip_notation` 3/3, `traceur_profil.c` compilé, `compteur_cristallisation` 5/5,
**`constantes_source` 7/7**, **`pieges_aarch64` 35/35**) ; le README porté (le titre
rattrapé — il portait encore v1.4.0 —, la ligne Outils, la section Nouveautés, les
prérequis) ; le zip `TRIADE_kit_developpement_v1.4.2.zip` à la racine (266 840 o,
md5 a39e104bee2ab30aeb11144d59b981b3). Le manuel agent passe v0.4.10 (les chemins du
kit portés, les deux contrôles nommés au § 7.6). Les SEIZE propositions du retour
d'expérience VoixLocale-MC ont chacune leur règle, leur manuel ou leur contrôle.

## Ce que cette vague ne règle pas — nommé

- Les 16 candidats de l'épreuve du réel P12 se tranchent à la revue du projet-fils
  (tracés à la table, corrigés, ou nommés de leur source ailleurs : spec, fixtures) —
  le kit nomme, le projet trie.
- La table § 7.6 du manuel demeure x86-64 ; la table aarch64 vit au fils
  (PIEGES-aarch64.md) et son prouveur au kit — son entrée au manuel mère attend la
  consolidation d'une seconde vague de port (la table croîtra avec les ports vécus).
- La composée ×N vérifiée à l'exécution exige unicorn au bac — la dépendance se nomme
  au README et à l'autotest ; un bac sans unicorn la voit ROUGE, jamais muette.
