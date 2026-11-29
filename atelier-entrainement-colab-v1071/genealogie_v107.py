#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — LA GÉNÉALOGIE DE LA BASE v107 : adapter-dpo-v1-lora.gguf (le F16
EXACT de l'adaptateur final du run v1066, la pièce au /test du coffre et au repo
HuggingFace) → adapter-dpo-v1/ (le répertoire PEFT : adapter_config.json +
adapter_model.safetensors) — la base du continu RLVR (le plan gelé § 3 : LA
BASE = le modèle affiné du run v1066 — adapter-dpo-v1 — le continu, PAS la
base nue).

LA CONVERSION : pure de FORMAT (GGUF F16 → safetensors fp32, les valeurs
EXACTES — le fp16 monté au fp32, sans perte) ; l'échelle vit au runtime
(adapter_config : r=16, lora_alpha=32 → 2,0, LA MÊME QUE LA FUSION — audit
écart 0,0 — JAMAIS cuite dans les poids).

LE MAPPING DES NOMS (392 tenseurs = 28 couches × 7 projections × 2) :
  blk.{i}.attn_q.weight.lora_a → …layers.{i}.self_attn.q_proj.lora_A.weight
  blk.{i}.attn_k.weight.lora_a → …k_proj… ; attn_v → v_proj ; attn_out → o_proj
  blk.{i}.ffn_gate/ffn_up/ffn_down.weight.lora_{a,b} → …mlp.{gate,up,down}_proj…

LA RECOUPE : les 392 tenseurs recopiés comptés ; les formes confrontées
(lora_a [16, entrée] · lora_b [sortie, 16]) ; SIX témoins relus du safetensors
écrit et confrontés au GGUF (écart 0.0) ; le chargement vivant (PeftModel)
éprouvé au bord par triade_rlvr.py (recoupe_genealogie).
"""
import json
import pathlib
import sys

# LA DÉPENDANCE PORTÉE (la leçon du premier tour piloté, 2026-11-29T22:44Z :
# « ModuleNotFoundError: No module named 'gguf' » — la généalogie court AVANT
# l'ETAPE-0 du lanceur, la seule qui pip-installait — l'amendement V1071 § 2) :
# la cellule installe ELLE-MÊME ce qui manque — jamais supposé, jamais différé.
try:
    import gguf            # noqa: F401 — la pièce lue
    from safetensors.numpy import save_file   # noqa: F401 — la pièce écrite
except ImportError:
    import subprocess
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "gguf", "safetensors"],
                   check=True)

GGUF_SRC = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path("/content/adapter-dpo-v1-lora.gguf")
DEST = pathlib.Path(sys.argv[2]) if len(sys.argv) > 2 else pathlib.Path("/content/triade-out/adapter-dpo-v1")
SHA_ATTENDU = "db257b09b93a97de1711686d859988bc7d162bdd8f321297be0f5f7da25cda73"

PROJ = {"attn_q": ("self_attn", "q_proj"), "attn_k": ("self_attn", "k_proj"),
        "attn_v": ("self_attn", "v_proj"), "attn_output": ("self_attn", "o_proj"),
        "ffn_gate": ("mlp", "gate_proj"), "ffn_up": ("mlp", "up_proj"),
        "ffn_down": ("mlp", "down_proj")}


def sha256f(p):
    import hashlib
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for m in iter(lambda: f.read(1 << 20), b""):
            h.update(m)
    return h.hexdigest()


def peft_nom(nom_gguf):
    parts = nom_gguf.split(".")            # blk.{i}.{proj}.weight.lora_{a,b}
    i = int(parts[1])
    proj, ab = parts[2], parts[4]
    sous, proj_peft = PROJ[proj]
    ab = "A" if ab == "lora_a" else "B"
    return (f"base_model.model.model.layers.{i}.{sous}.{proj_peft}.lora_{ab}.weight")


def main():
    import gguf
    import numpy as np
    from safetensors.numpy import save_file

    emp = sha256f(GGUF_SRC)
    print(f"[généalogie] la pièce : {GGUF_SRC} ({GGUF_SRC.stat().st_size} o)")
    print(f"[généalogie] sha256 : {emp}")
    if emp != SHA_ATTENDU:
        raise SystemExit(f"GÉNÉALOGIE-ROUGE : l'empreinte ne recoupe pas l'épinglé "
                         f"{SHA_ATTENDU} — la conversion est refusée (fail-closed).")

    r = gguf.GGUFReader(GGUF_SRC)
    etat, formes = {}, {}
    for t in r.tensors:
        nom = peft_nom(t.name)
        if nom in etat:
            raise SystemExit(f"GÉNÉALOGIE-ROUGE : {t.name} mappe deux fois sur {nom}")
        v = np.array(t.data)                      # le F16 EXACT (numpy — aucun torch requis)
        etat[nom] = v
        formes[nom] = tuple(v.shape)
    n = len(etat)
    print(f"[généalogie] {n} tenseurs mappés (attendus 392 = 28 couches × 7 projections × 2)")
    if n != 392:
        raise SystemExit(f"GÉNÉALOGIE-ROUGE : {n} tenseurs ≠ 392 — la conversion est refusée.")
    # les formes (lora_a [r=16, entrée] · lora_b [sortie, r=16])
    for nom, f in formes.items():
        if nom.endswith("lora_A.weight") and f[0] != 16:
            raise SystemExit(f"GÉNÉALOGIE-ROUGE : {nom} {f} — lora_a doit ouvrir sur r=16")
        if nom.endswith("lora_B.weight") and f[1] != 16:
            raise SystemExit(f"GÉNÉALOGIE-ROUGE : {nom} {f} — lora_b doit fermer sur r=16")

    DEST.mkdir(parents=True, exist_ok=True)
    # les valeurs F16 exactes montées au fp32 (les maîtres de l'optimiseur — le terrain.12)
    etat_fp32 = {k: v.astype(np.float32) for k, v in etat.items()}
    save_file(etat_fp32, DEST / "adapter_model.safetensors")

    cfg = {
        "alpha_pattern": {}, "auto_mapping": None,
        "base_model_name_or_path": "Qwen/Qwen2.5-Coder-7B-Instruct",
        "bias": "none", "fan_in_fan_out": False, "inference_mode": False,
        "init_lora_weights": True, "layer_replication": None, "layers_pattern": None,
        "layers_to_transform": None, "loftq_config": {},
        "lora_alpha": 32, "lora_dropout": 0.05, "megatron_config": None,
        "megatron_core": "megatron.core", "modules_to_save": None, "peft_type": "LORA",
        "r": 16, "rank_pattern": {}, "revision": None,
        "target_modules": ["q_proj", "k_proj", "v_proj", "o_proj",
                           "gate_proj", "up_proj", "down_proj"],
        "task_type": "CAUSAL_LM", "use_dora": False, "use_rslora": False,
    }
    (DEST / "adapter_config.json").write_text(json.dumps(cfg, indent=2), encoding="utf-8")
    print(f"[généalogie] adapter_config.json posé (r=16, α=32 → l'échelle 2,0 au runtime)")

    # LA RECOUPE : six témoins relus du safetensors ÉCRIT, confrontés au GGUF
    from safetensors.numpy import safe_open
    temoins = ["blk.0.ffn_down.weight.lora_a", "blk.0.ffn_down.weight.lora_b",
               "blk.14.attn_q.weight.lora_a", "blk.14.attn_q.weight.lora_b",
               "blk.27.ffn_up.weight.lora_a", "blk.27.ffn_up.weight.lora_b"]
    r2 = gguf.GGUFReader(GGUF_SRC)
    g2 = {t.name: np.array(t.data) for t in r2.tensors}
    ecart = 0.0
    with safe_open(DEST / "adapter_model.safetensors", framework="np") as f:
        for tg in temoins:
            v = f.get_tensor(peft_nom(tg))
            e = int((v != g2[tg]).sum())
            ecart += e
    if ecart != 0.0:
        raise SystemExit(f"GÉNÉALOGIE-ROUGE : la relecture diverge ({ecart} éléments)")
    a0 = float(np.abs(etat_fp32["base_model.model.model.layers.0.mlp.down_proj.lora_A.weight"]).max())
    b0 = float(np.abs(etat_fp32["base_model.model.model.layers.0.mlp.down_proj.lora_B.weight"]).max())
    print(f"[généalogie] LA RECOUPE : {len(temoins)} témoins relus byte-byte (0 élément divergent)")
    print(f"[généalogie] les maxima nommés — down_proj L0 : lora_a {a0:.1e} · lora_b {b0:.1e} "
          "(l'Entrée 468 consignait l'écart ULP de la confrontation d'échelle : "
          "3,8e-06 · 4,8e-07 ≤ ulp f16 — SANS échelle cuite ; ici la confrontation "
          "est BYTE-BYTE : 0 élément divergent)")
    (DEST.parent / "genealogie-v1.json").write_text(json.dumps({
        "piece": str(GGUF_SRC), "sha256_piece": emp, "tenseurs": n,
        "temoins_relus": len(temoins), "ecart": ecart,
        "down_proj_L0": {"lora_a": a0, "lora_b": b0},
        "echelle_runtime": "alpha 32 / r 16 = 2.0 — LA MÊME QUE LA FUSION (jamais cuite)"},
        ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"[généalogie] LE CONTINU POSÉ : {DEST} — l'étape RLVR peut ouvrir (le plan gelé § 3)")


if __name__ == "__main__":
    main()
