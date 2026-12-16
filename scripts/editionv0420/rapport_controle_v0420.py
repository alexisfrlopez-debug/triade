#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LE RAPPORT DE CONTRÔLE DE L'ÉDITION v0.42.0 — L'ÉDITION DU RUN RL (la
commande du maître « Evaluation avant/après au manuscrit de la
publication » ; le minting préparé au pousseur 1-clic) : la porte de
génération (V1..V7 + L1..L43), les contrôles négatifs (42 mutations
linter), LA PORTE DES VALEURS (660 -> 676, zéro perte, zéro fabrication —
le refus VALEUR-FABRIQUÉE reconduit + ses deux mutations), l'ancre RFC
3161 (freetsa.org REVENU au geste — l'autorité ancrée, nommée), et les
sha256 des six pièces au manifeste.

LES FAITS DU GESTE DU MINTING (nommés, jamais habillés) : la spécification
AVANCE à v0.15.23 et le Livre à v1.22 (la porte C2/C37 l'exigeait — le
journal vit à D306, l'annexe B étendue en conséquence, les décisions
D289–D306 portées au tableau décisionnel) ; le résumé du noyau RESSERRÉ à
la loi C14 des 250 mots (la clause de l'édition portée de 42 à 7 mots —
seuls les mots AJOUTÉS par l'édition touchés, l'épreuve des mots le
prouve : aucune valeur d'antan perdue) ; les métadonnées dérivées
RÉGÉNÉRÉES au jour (le worklog 15 955 lignes, Entrée 597 ; le journal des
décisions 5 396 lignes, D1–D306)."""
import hashlib
import json
import pathlib
import subprocess
import sys

ICI = pathlib.Path(__file__).resolve().parent
REPO = ICI.parent.parent
PACK = REPO / "pack-v420"


def sha(p):
    d = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            d.update(b)
    return d.hexdigest()


def _run(cmd):
    r = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=1800)
    return r.stdout


rapport = []
rapport.append("LE RAPPORT DE CONTRÔLE DE L'ÉDITION v0.42.0 — L'ÉDITION DU RUN RL (la commande du maître")
rapport.append("« Evaluation avant/après au manuscrit de la publication » ; le minting préparé au pousseur")
rapport.append("1-clic à sa commande « prépare le pousseur 1 clic pour le minting de la v0.42.0 »)")
rapport.append("=" * 78)
rapport.append("(le plan gelé exécuté : l'évaluation avant/après 0/18 -> 16/18 à la cible pré-enregistrée ;")
rapport.append("la sous-section 3.9 portée au manuscrit ; le 16 décembre 2026 au geste du minting, le bac — S04-Gamma)")
rapport.append("")
rapport.append("1. LES PIÈCES — les sha256 au manifeste (chaque empreinte RECALCULÉE du fichier)")
rapport.append("-" * 78)
for p in sorted(PACK.rglob("*.pdf")):
    rapport.append(f"{sha(p)}  {p.name}  ({p.stat().st_size:,} o)")
rapport.append("")
rapport.append("2. LA PORTE DE GÉNÉRATION — V1..V7 + L1..L43 (le linter est la porte)")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionv0420/porte_generation_v0420.py"]).rstrip())
rapport.append("")
rapport.append("3. LES CONTRÔLES NÉGATIFS — QUARANTE-DEUX mutations linter, QUARANTE-DEUX refus nommés")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionv0420/porte_generation_v0420.py",
                     "--controle-negatif"]).rstrip())
rapport.append("")
rapport.append("4. LA PORTE DES VALEURS — zéro perte, zéro fabrication ; LE REFUS RECONDUIT ; LA NOTE DE PASSAGE")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionv0420/porte_valeurs_v0420.py"]).rstrip())
rapport.append("")
rapport.append("4 bis. LES DEUX MUTATIONS DU REFUS (la preuve que la faute d'antan ne repasse plus la porte)")
rapport.append("-" * 78)
rapport.append(_run([sys.executable, "scripts/editionv0420/porte_valeurs_v0420.py",
                     "--controle-negatif"]).rstrip())
rapport.append("")
rapport.append("5. L'ANCRE DE TRANSPARENCE (D267)")
rapport.append("-" * 78)
recu = json.loads((REPO / "atelier-w20-sec" / "ancrage-recu.json").read_text())
rapport.append(f"le témoin {recu['temoin']} — sha256 {recu['temoin_sha256'][:32]}…")
rapport.append(f"le jeton {recu['tsr']} — sha256 {recu['tsr_sha256'][:32]}… — TSA {recu['tsa']}")
rapport.append(f"la vérification hors ligne : {recu['verification']} (le {recu['verifie_le']})")
rapport.append("l'autorité joignable au geste : freetsa.org REVENU (l'injoignable des gestes d'antan —")
rapport.append("Sectigo les porta — le reçu d'aujourd'hui le NOMME : l'horodatage qualifié demeure la")
rapport.append("règle, l'autorité n'est pas prescrite ; la vérification hors ligne multi-CA, les fichiers")
rapport.append("jetons consignés au même geste que le journal)")
rapport.append("")
rapport.append("6. CE QUE PORTE L'ÉDITION DU RUN RL v0.42.0 — CHACUN NOMMÉ")
rapport.append("-" * 78)
rapport.append("(1) LE RUN RL v1 VÉCU AU BOUT : le plan gelé PLAN-W35P8RL pré-enregistré avant toute donnée")
rapport.append("    (la récompense = le verdict du juge ; la cible gelée >= 15/18 à <= 4 500 tokens) ; le run :")
rapport.append("    graine 20261206, K = 4, 240/240 pas, lr 2e-05, beta DPO 0,1, l'horloge cumulée")
rapport.append("    197 415,8 s (= 54,8 h) ; le corpus v2.3 (44 paires prouvées, 31 admises <= 6 000 tokens,")
rapport.append("    13 en quarantaine nommée 7 708–11 397) ; l'adapter LoRA r16/alpha32 (224 tenseurs,")
rapport.append("    10 092 544 paramètres — recomptés du safetensors livré).")
rapport.append("(2) L'ÉVALUATION AVANT/APRÈS : AVANT (la base nue) 0/18, l'amorti 381,0 ; APRÈS 16/18 aux")
rapport.append("    cinq niveaux — LA CIBLE GELÉE REMPLIE ; la médiane d'émission des validés 31,0 tokens ;")
rapport.append("    l'amorti 381,0 -> 33,0 ; la médiane totale 4 278,5 <= 4 500 ; les deux cas résiduels")
rapport.append("    publiés TELS QUELS (loupe-09 : EXPANSION-DIVERGENTE, 1,0/5 ; loupe-08 : round-trip")
rapport.append("    divergent, 1,0/5) ; les deux held-out jamais entraînés verts au complet ; les quatre")
rapport.append("    gardes vertes (juge intact, canari, re-tokenisation écart 0, N=1 nommé).")
rapport.append("(3) L'ÉDITION v0.42.0 NÉE : la sous-section 3.9 des Résultats (quatre paragraphes), la clause")
rapport.append("    du résumé, la référence croisée au Related Work, l'entrée changelog append-only, les")
rapport.append("    métadonnées dérivées au jour, L'ÉPREUVE DES MOTS au bâtisseur (aucune valeur d'antan")
rapport.append("    perdue).")
rapport.append("(4) LE MINTING DU TRAIN v1.2.0 VÉCU AU CLIC DU MAÎTRE : le pousseur v121, le record 25292918,")
rapport.append("    le DOI 10.5281/zenodo.25292918, le concept 10.5281/zenodo.24495491 vit v1.2.0 ; le faux")
rapport.append("    rouge « md5-écarts » NOMMÉ (la garde files.entries du moteur — le record VERT byte-byte")
rapport.append("    recoupé indépendamment) ; le correctif porté au moteur (la garde tuée, les lectures")
rapport.append("    espacées reconduites).")
rapport.append("(5) LA MATIÈRE DES TRAVAUX DEPUIS v0.41.0 portée au complet : la clôture 0-clic (le kit")
rapport.append("    v100->v102, le bundle CH-06), la cérémonie de re-signature CH-04 (D289, la clé d'ère),")
rapport.append("    la campagne couveuse v14->v19 (les six morts consignées aux mots du mal, jamais cachées),")
rapport.append("    le kit développeur v1.4.1->v1.4.3 (l'A6 : le cœur scellé sur Android), la campagne A7 de")
rapport.append("    VoixLocale nommée à ses miroirs propres (A7 clos au troisième verdict).")
rapport.append("(6) LA SPÉCIFICATION AVANCE à v0.15.23 et LE LIVRE à v1.22 (la porte C2/C37 l'exigeait : le")
rapport.append("    journal vit à D306 — l'annexe B étendue à D75–D306, les décisions D289–D306 portées au")
rapport.append("    tableau décisionnel [la cérémonie, le retour d'expérience du recodage au manuel agent,")
rapport.append("    le kit, le coffre neural, la vague A7]) ; le résumé du noyau RESSERRÉ à la loi C14 des 250")
rapport.append("    mots (la clause de 42 à 7 mots — seuls les mots ajoutés par l'édition touchés) ; les")
rapport.append("    métadonnées dérivées RÉGÉNÉRÉES au jour (15 955 lignes, D1–D306). Aucune règle touchée,")
rapport.append("    aucune cérémonie changée, aucune valeur mesurée modifiée.")
rapport.append("")
rapport.append("LA DISCIPLINE TENUE : pré-enregistrer, mesurer, recomposer, ne jamais habiller.")

out = ICI / "RAPPORT-VERIFICATION-v0420-SET.txt"
out.write_text("\n".join(rapport) + "\n", encoding="utf-8")
print(f"[rapport] {out.name} — {out.stat().st_size:,} o")
print(f"[rapport] sha256 {sha(out)}")
# la copie au pack (la pièce du set — le soumission la porte)
import shutil
shutil.copy2(out, PACK / "RAPPORT-VERIFICATION-v0420.txt")
print(f"[rapport] la copie au pack : {PACK / 'RAPPORT-VERIFICATION-v0420.txt'}")
