#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE RE-MONTAGE DE L'ADAPTER-RLVR-V1 — vérifier si l'upload a passé malgré le
bug de recoup ; sinon le rejouer ; dans tous les cas recouper md5 par
re-téléchargement."""
import hashlib
import io
import json
import pathlib

from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GRequest
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload

CREDS = '/home/z/my-project/upload/physichong-4b3b7222b48c.json'
RACINE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'
BAC = pathlib.Path('/home/z/my-project/modeles/adapter-rlvr-v1-lora.gguf')

sa = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive_sa = build('drive', 'v3', credentials=sa, cache_discovery=False)


def telecharger(fid, svc=None):
    s = svc or drive_sa
    req = s.files().get_media(fileId=fid)
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, req)
    done = False
    while not done:
        _, done = dl.next_chunk()
    return buf.getvalue()


def trouver(fid, nom):
    r = drive_sa.files().list(q=f"'{fid}' in parents and trashed=false and name='{nom}'",
                              fields='files(id)').execute()
    return r['files'][0]['id'] if r.get('files') else None


tok = trouver(RACINE, 'Tokens')
fid_relais = trouver(tok, 'oauth_token_relais.json')
info = json.loads(telecharger(fid_relais))
relais = Credentials.from_authorized_user_info({
    'client_id': info['client_id'], 'client_secret': info['client_secret'],
    'refresh_token': info['refresh_token'],
    'token_uri': info.get('token_uri', 'https://oauth2.googleapis.com/token')})
relais.refresh(GRequest())
drive = build('drive', 'v3', credentials=relais, cache_discovery=False)

md5_attendu = hashlib.md5(BAC.read_bytes()).hexdigest()
taille_attendue = BAC.stat().st_size
print(f'sauvegarde locale : {taille_attendue:,d} o  md5 {md5_attendu[:12]}…')

# --- l'état actuel : le fichier vit-il déjà dans ARCHIVE/test ?
arch = trouver(RACINE, 'ARCHIVE')
test = trouver(arch, 'test')
r = drive_sa.files().list(q=f"'{test}' in parents and trashed=false and "
                          "name='adapter-rlvr-v1-lora.gguf'",
                          fields='files(id,size)').execute()
fid = r['files'][0]['id'] if r.get('files') else None
if fid:
    print(f'déjà monté : id {fid[:14]}…  {r["files"][0].get("size")} o déclarés')
else:
    print('absent — re-montage par le relais…')
    media = MediaFileUpload(str(BAC), mimetype='application/octet-stream', resumable=True)
    nf = drive.files().create(body={'name': 'adapter-rlvr-v1-lora.gguf',
                                    'parents': [test]},
                              media_body=media).execute()
    fid = nf['id']
    print(f'monté : id {fid[:14]}…')

# --- le recoup par re-téléchargement
donnees = telecharger(fid)
md5 = hashlib.md5(donnees).hexdigest()
ok = md5 == md5_attendu and len(donnees) == taille_attendue
print(f"recoup : {len(donnees):,d} o téléchargés, md5 {md5[:12]}… "
      f"{'== VERT' if ok else '!= ROUGE'}")
