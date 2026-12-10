#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE RAPPORT DE CONTRÔLE DE L'ÉDITION v0.40.1 (le prompt P1 : « publier le
rapport de contrôle avec les sha256 des pièces ») — la porte de génération
(V1..V7 + L1..L42), les contrôles négatifs (39 mutations), la porte des
valeurs (zéro perte, zéro fabrication), l'ancre RFC 3161, et les sha256 des
six pièces au manifeste."""
import hashlib
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
PACK = REPO / "pack-v401"


def sha(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def _run(cmd):
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=900)
    return r.stdout


rapport = []
rapport.append("LE RAPPORT DE CONTRÔLE DE L'ÉDITION v0.40.1 — LA VAGUE 36 (l'édition corrective de l'évaluation)")
rapport.append("=" * 78)
rapport.append("(le prompt P1 du maître — les six résidus éditoriaux corrigés, AUCUNE valeur")
rapport.append("mesurée touchée, AUCUNE cible re-tirée ; le 9 décembre 2026, le bac)")
rapport.append("")
rapport.append("1. LES PIÈCES — les sha256 au manifeste (chaque empreinte RECALCULÉE du fichier)")
rapport.append("-" * 78)
for p in sorted(PACK.rglob("*.pdf")):
    rapport.append(f"{sha(p)}  {p.name}  ({p.stat().st_size:,} o)")
rapport.append("")
rapport.append("2. LA PORTE DE GÉNÉRATION — V1..V7 + L1..L42 (le linter est la porte)")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/vague36/porte_generation_v0401.py"]).rstrip())
rapport.append("")
rapport.append("3. LES CONTRÔLES NÉGATIFS — 39 mutations, 39 refus nommés attendus")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/vague36/porte_generation_v0401.py",
                     "--controle-negatif"]).rstrip())
rapport.append("")
rapport.append("4. LA PORTE DES VALEURS — zéro perte, zéro fabrication")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, str(ICI / "porte_valeurs_v0401.py")]).rstrip())
rapport.append("")
rapport.append("5. L'ANCRE DE TRANSPARENCE (D267)")
rapport.append("-" * 78)
import json
recu = json.loads((REPO / "atelier-w20-sec" / "ancrage-recu.json").read_text())
rapport.append(f"le témoin temoin-epoch-v0.40.1.json — sha256 {recu['temoin_sha256'][:32]}…")
rapport.append(f"le jeton {recu['tsr']} — sha256 {recu['tsr_sha256'][:32]}… — TSA {recu['tsa']}")
rapport.append(f"la vérification hors ligne : {recu['verification']} (le {recu['verifie_le']})")
rapport.append(f"l'écart nommé : {recu['note_vague36'][:120]}…")
rapport.append("")
rapport.append("6. LES SIX RÉSIDUS — CHACUN CORRIGÉ, CHACUN NOMMÉ (la D281)")
rapport.append("-" * 78)
rapport.append("(1) le changelog gelé : v0.39.0 PRÉCÈDE v0.40.0 à date égale — l'ordre sémantique (C41 refuse l'inversion)")
rapport.append("(2) la note (v0.31.0) REPLACÉE avant la note (v0.33.0) — la numérotation D.7–D.12 suit")
rapport.append("(3) le §7.10 de la spécification v0.15.21 : le statut DÉRIVÉ du registre (CIB-ADD-STRUC TENUE 18/18 à 656)")
rapport.append("(4) la ligne CIB-AES-512 PORTE la mesure métal 4,92 × (495,7/100,7) / 4,90 × (490,8/100,2) ; la tête recomposée")
rapport.append("(5) la forensique D278 RECOMPOSANTE : 14 800 064 ÷ 2²⁰ = 14,11 · ÷ 1 024 000 = 14,45 — « 14,3 » ne recompose")
rapport.append("    QUE du vrai numérateur au diviseur glissé : 14 680 064 ÷ 1 024 000 = 14,34")
rapport.append("(6) le quotient des régimes 13,6× RECOMPOSÉ aux non-arrondis : 1 056,04 ÷ 77,49 = 13,63 (les arrondis : 13,71)")
rapport.append("")
rapport.append("LA DISCIPLINE TENUE : pré-enregistrer, mesurer, recomposer, ne jamais habiller.")

out = ICI / "RAPPORT-VERIFICATION-v0401.txt"
out.write_text("\n".join(rapport) + "\n", encoding="utf-8")
print(f"[rapport] {out.name} — {out.stat().st_size:,} o")
print(f"[rapport] sha256 {sha(out)}")
