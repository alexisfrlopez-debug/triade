# LE MONNOYEUR — le point local qui frappe le jeton (v2 — LE COMPTE AU RELAIS)
# (l'Entrée 473 : le jeton Google du relais d'antan expira au matin du 30/11 —
# invalid_grant, la reprise mourut en HTTP 400 ; la réponse : les cellules
# demeurent BYTE-BYTE — elles lisent le même oauth_token_relais.json et
# POSTENT à son token_uri ; le token_uri pointe désormais ICI, au port 8931,
# et le monnoyeur répond au protocole du jeton OAuth. LE COMPTE qui frappe
# vit AU RELAIS même — le champ « compte » :
#   "maitre-adc"  → LE COMPTE COLAB DU MAÎTRE (authenticate_user posa l'ADC
#                   au bord — la lecture ET l'écriture au /test vivent, le
#                   quota du maître porte les pièces) ;
#   "service"     → LE COMPTE DE SERVICE z-ai-811@physichong (la clef au
#                   bord — la lecture vit ; l'écriture au My Drive ROUGE,
#                   storageQuotaExceeded, nommé au repli).
# Les champs client_id / client_secret / refresh_token sont lus par les
# cellules pour la forme, jamais envoyés au-delà : le monnoyeur les IGNORE.)
import http.server
import json
import os
import pathlib
import threading
import time

PORTEE = "https://www.googleapis.com/auth/drive"
PORT = int(os.environ.get("MONNOYEUR_PORT", "8931"))
RELAIS = pathlib.Path(os.environ.get("MONNOYEUR_RELAIS", "/content/oauth_token_relais.json"))

_relais = json.loads(RELAIS.read_text() if RELAIS.exists() else "{}")
MODE = _relais.get("compte", "service")

if MODE == "maitre-adc":
    import google.auth
    _cred, _projet = google.auth.default(scopes=[PORTEE])
else:
    from google.oauth2 import service_account
    CLEF = os.environ.get("MONNOYEUR_CLEF", "/content/gcp-service-account.json")
    _cred = service_account.Credentials.from_service_account_file(CLEF, scopes=[PORTEE])

_demande = None
try:                                   # la demande de rafraîchissement (google-auth)
    from google.auth.transport.requests import Request as _Requete
    _demande = _Requete()
except Exception:
    pass
_cache = {"jeton": None, "expire": 0.0}
_verrou = threading.Lock()


def frappe():
    with _verrou:
        if _cache["jeton"] and time.time() < _cache["expire"]:
            return _cache["jeton"]
        _cred.refresh(_demande)
        _cache["jeton"] = _cred.token
        _cache["expire"] = time.time() + 1500
        return _cache["jeton"]


class LeComptoir(http.server.BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path.startswith("/health"):
            corps = f"MONNOYEUR-VERT ({MODE})".encode()
            self.send_response(200)
        else:
            corps = b"?"
            self.send_response(404)
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def do_POST(self):
        n = int(self.headers.get("Content-Length", "0") or 0)
        if n:
            self.rfile.read(n)          # le corps OAuth est lu, puis IGNORÉ
        try:
            jeton = frappe()
        except Exception as e:          # l'échec du frappé est NOMMÉ, pas muet
            corps = json.dumps({"error": f"{e.__class__.__name__}: {str(e)[:240]}"}).encode()
            self.send_response(503)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(corps)))
            self.end_headers()
            self.wfile.write(corps)
            return
        corps = json.dumps({
            "access_token": jeton,
            "token_type": "Bearer",
            "expires_in": 1500,
            "scope": PORTEE,
        }).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def log_message(self, *args):
        pass                          # le journal des frappes se tait


print(f"[monnoyeur] le comptoir ouvre au 127.0.0.1:{PORT} — le compte "
      f"« {MODE} » frappe, les cellules demeurent byte-byte", flush=True)
http.server.ThreadingHTTPServer(("127.0.0.1", PORT), LeComptoir).serve_forever()
