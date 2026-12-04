#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LES JETONS DU MAÎTRE — rafraîchir relais + colab (SANS JAMAIS LES IMPRIMER),
identifier le compte et son quota réel, et voir quels fichiers .gguf chaque
jeton peut toucher. Les secrets ne sortent jamais de la mémoire."""
import io
import json

from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GRequest
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload

CREDS = '/home/z/my-project/upload/physichong-4b3b7222b48c.json'
RACINE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'

creds = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive = build('drive', 'v3', credentials=creds, cache_discovery=False)


def telecharger(fid):
    req = drive.files().get_media(fileId=fid)
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, req)
    done = False
    while not done:
        _, done = dl.next_chunk()
    return buf.getvalue()


r = drive.files().list(q=f"'{RACINE}' in parents and trashed=false and name='Tokens'",
                       fields='files(id)').execute()
tok = r['files'][0]['id']
rt = drive.files().list(q=f"'{tok}' in parents and trashed=false", pageSize=50,
                        fields='files(id,name)').execute()
ids = {it['name']: it['id'] for it in rt.get('files', [])}

PIECES = ['oauth_token_colab.json', 'oauth_token_relais.json',
          'client_secret_15826935491-bti3c7kq0hgutl8ka40rgc5a36taordt.apps.googleusercontent.com.json']

donnees = {}
for nom in PIECES:
    if nom in ids:
        donnees[nom] = json.loads(telecharger(ids[nom]))
        cles = sorted(donnees[nom].keys())
        print(f"{nom} : clés = {cles}")
        for k in ('web', 'installed'):
            if k in donnees[nom]:
                print(f"  [{k}] sous-clés = {sorted(donnees[nom][k].keys())}")
    else:
        print(f"{nom} : ABSENT du /Tokens")

# le secret client (si le jeton n'a pas le sien)
secret_client = None
nom_secret = PIECES[2]
if nom_secret in donnees:
    for k in ('web', 'installed'):
        if k in donnees[nom_secret]:
            secret_client = donnees[nom_secret][k]


def rafraichir(nom):
    info = dict(donnees[nom])
    # complète avec le secret client du coffre si le jeton ne porte pas le sien
    if secret_client and 'client_id' not in info:
        info['client_id'] = secret_client.get('client_id')
        info['client_secret'] = secret_client.get('client_secret')
    c = Credentials.from_authorized_user_info(info)
    c.refresh(GRequest())
    return c


for nom in ['oauth_token_colab.json', 'oauth_token_relais.json']:
    if nom not in donnees:
        continue
    print()
    print(f'=== LE JETON {nom} ===')
    try:
        c = rafraichir(nom)
        print('  rafraîchi : OUI')
        print('  scopes   :', ', '.join(c.scopes or ['?']))
        d2 = build('drive', 'v3', credentials=c, cache_discovery=False)
        about = d2.about().get(fields='user,storageQuota').execute()
        print('  compte   :', about.get('user', {}).get('emailAddress'))
        sq = about.get('storageQuota', {})
        for k in ('limit', 'usage', 'usageInDriveTrash'):
            v = sq.get(k)
            if v:
                print(f'  {k:17s}: {int(v):,d} o ({int(v)/1e9:.3f} Go)')
        r2 = d2.files().list(q="name contains '.gguf' and trashed=false", pageSize=100,
                             fields='files(id,name,size)').execute()
        fichiers = r2.get('files', [])
        print(f"  .gguf visibles : {len(fichiers)}")
        for it in sorted(fichiers, key=lambda x: -int(x.get('size', 0))):
            if int(it.get('size', 0)) > 1e6:
                print(f"    {int(it['size']):>13,d} o  {it['name'][:52]}  [{it['id'][:12]}…]")
    except Exception as e:
        print('  ÉCHEC :', str(e)[:200])
