; http-02-requete · bloc ligne de requête · spec http-02:R1 · bloc carte e50002
; Profil : x86-64-win11-pe · ABI msx64 · slot RVA 0x4c80, taille 512 octets
; Dépendances : table des méthodes .rdata (8 entrées + terminateur) ; feuille
; Notation explicite générée par outils/auteur.py depuis brouillons/http-02-requete.asm
; (outil d'arithmétique d'adresses de l'auteur — keystone assemble, rien d'autre)
; Code : 380 o · padding : 132 o (NOP)
; Étiquettes résolues : .cherche_sp1=0x4c98, .sp1_trouve=0x4cad, .cherche_sp2=0x4cbd, .sp2_trouve=0x4cd2, .v11=0x4d40, .methode=0x4d46, .tab_suivante=0x4d60, .cmp_octet=0x4d76, .tab_avance=0x4d8d, .methode_trouvee=0x4d96, .verdict1=0x4dd1, .verdict2=0x4dd9, .verdict3=0x4de0, .verdict4=0x4de8, .fin=0x4def
; Déplacements RIP (cible = adresse + taille + disp) :
;   0x4d46 + 0x7 - 0x251d = 0x2830
;   0x4d56 + 0x7 - 0x294d = 0x2410
push rbx
push r12
push r13
push r14
push r15
push rbp
push rdi
push rsi
mov r12, rcx
mov r13, rdx
mov r14, r8
xor rcx, rcx
cmp rcx, r13
jge 0x4dd9
cmp byte ptr [r12 + rcx], 0x20
je 0x4cad
inc rcx
jmp 0x4c98
mov rbx, rcx
test rbx, rbx
je 0x4dd9
lea rcx, [rbx + 1]
cmp rcx, r13
jge 0x4dd9
cmp byte ptr [r12 + rcx], 0x20
je 0x4cd2
inc rcx
jmp 0x4cbd
mov rbp, rcx
mov rax, rbp
sub rax, rbx
dec rax
test rax, rax
je 0x4de8
cmp rax, 2048
ja 0x4de8
lea rcx, [rbp + 1]
cmp rcx, r13
jge 0x4dd9
mov rax, r13
sub rax, rcx
push rax
cmp rax, 8
jne 0x4de0
mov eax, dword ptr [r12 + rbp + 1]
cmp eax, 0x50545448
jne 0x4de0
mov eax, dword ptr [r12 + rbp + 5]
cmp eax, 0x312E312F
je 0x4d40
cmp eax, 0x302E312F
jne 0x4de0
mov r15d, 1
jmp 0x4d46
mov r15d, 2
lea rdi, [rip - 0x251d]
mov r9d, 0x2830
sub rdi, r9
lea rsi, [rip - 0x294d]
xor r10d, r10d
mov rax, qword ptr [rsi]
test eax, eax
je 0x4dd1
add rax, rdi
mov rcx, qword ptr [rsi + 8]
cmp rcx, rbx
jne 0x4d8d
xor rdx, rdx
cmp rdx, rbx
jge 0x4d96
mov r8b, byte ptr [r12 + rdx]
mov r11b, byte ptr [rax + rdx]
cmp r8b, r11b
jne 0x4d8d
inc rdx
jmp 0x4d76
add rsi, 16
inc r10
jmp 0x4d60
lea eax, [r10 + 1]
mov dword ptr [r14], eax
mov dword ptr [r14 + 4], r15d
mov qword ptr [r14 + 8], r12
mov qword ptr [r14 + 16], rbx
lea rax, [r12 + rbx + 1]
mov qword ptr [r14 + 24], rax
mov rax, rbp
sub rax, rbx
dec rax
mov qword ptr [r14 + 32], rax
lea rax, [r12 + rbp + 1]
mov qword ptr [r14 + 40], rax
pop rax
mov qword ptr [r14 + 48], rax
xor eax, eax
jmp 0x4def
pop rax
mov eax, 1
jmp 0x4def
mov eax, 2
jmp 0x4def
pop rax
mov eax, 3
jmp 0x4def
mov eax, 4
jmp 0x4def
pop rsi
pop rdi
pop rbp
pop r15
pop r14
pop r13
pop r12
pop rbx
ret
