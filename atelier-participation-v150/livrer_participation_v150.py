#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA LIVRAISON DU POUSSEUR v1.2.4 AU /LIVRABLES DU COFFRE (le
19/12/2026, S02-Bêta) : PUSHER-PARTICIPATION-WINDOWS-V124.zip téléversé PAR
LE JETON RELAIS (la voie d'antan — le compte de service n'a pas le quota de
création, l'erreur 403 storageQuotaExceeded nommée à l'Entrée 583 ; le relais
porte le quota), la recoupe md5 au retour, le repli SA D263 conservé.

Les fonctions sont celles de scripts/drive_sync.py du dépôt (l'éprouvé),
autonomes ici pour ne pas toucher au checkout partiel.
"""
import base64
import hashlib
import json
import pathlib
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request

DEPOT = pathlib.Path("/home/z/my-project/triade-git")
GDRIVE = DEPOT / ".gdrive"
TOKEN_FILE = GDRIVE / "oauth_token_relais.json"
SA_FILES = sorted(GDRIVE.glob("*sa*.json"))
STATE_FILE = GDRIVE / "state.json"
LIVRABLES_ID = "1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ"   # le /livrables du coffre
API = "https://www.googleapis.com/drive/v3"
UPLOAD = "https://www.googleapis.com/upload/drive/v3"

PIECES = [
    ("/home/z/my-project/atelier/participation-v150/PUSHER-PARTICIPATION-WINDOWS-V124.zip",
     "PUSHER-PARTICIPATION-WINDOWS-V124.zip"),
]


class Erreur(RuntimeError):
    pass


def _http_raw(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        return e.code, e.read(), dict(e.headers)


def _sa_access_token():
    if not SA_FILES:
        return None
    sa = json.loads(SA_FILES[0].read_text())
    if not sa.get("private_key") or not sa.get("client_email"):
        return None

    def b64u(b):
        return base64.urlsafe_b64encode(b).rstrip(b"=").decode()

    now = time.time()
    header = {"alg": "RS256", "typ": "JWT", "kid": sa.get("private_key_id", "")}
    claims = {"iss": sa["client_email"], "scope": "https://www.googleapis.com/auth/drive",
              "aud": "https://oauth2.googleapis.com/token",
              "iat": int(now), "exp": int(now) + 3500}
    signing_input = (b64u(json.dumps(header, separators=(",", ":")).encode())
                     + "." + b64u(json.dumps(claims, separators=(",", ":")).encode())).encode()
    with tempfile.NamedTemporaryFile(suffix=".pem", delete=False) as kf:
        kf.write(sa["private_key"].encode())
        keytmp = kf.name
    try:
        import subprocess as _sp
        p = _sp.run(["openssl", "dgst", "-sha256", "-sign", keytmp],
                    input=signing_input, stdout=_sp.PIPE, stderr=_sp.PIPE)
        if p.returncode != 0:
            return None
        jwt = signing_input + b"." + b64u(p.stdout).encode()
        data = urllib.parse.urlencode({
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": jwt.decode()}).encode()
        req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data,
                                     headers={"Content-Type": "application/x-www-form-urlencoded"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r).get("access_token")
    except Exception:
        return None
    finally:
        import os as _os
        _os.unlink(keytmp)


def jeton(force=False):
    now = time.time()
    if not force and STATE_FILE.exists():
        try:
            st = json.loads(STATE_FILE.read_text())
            if st.get("expires_at", 0) > now + 60:
                return st["access_token"]
        except Exception:
            pass
    tok = json.loads(TOKEN_FILE.read_text())
    data = urllib.parse.urlencode({
        "client_id": tok["client_id"], "client_secret": tok["client_secret"],
        "refresh_token": tok["refresh_token"], "grant_type": "refresh_token"}).encode()
    st, body, _ = _http_raw(tok["token_uri"], data=data, headers={
        "Content-Type": "application/x-www-form-urlencoded"})
    if st != 200:
        sa_tok = _sa_access_token()
        if sa_tok:
            STATE_FILE.write_text(json.dumps({"access_token": sa_tok, "via": "sa",
                                              "expires_at": now + 3500}))
            return sa_tok
        raise Erreur(f"rafraîchissement OAuth échoué (HTTP {st})")
    obj = json.loads(body)
    STATE_FILE.write_text(json.dumps({"access_token": obj["access_token"],
                                      "via": "relais",
                                      "expires_at": now + int(obj.get("expires_in", 3600))}))
    return obj["access_token"]


def api(method, url, body=None, retry=True):
    headers = {"Authorization": "Bearer " + jeton()}
    data = None
    if body is not None:
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        if e.code == 401 and retry:
            jeton(force=True)
            return api(method, url, body, retry=False)
        raise Erreur(f"API {method} {url[:80]}… HTTP {e.code} : {e.read()[:200]!r}")


def list_folder(folder_id):
    out = {}
    token = None
    while True:
        params = {"q": f"'{folder_id}' in parents and trashed = false",
                  "pageSize": "200",
                  "fields": "nextPageToken,files(id,name,mimeType,md5Checksum,size)"}
        if token:
            params["pageToken"] = token
        st, body, _ = api("GET", API + "/files?" + urllib.parse.urlencode(params))
        obj = json.loads(body)
        for f in obj.get("files", []):
            out[f["name"]] = f
        token = obj.get("nextPageToken")
        if not token:
            return out


def md5_of(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def resumable_upload(init_url, metadata, path, init_method="POST"):
    size = path.stat().st_size
    st, body, headers = api(init_method, init_url, body=metadata)
    if st not in (200, 201):
        raise Erreur(f"init upload HTTP {st} : {body[:200]!r}")
    session_uri = headers.get("Location")
    if not session_uri:
        raise Erreur("session de téléversement sans URL")
    n = 0
    with open(path, "rb") as f:
        while True:
            chunk = f.read(8 << 20)
            if not chunk:
                break
            n += len(chunk)
            debut, fin = n - len(chunk), n - 1
            req = urllib.request.Request(session_uri, data=chunk, method="PUT",
                                         headers={"Content-Length": str(len(chunk)),
                                                  "Content-Range": f"bytes {debut}-{fin}/{size}"})
            try:
                with urllib.request.urlopen(req, timeout=600) as r:
                    r.read()
            except urllib.error.HTTPError as e:
                if e.code == 308:
                    # 308 Resume Incomplete : LA réponse attendue des blocs
                    # intermédiaires (le bord confirme la plage reçue)
                    e.read()
                    continue
                raise Erreur(f"téléversement HTTP {e.code} à {debut} : {e.read()[:200]!r}")
    print(f"    {n:,} octets envoyés ({n == size and 'complets' or 'ÉCART !'})")
    return n == size


print("LA LIVRAISON DU POUSSEUR v1.2.4 AU /LIVRABLES DU COFFRE (le jeton relais)")
ent = list_folder(LIVRABLES_ID)
print(f"    le /livrables lu : {len(ent)} pièces")
for chemin, nom in PIECES:
    p = pathlib.Path(chemin)
    md5_local = md5_of(p)
    if nom in ent:
        existant = ent[nom]
        if existant.get("md5Checksum") == md5_local:
            print(f"[déjà] {nom} — md5 {md5_local[:12]}… IDENTIQUE : rien à faire")
            continue
        print(f"[mise à jour] {nom} existe au bord (md5 divergent) — remplacé")
        st = resumable_upload(f"{UPLOAD}/files/{existant['id']}?uploadType=resumable",
                              {}, p, init_method="PATCH")
    else:
        print(f"[création] {nom} — {p.stat().st_size:,} o — md5 {md5_local[:12]}…")
        st = resumable_upload(UPLOAD + "/files?uploadType=resumable",
                              {"name": nom, "parents": [LIVRABLES_ID]}, p)
    # LA RECOUPE : le bord relu, md5 == local
    ent2 = list_folder(LIVRABLES_ID)
    f = ent2.get(nom)
    if not f or f.get("md5Checksum") != md5_local or int(f.get("size", "0")) != p.stat().st_size:
        print(f"ROUGE : la recoupe échoue pour {nom}")
        sys.exit(2)
    print(f"[recoupe] {nom} — le bord relu : {int(f['size']):,} o, md5 {f['md5Checksum'][:12]}… == local — VERT")
print("LA LIVRAISON EST VERTE.")
