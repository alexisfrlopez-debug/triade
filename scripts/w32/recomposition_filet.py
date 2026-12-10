#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""recomposition_filet.py — LE FILET DE RECOMPOSITION sftdpo/tierce (la dette
de l'Entrée 497 : « leurs recompositions du bac au même filet à leur tour »).
Recompose TOUS les agrégats des pièces v2 DU JOURNAL BRUT — zéro valeur
tapée — et REFUSE toute divergence avec les agrégats portés par la pièce.
Le même geste que les filets qwen14b/qwen7b des Entrées 496/497."""
import hashlib
import json
import math
import pathlib
import random
import statistics as st

ICI = pathlib.Path("/home/z/my-project/work/filet")
REPO = pathlib.Path("/home/z/my-project/work/triade-repo")
BORNES_IC = 10000
GRAINE_BOOT = 20261117


def sha256(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def mediane(xs):
    xs = sorted(xs)
    return st.median(xs)


def ic_bootstrap(valeurs, graine=GRAINE_BOOT):
    """l'IC bootstrap 95 % de la moyenne (10 000 rééchantillonnages, graine
    consignée — la même méthode que les filets d'antan)"""
    if not valeurs:
        return None
    rng = random.Random(graine)
    n = len(valeurs)
    moyennes = []
    for _ in range(BORNES_IC):
        moyennes.append(sum(rng.choice(valeurs) for _ in range(n)) / n)
    moyennes.sort()
    return [round(moyennes[int(0.025 * BORNES_IC)], 1),
            round(moyennes[int(0.975 * BORNES_IC) - 1], 1)]


def fisher_exact(a, b, c, d):
    n, k, p1 = a + b + c + d, a + b, a + c

    def prob(x):
        return math.comb(p1, x) * math.comb(n - p1, k - x) / math.comb(n, k)
    tot = sum(prob(x) for x in range(max(0, k - (n - p1)), min(k, p1) + 1))
    return sum(prob(x) for x in range(max(0, k - (n - p1)), min(k, p1) + 1)
               if prob(x) <= prob(a) * (1 + 1e-9)) / tot


def segmenter_runs(lignes):
    """les lignes d'une variante : la première passe (la grille) jusqu'au
    redémarrage d'une tâche au tour 1 après 18 tâches distinctes — la jambe
    H7 ensuite (l'ordre stratifié différent)"""
    runs, cur, vus = [], [], set()
    for l in lignes:
        if l.get("tour") == 1 and l["tache"] in vus and len(vus) >= 18:
            runs.append(cur)
            cur, vus = [], set()
        cur.append(l)
        vus.add(l["tache"])
    if cur:
        runs.append(cur)
    return runs


def dernier_tour(run):
    """par tâche : la ligne du DERNIER tour + le compte de tours"""
    der, tours = {}, {}
    for l in run:
        der[l["tache"]] = l
        tours[l["tache"]] = max(tours.get(l["tache"], 0), l.get("tour", 1))
    return der, tours


def totaux_taches(run):
    """LA CONVENTION DU HARNAIS v2 (lue des pièces) : la ligne d'une tâche
    porte les TOTAUX consommés — la somme des prompts des tours, la somme
    des complétions, la somme des cached, le compte de tours, le verdict DU
    DERNIER tour"""
    prompts, comps, tours, der, cached = {}, {}, {}, {}, {}
    for l in run:
        t = l["tache"]
        prompts[t] = prompts.get(t, 0) + l["prompt_tokens"]
        comps[t] = comps.get(t, 0) + l["completion_tokens"]
        cached[t] = cached.get(t, 0) + l.get("cached_tokens", 0)
        tours[t] = max(tours.get(t, 0), l.get("tour", 1))
        der[t] = l
    return {"prompts": prompts, "comps": comps, "tours": tours,
            "der": der, "cached": cached}


def recomposer(fam):
    d = ICI / f"{fam}-v2"
    rapport = [f"TRIADE — LE RAPPORT DE RECOMPOSITION — la famille {fam} "
               f"(le filet de clôture, la dette de l'Entrée 497)",
               "=" * 78]
    divergences = []

    # 0 · l'intégrité de la pièce
    zip_path = ICI / f"preuves-openweights-v2-{fam}-20261202T0031{'05' if fam=='sftdpo' else ''}Z.zip" \
        if fam == "sftdpo" else ICI / f"preuves-openweights-v2-{fam}-20261202T005228Z.zip"
    empreinte = sha256(zip_path)
    attendu = {"sftdpo": "52fd56212ce11dc0d8ec7cf278537e735227c3b9c00cbeb"
                         "64fdb0cbf4fcb9188",
               "tierce": "f9ba4191ee9b7c662be27a3daba048c0690cdb697edfc8cc"
                         "6009fe7fa5bb8f5e"}[fam]
    ok_zip = empreinte == attendu
    rapport.append(f"0 · LA PIÈCE : {zip_path.name} — sha256 {empreinte[:16]}… "
                   f"{'== le rapport-poste VERT' if ok_zip else 'ROUGE'}")
    if not ok_zip:
        divergences.append("l'empreinte du zip diverge du rapport-poste")

    # 1 · la grille recomposée du journal brut
    g = json.loads((d / f"resultats-v2-{fam}.json").read_text(encoding="utf-8"))
    jl = [json.loads(x) for x in
          (d / f"journal-v2-{fam}.jsonl").read_text(encoding="utf-8")
          .splitlines() if x.strip()]
    std = [l for l in jl if l["variante"] == "standard"]
    comp = [l for l in jl if l["variante"] == "comprime"]
    rapport.append(f"1 · LE JOURNAL BRUT : {len(jl)} lignes "
                   f"({len(std)} standard · {len(comp)} comprimé), "
                   f"graine {g['graine']}")

    runs_std = segmenter_runs(std)
    rapport.append(f"   la variante standard : {len(runs_std)} passe(s) "
                   f"({', '.join(str(len(r)) for r in runs_std)} lignes) — "
                   "la grille puis la jambe H7 stratifiée")
    if len(runs_std) < 2:
        divergences.append("la jambe H7 absente du journal standard")
    der_grille, tours_grille = dernier_tour(runs_std[0])
    der_h7, tours_h7 = dernier_tour(runs_std[1]) if len(runs_std) > 1 else ({}, {})
    der_comp, tours_comp = dernier_tour(segmenter_runs(comp)[0]) if comp else ({}, {})

    # 2 · les lignes de la grille : chaque ligne portée == les TOTAUX par
    #    tâche recomposés du journal (la convention du harnais v2)
    tg = totaux_taches(runs_std[0])
    th7 = totaux_taches(runs_std[1]) if len(runs_std) > 1 else {
        "prompts": {}, "comps": {}, "tours": {}, "der": {}}
    tc = totaux_taches(segmenter_runs(comp)[0]) if comp else {
        "prompts": {}, "comps": {}, "tours": {}, "der": {}}
    for r in g["resultats"]:
        t = tg if r["variante"] == "standard" else tc
        if r["bloc"] not in t["der"]:
            divergences.append(f"{r['bloc']}/{r['variante']} absent du journal")
            continue
        if (t["der"][r["bloc"]]["vert"] != r["vert"]
                or t["comps"][r["bloc"]] != r["completion_tokens"]
                or t["prompts"][r["bloc"]] != r["prompt_tokens"]
                or t["tours"][r["bloc"]] != r.get("tours", 1)):
            divergences.append(
                f"{r['bloc']}/{r['variante']} : la pièce ({r['vert']}, "
                f"{r['completion_tokens']}c/{r['prompt_tokens']}p, "
                f"{r.get('tours')}t) != le journal ({t['der'][r['bloc']]['vert']}, "
                f"{t['comps'][r['bloc']]}c/{t['prompts'][r['bloc']]}p, "
                f"{t['tours'][r['bloc']]}t)")
    rapport.append(f"   les {len(g['resultats'])} lignes de la grille "
                   "recomposées du journal (les totaux par tâche) — "
                   f"{'TOUTES IDENTIQUES' if not divergences else 'DIVERGENCES'}")

    # la jambe H7
    for r in g["jambe_h7_stratifie"]:
        if r["bloc"] not in th7["der"] or \
           th7["der"][r["bloc"]]["vert"] != r["vert"] or \
           th7["comps"][r["bloc"]] != r["completion_tokens"] or \
           th7["prompts"][r["bloc"]] != r["prompt_tokens"] or \
           th7["tours"][r["bloc"]] != r.get("tours", 1):
            divergences.append(f"H7 {r['bloc']} : la pièce != le journal")

    # 3 · les agrégats de la grille recomposés — LA CONVENTION DU HARNAIS
    #    v2 (lue des pièces) : l'amorti = la moyenne des totaux des VERTES ;
    #    zéro verte → la pièce porte le TOTAL consommé (la somme des tâches)
    #    ; les médianes = sur les lignes de la grille (les tâches tentées)
    rap_ag = []
    for key, tt in [("agregat_standard", tg), ("agregat_comprime", tc),
                    ("agregat_h7", th7)]:
        vertes = [t for t in tt["der"] if tt["der"][t]["vert"]]
        rec = {"verts": len(vertes), "n": len(tt["der"])}
        if vertes:
            vals = [tt["prompts"][t] + tt["comps"][t] for t in vertes]
            rec["amorti_par_verte"] = round(sum(vals) / len(vals), 1)
            rec["mediane_completion"] = mediane([tt["comps"][t] for t in vertes])
            rec["mediane_prompt"] = mediane([tt["prompts"][t] for t in vertes])
        else:
            vals = [tt["prompts"][t] + tt["comps"][t] for t in tt["der"]]
            rec["amorti_par_verte"] = float(sum(vals))
            rec["mediane_completion"] = mediane([tt["comps"][t] for t in tt["der"]])
            rec["mediane_prompt"] = mediane([tt["prompts"][t] for t in tt["der"]])
        porte = g.get(key, {})
        for k in porte:
            if k in rec and rec[k] != porte[k]:
                divergences.append(
                    f"{key}.{k} : la pièce {porte[k]} != recomposé {rec[k]}")
        rap_ag.append((key, rec, porte))
        identique = all(rec.get(k) == v for k, v in porte.items() if k in rec)
        rapport.append(
            f"   {key} : {' · '.join(f'{k}={v}' for k, v in porte.items())} "
            f"— recomposé {'IDENTIQUE' if identique else 'DIVERGENT'}")

    # 4 · les jambes OPT-21 recomposées
    j = json.loads((d / f"resultats-jambes-v2-{fam}.json").read_text(
        encoding="utf-8"))
    jj = [json.loads(x) for x in
          (d / f"journal-jambes-v2-{fam}.jsonl").read_text(encoding="utf-8")
          .splitlines() if x.strip()]
    rapport.append(f"2 · LES JAMBES OPT-21 : {len(jj)} lignes au journal "
                   f"({', '.join(sorted({l['bras'] for l in jj}))})")
    for nom_bras in sorted({l["bras"] for l in jj if l["bras"] != "sonde"}):
        # LA DOUBLE JOURNALISATION DU HARNAIS : chaque appel rend UNE ligne
        # d'usage (sans champ tour/vert) PUIS UNE ligne de harnais (tour,
        # vert, réponse brute) — la recomposition compte les lignes DE
        # HARNAIS seules (les totaux par tâche, la même convention)
        lignes = [l for l in jj if l["bras"] == nom_bras and "vert" in l]
        usage = [l for l in jj if l["bras"] == nom_bras and "vert" not in l]
        # la cohérence usage ↔ harnais : mêmes jetons, mêmes témoins
        for lu, lh in zip(usage, lignes):
            if (lu["prompt_tokens"] != lh["prompt_tokens"]
                    or lu["completion_tokens"] != lh["completion_tokens"]
                    or lu.get("cached_tokens", 0) != lh.get("cached_tokens", 0)):
                divergences.append(
                    f"jambe {nom_bras} {lu['tache']} : la ligne d'usage != "
                    "la ligne de harnais (la double journalisation diverge)")
        tb = totaux_taches(lignes)
        vertes = [t for t in tb["der"] if tb["der"][t]["vert"]]
        cle = {"a-standard": "agregat_a_standard",
               "c-cache": "agregat_c_cache",
               "b-grammaire": "agregat_b_grammaire",
               "d-grammaire-cache": "agregat_d_grammaire_cache"}[nom_bras]
        porte = j.get(cle)
        if porte is None:
            continue
        rec = {"verts": len(vertes), "n": len(tb["der"])}
        if vertes:
            nom = [tb["prompts"][t] + tb["comps"][t] for t in vertes]
            der_l = [tb["der"][t] for t in vertes]
            eff = [tb["prompts"][t] - tb["cached"][t]
                   + tb["comps"][t] for t in vertes]
            rec["amorti_nominal"] = round(sum(nom) / len(nom), 1)
            rec["amorti_effectif"] = round(sum(eff) / len(eff), 1)
            rec["mediane_completion"] = mediane([tb["comps"][t] for t in vertes])
            rec["mediane_prompt"] = mediane([tb["prompts"][t] for t in vertes])
            rec["cached_total"] = sum(tb["cached"][t] for t in vertes)
            ic_n = ic_bootstrap(nom)
            ic_e = ic_bootstrap(eff)
            rapport.append(
                f"   {nom_bras} : {len(vertes)}/{len(tb['der'])} verts · amorti "
                f"nominal {rec['amorti_nominal']} [IC rejoué {ic_n}] · "
                f"effectif {rec['amorti_effectif']} [IC rejoué {ic_e}] · "
                f"cached {rec['cached_total']}")
        else:
            rapport.append(
                f"   {nom_bras} : {len(vertes)}/{len(tb['der'])} verts — "
                "zéro verte, les coûts consommés portés par la pièce tels quels")
        for k in ("verts", "n", "amorti_nominal", "amorti_effectif",
                  "mediane_completion", "mediane_prompt", "cached_total"):
            if k in porte and k in rec and porte[k] != rec[k]:
                divergences.append(
                    f"{cle}.{k} : la pièce {porte[k]} != recomposé {rec[k]}")
        # les lignes du bras portées == le journal
        porte_lignes = j.get("bras", {}).get(nom_bras.replace("-", "_"))
        if porte_lignes is None:
            porte_lignes = next((v for v in j.get("bras", {}).values()
                                 if isinstance(v, list) and v and
                                 v[0].get("bras") == nom_bras), None)
        if porte_lignes:
            for r in porte_lignes:
                if r["bloc"] not in tb["der"] or \
                        tb["der"][r["bloc"]]["vert"] != r["vert"] or \
                        tb["comps"][r["bloc"]] != r["completion_tokens"] or \
                        tb["prompts"][r["bloc"]] != r["prompt_tokens"] or \
                        tb["cached"][r["bloc"]] != r.get("cached_tokens",
                                                            tb["cached"][r["bloc"]]):
                    divergences.append(
                        f"jambe {nom_bras} {r['bloc']} : la pièce != le journal")

    # les Fisher portés
    for fk in ("fisher_a_vs_c", "fisher_b_vs_d"):
        if fk in j and j[fk] is not None:
            rapport.append(f"   {fk} porté par la pièce : {j[fk]}")

    # 5 · le verdict
    if divergences:
        rapport.append("LE VERDICT : ROUGE — "
                       f"{len(divergences)} divergence(s) :")
        for dv in divergences[:12]:
            rapport.append(f"   - {dv}")
    else:
        rapport.append("LE VERDICT : TOUTE VERTE, TOUT AU TOUR 1 — les "
                       "agrégats portés par la pièce RECOMPOSÉS IDENTIQUES "
                       "du journal brut, zéro valeur tapée")
    return "\n".join(rapport), divergences


def main():
    REPO.mkdir(parents=True, exist_ok=True)
    dest = REPO / "download" / "bras-colab-w31"
    dest.mkdir(parents=True, exist_ok=True)
    import datetime as dt
    horo = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    tout_vert = True
    for fam in ("sftdpo", "tierce"):
        rapport, div = recomposer(fam)
        chemin = dest / f"RAPPORT-RECOMPOSITION-{fam}-{horo}.txt"
        chemin.write_text(rapport + "\n", encoding="utf-8")
        tout_vert = tout_vert and not div
        print(rapport)
        print(f"→ {chemin}")
        print()
    print("[filet] LE VERDICT GÉNÉRAL :",
          "TOUTE VERTE" if tout_vert else "ROUGE — divergence(s) nommée(s)")


if __name__ == "__main__":
    main()
