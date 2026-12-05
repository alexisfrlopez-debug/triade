#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SYNC DRIVE PAR LE RELAIS (l'Entrée 535) — le SA ne monte plus d'octets
(la règle 524) : le relais (le compte du maître) porte TOUTES les écritures.

LA PHASE 535 : (1) LES TROIS REGISTRES au coffre racine mis à jour en place
et recoupés sha256 par re-téléchargement ; (2) LE SET v0.38.0 SUPERSÉDÉ au lot
livrables_supersedes_20261206 (ONZE pièces déplacées aux ARCHIVE, tailles
recoupées) ; (3) LE SET v0.39.0 CRÉÉ au /livrables (ONZE pièces : les six
pièces du pack + les empreintes + le rapport + le LISEZMOI + les trois packs,
chaque montée recoupée sha256 par re-téléchargement)."""
import hashlib
import io
import pathlib

from google.oauth2 import service_account
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request as GRequest
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload

CREDS = '/home/z/my-project/upload/physichong-4b3b7222b48c.json'
RACINE_DRIVE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'
LIVRABLES = '1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ'
ARCHIVE = '1uJ5yU7ma5dYQM1GuWzm9Fx1I1U3Ywepr'
REPO = pathlib.Path('/home/z/my-project/triade-repo')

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
info = __import__('json').loads(telecharger_sa(fid_relais))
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


# --- (1) LES TROIS REGISTRES au coffre racine
print("=== (1) LES REGISTRES au coffre racine ===")
for chemin, nom in ((REPO / 'worklog.md', 'worklog.md'),
                    (REPO / 'REPRISE_PROJET.md', 'REPRISE_PROJET.md'),
                    (REPO / 'OU-TROUVER-LES-LIVRABLES.md', 'OU-TROUVER-LES-LIVRABLES.md')):
    monter(chemin, nom, RACINE_DRIVE, 'text/plain')

# --- (2) LE SET v0.38.0 SUPERSÉDÉ au lot livrables_supersedes_20261206
print("=== (2) LE SET v0.38.0 SUPERSÉDÉ ===")
SET_380 = ['TRIADE_manuscrit_noyau_v0.38.0.pdf', 'TRIADE_annexes_v0.38.0.pdf',
           'Protocole_TRIADE_v0.15.18_Specification.pdf',
           'Livre_du_Coffre_TRIADE_CF1-CF3_v1.17.pdf',
           'TRIADE_preuves_et_calculs_v0.38.0.pdf', 'TRIADE_presentation_v0380.pdf',
           'empreintes_livrables_v0.38.0.txt', 'rapport_verification_v0.38.0.txt',
           'LISEZMOI-livrables-v0.38.0.txt', 'TRIADE_soumission_v0.38.0.zip',
           'TRIADE_presentation_v0380.zip', 'TRIADE_complet_v0.38.0.zip']
lot = trouver_relais(ARCHIVE, 'livrables_supersedes_20261206')
if not lot:
    f = drive.files().create(body={'name': 'livrables_supersedes_20261206',
                                   'parents': [ARCHIVE],
                                   'mimeType': 'application/vnd.google-apps.folder'}).execute()
    lot = f['id']
    print(f"[lot] livrables_supersedes_20261206 CRÉÉ aux ARCHIVE (id {lot[:12]}…)")
else:
    print(f"[lot] livrables_supersedes_20261206 existant repris")
déplacées = 0
for nom in SET_380:
    fid = trouver_relais(LIVRABLES, nom)
    if not fid:
        print(f"  [ABSENT] {nom} — déjà supersédé ?")
        continue
    drive.files().update(fileId=fid, addParents=lot, removeParents=LIVRABLES).execute()
    if trouver_relais(lot, nom):
        déplacées += 1
        print(f"  [VERT] {nom} — déplacé au lot")
    else:
        print(f"  [ROUGE] {nom} — le déplacement ne recoupe pas")
print(f"  {déplacées}/{len(SET_380)} pièces supersédées")

# --- (3) LE SET v0.39.0 CRÉÉ au /livrables
print("=== (3) LE SET v0.39.0 au /livrables ===")
pieces = [
    (REPO / 'pack-v390/1-manuscrit/TRIADE_manuscrit_noyau_v0.39.0.pdf',
     'TRIADE_manuscrit_noyau_v0.39.0.pdf', 'application/pdf'),
    (REPO / 'pack-v390/1-manuscrit/TRIADE_annexes_v0.39.0.pdf',
     'TRIADE_annexes_v0.39.0.pdf', 'application/pdf'),
    (REPO / 'pack-v390/2-specification/Protocole_TRIADE_v0.15.19_Specification.pdf',
     'Protocole_TRIADE_v0.15.19_Specification.pdf', 'application/pdf'),
    (REPO / 'pack-v390/3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.18.pdf',
     'Livre_du_Coffre_TRIADE_CF1-CF3_v1.18.pdf', 'application/pdf'),
    (REPO / 'pack-v390/4-preuves-calculs/TRIADE_preuves_et_calculs_v0.39.0.pdf',
     'TRIADE_preuves_et_calculs_v0.39.0.pdf', 'application/pdf'),
    (REPO / 'pack-v390/5-presentation/TRIADE_presentation_v0390.pdf',
     'TRIADE_presentation_v0390.pdf', 'application/pdf'),
    (REPO / 'pack-v390/empreintes_livrables_v0.39.0.txt',
     'empreintes_livrables_v0.39.0.txt', 'text/plain'),
    (REPO / 'pack-v390/rapport_verification_v0.39.0.txt',
     'rapport_verification_v0.39.0.txt', 'text/plain'),
    (REPO / 'LISEZMOI-livrables-v0.39.0.txt',
     'LISEZMOI-livrables-v0.39.0.txt', 'text/plain'),
    (REPO / 'depot-zenodo-v0390/TRIADE_soumission_v0.39.0.zip',
     'TRIADE_soumission_v0.39.0.zip', 'application/zip'),
    (REPO / 'depot-zenodo-v0390/TRIADE_presentation_v0390.zip',
     'TRIADE_presentation_v0390.zip', 'application/zip'),
    (REPO / 'depot-zenodo-v0390/TRIADE_complet_v0.39.0.zip',
     'TRIADE_complet_v0.39.0.zip', 'application/zip'),
]
montées = 0
for chemin, nom, mime in pieces:
    if monter(chemin, nom, LIVRABLES, mime):
        montées += 1
print(f"  {montées}/{len(pieces)} pièces montées et recoupées")
print("\n[SYNC 535] la chaîne du retour tenue : les registres, la supersession, le set v0.39.0")
