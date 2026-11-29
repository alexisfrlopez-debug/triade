#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — L'EXTRACTION DES CELLULES v107 (la voie du pilote) : les cellules
de code PLAINES deviennent cellules/cellule-{n}.py (l'ordre d'exécution) ; les
cellules %%writefile deviennent les FICHIERS STAGÉS (stage/<nom>) ; LA VIGIE
(la garde manuelle du maître) est notée PİLİTE-PASSE (le pilote observe le
journal — sa propre vigie). Le manifeste porte l'ordre."""
import json
import pathlib

ICI = pathlib.Path("/home/z/my-project/v107")
NB = json.loads((ICI / "Entrainement-Colab-v1071-RLVR-VIVANTE.ipynb").read_text(encoding="utf-8"))
DOS_CEL = ICI / "cellules"
DOS_STAGE = ICI / "stage"
DOS_CEL.mkdir(exist_ok=True)
DOS_STAGE.mkdir(exist_ok=True)

ordre, n = [], 0
for c in NB["cells"]:
    if c["cell_type"] != "code":
        continue
    src = "".join(c["source"])
    lignes = src.split("\n")
    if lignes[0].startswith("%%writefile"):
        cible = lignes[0].split(None, 1)[1].strip()
        nom = pathlib.Path(cible).name
        # v1071 — LA DÉRIVE DE DÉPÔT TUÉE À LA RACINE (l'amendement V1071 § 3 : le
        # « + \n » doublait le saut final du corps — le stage divergeait de l'épingle
        # %%writefile d'un saut) : le corps écrit TEL QUEL, byte-byte.
        (DOS_STAGE / nom).write_text("\n".join(lignes[1:]), encoding="utf-8")
        ordre.append({"genre": "stage", "cible": cible, "fichier": f"stage/{nom}",
                      "octets": (DOS_STAGE / nom).stat().st_size})
        print(f"  [stage] {cible} ({(DOS_STAGE / nom).stat().st_size} o)")
        continue
    if "LA VIGIE" in lignes[0] or src.startswith("# LA VIGIE"):
        ordre.append({"genre": "vigie-pilote-passe",
                      "note": "la garde manuelle du maître — le pilote observe le journal (sa propre vigie)"})
        print("  [passe] LA VIGIE — la garde du pilote la remplace")
        continue
    n += 1
    nom_f = f"cellule-{n}.py"
    (DOS_CEL / nom_f).write_text(src if src.endswith("\n") else src + "\n", encoding="utf-8")
    premier = src.strip().split("\n")[0][:80]
    ordre.append({"genre": "cellule", "fichier": f"cellules/{nom_f}",
                  "octets": (DOS_CEL / nom_f).stat().st_size, "titre": premier})
    print(f"  [cellule] {nom_f} ({(DOS_CEL / nom_f).stat().st_size} o) — {premier}")

manifeste = {"notebook": "Entrainement-Colab-v107-RLVR-VIVANTE.ipynb",
             "ordre": ordre, "n_cellules": n}
(ICI / "extraction-cellules.json").write_text(
    json.dumps(manifeste, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"\n[extraction] {n} cellules + {len(ordre) - n - sum(1 for o in ordre if o['genre'] == 'vigie-pilote-passe')} stages — "
      f"le manifeste : extraction-cellules.json")
