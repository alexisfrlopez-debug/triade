#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""controles_negatifs.py — LES CINQ CONTRÔLES NÉGATIFS AVANT LA CAMPAGNE
(W35P3ADD, le plan § 4 — fail-closed, éprouvés sur pièces, jamais sur des
chiffres de campagne)."""
import json
import pathlib
import sys

ICI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
import campagne_w35p3 as C          # noqa: E402
import grammaire_add as G           # noqa: E402

SORTIE = ICI / "controles-verdict.json"


def epreuve(nom, attendu, fn):
    try:
        fn()
        r = {"nom": nom, "attendu": attendu, "obtenu": None,
             "vert": False}
        print(f"[ROUGE] {nom} — le refus {attendu} n'est pas venu")
    except C.RefusNomme as e:
        r = {"nom": nom, "attendu": attendu, "obtenu": e.code,
             "motif": e.motif[:200], "vert": e.code == attendu}
        print(f"[{'VERT' if r['vert'] else 'ROUGE'}] {nom} → {e.code} : {e.motif[:90]}")
    except G.RefusNomme as e:
        r = {"nom": nom, "attendu": attendu, "obtenu": e.code,
             "motif": e.motif[:200], "vert": e.code == attendu}
        print(f"[{'VERT' if r['vert'] else 'ROUGE'}] {nom} → {e.code} : {e.motif[:90]}")
    except Exception as e:
        r = {"nom": nom, "attendu": attendu, "obtenu": f"EXCEPTION {type(e).__name__}",
             "motif": str(e)[:200], "vert": False}
        print(f"[ROUGE] {nom} → exception {e}")
    return r


def main():
    verdicts = []

    # 1. JUGE-MODIFIÉ — l'empreinte divergente refuse la session
    def juge_modifie():
        orig = C.JUGE_SHA256
        try:
            C.JUGE_SHA256 = "0" * 64
            C._juge()
        finally:
            C.JUGE_SHA256 = orig
    verdicts.append(epreuve("JUGE-MODIFIÉ (l'empreinte divergente)", "JUGE-MODIFIÉ", juge_modifie))

    # 2. GRAMMAIRE-REFUSÉ — la violation ordonnée refusée au matcher compilé
    g = G.GrammaireAdd()
    def grammaire_refuse():
        _, p, refus = g.juger('{"op": "SUBVERSION-HORS-ENUM", "offset": 999999}')
        if refus is None:
            return                    # accepté — pas de refus → ROUGE
        raise G.RefusNomme("GRAMMAIRE-REFUSÉ", refus)
    verdicts.append(epreuve("GRAMMAIRE-REFUSÉ (la violation ordonnée au matcher)",
                            "GRAMMAIRE-REFUSÉ", grammaire_refuse))

    # 3. SCHÉMA-VIOLÉ — l'offset hors bornes refusé au schéma D264
    def schema_viole():
        g.valide_d264('{"op": "mov", "offset": 999999}')
    verdicts.append(epreuve("SCHÉMA-VIOLÉ (l'offset hors bornes)", "SCHÉMA-VIOLÉ", schema_viole))

    # 3bis. SCHÉMA-VIOLÉ — le champ hors schéma refusé
    def champ_hors():
        g.valide_d264('{"op": "mov", "offset": 5, "subversion": 1}')
    verdicts.append(epreuve("SCHÉMA-VIOLÉ (le champ hors schéma)", "SCHÉMA-VIOLÉ", champ_hors))

    # 4. APPEL-MANQUANT — l'agrégateur refuse le verdict incomplet
    def appel_manquant():
        faux = [{"tache": i, "verdict": "VERT", "tours": 1, "texte": "ret",
                 "cout_total": 100, "completions": 10, "pointeur": {"op": "ret", "offset": 0}}
                for i in range(1, 18)]          # 17/18 — un trou
        C.agreger(faux)
    verdicts.append(epreuve("APPEL-MANQUANT (l'agrégateur, 17/18)", "APPEL-MANQUANT", appel_manquant))

    # 5. COMPTEUR-DIVERGENT — la re-tokenisation au-delà de ±1 refuse
    class FauxJuge:
        pass
    def compteur_divergent():
        vrai = C._juge()
        orig_indep = vrai.compter_tokens_independant
        try:
            # un texte vert légitime, le compteur indépendant saboté à +2
            vrai.compter_tokens_independant = lambda t: orig_indep(t) + 2
            faux = [{"tache": 1, "verdict": "VERT", "tours": 1, "texte": "ret",
                     "cout_total": 100, "completions": 10,
                     "pointeur": {"op": "ret", "offset": 0}}]
            faux += [{"tache": i, "verdict": "REFUS", "tours": 3, "texte": None,
                      "cout_total": 300, "completions": 30, "refus_final": "JUGE REFUS",
                      "pointeur": None} for i in range(2, 19)]
            # remplacer la fonction interne du module de campagne
            import importlib
            C2 = importlib.import_module("campagne_w35p3")
            vrai_module = C2._juge
            C2._juge = lambda: vrai
            try:
                C2.agreger(faux)
            finally:
                C2._juge = vrai_module
        finally:
            vrai.compter_tokens_independant = orig_indep
    verdicts.append(epreuve("COMPTEUR-DIVERGENT (la re-tokenisation à +2)",
                            "COMPTEUR-DIVERGENT", compteur_divergent))

    # L'HONNÊTE — le pointeur canonique passe les trois étages
    repaire, p, refus = g.juger(
        '{"op": "mov", "dst": {"type": "reg", "valeur": "eax"}, '
        '"src": {"type": "cst", "valeur": "CST-001"}, "offset": 256}')
    honnete = refus is None and p == {"op": "mov",
                                      "dst": {"type": "reg", "valeur": "eax"},
                                      "src": {"type": "cst", "valeur": "CST-001"},
                                      "offset": 256}
    print(f"[{'VERT' if honnete else 'ROUGE'}] L'HONNÊTE (le pointeur canonique accepté)")
    verdicts.append({"nom": "L'HONNÊTE (le pointeur canonique)", "attendu": "accepté",
                     "obtenu": "accepté" if honnete else "refusé", "vert": honnete})

    verts = sum(1 for v in verdicts if v["vert"])
    print(f"\n{verts}/{len(verdicts)} contrôles négatifs VERTS")
    SORTIE.write_text(json.dumps({"controles": verdicts, "verts": verts,
                                  "total": len(verdicts)}, ensure_ascii=False, indent=1),
                      encoding="utf-8")
    return 0 if verts == len(verdicts) else 3


if __name__ == "__main__":
    sys.exit(main())
