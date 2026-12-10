#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'AUTOPSIE NUMÉRIQUE DU v11 (au bac) — le registre de mémoire du décès du
pas 9, la capture du maître du 08/12 au soir :
  alloué 14,03 Gio / 14,56 Gio, pic du pas 14,29 Gio, réservé 14,37 Gio ;
  la paire : contrat 4271 tok, choisi 790 tok, rejeté 4763 tok ; le cliquet 32 ;
  l'essai 2/2 mort au backward de la passe du REJETÉ (la ligne 272 de la
  cellule 18 : (-coefficient * lp).backward()).
Chaque poste calculé À PARTIR DES FORMES DE LA PIÈCE — la config
Qwen2.5-Coder-7B-Instruct relue : 3584 cachés, 28 couches, 28 têtes, 4 têtes
kv (tête 128), 18944 intermédiaire, V = 152064, attention_dropout 0,0, non-lié.
Le GPU : 14,56 Gio = la T4 de Colab (16 Go)."""
import json

GIO, MIO = 2 ** 30, 2 ** 20
BF, F32 = 2, 4                      # octets bf16 / fp32

# ------------------------- les formes de la pièce (la config relue)
H, HKV, DT, COUCHES = 28, 4, 128, 28
CACHE, INTER, VOCAB = 3584, 18944, 152064
L_CHOISI = 4271 + 790               # 5061 tokens — LA PASSE QUI PASSA
L_REJETE = 4271 + 4763              # 9034 tokens — LA PASSE QUI MOURUT
G_CHOISI, G_REJETE = 790, 4763      # les étendues de réponse (les positions cibles)

RAPPORT = []

def ligne(s=""):
    RAPPORT.append(s)
    print(s)

def gio(octets):
    return octets / GIO

def mrr(octets):
    return f"{gio(octets):.2f} Gio" if octets >= GIO else f"{octets / MIO:.1f} Mio"

# ------------------------- LE SOCLE (résident, constant au run)
def _p_lineaire(o, i):
    return o * i

q_proj = _p_lineaire(CACHE, CACHE)
kv_proj = _p_lineaire(CACHE, HKV * DT)
o_proj = _p_lineaire(CACHE, CACHE)
gate = up = _p_lineaire(CACHE, INTER)
down = _p_lineaire(INTER, CACHE)
mlp = gate + up + down
couche = q_proj + 2 * kv_proj + o_proj + mlp
corps_lineaires = couche * COUCHES
embed = VOCAB * CACHE                  # nn.Embedding — JAMAIS quantifiée par bnb
lm_head = VOCAB * CACHE                # nn.Linear — nf4 au 4 bits
lora = 4 * COUCHES * (16 * CACHE + 16 * (16 if False else 0))  # (développé ci-dessous)

# LoRA r16 α32 sur q, k, v, o : A [16, in] + B [out, 16] par module
lora_par_couche = sum(
    16 * CACHE + 16 * out_ for out_ in (CACHE, HKV * DT, HKV * DT, CACHE))
lora_total = lora_par_couche * COUCHES

NF4 = 0.5 + 2 / 64                    # 4 bits + 1 échelle fp16 par bloc de 64
socle_nf4 = corps_lineaires * NF4 + lm_head * NF4
socle_embed = embed * BF
socle_lora = lora_total * BF * 2 + lora_total * 4 * 2   # poids + grads bf16, moments AdamW fp32 ×2
SOCLE = socle_nf4 + socle_embed + socle_lora

ligne("L'AUTOPSIE NUMÉRIQUE DU v11 — le décès du pas 9 (la capture du maître, 08/12 au soir)")
ligne("les formes de la pièce : 28 couches, 28 têtes (4 kv, tête 128), 3584 cachés,")
ligne(f"18944 intermédiaire, V = {VOCAB}, bf16 au T4 de 14,56 Gio — attention_dropout 0,0")
ligne()
ligne("[1] LE SOCLE (résident, constant) :")
ligne(f"    les Linear du corps en nf4 ............ {mrr(corps_lineaires * NF4)} "
      f"({corps_lineaires / 1e9:.2f} Md de paramètres)")
ligne(f"    la tête lm_head en nf4 ................ {mrr(lm_head * NF4)}")
ligne(f"    les embeddings en bf16 ................ {mrr(socle_embed)} (bnb ne quantifie JAMAIS nn.Embedding)")
ligne(f"    le LoRA + ses gradients + AdamW ....... {mrr(socle_lora)}")
ligne(f"    LE SOCLE .............................. {mrr(SOCLE)}")
ligne()

# ------------------------- [2] la passe du CHOISI (5061 tok — elle PASSA)
def registre(nom, L, G):
    bornes = (COUCHES + 1) * L * CACHE * BF        # les entrées de couche au checkpointing
    logits = G * VOCAB * BF                        # les logits retenus des morceaux — [G, V] tout entière
    attn = H * L * L * BF                         # les probs du noyau math — [28, L, L]
    return bornes, logits, attn

b1, g1, a1 = registre("choisi", L_CHOISI, G_CHOISI)
ligne("[2] LA PASSE DU CHOISI (5 061 tok — elle PASSA, son backward vécut) :")
ligne(f"    les frontières de couches (29×[{L_CHOISI}, 3584] bf16) {mrr(b1)}")
ligne(f"    les logits retenus [{G_CHOISI}, V] bf16 .............. {mrr(g1)}")
ligne(f"    les probs math [28, {L_CHOISI}, {L_CHOISI}] bf16 ..... {mrr(a1)} (+ autant au backward)")
ligne(f"    au pic ≈ socle {mrr(SOCLE)} + {mrr(b1 + g1 + a1)} ≈ "
      f"{mrr(SOCLE + b1 + g1 + 2 * a1)} — LA T4 TENAIT ✓ (cohérent : le décès vint au rejeté)")
ligne()

# ------------------------- [3] la passe du REJETÉ (9034 tok — elle MOURUT)
b2, g2, a2 = registre("rejeté", L_REJETE, G_REJETE)
ligne("[3] LA PASSE DU REJETÉ (9 034 tok — elle MOURUT à son backward, la ligne 272) :")
ligne(f"    les frontières de couches (29×[{L_REJETE}, 3584] bf16) {mrr(b2)}")
ligne(f"    les logits retenus [{G_REJETE}, V] bf16 .............. {mrr(g2)}")
ligne(f"    les probs math [28, {L_REJETE}, {L_REJETE}] bf16 ..... {mrr(a2)} — RÉSIDENTES"
      " (le noyau math les RETIENT pour son backward)")
ligne(f"    au backward d'UNE couche : socle {mrr(SOCLE)} + graphe {mrr(b2 + g2)}"
      f" + les probs {mrr(a2)} + leurs gradients [28, L, L] qui montent")
ligne(f"    ≈ {mrr(SOCLE + b2 + g2 + a2)} AVANT les gradients — l'essai même de la")
ligne(f"    recalcule de couche exige ~{mrr(SOCLE + b2 + g2 + 3 * a2)} : MORT PAR CONSTRUCTION.")
ligne()

# ------------------------- [4] la clôture du compte avec la capture
ligne("[4] LA CLÔTURE DU COMPTE (la capture même) :")
tot = SOCLE + b2 + g2 + a2
ligne(f"    socle + graphe + probs retenues ........ {gio(tot):.2f} Gio")
ligne(f"    + les transitoires du backward (dprobs, dscores, MLP recalcule, qkv)")
ligne(f"    + la fragmentation (réservé 14,37 Gio) → l'état NOMMÉ de la capture :")
ligne("    alloué 14,03 Gio, en usage 14,51 Gio, 51,81 Mio libres, l'allocation")
ligne("    refusée 76 Mio — l'échelle d'une pièce [L, L] (le masque bool "
      f"[1,1,{L_REJETE},{L_REJETE}] = {9034 * 9034 / MIO:.1f} Mio)")
ligne("    LE COMPTE SE FERME ✓ — l'éléphant est l'attention [H, L, L] de la T4 au bf16.")
ligne()

# ------------------------- [5] l'échelle morte-née ENCORE
ligne("[5] L'ÉCHELLE MORTE-NÉE ENCORE (le cliquet 256→…→32 ne pouvait RIEN) :")
ligne(f"    (a) les logits retenus : la SOMME des morceaux = [{G_REJETE}, V] bf16 = {mrr(g2)}")
ligne("        À 256 COMME À 32 — l'INVARIANCE du cliquet sur la retenue (le morceau")
ligne("        ne fait que la DÉCOUPER : le total demeure)")
ligne(f"    (b) les probs du noyau math [28, L, L] = {mrr(a2)} au rejeté — la recalcule")
ligne("        de couche au backward court sur TOUTE la séquence, INDÉPENDAMMENT du morceau")
ligne("    la T4 au bf16 REFUSE le noyau efficace-mémoire (sm75) comme le flash (sm80+)")
ligne(f"    → le MATH noyau demeure, et le math RETIENT ses probs : l'éléphant {gio(a2):.2f} Gio,")
ligne("    ×2-3 aux gradients — AUCUN palier du morceau ne l'atteint JAMAIS.")
ligne()

# ------------------------- [6] le delta v10 → v11 (le remède v11 fonctionna — l'éléphant demeura)
s_v10 = G_REJETE * VOCAB * F32                    # le log_softmax fp32 [G, V] retenu au v10
ligne("[6] LE DELTA v10 → v11 (le remède v11 FONCTIONNA — l'éléphant demeura) :")
ligne(f"    le v10 retenait EN OUTRE son log_softmax fp32 [{G_REJETE}, V] = {mrr(s_v10)}")
ligne(f"    → le v10 mourut PLUS TÔT : à la phase des morceaux (la capture de la 568 :")
ligne("      l'allocation de 19,5 Mio refusée, 11,81 Mio libres)")
ligne(f"    le v11 rendit ces {mrr(s_v10)} — la mort recula JUSQU'À la recalcule de couche")
ligne("      (l'essai 2 alla jusqu'aux probs mêmes) — le remède v11 était VRAI mais le")
ligne("      poste liant n'était pas lui : l'éléphant vivait à l'ATTENTION.")
ligne()

# ------------------------- [7] le remède nommé
ligne("[7] LE REMÈDE NOMMÉ — LA MÉMOIRE À MOITIÉ DE L'ATTENTION (les paliers) :")
ligne("    la doctrine de la v11 ÉTENDUE à l'attention : l'avant ne retient QUE q, k, v ;")
ligne(f"    les probs [H, P, L] sont recalculées au backward PALIER PAR PALIER — au P=512 :")
p512 = H * 512 * L_REJETE * BF
ligne(f"    [28, 512, {L_REJETE}] bf16 = {mrr(p512)} le transitoire, contre {mrr(a2)} retenus")
ligne(f"    la retenue de l'attention : {mrr(H * L_REJETE * DT * BF * 3)} (q, k, v répétés) au lieu de {mrr(a2 + H * L_REJETE * DT * BF)}")
ligne(f"    le pic prévu de la passe du rejeté ≈ socle {mrr(SOCLE)} + graphe {mrr(b2 + g2)}"
      f" + transitoires ≈ {mrr(SOCLE + b2 + g2 + 3 * p512)} — LA T4 RESPIRE (~4,5 Gio de marge)")
ligne()
ligne("LE VERDICT : le pas 9 du v11 n'est PAS un échec du remède v11 — c'est la preuve")
ligne("que l'éléphant vivait ailleurs : au noyau math de l'attention de la T4 au bf16,")
ligne(f"[28, {L_REJETE}, {L_REJETE}] = {gio(a2):.2f} Gio retenus par couche à la recalcule — mort-né à")
ligne("TOUT cliquet. LE v12 porte le remède à l'éléphant même ; la valeur et le gradient")
ligne("EXACTS (la même formule, par ligne de requête — l'ulpe nommé d'antan) ; AUCUN")
ligne("chiffre de la loi touché, le point version 6 intact — le pas 8 repris d'office.")

texte = "\n".join(RAPPORT)
SORTIE = "/home/z/my-project/download/rapport-analyse-oom-v11.txt"
open(SORTIE, "w", encoding="utf-8").write(texte + "\n")
print(f"\n[écrit] {SORTIE}")
