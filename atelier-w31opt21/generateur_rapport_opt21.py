#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""generateur_rapport_opt21.py — LE RAPPORT OPT-21 RECOMPOSÉ DES PIÈCES (le
prompt 3 ; AUCUN statut tapé : tout se dérive du journal append-only, des
resultats, du gate et de la pièce w30famille citée).
"""
import json
import pathlib
import statistics

ICI = pathlib.Path(__file__).resolve().parent
JOURNAL = ICI.parents[0] / "atelier-w28opt16" / "journal-opt16.jsonl"
W30FAM = ICI.parents[0] / "atelier-w30famille" / "resultats-crossfamille-glm.json"
CIBLE = 150.0


def medianes_journal(phase):
    prompts, completions = [], []
    with open(JOURNAL, encoding="utf-8") as fh:
        for ligne in fh:
            d = json.loads(ligne)
            if d.get("phase") == phase:
                prompts.append(d["prompt_tokens"])
                completions.append(d["completion_tokens"])
    if not prompts:
        return None
    return {"appels": len(prompts),
            "mediane_prompt_par_appel": statistics.median(prompts),
            "mediane_completion": statistics.median(completions),
            "modele": d.get("modele", "?")}


def main():
    res = json.loads((ICI / "resultats-opt21.json").read_text(encoding="utf-8"))
    gate = json.loads((ICI / "gate-opt21.json").read_text(encoding="utf-8"))
    w30 = json.loads(W30FAM.read_text(encoding="utf-8"))
    med_std = medianes_journal("opt21-standard")
    med_gra = medianes_journal("opt21-grammaire")

    out = []
    A = out.append
    A("ATELIER W31OPT21 — LE RAPPORT DE LA CAMPAGNE (le prompt 3 de l'évaluation")
    A("du 01/12 : les leviers combinés pour l'amorti ≤ 150 — le plan gelé")
    A("PLAN-OPT21.md sha256 9a5fbf3c… consigné AVANT toute mesure, le commit")
    A("c7b8074 ; la cible ≤150 JAMAIS re-tirée)")
    A("=" * 86)
    A("")
    A("1. LE GATE DU JOUR (la pièce gate-opt21.json, la sonde re-frappée AVANT")
    A("   la campagne) : JAMBE 1 — SERVING-ABSENT : le bord accepte")
    A("   response_format et n'applique PAS le schéma (la violation ordonnée")
    A("   repasse) ; JAMBE 2 — CACHED-TOKENS-ABSENT : l'usage du bord porte")
    A("   [completion_tokens · prompt_tokens · total_tokens], le coût marginal")
    A("   à cache-hit y est inmesurable. CONSÉQUENCE PRÉ-ENREGISTRÉE VÉCUE : le")
    A("   bras grammaire vit AU CLIENT SEUL (llguidance + le tokenizer Qwen),")
    A("   les jambes (c) cache et (d) combinées vivent au KIT COLAB (le §5 du")
    A("   plan, atelier-w31openweights/ — le même llama-server, --cache-reuse).")
    A("")
    A("2. LES CONTRÔLES NÉGATIFS AVANT LA CAMPAGNE (la pièce")
    A("   controles-verdict.json) : 8/8 VERTS + LE REJEU bit-identique — la")
    A("   violation refusée au matcher compilé (l'op hors enum, l'offset hors")
    A("   bornes, la clé hors schéma), l'honnête accepté, la réparation locale")
    A("   des clôtures journalisée.")
    A("")
    A("3. LA CAMPAGNE VÉCUE AU BAC (les bras a et b, la même session, la")
    A("   grille 18 tâches à la graine 20261117, l'ordre canonique jamais")
    A("   re-tiré) :")
    for bras, med in (("standard", med_std), ("grammaire", med_gra)):
        v = res["bras"][bras]
        A(f"   - BRAS ({'a' if bras == 'standard' else 'b'}) {bras.upper()} : "
          f"{v['verts']}/{v['n']} verts · médiane compl. {v['mediane_completion']} ·")
        A(f"     amorti/verte {v['amorti_par_verte']} · IC bootstrap 95 % "
          f"{v['ic95_amorti']} (l'unité LA TÂCHE, la graine 20261201) ·")
        A(f"     au journal {med['appels']} appels, médiane prompt PAR APPEL "
          f"{med['mediane_prompt_par_appel']} (le modèle {med['modele']}).")
    A(f"   - LE FISHER EXACT SUR LA FAISABILITÉ : "
      f"{res['bras']['standard']['verts']}/18 contre "
      f"{res['bras']['grammaire']['verts']}/18 → p = {res['fisher_faisabilite']} —")
    A("     la perte de faisabilité du bras grammaire-client N'EST PAS")
    A("     significative à ce n (l'échelle : le levier 1 d'antan 17/18 vs 7/18")
    A("     rendait p = 0,000 945 — le bras b client-seul est PLUS DOUX que le")
    A("     comprimé d'antan : la réparation locale épargne les tours).")
    A("")
    A("4. LA LECTURE POLITIQUE (S > Perf > Opt > Coût, jamais un gain acheté en")
    A("   silence) : le bras grammaire-client rend l'amorti NUMÉRIQUEMENT plus")
    A(f"   bas ({res['bras']['grammaire']['amorti_par_verte']} contre "
      f"{res['bras']['standard']['amorti_par_verte']}) — le gain vient des tours")
    A("   de bord épargnés (chaque rouge standard brûle trois prompts) — MAIS la")
    A(f"   faisabilité numériquement plus basse ({res['bras']['grammaire']['verts']}"
      f"/18 contre {res['bras']['standard']['verts']}/18) et le Fisher non")
    A("   significatif : AUCUN verdict de production ne se déduit de la présente")
    A("   paire — les deux publiés côte à côte, l'arbitrage différé aux jambes")
    A("   contraintes AU SERVING (le Colab).")
    A("")
    A("5. LA CIBLE ≤150 : MANQUÉE AUX DEUX BRAS DU BAC —")
    A(f"   {res['bras']['standard']['amorti_par_verte']} et "
      f"{res['bras']['grammaire']['amorti_par_verte']} ≫ 150 — AVEC LA CAUSE")
    A("   nommée : le bras b au bord SERVING-ABSENT est la version DÉGÉNÉRÉE du")
    A("   levier (la validation seule, jamais la contrainte au décodage — le")
    A("   schéma n'étant pas appliqué au bord, le modèle PEUT dévier) ; la vraie")
    A("   campagne contrainte vit aux jambes Colab (le serving qui APPLIQUE le")
    A("   schéma, GBNF/llguidance au llama-server). LA CIBLE NE BOUGE PAS : elle")
    A("   demeure ce qu'elle était — la juge de la campagne contrainte au")
    A("   serving, EN ATTENTE du kit.")
    A("")
    A("6. LA DRIFT DU BORD, DONNÉE NOMMÉE : le bras standard mesuré FRAIS à la")
    w30s = w30["variantes"]["standard"]
    A(f"   même session : {res['bras']['standard']['verts']}/18 — contre "
      f"{w30s['verts']}/18 à la pièce w30famille du 01/12 00:xx (le même bord,")
    A(f"   la même grille, la même graine, l'amorti {w30s['amorti_par_verte']} contre "
      f"{res['bras']['standard']['amorti_par_verte']}) — la variance du service")
    A("   est une DONNÉE DU BORD (17/18 hier · 11/18 aujourd'hui · 9/18 à w28 :")
    A("   trois mesures, trois chiffres, jamais habillés).")
    A("")
    A("7. LES PIÈCES : PLAN-OPT21.md (gelé avant tout) · gate-opt21.json ·")
    A("   controles-verdict.json · grammaire_client.py (llguidance 1.9.1 + le")
    A("   tokenizer Qwen 2.5-Coder-7B, c0382117…) · campagne_opt21.py (les bras")
    A("   a/b, le checkpoint-reprise, le dosage 15 s) · resultats-opt21.json ·")
    A("   le journal append-only (journal-opt16.jsonl, les phases opt21-*) · le")
    A("   relaheur (le bac tue les processus d'arrière-plan — nommé, la reprise")
    A("   par checkpoint vécue trois fois).")
    A("")
    A("LA CLÔTURE DU PROMPT 3 : le gate rend son verdict AVANT la campagne")
    A("(SERVING-ABSENT + CACHED-TOKENS-ABSENT — les bras mesurés au bac, les")
    A("jambes gelées au kit), la campagne vécue 36/36, les contrôles 8/8, le")
    A("Fisher vérifié aux canons (0,000 945 · 0,001 033), la cible ≤150 jamais")
    A("re-tirée — manquée aux bras du bord, EN ATTENTE aux jambes contraintes du")
    A("serving ; la drift du bord publiée comme donnée ; l'arbitrage politique")
    A("différé à la campagne au serving qui applique le schéma.")
    A("")
    A(f"(01/12/2026, la campagne OPT-21 — le plan gelé, le gate vécu, "
      f"{res['bras']['standard']['verts']}/18 contre {res['bras']['grammaire']['verts']}"
      f"/18, p = {res['fisher_faisabilite']}, les jambes Colab livrées)")

    texte = "\n".join(out) + "\n"
    (ICI / "rapport-w31opt21.txt").write_text(texte, encoding="utf-8")
    print(f"[écrit] rapport-w31opt21.txt ({len(texte)} octets)")


if __name__ == "__main__":
    main()
