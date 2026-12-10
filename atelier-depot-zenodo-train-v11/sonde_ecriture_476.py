#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA SONDE D'ÉCRITURE 476 : le compte de service peut-il écrire au
/test et à la racine du coffre ? Une sonde posée puis retirée (corbeille)."""
import json
import urllib.request

from google.oauth2 import service_account
import google.auth.transport.requests

CLEF_SA = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
RACINE = "105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp"
TEST = "1KeJIMwpsT7GshcjIJy0Sf8KzsOBjimU0"


def jeton():
    cred = service_account.Credentials.from_service_account_file(
        CLEF_SA, scopes=["https://www.googleapis.com/auth/drive"])
    cred.refresh(google.auth.transport.requests.Request())
    return cred.token


def probe_ecriture(tok, dossier_id, nom_dossier):
    front = "probe476"
    meta = json.dumps({"name": "sonde-ecriture-476.txt",
                       "parents": [dossier_id]}).encode("utf-8")
    corps = (("--" + front + "\r\nContent-Type: application/json; charset=UTF-8"
              "\r\n\r\n").encode("utf-8")
             + meta
             + ("\r\n--" + front + "\r\nContent-Type: text/plain\r\n\r\n"
                "sonde\r\n--" + front + "--\r\n").encode("utf-8"))
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
        data=corps, method="POST",
        headers={"Authorization": f"Bearer {tok}",
                 "Content-Type": f"multipart/related; boundary={front}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            fid = json.loads(r.read().decode())["id"]
            print(f"[{nom_dossier}] ÉCRITURE VERTE — la sonde posée (id {fid})")
        req2 = urllib.request.Request(
            f"https://www.googleapis.com/drive/v3/files/{fid}",
            method="PATCH", data=json.dumps({"trashed": True}).encode("utf-8"),
            headers={"Authorization": f"Bearer {tok}",
                     "Content-Type": "application/json"})
        with urllib.request.urlopen(req2, timeout=60) as r2:
            print(f"[{nom_dossier}] la sonde retirée à la corbeille — HTTP {r2.status}")
        return True
    except Exception as e:
        print(f"[{nom_dossier}] ÉCRITURE ROUGE : {e}")
        return False


def main():
    tok = jeton()
    print("[sonde] le jeton du compte de service frappé")
    ok_test = probe_ecriture(tok, TEST, "/test du coffre")
    ok_racine = probe_ecriture(tok, RACINE, "RACINE du coffre")
    print(f"[sonde] bilan : /test {'ÉCRIVAIN' if ok_test else 'LECTEUR'} · "
          f"racine {'ÉCRIVAIN' if ok_racine else 'LECTEUR'}")


if __name__ == "__main__":
    main()
