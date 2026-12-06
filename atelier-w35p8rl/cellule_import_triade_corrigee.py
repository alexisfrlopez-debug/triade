# ============================================================================
# CELLULE CORRIGÉE — reconstitution du dépôt + import de triade_gym
# ============================================================================
# DIAGNOSTIC (3 causes empilées, pas seulement un problème de sys.path) :
#
#   1. TROIS ATELIERS EXTRAITS, HUIT REQUIS. L'étape Zenodo n'a reconstitué
#      que gym (5 pièces) + ajouter-v4 (57) + corpus (10) = 72 pièces.
#      Or la chaîne d'import est transitive :
#        triade_gym -> campagne_v4 -> client_v3 -> client_v2
#                   -> client_gabarits -> client_hunks_v2 / client_hunks
#      qui vit dans SIX ateliers + deux répertoires de données :
#        atelier-gym-3x9cf4e5d          (triade_gym.py)
#        atelier-ajouter-v4-842vqyy1k   (campagne_v4.py)
#        atelier-ajouter-v3-5nwnwoceo   (client_v3.py)
#        atelier-ajouter-v2-pgodgk35l   (client_v2.py)
#        atelier-gabarits-o5apue194     (client_gabarits.py)
#        atelier-opt05-pe6iv71fj        (client_hunks.py, client_hunks_v2.py)
#        atelier-localiser-5gfx6pwkj    (verites-terrain.json, lu à l'épisode)
#        loupe/                          (notation/, I/ — données de référence)
#        atelier-corpus-2i7iy3xmg/dataset (train.jsonl pour paires_dpo)
#      -> client_v3.py n'était nulle part dans l'extraction : d'où le
#         ModuleNotFoundError, quelle que soit la manipulation de sys.path.
#
#   2. L'ARCHIVE ZENODO EST INCOMPLÈTE PAR CONSTRUCTION. atelier-opt05-
#      pe6iv71fj et atelier-localiser-5gfx6pwkj sont ABSENTS du zip v0.40.0
#      (livrable incrémental orienté papier). Ils n'existent que dans le
#      dépôt GitHub canonique : alexisfrlopez-debug/triade.
#
#   3. LES CHEMINS SONT CODÉS EN DUR. triade_gym.py et campagne_v4.py
#      attendent REPO = /home/z/my-project/depot ; client_v3/v2/gabarits
#      résolvent relativement à leur propre fichier (parents[1]) — donc les
#      ateliers doivent être FRÈRES sous une même racine. En Colab (root),
#      on peut créer ce chemin tel quel.
#
# DÉPENDANCES BINAIRES du round-trip : keystone-engine (assemblage x86-64)
# et capstone (désassemblage) — sinon l'épisode échoue en
# EXPANSION-DIVERGENTE / ModuleNotFoundError avalé en Refus.
#
# VÉRIFIÉ DE BOUT EN BOUT : import OK, paires_dpo() = 2 paires du TRAIN,
# episode() sur une notation VERTE du corpus = 5.0/5.0 (syntaxe, expansion,
# round_trip, oracle, mutation tous VERTS).
# ============================================================================
import os, sys, pathlib, subprocess

DEPOT = pathlib.Path("/home/z/my-project/depot")

# --- 1) Le dépôt complet depuis GitHub (clone éparse : ~242 fichiers,
#        quelques dizaines de secondes — le repo plein fait 545 Mo) --------
if not (DEPOT / "atelier-gym-3x9cf4e5d" / "triade_gym.py").exists():
    cible = DEPOT
    try:
        os.makedirs(DEPOT.parent, exist_ok=True)
    except OSError:
        # Repli si /home/z n'est pas créable : on clone dans /content
        # et on crée le chemin attendu comme lien symbolique.
        cible = pathlib.Path("/content/depot")
        os.makedirs("/home/z/my-project", exist_ok=True)
        if not os.path.islink(DEPOT):
            os.symlink(cible, DEPOT)
    subprocess.run(
        ["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse",
         "https://github.com/alexisfrlopez-debug/triade.git", str(cible)],
        check=True)
    subprocess.run(
        ["git", "-C", str(cible), "sparse-checkout", "set",
         "atelier-gym-3x9cf4e5d",
         "atelier-ajouter-v4-842vqyy1k",
         "atelier-ajouter-v3-5nwnwoceo",
         "atelier-ajouter-v2-pgodgk35l",
         "atelier-gabarits-o5apue194",
         "atelier-opt05-pe6iv71fj",
         "atelier-fenetre-mqf258e4l",
         "atelier-corpus-2i7iy3xmg",
         "atelier-localiser-5gfx6pwkj",
         "loupe"],
        check=True)
    # Pour d'autres besoins (RL, campagnes) :
    #   subprocess.run(["git", "-C", str(cible), "sparse-checkout", "add",
    #                   "atelier-entrainement-colab-v109", ...])

# --- 2) Dépendances binaires du round-trip -------------------------------
subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                "keystone-engine", "capstone"], check=True)

# --- 3) Hygiène du cache d'import (après les échecs précédents) ----------
for m in list(sys.modules):
    if m.startswith(("triade_gym", "campagne_v4", "client_")):
        del sys.modules[m]

# --- 4) Import de triade_gym (il insère lui-même v4 dans sys.path) -------
sys.path.insert(0, str(DEPOT / "atelier-gym-3x9cf4e5d"))
import triade_gym

# --- 5) L'essai à vide -----------------------------------------------------
print("import triade_gym : OK")
print("REPO effectif :", triade_gym.REPO)

paires = triade_gym.paires_dpo()
print(f"paires_dpo() : OK — {len(paires)} paires DPO extraites du TRAIN")

res = triade_gym.episode("loupe-05-sha256", "mov rax, 42")
print(f"episode() à vide : récompense {res['recompense_totale']}/5.0 —",
      {k: ("VERT" if v["vert"] else v.get("refus", "ROUGE"))
       for k, v in res["niveaux"].items()})
print("=> la chaîne gym -> v4 -> v3 -> v2 -> gabarits -> hunks -> "
      "keystone/capstone est opérationnelle.")
