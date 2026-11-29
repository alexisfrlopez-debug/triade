#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA VIGIE DU LABO (la garde du run v107 réparé) : sonde toutes les
30 s au bord (les marqueurs, la queue du journal, le GPU), une ligne par
sonde ; LA GARDE SORT sur le vert nommé (l'ETAPE-2 close : la recoupe
généalogique réparée a passé) ou sur le rouge nommé (fail-closed)."""
import pathlib
import subprocess
import sys
import time

ICI = pathlib.Path("/home/z/my-project/v107")
ENV = {"GOOGLE_APPLICATION_CREDENTIALS": "/home/z/my-project/triade/gcp-service-account.json",
       "PATH": "/home/z/.venv/bin:/usr/local/bin:/usr/bin:/bin", "HOME": "/home/z"}
DUREE_S = float(sys.argv[1]) if len(sys.argv) > 1 else 540.0

SONDE = ICI / "sonde_vigie.py"   # la sonde autonome (scripts/sonde_vigie.py, copiée au v107)
import shutil as _sh
_sh.copy("/home/z/my-project/scripts/sonde_vigie.py", SONDE)


def sonde():
    try:
        r = subprocess.run(["colab", "--auth=adc", "exec", "-s", "triade-rlvr",
                            "-f", str(SONDE), "--timeout", "60"],
                           env=ENV, capture_output=True, text=True, timeout=120)
        s = r.stdout + r.stderr
        i = s.find("VIGIE-JSON:")
        if i < 0:
            return {"erreur": s[-160:]}
        import json
        return json.loads(s[i + 11: s.find("\n", i)])
    except Exception as e:
        return {"erreur": f"{e.__class__.__name__}: {e}"[:160]}


t0 = time.time()
derniere_ligne = None
print(f"[VIGIE] la garde ouverte ({DUREE_S / 60:.1f} min, sonde toutes les 30 s)", flush=True)
while time.time() - t0 < DUREE_S:
    e = sonde()
    if "erreur" in e:
        ligne = f"[VIGIE {time.strftime('%H:%M:%S')}] la sonde a manqué : {e['erreur']}"
    else:
        marqueurs = e.get("marqueurs", [])
        etapes = [m for m in marqueurs if m.startswith("ETAPE")]
        dernier_journal = (e.get("journal") or [""])[-1][:120]
        ligne = (f"[VIGIE {time.strftime('%H:%M:%S')}] {' · '.join(etapes) or 'la marche s ouvre'}"
                 f" · GPU {e.get('gpu', '?').replace(chr(10), ' / ')}\n"
                 f"    le journal : {dernier_journal}")
        if e.get("rouge"):
            print(ligne, flush=True)
            print(f"[VIGIE] LE ROUGE NOMMÉ : {e['rouge']} — la marche s'est arrêtée (fail-closed)", flush=True)
            print("    les dernières lignes :", flush=True)
            for l in (e.get("journal") or [])[-6:]:
                print("   ", l[:200], flush=True)
            sys.exit(2)
        if "ETAPE-2-FAIT" in marqueurs:
            print(ligne, flush=True)
            print("[VIGIE] LE VERT NOMMÉ : ETAPE-2-FAIT — la recoupe réparée a passé, "
                  "la marche poursuit (ETAPE-2B la pièce, ETAPE-4 le coffre)", flush=True)
            sys.exit(0)
        if "ETAPE-2B-FAIT" in marqueurs or "ETAPE-4-FAIT" in marqueurs:
            print(ligne, flush=True)
            print("[VIGIE] LA MARCHE EST CLOSE — la batterie v108 suit (cellules 8-11)", flush=True)
            sys.exit(0)
    if ligne != derniere_ligne:
        print(ligne, flush=True)
        derniere_ligne = ligne
    time.sleep(30)
print("[VIGIE] la garde close — la marche continue au bord (le lanceur détaché survit)", flush=True)
