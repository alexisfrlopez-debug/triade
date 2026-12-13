#!/usr/bin/env python3
"""SONDE VM — à exécuter SUR la VM Colab (colab --auth adc exec -s maitre-t4
-f sonde_vm.py) quand la couveuse est morte mais la session vit.
Lit : journal-couveuse.json (lancements, mal nommé, verdicts, fail-closed),
journal-rl.json local (dernier pas), les processus, le GPU."""
import json
import pathlib

def trouve(nom, racines=("/content", "/content/couveuse", pathlib.Path.cwd())):
    for r in racines:
        p = pathlib.Path(r) / nom
        if p.exists():
            return p
        for p in (pathlib.Path(r)).rglob(nom):
            return p
    return None

print("=== JOURNAL-COUVEUSE ===")
pj = trouve("journal-couveuse.json")
if pj is None:
    print("journal-couveuse.json : INTROUVABLE")
else:
    print("pièce :", pj)
    d = json.loads(pj.read_text())
    for l in d.get("lancements", [])[-6:]:
        print(f"essai {l.get('essai')} code {l.get('code')} "
              f"mal « {l.get('mal_nommé')} » duree {l.get('duree_s')}s")
        print("  ligne :", (l.get("ligne_du_mal") or "")[:220])
    m = d.get("memoire", {})
    print("mal_dernier :", m.get("mal_dernier"))
    print("cures_echouees :", json.dumps(m.get("cures_echouees", {}),
                                         ensure_ascii=False))
    print("image_guérie :", m.get("image_guérie"))
    print("instant :", d.get("instant"))

print("\n=== JOURNAL-RL (local) ===")
pr = trouve("journal-rl.json")
if pr is None:
    print("journal-rl.json : INTROUVABLE")
else:
    print("pièce :", pr)
    try:
        ent = json.loads(pr.read_text())
        print(f"entrées : {len(ent)} — dernier pas : {ent[-1].get('pas')}")
        print("t_cumulé :", ent[-1].get("t_cumule"))
    except Exception as e:
        print("illisible :", e)

print("\n=== LES PROCESSUS ===")
import subprocess
r = subprocess.run(["ps", "aux"], capture_output=True, text=True)
for l in r.stdout.splitlines():
    if any(k in l for k in ("couveuse", "praticien", "python")) and "grep" not in l:
        print(l[:200])

print("\n=== LE GPU ===")
r = subprocess.run(["nvidia-smi"], capture_output=True, text=True)
for l in r.stdout.splitlines()[:15]:
    print(l)
