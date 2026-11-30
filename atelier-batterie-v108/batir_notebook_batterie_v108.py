#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE BÂTISSEUR DU NOTEBOOK BATTERIE v108 À LA MAIN (la commande du
maître du 30/11 : « sauvegarde les scripts du dernier run T4 prévu dans un
notebook colab que je puisse tenter de le lancer à la main »). Le run T4 prévu
est LA BATTERIE v108 (le plan gelé § 6, chaîne 5) : la mesure du run v107 au
kit v102 INTACT, le serving bartowski Q6_K + --lora de la pièce v107, LA
COMPARAISON AUX TROIS LIGNES.

LA VOIE DU JETON (l'Entrée 473 — le relais d'antan expira invalid_grant) :
LE MONNOYEUR, le comptoir local au 127.0.0.1:8931, répond au protocole du
jeton OAuth ; LE COMPTE qui frappe vit au relais même :
- LA VOIE DU MAÎTRE D'ABORD : authenticate_user (UN CLIC au compte du coffre,
  alexis.fr.lopez@gmail.com) — l'ADC du bord frappe ; la lecture ET l'écriture
  au /test vivent (le quota du maître porte les pièces) ;
- LE REPLI NOMMÉ : le compte de service z-ai-811 (la clef déposée à la main) —
  la lecture vit ; l'écriture au /test ROUGE (storageQuotaExceeded : aucun
  quota au My Drive) — LE RETOUR À LA MAIN (la cellule repli) télécharge les
  pièces, le maître les dépose au /test.

LA LOI DU BÂTISSEUR : chaque pièce embarquée est RECoupÉE au bâti —
- les CINQ stages épinglés : sha256(piece) == l'épingle lue à LA RECOUPE même ;
- chaque corps de cellule == le fichier byte-byte (round-trip exact) ;
- LE REPLI est la TRANCHE même de la cellule LE RETOUR (la tête + le bloc 4) ;
- LE ROUGE ARRÊTE LE BÂTI (fail-closed)."""
import hashlib
import json
import pathlib
import re

ICI = pathlib.Path("/home/z/my-project")
STAGE = ICI / "v107" / "stage"
CEL = ICI / "v107" / "cellules"
SCRIPTS = ICI / "scripts"
SORTIE = ICI / "download" / "Campagne-Colab-v108-BATTERIE-POST-MANUEL.ipynb"


def lit(p):
    return pathlib.Path(p).read_text(encoding="utf-8")


# ── LA VÉRIFICATION DES CINQ ÉPINGLES (lues à LA RECOUPE même, jamais transcrites)
recoupe = lit(CEL / "cellule-4.py")
attendus = dict(re.findall(r'"/content/([\w.]+)":\s*"([0-9a-f]{64})"', recoupe))
assert len(attendus) == 5, f"les cinq épingles attendues, {len(attendus)} lues"
for nom, epingle in attendus.items():
    piece = (STAGE / nom).read_bytes()
    assert hashlib.sha256(piece).hexdigest() == epingle, f"ÉPINGLE-ROUGE : {nom}"
    print(f"[bâtisseur] l'épingle tenue : {nom:22s} {epingle[:16]}…")
print("[bâtisseur] LES CINQ ÉPINGLES RECoupÉES AU BÂTI — byte-byte")

# ── LE REPLI : la tranche de LA RETOUR (la tête + le bloc 4, byte-byte la cellule)
c10 = lit(CEL / "cellule-10.py")
t_ = c10.split("def sha256f(")[0].rstrip() + "\n"          # la tête : imports + constantes
assert "CIBLES_V107" in t_ and "LIGNES" in t_ and "COMPARAISON" in t_
b4 = c10.split("# 4 · LA COMPARAISON AUX TROIS LIGNES")[1].split("# 5 · le rapport")[0]
b4 = "# 4 · LA COMPARAISON AUX TROIS LIGNES" + b4
assert "registre = json.loads" in b4 and 'COMPARAISON.write_text' in b4
assert '"' + '"'.join(("=" * 78,)) not in b4
print(f"[bâtisseur] la tranche du repli : la tête {len(t_):,} o + le bloc 4 {len(b4):,} o — "
      f"découpées à la cellule LE RETOUR même")

cells = []


def md(src):
    cells.append({"cell_type": "markdown", "metadata": {}, "source": src.splitlines(keepends=True)})


def code(src, attendu=None):
    if attendu is not None:
        assert src == attendu, "CORPS-ROUGE : la cellule diverge du fichier"
    cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                  "outputs": [], "source": src.splitlines(keepends=True)})


def writefile(remote, chemin):
    texte = lit(chemin)
    code(f"%%writefile {remote}\n" + texte)
    return texte


def inline(chemin):
    texte = lit(chemin)
    code(texte, attendu=texte)
    return texte


# ── 0 · L'INTRO
md("""\
# TRIADE — LA BATTERIE POST-RLVR v108 À LA MAIN (le plan gelé § 6, chaîne 5)

**30/11/2026 — bâti au labo sur la commande du maître (« sauvegarde les scripts du dernier run T4 prévu dans un notebook colab que je puisse tenter de le lancer à la main »).** Le run T4 prévu est LA BATTERIE v108 : la mesure du run v107 (l'étape RLVR close le 29/11 au soir, l'Entrée 472) au même instrument kit v102 INTACT, le serving bartowski Q6_K + `--lora` de la pièce v107, LA COMPARAISON AUX TROIS LIGNES (la PRÉ 105 · la POST v1067 · le v107). La vague T4 du compte gratuit refusa l'allocation par API depuis 08:25Z (une vingtaine d'essais — le tireur logge chaque refus) ; la présente est **LA VOIE DU MAÎTRE** — la même chaîne que le pilote, courue à la main.

## LA VOIE (l'ordre est la loi)
1. **Runtime → Changer le type d'exécution → T4 GPU** (la mesure fut budgétée au T4 ; un GPU plus large passe, un plus petit refusera — la cellule LE BORD nomme l'écart).
2. Courir les cellules **DANS L'ORDRE**, du haut en bas — chaque cellule est fail-closed : **un ROUGE ARRÊTE LA MARCHE** (l'écart est nommé au journal, jamais maquillé).
3. **Le jeton** : la cellule L'OUVERTURE DU COFFRE ouvre au **compte du coffre** (alexis.fr.lopez@gmail.com) par **UN CLIC** au sélecteur du navigateur — la lecture **et** l'écriture au /test vivent. Si le compte Colab n'est pas celui du coffre, **le repli nommé** suit (la clef du compte de service, déposée à la main) : la lecture vit, l'écriture au /test ROUGE (le compte de service n'a aucun quota au My Drive — nommé) ; **LE RETOUR À LA MAIN** (la cellule repli, après LE BILAN) télécharge alors les pièces — le maître les dépose au /test par la main.
4. Le budget honnête au T4 : la reprise ~3-6 min (~600 Mio tirés du coffre) · le lanceur ~5 min (l'ETAPE-0 dépendances + l'ETAPE-1 config) · le serving ~10-20 min (llama-server + le GGUF 6,25 Go) · la campagne ~3 min (la 105 courut 2,4 min) · le retour ~1 min. LA FENÊTRE GPU VÉCUE : ~2 h 52 — le notebook court en ~30-45 min.

## CE QUI CHANGE DU PILOTE (nommé — l'honnêteté d'abord)
- **LE RELAIS RENOUVELÉ** : le jeton Google du relais d'antan expira (`invalid_grant`, le 30/11 au matin — la reprise du pilote en mourut HTTP 400 à 07:50:05Z). **LE MONNOYEUR**, un comptoir local au 127.0.0.1:8931, frappe désormais le jeton — **le compte qui frappe vit au relais même**. Les cellules demeurent **BYTE-BYTE** : elles lisent le même `oauth_token_relais.json`, seul son `token_uri` pointe au monnoyeur.
- LE BORD court d'abord (la voie du manuel v1066 — le refus vient avant le premier octet tiré) ; son texte de budget est celui du RUN D'ENTRAÎNEMENT v107 (byte-byte la cellule du notebook d'entraînement) — le présent run est LA BATTERIE seule.
- LA ROUTE COFFRE (le kit) et LA RECOUPE (les cinq épingles) courent APRÈS le lanceur — au pilote elles couraient avant ; aucune ne dépend de l'autre (nommé).
- Le veilleur est **STAGÉ JAMAIS LANCÉ** (nommé) : il garde les runs en vol ; le présent run est clos au coffre, ses pièces recoupées.
- Le canal inscrit à la config dira « google-colab-cli » (l'écriture du lanceur PINNÉ byte-byte — la recoupe l'exige) ; le présent canal est **LA MAIN DU MAÎTRE** — nommé ici, la consignation le portera.

## LA LOI (reconduite du plan gelé)
L'instrument kit v102 INTACT byte-byte · les cibles PRÉ-INSCRITES du plan gelé § 5 jamais re-tirées · la comparaison aux TROIS lignes JAMAIS re-mesurée · LE CANARI refusé au masque (fail-closed) · la pièce lora recoupée sha256 à l'ID du manifeste · l'œuvre téléversée AVANT l'éval · l'échelle vit au runtime (α 32 / r 16 = 2,0 — jamais `--lora-scaled`).
""")

# ── 1 · LE BORD (cellule-1 byte-byte)
inline(CEL / "cellule-1.py")

# ── 2-4 · LE RELAIS RENOUVELÉ (le monnoyeur + l'ouverture)
md("""\
## LE RELAIS RENOUVELÉ — LE MONNOYEUR + L'OUVERTURE DU COFFRE

Le jeton Google du relais d'antan expira (`invalid_grant`, le 30/11 au matin — la reprise de la batterie en mourut HTTP 400). La réponse : **LE MONNOYEUR** — le comptoir local (127.0.0.1:8931) qui répond au protocole du jeton OAuth ; **le compte qui frappe vit au relais même**. La cellule L'OUVERTURE DU COFFRE tente **la voie du maître d'abord** : `authenticate_user` (UN CLIC au compte du coffre, alexis.fr.lopez@gmail.com) — l'ADC du bord frappe, la lecture **et** l'écriture au /test vivent (le quota du maître porte les pièces), puis **LA SONDE** éprouve le coffre au jeton frappé AVANT la marche. Si le compte Colab n'est pas celui du coffre (ou la portée manque), **le repli nommé** suit : la clef du compte de service `z-ai-811@physichong.iam.gserviceaccount.com` (au coffre Drive : `passation-cron-20261128 / triade-bac-20261128.zip / triade/gcp-service-account.json`) — la lecture vit ; l'écriture au /test ROUGE (`storageQuotaExceeded` : le compte de service n'a aucun quota au My Drive) ; **LE RETOUR À LA MAIN** (la cellule repli, après LE BILAN) télécharge les pièces — le maître les dépose au /test par la main.
""")
writefile("/content/monnoyeur.py", SCRIPTS / "monnoyeur.py")

relais_adc = """{
  "_note": "LE RELAIS RENOUVELÉ — LA VOIE DU COMPTE COLAB DU MAÎTRE : authenticate_user posa l'ADC au bord ; le monnoyeur frappe le jeton du COMPTE DU MAÎTRE — la lecture ET l'écriture au /test vivent (le quota du maître porte les pièces). Les cellules demeurent BYTE-BYTE : elles lisent le présent fichier et POSTENT à token_uri comme toujours ; les champs client_id / client_secret / refresh_token ne sont plus que la forme exigée par les cellules — le monnoyeur les ignore.",
  "compte": "maitre-adc",
  "token_uri": "http://127.0.0.1:8931/token",
  "client_id": "monnoyeur-local-127.0.0.1:8931",
  "client_secret": "inutile-au-monnoyeur (l'ADC du compte du maître frappe)",
  "refresh_token": "le-compte-colab-du-maître-frappe",
  "grant_type": "refresh_token",
  "scope": "https://www.googleapis.com/auth/drive"
}
"""
relais_sa = lit(SCRIPTS / "relais-monnoyeur.json")
assert '"compte": "service"' in relais_sa, "le relais SA doit porter son compte"
assert '"""' not in relais_adc and '"""' not in relais_sa

code(f'''# L'OUVERTURE DU COFFRE — LA VOIE DU MAÎTRE D'ABORD (UN CLIC), LE COMPTE DE
# SERVICE EN REPLI NOMMÉ (l'Entrée 473 : le jeton Google du relais d'antan
# expira invalid_grant ; LE MONNOYEUR frappe désormais le jeton — le compte
# qui frappe vit au champ « compte » du relais même ; les cellules demeurent
# BYTE-BYTE : elles lisent le même oauth_token_relais.json).
import json
import pathlib
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

RELAIS = pathlib.Path("/content/oauth_token_relais.json")
RELAIS_ADC = """{relais_adc}"""
RELAIS_SA = """{relais_sa}"""


def sain():
    try:
        with urllib.request.urlopen("http://127.0.0.1:8931/health", timeout=5) as r:
            return r.status == 200
    except Exception:
        return False


def ouvre_le_monnoyeur():
    pathlib.Path("/content/logs").mkdir(exist_ok=True)
    pathlib.Path("/content/triade-out").mkdir(parents=True, exist_ok=True)
    if sain():
        return "déjà-vivant"
    journal = open("/content/logs/monnoyeur.log", "w")
    p = subprocess.Popen(
        ["bash", "-c", "python3 -c 'import google.oauth2' 2>/dev/null || pip install -q google-auth; "
                       "exec python3 -X utf8 /content/monnoyeur.py"],
        start_new_session=True, cwd="/content", stdout=journal, stderr=subprocess.STDOUT)
    (pathlib.Path("/content/triade-out") / "MONNOYEUR-PID").write_text(str(p.pid))
    for _ in range(20):
        time.sleep(2)
        if sain():
            return p.pid
    return None


def sonde_pieces():
    """le jeton du monnoyeur lit-il les pièces du coffre ? la mesure AVANT la marche."""
    relais = json.loads(RELAIS.read_text())
    data = urllib.parse.urlencode({{
        "client_id": relais["client_id"], "client_secret": relais["client_secret"],
        "refresh_token": relais["refresh_token"], "grant_type": "refresh_token"}}).encode()
    try:
        req = urllib.request.Request(relais["token_uri"], data=data)
        with urllib.request.urlopen(req, timeout=30) as r:
            tok = json.loads(r.read().decode())["access_token"]
    except urllib.error.HTTPError as e:
        print("LE FRAPPÉ ROUGE — le monnoyeur dit (l'écart nommé) :")
        print("  " + e.read().decode(errors="replace")[:300])
        return False
    except Exception as e:
        print(f"LE FRAPPÉ ROUGE — {{e.__class__.__name__}}: {{str(e)[:200]}}")
        return False
    print(f"[sonde] le jeton frappé : {{len(tok)}} caractères (jamais affiché)")
    vus = 0
    for nom, fid in (("la pièce v107 (adapter-rlvr-v1-lora.gguf)", "1NetOAbjpYmfTerFc51fwzSxsFrrxekgm"),
                     ("le zip du run clos", "13VAeTF2IrtYJiwN21aoB3LcD2we_oD-d"),
                     ("le kit v102 (le juge)", "1eEBGMND8d9pB2-41ybyXmoNpTdg-pkRz"),
                     ("la pièce lora de la base (adapter-dpo-v1)", "18I26I5ujwGp0kqC-ZRs85dbsp0bC8DeQ")):
        r = urllib.request.Request(
            f"https://www.googleapis.com/drive/v3/files/{{fid}}?fields=id,name,size",
            headers={{"Authorization": "Bearer " + tok}})
        with urllib.request.urlopen(r, timeout=30) as rep:
            corps = json.loads(rep.read().decode())
        print(f"[sonde] VERT — {{nom}} : {{corps['name']}} ({{corps['size']}} o)")
        vus += 1
    return vus == 4


# 1 · LA VOIE DU MAÎTRE — authenticate_user (UN CLIC au compte du coffre)
print("L'OUVERTURE DU COFFRE — le sélecteur du navigateur s'ouvre : connectez")
print("LE COMPTE DU COFFRE (alexis.fr.lopez@gmail.com) — UN CLIC.")
from google.colab import auth as gauth

gauth.authenticate_user()
RELAIS.write_text(RELAIS_ADC, encoding="utf-8")
pid = ouvre_le_monnoyeur()
voie_maitre = (pid is not None) and sonde_pieces()
if voie_maitre:
    print()
    print("L'OUVERTURE VERTE — le coffre parle AU COMPTE DU MAÎTRE : les lectures vivent,")
    print("ET l'écriture au /test vivra à LE RETOUR (le quota du maître porte les pièces).")
else:
    # 2 · LE REPLI NOMMÉ — LE COMPTE DE SERVICE (la lecture vit ; l'écriture ROUGE)
    print()
    print("LE REPLI NOMMÉ : le compte Colab ne lit pas le coffre au jeton de l'ADC —")
    print("LA VOIE DU COMPTE DE SERVICE suit (la clef déposée à la main) : la lecture")
    print("vit ; l'ÉCRITURE au /test ROUGIRA à LE RETOUR (storageQuotaExceeded : le compte")
    print("de service n'a AUCUN quota au My Drive) — LE RETOUR À LA MAIN suit (la cellule")
    print("repli, après LE BILAN) : les pièces téléchargées, le maître les dépose au /test.")
    CLEF = pathlib.Path("/content/gcp-service-account.json")
    if not CLEF.exists():
        from google.colab import files
        print()
        print("Déposez gcp-service-account.json — au coffre Drive :")
        print("  passation-cron-20261128 / triade-bac-20261128.zip / triade/gcp-service-account.json")
        recus = files.upload()
        if "gcp-service-account.json" not in recus:
            raise SystemExit("CLEF-ROUGE : déposez exactement gcp-service-account.json, pas une autre pièce")
        CLEF.write_bytes(recus["gcp-service-account.json"])
    clef = json.loads(CLEF.read_text())
    if clef.get("type") != "service_account":
        raise SystemExit("CLEF-ROUGE : la pièce n'est pas une clef de compte de service (type != service_account)")
    print(f"[clef] posée : {{clef['client_email']}} — le projet {{clef['project_id']}}")
    RELAIS.write_text(RELAIS_SA, encoding="utf-8")
    subprocess.run(["pkill", "-f", "monnoyeur.py"], capture_output=True)   # le mode d'avant meurt
    time.sleep(2)
    pid = ouvre_le_monnoyeur()
    if pid is None:
        print(open("/content/logs/monnoyeur.log").read()[-400:])
        raise SystemExit("MONNOYEUR-ROUGE (le compte de service) — le journal TEL QUEL (fail-closed)")
    if not sonde_pieces():
        raise SystemExit("OUVERTURE-ROUGE : même le compte de service ne lit pas le coffre — "
                         "prévenir le labo (le journal à /content/logs/monnoyeur.log)")
    print()
    print("LE REPLI OUVERT — la voie du compte de service lit le coffre : la marche suit ;")
    print("l'écriture au /test ROUGIRA à LE RETOUR (le quota, nommé) — LE RETOUR À LA MAIN suit.")
''')

# ── 5-11 · LES SIX STAGES (byte-byte, la recoupe aux cinq épingles)
md("""\
## LES SIX STAGES — BYTE-BYTE, LA RECOUPE AUX CINQ ÉPINGLES

Les cinq stages épinglés (`triade_train.py` · `triade_fusion_gguf.py` · `triade_coffre.py` · `lanceur.sh` · `triade_rlvr.py`) sont écrits par `%%writefile` **byte-byte** — LA RECOUPE (plus bas) vérifie leurs sha256 contre les épingles (un écart d'un octet est nommé, la marche s'arrête). Le veilleur est **staged jamais lancé** (nommé) : il garde les runs en vol, le présent run est clos au coffre.
""")
writefile("/content/triade_train.py", STAGE / "triade_train.py")
writefile("/content/triade_fusion_gguf.py", STAGE / "triade_fusion_gguf.py")
writefile("/content/triade_coffre.py", STAGE / "triade_coffre.py")
writefile("/content/lanceur.sh", STAGE / "lanceur.sh")
writefile("/content/triade_rlvr.py", STAGE / "triade_rlvr.py")
writefile("/content/veilleur.py", STAGE / "veilleur.py")

# ── 12-14 · LA REPRISE
md("""\
## LA REPRISE — L'ÉTAT DU RUN CLOS TIRÉ DU COFFRE (~600 Mio)

La marche RLVR close le 29/11 à 23:31:35Z ; ses pièces au /test du coffre recoupées VERTES. LA REPRISE restaure l'état au bord : la pièce v107 (161 Mo, sha256 recoupé), le zip du run (448 Mo — les adaptateurs + les petites), les manifestes, **et les marqueurs ETAPE-2/2B/4** — le lanceur sautera ces étapes (leurs pièces sont au bord, recoupées byte-byte).
""")
writefile("/content/reprise_batterie.py", SCRIPTS / "reprise_batterie.py")
code('''# LA REPRISE — le lancement (fail-closed au code de retour)
import subprocess
import sys

r = subprocess.run([sys.executable, "-X", "utf8", "/content/reprise_batterie.py"])
if r.returncode != 0:
    raise SystemExit(f"REPRISE-ROUGE (code {r.returncode}) — le journal ci-dessus TEL QUEL ; "
                     "la marche s'arrête (fail-closed)")
print("REPRISE VERTE — l'état du run clos restauré : les marqueurs ETAPE-2/2B/4, "
      "les pièces recoupées byte-byte")
''')

# ── 15-16 · LE JETON HUGGINGFACE
md("""\
## LE JETON HUGGINGFACE (OPTIONNEL MAIS CONSEILLÉ)

Le tirage du GGUF bartowski (6,25 Go, la cellule LE SERVING) court authentifié — les moindres vitesses vécues. La clef ne vit **jamais** au notebook : déposée au prompt, portée au cache.
""")
code('''# LE JETON HUGGINGFACE (OPTIONNEL) — le tirage authentifié
import getpass
import pathlib

tok = getpass.getpass("Le jeton HuggingFace (ENTER pour sauter) : ").strip()
if tok:
    pathlib.Path("/content/hf-token.txt").write_text(tok + "\\n", encoding="utf-8")
    cache = pathlib.Path("/root/.cache/huggingface/token")
    cache.parent.mkdir(parents=True, exist_ok=True)
    cache.write_text(tok + "\\n", encoding="utf-8")
    print(f"[hf] le jeton posé au bord + au cache ({len(tok)} caractères — jamais affiché)")
else:
    print("[hf] SAUTÉ — le tirage anonyme court quand même (les moindres vitesses vécues)")
''')

# ── 17-19 · LE LANCEUR DIRECT + LA VIGIE
md("""\
## LE LANCEUR DIRECT — L'ETAPE-0/1 FRAIS (LE JUGE AU BORD + LA CONFIG)

La commande de la cellule LE LANCEMENT du notebook d'entraînement refuserait une marche close — sa commande court **DIRECT** ici : `bash /content/lanceur.sh` détaché (CUDA-vierge par construction, journal à `/content/lanceur.log`, pid au bord). L'ETAPE-0 pose les dépendances du juge (keystone, capstone, llguidance, tokenizers), l'ETAPE-1 pose la config — **l'ETAPE-2/2B/4 sont sautées aux marqueurs restaurés**. ~5 min au T4. LA VIGIE (la cellule d'après) sonde jusqu'au TERME.
""")
code('''# LE LANCEMENT — le lanceur naît À LA MAIN (bash détaché, journal au parent, pid au bord)
import pathlib
import subprocess

OUT = pathlib.Path("/content/triade-out"); OUT.mkdir(parents=True, exist_ok=True)
pathlib.Path("/content/logs").mkdir(exist_ok=True)
journal = open("/content/lanceur.log", "w")
p = subprocess.Popen(["bash", "/content/lanceur.sh"], stdout=journal,
                     stderr=subprocess.STDOUT, start_new_session=True, cwd="/content")
(OUT / "LANCEUR-PID").write_text(str(p.pid))
print(f"[lancement] le lanceur détaché : pid {p.pid} — le journal vit à /content/lanceur.log")
print("[lancement] LA VIGIE suit (la cellule d'après) : l'ETAPE-0 (les dépendances du juge)")
print("            puis l'ETAPE-1 (la config) — ~5 min au T4 ; l'ETAPE-2/2B/4 sautées aux marqueurs")
''')
code('''# LA VIGIE DU LANCEUR — TERME + ETAPE-0/1-FAIT (le rouge arrête, fail-closed)
import os
import pathlib
import time

OUT = pathlib.Path("/content/triade-out")
JOURNAL = pathlib.Path("/content/lanceur.log")


def pid_vit():
    f = OUT / "LANCEUR-PID"
    if not f.exists():
        return False
    try:
        os.kill(int(f.read_text().strip()), 0)
        return True
    except Exception:
        return False


DEBUT = time.time()
vert = False
while time.time() - DEBUT < 1500:            # 25 min de budget (l'ETAPE-0/1 ~5 min au vécu)
    text = JOURNAL.read_text(errors="replace") if JOURNAL.exists() else ""
    rouges = sorted(p.name for p in OUT.glob("ETAPE-*ROUGE"))
    if rouges:
        print("LE JOURNAL TEL QUEL (la queue) :")
        print("\\n".join(text.splitlines()[-12:]))
        raise SystemExit(f"ROUGE : {rouges} — la marche s'arrête (fail-closed), l'écart nommé ci-dessus")
    if "[LANCEUR] TERME" in text:
        vert = (OUT / "ETAPE-0-FAIT").exists() and (OUT / "ETAPE-1-FAIT").exists()
        break
    if not pid_vit() and (time.time() - DEBUT) > 30:
        print("LE JOURNAL TEL QUEL (la queue) :")
        print("\\n".join(text.splitlines()[-12:]))
        raise SystemExit("LANCEUR-MORT sans TERME — le journal ci-dessus nomme l'écart (fail-closed)")
    time.sleep(15)
if not vert:
    raise SystemExit("TEMPS ÉPUISÉ sans TERME — relancez LA VIGIE (idempotente) "
                     "ou lisez /content/lanceur.log")
print("LE JOURNAL TEL QUEL (la queue) :")
print("\\n".join(JOURNAL.read_text(errors="replace").splitlines()[-8:]))
print("[vigie] VERT — TERME : l'ETAPE-0/1 closes (le juge au bord, la config posée)")
''')

# ── 20-23 · LA ROUTE COFFRE + LA RECOUPE + LE POSTE
md("""\
## LA ROUTE COFFRE · LA RECOUPE · LE POSTE

**LA ROUTE COFFRE** tire le kit v102 (le juge, 7 Mo) et la pièce lora de la base (77 Mo) du coffre — recoupés sha256 byte-byte. **LA RECOUPE** vérifie les cinq épingles des stages (ci-dessus). **LE POSTE** (la cellule 1 du v1067 portée à la reprise) pose le rapport du poste. La cellule LA ROUTE COFFRE lira le relais pointé — le monnoyeur frappe le jeton.
""")
inline(CEL / "cellule-2.py")
inline(CEL / "cellule-4.py")
inline(SCRIPTS / "poste_v108.py")

# ── 24-28 · LA BATTERIE (les cellules 8-11) + LE REPLI
md("""\
## LA BATTERIE — LE SERVING · LA CAMPAGNE · LE RETOUR · LE BILAN · LE REPLI

**LE SERVING POST-RLVR** : la release prébattie llama-server (le repli nommé : la source compilée) + le GGUF bartowski Q6_K (6,25 Go) + `--lora` de la pièce v107 (déjà au bord, restaurée par la reprise — recoupée à l'ID du manifeste), la porte de parole éprouvée. **LA BATTERIE 0 CLIC** : les six étapes du plan gelé courent d'un trait (le journal vit en direct, l'horloge tient chaque étape). **LE RETOUR** : le zip de preuves téléversé au /test du coffre (par le monnoyeur), puis LA COMPARAISON AUX TROIS LIGNES. **LE BILAN** : l'horloge, le serving tué, le run clos. **LE REPLI** (ne court que si LE RETOUR a nommé son rouge — la voie du compte de service) : le tableau des trois lignes rebâti + les pièces téléchargées, à déposer au /test par la main du maître.
""")
inline(CEL / "cellule-8.py")
inline(CEL / "cellule-9.py")
inline(CEL / "cellule-10.py")
inline(CEL / "cellule-11.py")
code(f'''# LE RETOUR À LA MAIN — LE REPLI NOMMÉ (la voie du compte de service au bord :
# le téléversement au /test ROUGE à storageQuotaExceeded — le compte de service
# n'a AUCUN quota au My Drive). LE TABLEAU CI-DESSOUS EST LE MÊME CODE QUE LE
# RETOUR — la tranche au bâti : la tête (les constantes des lignes) + le bloc 4
# (la comparaison), découpées à la cellule LE RETOUR même. Si le zip vit déjà
# au /test (LE RETOUR VERT), le repli NE COURT PAS (la porte sonde le coffre).
{t_}

{b4}

# la porte du repli : le zip vit-il déjà au /test ? (la mesure avant le geste)
zips = sorted(DOS_KIT.glob("preuves-campagne-*.zip"), key=lambda p: p.stat().st_mtime)
if not zips:
    raise SystemExit("REPLI-ROUGE : aucun preuves-campagne-*.zip au kit — LA BATTERIE d'abord.")


def jeton_du_monnoyeur():
    relais = json.loads(pathlib.Path("/content/oauth_token_relais.json").read_text())
    data = urllib.parse.urlencode({{
        "client_id": relais["client_id"], "client_secret": relais["client_secret"],
        "refresh_token": relais["refresh_token"], "grant_type": "refresh_token"}}).encode()
    req = urllib.request.Request(relais["token_uri"], data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode())["access_token"]


existants = None
try:
    q = urllib.parse.quote(f"name='{{zips[-1].name}}' and '{{ID_TEST}}' in parents and trashed=false")
    req = urllib.request.Request(
        f"https://www.googleapis.com/drive/v3/files?fields=files(id,name)&pageSize=5&q={{q}}",
        headers={{"Authorization": "Bearer " + jeton_du_monnoyeur()}})
    with urllib.request.urlopen(req, timeout=60) as r:
        existants = json.loads(r.read().decode())["files"]
except Exception as e:
    print(f"[repli] la porte du coffre muette ({{e.__class__.__name__}}) — le repli court quand même")
if existants:
    print(f"[repli] LE RETOUR DÉJÀ VERT — le zip {{zips[-1].name}} vit au /test du coffre "
          f"({{len(existants)}} exemplaire(s)) : le repli NE COURT PAS.")
else:
    print()
    print("[repli] LE RETOUR À LA MAIN — LES PIÈCES À DÉPOSER AU /test DU COFFRE :")
    from google.colab import files as gfichiers

    for piece in ([*zips, RAPPORT, COMPARAISON]):
        if piece.exists():
            print(f"[repli] - {{piece.name}} ({{piece.stat().st_size:,}} o) — téléchargé ci-dessous")
            gfichiers.download(str(piece))
    print("[repli] Déposez les trois pièces au /test du coffre (le Drive au navigateur),")
    print("[repli] puis prévenez le labo — les verdicts TELS QUELS, la consignation suit.")
''')

# ── 29 · LA CLÔTURE
md("""\
## LA CLÔTURE — CE QUI FUT RENDU AU COFFRE, LA SUITE AU LABO

**La voie du maître (l'ouverture verte)** : le zip de preuves, le rapport du poste + l'horloge, et **LA COMPARAISON AUX TROIS LIGNES** (`rapport-comparaison-v108.txt`, affiché par LE RETOUR) sont posés au /test du coffre — le run est clos. **La voie du repli (le compte de service)** : LE RETOUR À LA MAIN a téléchargé les pièces — le maître les dépose au /test par la main (le Drive au navigateur). La consignation suit au labo : **l'Entrée 473** (le worklog, le push git, le miroir), puis la montée du modèle au repo HuggingFace (v2 — le continu) à la commande du maître.

**Prévenir le labo du verdict** — les chiffres TELS QUELS ; la loi de la lecture : une cible manquée sera consignée MANQUÉE, jamais habillée. Les cibles pré-inscrites (le plan gelé § 5) : CIB-ADD-STRUC ≥ 15/18 vertes à ≤ 3 000 tokens · CIB-EDIT-AMORTI ≤ 150 tokens natifs par verte · CIB-EDIT-FAISAB ≥ 15/18 (à protéger) · le canari refusé au masque · la famille MD5 T 64/64.
""")

# ── L'ASSEMBLAGE
nb = {
    "nbformat": 4,
    "nbformat_minor": 0,
    "metadata": {
        "colab": {"provenance": [], "gpuType": "T4",
                  "name": "Campagne-Colab-v108-BATTERIE-POST-MANUEL.ipynb"},
        "accelerator": "GPU",
        "kernelspec": {"name": "python3", "display_name": "Python 3"},
        "language_info": {"name": "python"},
    },
    "cells": cells,
}
SORTIE.parent.mkdir(parents=True, exist_ok=True)
SORTIE.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")

# ── LA VÉRIFICATION DU BÂTI (le round-trip de CHAQUE cellule embarquée)
relu = json.loads(SORTIE.read_text(encoding="utf-8"))
assert relu["metadata"]["colab"]["gpuType"] == "T4"
for i, c in enumerate(relu["cells"]):
    assert "".join(c["source"]) == "".join(cells[i]["source"]), f"cellule {i} diverge au round-trip"
origines = {
    "/content/triade_train.py": STAGE / "triade_train.py",
    "/content/triade_fusion_gguf.py": STAGE / "triade_fusion_gguf.py",
    "/content/triade_coffre.py": STAGE / "triade_coffre.py",
    "/content/lanceur.sh": STAGE / "lanceur.sh",
    "/content/triade_rlvr.py": STAGE / "triade_rlvr.py",
    "/content/veilleur.py": STAGE / "veilleur.py",
    "/content/reprise_batterie.py": SCRIPTS / "reprise_batterie.py",
    "/content/monnoyeur.py": SCRIPTS / "monnoyeur.py",
}
for c in relu["cells"]:
    if c["cell_type"] == "code" and c["source"] and c["source"][0].startswith("%%writefile"):
        remote = c["source"][0].split()[1]
        corps = "".join(c["source"][1:])
        assert corps == lit(origines[remote]), f"%%writefile {remote} diverge du fichier"
        if remote in attendus:
            assert hashlib.sha256(corps.encode("utf-8")).hexdigest() == attendus[remote]
            print(f"[bâtisseur] %%writefile {remote:32s} épinglé VERT au corps")
n_md = sum(1 for c in relu["cells"] if c["cell_type"] == "markdown")
n_code = sum(1 for c in relu["cells"] if c["cell_type"] == "code")
print(f"[bâtisseur] LE NOTEBOOK BÂTI : {SORTIE.name} — {len(relu['cells'])} cellules "
      f"({n_md} md · {n_code} code), {SORTIE.stat().st_size:,} o")
print("[bâtisseur] les cinq épingles tenues · chaque corps de cellule round-trip byte-byte — le bâti est clos")
