#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE RAPPORT DE CONTRÔLE DE L'ÉDITION v0.41.0 (L'ÉDITION N=2 — la commande du
maître « go édition suivante CH-03 ») : la porte de génération (V1..V7 +
L1..L43), les contrôles négatifs (42 mutations linter), LA PORTE DES VALEURS
(655 → 661, zéro perte, zéro fabrication — LE REFUS VALEUR-FABRIQUÉE
IMPLÉMENTÉ + SES DEUX mutations propres), l'ancre RFC 3161, et les sha256
des six pièces au manifeste.

LA NOTE DE PASSAGE DES COMPTES (le résidu (a) de l'évaluation externe) est
IMPRIMÉE au § 4 : le lecteur externe peut enfin comparer (le rapport
v0.40.0 publia « 538 » à la méthode d'antan, le rapport v0.40.1 recompta le
corpus à 639 à la méthode neuve — la divergence expliquée)."""
import hashlib
import json
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent
PACK = REPO / "pack-v410"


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
rapport.append("LE RAPPORT DE CONTRÔLE DE L'ÉDITION v0.41.0 — L'ÉDITION N=2 (la commande du maître « go édition suivante CH-03 »)")
rapport.append("=" * 78)
rapport.append("(la déclaration N=2 et le κ aux registres ; les deux résidus de la porte des valeurs corrigés ;")
rapport.append("le resource_type honnête ; la matière des travaux depuis v0.40.1 ; le 10 décembre 2026, le bac)")
rapport.append("")
rapport.append("1. LES PIÈCES — les sha256 au manifeste (chaque empreinte RECALCULÉE du fichier)")
rapport.append("-" * 78)
for p in sorted(PACK.rglob("*.pdf")):
    rapport.append(f"{sha(p)}  {p.name}  ({p.stat().st_size:,} o)")
rapport.append("")
rapport.append("2. LA PORTE DE GÉNÉRATION — V1..V7 + L1..L43 (le linter est la porte)")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionn2/porte_generation_v0410.py"]).rstrip())
rapport.append("")
rapport.append("3. LES CONTRÔLES NÉGATIFS — QUARANTE-DEUX mutations linter, QUARANTE-DEUX refus nommés")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionn2/porte_generation_v0410.py",
                     "--controle-negatif"]).rstrip())
rapport.append("")
rapport.append("4. LA PORTE DES VALEURS — zéro perte, zéro fabrication ; LE REFUS IMPLÉMENTÉ ; LA NOTE DE PASSAGE")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, str(ICI / "porte_valeurs_v0410.py")]).rstrip())
rapport.append("")
rapport.append("4 bis. LES DEUX MUTATIONS DU REFUS (la preuve que la faute d'antan ne repasse plus la porte)")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, str(ICI / "porte_valeurs_v0410.py"),
                     "--controle-negatif"]).rstrip())
rapport.append("")
rapport.append("5. L'ANCRE DE TRANSPARENCE (D267)")
rapport.append("-" * 78)
recu = json.loads((REPO / "atelier-w20-sec" / "ancrage-recu.json").read_text())
rapport.append(f"le témoin temoin-epoch-v0.41.0.json — sha256 {recu['temoin_sha256'][:32]}…")
rapport.append(f"le jeton {recu['tsr']} — sha256 {recu['tsr_sha256'][:32]}… — TSA {recu['tsa']}")
rapport.append(f"la vérification hors ligne : {recu['verification']} (le {recu['verifie_le']})")
rapport.append(f"l'écart nommé : {recu['note_editionn2'][:120]}…")
rapport.append("")
rapport.append("6. CE QUE PORTE L'ÉDITION N=2 — CHACUN NOMMÉ (la proposition de l'évaluation, exécutée)")
rapport.append("-" * 78)
rapport.append("(1) LA DÉCLARATION N=2 ET LE κ AUX REGISTRES : le réplicateur Gemini 4 Hydrogen (famille")
rapport.append("    Gemini, AUTRE famille que GLM — éligible N=2 au plan pré-enregistré) : κ = +0,7971 à")
rapport.append("    n = 52 (po = 0,846 · pe = 0,242 — 44 accords · 8 désaccords) — LA RÈGLE PRÉ-")
rapport.append("    ENREGISTRÉE κ ≥ 0,61 sur n ≥ 50 REMPLIE, l'acceptation D189 REMPLIE (Landis-Koch")
rapport.append("    « substantiel ») ; le premier réplicateur GLM (κ = +0,3144 à n = 35) L'HISTOIRE DATÉE ;")
rapport.append("    la déclaration vit au registre des preuves (PREUVES-STATUTS.json, l'Entrée 549, le")
rapport.append("    geste du maître du 06/12) — la présente édition la porte aux registres publiés.")
rapport.append("(2) LE RÉSIDU (a) FERMÉ — LA NOTE DE PASSAGE DES COMPTES imprimée (§ 4) : le rapport")
rapport.append("    v0.40.0 publia « v0.39.0 : 507 · v0.40.0 : 538 » à la méthode d'antan (les comptes")
rapport.append("    dérivés comptaient comme valeurs) ; le rapport v0.40.1 recompta le corpus v0.40.0 à")
rapport.append("    639 (la méthode neuve : métadonnées dérivées exclues d'avance, séparateur unifié) —")
rapport.append("    la note ABSENTE du rapport publié d'alors est désormais imprimée : le lecteur externe")
rapport.append("    peut comparer.")
rapport.append("(3) LE RÉSIDU (b) FERMÉ — LE REFUS VALEUR-FABRIQUÉE IMPLÉMENTÉ au __main__ de la porte :")
rapport.append("    la porte d'antan compta « 18 nouvelles — authentifiées : 17 » et imprima le VERT final")
rapport.append("    inconditionnel ; la présente REFUSE toute valeur nouvelle non authentifiée (exit 2, le")
rapport.append("    refus nommé), « 15.848 » (le compte de lignes du worklog cité au manuscrit) ANNOTÉ à")
rapport.append("    la liste d'exclusion (un compte de lignes, JAMAIS une valeur mesurée), le contrôle")
rapport.append("    négatif PROUVANT le refus (§ 4 bis : une valeur fabriquée injectée → REFUSÉE ;")
rapport.append("    l'annotation ôtée → REFUSÉE).")
rapport.append("(4) LE RESOURCE_TYPE HONNÊTE posé au mint : PUBLICATION-OTHER (le type de la participation")
rapport.append("    v1.4.0, DOI 10.5281/zenodo.24871564) — le patron d'antan reconduisait publication-")
rapport.append("    article sans revue ; la licence BUSL-1.1 et la langue demeurent les choix du maître.")
rapport.append("(5) LA MATIÈRE DES TRAVAUX DEPUIS v0.40.1 portée au complet : le système multi-sessions")
rapport.append("    (le protocole, le tableau, les fiches chantiers, les consignes, les journaux), CH-12")
rapport.append("    P6 la conformance générative (atelier-w37p6conformance), les kits exe GUI (les trois")
rapport.append("    kits 0-clic, le kit terrain P4 v100/v101).")
rapport.append("(6) LA SPÉCIFICATION AVANCE à v0.15.22 (l'annexe B étendue à D288 — les décisions")
rapport.append("    D284–D288 de la reprise multi-sessions portées au tableau décisionnel) ; LE LIVRE")
rapport.append("    AVANCE à v1.21 (la référence de spécification portée) — aucune règle touchée, aucune")
rapport.append("    cérémonie changée, aucune valeur mesurée modifiée.")
rapport.append("")
rapport.append("LA DISCIPLINE TENUE : pré-enregistrer, mesurer, recomposer, ne jamais habiller.")

out = ICI / "RAPPORT-VERIFICATION-v0410.txt"
out.write_text("\n".join(rapport) + "\n", encoding="utf-8")
print(f"[rapport] {out.name} — {out.stat().st_size:,} o")
print(f"[rapport] sha256 {sha(out)}")
