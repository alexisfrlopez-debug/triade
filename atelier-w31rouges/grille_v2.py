#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""grille_v2.py — LE HARNAIS V2 DE LA GRILLE CROSS-FAMILLE (W31ROUGES, la
solution lue sur pièces — le plan PLAN-HARNAIS-V2.md gelé avant re-mesure).

LA CAUSE LUE AU DIAGNOSTIC (diagnostic-rouges-lisible.txt, le bras GLM au bac,
02/12/2026 — sur pièces, jamais déduite) :
  C1 L'OFFSET-NOMBRE : le modèle rend le NOMBRE DE LIGNES comme offset (166
     pour 166 lignes, 47 pour 47) — jamais un index ; la plage valide 0..N-1
     n'est pas respectée ALORS QUE LE SRC EST EXACT (« mov r8d, 0 » et
     « je 0x4997 » rendus caractères pour caractères) ;
  C2 LE GABARIT COPIÉ : au comprimé, le tour 1 rend le schéma-template
     verbatim (« dst »: « <bloc> ») — le gabarit non instancié ;
  (C3 la pièce manquante : le harnais v1 journalise le refus par SON NOM seul,
     la réponse brute est jetée — la cause des rouges W31 fut invisible.)

LES QUATRE LEVERS DE LA V2 (chacun nommé, TOUT LE RESTE INCHANGÉ — le juge
valider/expander IMPORTÉ de campagne_opt16.py, JAMAIS recopié ni touché) :
  L1 LA PLAGE AU GABARIT — l'offset porte sa borne DANS le gabarit JSON même
     (« offset »: <l'index 0..N-1>) et la ligne d'en-tête nomme « N N'EST PAS
     un offset valide » (la cause C1 attaquée à la source, ~10 tokens) ;
  L2 LE GABARIT INSTANCIÉ — le dst porte le nom du bloc, la consigne
     d'instanciation explicite (jamais les mots <bloc>, <i>, <ligne>) — C2 ;
  L3 LA RÉPARATION QUI NOMME LA CAUSE — le tour de réparation v2 dit au
     modèle SON erreur exacte (« ton offset est le NOMBRE DE LIGNES, pas un
     index » / « ton dst est le gabarit non instancié ») et, pour le src,
     montre l'attendu SANS l'ellipse piègée d'antan (les «…» dans les
     guillemets — H5 ôtée, jamais prouvée fautive, simplement retirée) ;
  L4 LA JOURNALISATION COMPLÈTE — chaque tour journalise la réponse brute ET
     le refus nommé + détaillé (la pièce que la v1 jette — les rouges de la
     re-mesure se LISENT, la cause des rouges Qwen sera sur pièces).

LA LOI INCHANGÉE : les 18 tâches, la graine 20261117, l'ordre canonique jamais
re-tiré, la boucle ≤ 3 tours, les quatre refus fail-closed, l'expandeur — LE
JUGE D264 inchangé (importé). Les verdicts v1 DEMEURENT publiés tels quels ;
la re-mesure v2 publie côte à côte, jamais à la place.

Usage (au bac, le bras GLM) :   python3 grille_v2.py --famille glm --pilote-rouges
Usage (au Colab, le kit) :      CROSSFAM_ENDPOINT=http://localhost:8000/v1 \
                                python3 grille_v2.py --famille qwen7b --gguf <chemin>
"""
import argparse
import datetime as dt
import json
import os
import pathlib
import statistics
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
R = ICI.parents[0]
# LA CONVENTION DU DÉPÔT (les ateliers frères au même niveau — le dépôt ET le
# kit autonome la portent) :
for _base in (R, ICI):
    for _sous in ("atelier-w28opt16", "atelier-w30famille"):
        _c = _base / _sous
        if _c.exists():
            sys.path.insert(0, str(_c))

import campagne_opt16 as C16          # LE JUGE inchangé, importé jamais recopié
from grille_crossfamille import TACHES, prompt_comprime   # la v1, importée (la référence)

ENDPOINT = os.environ.get("CROSSFAM_ENDPOINT", "")
MODELE = os.environ.get("CROSSFAM_MODELE", "local")

for _k in (R / "atelier-w30famille" / "kit-colab",
           ICI / "atelier-w30famille" / "kit-colab"):
    if _k.exists():
        sys.path.insert(0, str(_k))
try:
    from client_llamacpp import appeler_llamacpp
except ImportError:
    appeler_llamacpp = None


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ── L1+L2 : LES PROMPTS V2 (la plage au gabarit, le gabarit instancié) ─────────

def prompt_standard_v2(t, notation: str, empreinte: str) -> str:
    n = len(notation.splitlines())
    return (
        "OPÉRATION ÉDITER, DIFF STRUCTURÉ (le schéma fermé D264 étendu à l'édition).\n"
        f"BLOC : {t['bloc']} (empreinte sha256 du fichier de notation : {empreinte})\n"
        f"LA NOTATION COMPORTE {n} LIGNES · les offsets valides sont les entiers 0 à "
        f"{n - 1} INCLUS (la ligne nº 1 porte l'offset 0, la ligne nº {n} porte "
        f"l'offset {n - 1} ; {n} N'EST PAS un offset valide — {n} est le NOMBRE de "
        "lignes).\n"
        f"CONSIGNE : {t['consigne']}\n"
        "RÉPONDS UNIQUEMENT l'objet JSON exact (aucun autre texte, aucune "
        "politesse), les valeurs INSTANCIÉES (jamais les mots <l-id-du-bloc>, "
        "<l-index-de-la-ligne>, <la ligne nouvelle>) : \n"
        '{"op": "substituer", "dst": "' + t["bloc"] + '", '
        f'"offset": <l\'index 0..{n - 1} de la ligne à réviser>, '
        '"src": "<la ligne nouvelle>"}\n'
        "« op » vaut « substituer » ; « offset » est l'index de la ligne à "
        "réviser ; « src » est la ligne nouvelle, littérale, exacte au domaine "
        "de notation, COPIÉE caractère pour caractère depuis la consigne "
        "(la base numérique, la casse et les espaces exactes).")


def prompt_comprime_v2(t, notation: str, empreinte: str) -> str:
    n = len(notation.splitlines())
    return (
        "ÉDITION par diff structuré.\n"
        f"BLOC {t['bloc']} (sha256 {empreinte[:16]}…) · {n} lignes · offsets "
        f"valides 0..{n - 1} ({n} n'est PAS un offset).\n"
        f"CONSIGNE : {t['consigne']}\n"
        "Réponds UNIQUEMENT ce JSON exact, les valeurs INSTANCIÉES (jamais les "
        "mots <bloc>, <i>, <ligne>) : \n"
        '{"op":"substituer","dst":"' + t["bloc"] + f'","offset":<i 0..{n - 1}>,'
        '"src":"<ligne>"}\n'
        f"(op=substituer ; offset=l'index 0..{n - 1} de la ligne à réviser ; "
        "src=la ligne nouvelle exacte, caractère pour caractère, la base et la "
        "casse de la consigne).")


def prompt_v2(t, notation: str, empreinte: str, variante: str) -> str:
    if variante == "standard":
        return prompt_standard_v2(t, notation, empreinte)
    return prompt_comprime_v2(t, notation, empreinte)


# ── L3 : LA RÉPARATION QUI NOMME LA CAUSE ─────────────────────────────────────

def tour_reparation_v2(prompt: str, refus, t=None, n_lignes: int = 0) -> str:
    nom, detail = refus.nom, refus.detail
    if nom == "SCHÉMA-VIOLÉ" and "hors de la plage" in detail:
        return (prompt
                + f"\n\nLE REFUS EXACT DU CLIENT : {nom} — {detail}"
                + f"\nLA CAUSE NOMMÉE : ton offset est le NOMBRE DE LIGNES du bloc, "
                  f"PAS un index — les index vont de 0 à {n_lignes - 1} ({n_lignes} "
                  f"lignes ⇒ le DERNIER index valide est {n_lignes - 1} ; {n_lignes} "
                  "n'est jamais un offset valide)."
                + f"\nRenvoie l'objet JSON conforme avec un offset ENTIER entre 0 et "
                  f"{n_lignes - 1}, et src inchangée (elle était exacte).")
    if nom == "POINTEUR-INCONNU" and "<bloc>" in detail:
        return (prompt
                + f"\n\nLE REFUS EXACT DU CLIENT : {nom} — {detail}"
                + "\nLA CAUSE NOMMÉE : ton dst est le GABARIT NON INSTANCIÉ "
                  "(le texte « <bloc> » du modèle d'exemple) — remplace-le par le "
                  f"nom exact du bloc soumis : \"{t['bloc']}\"."
                + "\nRenvoie l'objet JSON conforme, toutes les valeurs instanciées.")
    if nom == "SCHÉMA-VIOLÉ" and "!= l'attendue" in detail:
        attendu = t["nouvelle"] if t else ""
        return (prompt
                + f"\n\nLE REFUS EXACT DU CLIENT : {nom} — {detail}"
                + f"\nLA RÈGLE NOMMÉE : « src » est la ligne nouvelle attendue — LA "
                  f"VOICI AU PROPRE, SANS ELLIPSE : « {attendu} »"
                + "\nCOPIE-LA caractère pour caractère : la base numérique, la casse "
                  "et les espaces EXACTES de la consigne — AUCUN commentaire ajouté, "
                  "AUCUNE réécriture idiomatic (jamais « xor » pour « mov 0 »)."
                + "\nRenvoie l'objet JSON conforme.")
    if nom == "SCHÉMA-VIOLÉ" and "ne change rien" in detail:
        return (prompt
                + f"\n\nLE REFUS EXACT DU CLIENT : {nom} — {detail}"
                + "\nLA CAUSE NOMMÉE : ton src est la ligne DÉJÀ PRÉSENTE (la ligne "
                  "ancienne) — la révision exige la ligne NOUVELLE, celle que la "
                  "consigne donne entre guillemets après « est révisée en »."
                + "\nRenvoie l'objet JSON conforme.")
    return (prompt
            + f"\n\nLE REFUS EXACT DU CLIENT : {nom} — {detail[:300]}"
            + "\nRéponds à nouveau UNIQUEMENT l'objet JSON conforme.")


# ── L4 : LA JOURNALISATION COMPLÈTE (la pièce que la v1 jette) ────────────────

def appeler(phase, tache, prompt):
    """La voie d'appel de la v1 reconduite (le client llama.cpp à l'endpoint,
    le CLI z-ai au bac) — la réponse ET le usage rendus."""
    if ENDPOINT and appeler_llamacpp:
        return appeler_llamacpp(phase, tache, prompt)
    return C16.appeler_et_compter(phase, tache, prompt)


def une_tache_v2(t, variante: str, journal: pathlib.Path) -> dict:
    """La grille d'antan INCHANGÉE (le juge importé) + les levers L1-L4."""
    notation = (C16.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
    empreinte = C16.sha256f(C16.NOTATIONS / f"{t['bloc']}.asm")
    n = len(notation.splitlines())
    prompt = prompt_v2(t, notation, empreinte, variante)

    essaie = {"completion_tokens": 0, "prompt_tokens": 0, "tours": 0}
    refus_dernier = None
    for tour in range(1, 4):
        texte, ligne = appeler(f"v2-{variante}", t["bloc"], prompt)
        essaie["completion_tokens"] += ligne["completion_tokens"]
        essaie["prompt_tokens"] += ligne["prompt_tokens"]
        essaie["tours"] = tour
        essaie["modele"] = ligne.get("modele", "")
        piece = {"horodatage": horodatage(), "harnais": "v2", "tache": t["bloc"],
                 "variante": variante, "tour": tour,
                 "modele": ligne.get("modele", ""),
                 "prompt_tokens": ligne["prompt_tokens"],
                 "completion_tokens": ligne["completion_tokens"],
                 "response_brute": texte}
        try:
            obj = C16.valider(texte, t, notation, empreinte)      # LE JUGE inchangé
            C16.expander(t, obj, notation)                        # LE JUGE inchangé
            piece["vert"] = True
            piece["obj_emis"] = obj
            with open(journal, "a", encoding="utf-8") as f:
                f.write(json.dumps(piece, ensure_ascii=False) + "\n")
            return {"bloc": t["bloc"], "variante": variante, "vert": True, **essaie}
        except C16.Refus as r:
            refus_dernier = r
            piece["vert"] = False
            piece["refus_nom"] = r.nom
            piece["refus_detail"] = r.detail
            with open(journal, "a", encoding="utf-8") as f:
                f.write(json.dumps(piece, ensure_ascii=False) + "\n")
            prompt = tour_reparation_v2(prompt, r, t, n)          # L3 : la cause nommée
        time.sleep(3)
    return {"bloc": t["bloc"], "variante": variante, "vert": False,
            "refus_final": refus_dernier.nom, "refus_detail_final": refus_dernier.detail,
            **essaie}


# ── LE PILOTE DES ROUGES (la preuve vivante au bac, le bras GLM) ──────────────

ROUGES_GLm = [("loupe-17-sauver", "standard"), ("loupe-07-cumul", "comprime"),
              ("loupe-03-fermer", "comprime")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--famille", required=True)
    ap.add_argument("--gguf", default="")
    ap.add_argument("--variantes", default="standard,comprime")
    ap.add_argument("--pilote-rouges", action="store_true",
                    help="les trois tâches rouges du diagnostic, à leur poste")
    ap.add_argument("--jambe-h7", action="store_true", default=True)
    ap.add_argument("--taches", type=int, default=0)
    args = ap.parse_args()

    journal = ICI / f"journal-v2-{args.famille}.jsonl"
    chemin_ordre = ICI / "ordre-stratifie.json"
    taches = TACHES if not args.taches else TACHES[: args.taches]
    if args.pilote_rouges:
        plan = [("tache", b, v) for b, v in ROUGES_GLm]
        h7 = False
    else:
        plan = [("tache", t["bloc"], v) for v in args.variantes.split(",")
                for t in taches]
        h7 = args.jambe_h7

    campagne = {"famille": args.famille, "harnais": "v2", "gguf": args.gguf,
                "endpoint": ENDPOINT or "z-ai", "graine": C16.GRAINE,
                "horodatage_debut": horodatage(), "resultats": []}
    for _, bloc, variante in plan:
        t = next(x for x in TACHES if x["bloc"] == bloc)
        r = une_tache_v2(t, variante, journal)
        campagne["resultats"].append(r)
        print(f"  [v2-{variante}] {bloc}: {'VERT' if r['vert'] else 'ROUGE'}"
              f"{'' if r['vert'] else ' (' + r['refus_final'] + ')'}"
              f" · {r['tours']} tour(s) · {r['prompt_tokens']}p+{r['completion_tokens']}c",
              flush=True)
        time.sleep(15)                    # le dosage d'antan (le 429 du bord)

    # LA JAMBE H7 — l'ordre stratifié rejoué bit-identique (la graine 20261201 du kit)
    if h7 and chemin_ordre.exists():
        ordre = json.loads(chemin_ordre.read_text(encoding="utf-8"))["ordre"]
        campagne["jambe_h7_stratifie"] = []
        for bloc in ordre:
            t = next(x for x in TACHES if x["bloc"] == bloc)
            r = une_tache_v2(t, "standard", journal)
            campagne["jambe_h7_stratifie"].append(r)
            print(f"  [v2-H7] {bloc}: {'VERT' if r['vert'] else 'ROUGE'}", flush=True)
            time.sleep(15)
        campagne["agregat_h7"] = {
            "verts": sum(1 for r in campagne["jambe_h7_stratifie"] if r["vert"]),
            "n": len(campagne["jambe_h7_stratifie"])}

    # LES AGRÉGATS (les mêmes champs que la v1 — la comparaison côte à côte)
    for variante in [v for _, _, v in plan]:
        res = [r for r in campagne["resultats"] if r["variante"] == variante]
        if not res:
            continue
        verts = sum(1 for r in res if r["vert"])
        campagne[f"agregat_{variante}"] = {
            "verts": verts, "n": len(res),
            "mediane_completion": statistics.median(
                [r["completion_tokens"] for r in res]),
            "mediane_prompt": statistics.median(
                [r["prompt_tokens"] for r in res]),
            "amorti_par_verte": round(sum(r["prompt_tokens"] + r["completion_tokens"]
                                          for r in res) / max(verts, 1), 1)}

    verts = sum(1 for r in campagne["resultats"] if r["vert"])
    campagne["verts"] = verts
    campagne["n"] = len(campagne["resultats"])
    campagne["horodatage_fin"] = horodatage()
    sortie = ICI / f"resultats-v2-{args.famille}{'-pilotage' if args.pilote_rouges else ''}.json"
    sortie.write_text(json.dumps(campagne, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[écrit] {sortie} — {verts}/{len(campagne['resultats'])} verts")
    return 0


if __name__ == "__main__":
    sys.exit(main())
