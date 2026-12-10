#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA SONDE DE LA PIÈCE VIDE (la leçon mesurée du run v107 du
2026-11-29 22:15Z : les marqueurs ETAPE-0-FAIT/ETAPE-1-FAIT — fichiers de
ZÉRO octet — ne montaient JAMAIS au Drive, TÉLÉVERSEMENT-ROUGE à chaque
reprise de 5 min). LA MESURE AVANT LA RELANTE : la danse exacte du veilleur
corrigé (session resumable PUIS PUT SANS CORPS avec Content-Range: bytes */0)
éprouvée CONTRE LE VRAI DOSSIER avec le jeton relais. La sonde vit au dossier
puis est mise à la corbeille par le canal maître."""
import json
import pathlib
import urllib.request

RELAIS = pathlib.Path("/home/z/my-project/triade/oauth_token_relais.json")
DOSSIER = "13Cc-KuLhKCJH4gy_A0aovdFJRXfPwIlp"   # TRIADE-pieces-v1065 (le maître)
SONDE = "marqueur-sonde-vide.txt"


def jeton():
    d = json.loads(RELAIS.read_text())
    import urllib.parse
    data = urllib.parse.urlencode({
        "client_id": d["client_id"], "client_secret": d["client_secret"],
        "refresh_token": d["refresh_token"], "grant_type": "refresh_token"}).encode()
    req = urllib.request.Request(d["token_uri"], data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())["access_token"]


tok = jeton()
meta = json.dumps({"name": SONDE, "parents": [DOSSIER]}).encode()
req = urllib.request.Request(
    "https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable",
    data=meta, method="POST",
    headers={"Authorization": "Bearer " + tok,
             "Content-Type": "application/json; charset=UTF-8"})
with urllib.request.urlopen(req, timeout=120) as r:
    session = r.headers["Location"]
print("[sonde] la session resumable ouverte")

# LA DANSE CORRIGÉE : PUT sans corps, Content-Range: bytes */0
req = urllib.request.Request(session, data=b"", method="PUT",
                             headers={"Content-Range": "bytes */0"})
with urllib.request.urlopen(req, timeout=120) as r:
    texte = r.read().decode("utf-8", "replace")
    print(f"[sonde] statut {r.status}")
rep = json.loads(texte) if texte.strip() else {}
if not rep.get("id"):
    raise SystemExit(f"SONDE-ROUGE : la pièce vide n'est pas montée — {texte[:300]}")
print(f"[sonde] LA PIÈCE VIDE MONTÉE : id {rep['id']} · name {rep.get('name')} · "
      f"size {rep.get('size', '0')} o")
open("/tmp/sonde_id.txt", "w").write(rep["id"])
print("[sonde] la mesure est VERT — la correction du veilleur est fondée sur pièces")
