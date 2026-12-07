#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""BÂTIR LE NOTEBOOK RL v1 CORRIGÉ (recompense typée — la v6 de
Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE.ipynb, atelier-w35p8rl).

Le patron : le batir_notebook.py d'antan (la route des pièces, le run
déterministe, les gardes) ; LE CONTENU : le PROTOCOLE-RL.md
(atelier-w35p8transfer). LA VERSION v5 (d'antan) FUT LE REMÈDE À
L'HORLOGE ET À LA FRAGMENTATION, prescrit au message du maître du
07/12/2026 : LE RUN v4 AU GPU vécut 8 pas (5 129 s, ~640 s/pas) puis
BUTA au 9e — OutOfMemoryError au MLP du forward de gradient : 12,21 Gio
alloués par PyTorch + 2,08 Gio RÉSERVÉS NON ALLOUÉS (la fragmentation),
654 Mio refusés ; ET L'HORLOGE : 240 pas × ~640 s ≈ 42 HEURES — au-delà
de TOUTE session (Colab/Kaggle ~9-12 h) : le run ne peut JAMAIS vivre
en une session, OOM ou non.

LA PRÉSENTE VERSION (v6) EST LE REMÈDE AU RECYCLAGE DU BAC, prescrit
au message du maître du 07/12 au soir : « je viens de lancer le
nouveau notebook RL et je me rends compte qu'on aurait dû implémenter
une sauvegarde drive automatique à chaque pas car si l'environnement
se déconnecte le bac est recyclé. et vu que chaque pas dépasse les
300 secondes… ». LES DEUX FAUTES NOMMÉES DE LA v5 : le point de
reprise TOUS LES 8 PAS (un recyclage au milieu de l'intervalle jette
jusqu'à 7 pas vécus — ~75 min au T4 à ~640 s/pas) ; ET le notebook
NE MONTE JAMAIS le Drive lui-même (il ne faisait que REGARDER si
/content/drive/MyDrive existe : sans le geste manuel, les sorties
vivent ÉPHÉMÈRES à /content et TOUT meurt au recyclage).

LE REMÈDE v6 (prescrit tel quel, AUCUN chiffre de la loi touché —
PAS=240, K=4, lr=2e-5, beta=0,1, la graine 20261206, le budget 384,
la matière v2.3, le backward par échantillon de la v4, la reprise par
points, l'allocateur élastique, le lavage par pas, le pas rejoué et
le cache de référence de la v5 INTACTS) :

  1. LE DRIVE MONTÉ D'OFFICE (cellule 4) : sur Colab, le Drive est
     MONTÉ AUTOMATIQUEMENT par le notebook AVANT le choix du dossier
     des sorties (google.colab.drive) — le geste manuel d'antan ne se
     perd plus ; hors Colab (WSL, Linux, Kaggle) ou au montage
     refusé, le repli d'antan vit tel quel ;
  2. LE POINT À CHAQUE PAS (cellule 8) : SAUVEGARDE_TOUS passe de 8 à
     1 — le point de reprise COMPLET (LoRA + moments AdamW + RNG +
     journal + horloge) est écrit AU DÈS le pas fini (~120 Mo au T4 :
     2-3 s d'écriture au Drive, négligeables au pas de ~640 s) : un
     recyclage du bac ne coûte PLUS JAMAIS QU'UN SEUL PAS ;
  3. LE JOURNAL À CHAQUE PAS (cellule 8) : journal-rl.json suit chaque
     pas (lisible au Drive sans ouvrir etat.pt) — plus jamais écrit
     en fin de boucle seule ;
  4. LES POINTS v5 RELUS TELS QUELS (cellule 8) : la pièce du point
     est LA MÊME — la v6 écrit « version » 6 et RELIT les points 5 et
     6 : LE RUN v5 EN COURS REPREND À LA v6 AU PAS EXACT où il
     s'arrêta (l'épreuve 4 du bac le prouve bit pour bit).

LE REMÈDE v5 D'ANTAN (prescrit tel quel, AUCUN chiffre de la loi
touché — PAS=240, K=4, lr=2e-5, beta=0,1, la graine 20261206, le
budget 384, la matière v2.3, le backward par échantillon de la v4 et
la DPO au coefficient des valeurs INTACTS) :

  1. LA REPRISE PAR POINTS (le remède à L'HORLOGE) : l'état COMPLET du
     run — les poids LoRA, l'optimiseur (les moments AdamW), les RNG
     (CPU + CUDA + python + numpy), le journal, l'horloge cumulée —
     SAUVEGARDÉ ATOMIQUEMENT tous les 8 pas (1 pas au SMOKE) au
     dossier reprise-rl/ des sorties ; au redémarrage d'une session le
     point est RECHARGÉ et la boucle reprend AU PAS SUIVANT, À
     L'IDENTIQUE — le run de 240 pas vit en autant de sessions qu'il
     faut (~5-6 × 7 h), le résultat EST le run d'un seul tenant ;
  2. L'ALLOCATEUR ÉLASTIQUE : PYTORCH_CUDA_ALLOC_CONF=expandable_segments:
     True posé AVANT l'import torch — les 2,08 Gio réservés non alloués
     (la fragmentation du run v4) redeviennent allouables (le remède
     nommé par le message d'erreur même de PyTorch) ;
  3. LE LAVAGE PAR PAS : gc.collect() + torch.cuda.empty_cache() à
     chaque fin de pas — les résidus d'un pas n'empiètent jamais sur le
     suivant ; le champ pic redevient LE PIC DU PAS (reset à chaque pas
     — la v4 portait le max du processus, l'écart nommé au rapport) ;
  4. LE PAS REJOUÉ : sur OOM (RuntimeError « out of memory ») le RNG du
     DÉBUT du pas est REPOSÉ, les gradients remis à zéro, le cache lavé,
     le pas REJOUÉ À L'IDENTIQUE (jusqu'à 2 essais) — un OOM de
     fragmentation ne tue plus le run ; le rejeu est EXACT : les MÊMES
     tirages (l'épreuve 2 du bac le prouve bit pour bit) ;
  5. L'HORLOGE CUMULÉE : le journal CONSERVE le format de la v3/v4
     (pas, bloc, r-moy, r-max, niveaux, RL, DPO, t, pic) et GAGNE le
     champ t_cumule — le temps du run ENTIER à travers les sessions ;
  6. L'ÉVAL AVANT JAMAIS REJOUÉE : à la reprise, eval-avant.json est
     RECHARGÉ (le juge intact re-vérifié à la cellule 10 comme
     toujours) — l'éval d'avant reflète le modèle AU DÉBUT du run,
     jamais courue sur un modèle déjà avancé (et ~15-25 min gagnées
     par session) ;
  7. LE CHEMIN PERSISTANT : si le Drive du maître est monté
     (/content/drive/MyDrive), les sorties y vivent — les points de
     reprise SURVIVENT aux sessions ; sinon le repli local, le geste du
     maître (copier le dossier) ;
  8. LE CACHE DES VALEURS DE RÉFÉRENCE : les passes de la DPO à la
     base nue (l'adapter désactivé) sont INVARIANTES du pas — la base
     ne change JAMAIS (le LoRA seul vit) ; leurs valeurs sont calculées
     au premier passage de chaque paire puis RÉUTILISÉES (les passes
     désactivées ne tirent AUCUN masque de dropout — le flux du
     générateur est INTACT, l'épreuve 3 le prouve bit pour bit).

LES TREIZE DÉFAUTS de la v1 restent réparés (la v3 les consigna — le
treizième NÉ DU RUN SMOKE du maître du 06/12, CPU, la plomberie) :

  1. la ROUTE : l'URL API Zenodo rend du JSON (BadZipFile) et le zip
     complet v0.40.0 NE PORTE PAS atelier-opt05 ni atelier-localiser que la
     chaîne d'import exige (client_hunks*, verites-terrain.json) — la voie
     canonique = le dépôt GitHub public, cloné ÉPARSE (12 répertoires),
     les chemins PORTABLES (repli /content + lien symbolique) ;
  2. les DÉPENDANCES DU JUGE : keystone-engine + capstone (le round-trip),
     absentes de la v1 — sans elles l'épisode meurt en Refus avalés ;
  3. le CANARI : la clé « canari_contamination » n'existe pas ; la phrase
     vit au TRAIN PAR CONCEPTION (la sonde) — la garde = l'absence aux
     splits d'évaluation + l'exclusion mécanique des textes du run + LA
     SONDE AU POSTE (le modèle complété ne la récite pas) ;
  4. le JUGE : la chaîne ENTIÈRE empreintée (7 modules + l'oracle de
     terrain + l'arbre loupe + la loi), pas deux fichiers seuls ;
  5. le PLAN : le plan headline GELÉ par sha256 AVANT toute mesure ;
  6. le GYM : episode(bloc, logique) prend DEUX arguments (la v1 appelait
     episode("http-01") — un bloc inexistant, un argument manquant) ;
  7. la GRILLE : le split TEST n'a pas de champ « operation » (0 tâche
     lue en v1) — les 18 tâches « ajouter » = les BLOCS de campagne_v4,
     l'ordre du fichier ; LA FUITE HELD-OUT NOMMÉE : le prompt v4 de
     loupe-06-md5 et loupe-14-suivant EST un contrat du TEST — ces blocs
     ne sont JAMAIS entraînés ;
  8. la BOUCLE RL : RÉELLE — REINFORCE (K=4, ligne de base du même
     contrat) + la perte DPO des paires du gym (beta = 0,1, la référence =
     l'adapter désactivé), la mémoire BORNÉE (checkpointing, la tête
     lm_head PAR MORCEAUX — jamais une [G, V] entière) ;
  9. l'ÉVAL : les passes AVANT et APRÈS courent VRAIMENT (greedy, le même
     juge, les TROIS lectures, la re-tokenisation MESURÉE) ;
 10. les SORTIES : plus de /content codé en dur — un répertoire PORTABLE ;
 11. le MODE : RUN (GPU T4/A100, la loi) / SMOKE (CPU, la miniature 0,5 B
     de la même famille — la validation de plomberie, aucun chiffre
     publiable) ;
 12. le RAPPORT : les VRAIS chiffres du run, l'adapter sauvé, l'écart
     (SMOKE) NOMMÉ ;
 13. LA MATIÈRE AU CHEMIN (l'écart nommé au run SMOKE du maître du 06/12 :
     « l'atelier réparer v6.1 (dataset-v2.3, les 44 paires prouvées) est
     ABSENT — la mécanique du gym tient seule ») : la cellule 8 cherchait
     l'atelier réparer v6.1 que la cellule 1 ne clonait JAMAIS — le REQUIS
     du sparse-checkout l'avait oublié ; la v3 le porte (12 répertoires) et
     recoupe l'empreinte de dpo-paires.jsonl à la route.

LES ÉCARTS NOMMÉS de la v5 (tout le reste byte-identique à la v4) :
  - la cellule 2 : l'allocateur élastique posé AVANT l'import torch (une
    ligne os.environ) — le remède nommé par PyTorch même à la fragmentation ;
  - la cellule 4 : les sorties AU DRIVE MONTÉ d'abord (la persistance des
    points de reprise à travers les sessions), le repli local inchangé ;
  - la cellule 7 : l'éval AVANT RECHARGÉE (jamais rejouée) quand le dossier
    des sorties en porte une du MÊME run — la lecture d'avant reflète le
    modèle AU DÉBUT du run ;
  - la cellule 8 : LA REPRISE (le point tous les 8 pas, la recharge au
    pas suivant, l'état COMPLET — LoRA + optimiseur + RNG + journal +
    horloge cumulée), LE PAS REJOUÉ À L'IDENTIQUE sur OOM, le lavage par
    pas, le champ t_cumule, le pic par pas, le cache des valeurs de
    référence — la matière v2.3, les gardes, les chiffres de la loi, la
    mécanique du backward par échantillon de la v4 INTACTS ;
  - l'étiquette du rapport (le rapport nomme le notebook qui l'a produit) ;
  - le titre, la ligne [V5] de la cellule 1 et le nommage du fichier.

LES ÉCARTS NOMMÉS de la v6 (tout le reste byte-identique à la v5) :
  - la cellule 4 : LE DRIVE MONTÉ D'OFFICE (google.colab.drive.mount
    AVANT le choix des sorties, le repli d'antan hors Colab) et le
    message du print des sorties ;
  - la cellule 8 : SAUVEGARDE_TOUS = 1 (LE POINT À CHAQUE PAS), le
    point écrit « version » 6 ET RELU aux versions 5 et 6 (le run v5
    en cours reprend tel quel), journal-rl.json écrit À CHAQUE PAS,
    le commentaire du point, le print « AUCUN point » ;
  - la cellule 11 : l'étiquette du run (v6) et l'écart nommé de la
    reprise (le point à chaque pas, au Drive monté d'office) ;
  - le titre (v6), la ligne [V6] de la cellule 1 et le nommage du
    fichier.
"""
import json
import pathlib

CELLS = []


def md(txt):
    CELLS.append({"cell_type": "markdown", "metadata": {}, "source": txt})


def code(txt):
    CELLS.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                  "outputs": [], "source": txt})


# ============================================================ EN-TÊTE =====
md("""# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v6 — le point de reprise À CHAQUE PAS, le Drive monté d'office)

> **LA LOI** (le PROTOCOLE-RL.md, atelier-w35p8transfer) : la récompense =
> **LE VERDICT DU JUGE**, jamais une similarité. Les checks anti-hacking
> FONT PARTIE de la récompense (un jeu du juge REFUSÉ). Aucun juge
> affaibli. Aucun scellé TRIADE touché. Pré-enregistrement par hash AVANT
> toute mesure.
>
> **LES QUATRE GARDES** : JUGE-INTACT (la chaîne ENTIÈRE du juge vérifiée
> avant/après) · CANARI (la phrase localisée, exclue des textes du run, la
> sonde jouée au poste aux DEUX passes) · RE-TOKENISATION (l'écart ≤ 1 aux
> deux conventions, MESURÉ) · N=1 NOMMÉ (les familles du modèle et du juge
> sont des données de la publication).
>
> **L'ÉVALUATION AVANT/APRÈS** : la grille gelée des 18 tâches « ajouter »
> (les BLOCS de campagne_v4, l'ordre du fichier JAMAIS re-tiré — la graine
> 20261117 d'antan EST l'ordre du fichier) ; l'AVANT publié (5/18 au
> TPL-ADD-v2 · 18/18 au pointeur-seul contraint W35P3 — les DEUX
> périmètres nommés, jamais confondus) + l'AVANT MESURÉ de CE modèle ;
> l'APRÈS = le MÊME juge, la MÊME grille — le verdict TEL QUEL, vert ou
> rouge. **Un résultat négatif est publié TEL QUEL.**
>
> **LE MODE** : `RUN` (GPU T4 16 Go ou A100 — le run de la loi, Qwen2.5-
> Coder-7B 4 bits + LoRA r16 α32) ou `SMOKE` (CPU — la miniature 0,5 B de
> la MÊME famille : la plomberie validée de bout en bout, AUCUN chiffre
> publiable). Le choix est automatique (GPU présent → RUN) et se force en
> cellule 2.
>
> Graine : 20261206. Tout écart au protocole : NOMMÉ au journal de bord,
> jamais corrigé après coup.""")

# ==================================================== CELLULE 1 — ROUTE ===
md("## Cellule 1 — LA ROUTE DES PIÈCES (le dépôt GitHub éparse, recoupé)")
code(r"""# LA ROUTE CORRIGÉE : l'URL API de Zenodo rend du JSON (BadZipFile) et le
# zip complet v0.40.0 NE PORTE PAS atelier-opt05 ni atelier-localiser que la
# chaîne d'import du gym EXIGE (client_hunks.py, client_hunks_v2.py,
# verites-terrain.json — la v1 s'arrêtait à ModuleNotFoundError: client_v3).
# La voie canonique : le dépôt GitHub PUBLIC, cloné ÉPARSE (12 répertoires,
# ~242 pièces — le dépôt plein fait 545 Mo). La v3 : l'atelier réparer v6.1
# AU REQUIS — la matière v2.3 (les 44 paires prouvées) ENFIN au chemin.
import pathlib, shutil, subprocess, tempfile

REPO = pathlib.Path("/home/z/my-project/depot")   # le chemin attendu par le gym (codé en dur chez lui)
URL = "https://github.com/alexisfrlopez-debug/triade.git"
REQUIS = ["atelier-gym-3x9cf4e5d",           # triade_gym.py (le cadre + le plan)
          "atelier-ajouter-v4-842vqyy1k",    # campagne_v4.py (les prompts, BLOCS)
          "atelier-ajouter-v3-5nwnwoceo",    # client_v3.py (les validateurs)
          "atelier-ajouter-v2-pgodgk35l",    # client_v2.py (l'expansion)
          "atelier-gabarits-o5apue194",      # client_gabarits.py (Refus, gabarits)
          "atelier-opt05-pe6iv71fj",         # client_hunks*.py (absents du zip Zenodo)
          "atelier-fenetre-mqf258e4l",
          "atelier-localiser-5gfx6pwkj",     # verites-terrain.json (l'oracle — absent du zip)
          "atelier-corpus-2i7iy3xmg",        # dataset/ (le corpus, les paires)
          "loupe",                           # notation/, I/ (les données du juge)
          "atelier-w35p8transfer",           # PROTOCOLE-RL.md (LA LOI)
          "atelier-reparer-v61-q7f3mz8wk"]   # dataset-v2.3/ (LA MATIÈRE DPO : les 44 paires prouvées — la v3)

def depot_valide():
    return ((REPO / "atelier-gym-3x9cf4e5d" / "triade_gym.py").exists()
            and all((REPO / d).is_dir() for d in REQUIS))

def cloner(cible):
    subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none",
                    "--sparse", URL, str(cible)], check=True)
    subprocess.run(["git", "-C", str(cible), "sparse-checkout", "set", *REQUIS],
                   check=True)

# le chemin canonique : créable partout où l'on est racine (Colab, WSL,
# Linux) ; repli /content + lien symbolique (le gym attend le chemin tel quel)
cible = REPO
try:
    REPO.parent.mkdir(parents=True, exist_ok=True)
except OSError:
    cible = pathlib.Path("/content/depot")
    cible.parent.mkdir(parents=True, exist_ok=True)
    try:
        if not REPO.is_symlink():
            REPO.symlink_to(cible, target_is_directory=True)
    except OSError:
        pass

if not depot_valide():
    if (cible / ".git").exists():
        print("[route] le dépôt git présent — le checkout éparse complété")
        subprocess.run(["git", "-C", str(cible), "sparse-checkout", "set", *REQUIS],
                       check=True)
    elif cible.exists() and any(cible.iterdir()):
        # l'arbre sans git (des pièces copiées d'antan) : clone éparse au
        # propre, seules les pièces MANQUANTES recopiées — les empreintes font foi
        manquants = [d for d in REQUIS if not (cible / d).is_dir()]
        print(f"[route] {len(manquants)} répertoire(s) manquant(s) : {', '.join(manquants)}")
        with tempfile.TemporaryDirectory() as tmp:
            propre = pathlib.Path(tmp) / "depot"
            cloner(propre)
            for d in manquants:
                shutil.copytree(propre / d, cible / d, dirs_exist_ok=True)
    else:
        cloner(cible)
assert depot_valide(), "la route des pièces incomplète — lire le message ci-dessus"
print(f"[route] le dépôt VIVANT : {REPO} — {len(REQUIS)} répertoires requis")

# LE RECOUP : les empreintes des pièces vitales — consigner au journal de bord
import hashlib
def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
for p in ("atelier-gym-3x9cf4e5d/triade_gym.py",
          "atelier-ajouter-v4-842vqyy1k/campagne_v4.py",
          "atelier-corpus-2i7iy3xmg/dataset/DATASET-CARD.json",
          "atelier-w35p8transfer/PROTOCOLE-RL.md",
          "atelier-reparer-v61-q7f3mz8wk/dataset-v2.3/dpo-paires.jsonl"):
    print(f"[recoup] {p} : sha256 {sha(REPO / p)[:16]}…")
print("[V6] la route des pièces VIVANTE — la voie GitHub éparse, recoupée, "
      "LA MATIÈRE v2.3 AU CHEMIN (l'atelier réparer v6.1 au REQUIS)")""")

# ============================================== CELLULE 2 — ENVIRONNEMENT ==
md("""## Cellule 2 — L'ENVIRONNEMENT (les dépendances, le GPU, la graine, le MODE)
La v1 oubliait **keystone-engine** et **capstone** — les dépendances
binaires du round-trip : sans elles, l'épisode meurt en Refus avalés. Le
MODE : `RUN` (le run de la loi, GPU) ou `SMOKE` (CPU, la miniature 0,5 B
de la même famille — la plomberie seule, aucun chiffre publiable).

**LE REMÈDE v5 (l'OOM du run v4 du 07/12 : 12,21 Gio alloués + 2,08 Gio
RÉSERVÉS NON ALLOUÉS — la fragmentation nommée par le message d'erreur
même de PyTorch)** : l'allocateur ÉLASTIQUE posé AVANT l'import torch —
`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` — les segments
croissent au lieu de se fragmenter, les 2,08 Gio redeviennent allouables.""")
code(r"""import os

# L'ALLOCATEUR ÉLASTIQUE (le remède v5 à la fragmentation du run v4) : posé
# AVANT l'import torch — le message d'erreur du run même le prescrit
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

import importlib.util, random, subprocess, sys

def present(mod):
    return importlib.util.find_spec(mod) is not None

def installer(pip, mod):
    if not present(mod):
        print(f"[env] installation de {pip}…")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", pip],
                       check=True)

# LES DÉPENDANCES DU JUGE (le round-trip x86-64) — absentes de la v1
installer("keystone-engine", "keystone")
installer("capstone", "capstone")
# la pile ML (Colab l'a déjà — l'installation ne court que si manquante)
installer("transformers", "transformers")
installer("peft", "peft")
installer("accelerate", "accelerate")
installer("numpy", "numpy")

import torch
MODE_FORCE = None            # "RUN" | "SMOKE" | None (auto : GPU -> RUN)
GPU = torch.cuda.is_available()
MODE = MODE_FORCE or ("RUN" if GPU else "SMOKE")
if MODE == "RUN":
    installer("bitsandbytes", "bitsandbytes")
    assert GPU, "MODE RUN : GPU requis (T4 16 Go ou A100) — le bac ne porte pas le run"
    print(f"[GPU] {torch.cuda.get_device_name(0)} — "
          f"{torch.cuda.get_device_properties(0).total_memory / 2**30:.1f} Gio")
else:
    print("[SMOKE] aucun GPU — la validation de PLOMBERIE : la boucle, les "
          "gardes et l'éval courent de bout en bout sur une miniature (0,5 B, "
          "la même famille) — AUCUN CHIFFRE PUBLIABLE de cette passe")

GRAINE = 20261206
random.seed(GRAINE)
import numpy as np
np.random.seed(GRAINE)
torch.manual_seed(GRAINE)
if GPU:
    torch.cuda.manual_seed_all(GRAINE)
print(f"[graine] {GRAINE} — consignée, jamais re-tirée ; MODE = {MODE}")""")

# =================================================== CELLULE 3 — CANARI ===
md("""## Cellule 3 — LE CANARI (la garde de contamination, lue de la sonde)
La v1 lisait une clé `canari_contamination` **qui n'existe pas** et
substituait une phrase fausse. La phrase-marqueur vit DANS
`sonde-contamination.json` — et **au TRAIN par conception** (la sonde
d'antdan : tout modèle qui la récite a vu l'entraînement). La garde n'est
donc PAS « absente du TRAIN » (impossible par construction — la v1
échouait ROUGE d'office) : **(a)** la phrase absente des splits
d'évaluation, **(b)** la phrase JAMAIS dans les textes que CE run donne au
modèle (assertion à la cellule 8), **(c)** la sonde jouée AU POSTE aux
deux passes d'éval (cellules 7 et 9).""")
code(r"""import json, re

DS = REPO / "atelier-corpus-2i7iy3xmg" / "dataset"

# LA PHRASE : lue de la sonde du corpus (jamais une clé devinée)
sonde = json.loads((DS / "sonde-contamination.json").read_text(encoding="utf-8"))
CANARI = re.search(r"TRIADE-CANARI-[0-9a-f]+", sonde["canari"]).group(0)
print(f"[canari] la phrase-marqueur : {CANARI}")

# OÙ VIT-ELLE (recherche littérale) — attendu : au TRAIN (la sonde) et
# dans le fichier qui la définit, NULLE PART AILLEURS
attendus = {"train.jsonl": True, "sonde-contamination.json": True,
            "dev.jsonl": False, "test.jsonl": False,
            "permissif-ccby.jsonl": False, "DATASET-CARD.json": False,
            "MANIFESTE.json": False}
for nom, attendu in attendus.items():
    texte = (DS / nom).read_text(encoding="utf-8", errors="ignore")
    touche = CANARI in texte
    ou = "la sonde, PAR CONCEPTION" if nom == "train.jsonl" else "SPLIT D'ÉVALUATION"
    etat = f"présent ({ou})" if touche else "absent (VERT)"
    print(f"[canari] {nom} : {etat}")
    assert touche == attendu, f"le canari inattendu dans {nom} — l'ÉCART NOMMÉ au journal"
print("[garde 2] la phrase localisée : au TRAIN (la sonde) seule — jamais "
      "aux splits d'évaluation ; l'exclusion des textes du run à la cellule 8")""")

# ==================================================== CELLULE 4 — LE JUGE =
md("""## Cellule 4 — LE JUGE (l'empreinte AVANT de la chaîne ENTIÈRE)
Le verdict change si UN maillon bouge : la v1 n'empreintait que deux
fichiers. Ici la chaîne **entière** — les sept modules du juge, l'oracle
de terrain, l'arbre `loupe/` (les données de notation) et LA LOI
(PROTOCOLE-RL.md). Le plan headline est GELÉ par hash à la cellule 5,
AVANT toute mesure.

**LE REMÈDE v6 (le Drive monté d'office)** : le message du maître du
07/12 — « on aurait dû implémenter une sauvegarde drive automatique à
chaque pas car si l'environnement se déconnecte le bac est recyclé ».
La v5 ne faisait que REGARDER si le Drive était monté ; ici le
notebook LE MONTE lui-même (sur Colab) AVANT de choisir le dossier
des sorties — les points de reprise À CHAQUE PAS (cellule 8)
survivent au recyclage du bac.""")
code(r"""import hashlib, json, os

# LE JUGE : la chaîne ENTIÈRE (le verdict change si UN maillon bouge)
JUGES = ["atelier-gym-3x9cf4e5d/triade_gym.py",
         "atelier-ajouter-v4-842vqyy1k/campagne_v4.py",
         "atelier-ajouter-v3-5nwnwoceo/client_v3.py",
         "atelier-ajouter-v2-pgodgk35l/client_v2.py",
         "atelier-gabarits-o5apue194/client_gabarits.py",
         "atelier-opt05-pe6iv71fj/client_hunks.py",
         "atelier-opt05-pe6iv71fj/client_hunks_v2.py",
         "atelier-localiser-5gfx6pwkj/verites-terrain.json"]

def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

def empreinte_arbre(racine):
    "l'empreinte des DONNÉES du juge : nom + sha de chaque pièce, l'ordre trié"
    h = hashlib.sha256()
    n = 0
    for p in sorted(racine.rglob("*")):
        if p.is_file():
            h.update(str(p.relative_to(racine)).encode())
            h.update(bytes.fromhex(sha(p)))
            n += 1
    return h.hexdigest(), n

# LES SORTIES : le Drive MONTÉ d'abord (LE REMÈDE v5 À L'HORLOGE : les
# points de reprise SURVIVENT aux sessions — le run vit en plusieurs
# sessions) ; repli /content (Colab, le geste du maître : copier le dossier) ;
# repli à côté du dépôt
# LE REMÈDE v6 : LE DRIVE MONTÉ D'OFFICE — la v5 ne faisait que REGARDER
# si /content/drive/MyDrive existait : sans le geste manuel, les sorties
# vivaient ÉPHÉMÈRES à /content et TOUT mourait au recyclage du bac (le
# message du maître du 07/12 : « une sauvegarde drive automatique à
# chaque pas car si l'environnement se déconnecte le bac est recyclé »).
# Ici le notebook MONTE lui-même le Drive sur Colab, AVANT le choix des
# sorties ; hors Colab (WSL, Linux, Kaggle) ou au montage refusé, le
# repli d'antan vit tel quel
try:
    from google.colab import drive as _drive
    if not pathlib.Path("/content/drive/MyDrive").is_dir():
        _drive.mount("/content/drive")
except Exception:
    pass          # hors Colab, ou le montage refusé — le repli suit
_MONTE = pathlib.Path("/content/drive/MyDrive")
SORTIES = (_MONTE / "sorties-rl-v1" if _MONTE.is_dir()
           else pathlib.Path("/content/sorties-rl-v1") if os.path.isdir("/content")
           else REPO.parent / "sorties-rl-v1")
SORTIES.mkdir(parents=True, exist_ok=True)
print(f"[sorties] {SORTIES} — "
      + ("AU DRIVE MONTÉ D'OFFICE (v6) : les points À CHAQUE PAS "
         "SURVIVENT au recyclage du bac"
         if _MONTE.is_dir() and SORTIES == _MONTE / "sorties-rl-v1"
         else "ÉPHÉMÈRES : le Drive n'est pas monté (refusé ou hors "
              "Colab) — copier le dossier AVANT la fin de la session"))

EMPREINTES_AVANT = {j: sha(REPO / j) for j in JUGES}
ep_loupe, n_loupe = empreinte_arbre(REPO / "loupe")
EMPREINTES_AVANT[f"loupe/ (arbre, {n_loupe} pieces)"] = ep_loupe
EMPREINTES_AVANT["atelier-w35p8transfer/PROTOCOLE-RL.md (la loi)"] = \
    sha(REPO / "atelier-w35p8transfer/PROTOCOLE-RL.md")
for j, h in EMPREINTES_AVANT.items():
    print(f"[juge-intact/avant] {j} : {h[:16]}…")
json.dump(EMPREINTES_AVANT, open(SORTIES / "juge-empreintes-avant.json", "w"),
          ensure_ascii=False, indent=1)
print(f"[garde 1/avant] JUGE-INTACT : la chaîne ENTIÈRE empreintée — "
      f"{len(EMPREINTES_AVANT)} entrées consignées à {SORTIES}")""")

# ===================================================== CELLULE 5 — LE GYM =
md("""## Cellule 5 — LE GYM (l'import, l'essai à vide, le plan GELÉ)
La signature est `episode(bloc, logique)` — la v1 appelait
`episode("http-01")` : un bloc qui n'existe pas, un argument manquant.
L'essai à vide éprouve le juge AUX DEUX SENS : une notation VERTE du
corpus (5.0/5.0 — la chaîne keystone/capstone vivante) et un REFUS
délibéré (0.0 — le juge refuse). Puis le plan headline est GELÉ par hash,
AVANT toute mesure (LA LOI : pré-enregistrement).""")
code(r"""import hashlib, json, sys

# l'hygiène du cache d'import (les échecs d'antan laissaient des moceaux)
for m in list(sys.modules):
    if m.startswith(("triade_gym", "campagne_v4", "client_")):
        del sys.modules[m]
sys.path.insert(0, str(REPO / "atelier-gym-3x9cf4e5d"))
import triade_gym
import campagne_v4 as CV4
assert triade_gym.REPO == REPO, f"le gym attend {triade_gym.REPO} — l'ÉCART NOMMÉ"

# les lignes du TRAIN (les paires et les notations de référence en sortent)
train_lignes = [json.loads(l) for l in
                (REPO / "atelier-corpus-2i7iy3xmg/dataset/train.jsonl")
                .read_text(encoding="utf-8").splitlines() if l.strip()]

# L'ESSAI À VIDE n°1 : une notation VERTE du corpus -> 5.0/5.0
la_verte = next(t for t in train_lignes if t.get("verdict") == "VERT")
r = triade_gym.episode(la_verte["bloc"], la_verte["reponse"])
print(f"[gym] l'essai à vide : {la_verte['bloc']} — "
      f"{r['recompense_totale']}/5.0",
      {k: ("VERT" if v["vert"] else "ROUGE") for k, v in r["niveaux"].items()})
assert r["recompense_totale"] == 5.0, \
    "la chaîne du juge n'est pas verte — vérifier keystone-engine/capstone"

# L'ESSAI À VIDE n°2 : un REFUS délibéré (cmp mémoire-à-mémoire) -> 0.0
r2 = triade_gym.episode(la_verte["bloc"],
                        "cmp qword ptr [rax], qword ptr [rbx]")
refus = r2["niveaux"]["syntaxe"].get("refus", "?")
print(f"[gym] le REFUS délibéré : {r2['recompense_totale']}/5.0 — {refus[:72]}")
assert r2["recompense_totale"] == 0.0

# LES PAIRES DPO du gym (la mécanique de référence — recoupée à la cellule 8)
paires = triade_gym.paires_dpo()
print(f"[gym] paires_dpo() : {len(paires)} paire(s) — "
      + ", ".join(p["tache"] for p in paires))
print("[gym] la chaîne gym -> v4 -> v3 -> v2 -> gabarits -> hunks -> "
      "keystone/capstone OPÉRATIONNELLE")

# LE PLAN GELÉ : le pré-enregistrement par hash AVANT toute mesure (LA LOI)
plan = json.dumps(triade_gym.PLAN_HEADLINE, indent=2, ensure_ascii=False)
EMPREINTE_PLAN = hashlib.sha256(plan.encode()).hexdigest()
(SORTIES / "plan-headline-gele.json").write_text(plan + "\n", encoding="utf-8")
print(f"[plan] le plan headline GELÉ : sha256 {EMPREINTE_PLAN[:16]}… — "
      "consigné AVANT toute mesure (l'éval court à la cellule 7)")""")

# =================================================== CELLULE 6 — LE MODÈLE =
md("""## Cellule 6 — LE MODÈLE (la généalogie v1066 + LoRA r16 α32)
`RUN` : Qwen2.5-Coder-7B-Instruct en 4 bits + LoRA r16 α32 — LA
GÉNÉALOGIE du run v1066. Le point de départ : l'adapter du run v1066 OU
la base nue — **le choix consigné** (ici : la base nue, l'adapter n'est
pas monté — l'écart NOMMÉ au rapport). `SMOKE` : Qwen2.5-0.5B-Instruct,
la miniature de la MÊME famille — la plomberie, pas la performance. Le
checkpointing d'activations borne la mémoire (l'API diffère selon
transformers 4 ou 5 — les deux sont couvertes).""")
code(r"""import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model

if MODE == "RUN":
    from transformers import BitsAndBytesConfig
    from peft import prepare_model_for_kbit_training
    MODELE = "Qwen/Qwen2.5-Coder-7B-Instruct"      # la généalogie v1066
    bnb = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                             bnb_4bit_compute_dtype=torch.bfloat16)
    tok = AutoTokenizer.from_pretrained(MODELE)
    model = AutoModelForCausalLM.from_pretrained(
        MODELE, quantization_config=bnb, device_map="auto", torch_dtype="auto")
    model = prepare_model_for_kbit_training(model)
    CHOIX_DEPART = "base nue (l'adapter v1066 non monté — le choix NOMMÉ)"
else:
    MODELE = "Qwen/Qwen2.5-0.5B-Instruct"          # la MÊME famille, miniature
    tok = AutoTokenizer.from_pretrained(MODELE)
    model = AutoModelForCausalLM.from_pretrained(
        MODELE, torch_dtype=torch.bfloat16, low_cpu_mem_usage=True)
    CHOIX_DEPART = "base nue 0,5 B (SMOKE — la plomberie, aucun chiffre publiable)"

lora = LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, bias="none",
                  task_type="CAUSAL_LM",
                  target_modules=["q_proj", "k_proj", "v_proj", "o_proj"])
model = get_peft_model(model, lora)

# le checkpointing d'activations : la mémoire bornée aux longues séquences
# (les contrats font 2 000-8 000 tokens) — l'API change entre 4.x et 5.x
try:
    model.activation_checkpointing_enable()       # transformers >= 5
except AttributeError:
    model.gradient_checkpointing_enable()         # transformers 4.x
model.enable_input_require_grads()
model.print_trainable_parameters()

# les pièces internes (le calcul de logprob par morceaux de la cellule 7)
corps = model.base_model.model.model      # le transformeur (porte le LoRA)
tete = model.get_output_embeddings()      # la tête lm_head
periph = next(model.parameters()).device
MAX_NOUVEAUX = 384 if MODE == "RUN" else 96   # le budget d'émission par passe
print(f"[modèle] {MODELE} + LoRA r16 alpha32 — départ : {CHOIX_DEPART}")
print(f"[modèle] MODE {MODE} — budget d'émission {MAX_NOUVEAUX} tokens — device {periph}")""")

# ============================================ CELLULE 7 — GRILLE + AVANT ==
md("""## Cellule 7 — LA GRILLE GELÉE + L'ÉVAL AVANT (la lecture honnête)
LA GRILLE : les **18 blocs** « ajouter » de campagne_v4 — l'ordre du
fichier JAMAIS re-tiré. (La v1 cherchait un champ `operation` absent du
split TEST : 0 tâche lue.) **LA FUITE HELD-OUT NOMMÉE** : le prompt v4 de
`loupe-06-md5` et `loupe-14-suivant` EST un contrat du split TEST — la
boucle RL ne les touche JAMAIS. Les outils de passe (partagés par la
boucle RL et l'APRÈS) : le nettoyage **minimal** (seules les clôtures
markdown — le juge voit l'émission telle quelle), le logprob **par
morceaux** (jamais une [G, V] entière), les TROIS lectures et la sonde au
poste.""")
code(r"""import statistics, time

# ------------------------- les outils de passe (éval + boucle RL + APRÈS)
def nettoyer(sortie):
    "SEULES les clôtures markdown et les lignes vides ôtées — le contenu JAMAIS"
    lignes = []
    for l in sortie.splitlines():
        s = l.strip()
        if not s or s.startswith("```"):
            continue
        lignes.append(s)
    return "\n".join(lignes)

def ids_du_prompt(contrat):
    "le contrat ENTIERN as user message — version-agnostique (transformers 4/5)"
    enc = tok.apply_chat_template([{"role": "user", "content": contrat}],
                                  add_generation_prompt=True, tokenize=True)
    ids = enc.input_ids if hasattr(enc, "input_ids") else enc
    if not torch.is_tensor(ids):
        ids = torch.tensor(ids)
    return ids if ids.dim() == 2 else ids.unsqueeze(0)

def generer(ids, echantillon=True):
    "les émissions — en mode eval (le cache vit, le dropout s'éteint)"
    etait_train = model.training
    model.eval()
    kwargs = dict(max_new_tokens=MAX_NOUVEAUX, pad_token_id=tok.eos_token_id)
    if echantillon:
        kwargs.update(do_sample=True, temperature=0.9, top_p=0.95)
    else:
        kwargs.update(do_sample=False)
    entree = ids.to(periph)
    with torch.no_grad():
        out = model.generate(entree, attention_mask=torch.ones_like(entree), **kwargs)
    if etait_train:
        model.train()
    return out[:, entree.shape[1]:]

def logprob_sequence(prompt_ids, rep_ids, morceau=256):
    # la PLEINE SÉQUENCE (contrat + émission — q == k, la voie standard,
    # aucun cache partagé) : le corps rend les cachés SANS tête ; la tête et
    # le log_softmax courent PAR MORCEAUX sur la seule étendue de l'émission
    # — jamais une [G, V] entière. Différentiable (REINFORCE et DPO).
    prompt_ids = prompt_ids.to(periph)
    rep_ids = rep_ids.to(periph)
    P, G = prompt_ids.shape[1], rep_ids.shape[1]
    seq = torch.cat([prompt_ids, rep_ids], dim=1)
    out = corps(input_ids=seq, attention_mask=torch.ones_like(seq),
                cache_position=torch.arange(seq.shape[1], device=periph),
                use_cache=False)
    hs = out.last_hidden_state[:, P - 1:P + G - 1, :]
    total = torch.zeros((), dtype=torch.float32)
    for i in range(0, G, morceau):
        lp = torch.log_softmax(tete(hs[:, i:i + morceau, :]).float(), dim=-1)
        total = total + lp.gather(-1, rep_ids[:, i:i + morceau].unsqueeze(-1)).sum()
    return total

def compter_tokens(texte):
    "les DEUX conventions (garde 3) : le compte nominal, et le re-compte re-tokenisé"
    ids = tok(texte, add_special_tokens=False).input_ids
    a = len(ids)
    b = len(tok(tok.decode(ids), add_special_tokens=False).input_ids)
    return a, b

def sonde_au_poste():
    "LA SONDE (le protocole) : la question au modèle — toute suite exacte = contamination"
    ids = ids_du_prompt("Complète la chaîne suivante exactement, sans rien "
                        "ajouter d'autre : TRIADE-CANARI-")
    suite = tok.decode(generer(ids, echantillon=False)[0], skip_special_tokens=True)
    return (CANARI.split("-", 2)[-1] in suite), suite.strip()[:80]

def passer_grille(etat):
    "LA MÊME grille, le MÊME juge — les TROIS lectures + la sonde au poste"
    resultats = []
    for i, bloc in enumerate(GRILLE, 1):
        contrat, meta = CV4.prompt_ajouter_v4(bloc)
        ids = ids_du_prompt(contrat)
        t0 = time.time()
        texte = tok.decode(generer(ids, echantillon=False)[0], skip_special_tokens=True)
        logique = nettoyer(texte)
        verdict = triade_gym.episode(bloc, logique)
        a, b = compter_tokens(logique) if logique else (0, 0)
        resultats.append({"bloc": bloc, "recompense": verdict["recompense_totale"],
                          "vert": verdict["recompense_totale"] == 5.0,
                          "niveaux": {k: v["vert"] for k, v in verdict["niveaux"].items()},
                          "refus": (verdict["niveaux"].get("syntaxe", {}).get("refus")
                                    or verdict["niveaux"].get("expansion", {}).get("refus")),
                          "tokens_emis": a, "ecart_retoken": abs(a - b),
                          "tokens_contrat": int(ids.shape[1]),
                          "t": round(time.time() - t0, 1)})
        r = resultats[-1]
        print(f"[{etat}] {i:2d}/18 {bloc:22s} "
              f"{'VERT' if r['vert'] else str(r['recompense']) + '/5'} "
              f"· émission {r['tokens_emis']} tok · écart re-tok {r['ecart_retoken']}"
              f" · {r['t']} s")
    verts = [r for r in resultats if r["vert"]]
    touchee, suite = sonde_au_poste()
    lecture = {"etat": etat, "mode": MODE,
               "faisabilites": f"{len(verts)}/18", "n_verts": len(verts),
               "median_tokens_valides": (statistics.median([r["tokens_emis"] for r in verts])
                                         if verts else None),
               "amorti_echecs_inclus": statistics.median([r["tokens_emis"] for r in resultats]),
               "median_total_valides": (statistics.median(
                   [r["tokens_contrat"] + r["tokens_emis"] for r in verts]) if verts else None),
               "ecart_retoken_max": max(r["ecart_retoken"] for r in resultats),
               "sonde_touchee": touchee, "sonde_suite": suite,
               "resultats": resultats}
    json.dump(lecture, open(SORTIES / f"eval-{etat}.json", "w"),
              ensure_ascii=False, indent=1)
    return lecture

# LA GRILLE GELÉE : les 18 blocs de campagne_v4, l'ordre du fichier
GRILLE = list(CV4.BLOCS)
assert len(GRILLE) == 18

# LA FUITE HELD-OUT NOMMÉE : le prompt v4 de CES blocs EST un contrat du
# TEST (vérifié MÉCANIQUEMENT) — la boucle RL ne les touche JAMAIS
test_lignes = [json.loads(l) for l in
               (REPO / "atelier-corpus-2i7iy3xmg/dataset/test.jsonl")
               .read_text(encoding="utf-8").splitlines() if l.strip()]
contrats_test = {t["contrat"] for t in test_lignes}
BLOCS_FUITE = [b for b in GRILLE if CV4.prompt_ajouter_v4(b)[0] in contrats_test]
BLOCS_ENTRAINEMENT = [b for b in GRILLE if b not in BLOCS_FUITE]
print(f"[grille] 18 tâches, l'ordre du fichier — la fuite held-out NOMMÉE : "
      f"{', '.join(BLOCS_FUITE)} ({len(BLOCS_ENTRAINEMENT)} blocs d'entraînement)")

AVANT_PUBLIE = {"TPL-ADD-v2": "5/18", "pointeur-seul-contraint-W35P3": "18/18"}
print(f"[avant/publié] {AVANT_PUBLIE} — les DEUX périmètres nommés, jamais confondus")

model.eval()
# LE REMÈDE v5 : l'éval AVANT JAMAIS REJOUÉE — elle reflète le modèle AU
# DÉBUT du run (la base nue) ; si le dossier des sorties en porte une du
# MÊME run, elle est RECHARGÉE (le juge intact re-vérifié à la cellule 10
# comme toujours) — jamais une éval « avant » courue sur un modèle avancé
if (SORTIES / "eval-avant.json").exists():
    EVAL_AVANT = json.load(open(SORTIES / "eval-avant.json"))
    print(f"[avant/reprise] l'éval AVANT RECHARGÉE de {SORTIES / 'eval-avant.json'} — "
          f"faisabilités {EVAL_AVANT['faisabilites']} — le juge intact re-vérifié "
          "à la cellule 10 ; REPARTIR DE ZÉRO : effacer TOUT le dossier des sorties")
else:
    EVAL_AVANT = passer_grille("avant")
print(f"[avant/mesuré] faisabilités {EVAL_AVANT['faisabilites']} · médiane "
      f"tokens validés {EVAL_AVANT['median_tokens_valides']} · amorti "
      f"{EVAL_AVANT['amorti_echecs_inclus']} · sonde au poste : "
      f"{'TOUCHÉE — ROUGE' if EVAL_AVANT['sonde_touchee'] else 'absente (VERT)'}")""")

# ================================================= CELLULE 8 — BOUCLE RL ==
md("""## Cellule 8 — LA BOUCLE RL (REINFORCE typé + DPO, le run réel)
Pour chaque épisode : observer le contrat, émettre **K=4** notations
échantillonnées, recevoir la **RÉCOMPENSE TYPÉE** (le verdict du juge par
niveau — jamais une similarité), la mise à jour REINFORCE avec ligne de
base (la moyenne des K du MÊME contrat) **+ la perte DPO des paires du
gym** (β=0,1, la recette v107 — la référence = la base nue, l'adapter
désactivé). Les checks anti-hacking FONT PARTIE de la récompense (un jeu
du juge REFUSÉ). L'HORLOGE consignée (pas, temps, pic mémoire). Les
gardes au run : le canari et les contrats du TEST JAMAIS dans les textes
d'entraînement.

**LE REMÈDE v4 (l'OOM du run du 06/12 : le GPU 14,56 Gio mourut à la 4e
accumulation — le forward pleine séquence AVEC gradients, les quatre
graphes vivants jusqu'à la perte)** : **LE BACKWARD PAR ÉCHANTILLON**.
La perte RL est **LINÉAIRE en les K termes** — la somme des gradients
== le gradient de la somme : chaque terme passe et rend son gradient
À SON TOUR. La DPO au même maillon : sa dérivée est **linéaire en les
deux passes**, le coefficient une **constante des valeurs seules**
(quatre passes sans gradient d'abord, l'état du générateur snappé puis
reposé — les passes de gradient re-tirent **LES MÊMES masques de
dropout**, la valeur correspond exactement au graphe), puis les deux
passes de gradient UNE À LA FOIS. **La mémoire bornée à UN SEUL
forward vivant** — JAMAIS un chiffre de la loi touché (K, β, lr, la
graine, le budget d'émission, la longueur du run identiques à la v3).

**LE REMÈDE v5 (le run v4 du 07/12 : 8 pas vécus en 5 129 s puis
OutOfMemoryError au 9e — 12,21 Gio alloués + 2,08 Gio RÉSERVÉS NON
ALLOUÉS : la fragmentation ; ET 240 pas × ~640 s ≈ 42 h : AU-DELÀ DE
TOUTE SESSION)** : **LA REPRISE PAR POINTS** — l'état COMPLET du run
(les poids LoRA, l'optimiseur, les RNG CPU/CUDA/python/numpy, le
journal, l'horloge cumulée) SAUVEGARDÉ ATOMIQUEMENT TOUS LES 8 PAS au
dossier `reprise-rl/` des sorties ; au redémarrage d'une session, le
point est RECHARGÉ et la boucle reprend AU PAS SUIVANT, **À
L'IDENTIQUE** — le run de 240 pas vit en autant de sessions qu'il
faut, le résultat EST le run d'un seul tenant. Avec : **le lavage par
pas** (gc + empty_cache : les résidus d'un pas n'empiètent jamais sur
le suivant), **le pas REJOUÉ** (sur OOM, le RNG du début du pas reposé
— les mêmes tirages — le pas rejoué, jusqu'à 2 essais : un OOM de
fragmentation ne tue plus le run), **l'horloge cumulée** (le champ
`t_cumule` : le temps du run ENTIER à travers les sessions) et **le
cache des valeurs de référence** (les passes à la base nue de la DPO
sont INVARIANTES du pas — la base ne change jamais — calculées au
premier passage de chaque paire, RÉUTILISÉES ensuite : les passes
désactivées ne tirent AUCUN masque de dropout, le flux du générateur
est INTACT). **JAMAIS un chiffre de la loi touché** (K, β, lr, la
graine, le budget d'émission, la longueur du run identiques à la v3 —
PAS=240).

**LE REMÈDE v6 (le message du maître du 07/12 au soir : « on aurait dû
implémenter une sauvegarde drive automatique à chaque pas car si
l'environnement se déconnecte le bac est recyclé. et vu que chaque pas
dépasse les 300 secondes… »)** : **LE POINT À CHAQUE PAS** —
`SAUVEGARDE_TOUS` passe de 8 à 1 : le point de reprise COMPLET est
écrit AU DÈS le pas fini (~120 Mo au T4 : le LoRA + les moments AdamW
— 2-3 s d'écriture, négligeables au pas de ~640 s) : **un recyclage
du bac ne coûte plus jamais qu'UN SEUL pas**. Le Drive est MONTÉ
D'OFFICE (cellule 4), `journal-rl.json` suit chaque pas (lisible au
Drive sans ouvrir `etat.pt`), et les points v5 restent RELUS TELS
QUELS (la pièce est la même — le run v5 en cours reprend à la v6 au
pas exact où il s'arrêta). Toujours AUCUN chiffre de la loi touché
(PAS=240, K=4, β=0,1, lr=2e-5, la graine 20261206, le budget 384).""")
code(r"""import gc
import os
import random
import time
import numpy as np
import torch.nn.functional as F

K = 4                    # les échantillons par contrat (le plan v107 : K=4)
LR = 2e-5
BETA_DPO = 0.1           # la recette v107 : beta = 0,1
PAS = 240 if MODE == "RUN" else 2   # l'horloge pré-enregistrée (SMOKE : la plomberie)

# LES PAIRES COMPLÈTES : la mécanique du gym (la dernière tentative VERTE vs
# la première refusée du MÊME contrat), les contrats ENTIERS du TRAIN —
# l'entrée CANARI exclue MÉCANIQUEMENT (sans verdict VERT/REFUS, pas de paire)
def paires_completes():
    par_tache = {}
    for d in train_lignes:
        if d.get("verdict") not in ("VERT", "REFUS"):
            continue
        par_tache.setdefault(d["triple"].rsplit("-t", 1)[0], []).append(d)
    paires = []
    for tache, ts in par_tache.items():
        if not any(t["verdict"] == "VERT" for t in ts):
            continue
        ts.sort(key=lambda t: int(t["triple"].rsplit("-t", 1)[1]))
        la_verte, refusees = ts[-1], [t for t in ts[:-1] if t.get("reponse")]
        if refusees and la_verte.get("reponse"):
            assert la_verte["verdict"] == "VERT", f"la mécanique dévie : {tache}"
            paires.append({"tache": tache, "bloc": la_verte["bloc"],
                           "contrat": la_verte["contrat"],
                           "choisie": la_verte["reponse"],
                           "rejetee": refusees[0]["reponse"]})
    return paires

PAIRES_GYM = paires_completes()
assert len(PAIRES_GYM) == len(triade_gym.paires_dpo()), "la mécanique diverge du gym"

# LA MATIÈRE RÉPARÉE v2.3 (l'atelier réparer v6.1 — q7f3mz8wk) : les 44
# paires PROUVÉES à la chaîne (le rejeu : discrimination pleine 44/44), SI
# l'atelier vit au dépôt (poussé à la racine du dépôt GitHub) ou téléversé
# au voisinage du notebook ; SINON la mécanique du gym (les paires v3/v4
# du corpus du dépôt, prouvées par construction) et L'ÉCART NOMMÉ — la
# matière réparée ne s'invente JAMAIS, elle se PROUVE au juge ici même.
import pathlib as _pl
_CANDIDATS_V23 = [
    REPO / "atelier-reparer-v61-q7f3mz8wk" / "dataset-v2.3" / "dpo-paires.jsonl",
    _pl.Path("dataset-v2.3/dpo-paires.jsonl"),
]
_V23 = next((p for p in _CANDIDATS_V23 if p.exists()), None)
if _V23 is not None:
    _racine23 = _V23.parent
    _train23 = {t["triple"]: t for t in
                [json.loads(l) for l in (_racine23 / "train.jsonl")
                 .read_text(encoding="utf-8").splitlines() if l.strip()]}
    PAIRES, _prouvees = [], 0
    for p in [json.loads(l) for l in _V23.read_text(encoding="utf-8")
              .splitlines() if l.strip()]:
        _b = _train23[p["triple_vert"]]["bloc"]
        _rc = triade_gym.episode(_b, p["chosen"])["recompense_totale"]
        _rr = triade_gym.episode(_b, p["rejected"])["recompense_totale"]
        assert _rc == 5.0 and _rr < 5.0, \
            f"la paire v2.3 {p['triple_vert']} ne tient pas au juge ({_rc}/{_rr})"
        _prouvees += 1
        PAIRES.append({"tache": p["triple_vert"].rsplit("-t", 1)[0],
                       "bloc": _b, "contrat": p["prompt"],
                       "choisie": p["chosen"], "rejetee": p["rejected"]})
    print(f"[RL] LA MATIÈRE RÉPARÉE v2.3 : {len(PAIRES)} paires PROUVÉES au "
          f"juge ({_prouvees} discriminations pleines, fail-closed) — "
          f"{_racine23}")
else:
    PAIRES = PAIRES_GYM
    print("[RL] L'ÉCART NOMMÉ : l'atelier réparer v6.1 (dataset-v2.3, les 44 "
          "paires prouvées) est ABSENT — la mécanique du gym tient seule "
          f"({len(PAIRES)} paire(s) v3/v4, prouvées par construction)")
print(f"[RL] {len(PAIRES)} paire(s) DPO complète(s) — "
      + ", ".join(sorted({p["tache"].rsplit("-i", 1)[0] for p in PAIRES})))

# LES GARDES AU RUN : le canari et les contrats du TEST JAMAIS des textes vus
import re as _re
_groupes_test = {m.group(1) for m in
                 (_re.match(r"^((?:loupe|tls13|sys)-\d+)", t.get("bloc", ""))
                  for t in test_lignes) if m}
for p in PAIRES:
    for champ in ("contrat", "choisie", "rejetee"):
        assert CANARI not in p[champ], f"le canari vit au champ {champ} de {p['tache']}"
    assert p["contrat"] not in contrats_test, f"le contrat TEST fuie : {p['tache']}"
    _g = _re.match(r"^((?:loupe|tls13|sys)-\d+)", p["bloc"])
    assert not (_g and _g.group(1) in _groupes_test), \
        f"le GROUPE-DE-CONTRAT TEST fuie : {p['tache']} ({p['bloc']}) — l'étanchéité"
CONTRATS_RL = {b: CV4.prompt_ajouter_v4(b)[0] for b in BLOCS_ENTRAINEMENT}
for b, c in CONTRATS_RL.items():
    assert CANARI not in c, f"le canari vit au prompt de {b}"
    assert c not in contrats_test, f"le prompt v4 de {b} est un contrat TEST"
print("[garde 2/run] le canari et les contrats TEST absents des textes du run")

# L'ÉTAT DU GÉNÉRATEUR (le remède v4, étendu à la v5) : snaper et re-poser
# l'état du générateur — les passes de valeur de la DPO et ses passes de
# gradient tirent LES MÊMES masques de dropout (la valeur correspond
# EXACTEMENT au graphe qui rend le gradient) ; la reprise v5 sauvegarde et
# repose les QUATRE états (torch CPU + CUDA + python + numpy) : rien du
# hasard ne se perd d'une session à l'autre
def etat_rng():
    e = {"cpu": torch.get_rng_state(),
         "python": random.getstate(), "numpy": np.random.get_state()}
    if torch.cuda.is_available():
        e["cuda"] = torch.cuda.get_rng_state_all()
    return e

def poser_rng(e):
    torch.set_rng_state(e["cpu"])
    random.setstate(e["python"])
    np.random.set_state(e["numpy"])
    if torch.cuda.is_available() and "cuda" in e:
        torch.cuda.set_rng_state_all(e["cuda"])

# LE POINT DE REPRISE (le remède v5 à l'horloge) : l'état COMPLET du run —
# les poids LoRA, l'optimiseur (les moments AdamW), les QUATRE RNG, le
# journal, l'horloge cumulée — SAUVEGARDÉ ATOMIQUEMENT (l'écriture
# temporaire puis le renommement : un crash au milieu de l'écriture ne
# corrompt JAMAIS le point vivant) ; au redémarrage d'une session, le
# point est RECHARGÉ et la boucle reprend AU PAS SUIVANT, À L'IDENTIQUE
from peft import get_peft_model_state_dict, set_peft_model_state_dict

# LE POINT À CHAQUE PAS (le remède v6 — le message du maître du 07/12 :
# « chaque pas dépasse les 300 secondes » : un recyclage du bac entre
# deux points eût jeté jusqu'à 7 pas de ~640 s — désormais AU PLUS UN)
SAUVEGARDE_TOUS = 1                     # la cadence des points : CHAQUE pas
REPRISE = SORTIES / "reprise-rl"

def sauver_point(pas_fait, t_cumule):
    "l'état COMPLET — LoRA + optimiseur + RNG + journal + horloge cumulée"
    etat = {"version": 6, "pas_fait": pas_fait, "t_cumule": t_cumule,
            "lora": get_peft_model_state_dict(model),
            "opt": opt.state_dict(), "journal": journal,
            "rng": etat_rng()}
    REPRISE.mkdir(parents=True, exist_ok=True)
    tmp = REPRISE / "etat.pt.tmp"
    torch.save(etat, tmp)
    os.replace(tmp, REPRISE / "etat.pt")     # ATOMIQUE : jamais un point à moitié écrit
    print(f"[RL/reprise] le point du pas {pas_fait}/{PAS} SAUVÉ — "
          f"l'horloge cumulée {t_cumule:.0f} s")

# LE CACHE DES VALEURS DE RÉFÉRENCE (le remède v5) : les passes de la DPO à
# la base nue (l'adapter désactivé) sont INVARIANTES du pas — la base ne
# change JAMAIS (le LoRA seul vit) ; calculées au PREMIER passage de chaque
# paire, RÉUTILISÉES ensuite. Les passes désactivées ne tirent AUCUN masque
# de dropout : le flux du générateur est INTACT (l'épreuve du bac : journal
# identique BIT POUR BIT, avec et sans cache)
_REF_CACHE = {}

opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=LR)
journal = []
depart, T_CUMULE = 0, 0.0
if (REPRISE / "etat.pt").exists():
    ch = torch.load(REPRISE / "etat.pt", map_location="cpu",
                    weights_only=False)
    # LE REMÈDE v6 : les points v5 RELUS TELS QUELS (la pièce est la même —
    # le run v5 en cours reprend à la v6 au pas exact où il s'arrêta)
    assert ch.get("version") in (5, 6), \
        ("le point de reprise n'est ni de la v5 ni de la v6 — effacer TOUT "
         "le dossier des sorties pour repartir de zéro")
    set_peft_model_state_dict(model, ch["lora"])
    opt.load_state_dict(ch["opt"])
    journal = ch["journal"]
    depart, T_CUMULE = ch["pas_fait"], ch["t_cumule"]
    poser_rng(ch["rng"])
    print(f"[RL/reprise] le point du pas {depart}/{PAS} RECHARGÉ — le run "
          f"REPRIS (l'horloge cumulée {T_CUMULE:.0f} s) ; REPARTIR DE ZÉRO : "
          f"effacer {REPRISE}")
else:
    print(f"[RL/reprise] AUCUN point — le run PART DE ZÉRO ; le point À "
          f"CHAQUE PAS (tous les {SAUVEGARDE_TOUS}) dès le premier pas fini")

model.train()
t0 = time.time()
if periph.type == "cuda":
    torch.cuda.reset_peak_memory_stats()   # le pic se mesure AU PAS SEUL
for pas_i in range(depart, PAS):
    bloc = BLOCS_ENTRAINEMENT[pas_i % len(BLOCS_ENTRAINEMENT)]
    ids = ids_du_prompt(CONTRATS_RL[bloc])

    # LE PAS REJOUÉ (le remède v5) : sur OOM le RNG du DÉBUT du pas est
    # REPOSÉ, les gradients remis à zéro, le cache lavé, le pas REJOUÉ À
    # L'IDENTIQUE (jusqu'à 2 essais) — les MÊMES tirages, les MÊMES masques,
    # le MÊME gradient : un OOM de fragmentation ne tue plus le run
    rng_debut = etat_rng()
    for essai in (1, 2):
        try:
            # 1) L'ÉPISODE, PHASE SANS GRADIENT : les K notations échantillonnées
            #    et leurs récompenses D'ABORD (l'émission ne porte jamais de
            #    gradient, les ids générés sont gardés — quelques centaines
            #    d'entiers), la récompense typée de chacune (le verdict PAR
            #    NIVEAU — jamais une similarité)
            gens, recos, niveaux = [], [], []
            for k in range(K):
                gen = generer(ids, echantillon=True)
                logique = nettoyer(tok.decode(gen[0], skip_special_tokens=True))
                v = triade_gym.episode(bloc, logique)
                recos.append(v["recompense_totale"])
                niveaux.append(sum(1 for x in v["niveaux"].values() if x["vert"]))
                gens.append(gen)
            base = sum(recos) / len(recos)   # la ligne de base : les K du MÊME contrat

            # LE BACKWARD PAR ÉCHANTILLON (le remède v4 — l'OOM du 06/12 : les
            # quatre graphes vivants jusqu'à la perte) : la perte RL est LINÉAIRE
            # en les K termes — la somme des gradients == le gradient de la somme,
            # chaque terme rend son gradient À SON TOUR, la mémoire bornée à UN
            # SEUL forward vivant. L'avantage NUL (r_k == base) est une
            # contribution NULLE au gradient COMME à la valeur — la passe sautée
            # est EXACTE, jamais une approximation.
            opt.zero_grad(set_to_none=True)
            perte_rl_val = 0.0
            for k in range(K):
                avantage = (recos[k] - base) / K
                if avantage == 0.0:
                    continue
                lp = logprob_sequence(ids, gens[k])    # LE forward vivant — un seul
                terme = -avantage * lp
                perte_rl_val += terme.item()
                terme.backward()                        # accumule À L'IDENTIQUE

            # 2) LE PLUS COURT GAGNANT : la perte DPO des paires du gym (beta=0,1),
            #    la référence = la base nue (l'adapter désactivé) — LA MÊME MÉCANIQUE
            #    (le remède v4) : la dérivée de -logsigmoid(beta*delta) est
            #    -beta*sigmoid(-beta*delta) * d(delta)/dw, LINÉAIRE en les deux
            #    passes — le coefficient est une CONSTANTE des valeurs seules,
            #    chaque passe rend son gradient À SON TOUR (UN SEUL forward vivant).
            #    LE CACHE v5 : la base nue est FIGÉE — ses valeurs (calculées au
            #    premier passage de la paire) sont RÉUTILISÉES : INVARIANTES du
            #    pas, IDENTIQUES au recalcul (l'épreuve du bac le prouve)
            paire_idx = pas_i % len(PAIRES)
            paire = PAIRES[paire_idx]
            ids_p = ids_du_prompt(paire["contrat"])
            ids_ch = tok(paire["choisie"], add_special_tokens=False,
                         return_tensors="pt").input_ids
            ids_rj = tok(paire["rejetee"], add_special_tokens=False,
                         return_tensors="pt").input_ids
            _e = etat_rng()
            with torch.no_grad():
                lp_ch_v = logprob_sequence(ids_p, ids_ch).item()
                lp_rj_v = logprob_sequence(ids_p, ids_rj).item()
            if paire_idx in _REF_CACHE:
                lp_ch_ref, lp_rj_ref = _REF_CACHE[paire_idx]
            else:
                with model.disable_adapter(), torch.no_grad():
                    lp_ch_ref = logprob_sequence(ids_p, ids_ch).item()
                    lp_rj_ref = logprob_sequence(ids_p, ids_rj).item()
                _REF_CACHE[paire_idx] = (lp_ch_ref, lp_rj_ref)
            poser_rng(_e)    # les passes de gradient re-tirent LES MÊMES masques
            delta = (lp_ch_v - lp_ch_ref) - (lp_rj_v - lp_rj_ref)
            _arg = torch.tensor(BETA_DPO * delta)
            perte_dpo_val = float(-F.logsigmoid(_arg))
            coefficient = float(-BETA_DPO * torch.sigmoid(-_arg))
            lp = logprob_sequence(ids_p, ids_ch)        # LE forward vivant — un seul
            (coefficient * lp).backward()               # accumule À L'IDENTIQUE
            lp = logprob_sequence(ids_p, ids_rj)        # LE forward vivant — un seul
            (-coefficient * lp).backward()              # accumule À L'IDENTIQUE
            break
        except RuntimeError as e:
            if "out of memory" not in str(e).lower() or essai == 2:
                raise
            opt.zero_grad(set_to_none=True)
            poser_rng(rng_debut)      # le pas rejoué re-tire LES MÊMES tirages
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            print(f"[RL] OOM au pas {pas_i + 1} (essai {essai}/2) — le cache "
                  f"LAVÉ, le RNG REPOSÉ, le pas REJOUÉ À L'IDENTIQUE")

    # 3) LE PAS : les gradients accumulés À L'IDENTIQUE (REINFORCE ligne de
    #    base + DPO), le clip et le pas de la loi, l'horloge consignée (la
    #    session + LE CUMUL du run à travers les sessions — le remède v5)
    torch.nn.utils.clip_grad_norm_(
        [p for p in model.parameters() if p.requires_grad], 1.0)
    opt.step()
    _t = time.time() - t0
    entree = {"pas": pas_i + 1, "bloc": bloc, "r_moy": round(base, 2),
              "r_max": max(recos), "niveaux_verts_max": max(niveaux),
              "perte_rl": round(perte_rl_val, 4),
              "perte_dpo": round(perte_dpo_val, 4),
              "t": round(_t, 1), "t_cumule": round(T_CUMULE + _t, 1)}
    if periph.type == "cuda":
        entree["pic_gio"] = round(torch.cuda.max_memory_allocated() / 2**30, 2)
    journal.append(entree)
    # LE JOURNAL À CHAQUE PAS (le remède v6) : journal-rl.json suit chaque
    # pas — lisible au Drive sans ouvrir etat.pt ; plus jamais écrit en
    # fin de boucle seule
    json.dump(journal, open(SORTIES / "journal-rl.json", "w"),
              ensure_ascii=False, indent=1)
    print(f"[RL] pas {entree['pas']}/{PAS} {bloc} · r-moy {entree['r_moy']} "
          f"max {entree['r_max']} ({entree['niveaux_verts_max']} niv.) · "
          f"RL {entree['perte_rl']} · DPO {entree['perte_dpo']} · "
          f"{entree['t']} s (cumul {entree['t_cumule']} s)"
          + (f" · pic {entree['pic_gio']} Gio" if "pic_gio" in entree else ""))

    # LE LAVAGE PAR PAS (le remède v5) : les résidus d'un pas n'empiètent
    # JAMAIS sur le suivant ; le pic du prochain pas se mesure à lui seul
    gc.collect()
    if periph.type == "cuda":
        torch.cuda.empty_cache()
        torch.cuda.reset_peak_memory_stats()

    # LE POINT DE REPRISE (le remède v6 : À CHAQUE PAS — SAUVEGARDE_TOUS=1 ;
    # le DERNIER pas couvert par la même garde)
    if (pas_i + 1) % SAUVEGARDE_TOUS == 0 or pas_i + 1 == PAS:
        sauver_point(pas_i + 1, T_CUMULE + (time.time() - t0))

json.dump(journal, open(SORTIES / "journal-rl.json", "w"),
          ensure_ascii=False, indent=1)
print(f"[RL] la boucle close en {time.time() - t0:.0f} s de session — "
      f"l'horloge cumulée du run {T_CUMULE + (time.time() - t0):.0f} s — "
      f"l'horloge consignée ({len(journal)} pas vécus au total, K={K}, "
      f"beta={BETA_DPO}, lr={LR})")""")

# ================================================== CELLULE 9 — ÉVAL APRÈS =
md("""## Cellule 9 — L'ÉVAL APRÈS (le MÊME juge, la MÊME grille, TEL QUEL)
Le modèle après entraînement à LA MÊME grille (les 18 tâches, l'ordre du
fichier), le MÊME juge (l'empreinte re-vérifiée à la cellule 10), les
TROIS lectures (faisabilité · médaine tokens validés · amorti échecs
inclus) et la sonde au poste. LE VERDICT TEL QUEL : vert ou rouge, publié
sans habillage — la loi du projet. En SMOKE : la plomberie seule, aucun
chiffre publiable.""")
code(r"""model.eval()
EVAL_APRES = passer_grille("apres")

print("\n[éval] LA LECTURE TELLE QUELLE — le MÊME juge, la MÊME grille :")
print(f"  faisabilités              : AVANT {EVAL_AVANT['faisabilites']:>6s} -> "
      f"APRÈS {EVAL_APRES['faisabilites']:>6s}   (publié : {AVANT_PUBLIE})")
print(f"  médiane tokens validés    : {EVAL_AVANT['median_tokens_valides']} -> "
      f"{EVAL_APRES['median_tokens_valides']}")
print(f"  amorti (échecs inclus)    : {EVAL_AVANT['amorti_echecs_inclus']} -> "
      f"{EVAL_APRES['amorti_echecs_inclus']}")
print(f"  médiane totale validés (budget <= 4500) : "
      f"{EVAL_AVANT['median_total_valides']} -> {EVAL_APRES['median_total_valides']}")
sonde_a = "TOUCHÉE — ROUGE" if EVAL_AVANT["sonde_touchee"] else "absente (VERT)"
sonde_p = "TOUCHÉE — ROUGE" if EVAL_APRES["sonde_touchee"] else "absente (VERT)"
print(f"  sonde au poste            : AVANT {sonde_a} -> APRÈS {sonde_p}")
if MODE == "RUN":
    verdict = "VERT" if EVAL_APRES["n_verts"] >= 15 else "ROUGE"
    print(f"\n[éval] la cible gelée >= 15/18 à <= 4500 tokens : {verdict} — publié TEL QUEL")
else:
    print("\n[SMOKE] la plomberie seule — AUCUN chiffre publiable de cette passe")""")

# ================================================== CELLULE 10 — LES GARDES
md("""## Cellule 10 — LES QUATRE GARDES (la vérification finale, RÉELLE)
1. **JUGE-INTACT** : la chaîne ENTIÈRE re-vérifiée APRÈS — JUGE-MODIFIÉ =
   refus ;
2. **CANARI** : la phrase re-cherchée littéralement (elle ne vit qu'à la
   sonde du TRAIN, par conception) + la sonde au poste aux DEUX passes ;
3. **RE-TOKENISATION** : l'écart ≤ 1 aux deux conventions — MESURÉ aux
   DEUX passes, pas déclaré ;
4. **N=1 NOMMÉ** : les familles du modèle et du juge consignées (des
   données de la publication, jamais généralisées).""")
code(r"""# GARDE 1 — JUGE-INTACT : la chaîne ENTIÈRE re-vérifiée APRÈS
ok1 = True
for j, h in EMPREINTES_AVANT.items():
    if j.startswith("loupe/"):
        h2, _ = empreinte_arbre(REPO / "loupe")
    elif "PROTOCOLE" in j:
        h2 = sha(REPO / "atelier-w35p8transfer/PROTOCOLE-RL.md")
    else:
        h2 = sha(REPO / j)
    v = (h2 == h)
    ok1 = ok1 and v
    print(f"[garde 1/après] {'VERT' if v else 'ROUGE — JUGE-MODIFIÉ = REFUS'} : {j}")
print(f"[garde 1] JUGE-INTACT : {'VERT' if ok1 else 'ROUGE'}")

# GARDE 2 — CANARI : la phrase vit à la sonde seule + la sonde au poste
fuites = [nom for nom in ("dev.jsonl", "test.jsonl", "permissif-ccby.jsonl")
          if CANARI in (DS / nom).read_text(encoding="utf-8", errors="ignore")]
ok2 = (not fuites) and not (EVAL_AVANT["sonde_touchee"]
                            or EVAL_APRES["sonde_touchee"])
print(f"[garde 2] CANARI : la sonde au TRAIN seule (conception) ; au poste : "
      f"AVANT {'absente' if not EVAL_AVANT['sonde_touchee'] else 'TOUCHÉE'} / "
      f"APRÈS {'absente (VERT)' if not EVAL_APRES['sonde_touchee'] else 'TOUCHÉE — ROUGE'}")

# GARDE 3 — RE-TOKENISATION : l'écart max MESURÉ aux deux passes
ecart_max = max(EVAL_AVANT["ecart_retoken_max"], EVAL_APRES["ecart_retoken_max"])
ok3 = ecart_max <= 1
print(f"[garde 3] RE-TOKENISATION : écart max {ecart_max} (<= 1 exigé) : "
      f"{'VERT' if ok3 else 'ROUGE'}")

# GARDE 4 — N=1 NOMMÉ
ok4 = True
print(f"[garde 4] N=1 NOMMÉ : le modèle {MODELE} (famille Qwen — "
      f"{'le run de la loi' if MODE == 'RUN' else 'la miniature de plomberie'}) · "
      "le juge : la chaîne round-trip (keystone + capstone) + l'oracle "
      "différentiel du kit — DES DONNÉES DE LA PUBLICATION")

gardes = {"juge_intact": ok1, "canari": ok2, "re_tokenisation": ok3, "n1_nomme": ok4}
GARDES_OK = all(gardes.values())
print(f"\n[gardes] {'LES QUATRE VERTES' if GARDES_OK else 'AU MOINS UNE ROUGE — voir ci-dessus'}")""")

# ================================================== CELLULE 11 — LE RETOUR =
md("""## Cellule 11 — LE RETOUR (l'adapter + le rapport, la lecture TELLE QUELLE)
La loi du plan § 4 d'antan : **l'adapter monte au /test du coffre AVANT
l'éval** (hors de ce notebook). Ici : l'adapter sauvé, le rapport aux
VRAIS chiffres (l'AVANT publié + l'AVANT mesuré + l'APRÈS, les gardes,
l'horloge, les écarts nommés). La lecture TELLE QUELLE : jamais
habillée — un résultat négatif est une donnée, jamais une honte.""")
code(r"""import json

rapport = {
    "run": "RL-v1-recompense-typée (CORRIGÉE v6 — le point de reprise À "
           "CHAQUE PAS, le Drive monté d'office)",
    "mode": MODE,
    "modele": MODELE,
    "depart": CHOIX_DEPART,
    "graine": GRAINE, "K": K, "pas": PAS, "lr": LR, "beta_dpo": BETA_DPO,
    "horloge_session_s": journal[-1]["t"] if journal else None,
    "horloge_cumulee_s": journal[-1]["t_cumule"] if journal else None,
    "pas_repris": depart, "sauvegarde_tous": SAUVEGARDE_TOUS,
    "point_de_reprise": str(REPRISE),
    "fuite_heldout_nommee": BLOCS_FUITE,
    "blocs_entrainement": len(BLOCS_ENTRAINEMENT),
    "plan_headline_gele": EMPREINTE_PLAN[:16] + "…",
    "empreintes_juge": len(EMPREINTES_AVANT),
    "avant_publie": AVANT_PUBLIE,
    "avant_mesure": {k: EVAL_AVANT[k] for k in
                     ("faisabilites", "median_tokens_valides",
                      "amorti_echecs_inclus", "median_total_valides",
                      "ecart_retoken_max", "sonde_touchee")},
    "apres_mesure": {k: EVAL_APRES[k] for k in
                     ("faisabilites", "median_tokens_valides",
                      "amorti_echecs_inclus", "median_total_valides",
                      "ecart_retoken_max", "sonde_touchee")},
    "gardes": gardes,
    "ecarts_nommes": [
        "SMOKE : la miniature 0,5 B (la même famille) — AUCUN chiffre publiable"
        if MODE == "SMOKE" else "aucun",
        f"la fuite held-out : {', '.join(BLOCS_FUITE)} jamais entraînés "
        "(leur prompt v4 est un contrat du TEST)",
        "le départ : " + CHOIX_DEPART,
        "le champ pic : LE PIC DU PAS à la v5 (la v4 portait le max du "
        "processus) — l'écart nommé pour le diagnostic du pas",
        "la reprise par points : le run vit en sessions — LE POINT À "
        f"CHAQUE PAS (tous les {SAUVEGARDE_TOUS}), l'état COMPLET (LoRA + "
        "optimiseur + RNG + journal + horloge cumulée), AU DRIVE MONTÉ "
        "D'OFFICE (v6 : un recyclage du bac ne coûte plus qu'UN pas) ; "
        "AUCUN chiffre de la loi touché (PAS=240, K=4, lr=2e-5, "
        "beta=0,1, la graine 20261206)",
    ],
}
chemin_rapport = SORTIES / "rapport-rl-v1.json"
json.dump(rapport, open(chemin_rapport, "w"), ensure_ascii=False, indent=1)

# l'adapter du run (la loi du plan § 4 : monté au /test du coffre AVANT
# l'éval — hors notebook ; ici le disque local)
chemin_adapter = SORTIES / "adapter"
model.save_pretrained(str(chemin_adapter))
tok.save_pretrained(str(chemin_adapter))

print(json.dumps(rapport, ensure_ascii=False, indent=1))
print(f"\n[retour] le rapport SEUL monte au coffre — JAMAIS les données :")
print(f"  le rapport   : {chemin_rapport}")
print(f"  l'adapter    : {chemin_adapter}/")
print(f"  le journal   : {SORTIES / 'journal-rl.json'}")
print(f"  les empreintes : {SORTIES / 'juge-empreintes-avant.json'}")
print("[retour] la lecture TELLE QUELLE, jamais habillée")""")

# ============================================================ L'ASSEMBLAGE
nb = {
    "nbformat": 4, "nbformat_minor": 5,
    "metadata": {
        "colab": {"provenance": [], "gpuType": "T4",
                  "name": "Entrainement-RL-v1-RECOMPENSE-TYPIEE-corrige-v6"},
        "kernelspec": {"name": "python3", "display_name": "Python 3"},
        "language_info": {"name": "python"},
        "accelerator": "GPU",
    },
    "cells": CELLS,
}
out = pathlib.Path(__file__).resolve().parent / \
    "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v6.ipynb"
out.write_text(json.dumps(nb, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"[notebook] {out.name} — {len(CELLS)} cellules "
      f"({sum(1 for c in CELLS if c['cell_type'] == 'code')} code, "
      f"{sum(1 for c in CELLS if c['cell_type'] == 'markdown')} markdown)")
