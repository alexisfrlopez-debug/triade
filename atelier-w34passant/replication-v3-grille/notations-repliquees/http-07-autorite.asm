; http-07-autorite · bloc autorité hôte:port · spec http-07:R1 · bloc carte e50007
; Profil : x86-64-win11-pe · ABI msx64 · slot RVA 0x5200, taille 384 octets
; Dépendances : feuille pure ; assistant local .chiffres_port (pile équilibrée)
; Notation explicite générée par outils/auteur.py depuis brouillons/http-07-autorite.asm
; (outil d'arithmétique d'adresses de l'auteur — keystone assemble, rien d'autre)
; Code : 332 o · padding : 52 o (NOP)
; Étiquettes résolues : .cherche_ferme=0x5221, .ferme_trouve=0x5236, .crochet_nu=0x5271, .publie_crochet=0x527e, .forme_simple=0x5299, .dernier_dp=0x529c, .aucun_dp=0x52d8, .port_valide=0x52f1, .pv_boucle=0x52fe, .pv_borne=0x531f, .pv_ko=0x532b, .fin_ok=0x5331, .verdict1=0x5335, .verdict2=0x533c, .verdict3=0x5343, .epilogue=0x5348
push rbx
push r9
mov r10, rcx
mov r11, rdx
test r11, r11
je 0x5335
cmp byte ptr [r10], 0x5B
jne 0x5299
mov ecx, 1
cmp rcx, r11
jge 0x5343
cmp byte ptr [r10 + rcx], 0x5D
je 0x5236
inc rcx
jmp 0x5221
mov rbx, rcx
cmp rbx, 1
jbe 0x5335
lea rcx, [rbx + 1]
cmp rcx, r11
jge 0x5271
cmp byte ptr [r10 + rcx], 0x3A
jne 0x5343
lea rcx, [rbx + 2]
mov rdx, r11
sub rdx, rcx
call 0x52f1
test rax, rax
jne 0x533c
jmp 0x527e
cmp r8d, 0
je 0x533c
mov ecx, r8d
mov rax, qword ptr [rsp]
lea rdx, [r10 + 1]
mov qword ptr [rax], rdx
lea rdx, [rbx - 1]
mov qword ptr [rax + 8], rdx
mov dword ptr [rax + 16], ecx
jmp 0x5331
mov rcx, r11
dec rcx
js 0x52d8
cmp byte ptr [r10 + rcx], 0x3A
jne 0x529c
mov rbx, rcx
test rbx, rbx
je 0x5335
lea rcx, [rbx + 1]
mov rdx, r11
sub rdx, rcx
call 0x52f1
test rax, rax
jne 0x533c
mov rax, qword ptr [rsp]
mov qword ptr [rax], r10
mov qword ptr [rax + 8], rbx
mov dword ptr [rax + 16], ecx
jmp 0x5331
cmp r8d, 0
je 0x533c
mov ecx, r8d
mov rax, qword ptr [rsp]
mov qword ptr [rax], r10
mov qword ptr [rax + 8], r11
mov dword ptr [rax + 16], ecx
jmp 0x5331
test rdx, rdx
je 0x532b
cmp rdx, 5
ja 0x532b
xor eax, eax
test rdx, rdx
je 0x531f
movzx esi, byte ptr [r10 + rcx]
sub esi, 0x30
jb 0x532b
cmp esi, 9
ja 0x532b
imul eax, eax, 10
add eax, esi
inc rcx
dec rdx
jmp 0x52fe
cmp eax, 0xFFFF
ja 0x532b
mov ecx, eax
xor eax, eax
ret
mov eax, 1
ret
xor eax, eax
jmp 0x5348
mov eax, 1
jmp 0x5348
mov eax, 2
jmp 0x5348
mov eax, 3
pop r9
pop rbx
ret
