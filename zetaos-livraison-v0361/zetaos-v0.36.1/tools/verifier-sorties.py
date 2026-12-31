"""Vérifie les signatures cosign des sorties — chaque pièce contre la clef publique publiée · verifies the release outputs' cosign signatures — every piece against the published public key.

    python3 -I tools/verifier-sorties.py DOSSIER [CLEF_PUBLIQUE]      (cosign doit être posé · cosign must be installed)

FR — Pour chaque paquet `<pièce>.sigstore.json` du dossier, la pièce signée est vérifiée avec `docs/clefs/cosign.pub` (ou la
clef donnée) ; une pièce sans paquet, un paquet sans pièce, une signature qui ne tient pas : chacun est un échec nommé.
EN — For every `<piece>.sigstore.json` bundle in the folder, the signed piece is verified with `docs/clefs/cosign.pub` (or the
given key); a piece without a bundle, a bundle without a piece, a signature that does not hold: each is a named failure.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUFFIX = ".sigstore.json"


def main() -> int:
    if len(sys.argv) < 2:
        sys.stderr.write(__doc__)
        return 2
    folder = sys.argv[1]
    key = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "docs", "clefs", "cosign.pub")
    names = sorted(os.listdir(folder))
    bundles = [n for n in names if n.endswith(SUFFIX)]
    pieces = [n for n in names if not n.endswith(SUFFIX) and n != "cosign.pub"]
    failed = []
    if not bundles:
        failed.append("aucun paquet de signature · no signature bundle")
    for n in bundles:
        piece = n[: -len(SUFFIX)]
        if piece not in pieces:
            failed.append("paquet sans pièce · bundle without a piece: %s" % n)
            continue
        p = subprocess.run(["cosign", "verify-blob", "--key", key, "--bundle", os.path.join(folder, n), os.path.join(folder, piece)], capture_output=True, text=True)
        if p.returncode != 0 or "Verified OK" not in p.stdout + p.stderr:
            failed.append("signature qui ne tient pas · signature that does not hold: %s" % piece)
    for n in pieces:
        if n + SUFFIX not in bundles:
            failed.append("pièce sans paquet · piece without a bundle: %s" % n)
    for f in failed:
        print("KO  %s" % f)
    print("%d pièces vérifiées · pieces verified, %d échecs · failures (clef · key %s)" % (len(pieces) - len(failed), len(failed), os.path.basename(key)))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
