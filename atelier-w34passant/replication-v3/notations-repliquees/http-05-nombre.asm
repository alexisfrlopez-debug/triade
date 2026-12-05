; http-05-nombre · bloc décimal borné · spec http-05:R1 · bloc carte e50005
; Profil : x86-64-win11-pe · ABI msx64 · slot RVA 0x5080, taille 192 octets
; Dépendances : feuille pure ; test de borne à chaque chiffre (I2)
; Notation explicite générée par outils/auteur.py depuis brouillons/http-05-nombre.asm
; (outil d'arithmétique d'adresses de l'auteur — keystone assemble, rien d'autre)
; Code : 152 o · padding : 40 o (NOP)
; Étiquettes résolues : .pas_zero_tete=0x509e, .chiffre=0x50a4, .succes=0x50dc, .verdict1=0x50e6, .verdict2=0x50f0, .verdict3=0x50fa, .verdict4=0x5104, .verdict5=0x510e
sub rsp, 16
test rdx, rdx
je 0x50e6
mov qword ptr [rsp], rdx
cmp rdx, 10
ja 0x50f0
cmp rdx, 1
jbe 0x509e
cmp byte ptr [rcx], 0x30
je 0x510e
xor r8d, r8d
xor r9d, r9d
cmp r9, qword ptr [rsp]
jge 0x50dc
movzx r10d, byte ptr [rcx + r9]
sub r10d, 0x30
jb 0x50fa
cmp r10d, 9
ja 0x50fa
mov rax, r8
imul rax, rax, 10
add rax, r10
movabs r11, 0xffffffff
cmp rax, r11
ja 0x5104
mov r8d, eax
inc r9
jmp 0x50a4
mov edx, r8d
xor eax, eax
add rsp, 16
ret
mov eax, 1
add rsp, 16
ret
mov eax, 2
add rsp, 16
ret
mov eax, 3
add rsp, 16
ret
mov eax, 4
add rsp, 16
ret
mov eax, 5
add rsp, 16
ret
