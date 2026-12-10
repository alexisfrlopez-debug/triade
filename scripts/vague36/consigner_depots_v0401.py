#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""LA LIGNE v0.40.1 À DEPOTS.jsonl — née à la réservation du DOI (le geste
de la commande du maître « occupe toi du minting » ; le brouillon 25039970
né du record v0.40.0, la réserve pids/doi) : le registre, le record et le
concept s'accordent à la naissance — la loi des mintings d'antan.
Idempotent : la ligne n'est portée qu'une fois."""
import json
import pathlib

R = pathlib.Path(__file__).resolve().parents[2]
DEPOTS = R / "DEPOTS.jsonl"

LIGNE = {
    "version": "v0.40.1",
    "doi_version": "10.5281/zenodo.25039970",
    "date": "2026-12-10",
    "statut": "publie",
    "note": ("l'édition corrective de la vague 36 (l'évaluation indépendante du maître reçue — "
             "les SIX résidus éditoriaux corrigés [le changelog gelé à l'ordre sémantique v0.39.0 "
             "PRÉCÈDE v0.40.0 à date égale ; la note v0.31.0 replacée à son rang ; le §7.10 de la "
             "spécification v0.15.21 DÉRIVÉ du registre ; la ligne CIB-AES-512 PORTANT la mesure "
             "métal 4,92× (495,7/100,7) / 4,90× (490,8/100,2) à la tête recomposée ; la forensique "
             "D278 recomposée (14 800 064 ÷ 2²⁰ = 14,11 · ÷ 1 024 000 = 14,45 — « 14,3 » ne "
             "recompose) ; le quotient des régimes 13,63 aux opérandes non arrondis (1 056,04 ÷ "
             "77,49)], AUCUNE valeur mesurée touchée, AUCUNE cible re-tirée) ; la classe C43 "
             "CLAIM-SECURITY de la vague 37 au linter à QUARANTE-TROIS classes (42/42 mutations "
             "refusées nommées — les 35 d'antan + les 4 de la vague 36 + les 3 de la vague 37) ; "
             "LA PORTE DES VALEURS 639→657 — ZÉRO PERDUE, ZÉRO FABRIQUÉE (18 nouvelles toutes "
             "authentifiées) ; l'ancre RFC 3161 re-posée à Sectigo (freetsa injoignable au geste — "
             "l'écart nommé au reçu, la vérification hors ligne OK) ; le DOI RÉSERVÉ À LA COMMANDE "
             "du maître « occupe toi du minting » (le brouillon 25039970 né du record v0.40.0, la "
             "réserve pids/doi — le DOI naît du geste, jamais inventé avant) ; concept "
             "10.5281/zenodo.24367343"),
}


def main():
    lignes = [l for l in DEPOTS.read_text(encoding="utf-8").splitlines() if l.strip()]
    tete = json.loads(lignes[0]) if lignes else {}
    if tete.get("version") == "v0.40.1":
        print("[idempotent] la tête du DEPOTS.jsonl est déjà v0.40.1 — rien à porter")
        return 0
    if tete.get("version") != "v0.40.0":
        raise SystemExit(f"ROUGE : la tête du registre n'est pas v0.40.0 ({tete.get('version')}) "
                         "— l'ordre des mintings se suit")
    DEPOTS.write_text("\n".join([json.dumps(LIGNE, ensure_ascii=False)] + lignes) + "\n",
                      encoding="utf-8")
    relues = [l for l in DEPOTS.read_text(encoding="utf-8").splitlines() if l.strip()]
    print(f"[registre] la ligne v0.40.1 portée en tête — {len(relues)} lignes, "
          f"la tête relue : {json.loads(relues[0])['version']} · {json.loads(relues[0])['doi_version']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
