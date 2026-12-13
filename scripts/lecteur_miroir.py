#!/usr/bin/env python3
"""LECTEUR DU MIROIR — le run RL CH-01 au Drive au jeton relais.
Lit le dossier miroir `sorties-rl-v1` : dernier pas du journal-rl.json,
les heures de modification des pièces (etat.pt, journal-couveuse.json,
mots-du-mal.jsonl). Aucun secret n'est imprimé."""
import json
import pathlib
import sys
import urllib.request

JETON = pathlib.Path("/home/z/my-project/tools/oauth_token_relais.json")
DOSSIER = "1FiRilfsvTi2kcHRIStRM7pHGYK7uWnSG"  # sorties-rl-v1 (le miroir)


def _jeton():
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


def _api(access, url):
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {access}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    access = _jeton()
    q = urllib.parse.quote(f"'{DOSSIER}' in parents and trashed = false")
    data = json.loads(_api(access,
        "https://www.googleapis.com/drive/v3/files?q=" + q
        + "&fields=files(id,name,mimeType,modifiedTime,size)&pageSize=50"))
    pieces = {f["name"]: f for f in data.get("files", [])}
    # le point vit au sous-dossier reprise-rl — sondé aussi
    for f in data.get("files", []):
        if f["name"] == "reprise-rl" and f.get("mimeType", "").endswith("folder"):
            q2 = urllib.parse.quote(f"'{f['id']}' in parents and trashed = false")
            sous = json.loads(_api(access,
                "https://www.googleapis.com/drive/v3/files?q=" + q2
                + "&fields=files(id,name,modifiedTime,size)&pageSize=50"))
            for g in sous.get("files", []):
                pieces.setdefault(g["name"], g)
    if "journal-rl.json" not in pieces:
        print("MIROIR:INTRouVABLE")
        return 1
    jr = _api(access,
              "https://www.googleapis.com/drive/v3/files/"
              + pieces["journal-rl.json"]["id"] + "?alt=media")
    try:
        pas = json.loads(jr)[-1]["pas"]
        n = len(json.loads(jr))
    except Exception:
        pas, n = "?", "?"
    etat = pieces.get("etat.pt", {}).get("modifiedTime", "?")
    couv = pieces.get("journal-couveuse.json", {}).get("modifiedTime", "?")
    jrl_mtime = pieces["journal-rl.json"]["modifiedTime"]
    print(f"PAS={pas} ENTRÉES={n}")
    print(f"MTIME_JOURNAL={jrl_mtime}")
    print(f"MTIME_ETAT={etat}")
    print(f"MTIME_COUVEUSE={couv}")
    return 0


if __name__ == "__main__":
    import urllib.parse
    sys.exit(main())
