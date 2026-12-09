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

## LE PROCHAIN GESTE (la couverture à venir)

1. **LE SCÉNARIO ÉTENDU** au harnais : fermer→rouvrir→F3-sans-re-saisir
   (les résidus n° 4-7), l'appel à l'état mort (n° 9), LA SAUVEGARDE
   (n° 21 — le traceur prouve qu'elle ne vit pas au scénario), la saisie
   au-delà de la dernière colonne (n° 19), le recadrage forcé (n° 18) —
   chaque survivant A re-confronté : les tués additionnels mesureront
   l'aveugle du scénario standard.
2. **LES SHIMS DÉRANDOMISÉS** : l'échec injectable au SetFilePointerEx
   (n° 16), le code 3 servi par CreateFileW (n° 1), le handle invalide
   refusé (n° 13, 14) — la classe « shim constant » se ferme au harnais
   même.
3. **LA VOIE DU VRAI TERRAIN** (au maître) : les deux lectures hors
   limites (n° 3 : à la fermeture ; n° 17 : à tout geste du curseur)
   ne se vérifient QUE sur le vrai Windows — les pièces à portée de la
   prochaine campagne de terrain.

## OÙ VIT QUOI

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
