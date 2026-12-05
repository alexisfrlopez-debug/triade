; http-04-chercher · bloc recherche d'en-tête · spec http-04:R1 · bloc carte e50004
; Profil : x86-64-win11-pe · ABI msx64 · slot RVA 0x4f40, taille 320 octets
; Dépendances : blocs http-01 @0x4C00, http-03 @0x4D80 ; comparaison insensible à la casse (unique du domaine)
; Notation explicite générée par outils/auteur.py depuis brouillons/http-04-chercher.asm
; (outil d'arithmétique d'adresses de l'auteur — keystone assemble, rien d'autre)
; Code : 271 o · padding : 49 o (NOP)
; Étiquettes résolues : .boucle_ligne=0x4f67, .cmp_nom=0x4fc8, .or_r8=0x4fe3, .cmp_bl=0x4fe9, .or_r9=0x4ff7, .cmp_suite=0x4ffd, .verdict0=0x500b, .verdict1=0x5032, .verdict2=0x5039, .fin=0x503e
push rbx
push r12
push r13
push r14
push r15
push rbp
push rdi
push rsi
sub rsp, 0x48
mov r12, rcx
mov r13, rdx
mov r14, r8
mov r15, r9
mov rbp, qword ptr [rsp + 0xB0]
xor rbx, rbx
mov rcx, r12
mov rdx, r13
mov r8, rbx
call 0x4c00
test rax, rax
jne 0x5039
test rdx, rdx
je 0x5032
mov rbx, r8
cmp rbx, r13
ja 0x5039
mov rcx, rbx
sub rcx, rdx
sub rcx, 2
add rcx, r12
mov r9, rdx
mov r8, rsp
mov rdx, r9
call 0x4e80
test rax, rax
jne 0x5039
mov rdi, qword ptr [rsp]
mov rsi, qword ptr [rsp + 8]
cmp rsi, r15
jne 0x4f67
xor rcx, rcx
cmp rcx, r15
jge 0x500b
mov r8b, byte ptr [rdi + rcx]
mov r9b, byte ptr [r14 + rcx]
cmp r8b, 0x41
jb 0x4fe9
cmp r8b, 0x5A
jbe 0x4fe3
jmp 0x4fe9
or r8b, 0x20
jmp 0x4fe9
cmp r9b, 0x41
jb 0x4ffd
cmp r9b, 0x5A
jbe 0x4ff7
jmp 0x4ffd
or r9b, 0x20
jmp 0x4ffd
cmp r8b, r9b
jne 0x4f67
inc rcx
jmp 0x4fc8
mov rax, qword ptr [rsp]
mov qword ptr [rbp], rax
mov rax, qword ptr [rsp + 8]
mov qword ptr [rbp + 8], rax
mov rax, qword ptr [rsp + 16]
mov qword ptr [rbp + 16], rax
mov rax, qword ptr [rsp + 24]
mov qword ptr [rbp + 24], rax
xor eax, eax
jmp 0x503e
mov eax, 1
jmp 0x503e
mov eax, 2
add rsp, 0x48
pop rsi
pop rdi
pop rbp
pop r15
pop r14
pop r13
pop r12
pop rbx
ret
