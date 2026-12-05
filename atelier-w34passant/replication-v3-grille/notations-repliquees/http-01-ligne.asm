; http-01-ligne · bloc itérateur de ligne CRLF · spec http-01:R1 · bloc carte e50001
; Profil : x86-64-win11-pe · ABI msx64 · slot RVA 0x4c00, taille 128 octets
; Dépendances : feuille pure ; aucun accès extérieur (propriétaire T5 du balayage)
; Notation explicite générée par outils/auteur.py depuis brouillons/http-01-ligne.asm
; (outil d'arithmétique d'adresses de l'auteur — keystone assemble, rien d'autre)
; Code : 62 o · padding : 66 o (NOP)
; Étiquettes résolues : .boucle=0x4c06, .suivant=0x4c33, .incomplet=0x4c38
mov r9, r8
mov r10, rdx
cmp r9, r10
jge 0x4c38
cmp byte ptr [rcx + r9], 0x0D
jne 0x4c33
lea rax, [r9 + 1]
cmp rax, r10
jge 0x4c38
cmp byte ptr [rcx + r9 + 1], 0x0A
jne 0x4c33
mov rax, r9
sub rax, r8
mov rdx, rax
lea r8, [r9 + 2]
xor eax, eax
ret
inc r9
jmp 0x4c06
mov eax, 1
ret
