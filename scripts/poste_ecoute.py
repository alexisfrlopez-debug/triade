#!/usr/bin/env python3
"""poste_ecoute.py — LE POSTE D'ÉCOUTE DU RUN v14 (S02) : la santé du run lue
au miroir Drive (sorties-rl-v1 au compte du jeton relais — le notebook pousse
journal-rl.json et reprise-rl/etat.pt à CHAQUE PAS, asynchrones). L'heure de
modification qui avance = le run VIT. Aucun jeton affiché.

Usage :
  poste_ecoute.py            # l'état du miroir (fichiers + heures + le pas lu)
  poste_ecoute.py --veille   # trois lectures espacées de 120 s (l'avance nommée)
"""
import json
import sys
import time

RELAILOCALES = "/home/z/my-project/upload/oauth_token_relais.json"
DOSSIER_NOM = "sorties-rl-v1"
SCOPES = ["https://www.googleapis.com/auth/drive"]
PROJET = "physichong"  # le projet de quota (le notebook même)


def creds_relais():
    import requests
    from google.oauth2.credentials import Credentials
    with open(RELAILOCALES) as f:
        relais = json.load(f)
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": relais["client_id"],
        "client_secret": relais["client_secret"],
        "refresh_token": relais["refresh_token"],
        "grant_type": "refresh_token",
    }, timeout=30)
    r.raise_for_status()
    tok = r.json()
    return Credentials(token=tok["access_token"], scopes=SCOPES)


def drive_relais():
    from googleapiclient.discovery import build
    from google.api_core.client_options import ClientOptions
    co = ClientOptions(quota_project_id=PROJET) if PROJET else None
    return build("drive", "v3", credentials=creds_relais(),
                 cache_discovery=False, client_options=co)


def lire_miroire():
    d = drive_relais()
    # le dossier résolu PAR NOM à la racine (la voie du notebook même)
    resp = d.files().list(
        q=f"name = '{DOSSIER_NOM}' and mimeType = "
          "'application/vnd.google-apps.folder' and trashed = false",
        fields="files(id, name, parents)").execute()
    cands = [f for f in resp.get("files", [])
             if "root" in f.get("parents", []) or not f.get("parents")]
    if not cands:
        cands = resp.get("files", [])
    if not cands:
        print(f"[écoute] le dossier « {DOSSIER_NOM} » ABSENT du Drive du jeton "
              "relais — le miroir ne vit pas (ou pas encore poussé)")
        return None
    fid = cands[0]["id"]
    lignes = {}
    resp = d.files().list(
        q=f"'{fid}' in parents and trashed = false",
        fields="files(id, name, mimeType, size, modifiedTime)").execute()
    racine = []
    for f in resp.get("files", []):
        if f["mimeType"] == "application/vnd.google-apps.folder":
            continue
        racine.append(f)
        lignes[f["name"]] = f
    # le sous-dossier reprise-rl (les points)
    sous = [f for f in resp.get("files", [])
            if f["mimeType"] == "application/vnd.google-apps.folder"]
    for s in sous:
        r2 = d.files().list(
            q=f"'{s['id']}' in parents and trashed = false",
            fields="files(id, name, size, modifiedTime)").execute()
        for f in r2.get("files", []):
            lignes[f"{s['name']}/{f['name']}"] = f
    return fid, racine, lignes


def rapport():
    print("=" * 66)
    print(f"[écoute] {time.strftime('%Y-%m-%d %H:%M:%S')} "
          f"(Europe/Paris = UTC+1)")
    res = lire_miroire()
    if not res:
        return None
    fid, racine, lignes = res
    print(f"[écoute] le miroir « {DOSSIER_NOM} » vit au Drive du jeton relais "
          f"(id {fid}) — {len(lignes)} pièce(s) :")
    maintenant = time.time()
    for nom in sorted(lignes):
        f = lignes[nom]
        mt = f.get("modifiedTime", "")
        age = "?"
        if mt:
            try:
                import datetime
                dt = datetime.datetime.fromisoformat(
                    mt.replace("Z", "+00:00"))
                age = f"{(maintenant - dt.timestamp()) / 60:.1f} min"
            except ValueError:
                pass
        print(f"  {nom:42s} {f.get('size', '?'):>12s} o  "
              f"modifié {mt}  (il y a {age})")
    # LE PAS LU AU JOURNAL (si présent en racine : la pièce suit chaque pas)
    jid = None
    for f in racine:
        if f["name"] == "journal-rl.json":
            jid = f["id"]
    if jid:
        try:
            d = drive_relais()
            import io
            from googleapiclient.http import MediaIoBaseDownload
            out = io.BytesIO()
            dl = MediaIoBaseDownload(out, d.files().get_media(fileId=jid))
            done = False
            while not done:
                st, done = dl.next_chunk()
            journal = json.loads(out.getvalue())
            vrais = [e for e in journal if "quarantaine" not in e]
            if vrais:
                dernier = vrais[-1]
                print(f"[écoute] LE PAS DERNIER vécu : {dernier['pas']}/240 "
                      f"· r-moy {dernier['r_moy']} · "
                      f"{dernier['t']} s (cumul {dernier['t_cumule']} s) · "
                      f"paire {dernier.get('paire_lign', '?')} "
                      f"{dernier.get('p_toks', '?')}+"
                      f"{dernier.get('g_ch_toks', '?')}/"
                      f"{dernier.get('g_rj_toks', '?')} tok")
        except Exception as e:
            print(f"[écoute] le journal illisible ({e})")
    return lignes


def main():
    if "--veille" in sys.argv:
        for tour in range(3):
            lignes = rapport()
            if lignes and tour < 2:
                print(f"[veille] repos 120 s — tour {tour + 2}/3…")
                time.sleep(120)
    else:
        rapport()


if __name__ == "__main__":
    main()
