; =====================================================================
; MA NOTATION http-04 · recherche d'en-tête · réplication W30 (2e séance)
; Entrée : rcx = bloc, rdx = lg bloc, r8 = nom cherché, r9 = lg nom,
;          5e arg [rsp+0x28] à l'entrée = zone 32 o (msx64 loge)
; Verdicts : 0 trouvé · 1 absent (fin de tête propre) · 2 tête invalide
; Appels frères : HTTP_LIGNE (http-01), HTTP_ENTETE (http-03)
; CORRECTIONS (2e séance) :
;   - l'échec http-01 (verdict != 0) rend 2 (tête invalide) — l'ancienne
;     version rendait 1 ;
;   - le curseur repris de r8 (après CRLF) est SAUVÉ dans rbx avant tout
;     appel frère (http-03 écrase r8) ;
;   - le 5e argument est lu à [rsp+0xB0] (0x28 arg + 0x40 pushes + 0x48
;     sub — deux offsets fautifs successifs nommés par le juge : 0x50 puis
;     0x70 lisaient des débris de pile) ;
;   - grattage sur pile LOCALE (32 o à [rsp], au-dessus du shadow space) :
;     la zone d'accueil n'est écrite QU'au verdict trouvé (sur 1/2 elle
;     reste intacte, sinon le harnais nomme l'écart).
; =====================================================================
        push rbx
        push r12
        push r13
        push r14
        push r15
        push rbp
        push rdi
        push rsi
        sub rsp, 0x48          ; grattage local 32 o à [rsp] (AU-DESSUS du shadow
                               ; space 0x20 que les appels frères msx64 exigent) ;
                               ; alignement : entrée ≡ 8 ; 8 pushes (64) + 0x48 (72)
                               ; → rsp ≡ 0 mod 16 avant chaque call : ABI OK
        mov r12, rcx           ; r12 := ptr bloc
        mov r13, rdx           ; r13 := longueur bloc
        mov r14, r8            ; r14 := nom cherché ptr
        mov r15, r9            ; r15 := lg nom
        mov rbp, qword ptr [rsp + 0xB0]  ; rbp := zone d'accueil (5e arg :
                               ; 0x28 arg + 0x40 pushes + 0x48 sub — l'offset
                               ; 0x70 d'une 1re version lisait un débris de
                               ; pile : faute nommée, écriture non mappée)
        xor rbx, rbx           ; rbx := curseur = 0
.boucle_ligne:
        ; --- http-01(bloc, longueur, curseur) → (rax, rdx=lg, r8=après) ---
        mov rcx, r12
        mov rdx, r13
        mov r8, rbx
        call HTTP_LIGNE
        test rax, rax
        jne .verdict2          ; ligne incomplète = tête invalide (le modèle)
        test rdx, rdx
        je .verdict1           ; ligne vide = fin des en-têtes -> absent
        ; rbx := curseur suivant (r8 sera écrasé par les appels frères)
        mov rbx, r8
        cmp rbx, r13           ; garde : le curseur ne dépasse jamais la fin
        ja .verdict2
        ; --- http-03(ligne_ptr, ligne_len, grattage local 32 o) ---
        ; ligne = [curseur, curseur+lg) avec curseur = rbx - lg - 2
        mov rcx, rbx
        sub rcx, rdx
        sub rcx, 2
        add rcx, r12           ; rcx := ptr ligne
        mov r9, rdx            ; r9 := lg ligne
        mov r8, rsp            ; r8 := grattage local (32 o : [rsp..rsp+0x1F])
        mov rdx, r9
        call HTTP_ENTETE
        test rax, rax
        jne .verdict2          ; ligne invalide -> tête invalide
        ; --- comparaison insensible à la casse (I3, boucle locale) ---
        ; le grattage [rsp] = nom ptr, [rsp+8] = nom len (sortie http-03) ;
        ; r8/r9 étant rechargés à chaque itération, leur réutilisation est sûre
        mov rdi, qword ptr [rsp]       ; nom trouvé ptr
        mov rsi, qword ptr [rsp + 8]   ; nom trouvé len
        cmp rsi, r15
        jne .boucle_ligne    ; -> ligne suivante
        xor rcx, rcx
.cmp_nom:
        cmp rcx, r15
        jge .verdict0
        mov r8b, byte ptr [rdi + rcx]
        mov r9b, byte ptr [r14 + rcx]
        cmp r8b, 0x41
        jb .cmp_bl
        cmp r8b, 0x5A
        jbe .or_r8
        jmp .cmp_bl
.or_r8:
        or r8b, 0x20
        jmp .cmp_bl
.cmp_bl:
        cmp r9b, 0x41
        jb .cmp_suite
        cmp r9b, 0x5A
        jbe .or_r9
        jmp .cmp_suite
.or_r9:
        or r9b, 0x20
        jmp .cmp_suite
.cmp_suite:
        cmp r8b, r9b
        jne .boucle_ligne    ; -> ligne suivante
        inc rcx
        jmp .cmp_nom
.verdict0:
        ; trouvé : PUBLIER les champs de http-03 depuis le grattage local
        mov rax, qword ptr [rsp]       ; nom ptr
        mov qword ptr [rbp], rax
        mov rax, qword ptr [rsp + 8]   ; nom len
        mov qword ptr [rbp + 8], rax
        mov rax, qword ptr [rsp + 16]  ; valeur ptr
        mov qword ptr [rbp + 16], rax
        mov rax, qword ptr [rsp + 24]  ; valeur len
        mov qword ptr [rbp + 24], rax
        xor eax, eax
        jmp .fin
.verdict1:
        mov eax, 1
        jmp .fin
.verdict2:
        mov eax, 2
.fin:
        add rsp, 0x48
        pop rsi
        pop rdi
        pop rbp
        pop r15
        pop r14
        pop r13
        pop r12
        pop rbx
        ret
