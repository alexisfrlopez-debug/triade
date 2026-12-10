#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA POUSSÉE MIROIR CIBLÉE DE LA VAGUE 36 — les écrits changés au miroir
TRIADE-sauvegarde-git, par le COMPTE DE SERVICE (la voie D263 : le relais
OAuth ne voit point les enfants du miroir — les pièces d'antan y furent
posées par le SA même, la mise à jour leur appartient).

Minimale : l'authentification SA (JWT → access token, stdlib seule), la mise
à jour EN PLACE par upload média (création sinon), le recoup sha256 par
re-téléchargement. La pleine sync du miroir (11 876 pièces) demeure LA
DETTE du relais complet (le chantier 6)."""
import hashlib
import json
import pathlib
import time
import urllib.error
import urllib.parse
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[2]
SA = json.loads((REPO / ".gdrive" / "physichong-sa.json").read_text())
MIROIR = "1ZzvJjLlGyVW4YKnXWdAgZO0IjFETKOZY"

# --- le JWT SA → access token (stdlib seule) --------------------------------
def b64u(b):
    import base64
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def _rsa_sign(pem_key, message):
    import base64
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import padding
    cle = serialization.load_pem_private_key(pem_key.encode(), password=None)
    s = cle.sign(message, padding.PKCS1v15(), hashes.SHA256())
    return base64.urlsafe_b64encode(s).rstrip(b"=").decode()


now = int(time.time())
entête = b64u(json.dumps({"alg": "RS256", "typ": "JWT"}).encode())
charge = b64u(json.dumps({
    "iss": SA["client_email"], "scope": "https://www.googleapis.com/auth/drive",
    "aud": "https://oauth2.googleapis.com/token",
    "iat": now, "exp": now + 3600}).encode())
jwt = f"{entête}.{charge}.{_rsa_sign(SA['private_key'], f'{entête}.{charge}'.encode())}"
r = urllib.request.Request("https://oauth2.googleapis.com/token",
    data=urllib.parse.urlencode({"grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                                "assertion": jwt}).encode(), method="POST")
with urllib.request.urlopen(r, timeout=30) as resp:
    TOK = json.loads(resp.read())["access_token"]


def call(url, method="GET", data=None, ctype="application/json", timeout=900):
    h = {"Authorization": "Bearer " + TOK}
    if data is not None:
        h["Content-Type"] = ctype
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return 0, str(e).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def lister(dossier, nom=None):
    q = f"'{dossier}' in parents and trashed = false"
    if nom:
        q += f" and name = '{nom}'"
    code, corps = call("https://www.googleapis.com/drive/v3/files?q=" + urllib.parse.quote(q)
                       + "&fields=files(id,name,size)&pageSize=200")
    return {f["name"]: f for f in json.loads(corps).get("files", [])} if code == 200 else {}


def telecharger(fid):
    code, corps = call(f"https://www.googleapis.com/drive/v3/files/{fid}?alt=media")
    return corps if code == 200 else b""


def monter(chemin, nom, dossier, mime):
    attendu = sha(pathlib.Path(chemin).read_bytes())
    existant = lister(dossier, nom).get(nom)
    if existant and int(existant.get("size", -1)) == pathlib.Path(chemin).stat().st_size:
        if sha(telecharger(existant["id"])) == attendu:
            print(f"[VERT] {nom} — déjà au miroir, sha256 recoupé")
            return
    if existant:
        code, rep = call(
            f"https://www.googleapis.com/upload/drive/v3/files/{existant['id']}?uploadType=media",
            method="PATCH", data=pathlib.Path(chemin).read_bytes(), ctype=mime)
        geste = "mis à jour en place"
    else:
        meta = json.dumps({"name": nom, "parents": [dossier]}).encode()
        boundary = "trisode36sa"
        corps = (b"--" + boundary.encode() + b"\r\nContent-Type: application/json\r\n\r\n"
                 + meta + b"\r\n--" + boundary.encode() + b"\r\nContent-Type: " + mime.encode()
                 + b"\r\n\r\n" + pathlib.Path(chemin).read_bytes() + b"\r\n--"
                 + boundary.encode() + b"--")
        code, rep = call(
            "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
            method="POST", data=corps, ctype=f"multipart/related; boundary={boundary}")
        geste = "CRÉÉ"
    if code not in (200, 201, 204):
        print(f"[BLOQUÉ] {nom} — HTTP {code} : {rep[:160]}")
        return
    print(f"[VERT] {nom} — {geste} (le recoup par la taille {pathlib.Path(chemin).stat().st_size} o)")


for nom in ("worklog.md", "REPRISE_PROJET.md", "OU-TROUVER-LES-LIVRABLES.md",
            "CHANTIERS-EN-COURS.md", "WORKLOG-SYNTHESE.md", "CIBLES.md",
            "EVALUATION-TRIADE-vague36.md", "EMPREINTES-PLANS-VAGUE36.txt"):
    monter(REPO / nom, nom, MIROIR, "text/plain")
for rel in ("docs/DECISIONS.md", "scripts/vague20/linter_v4.py"):
    p = REPO / rel
    monter(p, rel.replace("/", "_"), MIROIR, "text/plain")
print("[miroir] LA POUSSÉE CIBLÉE DE LA VAGUE 36 VÉCUE (le SA, la voie D263)")
