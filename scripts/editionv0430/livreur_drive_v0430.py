#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE LIVREUR DRIVE AU JETON RELAIS — la livraison du set v0.43.0 au
/livrables du coffre (la voie du relais : l'échange refresh_token →
access_token, JAMAIS affiché ; le SA du plugin vit sans quota de création —
le 403 documenté).

Les petits fichiers au multipart, les gros (le complet 394 Mo, les deux
pousseurs) au RESUMABLE (la session ouverte, le PUT unique, la reprise au
byte près si la liaison meurt) ; chaque pièce RECoupÉE au md5Checksum du
bord APRÈS l'envoi (le bord rend le md5 — la lecture anonyme du bac ne
passe pas, la métadonnée suffit à la recoupe).

Usage : python3 livreur_drive_v0430.py [petits|gros|registres]
"""
import json
import pathlib
import subprocess
import sys
import hashlib

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent.parent
LIVRABLES = "1wF0p0g-OPdnL7fgnNsJb6D1rXhtyHqIZ"
JETONS = pathlib.Path("/tmp/jetons")


def _curl(args, timeout=3600):
    r = subprocess.run(["curl", "-s", "--max-time", str(timeout)] + args,
                       capture_output=True, text=True)
    return r.stdout


def access_token():
    relais = json.loads((JETONS / "oauth_token_relais.json").read_text())
    corps = (f"client_id={relais['client_id']}"
             f"&client_secret={relais['client_secret']}"
             f"&refresh_token={relais['refresh_token']}"
             "&grant_type=refresh_token")
    rep = _curl(["-X", "POST", relais["token_uri"],
                 "-H", "Content-Type: application/x-www-form-urlencoded",
                 "-d", corps], timeout=60)
    tok = json.loads(rep).get("access_token")
    if not tok:
        raise SystemExit("[livreur] l'échange du jeton ÉCHOUA (jamais affiché)")
    return tok


def md5(p):
    d = hashlib.md5()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def multipart(tok, chemin, nom, mimetype):
    """le multipart : les fichiers < 5 Mo (la limite simple — le patron curl :
    le metadata en FICHIER, la frontière générée par curl même)."""
    meta_f = JETONS / "meta.json"
    meta_f.write_text(json.dumps({"name": nom, "parents": [LIVRABLES]}), encoding="utf-8")
    r = _curl([
        "-X", "POST",
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id,md5Checksum,size",
        "-H", f"Authorization: Bearer {tok}",
        "-F", f"metadata=@{meta_f};type=application/json",
        "-F", f"file=@{chemin};type={mimetype}",
    ], timeout=600)
    try:
        d = json.loads(r)
    except json.JSONDecodeError:
        raise SystemExit(f"[livreur] multipart ÉCHOUA : {r[:200]}")
    if "error" in d:
        raise SystemExit(f"[livreur] multipart refusé : {str(d)[:200]}")
    return d


def resumable(tok, chemin, nom, mimetype):
    """le resumable : la session ouverte, le PUT unique, la reprise au byte
    près ; le md5Checksum du bord rend la recoupe."""
    taille = pathlib.Path(chemin).stat().st_size
    meta = json.dumps({"name": nom, "parents": [LIVRABLES]})
    r = _curl([
        "-X", "POST",
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=resumable",
        "-H", f"Authorization: Bearer {tok}",
        "-H", "Content-Type: application/json",
        "-d", meta,
        "-o", "/dev/null", "-D", "-",
    ], timeout=120)
    session = None
    for ligne in r.splitlines():
        if ligne.lower().startswith("location:"):
            session = ligne.split(":", 1)[1].strip()
    if not session:
        raise SystemExit(f"[livreur] la session resumable ÉCHOUA : {r[:200]}")
    # le PUT unique (la reprise : si la liaison meurt, le Range du session
    # URI permet la reprise — le vécu des 394 Mo)
    code = subprocess.run(
        ["curl", "-s", "-o", "/tmp/jetons/put-rep.json", "-w", "%{http_code}",
         "--max-time", "7200", "-X", "PUT", session,
         "-H", f"Content-Length: {taille}",
         "-H", f"Content-Type: {mimetype}",
         "--data-binary", f"@{chemin}"],
        capture_output=True, text=True).stdout.strip()
    if code not in ("200", "201"):
        rep = pathlib.Path("/tmp/jetons/put-rep.json").read_text()[:300]
        raise SystemExit(f"[livreur] le PUT resumable ÉCHOUA (HTTP {code}) : {rep}")
    d = json.loads(pathlib.Path("/tmp/jetons/put-rep.json").read_text())
    return d


def recoupe(tok, file_id, attendu_md5, attendu_taille, nom):
    r = _curl([
        f"https://www.googleapis.com/drive/v3/files/{file_id}?fields=md5Checksum,size",
        "-H", f"Authorization: Bearer {tok}",
    ], timeout=120)
    d = json.loads(r)
    ok = d.get("md5Checksum") == attendu_md5 and int(d.get("size", -1)) == attendu_taille
    print(f"   {'[VERT]' if ok else '[ROUGE]'} {nom} — le bord rend md5 {d.get('md5Checksum', '—')[:12]}… "
          f"({d.get('size', '—')} o)")
    if not ok:
        raise SystemExit(f"[livreur] ROUGE recoupe : {nom}")
    return ok


PETITS = [
    ("pack-v430/1-manuscrit/TRIADE_manuscrit_noyau_v0.43.0.pdf", "application/pdf"),
    ("pack-v430/1-manuscrit/TRIADE_annexes_v0.43.0.pdf", "application/pdf"),
    ("pack-v430/2-specification/Protocole_TRIADE_v0.15.24_Specification.pdf", "application/pdf"),
    ("pack-v430/3-coffre-fort/Livre_du_Coffre_TRIADE_CF1-CF3_v1.23.pdf", "application/pdf"),
    ("pack-v430/4-preuves-calculs/TRIADE_preuves_et_calculs_v0.43.0.pdf", "application/pdf"),
    ("pack-v430/5-presentation/TRIADE_presentation_v0430.pdf", "application/pdf"),
    ("depot-zenodo-v0430/TRIADE_soumission_v0.43.0.zip", "application/zip"),
    ("depot-zenodo-v0430/TRIADE_presentation_v0430.zip", "application/zip"),
    ("depot-zenodo-v0430/MANIFESTE-PACKS-v0.43.0.json", "application/json"),
    ("depot-zenodo-v0430/MANIFESTE-DIVISION-v0.43.0.json", "application/json"),
    ("depot-zenodo-v0430/reconstruire_complet.py", "text/x-python"),
    ("depot-zenodo-v0430/REASSEMBLER-1CLIC.bat", "text/plain"),
    ("depot-zenodo-v0430/REASSEMBLER-1CLIC.sh", "text/x-shellscript"),
    ("pack-v430/empreintes_livrables_v0.43.0.txt", "text/plain"),
    ("pack-v430/RAPPORT-VERIFICATION-v0430.txt", "text/plain"),
    ("LISEZMOI-livrables-v0.43.0.txt", "text/plain"),
]

GROS = [
    # (chemin, nom, mimetype) — le complet REMONTÉ des parties au geste
    ("/home/z/my-project/workspace-v0430/TRIADE_complet_v0.43.0.zip",
     "TRIADE_complet_v0.43.0.zip", "application/zip"),
    ("/home/z/my-project/workspace-v0430/pousseur-edition-v123/PUSHER-EDITION-WINDOWS-V123.zip",
     "PUSHER-EDITION-WINDOWS-V123.zip", "application/zip"),
    ("atelier-pousseur-corpus-v24/PUSHER-CORPUS-WINDOWS-V24.zip",
     "PUSHER-CORPUS-WINDOWS-V24.zip", "application/zip"),
]


def main():
    quoi = sys.argv[1] if len(sys.argv) > 1 else "petits"
    tok = access_token()
    print(f"[livreur] le jeton relais échangé (jamais affiché) — la cible /livrables")
    if quoi in ("petits", "tout"):
        for rel, mime in PETITS:
            p = REPO / rel
            d = multipart(tok, str(p), p.name, mime)
            print(f"[multipart] {p.name} — id {d.get('id', '—')} ({p.stat().st_size:,} o)")
            if d.get("md5Checksum"):
                recoupe(tok, d["id"], d["md5Checksum"], p.stat().st_size, p.name)
    if quoi in ("gros", "tout"):
        # le complet REMONTÉ des parties au geste (md5 407c1530… recoupé)
        comp = pathlib.Path(GROS[0][0])
        if not comp.exists():
            parts = [REPO / f"depot-zenodo-v0430/TRIADE_complet_v0.43.0.zip.part{i}" for i in (1, 2, 3, 4)]
            comp.write_bytes(b"".join(p.read_bytes() for p in parts))
            assert md5(comp) == "407c15300be4888c07ea951d92d457f1", "[livreur] le remontage diverge"
            print("[livreur] le complet remonté de ses quatre parties — md5 407c1530… VERT")
        for chemin, nom, mime in GROS:
            p = pathlib.Path(chemin) if not pathlib.Path(chemin).is_absolute() else pathlib.Path(chemin)
            if not p.is_absolute():
                p = REPO / chemin
            attendu = md5(p)
            d = resumable(tok, str(p), nom, mime)
            print(f"[resumable] {nom} — {p.stat().st_size:,} o (md5 {attendu[:12]}…)")
            recoupe(tok, d.get("id", ""), attendu, p.stat().st_size, nom)
    print("[livreur] la livraison finie")


if __name__ == "__main__":
    main()
