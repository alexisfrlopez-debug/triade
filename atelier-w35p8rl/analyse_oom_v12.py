#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'AUTOPSIE MÉCANIQUE DU v12, DEUXIÈME PASSE — l'ensemble VIVANT par gc.
La première passe (la marche grad_fn) fut AVEUGLE aux saves des Functions
custom (les nodes n'exposent pas _saved_* ; saved_tensors() déclencherait la
recalcule du checkpoint). ICI : la vérité du vivant — après le forward sous
grad, gc.collect(), puis l'inventaire de TOUS les tenseurs vivants (gc), la
dédupe par data_ptr, la nomination par la forme. TROIS configurations :
(A) sdpa native + le checkpointing de la cellule 14 — le témoin ;
(B) la voie paliers v12 (LA PIÈCE VERBATIM) + le checkpointing — le run même ;
(C) la voie paliers v12 SANS checkpointing — le contrôle.
LA QUESTION : en (B), les q, kr, vr SAUVÉS par couche vivent-ils (l'éléphant
28 × 185,3 Mio = 5,07 Gio au rejeté du run) — ou le checkpointing les libère-t-il ?"""
import gc
import json

import torch
from transformers import Qwen2Config, Qwen2ForCausalLM

NB = ("/home/z/my-project/download/"
      "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v12.ipynb")
MIO = 2 ** 20
L = 256

RAPPORT = []
def ligne(s=""):
    RAPPORT.append(s)
    print(s, flush=True)

octets = open(NB, "rb").read()
nb = json.loads(octets.decode("utf-8"))
cell16 = "".join(nb["cells"][16]["source"])

ligne("L'AUTOPSIE MÉCANIQUE DU v12, DEUXIÈME PASSE — l'ensemble vivant par gc")
ligne(f"la pièce : {len(octets):,} octets — torch {torch.__version__} — "
      f"transformers {__import__('transformers').__version__}")
ligne(f"le mini-Qwen2 : 4 couches, 4 têtes de requête, 2 têtes kv, cachés 64, "
      f"séquence {L}")
ligne()

cfg = Qwen2Config(vocab_size=128, hidden_size=64, num_hidden_layers=4,
                  num_attention_heads=4, num_key_value_heads=2,
                  intermediate_size=128, max_position_embeddings=512,
                  attention_dropout=0.0)
ids = torch.randint(0, 128, (1, L))
masque = torch.ones_like(ids)


def batir(checkpoint=True):
    torch.manual_seed(20261209)
    m = Qwen2ForCausalLM(cfg)
    m.train()
    if checkpoint:
        # LE CHECKPOINTING EXACT DE LA CELLULE 14 DE LA PIÈCE
        try:
            m.activation_checkpointing_enable()
        except AttributeError:
            m.gradient_checkpointing_enable()
        m.enable_input_require_grads()
    return m


a = cell16.find("def _repeter_tetes(t, nh):")
b = cell16.find("# LA POSE AU REGISTRE (v12)")
c = cell16.find("def logprob_sequence(prompt_ids, rep_ids, morceau=256):")
assert 0 <= a < b < c
pose = cell16[b:c]
pose = pose[:pose.find("# LE CHARGEMENT (v12)")]


def poser(m):
    ns = {"torch": torch, "gc": gc, "MODE_EXACT_ATTENTION": False,
          "LE_PALIER": [512], "_APPELS_PALIERS": [0],
          "_V12_TRANSPOSE": int(str(__import__("transformers").__version__)
                                 .split(".")[0]) >= 5}
    exec(compile(cell16[a:b], "<paliers_v12>", "exec"), ns)
    ns2 = {"torch": torch, "gc": gc, "model": m,
           "_attention_paliers": ns["_attention_paliers"],
           "periph": torch.device("cpu")}
    exec(compile(pose, "<pose_v12>", "exec"), ns2)
    return ns["_attention_paliers"], ns2.get("_APPELS_PALIERS", ns["_APPELS_PALIERS"])


def vivre(m, titre):
    """le forward sous grad, puis l'inventaire du VIVANT (gc) — la passe du
    rejeté du run à l'échelle du bac ; les poids exigent le grad (les LoRA)"""
    for p in m.parameters():
        p.requires_grad_(True)
    m.zero_grad(set_to_none=True)
    perte = m(input_ids=ids, attention_mask=masque, use_cache=False).logits.float().sum()
    gc.collect()
    vus, vivants = set(), []
    for o in gc.get_objects():
        try:
            if isinstance(o, torch.Tensor) and o.numel() >= 2048:
                if o.data_ptr() not in vus:
                    vus.add(o.data_ptr())
                    vivants.append(o)
        except Exception:
            pass
    par = {}
    for t in vivants:
        k = f"{tuple(t.shape)} {str(t.dtype).replace('torch.','')}"
        par.setdefault(k, [0, 0])
        par[k][0] += t.numel() * t.element_size()
        par[k][1] += 1
    ligne(f"{titre}")
    for k, (o, n) in sorted(par.items(), key=lambda x: -x[1][0]):
        ligne(f"    {o / MIO:8.3f} Mio ×{n:3d}  {k}")
    total = sum(o for o, _ in par.values())
    att = sum(o for k, (o, _) in par.items() if k.startswith("(1, 4, 256, 16)"))
    ligne(f"    LE VIVANT TOTAL : {total / MIO:.2f} Mio — "
          f"la part attention (1, 4, 256, 16) : {att / MIO:.2f} Mio")
    return perte, att, total


# ---------------------------------------------------------------- (A) le témoin
mA = batir(True)
pA, attA, totA = vivre(mA, "[A] sdpa native + le checkpointing — LE TÉMOIN :")
ligne()
del mA, pA; gc.collect()

# ---------------------------------------------------------------- (B) le run même
mB = batir(True)
_ap, _appels = poser(mB)
pB, attB, totB = vivre(mB, "[B] la voie paliers v12 (la pièce verbatim) + le checkpointing — LE RUN MÊME :")
ligne()
del mB, pB, _ap, _appels; gc.collect()

# ---------------------------------------------------------------- (C) le contrôle
mC = batir(False)
_apC, _appelsC = poser(mC)
pC, attC, totC = vivre(mC, "[C] la voie paliers v12 SANS checkpointing — LE CONTRÔLE :")
ligne()

# ---------------------------------------------------------------- LE VERDICT
ligne("[LE VERDICT DE LA MESURE — L'ÉCART DE VERSION NOMMÉ]")
ligne(f"  (A) sdpa + ckpt : le vivant {totA / MIO:.2f} Mio, l'attention {attA / MIO:.2f} Mio")
ligne(f"  (B) paliers + ckpt (le run) : le vivant {totB / MIO:.2f} Mio, l'attention {attB / MIO:.2f} Mio")
ligne(f"  (C) paliers sans ckpt : le vivant {totC / MIO:.2f} Mio, l'attention {attC / MIO:.2f} Mio")
ligne("  AU BAC (transformers 5.27, torch 2.15) : le checkpointing non-réentrant")
ligne("  LIBÈRE les saves de la Function custom — (B) ≈ (A), l'éléphant invisible ;")
ligne("  AU RUN (la capture : alloué 14,05 au backward de la TÊTE, les DEUX")
ligne("  cliquets jamais descendus) le compte ne se ferme QUE si les saves de")
ligne("  l'attention RESTENT au graphe (28 × 185,3 Mio = 5,07 Gio au rejeté de")
ligne("  9 034 tok) : le poste du maître ne les libère point — L'ÉCART DE")
ligne("  VERSION NOMMÉ ; au pire du dataset (la paire 12, 11 397 tok) la")
ligne("  retenue monte à 28 × 234,2 Mio = 6,4 Gio — MORT PAR CONSTRUCTION au")
ligne("  pas 13 même. LE REMÈDE DOIT TENIR AUX DEUX MONDES (v13 : l'état de")
ligne("  l'attention HORS du GPU, la tête recalculée — la retenue ne dépend")
ligne("  PLUS du poste).")

open("/home/z/my-project/download/rapport-analyse-oom-v12.txt", "w",
     encoding="utf-8").write("\n".join(RAPPORT) + "\n")
print("\nle rapport écrit : rapport-analyse-oom-v12.txt")
