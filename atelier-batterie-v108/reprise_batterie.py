# LA REPRISE DE LA BATTERIE v108 — l'état du run clos restauré DU COFFRE (fail-closed)
# (la marche close à 23:31:35Z au bord mort ; LES PIÈCES CONFIRMÉES au /test du coffre
# recoupées VERTES — l'Entrée 472 ; seuls l'ETAPE-2/2B/4 sont restaurés, leurs pièces
# au bord recoupées byte-byte ; l'ETAPE-0/1 courent FRAIS au lanceur — les dépendances
# du juge et la config se posent par la chaîne même, jamais à la main)
import hashlib
import json
import pathlib
import urllib.parse
import urllib.request
import zipfile

OUT = pathlib.Path("/content/triade-out")
OUT.mkdir(parents=True, exist_ok=True)
RELAIS = pathlib.Path("/content/oauth_token_relais.json")

# LES PIÈCES CONFIRMÉES AU COFFRE (le /test — le manifeste du retour, l'Entrée 472)
PIECE_LORA = {"drive_id": "1NetOAbjpYmfTerFc51fwzSxsFrrxekgm",
              "sha256": "29ac53a4cc3e75be82f885038914572bfbb42bf284ac29085f6864228ddc3cb5",
              "taille": 161508128}
ZIP_RUN = {"drive_id": "13VAeTF2IrtYJiwN21aoB3LcD2we_oD-d",
           "sha256": "f7f1b60a711befc6a90e641d2609988ff3b088eac196f8c9071ae1f87233969c",
           "taille": 448325173}
MAN_PETITES = {"drive_id": "1-rR55Bs6HtOROwE8OuR0IK8HvUfFfzJv", "taille": 491}
MAN_GGUF_TAILLE = 245


def jeton():
    d = json.loads(RELAIS.read_text())
    data = urllib.parse.urlencode({
        "client_id": d["client_id"], "client_secret": d["client_secret"],
        "refresh_token": d["refresh_token"], "grant_type": "refresh_token"}).encode()
    req = urllib.request.Request(d["token_uri"], data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())["access_token"]


def tire(drive_id, dest, taille_attendue, sha_attendu=None):
    if dest.exists() and dest.stat().st_size == taille_attendue:
        print(f"[reprise] {dest.name} : déjà posée — la reprise est idempotente")
        return
    h = hashlib.sha256()
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{drive_id}?alt=media",
        headers={"Authorization": "Bearer " + jeton()})
    vu = 0
    with urllib.request.urlopen(req, timeout=1800) as r, open(dest, "wb") as f:
        while True:
            m = r.read(1 << 22)
            if not m:
                break
            f.write(m)
            h.update(m)
            vu += len(m)
    if vu != taille_attendue:
        raise SystemExit(f"REPRISE-ROUGE : {dest.name} — {vu} o ≠ {taille_attendue} o attendus")
    if sha_attendu and h.hexdigest() != sha_attendu:
        raise SystemExit(f"REPRISE-ROUGE : {dest.name} — sha256 {h.hexdigest()[:16]}… diverge")
    print(f"[reprise] {dest.name} tirée du coffre : {vu:,} o — recoupée VERT")


TOK = jeton()
print("[reprise] le jeton relais frappé")

# 1 · LA PIÈCE v107 (le cœur — l'ETAPE-2B)
tire(PIECE_LORA["drive_id"], OUT / "adapter-rlvr-v1-lora.gguf",
     PIECE_LORA["taille"], PIECE_LORA["sha256"])

# 2 · LE ZIP DU RUN (l'ETAPE-2 : les adaptateurs + les petites)
tire(ZIP_RUN["drive_id"], pathlib.Path("/tmp/reprise-run.zip"),
     ZIP_RUN["taille"], ZIP_RUN["sha256"])
with zipfile.ZipFile("/tmp/reprise-run.zip") as z:
    noms = z.namelist()
    extraits = []
    for nom in noms:
        cible = OUT / nom
        if nom.endswith("/"):
            continue
        if nom.startswith(("adapter-rlvr-", "rapport-rlvr-", "journal-rlvr-",
                           "config-entrainement-", "coffre-manifeste-")):
            cible.parent.mkdir(parents=True, exist_ok=True)
            cible.write_bytes(z.read(nom))
            extraits.append(nom)
    print(f"[reprise] {len(extraits)} pièces extraites du zip du run "
          f"(adaptateurs + petites) — les témoins :")
    for nom in extraits[:8]:
        print(f"    - {nom}")

# 3 · LE MANIFESTE DES PETITES (le /test — la pièce d'ETAPE-4 au coffre)
tire(MAN_PETITES["drive_id"], OUT / "coffre-manifeste-petites-v1.json",
     MAN_PETITES["taille"])

# 4 · LA RECOUPE CROISÉE : le manifeste du retour lu au bord VS la pièce restaurée
man = json.loads((OUT / "coffre-manifeste-gguf-v1.json").read_text(encoding="utf-8"))
entree = next((e for e in man if e.get("nom") == "adapter-rlvr-v1-lora.gguf"), None)
h = hashlib.sha256((OUT / "adapter-rlvr-v1-lora.gguf").read_bytes()).hexdigest()
if entree is None or h != entree["sha256"]:
    raise SystemExit(f"REPRISE-ROUGE : le manifeste du retour ne recoupe pas la pièce restaurée ({h[:16]}…)")
print(f"[reprise] LE MANIFESTE DU RETOUR recoupé : la pièce {entree['taille']:,} o "
      f"sha256 {entree['sha256'][:16]}… — byte-byte, la généalogie est tenue")

# 5 · LES MARQUEURS DU TRAVAIL CLOS (les pièces au bord — la loi du tri de LE LANCEMENT)
for m in ("ETAPE-2-FAIT", "ETAPE-2B-FAIT", "ETAPE-4-FAIT"):
    (OUT / m).touch()
    print(f"[reprise] le marqueur {m} posé — sa pièce est au bord, recoupée")

print("[reprise] LE PLAN : le lanceur coure l'ETAPE-0 (les dépendances du juge) et "
      "l'ETAPE-1 (la config) FRAIS, saute l'ETAPE-2/2B/4 (les marqueurs + les pièces), "
      "TERME — puis LA BATTERIE v108 (les cellules 8-11) reste seule")
