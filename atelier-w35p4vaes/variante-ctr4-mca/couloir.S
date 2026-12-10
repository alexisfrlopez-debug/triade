/* DÉRIVÉE DE LA MATRICE W31VAES — ctr4-kar8-unroll1 (le plan gelé PLAN-W31VAES.md ; la source couloir_sched512v2.S 5d2c7a4f… INTACTE, la transformation Nommée au générateur ; les QUATRE PORTES à porte_variantes.py AVANT toute mesure). */
/* couloir_sched512v2.S — LE SCHEDULE DE NOTATION OPTIMISÉ DE L'ÈRE 512
 * (W30VAES512OPT, l'Axe 6 corrigé de l'évaluation — la vague 30, le plan gelé
 * PLAN-W30AXES.md, sha256 consigné à EMPREINTES-PLANS-VAGUE30.txt AVANT toute
 * exécution ; le schedule v1 de W29VAES512 demeure INTACT, jamais retouché).
 *
 * LES TROIS CAUSES STRUCTURELLES DE L'ÉCART v1 (1,45× AU PROFIT DU C — mesuré
 * 760,5 ns contre 524,8 ns à contexte posé, n=20, l'atelier w29vaes512) ET LES
 * CORRECTIFS PORTÉS ICI :
 *   (1) LA FRONTIÈRE ASM/C — huit appels fold_pli par message (la réduction
 *       128-bit vécue en C) → SUPPRIMÉE : la repli ENTÈREMENT INLINÉE (les
 *       extractions de lanes, le Karatsuba acc⊗H³², la réduction de Gueron
 *       aux GPR — AUCUN appel dans la boucle) ;
 *   (2) LES STORES/RELOADS de la ligne des compteurs et de la table de
 *       réflexion autour de chaque repli → SUPPRIMÉS : la LIGNE (zmm0) et la
 *       TABLE (zmm5) VIVENT EN REGISTRE du message entier, l'acc (xmm15) AUSSI
 *       (jamais rendu au ctx hors l'entrée et la sortie du contrat) ;
 *   (3) LE CALENDRIER — les chaînes CTR DEUX À DEUX reconduites (le patron ymm
 *       à l'ère zmm, déjà porté au v1), le calendrier du compilateur battu
 *       par le schedule qui ne quitte plus les registres.
 *
 * LE CONTRAT DE CONTEXTE (couloir_sched512v2.c — les offsets EFFECTIFS du
 * struct, vérifiés au offsetof à la génération : Hp[31] = H³² à +0x5C0,
 * l'acc à +0x980, la pile n'est PLUS jamais écrite) :
 *   +0x000 rk[15] (zmm × 15)   +0x3C0 Hr   +0x3D0 Hp[32] (xmm × 32)
 *   +0x5D0 ej0  +0x5E0 iv[12] +0x600 vb[8] (zmm × 8)
 *   +0x800 LIGNE (zmm, compteurs [2|3|4|5])  +0x840 CTL (zmm)
 *   +0x880 QUATRE (zmm, l'incrément masqué)   +0x8C0 M (0x0F)  +0x900 MF0 (0xF0)
 *   +0x940 T (la table de réflexion, zmm5)    +0x980 acc (xmm15)
 *
 * LE SÉMANTIQUE INCHANGÉE : AES-256-GCM, le pli de 512 octets (32 blocs) aux
 * HUIT frappes, les vb [H^{32-4p} | H^{31-4p} | H^{30-4p} | H^{29-4p}] par
 * voie, la pile ZMM pliée aux quatre voies UNE fois par pli, la réduction de
 * Gueron, la queue GCM au pilote — le v1 RESTE la référence de notation (la
 * pièce du manifeste), le v2 est l'optimisation mesurée.
 *
 * Interface (SysV) : couloir_sched512v2_msg(rdi=ctx, rsi=clair, rdx=chiffre)
 */
.intel_syntax noprefix
.text
.globl couloir_sched512v2_msg
.type couloir_sched512v2_msg, @function
couloir_sched512v2_msg:
    push rbx
    push r12
    push r13
    push r14
    push r15
    mov  r10, rdi                 # le ctx
    mov  r13, rsi                 # le clair
    mov  r14, rdx                 # le chiffre
    mov  r12, r10                 # rk = ctx+0
    vmovdqu64 zmm0, [r10 + 0x800] # la ligne des compteurs (vivante tout le message)
    vmovdqu64 zmm5, [r10 + 0x940] # la table de réflexion (vivante tout le message)
    vmovdqu64 xmm15, [r10 + 0x980] # L'ACC DU CONTRAT (l'aad déjà plié par le pilote)
    vpxord zmm16, zmm16, zmm16    # la pile lo
    vpxord zmm17, zmm17, zmm17    # la pile hi
    xor  r15, r15                 # le pli (0..7)

# ---- LA FRAPPE PAIRE : les DEUX chaînes pipelinées ----------------------------
.macro FRAPPE2 a, b, off_a, off_b, vb_a, vb_b
    vpshufb  \a, zmm0, [r10 + 0x840]          # la CTL
    vpaddd   zmm0, zmm0, [r10 + 0x880]        # += 4 au dword 0 de chaque voie
    vpshufb  \b, zmm0, [r10 + 0x840]
    vpaddd   zmm0, zmm0, [r10 + 0x880]
    vpxord   \a, \a, [r12]                    # rk0
    vpxord   \b, \b, [r12]
.irp OFF, 0x40, 0x80, 0xC0, 0x100, 0x140, 0x180, 0x1C0, 0x200, 0x240, 0x280, 0x2C0, 0x300, 0x340
    vaesenc  \a, \a, [r12 + \OFF]             # rk1..rk13 — les tours pipelinés
    vaesenc  \b, \b, [r12 + \OFF]
.endr
    vaesenclast \a, \a, [r12 + 0x380]         # rk14
    vaesenclast \b, \b, [r12 + 0x380]
    vpxord   \a, \a, [r13 + \off_a]           # ⊕ le clair (64 octets)
    vmovdqu64 [r14 + \off_a], \a              # le chiffre
    vpxord   \b, \b, [r13 + \off_b]
    vmovdqu64 [r14 + \off_b], \b
    # la frontière réfléchie (la table zmm5 en REGISTRE, le contrôle mémoire)
    vpandd   zmm6, \a, [r10 + 0x8C0]          # M = 0x0F
    vpshufb  zmm6, zmm5, zmm6
    vpsrlw   zmm7, \a, 4
    vpandd   zmm7, zmm7, [r10 + 0x8C0]
    vpshufb  zmm7, zmm5, zmm7
    vpsllw   \a, zmm6, 4
    vpandd   \a, \a, [r10 + 0x900]            # MF0 = 0xF0
    vpord    \a, \a, zmm7
    vpandd   zmm6, \b, [r10 + 0x8C0]
    vpshufb  zmm6, zmm5, zmm6
    vpsrlw   zmm7, \b, 4
    vpandd   zmm7, zmm7, [r10 + 0x8C0]
    vpshufb  zmm7, zmm5, zmm7
    vpsllw   \b, zmm6, 4
    vpandd   \b, \b, [r10 + 0x900]
    vpord    \b, \b, zmm7
    # le produit de la frappe a : a × vb_a → la pile
    vmovdqu64 zmm8, [r10 + \vb_a]             # le vb de la frappe
    vunpcklpd zmm6, \a, \a
    vunpckhpd zmm7, \a, \a
    vpxord    zmm6, zmm6, zmm7                # a01 doublé
    vunpcklpd zmm9, zmm8, zmm8
    vunpckhpd zmm10, zmm8, zmm8
    vpxord    zmm9, zmm9, zmm10               # b01 doublé
    vpclmulqdq zmm11, \a, zmm8, 0x00           # l
    vpclmulqdq zmm12, \a, zmm8, 0x11           # h
    vpclmulqdq zmm13, zmm6, zmm9, 0x00         # m
    vpxord    zmm13, zmm13, zmm11
    vpxord    zmm13, zmm13, zmm12             # m'
    vpslldq   zmm14, zmm13, 8
    vpxord    zmm16, zmm16, zmm11
    vpxord    zmm16, zmm16, zmm14             # la pile lo
    vpsrldq   zmm14, zmm13, 8
    vpxord    zmm17, zmm17, zmm12
    vpxord    zmm17, zmm17, zmm14             # la pile hi
    # le produit de la frappe b
    vmovdqu64 zmm8, [r10 + \vb_b]
    vunpcklpd zmm6, \b, \b
    vunpckhpd zmm7, \b, \b
    vpxord    zmm6, zmm6, zmm7
    vunpcklpd zmm9, zmm8, zmm8
    vunpckhpd zmm10, zmm8, zmm8
    vpxord    zmm9, zmm9, zmm10
    vpclmulqdq zmm11, \b, zmm8, 0x00
    vpclmulqdq zmm12, \b, zmm8, 0x11
    vpclmulqdq zmm13, zmm6, zmm9, 0x00
    vpxord    zmm13, zmm13, zmm11
    vpxord    zmm13, zmm13, zmm12
    vpslldq   zmm14, zmm13, 8
    vpxord    zmm16, zmm16, zmm11
    vpxord    zmm16, zmm16, zmm14
    vpsrldq   zmm14, zmm13, 8
    vpxord    zmm17, zmm17, zmm12
    vpxord    zmm17, zmm17, zmm14
.endm

.macro AES4 a, b, c, d, off_a, off_b, off_c, off_d
    vpshufb  \a, zmm0, [r10 + 0x840]
    vpaddd   zmm0, zmm0, [r10 + 0x880]
    vpshufb  \b, zmm0, [r10 + 0x840]
    vpaddd   zmm0, zmm0, [r10 + 0x880]
    vpshufb  \c, zmm0, [r10 + 0x840]
    vpaddd   zmm0, zmm0, [r10 + 0x880]
    vpshufb  \d, zmm0, [r10 + 0x840]
    vpaddd   zmm0, zmm0, [r10 + 0x880]
    vpxord   \a, \a, [r12]                # rk0
    vpxord   \b, \b, [r12]                # rk0
    vpxord   \c, \c, [r12]                # rk0
    vpxord   \d, \d, [r12]                # rk0
.irp OFF, 0x40, 0x80, 0xC0, 0x100, 0x140, 0x180, 0x1C0, 0x200, 0x240, 0x280, 0x2C0, 0x300, 0x340
    vaesenc  \a, \a, [r12 + \OFF]
    vaesenc  \b, \b, [r12 + \OFF]
    vaesenc  \c, \c, [r12 + \OFF]
    vaesenc  \d, \d, [r12 + \OFF]
.endr
    vaesenclast \a, \a, [r12 + 0x380]
    vaesenclast \b, \b, [r12 + 0x380]
    vaesenclast \c, \c, [r12 + 0x380]
    vaesenclast \d, \d, [r12 + 0x380]
    vpxord   \a, \a, [r13 + \off_a]     # ⊕ le clair
    vmovdqu64 [r14 + \off_a], \a
    vpxord   \b, \b, [r13 + \off_b]     # ⊕ le clair
    vmovdqu64 [r14 + \off_b], \b
    vpxord   \c, \c, [r13 + \off_c]     # ⊕ le clair
    vmovdqu64 [r14 + \off_c], \c
    vpxord   \d, \d, [r13 + \off_d]     # ⊕ le clair
    vmovdqu64 [r14 + \off_d], \d
.endm

.macro GHASH4 a, b, c, d, off_a, off_b, off_c, off_d, vb_a, vb_b, vb_c, vb_d
    vpandd   zmm6, \a, [r10 + 0x8C0]          # M = 0x0F
    vpshufb  zmm6, zmm5, zmm6
    vpsrlw   zmm7, \a, 4
    vpandd   zmm7, zmm7, [r10 + 0x8C0]
    vpshufb  zmm7, zmm5, zmm7
    vpsllw   \a, zmm6, 4
    vpandd   \a, \a, [r10 + 0x900]            # MF0 = 0xF0
    vpord    \a, \a, zmm7
    vpandd   zmm6, \b, [r10 + 0x8C0]          # M = 0x0F
    vpshufb  zmm6, zmm5, zmm6
    vpsrlw   zmm7, \b, 4
    vpandd   zmm7, zmm7, [r10 + 0x8C0]
    vpshufb  zmm7, zmm5, zmm7
    vpsllw   \b, zmm6, 4
    vpandd   \b, \b, [r10 + 0x900]            # MF0 = 0xF0
    vpord    \b, \b, zmm7
    vpandd   zmm6, \c, [r10 + 0x8C0]          # M = 0x0F
    vpshufb  zmm6, zmm5, zmm6
    vpsrlw   zmm7, \c, 4
    vpandd   zmm7, zmm7, [r10 + 0x8C0]
    vpshufb  zmm7, zmm5, zmm7
    vpsllw   \c, zmm6, 4
    vpandd   \c, \c, [r10 + 0x900]            # MF0 = 0xF0
    vpord    \c, \c, zmm7
    vpandd   zmm6, \d, [r10 + 0x8C0]          # M = 0x0F
    vpshufb  zmm6, zmm5, zmm6
    vpsrlw   zmm7, \d, 4
    vpandd   zmm7, zmm7, [r10 + 0x8C0]
    vpshufb  zmm7, zmm5, zmm7
    vpsllw   \d, zmm6, 4
    vpandd   \d, \d, [r10 + 0x900]            # MF0 = 0xF0
    vpord    \d, \d, zmm7
    vmovdqu64 zmm8, [r10 + \vb_a]             # le vb de la frappe
    vunpcklpd zmm6, \a, \a
    vunpckhpd zmm7, \a, \a
    vpxord    zmm6, zmm6, zmm7                # a01 doublé
    vunpcklpd zmm9, zmm8, zmm8
    vunpckhpd zmm10, zmm8, zmm8
    vpxord    zmm9, zmm9, zmm10               # b01 doublé
    vpclmulqdq zmm11, \a, zmm8, 0x00           # l
    vpclmulqdq zmm12, \a, zmm8, 0x11           # h
    vpclmulqdq zmm13, zmm6, zmm9, 0x00         # m
    vpxord    zmm13, zmm13, zmm11
    vpxord    zmm13, zmm13, zmm12             # m'
    vpslldq   zmm14, zmm13, 8
    vpxord    zmm16, zmm16, zmm11
    vpxord    zmm16, zmm16, zmm14             # la pile lo
    vpsrldq   zmm14, zmm13, 8
    vpxord    zmm17, zmm17, zmm12
    vpxord    zmm17, zmm17, zmm14             # la pile hi
    vmovdqu64 zmm8, [r10 + \vb_b]             # le vb de la frappe
    vunpcklpd zmm6, \b, \b
    vunpckhpd zmm7, \b, \b
    vpxord    zmm6, zmm6, zmm7                # a01 doublé
    vunpcklpd zmm9, zmm8, zmm8
    vunpckhpd zmm10, zmm8, zmm8
    vpxord    zmm9, zmm9, zmm10               # b01 doublé
    vpclmulqdq zmm11, \b, zmm8, 0x00           # l
    vpclmulqdq zmm12, \b, zmm8, 0x11           # h
    vpclmulqdq zmm13, zmm6, zmm9, 0x00         # m
    vpxord    zmm13, zmm13, zmm11
    vpxord    zmm13, zmm13, zmm12             # m'
    vpslldq   zmm14, zmm13, 8
    vpxord    zmm16, zmm16, zmm11
    vpxord    zmm16, zmm16, zmm14             # la pile lo
    vpsrldq   zmm14, zmm13, 8
    vpxord    zmm17, zmm17, zmm12
    vpxord    zmm17, zmm17, zmm14             # la pile hi
    vmovdqu64 zmm8, [r10 + \vb_c]             # le vb de la frappe
    vunpcklpd zmm6, \c, \c
    vunpckhpd zmm7, \c, \c
    vpxord    zmm6, zmm6, zmm7                # a01 doublé
    vunpcklpd zmm9, zmm8, zmm8
    vunpckhpd zmm10, zmm8, zmm8
    vpxord    zmm9, zmm9, zmm10               # b01 doublé
    vpclmulqdq zmm11, \c, zmm8, 0x00           # l
    vpclmulqdq zmm12, \c, zmm8, 0x11           # h
    vpclmulqdq zmm13, zmm6, zmm9, 0x00         # m
    vpxord    zmm13, zmm13, zmm11
    vpxord    zmm13, zmm13, zmm12             # m'
    vpslldq   zmm14, zmm13, 8
    vpxord    zmm16, zmm16, zmm11
    vpxord    zmm16, zmm16, zmm14             # la pile lo
    vpsrldq   zmm14, zmm13, 8
    vpxord    zmm17, zmm17, zmm12
    vpxord    zmm17, zmm17, zmm14             # la pile hi
    vmovdqu64 zmm8, [r10 + \vb_d]             # le vb de la frappe
    vunpcklpd zmm6, \d, \d
    vunpckhpd zmm7, \d, \d
    vpxord    zmm6, zmm6, zmm7                # a01 doublé
    vunpcklpd zmm9, zmm8, zmm8
    vunpckhpd zmm10, zmm8, zmm8
    vpxord    zmm9, zmm9, zmm10               # b01 doublé
    vpclmulqdq zmm11, \d, zmm8, 0x00           # l
    vpclmulqdq zmm12, \d, zmm8, 0x11           # h
    vpclmulqdq zmm13, zmm6, zmm9, 0x00         # m
    vpxord    zmm13, zmm13, zmm11
    vpxord    zmm13, zmm13, zmm12             # m'
    vpslldq   zmm14, zmm13, 8
    vpxord    zmm16, zmm16, zmm11
    vpxord    zmm16, zmm16, zmm14             # la pile lo
    vpsrldq   zmm14, zmm13, 8
    vpxord    zmm17, zmm17, zmm12
    vpxord    zmm17, zmm17, zmm14             # la pile hi
.endm

# ---- LA REPLI INLINÉE (le correctif 1+2 de l'Axe 6) ---------------------------
# La réduction 128-bit SANS appel : les quatre lanes de chaque pile xorées,
# le Karatsuba acc(xmm15) ⊗ H³² ([r10+0x5C0]), la réduction de Gueron aux GPR.
# La LIGNE (zmm0) et la TABLE (zmm5) ne quittent JAMAIS leurs registres ; l'acc
# vit en xmm15 du message entier (reçu du contrat, rendu au contrat à la sortie).
.macro REPLI_INLINE
    # p_lo = les quatre lanes de la pile lo, xorées
    vextracti32x4 xmm6, zmm16, 0
    vextracti32x4 xmm7, zmm16, 1
    vextracti32x4 xmm8, zmm16, 2
    vextracti32x4 xmm9, zmm16, 3
    vpxord xmm6, xmm6, xmm7
    vpxord xmm8, xmm8, xmm9
    vpxord xmm6, xmm6, xmm8                 # p_lo (xmm6)
    # p_hi
    vextracti32x4 xmm10, zmm17, 0
    vextracti32x4 xmm11, zmm17, 1
    vextracti32x4 xmm12, zmm17, 2
    vextracti32x4 xmm13, zmm17, 3
    vpxord xmm10, xmm10, xmm11
    vpxord xmm12, xmm12, xmm13
    vpxord xmm7, xmm10, xmm12                # p_hi (xmm7)
    # le Karatsuba acc ⊗ H³² : l = 0x00, h = 0x11, m' au doublé des a01/b01
    vmovdqu64 xmm8, [r10 + 0x5C0]            # Hp[31] = H³²
    vunpcklpd xmm9, xmm15, xmm15
    vunpckhpd xmm11, xmm15, xmm15
    vpxord xmm9, xmm9, xmm11                  # a01
    vunpcklpd xmm10, xmm8, xmm8
    vunpckhpd xmm12, xmm8, xmm8
    vpxord xmm10, xmm10, xmm12                # b01
    vpclmulqdq xmm13, xmm15, xmm8, 0x00       # l
    vpclmulqdq xmm14, xmm15, xmm8, 0x11       # h
    vpclmulqdq xmm1, xmm9, xmm10, 0x00        # m
    vpxord xmm1, xmm1, xmm13
    vpxord xmm1, xmm1, xmm14                  # m'
    vpslldq xmm2, xmm1, 8
    vpxord xmm2, xmm2, xmm13                  # alo = l ⊕ (m'≪8)
    vpsrldq xmm3, xmm1, 8
    vpxord xmm3, xmm3, xmm14                  # ahi = h ⊕ (m'≫8)
    vpxord xmm6, xmm6, xmm2                   # lo = p_lo ⊕ alo
    vpxord xmm7, xmm7, xmm3                   # hi = p_hi ⊕ ahi
    # LA RÉDUCTION DE GUERON aux GPR : d, puis h = xd ⊕ shl128¹,²,⁷, l'acc' = lo ⊕ h
    vmovq rax, xmm7                           # x2 = hi.lo64
    vpextrq rcx, xmm7, 1                       # x3 = hi.hi64
    # d = x2 ⊕ (x3≫63) ⊕ (x3≫62) ⊕ (x3≫57)
    mov rdx, rcx
    shr rdx, 63
    xor rax, rdx
    mov rdx, rcx
    shr rdx, 62
    xor rax, rdx
    mov rdx, rcx
    shr rdx, 57
    xor rax, rdx                               # rax = d
    # h.hi = x3 ⊕ shld(x3,d,1) ⊕ shld(x3,d,2) ⊕ shld(x3,d,7)
    mov r8, rcx
    shld r8, rax, 1
    mov r9, rcx
    shld r9, rax, 2
    mov rdx, rcx
    shld rdx, rax, 7
    xor r8, r9
    xor r8, rdx
    xor r8, rcx                               # r8 = h.hi
    # h.lo = d ⊕ (d≪1) ⊕ (d≪2) ⊕ (d≪7) — la voie basse du décalage 128-bit
    # ne reçoit JAMAIS les bits de x3 (shl128 : .lo = d≪k seul, vérifié au C)
    mov rdx, rax
    shl rdx, 1
    mov r9, rax
    shl r9, 2
    mov r11, rax
    shl r11, 7
    xor rdx, r9
    xor rdx, r11
    xor rdx, rax                               # rdx = h.lo
    # l'acc' = [h.lo, h.hi] ⊕ lo
    vmovq xmm15, rdx
    vmovq xmm4, r8
    vpunpcklqdq xmm15, xmm15, xmm4            # xmm15 = [h.lo, h.hi]
    vpxord xmm15, xmm15, xmm6                 # acc' = h ⊕ lo
    # les piles remises à zéro (le pli suivant repart net)
    vpxord zmm16, zmm16, zmm16
    vpxord zmm17, zmm17, zmm17
.endm

.boucle_pli:
    # LE PIPELINE EXPLICITE (PIPE-MCA) : les AES de la frappe B précèdent
    # les GHASH de la frappe A dans le flux — l'indépendance AES/GHASH
    # rendue EXPLICITE au moteur hors-ordre (le guide llvm-mca).
    AES4   zmm1, zmm2, zmm3, zmm4, 0x000, 0x040, 0x080, 0x0C0
    AES4   zmm20, zmm21, zmm22, zmm23, 0x100, 0x140, 0x180, 0x1C0
    GHASH4 zmm1, zmm2, zmm3, zmm4, 0x000, 0x040, 0x080, 0x0C0, 0x600, 0x640, 0x680, 0x6C0
    GHASH4 zmm20, zmm21, zmm22, zmm23, 0x100, 0x140, 0x180, 0x1C0, 0x700, 0x740, 0x780, 0x7C0
    REPLI_INLINE
    add  r13, 512
    add  r14, 512
    inc  r15
    cmp  r15, 8
    jb   .boucle_pli
    # l'acc rendu au contrat du pilote (la queue GCM le lit)
    vmovdqu64 [r10 + 0x980], xmm15
    pop r15
    pop r14
    pop r13
    pop r12
    pop rbx
    ret
