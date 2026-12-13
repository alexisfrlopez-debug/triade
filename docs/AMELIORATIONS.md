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
