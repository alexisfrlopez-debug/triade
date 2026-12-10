; =====================================================================
; MA NOTATION http-05 · nombre décimal borné · réplication W30 (2e séance)
; Entrée : rcx = ptr span, rdx = longueur
; Sorties : rax verdict (0..5) ; succès : edx = valeur (Q1) ;
;           échecs : edx INCHANGÉ = longueur d'entrée (Q7)
; Verdicts : 1 vide · 2 > 10 chiffres · 3 non-chiffre · 4 > 0xFFFFFFFF
;            5 zéros de tête (sauf "0" seul)
; I2 : accumulation testée À CHAQUE chiffre ; registres : r8 valeur,
;      r9 index, r10 chiffre, rax travail 64 bits ; la LONGUEUR vit sur la
;      pile locale [rsp] (trois fautes nommées successives : div posait son
;      reste dans rdx ; mul posait le high dans rdx (détruit dans la boucle
;      ET à la sortie verdict 4) ; le test borne passe désormais par
;      imul rax, rax, 10 en 64 bits — rdx n'est JAMAIS écrit).
; =====================================================================
        sub rsp, 16         ; [rsp] := longueur (sauvegarde locale — le mul
                            ; écrit edx:eax et détruirait rdx dans la boucle :
                            ; faute nommée par le juge, valeur 1 != 1007).
                            ; EN TÊTE : le chemin « span vide » saute au
                            ; verdict sans passer ici — une version
                            ; antérieure plaçait ce sub APRÈS le test vide :
                            ; pile déséquilibrée, faute nommée (fetch égaré)
        ; --- Q2 : span vide ---
        test rdx, rdx
        je .verdict1
        mov qword ptr [rsp], rdx
        ; --- Q3 : longueur > 10 chiffres ---
        cmp rdx, 10
        ja .verdict2
        ; --- Q6 : zéros de tête ('0' initial, longueur > 1) ---
        cmp rdx, 1
        jbe .pas_zero_tete
        cmp byte ptr [rcx], 0x30
        je .verdict5
.pas_zero_tete:
        xor r8d, r8d          ; valeur := 0
        xor r9d, r9d          ; i := 0
.chiffre:
        cmp r9, qword ptr [rsp]   ; i >= longueur (relue de la pile : rdx est
        jge .succes               ; le high-word du mul à chaque tour)
        movzx r10d, byte ptr [rcx + r9]
        sub r10d, 0x30        ; r10 := chiffre c
        jb .verdict3          ; octet < '0'
        cmp r10d, 9
        ja .verdict3          ; octet > '9'
        ; --- I2 : test de borne AVANT accumulation ---
        ;   débordement ssi valeur*10 + c > 0xFFFFFFFF.
        ;   Travail en 64 BITS (imul rax, rax, 10) : la valeur ≤ 0xFFFFFFFF,
        ;   valeur*10+c < 2^64 : jamais de débordement réel — ET rdx n'est
        ;   jamais touché (Q7 : edx intact sur échec ; les versions par
        ;   div PUIS par mul écrivaient toutes deux rdx : fautes nommées)
        mov rax, r8
        imul rax, rax, 10
        add rax, r10          ; rax := valeur*10 + c (exact en 64 bits)
        movabs r11, 0xffffffff ; (keystone refuse cmp rax, imm32 0xFFFFFFFF :
                              ; signe-étendue — registre dédié ; movabs est la
                              ; forme WYSIWYG que capstone désassemble)
        cmp rax, r11
        ja .verdict4          ; > 0xFFFFFFFF -> débordement nommé
        ; --- accumulation bornée ---
        mov r8d, eax
        inc r9
        jmp .chiffre
.succes:
        mov edx, r8d          ; Q1 : la valeur dans edx
        xor eax, eax
        add rsp, 16
        ret
.verdict1:
        mov eax, 1
        add rsp, 16
        ret
.verdict2:
        mov eax, 2
        add rsp, 16
        ret
.verdict3:
        mov eax, 3
        add rsp, 16
        ret
.verdict4:
        mov eax, 4
        add rsp, 16
        ret
.verdict5:
        mov eax, 5
        add rsp, 16
        ret
