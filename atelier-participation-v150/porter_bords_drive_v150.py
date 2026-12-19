#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE PORT DES BORDS DRIVE (le 19/12/2026, S02-Bêta — l'Entrée 613) :
les registres portés à jour aux DEUX bords du coffre (la racine + Reprise/),
chaque mise à jour RECoupée au md5 après l'envoi — le dépôt git est déjà porté
(commit 8b0e6e9 poussé) : LES TROIS BORDS vivront à l'état 613.
"""
import hashlib
import json
import pathlib
import sys
import urllib.error
import urllib.parse
import urllib.request

DEPOT = pathlib.Path("/home/z/my-project/triade-git")
GDRIVE = DEPOT / ".gdrive"
STATE_FILE = GDRIVE / "state.json"
API = "https://www.googleapis.com/drive/v3"
UPLOAD = "https://www.googleapis.com/upload/drive/v3"

# (fichier local, nom au bord, [ids des copies à mettre à jour])
PORTS = [
    ("OU-TROUVER-LES-LIVRABLES.md", "OU-TROUVER-LES-LIVRABLES.md",
     ["1S6_07Ic3rt4tK_gvMGr1AiqvUMrYSCUN",        # la racine
      "14IQhq7V1qlDn4uEiryQwjGKDopmRawW4"]),       # Reprise/
    ("INVENTAIRE-PACKS-20261218.txt", "INVENTAIRE-PACKS-20261218.txt",
     ["1SiBNdxfPieyzS0PoVkK5LOxZI4vLBALR"]),       # la racine seule
    ("worklog.md", "worklog.md",
     ["11X2mZlejhRHdTc019dzy1xB0Z7ikDFi-",        # la racine
      "1xzimZP6yGHNZZfMiv5ThNI7rqEkld4V9"]),       # Reprise/
    ("TABLEAU-DE-BORD.md", "tableau-vivant.md",
     ["17tPfmLxE7ettjj9wVAM1k0ssDebydKZb",        # la racine
      "1QAGuORblvi-pJ1lU71Sc-JG4YyuMzOgB"]),       # Reprise/
    ("REPRISE_PROJET.md", "REPRISE_PROJET.md",
     ["1vg8RGdoJscpu7zOJL93SzWh40G8mtlcg",        # la racine
      "1unlmueFuYkWMN8o5adQkTW7Fe4oYgEqY"]),       # Reprise/
    ("CHANTIERS-EN-COURS.md", "CHANTIERS-EN-COURS.md",
     ["1pC5GI5C4-aLHYNf4pgln4GiU9hVNQdkm",        # la racine
      "1ZsqDbkMm9YQ2i-DSL0iZOKoPGJlfOvP2"]),       # Reprise/
    ("REGISTRE-GROS-FICHIERS.md", "REGISTRE-GROS-FICHIERS.md",
     ["1lbSUM-sZfgw_7yBWcv0eOpnamFqwkEcF"]),       # Reprise/ seule
    ("WORKLOG-SYNTHESE.md", "WORKLOG-SYNTHESE.md",
     ["1b8qOr3OoGjNgwxx7Kc2oijLVm8g9uQsi",        # la racine
      "1pBrJTu7VHRB47PTBRgoNUXfpwqYY7ElN"]),       # Reprise/
    ("SESSIONS/S02/journal-annexe-S02.md", "journal-annexe-S02.md",
     ["1wy7y0xMiNE7ahFn6EBB_S96VAVM8v97V"]),       # Reprise/SESSIONS/S02/
]


class Erreur(RuntimeError):
    pass


def jeton(force=False):
    now = __import__("time").time()
    if not force and STATE_FILE.exists():
        try:
            st = json.loads(STATE_FILE.read_text())
            if st.get("expires_at", 0) > now + 60:
                return st["access_token"]
        except Exception:
            pass
    raise Erreur("le jeton relais doit être échangé d'abord (livrer_participation_v150.py)")


def api(method, url, body=None, data=None, content_type=None, retry=True):
    headers = {"Authorization": "Bearer " + jeton()}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if content_type:
        headers["Content-Type"] = content_type
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        raise Erreur(f"API {method} HTTP {e.code} : {e.read()[:150]!r}")


def md5f(p):
    h = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def maj_fichier(file_id, path):
    size = path.stat().st_size
    st, _, headers = api("PATCH", f"{UPLOAD}/files/{file_id}?uploadType=resumable", body={})
    session_uri = headers.get("Location")
    n = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(4 << 20)
            if not chunk:
                break
            n += len(chunk)
            req = urllib.request.Request(session_uri, data=chunk, method="PUT",
                                         headers={"Content-Length": str(len(chunk)),
                                                  "Content-Range": f"bytes {n - len(chunk)}-{n - 1}/{size}"})
            try:
                with urllib.request.urlopen(req, timeout=300) as r:
                    r.read()
            except urllib.error.HTTPError as e:
                if e.code == 308:
                    e.read()
                    continue
                raise Erreur(f"maj HTTP {e.code}")
    return n == size


def lire_md5(file_id):
    st, body, _ = api("GET", f"{API}/files/{file_id}?fields=md5Checksum,size")
    o = json.loads(body)
    return o.get("md5Checksum"), int(o.get("size", "0"))


# l'échange du jeton d'abord (le state vit de la livraison du pousseur)
import subprocess
subprocess.run([sys.executable, str(pathlib.Path("/home/z/my-project/atelier/participation-v150/livrer_participation_v150.py"))],
               capture_output=True, timeout=600)

print("LE PORT DES BORDS DRIVE (la racine + Reprise/) — l'Entrée 613")
for local, nom, ids in PORTS:
    p = DEPOT / local
    md5_local = md5f(p)
    for fid in ids:
        ok = maj_fichier(fid, p)
        md5_bord, taille_bord = lire_md5(fid)
        vert = ok and md5_bord == md5_local and taille_bord == p.stat().st_size
        print(f"  [{nom} → {fid[:10]}…] {taille_bord:,} o, md5 {str(md5_bord)[:12]}… {'VERT' if vert else 'ROUGE !'}")
        if not vert:
            sys.exit(2)
print("LES DEUX BORDS DRIVE PORTÉS À L'ÉTAT 613 — les trois bords vivent.")
