; http-08-cible · bloc cible (forme) · spec http-08:R1 · bloc carte e50008
; Profil : x86-64-win11-pe · ABI msx64 · slot RVA 0x5380, taille 320 octets
; Dépendances : feuille pure ; fixture « / » .rdata (chemin par défaut)
; Notation explicite générée par outils/auteur.py depuis brouillons/http-08-cible.asm
; (outil d'arithmétique d'adresses de l'auteur — keystone assemble, rien d'autre)
; Code : 304 o · padding : 16 o (NOP)
; Étiquettes résolues : .pas_connect=0x53ac, .cherche_sep=0x53df, .sep_trouve=0x53f6, .autorite_calculee=0x53f9, .chemin_defaut=0x5425, .chemin_span=0x543a, .teste_origine=0x544e, .teste_schema=0x546f, .cherche_dp=0x5471, .dp_vu=0x5482, .fin_ok=0x5497, .verdict1=0x549b, .verdict2=0x54a2, .verdict3=0x54a9, .epilogue=0x54ae
; Déplacements RIP (cible = adresse + taille + disp) :
;   0x5425 + 0x7 - 0x2f5c = 0x24d0
push r9
mov r10, rcx
mov r11, rdx
cmp r8d, 8
jne 0x53ac
mov dword ptr [r9], 3
mov qword ptr [r9 + 8], r10
mov qword ptr [r9 + 16], r11
xor ecx, ecx
mov qword ptr [r9 + 24], rcx
mov qword ptr [r9 + 32], rcx
jmp 0x5497
cmp r11, 7
jb 0x544e
cmp dword ptr [r10], 0x70747468
jne 0x544e
cmp word ptr [r10 + 4], 0x2f3a
jne 0x544e
cmp byte ptr [r10 + 6], 0x2f
jne 0x544e
mov ecx, 7
mov rdx, r11
cmp rcx, r11
jge 0x53f9
movzx eax, byte ptr [r10 + rcx]
cmp al, 0x2F
je 0x53f6
cmp al, 0x3F
je 0x53f6
inc rcx
jmp 0x53df
mov rdx, rcx
lea rcx, [rdx - 7]
test rcx, rcx
je 0x54a2
mov dword ptr [r9], 1
lea rax, [r10 + 7]
mov qword ptr [r9 + 8], rax
mov qword ptr [r9 + 16], rcx
cmp rdx, r11
jge 0x5425
cmp byte ptr [r10 + rdx], 0x3F
jne 0x543a
lea rcx, [rip - 0x2f5c]
mov qword ptr [r9 + 24], rcx
mov qword ptr [r9 + 32], 1
jmp 0x5497
lea rcx, [r10 + rdx]
mov qword ptr [r9 + 24], rcx
mov rcx, r11
sub rcx, rdx
mov qword ptr [r9 + 32], rcx
jmp 0x5497
cmp byte ptr [r10], 0x2F
jne 0x546f
mov dword ptr [r9], 2
xor ecx, ecx
mov qword ptr [r9 + 8], rcx
mov qword ptr [r9 + 16], rcx
mov qword ptr [r9 + 24], r10
mov qword ptr [r9 + 32], r11
jmp 0x5497
xor ecx, ecx
cmp byte ptr [r10 + rcx], 0x3A
je 0x5482
inc rcx
cmp rcx, r11
jb 0x5471
jmp 0x549b
lea rdx, [rcx + 2]
cmp rdx, r11
jge 0x549b
cmp word ptr [r10 + rcx + 1], 0x2f2f
jne 0x549b
jmp 0x54a9
xor eax, eax
jmp 0x54ae
mov eax, 1
jmp 0x54ae
mov eax, 2
jmp 0x54ae
mov eax, 3
pop rcx
ret
