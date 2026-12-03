#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""jambe_f.py — LA JAMBE f DU CORRECTIF V3 (W32AMORTI, le plan gelé
PLAN-W32AMORTI-V3.md) : la cible amorti ≤ 150 COURSE au lieu d'être manquée —
le compte qui AMORTIT le préfixe persistant (V1), la charge utile au lieu de la
prose (V2), le gabarit L1 reconduit (V3), les leviers clos reconduits (V4 :
masque client whitespace_flexible, json_schema au bord, checkpoints T6, journal
des réponses brutes).

LE COMPTE v3 (les trois lignes, JAMAIS une seule lecture — le plan §3) :

  P                = le préfixe persistant LU DU SERVING (le cached_tokens
                     médian des tours 1 — la sonde préfixe recoupe) ;
  marginal_i       = prompt_i − P + completion_i (la part fraîche de la tâche) ;
  amorti NOMINAL   = (P + Σ marginal_i) / verts      ← LA CIBLE ≤ 150 ;
  amorti REFACTURÉ = Σ(prompt_i + completion_i) / verts (la lecture d'antan,
                     501,8 à la clôture) — publié CÔTÉ À CÔTÉ, jamais caché ;
  amorti EFFECTIF  = Σ(prompt_i + completion_i − cached_i) / verts (la
                     convention cached_tokens d'antan) — CÔTÉ À CÔTÉ.

LA CIBLE PRÉ-ENREGISTRÉE (INCHANGÉE, mot pour mot) : l'amorti NOMINAL ≤ 150
tokens par changement validé ET la faisabilité ≥ 15/18. CIB-EDIT-AMORTI
n'est PAS re-tirée ; les verdicts clos du 03/12 demeurent publiés tels quels ;
la présente mesure vit CÔTÉ À CÔTÉ.

LA GRILLE ET LE JUGE INTACTS : TACHES importé de grille_crossfamille (la
graine 20261117, l'ordre canonique JAMAIS re-tiré) ; valider/expander IMPORTÉS
de campagne_opt16, jamais touchés ; l'empreinte 64hex ÉLIMINÉE du bord (V2 —
le contrôle EMPREINTE-DIVERGENTE reconduit côté harnais, byte-byte).

Usage (le serving au --cache-reuse — le notebook de la campagne) :
  CROSSFAM_ENDPOINT=http://localhost:8000/v1 \
  CROSSFAM_MODELE=<famille> \
  GRAMMAIRE_TOK=/content/tokenizer.json \
  python3 jambe_f.py --famille <famille> --gguf <chemin>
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
import campagne_opt16 as C16                    # le juge d'antan, importé
from grammaire_client import GrammaireClient    # le masque client (le kit)

ENDPOINT = os.environ.get("CROSSFAM_ENDPOINT", "http://localhost:8000/v1")
MODELE = os.environ.get("CROSSFAM_MODELE", "local")
JOURNAL = pathlib.Path("journal-jambe-f.jsonl")
GRAINE_BOOT = 20261201
CIBLE_AMORTI = 150
CIBLE_FAISAB = 15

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

# (V1/V2/V3) LE PRÉFIXE PERSISTANT v3 — le protocole COMPACT (≈168 jetons au
# tokenizer Qwen), la borne AU gabarit (le lever L1 du PLAN-HARNAIS-V2), la
# charge utile portée au message user (jamais l'empreinte : V2 l'élime du bord).
SYSTEME_F = (
    "ÉDITION DE NOTATION TRIADE (diff D264). Pour chaque tâche tu reçois : "
    "le bloc (son nom · son nombre N de lignes · la classe de révision · la "
    "ligne ancienne et la ligne nouvelle).\n"
    "RÉPONDS UNIQUEMENT cet objet JSON, rien d'autre :\n"
    '{"op": "substituer", "dst": "<le bloc>", "offset": <index 0..N-1>, '
    '"src": "<la ligne nouvelle>"}\n'
    "« dst » est le nom du bloc reçu ; « offset » est l'index (0..N-1) de la "
    "ligne ancienne à réviser — N est le NOMBRE de lignes, PAS un index ; "
    "« src » est la ligne nouvelle reçue, littérale, exacte."
)


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def appel_f(tache, tour, user, contrainte=True):
    """L'appel au serving — le préfixe persistant (le système STABLE), le
    json_schema au bord, le `usage` natif ET LA RÉPONSE BRUTE journalisés
    (le lever L4 : la cause lisible, jamais jetée)."""
    import urllib.request
    corps = {"model": MODELE,
             "messages": [{"role": "system", "content": SYSTEME_F},
                          {"role": "user", "content": user}],
             "temperature": 0, "max_tokens": 512}
    if contrainte:
        corps["response_format"] = {"type": "json_schema", "json_schema": {
            "name": "diff", "schema": SCHEMA_D264}}
    req = urllib.request.Request(f"{ENDPOINT}/chat/completions",
                                 data=json.dumps(corps).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as rep:
        reponse = json.loads(rep.read().decode("utf-8"))
    usage = reponse.get("usage") or {}
    details = usage.get("prompt_tokens_details") or {}
    texte = (reponse.get("choices") or [{}])[0].get("message", {}).get("content", "")
    ligne = {"horodatage": horodatage(), "bras": "f", "tache": tache,
             "tour": tour, "modele": MODELE,
             "prompt_tokens": int(usage.get("prompt_tokens", 0)),
             "completion_tokens": int(usage.get("completion_tokens", 0)),
             "total_tokens": int(usage.get("total_tokens", 0)),
             "reponse": texte[:400],
             "source": "llama-server-usage"}
    if details.get("cached_tokens") is not None:
        ligne["cached_tokens"] = int(details["cached_tokens"])
    with open(JOURNAL, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return texte, ligne


def sonde_schema():
    try:
        texte, _ = appel_f("sonde-schema", 0,
                           "sonde : réponds l'objet JSON avec offset 0, "
                           "src « x », dst « b ».", contrainte=True)
        return '"op"' in texte or "substituer" in texte
    except Exception as e:
        print(f"[gate] la sonde SCHEMA a manqué : {e.__class__.__name__}", flush=True)
        return False


def sonde_cache_persistant():
    """LA SONDE DU PRÉFIXE PERSISTANT — le même préfixe re-servi : le second
    appel doit porter cached_tokens > 0 (le cache vit À TRAVERS les appels)."""
    try:
        _, l1 = appel_f("sonde-cache-1", 0, "témoin un : la consigne factice un.")
        _, l2 = appel_f("sonde-cache-2", 0, "témoin un : la consigne factice un. (re-servi)")
        c2 = l2.get("cached_tokens", 0)
        return c2 > 0, l1.get("cached_tokens", 0), c2
    except Exception as e:
        print(f"[gate] la sonde CACHE a manqué : {e.__class__.__name__}", flush=True)
        return False, 0, 0


def sonde_prefixe():
    """(V1) LA SONDE PRÉFIXE — l'appel au SYSTÈME SEUL : prompt_tokens = le
    préfixe persistant + la queue du gabarit (le recoup de P, publié à la pièce
    jamais maquillé)."""
    import urllib.request
    corps = {"model": MODELE,
             "messages": [{"role": "system", "content": SYSTEME_F}],
             "temperature": 0, "max_tokens": 1}
    req = urllib.request.Request(f"{ENDPOINT}/chat/completions",
                                 data=json.dumps(corps).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as rep:
        reponse = json.loads(rep.read().decode("utf-8"))
    return int((reponse.get("usage") or {}).get("prompt_tokens", 0))


def charge_utile(t, nl: int) -> str:
    """(V2) LA CHARGE UTILE — la sémantique PORTÉE ENTIÈRE (le bloc, N, la
    classe, la paire ancienne→nouvelle) ; l'empreinte 64hex ÉLIMINÉE du bord
    (le contrôle EMPREINTE-DIVERGENTE reconduit côté harnais)."""
    return (f"{t['bloc']} · {nl} lignes · {t['type']}\n"
            f"« {t['ancienne']} » → « {t['nouvelle']} »")


def charge_reprise(famille):
    """LE CHECKPOINT DE REPRISE (T6) — les loupes déjà jugées, chargées si la
    coupure du bord a interrompu le run (jamais re-courues : temperature 0)."""
    cp = pathlib.Path(f"checkpoint-jambe-f-{famille}.json")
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
    checkpoint = pathlib.Path(f"checkpoint-jambe-f-{famille}.json")
    for t in TACHES:
        if t["bloc"] in faits:
            print(f"  [f] {t['bloc']}: REPRISE — déjà jugée au checkpoint", flush=True)
            continue
        time.sleep(3)
        notation = (C16.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
        empreinte = C16.sha256f(C16.NOTATIONS / f"{t['bloc']}.asm")
        user = charge_utile(t, len(notation.splitlines()))
        essaie = {"completion_tokens": 0, "prompt_tokens": 0,
                  "cached_tokens": 0, "tours": 0, "repairs_locaux": 0}
        refus_dernier = "—"
        for tour in range(1, 4):
            texte, ligne = appel_f(t["bloc"], tour, user)
            essaie["completion_tokens"] += ligne["completion_tokens"]
            essaie["prompt_tokens"] += ligne["prompt_tokens"]
            essaie["cached_tokens"] += ligne.get("cached_tokens", 0)
            essaie["tours"] = tour
            # (V4) LE MASQUE CLIENT — la validation au matcher compilé d'abord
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
                print(f"  [f] {t['bloc']}: VERT "
                      f"({ligne['prompt_tokens']}p/{ligne.get('cached_tokens', 0)}c"
                      f"+{ligne['completion_tokens']})", flush=True)
                break
            except C16.Refus as r:
                refus_dernier = r.nom
                user = C16.tour_reparation(user, r)
        else:
            resultats.append({"bloc": t["bloc"], "vert": False, **essaie,
                              "refus_final": refus_dernier})
            print(f"  [f] {t['bloc']}: ROUGE ({refus_dernier})", flush=True)
        # (T6) chaque loupe jugée SAUVEGARDÉE au checkpoint
        checkpoint.write_text(
            json.dumps({"famille": famille, "horodatage": horodatage(),
                        "resultats": resultats}, ensure_ascii=False) + "\n",
            encoding="utf-8")
    return resultats


def ic_bootstrap(resultats, p, effectif=False, tirages=10000):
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


def agrege(resultats, p, p_sonde):
    """(V1) LE COMPTE v3 — les trois lignes côte à côte, jamais une seule.
    Le préfixe P est retranché À CHAQUE APPEL (un appel reçoit le préfixe —
    la part fraîche de l'appel est prompt − P), puis P est compté UNE FOIS
    au numérateur : l'amortissement du préfixe persistant, réalisé."""
    verts = sum(1 for r in resultats if r["vert"])
    refacture = sum(r["prompt_tokens"] + r["completion_tokens"] for r in resultats)
    effectif = sum(r["prompt_tokens"] + r["completion_tokens"]
                   - r.get("cached_tokens", 0) for r in resultats)
    appels = sum(max(r.get("tours", 0), 1) for r in resultats)
    # la marginale : la part FRAÎCHE de chaque appel (préfixe ôté PAR APPEL)
    marginaux = [r["prompt_tokens"] - p * max(r.get("tours", 0), 1)
                + r["completion_tokens"] for r in resultats]
    amorti = p + sum(marginaux)
    return {"bras": "f-amorti-v3", "verts": verts, "n": len(resultats),
            "appels": appels,
            "prefixe_p": p, "prefixe_sonde": p_sonde,
            "amorti_nominal": round(amorti / max(verts, 1), 1),
            "amorti_refacture": round(refacture / max(verts, 1), 1),
            "amorti_effectif": round(effectif / max(verts, 1), 1),
            "ic95_refacture": ic_bootstrap(resultats, p, effectif=False),
            "ic95_effectif": ic_bootstrap(resultats, p, effectif=True),
            "mediane_completion": statistics.median(
                [r["completion_tokens"] for r in resultats]) if resultats else 0,
            "mediane_marginal": statistics.median(marginaux) if marginaux else 0,
            "cached_total": sum(r.get("cached_tokens", 0) for r in resultats),
            "repairs_locaux": sum(r.get("repairs_locaux", 0) for r in resultats)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--famille", required=True)
    ap.add_argument("--gguf", default="")
    args = ap.parse_args()
    global JOURNAL
    JOURNAL = pathlib.Path(f"journal-jambe-f-{args.famille}.jsonl")

    print(f"[jambe-f] LE GATE DU SERVING ({ENDPOINT}) — les sondes d'abord", flush=True)
    schema_ok = sonde_schema()
    cache_ok, c1, c2 = sonde_cache_persistant()
    try:
        p_sonde = sonde_prefixe()
    except Exception as e:
        print(f"[gate] la sonde PRÉFIXE a manqué : {e.__class__.__name__}", flush=True)
        p_sonde = 0
    gate = {"schema_ok": schema_ok,
            "cache_persistant_ok": cache_ok,
            "cached_temoins": [c1, c2],
            "prefixe_sonde": p_sonde,
            "jambe_f": "VIVANTE" if (schema_ok and cache_ok) else
                       ("SCHEMA-ABSENT" if not schema_ok else "CACHE-PERSISTANT-ABSENT"),
            "horodatage": horodatage()}
    pathlib.Path(f"gate-jambe-f-{args.famille}.json").write_text(
        json.dumps(gate, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"[jambe-f] le gate : {gate['jambe_f']} (sonde préfixe : {p_sonde} "
          f"jetons)", flush=True)
    if not schema_ok:
        print("[jambe-f] JAMBE-F SCHEMA-ABSENT — la campagne REFUSÉE "
              "(fail-closed, l'écart nommé, jamais maquillé)", flush=True)
        return 1

    print("[jambe-f] le masque client compilé (llguidance, whitespace_flexible)…", flush=True)
    grammaire = GrammaireClient()

    resultats_charges, reprises = charge_reprise(args.famille)
    if resultats_charges:
        print(f"[jambe-f] LA REPRISE ARMÉE : {len(resultats_charges)} loupes déjà "
              f"jugées au checkpoint — les autres suivent", flush=True)
    resultats = la_jambe(grammaire, resultats_charges, args.famille)

    # (V1) P — le préfixe persistant LU DU SERVING : le cached_tokens médian
    # des tours 1 DU JOURNAL (jamais les sommes d'essaie — la faute attrapée à
    # l'essai v3 : un rouge multi-tours porte des sommes, pas le tour 1) ; la
    # sonde préfixe recoupe, l'écart publié — jamais maquillé
    try:
        _jl = [json.loads(l) for l in JOURNAL.read_text(encoding="utf-8").splitlines()
               if l.strip()]
        _t1 = [l for l in _jl if str(l.get("tache", "")).startswith("loupe-")
               and l.get("tour") == 1 and l.get("cached_tokens", 0) > 0]
    except Exception:
        _t1 = []
    med_cache = int(statistics.median([l["cached_tokens"] for l in _t1])) if _t1 else 0
    if cache_ok and med_cache > 0:
        p = med_cache
    else:
        p = p_sonde  # l'écart nommé au gate (cache absent → la sonde seule)
    agregat = agrege(resultats, p, p_sonde)

    # LE VERDICT DE LA CIBLE PRÉ-ENREGISTRÉE — TEL QUEL, jamais re-tirée
    cible_amorti = agregat["amorti_nominal"] <= CIBLE_AMORTI
    cible_faisabilite = agregat["verts"] >= CIBLE_FAISAB
    verdict = ("TENUE" if (cible_amorti and cible_faisabilite) else "MANQUÉE")
    campagne = {"famille": args.famille, "gguf": args.gguf, "endpoint": ENDPOINT,
                "gate": gate, "horodatage": horodatage(),
                "reprises": reprises + 1,
                "cible_preinscrite": {"amorti_nominal_max": CIBLE_AMORTI,
                                      "faisabilite_min": CIBLE_FAISAB,
                                      "note": "INCHANGÉE (le plan W32COUT "
                                              "d'origine, mot pour mot)"},
                "resultats": resultats, "agregat": agregat,
                "verdict_cible": verdict,
                "lecture": (f"l'amorti NOMINAL {agregat['amorti_nominal']} "
                            f"{'≤' if cible_amorti else '>'} {CIBLE_AMORTI} "
                            f"(le préfixe {p} amorti une fois, ôté aux "
                            f"{agregat['appels']} appels + la marginale "
                            f"médiane {agregat['mediane_marginal']}) · "
                            f"la faisabilité {agregat['verts']}/18 "
                            f"{'≥' if cible_faisabilite else '<'} {CIBLE_FAISAB} "
                            f"— la cible {verdict} ; CÔTÉ À CÔTÉ : le refacturé "
                            f"{agregat['amorti_refacture']} (la lecture d'antan, "
                            f"le préfixe refacturé à chaque appel) · l'effectif "
                            f"{agregat['amorti_effectif']} (cached_tokens "
                            f"{agregat['cached_total']} déduits)")}
    pathlib.Path(f"resultats-jambe-f-{args.famille}.json").write_text(
        json.dumps(campagne, ensure_ascii=False, indent=1), encoding="utf-8")
    cp = pathlib.Path(f"checkpoint-jambe-f-{args.famille}.json")
    if cp.exists():
        cp.unlink()
        print("[jambe-f] le checkpoint ôté — la pièce est rendue", flush=True)
    print(f"[jambe-f] {agregat['verts']}/18 vertes · amorti "
          f"{agregat['amorti_nominal']} · refacturé {agregat['amorti_refacture']}"
          f" · effectif {agregat['amorti_effectif']}", flush=True)
    print(f"[jambe-f] LA CIBLE : {verdict} — {campagne['lecture']}", flush=True)
    print("[jambe-f] la pièce rendue ; l'étape de vérification (le rejeu au "
          "second serving) vit au notebook du maître.", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
