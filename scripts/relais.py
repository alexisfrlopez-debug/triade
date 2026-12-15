#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — La VOIE RELAIS : écritures Drive que le compte de service ne peut pas.

Le compte de service (.gdrive/*sa*.json) relit et met à jour les pièces
existantes, mais il NE CRÉE NI NE SUPPRIME (403 vécu le 10/12/2026, le piège
nommé par S03-Alpha) : la création de consignes, de boîtes et les déplacements
vers TRAITEES/ passent par le JETON RELAIS — l'échange refresh_token →
access_token du fichier .gdrive/oauth_token_relais.json (copie du coffre
Reprise/Tokens/, jamais diffuser, jamais committer).

Le présent module fut perdu au recyclage du bac du 10/12 au soir (il vivait
au bac, jamais committé) : RECRÉÉ par S04-Gamma à la reprise, puis committé
au dépôt pour que la voie survive aux recyclages — l'automatisation, le
précédent vert (protocole § 4, la règle du maître 09/12).

SÉCURITÉ : aucun jeton n'est jamais affiché ni journalisé ; .gdrive/ est
ignoré par git (décision D12).

Usage (module)   : import relais ; relais.obtenir_token()
Usage (CLI)      : python3 scripts/relais.py eprouver
                   python3 scripts/relais.py creer <fichier> <dossier_id> [nom]
                   python3 scripts/relais.py corbeille <file_id>
                   python3 scripts/relais.py deplacer <boîte_id> <traitees_id> <nom-du-fichier>
                   python3 scripts/relais.py lister <dossier_id>
"""
import json
import os
import pathlib
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

REPO = pathlib.Path(__file__).resolve().parents[1]
GDRIVE = REPO / ".gdrive"
RELAIS = GDRIVE / "oauth_token_relais.json"
CACHE = GDRIVE / "relais_access_cache.json"
API = "https://www.googleapis.com/drive/v3"
UPLOAD = "https://www.googleapis.com/upload/drive/v3"


def _log(*a):
    print(*a, file=sys.stderr)


def obtenir_token():
    """access_token du relais (cache 55 min, sinon échange refresh -> access)."""
    now = time.time()
    if CACHE.exists():
        try:
            c = json.loads(CACHE.read_text())
            if c.get("expire_a", 0) - now > 120:
                return c["access_token"]
        except Exception:
            pass
    creds = json.loads(RELAIS.read_text())
    data = urllib.parse.urlencode({
        "client_id": creds["client_id"],
        "client_secret": creds["client_secret"],
        "refresh_token": creds["refresh_token"],
        "grant_type": "refresh_token",
    }).encode()
    req = urllib.request.Request(creds["token_uri"], data=data)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            rep = json.loads(r.read())
    except urllib.error.HTTPError as e:
        detail = e.read()[:200]
        raise RuntimeError(f"échange relais ROUGE (HTTP {e.code}) : {detail!r}")
    at = rep["access_token"]
    GDRIVE.mkdir(exist_ok=True)
    CACHE.write_text(json.dumps(
        {"access_token": at, "expire_a": now + rep.get("expires_in", 3600) - 300}))
    os.chmod(CACHE, 0o600)
    return at


def _auth():
    return {"Authorization": f"Bearer {obtenir_token()}"}


def _get(url, params=None):
    if params:
        url += "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=_auth())
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def lister(dossier_id):
    """Liste un dossier -> {nom: {id, mimeType, md5Checksum}} (comme drive_sync)."""
    rep = _get(f"{API}/files/", {
        "q": f"'{dossier_id}' in parents and trashed = false",
        "fields": "files(id,name,mimeType,md5Checksum)", "pageSize": 200})
    return {f["name"]: f for f in rep.get("files", [])}


def creer(chemin, dossier_id, nom=None):
    """Crée un NOUVEAU fichier dans dossier_id (multipart, < 5 Mio)."""
    nom = nom or os.path.basename(chemin)
    meta = {"name": nom, "parents": [dossier_id]}
    delim = "xxTRIADExx"
    corps = (f"--{delim}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n"
             f"{json.dumps(meta)}\r\n--{delim}\r\nContent-Type: application/octet-stream\r\n\r\n"
             ).encode() + pathlib.Path(chemin).read_bytes() + f"\r\n--{delim}--\r\n".encode()
    req = urllib.request.Request(
        f"{UPLOAD}/files?uploadType=multipart", data=corps, method="POST",
        headers={**_auth(), "Content-Type": f"multipart/related; boundary={delim}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        rep = json.loads(r.read())
    return rep["id"]


def maj(file_id, chemin):
    """Met à jour EN PLACE le contenu d'une pièce (PATCH média, < 5 Mio).

    La voie des registres du coffre (tableau, worklog, REPRISE_PROJET…) :
    la pièce garde son id, son historique Drive vit. Relecture À NEUF avant
    le geste (protocole § 4 — jamais la copie d'antan).
    """
    req = urllib.request.Request(
        f"{UPLOAD}/files/{file_id}?uploadType=media", method="PATCH",
        data=pathlib.Path(chemin).read_bytes(),
        headers={**_auth(), "Content-Type": "text/plain; charset=UTF-8"})
    with urllib.request.urlopen(req, timeout=300) as r:
        rep = json.loads(r.read())
    return rep.get("id", file_id)


def corbeille(file_id):
    """Met une pièce à la corbeille (le déplacement consigne -> TRAITEES)."""
    req = urllib.request.Request(
        f"{API}/files/{file_id}", method="PATCH",
        data=json.dumps({"trashed": True}).encode(),
        headers={**_auth(), "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        json.loads(r.read())
    return True


def deplacer_vers(boite_id, cible_id, nom):
    """Déplace une pièce : copie créée à cible_id, l'original mis à la corbeille.

    Retourne (nouvel_id, ancien_id) ; lève si la pièce n'existe pas à boite_id.
    """
    pieces = lister(boite_id)
    if nom not in pieces:
        raise RuntimeError(f"la pièce '{nom}' ne vit pas à la boîte {boite_id}")
    ancien = pieces[nom]
    # la pièce vit-elle déjà à la cible ? (idempotence)
    cibles = lister(cible_id)
    if nom in cibles:
        _log(f"  déjà présente à la cible : {nom} ({cibles[nom]['id']})")
        corbeille(ancien["id"])
        return cibles[nom]["id"], ancien["id"]
    # télécharger la pièce au bac puis la recréer à la cible (voie sûre multipart)
    st = _telecharger(ancien["id"])
    chemin_tmp = GDRIVE / f"_tmp_deplacement_{nom}"
    chemin_tmp.write_bytes(st)
    nouveau = creer(chemin_tmp, cible_id, nom)
    chemin_tmp.unlink(missing_ok=True)
    corbeille(ancien["id"])
    return nouveau, ancien["id"]


def _telecharger(file_id):
    req = urllib.request.Request(
        f"{API}/files/{file_id}?alt=media", headers=_auth())
    with urllib.request.urlopen(req, timeout=300) as r:
        return r.read()


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    cmd = sys.argv[1]
    if cmd == "eprouver":
        t = obtenir_token()
        print(f"échange relais VERT — access_token {len(t)} caractères")
    elif cmd == "creer":
        fid = creer(sys.argv[2], sys.argv[3],
                    sys.argv[4] if len(sys.argv) > 4 else None)
        print(f"OK créé : {fid}")
    elif cmd == "maj":
        maj(sys.argv[2], sys.argv[3])
        print(f"OK mise à jour : {sys.argv[3]} -> {sys.argv[2]}")
    elif cmd == "corbeille":
        corbeille(sys.argv[2])
        print(f"OK corbeille : {sys.argv[2]}")
    elif cmd == "deplacer":
        nouveau, ancien = deplacer_vers(sys.argv[2], sys.argv[3], sys.argv[4])
        print(f"OK déplacée : {sys.argv[4]} {ancien} -> {nouveau}")
    elif cmd == "lister":
        for nom, f in sorted(lister(sys.argv[2]).items()):
            print(f"{nom}\t{f['id']}\t{f.get('md5Checksum', '-')}")
    else:
        print(__doc__)
        sys.exit(1)


if __name__ == "__main__":
    main()
