nop
nop dword ptr [rax]
lea rbx, [rip + 0x9c74]
cmp qword ptr [rbx + 528], -1
je 0x43f2
mov rcx, qword ptr [rbx + 528]
call qword ptr [rip - 0x1263]
test eax, eax
jnz 0x43ad
call qword ptr [rip - 0x1265]
call 0x4040
lea rax, [rip + 0xa0e7]
mov dword ptr [rax + 4096], 0
lea rax, [rip + 0xa096]
mov dword ptr [rax + 32], 0
lea rax, [rip + 0xa028]
mov dword ptr [rax], 0
lea rcx, [rip + 0x9fdb]
xor edx, edx
mov r8d, 48
call 0x13c0
xor eax, eax
nop dword ptr [rax]
nop
ret
