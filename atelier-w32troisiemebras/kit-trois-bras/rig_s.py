#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""rig_s.py — LA RIG DU BRAS S (W32TROISIEMEBRAS, le prompt F de la vague 32)
— le workflow STANDARD : le source C haut niveau + le compilateur (gcc -O2)
+ les tests, la boucle de correction LIBRE bornée aux stop rules D207.

LA RIG L6 RECONDUITE (la leçon des M2 manquants, D207) : CHAQUE appel au
modèle passe PAR LA PRÉSENTE — appeler_modele() → le journal naît de
l'outil, zéro estimation, le champ usage LU de la réponse. AUCUN autre
chemin vers le modèle (l'épreuve l'inspecte : « z-ai » ne vit qu'ici).

LES PHASES (le vocabulaire d'antan) :
  --phase spec        le contrat lu (les notes d'auteur) ;
  --phase source-c    LA RÉDACTION DU SOURCE HAUT NIVEAU (le C lisible, les
                      fonctions claires, AUCUNE contrainte de notation) ;
  --phase tests-c     L'ÉCRITURE DES TESTS (le fichier de test main() — les
                      vecteurs du contrat, les cas de bord, les rejets) ;
  --phase correctif   UN TOUR DE CORRECTION (le message d'erreur du compilateur
                      ou l'échec du test AU COLLANT — la boucle libre) ;
  --phase revue       LA REVUE FINALE (l'invariant I-lu du contrat).

LE BRAS S PAR DESSEIN : SANS gouvernance TRIADE — pas de carte, pas de sceau,
pas de juge D264 ; l'échappé y est nommé À LA PIÈCE DU TEST (le test qui
échoue au terrain ou le test omis). gcc -O2 -std=c11 -Wall -Wextra contre le
shim windows.h du labo (la liste fermée du contrat — la tradition d'antan).

Usage (la campagne, une unité à la fois) :
  python3 rig_s.py --phase spec --unite loupe-05-sha256 --prompt-fichier p.txt
  python3 rig_s.py --phase source-c --unite loupe-05-sha256 --prompt-fichier p.txt
  (chaque appel journalisé au journal-trois-bras-S.jsonl)
"""
import argparse
import datetime as dt
import json
import pathlib
import subprocess
import sys
import time

ICI = pathlib.Path(__file__).resolve().parent
JOURNAL = ICI / "journal-trois-bras-S.jsonl"
MODELE = "glm-4-plus"          # le même agent que les bras T/C d'antan


def horodatage() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def appeler_modele(phase: str, unite: str, prompt: str) -> str:
    """L'UNIQUE chemin vers le modèle — l'appel instrumenté, la ligne au
    journal AU MOMENT MÊME où la réponse revient (la garantie L6)."""
    t0 = time.time()
    rep = subprocess.run(["z-ai", "chat", "-m", MODELE, "-p", prompt],
                         capture_output=True, text=True, timeout=600)
    if rep.returncode != 0:
        raise SystemExit(f"APPEL-ROUGE (code {rep.returncode}) : "
                         f"{rep.stderr[-300:]}")
    try:
        # CORRECTIF-T1 (nommé au journal de la campagne) : le CLI z-ai du bac
        # de record émet DEUX lignes de bannière (« 🚀 … ») sur stdout AVANT
        # le corps JSON — la réponse demeure INCHANGÉE, seule l'extraction
        # porte : le JSON cherché au premier « { » du flux, la garantie L6
        # intacte (l'usage LU de la réponse, jamais estimé)
        debut = rep.stdout.find("{")
        if debut < 0:
            raise ValueError("aucun JSON dans le flux")
        corps = json.loads(rep.stdout[debut:])
        texte = corps["choices"][0]["message"]["content"]
        usage = corps.get("usage") or {}
    except Exception:
        raise SystemExit(f"RÉPONSE-ILLISIBLE : {rep.stdout[:200]}")
    ligne = {"horodatage": horodatage(), "phase": phase, "unite": unite,
             "modele": MODELE,
             "prompt_tokens": int(usage.get("prompt_tokens", 0)),
             "completion_tokens": int(usage.get("completion_tokens", 0)),
             "total_tokens": int(usage.get("total_tokens", 0)),
             "temps_s": round(time.time() - t0, 1),
             "source": "z-ai-chat-usage"}
    with open(JOURNAL, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return texte


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True,
                    choices=["spec", "source-c", "tests-c", "correctif", "revue"])
    ap.add_argument("--unite", required=True)
    ap.add_argument("--prompt-fichier", required=True)
    args = ap.parse_args()
    prompt = pathlib.Path(args.prompt_fichier).read_text(encoding="utf-8")
    texte = appeler_modele(args.phase, args.unite, prompt)
    print(texte)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
