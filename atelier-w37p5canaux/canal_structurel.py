#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""canal_structurel.py — LE CANAL STRUCTUREL DE L'ADJUDICATION TEMPS CONSTANT
(P5, la vague 37 « Débusquage », le chantier CH-11 ; la règle gelée :
REGLE-JUGEMENT-P5.txt § 6 — LE HASH DE TRACE COMPLÈTE, VALEURS JAMAIS HACHÉES).

LE PRINCIPE : ce que le TEMPS ne voit pas, la STRUCTURE le nomme. L'instrument
consomme des TRACES — des journaux de faits au schéma GELÉ de QUATRE types :

    POS <adresse>         une position d'exécution      (STRUCTURELLE)
    RET <nom> <motif>      un retour vérifié             (STRUCTURELLE)
    MES <nom> <empreinte>  une empreinte mesurée         (PORTEUSE DE VALEUR)
    DON <nom> <valeur>     un événement de donnée         (PORTEUSE DE VALEUR)

LE HASH DE TRACE COMPLÈTE : chaque ligne contribue SON TYPE, toujours ; les
lignes structurelles contribuent leur CONTENU ENTIER ; les lignes porteuses de
valeurs contribuent leur type et leur nom, JAMAIS leur contenu — LES VALEURS
NE SONT JAMAIS HACHÉES (un condensé qui avalerait une valeur serait lui-même
un canal de fuite : la règle est absolue, elle est dans l'ORDRE du code).

LA CAMPAGNE (l'arbre exigé) :
    <racine>/
      fixe/trace-*.txt      n ≥ 1 traces au secret FIXE (classe de référence)
      aleatoire/trace-*.txt n ≥ 1 traces aux secrets ALÉATOIRES (chacune son
                            secret — la structure doit être LA MÊME à travers
                            tous les secrets si le code est structurellement
                            constant)

LES VERDICTS (gelés § 6) :
    ÉCART-INTRACLASSE        deux traces d'une même classe divergent — le
                             harnais est non déterministe : la campagne est
                             REFUSÉE (on n'adjudique pas une structure instable) ;
    À DIVERGENCE STRUCTURELLE  le condensé de la classe aléatoire diffère de la
                             classe fixe — LA PREMIÈRE LIGNE DIVERGENTE EST
                             NOMMÉE (la localisation chirurgicale) ;
    SANS DIVERGENCE STRUCTURELLE sur ces traces, ce scénario — AVEC L'ANGLE
                             MORT NOMMÉ : une fuite DE DONNÉES SEULES (même
                             structure, valeurs différentes) est INVISIBLE à
                             ce canal ; c'est la juridiction du canal matériel
                             (adjudicateur_canaux.py) ; les deux verdicts se
                             lisent ENSEMBLE, jamais l'un pour l'autre.

LES REFUS NOMMÉS (fail-closed sur la forme aussi) : CLASSE-ABSENTE, TRACE-VIDE,
TYPE-NON-DÉCLARÉ (une ligne hors les quatre types — le schéma est FERMÉ),
ÉCART-INTRACLASSE.

Usage :
  python3 canal_structurel.py <racine>     (l'adjudication d'une campagne)
  python3 canal_structurel.py --selftest   (la batterie de falsification sur
                                            traces SYNTHÉTIQUES — la loi 8)

Sortie : 0 = verdict rendu ; 2 = REFUS nommé. stdlib Python seule, aucune
dépendance au dépôt — le module voyage (la réutilisabilité).
"""

from __future__ import annotations

import hashlib
import os
import re
import sys
import tempfile

# --- le schéma gelé : les QUATRE types, STRUCTURELLES ou PORTEUSES --------------

TYPES = {
    "POS": "structurelle",   # POS <adresse> — une position d'exécution
    "RET": "structurelle",   # RET <nom> <motif> — un retour vérifié
    "MES": "porteur",        # MES <nom> <empreinte> — une empreinte MESURÉE (valeur)
    "DON": "porteur",        # DON <nom> — un événement de donnée (valeur)
}

MOTIF_LIGNE = re.compile(r"^(POS|RET|MES|DON)\s+(\S+)(?:\s+(.*))?$")


class Refus(ValueError):
    """Un refus nommé du canal structurel (fail-closed)."""


# --- la lecture d'une trace (fail-closed sur la forme) --------------------------

def lire_trace(chemin: str) -> list[tuple[str, str]]:
    """Retour la suite des ÉLÉMENTS STRUCTURELS de la trace — chaque ligne
    devient (type, contribution) où la contribution est :
      - le CONTENU ENTIER de la ligne pour les types structurels (POS, RET) ;
      - le NOM SEUL pour les types porteurs (MES, DON) — LA VALEUR N'EST JAMAIS
        HACHÉE : elle ne franchit jamais cette fonction.
    REFUS nommés : TRACE-VIDE, TYPE-NON-DÉCLARÉ."""
    elements = []
    vide = True
    with open(chemin, encoding="utf-8") as f:
        for numero, ligne in enumerate(f, 1):
            ligne = ligne.rstrip("\n").rstrip("\r")
            if not ligne.strip():
                continue  # les lignes vides n'existent pas pour le hash
            vide = False
            m = MOTIF_LIGNE.match(ligne)
            if not m:
                raise Refus(f"{chemin}:{numero} : TYPE-NON-DÉCLARÉ — la ligne "
                            f"« {ligne[:50]} » n'est aux types POS/RET/MES/DON "
                            "du schéma gelé (le schéma est FERMÉ)")
            type_ligne, nom, reste = m.group(1), m.group(2), m.group(3) or ""
            if TYPES[type_ligne] == "structurelle":
                contribution = f"{nom} {reste}".rstrip()
            else:
                contribution = nom  # le nom seul : la valeur (empreinte, dump)
                # ne franchit JAMAIS cette frontière — elle n'est pas lue.
            elements.append((type_ligne, contribution))
    if vide:
        raise Refus(f"{chemin} : TRACE-VIDE — aucune ligne au schéma")
    return elements


def condensat(elements: list[tuple[str, str]]) -> str:
    """LE HASH DE TRACE COMPLÈTE : le type de CHAQUE ligne (toujours) + le
    contenu des structurelles / le nom des porteuses — les valeurs exclues
    PAR CONSTRUCTION (elles ne sont jamais en entrée)."""
    h = hashlib.sha256()
    h.update(f"{len(elements)}\n".encode("utf-8"))
    for type_ligne, contribution in elements:
        h.update(f"{type_ligne}\x1f{contribution}\n".encode("utf-8"))
    return h.hexdigest()


def premiere_divergence(a: list[tuple[str, str]], b: list[tuple[str, str]]) -> tuple[int, str, str]:
    """La localisation chirurgicale : le premier indice où les DEUX suites
    structurelles diffèrent (une suite préfixe de l'autre = la ligne
    manquante nommée à l'indice suivant)."""
    for i, (ea, eb) in enumerate(zip(a, b)):
        if ea != eb:
            return i, f"{ea[0]} {ea[1]}", f"{eb[0]} {eb[1]}"
    if len(a) != len(b):
        i = min(len(a), len(b))
        la = f"{a[i][0]} {a[i][1]}" if i < len(a) else "—"
        lb = f"{b[i][0]} {b[i][1]}" if i < len(b) else "—"
        return i, la, lb
    return -1, "", ""


# --- la validation puis l'adjudication (la complétude AVANT tout calcul) --------

def valider_arbre(racine: str) -> dict:
    """La complétude d'abord : les DEUX classes présentes et non vides.
    Retour {'fixe': [(chemin, elements)], 'aleatoire': [...]} — REFUS sinon."""
    if not os.path.isdir(racine):
        raise Refus(f"CLASSE-ABSENTE — le répertoire {racine} n'existe pas")
    classes = {}
    for classe in ("fixe", "aleatoire"):
        chemin_classe = os.path.join(racine, classe)
        if not os.path.isdir(chemin_classe):
            raise Refus(f"CLASSE-ABSENTE — {chemin_classe}/ exigé (fixe/ et "
                        "aleatoire/, la règle § 6)")
        traces = [os.path.join(chemin_classe, nom)
                  for nom in sorted(os.listdir(chemin_classe))
                  if nom.startswith("trace-") and nom.endswith(".txt")]
        if not traces:
            raise Refus(f"CLASSE-ABSENTE — aucun trace-*.txt à {chemin_classe}/")
        classes[classe] = []
        for chemin in traces:
            classes[classe].append((chemin, lire_trace(chemin)))
    return classes


def adjudiquer(racine: str) -> dict:
    """L'adjudication STRUCTURELLE — précondition : l'arbre a passé
    valider_arbre (l'appelant l'exige, la fonction l'éprouve)."""
    classes = valider_arbre(racine)  # la complétude AVANT TOUT CALCUL

    # 1. LA STABILITÉ INTRA-CLASSE (chaque classe UNE structure ou refus)
    condensats = {}
    for classe in ("fixe", "aleatoire"):
        ref = None
        for chemin, elements in classes[classe]:
            c = condensat(elements)
            if ref is None:
                ref = (chemin, c, elements)
            elif c != ref[1]:
                i, la, lb = premiere_divergence(ref[2], elements)
                raise Refus(
                    f"ÉCART-INTRACLASSE — {os.path.basename(chemin)} diverge "
                    f"de {os.path.basename(ref[0])} au sein de la classe "
                    f"{classe} (première ligne structurelle divergente "
                    f"n°{i + 1} : « {la} » contre « {lb} ») : le harnais est "
                    "non déterministe — la campagne est REFUSÉE, on "
                    "n'adjudique pas une structure instable")
            condensats[classe] = ref
    elements_fixe = condensats["fixe"][2]
    elements_alea = condensats["aleatoire"][2]

    # 2. LA COMPARAISON INTER-CLASSES
    c_fixe, c_alea = condensats["fixe"][1], condensats["aleatoire"][1]
    if c_fixe == c_alea:
        return {
            "verdict": "SANS DIVERGENCE STRUCTURELLE sur ces traces, ce "
                       "scénario — les condensats de structure des classes "
                       "fixe et aléatoire sont IDENTIQUES",
            "condensat": c_fixe[:16],
            "n_fixe": len(elements_fixe),
            "n_alea": len(elements_alea),
            "angle_mort": True,
        }
    i, la, lb = premiere_divergence(elements_fixe, elements_alea)
    return {
        "verdict": "À DIVERGENCE STRUCTURELLE",
        "condensat_fixe": c_fixe[:16],
        "condensat_alea": c_alea[:16],
        "ligne": i + 1,
        "fixe": la,
        "alea": lb,
        "n_fixe": len(elements_fixe),
        "n_alea": len(elements_alea),
        "angle_mort": True,
    }


def rendre(verdict: dict, racine: str) -> str:
    lignes = ["VERDICT DU CANAL STRUCTUREL (P5 — hash de trace complète, "
              "valeurs jamais hachées)", f"source : {racine}", ""]
    if verdict["verdict"].startswith("SANS"):
        lignes += [
            f"  VERDICT : {verdict['verdict']}",
            f"  condensat de structure : {verdict['condensat']} "
            f"({verdict['n_fixe']} lignes structurelles, les deux classes)",
        ]
    else:
        lignes += [
            "  VERDICT : À DIVERGENCE STRUCTURELLE — la structure de la "
            "classe aléatoire diffère de la classe fixe",
            f"  condensat fixe      : {verdict['condensat_fixe']} "
            f"({verdict['n_fixe']} lignes)",
            f"  condensat aléatoire : {verdict['condensat_alea']} "
            f"({verdict['n_alea']} lignes)",
            f"  PREMIÈRE LIGNE DIVERGENTE (la localisation chirurgicale) : "
            f"n°{verdict['ligne']}",
            f"    classe fixe      : {verdict['fixe']}",
            f"    classe aléatoire : {verdict['alea']}",
        ]
    lignes += [
        "",
        "L'ANGLE MORT NOMMÉ (C43) : une fuite DE DONNÉES SEULES (même "
        "structure, valeurs différentes) est INVISIBLE à ce canal — c'est la "
        "juridiction du canal matériel (adjudicateur_canaux.py) ; les deux "
        "verdicts se lisent ENSEMBLE, jamais l'un pour l'autre, et AUCUN des "
        "deux ne fait une preuve d'absence de canal auxiliaire.",
    ]
    return "\n".join(lignes) + "\n"


# --- la batterie de falsification (la loi 8 — traces SYNTHÉTIQUES) --------------

def _ecrire(chemin: str, lignes: list[str]) -> None:
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    with open(chemin, "w", encoding="utf-8") as f:
        f.write("\n".join(lignes) + "\n")


def _trace_temoine(branche: bool) -> list[str]:
    """La structure du code à branche sur le secret : au secret aléatoire,
    la ligne POS b (le bras court) remplace POS a (le bras long) à la 6e ligne."""
    base = ["POS 0x1000", "RET ouvrir verifie", "POS 0x1010", "POS 0x1020",
            "RET lire verifie"]
    return base + (["POS 0x1b00", "POS 0x1b10", "RET branche-courte verifie"]
                   if branche
                   else ["POS 0x2a00", "POS 0x2a10", "POS 0x2a20",
                         "POS 0x2a30", "RET branche-longue verifie"]) \
        + ["MES sha256 <empreinte-toujours-differente>", "DON secret",
           "POS 0x1400", "RET fermer verifie"]


def selftest() -> bool:
    ok = True
    print("=== LA BATTERIE DE FALSIFICATION DU CANAL STRUCTUREL (traces "
          "SYNTHÉTIQUES — la loi 8) ===")
    avec = tempfile.TemporaryDirectory
    # S1 — LE TÉMOIN À BRANCHE SUR LE SECRET : ATTRAPÉ, LA LIGNE NOMMÉE
    with avec() as tmp:
        racine = os.path.join(tmp, "S1")
        _ecrire(os.path.join(racine, "fixe", "trace-1.txt"), _trace_temoine(False))
        _ecrire(os.path.join(racine, "fixe", "trace-2.txt"), _trace_temoine(False))
        _ecrire(os.path.join(racine, "aleatoire", "trace-1.txt"), _trace_temoine(True))
        _ecrire(os.path.join(racine, "aleatoire", "trace-2.txt"), _trace_temoine(True))
        v = adjudiquer(racine)
        bon = v["verdict"] == "À DIVERGENCE STRUCTURELLE" and v["ligne"] == 6 \
            and v["n_fixe"] != v["n_alea"]
        print(f"  S1 la branche sur le secret : {v['verdict']}, première ligne "
              f"n°{v.get('ligne')} (6 attendue), {v['n_fixe']} contre "
              f"{v['n_alea']} lignes -> {'OK' if bon else 'ÉCART'}")
        ok &= bon
    # S2 — LA FUITE DE DONNÉES SEULES : SANS DIVERGENCE, L'ANGLE MORT NOMMÉ
    #      (les empreintes MES et les événements DON varient librement : les
    #      valeurs NE SONT JAMAIS HACHÉES — les condensats demeurent ÉGAUX)
    with avec() as tmp:
        racine = os.path.join(tmp, "S2")
        for k, secret in enumerate(["aa11", "bb22", "cc33", "dd44"]):
            classe = "fixe" if k == 0 else "aleatoire"
            _ecrire(os.path.join(racine, classe, f"trace-{k}.txt"),
                    ["POS 0x1000", "RET ouvrir verifie", "POS 0x1010",
                     f"MES sha256 empreinte-{secret}-totalement-differente",
                     f"DON evenement valeur-{secret}-jamais-hachee", "POS 0x1400",
                     "RET fermer verifie"])
        v = adjudiquer(racine)
        bon = v["verdict"].startswith("SANS DIVERGENCE STRUCTURELLE") \
            and v["angle_mort"]
        print(f"  S2 la fuite de données seules : {v['verdict'][:40]}… "
              f"(l'angle mort NOMMÉ au verdict) -> {'OK' if bon else 'ÉCART'}")
        ok &= bon
    # S3 — LE TYPE HORS SCHÉMA : REFUS NOMMÉ (le schéma est FERMÉ)
    with avec() as tmp:
        racine = os.path.join(tmp, "S3")
        _ecrire(os.path.join(racine, "fixe", "trace-1.txt"),
                ["POS 0x1000", "FOO nimporte"])
        _ecrire(os.path.join(racine, "aleatoire", "trace-1.txt"), ["POS 0x1000"])
        try:
            adjudiquer(racine)
            print("  S3 le type hors schéma     : AUCUN REFUS — ÉCART "
                  "(le schéma devait rester fermé)")
            ok = False
        except Refus as exc:
            bon = "TYPE-NON-DÉCLARÉ" in str(exc)
            print(f"  S3 le type hors schéma     : REFUS "
                  f"({'TYPE-NON-DÉCLARÉ' if bon else 'AUTRE'} nommé) -> "
                  f"{'OK' if bon else 'ÉCART'}")
            ok &= bon
    # S4 — LA LIGNE STRUCTURELLE MANQUANTE : ATTRAPÉE À LA LIGNE NOMMÉE
    with avec() as tmp:
        racine = os.path.join(tmp, "S4")
        complete = ["POS 0x1000", "RET ouvrir verifie", "POS 0x1010",
                    "POS 0x1020", "RET fermer verifie"]
        _ecrire(os.path.join(racine, "fixe", "trace-1.txt"), complete)
        _ecrire(os.path.join(racine, "aleatoire", "trace-1.txt"), complete[:3] + complete[4:])
        v = adjudiquer(racine)
        bon = v["verdict"] == "À DIVERGENCE STRUCTURELLE" and v["ligne"] == 4
        print(f"  S4 la ligne manquante       : {v['verdict']}, ligne "
              f"n°{v.get('ligne')} (4 attendue) -> {'OK' if bon else 'ÉCART'}")
        ok &= bon
    # S5 — LA CLASSE ABSENTE : REFUS NOMMÉ
    with avec() as tmp:
        racine = os.path.join(tmp, "S5")
        _ecrire(os.path.join(racine, "fixe", "trace-1.txt"), ["POS 0x1000"])
        try:
            adjudiquer(racine)
            print("  S5 la classe absente       : AUCUN REFUS — ÉCART")
            ok = False
        except Refus as exc:
            bon = "CLASSE-ABSENTE" in str(exc)
            print(f"  S5 la classe absente       : REFUS "
                  f"({'CLASSE-ABSENTE' if bon else 'AUTRE'} nommé) -> "
                  f"{'OK' if bon else 'ÉCART'}")
            ok &= bon
    # S6 — L'ÉCART INTRA-CLASSE : REFUS (le harnais non déterministe)
    with avec() as tmp:
        racine = os.path.join(tmp, "S6")
        _ecrire(os.path.join(racine, "fixe", "trace-1.txt"), ["POS 0x1000", "POS 0x1010"])
        _ecrire(os.path.join(racine, "fixe", "trace-2.txt"), ["POS 0x1000", "POS 0x2020"])
        _ecrire(os.path.join(racine, "aleatoire", "trace-1.txt"), ["POS 0x1000", "POS 0x1010"])
        try:
            adjudiquer(racine)
            print("  S6 l'écart intra-classe    : AUCUN REFUS — ÉCART")
            ok = False
        except Refus as exc:
            bon = "ÉCART-INTRACLASSE" in str(exc) and "n°2" in str(exc)
            print(f"  S6 l'écart intra-classe    : REFUS "
                  f"({'ÉCART-INTRACLASSE' if bon else 'AUTRE'} nommé, la "
                  f"ligne localisée) -> {'OK' if bon else 'ÉCART'}")
            ok &= bon
    print(f"[batterie] {'VERT' if ok else 'ROUGE'} — la loi 8 : chaque garde "
          "neuve falsifiée avant d'être déclarée tenante")
    return ok


def main() -> int:
    if len(sys.argv) == 2 and sys.argv[1] == "--selftest":
        return 0 if selftest() else 2
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    try:
        verdict = adjudiquer(sys.argv[1])
    except Refus as exc:
        print(f"REFUS (fail-closed) — {exc}")
        return 2
    texte = rendre(verdict, sys.argv[1])
    print(texte)
    return 0


if __name__ == "__main__":
    sys.exit(main())
