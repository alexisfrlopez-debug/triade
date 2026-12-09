#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""adjudicateur_canaux.py — L'ADJUDICATEUR MATÉRIEL RÉUTILISABLE DE LA
CONSTANCE TEMPORELLE (P5, la vague 37 « Débusquage », le chantier CH-11).

LA RÈGLE GELÉE : REGLE-JUGEMENT-P5.txt (l'extension de la règle W36 —
REGLE-JUGEMENT.txt du kit dudect l4nnwqlld : la statistique de Welch, le seuil
|t| > 5, la médiane par cellule et le fail-closed y demeurent MOT POUR MOT ;
le présent y AJOUTE le témoin positif inéliminable, TOST, Holm, et la
RÉUTILISABILITÉ : les cibles vivent au MANIFESTE, plus dans le code).

LA RÉUTILISABILITÉ (ce que P5 apporte au socle W36) :
  - les CIBLES sont QUELCONQUES, déclarées au manifeste-campagne.json ;
  - le journal d'un run peut porter LES LIGNES DE PLUSIEURS CIBLES (le format
    du mesureur scellé dudect_v150, qui écrit toutes ses cibles dans un seul
    csv) : l'adjudicateur FILTRE les lignes de SA cible et exige N lignes
    « fixe » et N « aleatoire » pour elle — le journal mono-cible du W36
    demeure admis (les deux conventions cohabitent, la vraie portabilité) ;
  - le TÉMOIN POSITIF est INÉLIMINABLE : une campagne sans témoin qui tire
    PARTOUT ne rend AUCUN verdict (TÉMOIN-ABSENT / TÉMOIN-MUET, § 2).

LES COUCHES (gelées) :
  1. WELCH + MÉDIANE (W36 inchangé) : t = (m_fixe − m_aléa)/sqrt(v_f/N + v_a/N)
     recalculé depuis les cycles bruts ; par cellule (machine × cible × N) la
     MÉDIANE des t des n ≥ 10 runs ; |médiane| > 5 → la cellule est À
     DIVERGENCE AU SEUIL ;
  2. TOST (l'équivalence bornée) : la marge Δ = 1,0 % du MÉDIAN DES CYCLES DU
     RUN ; par run t_plus = (d̂+Δ)/SE contre H0 : d ≤ −Δ et t_moins =
     (d̂−Δ)/SE contre H0 : d ≥ +Δ, les p unilatéraux à ν degrés libertés
     (Welch–Satterthwaite) ; la cellule est BORNÉE si les MÉDIANES des p_plus
     ET des p_moins < α_TOST = 0,005 ;
  3. HOLM (la garde de multiplicité) : la famille = les cellules des cibles
     NON témoins ; par cellule p = la MÉDIANE des p bilatéraux des runs ;
     Holm step-down à α_HOLM = 0,01, RENDUE — la décision par cible demeure
     la règle de médiane (une divergence non confirmée par Holm se publie
     AVEC LES DEUX LIGNES, jamais fusionnées) ;
  4. LE TÉMOIN POSITIF : TOUTES ses cellules doivent tirer (|médiane| > 5) —
     sinon la campagne ENTIÈRE est refusée : l'instrument serait sourd.

LA RÈGLE DE FER (W36 reconduite) : tout run manquant, tout journal incomplet,
tout témoin machine muet = le protocole REFUSÉ — la complétude se valide AVANT
TOUT CALCUL (c'est écrit dans l'ORDRE du code).

Usage :
  python3 adjudicateur_canaux.py <racine>     (l'adjudication réelle)
  python3 adjudicateur_canaux.py --selftest   (la batterie de falsification
                                               sur arbres SYNTHÉTIQUES —
                                               jamais des mesures réelles)

Sortie : 0 = verdict rendu (le code ne dit JAMAIS « temps constant prouvé ») ;
2 = REFUS nommé. stdlib Python seule — le module voyage.
"""

from __future__ import annotations

import csv
import json
import math
import os
import re
import statistics
import sys
import tempfile
import time

# --- les constantes GELÉES (REGLE-JUGEMENT-P5.txt) ------------------------------

NS_GELÉS = [60, 200, 400]
N_RUNS_MIN = 10
SEUIL_T = 5.0
MARGE_REL = 0.01          # Δ = 1,0 % du médian des cycles du run
ALPHA_TOST = 0.005
ALPHA_HOLM = 0.01

MOTIF_TEMOIN_CPU = re.compile(r"(?i)^\s*empreinte\s*cpu\s*:", re.M)
MOTIF_TEMOIN_FREQ = re.compile(r"(?i)^\s*fr[ée]quence\s*:", re.M)
MOTIF_RUN = re.compile(r"^run(\d+)$")
MOTIF_JOURNAL = re.compile(r"^journal-dudect-.*\.csv$")


# --- la loi de Student (stdlib pure — la bêta incomplète régularisée) ------------

def _betacf(a: float, b: float, x: float) -> float:
    """La fraction continue de la fonction bêta (Lentz, précision 3e-7)."""
    ITMAX, EPS, FPMIN = 200, 3e-9, 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    if abs(d) < FPMIN:
        d = FPMIN
    d = 1.0 / d
    h = d
    for m in range(1, ITMAX + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < FPMIN:
            d = FPMIN
        c = 1.0 + aa / c
        if abs(c) < FPMIN:
            c = FPMIN
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < EPS:
            break
    return h


def _betainc(a: float, b: float, x: float) -> float:
    """La bêta incomplète régularisée I_x(a, b)."""
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = (math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
             + a * math.log(x) + b * math.log(1.0 - x))
    if x < (a + 1.0) / (a + b + 2.0):
        return math.exp(lbeta) * _betacf(a, b, x) / a
    return 1.0 - math.exp(lbeta) * _betacf(b, a, 1.0 - x) / b


def p_t_bilateral(t: float, nu: float) -> float:
    """La p bilatérale de Student : p = I_{ν/(ν+t²)}(ν/2, 1/2)."""
    if nu <= 0:
        return 1.0
    if t == 0.0:
        return 1.0
    x = nu / (nu + t * t)
    return _betainc(nu / 2.0, 0.5, x)


def p_t_unilatérale_droite(t: float, nu: float) -> float:
    """P(T_ν ≥ t)."""
    if t == 0.0:
        return 0.5
    if t > 0:
        return 0.5 * p_t_bilateral(t, nu)
    return 1.0 - 0.5 * p_t_bilateral(-t, nu)


def p_t_unilatérale_gauche(t: float, nu: float) -> float:
    """P(T_ν ≤ t)."""
    return p_t_unilatérale_droite(-t, nu)


def holm(pvals: list[float], alpha: float) -> list[float]:
    """HOLM step-down : retour les p AJUSTÉS (monotones, plafonnés à 1).
    Une cellule est significative si son p ajusté < alpha."""
    m = len(pvals)
    ordre = sorted(range(m), key=lambda i: pvals[i])
    ajustes = [0.0] * m
    maximum = 0.0
    for rang, i in enumerate(ordre):
        val = min(1.0, (m - rang) * pvals[i])
        maximum = max(maximum, val)
        ajustes[i] = maximum
    return ajustes


# --- la statistique par run (le t de Welch, recalculé depuis les cycles) ---------

def stats_run(fixe: list[int], alea: list[int]) -> dict:
    """Par run : d̂, SE, ν (Welch–Satterthwaite), t, p bilatéral, la marge Δ,
    et les DEUX p unilatéraux de TOST. Les cycles bruts SEULS font foi."""
    n1, n2 = len(fixe), len(alea)
    m1, m2 = statistics.fmean(fixe), statistics.fmean(alea)
    v1 = statistics.variance(fixe) if n1 > 1 else 0.0
    v2 = statistics.variance(alea) if n2 > 1 else 0.0
    se = math.sqrt(v1 / n1 + v2 / n2)
    d = m1 - m2
    delta = MARGE_REL * statistics.median(fixe + alea)
    if se > 0.0:
        nu = (v1 / n1 + v2 / n2) ** 2 / (
            (v1 / n1) ** 2 / (n1 - 1) + (v2 / n2) ** 2 / (n2 - 1)) \
            if (v1 + v2) > 0 else float(n1 + n2 - 2)
        t = d / se
        p_bi = p_t_bilateral(t, nu)
        if delta > 0.0:
            p_plus = p_t_unilatérale_droite((d + delta) / se, nu)
            p_moins = p_t_unilatérale_gauche((d - delta) / se, nu)
        else:  # marge nulle : l'équivalence ne peut s'établir
            p_plus, p_moins = 1.0, 1.0
    else:  # variance nulle aux deux classes : t = 0 par construction (W36)
        nu, t, p_bi = float(n1 + n2 - 2), 0.0, 1.0
        p_plus, p_moins = (0.0, 0.0) if (delta > 0.0 and abs(d) < delta) else (1.0, 1.0)
    return {"d": d, "se": se, "nu": nu, "t": t, "p_bi": p_bi, "delta": delta,
            "p_plus": p_plus, "p_moins": p_moins}


# --- la lecture d'un journal (fail-closed sur la forme ; le format multi-cibles
#     du mesureur scellé ADMIS : seules les lignes de LA cible comptent) ----------

def lire_journal(chemin: str, cible: str, n_attendu: int):
    """Retour (cycles_fixe, cycles_alea) pour LA cible — REFUS nommé si le
    journal est incomplet POUR ELLE : le compte de classes, les cycles absents
    ou non entiers, la cible absente (un run sans lignes de la cible est un
    run manquant)."""
    fixes, aleas = [], []
    with open(chemin, newline="", encoding="utf-8") as f:
        lecteur = csv.DictReader(f)
        champs = lecteur.fieldnames or []
        if not {"cible", "classe", "cycles"} <= set(champs):
            raise ValueError(f"{chemin} : colonnes {champs} — le journal "
                             "n'est pas celui du mesureur scellé")
        for ligne in lecteur:
            if ligne["cible"] != cible:
                continue  # le format multi-cibles : les lignes d'autrui
                # n'existent pas pour la cellule adjugée
            try:
                cyc = int(ligne["cycles"])
            except (TypeError, ValueError):
                raise ValueError(f"{chemin} : cycles illisibles à la ligne "
                                 f"{lecteur.line_num}")
            if ligne["classe"] == "fixe":
                fixes.append(cyc)
            elif ligne["classe"] == "aleatoire":
                aleas.append(cyc)
            else:
                raise ValueError(f"{chemin} : classe {ligne['classe']!r} "
                                 "inconnue (fixe/aleatoire attendues)")
    if len(fixes) != n_attendu or len(aleas) != n_attendu:
        raise ValueError(f"{chemin} : {len(fixes)} fixes / {len(aleas)} "
                         f"aléatoires pour {cible} — {n_attendu} attendus de "
                         "chaque : journal INCOMPLET pour la cible "
                         "(un run tronqué est un manque)")
    return fixes, aleas


# --- LE MANIFESTE (la réutilisabilité : les cibles vivent ici) -------------------

def valider_manifeste(racine: str) -> dict:
    """Le manifeste-campagne.json : les cibles QUELCONQUES, LE témoin positif.
    GELS imposés : ≥ 2 machines découvertes, les TROIS N {60, 200, 400},
    n ≥ 10, EXACTEMENT UN témoin déclaré ET présent aux cibles."""
    chemin = os.path.join(racine, "manifeste-campagne.json")
    if not os.path.isfile(chemin):
        raise ValueError("MANIFESTE-INVALIDE — manifeste-campagne.json "
                         "ABSENT à la racine de la campagne (les cibles et "
                         "le témoin positif s'y déclarent — la règle § 1)")
    try:
        manifeste = json.load(open(chemin, encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        raise ValueError(f"MANIFESTE-INVALIDE — illisible : {exc}")
    for clef in ("cibles", "temoin_positif"):
        if clef not in manifeste:
            raise ValueError(f"MANIFESTE-INVALIDE — la clef « {clef} » "
                             "manque (cibles, temoin_positif — la règle § 1)")
    cibles = manifeste["cibles"]
    temoin = manifeste["temoin_positif"]
    if not isinstance(cibles, list) or not cibles or len(set(cibles)) != len(cibles):
        raise ValueError("MANIFESTE-INVALIDE — cibles : une liste non vide "
                         "sans doublon")
    if not isinstance(temoin, str) or temoin not in cibles:
        raise ValueError("MANIFESTE-INVALIDE — le témoin positif "
                         f"« {temoin!r} » n'est pas aux cibles déclarées")
    if cibles.count(temoin) != 1:
        raise ValueError("MANIFESTE-INVALIDE — EXACTEMENT UN témoin positif "
                         "(le contrôle n'est pas une liste)")
    ns = manifeste.get("Ns", NS_GELÉS)
    if list(ns) != NS_GELÉS:
        raise ValueError(f"MANIFESTE-INVALIDE — les N {ns} : les TROIS N "
                         f"{NS_GELÉS} sont GELÉS (la règle § 1)")
    n_min = manifeste.get("n_min", N_RUNS_MIN)
    if not isinstance(n_min, int) or n_min < N_RUNS_MIN:
        raise ValueError(f"MANIFESTE-INVALIDE — n_min = {n_min} : le plancher "
                         f"n ≥ {N_RUNS_MIN} est GELÉ (davantage admis, "
                         "jamais moins)")
    manifeste["n_min"] = n_min
    manifeste["Ns"] = list(NS_GELÉS)
    return manifeste


# --- LA COMPLÉTUDE AVANT TOUT CALCUL (la règle de fer W36 + le témoin) -----------

def valider_completude(racine: str):
    """Retour (arbre, manques) — l'arbre n'est retourné que si manques est
    vide ; AUCUN calcul n'a lieu ici, la validation EST la fonction."""
    manques = []
    if not os.path.isdir(racine):
        return None, [f"le répertoire {racine} n'existe pas"]
    try:
        manifeste = valider_manifeste(racine)
    except ValueError as exc:
        return None, [str(exc)]
    cibles, temoin = manifeste["cibles"], manifeste["temoin_positif"]

    temoins_machine = {}
    for nom in sorted(os.listdir(racine)):
        chemin = os.path.join(racine, nom)
        m = re.match(r"^temoin-machine-(.+)\.txt$", nom)
        if m and os.path.isfile(chemin):
            texte = open(chemin, encoding="utf-8", errors="replace").read()
            if not MOTIF_TEMOIN_CPU.search(texte):
                manques.append(f"{nom} : l'EMPREINTE CPU manque (témoin muet)")
            if not MOTIF_TEMOIN_FREQ.search(texte):
                manques.append(f"{nom} : la FRÉQUENCE manque (témoin muet)")
            temoins_machine[m.group(1)] = chemin
    machines = []
    for nom in sorted(os.listdir(racine)):
        chemin = os.path.join(racine, nom)
        if re.match(r"^machine-(.+)$", nom) and os.path.isdir(chemin):
            machines.append((nom.split("-", 1)[1], chemin))
    if len(machines) < 2:
        manques.append(f"{len(machines)} machine(s) trouvée(s) — le protocole "
                       "exige ≥ 2 machines (machine-A/, machine-B/…)")
    for mid, _ in machines:
        if mid not in temoins_machine:
            manques.append(f"machine-{mid} : runs/temoin-machine-{mid}.txt "
                           "ABSENT (l'empreinte CPU et la fréquence exigées)")
    for mid, chemin_machine in machines:
        for cible in cibles:
            chemin_cible = os.path.join(chemin_machine, cible)
            if not os.path.isdir(chemin_cible):
                manques.append(f"machine-{mid}/{cible}/ : ABSENT")
                continue
            for n in NS_GELÉS:
                chemin_n = os.path.join(chemin_cible, f"N{n}")
                if not os.path.isdir(chemin_n):
                    manques.append(f"machine-{mid}/{cible}/N{n}/ : ABSENT")
                    continue
                vus = set()
                for nom_run in sorted(os.listdir(chemin_n)):
                    chemin_run = os.path.join(chemin_n, nom_run)
                    m = MOTIF_RUN.match(nom_run)
                    if not m or not os.path.isdir(chemin_run):
                        manques.append(f"machine-{mid}/{cible}/N{n}/{nom_run} : "
                                       "pas un dossier run<NN> — l'arborescence "
                                       "exigée (le manifeste et la règle § 1)")
                        continue
                    vus.add(int(m.group(1)))
                    journaux = [j for j in sorted(os.listdir(chemin_run))
                                if MOTIF_JOURNAL.match(j)]
                    if not journaux:
                        manques.append(f"machine-{mid}/{cible}/N{n}/{nom_run} : "
                                       "AUCUN journal-dudect-*.csv — run manquant")
                        continue
                    if len(journaux) > 1:
                        manques.append(f"machine-{mid}/{cible}/N{n}/{nom_run} : "
                                       f"{len(journaux)} journaux — UN par run")
                        continue
                    try:
                        lire_journal(os.path.join(chemin_run, journaux[0]),
                                     cible, n)
                    except ValueError as exc:
                        manques.append(str(exc))
                if len(vus) < manifeste["n_min"]:
                    manques.append(f"machine-{mid}/{cible}/N{n} : "
                                   f"{len(vus)} run(s) valide(s) — "
                                   f"{manifeste['n_min']} exigés (n ≥ 10, gelé)")
                attendus = set(range(1, manifeste["n_min"] + 1))
                trous = sorted(attendus - vus)
                if trous:
                    manques.append(f"machine-{mid}/{cible}/N{n} : run(s) "
                                   f"manquant(s) {['run%02d' % t for t in trous]}")
    if manques:
        return None, manques
    return (manifeste, temoins_machine, machines), []


# --- l'adjudication (seulement sur un arbre COMPLET ; le témoin AVANT tout
#     verdict — l'instrument sourd ne rend RIEN) ----------------------------------

def adjudiquer(racine: str):
    arbre, manques = valider_completude(racine)
    if manques:
        raise RuntimeError("AGRÉGAT IMPOSSIBLE — la complétude a refusé : "
                           + " ; ".join(manques[:5]))
    manifeste, temoins_machine, machines = arbre
    cibles, temoin = manifeste["cibles"], manifeste["temoin_positif"]

    cellules = {}
    for mid, chemin_machine in machines:
        for cible in cibles:
            for n in NS_GELÉS:
                chemin_n = os.path.join(chemin_machine, cible, f"N{n}")
                ts, p_bis, p_pluss, p_moinss, deltas = [], [], [], [], []
                for nom_run in sorted(os.listdir(chemin_n)):
                    chemin_run = os.path.join(chemin_n, nom_run)
                    if not (MOTIF_RUN.match(nom_run) and os.path.isdir(chemin_run)):
                        continue
                    journal = next(j for j in os.listdir(chemin_run)
                                   if MOTIF_JOURNAL.match(j))
                    fixe, alea = lire_journal(
                        os.path.join(chemin_run, journal), cible, n)
                    s = stats_run(fixe, alea)
                    ts.append(s["t"])
                    p_bis.append(s["p_bi"])
                    p_pluss.append(s["p_plus"])
                    p_moinss.append(s["p_moins"])
                    deltas.append(s["delta"])
                med_t = statistics.median(ts)
                cellules[(mid, cible, n)] = {
                    "n": len(ts), "median_t": med_t,
                    "divergente": abs(med_t) > SEUIL_T,
                    "p_holm_brut": statistics.median(p_bis),
                    "p_plus_med": statistics.median(p_pluss),
                    "p_moins_med": statistics.median(p_moinss),
                    "bornee": (statistics.median(p_pluss) < ALPHA_TOST
                               and statistics.median(p_moinss) < ALPHA_TOST),
                }

    # LE TÉMOIN POSITIF INÉLIMINABLE — AVANT TOUT VERDICT : une seule cellule
    # du témoin sans divergence = l'instrument est sourd = LA CAMPAGNE ENTIÈRE
    # REFUSÉE, aucun verdict sur aucune cible (la règle § 2).
    muets = [(mid, n) for mid, _ in machines for n in NS_GELÉS
             if not cellules[(mid, temoin, n)]["divergente"]]
    if muets:
        raise RuntimeError(
            "TÉMOIN-MUET — la campagne ENTIÈRE est REFUSÉE : le témoin "
            f"positif « {temoin} » ne tire pas sur "
            + ", ".join(f"machine-{mid}/N{n}" for mid, n in muets)
            + " — l'instrument serait SOURD là (tout « sans divergence » "
              "serait sans valeur) ; vérifier la chaîne de mesure AVANT de "
              "relancer, jamais d'agrégat sur une campagne au témoin muet")

    # HOLM sur la famille des cibles NON témoins (un contrôle n'est pas une
    # mesure — la règle § 5)
    famille = [(mid, cible, n) for mid, _ in machines
               for cible in cibles if cible != temoin for n in NS_GELÉS]
    ajustes = holm([cellules[c]["p_holm_brut"] for c in famille], ALPHA_HOLM)
    for clef, p_adj in zip(famille, ajustes):
        cellules[clef]["p_holm"] = p_adj
        cellules[clef]["holm_significative"] = p_adj < ALPHA_HOLM

    decisions = {}
    for cible in cibles:
        cellules_c = [cellules[(mid, cible, n)] for mid, _ in machines
                      for n in NS_GELÉS]
        divergente = any(c["divergente"] for c in cellules_c)
        toutes_bornees = all(c["bornee"] for c in cellules_c)
        if cible == temoin:
            decisions[cible] = ("LE TÉMOIN POSITIF — tire sur TOUTES ses "
                                "cellules (l'instrument est vivant, la "
                                "campagne est adjudicable)")
        elif divergente:
            holm_confirme = all(c["holm_significative"] for c in cellules_c
                                if c["divergente"])
            decisions[cible] = ("À DIVERGENCE AU SEUIL (au moins une cellule "
                                "machine×N au-dessus de |t|>5 — consigné tel "
                                "quel)"
                                + (" ; Holm CONFIRME les cellules divergentes"
                                   if holm_confirme else
                                   " ; Holm NON — les cellules divergentes "
                                   "publiées AVEC LES DEUX LIGNES (la règle "
                                   "de médiane décide, Holm se rend à côté, "
                                   "jamais fusionnées)"))
        else:
            decisions[cible] = ("SANS divergence au seuil sur ces "
                                "échantillons, ces machines (n ≥ 10 par "
                                "cellule, ≥ 2 machines, 3 N)"
                                + (" — BORNÉE à la marge Δ = 1,0 % du médian "
                                   "des cycles sur TOUTES ses cellules (TOST)"
                                   if toutes_bornees else
                                   " — NON bornée à Δ sur au moins une "
                                   "cellule (consigné tel quel)")
                                + " — jamais « temps constant prouvé »")
    return {"manifeste": manifeste, "temoins_machine": temoins_machine,
            "machines": machines, "cellules": cellules,
            "famille": famille, "decisions": decisions}


def rendre(verdict: dict, racine: str):
    manifeste = verdict["manifeste"]
    cibles, temoin = manifeste["cibles"], manifeste["temoin_positif"]
    lignes = [
        "VERDICT CANAUX AUXILIAIRES — L'ADJUDICATION MATÉRIELLE (fail-closed, "
        "P5 CH-11, " + time.strftime("%Y-%m-%d %H:%M:%S") + ")",
        f"source : {racine} — complétude VALIDÉE AVANT TOUT CALCUL "
        f"({len(verdict['machines'])} machines × {len(cibles)} cibles × "
        f"{len(NS_GELÉS)} N × n ≥ {manifeste['n_min']} runs) ; "
        f"le témoin positif : {temoin}",
        "",
    ]
    for mid, _ in verdict["machines"]:
        lignes.append(f"machine {mid} : témoin "
                      f"{verdict['temoins_machine'][mid]} (l'empreinte CPU et "
                      "la fréquence consignées, relues)")
    lignes.append("")
    for cible in cibles:
        lignes.append(f"--- {cible}"
                      + (" (LE TÉMOIN POSITIF)" if cible == temoin else "") + " ---")
        for mid, _ in verdict["machines"]:
            for n in NS_GELÉS:
                c = verdict["cellules"][(mid, cible, n)]
                if cible == temoin:
                    lignes.append(f"  machine-{mid} N={n} : médiane t = "
                                  f"{c['median_t']:+.2f} sur {c['n']} runs — "
                                  f"{'TIRE' if c['divergente'] else 'MUET'}")
                else:
                    lignes.append(
                        f"  machine-{mid} N={n} : médiane t = "
                        f"{c['median_t']:+.2f} sur {c['n']} runs — "
                        f"{'À DIVERGENCE' if c['divergente'] else 'sans divergence'}"
                        f" ; TOST {'BORNÉE à Δ' if c['bornee'] else 'non bornée'}"
                        f" ; Holm p_adj = {c['p_holm']:.3g}"
                        f"{' (significative)' if c['holm_significative'] else ''}")
        lignes.append(f"  DÉCISION : {verdict['decisions'][cible]}")
    lignes += [
        "",
        "frontière (C43) : dudect est un OUTIL DE DÉTECTION, pas une preuve "
        "d'exploitabilité ; les canaux de cache et de puissance demeurent "
        "hors périmètre ; « sans divergence au seuil » et « bornée à Δ » ne "
        "sont JAMAIS « temps constant prouvé » ; le canal structurel "
        "(canal_structurel.py) se lit ENSEMBLE avec le présent, jamais "
        "l'un pour l'autre.",
    ]
    texte = "\n".join(lignes) + "\n"
    chemin = os.path.join(racine, "verdit-canaux-%d.txt" % int(time.time()))
    with open(chemin, "w", encoding="utf-8") as f:
        f.write(texte)
    return chemin, texte


# --- la batterie de falsification (la loi 8 — arbres SYNTHÉTIQUES) ---------------

def _ecrire_journal(chemin: str, cible: str, n: int, decalage: int, k: int,
                    autres_cibles=()) -> None:
    """Le journal d'un run : le MÊME bruit aux deux classes (t = 0 par
    construction), le décalage construit sur la classe fixe seule. Le format
    multi-cibles du mesureur scellé est exercé : les lignes d'autres cibles
    vivent au même csv (l'adjudicateur doit les IGNORER)."""
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    base = 100000 + 37 * k
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        f.write("cible,classe,iteration,cycles,secondes\n")
        for autre in autres_cibles:  # les lignes d'autrui : hors de la cellule
            for i in range(3):
                f.write(f"{autre},fixe,{i},{90000 + i},0.000001\n")
                f.write(f"{autre},aleatoire,{i},{90000 + i},0.000001\n")
        for i in range(n):
            bruit = (i * 37 + k * 11) % 13
            f.write(f"{cible},fixe,{i},{base + decalage + bruit},0.000001\n")
            f.write(f"{cible},aleatoire,{i},{base + bruit},0.000001\n")


def _fixture(racine: str, decalages: dict, machines=("A", "B"),
             cibles=("cible-propre", "cible-divergente", "temoin-nonconstant"),
             temoin="temoin-nonconstant", manquant=False, manifeste_extra=None):
    """L'arbre synthétique : decalages[(machine, cible, N)] = le décalage
    construit (+1000 : la divergence massive ; +5 : la divergence SOUS LA
    MARGE ; 0 : rien). Le témoin tire PARTOUT par défaut."""
    os.makedirs(racine, exist_ok=True)
    manifeste = {"cibles": list(cibles), "temoin_positif": temoin}
    if manifeste_extra:
        manifeste.update(manifeste_extra)
    with open(os.path.join(racine, "manifeste-campagne.json"), "w",
              encoding="utf-8") as f:
        json.dump(manifeste, f, indent=1, ensure_ascii=False)
    for mid in machines:
        with open(os.path.join(racine, f"temoin-machine-{mid}.txt"), "w",
                  encoding="utf-8") as f:
            f.write(f"temoin machine {mid} (SYNTHÉTIQUE — autotest)\n"
                    f"empreinte CPU : FIXTURE-SYNT-{mid}\n"
                    f"fréquence : 0000 MHz (fixture)\n")
        for cible in cibles:
            for n in NS_GELÉS:
                for k in range(1, N_RUNS_MIN + 1):
                    if manquant and mid == "B" and cible == "cible-propre" \
                            and n == 400 and k == 5:
                        continue
                    dec = decalages.get((mid, cible, n), 0)
                    chemin_run = os.path.join(racine, f"machine-{mid}", cible,
                                              f"N{n}", "run%02d" % k)
                    _ecrire_journal(os.path.join(chemin_run,
                                                 "journal-dudect-fix.csv"),
                                    cible, n, dec, k,
                                    autres_cibles=("cible-hors-cellule",))


def selftest() -> bool:
    ok = True
    print("=== LA BATTERIE DE FALSIFICATION DE L'ADJUDICATEUR (arbres "
          "SYNTHÉTIQUES — jamais des mesures réelles) ===")

    # H0 — LA LOI DE STUDENT (les contrôles croisés scipy, une seule fois) :
    #  l'implémentation stdlib doit rendre les valeurs de référence à 1e-9
    for t, nu, attendu in [(5.0, 118, 2.015151492127236e-06),
                           (2.0, 10, 0.07338803477074039),
                           (1.0, 1, 0.49999999999999956),
                           (3.0, 50, 0.004201703187068245),
                           (0.0, 42, 1.0)]:
        eu = p_t_bilateral(t, nu)
        bon = abs(eu - attendu) < 1e-9
        print(f"  H0 Student t={t:<4} ν={nu:<3} : p={eu:.6g} "
              f"(attendu {attendu:.6g}) -> {'OK' if bon else 'ÉCART'}")
        ok &= bon
    # H0b — HOLM sur le vecteur calculé À LA MAIN :
    p = [0.001, 0.004, 0.03]
    attendu_holm = [0.003, 0.008, 0.03]  # 3×0,001 ; max(3×, 2×0,004) ; max(…, 1×0,03)
    eu = holm(p, 0.01)
    bon = all(abs(a - e) < 1e-12 for a, e in zip(eu, attendu_holm))
    print(f"  H0b Holm main {p} -> ajustés {eu} (attendu {attendu_holm}) -> "
          f"{'OK' if bon else 'ÉCART'}")
    ok &= bon

    avec = tempfile.TemporaryDirectory
    # H1 — L'ARBRE COMPLET : le témoin tire PARTOUT, la divergente ATTRAPÉE,
    #     la propre SANS divergence ET BORNÉE, la multi-cibles IGNORÉE
    decalages = {("A", "cible-divergente", 200): 2000}
    decalages.update({(mid, "temoin-nonconstant", n): 2000
                      for mid in ("A", "B") for n in NS_GELÉS})
    with avec() as tmp:
        racine = os.path.join(tmp, "runs")
        _fixture(racine, decalages)
        arbre, manques = valider_completude(racine)
        bon = arbre is not None and not manques
        print(f"  H1 l'arbre complet (multi-cibles au csv) : complétude "
              f"{'VALIDÉE' if bon else 'REFUSÉE ' + str(manques[:2])} -> "
              f"{'OK' if bon else 'ÉCART'}")
        ok &= bon
        if bon:
            v = adjudiquer(racine)
            cel = v["cellules"]
            bon = cel[("A", "cible-divergente", 200)]["divergente"] \
                and not cel[("A", "cible-divergente", 60)]["divergente"] \
                and not cel[("A", "cible-propre", 400)]["divergente"] \
                and cel[("A", "cible-propre", 400)]["bornee"] \
                and not cel[("A", "cible-divergente", 200)]["bornee"] \
                and all(cel[(mid, "temoin-nonconstant", n)]["divergente"]
                        for mid in ("A", "B") for n in NS_GELÉS)
            print(f"  H1 les couches : divergente 200 {cel[('A', 'cible-divergente', 200)]['median_t']:+.0f} "
                  f"ATTRAPÉE ; propre BORNÉE "
                  f"{cel[('A', 'cible-propre', 400)]['bornee']} ; divergente "
                  f"NON bornée (d = 2Δ > la marge) ; témoin tire 6/6 -> "
                  f"{'OK' if bon else 'ÉCART'}")
            ok &= bon
            bon = "À DIVERGENCE" in v["decisions"]["cible-divergente"] \
                and "BORNÉE" in v["decisions"]["cible-propre"] \
                and "TÉMOIN" in v["decisions"]["temoin-nonconstant"]
            print(f"  H1 les décisions par cible -> {'OK' if bon else 'ÉCART'}")
            ok &= bon
            bon = len(v["famille"]) == 2 * 2 * 3  # 2 machines × 2 non-témoins × 3 N
            print(f"  H1 la famille Holm EXCLUT le témoin : "
                  f"{len(v['famille'])} cellules (12 attendues) -> "
                  f"{'OK' if bon else 'ÉCART'}")
            ok &= bon
    # H2 — UN SEUL RUN MANQUANT : REFUS, AUCUN AGRÉGAT PARTIEL (la règle de
    #     fer W36, rejouée au nouvel instrument)
    with avec() as tmp:
        racine = os.path.join(tmp, "runs")
        _fixture(racine, decalages, manquant=True)
        arbre, manques = valider_completude(racine)
        bon = arbre is None and any("cible-propre/N400" in m and "run05" in m
                                    for m in manques)
        detail = next((m for m in manques if "run05" in m),
                      manques[0] if manques else "aucun manque ?!")
        print(f"  H2 un run manquant : REFUS ({detail[:70]}…) -> "
              f"{'OK' if bon else 'ÉCART'}")
        ok &= bon
        try:
            adjudiquer(racine)
            print("  H2 l'agrégat partiel : CALCULÉ — ÉCART (la règle de fer "
                  "violée)")
            ok = False
        except RuntimeError:
            print("  H2 l'agrégat partiel : IMPOSSIBLE (RuntimeError nommé) -> OK")
    # H3 — LE TÉMOIN MUET : LA CAMPAGNE ENTIÈRE REFUSÉE, AUCUN VERDICT
    #     (une seule cellule du témoin qui ne tire pas = l'instrument sourd)
    decalages_muet = dict(decalages)
    del decalages_muet[("B", "temoin-nonconstant", 200)]
    with avec() as tmp:
        racine = os.path.join(tmp, "runs")
        _fixture(racine, decalages_muet)
        try:
            adjudiquer(racine)
            print("  H3 le témoin muet : UN VERDICT RENDU — ÉCART GRAVE "
                  "(l'instrument sourd devait se taire)")
            ok = False
        except RuntimeError as exc:
            bon = "TÉMOIN-MUET" in str(exc) and "machine-B/N200" in str(exc)
            print(f"  H3 le témoin muet (B/N200 sans divergence) : LA CAMPAGNE "
                  f"ENTIÈRE REFUSÉE ({'TÉMOIN-MUET nommé, la cellule nommée' if bon else 'AUTRE'}) "
                  f"-> {'OK' if bon else 'ÉCART'}")
            ok &= bon
    # H4 — LE TÉMOIN ABSENT AU MANIFESTE : REFUS À LA VALIDATION
    with avec() as tmp:
        racine = os.path.join(tmp, "runs")
        _fixture(racine, decalages,
                 manifeste_extra={"temoin_positif": None})
        arbre, manques = valider_completude(racine)
        bon = arbre is None and any("MANIFESTE-INVALIDE" in m for m in manques)
        print(f"  H4 le témoin absent au manifeste : REFUS "
              f"({'MANIFESTE-INVALIDE nommé' if bon else 'AUTRE'}) -> "
              f"{'OK' if bon else 'ÉCART'}")
        ok &= bon
    # H5 — LA DIVERGENCE SOUS LA MARGE : +5 cycles sur un médian de ~100 069
    #     (Δ ≈ 1000) — la règle de médiane TIRE (t ≈ 7 > 5), TOST BORNE (les
    #     deux couches se publient CÔTE À CÔTE, jamais fusionnées)
    with avec() as tmp:
        racine = os.path.join(tmp, "runs")
        _fixture(racine, {("A", "cible-propre", 60): 5,
                          **{(mid, "temoin-nonconstant", n): 2000
                             for mid in ("A", "B") for n in NS_GELÉS}})
        v = adjudiquer(racine)
        c = v["cellules"][("A", "cible-propre", 60)]
        bon = c["divergente"] and c["bornee"]
        print(f"  H5 la divergence sous la marge (+5 c ≪ Δ) : médiane t = "
              f"{c['median_t']:+.1f} (À DIVERGENCE) ET BORNÉE à Δ "
              f"(TOST) — les deux lignes côte à côte -> "
              f"{'OK' if bon else 'ÉCART'}")
        ok &= bon
    # H6 — LE TÉMOIN MACHINE MUET (sans empreinte CPU) : REFUS AUSSI (W36)
    with avec() as tmp:
        racine = os.path.join(tmp, "runs")
        _fixture(racine, decalages)
        with open(os.path.join(racine, "temoin-machine-B.txt"), "w",
                  encoding="utf-8") as f:
            f.write("temoin muet (la fixture du refus) — rien de consigné\n")
        arbre, manques = valider_completude(racine)
        bon = arbre is None and any("temoin-machine-B" in m for m in manques)
        print(f"  H6 le témoin machine muet : REFUS "
              f"({len(manques)} manque(s) nommé(s)) -> "
              f"{'OK' if bon else 'ÉCART'}")
        ok &= bon
    print(f"[batterie] {'VERT' if ok else 'ROUGE'} — la loi 8 : chaque garde "
          "neuve falsifiée avant d'être déclarée tenante ; le témoin positif "
          "est INÉLIMINABLE, la complétude AVANT TOUT calcul")
    return ok


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        return 0 if selftest() else 2
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    racine = sys.argv[1]
    arbre, manques = valider_completude(racine)
    if manques:
        print("REFUS (fail-closed) — LE PROTOCOLE EST REFUSÉ, AUCUN AGRÉGAT "
              "PARTIEL :")
        for m in manques:
            print(f"  - {m}")
        print(f"({len(manques)} manque(s)) — compléter les runs puis relancer ; "
              "jamais d'agrégat sur ce qui existe.")
        return 2
    try:
        verdict = adjudiquer(racine)
    except RuntimeError as exc:
        print(f"REFUS (fail-closed) — {exc}")
        return 2
    chemin, texte = rendre(verdict, racine)
    print(texte)
    print(f"[sortie] {chemin} — à signer (la grille du kit) et à déposer au "
          "coffre avec runs/ entier.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
