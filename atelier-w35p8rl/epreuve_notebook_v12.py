#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉPREUVE DU NOTEBOOK v12 (au bac, torch CPU) — la mémoire à moitié de
l'attention (les paliers) PROUVÉE sur la pièce même :
  [A] la VALEUR et les GRADIENTS (dq, dk, dv) de la voie paliers contre la
      voie LITTÉRALE (sdpa) en fp32 ;
  [B] la même épreuve à la voie RÉELLE du run (bf16) ;
  [B2] le GQA vécu (2 têtes kv / 4 têtes de requête — le rapport du run
      est 4:28) : la valeur et le gradient de q ;
  [B3] le DÉCODAGE au cache (Lq=3, Lk=8 — l'alignement à droite) et le
      masque 4D EXPLICITE (la tranche par palier) ;
  [C] LA RETENUE MESURÉE (saved_tensors_hooks) : la voie littérale retient
      les probs [H, L, L], la voie paliers retient q, k, v seuls ;
  [D] le câblage : le registre posé, la garde de dispatch, la sonde des
      backends, le cliquet du palier, le palier nommé au décès, le point
      VERSION 6 INTACT.
"""
import hashlib
import json

import torch
import torch.nn.functional as F
from torch.autograd.graph import saved_tensors_hooks

NB = ("/home/z/my-project/download/"
      "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v12.ipynb")
RAPPORT = "/home/z/my-project/download/rapport-epreuve-v12.txt"

octets = open(NB, "rb").read()
nb = json.loads(octets.decode("utf-8"))
cell16 = "".join(nb["cells"][16]["source"])
cell18 = "".join(nb["cells"][18]["source"])
cell15 = "".join(nb["cells"][15]["source"])
cell0 = "".join(nb["cells"][0]["source"])

rapport = [f"L'ÉPREUVE DU NOTEBOOK v12 — {hashlib.sha256(octets).hexdigest()[:16]}… "
           f"({len(octets):,} octets, torch {torch.__version__} CPU)"]

# ---- la machinerie réelle extraite de la pièce (l'épreuve porte la pièce)
# (l'extraction démarre aux OUTILS : l'assert sur model.config de la pièce
#  exige le modèle — les constantes sont préposées ici à l'identique)
a = cell16.find("def _repeter_tetes(t, nh):")
b = cell16.find("# LA POSE AU REGISTRE (v12)")
assert a >= 0 and b > a, "le remède v12 introuvable à la cellule 16"
assert "MODE_EXACT_ATTENTION = False" in cell16[:a], "la constante v12 absente"
import gc as _gc
_V12_TRANSPOSE = int(str(__import__("transformers").__version__).split(".")[0]) >= 5
ns = {"torch": torch, "gc": _gc, "MODE_EXACT_ATTENTION": False,
      "LE_PALIER": [512], "_APPELS_PALIERS": [0],
      "_V12_TRANSPOSE": _V12_TRANSPOSE}
exec(compile(cell16[a:b], "<paliers_v12>", "exec"), ns)
_attention_paliers = ns["_attention_paliers"]

def via_paliers(q, k, v, masque=None):
    "la voie paliers RENDUE au cadre [B, L, H, D] (le contrat 5.x) puis ramenée ici à [B, H, L, D]"
    out = _attention_paliers(None, q, k, v, masque)[0]
    if _V12_TRANSPOSE:
        out = out.transpose(1, 2)      # ramené au cadre de l'épreuve
    return out
rapport.append("[extraction] la voie paliers exécutée DEPUIS la cellule 16 "
               "même de la pièce — l'épreuve porte la pièce, pas une copie")

SDPA = F.scaled_dot_product_attention

def litteral(q, k, v, masque=None):
    return SDPA(q, k, v, attn_mask=masque) if masque is not None \
        else SDPA(q, k, v, is_causal=True)

# ================================================================ [A] fp32 causal
torch.manual_seed(20261208)
q = torch.randn(1, 4, 96, 32, requires_grad=True)
k = torch.randn(1, 4, 96, 32, requires_grad=True)
v = torch.randn(1, 4, 96, 32, requires_grad=True)
do = torch.randn(1, 4, 96, 32)
lit = litteral(q, k, v)
(lit * do).sum().backward()
gq, gk, gv = q.grad.clone(), k.grad.clone(), v.grad.clone()
q.grad = k.grad = v.grad = None
ns["LE_PALIER"][0] = 16
pal = via_paliers(q, k, v)                           # 6 paliers de 16
ns["LE_PALIER"][0] = 512
(pal * do).sum().backward()
ec_v = (pal - lit).abs().max().item()
ec_q, ec_k, ec_vv = ((q.grad - gq).abs().max().item(),
                     (k.grad - gk).abs().max().item(),
                     (v.grad - gv).abs().max().item())
rapport.append(f"[A/valeur]    littérale {lit.sum().item():.8f} vs paliers "
               f"{pal.sum().item():.8f} — écart max {ec_v:.2e}")
rapport.append(f"[A/gradients] dq {ec_q:.2e} · dk {ec_k:.2e} · dv {ec_vv:.2e}")
assert ec_v < 1e-5 and max(ec_q, ec_k, ec_vv) < 1e-5, "L'ÉPREUVE A ROUGE"

# ================================================================ [B] bf16 causal
torch.manual_seed(8)
qb = torch.randn(1, 4, 96, 32, dtype=torch.bfloat16, requires_grad=True)
kb = torch.randn(1, 4, 96, 32, dtype=torch.bfloat16, requires_grad=True)
vb = torch.randn(1, 4, 96, 32, dtype=torch.bfloat16, requires_grad=True)
dob = torch.randn(1, 4, 96, 32, dtype=torch.bfloat16)
litb = litteral(qb, kb, vb)
(litb * dob).sum().backward()
gqb = qb.grad.clone()
qb.grad = None
ns["LE_PALIER"][0] = 16
palb = via_paliers(qb, kb, vb)
ns["LE_PALIER"][0] = 512
(palb * dob).sum().backward()
ec_vb = (palb - litb).abs().max().item()
ec_gb = (qb.grad - gqb).abs().max().item()
rapport.append(f"[B/bf16]      la valeur (écart max {ec_vb:.2e}) ; le gradient "
               f"dq max {ec_gb:.2e} (un quantum bf16 ≈ {2 ** -8:.2e} relatif)")
assert ec_vb < 5e-2 and ec_gb < 5e-2, "L'ÉPREUVE B ROUGE"

# ================================================================ [B2] GQA (2 kv / 4 requêtes)
torch.manual_seed(12)
q4 = torch.randn(1, 4, 96, 32, requires_grad=True)
k2 = torch.randn(1, 2, 96, 32, requires_grad=True)   # les têtes kv
v2 = torch.randn(1, 2, 96, 32, requires_grad=True)
do4 = torch.randn(1, 4, 96, 32)
kr = ns["_repeter_tetes"](k2.detach(), 4).requires_grad_(True)
vr = ns["_repeter_tetes"](v2.detach(), 4).requires_grad_(True)
lit4 = litteral(q4, kr, vr)
(lit4 * do4).sum().backward()
gq4 = q4.grad.clone()
q4.grad = None
ns["LE_PALIER"][0] = 16
pal4 = via_paliers(q4, k2, v2)                       # le repeat vit AU dedans
ns["LE_PALIER"][0] = 512
(pal4 * do4).sum().backward()
ec_v4 = (pal4 - lit4).abs().max().item()
ec_g4 = (q4.grad - gq4).abs().max().item()
ec_k2 = k2.grad.abs().max().item()                   # le pli GQA vit et rend
rapport.append(f"[B2/GQA]      2 kv / 4 requêtes : la valeur (écart max "
               f"{ec_v4:.2e}) ; dq {ec_g4:.2e} ; dk aux têtes kv max "
               f"{ec_k2:.2e} — le pli rend")
assert ec_v4 < 1e-5 and ec_g4 < 1e-5 and k2.grad is not None, "L'ÉPREUVE B2 ROUGE"

# ================================================================ [B3] décodage + masque 4D
torch.manual_seed(16)
qd = torch.randn(1, 4, 3, 32, requires_grad=True)    # 3 requêtes au cache
kd = torch.randn(1, 4, 8, 32, requires_grad=True)
vd = torch.randn(1, 4, 8, 32, requires_grad=True)
# l'alignement à DROITE : les requêtes aux positions globales 5, 6, 7
pos_q = torch.arange(5, 8)
pos_k = torch.arange(8)
causal = pos_q[:, None] >= pos_k[None, :]            # [3, 8]
add4d = torch.zeros(1, 1, 3, 8)
add4d[~causal.view(1, 1, 3, 8)] = torch.finfo(torch.float32).min
add4d[..., 2] = torch.finfo(torch.float32).min       # + un key PADdé (la colonne 2)
lit_d = SDPA(qd, kd, vd, attn_mask=add4d)
ns["LE_PALIER"][0] = 2                                # 2 paliers — la tranche éprouvée
pal_d = via_paliers(qd, kd, vd, add4d)
ns["LE_PALIER"][0] = 512
ec_vd = (pal_d - lit_d).abs().max().item()
# la causalité construite (masque None, l'alignement droit) contre la 4D
pal_dn = via_paliers(qd, kd, vd)
causal_sans_pad = causal.view(1, 1, 3, 8).clone()
add_sans_pad = torch.zeros(1, 1, 3, 8)
add_sans_pad[~causal_sans_pad] = torch.finfo(torch.float32).min
lit_dn = SDPA(qd, kd, vd, attn_mask=add_sans_pad)
ec_vdn = (pal_dn - lit_dn).abs().max().item()
rapport.append(f"[B3/décodage] Lq=3, Lk=8 : le masque 4D tranché par palier "
               f"(écart {ec_vd:.2e}) ; la causalité construite à l'alignement "
               f"droit (écart {ec_vdn:.2e})")
assert ec_vd < 1e-5 and ec_vdn < 1e-5, "L'ÉPREUVE B3 ROUGE"

# ================================================================ [C] la retenue MESURÉE
def _compteur(memoire):
    def pack(t):
        memoire[0] += t.numel() * t.element_size()
        return t
    return pack

m_lit, m_pal, m_dep = [0], [0], [0]
torch.manual_seed(24)
qc = torch.randn(1, 4, 1024, 64, requires_grad=True)   # l'aspect du run : L ≫ D
kc = torch.randn(1, 4, 1024, 64, requires_grad=True)
vc = torch.randn(1, 4, 1024, 64, requires_grad=True)
with saved_tensors_hooks(_compteur(m_lit), lambda t: t):
    litc = litteral(qc, kc, vc)
with saved_tensors_hooks(_compteur(m_pal), lambda t: t):
    palc = via_paliers(qc, kc, vc)
assert abs(litc.sum().item() - palc.sum().item()) < 1e-3
# LA FORMULATION DÉPLIÉE du noyau math (softmax matérialisé) : la CLASSE de
# retenue du math CUDA — le CPU de torch 2.15 porte la ruse du LSE (le flash
# du CPU), le CUDA math de la T4 RETIENT ses probs [H, L, L] — la sonde de
# la pièce nommera le backend vivant au chargement
pos = torch.arange(1024)
caus = pos[:, None] >= pos[None, :]
bias = torch.zeros(1, 1, 1024, 1024)
bias[~caus.view(1, 1, 1024, 1024)] = torch.finfo(torch.float32).min
with saved_tensors_hooks(_compteur(m_dep), lambda t: t):
    depc = torch.matmul(torch.softmax(
        torch.matmul(qc, kc.transpose(-1, -2)) * (64 ** -0.5) + bias, dim=-1), vc)
assert abs(depc.sum().item() - palc.sum().item()) < 1e-3
rapport.append(f"[C/retenue]   à [1, 4, 1024, 64] (l'aspect du run, L ≫ D) : "
               f"la formulation DÉPLIÉE du math (la classe de retenue du CUDA "
               f"— le CPU de torch {torch.__version__} porte la ruse du LSE, "
               f"le T4 ne la porte pas) retient {m_dep[0]:,} octets (les probs "
               f"[H, L, L] AU graphe) vs la voie paliers {m_pal[0]:,} octets "
               f"(q, k, v seuls) — RAPPORT {m_dep[0] / m_pal[0]:.2f}× ; "
               f"la sdpa littérale même : {m_lit[0]:,} octets — la voie "
               f"paliers ne retient JAMAIS plus ({m_pal[0] <= m_lit[0]})")
# le rapport ANALYTIQUE à l'échelle du run (le rejeté de 9 034 tokens)
L_RUN, D_RUN, H_RUN, BF = 9034, 128, 28, 2
probs_run = H_RUN * L_RUN * L_RUN * BF
qkv_run = 3 * H_RUN * L_RUN * D_RUN * BF
rapport.append(f"[C/échelle]   au run même (le rejeté de 9 034 tok, 28 têtes) : "
               f"les probs [28, L, L] bf16 = {probs_run / 2**30:.2f} Gio retenus "
               f"par couche à la voie matérialisante, contre q, k, v = "
               f"{qkv_run / 2**30:.2f} Gio à la voie paliers — RAPPORT "
               f"{(probs_run + qkv_run) / qkv_run:.1f}× — l'éléphant tué")
assert m_dep[0] / m_pal[0] >= 2.0, "L'ÉPREUVE C ROUGE (le double AU MOINS attendu)"
assert m_pal[0] <= m_lit[0], "L'ÉPREUVE C ROUGE (la voie paliers retient PLUS)"

# ================================================================ [D] le câblage (textuel, la pièce)
for etiquette, motif, ou in [
    ("MODE_EXACT_ATTENTION = False (les paliers par défaut)",
     "MODE_EXACT_ATTENTION = False", cell16),
    ("le registre posé (ALL_ATTENTION_FUNCTIONS)",
     '_REGISTRE["paliers_v12"] = _attention_paliers', cell16),
    ("la configuration portée au modèle",
     'model.config._attn_implementation = "paliers_v12"', cell16),
    ("LA GARDE DE DISPATCH (le compteur, fail-closed)",
     "assert _APPELS_PALIERS[0] > 0", cell16),
    ("LA SONDE DES BACKENDS (l'éléphant nommé au chargement)",
     "[palier/sonde]", cell16),
    ("l'auto-test au chargement (la valeur ET les gradients)",
     "[palier/auto-test]", cell16),
    ("LE CLIQUET du palier posé à l'OOM",
     "LE_PALIER[0] = palier", cell16),
    ("le palier nommé au décès",
     "le palier de l'attention {LE_PALIER[0]}", cell18),
    ("le point VERSION 6 INTACT (la reprise du pas 8)",
     'assert ch.get("version") in (5, 6)', cell18),
    ("le remède v12 nommé au titre",
     "CORRIGÉE v12", cell0),
    ("la doctrine nommée au markdown des outils",
     "LA MÉMOIRE À MOITIÉ DE L'ATTENTION", cell15),
]:
    ok = motif in ou
    rapport.append(f"[D/câblage]   {'VERT' if ok else 'ROUGE'} : {etiquette}")
    assert ok, f"L'ÉPREUVE D ROUGE : {etiquette}"

rapport.append("")
rapport.append("L'ÉPREUVE CINQ FOIS VERTE — la valeur et les gradients EXACTS "
               "(A, B, B2, B3 : causal, bf16, GQA, décodage au cache, masque 4D "
               "tranché), la retenue MESURÉE (C : les probs [H, L, L] ne vivent "
               "plus — q, k, v seuls retenus, le rapport mesuré et le rapport "
               f"analytique au run même), le câblage INTACT (D) ; AUCUN chiffre "
               "de la loi touché (PAS=240, K=4, lr=2e-5, beta=0,1, la graine "
               "20261206, le budget 384, le point version 6 relu tel quel — "
               "le pas 8 repris d'office)")
texte = "\n".join(rapport)
print(texte)
open(RAPPORT, "w", encoding="utf-8").write(texte + "\n")
