# TRIADE — Spécification v2 · Specification v2

*Version 2.3.0 — 30 décembre 2026 (cinquième session, précisée en neuvième). La v2.3 est **éditoriale** : rien du format gelé ne change — elle dit la **continuité d'identité** (déclaration de rotation pré-signée et ancrée, séquestre de la graine, entrées d'identité au journal, comparaison de domiciles), **nomme l'autorité de temps** (URL, racine épinglée par empreinte) et **gèle par vecteur les domaines d'identité signés** — leur orthographe historique (`triale-`) est dit et refusée à la correction. La v2.2 disait le second tiers d'ancrage.*

*Version 2.2.0 — 30 décembre 2026 (quatrième session). La v2.2 est **éditoriale** : rien du format gelé ne change — elle dit le **second tiers d'ancrage** (RFC 3161, l'autorité de temps), corrige la date de la première ancre (29/12/2026, 16:52 UTC, lue au reçu), reconnaît la **seconde implémentation** (§11) et dit le résidu de vue unique ; des **vecteurs adversariaux écrits indépendamment de la référence** complètent la suite gelée sans la toucher. La v2.1 disait l'ancrage chez un registre tel qu'il se pratique. La spécification du cœur TRIADE : journal chaîné, scellé et signé ; hachages à domaine séparé et JSON canonique RFC 8785 ; arbre de Merkle et divulgation sélective ; sessions IA à effacement par destruction de clé, titres scellés et certificat d'effacement ; reprise vérifiable ; export chiffré côté client et restauration qui rejoue les destructions ; ancrage chez un registre de transparence. En cas de divergence, la version française prévaut. L'implémentation de référence : `triade/` (Python 3.8+, aucune dépendance). Les chiffres cités viennent de `docs/manifeste-epreuves.json`, nés des harnais.*

*Version 2.3.0 — December 30, 2026 (fifth session, refined in the ninth). v2.3 is **editorial**: nothing of the frozen format changes — it tells **identity continuity** (the pre-signed, anchored rotation statement, the seed's escrow, the identity entries in the journal, the comparison of homes), **names the time authority** (URL, root pinned by fingerprint) and **freezes the signed identity domains by vector** — their historical spelling (`triale-`) is told and refused to correction. v2.2 told the second anchoring tier.*

*Version 2.2.0 — December 30, 2026 (fourth session). v2.2 is **editorial**: nothing of the frozen format changes — it tells the **second anchoring tier** (RFC 3161, the time authority), corrects the first anchor's date (29/12/2026, 16:52 UTC, read from the receipt), acknowledges the **second implementation** (§11) and states the split-view residue; **adversarial vectors written independently of the reference** complement the frozen suite without touching it. v2.1 told anchoring at a log as practised. The TRIADE core specification: chained, sealed and signed journal; domain-separated hashes and RFC 8785 canonical JSON; Merkle tree and selective disclosure; AI sessions erased by key destruction, sealed titles and erasure certificate; verifiable resume; client-side encrypted export and a restoration that replays destructions; anchoring at a transparency log. Should the two versions diverge, the French version prevails. The reference implementation: `triade/` (Python 3.8+, no dependency). The figures quoted come from `docs/manifeste-epreuves.json`, born of the harnesses.*

---

# VERSION FRANÇAISE

## 1. But et limites, dits d'abord

TRIADE est un journal d'état **append-only** : rien n'y se réécrit ni ne s'y supprime. Un journal append-only n'est pas inviolable par nature : qui possède le fichier peut le réécrire. La version 2 répond à cette objection par quatre couches, chacune avec sa limite dite :

| Couche | Ce qu'elle garantit | Ce qu'elle ne garantit pas |
|---|---|---|
| **Chaînage** (hachage à domaine séparé de chaque entrée vers la précédente) | Toute réécriture, réordonnancement, retrait ou insertion d'une entrée est détecté à la vérification | Une troncature de la queue (les dernières entrées) : une fin plus tôt est un état légitime — seul un ancrage externe la détecte |
| **Scellement signé** (manifeste Ed25519 par segment, racine de Merkle incluse) | La réécriture d'un segment scellé entier est détectée, pour peu que la **clé publique** soit conservée hors de la machine ; l'inclusion d'**une** entrée se prouve sans livrer le segment | Rien si la clé publique vit sur la même machine que le journal : l'attaquant la remplace avec le journal |
| **Ancrage externe** (publication de la tête hors de la machine — fichier hors de l'arbre de la Couche, sauvegarde chiffrée, registre de transparence) | Une réécriture ou une troncature **intégrale** est détectée en comparant la tête courante à l'ancre publiée | Rien si l'ancre n'est pas publiée hors de la machine |
| **Registre de transparence** (Sigstore Rekor) | Le hachage signé d'un manifeste vit dans un registre public, à ajout seul, dont le point de contrôle est signé et vérifiable de bout en bout par `triade verify --against-log` | Rien si le reçu n'est pas vérifié régulièrement ; la vérification des signatures ECDSA exige la bibliothèque `cryptography` |

**La règle qui en découle** : la clé publique et l'ancre vivent hors de la machine ; le lieu le plus fort est un registre tiers. Un journal sans ancre ni clé publique conservée ailleurs protège de la corruption et de la réécriture naïve, pas d'un attaquant qui possède la machine. Ceci est dit, non tu.

## 2. Format sur disque (format 2)

```
<domicile>/                      0700
  journal/
    FORMAT                      "TRIADE-2\n" — le marqueur du format
    seg-00000001.jl              segment : une entrée par ligne (JSON canonique + "\n")
    seg-00000002.jl              segment scellé : 0444, jamais réécrit
    manifests.jl                 les manifestes de scellement, chaînés, signés (racine de Merkle)
  keys/                          0700 — le SEUL endroit mutable du domicile ; JAMAIS sauvegardé
    identity.seed                graine Ed25519 (32 octets, 0600) — absente : journal non signé
    identity.pub                 clé publique Ed25519 (32 octets)
    kek.bin | kek.json           l'enveloppe des clés de session (fichier 0600, ou phrase secrète)
    sessions/<sid>.wrapped       clé de données de session, voilée par l'enveloppe (0600)
  anchors/rekor/seg-00000001.json   les reçus du registre de transparence (partent à la sauvegarde)
```

**Marqueur de format.** `journal/FORMAT` porte `TRIADE-<n>`. Un journal sans marqueur (format 1, TRIADE 1.0.x) se refuse par son nom à l'ouverture : rien ne le lit comme format 2, rien ne le « vérifie » à tort. Un journal append-only ne se migre pas — on ne re-hache pas une chaîne sans briser ses ancres ; un domicile de format 1 demeure vérifiable par TRIADE 1.0.x, et ce qui doit être gardé s'exporte et se restaure dans un domicile de format 2.

**Entrée** (une ligne, JSON canonique) :

```json
{"hash":"<H_dom entrée>","payload":{...},"prev":"<hachage de l'entrée 6>","seq":7,"stream":"system","ts":"2026-12-29T15:00:00.123456Z","type":"system.gesture"}
```

- `seq` : numéro strictement croissant, à partir de 1, sans trou. `ts` : horodatage UTC RFC 3339 (microsecondes). `type` : `espace.de.noms` (≤ 128 caractères) ; `stream` : le canal (`system`, `ai:<sid>`…). Une charge utile ne dépasse pas 4 Mio.
- **JSON canonique (RFC 8785, JCS)** : clés triées par unités de code UTF-16 (l'ordre d'ECMAScript, non celui des points de code), séparateurs compacts, UTF-8, chaînes sérialisées comme `JSON.stringify`. Le sous-ensemble accepté est I-JSON : les flottants sont refusés, les entiers au-delà de ±(2^53 − 1) sont refusés (ils voyagent en chaînes), les substituts isolés sont refusés. L'échantillon de la RFC §3.2.2 et un contrôle croisé avec le canonicaliseur ECMAScript sont des épreuves (`triade/tests/test_v2.py`).
- **Hachage** : `hash = H_dom("entry", UTF8(prev) ‖ UTF8(entrée_canonique_sans_hash))`, en hexadécimal ; la première entrée a `prev` = 64 zéros.

**Séparation de domaine.** Toute construction porte sa marque :

```
H_dom(tag, données) = SHA-256( UTF8("TRIADE-v2/") ‖ UTF8(tag) ‖ 0x00 ‖ données )
```

| tag | données |
|---|---|
| `entry` | `prev` ‖ entrée canonique sans `hash` |
| `manifest` | `prev_manifest` ‖ manifeste canonique sans `hash`, `sig`, `algo` |
| `merkle/leaf` | les 32 octets du hachage d'une entrée |
| `merkle/node` | les 32 octets du fils gauche ‖ ceux du fils droit |
| `merkle/empty` | vide |

Un hachage d'une sorte ne se présente jamais comme celui d'une autre, et aucun hachage TRIADE ne se confond avec un SHA-256 nu d'ailleurs. Les enregistrements de session portent la même séparation en donnée associée : `UTF8("TRIADE-v2/session/<sid>/<sorte>")`, où `<sorte>` vaut `meta`, `turn` ou `checkpoint`.

**Manifeste de scellement** (une ligne de `manifests.jl`) : `v (= 2), seg, first_seq, last_seq, first_hash, last_hash, entries, bytes, sha256 (du fichier segment), sealed_at, reason, prev_manifest, merkle_root, hash, sig, algo`. `hash = H_dom("manifest", prev_manifest ‖ corps)` ; `sig` est la signature Ed25519 des 32 octets de `hash` par la graine du domicile. Le segment scellé passe en 0444. Scellement automatique : 10 000 entrées ou 64 Mio par segment (réglables), ou manuel.

**Arbre de Merkle d'un segment.** Les feuilles sont, dans l'ordre du segment, `H_dom("merkle/leaf", hachage de l'entrée)` ; un nœud vaut `H_dom("merkle/node", gauche ‖ droite)` ; un niveau de longueur impaire voit son dernier nœud doublé ; la racine de l'arbre entre au manifeste signé. Un segment vide a la racine `H_dom("merkle/empty", "")`.

## 3. Sécurité de l'écriture (coupures et pannes)

1. **Verrou** : un `flock` exclusif sur `journal/.lock` autour de chaque écriture ; un seul rédacteur à la fois, les lecteurs ne verrouillent pas.
2. **Écriture** : la ligne entière est écrite en un seul `write`, puis `fsync` (mode `always`, par défaut ; `segment` ou `never` pour les journaux à faible enjeu).
3. **Queue coupée** : une dernière ligne sans `\n` final est une écriture interrompue — elle n'a jamais été une entrée. À l'ouverture, le fichier est ramené à la dernière entrée complète et le nombre d'octets rejetés est signalé. Ceci n'est pas une réécriture : rien de complet n'a été modifié.
4. **Enchaînement après scellement** : un segment actif vide, ouvert dans un nouveau processus, enchaîne sur le dernier hachage **scellé** — jamais sur zéro (le défaut de la v1.0.0, corrigé et couvert par une épreuve de régression).
5. **Panne brute** (SIGKILL, coupure d'alimentation) pendant l'écriture : à la reprise, le journal se vérifie intégralement et l'entrée suivante prend la suite — éprouvé à tout octet de coupure et sous SIGKILL réel.

## 4. Les sessions IA : chiffrement, effacement, et ce que l'effacement promet

Le journal ne supprime rien ; le droit à l'effacement s'obtient autrement.

- **Clé de données (SDK)** : 32 octets aléatoires par session. Seuls des **textes chiffrés** entrent au journal (ChaCha20-Poly1305, RFC 8439 ; nonce aléatoire de 12 octets par message ; donnée associée à domaine séparé par sorte d'enregistrement). Le **titre** d'une session est un nom de fichier : il entre au journal **scellé** (`meta`), comme les tours — jamais en clair. En clair demeurent seulement l'identifiant, les dates et les comptes.
- **Enveloppe (KEK)** : la SDK est voilée par une clé d'enveloppe et conservée dans `keys/sessions/<sid>.wrapped`, hors du journal. L'enveloppe est un fichier de 32 octets (0600) ou dérivée d'une phrase secrète (scrypt N = 2^17, r = 8, p = 1 ; repli PBKDF2-HMAC-SHA256 à 600 000 itérations). Elle ne vit jamais dans le journal ni dans un argument de ligne de commande.
- **Effacement** (`session destroy`) : le fichier `<sid>.wrapped` est écrasé de zéros puis retiré ; une entrée `session.key.destroyed` entre au journal — le **certificat d'effacement** : l'empreinte du matériel détruit, la méthode (`overwrite-then-unlink`), le nombre d'octets, la date, le système de fichiers du magasin de clés et le **risque de résidu** lu sur la machine : `none` (tmpfs), `low`, `copy-on-write` (btrfs, ZFS, superpositions de conteneurs), `flash` (SSD, eMMC, NVMe) ou `unknown`. Les entrées chiffrées restent — la chaîne demeure intacte —, leur contenu est illisible pour toujours.
- **Ce que l'effacement promet, et ne promet pas.** La destruction est cryptographiquement réelle : la clé ne vit plus nulle part où le système la lise. Sur un support à écriture différée ou à mémoire flash, l'écrasement peut laisser d'anciens octets dans des blocs libres : lisibles par qui examine le support physiquement, pas par le système. Une garantie physique demande un magasin de clés sur tmpfs, un effacement matériel, ou le chiffrement intégral du disque (LUKS) dont la clé change à l'effacement. Le certificat dit ce risque plutôt que de le taire ; `triade doctor` le répète.
- **La boucle de suppression se ferme.** Trois règles, chacune éprouvée : (1) un **export** ne porte jamais le magasin de clés (`keys_included: false` dans son en-tête) ; (2) la sauvegarde de la Couche (`zetaos-sync`) exclut `keys/**` par construction — aucun réglage ne la contourne ; (3) la **restauration** (`triade import`) écrit le journal et les manifestes seuls dans un domicile neuf, puis rejoue contre tout magasin de clés restauré d'ailleurs les **certificats de destruction du journal courant**, qui fait foi : une clé revenue d'une sauvegarde antérieure à l'effacement est retirée de nouveau. L'épreuve : sauvegarde complète avant l'effacement, destruction, restauration — la session demeure illisible.

## 5. La reprise vérifiable

`session resume <sid>` rejoue le journal dans l'ordre, déchiffre les tours et le dernier bloc de reprise, puis **vérifie la chaîne** : la réponse porte l'état, les tours, le numéro et le hachage de la dernière entrée rejouée, et le verdict d'intégrité. Un appelant qui relit un journal altéré le sait. Les blocs de reprise (`session.checkpoint`) sont chiffrés comme les tours et portent l'état du moteur (modèle, contexte, résumé).

## 6. Export et restauration

`triade export --out F --encrypt` écrit un paquet : en-tête (comptes, ancre, `keys_included: false`), puis les entrées et les manifestes, chiffrés (ChaCha20-Poly1305, clé dérivée de la phrase secrète par scrypt N = 2^17, l'en-tête comme donnée associée). La sauvegarde distante ne voit que du chiffré ; `export --check` vérifie que le journal courant contient toujours la tête de l'export.

`triade import --from EXPORT --to DOMICILE [--keys MAGASIN]` vérifie les chaînes de l'export **avant toute écriture** (une chaîne brisée n'écrit rien), refuse un domicile non vide, écrit le marqueur de format, les segments (scellés en 0444) et les manifestes, rejoue les destructions (§4), puis vérifie le journal restauré contre l'ancre de l'export — la clé publique attendue vient de l'ancre quand le domicile restauré ne porte aucune clé.

## 7. La divulgation sélective

`triade proof <seq>` écrit : l'entrée, son **chemin d'inclusion de Merkle** (O(log n) hachages), le manifeste signé de son segment et la chaîne des hachages de manifestes. `triade verify-proof FICHIER --pubkey CLÉ` recalcule le hachage de l'entrée, remonte le chemin jusqu'à la racine, recalcule le hachage du manifeste et vérifie sa signature **contre une clé publique attendue** : sans clé attendue, la preuve n'est liée à aucune identité et le verdict le dit. Un auditeur vérifie ainsi l'acte d'un agent sans lire le reste du journal — la taille d'une preuve croît en O(log n), le segment ne part pas.

## 8. L'ancrage chez un tiers

`triade anchor --rekor URL` dépose le hachage signé du dernier manifeste au registre de transparence (type `hashedrekord` : le condensé SHA-512 du hachage de manifeste, la signature du porteur, la clé publique qui la vérifie — **aucun contenu du journal**). **La variante exigée des clés Ed25519 par le registre est Ed25519ph** (RFC 8032 §5.1, préhachée sur SHA-512) : le dépôt signe le même hachage de manifeste en Ed25519ph quand le scellé du journal lui-même demeure en Pure Ed25519 — l'un et l'autre attestent le même hachage. Le reçu (indice, horodatage d'intégration, preuve d'inclusion, estampille signée) vit à `anchors/rekor/seg-XXXXXXXX.json` ; la clé publique du registre est **épinglée par empreinte publiée** (`docs/ancres-projet/rekor-cle-*.pem`, au dépôt et à ses sorties) — jamais présumée au premier usage — et se remplace à la main.

**Le second tiers — l'autorité de temps (RFC 3161).** Un registre dit « ceci fut déposé » ; une autorité de temps dit « ceci existait à tel instant, signé par un tiers qui ne dépend pas du registre ». `triade anchor --tsa URL [--tsa-root CERT]` dépose l'empreinte SHA-256 du hachage du dernier manifeste (aucun contenu) ; le jeton reçu (un SignedData CMS) est **analysé en Python pur** : empreinte comparée, **nonce** vérifié (un jeton répondant à une autre requête — un rejeu — est refusé), politique et heure lues, signataire trouvé parmi les certificats du jeton, **racine comparée à la racine épinglée par empreinte** (aucune racine n'est présumée : sans racine épinglée, le reçu se consigne et la confiance ne se présume pas), attributs signés (type de contenu, messageDigest) recalculés ; la signature du jeton et la chaîne sont vérifiées quand la bibliothèque `cryptography` est là et dites « non vérifiées » sur la voie Python pur. Le reçu vit à `anchors/tsa/seg-XXXXXXXX.json` et se prouve par `triade verify --against-tsa REÇU`. **Le résidu de vue unique, dit** : un registre seul peut montrer deux états à deux clients ; l'horloge signée d'un tiers indépendant rend la supercherie **détectable**, elle ne l'empêche pas. Seul le protocole https est accepté (http sur la boucle locale, pour les épreuves). Une entrée déjà déposée (le même manifeste) rend un 409 : l'entrée se relit par son identifiant, le dépôt ne se double pas.

`triade verify --against-log REÇU` ne croit rien sur parole : l'entrée est relue au registre ; son hachage est comparé au manifeste ; la preuve d'inclusion (RFC 9162) est recalculée jusqu'à la racine ; la racine est rattachée à un **point de contrôle signé** (l'enveloppe jointe à la preuve, sinon une preuve de cohérence jusqu'au point de contrôle courant) ; la signature du point de contrôle et l'estampille signée de l'entrée sont vérifiées à la clé du registre. Chaque contrôle se nomme. Le vérificateur fut éprouvé **en lecture seule contre le registre public** (rekor.sigstore.dev) : points de contrôle signés de quatre unités, preuves d'inclusion et estampilles signées d'entrées réelles se vérifient. **Les soumissions publiques sont faites** : le journal du projet ZetaOS lui-même s'y ancre depuis le 29/12/2026 (16:52 UTC au premier reçu ; indices 4631855685, 4632706814 et 4634328131), les reçus éprouvés de bout en bout — en ligne par les deux implantations du cœur, et **hors ligne** : le reçu porte ses propres preuves (hachage, inclusion, enveloppe de point de contrôle, estampille signée), qui se vérifient à la clé du registre épinglée, sans jamais relire le registre (`triade-rs verify-receipt --receipt REÇU`). La soumission fut éprouvée contre un registre local aux clés réelles avant le geste public.

Sur la voie Python pur (sans la bibliothèque `cryptography`), les signatures ECDSA du registre ne se vérifient pas : l'inclusion et la cohérence se recalculent, les signatures se disent « non vérifiées ». La production pose la bibliothèque ; **la voie Rust les vérifie toujours** (`p256`, sans condition).

**L'autorité de temps est nommée.** L'autorité utilisée par le projet est FreeTSA (`https://freetsa.org/tsr`) ; sa racine est **épinglée par empreinte** SHA-256 `a6379e7cecc05faa3cbf076013d745e327bbbaa38c0b9af22469d4701d18aabc` (certificat publié à `docs/ancres-projet/tsa/`), jamais présumée : `--tsa-root` la pose, `verify --against-tsa` la vérifie. À chaque sortie, l'ancre du journal et le jeton de l'autorité sont publiés avec la sortie (indice au registre, horodatage), et l'intégration continue **revérifie en ligne** les reçus publiés. La signature reste le geste de l'atelier ; la vérification ne l'est pas.

**La continuité d'identité.** La clef d'identité signe, de son vivant, une déclaration de rotation (`triade identity statement --project NOM [--to CLEF]`, type `triale-rotation-statement/v1`, domaine `triale-rotation-v1` (orthographe historique, **GELÉE** : ces octets sont signés dans la déclaration de rotation ancrée au registre et chez l'autorité de temps — les « corriger » casserait cette signature et diviserait les implantations ; `conformity/vectors/identity.json` les épingle octet pour octet, et la suite refuse la forme « triade- » ; tout domaine nouveau s'écrira `triade-`)) : aucune clef ne la remplace sans une déclaration qu'elle signe et ancre. `triade identity revoke --to CLEF` écrit la déclaration au domicile et l'entrée `identity.rotation` au journal ; `triade identity verify` éprouve, sans aucun secret, la déclaration, le reçu du registre et le reçu de l'autorité de temps. `triade identity escrow --out-dir DIR` partage la graine en n morceaux (Shamir sur GF(2^8), seuil k), hors du domicile ; `triade identity restore MORCEAUX… --expect-pubkey FICHIER` reconstruit la clef et refuse toute clef autre que la clef publiée. **Les entrées d'identité.** La liaison entre la clef d'identité (longue durée) et la clef de scellement vit dans le JOURNAL, jamais dans un champ du manifeste — le format 2 reste intact. Quatre types d'entrées, schéma versionné (`schema: 1`) et canonique, chacune signée Ed25519 (domaine `triale-identity-entry-v1`) par la clef d'identité qui se nomme dans l'entrée (`signed_by`, `sig`) : `identity.genesis` (à `triade init` : `seal_pub`, `issued`, la règle — à la naissance identité et scellement sont une seule clef), `identity.authorization` (la capacité de rotation pré-signée, ancrée : `statement_hash`, `log_index`, `time_authority`), `identity.rotation` (`old_pub` = `signed_by`, `new_pub`, `reason`, `issued`, `authorization` = l'empreinte de l'autorisation), `identity.revocation` (`reason`, `issued`). `triade identity compare --home A --also-home B` compare des domiciles d'une même identité, sans secret : une seule chaîne de manifestes (**consistent**), ou, au premier manifeste qui diverge à la même position, **equivocation** — dite `anchored` quand un reçu du registre ou de l'autorité de temps ancre l'une des branches, donc prouvable à un tiers ; deux clefs distinctes : **different-identities**. `triade identity continuity` rend, sans secret, le verdict du journal : **linked** (chaque rotation signée par la clef courante et précédée de son autorisation), **unlinked** (rotation sans autorisation préalable ou signée d'une autre clef — nommée, jamais tue), **revoked**, **none** (journal d'avant la règle). **Le domicile durable** : `triade init --home` refuse (code 3) un chemin éphémère (`/tmp`, `/var/tmp`, `/dev/shm`, `/run`) — `--allow-ephemeral` l'assume et le consigne (`home.ephemeral`) ; `triade identity status` et `zetaos-doctor` disent la durabilité. Épreuves propres : `tests/test_identity.py`.

`triade anchor --out FICHIER` écrit l'ancre (tête, hachage du dernier manifeste, clé publique, verdict) et **refuse un fichier intérieur au domicile** : une ancre gardée auprès du journal ne protège de rien. La Couche la pose hors de son arbre (`~/ZetaOS-ancres`) et la sauvegarde chiffrée emporte les reçus du registre.

## 9. La voie Python pur

Le cœur tient deux voies aux octets identiques : les implémentations de référence en Python pur (RFC 8032, RFC 8439, RFC 5869) et, quand la bibliothèque `cryptography` est présente, la primitive accélérée. **La voie Python pur n'est pas à temps constant** : l'arithmétique entière de l'interpréteur, la vérification Ed25519 et le Poly1305 suivent des chemins dont la durée dépend des données. Elle est le repli des machines sans bibliothèque et le référentiel des vecteurs, pas la voie de production ; `triade doctor` nomme la voie active et signale la voie pure. La voie se choisit par `--backend` (un argument explicite), jamais par l'environnement : un réglage de sécurité ne se laisse pas à la portée d'une variable qu'un autre processus poserait.

## 10. Budget volumétrique — protocole publié, environnement publié

La mesure (`tools/bench-triade.py`, résultat dans `docs/bench-triade.json`) : un domicile neuf, 2 000 entrées d'un geste système type (≈ 200 octets de charge utile), `fsync` à chaque écriture, trois passes, la médiane ; puis la vérification intégrale ; puis 200 tours chiffrés de 2 Kio. L'environnement de la mesure est consigné avec elle.

| Mesure (atelier du 29/12/2026 : Debian 13, Python 3.12, `cryptography`, système de fichiers superposé) | Valeur |
|---|---|
| Entrées par seconde, `fsync` à chaque écriture | 8 913 |
| Entrées par seconde, voie Rust (`triade-rs bench-write`), même protocole, même disque | 101 018 |
| Vérification | 21 953 entrées par seconde |
| Octets par entrée (geste type) | 519 |
| Tours de session chiffrés (2 Kio, `fsync`) | 82 par seconde |

Les chiffres de la spécification v1 (≈ 14 000 entrées/s, ≈ 39 000 vérifications/s, ≈ 310 octets, ≈ 120 tours/s, « atelier, Python 3.12 ») ne portaient ni protocole ni fiche d'environnement : ils sont retirés. Les chiffres ci-dessus sont ceux du fichier de mesure `docs/bench-triade.json`, qui porte son environnement ; la mesure court sur un système de fichiers **superposé** (overlay) de conteneur : un disque nu peut différer, la mesure se recommence là où elle compte.

## 11. Ce que la v2 n'est pas

- **Pas une console** : la console d'audit `zeta-console` est un paquet séparé et optionnel, client du chemin de lecture ; le cœur ne dépend d'aucun moteur web (SBOM vérifié).
- Pas un service réseau : `triade` est une bibliothèque et une ligne de commande ; le service systemd de la Couche ZetaOS l'appelle.
- Pas une base de données : un index dérivé (reconstructible depuis le journal) pourra s'ajouter ; le journal reste la source de vérité.
- Pas une protection contre un attaquant qui possède la machine **et** le lieu de l'ancre : elle n'existe pas ; le registre de transparence en est la limite assumée — un registre public ne s'efface pas.
- Pas une seule implémentation : la seconde lecture existe — `triade-rs` (Rust) **tient la suite gelée**, **porte la voie d'écriture à l'identique** (la référence vérifie ses journaux, et réciproquement) et sert, en lecture seule et sans clé, les mêmes outils que `triade-mcp`, avec un verdict identique ; les vecteurs (RFC 8032, 8439, 5869, 8785, les vecteurs de Merkle et de domaine, complétés des vecteurs adversariaux écrits indépendamment et des vecteurs d'identité — les domaines `triale-` épinglés octet pour octet, une orthographe historique signée et ancrée que la suite refuse de « corriger ») sont publiés pour qu'une implantation tierce (Go) naisse de la spécification seule.
- Pas une protection contre la **vue unique** d'un registre : le second tiers (l'autorité de temps, §8) rend la supercherie détectable, elle ne l'empêche pas ; et le journal du projet lui-même a vécu la **perte de sa graine d'identité** avec un atelier recyclé — les clés ne quittent jamais la machine, par conception ; les ancres passées restent vérifiables au registre, une identité nouvelle se fonde et se publie, la rotation se consigne.
- Pas un effacement des **métadonnées** : types, horodatages et identifiants de session restent lisibles (la chaîne l'exige) et sont des données personnelles — dit au modèle de menace v1.3, avec la politique de rétention qui demeure à écrire.

---

# ENGLISH VERSION

## 1. Purpose and limits, stated first

TRIADE is an **append-only** state journal: nothing is rewritten or deleted. An append-only journal is not tamper-proof by nature: whoever holds the file can rewrite it. Version 2 answers that objection with four layers, each with its stated limit:

| Layer | What it guarantees | What it does not guarantee |
|---|---|---|
| **Chaining** (a domain-separated hash of each entry onto the previous one) | Any rewriting, reordering, removal or insertion of an entry is detected at verification | Truncation of the tail (the last entries): an earlier end is a legitimate state — only an external anchor detects it |
| **Signed sealing** (an Ed25519 manifest per segment, Merkle root included) | The rewriting of a whole sealed segment is detected, provided the **public key** is kept outside the machine; the inclusion of **one** entry is proven without delivering the segment | Nothing if the public key lives on the same machine as the journal: the attacker replaces it with the journal |
| **External anchoring** (the head published outside the machine — a file off the Layer's tree, the encrypted backup, a transparency log) | A **whole** rewrite or truncation is detected by comparing the current head to the published anchor | Nothing if the anchor is not published outside the machine |
| **Transparency log** (Sigstore Rekor) | The signed hash of a manifest lives in a public, append-only log whose checkpoint is signed and verifiable end to end by `triade verify --against-log` | Nothing if the receipt is not verified regularly; ECDSA signature verification requires the `cryptography` library |

**The resulting rule**: the public key and the anchor live outside the machine; the strongest place is a third-party log. A journal without an anchor nor a public key kept elsewhere protects against corruption and naive rewriting, not against an attacker holding the machine. This is said, not hidden.

## 2. On-disk format (format 2)

```
<home>/                         0700
  journal/
    FORMAT                      "TRIADE-2\n" — the format marker
    seg-00000001.jl             segment: one entry per line (canonical JSON + "\n")
    seg-00000002.jl             sealed segment: 0444, never rewritten
    manifests.jl                the sealing manifests, chained, signed (Merkle root)
  keys/                         0700 — the home's ONLY mutable place; NEVER backed up
    identity.seed               Ed25519 seed (32 bytes, 0600) — absent: unsigned journal
    identity.pub                Ed25519 public key (32 bytes)
    kek.bin | kek.json          the session key envelope (0600 file, or passphrase)
    sessions/<sid>.wrapped      the session data key, wrapped by the envelope (0600)
  anchors/rekor/seg-00000001.json   the transparency log's receipts (leave with the backup)
```

**Format marker.** `journal/FORMAT` holds `TRIADE-<n>`. A journal without a marker (format 1, TRIADE 1.0.x) is refused by name at open: nothing reads it as format 2, nothing "verifies" it wrongly. An append-only journal is not migrated — a chain is not re-hashed without breaking its anchors; a format 1 home stays verifiable by TRIADE 1.0.x, and what must be kept is exported and restored into a format 2 home.

**Entry** (one line, canonical JSON):

```json
{"hash":"<H_dom entry>","payload":{...},"prev":"<hash of entry 6>","seq":7,"stream":"system","ts":"2026-12-29T15:00:00.123456Z","type":"system.gesture"}
```

- `seq`: strictly increasing from 1, without a gap. `ts`: RFC 3339 UTC timestamp (microseconds). `type`: a `name.space` (≤ 128 characters); `stream`: the channel (`system`, `ai:<sid>`…). A payload does not exceed 4 MiB.
- **Canonical JSON (RFC 8785, JCS)**: keys sorted by UTF-16 code units (ECMAScript's order, not code points), compact separators, UTF-8, strings serialised as `JSON.stringify` does. The accepted subset is I-JSON: floats are refused, integers beyond ±(2^53 − 1) are refused (they travel as strings), lone surrogates are refused. The RFC §3.2.2 sample and a cross-check with the ECMAScript canonicalizer are trials (`triade/tests/test_v2.py`).
- **Hash**: `hash = H_dom("entry", UTF8(prev) ‖ UTF8(canonical entry without hash))`, hexadecimal; the first entry has `prev` = 64 zeros.

**Domain separation.** Every construction carries its tag:

```
H_dom(tag, data) = SHA-256( UTF8("TRIADE-v2/") ‖ UTF8(tag) ‖ 0x00 ‖ data )
```

| tag | data |
|---|---|
| `entry` | `prev` ‖ canonical entry without `hash` |
| `manifest` | `prev_manifest` ‖ canonical manifest without `hash`, `sig`, `algo` |
| `merkle/leaf` | the 32 bytes of an entry's hash |
| `merkle/node` | the 32 bytes of the left child ‖ those of the right child |
| `merkle/empty` | empty |

A hash of one kind never poses as that of another, and no TRIADE hash is confused with a bare SHA-256 from anywhere else. Session records carry the same separation as associated data: `UTF8("TRIADE-v2/session/<sid>/<kind>")`, where `<kind>` is `meta`, `turn` or `checkpoint`.

**Sealing manifest** (one line of `manifests.jl`): `v (= 2), seg, first_seq, last_seq, first_hash, last_hash, entries, bytes, sha256 (of the segment file), sealed_at, reason, prev_manifest, merkle_root, hash, sig, algo`. `hash = H_dom("manifest", prev_manifest ‖ body)`; `sig` is the Ed25519 signature of the 32 bytes of `hash` by the home's seed. The sealed segment becomes 0444. Automatic sealing: 10,000 entries or 64 MiB per segment (adjustable), or manual.

**Merkle tree of a segment.** The leaves are, in segment order, `H_dom("merkle/leaf", entry hash)`; a node is `H_dom("merkle/node", left ‖ right)`; a level of odd length sees its last node doubled; the tree's root enters the signed manifest. An empty segment has root `H_dom("merkle/empty", "")`.

## 3. Write safety (cuts and failures)

1. **Lock**: an exclusive `flock` on `journal/.lock` around every write; a single writer at a time, readers do not lock.
2. **Write**: the whole line is written in one `write`, then `fsync` (mode `always`, the default; `segment` or `never` for low-stakes journals).
3. **Torn tail**: a last line without its final `\n` is an interrupted write — it never was an entry. At open, the file is brought back to the last complete entry and the rejected byte count is reported. This is not a rewrite: nothing complete was changed.
4. **Chaining after a seal**: an empty active segment, opened in a new process, chains onto the last **sealed** hash — never onto zero (the v1.0.0 defect, fixed and covered by a regression trial).
5. **Brutal failure** (SIGKILL, power loss) during a write: on recovery, the journal verifies entirely and the next entry takes the sequence — proven at every cut offset and under a real SIGKILL.

## 4. AI sessions: encryption, erasure, and what erasure promises

The journal deletes nothing; the right to erasure is obtained otherwise.

- **Data key (SDK)**: 32 random bytes per session. Only **ciphertexts** enter the journal (ChaCha20-Poly1305, RFC 8439; a random 12-byte nonce per message; associated data separated by record kind). A session's **title** is a file name: it enters the journal **sealed** (`meta`), like the turns — never in the clear. Only the id, dates and counts stay in the clear.
- **Envelope (KEK)**: the SDK is wrapped by an envelope key and kept in `keys/sessions/<sid>.wrapped`, outside the journal. The envelope is a 32-byte file (0600) or derived from a passphrase (scrypt N = 2^17, r = 8, p = 1; PBKDF2-HMAC-SHA256 at 600,000 iterations as a fallback). It never lives in the journal nor in a command-line argument.
- **Erasure** (`session destroy`): the `<sid>.wrapped` file is overwritten with zeros then removed; a `session.key.destroyed` entry enters the journal — the **erasure certificate**: the fingerprint of the destroyed material, the method (`overwrite-then-unlink`), the byte count, the date, the key store's filesystem and the **residue risk** read on the machine: `none` (tmpfs), `low`, `copy-on-write` (btrfs, ZFS, container overlays), `flash` (SSD, eMMC, NVMe) or `unknown`. The encrypted entries stay — the chain stays intact — their content is unreadable forever.
- **What erasure promises, and does not.** The destruction is cryptographically real: the key no longer lives anywhere the system reads it. On a copy-on-write or flash medium, the overwrite may leave old bytes in free blocks: readable by whoever examines the medium physically, not by the system. A physical guarantee asks for a key store on tmpfs, hardware erasure, or full-disk encryption (LUKS) whose key changes at erasure. The certificate states this risk rather than hiding it; `triade doctor` repeats it.
- **The erasure loop closes.** Three rules, each proven: (1) an **export** never carries the key store (`keys_included: false` in its header); (2) the Layer's backup (`zetaos-sync`) excludes `keys/**` by construction — no setting goes around it; (3) the **restoration** (`triade import`) writes only the journal and the manifests into a fresh home, then replays against any key store restored from elsewhere the **destruction certificates of the current journal**, which rules: a key come back from a backup older than the erasure is removed again. The trial: a full backup before the erasure, destruction, restoration — the session stays unreadable.

## 5. Verifiable resume

`session resume <sid>` replays the journal in order, decrypts the turns and the last resume block, then **verifies the chain**: the answer carries the state, the turns, the seq and hash of the last replayed entry, and the integrity verdict. A caller reading an altered journal knows it. Resume blocks (`session.checkpoint`) are encrypted like the turns and carry the engine state (model, context, summary).

## 6. Export and restoration

`triade export --out F --encrypt` writes a bundle: a header (counts, anchor, `keys_included: false`), then the entries and manifests, encrypted (ChaCha20-Poly1305, key derived from the passphrase by scrypt N = 2^17, the header as associated data). The remote backup sees ciphertext only; `export --check` verifies the current journal still carries the export's head.

`triade import --from EXPORT --to HOME [--keys STORE]` verifies the export's chains **before any write** (a broken chain writes nothing), refuses a non-empty home, writes the format marker, the segments (sealed ones 0444) and the manifests, replays the destructions (§4), then verifies the restored journal against the export's anchor — the expected public key comes from the anchor when the restored home holds no key.

## 7. Selective disclosure

`triade proof <seq>` writes: the entry, its **Merkle inclusion path** (O(log n) hashes), the signed manifest of its segment and the chain of manifest hashes. `triade verify-proof FILE --pubkey KEY` recomputes the entry's hash, climbs the path to the root, recomputes the manifest's hash and verifies its signature **against an expected public key**: without an expected key, the proof binds to no identity and the verdict says so. An auditor thus verifies one agent's act without reading the rest of the journal — a proof's size grows in O(log n), the segment does not leave.

## 8. Third-party anchoring

`triade anchor --rekor URL` lays the signed hash of the last manifest at the transparency log (type `hashedrekord`: the SHA-512 digest of the manifest hash, the holder's signature, the public key verifying it — **no journal content**). **The variant the log requires of Ed25519 keys is Ed25519ph** (RFC 8032 §5.1, prehashed over SHA-512): the submission signs the same manifest hash in Ed25519ph while the journal's own seal remains Pure Ed25519 — both attest the same hash. The receipt (index, integration time, inclusion proof, signed timestamp) lives at `anchors/rekor/seg-XXXXXXXX.json`; the log's public key is **pinned by published fingerprint** (`docs/ancres-projet/rekor-cle-*.pem`, in the repository and its releases) — never presumed at first use — and replaced by hand.

**The second tier — the time authority (RFC 3161).** A log says "this was laid"; a time authority says "this existed at that instant, signed by a party that does not depend on the log". `triade anchor --tsa URL [--tsa-root CERT]` lays the SHA-256 imprint of the last manifest's hash (no content); the token received (a CMS SignedData) is **parsed in pure Python**: imprint compared, **nonce** verified (a token answering another request — a replay — is refused), policy and time read, signer found among the token's certificates, **root compared to the root pinned by fingerprint** (no root is presumed: without a pinned root, the receipt is recorded and trust is not presumed), signed attributes (content type, messageDigest) recomputed; the token's signature and the chain are verified when the `cryptography` library is present and said "not verified" on the pure-Python route. The receipt lives at `anchors/tsa/seg-XXXXXXXX.json` and is proven by `triade verify --against-tsa RECEIPT`. **The split-view residue, stated**: a lone log may show two states to two clients; the signed clock of an independent party makes the deception **detectable**, it does not prevent it. Only https is accepted (http on the loopback, for the trials). An already-laid entry (the same manifest) yields a 409: the entry is re-read by its identifier, the laying is not doubled.

`triade verify --against-log RECEIPT` believes nothing on faith: the entry is re-read at the log; its hash is compared to the manifest; the inclusion proof (RFC 9162) is recomputed up to the root; the root is bound to a **signed checkpoint** (the envelope joined to the proof, else a consistency proof up to the current checkpoint); the checkpoint signature and the entry's signed timestamp are verified with the log's key. Every check is named. The verifier was proven **read-only against the public log** (rekor.sigstore.dev): signed checkpoints of four shards, inclusion proofs and signed timestamps of real entries verify. **The public submissions are done**: the ZetaOS project's own journal has anchored there since 29/12/2026 (16:52 UTC at the first receipt; indices 4631855685, 4632706814 and 4634328131), the receipts proven end to end — online by both core implementations, and **offline**: the receipt carries its own proofs (hash, inclusion, checkpoint envelope, signed timestamp), verified with the log's pinned key, never re-reading the log (`triade-rs verify-receipt --receipt RECEIPT`). Submission was proven against a local log with real keys before the public gesture.

On the pure-Python route (no `cryptography` library), the log's ECDSA signatures are not verified: inclusion and consistency are recomputed, the signatures are said "unverified". Production lays the library; **the Rust route verifies them always** (`p256`, unconditionally).

**The time authority is named.** The authority the project uses is FreeTSA (`https://freetsa.org/tsr`); its root is **pinned by fingerprint** SHA-256 `a6379e7cecc05faa3cbf076013d745e327bbbaa38c0b9af22469d4701d18aabc` (certificate published under `docs/ancres-projet/tsa/`), never presumed: `--tsa-root` lays it, `verify --against-tsa` checks it. At every release, the journal's anchor and the authority's token are published with the release (log index, time-stamp), and continuous integration **verifies the published receipts online again**. Signing remains the workshop's gesture; verification does not.

**Identity continuity.** The identity key signs, while it lives, a rotation statement (`triade identity statement --project NAME [--to KEY]`, type `triale-rotation-statement/v1`, domain `triale-rotation-v1` (a historical spelling, **FROZEN**: these bytes are signed in the rotation statement anchored at the log and at the time authority — "correcting" them would break that signature and split the implementations; `conformity/vectors/identity.json` pins them byte for byte, and the suite refuses the form "triade-"; any new domain will be written "triade-")): no key replaces it without a statement it signs and anchors. `triade identity revoke --to KEY` writes the statement in the home and the `identity.rotation` entry in the journal; `triade identity verify` proves, with no secret at all, the statement, the log receipt and the time authority's receipt. `triade identity escrow --out-dir DIR` splits the seed into n shares (Shamir over GF(2^8), threshold k), outside the home; `triade identity restore SHARES… --expect-pubkey FILE` rebuilds the key and refuses any key other than the published one. **The identity entries.** The binding between the (long-lived) identity key and the sealing key lives in the JOURNAL, never in a manifest field — format 2 stays intact. Four entry types, a versioned (`schema: 1`), canonical schema, each Ed25519-signed (domain `triale-identity-entry-v1`) by the identity key naming itself in the entry (`signed_by`, `sig`): `identity.genesis` (at `triade init`: `seal_pub`, `issued`, the rule — at birth identity and sealing are one key), `identity.authorization` (the pre-signed, anchored rotation capacity: `statement_hash`, `log_index`, `time_authority`), `identity.rotation` (`old_pub` = `signed_by`, `new_pub`, `reason`, `issued`, `authorization` = the authorization's fingerprint), `identity.revocation` (`reason`, `issued`). `triade identity compare --home A --also-home B` compares homes of one identity, with no secret: one manifest chain (**consistent**), or, at the first manifest that diverges at the same position, **equivocation** — stated `anchored` when a receipt from the log or the time authority anchors one of the branches, hence provable to a third party; two distinct keys: **different-identities**. `triade identity continuity` returns, with no secret, the journal's verdict: **linked** (every rotation signed by the current key and preceded by its authorization), **unlinked** (a rotation without prior authorization or signed by another key — named, never silenced), **revoked**, **none** (a journal from before the rule). **The durable home**: `triade init --home` refuses (code 3) an ephemeral path (`/tmp`, `/var/tmp`, `/dev/shm`, `/run`) — `--allow-ephemeral` assumes it and records it (`home.ephemeral`); `triade identity status` and `zetaos-doctor` tell the durability. Trials of its own: `tests/test_identity.py`.

`triade anchor --out FILE` writes the anchor (head, last manifest hash, public key, verdict) and **refuses a file inside the home**: an anchor kept beside the journal protects nothing. The Layer lays it outside its tree (`~/ZetaOS-ancres`), and the encrypted backup carries the log's receipts.

## 9. The pure-Python route

The core holds two routes with identical bytes: the pure-Python reference implementations (RFC 8032, RFC 8439, RFC 5869) and, when the `cryptography` library is present, the accelerated primitive. **The pure-Python route is not constant-time**: the interpreter's integer arithmetic, Ed25519 verification and Poly1305 follow paths whose duration depends on the data. It is the fallback of machines without the library and the reference of the vectors, not the production route; `triade doctor` names the active route and flags the pure one. The route is chosen with `--backend` (an explicit argument), never through the environment: a security setting is not left within reach of a variable another process could set.

## 10. Volume budget — a published protocol, a published environment

The measurement (`tools/bench-triade.py`, result in `docs/bench-triade.json`): a fresh home, 2,000 entries of a typical system gesture (≈ 200 bytes of payload), `fsync` on every write, three passes, the median; then the full verification; then 200 encrypted turns of 2 KiB. The measurement's environment is recorded with it.

| Measure (workshop of 29/12/2026: Debian 13, Python 3.12, `cryptography`, overlay filesystem) | Value |
|---|---|
| Entries per second, `fsync` on every write | 8,913 |
| Entries per second, Rust route (`triade-rs bench-write`), same protocol, same disk | 101,018 |
| Verification | 21,953 entries per second |
| Bytes per entry (typical gesture) | 519 |
| Encrypted session turns (2 KiB, `fsync`) | 82 per second |

The specification v1's figures (≈ 14,000 entries/s, ≈ 39,000 verifications/s, ≈ 310 bytes, ≈ 120 turns/s, "workshop, Python 3.12") carried neither protocol nor environment sheet: they are withdrawn. The figures above are those of the measurement file `docs/bench-triade.json`, which carries its environment; the measure runs on a container's **overlay** filesystem: a bare disk may differ, and the measure is taken again where it matters.

## 11. What v2 is not

- **Not a console**: the `zeta-console` audit console is a separate, optional package, a client of the read path; the core depends on no web engine (SBOM checked).
- Not a network service: `triade` is a library and a command line; the ZetaOS Layer's systemd service calls it.
- Not a database: a derived index (rebuildable from the journal) may be added; the journal remains the source of truth.
- Not a protection against an attacker holding the machine **and** the anchor's location: none exists; the transparency log is the assumed limit — a public log is not erased.
- Not a single implementation: the second reading exists — `triade-rs` (Rust) **holds the frozen suite**, **ports the write path identically** (the reference verifies its journals, and conversely) and serves, read-only and keyless, the same tools as `triade-mcp`, with an identical verdict; the vectors (RFC 8032, 8439, 5869, 8785, the Merkle and domain vectors, complemented by the adversarial vectors written independently and by the identity vectors — the `triale-` domains pinned byte for byte, a historical spelling signed and anchored, which the suite refuses to "correct") are published so that a third-party implementation (Go) is born from the specification alone.
- Not a protection against a log's **split view**: the second tier (the time authority, §8) makes the deception detectable, it does not prevent it; and the project's own journal lived the **loss of its identity seed** with a recycled workshop — keys never leave the machine, by design; the past anchors stay verifiable at the log, a new identity is founded and published, the rotation is recorded.
- Not an erasure of the **metadata**: types, timestamps and session ids stay readable (the chain requires it) and are personal data — stated in threat model v1.3, with the retention policy that remains to be written.
