#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SYNC DRIVE PAR LE RELAIS (l'Entrée 542) — le SA ne monte plus d'octets
(la règle 524) : le relais (le compte du maître) porte TOUTES les écritures.
Patron : sync_drive_535.py, en REST pur (aucune dépendance googleapiclient).

LA PHASE 542 : (1) LES QUATRE REGISTRES au coffre racine mis à jour en place
et recoupés sha256 par re-téléchargement ; (2) LE SET v0.39.0 SUPERSÉDÉ au
lot livrables_supersedes_20261206b (les douze pièces déplacées aux ARCHIVE) ;
(3) LE SET v0.40.0 CRÉÉ au /livrables (douze pièces) ; (4) LES TROIS KITS AU
MAÎTRE montés au /livrables (N=2 · gestes matériels · RL)."""
import hashlib
import json
import pathlib
import time
import urllib.request
import urllib.parse
import urllib.error

REPO = pathlib.Path("/home/z/my-project/depot")
RELAIS = json.loads(pathlib.Path("/home/z/my-project/work/tokens/oauth_token_relais.json").read_text())
RACINE = "105MmhMGsVEiDICOv8uM8CVjcBm6pcdYp"
LIVRABLES = "1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ"
ARCHIVE = "1uJ5yU7ma5dYQM1GuWzm9Fx1I1U3Ywepr"

# --- le jeton du relais (rafraîchi, jamais affiché)
r = urllib.request.Request(
    "https://oauth2.googleapis.com/token",
    data=urllib.parse.urlencode({
        "client_id": RELAIS["client_id"], "client_secret": RELAIS["client_secret"],
        "refresh_token": RELAIS["refresh_token"], "grant_type": "refresh_token"}).encode(),
    method="POST")
with urllib.request.urlopen(r, timeout=30) as resp:
    TOK = json.loads(resp.read())["access_token"]


def call(url, method="GET", data=None, ctype="application/json", timeout=300):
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
    """montée idempotente : mise à jour en place si la pièce vit, création
    sinon ; RECOUP sha256 par re-téléchargement (l'upload résusable aux
    gros fichiers)."""
    attendu = sha(pathlib.Path(chemin).read_bytes())
    existant = lister(dossier, nom).get(nom)
    if existant and int(existant.get("size", -1)) == pathlib.Path(chemin).stat().st_size:
        # la pièce vit déjà à la bonne taille — le recoup tranche
        if sha(telecharger(existant["id"])) == attendu:
            print(f"[VERT] {nom} — déjà au coffre, sha256 recoupé (id {existant['id'][:12]}…)")
            return existant["id"]
    geste = None
    if existant:
        # LA MISE À JOUR EN PLACE : l'upload média au fichier EXISTANT
        fid = existant["id"]
        code, rep = call(
            f"https://www.googleapis.com/upload/drive/v3/files/{fid}?uploadType=media",
            method="PATCH", data=pathlib.Path(chemin).read_bytes(), ctype=mime, timeout=1800)
        if code not in (200, 201, 204):
            print(f"[BLOQUÉ] {nom} — mise à jour HTTP {code} : {rep[:200]}")
            return None
        geste = "mis à jour en place"
    else:
        meta = json.dumps({"name": nom, "parents": [dossier]}).encode()
        boundary = "trisode42b"
        corps = (b"--" + boundary.encode() + b"\r\nContent-Type: application/json\r\n\r\n"
                 + meta + b"\r\n--" + boundary.encode() + b"\r\nContent-Type: " + mime.encode()
                 + b"\r\n\r\n" + pathlib.Path(chemin).read_bytes() + b"\r\n--"
                 + boundary.encode() + b"--")
        code, rep = call(
            "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
            method="POST", data=corps, ctype=f"multipart/related; boundary={boundary}",
            timeout=1800)
        if code not in (200, 201):
            print(f"[BLOQUÉ] {nom} — création HTTP {code} : {rep[:200]}")
            return None
        fid = json.loads(rep)["id"]
    # le recoup par re-téléchargement
    if sha(telecharger(fid)) == attendu:
        print(f"[VERT] {nom} — {geste or 'CRÉÉ'} (id {fid[:12]}…) "
              f"sha256 {attendu[:16]}… recoupé")
        return fid
    print(f"[ROUGE] {nom} — le re-téléchargement diverge")
    return None


# --- (1) LES QUATRE REGISTRES au coffre racine
print("=== (1) LES REGISTRES au coffre racine ===")
for chemin, nom in ((REPO / "worklog.md", "worklog.md"),
                    (REPO / "REPRISE_PROJET.md", "REPRISE_PROJET.md"),
                    (REPO / "OU-TROUVER-LES-LIVRABLES.md", "OU-TROUVER-LES-LIVRABLES.md"),
                    (REPO / "PREUVES-STATUTS.json", "PREUVES-STATUTS.json"),
                    (REPO / "EMPREINTES-PLANS-VAGUE35B.txt", "EMPREINTES-PLANS-VAGUE35B.txt")):
    monter(chemin, nom, RACINE, "text/plain")

# --- (2) LE SET v0.39.0 SUPERSÉDÉ au lot livrables_supersedes_20261206b
print("=== (2) LE SET v0.39.0 SUPERSÉDÉ ===")
SET_390 = ["TRIADE_manuscrit_noyau_v0.39.0.pdf", "TRIADE_annexes_v0.39.0.pdf",
           "Protocole_TRIADE_v0.15.19_Specification.pdf",
           "Livre_du_Coffre_TRIADE_CF1-CF3_v1.18.pdf",
           "TRIADE_preuves_et_calculs_v0.39.0.pdf", "TRIADE_presentation_v0390.pdf",
           "empreintes_livrables_v0.39.0.txt", "rapport_verification_v0.39.0.txt",
           "LISEZMOI-livrables-v0.39.0.txt", "TRIADE_soumission_v0.39.0.zip",
           "TRIADE_presentation_v0390.zip", "TRIADE_complet_v0.39.0.zip"]
lots = lister(ARCHIVE, "livrables_supersedes_20261206b")
lot = lots.get("livrables_supersedes_20261206b")
if not lot:
    meta = json.dumps({"name": "livrables_supersedes_20261206b", "parents": [ARCHIVE],
                       "mimeType": "application/vnd.google-apps.folder"}).encode()
    code, rep = call("https://www.googleapis.com/drive/v3/files", method="POST", data=meta)
    lot = json.loads(rep)
    print(f"[lot] livrables_supersedes_20261206b CRÉÉ aux ARCHIVE (id {lot['id'][:12]}…)")
else:
    print(f"[lot] livrables_supersedes_20261206b existant repris")
deplacées = 0
for nom in SET_390:
    ent = lister(LIVRABLES, nom).get(nom)
    if not ent:
        print(f"  [ABSENT] {nom} — déjà supersédé ?")
        continue
    code, _ = call(f"https://www.googleapis.com/drive/v3/files/{ent['id']}?addParents={lot['id']}"
                   f"&removeParents={LIVRABLES}", method="PATCH")
    if code in (200, 204) and nom in lister(lot["id"], nom):
        deplacées += 1
        print(f"  [VERT] {nom} — déplacé au lot")
    else:
        print(f"  [ROUGE] {nom} — le déplacement ne recoupe pas")
print(f"  {deplacées}/{len(SET_390)} pièces supersédées")

# --- (3) LE SET v0.40.0 au /livrables
print("=== (3) LE SET v0.40.0 au /livrables ===")
pieces = [
    (REPO / "pack-v400/1-manuscrit/TRIADE_manuscrit_noyau_v0.40.0.pdf",
     "TRIADE_manuscrit_noyau_v0.40.0.pdf", "application/pdf"),
    (REPO / "pack-v400/1-manuscrit/TRIADE_annexes_v0.40.0.pdf",
     "TRIADE_annexes_v0.40.0.pdf", "application/pdf"),
    (REPO / "pack-v400/2-specification/Protocole_TRIADE_v0.15.20_Specification.pdf",
     "Protocole_TRIADE_v0.15.20_Specification.pdf", "application/pdf"),
    (REPO / "pack-v400/3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.19.pdf",
     "Livre_du_Coffre_TRIADE_CF1-CF3_v1.19.pdf", "application/pdf"),
    (REPO / "pack-v400/4-preuves-calculs/TRIADE_preuves_et_calculs_v0.40.0.pdf",
     "TRIADE_preuves_et_calculs_v0.40.0.pdf", "application/pdf"),
    (REPO / "pack-v400/5-presentation/TRIADE_presentation_v0400.pdf",
     "TRIADE_presentation_v0400.pdf", "application/pdf"),
    (REPO / "pack-v400/empreintes_livrables_v0.40.0.txt",
     "empreintes_livrables_v0.40.0.txt", "text/plain"),
    (REPO / "pack-v400/rapport_verification_v0.40.0.txt",
     "rapport_verification_v0.40.0.txt", "text/plain"),
    (REPO / "LISEZMOI-livrables-v0.40.0.txt", "LISEZMOI-livrables-v0.40.0.txt", "text/plain"),
    (REPO / "depot-zenodo-v0400/TRIADE_soumission_v0.40.0.zip",
     "TRIADE_soumission_v0.40.0.zip", "application/zip"),
    (REPO / "depot-zenodo-v0400/TRIADE_presentation_v0400.zip",
     "TRIADE_presentation_v0400.zip", "application/zip"),
    (REPO / "depot-zenodo-v0400/TRIADE_complet_v0.40.0.zip",
     "TRIADE_complet_v0.40.0.zip", "application/zip"),
]
montées = sum(1 for c, n, m in pieces if monter(c, n, LIVRABLES, m))
print(f"  {montées}/{len(pieces)} pièces montées et recoupées")

# --- (4) LES TROIS KITS AU MAÎTRE
print("=== (4) LES TROIS KITS AU MAÎTRE ===")
kits = [
    (REPO / "atelier-w35p2n2/TRIADE_kit_replication_N2.zip",
     "TRIADE_kit_replication_N2.zip", "application/zip"),
    (REPO / "atelier-w35p2n2/CONSIGNE-REPLICATEUR-N2.md",
     "CONSIGNE-REPLICATEUR-N2.md", "text/markdown"),
    (REPO / "atelier-w35p5murs/TRIADE_kit_gestes_materiels_w35p5.zip",
     "TRIADE_kit_gestes_materiels_w35p5.zip", "application/zip"),
    (REPO / "atelier-w35p8rl/Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE.ipynb",
     "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE.ipynb", "application/x-ipynb+json"),
]
montés = sum(1 for c, n, m in kits if monter(c, n, LIVRABLES, m))
print(f"  {montés}/{len(kits)} kits montés et recoupés")
print("\n[SYNC 542] la chaîne du retour tenue : les registres, la supersession, "
      "le set v0.40.0, les trois kits au maître")
