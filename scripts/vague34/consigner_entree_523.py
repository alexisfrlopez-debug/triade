#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CONSIGNER L'ENTRÉE 523 (l'assemblage v0.38.0 + l'évaluation du projet) —
le worklog append-only, la REPRISE au sommet, le OU-TROUVER au sommet."""
import pathlib

R = pathlib.Path(__file__).resolve().parents[2]

WORKLOG = R / "worklog.md"
REPRISE = R / "REPRISE_PROJET.md"
OUTROUVER = R / "OU-TROUVER-LES-LIVRABLES.md"

ENTREE_523 = """
## Entrée 523 (04/12/2026 au soir, la session de l'assemblage) — **L'ÉTAT PRÉSENT AU 04/12/2026 AU SOIR TARD (L'Entrée 523 — LE PROMPT B DE LA VAGUE 34 EXÉCUTÉ À LA COMMANDE DU MAÎTRE : L'ASSEMBLAGE DU PACK v0.38.0 vécu à LA PORTE VERTE [V1..V7 + L1..L36 ZÉRO ROUGE, 30/30 mutations refusées], LES TROIS PACKS ASSEMBLÉS [soumission 390 668 o md5 f602dc55… · présentation 2 318 110 o md5 ed243f10… · complet 74 340 980 o md5 e4ae70b3…, 4 146 entrées, la clôture héritée 233/233], LE REMÈDE AUX JETONS VÉCU [l'ancre RFC 3161 v0.38.0 posée sur les pièces finales au patron v0.35.0, le jeton 605d3b34… vérifié hors ligne openssl OK, LES FICHIERS JETONS CONSIGNÉS AU MÊME GESTE que l'entrée de journal — la leçon des deux dettes appliquée], LES QUATRE CORRECTIONS DE L'ASSEMBLAGE NOMMÉES [la pièce manuscrit du linter lue à l'UNION noyau ∪ annexes — L'ÉPREUVE DE L'UNION : le ratio 3.22 retiré → C5 refuse ; le fallback C8 relit la SOURCE COURANTE de l'atelier-w34edito — L'ÉPREUVE AD HOC 3/3 : la date du changelog mutée à la source « 30 Nov 2026 » → C8 refuse, la source restaurée byte-byte ; les versions et les titres aux sources de l'édition ; le témoin d'ancrage couvre les SIX pièces] ; L'ÉVALUATION DU PROJET LIVRÉE AU MAÎTRE [EVALUATION-PROJET-v0380.md — le bilan : la thèse méthodologique tenue {T 7/7 · C 7/7 · S 1/7, le vert auto-déclaré démasqué, la corroboration inter-prouveurs}, LES DEUX GESTES FERMANTS {le N=2 vécu · la machine 25,5 Go}, les dettes nommées {l'ancre v0.37.0 non rejouable · le résidu Data availability reporté · la traduction · le checkpoint/sampling}, les risques {la fermeture prématurée à N=1 · le mur mémoire · la dépendance aux infrastructures tierces}])** : LA GÉNÉRATION — generer_pieces_v0380.py [le patron v0370 reconduit] : le pack-v380 aux SIX PIÈCES [le manuscrit EN DEUX FICHIERS depuis l'éditorial — LE NOYAU + SA PIÈCE COMPAGNE reconduites byte-byte aux empreintes scellées 505bec4a… · 2ca68787… ; la spécification v0.15.18 et le Livre v1.17 reconduits byte-byte de la v0.37.0 ; la preuves et la présentation RÉGÉNÉRÉES portant L'ÉCART INTÉGRAL depuis v0.37.0 : l'épreuve du passant {M0' exact, le juge 2/8, le kit v1.0.1}, le noyau compact {479/479 au diff nul}, la dette des jetons, la reprise des registres {tableaux-rapport-W30.md}] ; LA POSE DE L'ANCRE [trois entrées au journal append-only : 81d96662… · 6e5481de… · 605d3b34… — freetsa.org, la re-pose sur les pièces finales] ; LA PORTE [porte_generation_v0380.py : V1 empreintes 6/6 · V2 versions · V3 le ratio 3.22 à l'UNION noyau ∪ annexes · V4 provenance 12/12 · V5 aucun secret · V6 l'ancrage v0.38.0 recoupée · V7 le tableau ; L1..L36 ZÉRO RÉSIDU ; LES TRENTE MUTATIONS TOUTES REFUSÉES 30/30 — les 29 des vagues précédentes reconduites aux chaînes v0.38.0 + l'épreuve de l'union] ; L'ÉPREUVE AD HOC DU FALLBACK C8 [epreuve_fallback_c8_v0380.py : 3/3 VERT — la source courante est bien celle que la porte relit] ; L'ASSEMBLAGE [assembler_packs_v0380.py : la soumission 5 ENTRÉES {le LISEZMOI de l'écart + le noyau + la pièce compagne + le manifeste + le rapport} ; la présentation 13 entrées {le pack-v380 entier} ; le complet 4 146 ENTRÉES {3 178 servies de l'arbre courant · 708 reprises du v0.37.0 · 260 AJOUTS DE L'ÉCART : l'atelier-w34passant + l'atelier-w34edito + le pack-v380 + scripts/vague34 + EMPREINTES-PLANS-VAGUE34.txt + le LISEZMOI + l'évaluation} ; le MANIFESTE-PACKS-v0.38.0.json aux bytes/sha256/md5 ; LA CLÔTURE HÉRITÉE 233/233 ; l'écart v0.38.0 recoupé {le zip du passant · le kit v1.0.1 · les deux pièces de l'éditorial · la porte}] ; LES PÉRIMÈTRES NOMMÉS [AUCUN MINTING — le geste est au maître, la ligne v0.38.0 de DEPOTS.jsonl attend le DOI ; LE RÉSIDU Data availability REPORTÉ — le noyau l'hérite byte-subset de la v0.37.0, la loi du plan gelé de l'éditorial interdisait la retouche, jamais habillé ; la traduction des documents opératoires au modèle du kit anglais demeure LE RÉSIDU NOMMÉ ; la participation v1.3.0 · le train v1.1.0 · le kit dev v1.4.1 · le kit de réplication v1.0.1 non réassemblés {mintés/publiés à leurs gestes}] ; LA CONSIGNATION [la présente Entrée 523 ; REPRISE_PROJET.md au sommet ; OU-TROUVER au sommet ; le LISEZMOI-livrables-v0.38.0.txt à la racine {la version pack — les six pièces, les trois zips, la loi tenue, le remède vécu} ; EVALUATION-PROJET-v0380.md au dépôt {la seconde livraison de la commande du maître}] ; LE PUSH GitHub main [le présent état — le ls-remote APRÈS le geste, la leçon des deux dettes tenue ; LES JETONS AU MÊME COMMIT QUE LE JOURNAL — le remède vécu, pas promis]. LA SUITE : le minting v0.38.0 par la voie API [le maître — les trois packs prêts au depot-zenodo-v0380, les md5 au MANIFESTE à recouper au bord AVANT publish, le concept 10.5281/zenodo.24367343, le parent v0.37.0 = 24810408], l'annonce du kit aux canaux [le texte livré], la machine 25,5 Go [L1a/L2/le négatif], le N=2 vécu [le second réplicateur d'une AUTRE famille ou humain].
"""

BLOC_REPRISE = """**L'ÉTAT PRÉSENT AU 04/12/2026 AU SOIR TARD (L'Entrée 523 — LE PROMPT B DE LA VAGUE 34 EXÉCUTÉ À LA COMMANDE DU MAÎTRE : L'ASSEMBLAGE DU PACK v0.38.0 à LA PORTE VERTE [V1..V7 + L1..L36 zéro rouge, 30/30 mutations refusées — les 29 reconduites + l'épreuve de l'union noyau ∪ annexes], LES TROIS PACKS ASSEMBLÉS au depot-zenodo-v0380 [soumission 390 668 o · présentation 2 318 110 o · complet 74 340 980 o / 4 146 entrées / la clôture héritée 233/233], LE REMÈDE AUX JETONS VÉCU [l'ancre RFC 3161 v0.38.0 posée sur les pièces finales, jeton 605d3b34… vérifié hors ligne, LES FICHIERS JETONS AU MÊME GESTE que l'entrée de journal], LES QUATRE CORRECTIONS DE L'ASSEMBLAGE NOMMÉES au rapport [la pièce manuscrit du linter à l'union noyau ∪ annexes ; le fallback C8 à la source courante {l'épreuve ad hoc 3/3} ; les versions et titres aux sources de l'édition ; le témoin d'ancrage aux six pièces] ; L'ÉVALUATION DU PROJET LIVRÉE [EVALUATION-PROJET-v0380.md — le bilan au maître : la thèse tenue {T 7/7 · C 7/7 · S 1/7}, les DEUX gestes fermants {le N=2 vécu · la machine 25,5 Go}, les dettes et risques nommés])** : le pack-v380 aux SIX pièces [le manuscrit EN DEUX FICHIERS de l'éditorial — noyau 505bec4a… + annexes 2ca68787… byte-byte ; la spécification et le Livre reconduits ; la preuves et la présentation régénérées à l'écart v0.38.0] ; AUCUN MINTING [le geste au maître — les md5 au MANIFESTE, la ligne v0.38.0 de DEPOTS.jsonl attend le DOI] ; le résidu Data availability REPORTÉ [la loi du plan gelé l'interdisait]. LA SUITE : le minting v0.38.0 [maître], l'annonce du kit [maître], la machine 25,5 Go [maître], le N=2 vécu, la traduction des documents opératoires.

"""

LIGNE_OUTROUVER = ("*Mise à jour : 04/12/2026 au soir tard (Entrée 523 — L'ASSEMBLAGE DU PACK v0.38.0 À LA PORTE VERTE "
                   "et L'ÉVALUATION DU PROJET LIVRÉE : les TROIS PACKS au depot-zenodo-v0380 [soumission · présentation · "
                   "complet 4 146 entrées, la clôture héritée 233/233], le pack-v380 aux SIX pièces [le manuscrit EN DEUX "
                   "FICHIERS de l'éditorial — le noyau + sa pièce compagne aux /livrables dès l'Entrée 522], LE REMÈDE AUX "
                   "JETONS VÉCU [l'ancre v0.38.0 jeton 605d3b34…, les fichiers au même geste que le journal], 30/30 mutations "
                   "refusées ; EVALUATION-PROJET-v0380.md au dépôt [le bilan : les deux gestes fermants — le N=2 vécu · la "
                   "machine 25,5 Go] ; AUCUN MINTING — le geste au maître, les md5 au MANIFESTE-PACKS-v0.38.0.json)*\n")

with WORKLOG.open("a", encoding="utf-8") as f:
    f.write(ENTREE_523)
print(f"[worklog] Entrée 523 consignée (+{len(ENTREE_523)} car.)")

_t = REPRISE.read_text(encoding="utf-8")
REPRISE.write_text(BLOC_REPRISE + _t, encoding="utf-8")
print("[reprise] REPRISE_PROJET.md — le bloc 523 au sommet")

_t = OUTROUVER.read_text(encoding="utf-8")
_i = _t.find("*Mise à jour")
if _i > 0:
    OUTROUVER.write_text(_t[:_i] + LIGNE_OUTROUVER + _t[_i:], encoding="utf-8")
else:
    OUTROUVER.write_text(LIGNE_OUTROUVER + _t, encoding="utf-8")
print("[où-trouver] OU-TROUVER-LES-LIVRABLES.md — la mise à jour 523 au sommet")
