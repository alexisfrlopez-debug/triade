"""TRIADE v2 — la ligne de commande.

    triade [--backend auto|python|cryptography] <commande·command>
    triade init [--home D] [--no-sign] [--kek file|passphrase]
    triade append <type> [--stream S] [--json '{...}' | k=v ...]
    triade verify [--anchor '{"head_seq":..,"head_hash":".."}'] [--pubkey FICHIER|hex]
                  [--against-log reçu.json [--rekor URL]] [--against-tsa reçu-tsa.json [--tsa-root CERT]]
    triade seal
    triade anchor [--out FICHIER] [--check '<ancre>'] [--rekor URL] [--pin FICHIER] [--tsa URL [--tsa-root CERT]]
    triade proof <seq> [--out FICHIER]          une entrée + sa preuve d'inclusion (divulgation sélective)
    triade verify-proof FICHIER --pubkey hex    vérifie une preuve contre une clé publique attendue
    triade key pub
    triade session create|turn|checkpoint|resume|destroy|list
    triade export --out F [--encrypt] [--check]
    triade import --from EXPORT --to DOMICILE [--keys MAGASIN]   restaure et rejoue les destructions
    triade doctor

Le domicile par défaut : $TRIADE_HOME, sinon ~/.local/share/zetaos/triade.
Aucune clé, aucune phrase secrète ne s'affiche ni ne se lit en argument : la
phrase secrète vient de $TRIADE_PASSPHRASE ou d'une invite. Aucun réglage de
sécurité ne vient de l'environnement : la voie cryptographique se choisit par
--backend, l'assomption d'un lancement non confiné par un fichier posé à la
main — jamais par une variable qu'un autre processus poserait.

The default home: $TRIADE_HOME, else ~/.local/share/zetaos/triade. No key, no
passphrase is shown or read as an argument: the passphrase comes from
$TRIADE_PASSPHRASE or a prompt. No security setting comes from the environment:
the cryptographic route is chosen with --backend, the assumption of an
unconfined launch by a file laid by hand — never by a variable another process
could set.
"""
from __future__ import annotations

import argparse
import getpass
import json
import os
import stat
import sys

from . import __version__, crypto
from .anchor import AnchorError, DEFAULT_REKOR, pinned_key, rekor_public_key, rekor_submit, rekor_verify, tsa_submit, tsa_verify, load_certs
from .backup import apply_tombstones, export_journal, read_export, restore_export, verify_export_anchor
from .i18n import detect_lang, t
from .journal import Journal, JournalError, PayloadError, canonical_json
from .sessions import KeyDestroyed, SessionError, SessionStore, WrongPassphrase

DEFAULT_HOME = os.environ.get("TRIADE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "share", "zetaos", "triade")


def _passphrase(confirm: bool = False) -> str:
    env = os.environ.get("TRIADE_PASSPHRASE")
    if env:
        return env
    a = getpass.getpass("Phrase secrète · passphrase: ")
    if confirm:
        b = getpass.getpass("Encore · again: ")
        if a != b:
            raise SystemExit("les deux phrases diffèrent · the two phrases differ")
    if not a:
        raise SystemExit("phrase secrète vide · empty passphrase")
    return a


def _unlock(store: SessionStore, lang: str) -> None:
    if store.unlocked:
        return
    src = store.kek_source
    if src == "passphrase":
        store.unlock(passphrase=_passphrase())
    elif src == "file":
        store.unlock()
    else:
        raise SystemExit(t("session.locked", lang))


def _out(obj) -> None:
    """Le JSON seul voyage sur stdout ; les lignes humaines passent par stderr."""
    try:
        print(json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2, default=lambda o: o.hex() if isinstance(o, (bytes, bytearray)) else str(o)))
    except BrokenPipeError:
        pass


def _say(text: str) -> None:
    try:
        print(text, file=sys.stderr)
    except BrokenPipeError:
        pass


def _pubkey_arg(value: str) -> bytes:
    """Clé publique attendue : hexadécimal, ou fichier (hexadécimal ou 32 octets) · expected key: hex, or a file."""
    if os.path.isfile(value):
        with open(value, "rb") as fh:
            data = fh.read()
        text = data.strip()
        if len(text) == 64:
            return bytes.fromhex(text.decode("ascii"))
        if len(text) == 32:
            return text
        raise ValueError("public key file must hold 64 hex characters or 32 bytes")
    return bytes.fromhex(value)


def _inside(path: str, root: str) -> bool:
    p, r = os.path.abspath(path), os.path.abspath(root)
    return p == r or p.startswith(r.rstrip(os.sep) + os.sep)


def build_parser() -> argparse.ArgumentParser:
    # Deux jeux d'options communes : au niveau supérieur, avec leurs valeurs par
    # défaut ; au niveau des sous-commandes, en SUPPRESS — une option donnée avant
    # la sous-commande n'est jamais écrasée par le défaut de celle-ci.
    # Two sets of common options: at the top level, with their defaults; at the
    # subcommands, as SUPPRESS — an option given before the subcommand is never
    # overwritten by the subcommand's default.
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--lang", choices=("fr", "en"), help="langue des messages · message language")
    common.add_argument("--home", default=argparse.SUPPRESS, help="domicile TRIADE · TRIADE home")
    top = argparse.ArgumentParser(add_help=False)
    top.add_argument("--lang", choices=("fr", "en"), help="langue des messages · message language")
    top.add_argument("--home", default=DEFAULT_HOME, help="domicile TRIADE · TRIADE home")
    p = argparse.ArgumentParser(prog="triade", description="TRIADE v2 — journal chaîné, scellé, signé · chained, sealed, signed journal", parents=[top])
    p.add_argument("--version", action="version", version="triade " + __version__)
    p.add_argument("--backend", default="auto", choices=("auto", "python", "cryptography"),
                   help="voie cryptographique (jamais l'environnement) · cryptographic route (never the environment)")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("init", parents=[common], help="initialise le journal · initialise the journal")
    s.add_argument("--no-sign", action="store_true", help="sans clé de signature · without a signing key")
    s.add_argument("--kek", choices=("file", "passphrase"), default="file", help="enveloppe des clés de session · session key envelope")
    s.add_argument("--max-entries", type=int, default=10_000, help="entrées par segment · entries per segment")
    s.add_argument("--max-bytes", type=int, default=64 * 1024 * 1024, help="octets par segment · bytes per segment")
    s.add_argument("--no-fsync", action="store_true", help="sans fsync par entrée (plus vite, moins sûr) · no fsync per entry")
    s.add_argument("--allow-ephemeral", action="store_true", help="assume un domicile sous un chemin éphémère (refusé sinon, consigné au journal) · assumes a home under an ephemeral path (refused otherwise, recorded in the journal)")

    s = sub.add_parser("append", parents=[common], help="ajoute une entrée · appends an entry")
    s.add_argument("type")
    s.add_argument("--stream", default="system")
    s.add_argument("--json", help="charge utile en JSON · payload as JSON")
    s.add_argument("kv", nargs="*", help="clé=valeur (entiers et booléens reconnus) · key=value")

    s = sub.add_parser("verify", parents=[common], help="vérifie tout · verifies everything")
    s.add_argument("--anchor", help="ancre externe (JSON) · external anchor (JSON)")
    s.add_argument("--pubkey", help="clé publique attendue (hex ou fichier) · expected public key (hex or file)")
    s.add_argument("--against-tsa", help="éprouve un reçu RFC 3161 (reçu.json) de bout en bout · proves an RFC 3161 receipt (receipt.json) end to end")
    s.add_argument("--tsa-root", action="append", default=[], help="certificat (DER/PEM) d'une racine de confiance épinglée · a pinned trusted root certificate (DER/PEM)")
    s.add_argument("--against-log", help="reçu Rekor à éprouver · Rekor receipt to verify")
    s.add_argument("--rekor", default=DEFAULT_REKOR, help="URL du registre · the log's URL")

    sub.add_parser("seal", parents=[common], help="scelle le segment actif · seals the active segment")
    s = sub.add_parser("anchor", parents=[common], help="l'ancre à publier · the anchor to publish")
    s.add_argument("--out", help="fichier de l'ancre — HORS du domicile, refusé sinon · anchor file — OUTSIDE the home, refused otherwise")
    s.add_argument("--check", help="ancre externe à éprouver · external anchor to check")
    s.add_argument("--rekor", help="dépose le dernier manifeste signé au registre · lays the last signed manifest at the log")
    s.add_argument("--tsa", help="dépose l'empreinte du dernier manifeste chez une autorité de temps RFC 3161 (second tiers) · lays the last manifest's imprint at an RFC 3161 time authority (second tier)")
    s.add_argument("--tsa-root", action="append", default=[], help="certificat (DER/PEM) d'une racine de confiance de l'autorité de temps — ÉPINGLÉ, jamais présumé · a trusted root certificate (DER/PEM) of the time authority — PINNED, never presumed")
    s.add_argument("--pin", help="épingle la clé du registre dans ce fichier (0600) · pins the log's key in this file (0600)")

    s = sub.add_parser("proof", parents=[common], help="preuve d'inclusion d'une entrée · inclusion proof of one entry")
    s.add_argument("seq", type=int)
    s.add_argument("--out", help="fichier de la preuve · proof file")
    s = sub.add_parser("verify-proof", parents=[common], help="vérifie une preuve · verifies a proof")
    s.add_argument("path")
    s.add_argument("--pubkey", required=True, help="clé publique attendue (hex ou fichier) · expected public key")

    sub.add_parser("key", parents=[common], help="la clé publique · the public key")

    s = sub.add_parser("session", parents=[common], help="les sessions IA · AI sessions")
    ss = s.add_subparsers(dest="scmd", required=True)
    c = ss.add_parser("create"); c.add_argument("sid", nargs="?"); c.add_argument("--title")
    c = ss.add_parser("turn"); c.add_argument("sid"); c.add_argument("--role", default="user", choices=("user", "assistant", "system", "tool")); c.add_argument("--text", required=True)
    c = ss.add_parser("checkpoint"); c.add_argument("sid"); c.add_argument("--state", required=True, help="JSON")
    c = ss.add_parser("resume"); c.add_argument("sid"); c.add_argument("--no-verify", action="store_true")
    c = ss.add_parser("destroy"); c.add_argument("sid")
    ss.add_parser("list")
    c = ss.add_parser("unlock"); c.add_argument("--kek-file")

    s = sub.add_parser("export", parents=[common], help="exporte (chiffré) · exports (encrypted)")
    s.add_argument("--out", required=True)
    s.add_argument("--encrypt", action="store_true", help="chiffrement côté client · client-side encryption")
    s.add_argument("--check", action="store_true", help="éprouve l'ancre d'un export contre le journal · checks an export's anchor against the journal")

    s = sub.add_parser("import", parents=[common], help="restaure un export dans un domicile neuf · restores an export into a fresh home")
    s.add_argument("--from", dest="src", required=True)
    s.add_argument("--to", required=True)
    s.add_argument("--keys", help="magasin de clés restauré d'ailleurs : les destructions du journal courant (--home) y sont rejouées · a key store restored from elsewhere: the current journal's (--home) destructions are replayed there")
    s.add_argument("--encrypt", action="store_true", help="l'export est chiffré · the export is encrypted")

    sub.add_parser("doctor", parents=[common], help="la posture du domicile · the home's posture")

    # la continuité d'identité : déclaration de rotation pré-signée, séquestre à seuil, révocation · identity continuity: pre-signed rotation statement, threshold escrow, revocation
    s = sub.add_parser("identity", parents=[common], help="la continuité d'identité · identity continuity")
    i = s.add_subparsers(dest="icmd", required=True)
    c = i.add_parser("statement", help="la déclaration de rotation, signée par la clef du domicile · the rotation statement, signed by the home's key")
    c.add_argument("--project", required=True, help="le nom du projet · the project's name")
    c.add_argument("--to", help="la clef publique successeur (64 hex.), si elle est connue · the successor public key (64 hex.), when known")
    c.add_argument("--out", required=True, help="fichier de la déclaration · the statement's file")
    c = i.add_parser("verify", help="éprouve une déclaration — et ses ancres — sans aucun secret · proves a statement — and its anchors — with no secret at all")
    c.add_argument("path", help="la déclaration · the statement")
    c.add_argument("--expect-from", help="la clef attendue comme signataire (64 hex.) · the key expected as signer (64 hex.)")
    c.add_argument("--rekor", help="relit et éprouve le reçu du registre à cette URL · re-reads and proves the log receipt at this URL")
    c.add_argument("--receipt", help="le reçu du registre · the log receipt")
    c.add_argument("--tsa-receipt", help="le reçu RFC 3161 · the RFC 3161 receipt")
    c.add_argument("--tsa-root", action="append", default=[], help="certificat (DER/PEM) d'une racine de l'autorité de temps — ÉPINGLÉE · a trusted root certificate (DER/PEM) of the time authority — PINNED")
    c = i.add_parser("escrow", help="partage la graine d'identité en n morceaux, k requis — HORS du domicile · splits the identity seed into n shares, k needed — OUTSIDE the home")
    c.add_argument("--out-dir", required=True, help="dossier des morceaux, hors du domicile · the shares' directory, outside the home")
    c.add_argument("--shares", type=int, default=3, help="nombre de morceaux n · number of shares n")
    c.add_argument("--threshold", type=int, default=2, help="morceaux requis k · shares needed k")
    c = i.add_parser("recover", aliases=["restore"], help="reconstruit la clef d'identité de k morceaux, dans un domicile · rebuilds the identity key from k shares, into a home")
    c.add_argument("shares", nargs="+", help="les fichiers des morceaux · the shares' files")
    c.add_argument("--expect-pubkey", help="la clef publique publiée (.hex 64 caractères ou .pem) : la clef reconstruite doit être celle-là · the published public key (.hex 64 characters or .pem): the rebuilt key must be that one")
    c = i.add_parser("genesis", help="lie identité et scellement au journal (identity.genesis) — signé par la clef d'identité · binds identity and sealing in the journal (identity.genesis) — signed by the identity key")
    c = i.add_parser("authorize", help="consigne au journal l'autorisation de rotation pré-signée et ancrée (identity.authorization) · records in the journal the pre-signed, anchored rotation authorization (identity.authorization)")
    c.add_argument("--statement", required=True, help="la déclaration de rotation pré-signée · the pre-signed rotation statement")
    c.add_argument("--log-index", type=int, help="l'indice au registre · the log index")
    c.add_argument("--tsa-time", help="l'horodatage de l'autorité de temps · the time authority's time-stamp")
    c = i.add_parser("rotate", help="écrit la rotation au journal (identity.rotation), signée par l'ancienne clef, liée à son autorisation · writes the rotation in the journal (identity.rotation), signed by the old key, bound to its authorization")
    c.add_argument("--to", required=True, help="la clef publique successeur (64 hex.) · the successor public key (64 hex.)")
    c.add_argument("--reason", required=True, help="le motif, en clair · the reason, in words")
    c = i.add_parser("revoke", help="révoque la clef courante au journal (identity.revocation), signée par elle · revokes the current key in the journal (identity.revocation), signed by it")
    c.add_argument("--reason", default="revocation by the holder · révocation par le porteur", help="le motif · the reason")
    c = i.add_parser("continuity", help="le verdict de continuité d'identité du journal, sans secret : linked, unlinked, revoked, none · the journal's identity-continuity verdict, with no secret: linked, unlinked, revoked, none")
    i.add_parser("status", help="la posture d'identité du domicile · the home's identity posture")
    c = i.add_parser("compare", help="compare des domiciles d'une même identité : une seule chaîne de manifestes, ou l'équocation nommée (ancres comprises) · compares homes of one identity: one manifest chain, or equivocation named (anchors included)")
    c.add_argument("--also-home", action="append", required=True, dest="also_home", help="un autre domicile de la même identité (répétable) · another home of the same identity (repeatable)")
    return p


def _payload(args) -> dict:
    if args.json:
        obj = json.loads(args.json)
        if not isinstance(obj, dict):
            raise PayloadError("--json must hold an object")
        return obj
    payload = {}
    for kv in args.kv:
        if "=" not in kv:
            raise PayloadError("expected key=value, got %r" % kv)
        k, v = kv.split("=", 1)
        if v in ("true", "false"):
            payload[k] = v == "true"
        else:
            try:
                payload[k] = int(v)
            except ValueError:
                payload[k] = v
    return payload


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        crypto.set_backend(args.backend)
    except ValueError as exc:
        print(t("error", "en", str(exc)), file=sys.stderr)
        return 2
    lang = detect_lang(args.lang)
    try:
        return _run(args, lang)
    except (JournalError, PayloadError, SessionError, AnchorError, ValueError) as exc:
        print(t("error", lang, str(exc)), file=sys.stderr)
        return 2


def _run(args, lang: str) -> int:
    if args.cmd == "init":
        if os.path.exists(os.path.join(args.home, "journal")) and os.listdir(os.path.join(args.home, "journal")):
            print(t("init.exists", lang, args.home), file=sys.stderr)
            return 1
        from . import identity as _ident
        dur = _ident.home_durability(args.home)
        if not dur["durable"] and not getattr(args, "allow_ephemeral", False):
            # un domicile éphémère se refuse — la perte d'identité vécue le 30/12/2026 vient de là · an ephemeral home is refused — the identity loss lived on 30/12/2026 came from there
            print(t("error", lang, "home %s is %s — a durable home is required (a persistent disk path), or --allow-ephemeral to assume it (recorded in the journal)" % (args.home, dur["why"])), file=sys.stderr)
            return 3
        j = Journal(args.home, max_entries=args.max_entries, max_bytes=args.max_bytes, sign=not args.no_sign,
                    fsync="segment" if args.no_fsync else "always")
        with j:
            if not args.no_sign:
                j.ensure_identity()
                # la liaison identité/scellement entre au journal dès la naissance · the identity/sealing binding enters the journal at birth
                _ident.append_genesis(j)
                if not dur["durable"]:
                    j.append("home.ephemeral", {"path": args.home, "why": dur["why"], "assumed_by": "--allow-ephemeral"}, stream="system")
            j._home_durability = dur
        store = SessionStore(j)
        if args.kek == "file":
            path = store.setup_file()
            kek_line = t("init.kek.file", lang, path)
        else:
            store.setup_passphrase(_passphrase(confirm=True))
            kdf_name = "scrypt N=2^17" if crypto.kdf_available() == "scrypt" else "PBKDF2 600000"
            kek_line = t("init.kek.pass", lang, kdf_name)
        pub = j.public_key()
        _say(t("init.created", lang, args.home))
        _say(t("init.signed", lang, pub.hex()) if pub else t("init.unsigned", lang))
        print(kek_line)
        return 0

    if args.cmd == "import":
        # les certificats de destruction viennent du journal courant, qui fait foi
        # the destruction certificates come from the current journal, which rules
        current = Journal(args.home) if args.keys and os.path.isdir(os.path.join(args.home, "journal")) else None
        res = restore_export(args.src, args.to, _passphrase() if args.encrypt else None, args.keys, tombstones_from=current)
        _out(res)
        _say(t("import.done", lang, res["entries"], res["home"]))
        return 0 if res["verified"] else 1

    if args.cmd == "identity" and args.icmd == "verify":
        # un tiers n'a domicile ni secret : la déclaration et les clefs publiques suffisent · a third party has no home and no secret: the statement and the public keys are enough
        return _identity(args, lang, None)
    if args.cmd == "verify-proof":
        # un tiers n'a domicile ni secret : la preuve et la clé publique suffisent — le quickstart public le promet, la
        # référence l'exigeait pourtant (défaut nommé en écrivant le quickstart : « no TRIADE home » chez un tiers)
        # a third party has no home and no secret: the proof and the public key are enough — the public quickstart promises
        # it, the reference yet demanded one (a fault named while writing the quickstart: "no TRIADE home" at a third party's)
        with open(args.path, "r", encoding="utf-8") as fh:
            pr = json.load(fh)
        rep = Journal.verify_proof(pr, _pubkey_arg(args.pubkey))
        _out(rep.as_dict())
        _say(t("proof.ok.v", lang, pr.get("seq")) if rep.ok else t("proof.ko.v", lang, pr.get("seq"), "; ".join(rep.errors)))
        return 0 if rep.ok else 1
    if not os.path.isdir(os.path.join(args.home, "keys")):
        print(t("error", lang, "no TRIADE home at %s — run 'triade init' first" % args.home), file=sys.stderr)
        return 1
    j = Journal(args.home)
    store = SessionStore(j)

    if args.cmd == "identity":
        return _identity(args, lang, j)

    if args.cmd == "append":
        with j:
            e = j.append(args.type, _payload(args), stream=args.stream)
        _say(t("append.ok", lang, e.seq, args.type))
        _out(e.to_dict())
        return 0

    if args.cmd == "verify":
        if getattr(args, "against_tsa", None):
            receipt = json.load(open(args.against_tsa, encoding="utf-8"))
            roots = [c for path in args.tsa_root for c in load_certs(path)]
            res = tsa_verify(receipt, receipt.get("manifest_hash"), roots)
            _out({"ok": res["ok"], "errors": res["errors"], "unverified": res["unverified"], "checks": res["checks"], "tst": res["tst"]})
            _say(t("anchor.tsa.ok" if res["ok"] else "anchor.tsa.ko", lang, "; ".join(res["errors"] or res["unverified"])))
            return 0 if res["ok"] else 1
        if args.against_log:
            with open(args.against_log, "r", encoding="utf-8") as fh:
                receipt = json.load(fh)
            res = rekor_verify(receipt, receipt.get("manifest_hash", ""), url=args.rekor)
            _out(res)
            _say(t("anchor.log.ok" if res["ok"] else "anchor.log.ko", lang, "; ".join(res["errors"] or res["unverified"])))
            return 0 if res["ok"] else 1
        anchor = json.loads(args.anchor) if args.anchor else None
        rep = j.verify(against_head=(anchor["head_seq"], anchor["head_hash"]) if anchor else None,
                       expected_pubkey=_pubkey_arg(args.pubkey) if args.pubkey else None)
        _out(rep.as_dict())
        if rep.ok:
            _say(t("verify.ok", lang, rep.entries, rep.sealed, rep.head_seq))
            return 0
        print(t("verify.ko", lang, "; ".join(rep.errors)), file=sys.stderr)
        return 1

    if args.cmd == "seal":
        with j:
            m = j.seal()
        if m:
            _say(t("seal.ok", lang, m["seg"], m["entries"], m.get("algo", "-")))
            _out(m)
            return 0
        _say(t("seal.nothing", lang))
        return 0

    if args.cmd == "anchor":
        if args.check:
            a = json.loads(args.check)
            rep = j.verify(against_head=(a["head_seq"], a["head_hash"]), against_manifest=a.get("last_manifest_hash"))
            _out({"ok": rep.ok, "errors": rep.errors, "anchor": a})
            _say(t("anchor.check.ok" if rep.ok else "anchor.check.ko", lang, "; ".join(rep.errors)))
            return 0 if rep.ok else 1
        a = j.anchor()
        if args.rekor:
            # le dernier manifeste signé part au registre : un hachage, une signature — aucun contenu
            # the last signed manifest goes to the log: a hash, a signature — no content
            with j:
                ms = j.manifests()
            if not ms:
                raise AnchorError("nothing sealed yet — 'triade seal' before anchoring at a log")
            m = dict(ms[-1])
            m["pubkey"] = (j.public_key() or b"").hex()
            pin = args.pin or os.path.join(j.home, "anchors", "rekor.pem")
            receipt = rekor_submit(m, url=args.rekor, seed=(j._load_keys() or True) and j._seed)
            pem = pinned_key(pin) or rekor_public_key(args.rekor)
            from .anchor import pin_key
            pin_key(pin, pem)
            receipt["manifest_hash"] = m["hash"]
            receipt["seg"] = m["seg"]
            rdir = os.path.join(j.home, "anchors", "rekor")
            os.makedirs(rdir, mode=0o700, exist_ok=True)
            rpath = os.path.join(rdir, "seg-%08d.json" % m["seg"])
            fd = os.open(rpath, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(receipt, fh, sort_keys=True, indent=1)
                fh.write("\n")
                fh.flush()
                os.fsync(fh.fileno())
            _out(receipt)
            _say(t("anchor.rekor", lang, rpath, receipt.get("logIndex")))
        if args.tsa:
            # le second tiers : l'empreinte du dernier manifeste chez une autorité de temps — aucune racine présumée, l'épinglage dit
            # the second tier: the last manifest's imprint at a time authority — no root presumed, the pin stated
            with j:
                ms = j.manifests()
            if not ms:
                raise AnchorError("nothing sealed yet — 'triade seal' before anchoring at a time authority")
            m = dict(ms[-1])
            roots = [c for path in args.tsa_root for c in load_certs(path)]
            receipt = tsa_submit(m["hash"], args.tsa, roots=roots)
            receipt["seg"] = m["seg"]
            receipt["pubkey"] = (j.public_key() or b"").hex()
            rdir = os.path.join(j.home, "anchors", "tsa")
            os.makedirs(rdir, mode=0o700, exist_ok=True)
            rpath = os.path.join(rdir, "seg-%08d.json" % m["seg"])
            fd = os.open(rpath, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(receipt, fh, sort_keys=True, indent=1)
                fh.write("\n")
            _out({"ok": receipt["root_trusted"], "receipt": rpath, "status": receipt["status"], "gen_time": receipt["gen_time"],
                  "root_trusted": receipt["root_trusted"], "signature_verified": receipt["signature_verified"], "errors": receipt["errors"], "unverified": receipt["unverified"]})
            if receipt["root_trusted"]:
                _say(t("anchor.tsa.laid", lang, receipt["gen_time"], rpath))
            else:
                _say(t("anchor.tsa.unpinned", lang, receipt["status"], rpath))
            return 0
        if args.out:
            if _inside(args.out, j.home):
                raise AnchorError("the anchor file must live OUTSIDE the TRIADE home (%s) — an anchor kept beside the journal protects nothing" % j.home)
            out_dir = os.path.dirname(os.path.abspath(args.out))
            os.makedirs(out_dir, mode=0o700, exist_ok=True)
            fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(a, fh, sort_keys=True, indent=1)
                fh.write("\n")
                fh.flush()
                os.fsync(fh.fileno())
        _out(a)
        _say(t("anchor.hint", lang))
        return 0 if a["verified_ok"] else 1

    if args.cmd == "proof":
        pr = j.proof(args.seq)
        text = canonical_json(pr)
        if args.out:
            fd = os.open(args.out, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                fh.write(text + "\n")
        else:
            sys.stdout.write(text + "\n")
        _say(t("proof.ok", lang, args.seq, len(pr["merkle_path"])))
        return 0

    if args.cmd == "key":
        pub = j.public_key()
        print(pub.hex() if pub else t("key.none", lang))
        return 0

    if args.cmd == "session":
        return _session(args, lang, j, store)

    if args.cmd == "export":
        if args.check:
            res = verify_export_anchor(args.out, j, _passphrase() if args.encrypt else None)
            _out(res)
            return 0 if res["ok"] else 1
        res = export_journal(j, args.out, _passphrase() if args.encrypt else None)
        _say(t("export.ok", lang, res["path"], res["entries"], t("export.encrypted", lang) if res["encrypted"] else ""))
        _out({k: v for k, v in res.items() if k != "anchor"})
        return 0

    if args.cmd == "doctor":
        issues = []
        warnings = []
        mode = stat.S_IMODE(os.stat(args.home).st_mode)
        if mode & 0o077:
            issues.append(t("doctor.perm", lang, args.home, oct(mode)))
        seed = os.path.join(args.home, "keys", "identity.seed")
        if os.path.exists(seed) and stat.S_IMODE(os.stat(seed).st_mode) & 0o177:
            issues.append(t("doctor.seed", lang, seed, oct(stat.S_IMODE(os.stat(seed).st_mode))))
        if crypto.BACKEND == "python":
            warnings.append(t("doctor.pure", lang))
        from . import fsinfo
        risk = fsinfo.erasure_risk(os.path.join(args.home, "keys"))
        if risk["residue"] in ("copy-on-write", "flash", "unknown"):
            warnings.append(t("doctor.residue", lang, risk["filesystem"], risk["residue"]))
        anchors_dir = os.path.join(args.home, "anchors", "rekor")
        receipts = sorted(os.listdir(anchors_dir)) if os.path.isdir(anchors_dir) else []
        rep = j.verify()
        _out({"home": args.home, "format": j.format_version(), "signing_key": j.has_private_key(), "kek_source": store.kek_source,
              "fsync": j.fsync, "verify": rep.as_dict(), "issues": issues, "warnings": warnings, "backend": crypto.BACKEND,
              "constant_time": crypto.BACKEND == "cryptography", "key_erasure": risk, "log_receipts": len(receipts),
              "anchors_outside_home": False, "issues_count": len(issues) + len(rep.errors) + (0 if rep.ok else 1)})
        if issues or not rep.ok:
            print("; ".join(issues + rep.errors), file=sys.stderr)
        for w in warnings:
            print(w, file=sys.stderr)
        _say(t("doctor.ok", lang) if not issues and rep.ok else t("doctor.ko", lang))
        return 0 if not issues and rep.ok else 1
    return 0


def _identity(args, lang: str, j: Journal) -> int:
    """La continuité d'identité — aucun secret ne s'affiche, aucun ne sort du domicile hors séquestre · identity continuity — no secret is displayed, none leaves the home but by escrow."""
    from . import identity as ident
    if args.icmd == "status":
        st = ident.status(j.home)
        st["continuity"] = ident.continuity(j.home) if os.path.isdir(os.path.join(j.home, "journal")) else None
        st["durability"] = ident.home_durability(j.home)
        _out(st)
        return 0
    if args.icmd == "compare":
        res = ident.compare_homes([j.home] + list(args.also_home))
        _out(res)
        return {"consistent": 0, "equivocation": 1}.get(res["verdict"], 2)
    if args.icmd == "continuity":
        res = ident.continuity(j.home)
        _out(res)
        _say(t("identity.continuity." + res["verdict"], lang))
        return 0 if res["verdict"] in ("linked", "none") and res["journal_verified"] else 1
    if args.icmd in ("genesis", "authorize", "rotate", "revoke"):
        if not j.has_private_key():
            raise JournalError("identity: the home holds no signing seed · le domicile n'a pas de graine de signature")
        with j:
            if args.icmd == "genesis":
                out = ident.append_genesis(j)
            elif args.icmd == "authorize":
                with open(args.statement, encoding="utf-8") as fh:
                    doc = json.load(fh)
                v = ident.verify_statement(doc, j.public_key().hex())
                if not v["ok"]:
                    raise JournalError("identity: the statement is not signed by this home's key · la déclaration n'est pas signée par la clef de ce domicile")
                out = ident.append_authorization(j, v["hash"], args.log_index, args.tsa_time)
            elif args.icmd == "rotate":
                new_pub = bytes.fromhex(args.to)
                if len(new_pub) != 32:
                    raise ValueError("--to must hold 64 hex characters")
                auth = [e["payload"] for e in j.iter_entries() if e["type"] == ident.AUTHORIZATION and ident.entry_hash(e["payload"])]
                auth_hash = ident.entry_hash(auth[-1]) if auth else None
                out = ident.append_rotation(j, j._seed, new_pub, args.reason, auth_hash)
                out["authorization_found"] = auth_hash is not None
            else:
                out = ident.append_revocation(j, j._seed, args.reason)
        res = ident.continuity(j.home)
        _out({"ok": True, "entry": out, "continuity": res["verdict"], "errors": res["errors"]})
        return 0 if res["verdict"] in ("linked", "revoked") else 1
    if args.icmd == "statement" or args.icmd == "revoke":
        if not j.has_private_key():
            raise JournalError("identity: the home holds no signing seed — a statement is signed by the key it names · le domicile n'a pas de graine de signature")
        to = bytes.fromhex(args.to) if args.to else None
        if to is not None and len(to) != 32:
            raise ValueError("--to must hold 64 hex characters")
        doc = ident.sign_statement(ident.make_statement(args.project, j.public_key(), to), j._seed)
        if args.icmd == "revoke":
            path = ident.write_rotation(j.home, doc, journal=j)
            _out({"ok": True, "rotation_file": path, "statement": doc})
            return 0
        with open(args.out, "w", encoding="utf-8") as fh:
            json.dump(doc, fh, indent=1, sort_keys=True)
            fh.write("\n")
        _out({"ok": True, "statement": args.out, "hash": ident.statement_hash(doc), "from": doc["from"], "to": doc["to"]})
        return 0
    if args.icmd == "verify":
        with open(args.path, encoding="utf-8") as fh:
            doc = json.load(fh)
        res = ident.verify_statement(doc, args.expect_from)
        out = {"statement": res}
        ok = res["ok"]
        if args.receipt:
            with open(args.receipt, encoding="utf-8") as fh:
                receipt = json.load(fh)
            r = rekor_verify(receipt, res["hash"], url=args.rekor)
            out["log"] = {k: v for k, v in r.items() if k in ("ok", "errors", "unverified", "logIndex", "integratedTime", "logId")}
            ok = ok and r["ok"]
        if args.tsa_receipt:
            with open(args.tsa_receipt, encoding="utf-8") as fh:
                receipt = json.load(fh)
            roots = [c for path in args.tsa_root for c in load_certs(path)]
            r = tsa_verify(receipt, res["hash"], roots)
            out["time_authority"] = {k: v for k, v in r.items() if k in ("ok", "errors", "unverified")}
            ok = ok and r["ok"]
        out["ok"] = ok
        _out(out)
        _say(("identity.verify.ok" if ok else "identity.verify.ko") and t("identity.verify.ok" if ok else "identity.verify.ko", lang))
        return 0 if ok else 1
    if args.icmd == "escrow":
        if not j.has_private_key():
            raise JournalError("identity: the home holds no signing seed to escrow · le domicile n'a pas de graine à séquestrer")
        if _inside(args.out_dir, j.home):
            raise JournalError("identity: the shares stay OUTSIDE the home — a share inside it defeats the escrow · les morceaux restent HORS du domicile")
        os.makedirs(args.out_dir, mode=0o700, exist_ok=True)
        shares = ident.escrow(j._seed, args.shares, args.threshold)
        paths = []
        for n, share in enumerate(shares, 1):
            path = os.path.join(args.out_dir, "part-%d.txt" % n)
            Journal._write_private(path, (share + "\n").encode("ascii"))
            paths.append(path)
        _out({"ok": True, "shares": paths, "threshold": args.threshold, "public_key": j.public_key().hex(),
              "said": "each share goes to a distinct place; %d of %d rebuild the key; none is displayed" % (args.threshold, args.shares)})
        return 0
    if args.icmd in ("restore", "recover"):
        shares = []
        for path in args.shares:
            with open(path, encoding="ascii") as fh:
                shares.append(fh.read())
        seed = ident.reconstruct(shares)
        pub = crypto.ed25519_publickey(seed)
        have = j.public_key()
        if args.expect_pubkey:
            with open(args.expect_pubkey, encoding="utf-8") as fh:
                text = fh.read().strip()
            if text.startswith("-----BEGIN"):
                from cryptography.hazmat.primitives import serialization
                said = serialization.load_pem_public_key(text.encode("ascii")).public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
            else:
                said = bytes.fromhex(text.split()[0])
            if said != pub:
                raise JournalError("identity: the rebuilt key is not the published one — wrong or mixed shares · la clef reconstruite n'est pas la clef publiée : morceaux faux ou mélangés")
        if have is not None and have != pub:
            raise JournalError("identity: the rebuilt key is not the home's published key — wrong or mixed shares · la clef reconstruite n'est pas la clef publiée du domicile : morceaux faux ou mélangés")
        if have is None:
            ident.Journal._write_public(os.path.join(j.kdir, "identity.pub"), pub)
        if j.has_private_key() and j._seed != seed:
            raise JournalError("identity: the home already holds another signing seed · le domicile tient déjà une autre graine")
        if not j.has_private_key():
            ident.Journal._write_private(os.path.join(j.kdir, "identity.seed"), seed)
            j._seed, j._pubkey = seed, pub
        _out({"ok": True, "home": j.home, "public_key": pub.hex(), "restored": True})
        return 0
    return 0


def _session(args, lang: str, j: Journal, store: SessionStore) -> int:
    if args.scmd == "list":
        _out(store.list())
        return 0
    if args.scmd == "unlock":
        store.unlock(kek_file=args.kek_file)
        print(json.dumps({"unlocked": True, "kek_source": store.kek_source}))
        return 0
    try:
        if args.scmd == "create":
            _unlock(store, lang)
            sid = store.create(args.sid, args.title)
            _say(t("session.created", lang, sid))
            _out({"sid": sid})
            return 0
        if args.scmd == "turn":
            _unlock(store, lang)
            seq = store.append_turn(args.sid, args.role, args.text)
            _say(t("session.turn", lang, seq))
            return 0
        if args.scmd == "checkpoint":
            _unlock(store, lang)
            seq = store.checkpoint(args.sid, json.loads(args.state))
            _say(t("session.checkpoint", lang, seq))
            return 0
        if args.scmd == "resume":
            _unlock(store, lang)
            r = store.resume(args.sid)
            _out(r)
            return 0 if r["verified"] else 1
        if args.scmd == "destroy":
            seq = store.destroy(args.sid)
            _say(t("session.destroyed", lang, args.sid, seq))
            return 0
    except WrongPassphrase as exc:
        print(t("session.wrongpass", lang), file=sys.stderr)
        return 3
    except KeyDestroyed as exc:
        print(t("session.keydestroyed", lang), file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
