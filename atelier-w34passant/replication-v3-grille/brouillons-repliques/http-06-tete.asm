; =====================================================================
; MA NOTATION http-06 · détection de fin de tête · réplication W30
; Entrée : rcx = ptr tampon, rdx = remplissage utile
; Sorties : rax verdict ; succès : rdx = longueur tête CRLFCRLF incluse
; Verdicts : 0 complète ≤ 8192 · 1 incomplète (≤8192 sans terminateur)
;            2 limite dépassée (R2 : remplissage > 8192 SANS terminateur,
;               OU terminateur au-delà de 8192) · 3 LF isolé
; I2 : un seul balayage ; LF isolé tranché au premier
; =====================================================================
        xor r8, r8            ; i := 0
.balaye:
        cmp r8, rdx           ; i >= remplissage ?
        jge .fin_balaye
        mov al, byte ptr [rcx + r8]
        cmp al, 0x0A          ; LF ?
        jne .suivant
        ; --- LF trouvé en i : CR devant ? ---
        test r8, r8
        je .lf_isole          ; i == 0 : aucun octet devant → isolé
        cmp byte ptr [rcx + r8 - 1], 0x0D
        jne .lf_isole         ; pas de CR devant → LF isolé (Q4)
        ; --- CRLF trouvé : CRLF suivant immédiat ? (i+1 = CR, i+2 = LF) ---
        lea r9, [r8 + 1]
        cmp r9, rdx
        jge .incomplet        ; pas assez d'octets pour le 2e CRLF
        cmp byte ptr [rcx + r9], 0x0D
        jne .suivant          ; i+1 n'est pas CR : continuer le balayage
        lea r9, [r8 + 2]
        cmp r9, rdx
        jge .incomplet        ; LF final hors remplissage
        cmp byte ptr [rcx + r9], 0x0A
        jne .suivant          ; i+2 n'est pas LF : continuer
        ; --- terminateur CRLFCRLF complet : position fin = i+3 ---
        lea r9, [r8 + 3]
        ; R2/Q3 : terminateur au-delà de MAX_TETE → verdict 2
        cmp r9, 8192
        jg .verdict2
        mov rdx, r9           ; Q1 : longueur tête CRLFCRLF incluse
        xor eax, eax          ; verdict 0
        ret
.suivant:
        inc r8
        jmp .balaye
.fin_balaye:
    ; --- aucun terminateur dans le remplissage ---
    ; Q3/R1 : remplissage > MAX_TETE sans terminateur → verdict 2
    cmp rdx, 8192
    jg .verdict2
    ; Q2 : incomplète
    mov eax, 1
    ret
.incomplet:
    ; sorties par LF dont la suite du terminateur n'est pas (encore) là :
    ; la limite R2 s'applique au REMPLISSAGE (aucune tête partielle parsée
    ; au-delà) : remplissage > 8192 → verdict 2, sinon incomplète
    cmp rdx, 8192
    jg .verdict2
    mov eax, 1
    ret
.lf_isole:
        mov eax, 3            ; Q4
        ret
.verdict2:
        mov eax, 2
        ret
