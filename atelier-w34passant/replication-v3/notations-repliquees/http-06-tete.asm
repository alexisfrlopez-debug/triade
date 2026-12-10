; http-06-tete · bloc détection de fin de tête · spec http-06:R2 · bloc carte e50006
; Profil : x86-64-win11-pe · ABI msx64 · slot RVA 0x5140, taille 192 octets
; Dépendances : feuille pure ; propriétaire de MAX_TETE 8192 ; rejet LF isolé
; Notation explicite générée par outils/auteur.py depuis brouillons/http-06-tete.asm
; (outil d'arithmétique d'adresses de l'auteur — keystone assemble, rien d'autre)
; Code : 127 o · padding : 65 o (NOP)
; Étiquettes résolues : .balaye=0x5143, .suivant=0x5190, .fin_balaye=0x5195, .incomplet=0x51a4, .lf_isole=0x51b3, .verdict2=0x51b9
xor r8, r8
cmp r8, rdx
jge 0x5195
mov al, byte ptr [rcx + r8]
cmp al, 0x0A
jne 0x5190
test r8, r8
je 0x51b3
cmp byte ptr [rcx + r8 - 1], 0x0D
jne 0x51b3
lea r9, [r8 + 1]
cmp r9, rdx
jge 0x51a4
cmp byte ptr [rcx + r9], 0x0D
jne 0x5190
lea r9, [r8 + 2]
cmp r9, rdx
jge 0x51a4
cmp byte ptr [rcx + r9], 0x0A
jne 0x5190
lea r9, [r8 + 3]
cmp r9, 8192
jg 0x51b9
mov rdx, r9
xor eax, eax
ret
inc r8
jmp 0x5143
cmp rdx, 8192
jg 0x51b9
mov eax, 1
ret
cmp rdx, 8192
jg 0x51b9
mov eax, 1
ret
mov eax, 3
ret
mov eax, 2
ret
