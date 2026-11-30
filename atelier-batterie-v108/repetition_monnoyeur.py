# LA Répétition Générale du Monnoyeur (au bac, avant le bord) :
# 1. le monnoyeur ouvre au 127.0.0.1:8940 avec la clef SA du bac ;
# 2. UN CONSOMMATEUR BYTE-BYTE (la cellule 2 TELLE QUELLE) POSTE le relais
#    renouvelé à son token_uri ;
# 3. le jeton rendu lit la PIÈCE au coffre ;
# 4. la santé rend 200. LE ROUGE ARRÊTE (fail-closed).
import json
import pathlib
import subprocess
import time
import urllib.parse
import urllib.request

MONN = pathlib.Path("/home/z/my-project/scripts/monnoyeur.py")
RELAIS = pathlib.Path("/home/z/my-project/scripts/relais-monnoyeur.json")
PORT = 8940

p = subprocess.Popen(
    ["python3", "-X", "utf8", str(MONN)],
    env={"MONNOYEUR_CLEF": "/home/z/my-project/triade/gcp-service-account.json",
         "MONNOYEUR_PORT": str(PORT), "PATH": "/home/z/.venv/bin:/usr/local/bin:/usr/bin:/bin"},
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
try:
    # 1 · la santé
    for _ in range(20):
        time.sleep(0.5)
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=5) as r:
                assert r.status == 200
                print(f"[RG] santé : {r.status} {r.read().decode()}")
                break
        except Exception:
            pass
    else:
        raise SystemExit("[RG] ROUGE — le monnoyeur n'a pas ouvert")
    ligne = p.stdout.readline() if p.poll() is None else ""
    print(f"[RG] le monnoyeur dit : {ligne.strip()!r}")

    # 2 · LE CONSOMMATEUR BYTE-BYTE (le protocole exact de la cellule 2 / 10 / reprise)
    relais = json.loads(RELAIS.read_text())
    for champ in ("client_id", "client_secret", "refresh_token", "token_uri"):
        assert champ in relais, f"champ absent : {champ}"
    data = urllib.parse.urlencode({
        "client_id": relais["client_id"], "client_secret": relais["client_secret"],
        "refresh_token": relais["refresh_token"], "grant_type": "refresh_token"}).encode()
    req = urllib.request.Request(relais["token_uri"].replace(":8931", f":{PORT}"), data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        tok = json.loads(r.read().decode())["access_token"]
    print(f"[RG] le jeton frappé : {len(tok)} caractères (jamais affiché)")

    # 3 · le jeton lit LA PIÈCE au coffre (la pièce v107 — l'ID de la reprise)
    r = urllib.request.Request(
        "https://www.googleapis.com/drive/v3/files/"
        "1NetOAbjpYmfTerFc51fwzSxsFrrxekgm?fields=id,name,size",
        headers={"Authorization": "Bearer " + tok})
    with urllib.request.urlopen(r, timeout=30) as rep:
        corps = json.loads(rep.read().decode())
    print(f"[RG] la pièce lue du coffre AU JETON DU MONNOYEUR : "
          f"{corps['name']} ({corps['size']} o)")

    # 4 · un second frappé (le cache) + la reprise du jeton par un autre corps de forme
    req2 = urllib.request.Request(relais["token_uri"].replace(":8931", f":{PORT}"),
                                  data=b"grant_type=refresh_token&refresh_token=autre-forme")
    with urllib.request.urlopen(req2, timeout=30) as r:
        tok2 = json.loads(r.read().decode())["access_token"]
    print(f"[RG] le second frappé : {'le même (cache)' if tok2 == tok else 'un neuf (frappé)'} "
          f"— {len(tok2)} caractères")
    print("[RG] LA Répétition Générale : VERTE — le monnoyeur parle le protocole, "
          "le coffre s'ouvre au jeton du compte de service")
finally:
    p.terminate()
    try:
        p.wait(timeout=10)
    except subprocess.TimeoutExpired:
        p.kill()
