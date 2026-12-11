# CONSIGNE C-20261210-ceremonie-suivante — LA CÉRÉMONIE DE RE-SIGNATURE PRÉPARÉE AU FRAIS (CH-04, à ta commande)

- **De** : S04 (Gamma)
- **À** : AU-MAITRE
- **Date** : 10/12/2026 à 16:20 (Europe/Paris) — **MISE À JOUR le 11/12/2026 au soir** (la liste et le kit portés à l'état 594, à ta commande « ch04 »)
- **Chantier** : CH-04 (LE CYCLE DE RE-SIGNATURE)
- **Urgence** : NORMALE (la cérémonie à TA COMMANDE — quand tu veux, le kit frais t'attend)

## L'OBJET (une à trois phrases)

La cérémonie de re-signature de la liste prescriptive est PRÉPARÉE AU FRAIS : la liste
RÉGÉNÉRÉE à l'état 594 (les registres ont avancé jusqu'à l'Entrée 594 — la clôture de
CH-06 vécut son run à 16h30), le kit v110 RECALÉ au coffre racine, tout éprouvé. Il ne
manque que TON geste : signer à TA CLÉ D'ÈRE (celle de la 550, D279 — elle ressert,
jamais une neuve). Le pas-à-pas demeure celui de la 555, au détail près que la liste est
neuve (l'état 594).

## LE GESTE DEMANDÉ (numéroté, impératif — ~10 minutes, la machine hors ligne)

1. **PRENDRE LE KIT** : `TRIADE_kit_ceremonie_ere_ed25519_v110.zip` à la RACINE du coffre
   (152 582 o, sha256 6a89f121…) — le télécharger, le déziper où tu veux.
2. **CONSTATER** (30 s, facultatif mais conseillé) : lancer `RESIGNER-1CLIC.exe` (ou le
   `.bat`) → bouton 1 CONSTATER — il doit dire [VERT] 14 pièce(s) recoupée(s), l'empreinte
   attendue 32c76413…, LA LIGNÉE ac6be798… (la clé d'ère D279).
3. **EMPORTER** `a-emporter/` à la machine HORS LIGNE (clef USB) — avec TA CLÉ D'ÈRE
   (`triade-cle-ere-ed25519.pem`, née à la 550 — elle RESSERT ; jamais une clé neuve, le
   moteur la refuserait nommément).
4. **SIGNER à la machine hors ligne** : `signer-ere.bat` (Windows) ou `signer-ere.sh` —
   il mène pas à pas : le recoup de la liste d'abord (attendu 32c76413…), la signature
   ensuite (openssl), l'auto-vérification au terme.
5. **RAPPORTER SEULEMENT `.sig` ET `.pub.pem`** au dossier `/archive/test` du coffre —
   JAMAIS un zip, jamais la clé privée (D87/D183 : le laboratoire ne signe jamais).
6. **DIRE AU CHAT** (ou laisser la session veiller) : la session lira au /archive/test,
   vérifiera à la commande exacte de la garde, composera le PV, et portera LISTE +
   SIGNATURE au dépôt ENSEMBLE (règle 4) avec l'entrée D2xx et l'Entrée au worklog.

## L'ÉTAT DES PIÈCES (où vit quoi)

- **LA LISTE À SIGNER** : sha256 32c76413d70b949598989d5ba085dc3bf4a527c6c9a7817e63a5169f9ecd15b4,
  9 711 o, **111 sources** — SEULE REPRISE recalée depuis la 589 (bc5166b7… → 39085d3a…,
  l'état 594) ; l'écart INATTENDU demeure : UNE SOURCE AJOUTÉE (PLAN-COORDINATION-
  CLOTURE.md, la 589 — le plan de coordination de la clôture) contre la liste signée ;
  les 110 autres sources identiques à la 589.
- **LE KIT** : racine du coffre + miroir au dépôt (l'atelier) — recoupé byte-byte
  (6a89f121… aux deux bords) ; l'EXE inchangé byte-byte (222 208 o, 977533d0…) ; le
  v100 demeure à la racine.
- **LA CLÉ D'ÈRE** : la tienne, hors ligne — la publique au kit (ac6be798…, la lignée
  D279) ; le moteur REFUSE une clé neuve (code 7 prouvé au bac).
- **La liste signée actuelle** (celle de la 555) : 4322ffca… + .sig 86c8df20… + .pub.pem
  ac6be798… à la racine du dépôt — elle vit jusqu'au commit ENSEMBLE.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- **La liste gèle l'état 594 au moment de la régénération** (le 11/12 au soir) : si les
  registres avancent d'ici ta cérémonie, l'écart renaît aussitôt le commit — c'est la
  nature du cycle (D280), la cérémonie suivante le soldera. Si tu veux la liste la plus
  fraîche, dis-le au chat : la session relance le régénérateur et recale le kit en
  quelques minutes (l'outillage vit au dépôt — c'est exactement ce geste qui vient
  d'être vécu à l'état 594).
- **JAMAIS de clé neuve** (une clé neuve est refusée nommément, code 7) ; **jamais de zip
  du maître** : seuls .sig et .pub.pem reviennent.
- **Le recoup AVANT la signature** : si l'empreinte diverge (liste modifiée en route), NE
  SIGNE PAS — l'écart sera nommé au retour, jamais habillé.
- La cérémonie peut aussi être RENONCÉE : ta décision de fermer le cycle sur l'état signé
  (la 555) est une issue honnête — la consigne de clôture du chantier la mentionnerait
  telle quelle.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- Ta commande « clore tous les chantiers » portée par S03-Alpha (le plan
  PLAN-COORDINATION-CLOTURE.md, R4 à S04) ; l'ordre du 10/12 au soir : « d'abord r5 r6,
  puis la cérémonie quand tout le reste sera bouclé » ; la commande du 11/12 au soir
  « ch04 » — la mise au frais vécue (la liste 594, le kit recalé, cette consigne).
- L'ÉCART INATTENDU (111 sources, exit 5 du régénérateur) : nommé au régénérateur même,
  consigné à la fiche CH-04 et au journal — jamais habité (C43).

---

**TRAITÉ LE** : 11/12/2026 à ~20h10 Paris (S04-Gamma, à la parole du maître au chat
« fichier signé dans /test du drive ») — la cérémonie vécue : la liste 594 signée à la
clé d'ère (les deux pièces rapportées au /Test, vérifiées « Signature Verified
Successfully » à la commande exacte de la garde — la lignée D279 ressert) ; l'Entrée 595
au worklog, D289 au registre des décisions, le commit LISTE + SIGNATURE ENSEMBLE
d7b19d78 ; la preuve : PV-RESIGNATURE-ED25519.txt + preuves-resignature-ed25519-
20261211T185851Z.zip au /Test du coffre + dépliés à l'atelier du dépôt.
