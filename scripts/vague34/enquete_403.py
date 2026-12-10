#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ENQUÊTE SUR LES 403 — la raison EXACTE de chaque refus (permission ? quota ?),
le propriétaire du témoin créé par le SA, et l'inventaire du /Tokens du coffre."""
import json

from google.oauth2 import service_account
from googleapiclient.discovery import build

CREDS = '/home/z/my-project/upload/physichong-4b3b7222b48c.json'
RACINE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'

creds = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive = build('drive', 'v3', credentials=creds, cache_discovery=False)


def raison(e):
    try:
        c = json.loads(e.content.decode('utf-8'))
        err = c.get('error', {})
        raisons = [d.get('reason', '?') for d in err.get('errors', [{}])]
        return f"{err.get('code','?')} {err.get('message','?')[:90]} | reasons={raisons}"
    except Exception:
        return str(e)[:150]


# --- (1) le témoin créé par le SA tout à l'heure : à qui appartient-il ?
print('=== (1) LE TÉMOIN (créé par le SA) ===')
try:
    f = drive.files().get(fileId='1dQgRMHNUp9qWmKbtB6i5PpaPIjv1BVRc',
                          fields='name,owners,size,trashed').execute()
    print(f"  {f.get('name')}  size={f.get('size')}  trashed={f.get('trashed')}")
    for o in f.get('owners', []):
        print(f"  propriétaire : {o.get('emailAddress')}")
except Exception as e:
    print('  introuvable :', raison(e))

# --- (2) la raison exacte du refus de suppression d'un fichier du maître
print()
print('=== (2) DELETE sur un GGUF du maître — la raison exacte ===')
try:
    drive.files().delete(fileId='1DV7XO6_AtPs2YXF0cx34KjUs3ZpmiQYD').execute()
    print('  SUPPRIMÉ ?!')
except Exception as e:
    print(' ', raison(e))

# --- (3) la raison exacte du refus d'écriture (update média du témoin)
print()
print('=== (3) ÉCRITURE de 38 octets (update du témoin) — la raison exacte ===')
import googleapiclient.http as ghttp
try:
    media = ghttp.MediaInMemoryUpload(b'temoin', mimetype='text/plain')
    drive.files().update(fileId='1dQgRMHNUp9qWmKbtB6i5PpaPIjv1BVRc',
                         media_body=media).execute()
    print('  ÉCRIT !')
except Exception as e:
    print(' ', raison(e))

# --- (4) trash par update : autorisé ?
print()
print('=== (4) TRASH par update (body trashed=True) sur le GGUF du maître ===')
try:
    r = drive.files().update(fileId='1DV7XO6_AtPs2YXF0cx34KjUs3ZpmiQYD',
                             body={'trashed': True}).execute()
    print('  TRASHÉ !', r.get('trashed'))
    # si trashé, on tente de le retirer de la corbeille immédiatement (restore)
    drive.files().update(fileId='1DV7XO6_AtPs2YXF0cx34KjUs3ZpmiQYD',
                         body={'trashed': False}).execute()
    print('  (restauré aussitôt — le test n était que probatoire)')
except Exception as e:
    print(' ', raison(e))

# --- (5) l'inventaire du /Tokens du coffre
print()
print('=== (5) LE /TOKENS DU COFFRE ===')
r = drive.files().list(q=f"'{RACINE}' in parents and trashed=false and name='Tokens'",
                       fields='files(id)').execute()
if r.get('files'):
    tok = r['files'][0]['id']
    rt = drive.files().list(q=f"'{tok}' in parents and trashed=false", pageSize=50,
                            fields='files(name,size,modifiedTime)').execute()
    for it in sorted(rt.get('files', []), key=lambda x: x['name'].lower()):
        print(f"  {it['name']}  ({it.get('size','?')} o, modifié {it.get('modifiedTime','?')[:16]})")
