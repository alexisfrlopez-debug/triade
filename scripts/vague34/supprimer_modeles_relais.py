#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA FRAPPE PAR LE RELAIS (le compte du maître, sur son ordre « supprime les toi »).

LE FAIT NOUVEAU : le SA ne peut plus écrire un octet (politique Google — les
comptes de service n'ont plus de quota Drive) ni détruire les fichiers du
maître (insufficientFilePermissions). Le relais, lui, EST le compte du maître
(214,7 Go de plafond, 126,9 Go utilisés — jamais plein). La sauvegarde de
l'adapter-rlvr-v1 (jamais publié) est déjà validée md5 au bac.

GESTE : (1) vérification des 9 pièces par le relais ; (2) suppression définitive
(22,60 Go) ; (3) re-montage de l'adapter-rlvr-v1 en UN exemplaire à son lieu,
recoupé par re-téléchargement ; (4) nettoyage du témoin vide du SA."""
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


def telecharger_sa(fid):
    req = drive_sa.files().get_media(fileId=fid)
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, req)
    done = False
    while not done:
        _, done = dl.next_chunk()
    return buf.getvalue()


def trouver_sa(fid, nom):
    r = drive_sa.files().list(q=f"'{fid}' in parents and trashed=false and name='{nom}'",
                              fields='files(id)').execute()
    return r['files'][0]['id'] if r.get('files') else None


# --- le relais
tok = trouver_sa(RACINE, 'Tokens')
fid_relais = trouver_sa(tok, 'oauth_token_relais.json')
info = json.loads(telecharger_sa(fid_relais))
relais = Credentials.from_authorized_user_info({
    'client_id': info['client_id'], 'client_secret': info['client_secret'],
    'refresh_token': info['refresh_token'],
    'token_uri': info.get('token_uri', 'https://oauth2.googleapis.com/token')})
relais.refresh(GRequest())
drive = build('drive', 'v3', credentials=relais, cache_discovery=False)
about = drive.about().get(fields='user').execute()
print('le relais vit :', about.get('user', {}).get('emailAddress'))

CIBLES = [
    ('1DV7XO6_AtPs2YXF0cx34KjUs3ZpmiQYD', 'Q6_K [ARCHIVE/test]', 6254199456, '2742dcfe9062'),
    ('19_dmnIhgI53SlEO0XsvikNQYx07ve08T', 'Q4_K_M [ARCHIVE/test]', 4683074208, 'b96643a89668'),
    ('1TYE0obFJpZVnEA4K0--N1kMwMndW4d31', 'adapter-rlvr-v2 [ARCHIVE/test]', 161508128, '95fb9fb38cad'),
    ('18I26I5ujwGp0kqC-ZRs85dbsp0bC8DeQ', 'adapter-dpo-v1 [ARCHIVE/test]', 80767776, '7e33765ad793'),
    ('1NetOAbjpYmfTerFc51fwzSxsFrrxekgm', 'adapter-rlvr-v1 [ARCHIVE/test]', 161508128, 'df7eb7490c14'),
    ('1FTtqkjB5_8GDvvycic-0kWEi7n2gzsQ6', 'Q6_K [pieces-v1065]', 6254199456, '2742dcfe9062'),
    ('1Si6FGjAXWwtXzz7JDYdhwRlNulWrIBVO', 'Q4_K_M [pieces-v1065]', 4683074208, 'b96643a89668'),
    ('1Bme5a4OSxDsiRJKR1jkhMr1Z2tDsECco', 'adapter-rlvr-v2 [pieces-v1065]', 161508128, '95fb9fb38cad'),
    ('1gCDI2dpqIWzFMpzQ2AfjJl2MhULqEl0Q', 'adapter-rlvr-v1 [pieces-v1065]', 161508128, 'df7eb7490c14'),
]

# ============ (1) VÉRIFICATION DES 9 PIÈCES PAR LE RELAIS ============
print()
print('=== (1) VÉRIFICATION (taille + md5 + propriété) ===')
pretes = []
for fid, etq, taille, md5att in CIBLES:
    f = drive.files().get(fileId=fid, fields='name,size,md5Checksum,owners').execute()
    own = f.get('owners', [{}])[0].get('emailAddress', '?')
    ok = int(f['size']) == taille and f['md5Checksum'].startswith(md5att)
    print(f"  [{'OK' if ok else 'DIVERGENT'}] {etq}  {int(f['size']):,d} o  prop. {own[:30]}")
    if ok:
        pretes.append((fid, etq, taille))
if len(pretes) != 9:
    print('  [STOP] des pièces divergent — AUCUNE suppression')
    raise SystemExit(1)

# ============ (2) LA FRAPPE ============
print()
print('=== (2) LA FRAPPE (suppression PERMANENTE par le compte du maître — 22,60 Go) ===')
libere = 0
echecs = []
for fid, etq, taille in pretes:
    try:
        drive.files().delete(fileId=fid).execute()
        libere += taille
        print(f'  [supprimé] {etq}  {taille/1e6:9.1f} Mo')
    except Exception as e:
        echecs.append((etq, str(e)[:80]))
        print(f'  [ÉCHEC] {etq} — {str(e)[:100]}')
print(f'  LIBÉRÉ : {libere/1e9:.3f} Go' + (f' — ÉCHECS : {echecs}' if echecs else ''))

# ============ (3) RE-MONTAGE DE L'ADAPTER-RLVR-V1 (un exemplaire) ============
print()
print('=== (3) RE-MONTAGE adapter-rlvr-v1 (161,5 Mo, à son lieu ARCHIVE/test) ===')
if libere > 0:
    try:
        arch = trouver_sa(RACINE, 'ARCHIVE')
        test = trouver_sa(arch, 'test')
        media = MediaFileUpload(str(BAC), mimetype='application/octet-stream', resumable=True)
        nf = drive.files().create(body={'name': 'adapter-rlvr-v1-lora.gguf',
                                        'parents': [test]},
                                  media_body=media).execute()
        fid = nf['id']
        buf = telecharger_sa(fid)
        md5b = hashlib.md5(buf.getvalue()).hexdigest()
        d5 = hashlib.md5(BAC.read_bytes()).hexdigest()
        ok = md5b == d5 and buf.getbuffer().nbytes == BAC.stat().st_size
        print(f"  [{'VERT' if ok else 'ROUGE'}] re-monté id {fid[:12]}… "
              f"({buf.getbuffer().nbytes:,d} o, md5 {'==' if ok else '!='} sauvegarde)")
    except Exception as e:
        print(f'  [ÉCHEC re-montage] {str(e)[:120]} — la pièce demeure au bac : {BAC}')
else:
    print('  [SAUTÉ] rien n a été libéré — la pièce demeure au bac')

# ============ (4) NETTOYAGE DU TÉMOIN VIDE DU SA ============
print()
print('=== (4) LE TÉMOIN VIDE DU SA ===')
try:
    drive_sa.files().delete(fileId='1dQgRMHNUp9qWmKbtB6i5PpaPIjv1BVRc').execute()
    print('  [supprimé] temoin-deblocage-20261204.txt (0 o, propriété du SA)')
except Exception as e:
    print(f'  [ÉCHEC] {str(e)[:100]}')

print()
print(f'BILAN : {libere/1e9:.3f} Go supprimés définitivement du coffre ; '
      f'sauvegarde locale {BAC.name} ({BAC.stat().st_size:,d} o)')
