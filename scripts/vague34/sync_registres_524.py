#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SYNC DES REGISTRES PAR LE RELAIS (phase 2 de l'Entrée 524) — worklog,
REPRISE et OU-TROUVER à l'état du geste de libération, mises à jour en place
et recoupées sha256 par re-téléchargement."""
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
RACINE_DRIVE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'
REPO = pathlib.Path('/home/z/my-project/triade')

sa = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive_sa = build('drive', 'v3', credentials=sa, cache_discovery=False)


def telecharger_sa(fid):
    req = drive_sa.files().get_media(fileId=fid)
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, req)
    done = False
    while not done:
        _, done = dl.next_chunk()
    return buf.getvalue()


def trouver_sa(dossier, nom):
    r = drive_sa.files().list(q=f"name='{nom}' and '{dossier}' in parents and trashed=false",
                              fields='files(id)').execute()
    return r['files'][0]['id'] if r.get('files') else None


tok = trouver_sa(RACINE_DRIVE, 'Tokens')
info = json.loads(telecharger_sa(trouver_sa(tok, 'oauth_token_relais.json')))
relais = Credentials.from_authorized_user_info({
    'client_id': info['client_id'], 'client_secret': info['client_secret'],
    'refresh_token': info['refresh_token'],
    'token_uri': info.get('token_uri', 'https://oauth2.googleapis.com/token')})
relais.refresh(GRequest())
drive = build('drive', 'v3', credentials=relais, cache_discovery=False)
print('le relais vit :', drive.about().get(fields='user').execute()
      .get('user', {}).get('emailAddress'))


def sha_local(p):
    d = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            d.update(b)
    return d.hexdigest()


def trouver_relais(dossier, nom):
    r = drive.files().list(q=f"name='{nom}' and '{dossier}' in parents and trashed=false",
                           fields='files(id)').execute()
    return r['files'][0]['id'] if r.get('files') else None


def recouper(fid, attendu):
    req = drive.files().get_media(fileId=fid)
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, req)
    done = False
    while not done:
        _, done = dl.next_chunk()
    return hashlib.sha256(buf.getvalue()).hexdigest() == attendu


registres = [
    (REPO / 'worklog.md', 'worklog.md'),
    (REPO / 'REPRISE_PROJET.md', 'REPRISE_PROJET.md'),
    (REPO / 'OU-TROUVER-LES-LIVRABLES.md', 'OU-TROUVER-LES-LIVRABLES.md'),
]
for chemin, nom in registres:
    attendu = sha_local(chemin)
    fid = trouver_relais(RACINE_DRIVE, nom)
    media = MediaFileUpload(str(chemin), mimetype='text/markdown', resumable=True)
    if fid:
        drive.files().update(fileId=fid, media_body=media).execute()
        geste = 'mis à jour en place'
    else:
        fid = drive.files().create(body={'name': nom, 'parents': [RACINE_DRIVE]},
                                   media_body=media).execute()['id']
        geste = 'CRÉÉ'
    ok = recouper(fid, attendu)
    print(f"[{'VERT' if ok else 'ROUGE'}] {nom} — {geste} "
          f"({chemin.stat().st_size:,d} o, sha256 {attendu[:16]}… "
          f"{'recoupé' if ok else 'DIVERGENT'})")
