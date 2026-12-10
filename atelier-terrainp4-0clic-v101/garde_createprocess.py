#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""garde_createprocess.py — LA GARDE DE LA LIGNE DE COMMANDE INSCRIPTIBLE.

Née à la cure v101 (10/12/2026) : le pilote TERRAIN-P4-0CLIC v100 mourut à son
premier geste au poste du maître — CreateProcessW reçut un LITTÉRAL en lecture
seule comme ligne de commande (l'UB documenté : la version W PEUT MODIFIER la
chaîne en place) ; l'écriture du chargeur dans .rdata tua le fil pilote et le
journal gela à [1/6]. La PERMANENTE du maître (§ 4 v1.1 : tout geste qui
revient se dote d'un outil) fait de la friction vécue une garde au texte.

LA RÈGLE : tout appel CreateProcess{A,W} dont le second argument est un
LITTÉRAL (nu ou casté — `(LPWSTR)L"…"`, `(LPSTR)"…"`, `L"…"`, `"…"`) est
ROUGE. La ligne de commande vit TOUJOURS dans un tampon inscriptible
(le précédent du patron TRIADE-0CLIC-GUI.c : `wcscpy(cmd, …)`).

Usage :
  python3 garde_createprocess.py <fichier.c> [fichier.c …]
  exit 0 : VERT (aucun littéral en ligne de commande)
  exit 1 : ROUGE (le motif nommé, fichier + numéro de ligne)
"""
import re
import sys

# le second argument de CreateProcessW/A : après la virgule, un cast
# facultatif puis une quote (L" ou ") => un littéral en lecture seule.
# LA BOUCLE DÉROULÉE ("[^"]\\*(?:\\.[^"]\\*)*") : JAMAIS de retour
# arrière catastrophique — la garde est rapide et muette.
MOTIF = re.compile(
    r'CreateProcess[AW]?\s*\(\s*[^,()]*,\s*'   # ( NULL/0/ appName ,
    r'(?:\(L?P(?:WSTR|STR|CTSTR|CSTR)\)\s*)?'   # le cast facultatif
    r'(?:u8|L)?"[^"\\]*(?:\\.[^"\\]*)*"'      # "…" / L"…" / u8"…"
)


def garde(chemin):
    """rend la liste des lignes ROUGES (fichier, numéro, l'aperçu)"""
    rouges = []
    try:
        texte = open(chemin, encoding="utf-8", errors="replace").read()
    except OSError as e:
        return [(chemin, 0, "INTROUVABLE : %s" % e)]
    for m in MOTIF.finditer(texte):
        ligne = texte.count("\n", 0, m.start()) + 1
        rouges.append((chemin, ligne, m.group(0)[:80]))
    return rouges


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    tout = []
    for chemin in sys.argv[1:]:
        tout.extend(garde(chemin))
    if tout:
        for chemin, num, apercu in tout:
            print("[ROUGE] %s:%d — la ligne de commande LITTÉRALE en lecture "
                  "seule (l'UB CreateProcessW) : %s"
                  % (chemin, num, apercu))
        print("[ROUGE] LA GARDE REFUSE : %d appel(s) au littéral — la ligne "
              "vit dans un tampon INSCRIPTIBLE (le précédent du patron : "
              "wcscpy(cmd, …))." % len(tout))
        return 1
    print("[VERT] %d fichier(s) éprouvé(s) — AUCUN littéral en ligne de "
          "commande CreateProcess." % (len(sys.argv) - 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
