# LISEZMOI — L'ATELIER W37P2SONDES (P2, la vague 37 « Débusquage », le chantier CH-08)

> Né le 09/12/2026 (la session S03) au prompt P2 pré-enregistré à l'Entrée 574
> (PLAN-W37DEBUSQUAGE.md, gelé à EMPREINTES-PLANS-VAGUE37.txt) — la taxonomie
> X1–X8 rendue GÉNÉRATIVE : la table différentielle, les sondes, la batterie
> falsifiée. Le protocole : ../PROTOCOLE-SESSIONS-Z.md ; la fiche :
> ../CHANTIERS/CH-08.md ; le socle : ../atelier-w37p1noyau/ (S02, la D285).

## LES PIÈCES

| Pièce | Rôle |
|---|---|
| `table-differentielle.md` | **LA TABLE** — les sept éléments du profil × le modélisé × l'angle mort × la sonde × la classe historique ; les écarts sans sonde (la frontière) ; la générativité |
| `audit_msx64_v2.py` | **LA SONDE D'ABI msx64 GUÉRIE** — les deux errata de l'auditeur dev.5 (l'Entrée 218 les consigna guéris, jamais portés au dépôt) exécutés ici : les appels internes suivis (le sous-programme entré à rsp-8, sa voie jusqu'à son ret), les sauts suivis, rbp suivi, les entrées multiples (le callback lea-pris — la WndProc), ExitProcess sans retour ; la CONCORDANCE notation↔pièce rejouée (la preuve 218 devenue sonde vivante) ; les feuilles IAT résolues au LAYOUT dev.8 (l'IAT @0x3100 en quatre plages — l'auditeur 207 visait les plages d'antan @0x2400) ; les trois axes : ALIGNEMENT · ZONE-D'ACCUEIL (X7 : dur à zéro, nommé sous 0x28) · ARGUMENTS PILE |
| `sonde_chargeur.py` | **LA SONDE X1** — le chargeur lu aux octets : C1 BASERELOC si DYNAMICBASE · C2 la marche DWORD de l'OFT contre les feuilles appelées · C3 les séparateurs NULL entre plages FT · C4 chaque slot appelé dans une plage RÉSOLUE. Les descripteurs lus BRUTS (le re-parse pefile se tait quand un séparateur est rempli — la sonde doit voir ce que le CHARGEUR voit) |
| `sonde_protections.py` | **LA SONDE X5** — P1 W^X (le DEP permanent) · P2 le fetch dans l'EXEC · P3 l'écriture dans le WRITE · P4 l'enveloppe (les tailles virtuelles déclarées, les trous de page — le BSS hors enveloppe du run 2) |
| `sonde_volatils.py` | **LA SONDE X4** — la règle DURE (la lecture d'un volatile DÉTRUIT PAR SPÉCIFICATION : la famille syscall écrit r11=RFLAGS et rcx PAR L'ABI) + L'INVENTAIRE du périmètre (les 41 lectures à travers les feuilles bénignes — la survie dépend de la feuille, le terrain le prouva : la pièce scellée lit r11 à travers SetScrollInfo et vit) |
| `sonde_etat.py` | **LA SONDE X8** — le graphe des quatre zones du domaine (CADRE 0xE000 · JOURNAL 0xE4A0 · ÉCRAN 0xF4C0 · MÉTRIQUES 0xFDF0 — loupe/layout.py la source déclarée) : E1 chaque lecture a son écrivain au domaine scellé (les lectures-modifications suivies, le memset au site d'appel) |
| `collecte_slots.py` | **LE COLLECTEUR** — les 31 slots IAT appelés par les dix-huit blocs (l'entrée C4 de la sonde chargeur) |
| `falsifications.py` | **LA BATTERIE ABI** — F1 le garde de .peindre ôté (pile ≡ 8, le run 4) · F2 le cadre 0x38 (le second défaut du run 4) · F3 l'argument 5 au home space (loupe-01 R4) · F4 l'appel à l'allocation zéro (X7, D41) — 4/4 ATTRAPÉS, la référence VERTE |
| `falsifications_sondes.py` | **LA BATTERIE DES SONDES** — FC1-FC4 (le chargeur) · FP1/F4 (les protections) · FX4 (les volatils) · FX8 (l'état) — 8/8 ATTRAPÉS, les quatre références VERTES |
| `labo/` | **LES COPIES DE LABORATOIRE** — les binaires patchés (rustines keystone MÊME LONGUEUR, les adresses intactes) et les notations mutées aux mêmes lignes ; l'originel scellé INTACT |
| `rapport-audit-v2.json` | les constats machine de l'audit v2 (596 appels, 0 défaut, 1 note de périmètre) |
| `slots-appels.json` + `-detail.json` | les slots IAT appelés (le collecteur) |
| `rapport-falsifications.txt` | le rapport ABI (4/4) |
| `rapport-falsifications-sondes.txt` | le rapport des sondes (8/8) |

## LA MÉTHODE (les LOIS COMMUNES tenues)

1. **Zéro valeur retapée** : les sondes lisent LA PIÈCE SCELLÉE (lecture
   seule) et le LAYOUT DÉCLARÉ (loupe/layout.py, importé — jamais recopié) ;
   la concordance notation↔pièce est VÉRIFIÉE (la preuve 218 rejouée) avant
   toute simulation.
2. **La falsification sur copie, jamais l'artefact** : douze défauts
   historiques réintroduits aux octets de copies de laboratoire — le sceau-I
   14 arbres VERT avant et après, loupe.exe 5fc07b78… inchangé au git.
3. **Le périmètre nommé** (C43) : la zone d'accueil DURE à zéro et NOMMÉE
   sous 0x28 (la feuille ne déverse pas toujours) ; l'inventaire X4 N'EST PAS
   un défaut (la survie dépend de la feuille) ; les limites des sondes sont
   dans la table (§ les écarts sans sonde).
4. **Un défaut réintroduit et non attrapé est un échec nommé** — il n'y en
   eut AUCUN : douze réintroductions, douze attractions.

## LA DÉCOUVERTE PORTEUSE (consignée à la fiche et au journal)

L'auditeur msx64 au dépôt (loupe/audit_msx64.py) demeure à la version de
l'Entrée 207 — **les deux errata guéris à l'Entrée 218 ne furent jamais
commis** (le commit 66fa17ce le consigne dans son message, le fichier fut
laissé tel quel). La version v2 du présent atelier exécute la guérison
consignée ; les 13 constats de la version 207 sur la notation scellée étaient
les faux positifs des errata (la retombée WinMain→WndProc à travers le NOP de
padding, l'IAT d'antan @0x2400). L'arbre loupe scellé INTACT — la guérison
vit à l'atelier, la correction à la source (loupe/audit_msx64.py) serait un
geste de scellé : À LA COMMANDE DU MAÎTRE (la leçon de D285 : jamais en
silence).

## LA SUITE (le prochain geste)

P3 (CH-09, le lifter) est LIBRE et parallélisable ; P4/P5/P6 attendent P3 au
plan. Les écarts sans sonde (X2, X3, X6) vivent à la table — X6 attend P4
(la composition structurelle), X2/X3 se portent au geste P3 (l'adaptateur
livre le .data initial et les deux canaux du témoin).
