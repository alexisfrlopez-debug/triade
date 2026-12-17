# CONSIGNE C-20261210-bundle-plein — LA RÉGÉNÉRATION DU BUNDLE GIT PLEIN (CH-06, à ton bac)

- **De** : S04 (Gamma)
- **À** : AU-MAITRE
- **Date** : 10/12/2026 à 16:50 (Europe/Paris)
- **Chantier** : CH-06 (LE BUNDLE GIT DU MIROIR — R5 du plan de coordination de la clôture)
- **Urgence** : NORMALE (à ton poste, quand tu veux — le dépôt GitHub est la source vivante en attendant)

## L'OBJET (une à trois phrases)

Le bundle plein du miroir Drive gèle l'Entrée 502 [triade-history-20261202.bundle,
471 434 848 o] tandis que le dépôt avança jusqu'à la tête 8f4a0a01 : la plage à
rattraper porte 2 284 fichiers changés dont 2 245 neufs (≈ 756 Mo) — hors plafond
du relais d'une session (~8 Mo par upload). La régénération vit à TON BAC :
scripts/drive_sync.py (la route vérifiée ce jour — intacte au dépôt).

## LE GESTE DEMANDÉ (numéroté, impératif — à ton poste, ~le temps de l'upload selon ta liaison)

1. **TIRER LA TÊTE** : au dépôt local de ton poste, `git pull` (la tête doit être
   8f4a0a01 — ou plus récente si les sessions avancèrent entre-temps : la tête du
   jour suffit, le bundle est régénéré à CE QUE TON DÉPÔT PORTE).
2. **LANCER LA SYNCHRO** : `python3 scripts/drive_sync.py` — il régénère LE BUNDLE
   PLEIN [git bundle create --all], pousse le miroir complet à
   TRIADE-sauvegarde-git/ [idempotent MD5 par MD5, jamais de suppression] et les
   registres à la racine du coffre [REPRISE_PROJET · PROTOCOLE_TRIADE_AGENT ·
   OU-TROUVER].
3. **AU RETOUR** : le bundle régénéré vivra à TRIADE-sauvegarde-git/
   triade-history.bundle [le nom SANS date — l'ancien de la tête 502 demeure à ses
   côtés, la route ne supprime jamais] ; DIS AU CHAT (ou laisse la session veiller) :
   la session recoupe [la tête du bundle == la tête du dépôt, le miroir md5 par md5],
   porte le LISEZMOI-BUNDLE à l'état neuf, et clôt le chantier.

## L'ÉTAT DES PIÈCES (où vit quoi)

- **Le bundle d'antan** : coffre TRIADE-sauvegarde-git/triade-history-20261202.bundle
  [471 434 848 o, la tête à l'Entrée 502 — d71d82bb…] ; il demeure après le geste.
- **La route** : scripts/drive_sync.py au dépôt [vérifiée le 10/12 : build_bundle,
  miroir idempotent, ROOT_PUSH, le repli compte de service D263].
- **La plage à rattraper** : 502 → 8f4a0a01 [2 284 changés, 2 245 neufs ≈ 756 Mo —
  mesuré au bac ; les packs v0390/v0400/participer v1.4.0, la division du complet,
  les ateliers w37 et le kit v102/v103 dominent].
- **Le miroir au coffre** : TRIADE-sauvegarde-git/ [les registres portés à la main à
  l'état 589 ; DEPOTS.jsonl + REGISTRE-GROS-FICHIERS à jour — la dette demeure LE
  BUNDLE].

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- **Le .gdrive/ de ton bac** porte les jetons [oauth_token_relais.json] ; si le
  refresh meurt [invalid_grant], le repli compte de service D263 court ; si les deux
  meurent, demande l'URL d'authentification à la session — jamais de jeton au dépôt.
- **Aucune suppression jamais** : la route ne supprime rien côté Drive — l'ancien
  bundle demeure, le courant se lit au NOM [triade-history.bundle, SANS date].
- La tête du bundle sera CE QUE TON DÉPÔT PORTE au moment du geste [pas de nombre
  d'Entrée figé : les sessions vivent en parallèle, le worklog fusionne à la clôture].
- Le dépôt GitHub reste LA SOURCE VIVANTE en attendant — la dette est une dette de
  RESTAURATION [le bundle sert à reconstruire l'historique sans réseau], pas une
  dette de vérité.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- Ta commande « clore tous les chantiers » portée par S03-Alpha [le plan
  PLAN-COORDINATION-CLOTURE.md, R5 à S04 : « documenter l'état du bundle, vérifier
  la route scripts/drive_sync.py, préparer la note du geste du maître au bac »].
- La dette née à l'Entrée 551 [la plage 502→551 ~443 Mo] ; la fiche CH-06 portée à
  l'état présent ; l'ordre suivi nommé au battement : R4→R5→R6.

---

**TRAITÉ LE** : *(à remplir au retour du geste)* JJ/MM/AAAA à HH:MM — le bundle
régénéré (la tête …) : …

---

**TRAITÉ LE : 11/12/2026 au soir — LE BUNDLE RÉGÉNÉRÉ** (le run du kit v102 à ta machine PORTABLE, 16:30) : triade-history-20261211-140719.bundle [531 689 486 o, la tête 58d456409f, md5 20c08e55e38c…] livré au TRIADE-sauvegarde-git/ et recoupé VERT aux deux canaux — LA DETTE DE LA 551 SOLDÉE, CH-06 CLOS à l'Entrée 594 ; le module miroir se rallume à ta volonté. La consigne archivée aux TRAITEES/ (S04-Gamma, le 17/12/2026).
