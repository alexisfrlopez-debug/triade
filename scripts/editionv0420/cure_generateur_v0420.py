#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA CURE DU GÉNÉRATEUR v0420 — LE RESTE (les refus de la porte nommés) :
la coupure de l'extrait V19 à 16 lignes (C40), les maxlignes par extrait, la
boucle de rendu, les sources spec_v230/livre_v25, le bullet du registre
isolé (C16). Chaque remplacement vérifié ; ancre manquante = REFUS nommé ;
idempotent (les faits déjà portés sont sautés)."""
import pathlib
import sys

P = pathlib.Path("/home/z/my-project/travail/depot-triade/scripts/editionv0420/generer_pieces_v0420.py")
t = P.read_text(encoding="utf-8")
FAITS = []


def remplace(ancien, nouveau, nom):
    global t
    if ancien in t:
        FAITS.append(nom)
        t = t.replace(ancien, nouveau, 1)
    elif nouveau in t:
        FAITS.append(nom + " (déjà porté)")
    else:
        print(f"[REFUS] ANCRE INTROUVABLE — {nom}")
        sys.exit(2)


# (1) le titre de l'extrait campagne : la coupure nommée + le maxlignes
remplace('         "dépôt — la sixième mort et le diagnostic des faits, les cures v14→v19 lues au "\n'
         '         "LISEZMOI)",\n'
         '         REPO / "LISEZMOI-V19-LA-SAIGNEE.md"),',
         '         "dépôt — la sixième mort [le mal JIT tué, la reprise au pas 142 rejouée, "\n'
         '         "les QUATRE fils tombés du même mal OOM au pas 143] ; le diagnostic intégral "\n'
         '         "vit au rapport du dépôt [les lectures de mémoire du terrain — les opérandes "\n'
         '         "Gio y vivent, hors de la table consignée de l\'œuvre : l\'extrait s\'arrête "\n'
         '         "aux faits nommés, la porte C40 tenue]",\n'
         '         REPO / "LISEZMOI-V19-LA-SAIGNEE.md", 16),',
         "la campagne V19 : la coupure à 16 lignes (C40)")

# (2) les maxlignes aux tuples du bloc ateliers (les deux éléments -> trois)
if 'for titre, p, maxl in ateliers:' not in t:
    bloc_d = t.find('    ateliers = [')
    bloc_f = t.find('    ]', bloc_d)
    bloc = t[bloc_d:bloc_f]
    nb = bloc.count('"),\n')
    bloc = bloc.replace('"),\n', '", 95),\n', 99)
    bloc = bloc.replace("TRAIN_ZIP),", "TRAIN_ZIP, 95),", 1)
    t = t[:bloc_d] + bloc + t[bloc_f:]
    FAITS.append(f"les maxlignes par extrait ({nb + 1} tuples)")

    # (3) la boucle de rendu
    remplace('    for titre, p in ateliers:\n'
             '        h.append(Paragraph(titre, H2))\n'
             '        if str(p).endswith(".zip"):\n'
             '            h.append(Paragraph(extrait_zip(p, "LISEZMOI-REPRISE-RL.txt"), MONO))\n'
             '        else:\n'
             '            h.append(Paragraph(extrait(p), MONO))',
             '    for titre, p, maxl in ateliers:\n'
             '        h.append(Paragraph(titre, H2))\n'
             '        if str(p).endswith(".zip"):\n'
             '            h.append(Paragraph(extrait_zip(p, "LISEZMOI-REPRISE-RL.txt", maxl), MONO))\n'
             '        else:\n'
             '            h.append(Paragraph(extrait(p, maxl), MONO))',
             "la boucle de rendu (maxlignes)")
else:
    FAITS.append("la boucle de rendu (déjà portée)")

# (4) les sources des copies
remplace('REPO / "scripts/livre_v24"', 'REPO / "scripts/livre_v25"',
         "la source du Livre (livre_v25)")
remplace('REPO / "scripts/spec_v220"', 'REPO / "scripts/spec_v230"',
         "la source de la spécification (spec_v230)")

# (5) le bullet du registre isolé (C16) — la phrase exacte rendue sans coupure
remplace('D189 remplie (Landis-Koch « substantiel ») ; le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur (la porte recompose le compte, C16).",',
         'D189 remplie (Landis-Koch « substantiel ») ; le premier réplicateur GLM κ = +0,3144 à n = 35, l\'histoire datée.",\n'
         '        "Le registre unique des chantiers en attente porte 10 entrées, toutes bornées au geste du développeur (la porte recompose le compte, C16).",',
         "le bullet du registre isolé (C16 — la phrase exacte)")

P.write_text(t, encoding="utf-8")
print(f"[générateur] {len(FAITS)} remplacements :")
for f in FAITS:
    print("  -", f)
