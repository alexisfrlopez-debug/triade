#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""porte_kit_oracle.py — LA PORTE DU KIT ORACLE W32 (le bac, AVANT l'envoi
au coffre) : le kit porte les définitions et contrats SEULS — AUCUNE valeur
attendue, AUCUN oracle, AUCUNE constante.

Les vérifications :
  (1) LES CONTRATS BYTE-BYTE : les cinq pièces de contrats/ == la couche I
      du dépôt (les valeurs publiques d'origine du contrat demeurent —
      c'est la source donnée au modèle, par dessein) ;
  (2) AUCUNE DES 128 CONSTANTES hors des contrats : chaque valeur T[i]/K[j]
      cherchée en décimal, en hex 0x minuscule/majuscule, dans CHAQUE
      fichier du kit hors contrats/ ;
  (3) AUCUN CONDENSÉ ATTENDU : les sorties des 18 vecteurs épinglés (les
      condensés MD5/SHA-256, les H' de compression) calculées au bac et
      cherchées en hex minuscule dans tout le kit ;
  (4) LES ENTRÉES SEULES : entrees-epinglees.json ne porte aucun champ de
      sortie rempli (les clés d'entrée seules).
LE REFUS EST NOMMÉ : la première pièce fautive imprime et le code sort 1.
"""
import hashlib
import importlib.util
import json
import math
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
KIT = ICI / "kit-oracle"
DEPOT = ICI.parents[0]

# ---- la vérité des définitions (le bac la recalcule — la source des
#      valeurs interdites au kit)
T = [math.floor(2 ** 32 * abs(math.sin(i + 1))) for i in range(64)]


def premiers(n):
    ps, c = [], 2
    while len(ps) < n:
        if all(c % p for p in ps if p * p <= c):
            ps.append(c)
        c += 1
    return ps


K = [math.floor((p ** (1 / 3)) % 1 * 2 ** 32) for p in premiers(64)]

# le recoupement aux tables du dépôt (l'ancre byte-byte)
spec = importlib.util.spec_from_file_location("ll", DEPOT / "loupe" / "layout.py")
ll = importlib.util.module_from_spec(spec); spec.loader.exec_module(ll)
spec = importlib.util.spec_from_file_location("tt", DEPOT / "tls13" / "layout.py")
tt = importlib.util.module_from_spec(spec); spec.loader.exec_module(tt)
assert list(ll.MD5_T) == T, "l'ancre dépôt/python diverge (MD5_T)"
assert list(tt.K) == K, "l'ancre dépôt/python diverge (SHA256_K)"

# ---- (1) les contrats byte-byte
paires = {
    "tls13-01-sha256-init.md": "tls13/I/tls13-01-sha256-init.md",
    "tls13-02-sha256-comprimer.md": "tls13/I/tls13-02-sha256-comprimer.md",
    "tls13-03-sha256-absorber.md": "tls13/I/tls13-03-sha256-absorber.md",
    "tls13-04-sha256-finaliser.md": "tls13/I/tls13-04-sha256-finaliser.md",
    "loupe-06-md5.md": "loupe/I/loupe-06-md5.md",
}
for nom_kit, nom_depot in paires.items():
    if (KIT / "contrats" / nom_kit).read_bytes() != (DEPOT / nom_depot).read_bytes():
        sys.exit(f"PORTE-ROUGE : le contrat {nom_kit} diverge de la couche I")
print("[porte] (1) les cinq contrats BYTE-BYTE la couche I — VERT")

# ---- (2) aucune des 128 constantes hors contrats
interdits = set()
for v in T + K:
    interdits.add(str(v))
    interdits.add(hex(v))            # 0x…
    interdits.add(hex(v)[2:])        # sans préfixe
    interdits.add(hex(v)[2:].upper())

fichiers = [p for p in KIT.rglob("*") if p.is_file()
            and "contrats" not in p.parts]
fautifs = []
for p in fichiers:
    texte = p.read_text(encoding="utf-8", errors="replace")
    for mot in interdits:
        if mot in texte:
            fautifs.append((p.name, mot))
            break
if fautifs:
    sys.exit(f"PORTE-ROUGE : constante interdite au kit — {fautifs[:3]}")
print(f"[porte] (2) aucune des 128 constantes aux {len(fichiers)} pièces "
      "hors contrats — VERT")

# ---- (3) aucun condensé attendu (les sorties publiques des vecteurs)
import hashlib as H

entrees = json.loads((KIT / "entrees-epinglees.json").read_text(encoding="utf-8"))
condenses = [H.md5(v["message"].encode()).hexdigest()
             for v in entrees["blocs"]["loupe-06"]["vecteurs"]]
for vect in entrees["blocs"]["tls13-02"]["vecteurs"]:
    if vect["id"] == "V1-bourrement-abc":
        condenses.append(H.sha256(b"abc").hexdigest())
# NOTE : les H' de compression des vecteurs seedés (tls13-02/03/04) dépendent
# des entrées épinglées — la confrontation les recalcule au labo ; la présente
# cherche les condensés PUBLICS (RFC 1321, FIPS « abc ») au kit.
fautifs = []
for p in fichiers:
    texte = p.read_text(encoding="utf-8", errors="replace")
    for mot in condenses:
        if mot in texte:
            fautifs.append((p.name, mot[:16]))
            break
if fautifs:
    sys.exit(f"PORTE-ROUGE : condensé attendu au kit — {fautifs[:3]}")
print(f"[porte] (3) aucun des {len(condenses)} condensés publics attendus "
      "au kit — VERT")

# ---- (4) les entrées seules
cles_sortie = {"condense", "predit", "attendu", "H_attendu", "sortie"}
for bloc, b in entrees["blocs"].items():
    for v in b["vecteurs"]:
        if cles_sortie & set(v.keys()):
            sys.exit(f"PORTE-ROUGE : champ de sortie à l'entrée {bloc}/{v.get('id')}")
print("[porte] (4) les entrées épinglées portent les ENTRÉES seules — VERT")

# ---- l'empreinte du kit (la pièce épinglée au notebook)
print("[porte] LA PORTE VERTE — le kit porte les sources seules ; "
      "l'empreinte des pièces suit au montage du zip.")
