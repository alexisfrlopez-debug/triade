# CONSIGNE C-20261217-ceremonie-suivante-599 — LA CÉRÉMONIE DE RE-SIGNATURE PRÉPARÉE AU FRAIS (CH-04, à ta commande)

- **De** : S04 (Gamma)
- **À** : AU-MAITRE
- **Date** : 17/12/2026 à la nuit très tard (Europe/Paris) — la mise au frais à ta commande « la cérémonie CH-04 »
- **Chantier** : CH-04 (LE CYCLE DE RE-SIGNATURE)
- **Urgence** : NORMALE (la cérémonie à TA COMMANDE — quand tu veux, le kit frais t'attend)

## L'OBJET (une à trois phrases)

La cérémonie de re-signature de la liste prescriptive est PRÉPARÉE AU FRAIS : la liste
RÉGÉNÉRÉE à l'état 599 (les registres ont avancé jusqu'à l'Entrée 599 — les quatre
commandes que tu viens de donner), le kit v110 RECALÉ au coffre racine, tout éprouvé.
Il ne manque que TON geste : signer à TA CLÉ D'ÈRE (celle de la 550, D279 — elle
ressert, jamais une neuve). Le pas-à-pas demeure celui de la 555 et de la 594, au
détail près que la liste est neuve (l'état 599).

## LE GESTE DEMANDÉ (numéroté, impératif — ~10 minutes, la machine hors ligne)

1. **PRENDRE LE KIT** : `TRIADE_kit_ceremonie_ere_ed25519_v110.zip` à la RACINE du coffre
   (152 799 o, sha256 25b20b8f…) — le télécharger, le déziper où tu veux.
2. **CONSTATER** (30 s, facultatif mais conseillé) : lancer `RESIGNER-1CLIC.exe` (ou le
   `.bat`) → bouton 1 CONSTATER — il doit dire [VERT] 14 pièce(s) recoupée(s), l'empreinte
   attendue fb68744b…, LA LIGNÉE ac6be798… (la clé d'ère D279).
3. **EMPORTER** `a-emporter/` à la machine HORS LIGNE (clef USB) — avec TA CLÉ D'ÈRE
   (`triade-cle-ere-ed25519.pem`, née à la 550 — elle RESSERT ; jamais une clé neuve, le
   moteur la refuserait nommément).
4. **SIGNER à la machine hors ligne** : `signer-ere.bat` (Windows) ou `signer-ere.sh` —
   il mène pas à pas : le recoup de la liste d'abord (attendu fb68744b…), la signature
   ensuite (openssl), l'auto-vérification au terme.
5. **RAPPORTER SEULEMENT `.sig` ET `.pub.pem`** au dossier `/archive/test` du coffre —
   JAMAIS un zip, jamais la clé privée (D87/D183 : le laboratoire ne signe jamais).
6. **DIRE AU CHAT** (ou laisser la session veiller) : la session lira au /archive/test,
   vérifiera à la commande exacte de la garde, composera le PV, et portera LISTE +
   SIGNATURE au dépôt ENSEMBLE (règle 4) avec l'entrée D2xx et l'Entrée au worklog.

## L'ÉTAT DES PIÈCES (où vit quoi)

- **LA LISTE À SIGNER** : sha256 fb68744b1b0abe65364adaf12cf058167af71829fc5ef7366c867a5d28aedbb1,
  9 711 o, **111 sources** — TROIS RECALÉES depuis la 594 : REPRISE_PROJET.md
  (39085d3a… → d13eabc3…, l'état 599), docs/AMELIORATIONS.md et docs/PROTOCOLE_TRIADE.md
  (les vagues RETEX-VLMC D290–D297 et kit v1.4.2 D303 — les Entrées 595–598) ; les 108
  autres sources identiques à la 594. L'ÉCART INATTENDU du régénérateur fut nommé à sa
  sortie même (exit 5), JAMAIS habité — consigné à la fiche CH-04, au journal et au
  worklog (l'Entrée 599).
- **LE KIT** : racine du coffre + miroir au dépôt (l'atelier) — recoupé byte-byte
  (25b20b8f… aux deux bords) ; l'EXE inchangé byte-byte (222 208 o, 977533d0…) ; le
  v100 demeure à la racine.
- **LA CLÉ D'ÈRE** : la tienne, hors ligne — la publique au kit (ac6be798…, la lignée
  D279) ; le moteur REFUSE une clé neuve (code 7 prouvé au bac).
- **La liste signée actuelle** (celle de la 555) : 4322ffca… + .sig 86c8df20… +
  .pub.pem ac6be798… à la racine du dépôt — elle vit jusqu'au commit ENSEMBLE.

## LES PIÈGES NOMMÉS (ce qu'il faut savoir avant d'agir)

- **La liste gèle l'état 599 au moment de la régénération** (le 17/12 à la nuit très
  tard) : si les registres avancent d'ici ta cérémonie, l'écart renaît aussitôt le
  commit — c'est la nature du cycle (D280), la cérémonie suivante le soldera. Si tu
  veux la liste la plus fraîche, dis-le au chat : la session relance le régénérateur
  et recale le kit en quelques minutes (l'outillage vit au dépôt —
  scripts/recaler_kit_ceremonie_599.py, exactement ce geste qui vient d'être vécu).
- **JAMAIS de clé neuve** (une clé neuve est refusée nommément, code 7) ; **jamais de zip
  du maître** : seuls .sig et .pub.pem reviennent.
- **Le recoup AVANT la signature** : si l'empreinte diverge (liste modifiée en route), NE
  SIGNE PAS — l'écart sera nommé au retour, jamais habillé.
- La cérémonie peut aussi être RENONCÉE : ta décision de fermer le cycle sur l'état signé
  (la 555) est une issue honnête — la consigne de clôture du chantier la mentionnerait
  telle quelle.

## LE CONTEXTE (l'Entrée, la consigne, la discussion d'où ça vient)

- Ta commande « la corbeille des packs v0.41.0… ; le ETAT DES LIVRABLES… ; la cérémonie
  CH-04 ; P7 » (le 17/12 à la nuit très tard) — la cérémonie en est le troisième mot ;
  la mise au frais vécue à la présente session (l'Entrée 599) : la liste 599, le kit
  recalé, la présente consigne.
- L'écart d'antan (la 594 gélait l'état 594 ; les RETEX-VLMC et le kit v1.4.2 firent
  avancer trois sources) : nommé au régénérateur exit 5, consigné à la fiche CH-04 et
  au journal — la re-signature le solde.

*Préparé le : 17/12/2026 à la nuit très tard — S04 (Gamma)*

---

**TRAITÉ LE** : 17/12/2026 au petit matin Paris (S04-Gamma) — TON GESTE VÉCU : la liste
599 [fb68744b…] SIGNÉE à ta clé d'ère D279 (la TROISIÈME re-signature à la même clé), la
pièce rapportée au chat (« cérémonie CH4 faite (voir pj) vérifie si tout ok ») ; la
session vérifia à la commande exacte de la garde (« Signature Verified Successfully » —
le recoup de lignée VERT, le kit recoupé byte-byte au coffre racine), composa le PV et
le zip de preuves [PV 1b4a40ba… + 9 319 o — au /archive/test du coffre + dépliés à
preuves-resignature-20261217/], porta LISTE + SIGNATURE au dépôt ENSEMBLE (règle 4 —
le commit ef86ab44 : .pub.pem ac6be798… inchangée byte-byte) avec l'entrée D307 au
registre des décisions et l'Entrée 600 au worklog. Les deux écarts nommés, jamais
habités : le retour vécut AU CHAT contre le /archive/test que nommait la consigne (la
session y déposa les pièces au retour) ; le bloc prêt-à-coller du PV porte la phrase de
l'ère 594 (« REPRISE recalée + UNE AJOUTÉE ») — D307 porte le vrai récit (TROIS
RECALÉES, AUCUNE AJOUTÉE), le PV demeure tel quel composé par le moteur. La prochaine
cérémonie vit à ta commande (l'écart renaît aussitôt les registres portés — la nature
du cycle, D280).
