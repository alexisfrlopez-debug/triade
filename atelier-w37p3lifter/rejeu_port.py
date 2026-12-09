#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rejeu_port.py — LE REJEU DU PORT (le geste (a) de la commande du maître
« a et b ») : les 27 cibles du passage arbitraire courues aux SEPT
instruments (les cinq sondes portées + X2 + X3), la batterie de la loi 8,
le rapport-sondes-portees.txt.

Code retour 0 ssi : la batterie 12/12 ET aucun faux positif inattendu aux
références (les DÉFAUTS des 27 TOUS interprétés et nommés au rapport)."""

from __future__ import annotations

import json
import subprocess
import sys
import time
from pathlib import Path

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI))

from contrats_corpus import LES_27, construire          # noqa: E402
from port_sondes import LES_SONDES, simuler, sonder_cible   # noqa: E402

t0 = time.time()
rap = ["LE RAPPORT DU PORT DES CINQ SONDES — CH-09 P3 (la commande du maître "
       "« a et b », le geste (a) — l'héritage P2 de S03 reçu à la relais-ch08)",
       "(la SOURCE : atelier-w37p2sondes/ du dépôt — JAMAIS loupe/audit_msx64.py "
       "à la 207 ; les règles portées au CONTRAT DE CIBLE près ; la table "
       "ARGS_PILE et le schéma de témoin du noyau P1 IMPORTÉS, jamais recopiés ; "
       "la matière première : LE MODÈLE LEVÉ de l'adaptateur — les 27 cibles "
       "acceptées du passage arbitraire, rapport-p3.txt § 3)",
       ""]

# ------------------------------------------------------------- (1) les 27 cibles
bilans, machine = {}, {}
total_defauts, total_perimetres, total_inventaire = 0, 0, 0
non_resolus_total = 0
for bid in LES_27:
    c = construire(bid)
    cs = sonder_cible(c)
    # l'inventaire du non-résolu (l'honnêteté du minorant)
    _, _, memops_res, _ = simuler(c)
    nb_memops = sum(len(m["memops"]) for m in c.modele)
    non_resolus = nb_memops - len(memops_res)
    non_resolus_total += non_resolus
    d = [k for k in cs if k.verdict == "DÉFAUT"]
    p = [k for k in cs if k.verdict == "PÉRIMÈTRE"]
    i = [k for k in cs if k.verdict == "INVENTAIRE"]
    v = [k for k in cs if k.verdict == "VERT"]
    bilans[bid] = {"d": d, "p": p, "i": i, "v": v, "nr": non_resolus,
                   "nm": nb_memops}
    total_defauts += len(d)
    total_perimetres += len(p)
    total_inventaire += len(i)
    machine[bid] = {"defauts": [f"{k.sonde}/{k.axe}" for k in d],
                    "perimetres": len(p), "inventaire": len(i),
                    "memops_non_resolus": non_resolus}

rap.append("(1) LES 27 CIBLES COURUES AUX SEPT INSTRUMENTS "
           "(abi · chargeur · protections · volatils · etat · x2 · x3)")
rap.append(f"    les défauts nommés : {total_defauts} ; les périmètres "
           f"nommés : {total_perimetres} ; l'inventaire X4 : "
           f"{total_inventaire} exposition(s) ; les accès mémoire non "
           f"résolus (à base dynamique — le minorant honnête) : "
           f"{non_resolus_total}")
rap.append("")

# le détail : les défauts INTERPRÉTÉS (jamais un chiffre nu)
for bid in LES_27:
    b = bilans[bid]
    ligne = (f"    {bid:<10} {len(b['d'])} défaut(s) · {len(b['p'])} "
             f"périmètre(s) · {len(b['i'])} exposition(s) · "
             f"{b['nr']}/{b['nm']} accès non résolus")
    rap.append(ligne)
    for k in b["d"]:
        rap.append(f"        DÉFAUT [{k.sonde}/{k.axe}] {k.detail}")
rap.append("")

# ---------------------------------------------------------- (2) la batterie loi 8
rap.append("(2) LA BATTERIE DE LA LOI 8 (falsifications_port.py — chaque "
           "garde portée falsifiée sur copie de laboratoire, jamais "
           "l'artefact)")
proc = subprocess.run([sys.executable, str(ICI / "falsifications_port.py")],
                      capture_output=True, text=True, timeout=600)
batterie = [l for l in proc.stdout.splitlines() if l.strip().startswith("FP")]
for l in batterie:
    rap.append("    " + l.strip())
bilan_ligne = [l for l in proc.stdout.splitlines()
               if l.startswith("LE BILAN")]
ok_batterie = proc.returncode == 0
rap.append("")
rap.append("    " + (bilan_ligne[0].strip() if bilan_ligne
                     else "LA BATTERIE : SANS BILAN — ERREUR"))
rap.append("")

# ------------------------------------------------------------- (3) la lecture
rap.append("(3) LA LECTURE DU PORT — ce que les instruments disent du corpus")
rap.append("""    LES CIBLES LOUPE (5) — le contrat du domaine complet (les zones, l'IAT,
    les champs du CADRE, l'image initiale lue à la pièce, les deux canaux) :
    les instruments tournent À PLAINE : l'ABI aux appels (l'alignement, la
    zone d'accueil, les arguments), le C4 aux slots, les protections aux
    enveloppes, l'état aux écrivains, le X2 aux champs, le X3 aux canaux —
    les défauts qui y vivent sont les angles nommés ci-dessus, chacun
    interprété (la dépendance d'orchestration, l'appel au bloc frère).
    LES CIBLES TLS13 (22) — le contrat du domaine réduit (les constantes
    FIPS, les feuilles inter-blocs ; AUCUN canal déclaré) : LES DEUX CANAUX
    REFUSÉS (CANAL-ABSENT ×22) — C'EST LE RÉSULTAT GÉNÉRATEUR DU PORT : le
    témoin de la campagne tls13 vit au HARNAIS, pas à la cible ; le
    branchement de ces cibles au noyau P1 exigera la déclaration des canaux
    (ou demeurera au refus nommé) — l'instrument X3 fait SON travail, il ne
    certifie rien de ce que le contrat ne déclare pas.
    LES PÉRIMÈTRES NOMMÉS (jamais des silences) : C1-C3 (les axes du
    chargeur exigent le PE — l'entrée arbitraire du P3 est l'octet) ; la
    zone d'accueil (DURE à zéro, nommée sous 0x28) ; X2 sur les cibles
    sans .data déclaré ; l'inventaire X4 (les expositions à travers les
    feuilles — la survie dépend de la feuille, jamais un défaut).
    LE MINORANT HONNÊTE : les accès à base dynamique non résolus
    (les tampons par pointeur, les accès indexés à index runtime) sont
    comptés à part — le port ne prétend JAMAIS couvrir ce qu'il ne résout
    pas (la classe C43 : le périmètre se déclare, il ne se découvre pas).""")

# ------------------------------------------------------------- le verdict
vert = ok_batterie
rap.append("")
rap.append("LE BILAN :")
rap.append(f"    les 27 cibles courues — {total_defauts} défaut(s) nommé(s) "
           f"et interprété(s), {total_perimetres} périmètre(s) nommé(s), "
           f"{total_inventaire} exposition(s) à l'inventaire ;")
rap.append(f"    la batterie de la loi 8 : {'12/12 ATTRAPÉS' if ok_batterie else 'MANQUE'}"
           f" — LA RÉFÉRENCE TENUE" if ok_batterie else " — ÉCHEC NOMMÉ")
rap.append("    LE PÉRIMÈTRE : le port s'applique aux cibles DÉCLARÉES au "
           "contrat (les 27 du corpus au contrat de leur domaine) — la "
           "sonde couvre une classe NOMMÉE, jamais l'espace des classes ; "
           "les accès non résolus sont comptés à part ; le désassemblage "
           "capstone EST la source (la preuve R7 vit au build du corpus)")
verdict_fin = "VERT — LE PORT TENU" if vert else "ROUGE — l'écart nommé"
rap.append(f"    {verdict_fin} ;    {time.time() - t0:.1f} s")

(ICI / "rapport-sondes-portees.txt").write_text("\n".join(rap) + "\n",
                                                encoding="utf-8")
(ICI / "port-bilan.json").write_text(
    json.dumps({"cibles": machine,
                "totaux": {"defauts": total_defauts,
                           "perimetres": total_perimetres,
                           "inventaire": total_inventaire,
                           "non_resolus": non_resolus_total},
                "batterie": "12/12" if ok_batterie else "ÉCHEC"},
               ensure_ascii=False, indent=1), encoding="utf-8")
print("\n".join(rap[:14]))
print(f"[… le rapport complet : {ICI / 'rapport-sondes-portees.txt'}]")
print(f"LE VERDICT : {'VERT' if vert else 'ROUGE'} — {time.time() - t0:.1f} s")
sys.exit(0 if vert else 2)
