#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE PATCH DU MÉDIA du notebook batterie v1081 CORRIGÉ (l'Entrée 474) :
la pièce fut CRÉÉE par la voie du maître (le MCP — le quota du maître porte la
création, My Drive) ; le CORPS suit par le patch du média au jeton du compte de
service (writer, l'édition d'une pièce existante n'est pas une création —
aucun quota ne s'y oppose). LA PIÈCE EST RECOUPÉE : relue du coffre, le sha256
du correctif doit revenir (9fb514cd…). Le correctif même : le piège
d'apostrophe (l’Entrée U+2019 contre l'Entrée U+0027 — KeyError au run v108)
ôte — les clefs PRÉ/POST épelées UNE SEULE FOIS en constantes ; la ligne
FAMILLE lit identiques_128 (la clef vivante du registre v108) ; l'amorti
formaté au français (426,7)."""
import hashlib
import json
import pathlib
import urllib.request

from google.oauth2 import service_account
import google.auth.transport.requests

ID = "1UgUJWQYa0_z9rOzu2sRImrx47ukpeIzc"
NOM = "Campagne-Colab-v1081-BATTERIE-POST-MANUEL.ipynb"
CHEMIN = pathlib.Path("/home/z/my-project/download") / NOM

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

# 2 · LA RECOUPE (la pièce relue du coffre — le sha256 du correctif)
req = urllib.request.Request(
    f"https://www.googleapis.com/drive/v3/files/{ID}?alt=media",
    headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req, timeout=600) as r:
    relu = r.read()
attendu = hashlib.sha256(octets).hexdigest()
mesure = hashlib.sha256(relu).hexdigest()
if mesure != attendu or len(relu) != len(octets):
    raise SystemExit(f"PATCH-ROUGE : la pièce relue diverge ({len(relu):,} o contre {len(octets):,} o)")
nb = json.loads(relu)                                   # le corps est un notebook JSON valide
assert nb["metadata"]["colab"]["gpuType"] == "T4" and len(nb["cells"]) == 31
assert nb["metadata"]["colab"]["name"] == NOM
s27 = "".join(nb["cells"][27]["source"])
s29 = "".join(nb["cells"][29]["source"])
assert "CLE_PRE = " in s27 and "CLE_POST = " in s27, "les constantes vivent à la cellule 27"
assert "CLE_PRE = " in s29 and "CLE_POST = " in s29, "les constantes vivent à la cellule 29"
for l in (s27 + "\n" + s29).splitlines():
    if "LIGNES[" in l and "’" in l:
        raise SystemExit("PIÈGE-VIVANT : un accès LIGNES[ porte l'apostrophe typographique")
print(f"[patch] LA PIÈCE RECOUPÉE byte-byte : {len(relu):,} o — sha256 {mesure[:16]}…")
print(f"[patch] le notebook T4, {len(nb['cells'])} cellules, les constantes CLE_PRE/CLE_POST "
      f"aux cellules 27/29 — au navigateur :")
print(f"[patch] https://colab.research.google.com/#fileId={ID}")
print(f"[patch] https://drive.google.com/file/d/{ID}/view")
