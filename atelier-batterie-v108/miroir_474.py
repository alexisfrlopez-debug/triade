#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE MIROIR AU COFFRE (l'Entrée 474 — le run consigné, le correctif
v1081 livré) : les registres racine worklog.md et REPRISE_PROJET.md mis à jour
PAR LE PATCH DU MÉDIA, puis les copies du dossier TRIADE-sauvegarde-git. La
voie du compte de service z-ai-811@physichong (writer hérité aux registres et
au dossier de sauvegarde — vérifié aux permissions AVANT le geste, la voie
mesurée depuis l'Entrée 473)."""
import json
import pathlib
import urllib.parse
import urllib.request

from google.oauth2 import service_account
import google.auth.transport.requests

CLEF_SA = "/home/z/my-project/triade/gcp-service-account.json"


def jeton_sa():
    cred = service_account.Credentials.from_service_account_file(
        CLEF_SA, scopes=["https://www.googleapis.com/auth/drive"])
    cred.refresh(google.auth.transport.requests.Request())
    return cred.token


def patch_media(tok, file_id, chemin):
    data = pathlib.Path(chemin).read_bytes()
    req = urllib.request.Request(
        f"https://www.googleapis.com/upload/drive/v3/files/{file_id}?uploadType=media",
        data=data, method="PATCH",
        headers={"Authorization": f"Bearer {tok}",
                 "Content-Type": "text/plain; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read().decode())


def liste_dossier(tok, dossier_id):
    q = urllib.parse.quote(f"'{dossier_id}' in parents and trashed=false")
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files?fields=files(id,name,size)"
        f"&pageSize=50&q={q}",
        headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())["files"]


def televerse_multipart(tok, nom, parent, octets_):
    frontieres = "tr314d3k1t"
    meta = {"name": nom, "parents": [parent]}
    corps = ("--" + frontieres + "\r\n"
             "Content-Type: application/json; charset=UTF-8\r\n\r\n"
             + json.dumps(meta) + "\r\n"
             + "--" + frontieres + "\r\n"
             "Content-Type: application/octet-stream\r\n\r\n").encode("utf-8")
    corps += octets_ + ("\r\n--" + frontieres + "--\r\n").encode()
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
        data=corps, method="POST",
        headers={"Authorization": f"Bearer {tok}",
                 "Content-Type": f"multipart/related; boundary={frontieres}"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read().decode())["id"]


def main():
    tok = jeton_sa()
    print("[miroir] le jeton du compte de service frappé (la voie mesurée)")
    # 1 · les registres racine
    for nom, fid, chemin in (
            ("worklog.md", "16-v2gpK_RmWV70zydK4CNxSJ8Uw-MO41",
             "/home/z/my-project/coffre/worklog.md"),
            ("REPRISE_PROJET.md", "15zjVtOamdR909K9d8-f8BBNQT7EU2tJk",
             "/home/z/my-project/coffre/REPRISE_PROJET.md")):
        d = patch_media(tok, fid, chemin)
        print(f"[miroir] {nom} mis à jour au coffre (id {fid}) — "
              f"{int(d.get('size', 0)):,} o · md5 {d.get('md5Checksum', '')[:10]}…")
    # 2 · les copies du dossier TRIADE-sauvegarde-git
    DOS = "1ZzvJjLlGyVW4YKnXWdAgZO0IjFETKOZY"
    fichiers = liste_dossier(tok, DOS)
    print(f"[miroir] TRIADE-sauvegarde-git : {len(fichiers)} pièces")
    for f in fichiers:
        print(f"  - {f['name']} ({f.get('size', '?')} o, id {f['id']})")
    for nom, chemin in (("worklog.md", "/home/z/my-project/coffre/worklog.md"),
                        ("REPRISE_PROJET.md", "/home/z/my-project/coffre/REPRISE_PROJET.md")):
        existant = next((f for f in fichiers if f["name"] == nom), None)
        if existant:
            d = patch_media(tok, existant["id"], chemin)
            print(f"[miroir] la copie {nom} au TRIADE-sauvegarde-git mise à jour "
                  f"({int(d.get('size', 0)):,} o)")
        else:
            fid = televerse_multipart(tok, nom, DOS, pathlib.Path(chemin).read_bytes())
            print(f"[miroir] la copie {nom} posée au TRIADE-sauvegarde-git (id {fid})")


if __name__ == "__main__":
    main()
