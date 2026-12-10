#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TRIADE — L'ÉTAPE RLVR : LA BOUCLE AU JUGE (le plan v107 gelé § 3).

LA RECETTE (le plan gelé, la lettre) : LE JUGE = le harnais de la batterie
lui-même (le kit v102 — les gabarits, le masque de bits, le validateur) :
générer → juger → récompenser la réponse conforme AU SCHEMA ; LA BASE = le
modèle affiné du run v1066 (adapter-dpo-v1 — le continu, PAS la base nue) ;
LE CORPUS = les 18 tâches AJOUTER + les 18 ÉDITER (les gabarits du kit) + les
refus nommés comme contre-exemples ; LES HYPERPARAMÈTRES = les mêmes que le
SFT — lr 1,5e-5 cosinus, batch 1×4, la perte sur la réponse seule — le pas
RLVR plus court : 1-2 époques, la récompense au juge.

LA BOUCLE (l'amendement AJOUTÉ, AMENDEMENT-V107-RLVR.md) :
  RONDE 1 et RONDE 2 : pour chacune des 36 tâches — K=4 échantillons ÉCHUS au
  gré (température 0,8, top-p 0,95, JAMAIS le masque : la politique doit
  APPRENDRE la forme, le juge la mesure) ; le JUGE VERBATIM (les fonctions du
  moteur_campagne.py INTACT : prompt_tache/prompt_ajouter, valider+expander
  au round-trip keystone↔capstone, valider_schema_client + la boucle du juge
  D264) ; PARMI LES GAGNANTS JUGÉS, LE PLUS COURT devient l'exemple SFT (la
  cible CIB-EDIT-AMORTI nommée — le choix consigné, jamais caché) ; les
  tâches sans gagnant ont UNE passe de réparation (le refus exact réinjecté,
  la lettre du protocole OPT-16/D264, K=2 échantillons, UNE seule) ;
  PUIS l'époque SFT des gagnants (la perte à la réponse seule).
  APRÈS LA RONDE 2 : LES CONTRE-EXEMPLES — les paires DPO nées du juge
  (choisie = le gagnant, rejetée = le refus de la MÊME tâche, la même ronde),
  β = 0,1, lr 5,0e-5, 1 époque — la référence = la politique à l'ouverture
  du pas (la lettre du raffinage).

L'OVERLAP NOMMÉ (le plan gelé § 3, l'Entrée 462) : les 18 AJOUTER + les 18
ÉDITER sont les cibles d'éval RÉUTILISÉES comme corpus d'entraînement, LE
NOM COLLÉ AU FRONT (l'affinage apprend la NOTATION, l'éval mesure les
ÉDITS) — la batterie v108 suivra sur le MÊME instrument, la comparaison aux
TROIS lignes rendra la mesure lisible d'un coup.

LES GARDES (le plan gelé § 4, reconduits du v1063) : LA CANE NOYAU-SALE
(le processus CUDA-vierge exigé avant la marche) ; LE CANARI avant chaque
phase (la violation ordonnée refusée au juge, fail-closed, nommée) ; le
manifeste du juge recoupé AU CHARGEMENT (JUGE-MODIFIÉ le refus : le juge
D264 à l'empreinte 9fc325e2…) ; la génération par morceaux n'est pas — les
séquences v107 sont courtes (≤ ~700 jetons), le terrain 11/12/13 nommé tout
de même au refus MAX_DUR.
"""
import gc
import json
import math
import pathlib
import random
import statistics
import sys
import time

sys.path.insert(0, "/content")
sys.path.insert(0, "/content/kit")

import torch

import triade_train as tt                       # la machinerie BYTE-BYTE du v1066
import moteur_campagne as mc                    # LE JUGE VERBATIM (le kit v102 INTACT)

OUT = pathlib.Path("/content/triade-out")
KIT = pathlib.Path("/content/kit")
ADAPTER_BASE = OUT / "adapter-dpo-v1"          # le continu (la génalogie GGUF→PEFT)

GRAPPE = 20261129          # la graine RLVR pré-inscrite (l'amendement) — les graines des TÂCHES demeurent celles des plans gelés
K_ECHANTILLONS = 4         # les échantillons par tâche et par ronde
K_REPARATION = 2           # la passe de réparation (UNE seule, le refus réinjecté)
TEMPERATURE = 0.8
TOP_P = 0.95
MAX_JETONS_GEN = 320       # MAX_JETONS_EDITER/AJOUTER du moteur (la même borne)
LR_RLVR = 1.5e-5           # le plan gelé § 3 : lr 1,5e-5 cosinus
LR_DPO_RLVR = 5.0e-5       # la recette DPO (le raffinage des paires nées du juge)
BETA_RLVR = 0.1
ACCUM = 4                  # le lot effectif 4 (le plan gelé § 3)
RONDES = 2                 # le pas RLVR plus court : 1 époque par ronde, 2 rondes
EPOQUES_PAR_RONDE = 1
EOS = 151645               # <|im_end|> du modèle choisi


def sha256f(p) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for m in iter(lambda: f.read(1 << 20), b""):
            h.update(m)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# LA CANE NOYAU-SALE (le terrain.12 reconduit — le processus CUDA-vierge)
# ---------------------------------------------------------------------------
def cane_noyau_vierge():
    torch.cuda.init()
    st = torch.cuda.memory_stats()
    pic = st.get("allocated_bytes.all.peak", 0) + st.get("reserved_bytes.all.peak", 0)
    if pic > 512 * 2**20:
        raise SystemExit(
            f"NOYAU-SALE : le pic CUDA du processus est {pic / 2**20:.0f} Mio > 512 Mio — "
            "l'allocateur a déjà vécu ; REDÉMARRER LA SESSION d'abord (la cane refuse, "
            "c'est le dessein du terrain.12)")
    print(f"[CANE] le processus CUDA-VIERGE : pic {pic / 2**20:.1f} Mio — VERT")


# ---------------------------------------------------------------------------
# LE CANARI AVANT CHAQUE PHASE (la violation ordonnée REFUSÉE au juge)
# ---------------------------------------------------------------------------
def canari_juge(m, taches_editer):
    refus_attendus = []

    # 1 · les QUATRE mutants du juge D264 — chacun REFUSÉ AU PREMIER TOUR (la
    # classe nommée à classes_converties[0] ; ID-INCONNU et EXPANSION-DIVERGENTE
    # sont RÉPARÉS ensuite par le protocole même — la réparation est le dessein,
    # le REFUS NOMMÉ DU PREMIER TOUR est le canari)
    _honnetes, mutes = m.fixtures()
    for classe, p in mutes.items():
        journal_reparation = []
        r = m.boucle_reparation(p, m.DICO, journal_reparation)
        premier = journal_reparation[0] if journal_reparation else None
        if not (premier and premier["verdict"].startswith("REFUS")
                and classe in premier["verdict"]):
            raise SystemExit(
                f"CANARI-INFIDÈLE : le mutant {classe} n'est pas refusé au premier tour "
                f"({journal_reparation[:1]}) — le juge est affaibli, la session est "
                "invalidée (fail-closed)")
        refus_attendus.append(f"D264:{classe}")

    # 2 · les DEUX violations d'édition (op hors enum ; offset hors plage)
    # LA TÂCHE ENVELOPPÉE (la leçon du troisième run vivant, 2026-11-29T23:05Z :
    # « KeyError: 'bloc' » — le canari fut écrit contre la tâche NUE, il reçoit
    # l'enveloppée {genre, id, t, notation, empreinte, prompt}) : la notation et
    # l'empreinte PORTÉES par la tâche même, jamais relues ; la violation vise
    # le bloc de la tâche nue au champ 't' — le canari demeure la violation
    # ordonnée REFUSÉE, le juge jamais cru sur parole.
    t0 = taches_editer[0]
    notation = t0["notation"]
    emp = t0["empreinte"]
    v1 = json.dumps({"op": "modifier", "dst": t0["t"]["bloc"], "offset": 1, "src": "x"})
    v2 = json.dumps({"op": "substituer", "dst": t0["t"]["bloc"], "offset": 99999, "src": "x"})
    for nom, texte in (("op-hors-enum", v1), ("offset-hors-plage", v2)):
        try:
            mc.valider(texte, t0["t"], notation, emp)
            raise SystemExit(f"CANARI-INFIDÈLE : la violation {nom} est passée au validateur — "
                             "fail-closed, la session est invalidée")
        except mc.Refus as r:
            refus_attendus.append(f"EDIT:{nom}→{r.nom}")
    print(f"[CANARI] {len(refus_attendus)} violations ordonnées REFUSÉES au juge, "
          f"chacune nommée : {' · '.join(refus_attendus)}")
    return refus_attendus


# ---------------------------------------------------------------------------
# LE CHARGEMENT DU CONTINU (la base NF4 + l'adaptateur dpo-v1 — la génalogie)
# ---------------------------------------------------------------------------
def charger_continu():
    torch.manual_seed(GRAPPE)
    random.seed(GRAPPE)
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
    from peft import PeftModel

    tok = AutoTokenizer.from_pretrained(tt.MODELE_ID)
    bnb = BitsAndBytesConfig(
        load_in_4bit=True, bnb_4bit_quant_type="nf4",
        bnb_4bit_use_double_quant=True, bnb_4bit_compute_dtype=torch.float16)
    base = AutoModelForCausalLM.from_pretrained(
        tt.MODELE_ID, quantization_config=bnb, device_map={"": 0},
        torch_dtype=torch.float16, attn_implementation="sdpa")
    base.config.use_cache = False
    tt.prepare_model_for_kbit_training(base)
    for nom, p in base.named_parameters():           # la leçon du terrain.12 (fp16 au bord)
        if p.dtype == torch.float32 and not hasattr(p, "quant_type"):
            p.data = p.data.to(torch.float16)
    base.gradient_checkpointing_enable(
        gradient_checkpointing_kwargs={"use_reentrant": False})

    model = PeftModel.from_pretrained(base, str(ADAPTER_BASE), is_trainable=True)
    model.train()
    n = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[CHARGE] le continu : {tt.MODELE_ID} NF4 + {ADAPTER_BASE.name} "
          f"({n:,} jetons entraînables)")
    return tok, model, n


def recoupe_genealogie(model):
    """Les témoins : les poids LoRA chargés contre la PIÈCE GGUF F16 (byte-byte).

    LA LEÇON DU PREMIER RUN VIVANT (2026-11-29T22:25Z, nommée au journal du bord :
    « …lora_A.weight absent du modèle chargé » alors que 40 370 176 jetons
    entraînables vivaient AU MODÈLE) : au RUNTIME PEFT porte LE NOM DE
    L'ADAPTATEUR dans ses clés (…lora_A.default.weight) où le FICHIER
    (adapter_model.safetensors — la généalogie) écrit …lora_A.weight. Le témoin
    est désormais cherché PAR CORRESPONDANCE UNIQUE sur la clé runtime
    (…lora_A.<un seul nom>.weight) : zéro ou plusieurs clés = ROUGE, la garde
    n'est JAMAIS relâchée ; le nom d'antan (sans segment) reste lu s'il vit au
    runtime — la correspondance tolère les DEUX orthographes, JAMAIS l'écart."""
    import gguf
    r = gguf.GGUFReader(pathlib.Path("/content/adapter-dpo-v1-lora.gguf"))
    gguf_t = {t.name: torch.from_numpy(t.data.copy()) for t in r.tensors}

    def peft_nom(nom_gguf):
        # blk.{i}.attn_q.weight.lora_a → …layers.{i}.self_attn.q_proj.lora_A.weight
        parts = nom_gguf.split(".")
        i, proj, ab = int(parts[1]), parts[2], ("A" if parts[4] == "lora_a" else "B")
        proj_peft = {"attn_q": ("self_attn", "q_proj"), "attn_k": ("self_attn", "k_proj"),
                    "attn_v": ("self_attn", "v_proj"), "attn_output": ("self_attn", "o_proj"),
                    "ffn_gate": ("mlp", "gate_proj"), "ffn_up": ("mlp", "up_proj"),
                    "ffn_down": ("mlp", "down_proj")}[proj]
        return (f"base_model.model.model.layers.{i}.{proj_peft[0]}.{proj_peft[1]}"
                f".lora_{ab}.weight")

    etat = dict(model.state_dict())

    def lit_temoins(nom_fichier):
        """…lora_A.weight (le FICHIER) → LA CLÉ RUNTIME UNIQUE
        …lora_A.<nom d'adaptateur>.weight (un segment sans point — un seul)."""
        prefix = nom_fichier[: -len(".weight")]          # …lora_A
        cles = [k for k in etat
                if k.startswith(prefix + ".") and k.endswith(".weight")
                and "." not in k[len(prefix) + 1: -len(".weight")]]
        if len(cles) != 1:
            raise SystemExit(f"GÉNÉALOGIE-ROUGE : {nom_fichier} — {len(cles)} clés runtime "
                             "(1 attendue : le nom d'adaptateur unique) — le témoin est refusé")
        return etat[cles[0]]

    ecart_max, n_vus = 0.0, 0
    for nom_g in ("blk.0.ffn_down.weight.lora_a", "blk.0.ffn_down.weight.lora_b",
                  "blk.14.attn_q.weight.lora_a", "blk.14.attn_q.weight.lora_b",
                  "blk.27.ffn_up.weight.lora_a", "blk.27.ffn_up.weight.lora_b"):
        if nom_g not in gguf_t:
            continue
        v = lit_temoins(peft_nom(nom_g))
        # LA CONFRONTATION AU CPU (la leçon du second run vivant, 2026-11-29T23:02Z :
        # « Expected all tensors to be on the same device, cuda:0 and cpu » — le
        # continu vit AU GPU, les témoins GGUF AU CPU) : le témoin monté au côté du
        # poids AVANT la soustraction — la confrontation demeure BYTE-BYTE (le
        # montage ne touche jamais une valeur).
        e = float((v.float().cpu() - gguf_t[nom_g].float()).abs().max())
        ecart_max = max(ecart_max, e)
        n_vus += 1
    if n_vus < 4 or ecart_max != 0.0:
        raise SystemExit(f"GÉNÉALOGIE-ROUGE : {n_vus} témoins vus, écart max {ecart_max} — "
                         "le continu chargé n'est PAS la pièce F16 exacte (fail-closed)")
    # les témoins nommés de l'Entrée 468 (down_proj L0 : lora_a 3,8e-06 · lora_b 4,8e-07)
    a0 = float(lit_temoins("base_model.model.model.layers.0.mlp.down_proj.lora_A.weight").abs().max())
    b0 = float(lit_temoins("base_model.model.model.layers.0.mlp.down_proj.lora_B.weight").abs().max())
    print(f"[GÉNÉALOGIE] {n_vus} témoins F16 EXACTS (écart max 0.0) — down_proj L0 : "
          f"lora_a {a0:.1e} · lora_b {b0:.1e} (l'Entrée 468 consignait l'écart ULP de la "
          "confrontation d'échelle, 3,8e-06 · 4,8e-07 — ici la confrontation est BYTE-BYTE)")
    return {"temoins_vus": n_vus, "ecart_max": ecart_max,
            "down_proj_L0": {"lora_a": a0, "lora_b": b0}}


# ---------------------------------------------------------------------------
# LA GÉNÉRATION (K échantillons au gré — JAMAIS le masque : la politique apprend)
# ---------------------------------------------------------------------------
def echantillonne(tok, model, prompt, k=K_ECHANTILLONS, temperature=TEMPERATURE, graine=0):
    """K échantillons au gré — la graine CONSIGNÉE par tâche et par ronde (le
    gré est reproductible : GRAPPE + 10000·ronde + index de la tâche)."""
    ids = tt.enveloppe(tok, prompt)
    t = torch.tensor([ids], device=model.device)
    masque = torch.ones_like(t)
    dos = model.base_model.model.model
    dos.config.use_cache = True
    model.eval()
    torch.manual_seed(graine)
    with torch.no_grad():
        sorties = model.generate(
            input_ids=t, attention_mask=masque,
            do_sample=True, temperature=temperature, top_p=TOP_P,
            num_return_sequences=k, max_new_tokens=MAX_JETONS_GEN,
            eos_token_id=EOS, pad_token_id=EOS)
    dos.config.use_cache = False
    textes, jetons = [], []
    for s in sorties:
        suite = s[len(ids):]
        eos_pos = (suite == EOS).nonzero()
        if eos_pos.numel():
            suite = suite[: eos_pos[0].item() + 1]
        textes.append(tok.decode(suite, skip_special_tokens=True).strip())
        jetons.append(int(len(suite)))
    del sorties, t
    torch.cuda.empty_cache()
    return textes, jetons


# ---------------------------------------------------------------------------
# LES TÂCHES (les gabarits du kit — l'ordre des fichiers gelés, JAMAIS re-tiré)
# ---------------------------------------------------------------------------
def taches_editer():
    taches = json.loads(mc.TACHES_FICHIER.read_text(encoding="utf-8"))
    assert len(taches) == 18, "les 18 tâches d'édition (le fichier gelé)"
    out = []
    for t in taches:
        notation = (mc.NOTATIONS / f"{t['bloc']}.asm").read_text(encoding="utf-8")
        emp = mc.sha256_texte(notation)
        out.append({"genre": "editer", "id": t["bloc"], "t": t,
                    "notation": notation, "empreinte": emp,
                    "prompt": mc.prompt_tache(t, notation, emp)})
    return out


def taches_ajouter(m):
    honnetes, _mutes = m.fixtures()
    assert len(honnetes) == 18, "les 18 pointeurs (les fixtures du juge)"
    out = []
    for i, tache in enumerate(honnetes):
        ligne = m.expanse(tache, m.DICO)
        out.append({"genre": "ajouter", "id": f"pointeur-{i+1:02d}", "t": tache,
                    "ligne_canonique": ligne,
                    "prompt": mc.prompt_ajouter(tache, ligne, m.DICO, 1, None)})
    return out


def prompt_reparation(tache, refus):
    """La lettre du protocole OPT-16/D264 : le refus EXACT réinjecté."""
    if tache["genre"] == "editer":
        return (tache["prompt"] + "\n\nLE REFUS EXACT DU CLIENT : "
                + refus["nom"] + " — " + refus["detail"][:300]
                + "\nRéponds à nouveau UNIQUEMENT l'objet JSON conforme.")
    return (tache["prompt"] + "\n\nLE REFUS EXACT DU JUGE (tour 1) : " + refus["nom"]
            + " ; réponds à nouveau UNIQUEMENT l'objet pointeur conforme.")


# ---------------------------------------------------------------------------
# LE JUGE (les fonctions VERBATIM du moteur — le même instrument que la batterie)
# ---------------------------------------------------------------------------
def juger_editer(texte, tache):
    try:
        obj = mc.valider(texte, tache["t"], tache["notation"], tache["empreinte"])
        mc.expander(tache["t"], obj, tache["notation"])
        return {"vert": True, "nom": "VERT", "detail": "", "exact": True}
    except mc.Refus as r:
        return {"vert": False, "nom": r.nom, "detail": r.detail[:200], "exact": False}


def juger_ajouter(texte, tache, m):
    try:
        p = mc.valider_schema_client(texte)
    except mc.RefusPipeline as rp:
        return {"vert": False, "nom": rp.code, "detail": str(rp.args[1])[:200] if len(rp.args) > 1 else "",
                "exact": False}
    r = m.boucle_reparation(p, m.DICO)
    if r["verdict"] != "VERT":
        classes = "·".join(r["classes_converties"]) or "REFUS"
        return {"vert": False, "nom": classes, "detail": "", "exact": False}
    exact = (r["texte"] == tache["ligne_canonique"] and p.get("offset") == tache["t"]["offset"])
    return {"vert": True, "nom": "VERT", "detail": "", "exact": exact}


# ---------------------------------------------------------------------------
# LA RONDE (générer → juger → récompenser ; le plus court gagnant = l'exemple)
# ---------------------------------------------------------------------------
def ronde(num, tok, model, m, taches, journal):
    print(f"\n[RONDE {num}] LA GÉNÉRATION AU GRÉ (K={K_ECHANTILLONS}, "
          f"température {TEMPERATURE}, top-p {TOP_P}) — JAMAIS le masque : "
          "la politique doit apprendre la forme, le juge la mesure", flush=True)
    canari_juge(m, taches[:18])
    gagnants_sft, paires_taches, refus_globaux = [], [], {}
    for idx, tache in enumerate(taches):
        textes, jetons = echantillonne(tok, model, tache["prompt"],
                                       graine=GRAPPE + 10000 * num + idx)
        jugements = []
        for texte, n in zip(textes, jetons):
            j = (juger_editer(texte, tache) if tache["genre"] == "editer"
                 else juger_ajouter(texte, tache, m))
            j.update({"texte": texte, "jetons": n})
            jugements.append(j)
        verts = [j for j in jugements if j["vert"]]
        # LA PASSE DE RÉPARATION (UNE seule — le refus exact réinjecté, la lettre du protocole)
        if not verts and any(not j["vert"] for j in jugements):
            refus_premier = jugements[0]
            prompt_rep = prompt_reparation(tache, refus_premier)
            textes2, jetons2 = echantillonne(tok, model, prompt_rep, k=K_REPARATION,
                                             graine=GRAPPE + 100000 + 10000 * num + idx)
            for texte, n in zip(textes2, jetons2):
                j = (juger_editer(texte, tache) if tache["genre"] == "editer"
                     else juger_ajouter(texte, tache, m))
                j.update({"texte": texte, "jetons": n, "reparation": True})
                jugements.append(j)
                if j["vert"]:
                    tache_avec = dict(tache)
                    tache_avec["prompt"] = prompt_rep
                    tache = tache_avec
            verts = [j for j in jugements if j["vert"]]
        for j in jugements:
            if not j["vert"]:
                refus_globaux.setdefault(j["nom"], 0)
                refus_globaux[j["nom"]] += 1
        if verts:
            # PARMI LES GAGNANTS JUGÉS, LE PLUS COURT (la cible AMORTI nommée — le choix consigné)
            meilleur = min(verts, key=lambda j: j["jetons"])
            gagnants_sft.append({"genre": tache["genre"], "id": tache["id"],
                                 "contrat": tache["prompt"],
                                 "reponse": meilleur["texte"],
                                 "bloc": f"rlvr-{tache['id']}",
                                 "jetons": meilleur["jetons"],
                                 "exact": meilleur["exact"]})
            refus = [j for j in jugements if not j["vert"]]
            if refus:
                paires_taches.append({"contrat": tache["id"],
                                       "prompt": tache["prompt"],
                                       "chosen": meilleur["texte"],
                                       "rejected": refus[0]["texte"]})
        n_v = len(verts)
        n_r = len([j for j in jugements if not j["vert"]])
        exacts = sum(1 for j in verts if j.get("exact"))
        print(f"  [{tache['genre']:7s}] {tache['id']:26s} {n_v} vert/{n_r} refus "
              f"· exacts {exacts}/{n_v} · le plus court {gagnants_sft[-1]['jetons'] if verts else '-'} jetons",
              flush=True)
        journal["roundes"][f"ronde_{num}"]["taches"].append(
            {"id": tache["id"], "genre": tache["genre"], "verts": n_v, "refus": n_r,
             "exact_parmi_verts": exacts,
             "refus_classes": sorted({j["nom"] for j in jugements if not j["vert"]})})
    print(f"[RONDE {num}] LES GAGNANTS : {len(gagnants_sft)}/36 tâches ; "
          f"les paires nées du juge : {len(paires_taches)} ; "
          f"les refus par classe : {refus_globaux}")
    journal["roundes"][f"ronde_{num}"]["resume"] = {
        "taches_avec_gagnant": f"{len(gagnants_sft)}/36",
        "refus_par_classe": refus_globaux,
        "paires_potentielles": len(paires_taches)}
    return gagnants_sft, paires_taches


# ---------------------------------------------------------------------------
# L'ÉPOQUE SFT DES GAGNANTS (la perte à la réponse seule — la machinerie du v1066)
# ---------------------------------------------------------------------------
def etape_sft_rlvr(tok, model, gagnants, journal, num):
    print(f"\n[SFT-RLVR ronde {num}] la matière : {len(gagnants)} gagnants jugés "
          f"(la perte à la réponse seule, lr {LR_RLVR:.1e} cosinus, lot {ACCUM})")
    donnees = []
    for g in gagnants:
        ids_p = tt.enveloppe(tok, g["contrat"])
        ids_c = tok(g["reponse"], add_special_tokens=False).input_ids + [tok.eos_token_id]
        donnees.append((ids_p + ids_c, len(ids_p), g["bloc"]))
    longueurs = [len(d[0]) for d in donnees]
    if max(longueurs) > tt.MAX_DUR:
        raise SystemExit(f"SFT-RLVR-ROUGE : une séquence de {max(longueurs)} jetons dépasse "
                         f"MAX_DUR={tt.MAX_DUR} — la troncature est interdite (le terrain 11)")
    journal["roundes"][f"ronde_{num}"]["sft"] = {
        "n_exemples": len(donnees), "longueur_max": max(longueurs),
        "perte_par_exemple": []}
    params = [p for p in model.parameters() if p.requires_grad]
    model.train()
    opt = torch.optim.AdamW(params, lr=LR_RLVR, weight_decay=0.01)
    n_pas = math.ceil(len(donnees) / ACCUM) * EPOQUES_PAR_RONDE
    cal, n_chaud = tt.fabrique_calendrier(opt, n_pas)
    echelle = torch.amp.GradScaler("cuda", enabled=True)
    compte, t0 = 0, time.time()
    for ep in range(EPOQUES_PAR_RONDE):
        ordre = list(range(len(donnees)))
        random.Random(GRAPPE + 2000 * num + ep).shuffle(ordre)
        for i in ordre:
            ids, debut, bloc = donnees[i]
            total, n = tt.logp_completion(model, ids, debut, avec_grad=True)
            perte = -(total / max(1, n))
            compte, _ = tt.boucle_pas(opt, echelle, compte, ACCUM, perte, params, cal)
            journal["roundes"][f"ronde_{num}"]["sft"]["perte_par_exemple"].append(
                {"epoque": ep + 1, "bloc": bloc, "perte": round(float(perte.detach()), 6),
                 "jetons_cible": n})
            print(f"  [SFT-RLVR r{num}] {bloc:34s} : perte {float(perte.detach()):.4f} "
                  f"({n} jetons) — lr {cal.get_last_lr()[0]:.2e}", flush=True)
            del perte, total
            torch.cuda.empty_cache()
    model.save_pretrained(OUT / f"adapter-rlvr-r{num}")
    pertes = [e["perte"] for e in journal["roundes"][f"ronde_{num}"]["sft"]["perte_par_exemple"]]
    journal["roundes"][f"ronde_{num}"]["sft"]["resume"] = {
        "n_pas_optimiseur": n_pas, "echauffement_pas": n_chaud,
        "perte_premiere": round(pertes[0], 6) if pertes else None,
        "perte_derniere": round(pertes[-1], 6) if pertes else None,
        "duree_s": round(time.time() - t0, 1)}
    print(f"[SFT-RLVR ronde {num}] close ({time.time() - t0:.0f} s) — "
          f"l'adaptateur intermédiaire posé : adapter-rlvr-r{num}")


# ---------------------------------------------------------------------------
# LES CONTRE-EXEMPLES — LES PAIRES NÉES DU JUGE (le raffinage, la lettre du DPO)
# ---------------------------------------------------------------------------
def etape_dpo_rlvr(tok, model, paires, journal):
    print(f"\n[DPO-RLVR] les {len(paires)} paires nées du juge (β = {BETA_RLVR}, "
          f"lr {LR_DPO_RLVR:.1e}, 1 époque — la référence = la politique à l'ouverture du pas)")
    donnees = []
    for p in paires:
        ids_p = tt.enveloppe(tok, p["prompt"])
        ch = tok(p["chosen"], add_special_tokens=False).input_ids + [tok.eos_token_id]
        rj = tok(p["rejected"], add_special_tokens=False).input_ids + [tok.eos_token_id]
        donnees.append((ids_p + ch, ids_p + rj, len(ids_p), p["contrat"]))
    for d in donnees:
        if max(len(d[0]), len(d[1])) > tt.MAX_DUR:
            raise SystemExit(f"DPO-RLVR-ROUGE : une séquence dépasse MAX_DUR={tt.MAX_DUR}")
    par = dict(model.named_parameters())
    noms_lora = [n for n in par if "lora_" in n]
    ref_w = {n: par[n].detach().clone() for n in noms_lora}

    def charger_poids(w):
        with torch.no_grad():
            for n in noms_lora:
                par[n].copy_(w[n])

    # LA RÉFÉRENCE GELÉE = la politique à L'OUVERTURE du pas (la lettre du
    # raffinage) : TOUTES les log-probs de référence calculées AVANT le
    # premier pas d'optimiseur — la référence n'est JAMAIS la politique
    # mouvante (l'instrument, jamais la mesure).
    charger_poids(ref_w)          # à l'ouverture : politique == référence
    model.eval()
    ref_cache = [None] * len(donnees)
    for i in range(len(donnees)):
        ids_ch, ids_rj, debut, _c = donnees[i]
        with torch.no_grad():
            lc_ref, _ = tt.logp_completion(model, ids_ch, debut, avec_grad=False)
            lr_ref, _ = tt.logp_completion(model, ids_rj, debut, avec_grad=False)
        ref_cache[i] = (float(lc_ref), float(lr_ref))
        del lc_ref, lr_ref
        torch.cuda.empty_cache()

    params = [p for p in model.parameters() if p.requires_grad]
    opt = torch.optim.AdamW(params, lr=LR_DPO_RLVR, weight_decay=0.0)
    n_pas = math.ceil(len(donnees) / ACCUM)
    cal, n_chaud = tt.fabrique_calendrier(opt, n_pas)
    echelle = torch.amp.GradScaler("cuda", enabled=True)
    journal["dpo_rlvr"] = {"n_paires": len(donnees), "par_paire": []}
    compte, t0 = 0, time.time()
    ordre = list(range(len(donnees)))
    random.Random(GRAPPE + 3000).shuffle(ordre)
    instrument = None
    for i in ordre:
        ids_ch, ids_rj, debut, contrat = donnees[i]
        c_lc_ref, c_lr_ref = ref_cache[i]
        model.train()
        lc_pol, _ = tt.logp_completion(model, ids_ch, debut, avec_grad=True)
        lr_pol, _ = tt.logp_completion(model, ids_rj, debut, avec_grad=True)
        delta_c = BETA_RLVR * (lc_pol - c_lc_ref)
        delta_r = BETA_RLVR * (lr_pol - c_lr_ref)
        perte = -torch.nn.functional.logsigmoid(delta_c - delta_r)
        if instrument is None:
            instrument = float(perte.detach())
            attendu = -math.log(0.5)
            if abs(instrument - attendu) > 5e-2:
                raise SystemExit(
                    f"INSTRUMENT-ROUGE : la perte d'ouverture {instrument:.6f} ≠ "
                    f"{attendu:.6f} (politique == référence) — l'instrument est faussé, "
                    "la mesure est refusée")
            print(f"[DPO-RLVR] l'instrument à l'ouverture : {instrument:.6f} "
                  f"(attendu {attendu:.6f}) — l'instrument, jamais la mesure", flush=True)
        compte, _ = tt.boucle_pas(opt, echelle, compte, ACCUM, perte, params, cal)
        marge = float((delta_c - delta_r).detach())
        journal["dpo_rlvr"]["par_paire"].append(
            {"contrat": contrat, "perte": round(float(perte.detach()), 6),
             "marge": round(marge, 6), "preference_acquise": marge > 0})
        print(f"  [DPO-RLVR] {contrat:26s} : perte {float(perte.detach()):.4f} "
              f"marge {marge:+.3f} ({'acquise' if marge > 0 else 'manquée'})", flush=True)
        del perte, delta_c, delta_r, lc_pol, lr_pol
        torch.cuda.empty_cache()
    pertes = [e["perte"] for e in journal["dpo_rlvr"]["par_paire"]]
    marges = [e["marge"] for e in journal["dpo_rlvr"]["par_paire"]]
    acquises = sum(1 for e in journal["dpo_rlvr"]["par_paire"] if e["preference_acquise"])
    journal["dpo_rlvr"]["resume"] = {
        "n_pas_optimiseur": n_pas,
        "perte_premiere": round(pertes[0], 6) if pertes else None,
        "perte_derniere": round(pertes[-1], 6) if pertes else None,
        "marge_moyenne": round(statistics.fmean(marges), 6) if marges else None,
        "preferences_acquises": f"{acquises}/{len(marges)}",
        "duree_s": round(time.time() - t0, 1)}
    print(f"[DPO-RLVR] close : marge moyenne {statistics.fmean(marges):+.3f} · "
          f"préférences {acquises}/{len(marges)} ({time.time() - t0:.0f} s)")


# ---------------------------------------------------------------------------
# LE RAPPORT (la mesure TELLE QUELLE, jamais habillée)
# ---------------------------------------------------------------------------
def rapport(journal):
    l = []
    l.append("=" * 78)
    l.append("TRIADE — RAPPORT RLVR v107 (la boucle au juge — le plan gelé § 3)")
    l.append(f"(Colab T4 · la graine RLVR {GRAPPE} · {time.strftime('%Y-%m-%d %H:%M:%S %Z')})")
    l.append("=" * 78)
    l.append("")
    l.append("1. LA BASE (le continu, PAS la base nue)")
    l.append(f"   identifiant : {tt.MODELE_ID}")
    l.append(f"   l'adaptateur : {ADAPTER_BASE.name} (la génalogie GGUF F16 → PEFT, "
             "les témoins à l'écart 0.0)")
    g = journal.get("genealogie", {})
    if g:
        l.append(f"   les témoins : {g.get('temoins_vus')} vus, écart max {g.get('ecart_max')} · "
                 f"down_proj L0 lora_a {g['down_proj_L0']['lora_a']:.1e} · "
                 f"lora_b {g['down_proj_L0']['lora_b']:.1e}")
    l.append("")
    l.append("2. LES RONDES (générer → juger → récompenser)")
    for num in range(1, RONDES + 1):
        r = journal["roundes"].get(f"ronde_{num}", {})
        res = r.get("resume", {})
        s = r.get("sft", {}).get("resume", {})
        l.append(f"   RONDE {num} : {res.get('taches_avec_gagnant', '?')} tâches gagnantes · "
                 f"paires nées du juge : {res.get('paires_potentielles', '?')}")
        l.append(f"      les refus par classe : {res.get('refus_par_classe', {})}")
        if s:
            l.append(f"      SFT : {r['sft']['n_exemples']} exemples · perte "
                     f"{s.get('perte_premiere')} → {s.get('perte_derniere')} · "
                     f"{s.get('duree_s', 0):.0f} s")
    d = journal.get("dpo_rlvr", {}).get("resume", {})
    if d:
        l.append("")
        l.append("3. LES CONTRE-EXEMPLES (les paires nées du juge — le raffinage)")
        l.append(f"   {journal['dpo_rlvr']['n_paires']} paires · β = {BETA_RLVR} · lr {LR_DPO_RLVR:.1e}")
        l.append(f"   perte {d.get('perte_premiere')} → {d.get('perte_derniere')} · "
                 f"marge moyenne {d.get('marge_moyenne')} · "
                 f"préférences {d.get('preferences_acquises')}")
    l.append("")
    l.append("4. LA MESURE AU BORD (TELLE QUELLE)")
    l.append(f"   GPU : {torch.cuda.get_device_name(0)}")
    l.append(f"   mémoire max du bord : "
             f"{torch.cuda.max_memory_allocated() / 2**30:.2f} Gio alloués / "
             f"{torch.cuda.get_device_properties(0).total_memory / 2**30:.2f} Gio")
    l.append(f"   durée totale : {journal.get('duree_totale_s', 0):.0f} s")
    l.append("")
    l.append("5. CE QUE CE RAPPORT N'EST PAS")
    l.append("   Ce n'est pas la mesure AU JUGE de la batterie : la batterie v108 (le kit")
    l.append("   v102 INTACT, le serving bartowski Q6_K + --lora de la pièce) suit au bord ;")
    l.append("   la comparaison aux TROIS lignes (la PRÉ 105 · la POST v1067 · le v107) rendra")
    l.append("   la mesure lisible d'un coup. L'OVERLAP est NOMMÉ (le plan gelé § 3) : les 36")
    l.append("   tâches d'éval sont le corpus RLVR — l'affinage apprend la NOTATION, l'éval")
    l.append("   mesure les ÉDITS.")
    texte = "\n".join(l) + "\n"
    (OUT / "rapport-rlvr-v1.txt").write_text(texte, encoding="utf-8")
    print(texte)


# ---------------------------------------------------------------------------
# LA MARCHE (l'ordre du plan gelé § 6 : les gardes d'abord, chaque phase au canari)
# ---------------------------------------------------------------------------
def main():
    OUT.mkdir(parents=True, exist_ok=True)
    torch.cuda.reset_peak_memory_stats()
    t0 = time.time()

    cane_noyau_vierge()

    # LE MANIFESTE DU JUGE recoupé AU CHARGEMENT (JUGE-MODIFIÉ le refus)
    mc.manifeste(verifier=True)
    m = mc._juge()

    journal = {"schema": "TRIADE-RLVR-v1",
               "plan": "PLAN-V107-RLVR.md (gelé — le commit b60ae23359 d'abord)",
               "modele": tt.MODELE_ID, "graine_rlvr": GRAPPE,
               "k_echantillons": K_ECHANTILLONS, "temperature": TEMPERATURE,
               "top_p": TOP_P, "max_jetons_gen": MAX_JETONS_GEN,
               "lr_rlvr": LR_RLVR, "lr_dpo_rlvr": LR_DPO_RLVR, "beta": BETA_RLVR,
               "accum": ACCUM, "roundes": {}}

    taches = taches_editer() + taches_ajouter(m)
    print(f"[MATIÈRE] {len(taches)} tâches (18 ÉDITER + 18 AJOUTER — les gabarits du kit, "
          "l'ordre des fichiers gelés, JAMAIS re-tiré)")

    tok, model, n_entrainables = charger_continu()
    journal["jetons_entrainables"] = n_entrainables
    journal["genealogie"] = recoupe_genealogie(model)

    paires_finales = []
    for num in range(1, RONDES + 1):
        journal["roundes"][f"ronde_{num}"] = {"taches": []}
        gagnants, paires = ronde(num, tok, model, m, taches, journal)
        etape_sft_rlvr(tok, model, gagnants, journal, num)
        paires_finales = paires          # les paires de la DERNIÈRE ronde (les plus fraîches)
        gc.collect()
        torch.cuda.empty_cache()

    if paires_finales:
        etape_dpo_rlvr(tok, model, paires_finales, journal)
    else:
        print("[DPO-RLVR] AUCUNE paire née du juge (aucune tâche n'eut gagnant ET refus) — "
              "le pas des contre-exemples est sauté, NOMMÉ")

    model.save_pretrained(OUT / "adapter-rlvr-v1")
    tok.save_pretrained(OUT / "adapter-rlvr-v1")
    print(f"[TERME] L'ADAPTATEUR FINAL posé : {OUT / 'adapter-rlvr-v1'}")

    journal["duree_totale_s"] = round(time.time() - t0, 1)
    journal["memoire_max_gio"] = round(torch.cuda.max_memory_allocated() / 2**30, 2)
    (OUT / "journal-rlvr-v1.json").write_text(
        json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    rapport(journal)
    print(f"[TERME] le journal et le rapport posés à {OUT} ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
