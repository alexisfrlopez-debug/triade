#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""genere_notebook_cout.py — le notebook de la campagne du coût nominal W32
(prompt D, la jambe e) : l'AVEUGLE (dépôt) + la VIVANTE (coffre). Le patron
des notebooks W31 reconduit ; UNE FAMILLE PAR RUN (qwen14b · qwen7b · sftdpo).
"""
import json
import pathlib

ICI = pathlib.Path(__file__).resolve().parent

KIT_W31_SHA = "8cf354fd47e45568ef83c4653e4f6b0a1102c8240c7f2e30da29758579b3cb99"
KIT_W31_ID = "1AFWH3nxrHyid43Mx2eynrsuVe5njd0iT"
# (W32CORRECTIONS-T5 : le kit cout v2 — la grammaire whitespace_flexible
#  [la faute n°9] + le checkpoint de reprise à la jambe e [la faute n°10])
KIT_COUT_SHA = "113c1633ae850620d583badea88eacd341148484eeb9dcf0a1ea4e871e921fa5"
KIT_COUT_ID = "184JPB7_co9iieiPrCBChGbo5YpgP5ZJK"
TEST_ID = "1KeJIMwpsT7GshcjIJy0Sf8KzsOBjimU0"


def md(t):
    return {"cell_type": "markdown", "metadata": {}, "source": t.splitlines(True)}


def code(t):
    return {"cell_type": "code", "metadata": {}, "execution_count": None,
            "outputs": [], "source": t.splitlines(True)}


TITRE = """# TRIADE — LA CAMPAGNE COUT W32 (le prompt D de la vague 32) — LE COÛT TOKEN NOMINAL ≤ 150 AUX LEVIERS COMBINÉS — {nom}

**LA CIBLE PRÉ-ENREGISTRÉE** (le plan gelé PLAN-W32COUT.md, sha256 2bb089be…) : l'amorti **NOMINAL ≤ 150** tokens
par changement validé ET la faisabilité **≥ 15/18** — aux TROIS familles open-weights, la convention cached_tokens
PUBLIÉE (nominal et effectif côte à côte). CIB-EDIT-AMORTI n'est PAS re-tirée ; la présente est la campagne du NOMINAL.

**LES TROIS LEVIERS** : (1) LE PRÉFIXE PERSISTANT — le message système STABLE aux 18 tâches (le cache vit À TRAVERS
les tâches) ; (2) LE MASQUE CLIENT — llguidance 1.9.1 (la voie W29DECCO/W31OPT21), la réparation LOCALE jamais un
tour du bord ; (3) JSON_SCHEMA AU BORD. **LA VOIE** : « Tout exécuter », UNE FAMILLE PAR RUN — changer FAMILLE
ci-dessous (qwen14b · qwen7b · sftdpo) puis relancer ; la grille OPT-16 étendue (graine 20261117, l'ordre JAMAIS
re-tiré), la boucle ≤ 3 tours.

*MANQUÉE publiée si la cible n'est pas tenue, jamais re-tirée — le verdict TEL QUEL.*"""

CELL1 = '''# CELLULE 1 — LE POSTE : le verdict de l'environnement + LES PARAMÈTRES.
# UNE FAMILLE PAR RUN : qwen14b (le run principal) · qwen7b (le second serving
# de l'étape de vérification) · sftdpo (la famille fine-tunée, la pièce LORA).
import datetime
import json
import pathlib
import shutil

FAMILLE = "qwen14b"          # "qwen14b" · "qwen7b" · "sftdpo"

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
    "sftdpo": {
        "famille": "sftdpo",
        "repo_gguf": "bartowski/Qwen2.5-Coder-7B-Instruct-GGUF",
        "fichier_gguf": "Qwen2.5-Coder-7B-Instruct-Q6_K.gguf",
        "repo_tokenizer": "Qwen/Qwen2.5-Coder-7B-Instruct",
        "disque_min_gio": 18,
        "lora_repo": "aleksickx/Qwen2.5-Coder-7B-Instruct-Triade-SFT-DPO-RLVR-v2",
        "lora_fichier": "adapter-rlvr-v2-lora.gguf",
        "lora_sha256": "659a673e604d1623dfa5cd04a3e8388543dbc4affbf3007f62a1f0d110e2a96e",
    },
}
PARAM = dict(FAMILLES[FAMILLE])
PARAM["kit_w31_sha256"] = "''' + KIT_W31_SHA + '''"
PARAM["kit_w31_id_drive"] = "''' + KIT_W31_ID + '''"
PARAM["kit_cout_sha256"] = "''' + KIT_COUT_SHA + '''"
PARAM["kit_cout_id_drive"] = "''' + KIT_COUT_ID + '''"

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
    raise SystemExit("GPU-ABSENT (fail-closed).")
if ram < 10:
    raise SystemExit(f"RAM-INSUFFISANTE : {ram:.1f} Gio < 10 Gio.")
if disque < PARAM["disque_min_gio"]:
    raise SystemExit(f"DISQUE-INSUFFISANT : {disque:.1f} Gio < {PARAM['disque_min_gio']} Gio.")

rapport(f"TRIADE — LE RAPPORT DU POSTE — la campagne cout W32 (prompt D, jambe e) — famille {FAMILLE}")
rapport(f"le bord : GPU {gpu_nom} ({gpu_vram:.1f} Gio) · RAM {ram:.1f} Gio · disque {disque:.1f} Gio")
rapport(f"le GGUF épinglé : {PARAM['repo_gguf']}/{PARAM['fichier_gguf']}"
        + (f" + LA PIÈCE LORA {PARAM['lora_fichier']} (sha256 {PARAM['lora_sha256'][:16]}…)"
           if PARAM.get("lora_repo") else ""))
print(f"[poste] la famille du run : {FAMILLE}")'''

CELL2 = '''# CELLULE 2 — LES DÉPENDANCES : huggingface_hub + llguidance 1.9.1 (le masque
# client) + tokenizers (le tokenizer au matcher).
import subprocess
import sys

rep = subprocess.run([sys.executable, "-m", "pip", "install", "--quiet",
                      "huggingface_hub", "llguidance==1.9.1", "tokenizers",
                      "capstone", "keystone-engine"],
                     capture_output=True, text=True)
if rep.returncode != 0:
    raise SystemExit(f"PIP-ROUGE (code {rep.returncode}) — vérifie la connexion, puis relance.")

import huggingface_hub
import llguidance
import tokenizers
print(f"[deps] huggingface_hub {huggingface_hub.__version__} · "
      f"llguidance {getattr(llguidance, '__version__', '1.9.1')} · "
      f"tokenizers {tokenizers.__version__} — VERT")'''


def cell3(identifiants):
    creds = ('CLIENT_ID = "%s"\nCLIENT_SECRET = "%s"\nREFRESH_TOKEN = "%s"\n'
             % identifiants) if identifiants else (
        'CLIENT_ID = ""\nCLIENT_SECRET = ""\nREFRESH_TOKEN = ""\n')
    return creds + '''# ^ la copie vivante porte le relais ; l'AVEUGLE du dépôt n'en porte AUCUN.
# CELLULE 3 — LES DEUX KITS AU COFFRE, 0 CLIC : le kit W31 v2 D'ABORD (la
# mécanique : grille, juge, notations), le kit COUT ENSUITE (la jambe e) —
# chaque empreinte ÉPINGLÉE, chaque manifeste recoupé pièce à pièce.
import hashlib
import json
import pathlib
import time
import urllib.parse
import urllib.request
import zipfile

KITS = (
    ("TRIADE_kit_openweights_colab_w31_v2.zip", "''' + KIT_W31_SHA + '''",
     "''' + KIT_W31_ID + '''", "/content", "MANIFESTE-KIT-OPENWEIGHTS.json"),
    ("TRIADE_kit_cout_w32.zip", "''' + KIT_COUT_SHA + '''",
     "''' + KIT_COUT_ID + '''", "/content/kit-cout", "MANIFESTE-KIT-COUT.json"),
)

if not (CLIENT_ID and CLIENT_SECRET and REFRESH_TOKEN):
    raise SystemExit("IDENTIFIANTS-ABSENTS : la présente est la copie AVEUGLE — "
                     "la copie vivante vit au /livrables du coffre.")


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
for nom_kit, sha_epingle, id_drive, dest, manifeste_rel in KITS:
    print(f"[kit] {nom_kit} — LE COFFRE D'ABORD")
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{id_drive}?alt=media",
        headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=300) as r:
        blob = r.read()
    empreinte = hashlib.sha256(blob).hexdigest()
    if empreinte != sha_epingle:
        raise SystemExit(f"KIT-DIVERGENT ({nom_kit}) : {empreinte[:16]}… != "
                         f"{sha_epingle[:16]}… (fail-closed).")
    archive = pathlib.Path("/content") / nom_kit
    archive.write_bytes(blob)
    with zipfile.ZipFile(archive) as z:
        z.extractall(dest)
    print(f"[kit] {nom_kit} recoupé byte-byte — extrait au {dest}")
    manifeste = json.loads((pathlib.Path(dest) / manifeste_rel).read_text(encoding="utf-8"))
    racine_manifeste = pathlib.Path(dest) / pathlib.Path(manifeste_rel).parent
    # (le manifeste_rel est une chaîne — pathlib.Path(…).parent, JAMAIS .parents[0]
    #  sur un str : l'AttributeError d'antan nommée et corrigée)
    ecarts = []
    for rel, sha in manifeste["pieces"].items():
        p = racine_manifeste / rel
        if not p.exists():
            ecarts.append(f"PIÈCE-ABSENT {rel}")
        elif hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            ecarts.append(f"PIÈCE-DIVERGENTE {rel}")
    if ecarts:
        raise SystemExit("KIT-DIVERGENT : " + " · ".join(ecarts[:6]))
    print(f"[kit] {len(manifeste['pieces'])} pièces recoupées au manifeste")
print(f"[horloge] kits : {time.time() - T0_KIT:.1f} s")'''

CELL4 = '''# CELLULE 4 — LE GGUF + LA PIÈCE LORA + LE TOKENIZER AU MASQUE : les
# empreintes consignées AVANT le premier appel ; le tokenizer.json écrit au
# /content/tokenizer.json (le GRAMMAIRE_TOK de la jambe e).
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
pathlib.Path("/content/gguf-chemin.txt").write_text(str(gguf) + "\\n", encoding="utf-8")
print(f"[gguf] {PARAM['fichier_gguf']} : {pathlib.Path(gguf).stat().st_size / 2**30:.2f} Gio")

if PARAM.get("lora_repo"):
    lora = hf_hub_download(repo_id=PARAM["lora_repo"], filename=PARAM["lora_fichier"])
    _, sha_lora = sha256_troncons(lora)
    if sha_lora != PARAM["lora_sha256"]:
        raise SystemExit(f"PIÈCE-LORA-DIVERGENTE : {sha_lora[:16]}… != "
                         f"{PARAM['lora_sha256'][:16]}… (fail-closed).")
    pathlib.Path("/content/lora-chemin.txt").write_text(str(lora) + "\\n", encoding="utf-8")
    print(f"[lora] la pièce recoupée byte-byte — le --lora seul, JAMAIS --lora-scaled")

empreintes = {}
for piece, dest in (("tokenizer.json", "/content/tokenizer.json"),
                    ("config.json", "/content/config.json")):
    src = hf_hub_download(repo_id=PARAM["repo_tokenizer"], filename=piece)
    b = pathlib.Path(src).read_bytes()
    pathlib.Path(dest).write_bytes(b)
    empreintes[piece] = {"octets": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    print(f"[modele] {piece} : {len(b)} o — sha256 {empreintes[piece]['sha256'][:16]}…")

octets_gguf, sha_gguf = sha256_troncons(gguf)
empreintes[PARAM["fichier_gguf"]] = {"octets": octets_gguf,
                                     "sha256": sha_gguf}
pathlib.Path("/content/empreintes-modele.json").write_text(
    json.dumps({"famille": PARAM["famille"], "empreintes": empreintes},
               ensure_ascii=False, indent=1), encoding="utf-8")
print("[modele] LES EMPREINTES consignées ; le tokenizer au /content/tokenizer.json "
      "(le GRAMMAIRE_TOK)")
print(f"[horloge] gguf-modele : {time.time() - T0_GGUF:.1f} s")'''

CELL5 = '''# CELLULE 5 — LE SERVING : les pièces prébattues du coffre + le GGUF (+ la
# pièce LORA à sftdpo) + LA PORTE DE PAROLE ; le --cache-reuse OBLIGATOIRE
# (le levier e y vit), le drapeau nommé s'il est absent.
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
gguf = pathlib.Path(pathlib.Path("/content/gguf-chemin.txt").read_text(encoding="utf-8").strip())
T0_SERVING = time.time()
PORTS = [8000, 8080, 8081, 8090, 18080, 18081]
DOS_LLAMA = pathlib.Path("/content/llama")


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
        raise SystemExit(f"PRÉBÂTI-DIVERGENT ({nom}) — fail-closed.")
    with tarfile.open(archive) as t:
        t.extractall(DOS_LLAMA, filter="data")
    print(f"[serving] {nom} recoupé byte-byte ({octets_recus} o)")

binaire = None
for cand in DOS_LLAMA.rglob("llama-server"):
    if cand.is_file() and os.access(cand, os.X_OK):
        binaire = cand
        break
if binaire is None:
    raise SystemExit("SERVING-ROUGE : le binaire llama-server introuvable.")

aide = subprocess.run([str(binaire), "--help"], capture_output=True, text=True)
CACHE_REUSE = "cache-reuse" in (aide.stdout + aide.stderr)
if not CACHE_REUSE:
    print("[serving] ATTENTION — le drapeau --cache-reuse ABSENT du binaire : "
          "le levier du cache persistant DÉGÉNÈRE, l'écart sera NOMMÉ au gate")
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
chemin_lora = pathlib.Path("/content/lora-chemin.txt")
if chemin_lora.exists():
    cmd += ["--lora", chemin_lora.read_text(encoding="utf-8").strip()]
log = open("/content/llama-server.log", "w")
proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env)
pathlib.Path("/content/llama-server.pid").write_text(str(proc.pid) + "\\n")

endpoint = f"http://127.0.0.1:{PORT}/v1"
parle = False
for i in range(90):
    time.sleep(2)
    if proc.poll() is not None:
        raise SystemExit("SERVING-MORT — /content/llama-server.log")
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
    raise SystemExit("PORTE-DE-PAROLE-ROUGE : 180 s sans parole.")
pathlib.Path("/content/endpoint_serving.txt").write_text(endpoint + "\\n", encoding="utf-8")
print(f"[serving] LA PORTE DE PAROLE VERTE — {endpoint} "
      f"(cache-reuse {'oui' if CACHE_REUSE else 'ABSENT — nommé'})")
print(f"[horloge] serving : {time.time() - T0_SERVING:.1f} s")'''

CELL6 = '''# CELLULE 6 — LE LANCEUR : LA JAMBE e DÉTACHÉE AU BORD (le gate aux deux
# sondes d'abord — schema_ok + cache_persistant, fail-closed). Le
# lancement AU FLUSH (python3 -u + PYTHONUNBUFFERED — la faute n°11
# d'antan : la campagne muette des heures au tampon de 8 Kio) ; LE
# CHECKPOINT ARMÉ (la faute n°12 : la coupure du bord ne brûle plus le
# run — chaque loupe sauvée, la reprise là où elle était).
import glob
import json
import os
import pathlib
import subprocess

PARAM = json.loads(pathlib.Path("/content/parametres.json").read_text(encoding="utf-8"))
endpoint = pathlib.Path("/content/endpoint_serving.txt").read_text(encoding="utf-8").strip()

env = dict(os.environ)
env["CROSSFAM_ENDPOINT"] = endpoint
env["CROSSFAM_MODELE"] = PARAM["famille"]
env["GRAMMAIRE_TOK"] = "/content/tokenizer.json"
env["PYTHONUNBUFFERED"] = "1"

cmd = ["nohup", "python3", "-u", "/content/kit-cout/jambe_e.py",
       "--famille", PARAM["famille"],
       "--gguf", pathlib.Path("/content/gguf-chemin.txt").read_text().strip()]
with open("/content/campagne.log", "w") as log:
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, env=env,
                            cwd="/content")
pathlib.Path("/content/campagne.pid").write_text(str(proc.pid) + "\\n")
checkpoints = glob.glob("/content/checkpoint-jambe-e-*.json")
if checkpoints:
    print(f"[campagne] LE CHECKPOINT PRÉSENT — la reprise armée : relancer, "
          "la jambe reprend là où elle était")
print(f"[campagne] la jambe e lancée détachée (pid {proc.pid}, NON BUFFERISÉE) — "
      "les 18 tâches, la boucle ≤ 3 tours, le verdict de la cible à la fin")'''

CELL6BIS = '''# CELLULE 6 BIS — L'ATTENTE : le poll de la campagne détachée (relancer tant
# que la campagne vit) — LE VRAI JOURNAL D'USAGE lu (journal-jambe-e-*.jsonl)
# + la sortie de la campagne (campagne.log, désormais au FLUSH) ; LA VEILLE :
# 45 min sans progrès → les dernières lignes AFFICHÉES, jamais le silence
# muet (le serving vit au /content/llama-server.log).
import glob
import pathlib
import subprocess
import time

pid = int(pathlib.Path("/content/campagne.pid").read_text().strip())
journal = pathlib.Path("/content/campagne.log")
resultats = None

T0 = time.time()
dernier_etat, heure_etat = None, time.time()
while True:
    vivant = subprocess.run(["kill", "-0", str(pid)], capture_output=True).returncode == 0
    candidats = glob.glob("/content/resultats-jambe-e-*.json")
    fini = bool(candidats)
    if not vivant and not fini:
        texte = journal.read_text(encoding="utf-8") if journal.exists() else ""
        raise SystemExit(f"CAMPAGNE-MORTE sans pièce — les 40 dernières lignes :\\n"
                         + "\\n".join(texte.splitlines()[-40:]))
    if fini:
        resultats = candidats[0]
        print(f"[campagne] LA PIÈCE RENDUE — {resultats} en {time.time() - T0:.0f} s")
        break
    time.sleep(30)
    usage = glob.glob("/content/journal-jambe-e-*.jsonl")
    n_usage = (len(pathlib.Path(usage[0]).read_text(encoding="utf-8")
                   .splitlines()) if usage else 0)
    lignes = (journal.read_text(encoding="utf-8").splitlines()
              if journal.exists() else [])
    etat = (n_usage, len(lignes))
    print(f"[attente] journal d'usage {n_usage} lignes · campagne "
          f"{len(lignes)} lignes — la dernière : "
          f"{lignes[-1][:110] if lignes else '(vide)'}")
    if etat != dernier_etat:
        dernier_etat, heure_etat = etat, time.time()
    elif time.time() - heure_etat > 2700:
        print("[veille] 45 MINUTES SANS PROGRÈS — les 20 dernières lignes de la "
              "campagne ; si c'est le serving, son log vit au "
              "/content/llama-server.log ; la cellule 5 relance le serving, "
              "la cellule 6 relance la campagne QUI REPREND au checkpoint :")
        print("\\n".join(lignes[-20:]) or "(vide)")
        heure_etat = time.time()'''

CELL7 = '''# CELLULE 7 — LE RETOUR AU COFFRE, 0 CLIC : le zip des pièces au /test,
# RECOPÉ byte-byte par relecture.
import glob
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
NOM_ZIP = f"TRIADE_cout_w32_{FAMILLE}_preuves.zip"
pieces = glob.glob("/content/resultats-jambe-e-*.json") + glob.glob("/content/journal-jambe-e-*.jsonl") + \\
         glob.glob("/content/gate-jambe-e-*.json") + [
    "/content/empreintes-modele.json", "/content/rapport-poste.txt",
    "/content/horloge-batterie.txt", "/content/campagne.log",
    "/content/llama-server.log"]
with zipfile.ZipFile(f"/content/{NOM_ZIP}", "w", zipfile.ZIP_DEFLATED) as z:
    for p in pieces:
        if pathlib.Path(p).exists():
            z.write(p, pathlib.Path(p).name)
chemin = pathlib.Path("/content") / NOM_ZIP
octets = chemin.read_bytes()
sha_local = hashlib.sha256(octets).hexdigest()

tok = jeton_relais()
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

req = urllib.request.Request(
    f"https://www.googleapis.com/drive/v3/files/{id_fichier}?alt=media",
    headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req, timeout=300) as r:
    relu = r.read()
if hashlib.sha256(relu).hexdigest() != sha_local:
    raise SystemExit("RETOUR-DIVERGENT — le refus nommé.")
print("[retour] RECOPÉ byte-byte VERT — l'étape de vérification (le rejeu au "
      "second serving) au notebook du maître, la recomposition au bac")
print(f"[horloge] retour : {time.time() - T0_RETOUR:.1f} s")'''

CELL8 = '''# CELLULE 8 — LE BILAN : le tableau de l'horloge, la lecture de la cible, le
# serving tué, le run clos.
import glob
import json
import pathlib
import subprocess

journal = glob.glob("/content/journal-jambe-e-*.jsonl")
resultats = glob.glob("/content/resultats-jambe-e-*.json")

if journal:
    lignes = [json.loads(x) for x in pathlib.Path(journal[0]).read_text(encoding="utf-8").splitlines() if x.strip()]
    pt = sum(l.get("prompt_tokens", 0) for l in lignes)
    ct = sum(l.get("completion_tokens", 0) for l in lignes)
    cache = sum(l.get("cached_tokens", 0) for l in lignes if l.get("cached_tokens"))
    print(f"[bilan] {len(lignes)} appels · prompt {pt:,} · completion {ct:,} · "
          f"cached {cache:,} (le usage natif)")
if resultats:
    res = json.loads(pathlib.Path(resultats[0]).read_text(encoding="utf-8"))
    print(f"[bilan] {res['agregat']['verts']}/18 vertes · nominal "
          f"{res['agregat']['amorti_nominal']} · effectif "
          f"{res['agregat']['amorti_effectif']} · LA CIBLE : "
          f"{res['verdict_cible']}")
    print(f"[bilan] {res['lecture']}")
try:
    pid = int(pathlib.Path("/content/llama-server.pid").read_text().strip())
    subprocess.run(["kill", "-9", str(pid)], capture_output=True)
    print("[bilan] le serving TUÉ — le run clos")
except Exception:
    pass
print("[bilan] la famille suivante : changer FAMILLE à la cellule 1 puis « Tout "
      "exécuter » — les trois familles, une par run")'''

CELLS_AVEUGLE = [
    md(TITRE.format(nom="LA COPIE AVEUGLE (le dépôt public — aucun identifiant)")),
    md("## 1 · LE POSTE — le verdict de l'environnement + les paramètres (UNE FAMILLE PAR RUN)"),
    code(CELL1),
    md("## 2 · LES DÉPENDANCES — huggingface_hub + llguidance 1.9.1 + tokenizers"),
    code(CELL2),
    md("## 3 · LES DEUX KITS AU COFFRE — 0 clic : le kit W31 v2 D'ABORD, le kit COUT ENSUITE"),
    code(cell3(None)),
    md("## 4 · LE GGUF + LA PIÈCE LORA + LE TOKENIZER AU MASQUE — les empreintes"),
    code(CELL4),
    md("## 5 · LE SERVING — les pièces prébattues + LA PORTE DE PAROLE + le --cache-reuse"),
    code(CELL5),
    md("## 6 · LA JAMBE e DÉTACHÉE — le gate aux deux sondes, les 18 tâches"),
    code(CELL6),
    code(CELL6BIS),
    md("## 7 · LE RETOUR AU COFFRE — 0 clic : le zip de preuves au /test, recoupé"),
    code(CELL7),
    md("## 8 · LE BILAN — la lecture de la cible, le serving tué, le run clos"),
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


ecrire(ICI / "Campagne-Cout-W32-AVEUGLE.ipynb", CELLS_AVEUGLE)

creds = json.loads(pathlib.Path(
    "/home/z/my-project/work/tokens/oauth_token_relais.json").read_text())
identifiants = (creds["client_id"], creds["client_secret"], creds["refresh_token"])
cellules_vivantes = list(CELLS_AVEUGLE)
cellules_vivantes[0] = md(TITRE.format(
    nom="LA COPIE VIVANTE (au /livrables du coffre — le relais embarqué)"))
cellules_vivantes[6] = code(cell3(identifiants))
ecrire("/tmp/Campagne-Cout-W32-VIVANTE.ipynb", cellules_vivantes)
print("la VIVANTE à /tmp (l'envoi au /livrables suit — jamais au dépôt)")
