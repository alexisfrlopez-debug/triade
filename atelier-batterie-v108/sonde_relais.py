# LA SONDE DU RELAIS — pourquoi la reprise mourut en HTTP 400 ?
# (teste SEULEMENT le rafraîchissement du jeton relais ; n'affiche JAMAIS le jeton)
import json, pathlib, urllib.parse, urllib.request, sys

RELAIS = pathlib.Path("/home/z/my-project/triade/oauth_token_relais.json")
d = json.loads(RELAIS.read_text())
print("[sonde] le relais lu :", len(json.dumps(d)), "octets de métadonnées ;"
      " champs :", sorted(d.keys()))
print("[sonde] token_uri :", d.get("token_uri", "?"))

data = urllib.parse.urlencode({
    "client_id": d["client_id"], "client_secret": d["client_secret"],
    "refresh_token": d["refresh_token"], "grant_type": "refresh_token"}).encode()
req = urllib.request.Request(d["token_uri"], data=data)
try:
    with urllib.request.urlopen(req, timeout=30) as r:
        corps = json.loads(r.read().decode())
        print("[sonde] RAFRAÎCHI VERT — portée (scopes) :",
              corps.get("scope", "?")[:120])
        print("[sonde] le jeton vit, expire dans", corps.get("expires_in"), "s")
except urllib.error.HTTPError as e:
    corps = e.read().decode(errors="replace")[:400]
    print(f"[sonde] ROUGE — HTTP {e.code} ; le corps : {corps}")
except Exception as e:
    print(f"[sonde] ROUGE — {e.__class__.__name__} : {str(e)[:200]}")

# le bac aussi porte une copie du relais — la même ?
BAC = pathlib.Path("/home/z/my-project/passation/triade-bac/triade/oauth_token_relais.json")
if BAC.exists():
    b = json.loads(BAC.read_text())
    print("[sonde] le relais du bac : identique =",
          b.get("refresh_token") == d.get("refresh_token"))
