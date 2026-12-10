#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE PILOTE DE LA BATTERIE v108, LA REPRISE AU PREMIER BORD MORT.
La marche RLVR close à 23:31:35Z au bord mort (l'Entrée 472) ; les pièces au
/test du coffre recoupées VERTES. UN APPEL = UN TOUR idempotent — les marqueurs
au bord sont la loi, le bac ne garde PAS les processus (chaque tour refait le
tour) :

  P0  la session triade-rlvr (une tentative T4 si absente) ;
  P1  les pièces au bord (LE RELAIS RENOUVELÉ — v1081 : le jeton Google
      d'antan expira invalid_grant au matin du 30/11, la reprise en mourut
      HTTP 400 ; les TROIS pièces petites montent à chaque tour : la clef SA
      + LE MONNOYEUR + le relais pointé au comptoir local ; le jeton HF + son
cache, les SIX stages byte-byte, la reprise, le poste, les SEPT cellules du tour) ;
  P1b LE MONNOYEUR vivant (127.0.0.1:8931 — le jeton du compte de service
      z-ai-811, writer au /test, reader aux pièces ; les cellules demeurent
      BYTE-BYTE : elles lisent le même oauth_token_relais.json) ;
  P2  LA REPRISE détachée (l'état du run clos restauré du coffre — les
      marqueurs ETAPE-2/2B/4, les pièces recoupées byte-byte) ;
  P3  la cellule 1 (LE BORD) ;  P4 la cellule 2 (LA ROUTE COFFRE — le kit) ;
  P5  la cellule 4 (LA RECOUPE — les cinq épingles) ;
  P6  LE LANCEUR DIRECT (l'ETAPE-0/1 FRAIS : le juge au bord + la config ;
      l'ETAPE-2/2B/4 sautées aux marqueurs restaurés — la cellule 7 close
      par sa garde MARCHE-DÉJÀ-CLOSE, sa commande court direct) ;
  P7  LE POSTE (rapport-poste.txt — la cellule 1 du v1067 portée) ;
  P8  la cellule 8 (LE SERVING POST-RLVR à la pièce du coffre) ;
  P9  la cellule 9 (LA BATTERIE — la campagne au plan gelé) ;
  P10 la cellule 10 (LE RETOUR + LA COMPARAISON AUX TROIS LIGNES) ;
  P11 la cellule 11 (LE BILAN) ;  P12 le rapatriement au bac.

Les cellules 3 (généalogie), 5 (jeton HF), 6 (veilleur), 7 (lancement) sont
SAUTÉES, chacune nommée : la généalogie n'est lue par RIEN au bord de la
batterie (l'ETAPE-2 close aux marqueurs + pièces) ; la cellule 5 DÉLIERAIT
le jeton posé (HFTOKEN vide) ; le veilleur garde un run déjà au coffre ; la
cellule 7 refuse une marche close. LE ROUGE ARRÊTE LE TOUR (fail-closed)."""
import json
import pathlib
import subprocess
import sys
import time

ICI = pathlib.Path("/home/z/my-project/v107")
CEL = ICI / "cellules"
STAGE = ICI / "stage"
LOG = ICI / "pilote-batterie.log"
ETAT_LOCAL = ICI / "etat-batterie-v108.json"
SESSION = "triade-rlvr"
BUDGET_TOUR = 470          # secondes de travail par tour
ENV = {"GOOGLE_APPLICATION_CREDENTIALS": "/home/z/my-project/triade/gcp-service-account.json",
       "PATH": "/home/z/.venv/bin:/usr/local/bin:/usr/bin:/bin",
       "HOME": "/home/z"}

CELLULES_DU_TOUR = [1, 2, 4, 8, 9, 10, 11]          # 3/5/6/7 sautées, nommées
STAGES = ["/content/triade_train.py", "/content/triade_fusion_gguf.py",
          "/content/triade_coffre.py", "/content/lanceur.sh",
          "/content/triade_rlvr.py", "/content/veilleur.py"]
# les caps de veille (secondes, cumulées à travers les tours — l'état local)
CAPS = {"reprise": 2100, "c1": 400, "c2": 1200, "c4": 300, "lanceur": 2100,
        "poste": 300, "c8": 4200, "c9": 2700, "c10": 1500, "c11": 400}
DEBUT = time.time()


def dit(msg):
    ligne = f"[{time.strftime('%H:%M:%S')}] {msg}"
    print(ligne, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(ligne + "\n")


def colab(args, timeout=120, essais=3):
    derniere = None
    for i in range(essais):
        try:
            r = subprocess.run(["colab", "--auth=adc"] + args, env=ENV,
                               capture_output=True, text=True, timeout=timeout)
            if r.returncode == 0 and "Connection was lost" not in r.stdout:
                return r.stdout + r.stderr
            derniere = (r.stdout + r.stderr)[-300:]
        except Exception as e:
            derniere = f"{e.__class__.__name__}: {e}"
        time.sleep(12)
    raise RuntimeError(f"COLAB-ROUGE ({args[:2]}) : {derniere}")


def exec_code(code, timeout=120):
    p = ICI / "_exec_bat.py"
    p.write_text(code, encoding="utf-8")
    return colab(["exec", "-s", SESSION, "-f", str(p), "--timeout", str(timeout)],
                 timeout=timeout + 90)


def etat_bord():
    code = (
        "import json, os, pathlib\n"
        "OUT = pathlib.Path('/content/triade-out')\n"
        "d = {}\n"
        "d['markers'] = sorted(p.name for p in OUT.iterdir()) if OUT.exists() else []\n"
        "d['pids'] = {}\n"
        "if OUT.exists():\n"
        "    for p in OUT.glob('*-PID'):\n"
        "        try:\n"
        "            os.kill(int(p.read_text().strip()), 0); d['pids'][p.name] = 'VIT'\n"
        "        except Exception:\n"
        "            d['pids'][p.name] = 'MORT'\n"
        "d['relais'] = pathlib.Path('/content/oauth_token_relais.json').exists()\n"
        "d['sa_clef'] = pathlib.Path('/content/gcp-service-account.json').exists()\n"
        "d['monnoyeur_staged'] = pathlib.Path('/content/monnoyeur.py').exists()\n"
        "d['monnoyeur'] = False\n"
        "try:\n"
        "    import urllib.request\n"
        "    with urllib.request.urlopen('http://127.0.0.1:8931/health', timeout=5) as r:\n"
        "        d['monnoyeur'] = (r.status == 200)\n"
        "except Exception:\n"
        "    pass\n"
        "d['hf_token'] = pathlib.Path('/content/hf-token.txt').exists()\n"
        "d['hf_cache'] = pathlib.Path('/root/.cache/huggingface/token').exists()\n"
        "for f in ('triade_train.py','triade_fusion_gguf.py','triade_coffre.py','lanceur.sh',"
        "'triade_rlvr.py','veilleur.py','reprise_batterie.py','poste_v108.py'):\n"
        "    d['stage_' + f] = (pathlib.Path('/content') / f).exists()\n"
        "d['cellules_envoyees'] = sorted(p.stem.split('-')[1] for p in "
        "pathlib.Path('/content/cellules').glob('cellule-*.py')) "
        "if pathlib.Path('/content/cellules').exists() else []\n"
        "j = pathlib.Path('/content/lanceur.log')\n"
        "d['lanceur_terme'] = '[LANCEUR] TERME' in j.read_text(errors='replace') if j.exists() else False\n"
        "d['lanceur_queue'] = j.read_text(errors='replace').splitlines()[-6:] if j.exists() else []\n"
        "r = pathlib.Path('/content/logs/reprise.log')\n"
        "d['reprise_queue'] = r.read_text(errors='replace').splitlines()[-4:] if r.exists() else []\n"
        "d['endpoint'] = pathlib.Path('/content/endpoint_serving.txt').exists()\n"
        "d['rapport_poste'] = pathlib.Path('/content/rapport-poste.txt').exists()\n"
        "lj = pathlib.Path('/content/logs')\n"
        "for n in " + str(CELLULES_DU_TOUR) + ":\n"
        "    p = lj / f'cellule-{n}.log'\n"
        "    if p.exists():\n"
        "        d.setdefault('journaux', {})[str(n)] = p.read_text(errors='replace').splitlines()[-3:]\n"
        "print('@@ETAT@@' + json.dumps(d, ensure_ascii=False))\n")
    try:
        s = exec_code(code, timeout=90)
        i = s.find("@@ETAT@@")
        return json.loads(s[i + 8:s.rfind("}") + 1])
    except Exception as e:
        return {"erreur": f"{e.__class__.__name__}: {str(e)[:200]}"}


def marqueurs_rouges(e):
    return [m for m in e.get("markers", []) if m.endswith("ROUGE")]


def lance_detache(pid_nom, cmd, marqueur_fait, marqueur_rouge):
    """le lancement détaché au bord — pid + marqueurs FAIT/ROUGE, la loi du tour."""
    code = (
        "import pathlib, subprocess, sys\n"
        "OUT = pathlib.Path('/content/triade-out'); OUT.mkdir(parents=True, exist_ok=True)\n"
        "pathlib.Path('/content/logs').mkdir(exist_ok=True)\n"
        f"pidf = OUT / '{pid_nom}'\n"
        "if pidf.exists():\n"
        "    import os\n"
        "    try:\n"
        "        os.kill(int(pidf.read_text().strip()), 0)\n"
        f"        print('DÉJÀ-LANCÉ : le pid ' + pidf.read_text().strip() + ' VIT'); sys.exit(0)\n"
        "    except Exception:\n"
        "        pass\n"
        f"for m in ('{marqueur_fait}', '{marqueur_rouge}'):\n"
        "    (OUT / m).unlink(missing_ok=True)\n"
        f"cmd = {cmd!r}\n"
        "p = subprocess.Popen(['bash', '-c', cmd], start_new_session=True, cwd='/content')\n"
        "pidf.write_text(str(p.pid))\n"
        "print(f'LANCÉ : pid {p.pid}')\n")
    return exec_code(code, timeout=120)


def attends(cond, phase, e0):
    """sonde au bord jusqu'à la condition ou la fin du budget du tour."""
    while time.time() - DEBUT < BUDGET_TOUR:
        e = etat_bord()
        if "erreur" in e:
            return "ERREUR-BORD", e
        r = marqueurs_rouges(e)
        if r:
            return "ROUGE", e
        if cond(e):
            return "FAIT", e
        time.sleep(40)
    return "TEMPS-DU-TOUR", e0


def cap(phase):
    """le temps cumulé de la phase à travers les tours (l'état local au bac)."""
    st = json.loads(ETAT_LOCAL.read_text()) if ETAT_LOCAL.exists() else {}
    t = st.get("debut", {}).get(phase)
    if t is None:
        st.setdefault("debut", {})[phase] = time.time()
        ETAT_LOCAL.write_text(json.dumps(st))
        return 0.0
    return time.time() - t


def phase_cellule(n, e):
    if f"CELLULE-{n}-FAIT" in e.get("markers", []):
        return "FAIT", e
    if f"CELLULE-{n}-PID" not in e.get("pids", {}) or e["pids"][f"CELLULE-{n}-PID"] == "MORT":
        if f"CELLULE-{n}-ROUGE" in e.get("markers", []):
            return "ROUGE", e
        cmd = (f"python3 -X utf8 /content/cellules/cellule-{n}.py "
               f"> /content/logs/cellule-{n}.log 2>&1 "
               f"&& touch /content/triade-out/CELLULE-{n}-FAIT "
               f"|| touch /content/triade-out/CELLULE-{n}-ROUGE")
        dit(f"[P-c{n}] la cellule {n} lancée (détachée au bord)")
        lance_detache(f"CELLULE-{n}-PID", cmd, f"CELLULE-{n}-FAIT", f"CELLULE-{n}-ROUGE")
    return attends(lambda x: f"CELLULE-{n}-FAIT" in x.get("markers", []), f"c{n}", e)


def main():
    dit("=" * 66)
    dit("LE TOUR DU PILOTE DE LA BATTERIE v108 (idempotent — les marqueurs sont la loi)")

    # P0 · la session
    try:
        sessions = colab(["sessions"], timeout=60, essais=1)
        presente = SESSION in sessions
    except Exception:
        presente = False
    if not presente:
        try:
            s = colab(["new", "-s", SESSION, "--gpu", "T4"], timeout=300, essais=1)
            r = "créée" if ("ready" in s.lower() or "created" in s.lower()
                            or "connected" in s.lower()) else s.strip()[-160:]
            dit(f"[P0] la création T4 : {r}")
            if r != "créée":
                return 0
        except Exception as e:
            dit(f"[P0] la création manquée : {str(e)[-160:]}")
            return 0
    dit("[P0] la session triade-rlvr est là")

    # P1 · les pièces au bord
    e = etat_bord()
    if "erreur" in e:
        dit(f"[P1] l'état illisible : {e['erreur']} — le tour suivant reprendra")
        return 0
    # LE RELAIS RENOUVELÉ (v1081 — l'Entrée 473) : le jeton Google d'antan
    # expira invalid_grant ; les TROIS pièces petites montent à chaque tour
    # (jamais un relais périmé ne traîne au bord), puis le monnoyeur ouvre.
    for local, distant in (
            ("/home/z/my-project/triade/gcp-service-account.json",
             "/content/gcp-service-account.json"),
            ("/home/z/my-project/scripts/monnoyeur.py", "/content/monnoyeur.py"),
            ("/home/z/my-project/scripts/relais-monnoyeur.json",
             "/content/oauth_token_relais.json")):
        colab(["upload", "-s", SESSION, local, distant], timeout=300)
    dit("[P1] LE RELAIS RENOUVELÉ posé : la clef SA + le monnoyeur + le relais "
        "pointé au comptoir local (les cellules byte-byte, elles)")
    if not e.get("hf_token"):
        colab(["upload", "-s", SESSION, "/home/z/my-project/upload/Hugginface.txt",
               "/content/hf-token.txt"], timeout=300)
        dit("[P1] le jeton HF posé (37 o — jamais affiché)")
    if not e.get("hf_cache"):
        exec_code(
            "import pathlib\n"
            "src = pathlib.Path('/content/hf-token.txt')\n"
            "dst = pathlib.Path('/root/.cache/huggingface/token')\n"
            "dst.parent.mkdir(parents=True, exist_ok=True)\n"
            "dst.write_bytes(src.read_bytes().strip() + b'\\n')\n"
            "print('[hf-cache] le jeton au cache huggingface :', len(dst.read_bytes()), 'o')",
            timeout=60)
        dit("[P1] le jeton HF porté au cache huggingface (le harnais de la cellule 8 le lit)")
    manquants = [s for s in STAGES if not e.get("stage_" + s.split("/")[-1])]
    if manquants:
        for distant in manquants:
            colab(["upload", "-s", SESSION, str(STAGE / distant.split("/")[-1]), distant],
                  timeout=600)
        dit(f"[P1] {len(manquants)} stage(s) posé(s) byte-byte")
    if not e.get("stage_reprise_batterie.py"):
        colab(["upload", "-s", SESSION, "/home/z/my-project/scripts/reprise_batterie.py",
               "/content/reprise_batterie.py"], timeout=300)
        dit("[P1] la reprise posée")
    if not e.get("stage_poste_v108.py"):
        colab(["upload", "-s", SESSION, "/home/z/my-project/scripts/poste_v108.py",
               "/content/poste_v108.py"], timeout=300)
        dit("[P1] le poste v108 posé")
    envoyees = [c for c in e.get("cellules_envoyees", [])]
    if len(envoyees) < len(CELLULES_DU_TOUR):
        exec_code("import pathlib\n"
                  "for d in ('/content/cellules', '/content/logs', '/content/triade-out'):\n"
                  "    pathlib.Path(d).mkdir(parents=True, exist_ok=True)\n"
                  "print('[mkdir] les dossiers du bord posés')", timeout=60)
    for n in CELLULES_DU_TOUR:
        if str(n) not in envoyees:
            colab(["upload", "-s", SESSION, str(CEL / f"cellule-{n}.py"),
                   f"/content/cellules/cellule-{n}.py"], timeout=300)
    if len(envoyees) < len(CELLULES_DU_TOUR):
        dit(f"[P1] les cellules du tour posées : {CELLULES_DU_TOUR}")
        dit("[P1] les cellules 3/5/6/7 SAUTÉES, nommées : la généalogie n'est lue par rien "
            "au bord de la batterie ; la 5 délierait le jeton posé ; le veilleur garde un run "
            "déjà au coffre ; la 7 refuse une marche close — sa commande court direct")

    # la marche close ? (les marqueurs restaurés par la reprise)
    e = etat_bord()
    r = marqueurs_rouges(e)
    if r:
        dit(f"[ROUGE] {r} — la marche s'arrête (fail-closed)")
        return 2

    # P1b · LE MONNOYEUR vivant (le comptoir local — les cellules y frappent
    # le jeton ; sa mort est nommée, jamais maquillée)
    e = etat_bord()
    if "erreur" in e:
        dit(f"[P1b] l'état illisible : {e['erreur']} — le tour suivant reprendra")
        return 0
    if not e.get("monnoyeur"):
        code_m = (
            "import pathlib, subprocess, time, urllib.request\n"
            "OUT = pathlib.Path('/content/triade-out'); OUT.mkdir(parents=True, exist_ok=True)\n"
            "pathlib.Path('/content/logs').mkdir(exist_ok=True)\n"
            "def sain():\n"
            "    try:\n"
            "        with urllib.request.urlopen('http://127.0.0.1:8931/health', timeout=5) as r:\n"
            "            return r.status == 200\n"
            "    except Exception:\n"
            "        return False\n"
            "if sain():\n"
            "    print('MONNOYEUR-DÉJÀ-VIVANT')\n"
            "else:\n"
            "    cmd = ('python3 -c \"import google.oauth2\" 2>/dev/null || "
            "pip install -q google-auth; "
            "exec python3 -X utf8 /content/monnoyeur.py')\n"
            "    p = subprocess.Popen(['bash', '-c', cmd], start_new_session=True, "
            "cwd='/content', stdout=open('/content/logs/monnoyeur.log', 'w'), "
            "stderr=subprocess.STDOUT)\n"
            "    (OUT / 'MONNOYEUR-PID').write_text(str(p.pid))\n"
            "    for _ in range(20):\n"
            "        time.sleep(2)\n"
            "        if sain():\n"
            "            print(f'MONNOYEUR-VIVANT pid {p.pid}'); break\n"
            "    else:\n"
            "        print('MONNOYEUR-ROUGE')\n")
        r = exec_code(code_m, timeout=120)
        if "MONNOYEUR-VIVANT" not in r and "MONNOYEUR-DÉJÀ-VIVANT" not in r:
            journal_m = ""
            try:
                code_j = ("import pathlib; p = pathlib.Path('/content/logs/monnoyeur.log')\n"
                          "print(p.read_text(errors='replace')[-300:] if p.exists() else 'vide')")
                journal_m = exec_code(code_j, timeout=60)
            except Exception:
                pass
            dit(f"[P1b] MONNOYEUR-ROUGE — le journal TEL QUEL : {journal_m[-300:]}")
            return 2
        dit("[P1b] le monnoyeur vivant au 127.0.0.1:8931 — le jeton du compte "
            "de service frappe, les cellules y POSTENT comme toujours")
    else:
        dit("[P1b] le monnoyeur vivant déjà (la santé dite)")

    # P2 · LA REPRISE (l'état du run clos restauré du coffre)
    if "REPRISE-BATTERIE-FAIT" not in e.get("markers", []):
        if "REPRISE-PID" not in e.get("pids", {}) or e["pids"]["REPRISE-PID"] == "MORT":
            dit("[P2] la reprise lancée (détachée au bord — ~600 Mio tirés du coffre)")
            lance_detache("REPRISE-PID",
                          "python3 -X utf8 /content/reprise_batterie.py "
                          "> /content/logs/reprise.log 2>&1 "
                          "&& touch /content/triade-out/REPRISE-BATTERIE-FAIT "
                          "|| touch /content/triade-out/REPRISE-BATTERIE-ROUGE",
                          "REPRISE-BATTERIE-FAIT", "REPRISE-BATTERIE-ROUGE")
        v, e = attends(lambda x: "REPRISE-BATTERIE-FAIT" in x.get("markers", []), "reprise", e)
        dit(f"[P2] la reprise : {v}")
        if v == "ROUGE":
            dit("[P2] LE JOURNAL TEL QUEL : " + " | ".join(e.get("reprise_queue", []))[:400])
            return 2
        if v != "FAIT":
            if cap("reprise") > CAPS["reprise"]:
                dit("[P2] CAP-DÉPASSÉ : la reprise ne ferme pas — l'écart nommé, le tour s'arrête")
                return 2
            return 0
    else:
        dit("[P2] la reprise : DÉJÀ FAITE (le marqueur)")

    # P3-P5 · les cellules 1, 2, 4
    for n, cle in ((1, "c1"), (2, "c2"), (4, "c4")):
        e = etat_bord()
        v, e = phase_cellule(n, e)
        dit(f"[P-{cle}] la cellule {n} : {v}")
        if v == "ROUGE":
            dit(f"[P-{cle}] LE JOURNAL TEL QUEL : " +
                " | ".join(e.get("journaux", {}).get(str(n), []))[:400])
            return 2
        if v != "FAIT":
            if cap(cle) > CAPS[cle]:
                dit(f"[P-{cle}] CAP-DÉPASSÉ : la cellule {n} ne ferme pas — l'écart nommé")
                return 2
            return 0

    # P6 · LE LANCEUR DIRECT (l'ETAPE-0/1 FRAIS, l'ETAPE-2/2B/4 sautées aux marqueurs)
    e = etat_bord()
    if not e.get("lanceur_terme") or not all(m in e.get("markers", [])
                                             for m in ("ETAPE-0-FAIT", "ETAPE-1-FAIT")):
        if "LANCEUR-PID" not in e.get("pids", {}) or e["pids"]["LANCEUR-PID"] == "MORT":
            dit("[P6] le lanceur lancé DIRECT (la commande de la cellule 7 : "
                "bash /content/lanceur.sh détaché — l'ETAPE-0/1 frais, le reste sauté)")
            exec_code(
                "import pathlib, subprocess\n"
                "OUT = pathlib.Path('/content/triade-out')\n"
                "journal = open('/content/lanceur.log', 'w')\n"
                "p = subprocess.Popen(['bash', '/content/lanceur.sh'], stdout=journal, "
                "stderr=subprocess.STDOUT, start_new_session=True, cwd='/content')\n"
                "(OUT / 'LANCEUR-PID').write_text(str(p.pid))\n"
                "print(f'LANCEUR LANCÉ : pid {p.pid}')", timeout=120)
        v, e = attends(lambda x: x.get("lanceur_terme")
                       and all(m in x.get("markers", []) for m in ("ETAPE-0-FAIT", "ETAPE-1-FAIT")),
                       "lanceur", e)
        dit(f"[P6] le lanceur : {v}")
        if v == "ROUGE":
            dit("[P6] LE JOURNAL TEL QUEL : " + " | ".join(e.get("lanceur_queue", []))[:400])
            return 2
        if v != "FAIT":
            if cap("lanceur") > CAPS["lanceur"]:
                dit("[P6] CAP-DÉPASSÉ : le lanceur ne ferme pas — l'écart nommé")
                return 2
            return 0
    else:
        dit("[P6] le lanceur : TERME déjà au journal (l'ETAPE-0/1 aux marqueurs)")

    # P7 · LE POSTE (rapport-poste.txt — la cellule 1 du v1067 portée)
    if not e.get("rapport_poste"):
        r = exec_code(pathlib.Path("/home/z/my-project/scripts/poste_v108.py").read_text(),
                      timeout=180)
        if "LE RAPPORT DU POSTE posé" not in r:
            dit(f"[P7] ROUGE — le poste : {r[-300:]}")
            return 2
        dit("[P7] LE POSTE posé : rapport-poste.txt (la cellule 1 du v1067 portée à la reprise)")
        if time.time() - DEBUT > BUDGET_TOUR:
            return 0
    else:
        dit("[P7] le poste : rapport-poste.txt déjà posé au bord")

    # P8-P11 · LA BATTERIE v108 (les cellules 8-11)
    for n, cle in ((8, "c8"), (9, "c9"), (10, "c10"), (11, "c11")):
        e = etat_bord()
        v, e = phase_cellule(n, e)
        dit(f"[P-{cle}] la cellule {n} : {v}")
        if v == "ROUGE":
            dit(f"[P-{cle}] LE JOURNAL TEL QUEL : " +
                " | ".join(e.get("journaux", {}).get(str(n), []))[:400])
            return 2
        if v != "FAIT":
            if cap(cle) > CAPS[cle]:
                dit(f"[P-{cle}] CAP-DÉPASSÉ : la cellule {n} ne ferme pas — l'écart nommé")
                return 2
            return 0

    # P12 · le rapatriement (les pièces rendues au bac)
    dit("[P12] LA BATTERIE v108 CLOSE — le rapatriement des pièces suit")
    return 1


if __name__ == "__main__":
    sys.exit(main())
