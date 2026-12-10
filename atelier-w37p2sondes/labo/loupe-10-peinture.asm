push rbx
push rdi
push rsi
push r12
push r13
push r14
push r15
push rbp
mov rbp, rsp
sub rsp, 0x198
mov r14, rcx
lea rbx, [rip + 0x94e0]
lea r12, [rip + 0xa999]
mov rcx, r14
lea rdx, [rbp - 0x170]
call qword ptr [rip - 0x19a7]
test rax, rax
jz 0x4ffe
mov r13, rax
lea rax, [rip + 0xb2a6]
test dword ptr [rax + 12], 1
jnz 0x4bac
mov rcx, 13
call qword ptr [rip - 0x1970]
test rax, rax
jz 0x500b
mov r15, rax
mov rcx, r13
mov rdx, r15
call qword ptr [rip - 0x1980]
mov rcx, r13
lea rdx, [rbp - 0x128]
call qword ptr [rip - 0x1988]
test eax, eax
jz 0x500b
lea rcx, [rip + 0xb259]
mov eax, dword ptr [rbp - 0x128]
mov dword ptr [rcx + 4], eax
mov eax, dword ptr [rbp - 0x114]
mov dword ptr [rcx], eax
or dword ptr [rcx + 12], 1
mov rcx, r14
lea rdx, [rbp - 0xE8]
call qword ptr [rip - 0x1a14]
mov ecx, dword ptr [rbp - 0xDC]
sub ecx, dword ptr [rbp - 0xE4]
sub ecx, 8
jbe 0x4be1
lea rdx, [rip + 0xb21c]
mov r9d, dword ptr [rdx + 4]
mov eax, ecx
xor edx, edx
div r9d
jmp 0x4be3
xor eax, eax
mov dword ptr [rbp - 0xCC], eax
lea rcx, [rip + 0xb200]
mov dword ptr [rcx + 8], eax
xor eax, eax
mov byte ptr [r12 + rax], 0
inc rax
cmp rax, 2320
jb 0x4bf5
lea rsi, [rip - 0x2c0c]
lea rdi, [r12]
mov ecx, 65
mov al, byte ptr [rsi]
mov byte ptr [rdi], al
inc rsi
inc rdi
dec ecx
jnz 0x4c15
mov byte ptr [r12 + 65], 0
cmp qword ptr [rbx + 528], -1
je 0x4c60
mov eax, dword ptr [rbx + 552]
test eax, eax
jz 0x4c60
add eax, 15
shr eax, 4
cmp eax, 24
jbe 0x4c4d
mov eax, 24
mov edx, dword ptr [rbp - 0xCC]
sub edx, 3
jle 0x4c60
cmp eax, edx
jbe 0x4c62
mov eax, edx
jmp 0x4c62
xor eax, eax
mov dword ptr [rbp - 0xD0], eax
xor r15d, r15d
cmp r15d, dword ptr [rbp - 0xD0]
jae 0x4cb6
mov r10, r15
shl r10, 4
lea rcx, [rbx + r10 + 568]
mov edx, dword ptr [rbx + 552]
sub edx, r10d
cmp edx, 16
jbe 0x4c96
mov edx, 16
mov r8d, r15d
imul r8d, r8d, 80
lea r8, [r12 + r8 + 80]
mov r9, qword ptr [rbx + 536]
add r9, r10
call 0x49c0
inc r15
jmp 0x4c6b
lea rdi, [r12 + 2000]
lea rax, [rip + 0x973b]
mov eax, dword ptr [rax]
cmp eax, 3
je 0x4d61
cmp eax, 1
je 0x4d73
cmp eax, 2
je 0x4d91
cmp qword ptr [rbx + 528], -1
je 0x4d53
lea rsi, [rip - 0x29e3]
call 0x5037
lea rsi, [rip - 0x29dd]
call 0x5037
mov rsi, rbx
call 0x5048
lea rsi, [rip - 0x29ed]
call 0x5037
mov rax, qword ptr [rbx + 520]
call 0x50c2
lea rsi, [rip - 0x2a01]
call 0x5037
mov rax, qword ptr [rbx + 544]
call 0x5066
cmp dword ptr [rbx + 556], 0
je 0x4dad
lea rsi, [rip - 0x2a12]
call 0x5037
jmp 0x4dad
lea rsi, [rip - 0x2a5a]
call 0x5037
jmp 0x4dad
lea rsi, [rip + 0x9698]
add rsi, 12
call 0x5037
jmp 0x4dad
lea rsi, [rip - 0x2a20]
call 0x5037
lea rsi, [rip + 0x967a]
add rsi, 12
call 0x5037
jmp 0x4dad
lea rsi, [rip - 0x2a2e]
call 0x5037
lea rsi, [rip + 0x965c]
add rsi, 12
call 0x5037
mov byte ptr [rdi], 0
lea rdi, [r12 + 2160]
cmp qword ptr [rbx + 528], -1
je 0x4e25
lea rsi, [rip - 0x2a84]
call 0x5037
lea rsi, [rip + 0x95eb]
mov ecx, 16
lea rdx, [rip - 0x2d71]
call 0x5097
lea rsi, [rip - 0x2aa3]
call 0x5037
lea rsi, [rip + 0x95c7]
add rsi, 16
mov ecx, 32
lea rdx, [rip - 0x2d99]
call 0x5097
cmp dword ptr [rbx + 556], 0
je 0x4e31
lea rsi, [rip - 0x2ac9]
call 0x5037
jmp 0x4e31
lea rsi, [rip - 0x2ad4]
call 0x5037
mov byte ptr [rdi], 0
lea rsi, [r12]
mov edx, 8
call 0x50f6
xor r15d, r15d
cmp r15d, dword ptr [rbp - 0xD0]
jae 0x4e8a
mov r8d, r15d
imul r8d, r8d, 80
lea rsi, [r12 + r8 + 80]
lea rcx, [rip + 0xaf8f]
mov edx, dword ptr [rcx + 4]
mov eax, r15d
inc eax
imul eax, edx
add eax, 8
mov r10d, eax
add r10d, edx
cmp r10d, dword ptr [rbp - 0xDC]
ja 0x4e85
mov edx, eax
call 0x50f6
inc r15
jmp 0x4e45
lea rcx, [rip + 0xaf5f]
mov edx, dword ptr [rcx + 4]
mov r10d, dword ptr [rbp - 0xDC]
lea r11d, [rdx + rdx]
cmp r10d, r11d
jbe 0x4ee1
mov r11d, r10d
sub r11d, edx
sub r11d, edx
lea rsi, [r12 + 2000]
mov edx, r11d
call 0x50f6
mov r11d, dword ptr [rbp - 0xDC]
lea rcx, [rip + 0xaf25]
mov edx, dword ptr [rcx + 4]
sub r11d, edx
lea rsi, [r12 + 2160]
mov edx, r11d
call 0x50f6
cmp qword ptr [rbx + 528], -1
je 0x4fea
mov rax, qword ptr [rbx + 544]
sub rax, qword ptr [rbx + 536]
mov ecx, dword ptr [rbx + 552]
cmp rax, rcx
jae 0x4fea
mov r11, rax
shr r11, 4
mov r10, rax
and r10, 15
cmp r11d, dword ptr [rbp - 0xD0]
jae 0x4fea
lea rcx, [rip + 0xaec2]
mov edx, dword ptr [rcx]
lea eax, [r10 + r10*2 + 10]
cmp r10d, 8
jb 0x4f3d
inc eax
imul eax, edx
add eax, 8
mov dword ptr [rbp - 0xD8], eax
mov edx, dword ptr [rcx + 4]
mov r8d, r11d
inc r8d
imul r8d, edx
add r8d, 8
mov dword ptr [rbp - 0xD4], r8d
mov rcx, r13
mov edx, 0x00ffffff
call qword ptr [rip - 0x1d5f]
mov rcx, r13
xor edx, edx
call qword ptr [rip - 0x1d62]
mov r8d, r11d
imul r8d, r8d, 80
lea rsi, [r12 + r8 + 80]
lea r9d, [r10 + r10*2 + 10]
cmp r10d, 8
jb 0x4f94
inc r9d
add rsi, r9
movzx eax, byte ptr [rsi]
mov word ptr [rbp - 0xC8], ax
movzx eax, byte ptr [rsi + 1]
mov word ptr [rbp - 0xC6], ax
mov rcx, r13
mov edx, dword ptr [rbp - 0xD8]
mov r8d, dword ptr [rbp - 0xD4]
lea r9, [rbp - 0xC8]
mov dword ptr [rsp + 0x20], 2
call qword ptr [rip - 0x1dc9]
mov rcx, r13
xor edx, edx
call qword ptr [rip - 0x1dcc]
mov rcx, r13
mov edx, 0x00ffffff
call qword ptr [rip - 0x1dd2]
mov rcx, r14
lea rdx, [rbp - 0x170]
call qword ptr [rip - 0x1e62]
xor eax, eax
jmp 0x5026
call qword ptr [rip - 0x1ebc]
mov eax, -6
jmp 0x5026
mov rcx, r14
lea rdx, [rbp - 0x170]
call qword ptr [rip - 0x1e83]
call qword ptr [rip - 0x1ed9]
mov eax, -6
lea rsp, [rbp]
pop rbp
pop r15
pop r14
pop r13
pop r12
pop rsi
pop rdi
pop rbx
ret
mov al, byte ptr [rsi]
test al, al
jz 0x5047
mov byte ptr [rdi], al
inc rsi
inc rdi
jmp 0x5037
ret
movzx eax, word ptr [rsi]
test eax, eax
jz 0x5065
cmp eax, 0xff
ja 0x5058
jmp 0x505a
mov al, 0x2e
mov byte ptr [rdi], al
add rsi, 2
inc rdi
jmp 0x5048
ret
lea r11, [rip - 0x301d]
mov r10, rax
mov r9d, 28
mov rax, r10
mov ecx, r9d
shr rax, cl
and eax, 0xf
movzx eax, byte ptr [r11 + rax]
mov byte ptr [rdi], al
inc rdi
sub r9d, 4
cmp r9d, 0
jge 0x5076
ret
movzx eax, byte ptr [rsi]
mov r8d, eax
shr r8d, 4
and eax, 0xf
movzx r8d, byte ptr [rdx + r8]
mov byte ptr [rdi], r8b
inc rdi
movzx r8d, byte ptr [rdx + rax]
mov byte ptr [rdi], r8b
inc rdi
inc rsi
dec ecx
jnz 0x5097
ret
lea r9, [rbp - 8]
xor r11d, r11d
mov r10d, 10
xor edx, edx
div r10
add dl, 0x30
dec r9
mov byte ptr [r9], dl
inc r11d
test rax, rax
jnz 0x50cf
mov al, byte ptr [r9]
mov byte ptr [rdi], al
inc r9
inc rdi
dec r11d
jnz 0x50e5
ret
nop dword ptr [rax]
mov dword ptr [rbp - 0xD4], edx
xor ecx, ecx
cmp byte ptr [rsi + rcx], 0
je 0x510c
inc ecx
jmp 0x5102
xor r8d, r8d
movzx eax, byte ptr [rsi + r8]
mov word ptr [rbp + r8*2 - 0xC8], ax
inc r8
cmp r8d, ecx
jb 0x510f
mov dword ptr [rbp - 0xD8], ecx
mov rcx, r13
mov edx, 8
mov r8d, dword ptr [rbp - 0xD4]
lea r9, [rbp - 0xC8]
mov eax, dword ptr [rbp - 0xD8]
mov dword ptr [rsp + 0x20], eax
call qword ptr [rip - 0x1f49]
nop dword ptr [rax]
ret
