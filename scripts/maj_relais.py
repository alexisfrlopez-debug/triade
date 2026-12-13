#!/usr/bin/env python3
"""MAJ AU COFFRE — la mise à jour EN PLACE d'une pièce du Drive au jeton
relais (l'échange refresh → access, JAMAIS imprimé). Usage :
  python3 maj_relais.py <file_id> <chemin_local>   # pousse le contenu local
  python3 maj_relais.py --tire <file_id> <sortie>  # tire le contenu distant
La recoupe md5 est imprimée avant/après (hex, le standard maison)."""
import hashlib
import json
import pathlib
import sys
import urllib.request

JETON = pathlib.Path("/home/z/my-project/tools/oauth_token_relais.json")


def _access():
    d = json.loads(JETON.read_text())
    req = urllib.request.Request(
        d["token_uri"],
        data=json.dumps({
            "client_id": d["client_id"],
            "client_secret": d["client_secret"],
            "refresh_token": d["refresh_token"],
            "grant_type": "refresh_token",
        }).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())["access_token"]


def _md5(b):
    return hashlib.md5(b).hexdigest()


def tirer(fid, sortie):
    a = _access()
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{fid}?alt=media"
        + "&supportsAllDrives=true",
        headers={"Authorization": f"Bearer {a}"})
    with urllib.request.urlopen(req, timeout=120) as r:
        b = r.read()
    pathlib.Path(sortie).write_bytes(b)
    print(f"TIRÉ {len(b)} o — md5 {_md5(b)}")
    return b


def pousser(fid, chemin):
    a = _access()
    data = pathlib.Path(chemin).read_bytes()
    bornes = "fin_relais_maj"
    corps = (
        f"--{bornes}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n"
        + json.dumps({"name": pathlib.Path(chemin).name}) +
        f"\r\n--{bornes}\r\nContent-Type: text/plain\r\n\r\n"
    ).encode() + data + f"\r\n--{bornes}--".encode()
    req = urllib.request.Request(
        f"https://www.googleapis.com/upload/drive/v3/files/{fid}"
        f"?uploadType=multipart&supportsAllDrives=true",
        data=corps,
        headers={
            "Authorization": f"Bearer {a}",
            "Content-Type": f"multipart/related; boundary={bornes}",
            "X-Goog-User-Project": "physichong",
        },
        method="PATCH",
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        print(f"POUSSÉ {len(data)} o — statut {r.status} — md5 poussé {_md5(data)}")
    # la relecture qui recoupe
    b = tirer(fid, "/tmp/_recoupe_maj_relais")
    print("RECOUPE:", "VERT — identique octet/octet" if b == data else "ROUGE — ÉCART!")


if __name__ == "__main__":
    if sys.argv[1] == "--tire":
        tirer(sys.argv[2], sys.argv[3])
    else:
        pousser(sys.argv[1], sys.argv[2])
