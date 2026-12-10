; =====================================================================
; MA NOTATION http-01 · itérateur de ligne CRLF · réplication W30
; Écrite de la couche I (http-01-ligne.md) SANS regarder la référence.
; Entrée : rcx = ptr tampon, rdx = longueur UTILE (fin absolue), r8 = curseur
; Sortie Q1 : rax=0, rdx=lg ligne sans CRLF, r8=curseur après CRLF
; Sortie Q2 : rax=1, rdx/r8 inchangés (jamais touchés)
; Feuille pure I1/I2/I4 : aucun appel, aucune écriture, non-volatils OK
; CORRECTION (2e séance, kit v1.0.1) — la faute nommée par le juge :
;   l'ancienne version lisait P2 comme « longueur restante » (fin = curseur +
;   rdx) : elle balayait au-delà de la fin utile et « trouvait » un CRLF
;   fantôme ; .incomplet tripotait rdx au lieu de le laisser inchangé (Q2).
;   Ici : fin = rdx (longueur UTILE absolue), .incomplet ne touche ni rdx
;   ni r8 (ils sortent inchangés par construction).
; =====================================================================
                        ; i = r9 = curseur ; fin = r10 = longueur utile (rdx)
        mov r9, r8      ; r9 := i (curseur)
        mov r10, rdx    ; r10 := fin = longueur utile (P2 : fin ABSOLUE)
.boucle:
        cmp r9, r10     ; i >= fin ?
        jge .incomplet
        cmp byte ptr [rcx + r9], 0x0D   ; tampon[i] == CR ?
        jne .suivant
        lea rax, [r9 + 1]   ; position du LF putatif
        cmp rax, r10        ; i+1 >= fin ? (LF hors remplissage)
        jge .incomplet
        cmp byte ptr [rcx + r9 + 1], 0x0A   ; tampon[i+1] == LF ?
        jne .suivant
        ; --- CRLF trouvé en i ---
        mov rax, r9
        sub rax, r8     ; rax := i - curseur = longueur de la ligne
        mov rdx, rax    ; rdx := longueur ligne sans CRLF (Q1)
        lea r8, [r9 + 2]    ; r8 := curseur après CRLF (Q1)
        xor eax, eax    ; rax := 0 (Q1)
        ret
.suivant:
        inc r9
        jmp .boucle
.incomplet:
        mov eax, 1      ; rax := 1 (Q2) — rdx et r8 INTACTS (jamais écrits)
        ret
