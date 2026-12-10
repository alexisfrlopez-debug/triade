#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""QUI POSSÈDE QUOI — v2 : IDs complets, owners et parents rendus directement
par la recherche ; verdict sur le propriétaire du coffre saturé."""
from google.oauth2 import service_account
from googleapiclient.discovery import build

CREDS = '/home/z/my-project/upload/physichong-4b3b7222b48c.json'
RACINE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'

creds = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive = build('drive', 'v3', credentials=creds, cache_discovery=False)


def infos_dossier(fid):
    try:
        f = drive.files().get(fileId=fid, fields='name,owners,trashed').execute()
        own = f.get('owners', [{}])[0].get('emailAddress', '?')
        return f"{f.get('name','?')} (prop. {own}, trashed={f.get('trashed')})"
    except Exception as e:
        return f"? ({str(e)[:50]})"


# --- le coffre lui-même : drive partagé ou dossier simple ? à qui ?
coffre = drive.files().get(fileId=RACINE,
                           fields='id,name,owners,driveId,mimeType').execute()
print("LE COFFRE :", coffre.get('name'))
print("  mimeType:", coffre.get('mimeType'))
print("  driveId (si Drive partagé):", coffre.get('driveId', '— aucun (dossier simple)'))
for o in coffre.get('owners', []):
    print("  propriétaire:", o.get('emailAddress'))

# --- la recherche globale, champs complets
print()
print("=== LES MODÈLES (recherche globale, owners rendus) ===")
vus = set()
resultats = []
for motif in ['.gguf']:
    token = None
    while True:
        r = drive.files().list(q=f"name contains '{motif}' and trashed=false", pageSize=100,
                               fields='files(id,name,size,md5Checksum,owners,parents,trashed,mimeType)',
                               pageToken=token).execute()
        for it in r.get('files', []):
            if it['id'] in vus or it.get('mimeType') == 'application/vnd.google-apps.folder':
                continue
            vus.add(it['id'])
            resultats.append(it)
        token = r.get('nextPageToken')
        if not token:
            break

for it in sorted(resultats, key=lambda x: -int(x.get('size', 0))):
    if int(it.get('size', 0)) < 1_000_000:
        continue  # les manifestes minuscules ne comptent pas
    own = it.get('owners', [{}])[0].get('emailAddress', '?')
    par = it.get('parents', ['?'])[0]
    print()
    print(f"  {int(it.get('size', 0)):>13,d} o  {it['name'][:58]}")
    print(f"    id: {it['id']}")
    print(f"    propriétaire: {own}   trashed={it.get('trashed')}")
    print(f"    parent: {infos_dossier(par)}")
