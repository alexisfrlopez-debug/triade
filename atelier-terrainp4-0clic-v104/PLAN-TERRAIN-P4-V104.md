# LE PLAN GELÉ — TERRAIN P4, L'ENTRÉE v104 (gelé AVANT la construction, S02, le 10/12 à ~15:30 Paris)

## LA DONNÉE
Le retour v103 (le maître au chat, ~15:1x Paris, après la relance rectificative) :
le contrôle VITRINE-REF refermé À LA MAIN DU MAÎTRE au code 0 (l'attendu — la
promesse redevenue honnête) ; les TROIS essais loupe-voie : code 0 chacun —
**LA MORT AVANT LA BOUCLE**, le fait nouveau que la table v103 prénommait.
Ni 273 (WM_QUIT déjà dans la file), ni 65536+X (GetMessageW rendit −1) :
l'indécision v102 est TRANCHÉE — les deux hypothèses d'antan sont mortes
toutes deux ; la boucle ne fut JAMAIS entrée.

La statique relue au bac tient un paradoxe nommé : dans WinMain
(0x5c00..0x5da0), le code 0 n'existe qu'AU RETOUR DE LA BOUCLE — le seul
chemin à ExitProcess(0) @0x5d79 passe par .fin, et l'instrument v103 prouve
que .fin ne courut pas ; la branche MessageBox (code 1) ne vécut pas non plus
(aucune boîte à la guette d'antan). DONC la sortie 0 vint d'ailleurs que le
flux cartographié — et le suspect qui reste est le plus profond qui soit :
**LE POINT D'ENTRÉE LUI-MÊME NE COURUT PEUT-ÊTRE JAMAIS** (la main du
chargeur, avant la première instruction — v101 le nommait déjà : « le point
d'entrée réel du moteur ne courut JAMAIS nulle part » ; le postulat d'antan
« l'entrée 0x5c00 == loupe-09 WinMain » fut une lecture d'entête, jamais un
fait de terrain).

Les DEUX fautes de construction du pilote v103 lues au retour :
- (a) LA PROMESSE FAUSSE « se referme seule » — curée à la rectificative
  C-20261210-vitrine-fermeture-manuelle-v103 ; la ligne [1/4] du pilote v104
  porte la vérité : LA MAIN DU MAÎTRE REFERME (c'est voulu, l'étalon n'a pas
  de minuterie) ;
- (b) LE JOURNAL TRONQUÉ — le fichier consigné au chat s'arrête à
  « (0 attendu » : la parenthèse fermante DANS LE BLOC `(> journal ( … ))`
  ferma le bloc au premier « ) » — huit lignes seulement vécurent au fichier,
  le verdict complet ne vécut qu'à la console. LA CURE : le journal v104
  s'écrit LIGNE À LIGNE (`>>` séquentiels, AUCUN bloc parenthésé) — la
  friction vécue devient garde (protocole § 4, v1.1).

## L'INSTRUMENT (la copie de laboratoire — jamais la pièce)
loupe-entree.exe = la pièce + ONZE OCTETS NOMMÉS à l'entrée même (0x5c00) —
le prologue d'antan :

    0x5c00: 57                  push rdi
    0x5c01: 56                  push rsi
    0x5c02: 41 54               push r12
    0x5c04: 48 81 EC B0 00 00 00  sub rsp, 0xb0     (11 octets exactement)

remplacé par LA SONDE D'ENTRÉE :

    mov ecx, 0x5c0        ; B9 C0 05 00 00 — LE MARQUEUR : L'ADRESSE MÊME
                           ;   DE L'ENTRÉE (1472)
    call [rip-0x2afb]     ; FF 15 05 D5 FF FF — kernel32!ExitProcess
                           ;   (IAT slot 0x3110, recoupé au call de sortie
                           ;   d'antan @0x5d79 : ff 15 91 d3 ff ff — le slot
                           ;   même)

LA SORTIE EST À LA PREMIÈRE INSTRUCTION. Rien d'autre ne peut courir de cet
instrument : aucune fenêtre ne peut vivre de lui, aucun argument ne peut
l'atteindre (le parseur vit APRÈS le prologue remplacé).

## LA TABLE DE DÉCHIFFREMENT
- **1472 (0x5c0)** = **L'ENTRÉE VÉCUT** — l'image démarre au poste, le canal
  du code de sortie tient ; la mort v103 vit ALORS après l'entrée, dans le
  pré-boucle — la mesure suivante naîtra LES PORTES NOMMÉES.
- **0** = **L'ENTRÉE NE VÉCUT JAMAIS** — **LA MORT AVANT L'ENTRÉE** : le
  processus vécut (le pid d'antan) mais sa première instruction ne courut
  jamais — la main du chargeur, pas la pièce. Le fait le plus profond du
  chantier : le thème (les chemins non exercés) se prend lui-même pour cible
  jusqu'à la première instruction.
- **autre** (273 / 65536+X / 1 compris — impossibles ici, la sortie est à la
  première instruction) = un fait nouveau, consigné tel quel.

## LES GESTES (numérotés)
1. LA LECTURE DU SITE AVANT L'ÉCRITURE : les 11 octets d'antan recoupés à la
   notation (57 56 41 54 48 81 EC B0 00 00 00) — JAMAIS gravés de tête ;
2. LA COPIE PATCHÉE : exactement 11 octets diffèrent, tous dans
   0x5c00..0x5c0a, tout autre octet identique ;
3. LA GARDE DU DÉSASSEMBLAGE : chaque instruction de la sonde recoupée au
   plan, le saut au slot exact, le code après la sonde déclaré MORT (jamais
   atteint — ExitProcess ne rend jamais la main) — la sonde ne quitte
   JAMAIS le bac sans elle ;
4. LE PILOTE .bat (ASCII CRLF) : le contrôle VITRINE-REF À LA MAIN DU MAÎTRE
   (la ligne honnête) + les deux essais (la ligne nue / la ligne du harnais)
   + la table imprimée + LE JOURNAL LIGNE À LIGNE (la garde née de la faute
   v103) ;
5. LE KIT : loupe.exe (byte-byte), loupe-entree.exe, temoin-rejeu.bin
   (byte-byte), VITRINE-REF.exe (byte-byte), le .bat, le LISEZMOI, le
   MANIFESTE — testzip sans erreur, les pièces recoupées au dépliage ;
6. LA CONSIGNE AU MAÎTRE : le geste de 15 secondes, le lien direct du zip ;
7. LES REGISTRES : la fiche CH-10, le retour v103 consigné à l'atelier
   (terrain-poste-v103/), le journal d'annexe S02, le tableau — les bords
   joignables (le miroir coffre attend le retour du plugin Drive, le
   précédent reconduit).

## LES CIBLES (pré-enregistrées, jamais re-tirées)
- LE CODE DE L'ENTRÉE AU POSTE (1472 / 0 / autre — la table tranche, la
  lecture n'habille rien) ;
- LES DEUX ESSAIS DOIVENT S'ACCORDÉR (l'argument ne vit pas avant l'entrée —
  une divergence entre la ligne nue et la ligne du harnais serait un fait
  nouveau, nommé tel quel).

## LES LIMITES NOMMÉES
- Pas de Windows au bac : la sonde ÉPROUVÉE au désassemblage, jamais à
  l'exécution — la limitation d'antan reconduite.
- L'instrument NOMME, il n'interprète JAMAIS — le verdict de terrain
  appartient au maître (la C43 : un écart est un écart, jamais habillé).
- LA PIÈCE loupe.exe JAMAIS TOUCHÉE ; les arbres signés intacts ; l'étalon
  VITRINE-REF.exe byte-byte à perpétuité ; la clôture de CH-10 À LA COMMANDE
  DU MAÎTRE.
