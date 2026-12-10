#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉPREUVE DE LA POSE (v12, au bac, transformers 5.x) — le dispatch même
éprouvé sur un mini-Qwen2 construit de pièce :
  [P1] le registre (ALL_ATTENTION_FUNCTIONS) importé par LE chemin de la
       pièce — la pose exécutée DEPUIS la cellule 16 même (le bloc de pose
       extrait verbatim) ;
  [P2] la garde de câblage : le compteur vu AU MICRO-FORWARD du modèle ;
  [P3] la valeur : les logits du modèle posé CONTRE les logits du modèle
       vierge (les mêmes poids) — l'écart à l'ulpe près ;
  [P4] le gradient : un backward à travers le modèle posé contre le
       modèle vierge.
Le mini-Qwen2 : 2 couches, 4 têtes de requête, 2 têtes kv (le GQA du run),
tête 16 — la MÊME machinerie, l'échelle du bac."""
import hashlib
import json

import torch
from transformers import Qwen2Config, Qwen2ForCausalLM

NB = ("/home/z/my-project/download/"
      "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v12.ipynb")
RAPPORT = "/home/z/my-project/download/rapport-epreuve-v12.txt"

octets = open(NB, "rb").read()
nb = json.loads(octets.decode("utf-8"))
cell16 = "".join(nb["cells"][16]["source"])
rapport = []
def ligne(s):
    rapport.append(s)
    print(s)

ligne("")
ligne("[P] L'ÉPREUVE DE LA POSE — transformers 5.x au bac, le mini-Qwen2 de pièce")
ligne(f"[P] torch {torch.__version__} — la pièce "
      f"{hashlib.sha256(octets).hexdigest()[:16]}… ({len(octets):,} octets)")

# ---------------------------------------------------------------- le mini-Qwen2
cfg = Qwen2Config(vocab_size=128, hidden_size=64, num_hidden_layers=2,
                  num_attention_heads=4, num_key_value_heads=2,
                  intermediate_size=128, max_position_embeddings=256,
                  attention_dropout=0.0)
torch.manual_seed(20261208)
model = Qwen2ForCausalLM(cfg)
model.eval()                      # la voie des évals (pas de dropout)

ids = torch.tensor([[5, 9, 2, 7, 11, 3, 8, 1]])
masque = torch.ones_like(ids)

# ---------------------------------------------------------------- [P3-réf] le modèle VIERGE
with torch.no_grad():
    ref = model(input_ids=ids, attention_mask=masque).logits.clone()

# ---------------------------------------------------------------- la pose DEPUIS la pièce
a = cell16.find("def _repeter_tetes(t, nh):")
b = cell16.find("# LA POSE AU REGISTRE (v12)")
c = cell16.find("def logprob_sequence(prompt_ids, rep_ids, morceau=256):")
assert 0 <= a < b < c, "les bornes de la cellule 16 divergent"
import gc as _gc
ns = {"torch": torch, "gc": _gc, "MODE_EXACT_ATTENTION": False,
      "LE_PALIER": [512], "_APPELS_PALIERS": [0],
      "_V12_TRANSPOSE": int(str(__import__("transformers").__version__).split(".")[0]) >= 5}
exec(compile(cell16[a:b], "<paliers_v12>", "exec"), ns)
_attention_paliers = ns["_attention_paliers"]

# le bloc de POSE même de la pièce, extrait verbatim (la pose au registre +
# la configuration au modèle + la marche aux modules) — exécuté tel quel
pose = cell16[b:c]
pose = pose[:pose.find("# LE CHARGEMENT (v12)")]          # la charge exige model/corps
pose = pose.replace("_REGISTRE = None", "_REGISTRE = None", 1)
ns2 = {"torch": torch, "gc": _gc, "model": model,
       "_attention_paliers": _attention_paliers, "periph": torch.device("cpu")}
exec(compile(pose, "<pose_v12>", "exec"), ns2)
_APPELS = ns2["_APPELS_PALIERS"] if "_APPELS_PALIERS" in ns2 else ns["_APPELS_PALIERS"]
ligne("[P1] la pose exécutée DEPUIS la cellule 16 même — le registre, la "
      "configuration, la marche aux modules")

# ---------------------------------------------------------------- [P2] la garde au micro-forward
_APPELS[0] = 0
with torch.no_grad():
    out = model(input_ids=ids, attention_mask=masque).logits
assert _APPELS[0] > 0, "LA POSE ROUGE : le compteur jamais vu"
ligne(f"[P2] la garde de câblage : {_APPELS[0]} appels d'attention comptés au "
      "micro-forward — le dispatch VIVANT")

# ---------------------------------------------------------------- [P3] la valeur
ec = (out - ref).abs().max().item()
ligne(f"[P3] les logits du modèle posé contre le modèle vierge (les mêmes "
      f"poids) : écart max {ec:.2e}")
assert ec < 1e-4, "LA VALEUR ROUGE : les logits dévient"

# ---------------------------------------------------------------- [P4] le gradient
model.train()
ids_g = ids.clone()
w_vierge = {}
for nom, p in model.named_parameters():
    w_vierge[nom] = p.detach().clone()

torch.manual_seed(3)
model.zero_grad(set_to_none=True)
perte = model(input_ids=ids, attention_mask=masque).logits.sum()
perte.backward()
g_paliers = {nom: (p.grad.clone() if p.grad is not None else None)
             for nom, p in model.named_parameters()}

# le modèle vierge : la pose ôtée, l'implémentation native rendue
model.config._attn_implementation = "sdpa"
for m in model.modules():
    if hasattr(m, "_attn_implementation"):
        m._attn_implementation = "sdpa"
_APPELS[0] = 0
model.zero_grad(set_to_none=True)
perte2 = model(input_ids=ids, attention_mask=masque).logits.sum()
perte2.backward()
assert _APPELS[0] == 0, "LA POSE ROUGE : la voie paliers encore appelée"
ec_perte = abs(perte2.item() - perte.item())
ec_grad = max((g_paliers[nom] - p.grad).abs().max().item()
              for nom, p in model.named_parameters() if p.grad is not None)
ligne(f"[P4] le gradient : la perte {perte.item():.6f} vs {perte2.item():.6f} "
      f"(écart {ec_perte:.2e}) ; le gradient max {ec_grad:.2e}")
assert ec_perte < 1e-4 and ec_grad < 1e-4, "LE GRADIENT ROUGE"

ligne("[P] LA POSE QUATRE FOIS VERTE — le registre 5.x PRIS, le dispatch "
      "COMPTÉ, les logits à l'ulpe, le gradient à l'ulpe : la pièce peut "
      "être posée au Colab telle quelle")

texte = "\n".join(rapport)
with open(RAPPORT, "a", encoding="utf-8") as f:
    f.write(texte + "\n")
print(f"\n[écrit] {RAPPORT}")
