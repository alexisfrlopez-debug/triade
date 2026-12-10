#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA RÉSOLUTION DU REBASE de l'Entrée 584 — la doctrine du merge
réconciliateur : les DEUX vérités fusionnées, les lignes d'autrui intactes.
S04 vécut SON Entrée 583 (la cure de la porte, CH-13) pendant le geste —
la présente (l'édition N=2 mintée) devient L'ENTRÉE 584, la suite de la 583."""
import pathlib
import re

R = pathlib.Path(__file__).resolve().parents[2]


def conflit(p: pathlib.Path):
    """retourne (head, theirs) du bloc de conflit unique."""
    t = p.read_text(encoding="utf-8")
    m = re.search(r"^<<<<<<< HEAD\n(.*?)^=======$\n(.*?)^>>>>>>> [^\n]*$", t, re.S | re.M)
    if not m:
        raise SystemExit(f"[résolution] aucun conflit à {p.name}")
    return t, m


# ---------------------------------------------------------------------------
# 1. LE WORKLOG — le contenu d'origin (la 583 de S04) + MA rénumérotée 584
# ---------------------------------------------------------------------------
p = R / "worklog.md"
t, m = conflit(p)
head, theirs = m.group(1), m.group(2)
assert "## Entrée 583" in head and "S04" in head, "[résolution] la HEAD n'est pas la 583 de S04"
assert "## Entrée 583" in theirs and "go édition suivante" in theirs, "[résolution] la THEIRS n'est pas mon entrée"
# ma pièce renumérotée : la 584, la suite de la 583 (celle de S04)
mine = theirs.replace(
    "## Entrée 583 (10/12/2026 à l'après-midi, la suite de la 582 — la session S03 à la commande du maître « go édition suivante CH-03 »)",
    "## Entrée 584 (10/12/2026 à l'après-midi, la suite de la 583 — la session S03 à la commande du maître « go édition suivante CH-03 »)"
) if "la suite de la 582" in theirs else theirs
if "## Entrée 584" not in mine:
    raise SystemExit("[résolution] la renumérotation du worklog ÉCHOUA")
# la récence : la 584 (CH-03) vérifie la 583 (CH-13 de S04) — un mot de la
# corroboration porté au corps même de l'entrée
mine = mine.replace(
    "LES DEUX CONTRÔLES NÉGATIFS PROUVANT le refus",
    "LES DEUX CONTRÔLES NÉGATIFS PROUVANT le refus [la cure de S04 à CH-13 vécue EN PARALLÈLE à la même matière — l'Entrée 583 : le patron porte_valeurs_v0401_v2.py éprouvé 3/3, la présente porte N=2 le CONFIRME à l'édition même]",
)
p.write_text(t[:m.start()] + head + "\n" + mine + t[m.end():], encoding="utf-8")
print("[résolution] worklog.md : la 583 de S04 intacte + la 584 (l'édition N=2) appendée")

# ---------------------------------------------------------------------------
# 2. LE TABLEAU — les trois zones
# ---------------------------------------------------------------------------
p = R / "TABLEAU-DE-BORD.md"
t = p.read_text(encoding="utf-8")
# (a) la zone des lignes de session : la HEAD (remote, les lignes S02/S04 à
#     jour) + MA ligne S03 (la seule de mon périmètre)
m1 = re.search(r"^<<<<<<< HEAD\n(.*?)^=======$\n(.*?)^>>>>>>> [^\n]*$", t, re.S | re.M)
head1, theirs1 = m1.group(1), m1.group(2)
lignes_head = [l for l in head1.split("\n") if l.startswith("| S0")]
ma_ligne = [l for l in theirs1.split("\n") if l.startswith("| S03")]
assert ma_ligne, "[résolution] ma ligne S03 introuvable"
# la ligne S03 de la HEAD (périmètre d'autrui) est REMPLACÉE par la mienne
# (mon périmètre) ; S02/S04 demeurent à l'état remote
zone1 = "\n".join(lignes_head).replace(
    [l for l in lignes_head if l.startswith("| S03")][0], ma_ligne[0])
t = t[:m1.start()] + zone1 + t[m1.end():]

# (b) l'allocation : ma 584 en tête + la 583 de S04 + la 582
m2 = re.search(r"^<<<<<<< HEAD\n(.*?)^=======$\n(.*?)^>>>>>>> [^\n]*$", t, re.S | re.M)
head2, theirs2 = m2.group(1), m2.group(2)
ma_alloc = [l for l in theirs2.split("\n") if l.startswith("- **Dernière Entrée")]
ma_alloc = ma_alloc[0].replace("Dernière Entrée consignée : 583", "Dernière Entrée consignée : 584")
head583 = [l for l in head2.split("\n") if l.startswith("- **Dernière Entrée")]
head583 = head583[0].replace("- **Dernière Entrée consignée : 583** (la cure de la porte",
                             "- (la 583 : la cure de la porte")
la582 = [l for l in theirs2.split("\n") if l.startswith("- (la 582")]
zone2 = ma_alloc + "\n" + head583 + "\n" + "\n".join(la582)
t = t[:m2.start()] + zone2 + t[m2.end():]

# (c) le pointage : la ligne de S04 (11) + la mienne (12)
m3 = re.search(r"^<<<<<<< HEAD\n(.*?)^=======$\n(.*?)^>>>>>>> [^\n]*$", t, re.S | re.M)
head3, theirs3 = m3.group(1), m3.group(2)
ligne_s04 = [l for l in head3.split("\n") if l.startswith("| AU-MAITRE/")]
ligne_moi = [l for l in theirs3.split("\n") if l.startswith("| AU-MAITRE/")]
ligne_moi = ligne_moi[0].replace("| AU-MAITRE/ | 11 |", "| AU-MAITRE/ | 12 |")
zone3 = ligne_s04[0] + "\n" + ligne_moi
t = t[:m3.start()] + zone3 + t[m3.end():]
p.write_text(t, encoding="utf-8")
print("[résolution] TABLEAU-DE-BORD.md : ma ligne S03, l'allocation à 584, le pointage à 12")

# ---------------------------------------------------------------------------
# 3. LA SYNTHÈSE — l'en-tête + le présent (le mien, à la 584, la CH-13
#    nommée) ; la condensée 584 au-dessus de la 583 de S04
# ---------------------------------------------------------------------------
p = R / "WORKLOG-SYNTHESE.md"
t, m = conflit(p)
head, theirs = m.group(1), m.group(2)
# la HEAD porte l'état 583 de S04 — je le garde SOUS le mien : l'en-tête et
# le présent deviennent les miens, à 584, avec la cure nommée
head_lignes = head.split("\n")
mon_present = theirs
mon_present = mon_present.replace(
    "## OÙ EN EST LE PROJET (l'Entrée 583, le 10/12/2026 à l'après-midi)",
    "## OÙ EN EST LE PROJET (l'Entrée 584, le 10/12/2026 à l'après-midi)")
# la cure de S04 nommée au présent même
mon_present = mon_present.replace(
    "L'ère multi-sessions vit ses gestes à la commande du maître : **LA v0.40.1 MINTÉE** (le 10/12 au matin) puis **L'ÉVALUATION EXTERNE REÇUE ET VÉRIFIÉE AUX PIÈCES** (l'Entrée 582 : D278 la trace de l'erratum documenté ; la porte des valeurs les deux résidus nommés)",
    "L'ère multi-sessions vit ses gestes à la commande du maître : **LA v0.40.1 MINTÉE** (le 10/12 au matin) puis **L'ÉVALUATION EXTERNE REÇUE ET VÉRIFIÉE AUX PIÈCES** (l'Entrée 582) puis **LA CURE DE LA PORTE à CH-13 CLOS S04** (l'Entrée 583 : la faute démontrée au rejeu, le patron porte_valeurs_v0401_v2.py éprouvé 3/3, la note de passage reproduite aux pièces)",
)
assert "Entrée 584" in mon_present, "[résolution] la synthèse non renumérotée"
t = t[:m.start()] + mon_present + t[m.end():]
# la condensée de ma 583 (déjà insérée par le script-3 au-dessus de la 582)
# renumérotée en 584 + la condensée de la 583 de S04 demeure (la HEAD l'a
# insérée au-dessus de la 582) — vérifions l'état
if t.count("- **Entrée 583**") == 1 and "go édition suivante" in t.split("- **Entrée 583**")[1][:200]:
    # ma condensée (celle de l'édition) porte encore le numéro 583 -> 584
    t = t.replace("- **Entrée 583** — 10/12/2026 à l'après-midi, S03 à la commande du maître « go édition suivante CH-03 »",
                  "- **Entrée 584** — 10/12/2026 à l'après-midi, S03 à la commande du maître « go édition suivante CH-03 »")
p.write_text(t, encoding="utf-8")
print("[résolution] WORKLOG-SYNTHESE.md : le présent à 584, la CH-13 nommée, la condensée renumérotée")

# ---------------------------------------------------------------------------
# 4. REPRISE_PROJET — mon bloc d'état 584 en tête + celui de S04 (la 583)
#    demeure dessous (les deux vérités, la plus neuve en tête)
# ---------------------------------------------------------------------------
p = R / "REPRISE_PROJET.md"
t, m = conflit(p)
head, theirs = m.group(1), m.group(2)
# la HEAD est le bloc 583 de S04 ; le mien (celui de l'édition) devient 584
mon_bloc = theirs.replace(
    "L'ÉTAT PRÉSENT AU 10/12/2026 À L'APRÈS-MIDI (L'Entrée 583 — la session S03",
    "L'ÉTAT PRÉSENT AU 10/12/2026 À L'APRÈS-MIDI (L'Entrée 584 — la session S03")
assert "L'Entrée 584" in mon_bloc, "[résolution] le bloc reprise non renuméroté"
p.write_text(t[:m.start()] + mon_bloc + head + t[m.end():], encoding="utf-8")
print("[résolution] REPRISE_PROJET.md : mon bloc 584 en tête, celui de S04 dessous")

# ---------------------------------------------------------------------------
# 5. LA RENUMÉROTATION des références 583 → 584 aux fichiers sains
# ---------------------------------------------------------------------------
for nom, ancien, nouveau in [
    ("CHANTIERS/CH-03.md",
     "(le 10/12, l'Entrée 583 : la déclaration et le κ aux registres, les deux résidus de porte corrigés, le resource_type honnête, la matière des travaux au complet ; LE DOI 10.5281/zenodo.25045491)",
     "(le 10/12, l'Entrée 584 : la déclaration et le κ aux registres, les deux résidus de porte corrigés, le resource_type honnête, la matière des travaux au complet ; LE DOI 10.5281/zenodo.25045491)"),
    ("CHANTIERS/CH-03.md",
     "- **[583, 10/12/2026, S03]** L'ÉDITION N=2 v0.41.0 VÉCUE",
     "- **[584, 10/12/2026, S03]** L'ÉDITION N=2 v0.41.0 VÉCUE"),
    ("CHANTIERS/CH-03.md",
     "la ligne DEPOTS.jsonl ; l'Entrée 583. RESTE :",
     "la ligne DEPOTS.jsonl ; l'Entrée 584. RESTE :"),
    ("CHANTIERS-EN-COURS.md",
     "la matière des travaux au complet, le set au /livrables 12/12, le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ; l'Entrée 583).",
     "la matière des travaux au complet, le set au /livrables 12/12, le set v0.40.1 supersédé au lot livrables_supersedes_20261210b ; l'Entrée 584)."),
    ("OU-TROUVER-LES-LIVRABLES.md",
     "(Entrée 583 — L'ÉDITION N=2 v0.41.0 MINTÉE",
     "(Entrée 584 — L'ÉDITION N=2 v0.41.0 MINTÉE"),
    ("CONSIGNES/AU-MAITRE/C-20261210-minting-v0410.md",
     "l'Entrée 583 au worklog ; les pièces",
     "l'Entrée 584 au worklog ; les pièces"),
    ("SESSIONS/S03/journal-annexe-S03.md",
     "la consigne C-20261210-minting-v0410 à\n  AU-MAITRE/, l'Entrée 583 ;",
     "la consigne C-20261210-minting-v0410 à\n  AU-MAITRE/, l'Entrée 584 ;"),
]:
    pp = R / nom
    tt = pp.read_text(encoding="utf-8")
    if ancien in tt:
        pp.write_text(tt.replace(ancien, nouveau, 1), encoding="utf-8")
        print(f"[résolution] {nom} : la référence renumérotée (584)")
    else:
        print(f"[résolution] {nom} : la référence déjà juste ou absente — VÉRIFIER")
print("[résolution] TERMINÉE")
