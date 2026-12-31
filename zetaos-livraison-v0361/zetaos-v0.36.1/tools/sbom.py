"""La liste des composants du dépôt au format CycloneDX 1.5 — les versions lues sur la machine quand elles y vivent.

    python3 tools/sbom.py [--zeta 2.33.0] [--electron 45.8.2] [--repo-version 0.31.0]
                          (depuis la racine du dépôt · from the repository root)

Écrit `triade/sbom.cdx.json`. Les composants externes facultatifs (bubblewrap, rclone,
cryptography) ne figurent que s'ils sont présents : la liste dit ce qui a réellement servi.
Aucune composante n'est inventée : une version illisible n'entre pas.

The repository's component list in CycloneDX 1.5 — versions read from the machine when they
live there. Writes `triade/sbom.cdx.json`. Optional external components (bubblewrap, rclone,
cryptography) appear only when present: the list tells what actually served. Nothing is
invented: a version that cannot be read does not enter.
"""
import argparse
import datetime
import json
import os
import platform
import re
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "triade"))


def tool_version(name):
    exe = shutil.which(name)
    if not exe:
        return None
    try:
        out = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=20).stdout
    except (OSError, subprocess.TimeoutExpired):
        return None
    m = re.search(r"(\d+\.\d+\.\d+)", out)
    return m.group(1) if m else None


def couche_version():
    """La version de la Couche, lue au titre de son README — une seule source · the Layer's version, read from its README's title — one source only."""
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "couche", "README.md"), encoding="utf-8") as fh:
        m = re.search(r"v(\d+\.\d+\.\d+)", fh.read(400))
    if not m:
        raise SystemExit("la version de la Couche est illisible · the Layer's version is unreadable")
    return m.group(1)


def component(name, version, ident, licenses, kind="library", scope="required", description=""):
    if not version:
        return None
    return {
        "type": kind, "bom-ref": ident, "name": name, "version": version, "scope": scope,
        "description": description,
        "licenses": [{"license": {"id": lic}} for lic in licenses] if licenses else [],
        "purl": "pkg:generic/%s@%s" % (name.lower(), version),
    }


WEB_ENGINE = ("chromium", "electron", "node", "npm", "zeta", "console")


def check(path: str) -> int:
    """Le cœur ne dépend d'aucun moteur web : lu au SBOM produit, non déclaré · the core depends on no web engine: read from the produced SBOM, not declared."""
    with open(path, encoding="utf-8") as fh:
        doc = json.load(fh)
    names = [c.get("name", "").lower() for c in doc.get("components", [])]
    # « zetaos-couche » est le paquet de la Couche, non le shell Zeta : il se nomme à part · "zetaos-couche" is the Layer's package, not the Zeta shell: it is named apart
    guilty = [n for n in names if any(w in n for w in WEB_ENGINE) and n != "zetaos-couche"]
    if guilty:
        print("KO — le SBOM du cœur porte un moteur web ou la console : %s · the core's SBOM carries a web engine or the console: %s" % (", ".join(guilty), ", ".join(guilty)))
        return 1
    print("OK — %d composants, aucun moteur web ni console : %s · %d components, no web engine nor console" % (len(names), ", ".join(sorted(names)), len(names)))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="liste des composants · component list")
    ap.add_argument("--repo-version", default="0.31.0")
    ap.add_argument("--zeta", default=None, help="version du shell posée par la Couche · the shell version laid by the Layer")
    ap.add_argument("--electron", default=None)
    ap.add_argument("--out", default=os.path.join(ROOT, "triade", "sbom.cdx.json"))
    ap.add_argument("--check", action="store_true", help="vérifie que le SBOM du cœur ne porte aucun moteur web (Chromium, Electron, Node, npm, le shell Zeta) ni la console d'audit — échoue sinon · checks that the core's SBOM carries no web engine (Chromium, Electron, Node, npm, the Zeta shell) nor the audit console — fails otherwise")
    a = ap.parse_args()
    if a.check:
        return check(a.out)

    import triade  # noqa: E402  (the core's own version)

    comps = [
        component("triade", triade.__version__, "pkg:generic/triade", ["Apache-2.0"], "application",
                  description="Le cœur TRIADE · the TRIADE core (format 2)"),
        component("zetaos-couche", couche_version(), "pkg:generic/zetaos-couche", ["Apache-2.0"], "application",
                  description="La Couche portable · the portable Layer"),
    ]
    try:
        import cryptography  # noqa: E402
        comps.append(component("cryptography", cryptography.__version__, "pkg:pypi/cryptography",
                               ["Apache-2.0", "BSD-3-Clause"], scope="optional",
                               description="Voie rapide du cœur ; la voie Python pur n'en a pas besoin · the core's fast route; the pure-Python route needs it not"))
    except ImportError:
        pass
    # le cœur Rust et ses bibliothèques, lues au fichier de verrouillage · the Rust core and its libraries, read at the lockfile
    lock = os.path.join(ROOT, "triade-rs", "Cargo.lock")
    rust = {"triade-rs": (["Apache-2.0"], "application", "Le cœur TRIADE en Rust — la seconde lecture du format 2 · the TRIADE core in Rust — format 2's second reading"),
            "ed25519-dalek": (["BSD-3-Clause"], "library", "Signatures Ed25519 et Ed25519ph · Ed25519 and Ed25519ph signatures"),
            "chacha20poly1305": (["Apache-2.0", "MIT"], "library", "Chiffrement authentifié · authenticated encryption"),
            "hkdf": (["Apache-2.0", "MIT"], "library", "Dérivation de clés HKDF-SHA-256 · HKDF-SHA-256 key derivation"),
            "sha2": (["Apache-2.0", "MIT"], "library", "SHA-256 et SHA-512 · SHA-256 and SHA-512"),
            "hex": (["Apache-2.0", "MIT"], "library", "Encodage hexadécimal · hexadecimal encoding"),
            "ureq": (["MIT", "Apache-2.0"], "library", "Le client HTTP du registre de transparence, TLS rustls · the transparency log's HTTP client, rustls TLS"),
            "p256": (["Apache-2.0", "MIT"], "library", "ECDSA P-256-SHA256 — la signature du point de contrôle du registre · ECDSA P-256-SHA256 — the log checkpoint's signature"),
            "base64": (["MIT", "Apache-2.0"], "library", "Encodage base64 des reçus · the receipts' base64 encoding")}
    versions = {}
    if os.path.isfile(lock):
        name = None
        for line in open(lock, encoding="utf-8"):
            line = line.strip()
            if line.startswith("name = "):
                name = line[7:].strip('"')
            elif line.startswith("version = ") and name in rust:
                versions.setdefault(name, line[10:].strip('"'))
                name = None
    for crate, (lics, kind, desc) in rust.items():
        comps.append(component(crate, versions.get(crate), "pkg:cargo/" + crate, lics, kind, description=desc))
    rustc = tool_version("rustc") or (tool_version(os.path.expanduser("~/.cargo/bin/rustc")) if os.path.exists(os.path.expanduser("~/.cargo/bin/rustc")) else None)
    comps.append(component("rustc", rustc, "pkg:generic/rustc", ["Apache-2.0", "MIT"], "platform", scope="optional",
                           description="La chaîne Rust, quand elle est posée · the Rust toolchain, when laid"))
    comps.append(component("python", platform.python_version(), "pkg:generic/python", ["PSF-2.0"], "platform"))
    comps.append(component("bubblewrap", tool_version("bwrap"), "pkg:generic/bubblewrap", ["LGPL-2.0-or-later"],
                           scope="optional", description="Confinement du monde Windows · confinement of the Windows world"))
    comps.append(component("rclone", tool_version("rclone"), "pkg:generic/rclone", ["MIT"], scope="optional",
                           description="Sauvegarde chiffrée côté client · client-side encrypted backup"))
    comps.append(component("zeta", a.zeta, "pkg:generic/zeta", [], scope="optional",
                           description="Le shell (navigateur Zeta), livré par son propre dépôt · the shell, delivered by its own repository"))
    comps.append(component("electron", a.electron, "pkg:generic/electron", ["MIT"], scope="optional",
                           description="Socle du shell · the shell's base"))
    comps = [c for c in comps if c]

    doc = {
        "bomFormat": "CycloneDX", "specVersion": "1.5",
        "serialNumber": "urn:uuid:" + __import__("uuid").uuid5(__import__("uuid").NAMESPACE_URL, "zetaos/%s/%s" % (a.repo_version, datetime.date.today().isoformat())).__str__(),
        "version": 1,
        "metadata": {
            "timestamp": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "component": {"type": "application", "bom-ref": "pkg:generic/zetaos", "name": "zetaos", "version": a.repo_version,
                          "licenses": [{"license": {"id": "Apache-2.0"}}],
                          "description": "ZetaOS — la Couche, le cœur TRIADE, les documents · the Layer, the TRIADE core, the documents"},
            "properties": [{"name": "zetaos:distribution", "value": platform.platform()}],
        },
        "components": comps,
    }
    with open(a.out, "w", encoding="utf-8") as fh:
        json.dump(doc, fh, indent=1, ensure_ascii=False, sort_keys=True)
        fh.write("\n")
    print("SBOM : %d composants écrits à · components written to %s" % (len(comps), os.path.relpath(a.out, ROOT)))
    for c in comps:
        print("  - %s %s (%s)" % (c["name"], c["version"], ", ".join(l["license"]["id"] for l in c["licenses"]) or "licence non précisée · licence not stated"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
