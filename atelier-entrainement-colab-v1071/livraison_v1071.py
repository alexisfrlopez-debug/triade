#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA LIVRAISON v1071 AU /LIVRABLES (la voie relais : le notebook,
le kit, le LISEZMOI — multipart, les ids consignés au journal)."""
import json
import pathlib
import time
import urllib.parse
import urllib.request

RELAIS = pathlib.Path("/home/z/my-project/triade/oauth_token_relais.json")
DOSSIER = "1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ"   # /livrables (le dossier projet)

PIECES = [
    ("Entrainement-Colab-v1071-RLVR-VIVANTE.ipynb",
     "/home/z/my-project/v107/Entrainement-Colab-v1071-RLVR-VIVANTE.ipynb"),
    ("TRIADE_kit_entrainement_v1071.zip",
     "/home/z/my-project/v107/TRIADE_kit_entrainement_v1071.zip"),
    ("LISEZMOI-V1071-RLVR.txt",
     "/home/z/my-project/v107/LISEZMOI-V1071-RLVR.txt"),
]


def jeton():
    d = json.loads(RELAIS.read_text())
    data = urllib.parse.urlencode({
        "client_id": d["client_id"], "client_secret": d["client_secret"],
        "refresh_token": d["refresh_token"], "grant_type": "refresh_token"}).encode()
    req = urllib.request.Request(d["token_uri"], data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())["access_token"]


def televerse_multipart(tok, nom, parent, octets_):
    frontieres = "tr314d3k1t"
    meta = {"name": nom, "parents": [parent]}
    corps = ("--" + frontieres + "\r\n"
             "Content-Type: application/json; charset=UTF-8\r\n\r\n"
             + json.dumps(meta) + "\r\n"
             + "--" + frontieres + "\r\n"
             "Content-Type: application/octet-stream\r\n\r\n").encode("utf-8")
    corps += octets_ + ("\r\n--" + frontieres + "--\r\n").encode("utf-8")
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
        data=corps, method="POST",
        headers={"Authorization": f"Bearer {tok}",
                 "Content-Type": f"multipart/related; boundary={frontieres}"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read().decode())


def main():
    tok = jeton()
    print("[livraison] le jeton relais frappé")
    ids = {}
    for nom, chemin in PIECES:
        rep = televerse_multipart(tok, nom, DOSSIER, pathlib.Path(chemin).read_bytes())
        ids[nom] = rep["id"]
        print(f"[livraison] {nom} posé au /livrables — id {rep['id']} "
              f"({pathlib.Path(chemin).stat().st_size:,} o)")
    pathlib.Path("/home/z/my-project/v107/livraison-v1071.json").write_text(
        json.dumps({"dossier": DOSSIER, "pieces": ids,
                    "horodatage": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    print("[livraison] le registre posé : livraison-v1071.json")


if __name__ == "__main__":
    main()
