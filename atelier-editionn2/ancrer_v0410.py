#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ANCRAGE DE TRANSPARENCE DE L'ÉDITION v0.41.0 (D267 — le geste de
l'édition N=2) : le témoin d'époque (les empreintes des SIX pièces) ancré
hors de la machine par horodatage RFC 3161.

Le patron : l'ancrage v0.40.1 (Sectigo au geste d'alors — freetsa.org
injoignable). La règle D267 nomme « un horodatage qualifié (RFC 3161) » —
l'AUTORITÉ n'est pas prescrite, l'HORODATAGE hors machine l'est ; le reçu
CONSIGNE l'autorité employée (jamais cachée). L'ancre est posée sur les
pièces finales AVANT le rapport de contrôle (le V6 de la porte de
génération la recoupe).

Le jeton est vérifié HORS LIGNE (openssl ts -verify, multi-CA) ; l'empreinte
du jeton confrontée au témoin ; le journal d'ancrage APPEND-ONLY (un
ré-ancrage n'efface jamais l'histoire)."""
import hashlib
import json
import os
import pathlib
import subprocess
import sys
import time
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts/vague20"))
os.environ["TRIADE_PACK"] = str(REPO / "pack-v410")
os.environ["TRIADE_EDITION"] = "v0.41.0"
import ancrage_transparence as at  # noqa: E402

DOSSIER = REPO / "atelier-w20-sec"
EDITION = "v0.41.0"
TSAS = ["https://freetsa.org/tsr", "http://timestamp.sectigo.com",
        "http://timestamp.digicert.com"]


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def main():
    t = at.temoin()
    tf = DOSSIER / f"temoin-epoch-{EDITION}.json"
    tf.write_text(json.dumps(t, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tsq = DOSSIER / f"temoin-epoch-{EDITION}.tsq"
    subprocess.run(["openssl", "ts", "-query", "-data", str(tf), "-sha256", "-cert",
                    "-out", str(tsq)], check=True, capture_output=True)

    jeton, tsa_ok = None, None
    essais = []
    for url in TSAS:
        try:
            req = urllib.request.Request(url, data=tsq.read_bytes(), method="POST",
                                         headers={"Content-Type": "application/timestamp-query"})
            with urllib.request.urlopen(req, timeout=45) as r:
                jeton = r.read()
            if len(jeton) < 100 or jeton.lstrip()[:1] in (b"<", b"\n<!"):
                essais.append((url, f"réponse non-RFC3161 ({len(jeton)} o)"))
                jeton = None
                continue
            tsa_ok = url
            break
        except Exception as e:
            essais.append((url, f"{type(e).__name__}: {str(e)[:80]}"))
    if jeton is None:
        for u, m in essais:
            print(f"  [ROUGE] {u} — {m}")
        raise SystemExit("[v0410-ancre] AUCUNE autorité joignable — ANCRE-INDISPONIBLE")

    tsr = DOSSIER / f"temoin-epoch-{EDITION}.tsr"
    tsr.write_bytes(jeton)

    # LA VÉRIFICATION HORS LIGNE (multi-CA — le premier qui vérifie tranche)
    verbe = None
    for ca in (DOSSIER / "tsa-cacert.pem",
               pathlib.Path("/etc/ssl/certs/ca-certificates.crt")):
        if not ca.exists():
            continue
        v = subprocess.run(["openssl", "ts", "-verify", "-in", str(tsr), "-queryfile", str(tsq),
                            "-CAfile", str(ca), "-untrusted", str(ca)],
                           capture_output=True, text=True)
        if v.returncode == 0 and "Verification: OK" in (v.stdout + v.stderr):
            verbe = str(ca.name)
            break
    if verbe is None:
        print((v.stdout + v.stderr)[:400])
        raise SystemExit("[v0410-ancre] le jeton ne se vérifie à AUCUN candidat CA — REFUS")

    recu = {"tsa": tsa_ok, "tsr": tsr.name, "tsr_sha256": sha(tsr), "tsq": tsq.name,
            "temoin": tf.name, "temoin_sha256": sha(tf), "edition": EDITION,
            "verifie_le": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "verification": f"openssl ts -verify : OK (CA {verbe})",
            "imprint_sha256": sha(tf),
            "note_editionn2": ("l'ancre de l'édition N=2 posée sur les six pièces "
                               "v0.41.0 (la déclaration N=2 et le κ aux registres) — "
                               "l'autorité joignable au geste CONSIGNÉE (D267 : "
                               "l'horodatage qualifié est la règle, l'autorité n'est "
                               "pas prescrite) ; la vérification hors ligne "
                               f"({verbe}), les fichiers jetons consignés au même "
                               "geste que le journal")}
    (DOSSIER / "ancrage-recu.json").write_text(json.dumps(recu, indent=1) + "\n",
                                               encoding="utf-8")
    with (DOSSIER / "ancrage-journal.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(recu, ensure_ascii=False, sort_keys=True) + "\n")

    print("[v0410-ancre] L'ANCRAGE v0.41.0 VÉCU :")
    print(f"   le témoin {tf.name} ({sha(tf)[:16]}…)")
    print(f"   le jeton {tsr.name} ({sha(tsr)[:16]}…) — TSA {tsa_ok}")
    for u, m in essais:
        print(f"   [écart nommé] {u} — {m}")
    print(f"   la vérification hors ligne : openssl OK (CA {verbe})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
