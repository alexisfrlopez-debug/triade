#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""jambe_e.py — LA JAMBE e DU PROMPT D (W32COUT, la vague 32 — le coût token
NOMINAL ≤ 150 aux leviers combinés) : GRAMMAIRE CLIENT COMPILÉE + CACHE DE
CONTEXTE PERSISTANT + JSON_SCHEMA AU BORD, la grille OPT-16 étendue (18
tâches, la graine 20261117, l'ordre canonique JAMAIS re-tiré), la boucle
≤ 3 tours.

LA CIBLE PRÉ-ENREGISTRÉE (le plan gelé PLAN-W32COUT.md, sha256 2bb089be…) :
  l'amorti NOMINAL ≤ 150 tokens par changement validé ET la faisabilité
  ≥ 15/18 — la convention cached_tokens PUBLIÉE (nominal et effectif côte à
  côte, JAMAIS une seule lecture). CIB-EDIT-AMORTI n'est PAS re-tirée (tenue
  à l'effectif ≤ 79,4 · manquée au nominal ≥ 452 — les deux lignes du
  registre demeurent) ; la présente est la campagne du NOMINAL.

LES TROIS LEVIERS (chacun journalisé, la décomposition lisible au journal) :
  (1) LE PRÉFIXE PERSISTANT — le prompt RESTRUCTURÉ : un message SYSTÈME
      STABLE (le protocole + le schéma fermé + les règles, IDENTIQUE aux 18
      tâches) + un message user COURT (bloc, empreinte, consigne) ; le
      préfixe sert À CHAQUE appel (le --cache-reuse du bord, cached_tokens
      lu du usage natif) — le cache VIT À TRAVERS les tâches, pas seulement
      aux tours (la différence nommée de la jambe c d'antan) ;
  (2) LE MASQUE CLIENT — la grammaire compilée côté client (llguidance 1.9.1,
      la voie W29DECCO/W31OPT21 reconduite) : chaque complétion VALIDÉE au
      matcher compilé, la réparation LOCALE (clôtures ```json, blancs — la
      classe HORS-FORMAT) JAMAIS un tour du bord ; GRAMMAIRE-REFUSÉ = le
      refus nommé, le tour consommé ;
  (3) JSON_SCHEMA AU BORD — response_format à chaque appel (le gate
      schema_ok lu SUR PIÈCE avant la jambe, fail-closed).

Usage (au Colab, le serving au --cache-reuse — le notebook de la campagne) :
  CROSSFAM_ENDPOINT=http://localhost:8000/v1 \
  CROSSFAM_MODELE=<famille> \
  GRAMMAIRE_TOK=/content/tokenizer.json \
  python3 jambe_e.py --famille <famille> --gguf <chemin>

(W32CORRECTIONS-T5, la faute n°10 — LA DÉCONNEXION DU BORD : le run vécu
du 03/12 tint 2 h puis perdit TOUT à la coupure de l'environnement — la
pièce n'était écrite qu'à la fin. LE CORRECTIF : LE CHECKPOINT — chaque
loupe jugée SAUVEGARDÉE au checkpoint-jambe-e-<famille>.json ; au
relancement après coupure, la jambe REPREND là où elle était (les loupes
déjà jugées JAMAIS re-courues, temperature 0 — le run déterministe) ; la
pièce finale écrite à la fin comme avant, le checkpoint ôté alors ; ET
tous les prints au FLUSH — la campagne ne demeure plus MUETTE.)

(W32CORRECTIONS-T6 — les fautes vécues aux runs du maître du 02/12 au
soir : la faute n°14, LA SONDE FAUSSEMENT ROUGE — UNE exception passagère
à la seconde sonde livrait le gate CACHE-PERSISTANT-ABSENT aux témoins
[0, 0] alors que le témoin UN portait cached 205 (le run qwen7b : le
cache VIVAIT, le gate mentait) — la paire RETENTIE (3 essais), les VRAIS
témoins rapportés ; la faute n°15, L'APPEL SANS DÉFENSE — une panne HTTP
passagère TUAIT la jambe sans trace au journal — l'appel aux TROIS essais
au backoff borné, l'échec JOURNALISÉ, la loupe ROUGE APPEL-ÉCHOUÉ et le
run CONTINUE.)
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
for _base in (R, ICI):
    for _sous in ("atelier-w28opt16", "atelier-w30famille"):
        _c = _base / _sous
        if _c.exists() and str(_c) not in sys.path:
            sys.path.insert(0, str(_c))

from grille_crossfamille import TACHES          # la grille canonique, importée
import campagne_opt16 as C16                    # le harnais d'antan, importé
from grammaire_client import GrammaireClient    # le masque client (le kit)

ENDPOINT = os.environ.get("CROSSFAM_ENDPOINT", "http://localhost:8000/v1")
MODELE = os.environ.get("CROSSFAM_MODELE", "local")
JOURNAL = pathlib.Path("journal-jambe-e.jsonl")
GRAINE_BOOT = 20261201

SCHEMA_D264 = {
    "type": "object",
    "properties": {
        "op": {"type": "string", "enum": ["substituer"]},
        "dst": {"type": "string"},
        "offset": {"type": "integer"},
        "src": {"type": "string"},
    },
    "required": ["op", "dst", "offset", "src"],
    "additionalProperties": False,
}

# (1) LE PRÉFIXE PERSISTANT — le message système STABLE aux 18 tâches
SYSTEME_PERSISTANT = (
    "OPÉRATION ÉDITER, DIFF STRUCTURÉ (le schéma fermé D264 étendu à l'édition).\n"
    "Tu es l'éditeur de notation d'assemblage du protocole TRIADE. Pour chaque "
    "tâche tu reçois : le bloc (son nom et l'empreinte sha256 du fichier de "
    "notation), le nombre de lignes de la notation (les indices commencent à "
    "0), et la consigne.\n"
    "RÉPONDS UNIQUEMENT l'objet JSON exact (aucun autre texte, aucune "
    "politesse) : \n"
    '{"op": "substituer", "dst": "<bloc>", "offset": <index>, "src": "<ligne>"}\n'
    "« op » vaut « substituer » ; « offset » est l'index de la ligne à réviser ; "
    "« src » est la ligne nouvelle, littérale, exacte au domaine de notation.")


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def appel_e(tache, tour, systeme, user, contrainte=True, essais=3):
    """L'appel au serving — le préfixe persistant (le système STABLE), le
    json_schema au bord, le `usage` natif journalisé ; LES ESSAIS BORNÉS
    (la faute n°15 d'antan : la panne passagère tuait la jambe sans trace) :
    l'échec aux trois essais JOURNALISÉ puis le couple (None, None) rendu —
    la loupe sera ROUGE APPEL-ÉCHOUÉ, le run CONTINUE."""
    import urllib.request
    corps = {"model": MODELE,
             "messages": [{"role": "system", "content": systeme},
                          {"role": "user", "content": user}],
             "temperature": 0, "max_tokens": 512}
    if contrainte:
        corps["response_format"] = {"type": "json_schema", "json_schema": {
            "name": "diff", "schema": SCHEMA_D264}}
    octets = json.dumps(corps).encode()
    derniere = None
    for i in range(essais):
        try:
            req = urllib.request.Request(f"{ENDPOINT}/chat/completions",
                                         data=octets,
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=600) as rep:
                reponse = json.loads(rep.read().decode("utf-8"))
            usage = reponse.get("usage") or {}
            details = usage.get("prompt_tokens_details") or {}
            texte = (reponse.get("choices") or [{}])[0].get("message", {}).get("content", "")
            ligne = {"horodatage": horodatage(), "bras": "e", "tache": tache,
                     "tour": tour, "modele": MODELE,
                     "prompt_tokens": int(usage.get("prompt_tokens", 0)),
                     "completion_tokens": int(usage.get("completion_tokens", 0)),
                     "total_tokens": int(usage.get("total_tokens", 0)),
                     "source": "llama-server-usage"}
            if details.get("cached_tokens") is not None:
                ligne["cached_tokens"] = int(details["cached_tokens"])
            with open(JOURNAL, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(ligne, ensure_ascii=False) + "\n")
            return texte, ligne
        except Exception as e:                     # noqa: BLE001 — journalisé
            derniere = e
            time.sleep(5 * (i + 1))
    # (LA FAUTE NOMMÉE n°15 : l'échec aux essais bornés ÉCRIT SA LIGNE au
    # journal — la panne ne demeure plus invisible.)
    with open(JOURNAL, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(
            {"horodatage": horodatage(), "bras": "e", "tache": tache,
             "tour": tour, "modele": MODELE, "prompt_tokens": 0,
             "completion_tokens": 0, "total_tokens": 0,
             "source": "llama-server-usage",
             "erreur": f"{derniere.__class__.__name__}: {derniere}"},
            ensure_ascii=False) + "\n")
    return None, None


def sonde_schema():
    """La sonde du json_schema — l'appel défendu (la faute n°15) : la panne
    passagère absorbée aux trois essais INTERNES, l'échec JOURNALISÉ."""
    texte, ligne = appel_e("sonde-schema", 0, SYSTEME_PERSISTANT,
                           "sonde : réponds l'objet JSON avec offset 0, "
                           "src « x », dst « b ».", contrainte=True)
    if ligne is None:
        print("[gate] la sonde SCHEMA a manqué — l'erreur est AU JOURNAL",
              flush=True)
        return False
    return '"op"' in (texte or "") or "substituer" in (texte or "")


def sonde_cache_persistant(essais=3):
    """LA SONDE DU PRÉFIXE PERSISTANT : le même préfixe re-servi — le second
    appel doit porter cached_tokens > 0 (le cache vit à TRAVERS les appels,
    la définition même du levier e).

    (W32CORRECTIONS-T6, la faute n°14 — LA SONDE FAUSSEMENT ROUGE : le run
    qwen7b du 02/12 livra le gate CACHE-PERSISTANT-ABSENT aux témoins
    [0, 0] sur UNE exception passagère à la seconde sonde, alors que le
    témoin UN portait cached 205 — le cache VIVAIT. La paire RETENTIE :
    trois essais, les VRAIS témoins du dernier essai lisible rapportés.)"""
    c1 = c2 = 0
    for i in range(essais):
        _, l1 = appel_e("sonde-cache-1", 0, SYSTEME_PERSISTANT,
                        "témoin un : la consigne factice un.")
        if l1 is not None:
            c1 = l1.get("cached_tokens", 0)
        _, l2 = appel_e("sonde-cache-2", 0, SYSTEME_PERSISTANT,
                        "témoin un : la consigne factice un. (re-servi)")
        if l2 is not None:
            c2 = l2.get("cached_tokens", 0)
        if l1 is not None and l2 is not None:
            return c2 > 0, c1, c2
        print(f"[gate] la sonde CACHE a manqué (essai {i + 1}/{essais}) — "
              "l'erreur est AU JOURNAL", flush=True)
        time.sleep(10)
    return False, c1, c2


def charge_reprise(famille):
    """LE CHECKPOINT DE REPRISE — les loupes déjà jugées, chargées si la
coupure du bord a interrompu le run (jamais re-courues : temperature 0,
le run déterministe ; la reprise est comptée et consignée à la pièce)."""
    cp = pathlib.Path(f"checkpoint-jambe-e-{famille}.json")
    if cp.exists():
        try:
            etat = json.loads(cp.read_text(encoding="utf-8"))
            return etat.get("resultats", []), int(etat.get("reprises", 0))
        except Exception:
            pass
    return [], 0


def la_jambe(grammaire, resultats=None, famille=""):
    if resultats is None:
        resultats = []
    faits = {r["bloc"] for r in resultats}
    checkpoint = pathlib.Path(f"checkpoint-jambe-e-{famille}.json")
    for t in TACHES:
        if t["bloc"] in faits:
            print(f"  [e] {t['bloc']}: REPRISE — déjà jugée au checkpoint", flush=True)
            continue
        time.sleep(3)
        notation = (C16.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
        empreinte = C16.sha256f(C16.NOTATIONS / f"{t['bloc']}.asm")
        user = (f"BLOC : {t['bloc']} (empreinte sha256 du fichier de notation : "
                f"{empreinte})\n"
                f"LA NOTATION COMPORTE {len(notation.splitlines())} LIGNES (les "
                f"indices de ligne commencent à 0).\n"
                f"CONSIGNE : {t['consigne']}")
        essaie = {"completion_tokens": 0, "prompt_tokens": 0,
                  "cached_tokens": 0, "tours": 0, "repairs_locaux": 0}
        refus_dernier = "—"
        for tour in range(1, 4):
            texte, ligne = appel_e(t["bloc"], tour, SYSTEME_PERSISTANT, user)
            if ligne is None:
                # (LA FAUTE NOMMÉE n°15 : la panne aux essais bornés — la
                # loupe ROUGE APPEL-ÉCHOUÉ enregistrée comme le VERT
                # s'enregistre — l'erreur AU JOURNAL, le run continue)
                refus_dernier = "APPEL-ÉCHOUÉ (3 essais — l'erreur au journal)"
                essaie["tours"] = tour
                resultats.append({"bloc": t["bloc"], "vert": False, **essaie,
                                  "refus_final": refus_dernier})
                print(f"  [e] {t['bloc']}: ROUGE ({refus_dernier})", flush=True)
                break
            essaie["completion_tokens"] += ligne["completion_tokens"]
            essaie["prompt_tokens"] += ligne["prompt_tokens"]
            essaie["cached_tokens"] += ligne.get("cached_tokens", 0)
            essaie["tours"] = tour
            # (2) LE MASQUE CLIENT — la validation au matcher compilé d'abord
            repaire, accepte, refus_gram = grammaire.juger(texte)
            if accepte and grammaire.reparation_locale(texte)[1]:
                essaie["repairs_locaux"] += 1
            if not accepte:
                refus_dernier = refus_gram
                user = C16.tour_reparation(user, C16.Refus("HORS-FORMAT",
                                                           refus_gram))
                continue
            try:
                obj = C16.valider(repaire, t, notation, empreinte)
                C16.expander(t, obj, notation)
                resultats.append({"bloc": t["bloc"], "vert": True, **essaie})
                print(f"  [e] {t['bloc']}: VERT "
                      f"({ligne['prompt_tokens']}p/{ligne.get('cached_tokens', 0)}c"
                      f"+{ligne['completion_tokens']})", flush=True)
                break
            except C16.Refus as r:
                refus_dernier = r.nom
                user = C16.tour_reparation(user, r)
        else:
            resultats.append({"bloc": t["bloc"], "vert": False, **essaie,
                              "refus_final": refus_dernier})
            print(f"  [e] {t['bloc']}: ROUGE ({refus_dernier})", flush=True)
        # (LA FAUTE NOMMÉE n°10 : LA COUPURE DU BORD — chaque loupe jugée est
        # SAUVEGARDÉE : la pièce n'attend plus la fin du run pour exister)
        checkpoint.write_text(
            json.dumps({"famille": famille, "horodatage": horodatage(),
                        "resultats": resultats}, ensure_ascii=False) + "\n",
            encoding="utf-8")
    return resultats


def ic_bootstrap(resultats, effectif=False, tirages=10000):
    import random
    rng = random.Random(GRAINE_BOOT)
    vals = [r["prompt_tokens"] + r["completion_tokens"]
            - (r.get("cached_tokens", 0) if effectif else 0) for r in resultats]
    verts = [r["vert"] for r in resultats]
    stats_ = []
    for _ in range(tirages):
        idx = [rng.randrange(len(vals)) for _ in range(len(vals))]
        v = sum(1 for i in idx if verts[i])
        if v == 0:
            continue
        stats_.append(sum(vals[i] for i in idx) / v)
    if not stats_:
        return [None, None]        # l'amendement IC-ROUGE (l'Entrée 493)
    stats_.sort()
    return [round(stats_[int(0.025 * len(stats_))], 1),
            round(stats_[int(0.975 * len(stats_))], 1)]


def agrege(resultats):
    verts = sum(1 for r in resultats if r["vert"])
    nominal = sum(r["prompt_tokens"] + r["completion_tokens"] for r in resultats)
    effectif = sum(r["prompt_tokens"] + r["completion_tokens"]
                   - r.get("cached_tokens", 0) for r in resultats)
    return {"bras": "e-combine", "verts": verts, "n": len(resultats),
            "amorti_nominal": round(nominal / max(verts, 1), 1),
            "amorti_effectif": round(effectif / max(verts, 1), 1),
            "ic95_nominal": ic_bootstrap(resultats, effectif=False),
            "ic95_effectif": ic_bootstrap(resultats, effectif=True),
            "mediane_completion": statistics.median(
                [r["completion_tokens"] for r in resultats]) if resultats else 0,
            "cached_total": sum(r.get("cached_tokens", 0) for r in resultats),
            "repairs_locaux": sum(r.get("repairs_locaux", 0) for r in resultats)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--famille", required=True)
    ap.add_argument("--gguf", default="")
    args = ap.parse_args()
    global JOURNAL
    JOURNAL = pathlib.Path(f"journal-jambe-e-{args.famille}.jsonl")

    print(f"[jambe-e] LE GATE DU SERVING ({ENDPOINT}) — les deux sondes d'abord", flush=True)
    schema_ok = sonde_schema()
    cache_ok, c1, c2 = sonde_cache_persistant()
    gate = {"schema_ok": schema_ok,
            "cache_persistant_ok": cache_ok,
            "cached_temoins": [c1, c2],
            "jambe_e": "VIVANTE" if (schema_ok and cache_ok) else
                       ("SCHEMA-ABSENT" if not schema_ok else "CACHE-PERSISTANT-ABSENT"),
            "horodatage": horodatage()}
    pathlib.Path(f"gate-jambe-e-{args.famille}.json").write_text(
        json.dumps(gate, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[jambe-e] le gate : {gate['jambe_e']}", flush=True)
    if not schema_ok:
        print("[jambe-e] JAMBE-E SCHEMA-ABSENT — la campagne REFUSÉE "
              "(fail-closed, l'écart nommé, jamais maquillé)")
        return 1

    print("[jambe-e] le masque client compilé (llguidance, whitespace_flexible)…", flush=True)
    grammaire = GrammaireClient()

    resultats_charges, reprises = charge_reprise(args.famille)
    if resultats_charges:
        print(f"[jambe-e] LA REPRISE ARMÉE : {len(resultats_charges)} loupes déjà "
              f"jugées au checkpoint — les autres suivent", flush=True)
    resultats = la_jambe(grammaire, resultats_charges, args.famille)
    agregat = agrege(resultats)

    # LE VERDICT DE LA CIBLE PRÉ-ENREGISTRÉE — TEL QUEL, jamais re-tirée
    cible_nominal = agregat["amorti_nominal"] <= 150
    cible_faisabilite = agregat["verts"] >= 15
    verdict = ("TENUE" if (cible_nominal and cible_faisabilite) else "MANQUÉE")
    campagne = {"famille": args.famille, "gguf": args.gguf, "endpoint": ENDPOINT,
                "gate": gate, "horodatage": horodatage(),
                "reprises": reprises + 1,
                "cible_preinscrite": {"amorti_nominal_max": 150,
                                      "faisabilite_min": 15},
                "resultats": resultats, "agregat": agregat,
                "verdict_cible": verdict,
                "lecture": (f"l'amorti NOMINAL {agregat['amorti_nominal']} "
                            f"{'≤' if cible_nominal else '>'} 150 · "
                            f"la faisabilité {agregat['verts']}/18 "
                            f"{'≥' if cible_faisabilite else '<'} 15 — la cible "
                            f"{verdict} ; l'amorti EFFECTIF "
                            f"{agregat['amorti_effectif']} (cached_tokens "
                            f"{agregat['cached_total']} déduits, la convention "
                            "publiée côte à côte)")}
    pathlib.Path(f"resultats-jambe-e-{args.famille}.json").write_text(
        json.dumps(campagne, ensure_ascii=False, indent=1), encoding="utf-8")
    cp = pathlib.Path(f"checkpoint-jambe-e-{args.famille}.json")
    if cp.exists():
        cp.unlink()
        print("[jambe-e] le checkpoint ôté — la pièce est rendue", flush=True)
    print(f"[jambe-e] {agregat['verts']}/18 vertes · nominal "
          f"{agregat['amorti_nominal']} · effectif {agregat['amorti_effectif']}", flush=True)
    print(f"[jambe-e] LA CIBLE : {verdict} — {campagne['lecture']}", flush=True)
    print("[jambe-e] la pièce rendue ; l'étape de vérification (le rejeu au "
          "second serving) vit au notebook du maître.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
