# LISEZMOI — L'ATELIER w37p4chemins (CH-10, P4 : LES CHEMINS NON EXERCÉS, la vague 37)

## L'OBJET

P4 du plan gelé (`atelier-w37debusquage/PLAN-W37DEBUSQUAGE.md`) : **LA CARTE
DES CHEMINS NON EXERCÉS** — la campagne de mutation (un octet, graine et
ordre consignés), les tueurs en ordre de coût, chaque survivant à sa
famille de cause, LA REQUALIFICATION SÉCURITÉ (le chemin non exercé
est-il atteignable par entrée non fiable ? — réponse nommée, jamais
devinée) ; la console historique reproduite d'abord (811/832).

## CE QUI VÉCUT (le 09/12/2026 au soir, S02)

1. **LA CONSOLE REPRODUITE** : le rejeu de la cascade
   (`atelier-securite-bk79jvzbm/rejeu_resumable.py`, la graine 20261111)
   — 776/832 tués, 56 vivants, IDENTIQUE à la console v0.14.0 ; puis la
   batterie étendue (`batterie_etendue.py`, K4 + K5) — 811/832 tués
   (97,5 %), 21 vivants, IDENTIQUE aux scores d'antan. Les deux consoles
   recopiées ici (`console-v0140-rejeu.txt`, `console-batterie-etendue.txt`).
   PREUVE DE REPRODUCTIBILITÉ : les fichiers d'origine à
   `atelier-securite-bk79jvzbm/` demeurèrent BYTE-BYTE IDENTIQUES après
   la re-exécution (git : aucun diff).
2. **LA CAMPAGNE RANGÉE PAR COÛT** (`campagne_rangs.py` →
   `campagne-rangs.csv`) : les 832 mutants REJOUÉS dans l'ordre exact de
   la graine 20261111, LE RANG DE MORT de chacun consigné :
   K1 le round-trip 268 tués (0,53 s) · K2 la signature 321 (1,44 s) ·
   K3 la composition 187 (8,83 s) · K4 la batterie de fautes 35 ·
   K5 les deux scénarios 0 (les trois confrontés ABSORBÉS PAR LE CLAMP —
   les équivalents-par-sweep de la vague 9). La cascade EST l'ordre de
   coût (le moins cher d'abord, la règle du moteur).
3. **LA REQUALIFICATION SÉCURITÉ** (`requalification-securite.md`) : la
   table des 21 survivants — chacun NOMMÉ (sa famille d'antan, son site,
   son entrée), LA RÉPONSE d'atteignabilité, l'effet au vrai terrain.
   LE DÉNOMBREMENT : 14 sites ATTEIGNABLES (vivants au vrai terrain,
   invisibles au harnais), 2 à effet BORNÉ par un garde prouvé, 5
   artefacts de laboratoire. QUATRE CLASSES D'ANGLE MORT : (1) les voies
   que le shim rend mortes (le harnais encode UN comportement d'API, le
   vrai Windows en encode mille) ; (2) les lectures hors limites tolérées
   par le bac (les plantages les plus nets au vrai terrain) ; (3) les
   états inter-sessions que le scénario ne vit pas (fermer→rouvrir→F3 ;
   l'appel à l'état mort ; la sauvegarde) ; (4) les voies rares de la
   saisie (le recadrage forcé, la saisie au bord).
4. **LA VÉRIFICATION MÉCANIQUE VÉCUE** (`verifie_hex8_loupe17.py`) : la
   voie hex8 de loupe-17 N'EST PAS SERVIE au scénario du harnais
   (0 passage tracé) — la preuve qu'un survivant peut vivre de
   l'INEXERCÉ pur (loupe-17@0x207) plutôt que de la convergence ; au
   vrai terrain, LA SAUVEGARDE sert la voie (le témoin de barre faux).

## LA LOI TENUE (la règle des statuts du plan)

- Aucun chiffre n'existe avant le run : les scores furent rejoués, pas
  recopiés d'antan (la preuve : la re-exécution byte-byte).
- Aucun tueur affaibli : la cascade INTACTE, K4 INTACT, K5 INTACT —
  l'atelier n'ajoute QUE la relecture de coût et la requalification.
- La requalification NOMME ses limites : au bac, le vrai Windows
  n'existe pas — les réponses « au vrai terrain » sont des lectures du
  code, de la convention ABI et des contrats des blocs ; chaque réponse
  cite son site, son contrat ou sa vérification.

## LE SCÉNARIO ÉTENDU SUR LA BASE CORRIGÉE (le 09/12 au soir, S02 — `scenario_etendu.py` + `rapport-scenario-etendu.txt`)

**L'ÉCART NOMMÉ D'ABORD** : LA CAMPAGNE D'ANTAN VÉCUT SUR UNE SESSION
JAMAIS OUVERTE — `rejeu_survivants_v140.py` déclare le témoin en OCTETS
(`b"temoin-rejeu.bin"`) quand `OSEdition.declarer` range la clé en CHAÎNE :
CreateFileW rendit -2 à chaque run, la cascade 02/05/06/07 ne courut jamais,
la saisie n'écrivit jamais, la sauvegarde ne vécut pas, le hex8 fut
inexercé. La preuve aux données : 7 kills loupe SEULES au K3 (des dizaines
par bloc tls13/sys), ZÉRO mutant de cascade tué au K3. Le rejeu « byte-byte
identique » reproduisait LE BUG. En sus, `verifie_hex8_loupe17.py` porta
`hook_add(1, …)` — le type INTR, pas UC_HOOK_CODE : son « 0 passage » ne
mesurait rien.

**LA CURE** : la déclaration CHAÎNE au présent atelier (le rejeu scellé
INTACT) ; dix scénarios — S0-corrige (le standard, la session vivante :
la cascade court, '4''d' écrit 0x4D, la sauvegarde ÉCRIT LE DISQUE, le
hex8 court — 2 appels, 16 passages), K6a la RECHERCHE servie (Ctrl+F,
« 04 », ENTRÉE, F3 — loupe-13 ×2, loupe-14 ×3), K6b FERMER→ROUVRIR→la
sauvegarde FANTÔME du résidu (le protocole du double Alt+F4 — le premier
close est REFUSÉ quand le fichier est modifié), K6c LES APPELS DIRECTS à
l'état mort (loupe-07, WM_CHAR, WM_PAINT), K6d la saisie qui ENVELOPPE la
ligne à la dernière cellule du suivi (End + ↓×23 = la cellule 383), K6e le
recadrage forcé (↓×40), K6f l'ÉCRITURE À INDICE NÉGATIF (la scrollbar glisse
la vue au-delà du curseur, puis la saisie — le contrôle manquant), K7 les
TROIS shims dérandomisés (le code 3 de CreateFileW, l'échec du
SetFilePointerEx VENU DE loupe-14 — par le site d'appel lu à [rsp], jamais
une globale —, le handle/hwnd refusé + LE RATISSAGE ABI : les volatiles
clobber au retour, l'accident du shim d'antan qui laissa le bon hwnd servit
le mutant n° 13 silencieux).

**LE VERDICT — 12 des 21 survivants d'antan RE-TUÉS, 9 demeurent** : la
seule base corrigée S0-corrige re-tue 6 (n° 3 le crash de la lecture hors
limites qui ne « vécut » jamais, n° 4-6 les comptes fantômes, n° 7 le mode
résiduel, n° 21 le hex8 ENFIN exercé — le jge dévié crashe) ; les K6 tuent
8 (dont n° 18 par le recadrage, n° 19 par la pose du champ de vue) ; les
K7 tuent 10 (n° 1 par le code 3, n° 13/14 par les handles refusés, n° 16
par l'échec du positionnement). LES 9 VIVANTS NOMMÉS : 2 (la fuite — l'audit
de ressources), 8 (RBP volatile — le contrat ABI), 9 (le sentinel adjacent —
la taille rÉinitialisée à l'état mort tue la divergence, la note au
maître), 10 (la voie morte par construction), 11/20 (l'absorption par le
clamp, prouvée par sweep), 12 (le drapeau redraw — l'écran périmé au vrai
terrain seul), 15 (la longueur fait foi), 17 (la lecture-débris — CORRIGÉE :
0x1C210 est DANS le .data résident, la divergence de garde, PAS le
plantage).

**LES DÉCOUVERTES DE ROUTE** : (1) L'ÉCRITURE À INDICE NÉGATIF — loupe-16
écrit à fenêtre[curseur − vue] SANS CONTRÔLE DE VISIBILITÉ : au harnais la
base K6f crashe (l'écriture dans .text2 en lecture seule) ; AU VRAI TERRAIN
c'est la corruption du tas adjacent — AU MAÎTRE, la pièce de terrain ;
(2) le n° 3 tué (la vraie lecture hors sections), le n° 17 corrigé (la
lecture-débris) ; (3) le traceur d'antan mesurait RIEN (le hook INTR).
Les détails : `rapport-scenario-etendu.txt` (le verdict champ par champ,
les causes nommées).

## LA CAMPAGNE RE-ÉMISE SUR LA BASE CORRIGÉE (le 09/12/2026 au soir, S02 —
`campagne_reemise.py` → `campagne-reemise.csv`, `rapport-campagne-reemise.txt`,
`tueurs-ordre-cout-reemise.txt`, `campagne-reemise.json`)

**LA COMMANDE DU MAÎTRE** : « la campagne re-émise sur la base corrigée »
(au chat S02, le 09/12 au soir — la réponse à la consigne ecarts-campagne-p4,
geste 2 : « S02 la rejoue en une passe »). **LA SEULE MUTATION** contre la
campagne d'antan (la mesure du scénario mort, INTACTE — append-only) : TEM
la CHAÎNE « temoin-rejeu.bin » (la session ouvre) ; LES ARMES INTACTES :
K1/K2/K3 (les mêmes messages, LE MÊME OBSERVABLE à cinq champs), K4 la
batterie de la vague 7 TELLE QUELLE, K5 les deux scénarios de la vague 9
TELS QUELS. Les 832 à la graine 20261111, l'identité byte-exacte recoupée
ordre par ordre — TENUE (K1 268 · K2 321 reproduits : la graine fit foi).

**LE VERDICT RE-ÉMIS** : **814/832 tués (97,8 %) — 18 vivants** (d'antan :
776/832 à la cascade, 811/832 à la batterie — 21 vivants) ; K3 **206**
(d'antan 187 — la boucle VIT enfin), K4 **19** (d'antan 35), K5 **0**.
**LES DÉPLACEMENTS DE RANG** : 18 des 35 kills de la batterie d'antan
AVALES au K3 par la session vivante (le STD expose ce que l'injection
arrachait) ; 17 demeurent à la batterie ; 2 ARTEFACTS DU SCÉNARIO MORT
migrèrent T@K3 → T@K4 (loupe-01@0x61, loupe-11@0x24 — « divergeaient »
dans l'état sans session, la base vivante les voit converger au STD, la
batterie F1 les reprend) ; **38 V→T, 0 T→V** — aucun revivant, la mesure
est cohérente.

**LE SORT DES 21 D'ANTAN** : 3 tués au K1→K5 re-émis (n° 3, 4, 21 — les
exits/crash/écran/fenêtre) ; les n° 5/6 (le compte fantôme) et n° 7 (le
mode résiduel) divergent sur des champs HORS de l'observable de campagne
— tués au scénario étendu seul ; les n° 1, 13, 14, 16, 18, 19 demeurent
(tués aux K6/K7 seulement) ; les NEUF VIVANTS NOMMÉS du verdict
traversent la re-émise INTACTS. **LES 18 VIVANTS RE-ÉMIS SONT la table
des 21 moins les n° 3, 4, 21** — aucun vivant hors table, aucun
revivant. La campagne mesure au sien observable, le scénario étendu au
sien — JAMAIS fusionnés ; la table de requalification d'antan demeure
(append-only), la présente vit à côté.

## LE PROCHAIN GESTE (la couverture à venir)

1. **LA VOIE DU VRAI TERRAIN** (au maître) : la pièce de l'écriture à
   indice négatif (K6f — la corruption du tas au vrai Windows), la
   lecture-débris du n° 17, la fuite de handle du n° 2 (l'audit de
   ressources seul), le drapeau redraw du n° 12 — les pièces à portée
   de la prochaine campagne de terrain.
2. **LA CLÔTURE DU CHANTIER** à la commande du maître (la fusion du
   worklog à la clôture de la session).
3. **LES NEUF VIVANTS NOMMÉS** demeurent la matière du P4 au-delà de
   la campagne : 2 la fuite, 8 le RBP, 9 le sentinel, 10 la voie
   morte, 11/20 le clamp, 12 le redraw, 15 la longueur, 17 le débris
   résident.

## OÙ VIT QUOI

- **La campagne re-émise** : `campagne-reemise.csv` (les 832 aux rangs
  re-émis, les causes) ; `rapport-campagne-reemise.txt` (le verdict
  complet, les déplacements, le sort des 21) ;
  `tueurs-ordre-cout-reemise.txt` (la console) ; `campagne-reemise.json`
  (les décomptes, les temps) ; le mode `--rapport-seul` régénère le
  rapport des CSV seuls.

- La campagne rangée : `campagne-rangs.csv` (l'ordre, le rang, le
  verdict, les 832 lignes) ; les temps à `campagne-rangs.json`.
- Les tueurs en ordre de coût : `tueurs-ordre-cout.txt`.
- La table des 21 et la synthèse : `requalification-securite.md`.
- Les consoles reproduites : `console-v0140-rejeu.txt` +
  `console-batterie-etendue.txt`.
- La trace du hex8 : `verifie_hex8_loupe17.py` (le script-traceur).
- Les causes d'antan (la matière première) :
  `atelier-plan-final-1c4sokpii/nommer_causes.py` + `reste_contexte.txt` ;
  le rapport de la vague 9 : `atelier-securite-bk79jvzbm/RAPPORT-BATTERIE-ETENDUE.txt`.
