# LE GUIDE PAS-À-PAS DE LA RÉPLICATION TRIADE — L'ÉDITION M3-HTTP (W30REPLICATION)

**Le kit de réplication autonome TRIADE (la vague 30, l'Axe 1 de l'évaluation) —
répliquer la méthode TRIADE sur une application cible AUTRE que Loupe, par un
développeur EXTERNE, en moins de cinq jours de travail, avec le κ de Cohen comme
juge d'annotation.**

Tu es le développeur réplicateur. Ce guide est ton parcours. Tout ce dont tu as
besoin vit dans ce kit ; rien ne nécessite le coffre du développeur original.

## 1. Prérequis (½ heure)

- une machine Linux ou Windows avec Python 3.10+ et gcc ;
- `pip install unicorn keystone-engine capstone pefile pynacl` (l'émulation exacte —
  les versions éprouvées au bac de génération : unicorn 2.1.4 · keystone · capstone ;
  le note exact de version de ton poste IRa au rapport) ;
- l'accès au dépôt de référence n'est PAS requis : le kit est autonome.

## 2. Le terrain : l'application cible ≠ Loupe (le tiers du protocole)

Le domaine cible est **M3-HTTP : le parseur de protocole réseau** (treize
spécifications http-01 … http-12 + tcp-13, la couche I de `cible-m3-http/m3/I/`).
C'est un AUTRE domaine que Loupe (l'éditeur hexadécimal du manuscrit) — la
réplication mesure la méthode, pas la pièce.

- les SPÉCIFICATIONS : treize documents de contrats (écrites-avant-code, R2) —
  chaque octet non fiable a un comportement défini, chaque échec est nommé ;
- le JUGE : `cible-m3-http/m3/oracle_m3.py` — l'oracle éphémère DÉRIVÉ DE LA
  COUCHE I (jamais de la notation) : entrées hostiles, verdicts exacts, canaris,
  falsification. La règle du projet : **le verdict est tranché par le code** ;
- la SOLUTION DE RÉFÉRENCE : les modules de notation `.asm` existants
  (`cible-m3-http/m3/notation/`) et l'image `proxy.exe` — tu ne les regardes
  QU'APRÈS avoir écrit les tiens (le protocole l'exige : la fraude de réplication
  serait de recopier ; la mesure des coûts veut TES tours).

## 3. Les jalons M0'–M2' (le parcours de moins de cinq jours)

### M0' — L'INSTALLATION ET LA COURSE DE L'ORACLE (½ journée)

1. Installe les prérequis. 2. Fais tourner le juge sur l'image de référence :

```bash
cd cible-m3-http/m3
python3 -c "import oracle_m3 as O; exe=open('proxy.exe','rb').read(); \
print(O.executer(exe, graine=<TA GRAINE>, volume='reduit'))"
```

   Attendu : quelques milliers de cas VERTS et l'empreinte sha du verdict
   (au bac de génération, à la graine 20261201 : **6 156 cas verts, empreinte
   c82fa518152c9e59**). Si ton juge est vert, ton installation est bonne —
   NOTE ta graine et ton empreinte au journal (§ 5).

3. L'AUTOTEST DU κ : `python3 annotateur-fl/calculateur_kappa.py` — attendu
   `VERT` (quatre accords exacts par construction + la garde n ≥ 50).

### M1' — TES NOTATIONS http-01..08 (deux journées)

Écris, module après module, TA notation d'assemblage (x86-64, les contrats de
chaque spécification) pour les huit parseurs feuilles :

| module | le contrat (couche I) | le juge |
|---|---|---|
| http-01-ligne | la ligne de requête : méthode, cible, version | verdicts + champs exacts |
| http-02-cible | la cible : forme, longueurs bornées | rejets nommés |
| http-03-entete | la ligne d'en-tête : nom, valeur | découpage exact |
| http-04-chercher | la recherche insensible à la casse | position ou absence |
| http-05-nombre | Content-Length : zéros de tête rejetés | valeurs bornées |
| http-06-tete | la tête complète : CRLF STRICT, limites | 400 nommé |
| http-07-autorite | l'autorité : échec AVANT getaddrinfo | verdicts E1 |
| http-08-session | la session : une requête par connexion | réponses exactes |

La discipline TRIADE (le manuscrit § méthodes) : la notation scellée au
round-trip EXACT (assemble → désassemble → mêmes octets, R5), l'oracle juge
ton module SEUL avant l'intégration, chaque refus est NOMMÉ, jamais habillé.

**La route outillée (ajoutée en v1.0.1 — elle avait vécu non documentée et le
premier passant dut la ré-inventer)** :

1. Rédige TES huit modules feuilles à labels dans
   `cible-m3-http/m3/notation/brouillons/` — une instruction par ligne, les
   commentaires après `;`, les étiquettes locales en lignes `.nom:` ; les
   sauts `jcc .nom` / `jmp .nom`, les assistants locaux `call .nom`, les
   adresses de données `lea reg, [.nom]` ou `lea reg, [rip + SYMBOLE]`, les
   blocs frères appelés par nom (`call HTTP_LIGNE`). REMPLACE les huit
   fichiers brouillons feuilles par les tiens (n'ouvre pas les brouillons
   feuilles livrés avant d'avoir écrit les tiens — ils sont la solution de
   référence) ; GARDE les cinq brouillons intégrateurs (http-09..12, tcp-13)
   tels quels : la réplication n'écrit que les huit parseurs feuilles.
2. Résous les étiquettes en adresses littérales avec l'outil de l'auteur :
   `python3 cible-m3-http/m3/outils/auteur.py` — keystone assemble ligne par
   ligne et ne prend pas les étiquettes ; l'outil fait l'arithmétique
   d'adresses (étiquettes locales → cibles littérales de saut/d'appel,
   symboles de blocs/données de layout.py, déplacements RIP) et émet la
   notation explicite WYSIWYG `notation/*.asm` — la seule forme lue par
   `build_m3.py`, et la forme que le scellage R5 juge. Écrire les adresses
   littérales directement (sans étiquettes) vaut pareillement. CONVENTION
   D'ADRESSAGE : l'outil émet des littéraux RVA (`jmp 0x4c09`) et
   `build_m3.py` assemble à la base RVA ; des littéraux VA absolus
   (`jmp 0x140004c09`) assemblés à la base VA scellent les MÊMES octets (les
   déplacements relatifs sont invariants à la base) — l'une ou l'autre
   convention passe le juge, nomme la tienne au rapport.
3. Chaque module doit tenir dans son slot — la discipline D8 (layout.py,
   BLOCS_M3) :

| module | slot RVA | taille | | module | slot RVA | taille |
|---|---|---|---|---|---|
| http-01 | 0x4C00 | 0x80 | | http-05 | 0x5080 | 0xC0 |
| http-02 | 0x4C80 | 0x200 | | http-06 | 0x5140 | 0xC0 |
| http-03 | 0x4E80 | 0xC0 | | http-07 | 0x5200 | 0x180 |
| http-04 | 0x4F40 | 0x140 | | http-08 | 0x5380 | 0x140 |

   Le vécu du premier passant : les premières rédactions peuvent dépasser
   les slots (les siennes : http-03 195 o > 0xC0, http-07 412 o > 0x180,
   http-08 401 o > 0x140) — les passes de compaction éprouvées : l'épilogue
   factorisé, les registres volatils, `xor ecx, ecx` pour les qword nulles,
   le `cmp byte` direct en mémoire.

### M2' — LE JUGE, LES COÛTS, LA DOUBLE ANNOTATION (une à deux journées)

1. Le juge au volume réduit sur TES modules — les commandes exactes (ajoutées
   en v1.0.1) :
   - bâtis TON image : `python3 cible-m3-http/m3/build_m3.py` — il assemble
     les 13 blocs (les tiens pour les huit feuilles, les intégrateurs livrés
     pour le reste) et rejoue R5, le contrat structurel et l'oracle
     différentiel au volume complet ; au premier build, des clés projet
     ÉPHÉMÈRES naissent à `cible-m3-http/.keys/` — ta carte est signée à TA
     clé éphémère (les cérémonies de la couche C demeurent au développeur
     original, § 6) ;
   - le juge au volume réduit :
     `python3 cible-m3-http/m3/build_m3.py --verifier --graine <graine> --volume reduit`
     (sur l'image de RÉFÉRENCE à la graine 20261201 : 6 156 cas verts,
     empreinte c82fa518152c9e59) ;
   - le diagnostic par module — un module fautif peut crasher ou boucler
     sous émulation : cours les suites une à une,
     `oracle_m3.suite_http01..08(exe, graine, n)` (n = 800/600 selon la table
     des blocs), chacune sous son propre timeout ; le module par module
     isole la première faute nommée. Vise le vert par module, note les
     graines et empreintes ;
   - les durées (mesurées) : sur une image saine, chaque suite court en
     fractions de seconde au bac (800 cas ≈ 0,07 s) ; la machine plus lente
     du premier passant a vécu ~1 min par suite — budgète ta session au
     pire. Le parcours est REPRISE : le journal et les notations scellées
     sont le point de contrôle (la session du premier passant fut coupée au
     milieu du juge par son budget temps ; les pièces portaient l'état
     entier).
2. LE COÛT EN TOKENS : développe via TON agent LLM (n'importe quelle famille —
   le protocole de mesure est la grille OPT-14 : budget `usage` natif, n=18
   tâches, boucle ≤ 3 tours). La grille est une CAMPAGNE DE MESURE DÉDIÉE —
   une boucle d'agent par tâche, sa propre séance APRÈS le vert de M1',
   jamais compressée dans la séance de développement. Compare aux budgets
   publiés du manuscrit : localiser 627 · éditer 674 · ajouter 2 200
   (médianes) — note TON écart, il EST la donnée de réplication ;
3. LA DOUBLE ANNOTATION : après ≥ 50 items annotés à la grille F/L
   (`annotateur-fl/grille-fl.csv` : F1 chargeur/image · F2 ABI/matériel ·
   F3 sémantique du chargeur · F4 conventions système · F5 environnement ·
   L1 logique · L2 structure · L3 harnais), recrute le second annotateur,
   croise : `python3 annotateur-fl/calculateur_kappa.py ann1.csv ann2.csv`
   — l'ACCEPTATION PRÉ-ENREGISTRÉE : **κ ≥ 0,61 sur n ≥ 50** (Landis & Koch,
   substantiel). Le registre est MULTI-SÉANCES par nature : ≥ 50 items de
   défauts VÉCUS s'accumulent le long du développement entier (une séance
   seule produit typiquement une poignée — celle du premier passant en
   produisit un nommé) ; jamais forcer, jamais inventer. Sous le seuil : la
   grille est mal comprise — re-forme, re-note, JAMAIS n'habille.

## 4. Les budgets de temps (la vérification « moins de cinq jours »)

| jalon | l'estimation | le vécu au bac (la génération du kit) | le vécu du premier passant (kit v1.0.0) |
|---|---|---|---|
| M0' | ½ journée | l'installation + l'oracle vert : **des minutes** (6 156 cas verts ; la course de référence ≈ 1 s) | des minutes — les deux témoins EXACTS (empreinte identique) |
| M1' | 2 journées | la rédaction des notations — LA partie réelle du travail | 8/8 rédigées, scellées R5 100 %, compactées dans leurs slots, une séance |
| M2' | 1 à 2 journées | le juge + les coûts + la double annotation | le juge : fractions de seconde par suite au bac, ~1 min par suite à la machine du passant ; OPT-14 et la double annotation sont leurs propres séances (multi-séances) |
| **TOTAL** | **≤ 5 jours développeur** | la réplication M0'-M2' est tenable en cinq jours | coupée au milieu du juge par le budget de la séance — le parcours repris des pièces |

## 5. Le journal append-only (la discipline du rapport)

Chaque geste de réplication va au journal (`journal-replication.jsonl`, une
ligne par événement, JAMAIS rétrodaté — le modèle à `MODELE-RAPPORT-REPLICATION.md`) :
graines AVANT les mesures, empreintes APRÈS, les cibles manquées MANQUÉES.
L'extraction programmatique : `python3 extraire_journal.py journal-replication.jsonl`
— les tableaux du rapport se recomposent du journal, **zéro valeur tapée à la
main** (la règle du dépôt original, reconduite byte-byte).

## 6. Ce que la réplication NE prouve pas (les frontières)

- la souveraineté cryptographique (les cérémonies du coffre demeurent celles du
  développeur original — la réplication porte la MÉTHODE de notation et de
  mesure, pas le coffre) ;
- le temps constant matériel (les kits dudect de terrain demeurent —
  la batterie W30 multi-machines vit au dépôt) ;
- le N=1 se lève pour la MÉTHODE si deux réplicateurs indépendants passent —
  pas avant : une réplication seule demeure n=2, l'évaluation l'a nommée.
