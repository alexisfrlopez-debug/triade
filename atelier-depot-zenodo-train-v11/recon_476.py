#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA RECONNAISSANCE DE L'ENTRÉE 476 : le /Tokens du coffre (le jeton
HuggingFace du compte aleksickx), l'état du repo v1, la voix Zenodo au jeton neuf.
AUCUN jeton n'est imprimé — seulement les métadonnées (md5, whoami, ids)."""
import hashlib
import json
import pathlib
import urllib.request

from google.oauth2 import service_account
import google.auth.transport.requests

CLEF_SA = "/home/z/my-project/upload/physichong-4b3b7222b48c.json"
DOSSIER_TOKENS = "1EMxwHKkkfKROjFsHhu4vpKZpgqW-rgZL"


def jeton_sa():
    cred = service_account.Credentials.from_service_account_file(
        CLEF_SA, scopes=["https://www.googleapis.com/auth/drive"])
    cred.refresh(google.auth.transport.requests.Request())
    return cred.token


def main():
    tok = jeton_sa()
    print("[recon] le jeton du compte de service frappé")

    # 1 · le /Tokens du coffre
    import urllib.parse
    q = urllib.parse.quote(f"'{DOSSIER_TOKENS}' in parents and trashed=false")
    req = urllib.request.Request(
        "https://www.googleapis.com/drive/v3/files?fields="
        "nextPageToken,files(id,name,size,md5Checksum,modifiedTime)"
        f"&pageSize=50&q={q}",
        headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rep = json.loads(r.read().decode())
    print(f"[recon] /Tokens : {len(rep.get('files', []))} pièces")
    hf_id = None
    for f in rep.get("files", []):
        print(f"  - {f['name']} ({f.get('size', '?')} o, md5 {f.get('md5Checksum', '—')[:8]}…, id {f['id']})")
        if f["name"].lower().startswith("hugginface") or f["name"].lower().startswith("hugging"):
            hf_id = f["id"]
    if not hf_id:
        raise SystemExit("PIÈCE-ABSENTE : Hugginface.txt au /Tokens")

    # 2 · tirer le jeton HF (jamais imprimé)
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{hf_id}?alt=media",
        headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        octets = r.read()
    pathlib.Path("/home/z/my-project/work/hf_token.txt").write_bytes(octets)
    md5 = hashlib.md5(octets).hexdigest()
    print(f"[recon] Hugginface.txt tiré ({len(octets)} o, md5 {md5[:8]}…) — déposé à work/hf_token.txt (jamais imprimé)")

    # 3 · whoami HuggingFace
    hf = octets.decode().strip()
    req = urllib.request.Request("https://huggingface.co/api/whoami-v2",
                                 headers={"Authorization": f"Bearer {hf}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            who = json.loads(r.read().decode())
        print(f"[recon] whoami HF VERT — le compte {who.get('name')} "
              f"(type {who.get('type')})")
        for auth in who.get("auth", {}).get("accessToken", {}).get("role", []):
            pass
        role = who.get("auth", {}).get("accessToken", {}).get("role")
        print(f"[recon] le rôle du jeton : {role}")
    except Exception as e:
        print(f"[recon] whoami HF ROUGE : {e}")

    # 4 · l'état du repo v1
    req = urllib.request.Request(
        "https://huggingface.co/api/repos/al%20...")  # jamais — la bonne voie ci-dessous
    # la voie canonique : /api/models/{repo}
    req = urllib.request.Request(
        "https://huggingface.co/api/models/aleksickx/"
        "Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-v1")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            m = json.loads(r.read().decode())
        print(f"[recon] le repo v1 : {m.get('id')} — privé={m.get('private')} · "
              f"pièces={len(m.get('siblings', []))} · tags={m.get('tags', [])[:6]}")
    except Exception as e:
        print(f"[recon] le repo v1 ROUGE : {e}")

    # 5 · la voix Zenodo au jeton neuf (le record TRIADE-TRAIN 24495492)
    zen = pathlib.Path("/home/z/my-project/upload/zenodo.txt").read_text().strip()
    req = urllib.request.Request(
        "https://zenodo.org/api/deposit/depositions/24495492",
        headers={"Authorization": f"Bearer {zen}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            dep = json.loads(r.read().decode())
        print(f"[recon] ZENODO VERT — le record 24495492 lu : "
              f"{dep.get('metadata', {}).get('title', '')[:60]}… · état {dep.get('state')}")
        for f in dep.get("files", []):
            print(f"  - {f.get('filename')} ({f.get('filesize', '?')} o, checksum {str(f.get('checksum'))[:16]}…)")
    except Exception as e:
        print(f"[recon] ZENODO ROUGE : {e}")


if __name__ == "__main__":
    main()
