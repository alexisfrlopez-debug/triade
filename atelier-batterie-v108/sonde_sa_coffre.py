# LA SONDE DU COMPTE DE SERVICE — le coffre s'ouvre-t-il au z-ai-811 ?
# (ne montre JAMAIS le jeton ni la clé ; seulement les codes de réponse)
import json, pathlib, urllib.request
from google.oauth2 import service_account
import google.auth.transport.requests

SA = "/home/z/my-project/triade/gcp-service-account.json"
ids_pieces = {
    "PIÈCE-LORA (adapter-rlvr-v1-lora.gguf)": "1NetOAbjpYmfTerFc51fwzSxsFrrxekgm",
    "ZIP-RUN (le run clos)": "13VAeTF2IrtYJiwN21aoB3LcD2we_oD-d",
    "MAN-PETITES": "1-rR55Bs6HtOROwE8OuR0IK8HvUfFfzJv",
}
cred = service_account.Credentials.from_service_account_file(
    SA, scopes=["https://www.googleapis.com/auth/drive"])
req = google.auth.transport.requests.Request()
cred.refresh(req)
print("[sa] le jeton du compte de service frappé — portée drive (jamais affichée)")

for nom, fid in ids_pieces.items():
    r = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{fid}?fields=id,name,size",
        headers={"Authorization": "Bearer " + cred.token})
    try:
        with urllib.request.urlopen(r, timeout=30) as rep:
            corps = json.loads(rep.read().decode())
            print(f"[sa] VERT — {nom} : {corps.get('name')} ({corps.get('size')} o)")
    except urllib.error.HTTPError as e:
        print(f"[sa] ROUGE {e.code} — {nom} : {e.read().decode(errors='replace')[:160]}")
    except Exception as e:
        print(f"[sa] ROUGE — {nom} : {e.__class__.__name__} {str(e)[:120]}")
