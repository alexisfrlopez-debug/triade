#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — Recoupe des boîtes CONSIGNES entre le coffre Drive et le dépôt git.

Compare chaque boîte (AU-MAITRE, TRAITEES, A-TOUS, S02, S03, S04, PRENEUR-*)
bord à bord : noms + md5. Sort l'état divergent net (seulement-coffre,
seulement-git, md5 divergents) + les comptes.
Usage: python3 recoupe_consignes_bords.py
"""
import hashlib
import json
import pathlib
import urllib.parse
import urllib.request

from googleapiclient.discovery import build
from google.oauth2 import service_account

SA_KEY = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
SCOPES = ["https://www.googleapis.com/auth/drive"]
CONSIGNES_DRIVE = "1npJgJdt30nV-eCh2O_m9tjuMigEZqaeZ"  # Reprise/CONSIGNES
DEPOT = pathlib.Path("/home/z/my-project/depot/CONSIGNES")

# md5 des fichiers Drive (le champ md5Checksum de l'API) vs md5 locaux git.


def drive_tree(svc, folder_id):
    """{boîte: {nom: md5}} pour le coffre."""
    resp = svc.files().list(
        q=f"'{folder_id}' in parents and trashed = false and mimeType = 'application/vnd.google-apps.folder'",
        fields="files(id, name)", pageSize=50,
    ).execute()
    boxes = {}
    for d in resp.get("files", []):
        page, items = None, []
        while True:
            r = svc.files().list(
                q=f"'{d['id']}' in parents and trashed = false",
                fields="nextPageToken, files(name, md5Checksum, mimeType)",
                pageSize=200, pageToken=page,
            ).execute()
            items.extend([f for f in r.get("files", []) if f["mimeType"] != "application/vnd.google-apps.folder"])
            page = r.get("nextPageToken")
            if not page:
                break
        boxes[d["name"]] = {f["name"]: f.get("md5Checksum", "?") for f in items}
    return boxes


def git_tree():
    """{boîte: {nom: md5}} pour le dépôt."""
    boxes = {}
    if not DEPOT.exists():
        return boxes
    for boite in sorted(DEPOT.iterdir()):
        if boite.is_dir():
            boxes[boite.name] = {
                f.name: hashlib.md5(f.read_bytes()).hexdigest()
                for f in sorted(boite.iterdir()) if f.is_file()
            }
    return boxes


def main():
    creds = service_account.Credentials.from_service_account_file(SA_KEY, scopes=SCOPES)
    svc = build("drive", "v3", credentials=creds, cache_discovery=False)
    coffre = drive_tree(svc, CONSIGNES_DRIVE)
    gitp = git_tree()

    toutes = sorted(set(coffre) | set(gitp))
    for boite in toutes:
        c, g = coffre.get(boite, {}), gitp.get(boite, {})
        seuls_coffre = sorted(set(c) - set(g))
        seuls_git = sorted(set(g) - set(c))
        divergents = sorted(n for n in set(c) & set(g) if c[n] != g[n])
        tag = "IDENTIQUES" if not (seuls_coffre or seuls_git or divergents) else "DIVERGENTS"
        print(f"\n=== {boite} [{tag}] — coffre {len(c)} pièces · git {len(g)} pièces")
        for n in seuls_coffre:
            print(f"  SEULEMENT-COFFRE  {n}  md5={c[n]}")
        for n in seuls_git:
            print(f"  SEULEMENT-GIT     {n}  md5={g[n]}")
        for n in divergents:
            print(f"  MD5-DIVERGENTS    {n}  coffre={c[n]} git={g[n]}")
    print("\n--- fin de la recoupe")


if __name__ == "__main__":
    main()
