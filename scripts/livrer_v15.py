# -*- coding: utf-8 -*-
# livrer_v15.py — LA LIVRAISON DE LA v15 AU COFFRE (S02, le 12/12/2026) : la pièce
# née au bac portée à livrables/ du coffre Drive, puis RE-LUE et recoupée au md5
# (la garde : le contenu au coffre EST le nôtre, octet/octet). Aucun jeton affiché.
import hashlib, io, json, sys

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

SCOPES = ["https://www.googleapis.com/auth/drive"]
KEY_PATH = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
LIVRABLES = "1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ"   # livrables/ du coffre
V15 = "/home/z/my-project/download/Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v15.ipynb"

creds = service_account.Credentials.from_service_account_file(KEY_PATH, scopes=SCOPES)
drive = build("drive", "v3", credentials=creds, cache_discovery=False)


def drive_relais():
    """la création au JETON RELAIS (le compte du coffre, celui qui porte le quota)"""
    import requests
    from google.oauth2.credentials import Credentials
    with open("/home/z/my-project/upload/oauth_token_relais.json") as fh:
        relais = json.load(fh)
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": relais["client_id"], "client_secret": relais["client_secret"],
        "refresh_token": relais["refresh_token"], "grant_type": "refresh_token",
    }, timeout=30)
    r.raise_for_status()
    tok = r.json()
    return build("drive", "v3",
                 credentials=Credentials(token=tok["access_token"], scopes=SCOPES),
                 cache_discovery=False)

# (0) la pièce n'existe pas déjà ? (la garde anti-doublon)
nom = "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v15.ipynb"
deja = drive.files().list(
    q=f"'{LIVRABLES}' in parents and name='{nom}' and trashed=false",
    fields="files(id, name)").execute().get("files", [])
if deja:
    print(f"[livraison] la pièce existe DÉJÀ au livrables/ : {deja[0]['id']} — "
          "rien à créer (la garde s'arrête)")
    fid = deja[0]["id"]
else:
    media = MediaFileUpload(V15, mimetype="text/plain", resumable=False)
    f = drive_relais().files().create(body={"name": nom, "parents": [LIVRABLES]},
                                      media_body=media, fields="id").execute()
    fid = f["id"]
    print(f"[livraison] LA PIÈCE NÉE au livrables/ : {fid}")

# (1) la re-lecture immédiate (le contenu doit être le nôtre, octet/octet)
out = io.BytesIO()
req = drive.files().get_media(fileId=fid)
dl = MediaIoBaseDownload(out, req)
done = False
while not done:
    st, done = dl.next_chunk()
lu = out.getvalue()
loc = open(V15, "rb").read()

md5_lu = hashlib.md5(lu).hexdigest()
md5_loc = hashlib.md5(loc).hexdigest()
print(f"[livraison] re-lecture : {len(lu)} o lus contre {len(loc)} o écrits")
print(f"[livraison] md5 lu  : {md5_lu}")
print(f"[livraison] md5 loc : {md5_loc}")
print(f"[livraison] LA GARDE : {'VERT — IDENTIQUE octet/octet' if lu == loc else 'ÉCART ! LA PIÈCE DIFFÈRE'}")

# (2) le pointage : la pièce voisine de la v14 au livrables
lst = drive.files().list(q=f"'{LIVRABLES}' in parents and trashed=false",
                         fields="files(id, name, size, modifiedTime)",
                         pageSize=100).execute().get("files", [])
for f in sorted(lst, key=lambda x: x["name"]):
    print(f"  · {f['name']}\t{f.get('size','?')} o\t{f.get('modifiedTime','?')}")
