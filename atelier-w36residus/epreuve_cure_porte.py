#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LES ÉPREUVES DE LA CURE DE LA PORTE DES VALEURS v0.40.1 (CH-13, S04).

L'ÉPREUVE POSITIVE : la v2 saine sur les six pièces → le VERT honnête
(exit 0) — 17 nouvelles TOUTES classées (16 authentifiées + 1 éditoriale),
la métadonnée dérivée 15.848 exclue d'avance et NOMMÉE, la note de passage
rejouée (538 ↔ 639 REPRODUITS).

LES CONTRÔLES NÉGATIFS (les mutations sur COPIES DE LABORATOIRE — les pièces
du dépôt JAMAIS touchées, les copies recréées à chaque rejeu puis détruites) :
  A — LA CLASSIFICATION ÔTÉE : « 15,848 »/« 15.848 » retirée de MÉTA_DÉRIVÉES
      → la valeur vivante au manuscrit devient NON CLASSÉE → la porte doit
      rendre ROUGE (exit 2) : LA FAUTE D'ANTAN ATTRAPÉE PAR LA CURE —
      c'est EXACTEMENT le scénario publié d'antan (le VERT inconditionnel
      contre le compte « authentifiées : 17 » sur 18) ;
  B — L'AUTHENTIFICATION ÔTÉE : la ligne « 0.7971 » (le κ au registre)
      retirée de la liste blanche → ROUGE (exit 2) : toute déclassification
      d'une valeur mesurée = le refus.

La sortie : les constats imprimés ; exit 0 si les TROIS épreuves conformes,
exit 1 sinon — jamais un vert inconditionnel (la leçon même de la faute)."""
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent          # atelier-w36residus
V2 = ICI / "porte_valeurs_v0401_v2.py"

VERDICTS = []


def joue(chemin):
    r = subprocess.run([sys.executable, str(chemin)], capture_output=True, text=True)
    return r.returncode, r.stdout


def mutation(nom, avant, apres):
    """la copie de laboratoire : le code de la v2 avec UNE substitution —
    la copie vit au MÊME niveau que la v2 (parents[1] doit résoudre au REPO),
    elle est détruite à la fin du geste."""
    src = V2.read_text(encoding="utf-8")
    assert avant in src, f"la mutation {nom} : le motif d'avant introuvable"
    copie = ICI / f"_labo-{nom}.py"
    copie.write_text(src.replace(avant, apres), encoding="utf-8")
    return copie


# --- L'ÉPREUVE 1 : la v2 saine — le VERT honnête ---------------------------
code, out = joue(V2)
vert_honnête = (code == 0
                and "le refus VALEUR-FABRIQUÉE IMPLÉMENTÉ" in out
                and "15.848" in out
                and "REPRODUIT" in out)
VERDICTS.append(("ÉPREUVE 1 — la v2 saine (le VERT honnête, exit 0)", vert_honnête,
                 f"exit={code}, le refus nommé au VERT, 15.848 nommée, la note rejouée"))
print(f"[{'VERT' if vert_honnête else 'ROUGE'}] ÉPREUVE 1 — la v2 saine : exit {code}, "
      f"le VERT honnête (17 nouvelles classées, 15.848 exclue et nommée, "
      f"la note de passage rejouée)")

# --- L'ÉPREUVE 2 (MUTATION A) : la classification de 15.848 ôtée ----------
copieA = mutation("A", '"15,848", "15.848"}', "}")
code, out = joue(copieA)
attrapée = (code == 2
            and "VALEUR-FABRIQUÉE" in out
            and "15.848" in out)
VERDICTS.append(("MUTATION A — la classification de 15.848 ôtée (ROUGE attendu)",
                 attrapée, f"exit={code}"))
print(f"[{'VERT' if attrapée else 'ROUGE'}] MUTATION A — la classification de 15.848 ôtée : "
      f"exit {code} — {'LA FAUTE D\'ANTAN ATTRAPÉE : le refus VALEUR-FABRIQUÉE vit et attrape' if attrapée else 'LA CURE DÉFAILLANTE'}")
if not attrapée:
    print(out[-800:])
copieA.unlink()

# --- L'ÉPREUVE 3 (MUTATION B) : l'authentification du κ ôtée ---------------
copieB = mutation("B",
                 '"0.7971": "PREUVES-STATUTS.json — replication_kappa (κ = +0,7971)",',
                 '"0.7971-x": "ôtée à la mutation B",')
code, out = joue(copieB)
attrapée = (code == 2 and "VALEUR-FABRIQUÉE" in out and "0.7971" in out)
VERDICTS.append(("MUTATION B — l'authentification de 0.7971 ôtée (ROUGE attendu)",
                 attrapée, f"exit={code}"))
print(f"[{'VERT' if attrapée else 'ROUGE'}] MUTATION B — l'authentification de 0.7971 ôtée : "
      f"exit {code} — {'toute déclassification d\'une valeur mesurée = le refus' if attrapée else 'LA CURE DÉFAILLANTE'}")
if not attrapée:
    print(out[-800:])
copieB.unlink()

# --- LE VERDICT DES ÉPREUVES ------------------------------------------------
print("=" * 78)
verts = sum(1 for _, v, _ in VERDICTS if v)
print(f"LES ÉPREUVES : {verts}/{len(VERDICTS)} — "
      + ("LA CURE ÉPROUVÉE : le VERT honnête, les deux mutations attrapées "
         "(le refus VALEUR-FABRIQUÉE vit — la faute d'antan ne revit plus)"
         if verts == len(VERDICTS) else "LA CURE DÉFAILLANTE — voir ci-dessus"))
sys.exit(0 if verts == len(VERDICTS) else 1)
