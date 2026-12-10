; http-03-entete · bloc ligne d'en-tête · spec http-03:R1 · bloc carte e50003
; Profil : x86-64-win11-pe · ABI msx64 · slot RVA 0x4e80, taille 192 octets
; Dépendances : feuille pure ; rognage OWS par bornes uniquement
; Notation explicite générée par outils/auteur.py depuis brouillons/http-03-entete.asm
; (outil d'arithmétique d'adresses de l'auteur — keystone assemble, rien d'autre)
; Code : 175 o · padding : 17 o (NOP)
; Étiquettes résolues : .cherche_dp=0x4e8a, .dp_trouve=0x4e9f, .test_nom=0x4ead, .nom_ok=0x4ec3, .rogne_debut=0x4eca, .avance_debut=0x4edd, .valeur_vide=0x4ee2, .rogne_fin=0x4ee7, .recule_fin=0x4efb, .publie=0x4f00, .verdict1=0x4f21, .verdict2=0x4f28
push r8
mov r10, rcx
mov r11, rdx
xor ecx, ecx
cmp rcx, r11
jge 0x4f21
cmp byte ptr [r10 + rcx], 0x3A
je 0x4e9f
inc rcx
jmp 0x4e8a
mov rdx, rcx
test rdx, rdx
je 0x4f28
xor ecx, ecx
cmp rcx, rdx
jge 0x4ec3
mov al, byte ptr [r10 + rcx]
cmp al, 0x20
je 0x4f28
cmp al, 0x09
je 0x4f28
inc rcx
jmp 0x4ead
lea r8, [rdx + 1]
mov r9, r11
cmp r8, r9
jge 0x4ee2
mov al, byte ptr [r10 + r8]
cmp al, 0x20
je 0x4edd
cmp al, 0x09
je 0x4edd
jmp 0x4ee7
inc r8
jmp 0x4eca
mov r9, r8
jmp 0x4f00
cmp r8, r9
jge 0x4f00
mov al, byte ptr [r10 + r9 - 1]
cmp al, 0x20
je 0x4efb
cmp al, 0x09
je 0x4efb
jmp 0x4f00
dec r9
jmp 0x4ee7
mov rax, qword ptr [rsp]
mov qword ptr [rax], r10
mov qword ptr [rax + 8], rdx
lea rcx, [r10 + r8]
mov qword ptr [rax + 16], rcx
mov rcx, r9
sub rcx, r8
mov qword ptr [rax + 24], rcx
pop rcx
xor eax, eax
ret
pop rcx
mov eax, 1
ret
pop rcx
mov eax, 2
ret
