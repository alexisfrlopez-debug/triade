# LA TABLE DIFFÉRENTIELLE DE MODÈLE — P2, CH-08, LA VAGUE 37 « DÉBUSQUAGE »

> Née le 09/12/2026 (la session S03) au prompt P2 pré-enregistré à l'Entrée 574
> (PLAN-W37DEBUSQUAGE.md, gelé à EMPREINTES-PLANS-VAGUE37.txt). LA TABLE exigée :
> élément du profil (la spécification § 16) × ce que le harnais modélise × ce
> qu'il ne modélise pas × la sonde × la classe historique. Les quatre sondes
> émises vivent au présent atelier — CHACUNE FALSIFIÉE (la loi 8) :
> douze défauts historiques réintroduits sur copies de laboratoire, DOUZE
> ATTRAPÉS, les références scellées demeurées VERTES (rapport-falsifications.txt
> · rapport-falsifications-sondes.txt). L'arbre loupe scellé INTACT (le sceau-I
> 14 arbres vérifié avant et après ; loupe.exe 5fc07b78… inchangé).

## LA TABLE (les sept éléments du profil)

| Élément (§ 16) | Ce que le HARNAIS modélise | Ce qu'il NE modélise PAS (l'angle mort) | LA SONDE (P2) | La classe historique qui le vécut |
|---|---|---|---|---|
| **1. L'ISA et la largeur des types** (x86-64, usize 8, alignements, boutisme LE) | Unicorn émule l'ISA ENTIÈRE — encodages, sémantique, drapeaux ; la preuve R5 (round-trip) tient au build | la LECTURE SIGNÉE des codes API (eax lu sans signe : 0xfffffffe ≠ -2 lu faux) — la sémantique de COMPARAISON, pas l'ISA | *la frontière nommée* (l'axe T, pas X — la sonde du signe : le complément à émettre au P3) | **[EAX-SANS-SIGNE]** — run 7 (la pièce) : le rejet -2 lu 0xfffffffe |
| **2. L'ABI d'appel msx64** (RCX/RDX/R8/R9, zone d'accueil 32 o, volatils, alignement 16, AUCUNE zone rouge) | les shims lisent les arguments AUX EMPLACEMENTS DE L'ABI (la correction de la 207 : « les shims relisent LES MÊMES SLOTS QUE LE VRAI » — V7 falsifiée) | **l'alignement SSE au call** (le VRAI kernel32 movaps faute, Unicorn passe) · **la zone d'accueil** (l'appelé /homeparams écrit sur l'adresse de retour) · **la destruction des volatils au retour** (le shim ne pose que rax/rip/rsp) | **audit_msx64_v2** (les trois axes : ALIGNEMENT · ZONE-D'ACCUEIL · ARGUMENTS-PILE — la guérison des deux errata de la 218 exécutée, la concordance notation↔pièce rejouée aux 596 appels) + **sonde_volatils** (la règle dure syscall-garantie + l'inventaire des 41 expositions) | **le run 4 ENTIER** : loupe-10 .peindre pile ≡ 8 · loupe-11 cadre 0x38 · loupe-01/05/06 args 5+ au home space ; **D38** (X4, les dimensions dans les volatils) ; **D41** (X7, la zone d'accueil absente — le ret saute à 0x700) |
| **3. Le format d'exécutable et les protections** (PE32+, DYNAMICBASE, HIGH_ENTROPY_VA, NX, BASERELOC) | l'image mappée PLATE aux sections — le labo PARSE | **LE CHARGEUR même** : la table BASERELOC (l'ASLR refuse 0xc000007b), la marche OFT au pas DWORD (le chargeur réel), les séparateurs NULL entre plages FT, la résolution des slots (le slot hors marche reste NULL : call 0) · **DEP/NX** (mem_map mappe RWX — le bit execute n'est jamais exigé) · **l'enveloppe** (les tailles virtuelles déclarées, les trous de page) | **sonde_chargeur** (C1 BASERELOC · C2 la marche DWORD vs les appelés · C3 les séparateurs · C4 les slots résolus — les descripteurs lus AUX OCTETS, jamais le re-parse pefile) + **sonde_protections** (P1 W^X · P2 le fetch dans l'EXEC · P3 l'écriture dans le WRITE · P4 l'enveloppe) | **run 1** (Missing BASERELOC) · **run 2** (page hole 0x3000-0x4000 + BSS hors enveloppe) · **run 7** ([D54-QUATRIEME] les plages contiguës sans NULL) · **run 9** ([OFT-QWORD] — LA PREMIÈRE CAUSE de toutes les morts de la cascade) · **run 11** ([SONDE-EXE] le faux négatif : le chargeur de bibliothèque ne résout JAMAIS les imports d'un EXE) ; **D39** (X5, PAGE_READWRITE sans execute — le fetch suivant faute) |
| **4. L'interface système autorisée** (l'IAT kernel32/user32/gdi32) | les 34 feuilles déclarées en shims Python (D7/D35) : le FS virtuel aux témoins réels, les échecs paramétrables, le journal des gle, le COMPTEUR DU MORT | **l'ÉTAT de l'OS réel** : le verrou de partage (gle 32 — l'image vivante refusée à l'écriture), le PEB (l'hInstance lu hors GetModuleHandleW), la sémantique chargeur d'EXE vs de DLL | *la frontière nommée* (la sonde exige le scénario DIFFÉRENTIEL : le même scénario couru au harnais et au terrain — la boucle d'evidence P1 porte le schéma ; l'instrument générique est le geste P3+) | **run 5** (gle 32 : le scénario-chargeur tient loupe.exe en section vivante) · **run 6** ([HINSTANCE-PEB]) ; la moitié du **run 9** (la cascade mourut sur SON PROPRE nettoyage : LoadLibraryEx-é se libère avant de se supprimer) |
| **5. Le mécanisme de patch à chaud** (8 o alignés, E9 rel32 + 3 NOP, quiescence § 7.1.1) | — (le domaine loupe NE PATCH PAS à chaud : l'éditeur écrit AU DISQUE par WriteFile, jamais à l'image) | — (hors du domaine vécu : le chantier vit au M4/tls13 — la sonde y est le garde d'antan) | *hors domaine* (aucune sonde exigée — la classe n'y vécut jamais) | aucune aux douze runs |
| **6. Le moteur de notation et son round-trip** (keystone/capstone x86-64) | la DOUBLE PREUVE R7 (les extraits des scellés == les octets émulés ET les notations ré-assemblées == les extraits), la preuve 218 : 18/18 notations == la pièce OCTET POUR OCTET | (rien — l'outillage du build est complet ; l'angle mort fut guéri à la naissance) | la CONCORDANCE notation↔pièce — rejouée par l'audit v2 à CHAQUE passe (la preuve 218 devenue une sonde vivante) | aucune (le garde R5) |
| **7. La granularité des blocs, le padding, l'état des zones** (adresses stables R7, .data @0xE000+) | les héritages posés AUX ADRESSES SCELLÉES (poser_heritages), les quatre zones mappées (CADRE · JOURNAL · ÉCRAN · MÉTRIQUES), le BSS zéroé par mem_map | **l'ORDRE de l'orchestration** (l'initialiseur d'une zone retiré de l'hôte final : la lecture hérite du néant) · l'état initialisé PAR LE SYSTÈME (le PEB, les descripteurs hérités) | **sonde_etat** (le graphe des zones : E1 chaque lecture a son écrivain au domaine scellé — 39 lectures / 28 écritures au graphe, les lectures-modifications suivies) | **run 6** (la fausse erreur de sauvegarde + l'état hérité) ; **D42** (X8 : la section critique exigée par un bloc scellé mais initialisée par un orchestrateur RETIRÉ — le m2 d'antan) |

## LES SONDES ÉMISES (la batterie falsifiée)

| La sonde | La classe X couverte | Les axes | La falsification (copies de laboratoire) |
|---|---|---|---|
| `audit_msx64_v2.py` | X7 + la classe ABI du run 4 (+ X4 statique partiel) | ALIGNEMENT · ZONE-D'ACCUEIL · ARGUMENTS-PILE | F1 le garde de .peindre ôté · F2 le cadre 0x38 · F3 l'argument 5 au home space · F4 l'appel à l'allocation zéro — **4/4 ATTRAPÉS** |
| `sonde_chargeur.py` | **X1** (D35) | C1 BASERELOC · C2 la marche DWORD · C3 les séparateurs · C4 les slots résolus | FC1 la table vidée · FC2 l'étirement QWORD · FC3 le séparateur rempli · FC4 l'appel au slot mort 0x2400 — **4/4 ATTRAPÉS** |
| `sonde_protections.py` | **X5** (D39) + l'enveloppe du run 2 | P1 W^X · P2 le fetch EXEC · P3 l'écriture WRITE · P4 l'enveloppe | FP1 le bit EXEC sur .data · FP4 le lea hors enveloppe — **2/2 ATTRAPÉS** |
| `sonde_volatils.py` | **X4** (D38) — la règle dure + l'inventaire | la lecture d'un volatile DÉTRUIT PAR SPÉCIFICATION (syscall→r11/rcx) ; l'inventaire des 41 expositions à travers les feuilles bénignes | FX4 le syscall semé, r11 relu — **ATTRAPÉ** (+ rcx par propagation, la règle juste) |
| `sonde_etat.py` | **X8** (D42) | E1 chaque lecture de zone a son écrivain | FX8 les deux initialiseurs de CADRE+552 ôtés — **ATTRAPÉ** |

**LE BILAN DE LA BATTERIE : douze défauts historiques réintroduits sur copies de laboratoire (le binaire patché aux rustines keystone MÊME LONGUEUR — les adresses intactes — la notation mutée aux mêmes lignes, la concordance TENUE), DOUZE ATTRAPÉS, nommés, à l'adresse exacte ; les quatre références scellées demeurées VERTES (0 défaut) ; le sceau-I 14 arbres VERT avant et après ; loupe.exe et loupe/notation/ INTACTS au git.**

## LES ÉCARTS SANS SONDE — LA FRONTIÈRE DE RECHERCHE (nommée, jamais un oubli)

1. **X2 — LA LECTURE DE STRUCTURE** (D36 : « RECT.top lu comme largeur :
   spécification juste, octets faux — bloc jamais exécuté, shim témoin muet »).
   La sonde exigée : la confrontation des OCTETS INITIAUX de .data (l'image
   d'initialisation que pose le build) aux CHAMPS DÉCLARÉS du layout (le type
   et la taille de chaque champ — la sentinelle à +8 contre la TAILLE à +8 :
   le défaut du run 3 lu comme un écart de TYPE). La pièce manquante : les
   images d'initialisation vivent au BUILD (build_loupe.py), pas à la pièce —
   la sonde se bâtit au geste P3 (l'entrée arbitraire : le lifter livre le
   .data initial de TOUT binaire). **La classe du run 3 ([CADRE-NÉ]) demeure
   donc couverte par le seul rejeu P1 — la sonde générative est la frontière.**
2. **X3 — LE CANAL DE VÉRITÉ** (D37 : « le jumeau silencieux : le journal
   fichier vivait, l'écran restait vide — le défaut vivait dans la
   spécification elle-même »). Au domaine loupe, les oracles différentiels du
   harnais contrôlent DÉJÀ les deux canaux (l'écran attendu octet par octet +
   le journal — les V2/V3/V4 des harnais rendu/édition) ; le défaut historique
   vécut à l'ère m2 où la spécification n'exigeait PAS le canal écran. La
   sonde GÉNÉRATIVE (une cible arbitraire) exige que le CONTRAT D'ENTRÉE du
   noyau P1 déclare les DEUX canaux au schéma de témoin — la règle est portée
   par le manifeste-noyau ; l'INSTRUMENT qui l'exige mécaniquement à toute
   cible est la frontière (le geste P3 : l'adaptateur l'apporte).
3. **X6 — L'ÉCART ÉMULATION/TERRAIN LATENT** (D40 : « défaut latent qu'aucune
   exécution n'avait déclenché : l'audit exhaustif était vert »). La
   composition seule l'atteint : la boucle d'evidence P1 (le hash de trace aux
   frontières) couvre les chemins EXERCÉS ; la carte des chemins non exercés
   (P4 — les survivants de mutation) nomme les autres. **La sonde X6
   complète = P1 + P4 : elle ne peut précéder P4 — la dépendance est
   structurelle, nommée au plan.**
4. **Les limites nommées des sondes émises** : l'écriture dynamique
   `[rsp + r13 + N]` (une occurrence au domaine — l'audit v2 la déclare) ;
   les tampons indirects de sonde_etat (les écritures via pointeur composé —
   ReadFile remplissant l'écran par rdi — suivies au site d'appel, la
   composition au fil des registres demeure hors graphe) ; l'analyse linéaire
   des fusions de voies chez sonde_volatils (la voie linéaire seule est lue —
   l'inventaire est un minorant honnête) ; l'ordre d'orchestration de
   sonde_etat (l'EXISTENCE de l'écrivain est prouvée, l'ordre vit au
   scénario — le harnais le contrôle).

## LA GÉNÉRATIVITÉ (ce que la table change)

La taxonomie X1–X8 cesse d'être descriptive : **chaque ligne de la table porte
désormais sa SONDE et sa FALSIFICATION** — le défaut historique réintroduit
est ATTRAPÉ avant le terrain. La sonde couvre une classe NOMMÉE, jamais
l'espace des classes (la limite du plan) : X9 se nommera à sa décision. Les
écarts sans sonde (X2, X3, X6) sont nommés ci-dessus avec leur pièce
manquante — la frontière de recherche, pas un oubli.
