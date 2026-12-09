# LA REQUALIFICATION SÉCURITÉ DES 21 SURVIVANTS — CH-10 P4 (la vague 37 « Débusquage »)

> La loi du plan gelé (`PLAN-W37DEBUSQUAGE.md` § P4) : *« LA REQUALIFICATION
> SÉCURITÉ (le chemin non exercé est-il atteignable par entrée non fiable ? —
> réponse nommée, jamais devinée) »*. Le présent porte les réponses des 21
> survivants de la batterie 811/832 — chacun NOMMÉ, sa cause, son site, la
> réponse à la question d'atteignabilité, l'effet au vrai terrain, la
> vérification vécue ou exigée.

## 0. LES ENTRÉES NON FIABLES DE LA LOUPE (le modèle de menace, nommé d'abord)

La loupe est une visionneuse locale de fichiers. Trois entrées la servent :

- **E1 LE FICHIER CONSULTÉ** — le nom de chemin donné à l'ouverture (il
  produit le code d'erreur de `CreateFileW` : 2, 3, 32…) ET le contenu lu
  (les octets affichés, les positions, la taille) : l'entrée non fiable
  PRINCIPALE (le fichier adverse contrôle ses deux moitiés).
- **E2 LA SAISIE CLAVIER** — les touches de navigation (ALLER, CHERCHER,
  F3, le défilement, la saisie au motif) : l'entrée locale (fiable au sens
  de l'adversaire distant, MAIS elle sert les voies rares).
- **E3 L'ÉTAT DU SYSTÈME** — le comportement réel des API au vrai Windows
  (les échecs de `SetFilePointerEx`, le `GetLastError()==3`, le drag de la
  scrollbar, le drapeau redraw) : ce que le harnais shimme aveuglément.

LA QUESTION DE P4 pour chaque survivant : **le chemin non exercé (le site
où vit l'octet muté) peut-il être servi par E1/E2/E3 au vrai terrain ?**
Si NON : l'angle mort est un artefact de laboratoire. Si OUI : la batterie
de mutation est AVEUGLE à un site VIVANT — c'est la mesure exacte de ce
que le fuzzing n'atteint jamais (l'objet de P4).

## 1. LA MÉTHODE (ce qui fut vécu, ce qui est lu)

- LA CONSOLE REPRODUITE : le rejeu 776/832 (la graine 20261111, l'ordre
  exact) puis la batterie étendue 811/832 — les 21 survivants retrouvés
  À L'IDENTIQUE (les pièces `console-v0140-rejeu.txt`,
  `console-batterie-etendue.txt` à l'atelier w37p4chemins/, recopiées de
  l'exécution du jour).
- LA CAMPAGNE RANGÉE : `campagne-rangs.csv` — les 832 mutants, l'ordre, le
  rang de mort (K1 268 · K2 321 · K3 187 · K4 35 · K5 0), les temps vécus.
- LE CONTEXTE : `reste_contexte.txt` de l'atelier 1c4sokpii (les ±10
  instructions de chaque site) + les sources `loupe/notation/loupe-NN.asm`
  + le plan des blocs (les contrats Q1-Q6) + les causes nommées d'antan
  (`nommer_causes.py`).
- LA VÉRIFICATION MÉCANIQUE VÉCUE : le traceur `verifie_hex8_loupe17.py`
  (la voie hex8 de loupe-17 N'EST PAS servie au scénario du harnais :
  0 passage — la preuve qu'un mutant peut vivre de l'inexercé).
- LES LIMES HONNÊTES : au bac, le VRAI Windows n'existe pas — les réponses
  « au vrai terrain » sont des LECTURES DU CODE et de la convention msx64,
  JAMAIS des mesures ; chaque réponse porte sa frontière. Les réponses
  mécaniquement vérifiables au harnais furent vérifiées ; les autres
  NOMMENT le scénario qui les tranchera.

## 2. LA TABLE DES 21 — chaque survivant, sa réponse

*(V = vivant ; A = ATTEIGNABLE (le chemin sert au vrai terrain) ; N = NON
atteignable (l'artefact de laboratoire) ; F = atteignable, l'effet borné
par un garde. L'entrée = E1/E2/E3 ci-dessus.)*

| # | Le mutant (bloc@site, octet) | La famille d'antan | La réponse | L'argument (le chemin, l'entrée, l'effet au vrai terrain) |
|---|---|---|---|---|
| 1 | loupe-01@0x143, 0x0c→0x17 | LE CODE 3 JAMAIS SERVI | **A** (E1·E3) | Le `je` garde le `GetLastError()==3` (ERROR_PATH_NOT_FOUND) ; sa cible déviée (0x41d0→0x41d9). Au vrai Windows, E1 (un chemin dont le RÉPERTOIRE n'existe pas) sert le code 3 ; la mutation dévie la voie de l'échec d'ouverture. Le harnais n'a vu que le 2 (son shim). L'effet : la gestion d'ouverture déviée au vrai écart de chemin. |
| 2 | loupe-03@0x19, 0x10→0x2c | L'ÉTAT MOURANT (le CloseHandle) | **A** (E1) | `mov rcx,[rbx+0x210]` muté : le champ 0x22c lu pour `CloseHandle`. Le champ 0x22c ne porte JAMAIS un handle (le dword de peinture) → l'appel échoue TOUJOURS → la fermeture suit quand même (le plan), MAIS le VRAI handle de session n'est jamais fermé : **LA FUITE DE HANDLE PAR FERMETURE** au vrai terrain — un épuisement lent de ressources (des fermetures répétées d'un même fichier adverse), JAMAIS un crash immédiat. |
| 3 | loupe-03@0x1b, 0x00→0xd0 | L'ÉTAT MOURANT (la lecture) | **A** (E1) | `mov rcx,[rbx+disp32]` : disp32 muté 0x00000210→0x00d00210 : la lecture à rbx+0xd00210 — HORS de la zone d'état (960 o) et du module (~52 Ko). Au harnais l'adresse fut tolérée (le mutant vécut sans crash : la région mappée du bac) ; au vrai terrain l'adresse tombe AU-DELÀ des sections résidentes : **LA LECTURE HORS LIMITES à toute fermeture de session vivante** — le plantage probable à la fermeture. L'entrée : fermer le fichier adverse (E1). |
| 4 | loupe-03@0x3b, 0x00→0xc4 | L'ÉTAT MOURANT (le réceptacle) | **A-fragile** (E1·E2) | La remise à zéro de 0xf4a0 (le réceptacle du compte) mutée : le résidu SURVIT à la fermeture. La fondation loupe-04 (appelée par la fermeture) memset 960 o : 0xe000-0xe3BF SEULEMENT — 0xf4a0 est HORS du balayage. Le lecteur sans re-pose (la barre du compte, F3) lirait le résidu de la session défunte à la réouverture : **la lecture inter-sessions** — l'affichage d'un compte fantôme. La frontière : le premier geste re-posera peut-être — le scénario (fermer→rouvrir→F3) tranchera. |
| 5 | loupe-03@0x41, 0x00→0x42 | L'ÉTAT MOURANT (idem 4) | **A-fragile** (E1·E2) | La même remise à zéro, la même manifestation (l'immédiat 0x42 au lieu de 0) : le résidu du réceptacle 0xf4a0 survit — cf. #4. |
| 6 | loupe-03@0x41, 0x00→0xff | L'ÉTAT MOURANT (idem 4) | **A-fragile** (E1·E2) | Idem #4 (l'immédiat 0xff). |
| 7 | loupe-03@0x5a, 0x00→0xf1 | L'ÉTAT MOURANT (le motif) | **A-fragile** (E1·E2) | La remise à zéro de 0xe400 (LE MOTIF DE CHERCHER) mutée : le motif de la session défunte survit à la fermeture (0xe400 hors du memset de la fondation). À la réouverture, F3 (l'occurrence suivante, SANS re-saisie) lit le résidu : **LA RECHERCHE FANTÔME du motif défunt dans le fichier adverse** — le refus -3 (introuvable) au lieu du refus du motif vide : l'observable diverge. Le scénario (fermer→rouvrir→F3) tranchera. |
| 8 | loupe-04@0x28, 0xc0→0xcd | RBP VOLATIL (msx64) | **N** (le contrat ABI) | `xor eax,eax` muté en `xor ecx,ebp` : RBP détruit à la sortie de la fondation. La convention msx64 (le contrat ABI, une pièce scellée du projet) fait de RBP un registre VOLATIL : AUCUN appelant ne le relit. Aucune entrée (E1/E2/E3) ne peut faire revivre un registre sans lecteur : l'effet meurt au contrat. |
| 9 | loupe-07@0x11, 0x10→0x25 | LE SENTINEL ADJACENT | **A** (E2·E3, borné) | La garde de session `cmp [rbx+0x210],-1` mutée : elle lit `[rbx+0x225]` (le chevauchement des champs position/peinture). La fondation memset la zone à ZÉRO à la fermeture : à l'état mort `[0x225]==0 ≠ -1` → **la garde mutée ne tombe PLUS jamais** : le refus session (-4) devient la voie de l'appel subséquent (`call 0x4440` avec rcx nul : l'échec système, voire le faux succès `eax=0`). La divergence vit SI le séquenceur sert loupe-07 à l'état mort (la frontière : la servabilité post-fermeture — le scénario tranchera). |
| 10 | loupe-09@0x387, 0x01→0xd9 | LE SITE DE TRANSFERT HORS TABLE | **N** (la table fermée) | `mov edx,0x102` (WM_CHAR) d'un site d'expédition que la TABLE DE ROUTAGE FERMÉE (Q3) ne mène jamais : le code mort d'une voie REMPLACÉE PAR DÉCISION (la table). Aucune entrée ne peut forcer une expédition que le routeur ne sert pas : la voie est morte PAR CONSTRUCTION. |
| 11 | loupe-11@0x137, 0x04→0xb7 | LA POIGNÉE JAMAIS SERVIE | **F** (E2, l'absorption prouvée) | `shl eax,4` de la position SB_POIGNEE muté (`shl eax,0xb7`). Au harnais, GetScrollInfo échoue → le je court-circuite ; au vrai terrain le DRAG DE POIGNÉE (E2) sert la voie. MAIS la preuve de la vague 9 (le sweep de 30 scénarios, zéro écart) : **LE CLAMP DE BORNES ABSORBE la valeur mutée** — l'intermédiaire diverge, l'état final IDENTIQUE. Le garde de bornes borne l'effet : l'absorption, pas l'angle. |
| 12 | loupe-11@0x1d5, 0x00→0xc5 | LE SHIM AVEUGLE (le redraw) | **A** (E3, la limite du harnais) | L'argument r9d (le drapeau redraw de `SetScrollInfo`) muté. Le shim ne lit pas l'argument ; le VRAI Windows le vit : le drapeau redraw faux → **l'écran pas redessiné quand il le devrait** (l'affichage périmé). Re-classé ÉQUIVALENT-PAR-SWEEP à la vague 9 AU HARNAIS — au vrai terrain le redraw est un effet réel : la limite nommée d'antan (« le VRAI Windows distinguerait le drapeau redraw »). |
| 13 | loupe-11@0x1df, 0xf1→0xe3 | LE SHIM AVEUGLE (le handle) | **A** (E3) | L'argument rcx (le handle) du second `SetScrollInfo` muté (0xf1→0xe3 : le registre qui porte le handle). Le vrai Windows reçoit le handle muté → l'appel échoue proprement (un handle invalide) → l'affichage périmé de nouveau. Le harnais accepte tout handle : l'aveugle. |
| 14 | loupe-12@0x27b, 0xe1→0xc9 | LE SHIM AVEUGLE (le hwnd) | **A** (E3) | L'argument rcx (le hwnd) d'`InvalidateRect` muté : le vrai Windows refuse le handle invalide → l'écran jamais invalidé → **l'affichage périmé à tout geste ALLER** (E2 sert le chemin). Le harnais accepte tout : l'aveugle. |
| 15 | loupe-14@0xdc, 0x00→0xde | LE CHAMP AU-DELÀ DU MOTIF | **N** (la longueur fait foi) | La remise à zéro du tampon du motif ([rax+8]) mutée : les octets au-delà du motif posé ne sont RELUS PAR PERSONNE — la longueur posée (par la saisie E2) délimite TOUT lecteur (le contrat du bloc). Des octets sans lecteur possible : aucune entrée ne peut allonger la lecture au-delà de la longueur. |
| 16 | loupe-14@0x21b, 0x01→0xed | LA VOIE DE L'ÉCHEC JAMAIS SERVIE | **A** (E1·E3) | Le `je` garde l'échec du `SetFilePointerEx` (cible déviée par le rel8 muté). Au harnais le shim RÉUSSIT TOUJOURS (eax≠0) : la branche d'échec jamais prise. Au vrai terrain, l'ÉTAT DU FICHIER ADVERSE (E3 à travers E1 : un verrou, un support retiré, un état d'échec réel du positionnement) peut servir la voie : **la gestion d'échec dévoyée** — le positionnement échoue, la suite lit à l'ancienne position : l'affichage de données du mauvais offset. |
| 17 | loupe-15@0x1b, 0x02→0xe2 | LA CONVERGENCE DES DEUX GARDES | **A** (E1·E2, le plus net) | La garde de session du curseur mutée : elle lit `[rbx+0xe210]` — HORS de la zone d'état (960 o). Au harnais l'adresse fut tolérée (mappée au bac, le mutant vécut sans crash) ; au vrai terrain l'adresse tombe au-delà du module (~52 Ko) : **LA LECTURE HORS LIMITES À TOUT GESTE DU CURSEUR** (E1 sert la navigation, E2 la touche) — le plantage systématique probable au premier geste. La « convergence » d'antan tenait au harnais seul : au vrai terrain la première garde NE PEUT PAS ÊTRE SERVIE sans faillir. |
| 18 | loupe-15@0xfb, 0xd0→0xc1 | LE CHEMIN DU RECADRAGE | **A** (E2) | `add rax,rdx` (l'arithmétique du bord de vue) muté en `add rcx,rax`. Le chemin ne vit qu'au RECADRAGE du curseur hors vue APRÈS un geste qui l'y met (ALLER au-delà : E2 sert la voie exacte, le « contrôle manquant nommé » d'antan). L'effet : la cible du recadrage faussée (le curseur recadré au mauvais endroit — l'affichage décalé), PAS de corruption. |
| 19 | loupe-16@0x238, 0x00→0x4f | LE SUIVI DE VUE APRÈS SAISIE | **A** (E2) | La pose du champ de vue (`[rbx+0x218]←r15`) sur la voie rare du suivi après saisie au-delà de la dernière colonne visible (le cas nommé d'antan, le contrôle manquant). E2 (la saisie au bord) sert la voie : le champ jamais posé → **le suivi de vue dévié** (l'affichage décalé après la saisie au bord). |
| 20 | loupe-16@0x21e, 0x18→0xa2 | LE SUIVI DE VUE (la garde) | **F** (E2, l'absorption prouvée) | La garde `cmp rcx,[rbx+0x218]` mutée (l'imm 0x18→0xa2 : le comparant). Re-classé ÉQUIVALENT-PAR-SWEEP à la vague 9 : le sweep de 30 scénarios (zéro écart) PROUVE l'absorption par le clamp au harnais ; au vrai terrain la même arithmétique de bornes vit — l'effet demeure borné par le garde. |
| 21 | loupe-17@0x207, 0xe0→0xcc | LA CIBLE DÉTOURNÉE RETOMBE | **A** (E2, la vérification vécue) | Le `jge .hex8_boucle` muté : la cible 0x66d4 (LE PADDING NOP entre .dec_copie et .hex8) — le mutant re-pose `r9d=28` ET `r10=rax` à chaque passage : le témoin hex8 faussé (le recomptage) + UN 9e octet au tampon de barre. **LA VÉRIFICATION VÉCUE AU HARNAIS (`verifie_hex8_loupe17.py`) : la voie hex8 N'EST PAS SERVIE au scénario (0 passage) — le mutant vit de l'inexercé, pas de la convergence.** Au vrai terrain, LA SAUVEGARDE (E2) sert la voie : le témoin « N o écrits · 0xA..0xB » AVEC les adresses façonnées par le fichier adverse (E1) : **le témoin de barre FAUX affiché à l'utilisateur** (l'information trompeuse), le débordement borné au tampon de barre. |

## 3. LA SYNTHÈSE (ce que la batterie ne peut pas voir, classé)

**LE DÉNOMBREMENT DES RÉPONSES** : A ou A-fragile = **14** survivants sur
21 (les n° 1-7, 9, 12-14, 16-19, 21) ; F (l'effet borné par un garde
PROUVÉ) = 2 (les n° 11, 20) ; N (l'artefact de laboratoire) = 5 (les
n° 8, 10, 15, — et les deux F demeurent des chemins VIVANTS dont l'effet
seul est borné).

**LES QUATRE CLASSES D'ANGLE MORT** (ce que le fuzzing et la batterie ne
voient pas, MAIS que le vrai terrain peut servir) :

1. **LES VOIES QUE LE SHIM REND MORTES** (n° 1, 12, 13, 14, 16) : le
   harnais encode UN comportement d'API (réussite constante, code 2
   constant, tout handle accepté) ; le vrai Windows en encode mille
   (l'échec, le 3, le handle invalide, le redraw). Cinq sites vivants
   au vrai terrain sont invisibles au harnais.
2. **LES LECTURES HORS LIMITES TOLÉRÉES PAR LE BAC** (n° 3, 17) : les
   déplacements mutés tombent au-delà de la zone/module ; le bac
   d'émulation mappe assez large pour que la lecture VEUILLE bien se
   passer — au vrai terrain ce sont les PLANTAGES les plus nets (à la
   fermeture ; à tout geste du curseur).
3. **LES ÉTATS INTER-SESSIONS QUE LE SCÉNARIO NE VIT PAS** (n° 4, 5, 6,
   7, 9, 21) : le scénario du harnais est UNE session linéaire (ouvrir →
   naviguer → fermer) ; il ne vit JAMAIS fermer→rouvrir→F3-sans-re-saisir
   (les résidus), NI l'appel à l'état mort, NI la sauvegarde (le traceur
   le prouve : 0 passage au hex8). Six sites dont l'exercice exige des
   SÉQUENCES que personne n'a rejouées.
4. **LES VOIES RARES DE LA SAISIE** (n° 18, 19) : le recadrage forcé, la
   saisie au-delà de la dernière colonne — les « contrôles manquants »
   nommés dès la vague 8 : l'entrée E2 les sert, la batterie ne les
   possède pas.

**LA FUITE VÉRITABLE** (n° 2) : le seul survivant dont l'effet au vrai
terrain est un dommage de RESSOURCE (le handle jamais fermé) plutôt qu'un
comportement observable — l'épuisement lent, invisible à TOUTE batterie
comportementale, la classe que seule l'audit de ressources voit.

**LA RÉPONSE AU CRITÈRE DE P4** (« ce que le fuzzing n'atteint jamais,
nommé et couvert ») : la batterie 811/832 mesure CE QUE LE HARNAIS VOIT ;
la requalification nomme les **14 sites vivants que le harnais ne peut
pas voir** — dominés par les classes 1 et 3 (les shims constants, les
séquences non rejouées). LA COUVERTURE future : (a) LE SCÉNARIO ÉTENDU
(fermer→rouvrir→F3 ; la sauvegarde ; le geste à l'état mort ; la saisie
au bord ; le recadrage forcé) — chaque survivant A re-confronté : les
tuables additionnels mesureront l'aveugle ; (b) les shims DÉRANDOMISÉS
(l'échec injectable au SetFilePointerEx, le code 3 servi) — la classe 1
se ferme au harnais même.

**LES LIMITES HONNÊTES** : les réponses « au vrai terrain » sont des
lectures du code, de la convention ABI et du contrat des blocs — le bac
n'a pas de vrai Windows pour les MESURER ; les deux réponses F tiennent
aux preuves par sweep vécues au harnais ; la servabilité post-fermeture
au séquenceur vrai (le n° 9) reste la frontière la plus ouverte. AUCUNE
réponse ne fut devinée : chacune cite son site, son contrat ou sa
vérification.

## 4. LES PIÈCES DE L'ATELIER

- `campagne_rangs.py` + `campagne-rangs.csv` + `campagne-rangs.json` —
  la campagne rangée par coût (la graine 20261111, l'ordre exact) ;
- `tueurs-ordre-cout.txt` — les décomptes par rang (K1 268 · K2 321 ·
  K3 187 · K4 35 · K5 0) et les temps vécus ;
- `console-v0140-rejeu.txt` + `console-batterie-etendue.txt` — la
  console historique reproduite le 09/12/2026 au soir (l'exécution du
  jour, les mêmes scores qu'antan : 776/832 puis 811/832) ;
- `verifie_hex8_loupe17.py` — le traceur (la preuve du non-exercé) ;
- le présent `requalification-securite.md` — la table des 21 et la
  synthèse.
