# -*- coding: utf-8 -*-
# build_v15.py — LA PIÈCE v15 NÉE DE LA v14 (S02-Beta, 12/12/2026)
# Le diff chirurgical : 2 cellules NÉES (la cellule 2bis — LA SANTÉ DU RUNTIME),
# 2 markdowns TOUCHÉS (le titre, la note de lecture de la cellule 8),
# 23 cellules BYTE-IDENTIQUES à la v14 — la loi, le seuil, la quarantaine,
# le point v7, les cliquets 256/512, la reprise : RIEN ne bouge.
import hashlib, json

V14 = "/home/z/my-project/download/Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v14.ipynb"
V15 = "/home/z/my-project/download/Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v15.ipynb"

MD_2BIS = '''## Cellule 2bis — LA SANTÉ DU RUNTIME (v15 : le mal JIT nommé, la parade posée d'avance)

LE MAL DU 11/12 AU SOIR (23:29:59 puis 23:35:20 — deux morts à l'identique,
déterministes) : `LLVM ERROR: Cannot encode high byte register in REX-prefixed
instruction`, un abort NATIF du codegen JIT de l'image (la famille
Inductor/Triton/llvmlite) au niveau de l'assembleur x86-64 de l'hôte. Le noyau
meurt sur place : NI exception, NI traceback au notebook — Colab le redémarre en
silence et l'exécution paraît « arrêtée à la cellule 8 ». La matière était VERTE
avant chaque mort (44 paires PROUVÉES, garde 2/run, seuil 31/13, point 136/240
rechargé) : le mal est ENVIRONNEMENTAL — l'image T4 neuve du soir, JAMAIS la
matière.

LES DEUX GESTES DE LA CURE :

1. **LA PARADE POSÉE D'AVANCE** : `TORCHDYNAMO_DISABLE=1` +
   `TORCH_COMPILE_DISABLE=1` avant toute suite — le run n'appelle
   `torch.compile` NULLE PART (vérifié au code même : aucun compile, aucun
   numba/triton au source du v14), la neutralisation ne touche donc AUCUN
   chiffre du run : elle ferme seulement la porte par laquelle le codegen JIT
   entre.
2. **LES SONDES EN SOUS-PROCESSUS** : un décès nommé, jamais muet. Le socle
   (CUDA à l'endroit — le produit ; CUDA à l'envers — backward + pas
   d'optimiseur), le codegen (`torch.compile` éprouvé en FILS ISOLÉ : s'il
   meurt, c'est LUI le coupable et le NOYAU VIT), llvmlite/numba, et les
   versions consignées (torch, cuda, triton, llvmlite, numba, transformers,
   trl, peft, accelerate). Compte ~2-3 minutes au boot — rien au regard des
   ~858 s du pas.

LA LECTURE DES VERDICTS : A ou D ROUGE → **LE SOCLE MALADE — fail-closed** :
on ne court pas un run sur un socle mourant (changer l'image puis TOUT
reprendre — le point de reprise vit au Drive, rien ne se perd). B ROUGE avec
la même ligne LLVM aux journaux du serveur → **LE COUPABLE NOMMÉ** : la parade
le neutralise déjà pour le run ; la racine à la main — `pip install -U triton`,
ou retrouver l'image d'avant (celle qui fit vivre 128 pas au v14). C ROUGE →
llvmlite/numba malade : le run ne les importe JAMAIS.

L'ŒIL FINAL (la méthode, une fois pour toutes) : un abort natif NE S'AFFICHE
JAMAIS au notebook — au moindre arrêt muet, lire LES JOURNAUX DU SERVEUR (le
panneau « journaux » de l'exécution Colab) : la ligne du mal y vit, mot pour
mot.
'''

CODE_2BIS = '''import os, subprocess, sys, platform

# LA PARADE POSÉE D'AVANCE (v15) — le mal du 11/12 au soir (deux morts à
# l'identique : « LLVM ERROR: Cannot encode high byte register in REX-prefixed
# instruction », un abort NATIF du codegen JIT de l'image T4 neuve) entre par
# la porte du compile. Le run n'appelle torch.compile NULLE PART (vérifié au
# code même) : fermer cette porte ne touche AUCUN chiffre du run.
os.environ["TORCHDYNAMO_DISABLE"] = "1"
os.environ["TORCH_COMPILE_DISABLE"] = "1"
try:
    import torch as _torch                      # déjà chargé par la cellule 2 ?
    try:
        _torch._dynamo.config.disable = True    # la double closure au niveau Python
    except Exception:
        pass
except Exception:
    _torch = None
print("[santé] LA PARADE POSÉE : TORCHDYNAMO_DISABLE=1 + TORCH_COMPILE_DISABLE=1 "
      "— le run ne compile JAMAIS, la loi INTACTE, aucun chiffre touché")
if _torch is not None and _torch.cuda.is_available():
    print(f"[santé] le GPU du run : {_torch.cuda.get_device_name(0)} — "
          f"{_torch.cuda.get_device_properties(0).total_memory / 2**30:.1f} Gio")

# L'EMPREINTE DE L'IMAGE (le mal JIT dépend de l'HÔTE : le CPU consigné)
try:
    _cpu = [l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo", encoding="utf-8")
            if l.startswith("model name")][0]
except Exception:
    _cpu = "?"
print(f"[santé] l'image : {platform.platform()} | le CPU hôte : {_cpu}")

# LES SONDES EN SOUS-PROCESSUS — un décès NOMMÉ, jamais muet : si une sonde
# meurt, c'est le FILS qui meurt, le noyau VIT (la quarantaine portée au
# niveau du runtime même).
def sonde(nom, code, timeout=300):
    env = dict(os.environ)
    env.pop("TORCHDYNAMO_DISABLE", None)        # la sonde éprouve l'image VRAIE
    env.pop("TORCH_COMPILE_DISABLE", None)
    try:
        p = subprocess.run([sys.executable, "-c", code], capture_output=True,
                           text=True, timeout=timeout, env=env)
    except subprocess.TimeoutExpired:
        print(f"[santé:{nom}] ROUGE — le délai de {timeout} s expiré")
        return False
    sortie = (p.stdout or "") + "\\n" + (p.stderr or "")
    if p.returncode == 0:
        lignes = (p.stdout or "").strip().splitlines()
        print(f"[santé:{nom}] VERT — {lignes[-1] if lignes else 'ok'}")
        return True
    if "No module named" in sortie:
        print(f"[santé:{nom}] ABSENT de l'image — sans verdict (le run ne le touche pas)")
        return None
    mal = [l.strip() for l in sortie.splitlines() if "LLVM ERROR" in l]
    print(f"[santé:{nom}] ROUGE — code de sortie {p.returncode}"
          + (f" ; LA LIGNE DU MAL : « {mal[0]} »" if mal else
             " ; la cause vit aux journaux du serveur (un abort natif ne parle pas à Python)"))
    for l in sortie.strip().splitlines()[-3:]:
        if l.strip():
            print(f"    | {l}")
    return False

_V = sonde("V — les versions", """
import platform
print("python", platform.python_version())
import torch
print("torch", torch.__version__, "| cuda", torch.version.cuda,
      "| gpu", torch.cuda.get_device_name(0))
for nom in ("triton", "llvmlite", "numba", "transformers", "trl", "peft", "accelerate"):
    try:
        import importlib
        m = importlib.import_module(nom)
        print(nom, getattr(m, "__version__", "?"))
    except Exception:
        print(nom, "ABSENT")
""", timeout=240)

_A = sonde("A — CUDA à l'endroit (le produit)", """
import torch
x = torch.randn(512, 512, device="cuda")
print("A", float((x @ x).sum()))
""", timeout=120)

_D = sonde("D — CUDA à l'envers (backward + pas)", """
import torch, torch.nn as nn
m = nn.Linear(64, 64).cuda()
o = torch.optim.SGD(m.parameters(), lr=1e-3)
x = torch.randn(8, 64, device="cuda")
l = (m(x) ** 2).mean()
l.backward(); o.step(); o.zero_grad()
print("D", float(l))
""", timeout=180)

_B = sonde("B — le codegen (torch.compile isolé)", """
import torch
f = torch.compile(lambda a: (a * 2).relu())
print("B", float(f(torch.randn(1024, device="cuda")).sum()))
""", timeout=420)

_C = sonde("C — llvmlite/numba", """
from numba import njit
f = njit(lambda x: x + 1)
print("C", f(1))
""", timeout=120)

# LES VERDICTS — fail-closed au socle, l'écart nommé au codegen
if _A is False or _D is False:
    raise RuntimeError(
        "[santé] LE SOCLE MALADE — fail-closed : jamais un run sur un socle "
        "mourant. Changer l'image (Exécution → Modifier le type d'environnement, "
        "ou Redémarrer l'environnement) puis TOUT REPRENDRE depuis la cellule 0 — "
        "le point de reprise vit au Drive, RIEN ne se perd.")
if _B is False:
    print("[santé] LE COUPABLE PROBABLE : le codegen Inductor/Triton de cette image "
          "— DÉJÀ neutralisé pour le run (la parade posée en tête) ; la racine à la "
          "main : pip install -U triton, ou l'image d'avant (celle des 128 pas du v14)")
if _C is False:
    print("[santé] llvmlite/numba malade à l'image — le run ne l'importe JAMAIS "
          "(aucun effet sur le run) ; la racine à la main : pip install -U llvmlite numba")
print("[santé] LA SANTÉ LUE — le run peut courir. L'ŒIL FINAL : au moindre arrêt "
      "muet, LES JOURNAUX DU SERVEUR portent la ligne du mal (un abort natif ne "
      "s'affichera JAMAIS au notebook).")
'''

REM_V15 = '''> **LE REMÈDE v15 (le mal du 11/12 au soir : DEUX morts SILENCIEUSES à la
> reprise — « l'exécution s'arrête à la cellule 8, rien d'autre comme sortie,
> ni traceback » ; les JOURNAUX DU SERVEUR portent la ligne introuvable :
> `LLVM ERROR: Cannot encode high byte register in REX-prefixed instruction`,
> 23:29:59 puis 23:35:20 — un ABORT NATIF du codegen JIT de l'image T4 neuve :
> le noyau meurt sur place, Colab le redémarre en silence ; la matière était
> VERTE avant chaque mort, le point 136/240 vivait déjà — le mal est
> ENVIRONNEMENTAL, jamais la matière)** : **LA SANTÉ DU RUNTIME (la cellule
> 2bis)** — LA PARADE POSÉE D'AVANCE (`TORCHDYNAMO_DISABLE=1` +
> `TORCH_COMPILE_DISABLE=1` : le run n'appelle `torch.compile` NULLE PART,
> vérifié au code — la porte fermée ne touche AUCUN chiffre) ; LES SONDES EN
> SOUS-PROCESSUS (le socle à l'endroit et à l'envers, le codegen isolé — le
> FILS peut mourir, le NOYAU vit : le coupable NOMMÉ sans tuer le run ; les
> versions consignées) ; le socle malade = L'ÉCHEC NOMMÉ (fail-closed).
> **LE POINT DE REPRISE VIT AU DRIVE (136/240 au 11/12) : ne JAMAIS effacer
> `reprise-rl/` sans le vouloir.** AUCUN chiffre de la loi touché (PAS=240,
> K=4, lr=2e-5, beta=0,1, les cliquets 256/512, la graine 20261206, le
> budget 384).
'''

NOTE_17 = '''
**LA NOTE v15 (la lecture de la dernière ligne du boot)** : « REPARTIR DE
ZÉRO : effacer /content/sorties-rl-v1/reprise-rl » est LE PRINT STANDARD de
cette cellule — le rappel d'un retour VOLONTAIRE au zéro, JAMAIS un décès ni
un conflit d'état (vérifié au code même le 11/12). Tant que l'effacement
n'est pas fait EXPRESSEMENT, le point de reprise vit et le run REPREND de
là — au 11/12 au soir : le point v7 au pas 136/240, l'horloge cumulée
116 657 s. **La santé du runtime (v15, cellule 2bis) court AVANT cette
cellule : au boot, ses sondes nomment l'état de l'image — le LLVM du 11/12
ne tuera plus le noyau sans être nommé.**
'''

# ---------------------------------------------------------------- la construction
nb = json.loads(open(V14, encoding="utf-8").read())
cells = nb["cells"]
assert len(cells) == 25, "la v14 attendue à 25 cellules"

# (1) le titre : la ligne de tête passée à v15 + le remède v15 consigné
titre = "".join(cells[0]["source"])
lignes = titre.splitlines(keepends=True)
assert lignes[0].startswith("# TRIADE — ENTRAÎNEMENT RL"), "la cellule titre déplacée ?"
lignes[0] = ("# TRIADE — ENTRAÎNEMENT RL À RÉCOMPENSE TYPÉE (v1 CORRIGÉE v15 — "
             "LE SEUIL D'ADMISSION + LA CURE DU MAL JIT : les monstres EN QUARANTAINE "
             "NOMMÉE, le codegen malade NEUTRALISÉ d'avance, les sondes nomment le "
             "coupable sans tuer le run)\n")
nouveau_titre = "".join(lignes)
if not nouveau_titre.endswith("\n"):
    nouveau_titre += "\n"
cells[0]["source"] = (nouveau_titre + "\n" + REM_V15).splitlines(keepends=True)

# (2) la note de lecture appendée à la cellule 8 (markdown)
md8 = "".join(cells[17]["source"])
assert md8.startswith("## Cellule 8 — LA BOUCLE RL"), "la cellule 8 déplacée ?"
cells[17]["source"] = (md8.rstrip("\n") + "\n" + NOTE_17).splitlines(keepends=True)

# (3) les deux cellules nées, insérées après la cellule 2 (l'environnement)
def md_cell(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src.splitlines(keepends=True)}

def code_cell(src):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": src.splitlines(keepends=True)}

cells.insert(7, md_cell(MD_2BIS))
cells.insert(8, code_cell(CODE_2BIS))

with open(V15, "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1, ensure_ascii=False)
    f.write("\n")

# ---------------------------------------------------------------- la vérification
a = json.loads(open(V14, encoding="utf-8").read())
b = json.loads(open(V15, encoding="utf-8").read())
ca, cb = a["cells"], b["cells"]
J = lambda c: "".join(c["source"])

assert len(cb) == 27, f"27 cellules attendues, {len(cb)} eues"
# 23 byte-identiques : [1..6]->[1..6], [7..16]->[9..18], [19..24]->[21..26]
identiques = []
for i in list(range(1, 7)) + list(range(7, 17)) + list(range(19, 25)):
    j = i + 2 if i >= 7 else i
    assert J(cb[j]) == J(ca[i]), f"la cellule v14[{i}] != v15[{j}] — INTERDIT"
    identiques.append(i)
assert J(cb[20]) == J(ca[18]), "LA BOUCLE (la cellule 8) doit rester byte-identique"
# les 2 touchés
assert J(cb[0]) != J(ca[0]) and J(cb[0]).startswith("# TRIADE") and "v15" in J(cb[0]).splitlines()[0]
assert J(cb[19]).startswith(J(ca[17])), "la cellule 8-md doit être v14 + append seul"
# les 2 nées
assert J(cb[7]).startswith("## Cellule 2bis")
assert cb[8]["cell_type"] == "code" and "sonde" in J(cb[8])
# structure
for c in cb:
    assert c["cell_type"] in ("markdown", "code")
    if c["cell_type"] == "code":
        assert set(["source", "outputs", "execution_count", "metadata"]) <= set(c)

data = open(V15, "rb").read()
print(f"[build v15] LA PIÈCE NÉE : {V15}")
print(f"[build v15] {len(data)} octets — md5 {hashlib.md5(data).hexdigest()[:16]}… "
      f"— sha256 {hashlib.sha256(data).hexdigest()[:16]}…")
print(f"[build v15] 27 cellules (25 à la v14 + 2 NÉES : la 2bis LA SANTÉ DU RUNTIME)")
print(f"[build v15] 23 cellules BYTE-IDENTIQUES à la v14 (22 au cycle + LA BOUCLE à son "
      f"assert dédiée) — la loi, le seuil, la quarantaine, le point v7, les cliquets "
      f"256/512, la reprise : RIEN ne bouge")
print("[build v15] 2 markdowns TOUCHÉS : le titre (v14→v15 + LE REMÈDE v15 consigné), "
      "la cellule 8 (LA NOTE de lecture du « REPARTIR DE ZÉRO »)")
print("[build v15] LA PARADE : TORCHDYNAMO_DISABLE + TORCH_COMPILE_DISABLE posés d'avance — "
      "aucun torch.compile au code du run (vérifié au grep du bac)")
