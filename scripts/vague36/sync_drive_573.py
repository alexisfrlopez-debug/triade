#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA SYNC DRIVE DE LA VAGUE 36 (l'Entrée 573) — le patron de la 542 : le
jeton du relais (rafraîchi, jamais affiché), la MISE À JOUR EN PLACE par
upload média au fichier EXISTANT (création sinon), le RECOUP sha256 par
re-téléchargement.

LES CIBLES :
  (1) LE COFFRE RACINE : worklog · REPRISE_PROJET · OU-TROUVER · PREUVES-
      STATUTS (recoup) · CIBLES (la ligne métal) · EMPREINTES-PLANS-VAGUE36
      (neuf) · EVALUATION-TRIADE-vague36 (neuve) ;
  (2) LE DOSSIER REPRISE : les cinq écrits de reprise (REPRISE_PROJET ·
      WORKLOG-SYNTHESE · CHANTIERS · OU-TROUVER · worklog) ;
  (3) LE MIROIR TRIADE-sauvegarde-git : les écrits changés de la vague.
"""
import hashlib
import json
import pathlib
import urllib.error
import urllib.parse
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[2]
RELAIS = json.loads((REPO / ".gdrive" / "oauth_token_relais.json").read_text())
RACINE = "105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp"
REPRISE = "1G2CjAEC_VPzWfYSeS3FTeYoUG9NBBncX"
MIROIR = "1ZzvJjLlGyVW4YKnXWdAgZOjIjFETKOZY"

r = urllib.request.Request(
    "https://oauth2.googleapis.com/token",
    data=urllib.parse.urlencode({
        "client_id": RELAIS["client_id"], "client_secret": RELAIS["client_secret"],
        "refresh_token": RELAIS["refresh_token"], "grant_type": "refresh_token"}).encode(),
    method="POST")
with urllib.request.urlopen(r, timeout=30) as resp:
    TOK = json.loads(resp.read())["access_token"]


def call(url, method="GET", data=None, ctype="application/json", timeout=1800):
    h = {"Authorization": "Bearer " + TOK}
    if data is not None:
        h["Content-Type"] = ctype
    req = urllib.request.Request(url, data=data, method=method, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return 0, str(e).encode()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def lister(dossier, nom=None):
    q = f"'{dossier}' in parents and trashed = false"
    if nom:
        q += f" and name = '{nom}'"
    code, corps = call("https://www.googleapis.com/drive/v3/files?q=" + urllib.parse.quote(q)
                       + "&fields=files(id,name,mimeType,size)&pageSize=200")
    return {f["name"]: f for f in json.loads(corps).get("files", [])} if code == 200 else {}


def telecharger(fid):
    code, corps = call(f"https://www.googleapis.com/drive/v3/files/{fid}?alt=media", timeout=600)
    return corps if code == 200 else b""


def monter(chemin, nom, dossier, mime):
    attendu = sha(pathlib.Path(chemin).read_bytes())
    existant = lister(dossier, nom).get(nom)
    if existant and int(existant.get("size", -1)) == pathlib.Path(chemin).stat().st_size:
        if sha(telecharger(existant["id"])) == attendu:
            print(f"[VERT] {nom} — déjà au coffre, sha256 recoupé")
            return existant["id"]
    geste = None
    if existant:
        fid = existant["id"]
        code, rep = call(
            f"https://www.googleapis.com/upload/drive/v3/files/{fid}?uploadType=media",
            method="PATCH", data=pathlib.Path(chemin).read_bytes(), ctype=mime)
        if code not in (200, 201, 204):
            print(f"[BLOQUÉ] {nom} — mise à jour HTTP {code} : {rep[:200]}")
            return None
        geste = "mis à jour en place"
    else:
        meta = json.dumps({"name": nom, "parents": [dossier]}).encode()
        boundary = "trisode36b"
        corps = (b"--" + boundary.encode() + b"\r\nContent-Type: application/json\r\n\r\n"
                 + meta + b"\r\n--" + boundary.encode() + b"\r\nContent-Type: " + mime.encode()
                 + b"\r\n\r\n" + pathlib.Path(chemin).read_bytes() + b"\r\n--"
                 + boundary.encode() + b"--")
        code, rep = call(
            "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
            method="POST", data=corps, ctype=f"multipart/related; boundary={boundary}")
        if code not in (200, 201):
            print(f"[BLOQUÉ] {nom} — création HTTP {code} : {rep[:200]}")
            return None
        fid = json.loads(rep)["id"]
    if sha(telecharger(fid)) == attendu:
        print(f"[VERT] {nom} — {geste or 'CRÉÉ'} (sha256 {attendu[:16]}… recoupé)")
        return fid
    print(f"[ROUGE] {nom} — le re-téléchargement diverge")
    return None


print("=== (1) LE COFFRE RACINE — les registres ===")
for chemin, nom in ((REPO / "worklog.md", "worklog.md"),
                    (REPO / "REPRISE_PROJET.md", "REPRISE_PROJET.md"),
                    (REPO / "OU-TROUVER-LES-LIVRABLES.md", "OU-TROUVER-LES-LIVRABLES.md"),
                    (REPO / "CIBLES.md", "CIBLES.md"),
                    (REPO / "EMPREINTES-PLANS-VAGUE36.txt", "EMPREINTES-PLANS-VAGUE36.txt"),
                    (REPO / "EVALUATION-TRIADE-vague36.md", "EVALUATION-TRIADE-vague36.md")):
    monter(chemin, nom, RACINE, "text/plain")

print("=== (2) LE DOSSIER REPRISE — les cinq écrits ===")
for chemin, nom in ((REPO / "REPRISE_PROJET.md", "REPRISE_PROJET.md"),
                    (REPO / "WORKLOG-SYNTHESE.md", "WORKLOG-SYNTHESE.md"),
                    (REPO / "CHANTIERS-EN-COURS.md", "CHANTIERS-EN-COURS.md"),
                    (REPO / "OU-TROUVER-LES-LIVRABLES.md", "OU-TROUVER-LES-LIVRABLES.md"),
                    (REPO / "worklog.md", "worklog.md")):
    monter(chemin, nom, REPRISE, "text/plain")

print("=== (3) LE MIROIR TRIADE-sauvegarde-git — les écrits changés ===")
for nom in ("worklog.md", "REPRISE_PROJET.md", "OU-TROUVER-LES-LIVRABLES.md",
            "CHANTIERS-EN-COURS.md", "WORKLOG-SYNTHESE.md", "CIBLES.md",
            "EVALUATION-TRIADE-vague36.md", "EMPREINTES-PLANS-VAGUE36.txt"):
    monter(REPO / nom, nom, MIROIR, "text/plain")
for rel in ("docs/DECISIONS.md", "scripts/vague20/linter_v4.py"):
    p = REPO / rel
    monter(p, rel.replace("/", "_"), MIROIR, "text/plain")
print("[sync] LA SYNC DRIVE DE LA VAGUE 36 VÉCUE")
