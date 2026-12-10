#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA RÉPARTITION PAR PROPRIÉTAIRE DE L'ARBRE DU COFFRE — qui pèse quoi dans
les 15,49 Go : le compte du maître (alexis.fr.lopez) ou le compte de service ?
C'est LA donnée qui dit quelles suppressions libèrent le quota saturé."""
import time
from collections import defaultdict

from google.oauth2 import service_account
from googleapiclient.discovery import build

CREDS = '/home/z/my-project/upload/physichong-4b3b7222b48c.json'
RACINE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'

creds = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive = build('drive', 'v3', credentials=creds, cache_discovery=False)

par_owner = defaultdict(int)
par_owner_nf = defaultdict(int)
gros = []


def marcher(fid, chemin=''):
    token = None
    while True:
        r = drive.files().list(
            q=f"'{fid}' in parents and trashed=false", pageSize=200,
            fields='files(id,name,mimeType,size,owners)', pageToken=token).execute()
        for it in r.get('files', []):
            if it.get('mimeType') == 'application/vnd.google-apps.folder':
                marcher(it['id'], chemin + it['name'] + '/')
            else:
                s = int(it.get('size', 0))
                own = it.get('owners', [{}])[0].get('emailAddress', '?')
                par_owner[own] += s
                par_owner_nf[own] += 1
                if s > 50e6:
                    gros.append((s, own, chemin + it['name']))
        token = r.get('nextPageToken')
        if not token:
            return


t0 = time.time()
marcher(RACINE)
print(f"marche complète en {time.time()-t0:.0f}s")
total = sum(par_owner.values())
print()
print("=== RÉPARTITION PAR PROPRIÉTAIRE (arbre du coffre) ===")
for own, s in sorted(par_owner.items(), key=lambda x: -x[1]):
    print(f"  {s/1e9:8.3f} Go  {par_owner_nf[own]:5d} f.  {own}")
print(f"  {'-'*50}")
print(f"  {total/1e9:8.3f} Go  {sum(par_owner_nf.values())} f.  TOTAL")
print()
print("=== LES GROS FICHIERS > 50 Mo (taille, propriétaire, chemin) ===")
gros.sort(reverse=True)
for s, own, nom in gros[:20]:
    print(f"  {s/1e6:9.1f} Mo  {own[:28]:30s}  {nom[:70]}")
