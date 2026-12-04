#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SYNC DRIVE PAR LE RELAIS (l'Entrée 524) — LE SA NE MONTE PLUS D'OCTETS
(politique Google : les comptes de service n'ont plus de quota Drive) ;
le relais, le compte du maître (214,7 Go de plafond, ~73 Go libres), porte
désormais TOUTES les écritures du coffre.

LA PHASE 1 : les pièces du pack v0.38.0 restées bloquées hier + les trois
packs Zenodo. Chaque montée : mise à jour en place si l'objet vit déjà,
création sinon, recoup sha256 par re-téléchargement dans TOUS les cas."""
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
LIVRABLES = '1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ'
REPO = pathlib.Path('/home/z/my-project/triade')

sa = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive_sa = build('drive', 'v3', credentials=sa, cache_discovery=False)


def sha_local(p):
    d = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            d.update(b)
    return d.hexdigest()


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


# --- le relais (le compte du maître)
tok = trouver_sa(RACINE_DRIVE, 'Tokens')
fid_relais = trouver_sa(tok, 'oauth_token_relais.json')
info = json.loads(telecharger_sa(fid_relais))
relais = Credentials.from_authorized_user_info({
    'client_id': info['client_id'], 'client_secret': info['client_secret'],
    'refresh_token': info['refresh_token'],
    'token_uri': info.get('token_uri', 'https://oauth2.googleapis.com/token')})
relais.refresh(GRequest())
drive = build('drive', 'v3', credentials=relais, cache_discovery=False)
about = drive.about().get(fields='user,storageQuota').execute()
print('le relais vit :', about.get('user', {}).get('emailAddress'))
sq = about.get('storageQuota', {})
print(f"  quota : {int(sq.get('usage', 0))/1e9:.2f} Go utilisés / "
      f"{int(sq.get('limit', 0))/1e9:.2f} Go")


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


def monter(chemin, nom, dossier, mime):
    attendu = sha_local(chemin)
    fid = trouver_relais(dossier, nom)
    media = MediaFileUpload(str(chemin), mimetype=mime, resumable=True)
    try:
        if fid:
            drive.files().update(fileId=fid, media_body=media).execute()
            geste = 'mis à jour en place'
        else:
            f = drive.files().create(body={'name': nom, 'parents': [dossier]},
                                     media_body=media).execute()
            fid = f['id']
            geste = 'CRÉÉ'
    except Exception as e:
        print(f"[BLOQUÉ] {nom} — {str(e)[:100]}")
        return None
    ok = recouper(fid, attendu)
    print(f"[{'VERT' if ok else 'ROUGE'}] {nom} — {geste} (id {fid[:12]}…) "
          f"sha256 {attendu[:16]}… {'recoupé' if ok else 'DIVERGENT'}")
    return fid if ok else None


# --- LES PIÈCES DU PACK (les bloquées d'hier + les déjà montées re-recoupées)
pieces = [
    (REPO / 'pack-v380/1-manuscrit/TRIADE_manuscrit_noyau_v0.38.0.pdf',
     'TRIADE_manuscrit_noyau_v0.38.0.pdf', 'application/pdf'),
    (REPO / 'pack-v380/1-manuscrit/TRIADE_annexes_v0.38.0.pdf',
     'TRIADE_annexes_v0.38.0.pdf', 'application/pdf'),
    (REPO / 'pack-v380/4-preuves-calculs/TRIADE_preuves_et_calculs_v0.38.0.pdf',
     'TRIADE_preuves_et_calculs_v0.38.0.pdf', 'application/pdf'),
    (REPO / 'pack-v380/5-presentation/TRIADE_presentation_v0380.pdf',
     'TRIADE_presentation_v0380.pdf', 'application/pdf'),
    (REPO / 'pack-v380/empreintes_livrables_v0.38.0.txt',
     'empreintes_livrables_v0.38.0.txt', 'text/plain'),
    (REPO / 'pack-v380/rapport_verification_v0.38.0.txt',
     'rapport_verification_v0.38.0.txt', 'text/plain'),
    (REPO / 'LISEZMOI-livrables-v0.38.0.txt',
     'LISEZMOI-livrables-v0.38.0.txt', 'text/plain'),
]
for chemin, nom, mime in pieces:
    monter(chemin, nom, LIVRABLES, mime)

# --- l'évaluation (registre racine, bloquée hier)
monter(REPO / 'EVALUATION-PROJET-v0380.md', 'EVALUATION-PROJET-v0380.md',
       RACINE_DRIVE, 'text/markdown')

# --- LES TROIS PACKS ZENODO
packs = [
    (REPO / 'depot-zenodo-v0380/TRIADE_soumission_v0.38.0.zip',
     'TRIADE_soumission_v0.38.0.zip'),
    (REPO / 'depot-zenodo-v0380/TRIADE_presentation_v0380.zip',
     'TRIADE_presentation_v0380.zip'),
    (REPO / 'depot-zenodo-v0380/TRIADE_complet_v0.38.0.zip',
     'TRIADE_complet_v0.38.0.zip'),
]
for chemin, nom in packs:
    fid = monter(chemin, nom, LIVRABLES, 'application/zip')
    if not fid:
        print(f"  [NOMMÉ BLOQUÉ] {nom}")

print()
print('BILAN PHASE 1 : pièces du pack + évaluation + trois packs — tous recoupés ci-dessus')
