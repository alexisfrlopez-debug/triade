; =====================================================================
; MA NOTATION http-07 · autorité « hôte[:port] » · réplication W30 (2e séance)
; Entrée : rcx = span, rdx = longueur, r8d = port défaut (0 = EXIGÉ),
;          r9 = zone 24 o (hôte ptr@0, hôte len@8, port u32@16)
; Verdicts : 0 OK · 1 hôte absent · 2 port invalide/absent-exigé
;            3 crochet invalide
; I2 : DERNIER ':' (forme simple) ; I3 : chiffres validés un à un,
;      ≤ 5 chiffres, valeur ≤ 65535 AVANT publication ; I1/Q5 : la zone
;      n'est écrite qu'au verdict 0 ; I5 : non-volatils préservés.
; CORRECTIONS (2e séance) — les fautes de la première rédaction :
;   - la zone était servie à [rsp] APRÈS push rbx : cet offset contient
;     la SAUVEGARDE rbx, le vrai pointeur vit à [rsp+8] — le bloc
;     écrasait sa propre sauvegarde puis publiait n'importe quoi ;
;   - .aucun_dp (aucun ':') TOMBAIT dans .dp_trouve : le cas « sans
;     port » publiait puis re-validait un port fantôme ;
;   - le port publié était LE DÉFAUT même quand un port explicite était
;     validé (edx détruit entre-temps) ;
;   - « [] » (crochets vides) : cmp rbx,1 / jb n'est JAMAIS pris (rbx=1),
;     le cas tombait en verdict 3 au lieu du verdict 1 (Q2) — jbe now ;
;   - .port_valide rend la valeur dans edx puis les publications lisent
;     r9d : unifié (valeur dans ecx, défaut à [rsp+8]).
; =====================================================================
        push rbx            ; non-volatil (k/j)
        push r9             ; sauvegarde r9 — [rsp] = ptr zone, [rsp+8] = rbx.
                             ; FAUTE NOMMÉE (écriture à 0x4567890abcdef puis
                             ; 0x0) : le sub rsp,16 d'une 1re version plaçait
                             ; la copie du défaut à [rsp+0x10] — EN ÉCRASANT
                             ; la sauvegarde r9 ; et [rsp] pointait alors la
                             ; zone locale non initialisée (= 0). Correction :
                             ; PAS de sub — le défaut reste DANS r8d (registre
                             ; vivant, jamais écrasé : l'assistant .port_valide
                             ; ne touche pas r8), le ptr zone vit à [rsp].
        mov r10, rcx        ; r10 := ptr span
        mov r11, rdx        ; r11 := longueur
        ; --- span vide → hôte absent (Q2) ---
        test r11, r11
        je .verdict1
        ; --- forme crochets IPv6 ? ---
        cmp byte ptr [r10], 0x5B    ; '['
        jne .forme_simple
        ; ===== forme [hôte6]... =====
        mov ecx, 1
.cherche_ferme:
        cmp rcx, r11
        jge .verdict3       ; ']' introuvable (Q4)
        cmp byte ptr [r10 + rcx], 0x5D
        je .ferme_trouve
        inc rcx
        jmp .cherche_ferme
.ferme_trouve:
        mov rbx, rcx        ; rbx := j (index ']')
        ; hôte6 = span[1, j) ; vide → hôte absent (Q2 : "[]", "[]:80")
        cmp rbx, 1
        jbe .verdict1
        ; reste = span[j+1, fin)
        lea rcx, [rbx + 1]
        cmp rcx, r11
        jge .crochet_nu     ; rien après ']' : forme "[hôte6]"
        ; le reste doit commencer par ':' (Q4 sinon)
        cmp byte ptr [r10 + rcx], 0x3A
        jne .verdict3
        ; port = span[j+2, fin) : validation (I3) → ecx = valeur
        lea rcx, [rbx + 2]
        mov rdx, r11
        sub rdx, rcx        ; rdx := longueur chiffres
        call .port_valide   ; → rax=0 OK (ecx=valeur) / rax=1 ko
        test rax, rax
        jne .verdict2
        ; publication : hôte = span[1, j-1), port = ecx (VALEUR VALIDÉE)
        jmp .publie_crochet
.crochet_nu:
        ; "[hôte6]" sans port : défaut ; défaut 0 → exigé absent (Q3)
        cmp r8d, 0
        je .verdict2
        mov ecx, r8d   ; ecx := port par défaut
.publie_crochet:
        mov rax, qword ptr [rsp]          ; rax := ptr zone ([rsp] = r9 poussé)
        lea rdx, [r10 + 1]
        mov qword ptr [rax], rdx          ; hôte ptr
        lea rdx, [rbx - 1]
        mov qword ptr [rax + 8], rdx      ; hôte len = j-1
        mov dword ptr [rax + 16], ecx     ; port
        jmp .fin_ok
.forme_simple:
        ; ===== forme simple : DERNIER ':' (I2) =====
        mov rcx, r11
.dernier_dp:
        dec rcx
        js .aucun_dp           ; rcx < 0 : aucun ':' dans le span
        cmp byte ptr [r10 + rcx], 0x3A
        jne .dernier_dp
        ; --- k = index du dernier ':' ---
        mov rbx, rcx
        ; hôte = span[0, k) ; vide → hôte absent (Q2 : ":8080")
        test rbx, rbx
        je .verdict1
        ; port = span[k+1, fin) : validation (I3) → ecx = valeur
        lea rcx, [rbx + 1]
        mov rdx, r11
        sub rdx, rcx
        call .port_valide
        test rax, rax
        jne .verdict2
        ; publication : hôte = span[0, k), port = ecx (valeur validée)
        mov rax, qword ptr [rsp]
        mov qword ptr [rax], r10          ; hôte ptr
        mov qword ptr [rax + 8], rbx      ; hôte len = k
        mov dword ptr [rax + 16], ecx     ; port
        jmp .fin_ok
.aucun_dp:
        ; pas de ':' : hôte = span entier, port = défaut ; 0 → exigé (Q3)
        cmp r8d, 0
        je .verdict2
        mov ecx, r8d
        mov rax, qword ptr [rsp]
        mov qword ptr [rax], r10
        mov qword ptr [rax + 8], r11
        mov dword ptr [rax + 16], ecx
        jmp .fin_ok
; --- assistant local : valide les chiffres du port ---------------------
; entrée : rcx = index premier chiffre, rdx = nombre de chiffres
; sortie : rax = 0 OK (ecx = valeur u16) / rax = 1 invalide (Q3)
; I3 : chaque chiffre testé en entrée de boucle, ≤ 5 chiffres,
;      valeur ≤ 65535 testée AVANT le retour OK
.port_valide:
        test rdx, rdx
        je .pv_ko           ; vide ("hôte:") → Q3
        cmp rdx, 5
        ja .pv_ko           ; > 5 chiffres → Q3
        xor eax, eax        ; valeur := 0
.pv_boucle:
        test rdx, rdx
        je .pv_borne
        movzx esi, byte ptr [r10 + rcx]
        sub esi, 0x30
        jb .pv_ko           ; < '0'
        cmp esi, 9
        ja .pv_ko           ; > '9'
        imul eax, eax, 10
        add eax, esi
        inc rcx
        dec rdx
        jmp .pv_boucle
.pv_borne:
        cmp eax, 0xFFFF
        ja .pv_ko           ; > 65535 → Q3
        mov ecx, eax        ; ecx := valeur validée
        xor eax, eax        ; rax := 0 (OK)
        ret
.pv_ko:
        mov eax, 1
        ret
; --- sorties : ÉPILOGUE FACTORISÉ (un seul chemin de pile) --------------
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
        pop r9              ; jette le pointeur de zone (le sub rsp,16 a été
        pop rbx             ; retiré : plus aucun add — pile équilibrée)
        ret
