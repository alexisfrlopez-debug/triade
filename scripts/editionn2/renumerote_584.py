#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA RENUMÉROTATION 583 → 584 aux deux fichiers restants (l'édition N=2 est
la 584 — la 583 est celle de S04/CH-13)."""
import pathlib

R = pathlib.Path(__file__).resolve().parents[2]

p = R / "CHANTIERS-EN-COURS.md"
t = p.read_text(encoding="utf-8")
avant = t.count("583") + t.count("584")
# l'en-tête d'état (celui de S04, porté à mon geste le plus récent)
t = t.replace(
    "## L'ÉTAT EN UNE LIGNE (au 10/12/2026 à la mi-journée — l'Entrée 583)",
    "## L'ÉTAT EN UNE LIGNE (au 10/12/2026 à l'après-midi — l'Entrée 584)", 1)
# le paragraphe CH-03 : la référence à mon entrée
i = t.find("- **CH-03** : L'ÉDITION N=2")
j = t.find("\n", i)
parag = t[i:j]
if "l'Entrée 583)." in parag:
    t = t[:i] + parag.replace("l'Entrée 583).", "l'Entrée 584).", 1) + t[j:]
p.write_text(t, encoding="utf-8")
print("CHANTIERS-EN-COURS.md :", t.count("584"), "occurrences de 584 ;", t.count("583"), "de 583 (celles de S04 demeurent)")

p2 = R / "CONSIGNES" / "AU-MAITRE" / "C-20261210-minting-v0410.md"
t2 = p2.read_text(encoding="utf-8")
t2 = t2.replace("l'Entrée 583 au worklog", "l'Entrée 584 au worklog")
p2.write_text(t2, encoding="utf-8")
print("CONSIGNES C-20261210-minting-v0410.md :", t2.count("584"), "occurrences de 584 ;", t2.count("583"), "de 583")
