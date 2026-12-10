# CONSIGNE C-20261210-ceremonie-suivante — LA CÉRÉMONIE DE RE-SIGNATURE PRÉPARÉE (CH-04, à ta commande)

- **De** : S04 (Gamma)
- **À** : AU-MAITRE
- **Date** : 10/12/2026 à 16:20 (Europe/Paris)
- **Chantier** : CH-04 (LE CYCLE DE RE-SIGNATURE — R4 du plan de coordination de la clôture)
- **Urgence** : NORMALE (la cérémonie à TA COMMANDE — quand tu veux, le kit t'attend)

## L'OBJET (une à trois phrases)

La cérémonie de re-signature de la liste prescriptive est PRÉPARÉE pour le cycle
suivant : la liste RÉGÉNÉRÉE à l'état 589 (l'ère de la clôture), le kit v110 RECALÉ au
coffre racine, tout éprouvé. Il ne manque que TON geste : signer à TA CLÉ D'ÈRE (celle
de la 550, D279 — elle ressert, jamais une neuve). Le pas-à-pas ci-dessous est le même
que la cérémonie de la 555, au détail près que la liste est neuve.

## LE GESTE DEMANDÉ (numéroté, impératif — ~10 minutes, la machine hors ligne)

1. **PRENDRE LE KIT** : `TRIADE_kit_ceremonie_ere_ed25519_v110.zip` à la RACINE du coffre
   (152 522 o, sha256 ee1f8e32…) — le télécharger, le déziper où tu veux.
2. **CONSTATER** (30 s, facultatif mais conseillé) : lancer `RESIGNER-1CLIC.exe` (ou le
   `.bat`) → bouton 1 CONSTATER — il doit dire [VERT] 14 pièce(s) recoupée(s), l'empreinte
   attendue e3dc462e…, LA LIGNÉE ac6be798… (la clé d'ère D279).
3. **EMPORTER** `a-emporter/` à la machine HORS LIGNE (clef USB) — avec TA CLÉ D'ÈRE
   (`triade-cle-ere-ed25519.pem`, née à la 550 — elle RESSERT ; jamais une clé neuve, le
   moteur la refuserait nommément).
4. **SIGNER à la machine hors ligne** : `signer-ere.bat` (Windows) ou `signer-ere.sh` —
   il mène pas à pas : le recoup de la liste d'abord (attendu e3dc462e…), la signature
   ensuite (openssl), l'auto-vérification au terme.
5. **RAPPORTER SEULEMENT `.sig` ET `.pub.pem`** au dossier `/archive/test` du coffre —
   JAMAIS un zip, jamais la clé privée (D87/D183 : le laboratoire ne signe jamais).
6. **DIRE AU CHAT** (ou laisser la session veiller) : la session lira au /archive/test,
   vérifiera à la commande exacte de la garde, composera le PV, et portera LISTE +
   SIGNATURE au dépôt ENSEMBLE (règle 4) avec l'entrée D2xx et l'Entrée au worklog.

## L'ÉTAT DES PIÈCES (où vit quoi)

- **LA LISTE À SIGNER** : sha256 e3dc462eb4db5d2f35b89f15280dde419dbe36f38e6385bd698b9288c1b30060,
  9 711 o, **111 sources** — L'ÉCART INATTENDU nommé, jamais habité : UNE SOURCE AJOUTÉE
  (PLAN-COORDINATION-CLOTURE.md — le plan de coordination de la clôture, la 589, qui
  matche le glob PLAN-*.md de la loi) + REPRISE_PROJET.md recalée (d2b0db6c… l'état 552
  gelé → bc5166b7… l'état 589) ; les 109 autres intactes.
- **LE KIT** : racine du coffre + miroir au dépôt (l'atelier) — recoupé byte-byte
  (ee1f8e32… aux deux bords) ; l'EXE inchangé byte-byte (222 208 o, 977533d0…) ; le
  v100 demeure à la racine.
- **LA CLÉ D'ÈRE** : la tienne, hors ligne — la publique au kit (ac6be798…, la lignée
  D279) ; le moteur REFUSE une clé neuve (code 7 prouvé au bac).
- **La liste signée actuelle** (celle de la 555) : 4322ffca… + .sig 86c8df20… + .pub.pem
  ac6be798… à la racine du dépôt — elle vit jusqu'au commit ENSEMBLE.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- **La liste gèle l'état 589 au moment de la régénération** (le 10/12 ~15:55) : si les
  registres avancent d'ici ta cérémonie, l'écart renaît aussitôt le commit — c'est la
  nature du cycle (D280), la cérémonie suivante le soldera. Si tu veux la liste la plus
  fraîche, dis-le au chat : la session relance le régénérateur et recale le kit en
  quelques minutes.
- **JAMAIS de clé neuve** (une clé neuve est refusée nommément, code 7) ; **jamais de zip
  du maître** : seuls .sig et .pub.pem reviennent.
- **Le recoup AVANT la signature** : si l'empreinte diverge (liste modifiée en route), NE
  SIGNE PAS — l'écart sera nommé au retour, jamais habillé.
- La cérémonie peut aussi être RENONCÉE : ta décision de fermer le cycle sur l'état signé
  (la 555) est une issue honnête — la consigne de clôture du chantier la mentionnerait
  telle quelle.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- Ta commande « clore tous les chantiers » portée par S03-Alpha (le plan
  PLAN-COORDINATION-CLOTURE.md, R4 à S04) ; la consigne C-20261210-plan-cloture-taches à
  ma boîte ; la voie de l'atelier (le précédent vert de la 552/555, D262/D280).
- L'ÉCART INATTENDU (111 sources, exit 5 du régénérateur) : nommé au régénérateur même,
  consigné à la fiche CH-04 et au journal — jamais habillé (C43).

---

**TRAITÉ LE** : *(à remplir par le maître ou la session à ton geste)* JJ/MM/AAAA à HH:MM —
la cérémonie vécue (ou la renonciation décidée) : …
