#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TROUVER LES MODÈLES AU COFFRE — recherche globale par nom (.gguf, Q6_K, Q4_K_M,
adapter) + inventaire de la corbeille (qui compte dans le quota)."""
from google.oauth2 import service_account
from googleapiclient.discovery import build

CREDS = '/home/z/my-project/upload/physichong-4b3b7222b48c.json'
RACINE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'

creds = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive = build('drive', 'v3', credentials=creds, cache_discovery=False)


def nom_dossier(fid):
    if fid == RACINE:
        return 'RACINE'
    try:
        return drive.files().get(fileId=fid, fields='name').execute().get('name', '?')
    except Exception:
        return '?'


print('=== RECHERCHE GLOBALE (non-trashed) ===')
vus = set()
for motif in ['.gguf', 'Q6_K', 'Q4_K_M', 'adapter-', 'safetensors']:
    token = None
    while True:
        r = drive.files().list(q=f"name contains '{motif}' and trashed=false", pageSize=100,
                               fields='files(id,name,size,md5Checksum,parents,mimeType)',
                               pageToken=token).execute()
        for it in r.get('files', []):
            if it['id'] in vus or it.get('mimeType') == 'application/vnd.google-apps.folder':
                continue
            vus.add(it['id'])
            parent = it.get('parents', ['?'])[0]
            print(f"  {int(it.get('size', 0)):>13,d} o  {it['name'][:60]}  "
                  f"dans [{nom_dossier(parent)}]  md5={it.get('md5Checksum','-')[:12]}  [{it['id'][:10]}]")
        token = r.get('nextPageToken')
        if not token:
            break

print()
print('=== LA CORBEILLE (trashed=true) ===')
total = 0
gros = []
token = None
while True:
    r = drive.files().list(q="trashed=true", pageSize=200,
                           fields='files(id,name,size,mimeType,modifiedTime)',
                           pageToken=token).execute()
    for it in r.get('files', []):
        s = int(it.get('size', 0) or 0)
        total += s
        gros.append((s, it['name'], it.get('modifiedTime', '?')[:10]))
    token = r.get('nextPageToken')
    if not token:
        break
gros.sort(reverse=True)
print(f"{len(gros)} fichiers, {total/1e9:.3f} Go au total")
for s, nom, d in gros[:25]:
    print(f"  {s/1e6:9.1f} Mo  {nom[:60]}  ({d})")
