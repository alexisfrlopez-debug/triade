; =====================================================================
; MA NOTATION http-02 · ligne de requête · réplication W30 (2e séance)
; Écrite de la couche I (http-02-requete.md) SANS regarder la référence.
; Entrée : rcx = ptr ligne, rdx = longueur, r8 = zone 56 o
; Zone : m_enum u32@0, v_enum u32@4, m_ptr@8, m_len@16, c_ptr@24,
;        c_len@32, v_ptr@40, v_len@48
; Verdicts : 0 OK · 1 méthode inconnue · 2 structure · 3 version · 4 cible
; CORRECTIONS (2e séance) : constantes "HTTP"=0x50545448, "/1.1"=0x312E312F,
;   "/1.0"=0x302E312F (l'ancienne version avait des magies fausses et
;   acceptait "HTTP/2.0" comme 1.0) ; la table est atteinte par
;   [rip + TAB_METHODES] (l'ancien delta positif pointait hors table —
;   la table est AVANT le code) ; l'octet de comparaison ne passe plus
;   par al (qui corrompait le ptr de table).
; CORRECTION (crash nommé par le juge, lecture non mappée 0x24a4) : les
;   ENTRÉES de la table des méthodes sont des OFFSETS 32 bits nus (RVA
;   chaîne) — il faut leur AJOUTER la base d'image. La base se calcule par
;   l'ANCRE .rdata (R_ANCRE 0x2830, position-indépendance D33) :
;   lea rax, [rip + ANCRE] ; sub rax, 0x2830 -> IMAGE exacte, ASLR-safe.
;   L'ancienne version lisait l'offset nu comme adresse absolue.
; =====================================================================
        push rbx
        push r12
        push r13
        push r14
        push r15
        push rbp
        push rdi
        push rsi
        mov r12, rcx        ; r12 := ptr ligne
        mov r13, rdx        ; r13 := longueur
        mov r14, r8         ; r14 := zone
        ; --- i1 = premier 0x20 ---
        xor rcx, rcx
.cherche_sp1:
        cmp rcx, r13
        jge .verdict2
        cmp byte ptr [r12 + rcx], 0x20
        je .sp1_trouve
        inc rcx
        jmp .cherche_sp1
.sp1_trouve:
        mov rbx, rcx        ; rbx := i1
        test rbx, rbx
        je .verdict2        ; méthode vide
        ; --- i2 = 0x20 suivant ---
        lea rcx, [rbx + 1]
.cherche_sp2:
        cmp rcx, r13
        jge .verdict2
        cmp byte ptr [r12 + rcx], 0x20
        je .sp2_trouve
        inc rcx
        jmp .cherche_sp2
.sp2_trouve:
        mov rbp, rcx        ; rbp := i2
        ; --- cible : i2-i1-1 dans [1,2048] ---
        mov rax, rbp
        sub rax, rbx
        dec rax             ; rax := c_len
        test rax, rax
        je .verdict4
        cmp rax, 2048
        ja .verdict4
        ; --- version : [i2+1, fin) non vide, HTTP/1.0 ou HTTP/1.1 ---
        lea rcx, [rbp + 1]
        cmp rcx, r13
        jge .verdict2       ; rien après le 2e espace
        mov rax, r13
        sub rax, rcx        ; rax := v_len
        push rax            ; v_len SAUVÉ SUR LA PILE (aucun registre libre :
                            ; r9 portait 0x2830-ancre et écrasait v_len dans
                            ; une version antérieure — faute nommée ; la zone
                            ; n'est écrite qu'au verdict 0, une publication
                            ; anticipée fut aussi nommée : zone intacte sur
                            ; tout verdict non nul)
        cmp rax, 8
        jne .verdict3       ; != 8 octets -> pas HTTP/1.x exact
        mov eax, dword ptr [r12 + rbp + 1]
        cmp eax, 0x50545448             ; "HTTP" (little-endian)
        jne .verdict3
        mov eax, dword ptr [r12 + rbp + 5]
        cmp eax, 0x312E312F             ; "/1.1"
        je .v11
        cmp eax, 0x302E312F             ; "/1.0"
        jne .verdict3
        mov r15d, 1         ; v_enum = 1 (HTTP/1.0)
        jmp .methode
.v11:
        mov r15d, 2         ; v_enum = 2 (HTTP/1.1)
.methode:
        ; --- méthode : table .rdata, comparaison SENSIBLE (I3) ---
        ; IMAGE d'abord : l'ancre .rdata (position-indépendance D33) —
        ; les entrées de table sont des OFFSETS 32 bits nus.
        ; La base vit dans RDI (l'octet de comparaison r11b d'une première
        ; version écrasait r11 : faute nommée par la trace au juge).
        lea rdi, [rip + ANCRE]
        mov r9d, 0x2830
        sub rdi, r9          ; rdi := IMAGE (base d'image exacte)
        lea rsi, [rip + TAB_METHODES]
        xor r10d, r10d      ; index courant (enum = index + 1)
.tab_suivante:
        mov rax, qword ptr [rsi]        ; OFFSET 32 bits nu de la méthode
        test eax, eax
        je .verdict1                    ; terminateur -> inconnue
        add rax, rdi                    ; ptr VA = offset + IMAGE
        mov rcx, qword ptr [rsi + 8]    ; len méthode
        cmp rcx, rbx                    ; == m_len ?
        jne .tab_avance
        xor rdx, rdx
.cmp_octet:
        cmp rdx, rbx
        jge .methode_trouvee
        mov r8b, byte ptr [r12 + rdx]
        mov r11b, byte ptr [rax + rdx]
        cmp r8b, r11b
        jne .tab_avance
        inc rdx
        jmp .cmp_octet
.tab_avance:
        add rsi, 16
        inc r10
        jmp .tab_suivante
.methode_trouvee:
        ; --- publication (verdict 0 only : zone intacte sinon) ---
        lea eax, [r10 + 1]              ; m_enum = index + 1
        mov dword ptr [r14], eax
        mov dword ptr [r14 + 4], r15d   ; v_enum
        mov qword ptr [r14 + 8], r12    ; m_ptr
        mov qword ptr [r14 + 16], rbx   ; m_len
        lea rax, [r12 + rbx + 1]
        mov qword ptr [r14 + 24], rax   ; c_ptr
        mov rax, rbp
        sub rax, rbx
        dec rax
        mov qword ptr [r14 + 32], rax   ; c_len
        lea rax, [r12 + rbp + 1]
        mov qword ptr [r14 + 40], rax   ; v_ptr
        pop rax
        mov qword ptr [r14 + 48], rax   ; v_len (repris de la pile locale)
        xor eax, eax        ; verdict 0
        jmp .fin
.verdict1:
        pop rax             ; rééquilibre le push v_len
        mov eax, 1
        jmp .fin
.verdict2:
        mov eax, 2
        jmp .fin            ; (aucun push v_len sur ce chemin : le push suit
                            ; le test « rien après le 2e espace »)
.verdict3:
        pop rax             ; rééquilibre le push v_len
        mov eax, 3
        jmp .fin
.verdict4:
        mov eax, 4
        jmp .fin            ; (verdict4 atteint AVANT le push v_len)
.fin:
        pop rsi
        pop rdi
        pop rbp
        pop r15
        pop r14
        pop r13
        pop r12
        pop rbx
        ret
