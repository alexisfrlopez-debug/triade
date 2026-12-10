#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE BATISSEUR DU NOTEBOOK v1071 (Entrainement-Colab-v1071-RLVR-VIVANTE.ipynb).

v1071 : le notebook v107 PORTÉ aux leçons du premier run vivant (l'amendement
AMENDEMENT-V1071-RLVR-RUNTIME.md — les réparations d'implémentation, le plan
gelé inchangé) : triade_rlvr.py épinglé au sha v1071, LE VEILLEUR porté à la
pièce vide, LA GÉNÉALOGIE porte sa dépendance gguf.

La chaîne du plan gelé § 6 : la route coffre du v1066 (le jeton relais, le kit
v102, la pièce lora) + LA GÉNÉALOGIE (la pièce F16 → le répertoire PEFT) + LES
SCRIPTS (les QUATRE byte-byte dont triade_train.py LA MACHINERIE + triade_rlvr.py
L'AMENDEMENT AJOUTÉ + lanceur.sh LE SÉQUENCEUR ÉVOLUÉ) + LE VEILLEUR + LE
LANCEMENT + LA VIGIE + LA BATTERIE v108 (le serving POST-RLVR + la campagne + la
comparaison aux TROIS lignes)."""
import hashlib
import json
import pathlib

ICI = pathlib.Path("/home/z/my-project/v107")
NB1066 = json.loads((ICI / "TRIADE-ENTRAINEMENT-MANUEL-v1066.ipynb").read_text(encoding="utf-8"))
NB1067 = json.loads((ICI / "Campagne-Colab-v1067-BATTERIE-POST.ipynb").read_text(encoding="utf-8"))


def cellule(i):
    return "".join(NB1066["cells"][i]["source"])


def cellule_bat(i):
    return "".join(NB1067["cells"][i]["source"])


SHA_LANCEUR_V107 = "4b616c8ca8d8e4c2566d2426759853000bc7b08155ebf52e4f1a6c58e234d121"
# v1071 (l'amendement V1071 § 1 : les trois leçons de la recoupe généalogique —
# la clé runtime au nom d'adaptateur, le défaut croisé de dispositifs, le canari
# à la tâche enveloppée) ; la recoupe épinglée au sha v1071.
SHA_RLVR = "7df138cf2f1729367da54321f4d281db8bb685b5e5c69d426d4972f555b2f75b"

cells = []


def md(src):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": src.splitlines(keepends=True)})


def code(src):
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                  "outputs": [], "source": src.splitlines(keepends=True)})


# ---------------------------------------------------------------------------
md("""# TRIADE — L'ÉTAPE RLVR AU COLAB (v1071 — la boucle au juge, le plan GELÉ)

**LE PLAN GELÉ : PLAN-V107-RLVR.md (sha256
f9de8914e851fc950cc60a809833c82d4650507a6baa0f2b0fc8d493e6c33d21, le commit git
b60ae23359 AVANT toute mesure — la loi du projet : le plan gelé d'abord, les
cibles pré-inscrites JAMAIS re-tirées).** La chaîne § 6 : (1) le gel ✤ FAIT au
labo ; (2) LE KIT v107 (les onze pièces du v1063 byte-byte + l'amendement + le
plan) ; (3) LE NOTEBOOK — le présent ; (4) LE RUN (le maître au compte du GPU
gratifuit OU le pilote du bac — la voie éprouvée à la batterie POST) ; (5) LA
BATTERIE v108 (le même instrument kit v102 INTACT, la comparaison aux TROIS
lignes) ; (6) LA CONSIGNATION.

**L'OBJET (le plan gelé § 1)** : pousser le modèle entraîné (le run v1066 —
adapter-dpo-v1, publié au repo aleksickx) AU-DELÀ de la ligne qu'il mesure :
la batterie POST a tenu LA LIGNE EXACTE DE LA PRÉ (17/18 · 14/18 · 64/128) —
l'affinage a appris la NOTATION sans déplacer les lignes. **LES DEUX SOMMETS
(§ 2)** : CIB-ADD-STRUC ≥ 15/18 (la ligne 14/18 — les pointeurs 02/05/07/13
refusés : l'immédiat rendu en CHAÎNE au lieu de l'ENTIER, FORME-INVALIDE le
refus nommé) · CIB-EDIT-AMORTI ≤ 150 (la ligne 539,8).

**LA RECETTE (§ 3)** : générer → juger → récompenser la réponse conforme AU
SCHEMA ; le juge = le harnais de la batterie lui-même (le kit v102) ; la base =
le continu adapter-dpo-v1 ; le corpus = les 18 AJOUTER + les 18 ÉDITER (l'overlap
NOMMÉ) ; lr 1,5e-5 cosinus, lot 1×4, la perte sur la réponse seule, le pas court.

**L'ORDRE DU NOTEBOOK** : le bord → la route coffre (relais + kit + pièce) → LA
GÉNÉALOGIE → les scripts → la recoupe → le jeton HF (optionnel) → le veilleur →
le lancement → la vigie → **LA BATTERIE v108** (le serving POST-RLVR, la
campagne, le retour + la comparaison aux trois lignes) → le bilan.
""")

md("## 1 · LE BORD — le GPU, la RAM, le disque (la mesure AVANT la marche)")

code("""# LE BORD — le GPU, la RAM, le disque (la mesure AVANT la marche, jamais supposée)
import pathlib, re, subprocess

for d in ("/content/triade-out", "/content/logs"):
    pathlib.Path(d).mkdir(parents=True, exist_ok=True)

r = subprocess.run(["nvidia-smi"], capture_output=True, text=True)
print(r.stdout[:1200])
if r.returncode != 0:
    raise SystemExit("BORD-ROUGE : aucun GPU vu — Runtime -> Changer le type d'exécution -> T4 GPU, "
                     "PUIS tout relancer depuis cette cellule")
gpu = re.search(r"(Tesla T4|T4|A100|L4|V100)", r.stdout)
nom = gpu.group(1) if gpu else "non-lu (voir nvidia-smi ci-dessus)"
print(f"[BORD] GPU : {nom}")
if gpu and gpu.group(1) not in ("Tesla T4", "T4"):
    print("[BORD] NOMMÉ : ce n'est pas un T4 — le budget fut mesuré au T4 ; "
          "un GPU plus large passe, un plus petit refusera (l'écart serait nommé par le script)")
for l in subprocess.run(["free", "-g"], capture_output=True, text=True).stdout.splitlines()[:2]:
    print(l)
libre = int(subprocess.run(["df", "--output=avail", "-B1G", "/content"],
                           capture_output=True, text=True).stdout.splitlines()[-1])
note = "  — DISQUE-SERRÉ nommé (< 55 Gio) : le nettoyage entre étapes s'annonce" if libre < 55 else ""
print(f"[BORD] disque libre : {libre} Gio{note}")
print("[BORD] les dossiers posés : /content/triade-out, /content/logs")
print(\"\"\"
[BORD] LE BUDGET DU RUN v107 (estimé au labo sur le vécu v1066 — la mesure seule dira) :
  ETAPE-0 dépendances ........... ~3 min (le juge en plus : keystone, capstone, llguidance)
  le modèle de base (anonyme) .... ~15-19 min (moindres avec le jeton HF)
  ETAPE-2 L'ÉTAPE RLVR ........... ~1-2 h au T4 (la génération 36 tâches × 2 rondes × K=4
                                   au gré + les pas courts : 2 époques SFT + 1 époque DPO)
  ETAPE-2B la pièce + le coffre ... ~3-5 min (la conversion GGUF + le /test)
  LA BATTERIE v108 ............... ~30-60 min (le serving + la campagne : la 105 courut 2,4 min)
[BORD] LA FENÊTRE GPU : la coupe vécue le 28/11 — ~2 h 52 (T4 gratuit, Colab ne la promet pas).
[BORD] CE QUE LE v107 Y OPPOSE : LE VEILLEUR porte CHAQUE pièce close au Drive au fil du run ;
  les marqueurs FAIT ne sont crus que SI LEUR PIÈCE est au bord (LA REPRISE finit le travail).\"\"\")""")

md("""## 2 · LA ROUTE COFFRE — le jeton relais + LE KIT v102 (le juge) + LA PIÈCE LORA (la base)

Le compte Colab du GPU gratuit est un AUTRE compte Google : AUCUN montage Drive,
aucune fenêtre d'autorisation — le jeton relais (oauth_token_relais.json, extrait
du zip de passation au coffre) porte la route. Le kit v102 est tiré du /livrables
à l'ID épinglé, recoupé sha256 byte-byte ; LA PIÈCE (adapter-dpo-v1-lora.gguf, le
F16 EXACT de l'adaptateur final du run v1066) est tirée du /test à l'ID épinglé,
recoupée byte-byte — la génalogie la portera au répertoire PEFT (cellule suivante).""")

code("""# LA ROUTE COFFRE — le jeton relais + LE KIT v102 + LA PIÈCE LORA (fail-closed)
import hashlib
import json
import pathlib
import shutil
import time
import urllib.parse
import urllib.request
import zipfile

P = pathlib.Path("/content/oauth_token_relais.json")
if not P.exists():
    from google.colab import files
    print("[route] le sélecteur s'ouvre : déposez oauth_token_relais.json")
    print("        (extrait du zip de passation au coffre : passation-cron-20261128 /")
    print("         triade-bac-20261128.zip / triade/oauth_token_relais.json)")
    recus = files.upload()
    if "oauth_token_relais.json" not in recus:
        raise SystemExit("ROUTE-ROUGE : déposez exactement oauth_token_relais.json, pas une autre pièce")
    P.write_bytes(recus["oauth_token_relais.json"])

relais = json.loads(P.read_text())
for champ in ("client_id", "client_secret", "refresh_token", "token_uri"):
    if champ not in relais:
        raise SystemExit(f"ROUTE-ROUGE : la pièce manque le champ {champ} — "
                         "déposez le VRAI oauth_token_relais.json.")


def jeton_relais(essais=3):
    data = urllib.parse.urlencode({
        "client_id": relais["client_id"], "client_secret": relais["client_secret"],
        "refresh_token": relais["refresh_token"], "grant_type": "refresh_token"}).encode()
    derniere = None
    for i in range(essais):
        try:
            req = urllib.request.Request(relais["token_uri"], data=data)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())["access_token"]
        except Exception as e:
            derniere = e
            time.sleep(10)
    raise SystemExit(f"JETON-ROUGE : le relais n'a pas donné son jeton ({derniere})")


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for m in iter(lambda: f.read(1 << 20), b""):
            h.update(m)
    return h.hexdigest()


def tire_du_coffre(tok, id_drive, nom, sha_attendu, taille_attendue=None):
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{id_drive}?alt=media",
        headers={"Authorization": f"Bearer {tok}"})
    dest = pathlib.Path("/content") / nom
    with urllib.request.urlopen(req, timeout=600) as r, open(dest, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        vu = 0
        while True:
            m = r.read(1 << 20)
            if not m:
                break
            f.write(m)
            vu += len(m)
            if total:
                print(f"[route] {nom} : {100 * vu // total} %", end="\\r")
    print()
    emp = sha256f(dest)
    print(f"[route] {nom} tiré : {dest.stat().st_size} o · sha256 {emp[:16]}…")
    if emp != sha_attendu or (taille_attendue and dest.stat().st_size != taille_attendue):
        raise SystemExit(f"PIÈCE-DIVERGENTE : {nom} — l'empreinte ne recoupe pas l'épinglé "
                         "(fail-closed, la marche ne court pas).")
    print(f"[route] {nom} recoupé VERT — byte-byte l'épinglé.")
    return dest


print("[route] LE JETON RELAIS se frappe — aucune fenêtre, aucun clic.")
tok = jeton_relais()

# 1 · LE KIT v102 — LE JUGE (l'instrument INTACT, byte-byte la 105 et la POST v1067)
NOM_KIT = "TRIADE_kit_campagne_poste_v102.zip"
SHA_KIT = "60962d74a06476b5746112d66ac94edfdf5f8b19d475cda30f5efe7e05d431b7"
ID_KIT = "1eEBGMND8d9pB2-41ybyXmoNpTdg-pkRz"
if not (pathlib.Path("/content") / NOM_KIT).exists():
    tire_du_coffre(tok, ID_KIT, NOM_KIT, SHA_KIT)
if not pathlib.Path("/content/kit/moteur_campagne.py").exists():
    with zipfile.ZipFile(pathlib.Path("/content") / NOM_KIT) as z:
        z.extractall("/content/kit")
print(f"[route] le kit v102 extrait à /content/kit : "
      f"{len([p for p in pathlib.Path('/content/kit').rglob('*') if p.is_file()])} pièces "
      "(le juge D264 INTACT à 9fc325e2… — recoupé au chargement par triade_rlvr.py même).")

# 2 · LA PIÈCE LORA — LA BASE (le F16 EXACT de l'adaptateur final du run v1066)
NOM_LORA = "adapter-dpo-v1-lora.gguf"
SHA_LORA = "db257b09b93a97de1711686d859988bc7d162bdd8f321297be0f5f7da25cda73"
ID_LORA = "18I26I5ujwGp0kqC-ZRs85dbsp0bC8DeQ"
if not (pathlib.Path("/content") / NOM_LORA).exists():
    tire_du_coffre(tok, ID_LORA, NOM_LORA, SHA_LORA, 80767776)
print("[route] LA PIÈCE au bord : l'échelle vit au runtime (α 32 / r 16 = 2,0, LA MÊME")
print("        QUE LA FUSION — jamais cuite dans les poids).")
print("[route] LA ROUTE COFFRE EST CLOSE.")

""")
md("""## 3 · LA GÉNÉALOGIE — la pièce F16 → le répertoire PEFT (le continu, AVANT le lancement)

La base du RLVR (le plan gelé § 3) : **adapter-dpo-v1 — le continu, PAS la base
nue**. Le répertoire PEFT ne vivait qu'au bord perdu du run v1066 ; la pièce
consignée est le F16 EXACT (392 tenseurs). La conversion inverse est PURE DE
FORMAT : les valeurs F16 exactes montées au fp32 (les maîtres de
l'optimiseur — le terrain.12), l'échelle vivant AU RUNTIME (jamais cuite).
Six témoins relus du safetensors ÉCRIT et confrontés au GGUF — byte-byte.""")

code("""# LA GÉNÉALOGIE — la pièce F16 → adapter-dpo-v1/ (numpy pur, aucun torch requis ;
# le garde __main__ vit au noyau du notebook — main() y court)
""" + (ICI / "genealogie_v107.py").read_text(encoding="utf-8"))

md("""## 4 · LES SCRIPTS — les QUATRE byte-byte + L'ÉTAPE RLVR (l'amendement AJOUTÉ)

triade_train.py (LA MACHINERIE : enveloppe, logp_completion, boucle_pas, le
calendrier — importée par triade_rlvr.py), triade_fusion_gguf.py et
triade_coffre.py demeurent BYTE-BYTE le v1063/v1066 ; **triade_rlvr.py** est
L'ÉTAPE AJOUTÉE (AMENDEMENT-V107-RLVR.md) ; **lanceur.sh** est LE SÉQUENCEUR
ÉVOLUÉ (le précédent v1065 : « le séquenceur SEUL évolue » — les changements
nommés : les deps du juge, l'ETAPE-2 = RLVR, l'ETAPE-2B la pièce au /test, la
fusion ABSENTE à la commande du maître, le zip des pièces RLVR).""")

code(cellule(9))      # %%writefile /content/triade_train.py — BYTE-BYTE
code(cellule(10))     # %%writefile /content/triade_fusion_gguf.py — BYTE-BYTE
code(cellule(11))     # %%writefile /content/triade_coffre.py — BYTE-BYTE
code((ICI / "lanceur_v107.sh").read_text(encoding="utf-8"))
code("%%writefile /content/triade_rlvr.py\n" + (ICI / "triade_rlvr.py").read_text(encoding="utf-8"))

code("""# LA RECOUPE DES SCRIPTS — les sha256, fail-closed (l'écart d'un octet nommé)
# v107 : triade_train/fusion/coffre BYTE-BYTE le v1063/v1066 (sha inchangés) ;
# triade_rlvr.py EST L'ÉTAPE AJOUTÉE ; lanceur.sh EST LE SÉQUENCEUR ÉVOLUÉ
# (l'amendement nomme les changements — les sha neufs épinglés ci-dessous).
import hashlib, os, pathlib

attendus = {
    "/content/triade_train.py":       "9693580ad795b061bc873e816b93051e9e87cfedf707c308b665a64f6a933ea5",
    "/content/triade_fusion_gguf.py": "349b0d9509b26b27faea00e85d22d71428771dbb81328458c5eb53d38ad4e42b",
    "/content/triade_coffre.py":      "c2c405b1d42ea4757ab76c7abb81e7aeb10fc996287f781d5fc88489cdb46033",
    "/content/lanceur.sh":            \"""" + SHA_LANCEUR_V107 + """\",
    "/content/triade_rlvr.py":        \"""" + SHA_RLVR + """\",
}
for chemin, empreinte in attendus.items():
    octets = pathlib.Path(chemin).read_bytes()
    if chemin.endswith("lanceur.sh"):
        lignes = octets.decode("utf-8").split("\\n")
        if lignes and lignes[0].startswith("%%writefile"):
            octets = "\\n".join(lignes[1:]).encode("utf-8")
    mesure = hashlib.sha256(octets).hexdigest()
    if mesure != empreinte:
        raise SystemExit(f"SCRIPT-ROUGE : {chemin} diverge\\n  attendu {empreinte}\\n  mesuré {mesure}")
    print(f"  {pathlib.Path(chemin).name:24s} VERT  {len(octets):>6} o")
os.chmod("/content/lanceur.sh", 0o755)
print("[SCRIPTS] les CINQ recoupés VERT — lanceur.sh rendu exécutable")""")

md("## 5 · LE JETON HUGGINGFACE (optionnel — le modèle téléchargé authentifié)")
code(cellule(17))

md("""## 6 · LE VEILLEUR DE SAUVEGARDE — le téléversement au coffre AU FIL DU RUN

**v1071 (l'amendement § 4)** : LA PIÈCE VIDE est portée désormais (les marqueurs
ETAPE de zéro octet montaient JAMAIS — la session resumable close SANS CORPS,
`Content-Range: bytes */0`, mesuré contre le vrai dossier).""")
code("%%writefile /content/veilleur.py\n" + (ICI / "stage" / "veilleur.py").read_text(encoding="utf-8"))
code(cellule(20))

md("""## 7 · LE LANCEMENT — le bash naît détaché (CUDA-vierge par construction)""")
code("""# LE LANCEMENT — le lanceur naît À LA MAIN (bash détaché, nohup sémantique, journal au parent)
import os, pathlib, subprocess, time

RELANCE_FORCEE = False   # <- True SEULEMENT pour tuer un run vivant / rouvrir une marche close
OUT = pathlib.Path("/content/triade-out"); OUT.mkdir(parents=True, exist_ok=True)
PID = OUT / "PID"

if PID.exists():
    try:
        pid = int(PID.read_text().strip()); os.kill(pid, 0)
        if not RELANCE_FORCEE:
            raise SystemExit(f"LANCÉ-DÉJÀ : le lanceur {pid} VIT — suivez-le à la cellule VIGIE ; "
                             "pour le tuer et reprendre depuis zéro : RELANCE_FORCEE = True")
        print(f"[LANCÉ] le lanceur {pid} vivant tué (relance forcée)")
    except (ProcessLookupError, ValueError):
        pass                                    # le PID est mort — la reprise suit
if (OUT / "ETAPE-4-FAIT").exists() and not RELANCE_FORCEE:
    raise SystemExit("MARCHE-DÉJÀ-CLOSE : ETAPE-4-FAIT présent — LA BATTERIE v108 suit "
                     "(la cellule LE SERVING POST-RLVR) ; pour TOUT relancer : RELANCE_FORCEE = True")

# le filet du labo : aucuns restes d'un run mort
subprocess.run(["bash", "-c", "pkill -f 'triade_rlvr.py' ; pkill -f 'triade_train.py' ; pkill -f 'lanceur.sh' ; true"])
time.sleep(5)

# LE TRI DES MARQUEURS : un marqueur FAIT n'est cru que SI SA PIÈCE est au bord —
# LA REPRISE les a restaurés du Drive ; un run mort sans pièces ne saute rien sur parole
continu = (OUT / "adapter-dpo-v1").is_dir() and (OUT / "adapter-dpo-v1" / "adapter_model.safetensors").exists()
rlvr = (OUT / "adapter-rlvr-v1").is_dir()
piece = (OUT / "adapter-rlvr-v1-lora.gguf").exists()
conf = (OUT / "config-entrainement-v1.json").exists()
for m in sorted(OUT.glob("ETAPE-*")):
    nom = m.name
    detruit = False
    if nom == "ETAPE-0-FAIT" and not conf:
        m.unlink(); detruit = True
    if nom == "ETAPE-1-FAIT" and not conf:
        m.unlink(); detruit = True
    if nom == "ETAPE-2-FAIT" and not rlvr:
        m.unlink(); detruit = True
    if nom == "ETAPE-2B-FAIT" and not (piece and (OUT / "coffre-manifeste-gguf-v1.json").exists()):
        m.unlink(); detruit = True
    if nom.endswith("ROUGE"):
        m.unlink(); detruit = True
    if detruit:
        print(f"[LANCÉ] le marqueur {nom} DÉTRUIT — sa pièce est absente au bord (l'écart nommé)")
if not continu:
    raise SystemExit("GÉNÉALOGIE-ABSENTE : adapter-dpo-v1 n'est pas au bord — la cellule LA "
                     "GÉNÉALOGIE d'abord (le continu, PAS la base nue — le plan gelé § 3)")
if rlvr and piece:
    print("[LANCÉ] la REPRISE tenue : l'adaptateur RLVR ET la pièce au bord — l'entraînement SAUTÉ ;")
    print("        l'ETAPE-4 (les petites au coffre) puis LA BATTERIE v108 restent seules")
elif rlvr:
    print("[LANCÉ] la REPRISE tenue : l'adaptateur RLVR au bord, la pièce absente — l'ETAPE-2B seule")
    print("        va courir (la conversion GGUF + le /test : ~3-5 min)")
else:
    print("[LANCÉ] le plan : l'étape RLVR complète (~1-2 h au T4) + la pièce + le coffre ;")
    print("        LA BATTERIE v108 suit au même bord (la cellule LE SERVING POST-RLVR)")

journal = open("/content/lanceur.log", "w")
p = subprocess.Popen(["bash", "/content/lanceur.sh"], stdout=journal, stderr=subprocess.STDOUT,
                     start_new_session=True, cwd="/content")
PID.write_text(str(p.pid))
print(f"[LANCÉ] pid {p.pid} — bash /content/lanceur.sh détaché (il survit au noyau du notebook)")
print("[LANCÉ] le journal : /content/lanceur.log · les marqueurs : /content/triade-out/ETAPE-*")
print("[LANCÉ] la VIGIE suit (cellule suivante) — ETAPE-0 ~3 min, ETAPE-2 ~1-2 h au T4")""")

code("""# LA VIGIE — le sondage du bord : le run, la sauvegarde ET le chrono (v107)
import pathlib, subprocess, time

OUT = pathlib.Path("/content/triade-out")
JOURNAL = pathlib.Path("/content/lanceur.log")
SAUVEGARDE = pathlib.Path("/content/sauvegarde.log")
PIDF = OUT / "PID"
VIGIE_HEURES = 4.0   # la garde (le run entier : ~1-2 h au T4)
TICK = 30            # les secondes entre deux sondes
ALERTE_FENETRE = 2.5 * 3600   # 2 h 30 : la fenêtre T4 gratuite coupe souvent vers ~3 h (2 h 52 vécus)

derniere = None
battement = 0
print(f"[VIGIE] la garde ouverte ({VIGIE_HEURES} h, sonde toutes les {TICK} s) — "
      "Ctrl+C sort la garde, la marche continue au bord")

def sonde():
    marqueurs = tuple(sorted(p.name for p in OUT.iterdir())) if OUT.exists() else ()
    lignes = JOURNAL.read_text(errors="replace").splitlines() if JOURNAL.exists() else []
    return "\\n".join(lignes[-14:]), len(lignes), marqueurs

def chrono_lancement():
    try:
        dt = time.time() - PIDF.stat().st_mtime
        return f"{int(dt // 3600)}h{int((dt % 3600) // 60):02d}"
    except OSError:
        return "?"

def etat_sauvegarde():
    if SAUVEGARDE.exists():
        ls = SAUVEGARDE.read_text(errors="replace").splitlines()
        return " | ".join(ls[-3:]) if ls else "journal ouvert, aucune pièce close encore"
    return "AUCUN journal (le veilleur est-il ouvert ? — la cellule LE VEILLEUR)"

t_debut = time.time()
alerte_donnee = False
while time.time() - t_debut < VIGIE_HEURES * 3600:
    texte, n, marqueurs = sonde()
    if (texte, n, marqueurs) != derniere:
        derniere = (texte, n, marqueurs); battement = 0
        g = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,utilization.gpu",
                            "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
        print(f"\\n[VIGIE {time.strftime('%H:%M:%S')}] {n} lignes au journal · GPU {g}")
        print(f"  le lancement : {chrono_lancement()} — la sauvegarde : {etat_sauvegarde()}")
        print("  marqueurs :", " ".join(marqueurs) or "(aucun)")
        if texte:
            print("  " + texte.replace("\\n", "\\n  "))
    if any(m in ("ETAPE-4-FAIT", "ETAPE-2B-FAIT") for m in marqueurs):
        print("\\n[VIGIE] LA MARCHE EST CLOSE — le marqueur est là ; LA BATTERIE v108 suit "
              "(la cellule LE SERVING POST-RLVR)")
        break
    rouges = [m for m in marqueurs if m.endswith("ROUGE")]
    if rouges:
        print(f"\\n[VIGIE] LE ROUGE NOMMÉ : {rouges} — la marche s'est arrêtée (fail-closed) ; "
              "les dernières lignes :")
        print((JOURNAL.read_text(errors="replace") if JOURNAL.exists() else "")[-3000:])
        break
    if not alerte_donnee and PIDF.exists() and (time.time() - PIDF.stat().st_mtime) > ALERTE_FENETRE \\
            and not any(m == "ETAPE-2-FAIT" for m in marqueurs):
        alerte_donnee = True
        print("\\n[VIGIE] LA FENÊTRE nommée : le run approche les ~3 h où le T4 gratuit a coupé le 28/11,")
        print("        et l'ETAPE-2 n'est pas close. RIEN NE SE PERD : le veilleur porte chaque pièce close")
        print("        au coffre (route relais) — LA REPRISE (une nouvelle session) finira le travail.")
    if battement >= 20:
        battement = 0
        print(f"[VIGIE {time.strftime('%H:%M:%S')}] en marche — {n} lignes au journal")
    battement += 1
    time.sleep(TICK)
else:
    print(f"[VIGIE] la garde close ({VIGIE_HEURES} h) — la marche continue au bord ; "
          "relancez cette cellule pour reprendre la garde")""")

md("""## 8 · LA BATTERIE v108 — le serving POST-RLVR (la même loi que la POST v1067)

**LE PLAN GELÉ § 4 : LA COMPARAISON — la ligne de référence = LA POST v1067
(17/18 · 14/18 · 64/128) — AUCUNE re-mesure de la ligne, la loi du plan.** Le
serving : bartowski Q6_K (BYTE-BYTE la 105 et la POST) + **le --lora de LA
PIÈCE v107** (adapter-rlvr-v1-lora.gguf, tirée AU COFFRE — la loi du plan § 4 :
l'œuvre téléversée avant l'éval — l'ETAPE-2B l'y a portée, l'ID vit au
manifeste du retour) ; l'échelle vit au runtime (α 32 / r 16 = 2,0, LA MÊME que
la fusion — JAMAIS --lora-scaled).""")

code("""# LE SERVING POST-RLVR (v108 — la cellule du v1067 portée à la pièce v107) :
# le GGUF Q6_K de bartowski BYTE-BYTE la 105/POST, AU --lora de LA PIÈCE v107
# tirée du /test du coffre À L'ID DU MANIFESTE (l'ETAPE-2B l'y a portée — la loi
# du plan gelé § 4 : l'œuvre téléversée AVANT l'éval), recoupée sha256 byte-byte.
import json
import os
import pathlib
import socket
import subprocess
import time
import urllib.parse
import urllib.request
import zipfile

OUT = pathlib.Path("/content/triade-out")
REPO_GGUF = "bartowski/Qwen2.5-Coder-7B-Instruct-GGUF"
PORTS = [8080, 8081, 8090, 18080, 18081]
LORA = pathlib.Path("/content/adapter-rlvr-v1-lora.gguf")
DOS_LLAMA = pathlib.Path("/content/llama")
CHEMIN_ENDPOINT = pathlib.Path("/content/endpoint_serving.txt")


def gpu_presente():
    try:
        import torch
        return torch.cuda.is_available()
    except Exception:
        return False


GPU = gpu_presente()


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


def choisi_le_port(apres=None):
    for p in PORTS:
        if apres is not None and p <= apres:
            continue
        if port_libre(p):
            return p
    return None


def menage_des_orphelins():
    r = subprocess.run(["pkill", "-9", "-f", "llama-server"], capture_output=True)
    tue = r.returncode == 0
    if tue:
        time.sleep(2)
    return tue


def asset_de_la_release():
    try:
        with urllib.request.urlopen(
                "https://api.github.com/repos/ggml-org/llama.cpp/releases?per_page=12",
                timeout=30) as r:
            releases = json.loads(r.read().decode("utf-8"))
    except Exception as e:
        print(f"[serving] l'API des releases a manqué ({e.__class__.__name__}) — la SOURCE prend le relais.")
        return None
    for rel in releases:
        nu, bins_cuda, cudarts = None, [], []
        for a in rel["assets"]:
            n = a["name"].lower()
            if "ubuntu" not in n or "x64" not in n or not n.endswith((".zip", ".tar.gz")):
                continue
            exclus = ("arm64", "s390x", "vulkan", "rocm", "sycl", "openvino", "opencl")
            if any(x in n for x in exclus):
                continue
            if n.startswith("cudart-") and "cuda" in n:
                cudarts.append(a)
            elif "cuda" in n and n.startswith("llama-") and "-bin-ubuntu-cuda-" in n:
                bins_cuda.append(a)
            elif "cuda" not in n and not n.startswith("cudart-"):
                nu = a
        if GPU and bins_cuda:
            bin_ = next((a for a in bins_cuda if "cuda-12" in a["name"].lower()), bins_cuda[0])
            lib = next((a for a in cudarts if "cuda-12" in a["name"].lower()),
                       cudarts[0] if cudarts else None)
            return rel["tag_name"], bin_, lib
        if not GPU and nu is not None:
            return rel["tag_name"], nu, None
    return None


def extrais():
    tag_asset = asset_de_la_release()
    if tag_asset is None:
        return None
    tag, asset, asset_lib = tag_asset
    print(f"[serving] la release prébattue {tag} : {asset['name']} "
          f"({asset['size'] / 2**20:.0f} Mio)"
          + (f" + le cudart {asset_lib['name']} ({asset_lib['size'] / 2**20:.0f} Mio)"
             if asset_lib else ""))
    for ass in (asset, asset_lib):
        if ass is None:
            continue
        archive = pathlib.Path("/content") / ass["name"]
        if archive.exists():
            archive.unlink()
        urllib.request.urlretrieve(ass["browser_download_url"], archive)
        if ass["name"].endswith(".zip"):
            with zipfile.ZipFile(archive) as z:
                z.extractall(DOS_LLAMA if ass is asset else DOS_LLAMA / "cudart")
        else:
            import tarfile
            with tarfile.open(archive) as t:
                try:
                    t.extractall(DOS_LLAMA if ass is asset else DOS_LLAMA / "cudart", filter="data")
                except TypeError:
                    t.extractall(DOS_LLAMA if ass is asset else DOS_LLAMA / "cudart")
    trouves = list(DOS_LLAMA.rglob("llama-server"))
    return trouves[0] if trouves else None


def compile_la_source():
    print("[serving] la compilation depuis la source — LE CHANTIER QUI PARLE "
          "(5-15 min aux vCPU du poste ; chaque ligne ci-dessous).")
    commande = ("git clone --depth 1 https://github.com/ggml-org/llama.cpp /content/llama.cpp && "
                "cmake -S /content/llama.cpp -B /content/llama.cpp/build"
                + (" -DGGML_CUDA=ON" if GPU else "") + " && "
                "cmake --build /content/llama.cpp/build --config Release "
                "--target llama-server -j$(nproc)")
    debut = time.time()
    proc = subprocess.Popen(["bash", "-c", commande], stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, bufsize=1,
                            encoding="utf-8", errors="replace")
    n_lignes = 0
    for ligne in proc.stdout:
        n_lignes += 1
        print(ligne, end="")
    code = proc.wait()
    print(f"[serving] la compilation close : code {code}, {n_lignes} lignes, "
          f"{(time.time() - debut) / 60:.1f} min.")
    if code != 0:
        raise SystemExit(f"[ROUGE] la compilation a échoué (code {code}) — le journal ci-dessus TEL QUEL.")
    return pathlib.Path("/content/llama.cpp/build/bin/llama-server")


def tire_piece_v107():
    \"\"\"LA PIÈCE v107 au /test du coffre, à L'ID DU MANIFESTE du retour (ETAPE-2B),
    recoupée sha256 byte-byte — la loi du plan gelé § 4 (l'œuvre AVANT l'éval).\"\"\"
    if not (OUT / "ETAPE-2B-FAIT").exists():
        raise SystemExit("ORDRE-ROMPU : l'ETAPE-2B n'est pas close — la pièce n'est pas au coffre "
                         "(fail-closed : la batterie ne court pas sur une œuvre non téléversée).")
    man = json.loads((OUT / "coffre-manifeste-gguf-v1.json").read_text(encoding="utf-8"))
    entree = next((e for e in man if e.get("nom") == "adapter-rlvr-v1-lora.gguf"), None)
    if entree is None:
        raise SystemExit(f"MANIFESTE-ROUGE : la pièce v107 absente du manifeste du retour ({man})")
    relais = json.loads(pathlib.Path("/content/oauth_token_relais.json").read_text())
    data = urllib.parse.urlencode({
        "client_id": relais["client_id"], "client_secret": relais["client_secret"],
        "refresh_token": relais["refresh_token"], "grant_type": "refresh_token"}).encode()
    req = urllib.request.Request(relais["token_uri"], data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        tok = json.loads(r.read().decode())["access_token"]
    import hashlib
    h = hashlib.sha256()
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{entree['drive_id']}?alt=media",
        headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=600) as r, open(LORA, "wb") as f:
        vu = 0
        while True:
            m = r.read(1 << 20)
            if not m:
                break
            f.write(m)
            h.update(m)
            vu += len(m)
    empreinte = h.hexdigest()
    print(f"[lora] la pièce v107 tirée du /test du coffre : {LORA} ({vu} o)")
    print(f"[lora] sha256 : {empreinte}")
    if empreinte != entree["sha256"] or vu != entree["taille"]:
        raise SystemExit("LORA-DIVERGENTE : la pièce lue du coffre ne recoupe pas le manifeste — "
                         "la batterie NE COU PAS (fail-closed).")
    print("[lora] l'empreinte recoupée VERT — adapter-rlvr-v1-lora.gguf byte-byte (le manifeste du retour).")
    print("[lora] L'ÉCHELLE VIT AU RUNTIME : alpha 32 / r 16 = 2.0, LA MÊME QUE LA FUSION —")
    print("[lora] le --lora seul la porte ; JAMAIS --lora-scaled (la double échelle serait une faute).")


def lance_serving(binaire, gguf, lora_, port):
    env = dict(os.environ)
    dos_cudart = DOS_LLAMA / "cudart"
    chemins_lib = [str(binaire.parent)]
    for sous in dos_cudart.rglob("*"):
        if sous.is_dir() and (sous / "libcudart.so.12").exists():
            chemins_lib.append(str(sous))
    env["LD_LIBRARY_PATH"] = ":".join(chemins_lib) + (
        ":" + env["LD_LIBRARY_PATH"] if env.get("LD_LIBRARY_PATH") else "")
    args_serving = [str(binaire), "-m", str(gguf), "--lora", str(lora_),
                    "--host", "127.0.0.1", "--port", str(port), "-c", "8192"]
    if GPU:
        args_serving += ["-ngl", "99"]
    journal = open("/content/llama-server.log", "w", encoding="utf-8")
    proc = subprocess.Popen(args_serving, stdout=journal, stderr=subprocess.STDOUT, env=env)
    for _ in range(240):
        time.sleep(5)
        if proc.poll() is not None:
            break
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=10) as r:
                if r.status == 200:
                    journal.close()
                    return proc, True
        except Exception:
            pass
    journal.close()
    return proc, False


def lit_journal():
    try:
        return open("/content/llama-server.log", encoding="utf-8", errors="replace").read()
    except OSError:
        return ""


QUANT = "Q6_K" if GPU else "Q4_K_M"
print(f"[serving] le bord du run : {'GPU' if GPU else 'CPU'} — le GGUF {QUANT} bartowski "
      f"({'6,25 Go' if GPU else '4,68 Go — le plus petit du kit, le seul conseillé au bord CPU'}).")

# 0 · LA PIÈCE v107 (le manifeste du retour — la loi du plan gelé § 4)
if LORA.exists() and LORA.stat().st_size > 80_000_000:
    print("[lora] la pièce v107 vit déjà au poste — même taille, sautée.")
else:
    tire_piece_v107()

# 1 · llama-server : la release prébattie d'abord, la source compilée en repli nommé
binaire = None
if DOS_LLAMA.exists():
    trouves = list(DOS_LLAMA.rglob("llama-server"))
    if trouves:
        binaire = trouves[0]
if binaire is None:
    try:
        binaire = extrais()
    except Exception as e:
        print(f"[serving] le prébâti a manqué ({e.__class__.__name__}) — la SOURCE prend le relais.")
libelle = str(binaire) if binaire is not None else "la SOURCE d'abord"
print(f"[serving] llama-server : {libelle}")

# 2 · le GGUF de la base (le vocabulaire vit au harnais — recoupé au chargement)
from huggingface_hub import hf_hub_download

gguf = hf_hub_download(repo_id=REPO_GGUF, filename=f"Qwen2.5-Coder-7B-Instruct-{QUANT}.gguf")
print(f"[serving] le GGUF {QUANT} : {gguf} "
      f"({pathlib.Path(gguf).stat().st_size / 2**30:.2f} Gio)")

# 3 · l'hygiène du port (le terrain.5) : les orphelins tués, le port LIBRE choisi
if menage_des_orphelins():
    print("[serving] un llama-server orphelin d'un run précédent a été tué (l'hygiène du terrain.5).")
PORT = choisi_le_port()
if PORT is None:
    raise SystemExit(f"PORT-OCCUPÉ : aucun candidat n'est libre ({PORTS}) — "
                     "le journal du poste le dira ; AUCUN serving ne court (fail-closed).")
if PORT != 8080:
    print(f"[serving] le 8080 est occupé au poste — le port libre {PORT} pris (le terrain.5 nommé).")

# 4 · le serving POST-RLVR + la porte de santé ; le triage du terrain.5 reconduit
proc_serving, sain = lance_serving(binaire, gguf, LORA, PORT) if binaire else (None, False)
if not sain and binaire is not None and "couldn't bind" in lit_journal():
    print("[serving] le port a refusé (couldn't bind) — le PRÉBÂTI EST SAIN, c'est le port : "
          "le réessai au port suivant, la source NE compile PAS (le triage du terrain.5).")
    if menage_des_orphelins():
        print("[serving] un second orphelin tué au réessai.")
    PORT = choisi_le_port(apres=PORT) or choisi_le_port()
    if PORT is None:
        raise SystemExit(f"PORT-OCCUPÉ : plus aucun candidat libre ({PORTS}).")
    print(f"[serving] le réessai au port {PORT}.")
    proc_serving, sain = lance_serving(binaire, gguf, LORA, PORT)
if not sain:
    if binaire is not None:
        print("[serving] le prébâti n'est pas sain au poste — le journal TEL QUEL :")
        print(lit_journal()[-1500:], end="")
        print("[serving] la SOURCE prend le relais (le repli NOMMÉ).")
    binaire = compile_la_source()
    if menage_des_orphelins():
        print("[serving] un orphelin tué avant le serving de la source.")
    PORT = choisi_le_port(apres=PORT) or choisi_le_port()
    if PORT is None:
        raise SystemExit("PORT-OCCUPÉ : plus aucun candidat libre après la compilation.")
    proc_serving, sain = lance_serving(binaire, gguf, LORA, PORT)
if not sain:
    print(lit_journal()[-2500:], end="")
    raise SystemExit("[ROUGE] le serving n'est pas sain — le journal ci-dessus TEL QUEL "
                     "(un échec nommé vaut plus qu'un vert muet).")

# 4 bis · LA PORTE DE PAROLE (l'Entrée 451 (c)) : le payload d'essai est celui de
# LA SONDE DU KIT même (moteur_campagne.py, la pièce vivante)
import sys

sys.path.insert(0, "/content/kit")
from moteur_campagne import SONDE_PAYLOAD, enveloppe

essai_corps = json.dumps({"prompt": enveloppe(SONDE_PAYLOAD), "n_predict": 1,
                          "n_probs": 8, "temperature": 0.0,
                          "cache_prompt": True}).encode("utf-8")
req_essai = urllib.request.Request(f"http://127.0.0.1:{PORT}/completion",
                                   data=essai_corps,
                                   headers={"Content-Type": "application/json"})
probs_essai, rep_essai = [], {}
try:
    with urllib.request.urlopen(req_essai, timeout=180) as r:
        rep_essai = json.loads(r.read().decode("utf-8"))
    entree_essai = rep_essai["completion_probabilities"][0]
    probs_essai = (entree_essai.get("probs") or entree_essai.get("top_logprobs") or [])
except Exception as e:
    print(lit_journal()[-1500:], end="")
    raise SystemExit(f"BORD-MUET : la requête d'essai enrobée n'a pas rendu sa parole "
                     f"({e.__class__.__name__}) — la batterie NE COURT PAS.")
if not probs_essai:
    print(lit_journal()[-1500:], end="")
    raise SystemExit("BORD-MUET : la requête d'essai enrobée n'a rendu AUCUNE parole — "
                     "la batterie NE COURT PAS.")
mot_essai = rep_essai["completion_probabilities"][0].get("content", "")
print(f"[serving] LA PORTE DE PAROLE : VERT — le modèle POST-RLVR dit son premier jeton "
      f"« {mot_essai!r} » (la parole est ouverte, la batterie peut courir).")

CHEMIN_ENDPOINT.write_text(f"http://127.0.0.1:{PORT}\\n", encoding="utf-8")
print(f"[serving] http://127.0.0.1:{PORT}/health : VERT — le serving POST-RLVR est vivant "
      f"(bartowski {QUANT} + --lora v107, l'échelle 2.0 au runtime).")
print(f"[serving] l'endpoint PORTÉ au fichier {CHEMIN_ENDPOINT} — la cellule LA BATTERIE le lit.")""")

code("""# LA BATTERIE 0 CLIC : les SIX étapes du plan gelé courent d'un trait (v108 — la
# cellule du v105/v1067 VERBATIM : le journal vit EN DIRECT, l'horloge tient
# chaque étape, un ROUGE ARRÊTE la marche — fail-closed. LE MOTEUR PORTE TOUT le
# poids du geste : la batterie ne fait QUE le lancer et tenir l'horloge.)
import pathlib
import subprocess
import sys
import time

MOTEUR = "/content/kit/moteur_campagne.py"
DOS_MOTEUR = "/content/kit"
CHEMIN_ENDPOINT = pathlib.Path("/content/endpoint_serving.txt")
HORLOGE = pathlib.Path("/content/horloge-batterie.txt")

if not pathlib.Path(MOTEUR).exists():
    raise SystemExit("CLI-ABSENT : aucun /content/kit/moteur_campagne.py — la cellule LA ROUTE COFFRE d'abord.")
if not CHEMIN_ENDPOINT.exists():
    raise SystemExit("CLI-ABSENT : aucun /content/endpoint_serving.txt — la cellule LE SERVING POST-RLVR d'abord.")
endpoint = CHEMIN_ENDPOINT.read_text(encoding="utf-8").strip()
print(f"[batterie] l'endpoint lu du serving : {endpoint}")
GPU_BORD = False
try:
    import torch
    GPU_BORD = torch.cuda.is_available()
except Exception:
    GPU_BORD = False
print(f"[batterie] le bord : {'GPU' if GPU_BORD else 'CPU'} — la campagne y court TELLE QUELLE "
      "(le registre porte le mode B, la mesure, jamais maquillée).")
if GPU_BORD:
    print("[batterie] l'estimation : la 105 courut la campagne en 2,4 min au T4 — le journal vit en direct.")
else:
    print("[batterie] L'ESTIMATION HONNÊTE du bord CPU : PLUSIEURS HEURES (la mesure seule dira) —")
    print("[batterie] le journal vit en direct ci-dessous, NE TOUCHE À RIEN, la session demeure ouverte.")
HORLOGE.write_text("", encoding="utf-8")

ETAPES = [
    ("1 · Vérifier le kit (le manifeste)", ["--verifier-kit"]),
    ("2 · Le gate (la sonde du décodeur client)", ["--gate"]),
    ("3 · LA SONDE DES DEUX ENVELOPPES (l'Entrée 451 — BORD-MUET le refus nommé)",
     ["--sonde-bords", "--mode", "B", "--url", endpoint, "--nprobs", "64"]),
    ("4 · Le canari (la violation ordonnée refusée)",
     ["--canari", "--mode", "B", "--url", endpoint, "--nprobs", "64"]),
    ("5 · LA CAMPAGNE (éditer 18 + ajouter 18 + la seconde famille)",
     ["--campagne", "--mode", "B", "--url", endpoint, "--nprobs", "64"]),
    ("6 · Le zip de preuves", ["--zip"]),
]

for titre, arguments in ETAPES:
    print(f"\\n[batterie] === L'ÉTAPE : {titre} ===", flush=True)
    debut = time.time()
    code = subprocess.call([sys.executable, "-X", "utf8", MOTEUR] + arguments,
                           cwd=DOS_MOTEUR)
    duree = time.time() - debut
    with open(HORLOGE, "a", encoding="utf-8") as f:
        f.write(f"{titre}\\t{duree:.0f}\\n")
    if code != 0:
        raise SystemExit(f"[batterie] ROUGE (code {code}) — {titre}. La marche s'arrête "
                         "(fail-closed) ; le journal TEL QUEL ci-dessus nomme l'écart.")
    print(f"[batterie] VERT — {titre} ({duree / 60:.1f} min)", flush=True)

print("\\n[batterie] LES SIX ÉTAPES VERTES — la cellule LE RETOUR porte le zip au coffre + LA COMPARAISON AUX TROIS LIGNES.")""")

md("""## 9 · LE RETOUR AU COFFRE + LA COMPARAISON AUX TROIS LIGNES

**LA LOI DE LA LECTURE (le plan gelé § 5)** : une cible manquée au v107 sera
consignée MANQUÉE, jamais habillée ; la comparaison aux TROIS lignes (la PRÉ
105 · la POST v1067 · le v107) rendra la mesure lisible d'un coup.""")

code("""# LE RETOUR AU COFFRE + LA COMPARAISON AUX TROIS LIGNES (v108 — la cellule du
# v1067 portée aux TROIS lignes) : le zip de preuves + le rapport du poste
# téléversés au /test du coffre PAR LE JETON RELAIS, PUIS la juxtaposition :
# la PRÉ (la 105 close, l'Entrée 459) · la POST (le v1067, l'Entrée 469) ·
# LE PRÉSENT (le v107) — les verdicts TELS QUELS, les cibles PRÉ-INSCRITES.
import hashlib
import json
import pathlib
import time
import urllib.parse
import urllib.request

ID_TEST = "1KeJIMwpsT7GshcjIJy0Sf8KzsOBjimU0"    # le /test du coffre
DOS_KIT = pathlib.Path("/content/kit")
RAPPORT = pathlib.Path("/content/rapport-poste.txt")
HORLOGE = pathlib.Path("/content/horloge-batterie.txt")
COMPARAISON = pathlib.Path("/content/rapport-comparaison-v108.txt")

# LES TROIS LIGNES CONSIGNÉES (jamais re-mesurées — la loi du plan gelé § 4)
LIGNES = {
    "PRE (la 105 close — l'Entrée 459)": {
        "editer_verts": 17, "editer_mediane": 43, "ajouter_verts": 14,
        "famille_identiques": 64, "md5_t": "64/64", "sha256_k": "0/64"},
    "POST (le v1067 — l'Entrée 469)": {
        "editer_verts": 17, "editer_mediane": 42.5, "ajouter_verts": 14,
        "famille_identiques": 64, "md5_t": "64/64", "sha256_k": "0/64"},
}
# LES CIBLES PRÉ-INSCRITES (le plan gelé § 5 — JAMAIS re-tirées)
CIBLES_V107 = {
    "CIB-ADD-STRUC": "≥ 15/18 vertes à ≤ 3 000 tokens (le sommet du v107)",
    "CIB-EDIT-AMORTI": "≤ 150 tokens natifs par verte",
    "CIB-EDIT-FAISAB (à protéger)": "≥ 15/18 (la ligne 17/18)",
    "LE CANARI": "refusé au masque, fail-closed",
    "LA FAMILLE MD5 T": "64/64 (la dérivation exacte tenue)",
}


def sha256f(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for morceau in iter(lambda: f.read(1 << 20), b""):
            h.update(morceau)
    return h.hexdigest()


def jeton_relais(essais=3):
    relais = json.loads(pathlib.Path("/content/oauth_token_relais.json").read_text())
    data = urllib.parse.urlencode({
        "client_id": relais["client_id"], "client_secret": relais["client_secret"],
        "refresh_token": relais["refresh_token"], "grant_type": "refresh_token"}).encode()
    derniere = None
    for i in range(essais):
        try:
            req = urllib.request.Request(relais["token_uri"], data=data)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())["access_token"]
        except Exception as e:
            derniere = e
            time.sleep(10)
    raise SystemExit(f"JETON-ROUGE : {derniere}")


def televerse_multipart(tok, nom, parent, octets_):
    frontieres = "tr314d3k1t"
    meta = {"name": nom, "parents": [parent]}
    corps = ("--" + frontieres + "\\r\\n"
             "Content-Type: application/json; charset=UTF-8\\r\\n\\r\\n"
             + json.dumps(meta) + "\\r\\n"
             + "--" + frontieres + "\\r\\n"
             "Content-Type: application/octet-stream\\r\\n\\r\\n").encode("utf-8")
    corps += octets_ + ("\\r\\n--" + frontieres + "--\\r\\n").encode("utf-8")
    req = urllib.request.Request(
        "https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart",
        data=corps, method="POST",
        headers={"Authorization": f"Bearer {tok}",
                 "Content-Type": f"multipart/related; boundary={frontieres}"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read().decode())["id"]


def relit_le_coffre(tok, file_id):
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{file_id}?alt=media",
        headers={"Authorization": f"Bearer {tok}"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return r.read()


# 1 · le zip de preuves — le plus récent du kit
zips = sorted(DOS_KIT.glob("preuves-campagne-*.zip"), key=lambda p: p.stat().st_mtime)
if not zips:
    raise SystemExit("ZIP-ABSENT : aucun preuves-campagne-*.zip au kit — la cellule LA BATTERIE d'abord.")
zip_source = zips[-1]
empreinte = sha256f(zip_source)
print(f"[retour] la pièce : {zip_source.name} ({zip_source.stat().st_size} o)")
print(f"[retour] sha256 : {empreinte}")

# 2 · le rapport du poste clos (l'horloge de la batterie y vit)
if not RAPPORT.exists():
    raise SystemExit("ORDRE-ROMPU : aucun rapport-poste.txt — la cellule LE SERVING POST-RLVR d'abord.")
if not HORLOGE.exists():
    raise SystemExit("ORDRE-ROMPU : aucun horloge-batterie.txt — la cellule LA BATTERIE d'abord.")
with open(RAPPORT, "a", encoding="utf-8") as f:
    f.write("\\nL'HORLOGE DE LA BATTERIE v108 (les six étapes du plan gelé) :\\n")
    for l in HORLOGE.read_text(encoding="utf-8").strip().splitlines():
        titre_etape, secondes = l.split("\\t")
        f.write(f"  {titre_etape} — {float(secondes) / 60:.1f} min\\n")
    f.write(f"\\nLE ZIP DE PREUVES : {zip_source.name} ({zip_source.stat().st_size} o)\\n")
    f.write(f"sha256 : {empreinte}\\n")

# 3 · LE TÉLÉVERSEMENT 0 CLIC (le relais)
print("[retour] LE JETON RELAIS se frappe — le téléversement court (aucune fenêtre).")
tok = jeton_relais()

q = urllib.parse.quote(f"name='{zip_source.name}' and '{ID_TEST}' in parents and trashed=false")
req = urllib.request.Request(
    f"https://www.googleapis.com/drive/v3/files?fields=files(id)&pageSize=5&q={q}",
    headers={"Authorization": f"Bearer {tok}"})
with urllib.request.urlopen(req, timeout=60) as r:
    existants = json.loads(r.read().decode())["files"]
for ex in existants:
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files/{ex['id']}",
        method="DELETE", headers={"Authorization": f"Bearer {tok}"})
    urllib.request.urlopen(req, timeout=60).read()

id_zip = televerse_multipart(tok, zip_source.name, ID_TEST, zip_source.read_bytes())
print(f"[retour] le zip téléversé au /test du coffre : id {id_zip}")
time.sleep(3)
relu = relit_le_coffre(tok, id_zip)
recoup = hashlib.sha256(relu).hexdigest() == empreinte
print(f"[retour] re-téléchargé du coffre ({len(relu)} o) — recoupé byte-byte : "
      f"{'VERT' if recoup else 'ROUGE'}")
if not recoup:
    raise SystemExit("RECOP-ROUGE : la pièce lue du coffre diverge de la pièce du kit — re-déposer.")

# 4 · LA COMPARAISON AUX TROIS LIGNES — le registre v108 lu AU KIT (la mesure du jour)
registre = json.loads((DOS_KIT / "registre-campagne.json").read_text(encoding="utf-8"))
ed = registre.get("editer", {})
aj = registre.get("ajouter", {})
fa = registre.get("famille", {})

lignes = []
lignes.append("=" * 78)
lignes.append("TRIADE — LA COMPARAISON AUX TROIS LIGNES (v108) — le run v107 (RLVR, la boucle au juge)")
lignes.append("au SAME instrument kit v102 INTACT byte-byte, le mode B au nprobs 64, le serving :")
lignes.append("bartowski Q6_K + --lora de la pièce v107 (l'échelle 2.0 au runtime, LA MÊME que")
lignes.append("la fusion — le delta LA SEULE différence du bord, nommée).")
lignes.append("=" * 78)
lignes.append("")
lignes.append(f"LA MESURE              {list(LIGNES)[0][:26]:<28} {list(LIGNES)[1][:26]:<28} v107 (le présent)")
lignes.append("-" * 78)


def f_ligne(libelle, cle, post):
    v0 = LIGNES["PRE (la 105 close — l'Entrée 459)"][cle]
    v1 = LIGNES["POST (le v1067 — l'Entrée 469)"][cle]
    lignes.append(f"{libelle:<22} {str(v0):>28} {str(v1):>28} {str(post):>28}")


f_ligne("ÉDITER verts", "editer_verts", ed.get("verts", "?"))
lignes.append(f"{'  la médiane (jetons)':<22} {LIGNES['PRE (la 105 close — l\u2019Entrée 459)']['editer_mediane']:>28} "
              f"{LIGNES['POST (le v1067 — l\u2019Entrée 469)']['editer_mediane']:>28} "
              f"{str(ed.get('mediane_completion_sur_18', '?')):>28}")
lignes.append(f"{'  la cible (plan W29DECCO)':<22} {'≥ 17/18':>28} {'≥ 17/18':>28} "
              f"{str(ed.get('verdict_plan_faisabilite', '?')):>28}")
f_ligne("AJOUTER verts", "ajouter_verts", aj.get("n_verts", "?"))
lignes.append(f"{'  la cible CIB-ADD-STRUC':<22} {'≥ 15/18':>28} {'≥ 15/18':>28} "
              f"{str(aj.get('CIB-ADD-STRUC', '?')):>28}")
lignes.append(f"{'  l\u2019amorti CIB-EDIT-AMORTI':<22} {'480,6 (la PRÉ)':>28} {'539,8':>28} "
              f"{str(ed.get('amorti_total_par_verte', '?')):>28}")
f_ligne("FAMILLE identiques", "famille_identiques", fa.get("identiques", fa.get("n_identiques", "?")))
sondes = fa.get("sondes", {})
lignes.append(f"{'  MD5 T (volet modèle)':<22} {'64/64':>28} {'64/64':>28} "
              f"{(str(sondes.get('MD5_T', {}).get('identiques', '?')) + '/64'):>28}")
lignes.append(f"{'  SHA-256 K (volet modèle)':<22} {'0/64':>28} {'0/64':>28} "
              f"{(str(sondes.get('SHA256_K', {}).get('identiques', '?')) + '/64'):>28}")
lignes.append("-" * 78)
lignes.append("")
lignes.append("LES CIBLES PRÉ-INSCRITES du plan gelé § 5 (JAMAIS re-tirées) :")
for k, v in CIBLES_V107.items():
    lignes.append(f"  {k} : {v}")
lignes.append("Une cible manquée sera consignée MANQUÉE, jamais habillée ; les refus nommés")
lignes.append("vivent au registre v108 (le zip déposé au /test du coffre).")
lignes.append("")

texte = "\\n".join(lignes)
COMPARAISON.write_text(texte + "\\n", encoding="utf-8")
print("\\n" + texte)

# 5 · le rapport du poste + la comparaison — les pièces du coffre
nom_rapport = f"rapport-poste-v108-{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}.txt"
id_rapport = televerse_multipart(tok, nom_rapport, ID_TEST, RAPPORT.read_bytes())
id_comp = televerse_multipart(tok, COMPARAISON.name, ID_TEST, COMPARAISON.read_bytes())
print(f"\\n[retour] le rapport du poste téléversé : {nom_rapport} (id {id_rapport})")
print(f"[retour] la comparaison aux trois lignes téléversée : {COMPARAISON.name} (id {id_comp})")
print("\\n[retour] LES LIENS DU COFFRE :")
print(f"[retour] le zip        : https://drive.google.com/file/d/{id_zip}/view")
print(f"[retour] le rapport    : https://drive.google.com/file/d/{id_rapport}/view")
print(f"[retour] la comparaison: https://drive.google.com/file/d/{id_comp}/view")
print("[retour] le labo lira les verdicts TELS QUELS et portera les lignes aux registres.")""")

md("## 10 · LE BILAN DU RUN")
code("""# LE BILAN DU RUN : le tableau de l'horloge, les pièces rendues, le serving tué
# (le port rendu au poste), le run clos.
import pathlib
import subprocess

HORLOGE = pathlib.Path("/content/horloge-batterie.txt")

print("LE BILAN DU RUN v107 (l'étape RLVR + la batterie v108) — l'horloge :")
print()
print("  l'étape                                                        la durée")
print("  " + "-" * 76)
if HORLOGE.exists():
    for l in HORLOGE.read_text(encoding="utf-8").strip().splitlines():
        titre, secondes = l.split("\\t")
        print(f"  {titre:<62} {float(secondes) / 60:>8.1f} min")
print("  " + "-" * 76)
print()
print("Les pièces rendues au /test du coffre : la pièce lora v107 (l'ETAPE-2B),")
print("le zip de preuves, le rapport du poste, la comparaison aux TROIS lignes")
print("(rapport-comparaison-v108.txt) — la PRÉ (la 105) · la POST (le v1067) · le v107,")
print("les verdicts TELS QUELS, les cibles pré-inscrites du plan gelé § 5.")
r = subprocess.run(["pkill", "-f", "llama-server"], capture_output=True)
print()
print("Le serving tué — le port rendu au poste. LE RUN EST CLOS.")
print("LA SUITE (la chaîne § 6 du plan gelé) : LA CONSIGNATION — l'entrée au worklog,")
print("les preuves au /test, la montée du modèle au repo HuggingFace (v2 — le continu),")
print("la fusion + les GGUF à LA COMMANDE DU MAÎTRE (l'ETAPE-3 absente du v107, nommée).")""")

# ---------------------------------------------------------------------------
nb = {
    "cells": cells,
    "metadata": {
        "accelerator": "GPU",
        "colab": {"gpuType": "T4", "provenance": [], "toc_visible": True},
        "kernelspec": {"display_name": "Python 3", "name": "python3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 0,
}
dest = ICI / "Entrainement-Colab-v1071-RLVR-VIVANTE.ipynb"
dest.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[bâtir] le notebook posé : {dest} ({dest.stat().st_size} o, {len(cells)} cellules)")
