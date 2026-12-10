#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE PATCH DU MÉDIA du notebook batterie v108 (l'Entrée 473) : la
pièce fut CRÉÉE par la voie du maître (le MCP — le quota du maître porte la
création, My Drive) ; le CORPS suit par le patch du média au jeton du compte de
service (writer, l'édition d'une pièce existante n'est pas une création —
aucun quota ne s'y oppose). LA PIÈCE EST RECoupÉE : relue du coffre, le
sha256 du bâtisseur doit revenir (069bc397…)."""
import hashlib
import json
import pathlib
import urllib.request

from google.oauth2 import service_account
import google.auth.transport.requests

ID = "1fbeF5YSHopaRTThy4f2SwzsLjOWXeATj"
CHEMIN = pathlib.Path("/home/z/my-project/download/Campagne-Colab-v108-BATTERIE-POST-MANUEL.ipynb")

cred = service_account.Credentials.from_service_account_file(
    "/home/z/my-project/triade/gcp-service-account.json",
    scopes=["https://www.googleapis.com/auth/drive"])
cred.refresh(google.auth.transport.requests.Request())
tok = cred.token

# 1 · LE PATCH DU MÉDIA (le corps entier, le mime du notebook tenu)
octets = CHEMIN.read_bytes()
req = urllib.request.Request(
    f"https://www.googleapis.com/upload/drive/v3/files/{ID}?uploadType=media",
    data=octets, method="PATCH",
    headers={"Authorization": f"Bearer {tok}",
             "Content-Type": "application/x-ipynb+json"})
with urllib.request.urlopen(req, timeout=600) as r:
    rep = json.loads(r.read().decode())
print(f"[patch] le corps posé : {rep.get('name', '?')} — id {rep.get('id', '?')}, "
      f"modifié {rep.get('modifiedTime', '?')}")

# 2 · LA RECOUPE (la pièce relue du coffre — le sha256 du bâtisseur)
req = urllib.request.Request(
    f"https://www.googleapis.com/drive/v3/files/{ID}?alt=media",
    headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req, timeout=600) as r:
    relu = r.read()
attendu = hashlib.sha256(octets).hexdigest()
mesure = hashlib.sha256(relu).hexdigest()
if mesure != attendu or len(relu) != len(octets):
    raise SystemExit(f"PATCH-ROUGE : la pièce relue diverge ({len(relu):,} o contre {len(relu):,}/{len(octets):,} o)")
json.loads(relu)                                    # le corps est un notebook JSON valide
nb = json.loads(relu)
assert nb["metadata"]["colab"]["gpuType"] == "T4" and len(nb["cells"]) == 31
print(f"[patch] LA PIÈCE RECoupÉE byte-byte : {len(relu):,} o — sha256 {mesure[:16]}…")
print(f"[patch] le notebook T4, {len(nb['cells'])} cellules — au navigateur :")
print(f"[patch] https://colab.research.google.com/#fileId={ID}")
