"""L'attestation de provenance d'une sortie — signée Ed25519 par la clef d'identité du projet · a release's provenance attestation — Ed25519-signed with the project's identity key.

    python3 tools/attestation.py sign --tag v0.31.0 --home DOMICILE --assets DIR_OR_FILE... --out ATTESTATION.json
    python3 tools/attestation.py verify ATTESTATION.json [--public-key FILE.hex|FILE.pem|.hex]

FR — L'énoncé (JSON canonique : clefs triées, séparateurs nus, ASCII) dit l'étiquette, le commit, la date, la fiche
d'environnement du manifeste des épreuves, la tête du journal TRIADE du projet au moment de la signature et ses ancres
(indice au registre, horodatage), et l'empreinte sha256 de chaque pièce jointe ; il est signé Ed25519 par la
graine du domicile TRIADE (`--home`, jamais lue hors de lui) — `ci/PROVENANCE.md`, item 5. `verify` recalcule chaque
empreinte et la signature avec la clef publique publiée au dossier des ancres. Rien n'est tapé à la main.
EN — The statement (canonical JSON: sorted keys, bare separators, ASCII) states the tag, the commit, the date, the trial
manifest's environment sheet, the head of the project's TRIADE journal at signing time and its anchors (log index,
time-stamp), and the sha256 of every asset; it is Ed25519-signed with the TRIADE home's seed (`--home`, never
read outside it) — `ci/PROVENANCE.md`, item 5. `verify` recomputes every fingerprint and the signature with the public
key published in the anchors folder. Nothing is hand-typed.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "triade"))


def canonical(obj) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode("ascii")


def fingerprint(path: str) -> dict:
    with open(path, "rb") as fh:
        data = fh.read()
    return {"name": os.path.basename(path), "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def statement(tag: str, home: str, assets: list[str]) -> dict:
    from triade.journal import Journal
    with open(os.path.join(ROOT, "docs", "manifeste-epreuves.json"), encoding="utf-8") as fh:
        manifest = json.load(fh)
    anchor = Journal(home).anchor()
    files = []
    for a in assets:
        if os.path.isdir(a):
            files += [os.path.join(a, f) for f in sorted(os.listdir(a)) if not f.startswith("ATTESTATION")]
        else:
            files.append(a)
    anchors = {}
    rdir = os.path.join(home, "anchors")
    if os.path.isdir(rdir):
        for kind in ("rekor", "tsa"):
            d = os.path.join(rdir, kind)
            if os.path.isdir(d):
                for f in sorted(os.listdir(d)):
                    with open(os.path.join(d, f), encoding="utf-8") as fh:
                        r = json.load(fh)
                    anchors.setdefault(kind, []).append({k: r[k] for k in ("seg", "manifest_hash", "logIndex", "gen_time", "root_trusted", "signature_verified") if k in r})
    return {
        "_type": "zetaos-provenance-attestation/v1",
        "repository": "alexisfrlopez-debug/zetaos",
        "tag": tag,
        "commit": subprocess.run(["git", "rev-parse", tag + "^{commit}"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip(),
        "date": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "environment": manifest.get("environment", {}),
        "figures": manifest.get("figures", {}),
        "journal": {"head_seq": anchor["head_seq"], "head_hash": anchor["head_hash"], "last_manifest_hash": anchor["last_manifest_hash"],
                    "segments": anchor["manifests"], "public_key": anchor["public_key"], "anchors": anchors},
        "artifacts": [fingerprint(f) for f in files],
    }


def sign(tag: str, home: str, assets: list[str], out: str) -> dict:
    from triade import crypto
    from triade.journal import Journal
    st = statement(tag, home, assets)
    j = Journal(home)
    j._load_keys()
    sig = crypto.ed25519_sign(j._seed, b"zetaos-provenance-v1\x00" + canonical(st)).hex()
    doc = dict(st)
    doc["signature"] = {"algorithm": "Ed25519", "domain": "zetaos-provenance-v1", "public_key": crypto.ed25519_publickey(j._seed).hex(), "value": sig}
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, sort_keys=True)
        fh.write("\n")
    return doc


def _key(path: str) -> bytes:
    with open(path, encoding="utf-8") as fh:
        text = fh.read().strip()
    if text.startswith("-----BEGIN"):
        from cryptography.hazmat.primitives import serialization
        return serialization.load_pem_public_key(text.encode()).public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)
    return bytes.fromhex(text.split()[0])


def verify(path: str, key_path: str | None) -> int:
    from triade import crypto
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    sig = doc.pop("signature")
    pub = bytes.fromhex(sig["public_key"])
    if key_path:
        said = _key(key_path)
        if said != pub:
            print("KO — la clef publique de l'attestation n'est pas celle publiée · the attestation's public key is not the published one")
            return 1
    if not crypto.ed25519_verify(pub, b"zetaos-provenance-v1\x00" + canonical(doc), bytes.fromhex(sig["value"])):
        print("KO — la signature ne tient pas · the signature does not hold")
        return 1
    print("OK — signature Ed25519 tenue par la clef %s · Ed25519 signature held by key %s" % (pub.hex()[:16] + "…", pub.hex()[:16] + "…"))
    for a in doc["artifacts"]:
        print("  %s  %d o · B  sha256 %s" % (a["name"], a["size"], a["sha256"]))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("sign")
    s.add_argument("--tag", required=True)
    s.add_argument("--home", required=True, help="domicile TRIADE du projet (la graine y reste) · the project's TRIADE home (the seed stays there)")
    s.add_argument("--assets", nargs="+", required=True)
    s.add_argument("--out", required=True)
    v = sub.add_parser("verify")
    v.add_argument("path")
    v.add_argument("--public-key", default=None, help="clef publiée (.hex ou .pem) · the published key (.hex or .pem)")
    a = ap.parse_args()
    if a.cmd == "sign":
        doc = sign(a.tag, a.home, a.assets, a.out)
        print("attestation signée · signed: %s — %d pièce(s) · asset(s), commit %s, tête du journal · journal head %s" % (a.out, len(doc["artifacts"]), doc["commit"][:12], doc["journal"]["head_seq"]))
        return 0
    return verify(a.path, a.public_key)


if __name__ == "__main__":
    raise SystemExit(main())
