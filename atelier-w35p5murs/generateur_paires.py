#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generateur_paires.py — LA DÉCOMPOSITION SUPPLÉMENTAIRE DE L1a PAR
SOUS-ENSEMBLES D'ÉLÉMENTS DÉTENUS (W35P5MURS, le prompt 5 de la vague 35 ;
le plan gelé PLAN-W35P5MURS.md).

LA STRATÉGIE NOMMÉE PAR LE PROMPT : « savoir de l'attaquant par sous-ensembles
d'éléments détenus » — DIX modèles-paires dérivés de CF3-v3d.spthy : dans
chaque paire {xi, xj}, SEULES les deux positions i,j restent fuitables
(PartSurMedia émis pour i,j seulement) ; les huit reconstitutions exigeant
une des trois positions retirées sont MORTES DE FAIT ; le lemme-paire
« K(p) ==> F » (l'impossibilité à DEUX parts) doit VÉRIFIER — chaque
modèle-paire est PETIT (la recherche arrière ne porte que deux fuites).

LA COMPOSITION (l'argument consigné, le lemme au kit du maître) : la
conjointe des dix impossibilités-paires ⇒ dans le modèle entier, K(p)
exige ≥ 3 parts tenues ⇒ l'unique source de Out(p) est une règle de
reconstitution ⇒ L1a. Le mur de l'essai direct (82 Gio) est contourné par
les sous-espaces ; INCOMPLETE demeure INCOMPLETE pour l'essai direct —
la décomposition est la VOIE, jamais une habillage du mur."""
import itertools, pathlib, re

ICI = pathlib.Path(__file__).resolve().parent
SOURCE = ICI.parents[0] / "atelier-w33mursformels/kit/CF3-v3d.spthy"
SORTIE = ICI / "paires"
SORTIE.mkdir(parents=True, exist_ok=True)

BLOC_PARTS = """    !PartsDe(p, ~x1, ~x2, ~x3, ~x4, ~x5),
    PartSurMedia(~x1), PartSurMedia(~x2), PartSurMedia(~x3),
    PartSurMedia(~x4), PartSurMedia(~x5),
    CompteurParts(nul)"""

LEMME = """
/* LE LEMME-PAIRE (v3e, W35P5MURS) — L'IMPOSSIBILITÉ À DEUX PARTS : dans ce
 * modèle-paire, seules les positions xi, xj sont fuitables ; la phrase
 * n'apparaît en sortie QUE des règles de reconstitution (chacune exige
 * TROIS parts distinctes) ; donc K(p) est IMPOSSIBLE pour toute PHRASE née
 * (la garde PhraseVivante — la même que L1a — EXCLUT les parts elles-mêmes :
 * une part fuitée est sujette à K, ce n'est pas une phrase). Le verdict
 * attendu ici est VERIFIED (F sans trace) — c'est une IMPOSSIBILITÉ, pas un
 * témoin d'existence. */
lemma l1e_paire_{i}{j} [use_induction]:
  "All p #n #k. PhraseVivante(p) @ #n & K(p) @ #k ==> F"
"""

def paire(i, j):
    texte = SOURCE.read_text(encoding="utf-8")
    # la chirurgie : seules les positions i,j gardent leur PartSurMedia
    positions = [f"    PartSurMedia(~x{k})," for k in (1, 2, 3, 4, 5)]
    gardees = [f"    PartSurMedia(~x{k})," for k in (i, j)]
    bloc_apres = ("    !PartsDe(p, ~x1, ~x2, ~x3, ~x4, ~x5),\n"
                  + "\n".join(gardees) + "\n    CompteurParts(nul)")
    assert BLOC_PARTS in texte, "le bloc des parts n'est pas trouvé"
    texte = texte.replace(BLOC_PARTS, bloc_apres)
    # le lemme-paire ajouté AVANT le end final (le end d'origine retiré,
    # le lemme vit DANS la théorie)
    lemme = LEMME.format(i=i, j=j)
    assert texte.rstrip().endswith("end"), "le end final introuvable"
    texte = texte.rstrip()[: -len("end")].rstrip() + "\n" + lemme + "\nend\n"
    chemin = SORTIE / f"CF3-v3e-paire-{i}{j}.spthy"
    chemin.write_text(texte, encoding="utf-8")
    return chemin

for i, j in itertools.combinations((1, 2, 3, 4, 5), 2):
    print(paire(i, j))
print("DIX modèles-paires dérivés")
