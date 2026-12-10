#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LE PILOTE ENCHAÎNÉ v107, LA BOUCLE IDEMPOTENTE (la loi du bac :
le bac ne garde PAS les processus entre les appels — l'Entrée 459 : « le nohup
de la première heure tué en silence, mesuré » ; la réponse : LA BOUCLE
RE-DÉROULÉE — chaque appel refait le tour, l'idempotence par les marqueurs).

LE TOUR (un appel = un tour) :
  A · la session triade-rlvr absente ? → UNE tentative de création T4 ; sinon
  B · l'état du bord lu (les marqueurs CELLULE-/ETAPE-, le journal) ; puis
     LE PROCHAIN GESTE seul :
     - l'envoi d'une pièce manquante (le jeton relais, les 6 stages, les 11 cellules)
     - le lancement de la prochaine cellule non-close (détaché au bord)
     - l'attente (la marche court : le lanceur détaché vit AU BORD — lui, il survit)
     - la batterie v108 (cellules 8-11) quand la marche est close
  C · l'état rapporté (le journal, les marqueurs, les dernières lignes).

Le pilote ne JAMAIS modifie une cellule close (les marqueurs FAIT sont la loi)."""
import json
import pathlib
import subprocess
import sys
import time

ICI = pathlib.Path("/home/z/my-project/v107")
CEL = ICI / "cellules"
STAGE = ICI / "stage"
LOG = ICI / "pilote.log"
SESSION = "triade-rlvr"
ENV = {"GOOGLE_APPLICATION_CREDENTIALS": "/home/z/my-project/triade/gcp-service-account.json",
       "PATH": "/home/z/.venv/bin:/usr/local/bin:/usr/bin:/bin",
       "HOME": "/home/z"}

STAGES = [("/content/triade_train.py", "triade_train.py"),
          ("/content/triade_fusion_gguf.py", "triade_fusion_gguf.py"),
          ("/content/triade_coffre.py", "triade_coffre.py"),
          ("/content/lanceur.sh", "lanceur.sh"),
          ("/content/triade_rlvr.py", "triade_rlvr.py"),
          ("/content/veilleur.py", "veilleur.py")]
TIMEOUTS = {1: 240, 2: 900, 3: 300, 4: 120, 5: 120, 6: 120, 7: 180,
            8: 3600, 9: 3600, 10: 900, 11: 180}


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
    """exec d'un bout de code au bord (le fichier temporaire local, envoyé)."""
    p = ICI / "_exec.py"
    p.write_text(code, encoding="utf-8")
    return colab(["exec", "-s", SESSION, "-f", str(p), "--timeout", str(timeout)],
                 timeout=timeout + 90)


def etat_bord():
    code = (
        "import json, pathlib\n"
        "OUT = pathlib.Path('/content/triade-out')\n"
        "d = {}\n"
        "d['marqueurs'] = sorted(p.name for p in OUT.iterdir()) if OUT.exists() else []\n"
        "for n in range(1, 12):\n"
        "    if (OUT / f'CELLULE-{n}-FAIT').exists(): d[f'cellule_{n}'] = 'FAIT'\n"
        "    elif (OUT / f'CELLULE-{n}-ROUGE').exists(): d[f'cellule_{n}'] = 'ROUGE'\n"
        "for f in ('triade_train.py','triade_fusion_gguf.py','triade_coffre.py',"
        "'lanceur.sh','triade_rlvr.py','veilleur.py'):\n"
        "    d[f'stage_{f}'] = (pathlib.Path('/content') / f).exists()\n"
        "d['jeton_relais'] = pathlib.Path('/content/oauth_token_relais.json').exists()\n"
        "d['cellules_envoyees'] = len(list(pathlib.Path('/content/cellules').glob('cellule-*.py'))) "
        "if pathlib.Path('/content/cellules').exists() else 0\n"
        "j = pathlib.Path('/content/lanceur.log')\n"
        "d['journal_queue'] = j.read_text(errors='replace').splitlines()[-8:] if j.exists() else []\n"
        "r = pathlib.Path('/content/logs')\n"
        "for n in range(1, 12):\n"
        "    lj = r / f'cellule-{n}.log'\n"
        "    if lj.exists():\n"
        "        d.setdefault('journaux', {})[str(n)] = lj.read_text(errors='replace').splitlines()[-4:]\n"
        "print(json.dumps(d, ensure_ascii=False))\n")
    try:
        s = exec_code(code, timeout=90)
        i = s.find("{")
        return json.loads(s[i:s.rfind("}") + 1])
    except Exception as e:
        return {"erreur": f"{e.__class__.__name__}: {str(e)[:200]}"}


def cree_session():
    try:
        s = colab(["new", "-s", SESSION, "--gpu", "T4"], timeout=300, essais=1)
        return "créée" if ("created" in s.lower() or "connected" in s.lower() or "started" in s.lower()) else s.strip()[-200:]
    except Exception as e:
        return f"refusée : {str(e)[-200:]}"


def lance_cellule(n):
    code = (
        "import pathlib, subprocess, sys\n"
        "n = '" + str(n) + "'\n"
        "py = sys.executable\n"
        "pathlib.Path('/content/logs').mkdir(exist_ok=True)\n"
        "pathlib.Path('/content/triade-out').mkdir(exist_ok=True)\n"
        "for m in (f'/content/triade-out/CELLULE-{n}-FAIT', f'/content/triade-out/CELLULE-{n}-ROUGE'):\n"
        "    pathlib.Path(m).unlink(missing_ok=True)\n"
        "cmd = (f'{py} -X utf8 /content/cellules/cellule-{n}.py > /content/logs/cellule-{n}.log 2>&1 "
        "&& touch /content/triade-out/CELLULE-{n}-FAIT || touch /content/triade-out/CELLULE-{n}-ROUGE')\n"
        "p = subprocess.Popen(['bash', '-c', cmd], start_new_session=True, cwd='/content')\n"
        "print(f'CELLULE {n} LANCÉE : pid {p.pid}')\n")
    return exec_code(code, timeout=120)


def attente_cellule(n, borne_s):
    """Attend le marqueur CELLULE-{n} (le sondage au bord, le bail renouvelé)."""
    t0 = time.time()
    while time.time() - t0 < borne_s:
        e = etat_bord()
        v = e.get(f"cellule_{n}")
        if v == "FAIT":
            return "FAIT", time.time() - t0
        if v == "ROUGE":
            return "ROUGE", time.time() - t0
        time.sleep(45)
    return "TEMPS-DÉPASSÉ", time.time() - t0


def main():
    dit("=" * 66)
    dit("LE TOUR DU PILOTE (idempotent — les marqueurs sont la loi)")
    # A · la session
    try:
        sessions = colab(["sessions"], timeout=60, essais=1)
        presente = SESSION in sessions
    except Exception:
        presente = False
    if not presente:
        r = cree_session()
        dit(f"[A] la création T4 : {r}")
        if not (isinstance(r, str) and r == "créée"):
            return 0
    dit("[A] la session triade-rlvr est là")

    # B · l'état + LE PROCHAIN GESTE
    e = etat_bord()
    if "erreur" in e:
        dit(f"[B] l'état illisible : {e['erreur']} — le tour suivant reprendra")
        return 0
    marqueurs = e.get("marqueurs", [])
    dit(f"[B] marqueurs : {' '.join(marqueurs) or '(aucun)'}")
    if e.get("journal_queue"):
        dit("[B] journal : " + " | ".join(e["journal_queue"][-3:])[:300])

    # B-1 · l'envoi des pièces manquantes
    if not e.get("jeton_relais"):
        colab(["upload", "-s", SESSION,
               "/home/z/my-project/triade/oauth_token_relais.json",
               "/content/oauth_token_relais.json"], timeout=600)
        dit("[B-1] le jeton relais posé")
    manquants = [(d, n) for d, n in STAGES if not e.get(f"stage_{n}")]
    if manquants:
        for distant, nom in manquants:
            colab(["upload", "-s", SESSION, str(STAGE / nom), distant], timeout=600)
            dit(f"[B-1] stage posé : {distant}")
    if e.get("cellules_envoyees", 0) < 11:
        exec_code("import pathlib\npathlib.Path('/content/cellules').mkdir(exist_ok=True)\n", timeout=60)
        for p in sorted(CEL.glob("cellule-*.py")):
            colab(["upload", "-s", SESSION, str(p), f"/content/cellules/{p.name}"], timeout=600)
        dit("[B-1] les 11 cellules envoyées")

    # B-2 · la prochaine cellule non-close (1..7 puis 8..11 après la marche)
    marche_close = any(m in ("ETAPE-4-FAIT", "ETAPE-2B-FAIT") for m in marqueurs)
    cellule_a_lancer = None
    for n in range(1, 12):
        v = e.get(f"cellule_{n}")
        if v in ("FAIT", "ROUGE"):
            continue
        if n >= 8 and not marche_close:
            break            # la batterie attend la close de la marche
        cellule_a_lancer = n
        break
    if cellule_a_lancer is not None and not any(m.endswith("ROUGE") for m in marqueurs):
        n = cellule_a_lancer
        if n in (1, 2, 3, 4, 5, 6, 7):
            dit(f"[B-2] la cellule {n} lancée (détachée au bord)")
            lance_cellule(n)
            v, duree = attente_cellule(n, TIMEOUTS[n])
            dit(f"[B-2] la cellule {n} : {v} en {duree:.0f} s")
            if v == "ROUGE":
                jn = e.get("journaux", {}).get(str(n)) or []
                dit("[B-2] LE JOURNAL TEL QUEL : " + " | ".join(jn)[:400])
        elif n in (8, 9, 10, 11):
            rouge = any(m in marqueurs for m in ("ETAPE-2-ROUGE", "ETAPE-2B-ROUGE", "ETAPE-4-ROUGE"))
            if rouge:
                dit("[B-2] LA MARCHE ROUGE — la batterie ne court pas (fail-closed)")
            else:
                dit(f"[B-2] la cellule {n} lancée (la batterie v108)")
                lance_cellule(n)
                v, duree = attente_cellule(n, TIMEOUTS[n])
                dit(f"[B-2] la cellule {n} : {v} en {duree:.0f} s")
    elif marche_close and all(e.get(f"cellule_{n}") == "FAIT" for n in range(1, 12)):
        dit("[B-2] LA CHAÎNE EST CLOSE — les onze cellules FAIT ; le rapatriement suit")

    # C · l'état final rapporté
    e2 = etat_bord()
    m2 = e2.get("marqueurs", [])
    dit(f"[C] marqueurs : {' '.join(m2)}")
    fait = sum(1 for n in range(1, 12) if e2.get(f"cellule_{n}") == "FAIT")
    dit(f"[C] cellules FAIT : {fait}/11 · la marche : "
        f"{'CLOSE' if any(m in ('ETAPE-4-FAIT', 'ETAPE-2B-FAIT') for m in m2) else 'en marche' if any(m.startswith('ETAPE') for m in m2) else 'non ouverte'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
