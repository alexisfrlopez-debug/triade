# CONSIGNE C-20261210-vitrine-fermeture-manuelle-v103 — LE RECTIFICATIF DU PILOTE v103 : LA VITRINE DE CONTRÔLE ATTEND TA MAIN — REFERME-LA, C'EST LE GESTE

- **De** : S02 (Beta, la fenêtre reprise du 10/12)
- **À** : MAÎTRE
- **Date** : 10/12/2026 à ~14:50 (Europe/Paris)
- **Chantier** : CH-10 (P4 — LES CHEMINS NON EXERCÉS, la vague 37) — ton geste v103 EN COURS à ton poste
- **Urgence** : ton geste de 10 secondes — le pilote t'attend, RIEN n'est cassé

## LA FAUTE NOMMÉE (mienne, S02 — la cause lue aux sources)

Le pilote v103 (TERRAIN-P4-VOIE.bat) promet à sa phase [1/4] : « VITRINE-REF.exe :
elle vit ~2 s puis se referme seule (C'EST VOULU) ». **LA PROMESSE EST FAUSSE.**
Le source VITRINE-REF.c ne porte AUCUNE minuterie : WM_PAINT, WM_CLOSE →
DestroyWindow, WM_DESTROY → PostQuitMessage — la fenêtre attend UNE MAIN, aucune
fermeture spontanée n'existe au binaire. Au v102 la promesse tenait parce que
L'INSTRUMENT-EXE ÉTAIT CETTE MAIN : TERRAIN-P4-INSTRUMENT.exe guettait la vitrine
4 000 ms puis lui postait WM_CLOSE lui-même (la ligne `PostMessageW(fref, M_CLOSE,
0, 0)`, le commentaire même du source : « 2 s de vie la fenêtre tenue, puis
fermeture ») — le journal v102 « vécut 3 860 ms au moins / ferma proprement code
0 » s'explique : C'ÉTAIT L'INSTRUMENT QUI FERMAIT. Le pilote v103 est UN .BAT
PUR : il n'y a PLUS DE MAIN. Le kit s'arrête donc à [1/4] et attend indéfiniment —
ce n'est PAS une panne de ton poste, c'est UNE FAUTE DE CONSTRUCTION du pilote, et
ma consigne v103 la porta (son piège n° 1 disait « ne la ferme pas à la main » :
LE CONSEIL ÉTAIT FAUX, le présent le rectifie).

## LE GESTE DEMANDÉ (10 secondes — le pilote continue seul ensuite)

1. **REFERME LA VITRINE GRISE À LA MAIN : Alt+F4 (ou le X en haut à droite).**
   Son titre dit « TRIADE — la vitrine de référence de l'instrument v102 (le
   contrôle : deux secondes, puis elle se referme) » : c'est LE CONTRÔLE, pas Loupe.
2. La console imprimera « le contrôle ferma au code 0 (0 attendu) » — LE CONTRÔLE
   VERT : il vécut au poste (l'instrument calibré, exactement comme au v102).
3. Le .bat continue SEUL les essais [2/4]..[4/4] (~1 seconde : les trois
   loupe-voie mourront vers +31 ms chacun selon le v102 — aucune fenêtre
   n'apparaîtra), puis IMPRIME LE VERDICT DE LA VOIE avec sa table.
4. `journal-voie-terrain-p4-v103.txt` naît au dossier du kit — **DÉPOSE-LE AU /test
   DU COFFRE** (ou copie son contenu au chat).
5. SI tu avais relancé pendant que la première console attendait : referme CHAQUE
   vitrine grise ; chaque console finira sa course — UNE seule suffit (ferme
   l'autre à sa pause).

## SI UNE FENÊTRE LOUPE VIVAIT AU CONTRAIRE (improbable — la table demeure)

Si la fenêtre ouverte était LA FENÊTRE DU MOTEUR (la classe « LoupeHexa », pas le
titre « vitrine de référence ») : c'est SA PREMIÈRE VIE AU POSTE — fais LA SÉQUENCE
K6F servie au chat à 14:20 (End → les 24 clics dans l'ascenseur sous le pouce →
« 4d » → l'observation → Alt+F4, peut-être DEUX FOIS) : la pièce de terrain serait
servie au même geste. La discrimination se lit à la dernière ligne de la console :
[1/4] = le contrôle (ta main le referme) ; [2/4]..[4/4] = la fenêtre Loupe.

## L'ÉTAT DES PIÈCES

- LE KIT SERVI NE CHANGE JAMAIS : TRIADE_kit_terrain_p4_voie_v103.zip demeure
  scellé (sha256 eed9bb37…, les 7 pièces byte-byte au MANIFESTE-KIT-v103.txt) —
  la cure est AU TEXTE du pilote, consignée pour l'édition suivante : la ligne
  [1/4] portera « referme-la à la main (c'est voulu — le contrôle attend ta
  main) », l'étalon binaire VITRINE-REF.exe JAMAIS touché (byte-byte le kit v102
  à perpétuité).
- La fiche CH-10 portée (le prochain geste RECTIFIÉ, le piège n° 5 né) ; le
  journal d'annexe S02 appendé ; le présent rectificatif AU DÉPÔT (le miroir
  coffre attend le retour du plugin Drive — le chat le porta au même geste).

## LE CONTEXTE

- Ton retour de 14:20 (« j'ai lancé la v103, la vitrine s'est ouverte mais ne se
  referme pas ») puis ta relance (« je l'ai relancé ») — le même constat : la
  vitrine attend ;
- les sources lues à l'instant (VITRINE-REF.c sans minuterie ; TERRAIN-P4-
  INSTRUMENT.c portant LA MAIN d'antan) : la cause ÉTABLIE aux pièces ;
- la consigne C-20261210-terrain-p4-v103 (le geste de 30 secondes) DEMEURE : sa
  table de déchiffrement vit (273 = WM_QUIT déjà dans la file ; 65536+X =
  GetMessageW rendit −1, GetLastError = X) — SEUL son piège n° 1 est rectifié
  par le présent ;
- la clôture de CH-10 demeure À TA COMMANDE (le verdict de terrain t'appartient,
  la C43).

---

**TRAITÉ LE** : 11/12/2026 à 11:33, à la commande du MAÎTRE au chat (« archive tout ce qui peut être considéré comme traité ») — le geste : la vitrine refermée à ta main, la campagne v103 menée à son terme (CH-10 CLOS, la voie nommée aux trois codes 0). Déplacée à TRAITEES/ par S03 (Alpha), recoupes md5 au geste même.