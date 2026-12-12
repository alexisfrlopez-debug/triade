# -*- coding: utf-8 -*-
# test_sante_v15.py — LE HARNIS ÉPROUVÉ AU BAC : la cellule 2bis du v15 lue de la
# pièce même, compilée puis exécutée ; les quatre verdicts de sonde() éprouvés
# (VERT / ROUGE avec LA LIGNE DU MAL nommée / ABSENT / DÉLAI).
import json

V15 = "/home/z/my-project/download/Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v15.ipynb"
nb = json.loads(open(V15, encoding="utf-8").read())
src = "".join(nb["cells"][8]["source"])
assert src.startswith("import os, subprocess"), "la cellule 2bis n'est pas à l'index 8 ?"

# (1) la syntaxe compile
compile(src, "cellule-2bis-v15", "exec")
print("[test] la syntaxe de la cellule 2bis : compile VERT")

# (2) l'exécution entière au bac (sans torch/CUDA ici : les sondes rendent ABSENT,
#     aucun verdict ROUGE — la cellule doit s'achever SANS lever)
try:
    ns = {}
    exec(src, ns)
    print("[test] l'exécution entière au bac : achevée SANS lever (attendu sans torch)")
except RuntimeError as e:
    if "LE SOCLE MALADE" in str(e):
        # un torch présent mais sans CUDA au bac → A/D ROUGES : le fail-closed
        # a fait son office — comportement CORRECT, nommé
        print("[test] le fail-closed socle VÉCU au bac (torch sans CUDA) — CORRECT")
    else:
        raise

# (3) les quatre verdicts du harnais, un à un
sonde = ns["sonde"] if "sonde" in ns else None
assert sonde is not None, "la fonction sonde() doit vivre au namespace"

v = sonde("test VERT", "print('le fils vivant')")
assert v is True, "VERT attendu"
print("[test] verdict VERT : rendu")

r = sonde("test ROUGE", "import sys\n"
         "print('LLVM ERROR: Cannot encode high byte register in REX-prefixed instruction', "
         "file=sys.stderr)\nsys.exit(134)")
assert r is False, "ROUGE attendu"
print("[test] verdict ROUGE : rendu (LA LIGNE DU MAL imprimée ci-dessus)")

ab = sonde("test ABSENT", "import le_module_qui_nexiste_pas")
assert ab is None, "ABSENT attendu"
print("[test] verdict ABSENT : rendu (sans verdict)")

d = sonde("test DÉLAI", "import time; time.sleep(30)", timeout=2)
assert d is False, "DÉLAI attendu"
print("[test] verdict DÉLAI : rendu (le délai expiré nommé)")

print("[test] LE HARNIS ÉPROUVÉ : 4/4 — VERT / ROUGE (LA LIGNE DU MAL nommée) / "
      "ABSENT / DÉLAI ; la syntaxe compile ; l'exécution s'achève sans lever au bac")
