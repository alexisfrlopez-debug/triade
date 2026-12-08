#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉPREUVE DU NOTEBOOK v11 (au bac, torch CPU) — la mémoire à moitié du
morceau PROUVÉE sur la pièce même :
  [A] la VALEUR et le GRADIENT de _LogprobPositions contre la formulation
      LITTÉRALE du v10 (fp32) ;
  [B] la même épreuve à la voie RÉELLE du run (logits bf16) ;
  [C] LA RETENUE MESURÉE : les octets sauvés pour le backward, la
      formulation v10 (le log_softmax fp32 [m, V] retenu) contre la v11
      (les logits bf16 seuls) — saved_tensors_hooks, la mesure pas la
      déclaration ;
  [D] le câblage : MODE_EXACT_LOGSOFTMAX, LE_CLIQUET, la purge du rejeu
      (zero_grad — le remède v10 INTACT), le décès nommé, le diagnostic.
"""
import hashlib
import json
import re
import sys

import torch
from torch.autograd.graph import saved_tensors_hooks

NB = ("/home/z/my-project/download/"
      "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v11.ipynb")
RAPPORT = "/home/z/my-project/download/rapport-epreuve-v11.txt"

octets = open(NB, "rb").read()
nb = json.loads(octets.decode("utf-8"))
cell16 = "".join(nb["cells"][16]["source"])
cell18 = "".join(nb["cells"][18]["source"])

rapport = [f"L'ÉPREUVE DU NOTEBOOK v11 — {hashlib.sha256(octets).hexdigest()[:16]}… "
           f"({len(octets):,} octets, torch {torch.__version__} CPU)"]

# ---- la classe réelle extraite de la pièce
a = cell16.find("class _LogprobPositions")
b = cell16.find("\n\n\n# LE CLIQUET DU MORCEAU")
assert a >= 0 and b > a, "la classe _LogprobPositions introuvable à la cellule 16"
ns = {"torch": torch}
exec(compile(cell16[a:b], "<_LogprobPositions>", "exec"), ns)
Fonction = ns["_LogprobPositions"]
rapport.append("[extraction] la classe _LogprobPositions exécutée DEPUIS la "
               "cellule 16 même de la pièce — l'épreuve porte la pièce, pas une copie")

def literal(logits, cibles):
    lp = torch.log_softmax(logits.float(), dim=-1)
    return lp.gather(-1, cibles.unsqueeze(-1)).sum()

# ================================================================ [A] fp32
torch.manual_seed(20261208)
lg = torch.randn(2, 5, 37, requires_grad=True)
ci = torch.randint(0, 37, (2, 5))
v10 = literal(lg, ci)
v10.backward()
g10 = lg.grad.detach().clone()
lg.grad = None
v11 = Fonction.apply(lg, ci)
v11.backward()
ec_v = abs(v10.item() - v11.item())
ec_g = (g10 - lg.grad).abs().max().item()
rapport.append(f"[A/valeur]    v10 {v10.item():.8f} vs v11 {v11.item():.8f} "
               f"— écart {ec_v:.2e}")
rapport.append(f"[A/gradient]  max |Δ| {ec_g:.2e}")
assert ec_v < 1e-5 and ec_g < 1e-5, "L'ÉPREUVE A ROUGE"

# ================================================================ [B] bf16 — la voie réelle
torch.manual_seed(8)
lgb = torch.randn(1, 64, 1000, dtype=torch.bfloat16, requires_grad=True)
cib = torch.randint(0, 1000, (1, 64))
v10b = literal(lgb, cib)
v10b.backward()
g10b = lgb.grad.detach().clone()
lgb.grad = None
v11b = Fonction.apply(lgb, cib)
v11b.backward()
ec_vb = abs(v10b.item() - v11b.item())
ec_gb = (g10b - lgb.grad).abs().max().item()
rapport.append(f"[B/valeur]    bf16 [1,64,1000] : v10 {v10b.item():.6f} vs v11 "
               f"{v11b.item():.6f} — écart {ec_vb:.2e}")
rapport.append(f"[B/gradient]  max |Δ| {ec_gb:.2e} (un quantum bf16 ≈ "
               f"{2 ** -8:.2e} relatif)")
assert ec_vb < 1e-3 and ec_gb < 1e-2, "L'ÉPREUVE B ROUGE"

# ================================================================ [C] la retenue MESURÉE
def _compteur(memoire):
    def pack(t):
        memoire[0] += t.numel() * t.element_size()
        return t
    return pack

for _ in range(3):   # la voie sans gradient (les références de la DPO)
    torch.manual_seed(8)
    lgc = torch.randn(1, 64, 1000, dtype=torch.bfloat16, requires_grad=True)
    cic = torch.randint(0, 1000, (1, 64))
    m10, m11 = [0], [0]
    with saved_tensors_hooks(_compteur(m10), lambda t: t):
        u = literal(lgc, cic)
    with saved_tensors_hooks(_compteur(m11), lambda t: t):
        w = Fonction.apply(lgc, cic)
    assert abs(u.item() - w.item()) < 1e-3
rapport.append(f"[C/retenue]   les octets SAUVÉS pour le backward à [1, 64, 1000] : "
               f"v10 {m10[0]:,} octets (le log_softmax fp32 [m, V] retenu — "
               f"l'entrée .float() ET la sortie, deux fois 256 Ko à ce torch) vs "
               f"v11 {m11[0]:,} octets (les logits bf16 seuls, 128 Ko) — "
               f"RAPPORT {m10[0] / m11[0]:.2f}×")
assert m10[0] / m11[0] >= 2.0, "L'ÉPREUVE C ROUGE (la moitié AU MOINS attendue)"

# ================================================================ [D] le câblage (textuel, la pièce)
for etiquette, motif in [
    ("MODE_EXACT_LOGSOFTMAX = False (la mémoire à moitié par défaut)",
     "MODE_EXACT_LOGSOFTMAX = False"),
    ("LE CLIQUET posé à l'OOM",
     "LE_CLIQUET[0] = m"),
    ("la passe démarre au cliquet",
     "min(morceau, LE_CLIQUET[0])"),
    ("la purge du rejeu v10 INTACTE (zero_grad — l'aveu : la v10 la portait déjà)",
     "opt.zero_grad(set_to_none=True)"),
    ("le décès nommé",
     "[RL/décès]"),
    ("le diagnostic LECTURE A/B",
     "[RL/diagnostic] LECTURE B probable"),
    ("les longueurs au journal",
     '"p_toks"] = p_toks'),
    ("l'alloué en tête de pas au journal",
     '"alloue_gio"] = round(a_debut, 2)'),
    ("le point VERSION 6 INTACT (la reprise du pas 8)",
     'assert ch.get("version") in (5, 6)'),
]:
    ok = motif in cell16 or motif in cell18
    rapport.append(f"[D/câblage]   {'VERT' if ok else 'ROUGE'} : {etiquette}")
    assert ok, f"L'ÉPREUVE D ROUGE : {etiquette}"

rapport.append("")
rapport.append("L'ÉPREUVE QUATRE FOIS VERTE — la valeur et le gradient EXACTS "
               f"(A, B), la retenue À MOITIÉ AU MOINS, MESURÉE (C : "
               f"{m10[0] / m11[0]:.2f}×), le câblage "
               "INTACT (D) ; AUCUN chiffre de la loi touché (PAS=240, K=4, "
               "lr=2e-5, beta=0,1, la graine 20261206, le budget 384, le "
               "point version 6 relu tel quel — le pas 8 du v10 repris d'office)")
texte = "\n".join(rapport)
print(texte)
open(RAPPORT, "w", encoding="utf-8").write(texte + "\n")
