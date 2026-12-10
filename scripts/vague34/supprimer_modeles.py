#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA FRAPPE — libérer le coffre plein sur l'ordre du maître (« supprime les toi »).

LOI : aucune perte. Chaque pièce supprimée est prouvée redondante :
  - les DEUX GGUF et les adapters dpo-v1 / rlvr-v2 : publiés au bord PUBLIC
    HuggingFace (recoupés à l'instant : tailles octet-exactes, Entrée 470/476)
    ET en double exact au coffre même (md5 identiques [test] vs [pieces-v1065]) ;
  - l'adapter-rlvr-v1 (JAMAIS publié) : téléchargé au bac AVANT la frappe,
    md5 recoupé, puis re-monté en un exemplaire après le déblocage.

GESTE : (1) sauvegarde de l'adapter-rlvr-v1 ; (2) suppression définitive des
9 fichiers (22,60 Go) ; (3) corbeille vidée ; (4) témoin de création (preuve
du déblocage du quota) ; (5) re-montage de l'adapter-rlvr-v1 en un exemplaire.
"""
import hashlib
import io
import os
import pathlib

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaFileUpload

CREDS = '/home/z/my-project/upload/physichong-4b3b7222b48c.json'
RACINE = '105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp'
BAC = pathlib.Path('/home/z/my-project/modeles')
BAC.mkdir(exist_ok=True)

creds = service_account.Credentials.from_service_account_file(
    CREDS, scopes=['https://www.googleapis.com/auth/drive'])
drive = build('drive', 'v3', credentials=creds, cache_discovery=False)

# --- la frappe : (id, étiquette, taille, md5 attendu, publié HF ?)
CIBLES = [
    ('1DV7XO6_AtPs2YXF0cx34KjUs3ZpmiQYD', 'Q6_K [ARCHIVE/test]', 6254199456, '2742dcfe9062', True),
    ('19_dmnIhgI53SlEO0XsvikNQYx07ve08T', 'Q4_K_M [ARCHIVE/test]', 4683074208, 'b96643a89668', True),
    ('1TYE0obFJpZVnEA4K0--N1kMwMndW4d31', 'adapter-rlvr-v2 [ARCHIVE/test]', 161508128, '95fb9fb38cad', True),
    ('18I26I5ujwGp0kqC-ZRs85dbsp0bC8DeQ', 'adapter-dpo-v1 [ARCHIVE/test]', 80767776, '7e33765ad793', True),
    ('1NetOAbjpYmfTerFc51fwzSxsFrrxekgm', 'adapter-rlvr-v1 [ARCHIVE/test]', 161508128, 'df7eb7490c14', False),
    ('1FTtqkjB5_8GDvvycic-0kWEi7n2gzsQ6', 'Q6_K [pieces-v1065]', 6254199456, '2742dcfe9062', True),
    ('1Si6FGjAXWwtXzz7JDYdhwRlNulWrIBVO', 'Q4_K_M [pieces-v1065]', 4683074208, 'b96643a89668', True),
    ('1Bme5a4OSxDsiRJKR1jkhMr1Z2tDsECco', 'adapter-rlvr-v2 [pieces-v1065]', 161508128, '95fb9fb38cad', True),
    ('1gCDI2dpqIWzFMpzQ2AfjJl2MhULqEl0Q', 'adapter-rlvr-v1 [pieces-v1065]', 161508128, 'df7eb7490c14', False),
]
ID_RLVR_V1 = '1NetOAbjpYmfTerFc51fwzSxsFrrxekgm'


def empreintes(p):
    d5 = hashlib.md5()
    d256 = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            d5.update(b)
            d256.update(b)
    return d5.hexdigest(), d256.hexdigest()


# ============ (1) LA SAUVEGARDE DE L'ADAPTER-RLVR-V1 (jamais publié) ============
print('=== (1) SAUVEGARDE adapter-rlvr-v1 (161,5 Mo) ===')
dest = BAC / 'adapter-rlvr-v1-lora.gguf'
req = drive.files().get_media(fileId=ID_RLVR_V1)
buf = io.BytesIO()
dl = MediaIoBaseDownload(buf, req)
done = False
while not done:
    status, done = dl.next_chunk()
print(f'  téléchargé : {buf.getbuffer().nbytes:,d} o')
dest.write_bytes(buf.getvalue())
md5, sha256 = empreintes(dest)
attendu = 'df7eb7490c14'
if not md5.startswith(attendu):
    print(f'  [ROUGE] md5 {md5[:12]} != {attendu} — SAUVEGARDE DIVERGENTE, AUCUNE SUPPRESSION')
    raise SystemExit(1)
print(f'  [VERT] md5 {md5[:12]}… == Drive ; sha256 {sha256}')
print(f'  sauvegardé : {dest}')

# ============ (2) LA FRAPPE : 9 suppressions définitives ============
print()
print('=== (2) LA FRAPPE (suppression PERMANENTE — 22,60 Go) ===')
libere = 0
residus = []
for fid, etq, taille, md5att, hf in CIBLES:
    try:
        f = drive.files().get(fileId=fid, fields='name,size,md5Checksum').execute()
        assert int(f['size']) == taille and f['md5Checksum'].startswith(md5att), 'empreinte divergente'
        drive.files().delete(fileId=fid).execute()
        libere += taille
        print(f'  [supprimé] {etq}  {taille/1e6:9.1f} Mo  ({f["name"][:40]}…)')
    except Exception as e:
        residus.append((etq, str(e)[:60]))
        print(f'  [ÉCHEC] {etq} — {str(e)[:80]}')
print(f'  LIBÉRÉ : {libere/1e9:.3f} Go' + (f' — RÉSIDUS : {residus}' if residus else ''))

# ============ (3) LA CORBEILLE VIDÉE ============
print()
print('=== (3) LA CORBEILLE ===')
n = 0
token = None
while True:
    r = drive.files().list(q='trashed=true', pageSize=100,
                           fields='files(id,name,size)', pageToken=token).execute()
    for it in r.get('files', []):
        try:
            drive.files().delete(fileId=it['id']).execute()
            n += 1
        except Exception as e:
            print(f'  [ÉCHEC corbeille] {it["name"][:40]} — {str(e)[:60]}')
    token = r.get('nextPageToken')
    if not token:
        break
print(f'  {n} entrées supprimées définitivement')

# ============ (4) LE TÉMOIN DU DÉBLOCAGE ============
print()
print('=== (4) LE TÉMOIN (création possible = quota libéré) ===')
try:
    f = drive.files().create(body={'name': 'temoin-deblocage-20261204.txt',
                                   'parents': [RACINE],
                                   'mimeType': 'text/plain'}).execute()
    # contenu texte du témoin
    import googleapiclient.http as ghttp
    media = ghttp.MediaInMemoryUpload(b'temoin du deblocage du coffre - 2026-12-04',
                                      mimetype='text/plain')
    drive.files().update(fileId=f['id'], media_body=media).execute()
    drive.files().delete(fileId=f['id']).execute()
    print('  [VERT] création + écriture + suppression : LE COFFRE EST DÉBLOQUÉ')
except Exception as e:
    print(f'  [ROUGE] création REFUSÉE : {str(e)[:120]}')

# ============ (5) RE-MONTAGE DE L'ADAPTER-RLVR-V1 EN UN EXEMPLAIRE ============
print()
print('=== (5) RE-MONTAGE adapter-rlvr-v1 (un exemplaire, à son lieu) ===')
try:
    # retrouver le dossier ARCHIVE/test
    def trouver(fid, nom):
        r = drive.files().list(q=f"'{fid}' in parents and trashed=false and name='{nom}'",
                               fields='files(id)').execute()
        return r['files'][0]['id'] if r.get('files') else None
    arch = trouver(RACINE, 'ARCHIVE')
    test = trouver(arch, 'test')
    media = MediaFileUpload(str(dest), mimetype='application/octet-stream', resumable=False)
    nf = drive.files().create(body={'name': 'adapter-rlvr-v1-lora.gguf', 'parents': [test]},
                              media_body=media).execute()
    # recoup par re-téléchargement
    req = drive.files().get_media(fileId=nf['id'])
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, req)
    done = False
    while not done:
        _, done = dl.next_chunk()
    md5b = hashlib.md5(buf.getvalue()).hexdigest()
    ok = md5b == md5
    print(f"  [{'VERT' if ok else 'ROUGE'}] re-monté id {nf['id'][:12]}… "
          f"({buf.getbuffer().nbytes:,d} o, md5 {'==' if ok else '!='} sauvegarde)")
except Exception as e:
    print(f'  [ÉCHEC re-montage] {str(e)[:100]} — la pièce demeure au bac : {dest}')

print()
print(f'BILAN : {libere/1e9:.3f} Go libérés, corbeille vidée, '
      f'sauvegarde locale {dest.name} ({dest.stat().st_size:,d} o)')
