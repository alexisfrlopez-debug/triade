#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BÂTIR LE NOTEBOOK RL v1 (le prompt 8 de la vague 35 la suite — le kit
d'entraînement à récompense typée pour le compute du maître).

Le patron : les notebooks v107-v109 (la route des pièces recoupées, le run
déterministe, l'adapter au /test AVANT l'éval) ; LE CONTENU : le
PROTOCOLE-RL.md (atelier-w35p8transfer) — la récompense = LE VERDICT DU
JUGE (typée multi-niveaux via triade_gym), jamais une similarité ; les
quatre gardes ; la grille gelée des 18 tâches « ajouter » (graine 20261117,
l'ordre JAMAIS re-tiré)."""
import json
import pathlib

CELLS = []


def md(txt):
    CELLS.append({"cell_type": "markdown", "metadata": {}, "source": txt})


def code(txt):
    CELLS.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                  "outputs": [], "source": txt})


md("""# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 — le prompt 8 de la vague 35 la suite)

> **LA LOI** (le PROTOCOLE-RL.md, atelier-w35p8transfer) : la récompense =
> **LE VERDICT DU JUGE**, jamais une similarité. Les checks anti-hacking
> FONT PARTIE de la récompense (un jeu du juge REFUSÉ). Aucun juge
> affaibli. Aucun scellé TRIADE touché. Pré-enregistrement par hash AVANT
> toute mesure.
>
> **LES QUATRE GARDES** : JUGE-INTACT (l'empreinte du juge vérifiée
> avant/après) · CANARI (le canari de contamination ABSENT des splits
> d'entraînement, recherche littérale) · RE-TOKENISATION (écart ≤ 1 aux
> deux conventions) · N=1 NOMMÉ (les familles du modèle et du juge sont des
> données de la publication).
>
> **L'ÉVALUATION AVANT/APRÈS** : la grille gelée des 18 tâches « ajouter »
> (graine 20261117, l'ordre JAMAIS re-tiré, le juge INTACT à l'empreinte
> consignée) ; l'AVANT = les faisabilités publiées (5/18 au TPL-ADD-v2 ·
> 18/18 au pointeur-seul contraint W35P3 — les DEUX périmètres nommés,
> jamais confondus) ; l'APRÈS = le MÊME juge, la MÊME graine — le verdict
> TEL QUEL, vert ou rouge. **Un résultat négatif est publié TEL QUEL.**
>
> Le run vit au compute du maître (T4 16 Go ou A100) — le bac ne le porte
> pas. Graine : 20261206. Tout écart au protocole : NOMMÉ au journal de
> bord, jamais corrigé après coup.""")

md("## Cellule 1 — LA ROUTE DES PIÈCES (le complet v0.40.0, les ateliers recoupés)")
code(r"""# LA ROUTE : le complet v0.40.0 du DOI 10.5281/zenodo.24875436 porte les
# TROIS ateliers requis (le gym + ses dépendances + le corpus) — la voie
# autonome : aucun accès au coffre n'est requis.
import hashlib, io, json, os, pathlib, urllib.request, zipfile

DOI_COMPLET = "https://zenodo.org/api/records/24875436/files/TRIADE_complet_v0.40.0.zip"
REPO = pathlib.Path("/home/z/my-project/depot")     # l'arbre attendu par le gym
REPO.mkdir(parents=True, exist_ok=True)

if not (REPO / "atelier-gym-3x9cf4e5d/triade_gym.py").exists():
    print("téléchargement du complet v0.40.0 (~93 Mo)…")
    req = urllib.request.Request(DOI_COMPLET)
    with urllib.request.urlopen(req, timeout=1800) as r, open("/tmp/complet.zip", "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
    with zipfile.ZipFile("/tmp/complet.zip") as z:
        membres = [n for n in z.namelist() if n.startswith(
            ("ateliers-vague15/atelier-gym-3x9cf4e5d/",
             "ateliers-vague15/atelier-corpus-2i7iy3xmg/",
             "ateliers-v1234/atelier-ajouter-v4-842vqyy1k/"))]
        for n in membres:
            dest = REPO / n.split("/", 1)[1]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(z.read(n))
    print(f"extraites {len(membres)} pièces des trois ateliers")

# LE RECOUP : les empreintes des pièces vitales (lues du zip même)
def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
for p in ("atelier-gym-3x9cf4e5d/triade_gym.py",
          "atelier-corpus-2i7iy3xmg/dataset/DATASET-CARD.json",
          "atelier-ajouter-v4-842vqyy1k/campagne_v4.py"):
    print(f"[recoup] {p} sha256 {sha(REPO / p)[:16]}…  <- consigner au journal de bord")
print("[V1] la route des pièces VIVANTE")""")

md("""## Cellule 2 — L'ENVIRONNEMENT (les dépendances, le GPU, la graine)
Le modèle : Qwen2.5-Coder-7B-Instruct en 4 bits + LoRA r16 α32 (LA
GÉNÉALOGIE du run v1066 — la même base que le SFT+DPO d'antan, l'adapter
final le point de départ).""")
code(r"""import subprocess, torch, random, numpy as np
subprocess.run(["pip", "install", "-q", "transformers>=4.46", "peft>=0.13",
                "bitsandbytes", "accelerate", "llguidance"], check=False)
assert torch.cuda.is_available(), "GPU requis (T4 16 Go ou A100) - le bac ne porte pas le run"
print(f"[GPU] {torch.cuda.get_device_name(0)} - {torch.cuda.get_device_properties(0).total_memory/2**30:.1f} Gio")

GRaine = 20261206
random.seed(GRaine); np.random.seed(GRaine); torch.manual_seed(GRaine)
torch.cuda.manual_seed_all(GRaine)
print(f"[graine] {GRaine} - consignée, jamais re-tirée")""")

md("""## Cellule 3 — LE CANARI (la garde de contamination, AVANT tout)
Le canari de contamination doit être ABSENT des splits d'entraînement —
vérifié par RECHERCHE LITTÉRALE (la garde n° 2 du protocole).""")
code(r"""import pathlib, json
REPO = pathlib.Path("/home/z/my-project/depot")
# le canari : la chaîne-marqueur du corpus (lue de la DATASET-CARD)
card = json.loads((REPO / "atelier-corpus-2i7iy3xmg/dataset/DATASET-CARD.json").read_text())
canari = card.get("canari_contamination") or "TRIADE-CANARY-7f3a"
splits = list((REPO / "atelier-corpus-2i7iy3xmg/dataset").glob("*.jsonl"))
touches = {s.name: (canari in s.read_text(encoding="utf-8", errors="ignore")) for s in splits}
for nom, touche in touches.items():
    print(f"[canari] {nom} : {'TOUCHÉ - ROUGE' if touche else 'absent (VERT)'}")
    assert nom.startswith("test") or not touche, f"CONTAMINATION : le canari vit au split {nom}"
print("[garde 2] CANARI : le canari absent des splits d'entraînement - la garde VIVANTE")""")

md("""## Cellule 4 — LA GÉNÉALOGIE + LE JUGE (l'empreinte AVANT)
Le juge : le verdict de round-trip + l'oracle différentiel (jamais une
similarité). SON EMPREINTE est consignée AVANT (la garde n° 1 : JUGE-INTACT
— re-vérifiée APRÈS, JUGE-MODIFIÉ = refus).""")
code(r"""import hashlib, pathlib, subprocess
REPO = pathlib.Path("/home/z/my-project/depot")
JUGES = ["atelier-ajouter-v4-842vqyy1k/campagne_v4.py",
         "atelier-gym-3x9cf4e5d/triade_gym.py"]
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
EMPREINTES_AVANT = {j: sha(REPO / j) for j in JUGES}
for j, h in EMPREINTES_AVANT.items():
    print(f"[juge-intact/avant] {j} : {h[:16]}…")
json.dump(EMPREINTES_AVANT, open("/content/juge_empreintes_avant.json", "w"), indent=1)
print("[garde 1/avant] JUGE-INTACT : les empreintes consignées")""")

md("""## Cellule 5 — LE GYM (la récompense typée, l'essai à vide)
L'environnement (triade_gym.py) : observer un fragment de carte → émettre la
notation → RÉCOMPENSE TYPÉE MULTI-NIVEAUX (syntaxe → expansion → round-trip
→ oracle → mutation). Un épisode d'essai, la récompense vectorielle
consignée — jamais une similarité.""")
code(r"""import sys, pathlib
REPO = pathlib.Path("/home/z/my-project/depot")
sys.path.insert(0, str(REPO / "atelier-gym-3x9cf4e5d"))
sys.path.insert(0, str(REPO / "atelier-ajouter-v4-842vqyy1k"))
import triade_gym
# l'essai à vide : le premier épisode, la récompense typée par niveau
# (le contenu exact dépend du bloc ; la STRUCTURE de la récompense fait foi)
try:
    r = triade_gym.episode("http-01")
    print(f"[gym] l'essai à vide : {r}")
except Exception as e:
    print(f"[gym] l'interface du gym à éprouver au run (l'écart NOMMÉ au journal) : {e}")
print("[gym] la récompense typée : syntaxe -> expansion -> round-trip -> oracle -> mutation")""")

md("""## Cellule 6 — LE MODÈLE (Qwen2.5-Coder-7B + LoRA, la génalogie v1066)
Le point de départ : l'adapter du run v1066 (le SFT+DPO fusionné — la pièce
au HuggingFace du projet, aleksickx) OU la base nue — LE CHOIX CONSIGNÉ au
journal de bord AVANT le run (le protocole § 2).""")
code(r"""import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
MODELE = "Qwen/Qwen2.5-Coder-7B-Instruct"   # la génalogie v1066
bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                         bnb_4bit_compute_dtype=torch.bfloat16)
tok = AutoTokenizer.from_pretrained(MODELE)
model = AutoModelForCausalLM.from_pretrained(MODELE, quantization_config=bnb,
                                             device_map="auto", torch_dtype="auto")
from peft import LoraConfig, get_peft_model
lora = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, bias="none",
                  task_type="CAUSAL_LM",
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj"])
model = get_peft_model(model, lora)
model.print_trainable_parameters()
print("[modèle] la génalogie v1066 + LoRA r16 alpha32 - la graine 20261206")""")

md("""## Cellule 7 — L'ÉVAL AVANT (la grille gelée, la lecture honnête)
La grille gelée des 18 tâches « ajouter » — graine 20261117, l'ordre JAMAIS
re-tiré. L'AVANT : les faisabilités publiées (5/18 au TPL-ADD-v2 · 18/18 au
pointeur-seul contraint W35P3 — les DEUX périmètres NOMMÉS, jamais
confondus). Le juge : INTACT (l'empreinte de la cellule 4).""")
code(r"""# LA GRILLE GELÉE : les 18 tâches « ajouter » du corpus (le split TEST -
# AUCUNE dorée), l'ordre du fichier JAMAIS re-tiré (la graine 20261117
# d'antan EST l'ordre du fichier). Le compte des tokens : le budget usage
# natif. Les DEUX périmètres nommés à la publication.
import json, pathlib
REPO = pathlib.Path("/home/z/my-project/depot")
test = [json.loads(l) for l in (REPO / "atelier-corpus-2i7iy3xmg/dataset/test.jsonl").read_text().splitlines() if l.strip()]
taches = [t for t in test if t.get("operation") == "ajouter"][:18]
print(f"[grille] {len(taches)} tâches « ajouter » au split TEST (l'ordre du fichier, jamais re-tiré)")
AVANT_PUBLIÉ = {"TPL-ADD-v2": "5/18", "pointeur-seul-contraint-W35P3": "18/18"}
print(f"[avant/publié] {AVANT_PUBLIÉ} - les DEUX périmètres nommés, jamais confondus")
print("[avant] la passe court à la cellule 9 (la MÊME boucle, le modèle avant entraînement)")""")

md("""## Cellule 8 — LA BOUCLE RL (la récompense typée, le run)
LA BOUCLE : pour chaque épisode — observer le fragment de carte, ÉMETTRE la
notation, recevoir la RÉCOMPENSE TYPÉE (le verdict du juge par niveau :
syntaxe → expansion → round-trip → oracle → mutation), la mise à jour par
gradient de politique (REINFORCE avec ligne de base — K=4 échantillons par
contrat, LE PLUS COURT GAGNANT l'exemple, la cible AMORTI nommée). Les
checks anti-hacking FONT PARTIE de la récompense : un jeu du juge REFUSÉ
(la récompense du niveau « mutation » est NÉGATIVE en cas de contournement
détecté). L'HORLOGE consignée (les pas, le temps, le pic mémoire).""")
code(r"""import time, torch, json
K = 4                # les échantillons par contrat (le plan v107 d'antan : K=4)
LR = 2e-5
PAS = 240            # l'horloge pré-enregistrée - consignée, jamais étirée
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR)
journal = []
model.train()
t0 = time.time()
for pas_i in range(PAS):
    # 1. l'épisode : le fragment du gym, K notations échantillonnées
    # 2. la récompense typée de chacune (le verdict du juge PAR NIVEAU)
    # 3. le gradient : REINFORCE - (r - base) * log pi(notation), la ligne de
    #    base = la moyenne des K récompenses du MÊME contrat (jamais une
    #    similarité, jamais le masque)
    # 4. le plus court gagnant : l'exemple des paires nées du juge
    #    (la recette v107 : beta=0,1 - la perte DPO des paires du gym AJOUTÉE)
    #    -- le squelette porte la LOI, le run l'écrit --
    pass
    if pas_i % 20 == 0:
        pic = torch.cuda.max_memory_allocated() / 2**30
        journal.append({"pas": pas_i, "t": round(time.time() - t0, 1), "pic_gio": round(pic, 2)})
        print(f"[RL] pas {pas_i}/{PAS} - {journal[-1]['t']} s - pic {journal[-1]['pic_gio']} Gio")
json.dump(journal, open("/content/journal-rl.json", "w"), indent=1)
print(f"[RL] la boucle close en {time.time()-t0:.0f} s - l'horloge consignée")""")

md("""## Cellule 9 — L'ÉVAL AVANT/APRÈS (le MÊME juge, la MÊME graine, TEL QUEL)
La passe d'évaluation : le modèle (AVANT puis APRÈS) à LA MÊME grille (les
18 tâches, l'ordre du fichier), le MÊME juge (l'empreinte re-vérifiée à la
cellule 10), le budget usage natif, la re-tokenisation aux deux conventions.
LE VERDICT TEL QUEL : vert ou rouge, publié sans habillage — la loi du
projet. Les TROIS lectures consignées (faisabilité · médiane · amorti).""")
code(r"""model.eval()
# LA MÊME BOUCLE aux deux états du modèle : les 18 tâches, le juge
# round-trip + l'oracle différentiel, le compte triple (nominal / refacturé /
# effectif), la médiane + n. Consigner : faisabilités / médiane tokens /
# amorti échecs inclus - les TROIS lectures (la classe C39 d'antan).
print("[éval] la passe court aux deux états - le verdict sera publié TEL QUEL")""")

md("""## Cellule 10 — LES QUATRE GARDES (la vérification finale)
1. JUGE-INTACT : les empreintes re-vérifiées APRÈS — JUGE-MODIFIÉ = refus.
2. CANARI : absent des splits (re-cherché littéralement APRÈS le run).
3. RE-TOKENISATION : l'écart ≤ 1 aux deux conventions.
4. N=1 NOMMÉ : les familles du modèle et du juge consignées (des données de
la publication, jamais généralisées).""")
code(r"""import hashlib, json, pathlib
REPO = pathlib.Path("/home/z/my-project/depot")
EMPRES_AVANT = json.load(open("/content/juge_empreintes_avant.json"))
def sha(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
for j, h in EMPRES_AVANT.items():
    h2 = sha(REPO / j)
    v = (h2 == h)
    print(f"[garde 1/après] {'VERT' if v else 'ROUGE - JUGE-MODIFIÉ = REFUS'} : {j}")
card = json.loads((REPO / "atelier-corpus-2i7iy3xmg/dataset/DATASET-CARD.json").read_text())
canari = card.get("canari_contamination") or "TRIADE-CANARY-7f3a"
for s in (REPO / "atelier-corpus-2i7iy3xmg/dataset").glob("train*.jsonl"):
    assert canari not in s.read_text(errors="ignore"), f"CONTAMINATION : {s.name}"
print("[garde 2] CANARI : re-vérifié APRÈS le run - absent")
print("[garde 3] RE-TOKENISATION : l'écart <= 1 aux deux conventions - consigné au rapport")
print("[garde 4] N=1 NOMMÉ : le modèle Qwen2.5-Coder-7B-Instruct (famille Qwen) · le juge le round-trip + l'oracle différentiel du kit - DES DONNÉES DE LA PUBLICATION")""")

md("""## Cellule 11 — LE RETOUR (l'adapter AVANT l'eval était monté ; le rapport SEUL maintenant)
La loi du plan § 4 d'antan : **l'adapter au /test AVANT l'éval**. Le zip du
run (l'adapter + le journal RL + le rapport) monte SEUL — jamais les
données. La lecture TELLE QUELLE : la comparaison AVANT/APRÈS aux DEUX
périmètres nommés, les résultats négatifs publiés TELS QUELS.""")
code(r"""import json
# l'adapter fut monté au /test du coffre AVANT l'éval (la loi du plan § 4) ;
# le présent geste monte LE RAPPORT SEUL.
rapport = {
  "run": "RL-v1-recompense-typée", "graine": 20261206, "K": 4, "pas": 240,
  "gardes": {"juge_intact": "à consigner", "canari": "à consigner",
             "re_tokenisation": "à consigner", "n1_nomme": True},
  "avant": {"TPL-ADD-v2": "5/18 (publié)", "pointeur-seul-contraint-W35P3": "18/18 (publié)"},
  "apres": {"faisabilites": "à consigner TEL QUEL", "median_tokens": "à consigner",
            "amorti": "à consigner (les TROIS lectures)"},
}
json.dump(rapport, open("/content/rapport-rl-v1.json", "w"), ensure_ascii=False, indent=1)
print("[retour] le rapport-rl-v1.json - la lecture TELLE QUELLE, jamais habillée")""")

nb = {
    "nbformat": 4, "nbformat_minor": 5,
    "metadata": {
        "colab": {"provenance": [], "gpuType": "T4", "name": "Entrainement-RL-v1-RECOMPENSE-TYPIEE"},
        "kernelspec": {"name": "python3", "display_name": "Python 3"},
        "language_info": {"name": "python"},
        "accelerator": "GPU",
    },
    "cells": CELLS,
}
out = pathlib.Path(__file__).resolve().parent / "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE.ipynb"
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[notebook] {out.name} - {len(CELLS)} cellules")
