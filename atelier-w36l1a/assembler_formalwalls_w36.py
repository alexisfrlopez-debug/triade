#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ASSEMBLAGE DU KIT FORMAL-WALLS (le prompt P6, la voie B — TOUJOURS
LIVRÉE : le benchmark public de la frontière de vérification formelle).

LE CONTENU (chaque empreinte RECALCULÉE du fichier même) :
  (1) LES DIX MODÈLES CF3-v3e (les paires paire-ij, byte-identiques aux
      scellés du dépôt — jamais retouchés) ;
  (2) LA COURBE DU MUR à cinq tailles + les trois points L1a + le négatif,
      les opérandes RECOMPOSÉS des sorties brutes (le module partagé
      table_operandes.py — la MÊME source de vérité que C40) ;
  (3) L'INCERTITUDE PUBLIÉE : l'IC bootstrap 95 % sur l'exposant (l'outil
      analyseur_bootstrap_w36.py du plan W36MURSTAT, la graine 20261209) ;
  (4) LE RUNBOOK DE REJEU (la machine requise, les paramètres tamarin/maude,
      les six environnements consignés) ;
  (5) LE MANIFESTE (chaque pièce à son sha256 — le kit vérifiable).

LA RÈGLE (le plan W36L1A §5) : le kit NE REVENDIQUE RIEN — il LIVRE la
frontière mesurée avec ses opérandes et son incertitude ; le statut L1a/L2
DEMEURE INCOMPLETE (aucun verdict promu sans pièce)."""
import hashlib
import json
import pathlib
import shutil
import subprocess
import sys
import zipfile

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
KIT = ICI / "TRIADE_kit_formal_walls_v100"
MODELS = REPO / "atelier-w35p5murs" / "paires"


def sha(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


if KIT.exists():
    shutil.rmtree(KIT)
(KIT / "modeles").mkdir(parents=True)
(KIT / "courbe").mkdir(parents=True)

# ---------------------------------------------------------------------------
# (1) LES DIX MODÈLES — byte-identiques aux scellés
# ---------------------------------------------------------------------------
manifeste = []
modeles = sorted(MODELS.glob("CF3-v3e-paire-*.spthy"))
assert len(modeles) == 10, f"[kit] dix modèles attendus, {len(modeles)} trouvés"
for m in modeles:
    shutil.copy2(m, KIT / "modeles" / m.name)
    manifeste.append((m.name, sha(m)))

# ---------------------------------------------------------------------------
# (2)+(3) LA COURBE ET SON INCERTITUDE — recomposées des sorties brutes
# ---------------------------------------------------------------------------
sys.path.insert(0, str(REPO / "atelier-w35p1requal"))
import table_operandes as to  # noqa: E402

l2 = to.courbe_l2()
l1a = to.courbe_l1a()
neg = to.negatif()
b_l2, r2_l2 = to.fit_loglog(l2)
b_l1a, r2_l1a = to.fit_loglog(l1a)

# l'IC bootstrap (l'outil du plan W36MURSTAT — la graine consignée)
r = subprocess.run([sys.executable, str(REPO / "atelier-w36murstat" / "analyseur_bootstrap_w36.py")],
                   capture_output=True, text=True, timeout=600)
assert "IC bootstrap" in r.stdout, f"[kit] l'analyseur a échoué : {r.stdout[-300:]}"
lignes_ic = [l for l in r.stdout.splitlines() if "IC bootstrap" in l or "rejeu" in l]

courbe = ["LA COURBE DU MUR — LE BENCHMARK FORMAL-WALLS (TRIADE, la vague 36)",
          "(les opérandes RECOMPOSÉS des sorties brutes consignées — le module",
          " partagé table_operandes.py, la MÊME source de vérité que le linter C40 ;",
          " chaque point un run unique — l'incertitude publiée AVEC la frontière)",
          "",
          "mur-L2 (le temps au mur en secondes, au plafond mémoire Gio) :"]
for gio, s in l2:
    courbe.append(f"  {gio:>10,.1f} Gio → {s:>12,.3f} s".replace(",", " "))
courbe.append("")
courbe.append("L1a légitime (le lemme de connaissance — trois tailles) :")
for gio, s in l1a:
    courbe.append(f"  {gio:>10,.1f} Gio → {s:>12,.3f} s".replace(",", " "))
courbe.append("")
courbe.append("le négatif-T1 (le témoin falsifié, le budget 1 800 s) :")
for gio, s in neg:
    courbe.append(f"  {gio:>10,.1f} Gio → {s:>12,.3f} s".replace(",", " "))
courbe.append("")
courbe.append(f"l'ajustement log-log mur-L2 : T ~ M^{b_l2:.3f} (R² = {r2_l2:.3f}, n=5)")
courbe.append(f"l'ajustement L1a : T ~ M^{b_l1a:.3f} (R² = {r2_l1a:.3f}, n=3)")
courbe.append("")
courbe.append("L'INCERTITUDE PUBLIÉE (le plan W36MURSTAT — l'outil éprouvé au témoin) :")
courbe.extend("  " + l.strip() for l in lignes_ic)
courbe.append("")
courbe.append("LES STATUTS (aucun verdict promu sans pièce — la frontière EST le résultat) :")
courbe.append("  L3 VERIFIED (1 122 pas, rejoint aux six environnements) · L1c VERIFIED ·")
courbe.append("  L2a VERIFIED · L1a/L2 INCOMPLETE au mur (la voie 3 du maître) ·")
courbe.append("  ProVerif 2/3 · le témoin occ FALSIFIED")
(KIT / "courbe" / "COURBE-FORMAL-WALLS.txt").write_text("\n".join(courbe) + "\n", encoding="utf-8")

# ---------------------------------------------------------------------------
# (4) LE RUNBOOK DE REJEU
# ---------------------------------------------------------------------------
runbook = """LE RUNBOOK DE REJEU — FORMAL-WALLS v1.0.0 (la vague 36)
======================================================
(chaque geste reproductible ; la machine requise nommée ; les sorties brutes
consignées à chaque rejeu — le kit ne remplace pas la mesure, il la rend
rejouable)

1. LA CHAÎNE OUTILS
   tamarin-prover 1.12.0 (ou plus récent — l'écart nommé au rapport s'il
   diverge) + maude 3.4/3.5 (le moteur de réécriture). Aux six environnements
   consignés d'antan : le bac VM · le runner GitHub x86-64 · ARM64 ·
   Ubuntu 24.04/26.04 · les Colab 15,5/51 Gio.

2. LES DIX PAIRES (le lemme l1e_paire_ij — les modèles byte-identiques)
   tamarin-prover-prover modeles/CF3-v3e-paire-12.spthy --prove l1e_paire_12
   (chaque paire ~600 s au bac 4 Go ; la machine 25,5 Go tient les dix)

3. LA COMPOSITION L1a (le but de connaissance — LA FRONTIÈRE)
   le modèle CF3-v3d.spthy (au dépôt, l'atelier-w35p5murs) au plafond
   mémoire : ulimit -v aux quotients 2²⁰ consignés (11 744 051 · 14 680 064 ·
   23 068 672 · 51 904 512 · 85 983 232 Kio = 11,2 · 14,0 · 22,0 · 49,5 ·
   82,0 Gio) — le rejeu des cinq tailles consigne les temps au mur ;
   L1a/L2 attendus INCOMPLETE au-delà (la frontière publiée, jamais un échec
   caché — la voie 3 du maître).

4. LE REJEU L3 (le verdict de référence)
   tamarin-prover modeles/../CF3-v3.spthy --prove L3
   attendu : VERIFIED, 1 122 pas (~31 s au bac).

5. L'ANALYSE (l'IC)
   python3 analyseur_bootstrap_w36.py --runs-json <vos runs>
   (l'IC bootstrap 95 % sur l'exposant, ≥ 10 000 rééchantillonnages, la
   graine consignée — vos runs s'AJOUTENT aux nôtres, la classe C40
   recompose tout).

LA LICENCE DU KIT : celle du dépôt (BUSL-1.1 pour les pièces TRIADE, les
modèles .spthy livrés à la communauté Tamarin/ProVerif pour la reproduction
de la frontière — la citation attendue : le concept DOI du projet).
"""
(KIT / "RUNBOOK-FORMAL-WALLS.txt").write_text(runbook, encoding="utf-8")

# ---------------------------------------------------------------------------
# (5) LE MANIFESTE + L'ANALYSEUR + LE ZIP
# ---------------------------------------------------------------------------
shutil.copy2(REPO / "atelier-w36murstat" / "analyseur_bootstrap_w36.py",
             KIT / "analyseur_bootstrap_w36.py")
manifeste.append(("COURBE-FORMAL-WALLS.txt", sha(KIT / "courbe" / "COURBE-FORMAL-WALLS.txt")))
manifeste.append(("RUNBOOK-FORMAL-WALLS.txt", sha(KIT / "RUNBOOK-FORMAL-WALLS.txt")))
manifeste.append(("analyseur_bootstrap_w36.py", sha(KIT / "analyseur_bootstrap_w36.py")))
lignes = ["LE MANIFESTE DU KIT FORMAL-WALLS v1.0.0 — chaque pièce à son sha256",
          "(les dix modèles byte-identiques aux scellés du dépôt ; le statut L1a/L2",
          " DEMEURE INCOMPLETE — le kit livre la frontière, il ne revendique rien)", ""]
for nom, h in manifeste:
    lignes.append(f"{h}  {nom}")
(KIT / "MANIFESTE-KIT.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8")

zip_p = ICI / "TRIADE_kit_formal_walls_v100.zip"
with zipfile.ZipFile(zip_p, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(KIT.rglob("*")):
        if f.is_file():
            z.write(f, f.relative_to(KIT.parent))
print(f"[kit] {zip_p.name} — {zip_p.stat().st_size:,} o — sha256 {sha(zip_p)}")
print(f"[kit] les dix paires + la courbe + l'IC + le runbook + le manifeste")
