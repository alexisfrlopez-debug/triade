# PLAN GELÉ — LA PIÈCE DE TERRAIN DE CH-10 EN KIT GUI 0 CLIC (v100)

> LE PONT DEUX COMMANDES : la pièce de terrain consignée au maître (C-20261209-ecarts-campagne-p4,
> geste 3 : « LA PIÈCE DE TERRAIN — l'observable à guetter : le plantage ou la corruption ») et
> SON PATRON DES TESTS WINDOWS (le 09/12 au soir : « pour les tests windows, fais des .exe GUI
> 0 clic » — l'atelier tests-windows-0clic-v100, le patron TRIADE-0CLIC-GUI.c reconduit). Le
> présent plan gèle LE LIVRABLE avant toute construction — le chantier CH-10 P4 (le mien, EN
> COURS S02) ; sa clôture demeure À LA COMMANDE DU MAÎTRE, le kit ne la devance pas : il
> PRÉPARE son geste, il ne le remplace pas.

## 1. L'OBJET (la pièce qui attend le maître)

L'ÉCRITURE À INDICE NÉGATIF — la découverte (1) du scénario étendu P4 : loupe-16 écrit l'octet
saisi à `fenêtre[curseur − vue]` (0x63b1 : `sub 0x218(%rbx),%rax` puis `mov %r15b,(fenêtre+idx)`)
SANS AUCUN CONTRÔLE DE VISIBILITÉ. Le curseur glissé hors vue rend l'indice NÉGATIF : au harnais
l'écriture tomba dans .text2 (lecture seule — le crash vécut) ; au VRAI TERRAIN elle tombe AVANT
le tampon : LA CORRUPTION DU TAS ADJACENT. La consigne au maître nommait la séquence manuelle :
ouvrir un fichier, End, l'ascenseur au-delà du curseur, saisir deux chiffres hex. Le présent kit
porte CETTE SÉQUENCE en .exe GUI 0 clic — la même loi que les trois kits v110.

## 2. LE PÉRIMÈTRE (une seule pièce de terrain, jamais plus)

- LE MOTEUR : `loupe.exe` du dépôt (`loupe/loupe.exe`, 127 488 o) — BYTE-BYTE au kit, JAMAIS
  touché (c'est LUI le sujet de la pièce : le contrôle manquant vit dans SES octets) ;
- LE TÉMOIN : `temoin-rejeu.bin` — la formule byte-byte du rejeu scellé (2 000 octets,
  `(i*7+3)%256` — rejeu_survivants_v140.py, la même pièce) ;
- LA SÉQUENCE K6F DU HARNAIS, message à message (scenario_etendu.py, la branche
  K6f-ecriture-fantome) : WM_SIZE (640×440) → WM_PAINT → WM_KEYDOWN VK_END →
  WM_VSCROLL SB_PAGEDOWN ×24 → WM_CHAR '4' → WM_CHAR 'd' → WM_PAINT → WM_CLOSE ×2 (le
  protocole MODIFIÉ : le premier WM_CLOSE refusé sur écritures non sauvegardées) ;
- LES VÉRIFICATIONS DE ROUTE DÉJÀ VÉCUES (consignées au journal d'annexe S02, 10/12 08:58) :
  le moteur dispatche WM_VSCROLL au désassemblage (`cmp $0x115` à 0x51cc et 0x5e00), l'écriture
  à indice négatif vit aux octets mêmes (0x63b1), la classe « LoupeHexa » gravée en UTF-16, la
  ligne de commande servie à WinMain (GetCommandLineW).

## 3. LE KIT (les pièces, la loi des kits v110 reconduite)

| Pièce | Rôle |
|---|---|
| `TERRAIN-P4-0CLIC.exe` | **LE PILOTE GUI 0 CLIC** — PE32+ GUI (zig cc 0.17.1, x86_64-windows-gnu, subsystem windows) : la fenêtre ouverte au double-clic, le journal EN DIRECT, la séquence partie SEULE ; fail-closed sur les pièces manquantes |
| `loupe.exe` | **LE MOTEUR** — byte-byte du dépôt (l'objet de la pièce, jamais touché) |
| `temoin-rejeu.bin` | **LE TÉMOIN** — byte-byte de la formule scellée (2 000 o) |
| `TERRAIN-P4-0CLIC.bat` | **LE REPLI ÉPROUVÉ** — lance loupe.exe sur le témoin et imprime la séquence manuelle (les mains du maître au clavier — le geste original de la consigne) |
| `LISEZMOI-TERRAIN-P4-0CLIC.txt` | **LE PAS-À-PAS** — double-clic, attendre, lire le verdict, déposer le retour |
| `MANIFESTE-KIT.txt` | **LE MANIFESTE** — les pièces, les tailles, les sha256 (fail-closed : le pilote éprouve l'existence, le manifeste porte les empreintes) |

## 4. LE PILOTE (les phases — l'observable NOMMÉ, jamais interprété)

1. **LE CONSTAT** : les pièces éprouvées AVANT tout geste (loupe.exe, temoin-rejeu.bin — le
   message NOMMÉ si manque) ; les sha256 de loupe.exe et du témoin consignés au journal (le
   binaire piloté fait foi, l'identité recoupable au retour).
2. **LE LANCEMENT** : `loupe.exe temoin-rejeu.bin` (CreateProcess, la ligne de commande du
   harnais) ; la fenêtre « LoupeHexa » guettée jusqu'à 10 s (EnumWindows au pid de l'enfant).
3. **LA GÉOMÉTRIE** : la fenêtre calée au client 640×440 (AdjustWindowRectEx, MoveWindow) —
   LA GÉOMÉTRIE DU HARNAIS (TAILLE_MSG : (440<<16)|640), la vue et le curseur y vivent les
   mêmes lignes.
4. **LA SÉQUENCE K6F** : End (WM_KEYDOWN VK_END) → la vue glisse au-delà du curseur
   (WM_VSCROLL SB_PAGEDOWN ×24, cadencée) → la saisie « 4 » « d » (WM_CHAR 0x34, 0x64) →
   WM_PAINT. Chaque message posté, chaque pause consignée.
5. **L'OBSERVATION** (2 s après la saisie) : la fenêtre vit-elle ? le process vécut-il ?
   LE CODE DE SORTIE lu (0xC0000005 et ses sœurs NOMMÉES) ; la réponse de la fenêtre
   (SendMessageTimeout WM_NULL — la fenêtre répond-elle encore ?).
6. **LA DOUBLE CLÔTURE** (le protocole MODIFIÉ) : WM_CLOSE, 2 s, observation ; WM_CLOSE
   encore, 5 s, observation finale — la fenêtre détruite propre ? le process mort ? le code ?
7. **LE VERDICT DU PILOTE** : trois états NOMMÉS — PLANTÉ (crash lu au code), FERMÉ PROPRE
   (exit 0 à la clôture), SURVIVANT (la fenêtre vit après la double clôture) ; JAMAIS
   interprété au-delà : la corruption silencieuse NE SE VOIT PAS dehors (l'écriture AVANT le
   tampon ne fault pas au tas Windows) — LE VERDICT DE TERRAIN APPARTIENT AU MAÎTRE, le kit
   CONSIGNE (la C43 : une divergence est un écart, jamais « aucune faille »).
8. **LE RETOUR** : le dossier `preuves-terrain-p4/` né au bord de l'exe (le journal intégral
   + le constat + le zip `preuves-terrain-p4.zip` assemblé par le pilote même) ; la fenêtre
   NOMME l'endroit ; le LISEZMOI porte le geste du retour (déposer le zip au /test du coffre).

## 5. LA LIMITATION NOMMÉE (le v100 reconduit)

PAS DE WINDOWS AU BAC : l'exe ne fut PAS exécuté ici — la logique est celle de la séquence du
harnais (les MÊMES messages, la MÊME géométrie), LE .BAT ET LES MAINS DU MAÎTRE DEMEURENT LE
REPLI. Le SMOKE du bac porte LE MÉCANISME SEUL : la compilation (PE32+ GUI au file), le
coeur portable (sha256 + l'assembler zip) ÉPROUVÉ AU BAC à la cible Linux (les mêmes sources),
les empreintes recoupées, la séQUENCE RELUE contre scenario_etendu.py, la garde secrets 0
détection, la C43 sur la prose.

## 6. LES GARDES

- loupe.exe et temoin-rejeu.bin BYTE-BYTE (les sha256 du manifeste recoupés au dépôt) ;
- AUCUN jeton, AUCUN secret au kit (la garde scan_secrets.py au commit) ;
- la prose à la C43 (jamais « prouvé », jamais « aucune faille » — le verdict du terrain au
  maître, l'écart nommé) ;
- la clôture de CH-10 N'EST PAS DEVANCÉE : le kit PRÉPARE le geste du maître (le RESTE (a) de
  la fiche), la clôture vit à SA COMMANDE.
