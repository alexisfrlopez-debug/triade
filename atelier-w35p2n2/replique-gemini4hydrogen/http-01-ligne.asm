; http-01-ligne · bloc itérateur de ligne CRLF · spec http-01:R1 · bloc carte e50001
; Profil : x86-64-win11-pe · ABI msx64 · slot RVA 0x4c00, taille 128 octets
; Dépendances : feuille pure ; aucun accès extérieur (propriétaire T5 du balayage)
; Notation explicite générée par outils/auteur.py depuis brouillons/http-01-ligne.asm
; (outil d'arithmétique d'adresses de l'auteur — keystone assemble, rien d'autre)
; Code : 57 o · padding : 71 o (NOP)
; Étiquettes résolues : .boucle=0x4c0d, .suivant=0x4c21, .trouve=0x4c26, .incomplet=0x4c33
cmp rdx, 2
jb 0x4c33
lea r10, [rdx - 1]
mov r9, r8
cmp r9, r10
jae 0x4c33
cmp byte ptr [rcx + r9], 0x0d
jne 0x4c21
cmp byte ptr [rcx + r9 + 1], 0x0a
je 0x4c26
inc r9
jmp 0x4c0d
mov rdx, r9
sub rdx, r8
lea r8, [r9 + 2]
xor eax, eax
ret
mov eax, 1
ret
