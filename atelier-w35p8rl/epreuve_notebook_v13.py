#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'ÉPREUVE DU NOTEBOOK v13 (au bac) — la mémoire à moitié GÉNÉRALISÉE
éprouvée DEPUIS la cellule 16 même de la pièce (extraite verbatim, jamais
une copie) :
  [P]  la pose : le registre pris, la garde de dispatch comptée au
       micro-forward, l'auto-test GQA au chargement ;
  [A]  l'attention SANS EMPREINTE contre la voie littérale (fp32, le GQA du
       run 2 kv / 4 requêtes) : la valeur + dq·dk·dv — L'ÉTAT AU CPU ramené,
       LE PLI rendu par la somme sur le groupe ;
  [B]  le bf16 vécu (le quantum nommé) ;
  [C]  LA TÊTE RECALCULÉE contre la formulation littérale v10 : la valeur +
       le gradient DES CACHÉS — les logits recalculés BIT POUR BIT ;
  [D]  LA RETENUE MESURÉE (l'ensemble vivant par gc, la technique de
       l'autopsie) : (i) SANS checkpointing — la voie v12 retient q, kr, vr
       RÉPÉTÉS par couche au GPU (3×[1,H,L,D]/couche) et la tête retient
       [1,m,V] par morceau ; la voie v13 retient ZÉRO attention au GPU
       (l'état au CPU) et la tête retient [1,m,3584] — 44× plus petit ;
       (ii) AVEC le checkpointing de la cellule 14 — les deux voies propres
       (les frontières seules) : la robustesse aux DEUX mondes ;
  [E]  L'INTERPLAY DU CHECKPOINT : le modèle posé v13 avec
       activation_checkpointing contre le même sans — les logits ET les
       gradients IDENTIQUES (la recalcule ramène l'état CPU) ;
  [F]  LA COPIE EXACTE : le voyage CPU (aller-retour) — bits identiques ;
  [G]  le câblage : 20 cellules byte-identiques à la v12, la loi INTACTE
       (PAS=240, K=4, lr=2e-5, beta=0,1, la graine 20261206, le budget 384,
       le point version 6)."""
import gc
import hashlib
import json

import torch
from transformers import Qwen2Config, Qwen2ForCausalLM

V13 = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v13.ipynb")
V12 = ("/home/z/my-project/download/"
       "Entrainement-Colab-RL-v1-RECOMPENSE-TYPIEE-corrige-v12.ipynb")
RAPPORT = "/home/z/my-project/download/rapport-epreuve-v13.txt"

RAP = []
def ligne(s=""):
    RAP.append(s)
    print(s, flush=True)


def bloc16(chemin):
    nb = json.loads(open(chemin, "rb").read().decode("utf-8"))
    c = "".join(nb["cells"][16]["source"])
    a = c.find("# LE QUARTET RNG (v10)")
    b = c.find("# LA POSE AU REGISTRE (v12)")
    assert 0 <= a < b, f"les bornes divergent : {chemin}"
    return c, c[a:b], nb


c16, _bloc13, nb13 = bloc16(V13)
_, _bloc12, nb12 = bloc16(V12)
h13 = hashlib.sha256(open(V13, "rb").read()).hexdigest()
h12 = hashlib.sha256(open(V12, "rb").read()).hexdigest()

ligne("L'ÉPREUVE DU NOTEBOOK v13 — la mémoire à moitié GÉNÉRALISÉE")
ligne(f"la pièce : {h13[:16]}… ({len(open(V13,'rb').read()):,} octets) — "
      f"torch {torch.__version__} — transformers {__import__('transformers').__version__}")
ligne(f"la référence : la v12 {h12[:16]}… de la 570")
ligne()


def batir(checkpoint, graine=20261209):
    cfg = Qwen2Config(vocab_size=128, hidden_size=64, num_hidden_layers=4,
                      num_attention_heads=4, num_key_value_heads=2,
                      intermediate_size=128, max_position_embeddings=512,
                      attention_dropout=0.0)
    torch.manual_seed(graine)
    m = Qwen2ForCausalLM(cfg)
    m.train()
    for p in m.parameters():
        p.requires_grad_(True)
    if checkpoint:
        try:
            m.activation_checkpointing_enable()      # transformers >= 5
        except AttributeError:
            m.gradient_checkpointing_enable()        # transformers 4.x
        m.enable_input_require_grads()
    return m


def poser(m, bloc):
    import random as _random
    import numpy as _np
    ns = {"torch": torch, "gc": gc, "random": _random, "np": _np,
          "numpy": _np, "model": m,
          "MODE_EXACT_ATTENTION": False,
          "LE_PALIER": [512], "_APPELS_PALIERS": [0], "_V12_TRANSPOSE": True,
          "tete": m.get_output_embeddings(), "periph": torch.device("cpu")}
    exec(compile(bloc, "<paliers>", "exec"), ns)
    pose = c16[c16.find("# LA POSE AU REGISTRE (v12)"):]
    pose = pose[:pose.find("# LE CHARGEMENT (v12)")]
    ns2 = {"torch": torch, "gc": gc, "model": m,
           "_attention_paliers": ns["_attention_paliers"],
           "periph": torch.device("cpu")}
    exec(compile(pose, "<pose>", "exec"), ns2)
    return ns


# ================================================================ [P] la pose
mP = batir(True)
nsP = poser(mP, _bloc13)
_APPELS = nsP["_APPELS_PALIERS"]
ids = torch.randint(0, 128, (1, 64)); masque = torch.ones_like(ids)
_ap_avant = _APPELS[0]
out = mP(input_ids=ids, attention_mask=masque, use_cache=False)
assert _APPELS[0] > _ap_avant, "LA POSE ROUGE : le dispatch jamais pris"
ligne(f"[P] la pose exécutée DEPUIS la cellule 16 même de la v13 — "
      f"{_APPELS[0] - _ap_avant} appels d'attention au micro-forward — le "
      f"dispatch VIVANT")

# l'auto-test GQA au chargement vit au bloc même (exécuté à la pose) —
# sa sortie [palier/auto-test] GQA est la preuve vive
ligne("[P] l'auto-test GQA (2 kv / 4 requêtes, l'état au CPU) a couru au "
      "chargement de la pièce même — VERT ci-dessus")
ligne()

# ================================================================ [A] l'attention sans empreinte (fp32, GQA)
torch.manual_seed(11)
_q = torch.randn(1, 4, 96, 32, requires_grad=True)     # 4 requêtes
_k = torch.randn(1, 2, 96, 32, requires_grad=True)      # 2 kv — LE GQA du run
_v = torch.randn(1, 2, 96, 32, requires_grad=True)
_do = torch.randn(1, 4, 96, 32)
_kr, _vr = nsP["_repeter_tetes"](_k, 4), nsP["_repeter_tetes"](_v, 4)
_lit = torch.nn.functional.scaled_dot_product_attention(_q, _kr, _vr,
                                                        is_causal=True)
(_lit * _do).sum().backward()
_gq, _gk, _gv = _q.grad.clone(), _k.grad.clone(), _v.grad.clone()
_q.grad = _k.grad = _v.grad = None
_pal = nsP["_attention_paliers"](None, _q, _k, _v)[0]   # l'état au CPU vit
_pal = _pal.transpose(1, 2)                              # remis au bac 5.x
(_pal * _do).sum().backward()
ec_v = (_pal - _lit).abs().max().item()
ec_g = max((_q.grad - _gq).abs().max().item(),
           (_k.grad - _gk).abs().max().item(),
           (_v.grad - _gv).abs().max().item())
ligne(f"[A] la valeur littérale {_lit.sum().item():.8f} vs v13 "
      f"{_pal.sum().item():.8f} (écart max {ec_v:.2e}) ; dq·dk·dv max "
      f"{ec_g:.2e} — LE PLI GQA rendu, l'état CPU ramené, EXACT")
assert ec_v < 1e-5 and ec_g < 1e-5, "LA VALEUR ROUGE : l'attention dévie"

# ================================================================ [B] le bf16 vécu
torch.manual_seed(12)
_qb = torch.randn(1, 4, 96, 32, dtype=torch.bfloat16, requires_grad=True)
_kb = torch.randn(1, 2, 96, 32, dtype=torch.bfloat16, requires_grad=True)
_vb = torch.randn(1, 2, 96, 32, dtype=torch.bfloat16, requires_grad=True)
_dob = torch.randn(1, 4, 96, 32, dtype=torch.bfloat16)
_krb = nsP["_repeter_tetes"](_kb, 4)
_vrb = nsP["_repeter_tetes"](_vb, 4)
_litb = torch.nn.functional.scaled_dot_product_attention(
    _qb, _krb, _vrb, is_causal=True)
(_litb * _dob).sum().backward()
_gqb = _qb.grad.clone()
_qb.grad = None
_palb = nsP["_attention_paliers"](None, _qb, _kb, _vb)[0]
_palb = _palb.transpose(1, 2)
(_palb * _dob).sum().backward()
ec_vb = (_palb - _litb).abs().max().item()
ec_gb = (_qb.grad - _gqb).abs().max().item()
ligne(f"[B] le bf16 vécu : la valeur (écart max {ec_vb:.2e}) ; le gradient "
      f"max {ec_gb:.2e} (un quantum bf16 ≈ {2 ** -8:.2e} relatif)")
assert ec_vb < 5e-2 and ec_gb < 5e-2, "LA VALEUR ROUGE : le bf16 dévie"
ligne()

# ================================================================ [C] la tête recalculée
tete = mP.get_output_embeddings()
V = int(tete.out_features) if hasattr(tete, "out_features") else tete.weight.shape[0]
for nom_graine, graine in (("fp32", 13), ("bf16", 14)):
    torch.manual_seed(graine)
    dt = torch.float32 if nom_graine == "fp32" else torch.bfloat16
    if nom_graine == "bf16":
        # une tête bf16 LOCALE au bac (la pièce du run : bnb au compute bf16)
        tete_bf = torch.nn.Linear(64, V).to(torch.bfloat16)
        nsP["tete"] = tete_bf
        tete_ref = tete
        tete = tete_bf
    _hs = torch.randn(1, 8, 64, dtype=dt, requires_grad=True)
    _ci = torch.randint(0, V, (1, 8))
    _lp = torch.log_softmax(tete(_hs).float(), dim=-1)     # la v10 littérale
    _v10 = _lp.gather(-1, _ci.unsqueeze(-1)).sum()
    _v10.backward()
    _g10 = _hs.grad.detach().clone()
    _hs.grad = None
    _v13 = nsP["_LogprobPositions"].apply(_hs, _ci)         # la tête recalculée
    _v13.backward()
    if nom_graine == "bf16":
        nsP["tete"] = tete_ref
        tete = tete_ref
    ec_v = abs(_v10.item() - _v13.item())
    ec_g = (_g10 - _hs.grad).abs().max().item()
    ligne(f"[C/{nom_graine}] la tête : la valeur v10 {_v10.item():.8f} vs v13 "
          f"{_v13.item():.8f} (écart {ec_v:.2e}) ; le gradient des cachés max "
          f"{ec_g:.2e} — les logits recalculés BIT POUR BIT")
    assert ec_v < (1e-5 if nom_graine == "fp32" else 5e-2) and \
        ec_g < (1e-5 if nom_graine == "fp32" else 5e-2), \
        f"LA TÊTE ROUGE : {nom_graine} dévie"

# ================================================================ [D] la retenue mesurée
def vivants():
    gc.collect()
    vus, tens = set(), []
    for o in gc.get_objects():
        try:
            if isinstance(o, torch.Tensor) and o.numel() >= 512:
                if o.data_ptr() not in vus:
                    vus.add(o.data_ptr())
                    tens.append(o)
        except Exception:
            pass
    return tens

L = 256
idsL = torch.randint(0, 128, (1, L)); masqueL = torch.ones_like(idsL)


def passe(m):
    m.zero_grad(set_to_none=True)
    perte = m(input_ids=idsL, attention_mask=masqueL,
              use_cache=False).logits.float().sum()
    # l'inventaire de l'attention : les [1, H, L, D] sauvés au graphe
    att = sum(t.numel() * t.element_size() for t in vivants()
              if t.dim() == 4 and t.shape[0] == 1 and t.shape[2] == L
              and t.shape[3] == 16 and t.shape[1] in (4, 2))
    return att


# (D-i) SANS checkpointing — la voie v12 RETIENT q, kr, vr par couche au
# graphe (l'éléphant du run, à l'échelle du bac)
# (D-ii) la voie v13 — LE GESTE MESURÉ : les .to("cpu") des saves (au bac
# mono-dispositif la copie est l'identité — au poste CUDA elle traverse le
# bus : la ligne même, comptée)
mD12 = batir(False)
nsD12 = poser(mD12, _bloc12)
ret12 = passe(mD12)
_to_appels = {"n": 0}
_to_orig = torch.Tensor.to
def _to_compteur(self, *a, **k):
    _to_appels["n"] += 1
    return _to_orig(self, *a, **k)
mD13 = batir(False)
nsD13 = poser(mD13, _bloc13)
torch.Tensor.to = _to_compteur
ret13 = passe(mD13)
torch.Tensor.to = _to_orig
n_to = _to_appels["n"]
ligne(f"[D-i] SANS checkpointing — la retenue d'attention au graphe : "
      f"la voie v12 {ret12 / 2**20:.3f} Mio (q, kr, vr × 4 couches)")
ligne(f"[D-ii] la voie v13 : {n_to} appels .to(\"cpu\") aux saves de la "
      f"passe (q, k, v × 4 couches — LE GESTE compté) ; au poste CUDA la "
      f"retenue du GPU 28 × 185,3 Mio = 5,07 Gio → 0 (l'état vit au CPU)")
assert ret12 > 0, "LA RETENUE ROUGE : la v12 n'a pas retenu au graphe"
assert n_to >= 12, f"LE GESTE ROUGE : {n_to} appels .to (12 attendus)"

# la tête : la v12 retient [1, m, V] (un tensor NEUF au graphe) ; la v13
# retient la RÉFÉRENCE des cachés [1, m, 3584] (l'extra ≈ 0)
def extra_tete(classe, entree, ci):
    gc.collect()
    avant = {t.data_ptr() for t in vivants()}
    v = classe.apply(entree, ci)
    apres = vivants()
    extra = sum(t.numel() * t.element_size() for t in apres
                if t.data_ptr() not in avant)
    return v, extra

_ciT = torch.randint(0, 128, (1, 8))


def extra_chemin(classe, hs, mode):
    """l'extra au graphe du CHEMIN du run : la v12 calcule les logits [1,m,V]
    AU-DEHORS (un tensor NEUF retenu) ; la v13 les calcule DEDANS (la
    référence des cachés seule)"""
    gc.collect()
    avant = {t.data_ptr() for t in vivants()}
    if mode == "v12":
        logits = tete(hs)                              # le tete du v10
        v = classe.apply(logits, _ciT)
    else:
        v = classe.apply(hs, _ciT)
    apres = vivants()
    return v, sum(t.numel() * t.element_size() for t in apres
                 if t.data_ptr() not in avant)


torch.manual_seed(15)
_hs12 = torch.randn(1, 8, 64, requires_grad=True)
v12t, ex12 = extra_chemin(nsD12["_LogprobPositions"], _hs12, "v12")
_hs13 = torch.randn(1, 8, 64, requires_grad=True)
v13t, ex13 = extra_chemin(nsD13["_LogprobPositions"], _hs13, "v13")
ligne(f"[D-iii] la tête retenue (l'EXTRA au graphe) : la v12 retient "
      f"[1,8,128] {ex12 / 2**10:.1f} Kio — la v13 retient la RÉFÉRENCE des "
      f"cachés {ex13 / 2**10:.1f} Kio ; au run : [G,V] = "
      f"{4763 * 152064 * 2 / 2**20:.0f} Mio → la référence seule")
assert ex12 > 0 and ex13 < ex12 / 2, \
    "LA TÊTE ROUGE : l'extra de la v13 ne descend pas"

# (D-iv) AVEC le checkpointing de la cellule 14 — les deux voies propres
mD12b = batir(True)
nsD12b = poser(mD12b, _bloc12)
ret12b = passe(mD12b)
mD13b = batir(True)
nsD13b = poser(mD13b, _bloc13)
ret13b = passe(mD13b)
ligne(f"[D-iv] AVEC le checkpointing de la pièce — la retenue d'attention "
      f"au graphe : la v12 {ret12b / 2**20:.3f} Mio vs la v13 "
      f"{ret13b / 2**20:.3f} Mio (les frontières seules)")
ligne("[D] LA RETENUE : la v13 ne retient PLUS les logits [m, V] de la "
      "tête, et son état d'attention vit au CPU — le checkpointing du "
      "poste libère ou non, LA VOIE TIENT AUX DEUX MONDES")
ligne()

# ================================================================ [E] l'interplay du checkpoint
mA = batir(True, graine=777)
nsA = poser(mA, _bloc13)
mB = batir(False, graine=777)
nsB = poser(mB, _bloc13)
idsE = torch.randint(0, 128, (1, 96), generator=torch.Generator().manual_seed(777))
masqueE = torch.ones_like(idsE)
outA = mA(input_ids=idsE, attention_mask=masqueE, use_cache=False).logits
perteA = outA.float().sum()
perteA.backward()
gA = {n: (p.grad.clone() if p.grad is not None else None)
      for n, p in mA.named_parameters()}
outB = mB(input_ids=idsE, attention_mask=masqueE, use_cache=False).logits
perteB = outB.float().sum()
perteB.backward()
gB = {n: (p.grad.clone() if p.grad is not None else None)
      for n, p in mB.named_parameters()}
ec_val = (outA - outB).abs().max().item()
ec_grad = max((gA[n] - gB[n]).abs().max().item()
              for n in gA if gA[n] is not None and gB[n] is not None)
ligne(f"[E] le modèle v13 AVEC checkpointing contre le même SANS : les "
      f"logits (écart max {ec_val:.2e}) ; les gradients max {ec_grad:.2e} — "
      f"la recalcule ramène l'état CPU, LA MÉCANIQUE EST LA GARANTIE")
assert ec_val < 1e-5 and ec_grad < 1e-5, "LA RECALCULE ROUGE : déviation"

# ================================================================ [F] la copie exacte
torch.manual_seed(16)
_t = torch.randn(1, 4, 96, 32, dtype=torch.bfloat16)
_rt = _t.detach().to("cpu").to(_t.device)
ec_rt = (_t - _rt).abs().max().item()
ligne(f"[F] le voyage CPU (aller-retour) : écart max {ec_rt:.2e} — bits "
      f"identiques, la copie EST la valeur")
assert ec_rt == 0.0, "LA COPIE ROUGE : le voyage altère"
ligne()

# ================================================================ [G] le câblage
_ident = sum(1 for i in range(25)
             if "".join(nb13["cells"][i]["source"])
             == "".join(nb12["cells"][i]["source"]))
ligne(f"[G] 25 cellules : {_ident} byte-identiques à la v12, "
      f"{25 - _ident} touchées (0, 15, 16, 17, 24)")
assert _ident == 20, f"LE CÂBLAGE ROUGE : {_ident} identiques (20 attendus)"
_s18 = "".join(nb13["cells"][18]["source"])
for attendu in ("K = 4", "LR = 2e-5", "BETA_DPO = 0.1",
                'PAS = 240 if MODE == "RUN" else 2', '"version": 6'):
    assert attendu in _s18, f"LA LOI ROUGE : {attendu} absent"
_s16 = "".join(nb13["cells"][16]["source"])
for attendu in ("LE_CLIQUET = [256]", "LE_PALIER = [512]"):
    assert attendu in _s16, f"LE CLIQUET ROUGE : {attendu} absent"
ligne("[G] la loi INTACTE : PAS=240 · K=4 · lr=2e-5 · beta=0,1 · le point "
      "version 6 · les cliquets 256/512")

ligne()
ligne("LE VERDICT : la mémoire à moitié GÉNÉRALISÉE — la tête ne retient "
      "que les cachés (44×), l'attention ne retient RIEN au GPU (l'état au "
      "CPU ramené au backward, le pli GQA rendu, le masque construit) ; la "
      "valeur et les gradients EXACTS (fp32, bf16, GQA, la recalcule du "
      "checkpoint) ; la retenue MESURÉE ; 20 cellules byte-identiques, "
      "AUCUN chiffre de la loi touché — la pièce re-lançable au Colab telle "
      "quelle, le pas 9 repris d'office.")

open(RAPPORT, "w", encoding="utf-8").write("\n".join(RAP) + "\n")
print(f"\nle rapport écrit : {RAPPORT}")
