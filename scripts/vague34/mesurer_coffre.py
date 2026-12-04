#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MESURER LE COFFRE DRIVE (l'arbre Triade entier, dossier par dossier) —
diagnostic du quota plein : chaque dossier racine, sa taille, ses gros fichiers."""
import sys
import time

from google.oauth2 import service_account
from googleapiclient.discovery import build

CREDS = '/home/z/my-project/upload/physichong-4b3b7222b48c.json'
RACINE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'

creds = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive = build('drive', 'v3', credentials=creds, cache_discovery=False)


def taille_dossier(fid):
    tot = 0
    nf = 0
    token = None
    while True:
        r = drive.files().list(
            q=f"'{fid}' in parents and trashed=false", pageSize=200,
            fields='files(id,name,mimeType,size)', pageToken=token).execute()
        for it in r.get('files', []):
            if it.get('mimeType') == 'application/vnd.google-apps.folder':
                s, n = taille_dossier(it['id'])
                tot += s
                nf += n
            else:
                tot += int(it.get('size', 0))
                nf += 1
        token = r.get('nextPageToken')
        if not token:
            return tot, nf


total = 0
r = drive.files().list(
    q=f"'{RACINE}' in parents and trashed=false", pageSize=100,
    fields='files(id,name,mimeType,size)').execute()
for it in sorted(r.get('files', []), key=lambda x: x['name'].lower()):
    if it.get('mimeType') == 'application/vnd.google-apps.folder':
        t0 = time.time()
        s, n = taille_dossier(it['id'])
        total += s
        print(f"{s/1e6:10.1f} Mo  {n:5d} f.  {it['name']}  ({time.time()-t0:.0f}s)")
    else:
        s = int(it.get('size', 0))
        total += s
        print(f"{s/1e6:10.1f} Mo    1 f.  {it['name']}")
print(f"{'='*40}\nTOTAL ARBRE : {total/1e9:.3f} Go")
