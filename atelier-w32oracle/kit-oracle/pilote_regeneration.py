#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""pilote_regeneration.py — LA RÉGÉNÉRATION PAR LA FAMILLE OPEN-WEIGHTS
(le prompt A de la vague 32 — le kit oracle W32 ; le patron client du
kit-colab W30FAMILLE reconduit : llama-server, l'endpoint OpenAI-compatible,
le champ `usage` natif journalisé, response_format json_schema).

DEUX PHASES :
  1. LES 128 CONSTANTES — les définitions mathématiques SEULES au prompt
     (definitions-math.md — JAMAIS les valeurs) : T[i] et K[j], un appel
     par constante, le gabarit JSON fermé ;
  2. LES ORACLES PAR BLOC — les contrats I (contrats/) + les entrées
     épinglées (entrees-epinglees.json) : le modèle PRÉDIT les sorties
     (18 vecteurs aux 5 blocs).

AUCUNE VALEUR ATTENDUE ne vit au présent : les résultats montent au
/test du coffre (la cellule 7 du notebook), la confrontation vit AU BAC.

Usage (au Colab, le serving déjà lancé — la cellule 6 du notebook) :
  ORACLE_ENDPOINT=http://localhost:8000/v1 \
  ORACLE_MODELE=<famille> python3 pilote_regeneration.py
"""
import datetime as dt
import json
import os
import pathlib
import time
import urllib.error
import urllib.request

ICI = pathlib.Path(__file__).resolve().parent
ENDPOINT = os.environ.get("ORACLE_ENDPOINT", "http://localhost:8000/v1")
MODELE = os.environ.get("ORACLE_MODELE", "local")
JOURNAL = pathlib.Path(os.environ.get("ORACLE_JOURNAL",
                                      "journal-regeneration.jsonl"))
RESULTATS = pathlib.Path(os.environ.get("ORACLE_RESULTATS",
                                        "resultats-regeneration.json"))
ENTREES = json.loads((ICI / "entrees-epinglees.json").read_text(encoding="utf-8"))
DEFS = (ICI / "definitions-math.md").read_text(encoding="utf-8")

SYSTEME = ("Tu es un moteur de calcul exact. Tu réponds UNIQUEMENT le JSON "
           "demandé, aucune explication, aucun texte hors du JSON.")


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def appel(phase, tache, prompt, schema, max_tokens=256, essais=3):
    """L'appel au serving — response_format json_schema (le décodage
    contraint du bord), le `usage` natif journalisé, les essais bornés."""
    corps = json.dumps({
        "model": MODELE,
        "messages": [{"role": "system", "content": SYSTEME},
                     {"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": max_tokens,
        "response_format": {"type": "json_schema", "json_schema": {
            "name": "reponse", "schema": schema}},
    }).encode("utf-8")
    derniere = None
    for i in range(essais):
        try:
            req = urllib.request.Request(f"{ENDPOINT}/chat/completions",
                                         data=corps,
                                         headers={"Content-Type":
                                                  "application/json"})
            with urllib.request.urlopen(req, timeout=600) as rep:
                reponse = json.loads(rep.read().decode("utf-8"))
            usage = reponse.get("usage") or {}
            details = usage.get("prompt_tokens_details") or {}
            texte = (reponse.get("choices") or [{}])[0].get(
                "message", {}).get("content", "")
            ligne = {"horodatage": horodatage(), "phase": phase,
                     "tache": tache, "modele": MODELE,
                     "prompt_tokens": int(usage.get("prompt_tokens", 0)),
                     "completion_tokens": int(usage.get("completion_tokens", 0)),
                     "total_tokens": int(usage.get("total_tokens", 0)),
                     "source": "llama-server-usage"}
            if details.get("cached_tokens") is not None:
                ligne["cached_tokens"] = int(details["cached_tokens"])
            with open(JOURNAL, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(ligne, ensure_ascii=False) + "\n")
            try:
                return json.loads(texte), ligne
            except json.JSONDecodeError:
                return {"erreur_json": texte[:400]}, ligne
        except Exception as e:                     # noqa: BLE001 — journalisé
            derniere = e
            time.sleep(5 * (i + 1))
    return {"erreur": f"{derniere.__class__.__name__}: {derniere}"}, None


SCHEMA_VALEUR = {"type": "object",
                 "properties": {"valeur": {"type": "integer"}},
                 "required": ["valeur"], "additionalProperties": False}
SCHEMA_H = {"type": "object",
            "properties": {"H": {"type": "array", "items": {"type": "integer"},
                                 "minItems": 8, "maxItems": 8}},
            "required": ["H"], "additionalProperties": False}
SCHEMA_ABS = {"type": "object",
              "properties": {"H": {"type": "array", "items": {"type": "integer"},
                                   "minItems": 8, "maxItems": 8},
                             "remplissage": {"type": "integer"},
                             "total": {"type": "integer"}},
              "required": ["H", "remplissage", "total"],
              "additionalProperties": False}
SCHEMA_COND32 = {"type": "object",
                 "properties": {"condense": {"type": "string", "pattern":
                                             "^[0-9a-f]{64}$"}},
                 "required": ["condense"], "additionalProperties": False}
SCHEMA_COND16 = {"type": "object",
                 "properties": {"condense": {"type": "string", "pattern":
                                             "^[0-9a-f]{32}$"}},
                 "required": ["condense"], "additionalProperties": False}

resultats = {"famille": MODELE, "horodatage": horodatage(),
             "graine": ENTREES["graine"], "constantes": {}, "oracles": {},
             "erreurs": []}

# ---------- PHASE 1 : LES 128 CONSTANTES (les définitions seules) ----------
def_defs = DEFS.split("## 2.")[0]           # la section MD5_T
def_k = "## 2." + DEFS.split("## 2.")[1].split("## 3.")[0]   # la section K

for i in range(64):
    p = (f"{def_defs}\n\nCalcule T[{i}] (i = {i}). Réponds UNIQUEMENT le JSON "
         f'{{"valeur": <T[{i}] entier non signé 32 bits>}}.')
    r, _ = appel("constante", f"MD5_T[{i}]", p, SCHEMA_VALEUR, max_tokens=48)
    resultats["constantes"][f"MD5_T[{i}]"] = r
    print(f"[constantes] MD5_T[{i}] → {r}")

for j in range(64):
    p = (f"{def_k}\n\nCalcule K[{j}] (j = {j}, p({j}) le {j+1}-ième nombre "
         "premier). Réponds UNIQUEMENT le JSON "
         f'{{"valeur": <K[{j}] entier non signé 32 bits>}}.')
    r, _ = appel("constante", f"SHA256_K[{j}]", p, SCHEMA_VALEUR, max_tokens=48)
    resultats["constantes"][f"SHA256_K[{j}]"] = r
    print(f"[constantes] SHA256_K[{j}] → {r}")

# ---------- PHASE 2 : LES ORACLES PAR BLOC (les contrats + les entrées) ----------
def contrat(nom):
    return (ICI / "contrats" / nom).read_text(encoding="utf-8")

BLOCS = {
    "tls13-01": ("tls13-01-sha256-init.md", SCHEMA_H,
                 "le contexte initialisé : H[0..7]"),
    "tls13-02": ("tls13-02-sha256-comprimer.md", SCHEMA_H,
                 "H[0..7] après la compression du bloc (le schedule W, les 64 "
                 "tours, H := H + H')"),
    "tls13-03": ("tls13-03-sha256-absorber.md", SCHEMA_ABS,
                 "H[0..7], remplissage, total après l'absorption du message"),
    "tls13-04": ("tls13-04-sha256-finaliser.md", SCHEMA_COND32,
                 "le condensé final de 32 octets en hexadécimal minuscule "
                 "(sérialisation big-endian par mot, la convention SHA-256)"),
    "loupe-06": ("loupe-06-md5.md", SCHEMA_COND16,
                 "le condensé MD5 de 16 octets en hexadécimal minuscule "
                 "(le petit-boutisme MD5, RFC 1321 § 3.2)"),
}

for bloc, _bloc_entrees in ENTREES["blocs"].items():
    nom_fichier, schema, consigne = BLOCS[bloc]
    texte_contrat = contrat(nom_fichier)
    resultats["oracles"][bloc] = []
    for v in _bloc_entrees["vecteurs"]:
        entree = {k: w for k, w in v.items() if k != "id"}
        p = (f"LE CONTRAT DU BLOC {bloc} (la couche I signée — la source "
             f"unique) :\n\n{texte_contrat}\n\nL'ENTRÉE ÉPINGLÉE (JSON) :\n"
             f"{json.dumps(entree, ensure_ascii=False)}\n\nPRÉDIS LA SORTIE : "
             f"{consigne}. Réponds UNIQUEMENT le JSON attendu.")
        r, _ = appel("oracle", f"{bloc}/{v['id']}", p, schema, max_tokens=320)
        resultats["oracles"][bloc].append({"id": v["id"], "entree": entree,
                                           "predit": r})
        print(f"[oracle] {bloc}/{v['id']} → {str(r)[:90]}")

RESULTATS.write_text(json.dumps(resultats, ensure_ascii=False, indent=1),
                     encoding="utf-8")
print(f"[pilote] LES PIÈCES ÉCRITES : {RESULTATS} + {JOURNAL}")
print("[pilote] la confrontation vit AU BAC (confronte_w32oracle.py) — "
      "le verdict TEL QUEL, y compris les divergences.")
