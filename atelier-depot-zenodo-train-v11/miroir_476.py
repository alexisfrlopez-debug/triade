#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE MIROIR AU COFFRE (l'Entrée 476) : les registres racine mis à
jour PAR LE PATCH DU MÉDIA, les copies du dossier TRIADE-sauvegarde-git, ET LE
DOSSIER NEUF du pack (atelier-depot-zenodo-train-v11) déposé au miroir — la
voie du compte de service z-ai-811@physichong (écrivain aux registres et au
dossier de sauvegarde — la voie mesurée depuis l'Entrée 473 ; la racine et le
/test demeurent LECTEUR, la sonde du 1/12)."""
import json
import pathlib
import urllib.parse
import urllib.request

from google.oauth2 import service_account
import google.auth.transport.requests

CLEF_SA = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
DOSSIER_SAUVEGARDE = "1ZzvJjLlGyVW4YKnXWdAgZO0IjFETKOZY"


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
        f"&pageSize=200&q={q}",
        headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=120) as r:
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


def cree_dossier(tok, nom, parent):
    corps = json.dumps({"name": nom, "mimeType": "application/vnd.google-apps.folder",
                        "parents": [parent]}).encode("utf-8")
    req = urllib.request.Request(
        "https://www.googleapis.com/drive/v3/files", data=corps, method="POST",
        headers={"Authorization": f"Bearer {tok}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read().decode())["id"]


def main():
    tok = jeton_sa()
    print("[miroir] le jeton du compte de service frappé (la voie mesurée)")

    # 1 · les registres racine (le PATCH media — la voie de l'Entrée 473)
    for nom, fid, chemin in (
            ("worklog.md", "16-v2gpK_RmWV70zydK4CNxSJ8Uw-MO41",
             "/home/z/my-project/coffre/worklog.md"),
            ("REPRISE_PROJET.md", "15zjVtOamdR909K9d8-f8BBNQT7EU2tJk",
             "/home/z/my-project/coffre/REPRISE_PROJET.md")):
        d = patch_media(tok, fid, chemin)
        print(f"[miroir] {nom} mis à jour au coffre (id {fid}) — "
              f"{int(d.get('size', 0)):,} o · md5 {d.get('md5Checksum', '')[:8]}…")

    # 2 · les copies du dossier TRIADE-sauvegarde-git
    fichiers = liste_dossier(tok, DOSSIER_SAUVEGARDE)
    print(f"[miroir] TRIADE-sauvegarde-git : {len(fichiers)} pièces lues")
    for nom, chemin in (("worklog.md", "/home/z/my-project/coffre/worklog.md"),
                        ("REPRISE_PROJET.md", "/home/z/my-project/coffre/REPRISE_PROJET.md")):
        existant = next((f for f in fichiers if f["name"] == nom), None)
        if existant:
            d = patch_media(tok, existant["id"], chemin)
            print(f"[miroir] la copie {nom} mise à jour ({int(d.get('size', 0)):,} o)")
        else:
            fid = televerse_multipart(tok, nom, DOSSIER_SAUVEGARDE,
                                       pathlib.Path(chemin).read_bytes())
            print(f"[miroir] la copie {nom} posée (id {fid})")

    # 3 · LE DOSSIER NEUF du pack — la copie de l'atelier au miroir
    dossier_nom = "atelier-depot-zenodo-train-v11"
    existant = next((f for f in fichiers if f["name"] == dossier_nom), None)
    if existant:
        dossier_id = existant["id"]
        print(f"[miroir] le dossier {dossier_nom} vit déjà (id {dossier_id})")
    else:
        dossier_id = cree_dossier(tok, dossier_nom, DOSSIER_SAUVEGARDE)
        print(f"[miroir] le dossier {dossier_nom} CRÉÉ au miroir (id {dossier_id})")

    pieces = [
        ("TRIADE_train_v1.1.0.zip",
         "/home/z/my-project/work/atelier-476/TRIADE_train_v1.1.0.zip"),
        ("zenodo-metadata-train-v1.1.0.json",
         "/home/z/my-project/work/atelier-476/zenodo-metadata-train-v1.1.0.json"),
        ("LISEZMOI-MINTING-v11.txt",
         "/home/z/my-project/work/atelier-476/LISEZMOI-MINTING-v11.txt"),
        ("BILAN-ENTRAINEMENTS.md",
         "/home/z/my-project/work/atelier-476/BILAN-ENTRAINEMENTS.md"),
        ("manifeste-piece-lora-v2.json",
         "/home/z/my-project/work/atelier-476/manifeste-piece-lora-v2.json"),
    ]
    for nom, chemin in pieces:
        octets = pathlib.Path(chemin).read_bytes()
        fid = televerse_multipart(tok, nom, dossier_id, octets)
        print(f"[miroir] {nom} déposé au dossier du pack (id {fid}, "
              f"{len(octets):,} o)")


if __name__ == "__main__":
    main()
