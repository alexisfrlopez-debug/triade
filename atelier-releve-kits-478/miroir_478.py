#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE MIROIR AU COFFRE (l'Entrée 478) : les registres racine + les
copies du TRIADE-sauvegarde-git + LES DEUX PIÈCES CORRIGÉES du dossier du
pack (le LISEZMOI-MINTING-v11 et les métadonnées v1.1.0 — le CORRECTIF DE
CONCEPT AVANT MINTING), par LE PATCH DU MÉDIA du compte de service (la voie
de l'Entrée 473 : le SA écrit aux pièces EXISTANTES seulement — la création
refusée au 403 no-quota ; toute pièce absente vit au dépôt GitHub)."""
import hashlib
import io
import pathlib

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseUpload

SA = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
SCOPES = ["https://www.googleapis.com/auth/drive"]
DOSSIER_SAUVEGARDE = "1ZzvJjLlGyVW4YKnXWdAgZO0IjFETKOZY"

# 1 · les registres — les pièces EXISTANTES (les id de la voie de l'Entrée 473)
REGISTRES = {
    "worklog.md": [
        ("16-v2gpK_RmWV70zydK4CNxSJ8Uw-MO41", "/home/z/my-project/coffre/worklog.md"),
        ("1IjBk84S81ioBMASehROG3UsdJkO6JEBY", "/home/z/my-project/coffre/worklog.md"),
    ],
    "REPRISE_PROJET.md": [
        ("15zjVtOamdR909K9d8-f8BBNQT7EU2tJk", "/home/z/my-project/coffre/REPRISE_PROJET.md"),
        ("183sb0Wd6nI7SWVUFn3v6iw9DZ5B1AwTl", "/home/z/my-project/coffre/REPRISE_PROJET.md"),
    ],
}

# 2 · les deux pièces corrigées du dossier du pack (trouvées par nom au miroir)
PIECES_CORRIGEES = {
    "LISEZMOI-MINTING-v11.txt":
        "/home/z/my-project/work/atelier-476/LISEZMOI-MINTING-v11.txt",
    "zenodo-metadata-train-v1.1.0.json":
        "/home/z/my-project/work/atelier-476/zenodo-metadata-train-v1.1.0.json",
}


def main():
    creds = service_account.Credentials.from_service_account_file(SA, scopes=SCOPES)
    drive = build("drive", "v3", credentials=creds)

    # 1 · les registres racine + les copies du dossier de sauvegarde
    for nom, cibles in REGISTRES.items():
        data = pathlib.Path(cibles[0][1]).read_bytes()
        h = hashlib.sha256(data).hexdigest()
        for fid, _ in cibles:
            avant = drive.files().get(fileId=fid, fields="size, md5Checksum").execute()
            media = MediaIoBaseUpload(io.BytesIO(data), mimetype="text/plain",
                                      resumable=False)
            drive.files().update(fileId=fid, media_body=media).execute()
            apres = drive.files().get(fileId=fid, fields="size, md5Checksum").execute()
            porte = int(apres.get("size", 0)) == len(data)
            print(f"[miroir] {nom} id={fid[:12]}… : "
                  f"{avant.get('size')} → {apres.get('size')} o "
                  f"(sha256 {h[:16]}… — {'porté' if porte else 'ÉCART'}")

    # 2 · le dossier du pack au miroir — les deux pièces corrigées
    q = f"'{DOSSIER_SAUVEGARDE}' in parents and trashed=false"
    dossiers = drive.files().list(q=q, fields="files(id,name)",
                                  pageSize=200).execute().get("files", [])
    atelier = next((d for d in dossiers if d["name"] == "atelier-depot-zenodo-train-v11"), None)
    if not atelier:
        print("[miroir] le dossier du pack INTROUVABLE au miroir — les pièces corrigées "
              "vivent au dépôt GitHub (aucune création : le SA n'a point de quota)")
        return
    q2 = f"'{atelier['id']}' in parents and trashed=false"
    pieces = drive.files().list(q=q2, fields="files(id,name,size)",
                                pageSize=200).execute().get("files", [])
    print(f"[miroir] atelier-depot-zenodo-train-v11 : {len(pieces)} pièces au miroir")
    for nom, chemin in PIECES_CORRIGEES.items():
        data = pathlib.Path(chemin).read_bytes()
        h = hashlib.sha256(data).hexdigest()
        cible = next((p for p in pieces if p["name"] == nom), None)
        if not cible:
            print(f"[miroir] {nom} ABSENT du miroir — la pièce corrigée vit au dépôt GitHub")
            continue
        avant = drive.files().get(fileId=cible["id"], fields="size").execute()
        media = MediaIoBaseUpload(io.BytesIO(data), mimetype="text/plain",
                                  resumable=False)
        drive.files().update(fileId=cible["id"], media_body=media).execute()
        apres = drive.files().get(fileId=cible["id"], fields="size, md5Checksum").execute()
        porte = int(apres.get("size", 0)) == len(data)
        print(f"[miroir] {nom} : {avant.get('size')} → {apres.get('size')} o "
              f"(sha256 {h[:16]}… — {'le correctif porté' if porte else 'ÉCART'})")


if __name__ == "__main__":
    main()
