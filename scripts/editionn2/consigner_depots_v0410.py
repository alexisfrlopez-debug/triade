#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA LIGNE v0.41.0 À DEPOTS.jsonl — née à la réservation du DOI (le geste
de la commande du maître « go édition suivante CH-03 » ; le brouillon
25045491 né du record v0.40.1, la réserve pids/doi) : le registre, le
record et le concept s'accordent à la naissance — la loi des mintings
d'antan. Idempotent : la ligne n'est portée qu'une fois."""
import json
import pathlib

R = pathlib.Path(__file__).resolve().parents[2]
DEPOTS = R / "DEPOTS.jsonl"

LIGNE = {
    "version": "v0.41.0",
    "doi_version": "10.5281/zenodo.25045491",
    "date": "2026-12-10",
    "statut": "publie",
    "note": ("l'édition N=2 (la commande du maître « go édition suivante CH-03 » — la matière "
             "proposée à l'évaluation externe, exécutée) : LA DÉCLARATION N=2 ET LE κ AUX "
             "REGISTRES [le réplicateur Gemini 4 Hydrogen, famille AUTRE que GLM — éligible N=2 "
             "au plan pré-enregistré : κ = +0,7971 à n = 52 (po = 0,846 · pe = 0,242 — 44 "
             "accords · 8 désaccords) — LA RÈGLE PRÉ-ENREGISTRÉE κ ≥ 0,61 sur n ≥ 50 REMPLIE, "
             "l'acceptation D189 REMPLIE (Landis-Koch « substantiel ») ; le premier réplicateur "
             "GLM (κ = +0,3144 à n = 35) L'HISTOIRE DATÉE] ; LES DEUX RÉSIDUS DE LA PORTE DES "
             "VALEURS corrigés [LA NOTE DE PASSAGE DES COMPTES imprimée (le rapport v0.40.0 "
             "publia 538 à la méthode d'antan, le rapport v0.40.1 recompta le corpus à 639 à la "
             "méthode neuve — la divergence EXPLIQUÉE) ; LE REFUS VALEUR-FABRIQUÉE IMPLÉMENTÉ "
             "au __main__ (toute valeur nouvelle non authentifiée → REFUS, exit 2), 15.848 "
             "annoté (un compte de lignes, JAMAIS une valeur mesurée), les DEUX contrôles "
             "négatifs PROUVANT le refus] ; LE RESOURCE_TYPE HONNÊTE posé aux deux portes "
             "(publication-other, le type de la participation v1.4.0 — la licence BUSL-1.1 et "
             "la langue demeurent les choix du maître) ; LA PORTE DES VALEURS 655→661 — ZÉRO "
             "PERDUE, ZÉRO FABRIQUÉE (6 nouvelles toutes authentifiées) ; les contrôles "
             "négatifs 44/44 (les 42 linter + les 2 de la porte des valeurs) ; la spécification "
             "AVANCÉE à v0.15.22 (l'annexe B étendue à D288 — les décisions D284–D288 de la "
             "reprise multi-sessions) et le Livre à v1.21 ; LA MATIÈRE DES TRAVAUX DEPUIS "
             "v0.40.1 portée au complet (le système multi-sessions, CH-12 P6 la conformance "
             "générative, les kits exe GUI et la cure terrain v101) ; l'ancre RFC 3161 "
             "re-posée à Sectigo (freetsa injoignable au geste — l'écart nommé au reçu, la "
             "vérification hors ligne OK) ; le DOI RÉSERVÉ À LA COMMANDE du maître (le "
             "brouillon 25045491 né du record v0.40.1, la réserve pids/doi — le DOI naît du "
             "geste, jamais inventé avant) ; concept 10.5281/zenodo.24367343"),
}


def main():
    lignes = [l for l in DEPOTS.read_text(encoding="utf-8").splitlines() if l.strip()]
    tete = json.loads(lignes[0]) if lignes else {}
    if tete.get("version") == "v0.41.0":
        print("[idempotent] la tête du DEPOTS.jsonl est déjà v0.41.0 — rien à porter")
        return 0
    if tete.get("version") != "v0.40.1":
        raise SystemExit(f"ROUGE : la tête du registre n'est pas v0.40.1 ({tete.get('version')}) "
                         "— l'ordre des mintings se suit")
    DEPOTS.write_text("\n".join([json.dumps(LIGNE, ensure_ascii=False)] + lignes) + "\n",
                      encoding="utf-8")
    relues = [l for l in DEPOTS.read_text(encoding="utf-8").splitlines() if l.strip()]
    print(f"[registre] la ligne v0.41.0 portée en tête — {len(relues)} lignes, "
          f"la tête relue : {json.loads(relues[0])['version']} · {json.loads(relues[0])['doi_version']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
