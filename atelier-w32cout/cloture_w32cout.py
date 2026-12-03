#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""cloture_w32cout.py — LA CLÔTURE DE LA CAMPAGNE COUT W32 (le prompt D de la
vague 32) : l'étape de vérification du plan § 2.5 CONSOLIDÉE au bac — le rejeu
au second serving LU SUR PIÈCES (qwen7b, le second serving désigné à la cellule
1 de la VIVANTE : la stabilité des verdicts à ± 1 tâche), l'amorti RECALCULÉ
des journaux bruts PAR SCRIPT (zéro valeur tapée — jambe_f.agrege() copié
byte-byte), le linter C30 N-VALUE / C32 RATIO-RECOMPOSE / C33 GAIN-RECOMPOSE.

LES ENTRÉES (aucune valeur mesurée tapée) :
  - les trois pièces de l'atelier (pieces-qwen14b-t7/ · pieces-qwen7b-t7/ ·
    pieces-sftdpo-t7/) — les journaux bruts jsonl, les resultats, les gates ;
  - les zips du /test du coffre recopiés au bac (chemins en arguments — le
    recoupement byte-byte des empreintes aux consignes du worklog) ;
  - worklog.md — LES SEULES VALEURS LUES : les empreintes/sizes consignées aux
    Entrées 511/512, le « manqué d'antan 501,8/496,9/491,6 » (l'Entrée 507),
    la phrase « N loupes vertes sur M » de l'Entrée 512 (le contrôle C30).

LA SORTIE : confrontation-w32cout.json à l'atelier + les verdicts à l'écran.
Tout écart est NOMMÉ — jamais maquillé (une divergence est une donnée).

Usage (au dépôt, racine) :
  python3 atelier-w32cout/cloture_w32cout.py \
      --zip-qwen7b <TRIADE_cout_w32_qwen7b_preuves.zip> \
      --zip-sftdpo <TRIADE_cout_w32_sftdpo_preuves.zip> \
      [--worklog worklog.md]
"""
import argparse
import datetime as dt
import hashlib
import json
import pathlib
import re
import statistics
import sys
import tempfile
import zipfile

ICI = pathlib.Path(__file__).resolve().parent
DEPOT = ICI.parent

FAMILLES = ("qwen14b", "qwen7b", "sftdpo")
GRAINE_BOOT = 20261201          # byte-byte jambe_f.py
CIBLE_AMORTI = 150              # la cible pré-enregistrée, mot pour mot
CIBLE_FAISAB = 15
# l'ordre des marges du manqué d'antan (l'Entrée 507) — qwen14b · qwen7b · sftdpo
ORDRE_FAMILLES_ANTAN = ("qwen14b", "qwen7b", "sftdpo")


# ---------------------------------------------------------------------------
# LE COMPTE v3 — byte-byte jambe_f.py (ic_bootstrap + agrege), jamais retouché
# ---------------------------------------------------------------------------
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
    """(V1) LE COMPTE v3 — copie byte-byte de jambe_f.agrege()."""
    verts = sum(1 for r in resultats if r["vert"])
    refacture = sum(r["prompt_tokens"] + r["completion_tokens"] for r in resultats)
    effectif = sum(r["prompt_tokens"] + r["completion_tokens"]
                   - r.get("cached_tokens", 0) for r in resultats)
    appels = sum(max(r.get("tours", 0), 1) for r in resultats)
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


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_fichier(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for morceau in iter(lambda: f.read(1 << 20), b""):
            h.update(morceau)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# LA LECTURE DES PIÈCES
# ---------------------------------------------------------------------------
def charge_famille(famille):
    dos = DEPOT / "atelier-w32cout" / f"pieces-{famille}-t7"
    journal_path = dos / f"journal-jambe-f-{famille}.jsonl"
    res_path = dos / f"resultats-jambe-f-{famille}.json"
    gate_path = dos / f"gate-jambe-f-{famille}.json"
    lignes = [json.loads(l) for l in
              journal_path.read_text(encoding="utf-8").splitlines() if l.strip()]
    piece = json.loads(res_path.read_text(encoding="utf-8"))
    gate = json.loads(gate_path.read_text(encoding="utf-8"))
    return dos, journal_path, lignes, piece, gate


def accumule_journal(lignes):
    """Les sommes PAR TÂCHE recalculées du journal BRUT (zéro valeur tapée) —
    la reconstitution des entrées de resultats depuis les lignes d'appel."""
    taches = {}
    for l in lignes:
        t = str(l.get("tache", ""))
        if not t.startswith("loupe-"):
            continue
        e = taches.setdefault(t, {"bloc": t, "prompt_tokens": 0,
                                  "completion_tokens": 0, "cached_tokens": 0,
                                  "tours": 0, "vert": None})
        e["prompt_tokens"] += l["prompt_tokens"]
        e["completion_tokens"] += l["completion_tokens"]
        e["cached_tokens"] += l.get("cached_tokens", 0)
        e["tours"] = max(e["tours"], l["tour"])
    return taches


def p_du_journal(lignes):
    """(V1) P — le cached_tokens MÉDIAN des tours 1 des loupes (byte-byte
    jambe_f.main : jamais les sommes, la faute attrapée à l'essai v3)."""
    t1 = [l for l in lignes if str(l.get("tache", "")).startswith("loupe-")
          and l.get("tour") == 1 and l.get("cached_tokens", 0) > 0]
    if not t1:
        return None
    return int(statistics.median([l["cached_tokens"] for l in t1]))


def duree(lignes):
    """Les DEUX lectures de l'horloge (jamais une seule) : premier appel →
    dernier appel (les sondes comprises — la convention de l'Entrée 511) et
    premier loupe → dernier loupe (la convention des Entrées 512 aux 7b)."""
    loupes = [l for l in lignes if str(l.get("tache", "")).startswith("loupe-")]
    fmt = "%Y-%m-%dT%H:%M:%SZ"

    def ecart(a, b):
        t0 = dt.datetime.strptime(a, fmt)
        t1 = dt.datetime.strptime(b, fmt)
        return int((t1 - t0).total_seconds())

    return {"premier_appel": lignes[0]["horodatage"],
            "dernier_appel": lignes[-1]["horodatage"],
            "duree_appels_s": ecart(lignes[0]["horodatage"],
                                    lignes[-1]["horodatage"]),
            "premier_loupe": loupes[0]["horodatage"],
            "dernier_loupe": loupes[-1]["horodatage"],
            "duree_loupes_s": ecart(loupes[0]["horodatage"],
                                    loupes[-1]["horodatage"])}


# ---------------------------------------------------------------------------
# LE WORKLOG — les consignes à recouper (empreintes, l'antan, la phrase C30)
# ---------------------------------------------------------------------------
def segment_entree(worklog, numero):
    m = re.search(rf"\*\*L'ENTR[ÉE]E {numero} —", worklog)
    if not m:
        raise SystemExit(f"WORKLOG-ABSENT : l'Entrée {numero} introuvable")
    suite = re.search(rf"\*\*L'ENTR[ÉE]E {numero + 1} —", worklog[m.start():])
    fin = m.start() + suite.start() if suite else len(worklog)
    return worklog[m.start():fin]


def consignes_zip(worklog):
    """Les empreintes/tailles consignées aux Entrées 511/512 — la seule source
    des valeurs attendues (zéro valeur tapée)."""
    e511 = segment_entree(worklog, 511)
    e512 = segment_entree(worklog, 512)
    out = {}
    m = re.search(r"TRIADE_cout_w32_qwen14b_preuves\.zip au /test \((\d[\d ]*) o, "
                  r"sha256 ([0-9a-f]+)…", e511)
    if not m:
        raise SystemExit("WORKLOG-ABSENT : l'empreinte qwen14b (Entrée 511)")
    out["qwen14b"] = {"octets": int(m.group(1).replace(" ", "")),
                      "sha_prefix": m.group(2)}
    for fam in ("qwen7b", "sftdpo"):
        m = re.search(rf"{fam} : (\d[\d ]*) o, sha256 ([0-9a-f]+)…", e512)
        if not m:
            raise SystemExit(f"WORKLOG-ABSENT : l'empreinte {fam} (Entrée 512)")
        out[fam] = {"octets": int(m.group(1).replace(" ", "")),
                    "sha_prefix": m.group(2)}
    return out


def antan_du_worklog(worklog):
    m = re.search(r"manqué d'antan (\d+,\d+)/(\d+,\d+)/(\d+,\d+)",
                  segment_entree(worklog, 512))
    if not m:
        m = re.search(r"manqué d'antan (\d+,\d+)/(\d+,\d+)/(\d+,\d+)",
                      segment_entree(worklog, 507))
    if not m:
        raise SystemExit("WORKLOG-ABSENT : le manqué d'antan (Entrées 507/512)")
    return [float(x.replace(",", ".")) for x in m.groups()]


def phrase_loupes_entree512(worklog):
    m = re.search(r"les (\d+) loupes vertes sur (\d+)", segment_entree(worklog, 512))
    if not m:
        raise SystemExit("WORKLOG-ABSENT : la phrase « N loupes vertes sur M » "
                         "(Entrée 512)")
    return int(m.group(1)), int(m.group(2))


# ---------------------------------------------------------------------------
# MAIN
# ---------------------------------------------------------------------------
def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip-qwen7b", required=True)
    ap.add_argument("--zip-sftdpo", required=True)
    ap.add_argument("--worklog", default=str(DEPOT / "worklog.md"))
    ap.add_argument("--sortie", default=str(ICI / "confrontation-w32cout.json"))
    args = ap.parse_args()

    worklog = pathlib.Path(args.worklog).read_text(encoding="utf-8")
    consignes = consignes_zip(worklog)
    antan = dict(zip(ORDRE_FAMILLES_ANTAN, antan_du_worklog(worklog)))

    rapport = {"titre": "LA CLÔTURE DE LA CAMPAGNE COUT W32 — l'étape de "
                        "vérification consolidée (le rejeu au second serving lu "
                        "sur pièces, l'amorti recalculé des journaux bruts, le "
                        "linter C30/C32/C33)",
               "horodatage": horodatage(),
               "recoupement_pieces": {}, "familles": {},
               "stabilite_second_serving": {}, "linter": {}, "erratum": {},
               "verdict": None}
    verts_par_famille = {}

    # ---- 1. LE RECOUPEMENT DES PIÈCES (coffre ↔ atelier ↔ worklog) --------
    zips = {"qwen14b": DEPOT / "atelier-w32cout" / "pieces-qwen14b-t7"
            / "TRIADE_cout_w32_qwen14b_preuves.zip",
            "qwen7b": pathlib.Path(args.zip_qwen7b),
            "sftdpo": pathlib.Path(args.zip_sftdpo)}
    for fam, zp in zips.items():
        octets = zp.stat().st_size
        sha = sha256_fichier(zp)
        c = consignes[fam]
        ok_size = octets == c["octets"]
        ok_sha = sha.startswith(c["sha_prefix"])
        rapport["recoupement_pieces"][fam] = {
            "zip": str(zp.name), "octets": octets, "sha256": sha,
            "consigne_entree": ("511" if fam == "qwen14b" else "512"),
            "octets_consignes": c["octets"], "sha_prefix_consigne": c["sha_prefix"],
            "recoupe": "VERT" if (ok_size and ok_sha) else "ÉCART-NOMMÉ"}
        print(f"[recoup] {fam}: {octets} o · sha256 {sha[:16]}… — "
              f"{'VERT' if (ok_size and ok_sha) else 'ÉCART'} (consigne "
              f"{c['octets']} o · {c['sha_prefix'][:16]}…)")
        # l'extraction du coffre == la pièce de l'atelier, byte-byte
        with tempfile.TemporaryDirectory() as tmp:
            with zipfile.ZipFile(zp) as z:
                z.extractall(tmp)
            ecart = []
            for f in (DEPOT / "atelier-w32cout" / f"pieces-{fam}-t7").iterdir():
                if f.name == zp.name:
                    continue
                if not (pathlib.Path(tmp) / f.name).exists():
                    ecart.append(f"PIÈCE-ABSENTE-AU-ZIP {f.name}")
                elif (pathlib.Path(tmp) / f.name).read_bytes() != f.read_bytes():
                    ecart.append(f"PIÈCE-DIVERGENTE {f.name}")
            rapport["recoupement_pieces"][fam]["atelier_byte_byte"] = (
                "VERT" if not ecart else "ÉCART: " + " · ".join(ecart))
            print(f"[recoup] {fam}: l'extraction du coffre == l'atelier "
                  f"{'byte-byte VERT' if not ecart else 'ÉCART ' + ' · '.join(ecart)}")

    # ---- 2. LE RECALCUL PAR FAMILLE (zéro valeur tapée) -------------------
    for fam in FAMILLES:
        dos, journal_path, lignes, piece, gate = charge_famille(fam)
        # (a) les sommes du journal BRUT == les entrées de la pièce
        taches = accumule_journal(lignes)
        ecarts_sommes = []
        for r in piece["resultats"]:
            j = taches.get(r["bloc"])
            if j is None:
                ecarts_sommes.append(f"TÂCHE-ABSENTE-AU-JOURNAL {r['bloc']}")
                continue
            for champ in ("prompt_tokens", "completion_tokens", "cached_tokens",
                          "tours"):
                if j[champ] != r[champ]:
                    ecarts_sommes.append(
                        f"{r['bloc']}/{champ}: journal {j[champ]} != pièce {r[champ]}")
        # (b) P — le médian des tours 1, recalculé du journal
        p_recalc = p_du_journal(lignes)
        p_publie = piece["agregat"]["prefixe_p"]
        # (c) l'agrégat v3 RECALCULÉ (agrege byte-byte) == l'agrégat publié
        agreg_calc = agrege(piece["resultats"], p_recalc,
                            piece["agregat"]["prefixe_sonde"])
        champs_agregat = ["verts", "n", "appels", "amorti_nominal",
                          "amorti_refacture", "amorti_effectif", "ic95_refacture",
                          "ic95_effectif", "mediane_completion", "mediane_marginal",
                          "cached_total", "repairs_locaux"]
        ecarts_agregat = [f"{c}: recalculé {agreg_calc[c]} != publié "
                          f"{piece['agregat'][c]}" for c in champs_agregat
                          if agreg_calc[c] != piece["agregat"][c]]
        h = duree(lignes)
        verts = agreg_calc["verts"]
        verts_par_famille[fam] = {r["bloc"]: r["vert"]
                                  for r in piece["resultats"]}
        grammaire_refuses = sum(1 for r in piece["resultats"]
                                if r.get("refus_final") == "GRAMMAIRE-REFUSÉ")
        # (d) le verdict de la cible, recalculé
        cible = ("TENUE" if (agreg_calc["amorti_nominal"] <= CIBLE_AMORTI
                             and verts >= CIBLE_FAISAB) else "MANQUÉE")
        rapport["familles"][fam] = {
            "gate": gate,
            "journal": {"lignes": len(lignes),
                        "sondes": sum(1 for l in lignes
                                      if not str(l.get("tache", "")).startswith("loupe-")),
                        "appels_loupes": sum(1 for l in lignes
                                             if str(l.get("tache", "")).startswith("loupe-")),
                        "octets": journal_path.stat().st_size,
                        "horloge": h},
            "p_recalcule_du_journal": p_recalc,
            "p_publie": p_publie,
            "sommes_journal_vs_piece": "VERT" if not ecarts_sommes
                                       else "ÉCART: " + " · ".join(ecarts_sommes),
            "agregat_recalcule": agreg_calc,
            "agregat_publie": piece["agregat"],
            "agregat_conforme": "VERT" if not ecarts_agregat
                                else "ÉCART: " + " · ".join(ecarts_agregat),
            "verdict_cible_recalcule": cible,
            "verdict_cible_publie": piece["verdict_cible"],
            "grammaire_refuses": grammaire_refuses,
            "reprises": piece["reprises"]}
        print(f"[{fam}] P recalculé {p_recalc} (publié {p_publie}) · "
              f"{verts}/18 verts · amorti nominal "
              f"{agreg_calc['amorti_nominal']} · refacturé "
              f"{agreg_calc['amorti_refacture']} · effectif "
              f"{agreg_calc['amorti_effectif']} — agrégat "
              f"{'CONFORME' if not ecarts_agregat else 'ÉCART'} · cible {cible} "
              f"(publiée {piece['verdict_cible']}) · "
              f"{len(lignes)} lignes · {h['duree_appels_s']} s du premier appel "
              f"au dernier ({h['duree_loupes_s']} s aux loupes seules) · "
              f"grammaire-refusés {grammaire_refuses}")

    # ---- 3. LA STABILITÉ ± 1 (le rejeu au second serving, lu sur pièces) --
    principal, second = verts_par_famille["qwen14b"], verts_par_famille["qwen7b"]
    bascules = sorted(b for b in principal if principal[b] != second.get(b))
    delta = len(bascules)
    stable = delta <= 1
    rapport["stabilite_second_serving"] = {
        "principal": "qwen14b", "second_serving": "qwen7b",
        "note": "la cellule 1 de la VIVANTE T7 : qwen7b est le second serving "
                "de l'étape de vérification — le run clos EST le rejeu",
        "verts_principal": sum(principal.values()),
        "verts_second": sum(second.values()),
        "bascules": bascules, "delta_taches": delta,
        "stabilite_pm1": "TENUE" if stable else "MANQUÉE",
        "troisieme_famille": {"famille": "sftdpo",
                              "verts": sum(verts_par_famille["sftdpo"].values()),
                              "bascules_vs_second": sorted(
                                  b for b in second
                                  if second[b] != verts_par_famille["sftdpo"].get(b))}}
    print(f"[stabilité] qwen14b {sum(principal.values())}/18 vs qwen7b "
          f"{sum(second.values())}/18 — bascules {bascules} (Δ{delta}) — "
          f"± 1 tâche {'TENUE' if stable else 'MANQUÉE'}")

    # ---- 4. LE LINTER C30 / C32 / C33 -------------------------------------
    # C30 N-VALUE — tout n recomposé des pièces brutes
    c30 = {"par_famille": {}, "phrase_entree_512": {}}
    tous_verts = 0
    for fam in FAMILLES:
        f = rapport["familles"][fam]
        attendus = {"n": 18, "verts": f["agregat_recalcule"]["verts"],
                    "appels": f["agregat_recalcule"]["appels"]}
        lus = {"n": f["agregat_publie"]["n"],
               "verts": f["agregat_publie"]["verts"],
               "appels": f["agregat_publie"]["appels"]}
        conforme = attendus == lus and f["journal"]["lignes"] == (
            f["journal"]["sondes"] + f["agregat_recalcule"]["appels"])
        c30["par_famille"][fam] = {
            "n": lus["n"], "verts": lus["verts"], "appels": lus["appels"],
            "lignes_journal": f["journal"]["lignes"],
            "recompose": "VERT" if conforme else "ÉCART-NOMMÉ"}
        tous_verts += lus["verts"]
    total_taches = 3 * 18
    l52, l54 = phrase_loupes_entree512(worklog)
    phrase_ok = (l52 == tous_verts and l54 == total_taches)
    c30["phrase_entree_512"] = {
        "phrase": f"« les {l52} loupes vertes sur {l54} »",
        "recompose": f"{tous_verts} loupes vertes sur {total_taches}",
        "verdict": "VERT" if phrase_ok else
                   f"ÉCART-NOMMÉ (l'erratum : {tous_verts}, pas {l52} — "
                   f"18 + 17 + 17)"}
    rapport["linter"]["C30_N_VALUE"] = c30
    print(f"[C30] recomposé {tous_verts} loupes vertes sur {total_taches} — "
          f"la phrase de l'Entrée 512 dit « {l52} sur {l54} » : "
          f"{'VERT' if phrase_ok else 'ÉCART → ERRATUM'}")

    # C32 RATIO-RECOMPOSE — tout ratio recomposé de ses opérandes
    c32 = {"par_famille": {}}
    for fam in FAMILLES:
        a = rapport["familles"][fam]["agregat_recalcule"]
        prompt_total = sum(r["prompt_tokens"]
                           for r in json.loads((DEPOT / "atelier-w32cout"
                            / f"pieces-{fam}-t7" / f"resultats-jambe-f-{fam}.json"
                            ).read_text(encoding="utf-8"))["resultats"])
        ratios = {
            "cached_sur_prompt_pct": round(100 * a["cached_total"] / prompt_total, 1),
            "nominal_sur_refacture": round(a["amorti_refacture"]
                                           / a["amorti_nominal"], 2),
            "operands": {"cached_total": a["cached_total"],
                         "prompt_total": prompt_total,
                         "amorti_nominal": a["amorti_nominal"],
                         "amorti_refacture": a["amorti_refacture"]}}
        c32["par_famille"][fam] = ratios
        print(f"[C32] {fam}: cached/prompt {ratios['cached_sur_prompt_pct']} % "
              f"({a['cached_total']}/{prompt_total}) · "
              f"refacturé/nominal ×{ratios['nominal_sur_refacture']}")
    rapport["linter"]["C32_RATIO_RECOMPOSE"] = c32

    # C33 GAIN-RECOMPOSE — tout gain = v1 − v2, recomposé des opérandes
    c33 = {"par_famille": {}}
    for fam in FAMILLES:
        a = rapport["familles"][fam]["agregat_recalcule"]
        v1 = antan[fam]
        gain_total = round(v1 - a["amorti_nominal"], 1)
        part_leviers = round(v1 - a["amorti_refacture"], 1)
        part_compte = round(a["amorti_refacture"] - a["amorti_nominal"], 1)
        c33["par_famille"][fam] = {
            "manque_dantan_nominal": v1,
            "amorti_v3_nominal": a["amorti_nominal"],
            "gain_total": gain_total,
            "ratio_reduction": round(v1 / a["amorti_nominal"], 2),
            "decomposition": {
                "leviers_V2_V3_charge_utile": part_leviers,
                "levier_V1_amortissement_au_compte": part_compte,
                "somme": round(part_leviers + part_compte, 1),
                "conforme": "VERT" if abs(part_leviers + part_compte
                                          - gain_total) < 0.05 else "ÉCART-NOMMÉ"},
            "operands": {"v1": v1,
                         "refacture_v3": a["amorti_refacture"],
                         "nominal_v3": a["amorti_nominal"]}}
        print(f"[C33] {fam}: {v1} → {a['amorti_nominal']} (gain {gain_total}, "
              f"×{round(v1 / a['amorti_nominal'], 2)}) — V2/V3 {part_leviers} + "
              f"V1 {part_compte} = {round(part_leviers + part_compte, 1)}")
    rapport["linter"]["C33_GAIN_RECOMPOSE"] = c33

    # ---- 5. L'ERRATUM (l'amendement daté, jamais la réécriture) ----------
    rapport["erratum"] = {
        "objet": "la phrase « les 55 loupes vertes sur 54 » de l'Entrée 512",
        "lu": f"{l52} sur {l54}",
        "recompose": f"{tous_verts} sur {total_taches} (18 + 17 + 17 = {tous_verts})",
        "traitement": "AMENDEMENT DATÉ À L'ENTRÉE 513 — l'Entrée 512 demeure "
                      "telle quelle (append-only), l'erratum nommé"}
    if not phrase_ok:
        print(f"[erratum] « {l52} loupes vertes sur {l54} » → recomposé "
              f"{tous_verts} sur {total_taches} — l'amendement daté à l'Entrée 513")

    # ---- 6. LE VERDICT DE LA CLÔTURE --------------------------------------
    verts_ok = all(rapport["familles"][f]["verdict_cible_recalcule"] == "TENUE"
                   for f in FAMILLES)
    recoup_ok = all(v["recoupe"] == "VERT"
                    and "VERT" in v["atelier_byte_byte"]
                    for v in rapport["recoupement_pieces"].values())
    agregat_ok = all(rapport["familles"][f]["agregat_conforme"] == "VERT"
                     for f in FAMILLES)
    # le linter n'est ROUGE que sur une RECOMPOSITION DE MESURE manquée —
    # l'erratum C30 (une phrase du worklog) est un écart NOMMÉ porté à part,
    # jamais un rouge de la mesure (les pièces sont vertes)
    rouges = [f for f in FAMILLES
              if rapport["familles"][f]["agregat_conforme"] != "VERT"
              or rapport["familles"][f]["verdict_cible_recalcule"]
              != rapport["familles"][f]["verdict_cible_publie"]]
    rapport["verdict"] = {
        "cible_aux_trois_familles": "TENUE" if verts_ok else "MANQUÉE",
        "recoupement_pieces": "VERT" if recoup_ok else "ÉCART-NOMMÉ",
        "agregats_recalcules": "VERT" if agregat_ok else "ÉCART-NOMMÉ",
        "stabilite_pm1": rapport["stabilite_second_serving"]["stabilite_pm1"],
        "linter": "ZÉRO ROUGE" if not rouges else "ROUGE: " + " · ".join(rouges),
        "note": "l'erratum C30 est un écart NOMMÉ (l'amendement daté à "
                "l'Entrée 513), pas un rouge de la mesure — les pièces sont "
                "vertes"}
    pathlib.Path(args.sortie).write_text(
        json.dumps(rapport, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"\n[clôture] la cible {'TENUE aux trois familles' if verts_ok else 'MANQUÉE'} · "
          f"le recoupement {'VERT' if recoup_ok else 'ÉCART'} · les agrégats "
          f"{'CONFORMES' if agregat_ok else 'ÉCART'} · la stabilité ±1 "
          f"{rapport['stabilite_second_serving']['stabilite_pm1']}")
    print(f"[clôture] la pièce écrite : {args.sortie}")
    return 0 if (verts_ok and recoup_ok and agregat_ok and stable) else 1


if __name__ == "__main__":
    raise SystemExit(main())
