; =====================================================================
; MA NOTATION http-03 · ligne d'en-tête · réplication W30
; Entrée : rcx = ptr ligne, rdx = longueur, r8 = zone 32 o
; Zone : nom ptr@0, nom len@8, valeur ptr@16, valeur len@24
; Verdicts : 0 OK · 1 pas de ':' · 2 nom invalide (vide ou blanc avant :)
; Feuille pure I1-I5 : découpe par bornes, le tampon n'est jamais réécrit
; Compacte : la zone vit sur la pile (push), volatils pour le balayage
; =====================================================================
        push r8             ; sauve le pointeur de zone (réstitué aux sorties)
        mov r10, rcx        ; r10 := ptr ligne
        mov r11, rdx        ; r11 := longueur
        ; --- premier deux-points : k = index du premier 0x3A ---
        xor ecx, ecx
.cherche_dp:
        cmp rcx, r11
        jge .verdict1       ; aucun ':' → Q2 verdict 1
        cmp byte ptr [r10 + rcx], 0x3A
        je .dp_trouve
        inc rcx
        jmp .cherche_dp
.dp_trouve:
        mov rdx, rcx        ; rdx := k
        ; --- nom : [0, k) — vide → verdict 2 ; blanc SP/HTAB → verdict 2 ---
        test rdx, rdx
        je .verdict2
        xor ecx, ecx
.test_nom:
        cmp rcx, rdx
        jge .nom_ok
        mov al, byte ptr [r10 + rcx]
        cmp al, 0x20
        je .verdict2        ; SP dans le nom
        cmp al, 0x09
        je .verdict2        ; HTAB dans le nom
        inc rcx
        jmp .test_nom
.nom_ok:
        ; --- valeur : [k+1, fin), rognée des OWS (SP/HTAB) extrêmes (Q1) ---
        lea r8, [rdx + 1]   ; début := k+1
        mov r9, r11         ; fin := longueur
.rogne_debut:
        cmp r8, r9
        jge .valeur_vide
        mov al, byte ptr [r10 + r8]
        cmp al, 0x20
        je .avance_debut
        cmp al, 0x09
        je .avance_debut
        jmp .rogne_fin
.avance_debut:
        inc r8
        jmp .rogne_debut
.valeur_vide:
        mov r9, r8          ; valeur vide : début == fin
        jmp .publie
.rogne_fin:
        cmp r8, r9
        jge .publie
        mov al, byte ptr [r10 + r9 - 1]
        cmp al, 0x20
        je .recule_fin
        cmp al, 0x09
        je .recule_fin
        jmp .publie
.recule_fin:
        dec r9
        jmp .rogne_fin
.publie:
        ; --- écriture de la zone (aucune écriture avant le verdict final : I2) ---
        ; la zone d'accueil : nous avons POUSSÉ r8 (le POINTEUR de zone) :
        ; [rsp] contient le pointeur — déréférençons-le via rax
        mov rax, qword ptr [rsp]    ; rax := pointeur de zone
        mov qword ptr [rax], r10        ; nom ptr
        mov qword ptr [rax + 8], rdx    ; nom len = k
        lea rcx, [r10 + r8]
        mov qword ptr [rax + 16], rcx   ; valeur ptr = ligne + début
        mov rcx, r9
        sub rcx, r8
        mov qword ptr [rax + 24], rcx   ; valeur len = fin - début
        pop rcx             ; rééquilibre (valeur jetée)
        xor eax, eax
        ret
.verdict1:
        pop rcx
        mov eax, 1
        ret
.verdict2:
        pop rcx
        mov eax, 2
        ret
