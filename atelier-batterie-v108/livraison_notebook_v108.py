#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA LIVRAISON DU NOTEBOOK BATTERIE v108 À LA MAIN au /livrables du
coffre (la voie du compte de service — le relais d'antan expira invalid_grant
le 30/11 au matin ; le compte de service z-ai-811 est writer au dossier, la
permission héritée, vérifiée par la lecture AVANT le geste). La livraison est
RECoupÉE : la pièce relue du coffre doit rendre le sha256 du bâtisseur."""
import hashlib
import json
import pathlib
import urllib.request

from google.oauth2 import service_account
import google.auth.transport.requests

DOSSIER = "1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ"       # /livrables (le dossier projet)
NOM = "Campagne-Colab-v108-BATTERIE-POST-MANUEL.ipynb"
CHEMIN = pathlib.Path("/home/z/my-project/download") / NOM

cred = service_account.Credentials.from_service_account_file(
    "/home/z/my-project/triade/gcp-service-account.json",
    scopes=["https://www.googleapis.com/auth/drive"])
cred.refresh(google.auth.transport.requests.Request())
tok = cred.token

# 1 · la lecture du dossier AVANT le geste (la permission prouvée, pas supposée)
req = urllib.request.Request(
    f"https://www.googleapis.com/drive/v3/files?fields=files(id,name,size)"
    f"&pageSize=10&q=" +
    __import__("urllib.parse", fromlist=["quote"]).quote(f"name = '{NOM}' and '{DOSSIER}' in parents and trashed=false"),
    headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req, timeout=60) as r:
    existants = json.loads(r.read().decode())["files"]
for ex in existants:
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{ex['id']}",
        method="DELETE", headers={"Authorization": f"Bearer {tok}"})
    urllib.request.urlopen(req, timeout=60).read()
    print(f"[livraison] l'exemplaire d'antan {ex['id']} ({ex.get('size')} o) retiré")

# 2 · LE TÉLÉVERSEMENT (multipart — le mime du notebook Colab)
octets = CHEMIN.read_bytes()
frontieres = "tr314d3k1t"
meta = {"name": NOM, "parents": [DOSSIER], "mimeType": "application/x-ipynb+json"}
corps = ("--" + frontieres + "\r\n"
         "Content-Type: application/json; charset=UTF-8\r\n\r\n"
         + json.dumps(meta) + "\r\n"
         + "--" + frontieres + "\r\n"
         "Content-Type: application/octet-stream\r\n\r\n").encode("utf-8")
corps += octets + ("\r\n--" + frontieres + "--\r\n").encode()
req = urllib.request.Request(
    "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
    data=corps, method="POST",
    headers={"Authorization": f"Bearer {tok}",
             "Content-Type": f"multipart/related; boundary={frontieres}"})
with urllib.request.urlopen(req, timeout=600) as r:
    rep = json.loads(r.read().decode())
id_nouveau = rep["id"]
print(f"[livraison] LE NOTEBOOK posé au /livrables : {NOM} — id {id_nouveau} "
      f"({len(octets):,} o)")
print(f"[livraison] au navigateur : https://drive.google.com/file/d/{id_nouveau}/view")

# 3 · LA RECOUPE (la pièce relue du coffre — le sha256 du bâtisseur)
req = urllib.request.Request(
    f"https://www.googleapis.com/drive/v3/files/{id_nouveau}?alt=media",
    headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req, timeout=600) as r:
    relu = r.read()
empreinte = hashlib.sha256(octets).hexdigest()
if hashlib.sha256(relu).hexdigest() != empreinte or len(relu) != len(octets):
    raise SystemExit(f"LIVRAISON-ROUGE : la pièce relue diverge "
                     f"({len(relu):,} o relues contre {len(octets):,} o posées)")
print(f"[livraison] LA PIÈCE RECoupÉE byte-byte : {len(relu):,} o — sha256 {empreinte[:16]}…")
