#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""genere_notebook_oracle.py — génère le notebook de la campagne oracle W32
en DEUX copies : l'AVEUGLE (au dépôt — AUCUN identifiant) et la VIVANTE
(au /livrables du coffre — le relais embarqué vivant). Le patron des quatre
notebooks W31 (brcolab) reconduit, adapté à la régénération (le prompt A).
"""
import json
import pathlib

ICI = pathlib.Path(__file__).resolve().parent

PARAMS = {
    "qwen14b": {
        "famille": "qwen14b",
        "repo_gguf": "bartowski/Qwen2.5-Coder-14B-Instruct-GGUF",
        "fichier_gguf": "Qwen2.5-Coder-14B-Instruct-Q4_K_M.gguf",
        "repo_tokenizer": "Qwen/Qwen2.5-Coder-14B-Instruct",
        "disque_min_gio": 16,
    },
    "qwen7b": {
        "famille": "qwen7b",
        "repo_gguf": "bartowski/Qwen2.5-Coder-7B-Instruct-GGUF",
        "fichier_gguf": "Qwen2.5-Coder-7B-Instruct-Q4_K_M.gguf",
        "repo_tokenizer": "Qwen/Qwen2.5-Coder-7B-Instruct",
        "disque_min_gio": 12,
    },
}
# (W32CORRECTIONS-T5 : le kit oracle v3 — le pilote au FLUSH + l'erreur
#  journalisée [la faute n°11 : le journal muet] + le checkpoint de
#  reprise [la faute n°12 : la coupure du bord])
KIT_SHA = "8a05ba5e1e894ae397bcee4f5ee90d791ee96f1b4933d23f2ba0b8648b02d0cc"
KIT_ID = "1OhPD86bYM8f_Bt3CFF_-ZSEFcFioFLTj"
TEST_ID = "1KeJIMwpsT7GshcjIJy0Sf8KzsOBjimU0"


def md(t):
    return {"cell_type": "markdown", "metadata": {}, "source": t.splitlines(True)}


def code(t):
    return {"cell_type": "code", "metadata": {}, "execution_count": None,
            "outputs": [], "source": t.splitlines(True)}


TITRE = """# TRIADE — LA CAMPAGNE ORACLE W32 (le prompt A de la vague 32) — L'INDÉPENDANCE INTER-FAMILLES DE L'ORACLE — {nom}

**LA QUESTION** (l'évaluateur) : l'oracle différentiel dérive de la couche I qu'il vérifie — la circularité.
**LE GESTE** : la famille open-weights RÉGÉNÈRE les pièces depuis les sources publiques seules —
les 128 constantes (MD5_T[64] + SHA256_K[64]) depuis les DÉFINITIONS MATHÉMATIQUES, les oracles des
5 blocs (tls13-01..04 + loupe-06) depuis les CONTRATS I seuls, aux entrées épinglées (graine 20261202).

**LA VOIE** : « Tout exécuter » — le poste T4 d'abord, la campagne détachée au bord, le retour au
/test du coffre. LA CONFRONTATION vit au bac (le dépôt GitHub, atelier-w32oracle/) — le verdict
TEL QUEL, y compris les divergences : une divergence est une DONNÉE, jamais un échec à habiller.

*Le plan gelé PLAN-W32ORACLE.md (sha256 fc022e17…) consigné à EMPREINTES-PLANS-VAGUE32.txt AVANT
toute mesure ; le kit porte les sources SEULES (la porte du bac a vérifié l'absence : aucune
constante, aucun condensé attendu).*"""

CELL1 = '''# CELLULE 1 — LE POSTE COLAB : le verdict de l'environnement + LES PARAMÈTRES.
# LA FAMILLE : qwen14b (le candidat 18/18 de W31) ; LE REJEU DE VÉRIFICATION : qwen7b —
# changer FAMILLE ci-dessous puis « Tout exécuter » de nouveau (le même kit, la même graine).
import datetime
import json
import pathlib
import shutil

FAMILLE = "qwen14b"          # "qwen14b" (le run principal) · "qwen7b" (le rejeu de vérification)

FAMILLES = {
    "qwen14b": {
        "famille": "qwen14b",
        "repo_gguf": "bartowski/Qwen2.5-Coder-14B-Instruct-GGUF",
        "fichier_gguf": "Qwen2.5-Coder-14B-Instruct-Q4_K_M.gguf",
        "repo_tokenizer": "Qwen/Qwen2.5-Coder-14B-Instruct",
        "disque_min_gio": 16,
    },
    "qwen7b": {
        "famille": "qwen7b",
        "repo_gguf": "bartowski/Qwen2.5-Coder-7B-Instruct-GGUF",
        "fichier_gguf": "Qwen2.5-Coder-7B-Instruct-Q4_K_M.gguf",
        "repo_tokenizer": "Qwen/Qwen2.5-Coder-7B-Instruct",
        "disque_min_gio": 12,
    },
}
PARAM = dict(FAMILLES[FAMILLE])
PARAM["kit_sha256"] = "''' + KIT_SHA + '''"
PARAM["kit_id_drive"] = "''' + KIT_ID + '''"

pathlib.Path("/content/parametres.json").write_text(
    json.dumps(PARAM, ensure_ascii=False, indent=1), encoding="utf-8")

RAPPORT = pathlib.Path("/content/rapport-poste.txt")
HORLOGE = pathlib.Path("/content/horloge-batterie.txt")
DEBUT_RUN = datetime.datetime.now(datetime.timezone.utc)

gpu_nom, gpu_vram = None, None
try:
    import torch
    if torch.cuda.is_available():
        p = torch.cuda.get_device_properties(0)
        gpu_nom, gpu_vram = p.name, p.total_memory / 2**30
except Exception as e:
    print(f"[attention] torch introuvable ou GPU muet : {e.__class__.__name__}")

ram = None
for ligne in open("/proc/meminfo", encoding="utf-8"):
    if ligne.startswith("MemTotal"):
        ram = int(ligne.split()[1]) / 2**20
        break
disque = shutil.disk_usage("/").free / 2**30

RAPPORT.parent.mkdir(parents=True, exist_ok=True)
RAPPORT.write_text("", encoding="utf-8")
HORLOGE.write_text("", encoding="utf-8")


def rapport(t):
    with open(RAPPORT, "a", encoding="utf-8") as f:
        f.write(t + "\\n")


verdict = (f"POSTE : GPU {gpu_nom} ({gpu_vram:.1f} Gio)" if gpu_nom
           else "POSTE : AUCUN GPU")
print(f"[poste] {verdict} · RAM {ram:.1f} Gio · disque libre {disque:.1f} Gio")
if gpu_nom is None:
    rapport(verdict + " — REFUS : la campagne open-weights vit au T4.")
    raise SystemExit("GPU-ABSENT : la régénération exige le T4 (fail-closed).")
if ram < 10:
    raise SystemExit(f"RAM-INSUFFISANTE : {ram:.1f} Gio < 10 Gio.")
if disque < PARAM["disque_min_gio"]:
    raise SystemExit(f"DISQUE-INSUFFISANT : {disque:.1f} Gio < {PARAM['disque_min_gio']} Gio.")

rapport(f"TRIADE — LE RAPPORT DU POSTE — la campagne oracle W32 (prompt A) — famille {FAMILLE}")
rapport(f"le bord : GPU {gpu_nom} ({gpu_vram:.1f} Gio) · RAM {ram:.1f} Gio · disque {disque:.1f} Gio")
rapport(f"le GGUF épinglé : {PARAM['repo_gguf']}/{PARAM['fichier_gguf']} (Q4_K_M — la quantisation W31)")
rapport(f"le run ouvert à {DEBUT_RUN.isoformat()} — la graine 20261202, les entrées épinglées au kit")
print(f"[poste] la famille du run : {FAMILLE} — les paramètres consignés au /content/parametres.json")'''

CELL2 = '''# CELLULE 2 — LES DÉPENDANCES : huggingface_hub (le GGUF du bord). Le pilote
# vit à la stdlib seule (urllib + json) — le patron du kit-colab d'antan.
import subprocess
import sys

rep = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet",
                      "huggingface_hub"], capture_output=True, text=True)
if rep.returncode != 0:
    raise SystemExit(f"PIP-ROUGE (code {rep.returncode}) — vérifie la connexion, puis relance.")

import huggingface_hub
print(f"[deps] huggingface_hub {huggingface_hub.__version__} — VERT")'''


def cell3(identifiants):
    creds = ('CLIENT_ID = "%s"\nCLIENT_SECRET = "%s"\nREFRESH_TOKEN = "%s"\n'
             % identifiants) if identifiants else (
        'CLIENT_ID = ""\nCLIENT_SECRET = ""\nREFRESH_TOKEN = ""\n')
    return creds + '''# ^ la copie vivante porte le relais (au /livrables du coffre) ; la copie
# AVEUGLE du dépôt public n'en porte AUCUN (la garde d'antan).
# CELLULE 3 — LE KIT AU COFFRE, 0 CLIC : le relais embarqué tire le kit
# oracle (l'ID Drive et l'empreinte ÉPINGLÉS — KIT-DIVERGENT le refus nommé,
# fail-closed), le manifeste recoupé pièce à pièce.
import hashlib
import json
import pathlib
import sys
import time
import urllib.parse
import urllib.request
import zipfile

NOM_KIT = "TRIADE_kit_oracle_w32.zip"
SHA256_KIT = "''' + KIT_SHA + '''"
ID_KIT_DRIVE = "''' + KIT_ID + '''"

if not (CLIENT_ID and CLIENT_SECRET and REFRESH_TOKEN):
    raise SystemExit("IDENTIFIANTS-ABSENTS : la présente est la copie AVEUGLE — "
                     "la copie vivante vit au /livrables du coffre.")


def sha256f_octets(octets_):
    return hashlib.sha256(octets_).hexdigest()


def jeton_relais(essais=3):
    data = urllib.parse.urlencode({
        "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
        "refresh_token": REFRESH_TOKEN, "grant_type": "refresh_token"}).encode()
    derniere = None
    for i in range(essais):
        try:
            req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))["access_token"]
        except Exception as e:
            derniere = e
            time.sleep(10)
    raise SystemExit(f"JETON-ROUGE ({derniere.__class__.__name__}).")


T0_KIT = time.time()
tok = jeton_relais()
print("[kit] le relais embarqué vivant — le kit suit")
req = urllib.request.Request(
    f"https://www.googleapis.com/drive/v3/files/{ID_KIT_DRIVE}?alt=media",
    headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req, timeout=300) as r:
    blob = r.read()
empreinte = sha256f_octets(blob)
print(f"[kit] {NOM_KIT} : {len(blob)} o — sha256 {empreinte[:16]}…")
if empreinte != SHA256_KIT:
    raise SystemExit(f"KIT-DIVERGENT : sha256 {empreinte[:16]}… != l'épinglé "
                     f"{SHA256_KIT[:16]}… (fail-closed).")
archive = pathlib.Path("/content") / NOM_KIT
archive.write_bytes(blob)
with zipfile.ZipFile(archive) as z:
    z.extractall("/content/kit-oracle")
print("[kit] extrait au /content/kit-oracle — les définitions, les cinq contrats, "
      "les entrées épinglées, le pilote")

manifeste = json.loads(
    pathlib.Path("/content/kit-oracle/MANIFESTE-KIT-ORACLE.json").read_text(encoding="utf-8"))
ecarts = []
for rel, sha in manifeste["pieces"].items():
    p = pathlib.Path("/content/kit-oracle") / rel
    if not p.exists():
        ecarts.append(f"PIÈCE-ABSENT {rel}")
    elif sha256f_octets(p.read_bytes()) != sha:
        ecarts.append(f"PIÈCE-DIVERGENTE {rel}")
if ecarts:
    raise SystemExit("KIT-DIVERGENT : " + " · ".join(ecarts[:6]))
print(f"[kit] {len(manifeste['pieces'])} pièces recoupées — la graine "
      f"{manifeste['graine']} consignée au manifeste")
print(f"[horloge] kit-coffre : {time.time() - T0_KIT:.1f} s")'''

CELL4 = '''# CELLULE 4 — LE GGUF DU BORD + LE CHECKPOINT EXPOSÉ : le GGUF Q4_K_M
# épinglé + tokenizer.json et config.json de la famille — LES EMPREINTES DU
# MODÈLE (le prompt A les exige consignées AVANT la mesure).
import hashlib
import json
import pathlib
import time

def sha256_troncons(chemin, tronc=8 * 2**20):
    """le condensé par TRONÇONS : le GGUF (jusqu'à 9 Gio) JAMAIS entier en
    RAM — la saturation d'antan nommée à la cellule 4 du bord."""
    h = hashlib.sha256()
    n = 0
    with open(chemin, "rb") as f:
        for morceau in iter(lambda: f.read(tronc), b""):
            h.update(morceau)
            n += len(morceau)
    return n, h.hexdigest()

PARAM = json.loads(pathlib.Path("/content/parametres.json").read_text(encoding="utf-8"))
T0_GGUF = time.time()
from huggingface_hub import hf_hub_download

gguf = hf_hub_download(repo_id=PARAM["repo_gguf"], filename=PARAM["fichier_gguf"])
taille = pathlib.Path(gguf).stat().st_size
pathlib.Path("/content/gguf-chemin.txt").write_text(str(gguf) + "\\n", encoding="utf-8")
print(f"[gguf] {PARAM['fichier_gguf']} : {taille / 2**30:.2f} Gio — le chemin consigné")

empreintes = {}
for piece in ("tokenizer.json", "config.json"):
    src = hf_hub_download(repo_id=PARAM["repo_tokenizer"], filename=piece)
    b = pathlib.Path(src).read_bytes()
    empreintes[piece] = {"octets": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    print(f"[modele] {piece} : {len(b)} o — sha256 {empreintes[piece]['sha256'][:16]}…")

octets_gguf, sha_gguf = sha256_troncons(gguf)
empreintes[PARAM["fichier_gguf"]] = {"octets": octets_gguf,
                                     "sha256": sha_gguf}
pathlib.Path("/content/empreintes-modele.json").write_text(
    json.dumps({"famille": PARAM["famille"], "empreintes": empreintes},
               ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[modele] LES EMPREINTES consignées au /content/empreintes-modele.json "
      f"({len(empreintes)} pièces)")
print(f"[horloge] gguf-modele : {time.time() - T0_GGUF:.1f} s")'''

CELL5 = '''# CELLULE 5 — LE SERVING : llama.cpp au runtime + le GGUF du bord + LA PORTE
# DE PAROLE (les PIÈCES PRÉBATTUES du coffre — le même relais que le kit,
# les empreintes ÉPINGLÉES ; la release GitHub en repli NOMMÉ).
import hashlib
import json
import os
import pathlib
import socket
import subprocess
import tarfile
import time
import urllib.parse
import urllib.request

PARAM = json.loads(pathlib.Path("/content/parametres.json").read_text(encoding="utf-8"))
FICHIER_GGUF = PARAM["fichier_gguf"]
gguf = pathlib.Path(pathlib.Path("/content/gguf-chemin.txt").read_text(encoding="utf-8").strip())
T0_SERVING = time.time()
PORTS = [8000, 8080, 8081, 8090, 18080, 18081]
DOS_LLAMA = pathlib.Path("/content/llama")
CHEMIN_ENDPOINT = pathlib.Path("/content/endpoint_serving.txt")


def jeton_relais(essais=3):
    data = urllib.parse.urlencode({
        "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
        "refresh_token": REFRESH_TOKEN, "grant_type": "refresh_token"}).encode()
    for i in range(essais):
        try:
            req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))["access_token"]
        except Exception:
            time.sleep(10)
    return None


def port_libre(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try:
        s.bind(("127.0.0.1", port))
        return True
    except OSError:
        return False
    finally:
        s.close()


subprocess.run(["pkill", "-9", "-f", "llama-server"], capture_output=True)
DOS_LLAMA.mkdir(exist_ok=True)

pieces = (
    ("les BINAIRES", "llama-bin-prebati.tar.gz", "1vpOwVyy_mng9tc8rcPiZL1LbNRWhIfOr",
     "7dfa38020ff67b339d21088d1ed141cd1166fa2d4475522b4b664ef0a8962e5a", 229221738),
    ("les LIBS cudart", "cudart-prebati.tar.gz", "1g0txXitQlpEbqPN6DTZj7KZdN_1BoZ1_",
     "e949aec8b9b444d527e22c6f7b6479bb82a58c3969a5055d68d093ba6636ccb1", 594378579),
)
tok = jeton_relais()
for role, nom, id_drive, sha_epingle, octets_attendus in pieces:
    print(f"[serving] LE COFFRE D'ABORD — {role} : {nom}")
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{id_drive}?alt=media",
        headers={"Authorization": f"Bearer {tok}"})
    archive = pathlib.Path("/content") / nom
    h = hashlib.sha256()
    octets_recus = 0
    with urllib.request.urlopen(req, timeout=900) as r, open(archive, "wb") as f:
        # LE FLUX : le prébâti (jusqu'à 594 Mio) JAMAIS entier en RAM —
        # le condensé et l'archive écrits tronçon par tronçon.
        while True:
            morceau = r.read(8 * 2**20)
            if not morceau:
                break
            h.update(morceau)
            f.write(morceau)
            octets_recus += len(morceau)
    if h.hexdigest() != sha_epingle or octets_recus != octets_attendus:
        raise SystemExit(f"PRÉBÂTI-DIVERGENT ({nom}) — le refus nommé, fail-closed.")
    with tarfile.open(archive) as t:
        t.extractall(DOS_LLAMA, filter="data")
    print(f"[serving] {nom} recoupé byte-byte ({octets_recus} o) — extrait au /content/llama")

binaire = None
for cand in DOS_LLAMA.rglob("llama-server"):
    if cand.is_file() and os.access(cand, os.X_OK):
        binaire = cand
        break
if binaire is None:
    raise SystemExit("SERVING-ROUGE : le binaire llama-server introuvable à l'extraction.")

aide = subprocess.run([str(binaire), "--help"], capture_output=True, text=True)
CACHE_REUSE = "cache-reuse" in (aide.stdout + aide.stderr)
PORT = next(p for p in PORTS if port_libre(p))

env = dict(os.environ)
for racine in DOS_LLAMA.rglob("*.so*"):
    env["LD_LIBRARY_PATH"] = (str(racine.parent) + ":" +
                              env.get("LD_LIBRARY_PATH", ""))
    break

cmd = [str(binaire), "-m", str(gguf), "--port", str(PORT), "-c", "8192",
       "-ngl", "99", "--host", "127.0.0.1"]
if CACHE_REUSE:
    cmd += ["--cache-reuse", "50"]
log = open("/content/llama-server.log", "w")
proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)
pathlib.Path("/content/llama-server.pid").write_text(str(proc.pid) + "\\n")

# LA PORTE DE PAROLE : le serving doit PARLER en secondes (jamais 27 minutes)
endpoint = f"http://127.0.0.1:{PORT}/v1"
parle = False
for i in range(90):
    time.sleep(2)
    if proc.poll() is not None:
        raise SystemExit("SERVING-MORT : le processus est mort au log — "
                         "/content/llama-server.log")
    try:
        corps = json.dumps({"model": "local", "messages": [
            {"role": "user", "content": "dis OK"}], "max_tokens": 4}).encode()
        req = urllib.request.Request(f"{endpoint}/chat/completions", data=corps,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            json.loads(r.read().decode("utf-8"))
            parle = True
            break
    except Exception:
        pass
if not parle:
    raise SystemExit("PORTE-DE-PAROLE-ROUGE : le serving n'a pas parlé en 180 s.")
CHEMIN_ENDPOINT.write_text(endpoint + "\\n", encoding="utf-8")
print(f"[serving] LA PORTE DE PAROLE VERTE — llama-server au {endpoint} "
      f"(cache-reuse {'oui' if CACHE_REUSE else 'ABSENT — nommé'})")
print(f"[horloge] serving : {time.time() - T0_SERVING:.1f} s")'''

CELL6 = '''# CELLULE 6 — LE LANCEUR : LA CAMPAGNE DÉTACHÉE AU BORD (le pilote du kit,
# la mécanique par tranches — les processus du labo meurent, la campagne
# vivra). Le lancement AU FLUSH (python3 -u + PYTHONUNBUFFERED — la faute
# n°11 d'antan : campagne.log VIDE des heures au tampon de 8 Kio alors que
# la campagne tournait) ; LE CHECKPOINT ARMÉ (la faute n°12 : la coupure du
# bord ne brûle plus le run — chaque constante et chaque oracle sauvés).
import json
import os
import pathlib
import subprocess

PARAM = json.loads(pathlib.Path("/content/parametres.json").read_text(encoding="utf-8"))
endpoint = pathlib.Path("/content/endpoint_serving.txt").read_text(encoding="utf-8").strip()

env = dict(os.environ)
env["ORACLE_ENDPOINT"] = endpoint
env["ORACLE_MODELE"] = PARAM["famille"]
env["ORACLE_JOURNAL"] = "/content/journal-regeneration.jsonl"
env["ORACLE_RESULTATS"] = "/content/resultats-regeneration.json"
env["ORACLE_CHECKPOINT"] = "/content/checkpoint-regeneration.json"
env["PYTHONUNBUFFERED"] = "1"

cmd = ["nohup", "python3", "-u", "/content/kit-oracle/pilote_regeneration.py"]
with open("/content/campagne.log", "w") as log:
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env,
                            cwd="/content")
pathlib.Path("/content/campagne.pid").write_text(str(proc.pid) + "\\n")
if pathlib.Path("/content/checkpoint-regeneration.json").exists():
    print("[campagne] LE CHECKPOINT PRÉSENT — la reprise armée : relancer, "
          "le pilote reprend là où il était")
print(f"[campagne] lancée détachée (pid {proc.pid}, NON BUFFERISÉE) — LES 128 "
      "constantes puis les 18 vecteurs d'oracle, response_format "
      "json_schema, temperature 0")
print("[campagne] la cellule suivante (6 BIS) attend la fin — la sortie vit au "
      "/content/campagne.log, le journal d'usage au "
      "/content/journal-regeneration.jsonl")'''

CELL6BIS = '''# CELLULE 6 BIS — L'ATTENTE : le poll de la campagne détachée (la cellule
# À LA MAIN — relancer tant que la campagne vit) — LE VRAI JOURNAL D'USAGE
# lu (journal-regeneration.jsonl : chaque appel UNE ligne, les erreurs
# AUSSI) + la sortie de la campagne (campagne.log, désormais au FLUSH) ;
# LA VEILLE : 45 min sans progrès → les dernières lignes AFFICHÉES,
# jamais le silence muet (le serving vit au /content/llama-server.log).
import pathlib
import subprocess
import time

pid = int(pathlib.Path("/content/campagne.pid").read_text().strip())
campagne = pathlib.Path("/content/campagne.log")
journal_usage = pathlib.Path("/content/journal-regeneration.jsonl")
resultats = pathlib.Path("/content/resultats-regeneration.json")

T0 = time.time()
dernier_etat, heure_etat = None, time.time()
while True:
    vivant = subprocess.run(["kill", "-0", str(pid)], capture_output=True).returncode == 0
    fini = resultats.exists()
    if not vivant and not fini:
        texte = campagne.read_text(encoding="utf-8") if campagne.exists() else ""
        raise SystemExit(f"CAMPAGNE-MORTE sans pièce — les 40 dernières lignes :\\n"
                         + "\\n".join(texte.splitlines()[-40:]))
    if fini:
        print(f"[campagne] LA PIÈCE RENDUE — {resultats} "
              f"({resultats.stat().st_size} o) en {time.time() - T0:.0f} s")
        break
    time.sleep(30)
    n_usage = (len(journal_usage.read_text(encoding="utf-8").splitlines())
               if journal_usage.exists() else 0)
    lignes = (campagne.read_text(encoding="utf-8").splitlines()
              if campagne.exists() else [])
    etat = (n_usage, len(lignes))
    print(f"[attente] journal d'usage {n_usage} lignes · campagne "
          f"{len(lignes)} lignes — la dernière : "
          f"{lignes[-1][:100] if lignes else '(vide)'}")
    if etat != dernier_etat:
        dernier_etat, heure_etat = etat, time.time()
    elif time.time() - heure_etat > 2700:
        print("[veille] 45 MINUTES SANS PROGRÈS — les 20 dernières lignes de la "
              "campagne ; si c'est le serving, son log vit au "
              "/content/llama-server.log ; la cellule 5 relance le serving, "
              "la cellule 6 relance le pilote QUI REPREND au checkpoint :")
        print("\\n".join(lignes[-20:]) or "(vide)")
        heure_etat = time.time()'''

CELL7 = '''# CELLULE 7 — LE RETOUR AU COFFRE, 0 CLIC : le zip des pièces (les résultats,
# le journal d'usage, les empreintes du modèle, le rapport du poste,
# l'horloge) téléversé au /test du coffre par le relais EMBARQUÉ, RECOPÉ
# byte-byte par relecture.
import hashlib
import json
import pathlib
import time
import urllib.parse
import urllib.request
import zipfile

PARAM = json.loads(pathlib.Path("/content/parametres.json").read_text(encoding="utf-8"))
FAMILLE = PARAM["famille"]
DOS_TEST = "''' + TEST_ID + '''"


def jeton_relais(essais=3):
    data = urllib.parse.urlencode({
        "client_id": CLIENT_ID, "client_secret": CLIENT_SECRET,
        "refresh_token": REFRESH_TOKEN, "grant_type": "refresh_token"}).encode()
    for i in range(essais):
        try:
            req = urllib.request.Request("https://oauth2.googleapis.com/token", data=data)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))["access_token"]
        except Exception:
            time.sleep(10)
    raise SystemExit("JETON-ROUGE au retour.")


T0_RETOUR = time.time()
NOM_ZIP = f"TRIADE_oracle_w32_{FAMILLE}_preuves.zip"
pieces = ["resultats-regeneration.json", "journal-regeneration.jsonl",
          "empreintes-modele.json", "rapport-poste.txt", "horloge-batterie.txt",
          "campagne.log", "llama-server.log"]
with zipfile.ZipFile(f"/content/{NOM_ZIP}", "w", zipfile.ZIP_DEFLATED) as z:
    for p in pieces:
        cible = pathlib.Path("/content") / p
        if cible.exists():
            z.write(cible, p)
chemin = pathlib.Path("/content") / NOM_ZIP
octets = chemin.read_bytes()
sha_local = hashlib.sha256(octets).hexdigest()

tok = jeton_relais()
# la recherche d'un fichier homonyme au /test (le remplacement propre)
req = urllib.request.Request(
    "https://www.googleapis.com/drive/v3/files?q="
    + urllib.parse.quote(f"name = '{NOM_ZIP}' and '{DOS_TEST}' in parents "
                          "and trashed = false")
    + "&fields=files(id,name)", headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req, timeout=60) as r:
    existants = json.loads(r.read().decode("utf-8")).get("files", [])
for ex in existants:
    sup = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{ex['id']}/trash",
        method="PATCH", data=b"{}", headers={
            "Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
    urllib.request.urlopen(sup, timeout=60)

frontiere = "-------triarde" + str(int(time.time()))
meta = json.dumps({"name": NOM_ZIP, "parents": [DOS_TEST]})
corps = (f"--{frontiere}\\r\\nContent-Type: application/json; charset=UTF-8\\r\\n\\r\\n"
         f"{meta}\\r\\n--{frontiere}\\r\\nContent-Type: application/zip\\r\\n\\r\\n"
         ).encode() + octets + f"\\r\\n--{frontiere}--\\r\\n".encode()
req = urllib.request.Request(
    "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
    data=corps, method="POST", headers={
        "Authorization": f"Bearer {tok}",
        "Content-Type": f"multipart/related; boundary={frontiere}"})
with urllib.request.urlopen(req, timeout=300) as r:
    reponse = json.loads(r.read().decode("utf-8"))
id_fichier = reponse["id"]
print(f"[retour] {NOM_ZIP} téléversé au /test ({len(octets)} o, sha256 {sha_local[:16]}…)")

# LE RECOUP byte-byte par relecture
req = urllib.request.Request(
    f"https://www.googleapis.com/drive/v3/files/{id_fichier}?alt=media",
    headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req, timeout=300) as r:
    relu = r.read()
if hashlib.sha256(relu).hexdigest() != sha_local:
    raise SystemExit("RETOUR-DIVERGENT : la relecture diverge — le refus nommé.")
print("[retour] RECOPÉ byte-byte VERT — la lecture vit au bac "
      "(confronte_w32oracle.py à l'atelier du dépôt)")
print(f"[horloge] retour : {time.time() - T0_RETOUR:.1f} s")'''

CELL8 = '''# CELLULE 8 — LE BILAN DU RUN : le tableau de l'horloge, les pièces rendues,
# le serving tué, le run clos.
import json
import pathlib
import subprocess

HORLOGE = pathlib.Path("/content/horloge-batterie.txt")
journal = pathlib.Path("/content/journal-regeneration.jsonl")
resultats = pathlib.Path("/content/resultats-regeneration.json")

if journal.exists():
    lignes = [json.loads(x) for x in journal.read_text(encoding="utf-8").splitlines() if x.strip()]
    appels = len(lignes)
    pt = sum(l.get("prompt_tokens", 0) for l in lignes)
    ct = sum(l.get("completion_tokens", 0) for l in lignes)
    cache = sum(l.get("cached_tokens", 0) for l in lignes if l.get("cached_tokens"))
    print(f"[bilan] {appels} appels journalisés · prompt {pt:,} · completion {ct:,} "
          f"· cached {cache:,} tokens (le usage natif — le budget protocole)")
if resultats.exists():
    res = json.loads(resultats.read_text(encoding="utf-8"))
    n_const = len(res.get("constantes", {}))
    n_vect = sum(len(v) for v in res.get("oracles", {}).values())
    print(f"[bilan] la pièce : {n_const} constantes + {n_vect} vecteurs d'oracle "
          f"— la famille {res.get('famille')}, la graine {res.get('graine')}")
try:
    pid = int(pathlib.Path("/content/llama-server.pid").read_text().strip())
    subprocess.run(["kill", "-9", str(pid)], capture_output=True)
    print("[bilan] le serving TUÉ — le run clos")
except Exception:
    pass
print("[bilan] LA CONFRONTATION VIT AU BAC — le verdict TEL QUEL, y compris "
      "les divergences (une divergence est une DONNÉE).")'''

CELLS_AVEUGLE = [
    md(TITRE.format(nom="LA COPIE AVEUGLE (le dépôt public — aucun identifiant)")),
    md("## 1 · LE POSTE — le verdict de l'environnement + les paramètres du run"),
    code(CELL1),
    md("## 2 · LES DÉPENDANCES — le pip du bord"),
    code(CELL2),
    md("## 3 · LE KIT AU COFFRE — 0 clic : le relais embarqué tire le kit "
       "(l'ID Drive et l'empreinte épinglés)"),
    code(cell3(None)),
    md("## 4 · LE GGUF DU BORD + LE CHECKPOINT EXPOSÉ — les empreintes du modèle"),
    code(CELL4),
    md("## 5 · LE SERVING — llama.cpp au runtime + LA PORTE DE PAROLE"),
    code(CELL5),
    md("## 6 · LA CAMPAGNE DÉTACHÉE — les 128 constantes puis les 18 vecteurs"),
    code(CELL6),
    code(CELL6BIS),
    md("## 7 · LE RETOUR AU COFFRE — 0 clic : le zip de preuves téléversé au /test, recoupé"),
    code(CELL7),
    md("## 8 · LE BILAN — le tableau de l'horloge, le serving tué, le run clos"),
    code(CELL8),
]

NOTEBOOK = {"cells": CELLS_AVEUGLE,
            "metadata": {"kernelspec": {"display_name": "Python 3",
                                        "language": "python",
                                        "name": "python3"},
                         "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}


def ecrire(chemin, cellules):
    nb = dict(NOTEBOOK)
    nb["cells"] = cellules
    pathlib.Path(chemin).write_text(json.dumps(nb, ensure_ascii=False, indent=1),
                                    encoding="utf-8")
    print("écrit :", chemin, f"({len(cellules)} cellules)")


ecrire(ICI / "Campagne-Oracle-W32-AVEUGLE.ipynb", CELLS_AVEUGLE)

# la VIVANTE : les identifiants du relais (JAMAIS au dépôt)
creds = json.loads(pathlib.Path(
    "/home/z/my-project/work/tokens/oauth_token_relais.json").read_text())
identifiants = (creds["client_id"], creds["client_secret"], creds["refresh_token"])
cellules_vivantes = list(CELLS_AVEUGLE)
cellules_vivantes[0] = md(TITRE.format(
    nom="LA COPIE VIVANTE (au /livrables du coffre — le relais embarqué)"))
cellules_vivantes[6] = code(cell3(identifiants))
ecrire("/tmp/Campagne-Oracle-W32-VIVANTE.ipynb", cellules_vivantes)
print("la VIVANTE à /tmp (l'envoi au /livrables suit — jamais au dépôt)")
