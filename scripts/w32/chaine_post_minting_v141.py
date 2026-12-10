#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""chaine_post_minting_v141.py — LA CHAÎNE DU RETOUR AU COFFRE APRÈS LE
MINTING v1.4.1 (la chaîne de l'Entrée 486 reconduite) : le lot d'archive
né, le v1.4.0 supersédé, le v1.4.1 monté au /livrables, le LISEZMOI porté
aux DOI, chaque geste RECOPÉ byte-byte par re-téléchargement."""
import io
import json
import pathlib

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload, MediaIoBaseUpload

ICI = pathlib.Path("/home/z/my-project/work")
REPO = ICI / "triade-repo"
COFFRE = "105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp"
LIVRABLES = "1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ"
ARCHIVE = "1uJ5yU7ma5dYQM1GuWzm9Fx1I1U3Ywepr"
V140_ID = "1JhXPeHGC1Im83qxEAr6PZTdu0MPVXSmW"
LISEZMOI_ID = "1RmibKoayWZJsn4veFgt0OeDAsGl7IIql"
LOT = "livrables_supersedes_20261204"

relais = json.loads((ICI / "relais.json").read_text(encoding="utf-8"))
creds = Credentials(
    token=relais.get("token"),
    refresh_token=relais["refresh_token"],
    token_uri="https://oauth2.googleapis.com/token",
    client_id=relais["client_id"],
    client_secret=relais["client_secret"],
    scopes=["https://www.googleapis.com/auth/drive"])
creds.refresh(Request())
drv = build("drive", "v3", credentials=creds, cache_discovery=False)


def telecharger(fid):
    buf = io.BytesIO()
    dl = MediaIoBaseDownload(buf, drv.files().get_media(fileId=fid))
    done = False
    while not done:
        _, done = dl.next_chunk()
    return buf.getvalue()


# 1 · le lot d'archive né
lots = drv.files().list(
    q=f"'{ARCHIVE}' in parents and name='{LOT}' and "
      "mimeType='application/vnd.google-apps.folder'",
    fields="files(id,name)").execute().get("files", [])
if lots:
    lot_id = lots[0]["id"]
    print(f"[1] le lot existant repris : {LOT} ({lot_id})")
else:
    lot = drv.files().create(body={
        "name": LOT,
        "mimeType": "application/vnd.google-apps.folder",
        "parents": [ARCHIVE]}).execute()
    lot_id = lot["id"]
    print(f"[1] le lot d'archive né : {LOT} ({lot_id})")

# 2 · le v1.4.0 supersédé au lot (le md5 préservé, jamais jeté)
meta140 = drv.files().get(fileId=V140_ID, fields="id,name,md5Checksum").execute()
drv.files().update(fileId=V140_ID, addParents=lot_id,
                   removeParents=LIVRABLES).execute()
rec = drv.files().get(fileId=V140_ID, fields="id,name,md5Checksum,parents"
                      ).execute()
print(f"[2] le v1.4.0 supersédé au lot : {rec['name']} · md5 "
      f"{rec['md5Checksum'][:8]}… · au lot {lot_id in rec['parents']}")

# 3 · le v1.4.1 monté au /livrables (recoupé byte-byte)
zip_local = (REPO / "atelier-w32temoin" /
             "TRIADE_kit_developpement_v1.4.1.zip").read_bytes()
existant = drv.files().list(
    q=f"'{LIVRABLES}' in parents and "
      "name='TRIADE_kit_developpement_v1.4.1.zip'",
    fields="files(id,name)").execute().get("files", [])
if existant:
    f141 = drv.files().update(
        fileId=existant[0]["id"],
        media_body=MediaIoBaseUpload(io.BytesIO(zip_local),
                                     mimetype="application/zip")).execute()
else:
    f141 = drv.files().create(
        body={"name": "TRIADE_kit_developpement_v1.4.1.zip",
              "parents": [LIVRABLES]},
        media_body=MediaIoBaseUpload(io.BytesIO(zip_local),
                                     mimetype="application/zip")).execute()
import hashlib
rec = drv.files().get(fileId=f141["id"], fields="name,md5Checksum").execute()
ok = rec["md5Checksum"] == hashlib.md5(zip_local).hexdigest()
print(f"[3] le v1.4.1 monté au /livrables : {rec['name']} · md5 du bord "
      f"{rec['md5Checksum'][:8]}… {'== local VERT' if ok else 'ROUGE'}")

# 4 · le LISEZMOI-livrables porté aux DOI (les mentions du kit dev)
lisezmoi = telecharger(LISEZMOI_ID).decode("utf-8")
lisezmoi = lisezmoi.replace(
    "· TRIADE_kit_developpement_v1.4.0.zip (MINTÉ le 01/12 au record 24701233, DOI\n"
    "  10.5281/zenodo.24701233 — CONFORME byte-byte d5 2aadb86d…] ; LE DOUBLE MINTÉ NOMMÉ :\n"
    "  le record 24701226 porte les mêmes octets — le doublon au geste du maître)",
    "· TRIADE_kit_developpement_v1.4.1.zip (MINTÉ le 04/12 au record 24803703, DOI\n"
    "  10.5281/zenodo.24803703 — CONFORME byte-byte md5 ebc39ffd… ; la batterie\n"
    "  au témoin inéliminable, la SEULE pièce divergente de la v1.4.0, le reste\n"
    "  reconduit byte-byte ; le v1.4.0 supersédé au lot livrables_supersedes_20261204)")
lisezmoi = lisezmoi.replace(
    "- kit développeur v1.4.0 : 10.5281/zenodo.24701233 (concept 24457514 — CONFORME\n"
    "  byte-byte ; le double minté 24701226 porte les mêmes octets, nommé au geste du\n"
    "  maître)",
    "- kit développeur v1.4.1 : 10.5281/zenodo.24803703 (concept 24457514 — CONFORME\n"
    "  byte-byte, la batterie au témoin inéliminable de la re-batterie W31)")
lisezmoi = lisezmoi.replace(
    "- le kit développeur v1.3.0 — le record 24499840 demeure sur Zenodo (supersédé par la\n"
    "  v1.4.0 = 24701233)",
    "- le kit développeur v1.4.0 — le record 24701233 demeure sur Zenodo (supersédé par\n"
    "  la v1.4.1 = 24803703 le 04/12, la batterie corrigée) ; le kit v1.3.0 = 24499840\n"
    "  avant lui")
drv.files().update(
    fileId=LISEZMOI_ID,
    media_body=MediaIoBaseUpload(io.BytesIO(lisezmoi.encode("utf-8")),
                                  mimetype="text/plain")).execute()
rec = telecharger(LISEZMOI_ID).decode("utf-8")
ok = "10.5281/zenodo.24803703" in rec
print(f"[4] le LISEZMOI-livrables porté aux DOI v1.4.1 — "
      f"{'VERT (le DOI au bord)' if ok else 'ROUGE'}")

# 5 · la ligne DEPOTS.jsonl
depots = REPO / "DEPOTS.jsonl"
lignes = depots.read_text(encoding="utf-8").splitlines()
ligne = json.dumps({"version": "kit dev v1.4.1",
                    "doi_version": "10.5281/zenodo.24803703",
                    "date": "2026-12-04", "statut": "publie",
                    "note": "la batterie au temoin ineliminable (W31) ; "
                            "concept 24457514 ; la seule piece divergente de "
                            "la v1.4.0 = 24701233"}, ensure_ascii=False)
lignes.insert(0, ligne)
depots.write_text("\n".join(lignes) + "\n", encoding="utf-8")
print("[5] la ligne DEPOTS.jsonl portée : kit dev v1.4.1 = 24803703")
