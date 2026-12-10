; =====================================================================
; MA NOTATION http-08 · cible · réplication W30 (2e séance)
; Entrée : rcx = span cible, rdx = longueur (>0 GARANTI par http-02:Q5 —
;          aucun test de longueur nulle, P2), r8d = enum méthode,
;          r9 = zone 40 o (forme u32@0, autorité ptr@8, autorité len@16,
;                          chemin ptr@24, chemin len@32)
; Formes : ABSOLUE=1 · ORIGINE=2 · AUTORITÉ=3 (CONNECT=8 seul admis)
; Verdicts : 0 OK · 1 forme refusée · 2 autorité vide (absolue) · 3 schéma
; Fixture : chaîne "/" .rdata via [rip + SLASH] (chemin par défaut, I2)
; Compacte (D8) : r10 ptr, r11 len, zone = r9 (jamais écrasé), k = rdx,
; i = rcx, épilogue factorisé, boucle do-while (P2 garantit len > 0 :
; le garde d'entrée est inutile), zéros via xor ecx,ecx (6 o vs imm 8 o).
; CORRECTIONS (2e séance) : « :// » = ':' à l'offset 4 puis « // » à 5..6 —
;   une 1re version lisait word [r10+4]==0x2f2f (faux : ':' y vit), une
;   2e lisait un dword (4 octets : l'autorité lue en trop) : fautes nommées.
; =====================================================================
        push r9             ; sauvegarde r9 (non-volatil)
        mov r10, rcx        ; r10 := ptr cible
        mov r11, rdx        ; r11 := longueur (rdx devient libre : k)
        ; --- CONNECT (8) : forme AUTORITÉ (Q1) ---
        cmp r8d, 8
        jne .pas_connect
        ; publication CONNECT : forme 3, autorité = cible, chemin vide
        mov dword ptr [r9], 3
        mov qword ptr [r9 + 8], r10
        mov qword ptr [r9 + 16], r11
        xor ecx, ecx
        mov qword ptr [r9 + 24], rcx
        mov qword ptr [r9 + 32], rcx
        jmp .fin_ok
.pas_connect:
        ; --- schéma « http:// » exact minuscule ? (Q1 ABSOLUE) ---
        cmp r11, 7
        jb .teste_origine
        cmp dword ptr [r10], 0x70747468    ; "http"
        jne .teste_origine
        cmp word ptr [r10 + 4], 0x2f3a     ; "://" = ':' (offset 4) puis
        jne .teste_origine                 ; « // » (offsets 5..6)
        cmp byte ptr [r10 + 6], 0x2f
        jne .teste_origine
        ; ===== forme ABSOLUE : chercher premier '/' ou '?' (I3) =====
        mov ecx, 7                  ; i
        mov rdx, r11                ; k := fin (pas de séparateur)
.cherche_sep:
        cmp rcx, r11
        jge .autorite_calculee
        movzx eax, byte ptr [r10 + rcx]
        cmp al, 0x2F
        je .sep_trouve
        cmp al, 0x3F
        je .sep_trouve
        inc rcx
        jmp .cherche_sep
.sep_trouve:
        mov rdx, rcx                ; k := position séparateur
.autorite_calculee:
        ; autorité = span[7, k) ; vide → verdict 2 (Q3) ; lea k-7 calculé
        ; UNE fois, la valeur sert au test puis à la publication (compaction)
        lea rcx, [rdx - 7]
        test rcx, rcx
        je .verdict2
        ; publication ABSOLUE : forme 1, autorité, puis chemin selon k
        mov dword ptr [r9], 1
        lea rax, [r10 + 7]
        mov qword ptr [r9 + 8], rax           ; autorité ptr
        mov qword ptr [r9 + 16], rcx          ; autorité len = k - 7
        ; chemin : k == fin OU span[k] == '?' → "/" fixture (Q1/I3)
        cmp rdx, r11
        jge .chemin_defaut
        cmp byte ptr [r10 + rdx], 0x3F
        jne .chemin_span
.chemin_defaut:
        lea rcx, [rip + SLASH]     ; fixture "/" .rdata (layout.py, I2)
        mov qword ptr [r9 + 24], rcx
        mov qword ptr [r9 + 32], 1
        jmp .fin_ok
.chemin_span:
        lea rcx, [r10 + rdx]
        mov qword ptr [r9 + 24], rcx         ; chemin ptr
        mov rcx, r11
        sub rcx, rdx
        mov qword ptr [r9 + 32], rcx         ; chemin len
        jmp .fin_ok
.teste_origine:
        ; --- forme ORIGINE : premier octet '/' (Q1) ---
        cmp byte ptr [r10], 0x2F
        jne .teste_schema
        mov dword ptr [r9], 2
        xor ecx, ecx
        mov qword ptr [r9 + 8], rcx          ; autorité vide (ptr 0, len 0)
        mov qword ptr [r9 + 16], rcx
        mov qword ptr [r9 + 24], r10
        mov qword ptr [r9 + 32], r11
        jmp .fin_ok
.teste_schema:
        ; --- schéma non supporté (Q4) : "qqch://" ≠ http ---
        xor ecx, ecx
.cherche_dp:                     ; (do-while : rcx < r11 au premier tour —
        cmp byte ptr [r10 + rcx], 0x3A   ; P2 garantit len > 0)
        je .dp_vu
        inc rcx
        cmp rcx, r11
        jb .cherche_dp
        jmp .verdict1
.dp_vu:
        lea rdx, [rcx + 2]
        cmp rdx, r11
        jge .verdict1
        cmp word ptr [r10 + rcx + 1], 0x2f2f  ; "//"
        jne .verdict1
        jmp .verdict3
; --- sorties : ÉPILOGUE FACTORISÉ (al = verdict, un seul chemin de pile) ---
.fin_ok:
        xor eax, eax
        jmp .epilogue
.verdict1:
        mov eax, 1
        jmp .epilogue
.verdict2:
        mov eax, 2
        jmp .epilogue
.verdict3:
        mov eax, 3
.epilogue:
        pop rcx
        ret
