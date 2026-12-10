#!/usr/bin/env python3
"""TRIADE S02 — l'instanciation contrôlée du patron GUI (le précédent du kit v110 :
la substitution contrôlée par script — les noms changent, la logique demeure).
Génère les trois sources des exe depuis TRIADE-0CLIC-GUI.c, puis les recoupe :
aucune ancre @...@ ne doit survivre.
"""
import pathlib, sys

ICI = pathlib.Path(__file__).resolve().parent
PATRON = (ICI / "TRIADE-0CLIC-GUI.c").read_text(encoding="utf-8")

KITS = {
    "GESTE1-0CLIC.c": {
        "TITRE": "TRIADE — LE GESTE MACHINE 0 CLIC (v110)",
        "MOTEUR": "moteur_geste1.py",
        "BANNIERE": "\n".join(
            '    L"%s\\r\\n"' % l for l in [
                "TRIADE — LE GESTE MACHINE 0 CLIC (v110)",
                "les DIX PAIRES CF3-v3e-paire-12..45 puis la composition L1a — la machine du maître",
                "LA COMMANDE : « pour les tests windows, fais des .exe GUI 0 clic » — la fenêtre remplace la console,",
                "le .bat demeure LE REPLI ÉPROUVÉ. Le moteur AUTONOME (vécu à l'Entrée 553) porte tout le poids du geste.",
            ]),
        "PIECES": "\n".join('    L"%s",' % p for p in [
            "moteur_geste1.py", "MANIFESTE-KIT.txt", "modele\\\\CF3-v3d.spthy"]),
        "DEPOT": "Depose le zip des preuves AU COFFRE /archive/test — le labo lira les pieces.",
    },
    "DUDECT-0CLIC.c": {
        "TITRE": "TRIADE — LA BATTERIE DUDECT 0 CLIC (v110)",
        "MOTEUR": "moteur_dudect.py",
        "BANNIERE": "\n".join(
            '    L"%s\\r\\n"' % l for l in [
                "TRIADE — LA BATTERIE DUDECT 0 CLIC (v110)",
                "le geste 4 des six gestes materiels : n >= 10 runs x N {60, 200, 400} x les QUATRE cibles,",
                "l'affinite de coeur fixee, le mesureur SCELLE (dudect_v150.c INTACT byte-byte), le scelle au terme.",
                "LA COMMANDE : « pour les tests windows, fais des .exe GUI 0 clic » — la fenetre remplace la console,",
                "le .bat demeure LE REPLI EPROUVE. L'agregation et la signature restent AU RETOUR du maitre.",
            ]),
        "PIECES": "\n".join('    L"%s",' % p for p in [
            "moteur_dudect.py", "MANIFESTE-KIT.txt", "dudect_v150.c",
            "agregateur_dudect.py", "REGLE-JUGEMENT.txt", "cibles\\\\manifeste-c.txt"]),
        "DEPOT": "Depose le zip des preuves AU COFFRE /test — le labo lira les pieces (l'agregation attend les DEUX machines).",
    },
    "MURS-FORMELS-0CLIC.c": {
        "TITRE": "TRIADE — LES MURS FORMELS 0 CLIC (v110)",
        "MOTEUR": "moteur_formalwalls.py",
        "BANNIERE": "\n".join(
            '    L"%s\\r\\n"' % l for l in [
                "TRIADE — LES MURS FORMELS 0 CLIC (v110)",
                "le rejeu du kit formal-walls v100 : la chaine tamarin+maude, les DIX PAIRES, la composition L1a",
                "aux CINQ tailles prescrites, le rejeu L3, le runs-JSON pour l'analyseur bootstrap.",
                "LA COMMANDE : « pour les tests windows, fais des .exe GUI 0 clic » — la fenetre remplace la console,",
                "le .bat demeure LE REPLI EPROUVE. La frontiere est le resultat honnete (jamais habillee).",
            ]),
        "PIECES": "\n".join('    L"%s",' % p for p in [
            "moteur_formalwalls.py", "MANIFESTE-KIT.txt", "analyseur_bootstrap_w36.py",
            "modeles\\\\CF3-v3e-paire-12.spthy"]),
        "DEPOT": "Depose le zip des preuves AU COFFRE /test — le labo lira les pieces.",
    },
}

for nom, ancr in KITS.items():
    s = PATRON
    for a, v in ancr.items():
        s = s.replace("@%s@" % a, v)
    restant = [m for m in ("@TITRE@", "@MOTEUR@", "@BANNIERE@", "@PIECES@", "@DEPOT@") if m in s]
    if restant:
        print("[ROUGE] ancres survivantes dans", nom, restant)
        sys.exit(1)
    (ICI / nom).write_text(s, encoding="utf-8")
    print("[VERT]", nom, len(s), "octets")
