# QUICKSTART — Première preuve vérifiée en cinq minutes · First verified proof in five minutes

*(bilingue ; en cas de divergence, la version française prévaut · bilingual; should the two versions diverge, the French version prevails)*

**FR — Ce que vous allez faire.** Initialiser un journal TRIADE, y écrire trois actes, sceller, vérifier, puis **extraire la preuve d'un seul acte et la faire vérifier par un tiers qui ne possède ni le journal ni aucune clé**. Ensuite, altérer un octet du journal scellé et regarder le vérificateur le nommer. Aucune dépendance : Python 3.12+ seul suffit (la voie Python pur). Les commandes se copient telles quelles ; le chronomètre en tête de chaque étape est celui d'une machine ordinaire (deux cœurs, disque superposé).

**EN — What you will do.** Initialise a TRIADE journal, write three acts into it, seal, verify, then **extract the proof of one act alone and have it verified by a third party holding neither the journal nor any key**. Then alter one byte of the sealed journal and watch the verifier name it. No dependency: Python 3.12+ alone suffices (the pure-Python route). The commands copy as they are; the stopwatch at each step's head is that of an ordinary machine (two cores, overlay disk).

---

## 0:00 — Ouvrir le paquet · Open the bundle

```bash
cd ZetaOS-triade-public-v1.6        # le dossier décompressé · the unzipped folder
export PYTHONPATH=triade            # le cœur est un paquet Python sans dépendance · the core is a dependency-free Python package
python3 -m triade --help | head -5  # la ligne de commande répond · the command line answers
```

## 0:20 — Initialiser un domicile · Initialise a home

Un **domicile** (`--home`) est un dossier : le journal, ses clefs, ses reçus. Il vit sur un disque durable — jamais sous `/tmp` (refusé, code 3 : un lieu perdu au redémarrage ne tient pas un journal).

A **home** (`--home`) is a folder: the journal, its keys, its receipts. It lives on a durable disk — never under `/tmp` (refused, exit 3: a place lost at reboot holds no journal).

```bash
python3 -m triade init --home ~/triade-demo
```

À la naissance, une **clef d'identité** Ed25519 se fonde et se lie au journal (entrée `identity.genesis`, signée). Sa clé publique est publique :

At birth, an Ed25519 **identity key** is founded and bound to the journal (a signed `identity.genesis` entry). Its public key is public:

```bash
python3 -m triade key --home ~/triade-demo
```

## 0:50 — Écrire trois actes · Write three acts

```bash
python3 -m triade append --home ~/triade-demo act tool=web.search query="TRIADE journal" result_count=7
python3 -m triade append --home ~/triade-demo note text="l'agent a résumé trois sources" lang=fr
python3 -m triade append --home ~/triade-demo decision --json '{"action":"reply","confidence":0.9,"because":"three sources agree"}'
```

La troisième commande est **refusée** — nommément : `0.9` est un flottant, et le format 2 (sous-ensemble I-JSON) n'admet que des entiers et des chaînes. C'est voulu : un journal qui ne dit pas la même chose d'une machine à l'autre n'est pas un journal. Écrivez plutôt :

The third command is **refused** — by name: `0.9` is a float, and format 2 (the I-JSON subset) admits integers and strings only. This is intended: a journal that does not say the same thing on every machine is not a journal. Write instead:

```bash
python3 -m triade append --home ~/triade-demo decision --json '{"action":"reply","confidence_pct":90,"because":"three sources agree"}'
```

## 1:40 — Sceller, puis vérifier · Seal, then verify

**Sceller** coupe le segment actif : un manifeste signé (Ed25519) porte l'empreinte du fichier, la racine de Merkle des entrées, le hachage du manifeste précédent. Le fichier passe en 0444.

**Sealing** closes the active segment: a signed manifest (Ed25519) carries the file digest, the entries' Merkle root, the previous manifest's hash. The file turns 0444.

```bash
python3 -m triade seal --home ~/triade-demo
python3 -m triade verify --home ~/triade-demo
```

Attendu · expected : `"ok": true`, `"entries": 3`, `"segments": 2`, `"sealed": 1`, `"signed": true` — un segment scellé et le segment actif, vide, ouvert par le scellement · one sealed segment and the active segment, empty, opened by the sealing.

## 2:20 — La preuve d'un seul acte, vérifiée par un tiers · The proof of one act alone, verified by a third party

```bash
python3 -m triade proof --home ~/triade-demo 2 --out /tmp/proof.json
python3 -m triade key --home ~/triade-demo > /tmp/pubkey.txt      # la clé publique, en hexadécimal · the public key, in hexadecimal
python3 -m triade verify-proof /tmp/proof.json --pubkey "$(cat /tmp/pubkey.txt)"
```

`/tmp/proof.json` pèse quelques centaines d'octets : l'entrée 2, son chemin de Merkle, le manifeste signé, la chaîne des manifestes. **Aucun autre acte n'y paraît** (divulgation sélective). Donnez ce fichier et la clé publique à n'importe qui : `verify-proof` rend `"ok": true` **sans le journal, sans aucune clé secrète** — le certificat que vos actes n'ont pas été réécrits.

`/tmp/proof.json` weighs a few hundred bytes: entry 2, its Merkle path, the signed manifest, the manifest chain. **No other act appears in it** (selective disclosure). Hand this file and the public key to anyone: `verify-proof` returns `"ok": true` **without the journal, without any secret key** — the certificate that your acts were not rewritten.

**C'est la première preuve vérifiée.** Si vous êtes arrivé ici, le chronomètre doit lire moins de cinq minutes.

**This is the first verified proof.** If you got here, the stopwatch should read under five minutes.

## 3:00 — Altérer un octet, être nommé · Alter one byte, be named

```bash
chmod u+w ~/triade-demo/journal/seg-00000001.jl
python3 - <<'EOF'
p = open(__import__('os').path.expanduser('~/triade-demo/journal/seg-00000001.jl'), 'rb').read()
i = next(i for i, b in enumerate(p) if b == ord('7'))   # le « 7 » de result_count · the "7" of result_count
open(__import__('os').path.expanduser('~/triade-demo/journal/seg-00000001.jl'), 'wb').write(p[:i] + b'8' + p[i+1:])
EOF
python3 -m triade verify --home ~/triade-demo; echo "exit=$?"
```

Attendu · expected : `"ok": false`, `exit=1`, et le vérificateur **nomme** : `entry 1: hash mismatch (rewritten entry)`, `Merkle root mismatch`, `sealed file digest mismatch`, `sealed segment is writable`. Un journal chaîné ne s'efface pas : il se lit, et l'écart se dit.

## 3:40 — La même preuve : toujours vraie, et pourquoi · The same proof: still true, and why

```bash
python3 -m triade verify-proof /tmp/proof.json --pubkey "$(cat /tmp/pubkey.txt)"
```

Attendu · expected : `"ok": true` — **et c'est correct** : la preuve de l'entrée 2, signée dans son manifeste avant l'altération, reste vraie. Le journal **local** est corrompu (dit en 3:00) ; l'acte prouvé, lui, n'a pas changé. C'est la différence entre « ce journal a été réécrit » et « cet acte a eu lieu ».

`"ok": true` — **and this is correct**: entry 2's proof, signed in its manifest before the alteration, stays true. The **local** journal is corrupted (told at 3:00); the proven act itself did not change. That is the difference between "this journal was rewritten" and "this act took place".

## 4:10 — Brancher un agent (facultatif) · Wire an agent (optional)

Le serveur **`triade-mcp`** expose le journal à un agent IA sur stdio, **en lecture seule et sans clé** : il n'ouvre jamais la graine de signature, ne lit que le journal, la clé publique et les reçus, n'écrit aucun fichier.

The **`triade-mcp`** server exposes the journal to an AI agent over stdio, **read-only and keyless**: it never opens the signing seed, reads only the journal, the public key and the receipts, writes no file.

Une requête sans état de la révision 2026-07-28 du protocole : chaque requête porte sa version et les capacités du client dans `params._meta`.

A stateless request of the protocol's 2026-07-28 revision: every request carries its version and the client's capabilities in `params._meta`.

```bash
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"journal_verify","arguments":{},"_meta":{"io.modelcontextprotocol/protocolVersion":"2026-07-28","io.modelcontextprotocol/clientInfo":{"name":"quickstart","version":"0"},"io.modelcontextprotocol/clientCapabilities":{}}}}' \
  | PYTHONPATH=triade python3 -m triade.mcp --home ~/triade-demo 2>/dev/null \
  | python3 -c 'import sys,json; r=json.load(sys.stdin); print(r["result"]["content"][0]["text"][:300])'
```

Attendu · expected : le verdict du journal en JSON (`"ok": false` ici — le journal de la démonstration est altéré depuis 3:00), servi par `result.content[0].text`. Sept outils : `journal_verify`, `journal_status`, `journal_read`, `entry_proof`, `verify_proof`, `session_status`, `verify_log_receipt` — protocole et bornes à `triade/MCP.md`.

## 4:40 — Rangement · Clean up

```bash
rm -rf ~/triade-demo /tmp/proof.json /tmp/pubkey.txt
```

---

## Et ensuite · And then

- **Les clefs ne quittent jamais le domicile** ; la graine d'identité se séquestre en morceaux (Shamir, 2 sur 3) **hors** machine : `python3 -m triade identity escrow --help`.
- **Ancrer chez un tiers** : `triade anchor --rekor` dépose le manifeste signé au registre public de transparence (Sigstore Rekor) ; `--tsa` le fait horodatage (RFC 3161). Un tiers vérifie sans vous croire : `triade verify --against-log`, `--against-tsa`.
- **Sessions IA effaçables** : `triade session create|turn|destroy` — chiffrées par session, effacées par destruction de clé, certificat d'effacement au journal.
- **La seconde implantation** : `triade-rs/` (Rust) tient la même suite de conformité, octet pour octet — `cd triade-rs && cargo test`.
- **La spécification** : `triade/SPEC-v2.md` (format 2, gelé ; en cas de divergence la version française prévaut).

- **Keys never leave the home**; the identity seed is escrowed in shares (Shamir, 2 of 3) **off** machine: `python3 -m triade identity escrow --help`.
- **Anchor at a third party**: `triade anchor --rekor` lays the signed manifest at the public transparency log (Sigstore Rekor); `--tsa` has it timestamped (RFC 3161). A third party verifies without trusting you: `triade verify --against-log`, `--against-tsa`.
- **Erasable AI sessions**: `triade session create|turn|destroy` — encrypted per session, erased by key destruction, an erasure certificate in the journal.
- **The second implementation**: `triade-rs/` (Rust) holds the same conformity suite, byte for byte — `cd triade-rs && cargo test`.
- **The specification**: `triade/SPEC-v2.md` (format 2, frozen; should the two versions diverge, the French prevails).
