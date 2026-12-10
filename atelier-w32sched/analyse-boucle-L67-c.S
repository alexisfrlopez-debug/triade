	.file	"couloir_vaes512.c"
	.text
	.p2align 4
	.type	hex_vers, @function
hex_vers:
.LFB6942:
	.cfi_startproc
	movq	%rdx, %r9
	xorl	%edx, %edx
	jmp	.L8
	.p2align 4,,10
	.p2align 3
.L12:
	subl	$87, %eax
	movsbl	%r8b, %ecx
	cmpb	$96, %r8b
	jle	.L5
.L13:
	subl	$87, %ecx
.L6:
	sall	$4, %eax
	addl	%ecx, %eax
	movb	%al, (%rsi,%rdx)
	addq	$1, %rdx
	cmpq	%rdx, %r9
	je	.L11
.L8:
	movsbl	(%rdi,%rdx,2), %eax
	movzbl	1(%rdi,%rdx,2), %r8d
	movl	%eax, %ecx
	cmpb	$96, %al
	jg	.L12
	leal	-55(%rax), %r10d
	subl	$48, %eax
	cmpb	$65, %cl
	movsbl	%r8b, %ecx
	cmovge	%r10d, %eax
	cmpb	$96, %r8b
	jg	.L13
.L5:
	leal	-55(%rcx), %r10d
	subl	$48, %ecx
	cmpb	$65, %r8b
	cmovge	%r10d, %ecx
	jmp	.L6
	.p2align 4,,10
	.p2align 3
.L11:
	ret
	.cfi_endproc
.LFE6942:
	.size	hex_vers, .-hex_vers
	.p2align 4
	.type	kat_evp.constprop.0, @function
kat_evp.constprop.0:
.LFB6946:
	.cfi_startproc
	pushq	%r15
	.cfi_def_cfa_offset 16
	.cfi_offset 15, -16
	movq	%rdx, %r15
	pushq	%r14
	.cfi_def_cfa_offset 24
	.cfi_offset 14, -24
	movq	%rsi, %r14
	pushq	%r13
	.cfi_def_cfa_offset 32
	.cfi_offset 13, -32
	movq	%rdi, %r13
	pushq	%r12
	.cfi_def_cfa_offset 40
	.cfi_offset 12, -40
	movq	%r8, %r12
	pushq	%rbp
	.cfi_def_cfa_offset 48
	.cfi_offset 6, -48
	movq	%r9, %rbp
	pushq	%rbx
	.cfi_def_cfa_offset 56
	.cfi_offset 3, -56
	subq	$40, %rsp
	.cfi_def_cfa_offset 96
	movq	%rcx, 8(%rsp)
	call	EVP_CIPHER_CTX_new@PLT
	movl	$0, 28(%rsp)
	movq	%rax, %rbx
	call	EVP_aes_256_gcm@PLT
	xorl	%r8d, %r8d
	xorl	%ecx, %ecx
	xorl	%edx, %edx
	movq	%rax, %rsi
	movq	%rbx, %rdi
	call	EVP_EncryptInit_ex@PLT
	testl	%eax, %eax
	je	.L17
	xorl	%ecx, %ecx
	movl	$12, %edx
	movl	$9, %esi
	movq	%rbx, %rdi
	call	EVP_CIPHER_CTX_ctrl@PLT
	xorl	%edx, %edx
	xorl	%esi, %esi
	movq	%r14, %r8
	movq	%r13, %rcx
	movq	%rbx, %rdi
	call	EVP_EncryptInit_ex@PLT
	testl	%eax, %eax
	je	.L17
	leaq	28(%rsp), %r13
	testq	%r12, %r12
	jne	.L18
.L20:
	movl	$4096, %r8d
	movq	%r15, %rcx
	movq	%r13, %rdx
	movq	%rbp, %rsi
	movq	%rbx, %rdi
	call	EVP_EncryptUpdate@PLT
	testl	%eax, %eax
	je	.L17
	movslq	28(%rsp), %rax
	movq	%r13, %rdx
	movq	%rbx, %rdi
	leaq	0(%rbp,%rax), %rsi
	call	EVP_EncryptFinal_ex@PLT
	testl	%eax, %eax
	je	.L17
	movq	96(%rsp), %rcx
	movl	$16, %edx
	movl	$16, %esi
	movq	%rbx, %rdi
	call	EVP_CIPHER_CTX_ctrl@PLT
	testl	%eax, %eax
	je	.L17
	movq	%rbx, %rdi
	call	EVP_CIPHER_CTX_free@PLT
	xorl	%eax, %eax
.L14:
	addq	$40, %rsp
	.cfi_remember_state
	.cfi_def_cfa_offset 56
	popq	%rbx
	.cfi_def_cfa_offset 48
	popq	%rbp
	.cfi_def_cfa_offset 40
	popq	%r12
	.cfi_def_cfa_offset 32
	popq	%r13
	.cfi_def_cfa_offset 24
	popq	%r14
	.cfi_def_cfa_offset 16
	popq	%r15
	.cfi_def_cfa_offset 8
	ret
	.p2align 4,,10
	.p2align 3
.L18:
	.cfi_restore_state
	movq	8(%rsp), %rcx
	xorl	%esi, %esi
	movl	%r12d, %r8d
	movq	%r13, %rdx
	movq	%rbx, %rdi
	call	EVP_EncryptUpdate@PLT
	testl	%eax, %eax
	jne	.L20
	.p2align 4
	.p2align 3
.L17:
	movl	$-1, %eax
	jmp	.L14
	.cfi_endproc
.LFE6946:
	.size	kat_evp.constprop.0, .-kat_evp.constprop.0
	.p2align 4
	.type	gfmul, @function
gfmul:
.LFB6932:
	.cfi_startproc
	vpunpckhqdq	%xmm0, %xmm0, %xmm5
	vpunpckhqdq	%xmm1, %xmm1, %xmm4
	vpunpcklqdq	%xmm1, %xmm1, %xmm3
	vpunpcklqdq	%xmm0, %xmm0, %xmm2
	vpclmulqdq	$0, %xmm1, %xmm0, %xmm7
	vpclmulqdq	$17, %xmm1, %xmm0, %xmm1
	vpxorq	%xmm5, %xmm2, %xmm2
	vpxorq	%xmm4, %xmm3, %xmm0
	vpclmulqdq	$0, %xmm0, %xmm2, %xmm2
	vpternlogq	$150, %xmm7, %xmm1, %xmm2
	vpslldq	$8, %xmm2, %xmm0
	vpsrldq	$8, %xmm2, %xmm2
	vpxorq	%xmm2, %xmm1, %xmm1
	vpextrq	$1, %xmm1, %rcx
	vmovq	%xmm1, %rax
	movq	%rcx, %rdx
	movq	%rcx, %rsi
	shrq	$63, %rdx
	shrq	$62, %rsi
	xorq	%rsi, %rdx
	xorq	%rdx, %rax
	movq	%rcx, %rdx
	shrq	$57, %rdx
	xorq	%rdx, %rax
	vmovq	%rax, %xmm6
	vpinsrq	$1, %rcx, %xmm6, %xmm1
	vpsrlq	$62, %xmm1, %xmm6
	vpsrlq	$63, %xmm1, %xmm4
	vpsrlq	$57, %xmm1, %xmm5
	vpslldq	$8, %xmm6, %xmm6
	vpsllq	$2, %xmm1, %xmm2
	vpslldq	$8, %xmm4, %xmm4
	vpsllq	$1, %xmm1, %xmm3
	vpslldq	$8, %xmm5, %xmm5
	vporq	%xmm6, %xmm2, %xmm2
	vpsllq	$7, %xmm1, %xmm8
	vporq	%xmm4, %xmm3, %xmm3
	vpternlogq	$30, %xmm8, %xmm5, %xmm2
	vpternlogq	$150, %xmm7, %xmm3, %xmm0
	vpternlogq	$150, %xmm2, %xmm1, %xmm0
	ret
	.cfi_endproc
.LFE6932:
	.size	gfmul, .-gfmul
	.p2align 4
	.type	couloir_init, @function
couloir_init:
.LFB6936:
	.cfi_startproc
	leaq	8(%rsp), %r10
	.cfi_def_cfa 10, 0
	andq	$-64, %rsp
	movq	%rdx, %r11
	movl	$8, %edx
	pushq	-8(%r10)
	leaq	SBOX(%rip), %r8
	pushq	%rbp
	movq	%rsp, %rbp
	.cfi_escape 0x10,0x6,0x2,0x76,0
	pushq	%r12
	.cfi_escape 0x10,0xc,0x2,0x76,0x78
	leaq	RCON(%rip), %r12
	pushq	%r10
	.cfi_escape 0xf,0x3,0x76,0x70,0x6
	pushq	%rbx
	subq	$344, %rsp
	.cfi_escape 0x10,0x3,0x2,0x76,0x68
	vmovq	(%rsi), %xmm1
	vmovq	.LC0(%rip), %xmm3
	vmovq	8(%rsi), %xmm5
	vmovq	16(%rsi), %xmm4
	vmovq	24(%rsi), %xmm2
	vpand	%xmm1, %xmm3, %xmm0
	vpsrlw	$8, %xmm1, %xmm1
	leaq	-304(%rbp), %rsi
	vpand	%xmm5, %xmm3, %xmm6
	vpsrlw	$8, %xmm5, %xmm5
	movq	%rsi, %rcx
	vpackuswb	%xmm6, %xmm0, %xmm0
	vpackuswb	%xmm5, %xmm1, %xmm1
	vpand	%xmm2, %xmm3, %xmm6
	vpand	%xmm4, %xmm3, %xmm5
	vpsrlw	$8, %xmm2, %xmm2
	vpshufd	$8, %xmm0, %xmm0
	vpackuswb	%xmm6, %xmm5, %xmm5
	vpsrlw	$8, %xmm4, %xmm4
	vpshufd	$8, %xmm1, %xmm1
	vpshufd	$8, %xmm5, %xmm5
	vpackuswb	%xmm2, %xmm4, %xmm4
	vpand	%xmm0, %xmm3, %xmm2
	vpand	%xmm5, %xmm3, %xmm6
	vpsrlw	$8, %xmm0, %xmm0
	vpshufd	$8, %xmm4, %xmm4
	vpsrlw	$8, %xmm5, %xmm5
	vpackuswb	%xmm6, %xmm2, %xmm2
	vpackuswb	%xmm5, %xmm0, %xmm0
	vpand	%xmm1, %xmm3, %xmm5
	vpand	%xmm4, %xmm3, %xmm3
	vpackuswb	%xmm3, %xmm5, %xmm5
	vpshufd	$8, %xmm2, %xmm2
	vpshufd	$8, %xmm0, %xmm0
	vpsrlw	$8, %xmm4, %xmm4
	vpsrlw	$8, %xmm1, %xmm1
	vpshufd	$8, %xmm5, %xmm5
	vpmovzxbw	%xmm2, %xmm3
	vpmovzxbw	%xmm5, %xmm7
	vpackuswb	%xmm4, %xmm1, %xmm1
	vpsrlq	$32, %xmm2, %xmm2
	vpsrlq	$32, %xmm5, %xmm5
	vpshufd	$8, %xmm1, %xmm1
	vpmovzxbw	%xmm2, %xmm2
	vpmovzxbw	%xmm5, %xmm5
	vpmovzxbw	%xmm0, %xmm6
	vpsrlq	$32, %xmm2, %xmm4
	vpsrlq	$32, %xmm5, %xmm8
	vpmovzxbw	%xmm1, %xmm9
	vpsrlq	$32, %xmm0, %xmm0
	vpsrlq	$32, %xmm1, %xmm1
	vpmovzxwd	%xmm4, %xmm4
	vpslld	$24, %xmm4, %xmm4
	vpsllw	$8, %xmm6, %xmm6
	vpmovzxbw	%xmm0, %xmm0
	vpmovzxwd	%xmm8, %xmm8
	vpsllw	$8, %xmm0, %xmm0
	vpmovzxbw	%xmm1, %xmm1
	vpslld	$16, %xmm8, %xmm8
	vpsrlq	$32, %xmm1, %xmm10
	vpmovzxwd	%xmm9, %xmm11
	vpor	%xmm8, %xmm4, %xmm4
	vpsrlq	$32, %xmm0, %xmm8
	vpmovzxwd	%xmm10, %xmm10
	vpmovzxwd	%xmm8, %xmm8
	vpsrlq	$32, %xmm9, %xmm9
	vpmovzxwd	%xmm2, %xmm2
	vpor	%xmm10, %xmm8, %xmm8
	vpslld	$24, %xmm2, %xmm2
	vpmovzxwd	%xmm7, %xmm10
	vpor	%xmm8, %xmm4, %xmm4
	vpmovzxwd	%xmm3, %xmm8
	vpmovzxwd	%xmm5, %xmm5
	vpsrlq	$32, %xmm3, %xmm3
	vpsrlq	$32, %xmm7, %xmm7
	vpmovzxwd	%xmm9, %xmm9
	vmovq	%xmm4, -280(%rbp)
	vpslld	$16, %xmm10, %xmm10
	vpslld	$24, %xmm8, %xmm8
	vpmovzxwd	%xmm3, %xmm3
	vpor	%xmm10, %xmm8, %xmm8
	vpslld	$24, %xmm3, %xmm3
	vpmovzxwd	%xmm6, %xmm10
	vpmovzxwd	%xmm7, %xmm7
	vpsrlq	$32, %xmm6, %xmm6
	vpmovzxwd	%xmm0, %xmm0
	vpslld	$16, %xmm7, %xmm7
	vpslld	$16, %xmm5, %xmm5
	vpor	%xmm11, %xmm10, %xmm10
	vpmovzxwd	%xmm6, %xmm6
	vpmovzxwd	%xmm1, %xmm1
	vpor	%xmm7, %xmm3, %xmm3
	vpor	%xmm9, %xmm6, %xmm6
	vpor	%xmm5, %xmm2, %xmm2
	vpor	%xmm1, %xmm0, %xmm0
	vpor	%xmm10, %xmm8, %xmm8
	vpor	%xmm6, %xmm3, %xmm3
	vpor	%xmm0, %xmm2, %xmm0
	vmovq	%xmm8, -304(%rbp)
	vpextrd	$1, %xmm4, %eax
	vmovq	%xmm3, -296(%rbp)
	vmovq	%xmm0, -288(%rbp)
	.p2align 4
	.p2align 3
.L44:
	movl	%edx, %r9d
	andl	$7, %r9d
	jne	.L40
.L56:
	roll	$8, %eax
	addq	$4, %rcx
	movl	%eax, %ebx
	shrl	$24, %eax
	movzbl	%bl, %r9d
	movzbl	(%r8,%rax), %eax
	movzbl	(%r8,%r9), %r9d
	sall	$24, %eax
	orl	%r9d, %eax
	movl	%ebx, %r9d
	movzbl	%bh, %ebx
	shrl	$16, %r9d
	movzbl	%r9b, %r9d
	movzbl	(%r8,%r9), %r9d
	sall	$16, %r9d
	orl	%r9d, %eax
	movzbl	(%r8,%rbx), %r9d
	sall	$8, %r9d
	orl	%r9d, %eax
	movl	%edx, %r9d
	addl	$1, %edx
	sarl	$3, %r9d
	movslq	%r9d, %r9
	movzbl	(%r12,%r9), %r9d
	sall	$24, %r9d
	xorl	%r9d, %eax
	movl	%edx, %r9d
	xorl	-4(%rcx), %eax
	movl	%eax, 28(%rcx)
	andl	$7, %r9d
	je	.L56
.L40:
	cmpl	$4, %r9d
	jne	.L42
	movl	%eax, %r9d
	movzbl	%al, %r10d
	shrl	$24, %r9d
	movzbl	(%r8,%r10), %r10d
	movzbl	(%r8,%r9), %r9d
	sall	$24, %r9d
	orl	%r10d, %r9d
	movl	%eax, %r10d
	movzbl	%ah, %eax
	shrl	$16, %r10d
	movzbl	(%r8,%rax), %eax
	movzbl	%r10b, %r10d
	movzbl	(%r8,%r10), %r10d
	sall	$8, %eax
	sall	$16, %r10d
	orl	%r10d, %r9d
	orl	%r9d, %eax
.L42:
	xorl	(%rcx), %eax
	addl	$1, %edx
	addq	$4, %rcx
	movl	%eax, 28(%rcx)
	cmpl	$60, %edx
	jne	.L44
	leaq	240(%rsi), %r12
	movq	%rdi, %r10
	leaq	-368(%rbp), %rbx
	leaq	-352(%rbp), %r9
	.p2align 4
	.p2align 3
.L45:
	movq	%rbx, %rax
	movq	%rsi, %rcx
.L46:
	movl	(%rcx), %edx
	addq	$4, %rax
	addq	$4, %rcx
	movl	%edx, %r8d
	movb	%dh, -2(%rax)
	shrl	$24, %r8d
	movb	%dl, -1(%rax)
	movb	%r8b, -4(%rax)
	movl	%edx, %r8d
	shrl	$16, %r8d
	movb	%r8b, -3(%rax)
	cmpq	%r9, %rax
	jne	.L46
	vbroadcasti32x4	-368(%rbp), %zmm0
	addq	$16, %rsi
	addq	$64, %r10
	vmovdqa32	%zmm0, -64(%r10)
	cmpq	%rsi, %r12
	jne	.L45
	movq	(%r11), %rax
	vmovdqa32	(%rdi), %zmm1
	leaq	64(%rdi), %r9
	leaq	896(%rdi), %rbx
	movq	%rax, 1504(%rdi)
	movl	8(%r11), %eax
	vmovdqa	%xmm1, %xmm10
	movl	%eax, 1512(%rdi)
	movq	%r9, %rax
	.p2align 5
	.p2align 4
	.p2align 3
.L48:
	vmovdqa32	(%rax), %zmm0
	addq	$64, %rax
	{evex} vaesenc	%xmm0, %xmm1, %xmm1
	cmpq	%rax, %rbx
	jne	.L48
	vmovdqa32	896(%rdi), %zmm11
	movl	$252645135, %eax
	vmovdqa	.LC2(%rip), %xmm0
	leaq	992(%rdi), %r8
	vpbroadcastd	%eax, %xmm3
	movl	$-252645136, %eax
	leaq	1488(%rdi), %r10
	{evex} vaesenclast	%xmm11, %xmm1, %xmm1
	vpandq	%xmm3, %xmm1, %xmm2
	vpsrlw	$4, %xmm1, %xmm1
	vpandq	%xmm3, %xmm1, %xmm1
	vpshufb	%xmm2, %xmm0, %xmm2
	vpshufb	%xmm1, %xmm0, %xmm9
	vpsllw	$4, %xmm2, %xmm0
	vpbroadcastd	%eax, %xmm1
	vpternlogq	$248, %xmm0, %xmm1, %xmm9
	vmovdqa	%xmm9, 960(%rdi)
	vmovdqa	%xmm9, %xmm0
	vmovdqa	%xmm9, 976(%rdi)
	.p2align 4
	.p2align 3
.L49:
	vmovdqa	%xmm9, %xmm1
	addq	$16, %r8
	call	gfmul
	vmovdqa	%xmm0, -16(%r8)
	cmpq	%r8, %r10
	jne	.L49
	movl	$16777216, -292(%rbp)
	movq	(%r11), %rax
	movq	%rax, -304(%rbp)
	movl	8(%r11), %eax
	movl	%eax, -296(%rbp)
	vpxorq	-304(%rbp), %xmm10, %xmm1
	.p2align 5
	.p2align 4
	.p2align 3
.L50:
	vmovdqa32	(%r9), %zmm0
	addq	$64, %r9
	{evex} vaesenc	%xmm0, %xmm1, %xmm1
	cmpq	%rbx, %r9
	jne	.L50
	{evex} vaesenclast	%xmm11, %xmm1, %xmm1
	vmovdqa	%xmm1, 1488(%rdi)
	vzeroupper
	addq	$344, %rsp
	popq	%rbx
	popq	%r10
	.cfi_def_cfa 10, 0
	popq	%r12
	popq	%rbp
	leaq	-8(%r10), %rsp
	.cfi_def_cfa 7, 8
	ret
	.cfi_endproc
.LFE6936:
	.size	couloir_init, .-couloir_init
	.p2align 4
	.type	couloir_msg, @function
couloir_msg:
.LFB6939:
	.cfi_startproc
	leaq	8(%rsp), %r10
	.cfi_def_cfa 10, 0
	andq	$-64, %rsp
	movq	%rdi, %r11
	movq	%rcx, %rax
	pushq	-8(%r10)
	movq	%rsi, %rdi
	pushq	%rbp
	movq	%rsp, %rbp
	.cfi_escape 0x10,0x6,0x2,0x76,0
	pushq	%r14
	pushq	%r10
	.cfi_escape 0xf,0x3,0x76,0x70,0x6
	.cfi_escape 0x10,0xe,0x2,0x76,0x78
	movq	%rdx, %r10
	pushq	%rbx
	subq	$3096, %rsp
	.cfi_escape 0x10,0x3,0x2,0x76,0x68
	vmovdqa64	(%r11), %zmm23
	vmovdqa	1472(%r11), %xmm7
	vmovdqa64	64(%r11), %zmm22
	vmovdqa64	128(%r11), %zmm21
	vmovdqa64	192(%r11), %zmm20
	vmovdqa64	256(%r11), %zmm9
	vmovdqa	%xmm7, -656(%rbp)
	vmovdqa64	320(%r11), %zmm18
	vmovdqa64	384(%r11), %zmm17
	vmovdqa64	448(%r11), %zmm24
	vmovdqa64	512(%r11), %zmm31
	vmovdqa64	576(%r11), %zmm25
	vmovdqa64	640(%r11), %zmm27
	vmovdqa64	704(%r11), %zmm12
	vmovdqa64	768(%r11), %zmm11
	vmovdqa64	832(%r11), %zmm26
	vmovdqa64	896(%r11), %zmm30
	vmovdqa	1488(%r11), %xmm13
	vmovdqa	960(%r11), %xmm14
	cmpq	$16, %r8
	jne	.L58
	vmovdqu	(%rcx), %xmm0
.L84:
	vmovdqa	.LC2(%rip), %xmm15
	movl	$252645135, %eax
	vpbroadcastd	%eax, %xmm2
	movl	$-252645136, %eax
	vpandq	%xmm2, %xmm0, %xmm1
	vpsrlw	$4, %xmm0, %xmm0
	vpandq	%xmm2, %xmm0, %xmm0
	vpshufb	%xmm1, %xmm15, %xmm1
	vpbroadcastd	%eax, %xmm2
	vpsllw	$4, %xmm1, %xmm1
	vpshufb	%xmm0, %xmm15, %xmm0
	vpternlogq	$248, %xmm1, %xmm2, %xmm0
	vmovdqa	%xmm14, %xmm1
	call	gfmul
	vmovdqa	%xmm0, -640(%rbp)
.L59:
	leaq	1424(%r11), %rax
	leaq	-560(%rbp), %rdx
	leaq	-48(%rbp), %rcx
	.p2align 6
	.p2align 4
	.p2align 3
.L66:
	vmovdqa	48(%rax), %xmm0
	addq	$64, %rdx
	subq	$64, %rax
	vinserti32x4	$1, 96(%rax), %zmm0, %zmm0
	vinserti32x4	$2, 80(%rax), %zmm0, %zmm0
	vinserti32x4	$3, 64(%rax), %zmm0, %zmm0
	vmovdqa32	%zmm0, -64(%rdx)
	cmpq	%rdx, %rcx
	jne	.L66
	movzbl	1504(%r11), %eax
	movl	$252645135, %ecx
	movq	%r10, %rdx
	vpbroadcastd	%ecx, %zmm29
	movl	$-252645136, %ecx
	vmovd	%eax, %xmm1
	movzbl	1506(%r11), %eax
	vpinsrb	$1, 1505(%r11), %xmm1, %xmm1
	vmovd	%eax, %xmm5
	movzbl	1508(%r11), %eax
	vpinsrb	$1, 1507(%r11), %xmm5, %xmm5
	vmovd	%eax, %xmm0
	movzbl	1510(%r11), %eax
	vpinsrb	$1, 1509(%r11), %xmm0, %xmm0
	vpunpcklwd	%xmm5, %xmm1, %xmm5
	vpxor	%xmm1, %xmm1, %xmm1
	vmovd	%eax, %xmm4
	movzbl	1512(%r11), %eax
	vpunpckldq	%xmm5, %xmm1, %xmm1
	vpinsrb	$1, 1511(%r11), %xmm4, %xmm4
	vmovdqa64	-560(%rbp), %zmm5
	vmovd	%eax, %xmm2
	movzbl	1514(%r11), %eax
	vpinsrb	$1, 1513(%r11), %xmm2, %xmm2
	vpunpcklwd	%xmm4, %xmm0, %xmm0
	vmovdqa64	%zmm5, -2032(%rbp)
	vmovdqa64	%zmm18, %zmm4
	vmovdqa64	%zmm24, %zmm18
	vmovdqa32	%zmm23, %zmm24
	vmovd	%eax, %xmm3
	movq	%rdi, %rax
	vpinsrb	$1, 1515(%r11), %xmm3, %xmm3
	leaq	4096(%rdi), %r11
	vpunpcklwd	%xmm3, %xmm2, %xmm2
	vpunpckldq	%xmm2, %xmm0, %xmm0
	vmovdqa	.LC7(%rip), %xmm2
	vpunpcklqdq	%xmm0, %xmm1, %xmm0
	vmovdqa	%xmm0, %xmm1
	vinserti32x4	$1, %xmm0, %zmm1, %zmm1
	vinserti32x4	$2, %xmm0, %zmm1, %zmm1
	vinserti32x4	$3, %xmm0, %zmm1, %zmm0
	vmovdqa	%xmm2, %xmm1
	vinserti32x4	$1, %xmm2, %zmm1, %zmm1
	vinserti32x4	$2, %xmm2, %zmm1, %zmm1
	vinserti32x4	$3, %xmm2, %zmm1, %zmm1
	vmovdqa32	.LC8(%rip), %zmm2
	vpternlogd	$228, %zmm1, %zmm0, %zmm2
	vmovdqa	.LC9(%rip), %xmm1
	vmovdqa32	%zmm2, %zmm19
	vmovdqa	.LC10(%rip), %xmm2
	vmovdqa	%xmm1, %xmm0
	vmovdqa64	%zmm19, %zmm23
	vmovdqa64	%zmm20, %zmm19
	vinserti32x4	$1, %xmm1, %zmm0, %zmm0
	vmovdqa64	%zmm9, %zmm20
	vinserti32x4	$2, %xmm1, %zmm0, %zmm0
	vinserti32x4	$3, %xmm1, %zmm0, %zmm0
	vmovdqa	%xmm2, %xmm1
	vinserti32x4	$1, %xmm2, %zmm1, %zmm1
	vinserti32x4	$2, %xmm2, %zmm1, %zmm1
	vinserti32x4	$3, %xmm2, %zmm1, %zmm1
	vpunpcklqdq	%zmm5, %zmm5, %zmm2
	vmovdqa64	%zmm1, %zmm28
	vpunpckhqdq	%zmm5, %zmm5, %zmm1
	vmovdqa64	-496(%rbp), %zmm5
	vpxord	%zmm1, %zmm2, %zmm7
	vmovdqa64	%zmm5, -2096(%rbp)
	vpunpckhqdq	%zmm5, %zmm5, %zmm1
	vpunpcklqdq	%zmm5, %zmm5, %zmm2
	vmovdqa64	-432(%rbp), %zmm5
	vmovdqa32	%zmm7, -2928(%rbp)
	vpxord	%zmm1, %zmm2, %zmm7
	vpunpckhqdq	%zmm5, %zmm5, %zmm1
	vpunpcklqdq	%zmm5, %zmm5, %zmm2
	vmovdqa64	%zmm5, -2160(%rbp)
	vmovdqa32	%zmm7, -2864(%rbp)
	vpxord	%zmm1, %zmm2, %zmm5
	vmovdqa32	%zmm5, -2800(%rbp)
	vmovdqa64	-368(%rbp), %zmm5
	vpunpckhqdq	%zmm5, %zmm5, %zmm1
	vpunpcklqdq	%zmm5, %zmm5, %zmm2
	vmovdqa64	%zmm5, -2224(%rbp)
	vmovdqa64	-240(%rbp), %zmm5
	vpxord	%zmm1, %zmm2, %zmm7
	vmovdqa32	%zmm7, -2736(%rbp)
	vmovdqa64	-304(%rbp), %zmm7
	vpunpckhqdq	%zmm7, %zmm7, %zmm1
	vpunpcklqdq	%zmm7, %zmm7, %zmm2
	vmovdqa64	%zmm7, -2288(%rbp)
	vpxord	%zmm1, %zmm2, %zmm6
	vpunpckhqdq	%zmm5, %zmm5, %zmm2
	vpunpcklqdq	%zmm5, %zmm5, %zmm1
	vmovdqa32	%zmm6, -2672(%rbp)
	vmovdqa64	%zmm5, -2352(%rbp)
	vpxord	%zmm1, %zmm2, %zmm5
	vmovdqa64	-176(%rbp), %zmm7
	vmovdqa32	%zmm5, -2608(%rbp)
	vmovdqa64	-112(%rbp), %zmm5
	vpunpckhqdq	%zmm7, %zmm7, %zmm2
	vpunpcklqdq	%zmm7, %zmm7, %zmm1
	vmovdqa64	%zmm7, -2416(%rbp)
	vmovdqa64	%zmm5, -1136(%rbp)
	vpxord	%zmm1, %zmm2, %zmm7
	vpunpckhqdq	%zmm5, %zmm5, %zmm2
	vpunpcklqdq	%zmm5, %zmm5, %zmm1
	vmovdqa32	%zmm7, -2480(%rbp)
	vpxord	%zmm1, %zmm2, %zmm6
	vpbroadcastd	%ecx, %zmm7
	vmovdqa32	%zmm6, -2544(%rbp)
	vmovdqa	-656(%rbp), %xmm6
	vmovdqa	%xmm13, -688(%rbp)
	vmovdqa64	%zmm27, %zmm13
	vmovdqa64	%zmm22, %zmm27
	vmovdqa64	%zmm21, %zmm22
	vpunpckhqdq	%xmm6, %xmm6, %xmm1
	vpunpcklqdq	%xmm6, %xmm6, %xmm2
	vmovdqa64	%zmm17, %zmm6
	vmovdqa	%xmm15, -3088(%rbp)
	vpxorq	%xmm1, %xmm2, %xmm5
	vmovdqa64	%zmm31, %zmm17
	vmovdqa64	%zmm11, -2992(%rbp)
	vmovdqa64	%zmm6, %zmm31
	vmovdqa	%xmm5, -672(%rbp)
	vmovdqa64	%zmm12, %zmm5
	vmovdqa64	%zmm4, %zmm21
	vmovdqa64	%zmm25, %zmm12
	vmovdqa32	%zmm7, -3056(%rbp)
	vmovdqa64	%zmm0, %zmm25
	vmovdqa64	%zmm5, %zmm15
	vmovdqa	%xmm14, -3072(%rbp)
	.p2align 4
	.p2align 3
# LLVM-MCA-BEGIN boucle_L67
.L67:
	vpshufb	%zmm25, %zmm23, %zmm9
	addq	$512, %rax
	vpaddd	.LC13(%rip), %zmm23, %zmm1
	vmovdqa64	-2992(%rbp), %zmm3
	vpxord	%zmm9, %zmm24, %zmm9
	vmovdqa32	-3056(%rbp), %zmm14
	vpaddd	.LC17(%rip), %zmm23, %zmm2
	addq	$512, %rdx
	vaesenc	%zmm27, %zmm9, %zmm9
	vpshufb	%zmm25, %zmm1, %zmm1
	vmovdqa64	-2032(%rbp), %zmm10
	vpxord	%zmm1, %zmm24, %zmm1
	vpshufb	%zmm25, %zmm2, %zmm2
	vaesenc	%zmm27, %zmm1, %zmm1
	vpxord	%zmm2, %zmm24, %zmm2
	vaesenc	%zmm27, %zmm2, %zmm2
	vaesenc	%zmm22, %zmm9, %zmm9
	vaesenc	%zmm22, %zmm1, %zmm1
	vaesenc	%zmm22, %zmm2, %zmm2
	vaesenc	%zmm19, %zmm9, %zmm9
	vaesenc	%zmm19, %zmm1, %zmm1
	vaesenc	%zmm19, %zmm2, %zmm2
	vaesenc	%zmm20, %zmm9, %zmm9
	vaesenc	%zmm20, %zmm1, %zmm1
	vaesenc	%zmm20, %zmm2, %zmm2
	vaesenc	%zmm21, %zmm9, %zmm9
	vaesenc	%zmm21, %zmm1, %zmm1
	vaesenc	%zmm21, %zmm2, %zmm2
	vaesenc	%zmm31, %zmm9, %zmm9
	vaesenc	%zmm31, %zmm1, %zmm1
	vaesenc	%zmm31, %zmm2, %zmm2
	vaesenc	%zmm18, %zmm9, %zmm9
	vaesenc	%zmm18, %zmm1, %zmm1
	vaesenc	%zmm18, %zmm2, %zmm2
	vaesenc	%zmm17, %zmm9, %zmm9
	vaesenc	%zmm17, %zmm1, %zmm1
	vaesenc	%zmm17, %zmm2, %zmm2
	vaesenc	%zmm12, %zmm9, %zmm9
	vaesenc	%zmm12, %zmm1, %zmm1
	vaesenc	%zmm12, %zmm2, %zmm2
	vaesenc	%zmm13, %zmm9, %zmm9
	vaesenc	%zmm13, %zmm1, %zmm1
	vaesenc	%zmm13, %zmm2, %zmm2
	vaesenc	%zmm15, %zmm9, %zmm9
	vaesenc	%zmm15, %zmm1, %zmm1
	vaesenc	%zmm15, %zmm2, %zmm2
	vaesenc	%zmm3, %zmm9, %zmm9
	vaesenc	%zmm3, %zmm1, %zmm1
	vaesenc	%zmm3, %zmm2, %zmm2
	vaesenc	%zmm26, %zmm9, %zmm9
	vaesenc	%zmm26, %zmm1, %zmm1
	vaesenc	%zmm26, %zmm2, %zmm2
	vaesenclast	%zmm30, %zmm9, %zmm9
	vpxord	-512(%rax), %zmm9, %zmm9
	vaesenclast	%zmm30, %zmm1, %zmm1
	vmovdqu64	%zmm9, -512(%rdx)
	vpandd	%zmm29, %zmm9, %zmm0
	vpsrlw	$4, %zmm9, %zmm9
	vaesenclast	%zmm30, %zmm2, %zmm2
	vpshufb	%zmm0, %zmm28, %zmm0
	vpandd	%zmm29, %zmm9, %zmm9
	vpxord	-448(%rax), %zmm1, %zmm1
	vpsllw	$4, %zmm0, %zmm0
	vpshufb	%zmm9, %zmm28, %zmm9
	vmovdqu64	%zmm1, -448(%rdx)
	vpternlogd	$248, %zmm14, %zmm0, %zmm9
	vpandd	%zmm29, %zmm1, %zmm0
	vpxord	-192(%rax), %zmm2, %zmm2
	vpclmulqdq	$0, %zmm10, %zmm9, %zmm11
	vpsrlw	$4, %zmm1, %zmm1
	vpshufb	%zmm0, %zmm28, %zmm0
	vpunpcklqdq	%zmm9, %zmm9, %zmm8
	vpclmulqdq	$17, %zmm10, %zmm9, %zmm10
	vpandd	%zmm29, %zmm1, %zmm1
	vpsllw	$4, %zmm0, %zmm0
	vmovdqu64	%zmm2, -192(%rdx)
	vpshufb	%zmm1, %zmm28, %zmm1
	vmovdqa32	%zmm1, %zmm7
	vpaddd	.LC14(%rip), %zmm23, %zmm1
	vpternlogd	$248, %zmm14, %zmm0, %zmm7
	vpshufb	%zmm25, %zmm1, %zmm1
	vmovdqa64	%zmm11, -752(%rbp)
	vpxord	%zmm1, %zmm24, %zmm1
	vpunpcklqdq	%zmm7, %zmm7, %zmm11
	vaesenc	%zmm27, %zmm1, %zmm1
	vmovdqa64	%zmm10, -816(%rbp)
	vaesenc	%zmm22, %zmm1, %zmm1
	vaesenc	%zmm19, %zmm1, %zmm1
	vaesenc	%zmm20, %zmm1, %zmm1
	vaesenc	%zmm21, %zmm1, %zmm1
	vaesenc	%zmm31, %zmm1, %zmm1
	vaesenc	%zmm18, %zmm1, %zmm1
	vaesenc	%zmm17, %zmm1, %zmm1
	vaesenc	%zmm12, %zmm1, %zmm1
	vaesenc	%zmm13, %zmm1, %zmm1
	vaesenc	%zmm15, %zmm1, %zmm1
	vaesenc	%zmm3, %zmm1, %zmm1
	vaesenc	%zmm26, %zmm1, %zmm1
	vaesenclast	%zmm30, %zmm1, %zmm1
	vpxord	-384(%rax), %zmm1, %zmm1
	vmovdqu64	%zmm1, -384(%rdx)
	vpandd	%zmm29, %zmm1, %zmm0
	vpsrlw	$4, %zmm1, %zmm1
	vpandd	%zmm29, %zmm1, %zmm1
	vpshufb	%zmm0, %zmm28, %zmm0
	vpshufb	%zmm1, %zmm28, %zmm1
	vpsllw	$4, %zmm0, %zmm0
	vmovdqa32	%zmm1, %zmm4
	vpaddd	.LC15(%rip), %zmm23, %zmm1
	vpternlogd	$248, %zmm14, %zmm0, %zmm4
	vpshufb	%zmm25, %zmm1, %zmm1
	vpunpcklqdq	%zmm4, %zmm4, %zmm10
	vpxord	%zmm1, %zmm24, %zmm1
	vaesenc	%zmm27, %zmm1, %zmm1
	vaesenc	%zmm22, %zmm1, %zmm1
	vaesenc	%zmm19, %zmm1, %zmm1
	vaesenc	%zmm20, %zmm1, %zmm1
	vaesenc	%zmm21, %zmm1, %zmm1
	vaesenc	%zmm31, %zmm1, %zmm1
	vaesenc	%zmm18, %zmm1, %zmm1
	vaesenc	%zmm17, %zmm1, %zmm1
	vaesenc	%zmm12, %zmm1, %zmm1
	vaesenc	%zmm13, %zmm1, %zmm1
	vaesenc	%zmm15, %zmm1, %zmm1
	vaesenc	%zmm3, %zmm1, %zmm1
	vaesenc	%zmm26, %zmm1, %zmm1
	vaesenclast	%zmm30, %zmm1, %zmm1
	vpxord	-320(%rax), %zmm1, %zmm1
	vmovdqu64	%zmm1, -320(%rdx)
	vpandd	%zmm29, %zmm1, %zmm0
	vpsrlw	$4, %zmm1, %zmm1
	vpandd	%zmm29, %zmm1, %zmm1
	vpshufb	%zmm0, %zmm28, %zmm0
	vpshufb	%zmm1, %zmm28, %zmm1
	vpsllw	$4, %zmm0, %zmm0
	vmovdqa32	%zmm1, %zmm6
	vpaddd	.LC16(%rip), %zmm23, %zmm1
	vpternlogd	$248, %zmm14, %zmm0, %zmm6
	vpshufb	%zmm25, %zmm1, %zmm1
	vpxord	%zmm1, %zmm24, %zmm1
	vaesenc	%zmm27, %zmm1, %zmm1
	vaesenc	%zmm22, %zmm1, %zmm1
	vaesenc	%zmm19, %zmm1, %zmm1
	vaesenc	%zmm20, %zmm1, %zmm1
	vaesenc	%zmm21, %zmm1, %zmm1
	vaesenc	%zmm31, %zmm1, %zmm1
	vaesenc	%zmm18, %zmm1, %zmm1
	vaesenc	%zmm17, %zmm1, %zmm1
	vaesenc	%zmm12, %zmm1, %zmm1
	vaesenc	%zmm13, %zmm1, %zmm1
	vaesenc	%zmm15, %zmm1, %zmm1
	vaesenc	%zmm3, %zmm1, %zmm1
	vaesenc	%zmm26, %zmm1, %zmm1
	vaesenclast	%zmm30, %zmm1, %zmm1
	vpxord	-256(%rax), %zmm1, %zmm1
	vmovdqu64	%zmm1, -256(%rdx)
	vpandd	%zmm29, %zmm1, %zmm0
	vpsrlw	$4, %zmm1, %zmm1
	vpandd	%zmm29, %zmm1, %zmm1
	vpshufb	%zmm0, %zmm28, %zmm0
	vpshufb	%zmm1, %zmm28, %zmm1
	vpsllw	$4, %zmm0, %zmm0
	vmovdqa32	%zmm1, %zmm5
	vpternlogd	$248, %zmm14, %zmm0, %zmm5
	vpandd	%zmm29, %zmm2, %zmm0
	vpsrlw	$4, %zmm2, %zmm2
	vpshufb	%zmm0, %zmm28, %zmm0
	vpandd	%zmm29, %zmm2, %zmm2
	vpsllw	$4, %zmm0, %zmm0
	vpshufb	%zmm2, %zmm28, %zmm2
	vpternlogd	$248, %zmm14, %zmm0, %zmm2
	vpaddd	.LC18(%rip), %zmm23, %zmm0
	vpshufb	%zmm25, %zmm0, %zmm0
	vpxord	%zmm0, %zmm24, %zmm0
	vaesenc	%zmm27, %zmm0, %zmm0
	vaesenc	%zmm22, %zmm0, %zmm0
	vaesenc	%zmm19, %zmm0, %zmm0
	vaesenc	%zmm20, %zmm0, %zmm0
	vaesenc	%zmm21, %zmm0, %zmm0
	vaesenc	%zmm31, %zmm0, %zmm0
	vaesenc	%zmm18, %zmm0, %zmm0
	vaesenc	%zmm17, %zmm0, %zmm0
	vaesenc	%zmm12, %zmm0, %zmm0
	vaesenc	%zmm13, %zmm0, %zmm0
	vaesenc	%zmm15, %zmm0, %zmm0
	vaesenc	%zmm3, %zmm0, %zmm0
	vaesenc	%zmm26, %zmm0, %zmm0
	vaesenclast	%zmm30, %zmm0, %zmm0
	vpxord	-128(%rax), %zmm0, %zmm0
	vmovdqu64	%zmm0, -128(%rdx)
	vpandd	%zmm29, %zmm0, %zmm1
	vpsrlw	$4, %zmm0, %zmm0
	vpshufb	%zmm1, %zmm28, %zmm1
	vpandd	%zmm29, %zmm0, %zmm0
	vpsllw	$4, %zmm1, %zmm1
	vpshufb	%zmm0, %zmm28, %zmm0
	vpternlogd	$248, %zmm14, %zmm1, %zmm0
	vpaddd	.LC19(%rip), %zmm23, %zmm1
	vpaddd	.LC20(%rip), %zmm23, %zmm23
	vpshufb	%zmm25, %zmm1, %zmm1
	vpxord	%zmm1, %zmm24, %zmm1
	vaesenc	%zmm27, %zmm1, %zmm1
	vaesenc	%zmm22, %zmm1, %zmm1
	vaesenc	%zmm19, %zmm1, %zmm1
	vaesenc	%zmm20, %zmm1, %zmm1
	vaesenc	%zmm21, %zmm1, %zmm1
	vaesenc	%zmm31, %zmm1, %zmm1
	vaesenc	%zmm18, %zmm1, %zmm1
	vaesenc	%zmm17, %zmm1, %zmm1
	vaesenc	%zmm12, %zmm1, %zmm1
	vaesenc	%zmm13, %zmm1, %zmm1
	vaesenc	%zmm15, %zmm1, %zmm1
	vaesenc	%zmm3, %zmm1, %zmm1
	vaesenc	%zmm26, %zmm1, %zmm1
	vaesenclast	%zmm30, %zmm1, %zmm1
	vpxord	-64(%rax), %zmm1, %zmm1
	vmovdqu64	%zmm1, -64(%rdx)
	vpandd	%zmm29, %zmm1, %zmm3
	vpsrlw	$4, %zmm1, %zmm1
	vpshufb	%zmm3, %zmm28, %zmm3
	vpandd	%zmm29, %zmm1, %zmm1
	vpsllw	$4, %zmm3, %zmm3
	vpshufb	%zmm1, %zmm28, %zmm1
	vpternlogd	$248, %zmm14, %zmm3, %zmm1
	vpunpckhqdq	%zmm9, %zmm9, %zmm3
	vpxord	%zmm3, %zmm8, %zmm8
	vmovdqa32	-752(%rbp), %zmm3
	vpclmulqdq	$0, -2928(%rbp), %zmm8, %zmm8
	vpternlogd	$150, -816(%rbp), %zmm3, %zmm8
	vpslldq	$8, %zmm8, %zmm3
	vpsrldq	$8, %zmm8, %zmm8
	vmovdqa64	%zmm3, -1200(%rbp)
	vpunpckhqdq	%zmm7, %zmm7, %zmm3
	vmovdqa64	-2096(%rbp), %zmm14
	vmovdqa64	%zmm8, -1264(%rbp)
	vpxord	%zmm3, %zmm11, %zmm11
	vpunpckhqdq	%zmm4, %zmm4, %zmm3
	vpclmulqdq	$0, %zmm14, %zmm7, %zmm8
	vpxord	%zmm3, %zmm10, %zmm10
	vpunpckhqdq	%zmm6, %zmm6, %zmm3
	vpclmulqdq	$17, %zmm14, %zmm7, %zmm7
	vpclmulqdq	$0, -2864(%rbp), %zmm11, %zmm11
	vpclmulqdq	$0, -2800(%rbp), %zmm10, %zmm10
	vmovdqa64	%zmm8, -880(%rbp)
	vmovdqa32	-880(%rbp), %zmm14
	vmovdqa64	%zmm7, -944(%rbp)
	vpternlogd	$150, -944(%rbp), %zmm14, %zmm11
	vpsrldq	$8, %zmm11, %zmm9
	vpslldq	$8, %zmm11, %zmm14
	vmovdqa64	%zmm9, -1392(%rbp)
	vmovdqa64	-2160(%rbp), %zmm9
	vmovdqa64	%zmm14, -1328(%rbp)
	vpclmulqdq	$0, %zmm9, %zmm4, %zmm14
	vpclmulqdq	$17, %zmm9, %zmm4, %zmm4
	vmovdqa64	-2224(%rbp), %zmm9
	vpclmulqdq	$0, %zmm9, %zmm6, %zmm11
	vpclmulqdq	$17, %zmm9, %zmm6, %zmm8
	vpunpcklqdq	%zmm2, %zmm2, %zmm9
	vmovdqa64	%zmm14, -1008(%rbp)
	vmovdqa32	-1008(%rbp), %zmm16
	vmovdqa64	-2416(%rbp), %zmm14
	vmovdqa64	%zmm4, -1072(%rbp)
	vpunpcklqdq	%zmm6, %zmm6, %zmm4
	vpternlogd	$150, -1072(%rbp), %zmm16, %zmm10
	vpxord	%zmm3, %zmm4, %zmm4
	vpunpckhqdq	%zmm5, %zmm5, %zmm3
	vpclmulqdq	$0, -2736(%rbp), %zmm4, %zmm4
	vpsrldq	$8, %zmm10, %zmm7
	vpslldq	$8, %zmm10, %zmm16
	vmovdqa64	%zmm7, -1520(%rbp)
	vpunpcklqdq	%zmm5, %zmm5, %zmm7
	vmovdqa64	%zmm16, -1456(%rbp)
	vpxord	%zmm3, %zmm7, %zmm7
	vpunpckhqdq	%zmm2, %zmm2, %zmm3
	vpclmulqdq	$0, -2672(%rbp), %zmm7, %zmm7
	vpxord	%zmm3, %zmm9, %zmm9
	vpunpckhqdq	%zmm0, %zmm0, %zmm3
	vpclmulqdq	$0, -2608(%rbp), %zmm9, %zmm9
	vpternlogd	$150, %zmm8, %zmm11, %zmm4
	vpslldq	$8, %zmm4, %zmm6
	vpsrldq	$8, %zmm4, %zmm4
	vmovdqa64	%zmm6, -1584(%rbp)
	vmovdqa64	-2288(%rbp), %zmm6
	vpclmulqdq	$17, %zmm6, %zmm5, %zmm10
	vpclmulqdq	$0, %zmm6, %zmm5, %zmm16
	vpternlogd	$150, %zmm10, %zmm16, %zmm7
	vpslldq	$8, %zmm7, %zmm5
	vmovdqa64	%zmm5, -1648(%rbp)
	vpsrldq	$8, %zmm7, %zmm5
	vmovdqa64	%zmm5, -1712(%rbp)
	vmovdqa64	-2352(%rbp), %zmm5
	vpclmulqdq	$0, %zmm5, %zmm2, %zmm7
	vpclmulqdq	$17, %zmm5, %zmm2, %zmm2
	vpclmulqdq	$0, %zmm14, %zmm0, %zmm5
	vpternlogd	$150, %zmm7, %zmm2, %zmm9
	vpslldq	$8, %zmm9, %zmm6
	vpsrldq	$8, %zmm9, %zmm9
	vmovdqa64	%zmm6, -1776(%rbp)
	vpunpcklqdq	%zmm0, %zmm0, %zmm6
	vpclmulqdq	$17, %zmm14, %zmm0, %zmm0
	vpxord	%zmm6, %zmm3, %zmm3
	vpclmulqdq	$0, -2480(%rbp), %zmm3, %zmm3
	vpclmulqdq	$0, -1136(%rbp), %zmm1, %zmm14
	vpternlogd	$150, %zmm5, %zmm0, %zmm3
	vpslldq	$8, %zmm3, %zmm6
	vmovdqa64	%zmm6, -1840(%rbp)
	vpsrldq	$8, %zmm3, %zmm6
	vpunpcklqdq	%zmm1, %zmm1, %zmm3
	vmovdqa64	%zmm6, -1904(%rbp)
	vpunpckhqdq	%zmm1, %zmm1, %zmm6
	vpclmulqdq	$17, -1136(%rbp), %zmm1, %zmm1
	vpxord	%zmm3, %zmm6, %zmm6
	vpclmulqdq	$0, -2544(%rbp), %zmm6, %zmm6
	vpternlogd	$150, %zmm14, %zmm1, %zmm6
	vpslldq	$8, %zmm6, %zmm3
	vpsrldq	$8, %zmm6, %zmm6
	vmovdqa64	%zmm3, -1968(%rbp)
	vmovdqa32	-1456(%rbp), %zmm3
	vpternlogd	$150, -1008(%rbp), %zmm3, %zmm16
	vmovdqa32	-1776(%rbp), %zmm3
	vpternlogd	$150, %zmm16, %zmm3, %zmm14
	vmovdqa32	-1328(%rbp), %zmm3
	vmovdqa32	-1584(%rbp), %zmm16
	vpternlogd	$150, -880(%rbp), %zmm3, %zmm16
	vmovdqa32	-1840(%rbp), %zmm3
	vpternlogd	$150, %zmm16, %zmm7, %zmm3
	vmovdqa32	%zmm11, %zmm7
	vmovdqa32	-1648(%rbp), %zmm11
	vmovdqa32	%zmm3, %zmm16
	vmovdqa32	-1200(%rbp), %zmm3
	vpternlogd	$150, -752(%rbp), %zmm3, %zmm7
	vmovdqa32	-1392(%rbp), %zmm3
	vpternlogd	$150, %zmm7, %zmm11, %zmm5
	vmovdqa32	-1520(%rbp), %zmm7
	vpxord	-1968(%rbp), %zmm5, %zmm5
	vpternlogd	$150, -944(%rbp), %zmm3, %zmm4
	vmovdqa32	-1904(%rbp), %zmm3
	vpternlogd	$150, %zmm14, %zmm16, %zmm5
	vpternlogd	$150, %zmm4, %zmm2, %zmm3
	vmovdqa32	%zmm10, %zmm2
	vmovdqa	-640(%rbp), %xmm4
	vmovdqa	-656(%rbp), %xmm10
	vextracti32x4	$3, %zmm5, %xmm16
	vextracti32x4	$2, %zmm5, %xmm11
	vpternlogd	$150, -1072(%rbp), %zmm7, %zmm2
	vmovdqa32	-1264(%rbp), %zmm7
	vpternlogd	$150, %zmm2, %zmm9, %zmm1
	vmovdqa32	%zmm8, %zmm2
	vextracti32x4	$1, %zmm5, %xmm14
	vpternlogd	$150, -816(%rbp), %zmm7, %zmm2
	vpxorq	%xmm11, %xmm16, %xmm16
	vmovdqa32	-1712(%rbp), %zmm7
	vpxorq	%xmm5, %xmm14, %xmm14
	vpternlogd	$150, %zmm2, %zmm7, %zmm0
	vpunpckhqdq	%xmm4, %xmm4, %xmm7
	vpxord	%zmm6, %zmm0, %zmm0
	vpternlogd	$150, %zmm3, %zmm1, %zmm0
	vpunpcklqdq	%xmm4, %xmm4, %xmm1
	vpclmulqdq	$0, %xmm10, %xmm4, %xmm3
	vpxorq	%xmm7, %xmm1, %xmm1
	vpclmulqdq	$17, %xmm10, %xmm4, %xmm4
	vextracti32x4	$3, %zmm0, %xmm8
	vextracti32x4	$1, %zmm0, %xmm6
	vextracti32x4	$2, %zmm0, %xmm2
	vpclmulqdq	$0, -672(%rbp), %xmm1, %xmm1
	vpternlogq	$150, %xmm3, %xmm4, %xmm1
	vpternlogq	$150, %xmm4, %xmm8, %xmm2
	vpslldq	$8, %xmm1, %xmm7
	vpsrldq	$8, %xmm1, %xmm1
	vpternlogq	$150, %xmm6, %xmm0, %xmm1
	vpxorq	%xmm7, %xmm3, %xmm3
	vpxorq	%xmm1, %xmm2, %xmm2
	vpextrq	$1, %xmm2, %rsi
	vmovq	%xmm2, %rdi
	movq	%rsi, %rcx
	movq	%rsi, %r10
	shrq	$63, %rcx
	shrq	$62, %r10
	xorq	%r10, %rcx
	xorq	%rdi, %rcx
	movq	%rsi, %rdi
	shrq	$57, %rdi
	xorq	%rdi, %rcx
	vmovq	%rcx, %xmm6
	vpinsrq	$1, %rsi, %xmm6, %xmm0
	vpsrlq	$57, %xmm0, %xmm1
	vpsllq	$7, %xmm0, %xmm6
	vpslldq	$8, %xmm1, %xmm1
	vpsrlq	$62, %xmm0, %xmm4
	vpsrlq	$63, %xmm0, %xmm2
	vpslldq	$8, %xmm4, %xmm4
	vpternlogq	$30, %xmm6, %xmm1, %xmm16
	vpsllq	$2, %xmm0, %xmm9
	vpslldq	$8, %xmm2, %xmm2
	vpxorq	%xmm0, %xmm16, %xmm16
	vpsllq	$1, %xmm0, %xmm8
	vpternlogq	$30, %xmm9, %xmm4, %xmm14
	vpternlogq	$30, %xmm8, %xmm2, %xmm3
	vpternlogq	$150, %xmm14, %xmm3, %xmm16
	vmovdqa64	%xmm16, -640(%rbp)
	cmpq	%rax, %r11
	jne	.L67
# LLVM-MCA-END boucle_L67
	salq	$3, %r8
	leaq	-624(%rbp), %rax
	leaq	-616(%rbp), %rdi
	vmovdqa	-688(%rbp), %xmm13
	vmovdqa	-3072(%rbp), %xmm14
	movl	$56, %ecx
	movl	$32768, %esi
	vmovdqa	-3088(%rbp), %xmm15
	.p2align 5
	.p2align 4
	.p2align 3
.L68:
	movq	%r8, %rdx
	addq	$1, %rax
	shrq	%cl, %rdx
	movb	%dl, -1(%rax)
	movq	%rsi, %rdx
	shrq	%cl, %rdx
	subl	$8, %ecx
	movb	%dl, 7(%rax)
	cmpq	%rdi, %rax
	jne	.L68
	vmovdqa	-624(%rbp), %xmm0
	movl	$252645135, %eax
	vpbroadcastd	%eax, %xmm9
	movl	$-252645136, %eax
	vpandq	%xmm9, %xmm0, %xmm1
	vpsrlw	$4, %xmm0, %xmm0
	vpbroadcastd	%eax, %xmm10
	vpshufb	%xmm1, %xmm15, %xmm1
	vpandq	%xmm9, %xmm0, %xmm0
	vpshufb	%xmm0, %xmm15, %xmm0
	vpsllw	$4, %xmm1, %xmm1
	vpternlogq	$248, %xmm1, %xmm10, %xmm0
	vmovdqa	%xmm14, %xmm1
	vpxorq	-640(%rbp), %xmm0, %xmm0
	call	gfmul
	vpandq	%xmm9, %xmm0, %xmm1
	vpsrlw	$4, %xmm0, %xmm0
	vpandq	%xmm9, %xmm0, %xmm0
	vpshufb	%xmm1, %xmm15, %xmm1
	vpshufb	%xmm0, %xmm15, %xmm24
	vpsllw	$4, %xmm1, %xmm0
	vpternlogq	$248, %xmm0, %xmm10, %xmm24
	vpxorq	%xmm13, %xmm24, %xmm24
	vmovdqu64	%xmm24, (%r9)
	vzeroupper
	addq	$3096, %rsp
	popq	%rbx
	popq	%r10
	.cfi_remember_state
	.cfi_def_cfa 10, 0
	popq	%r14
	popq	%rbp
	leaq	-8(%r10), %rsp
	.cfi_def_cfa 7, 8
	ret
.L58:
	.cfi_restore_state
	testq	%r8, %r8
	jne	.L85
	vmovdqa	.LC2(%rip), %xmm15
	vpxor	%xmm7, %xmm7, %xmm7
	vmovdqa	%xmm7, -640(%rbp)
	jmp	.L59
	.p2align 4,,10
	.p2align 3
.L85:
	vpxor	%xmm0, %xmm0, %xmm0
	leaq	-576(%rbp), %rcx
	movq	%rax, %rdx
	vmovdqa	%xmm0, -576(%rbp)
	movq	%rcx, %rsi
	cmpl	$8, %r8d
	jnb	.L86
.L60:
	xorl	%eax, %eax
	testb	$4, %r8b
	je	.L63
	movl	(%rdx), %eax
	movl	%eax, (%rsi)
	movl	$4, %eax
.L63:
	testb	$2, %r8b
	je	.L64
	movzwl	(%rdx,%rax), %ecx
	movw	%cx, (%rsi,%rax)
	addq	$2, %rax
.L64:
	testb	$1, %r8b
	je	.L65
	movzbl	(%rdx,%rax), %edx
	movb	%dl, (%rsi,%rax)
.L65:
	vmovdqa	-576(%rbp), %xmm0
	jmp	.L84
	.p2align 4,,10
	.p2align 3
.L86:
	movl	%r8d, %ebx
	xorl	%edx, %edx
	andl	$-8, %ebx
.L61:
	movl	%edx, %esi
	addl	$8, %edx
	movq	(%rax,%rsi), %r14
	movq	%r14, (%rcx,%rsi)
	cmpl	%ebx, %edx
	jb	.L61
	leaq	(%rcx,%rdx), %rsi
	addq	%rax, %rdx
	jmp	.L60
	.cfi_endproc
.LFE6939:
	.size	couloir_msg, .-couloir_msg
	.section	.rodata.str1.1,"aMS",@progbits,1
.LC23:
	.string	"VERT"
.LC24:
	.string	"ROUGE"
	.section	.rodata.str1.8,"aMS",@progbits,1
	.align 8
.LC25:
	.string	"REFUS\303\211 au premier vecteur (VERT)"
	.section	.rodata.str1.1
.LC26:
	.string	"PAS REFUS\303\211 (!)"
	.section	.rodata.str1.8
	.align 8
.LC28:
	.string	"usage : %s --kat | --roundtrip | --negatif-mutant | --session-vert | --mesure-evp [p] | --mesure [p]\n"
	.section	.rodata.str1.1
.LC29:
	.string	"--kat"
.LC30:
	.string	"r"
	.section	.rodata.str1.8
	.align 8
.LC31:
	.string	"atelier-w29vaes512/vecteurs-dores-nist.json"
	.section	.rodata.str1.1
.LC32:
	.string	"vecteurs-dores-nist.json"
.LC33:
	.string	"vecteurs CAVP"
.LC34:
	.string	"\"%64[0-9a-fA-F]\""
.LC35:
	.string	"\"IV\""
.LC36:
	.string	"\"%24[0-9a-fA-F]\""
.LC37:
	.string	"\"PT\""
.LC38:
	.string	"\"%128[0-9a-fA-F]\""
.LC39:
	.string	"\"AAD\""
.LC40:
	.string	"\"Tag\""
.LC41:
	.string	"\"%32[0-9a-fA-F]\""
.LC50:
	.string	"vecteur %d : DIVERGE\n"
.LC51:
	.string	"\"Key\""
	.section	.rodata.str1.8
	.align 8
.LC52:
	.string	"PORTE CAVP : %d/%d verts (octet pour octet, tag compris)\n"
	.section	.rodata.str1.1
.LC53:
	.string	"--roundtrip"
	.section	.rodata.str1.8
	.align 8
.LC62:
	.string	"ROUND-TRIP : chiffre\342\206\222EVP d\303\251chiffr\303\251 %s \302\267 tag v\303\251rifi\303\251 %s\n"
	.section	.rodata.str1.1
.LC63:
	.string	"--negatif-mutant"
.LC64:
	.string	"N\303\211GATIF MUTANT : %s\n"
.LC65:
	.string	"--session-vert"
	.section	.rodata.str1.8
	.align 8
.LC67:
	.string	"SESSION : la convention recoup\303\251e octet pour octet %s\n"
	.section	.rodata.str1.1
.LC68:
	.string	"--mesure-evp"
.LC72:
	.string	"MESURE-EVP par-appel %.1f ns\n"
	.section	.rodata.str1.8
	.align 8
.LC73:
	.string	"MESURE-EVP contexte-pos\303\251 %.1f ns\n"
	.section	.rodata.str1.1
.LC74:
	.string	"--mesure"
	.section	.rodata.str1.8
	.align 8
.LC75:
	.string	"MESURE-C   par-appel %.1f ns \302\267 contexte-pos\303\251 %.1f ns\n"
	.section	.text.unlikely,"ax",@progbits
.LCOLDB81:
	.section	.text.startup,"ax",@progbits
.LHOTB81:
	.p2align 4
	.globl	main
	.type	main, @function
main:
.LFB6944:
	.cfi_startproc
	leaq	8(%rsp), %r10
	.cfi_def_cfa 10, 0
	andq	$-64, %rsp
	pushq	-8(%r10)
	pushq	%rbp
	movq	%rsp, %rbp
	.cfi_escape 0x10,0x6,0x2,0x76,0
	pushq	%r15
	pushq	%r14
	pushq	%r13
	pushq	%r12
	.cfi_escape 0x10,0xf,0x2,0x76,0x78
	.cfi_escape 0x10,0xe,0x2,0x76,0x70
	.cfi_escape 0x10,0xd,0x2,0x76,0x68
	.cfi_escape 0x10,0xc,0x2,0x76,0x60
	movq	%rsi, %r12
	pushq	%r10
	.cfi_escape 0xf,0x3,0x76,0x58,0x6
	pushq	%rbx
	subq	$84288, %rsp
	.cfi_escape 0x10,0x3,0x2,0x76,0x50
	cmpl	$1, %edi
	jle	.L216
	movq	8(%rsi), %r13
	movl	%edi, %ebx
	leaq	.LC29(%rip), %rsi
	movq	%r13, %rdi
	call	strcmp@PLT
	testl	%eax, %eax
	je	.L217
	leaq	.LC53(%rip), %rsi
	movq	%r13, %rdi
	call	strcmp@PLT
	testl	%eax, %eax
	je	.L218
	leaq	.LC63(%rip), %rsi
	movq	%r13, %rdi
	call	strcmp@PLT
	testl	%eax, %eax
	je	.L219
	leaq	.LC65(%rip), %rsi
	movq	%r13, %rdi
	call	strcmp@PLT
	movl	%eax, %r15d
	testl	%eax, %eax
	je	.L220
	leaq	.LC68(%rip), %rsi
	movq	%r13, %rdi
	call	strcmp@PLT
	movl	%eax, %r9d
	testl	%eax, %eax
	je	.L221
	leaq	.LC74(%rip), %rsi
	movq	%r13, %rdi
	call	strcmp@PLT
	movl	%eax, %r10d
	testl	%eax, %eax
	jne	.L89
	movl	$20, %r13d
	cmpl	$2, %ebx
	jne	.L222
.L150:
	vmovdqa	.LC69(%rip), %ymm0
	leaq	-83952(%rbp), %r14
	movl	$7, %eax
	movq	%r14, %rdx
	vmovdqa	%ymm0, -81968(%rbp)
	.p2align 4
	.p2align 4
	.p2align 3
.L151:
	movb	%al, (%rdx)
	addl	$13, %eax
	addq	$1, %rdx
	cmpb	$-93, %al
	jne	.L151
	movl	$16, %edx
	leaq	-69680(%rbp), %r12
	vmovdqa32	.LC22(%rip), %zmm3
	vmovdqa64	.LC59(%rip), %zmm5
	vpbroadcastd	%edx, %zmm9
	movl	$64, %edx
	movq	%r12, %rax
	vpbroadcastd	%edx, %zmm8
	movl	$32, %edx
	leaq	-65584(%rbp), %r15
	vpbroadcastd	%edx, %zmm7
	movl	$48, %edx
	vpbroadcastd	%edx, %zmm6
	movl	$-16, %edx
	vpbroadcastb	%edx, %zmm4
	.p2align 4
	.p2align 3
.L152:
	vmovdqa32	%zmm3, %zmm2
	vpaddd	%zmm9, %zmm3, %zmm1
	addq	$64, %rax
	vmovdqa64	%zmm2, %zmm0
	vpaddd	%zmm8, %zmm3, %zmm3
	vpermt2w	%zmm1, %zmm5, %zmm0
	vpaddd	%zmm7, %zmm2, %zmm1
	vpaddd	%zmm6, %zmm2, %zmm2
	vpermt2w	%zmm2, %zmm5, %zmm1
	vpmovwb	%zmm0, %ymm0
	vpmovwb	%zmm1, %ymm1
	vinserti64x4	$0x1, %ymm1, %zmm0, %zmm0
	vpsllw	$4, %zmm0, %zmm1
	vpandq	%zmm1, %zmm4, %zmm1
	vpaddb	%zmm0, %zmm1, %zmm0
	vmovdqa64	%zmm0, -64(%rax)
	cmpq	%r15, %rax
	jne	.L152
	leaq	-77872(%rbp), %rax
	leaq	-81968(%rbp), %rsi
	movl	%r10d, -84216(%rbp)
	movq	%r14, %rdx
	movq	%rax, -84232(%rbp)
	movq	%rax, %rdi
	movq	%rsi, -84224(%rbp)
	vzeroupper
	call	couloir_init
	movl	-84216(%rbp), %r10d
	xorl	%ebx, %ebx
	leaq	-73776(%rbp), %rax
	movq	%r12, -84216(%rbp)
	movl	%ebx, %r12d
	movl	%r10d, -84240(%rbp)
	movq	%rax, %rbx
	jmp	.L153
.L154:
	movq	-84224(%rbp), %rsi
	movq	%r14, %rdx
	movq	%rbx, %rdi
	addl	$1, %r12d
	call	couloir_init
	xorl	%r8d, %r8d
	xorl	%ecx, %ecx
	movq	%r15, %rdx
	movq	-84216(%rbp), %rsi
	leaq	-83824(%rbp), %r9
	call	couloir_msg
.L153:
	cmpl	%r13d, %r12d
	jl	.L154
	movl	-84240(%rbp), %r10d
	xorl	%r11d, %r11d
	movq	%r14, -84240(%rbp)
	movq	-84216(%rbp), %r12
	movl	%r11d, %r14d
	movq	$0x000000000, -84216(%rbp)
	movl	%r10d, -84248(%rbp)
	jmp	.L155
.L156:
#APP
# 34 "../atelier-w29vaes512/couloir_vaes512.c" 1
	rdtscp
# 0 "" 2
#NO_APP
	movl	$1, %edi
	leaq	-83696(%rbp), %rsi
	addl	$1, %r14d
	call	clock_gettime@PLT
	movq	-84240(%rbp), %rdx
	movq	-84224(%rbp), %rsi
	leaq	-73776(%rbp), %rdi
	call	couloir_init
	xorl	%r8d, %r8d
	xorl	%ecx, %ecx
	movq	%r15, %rdx
	leaq	-83824(%rbp), %r9
	movq	%r12, %rsi
	call	couloir_msg
	leaq	-83504(%rbp), %rsi
	movl	$1, %edi
	call	clock_gettime@PLT
	vxorpd	%xmm7, %xmm7, %xmm7
	movq	-83504(%rbp), %rax
	subq	-83696(%rbp), %rax
	vcvtsi2sdq	%rax, %xmm7, %xmm0
	movq	-83496(%rbp), %rax
	subq	-83688(%rbp), %rax
	vcvtsi2sdq	%rax, %xmm7, %xmm1
	vfmadd132sd	.LC71(%rip), %xmm1, %xmm0
	vaddsd	-84216(%rbp), %xmm0, %xmm6
	vmovsd	%xmm6, -84216(%rbp)
.L155:
	cmpl	%r13d, %r14d
	jl	.L156
	movl	-84248(%rbp), %r10d
	vxorpd	%xmm1, %xmm1, %xmm1
	movl	%r10d, %r14d
	jmp	.L157
.L158:
	vmovsd	%xmm1, -84224(%rbp)
#APP
# 34 "../atelier-w29vaes512/couloir_vaes512.c" 1
	rdtscp
# 0 "" 2
#NO_APP
	movl	$1, %edi
	leaq	-83504(%rbp), %rsi
	addl	$1, %r14d
	call	clock_gettime@PLT
	xorl	%r8d, %r8d
	xorl	%ecx, %ecx
	movq	%r15, %rdx
	movq	-84232(%rbp), %rdi
	leaq	-83824(%rbp), %r9
	movq	%r12, %rsi
	call	couloir_msg
	leaq	-73776(%rbp), %rsi
	movl	$1, %edi
	call	clock_gettime@PLT
	vxorpd	%xmm7, %xmm7, %xmm7
	movq	-73776(%rbp), %rax
	subq	-83504(%rbp), %rax
	vmovsd	-84224(%rbp), %xmm1
	vcvtsi2sdq	%rax, %xmm7, %xmm0
	movq	-73768(%rbp), %rax
	subq	-83496(%rbp), %rax
	vcvtsi2sdq	%rax, %xmm7, %xmm2
	vfmadd132sd	.LC71(%rip), %xmm2, %xmm0
	vaddsd	%xmm0, %xmm1, %xmm1
.L157:
	cmpl	%r13d, %r14d
	jl	.L158
	vxorpd	%xmm7, %xmm7, %xmm7
	leaq	.LC75(%rip), %rdi
	movl	$2, %eax
	vmovsd	-84216(%rbp), %xmm5
	vcvtsi2sdl	%r13d, %xmm7, %xmm0
	vdivsd	%xmm0, %xmm5, %xmm2
	vdivsd	%xmm0, %xmm1, %xmm1
	vmovapd	%xmm2, %xmm0
	call	printf@PLT
	xorl	%eax, %eax
	jmp	.L87
.L218:
	vmovdqa	.LC54(%rip), %ymm0
	leaq	-83696(%rbp), %r10
	movl	$5, %eax
	movq	%r10, %rdx
	vmovdqa	%ymm0, -81968(%rbp)
	.p2align 4
	.p2align 4
	.p2align 3
.L125:
	movb	%al, (%rdx)
	addl	$3, %eax
	addq	$1, %rdx
	cmpb	$41, %al
	jne	.L125
	movl	$16, %eax
	leaq	-73776(%rbp), %r14
	vmovdqa32	.LC22(%rip), %zmm4
	vmovdqa64	.LC59(%rip), %zmm5
	vpbroadcastd	%eax, %zmm12
	movl	$32, %eax
	movq	%r14, %rbx
	vpbroadcastd	%eax, %zmm11
	movl	$48, %eax
	leaq	-69680(%rbp), %r12
	vpbroadcastd	%eax, %zmm10
	movl	$64, %eax
	vpbroadcastd	%eax, %zmm9
	movl	$9363, %eax
	vpbroadcastw	%eax, %zmm7
	movl	$-32, %eax
	vpbroadcastb	%eax, %zmm8
	.p2align 4
	.p2align 3
.L126:
	vpaddd	%zmm12, %zmm4, %zmm2
	vmovdqa32	%zmm4, %zmm1
	vpaddd	%zmm10, %zmm4, %zmm0
	addq	$64, %rbx
	vpermt2w	%zmm2, %zmm5, %zmm1
	vpaddd	%zmm11, %zmm4, %zmm3
	vpaddd	%zmm9, %zmm4, %zmm4
	vpmulhuw	%zmm7, %zmm1, %zmm2
	vpermt2w	%zmm0, %zmm5, %zmm3
	vpmulhuw	%zmm7, %zmm3, %zmm6
	vpsubw	%zmm2, %zmm1, %zmm0
	vpmovwb	%zmm1, %ymm1
	vpsrlw	$1, %zmm0, %zmm0
	vpaddw	%zmm2, %zmm0, %zmm0
	vpsubw	%zmm6, %zmm3, %zmm2
	vpmovwb	%zmm3, %ymm3
	vpsrlw	$1, %zmm2, %zmm2
	vpsrlw	$2, %zmm0, %zmm0
	vinserti64x4	$0x1, %ymm3, %zmm1, %zmm1
	vpaddw	%zmm6, %zmm2, %zmm2
	vpmovwb	%zmm0, %ymm0
	vpsrlw	$2, %zmm2, %zmm2
	vpmovwb	%zmm2, %ymm2
	vinserti64x4	$0x1, %ymm2, %zmm0, %zmm0
	vpsllw	$5, %zmm1, %zmm2
	vpandq	%zmm2, %zmm8, %zmm2
	vpsubb	%zmm1, %zmm2, %zmm1
	vpaddb	%zmm1, %zmm0, %zmm0
	vmovdqa64	%zmm0, -64(%rbx)
	cmpq	%r12, %rbx
	jne	.L126
	movq	%r10, -84224(%rbp)
	leaq	-81968(%rbp), %r13
	movq	%r10, %rdx
	leaq	-77872(%rbp), %rdi
	movq	%r13, %rsi
	leaq	-83824(%rbp), %r15
	vzeroupper
	call	couloir_init
	xorl	%r8d, %r8d
	movq	%rbx, %rdx
	leaq	-83504(%rbp), %r9
	xorl	%ecx, %ecx
	movq	%r14, %rsi
	movq	%r9, -84216(%rbp)
	call	couloir_msg
	call	EVP_CIPHER_CTX_new@PLT
	xorl	%esi, %esi
	xorl	%ecx, %ecx
	movl	$12, %edx
	movq	%rax, %rdi
	movl	%esi, -83824(%rbp)
	movl	$9, %esi
	movq	%rax, %r12
	call	EVP_CIPHER_CTX_ctrl@PLT
	call	EVP_aes_256_gcm@PLT
	movq	%r13, %rcx
	xorl	%edx, %edx
	movq	%r12, %rdi
	movq	-84224(%rbp), %r8
	leaq	-65584(%rbp), %r13
	movq	%rax, %rsi
	call	EVP_DecryptInit_ex@PLT
	movq	%rbx, %rcx
	movq	%r13, %rsi
	movq	%r15, %rdx
	movl	$4096, %r8d
	movq	%r12, %rdi
	call	EVP_DecryptUpdate@PLT
	movq	-84216(%rbp), %rcx
	movl	$16, %edx
	movq	%r12, %rdi
	movl	$17, %esi
	call	EVP_CIPHER_CTX_ctrl@PLT
	movslq	-83824(%rbp), %rsi
	movq	%r15, %rdx
	movq	%r12, %rdi
	addq	%r13, %rsi
	call	EVP_DecryptFinal_ex@PLT
	movl	$4096, %edx
	movq	%r13, %rsi
	movq	%r14, %rdi
	movl	%eax, %ebx
	call	memcmp@PLT
	movq	%r12, %rdi
	movl	%eax, %r13d
	call	EVP_CIPHER_CTX_free@PLT
	leaq	.LC24(%rip), %rdx
	cmpl	$1, %ebx
	je	.L223
.L127:
	leaq	.LC24(%rip), %rsi
	testl	%r13d, %r13d
	je	.L224
.L128:
	xorl	%eax, %eax
	leaq	.LC62(%rip), %rdi
	call	printf@PLT
	testl	%r13d, %r13d
	setne	%al
	subl	$1, %ebx
	setne	%dl
	orl	%edx, %eax
	movzbl	%al, %eax
.L87:
	leaq	-48(%rbp), %rsp
	popq	%rbx
	popq	%r10
	.cfi_remember_state
	.cfi_def_cfa 10, 0
	popq	%r12
	popq	%r13
	popq	%r14
	popq	%r15
	popq	%rbp
	leaq	-8(%r10), %rsp
	.cfi_def_cfa 7, 8
	ret
.L224:
	.cfi_restore_state
	leaq	.LC23(%rip), %rsi
	jmp	.L128
.L223:
	leaq	.LC23(%rip), %rdx
	jmp	.L127
.L221:
	movl	$20, %r13d
	cmpl	$2, %ebx
	jne	.L225
.L137:
	vmovdqa	.LC69(%rip), %ymm0
	leaq	-83696(%rbp), %r10
	movl	$7, %eax
	movq	%r10, %rdx
	vmovdqa	%ymm0, -73776(%rbp)
	.p2align 4
	.p2align 4
	.p2align 3
.L138:
	movb	%al, (%rdx)
	addl	$13, %eax
	addq	$1, %rdx
	cmpb	$-93, %al
	jne	.L138
	movl	$16, %edx
	leaq	-69680(%rbp), %r12
	vmovdqa32	.LC22(%rip), %zmm3
	vmovdqa64	.LC59(%rip), %zmm5
	vpbroadcastd	%edx, %zmm9
	movl	$64, %edx
	movq	%r12, %rax
	vpbroadcastd	%edx, %zmm8
	movl	$32, %edx
	leaq	-65584(%rbp), %r15
	vpbroadcastd	%edx, %zmm7
	movl	$48, %edx
	vpbroadcastd	%edx, %zmm6
	movl	$-16, %edx
	vpbroadcastb	%edx, %zmm4
	.p2align 4
	.p2align 3
.L139:
	vmovdqa32	%zmm3, %zmm2
	vpaddd	%zmm9, %zmm3, %zmm1
	addq	$64, %rax
	vmovdqa64	%zmm2, %zmm0
	vpaddd	%zmm8, %zmm3, %zmm3
	vpermt2w	%zmm1, %zmm5, %zmm0
	vpaddd	%zmm7, %zmm2, %zmm1
	vpaddd	%zmm6, %zmm2, %zmm2
	vpermt2w	%zmm2, %zmm5, %zmm1
	vpmovwb	%zmm0, %ymm0
	vpmovwb	%zmm1, %ymm1
	vinserti64x4	$0x1, %ymm1, %zmm0, %zmm0
	vpsllw	$4, %zmm0, %zmm1
	vpandq	%zmm1, %zmm4, %zmm1
	vpaddb	%zmm0, %zmm1, %zmm0
	vmovdqa64	%zmm0, -64(%rax)
	cmpq	%r15, %rax
	jne	.L139
	movl	%r9d, -84232(%rbp)
	leaq	-83504(%rbp), %rax
	xorl	%ebx, %ebx
	movq	%r15, %r9
	movq	%r10, -84224(%rbp)
	leaq	-73776(%rbp), %r14
	movq	%rax, %r15
	vzeroupper
	jmp	.L140
.L141:
	pushq	%rdi
	movq	-84224(%rbp), %rsi
	xorl	%r8d, %r8d
	xorl	%ecx, %ecx
	pushq	%r15
	movq	%r12, %rdx
	movq	%r14, %rdi
	addl	$1, %ebx
	movq	%r9, -84216(%rbp)
	call	kat_evp.constprop.0
	popq	%r8
	popq	%r9
	movq	-84216(%rbp), %r9
.L140:
	cmpl	%r13d, %ebx
	jl	.L141
	movq	%r9, %r15
	xorl	%ebx, %ebx
	vxorpd	%xmm2, %xmm2, %xmm2
	jmp	.L142
.L143:
	leaq	-81968(%rbp), %rsi
	movl	$1, %edi
	addl	$1, %ebx
	vmovsd	%xmm2, -84216(%rbp)
	call	clock_gettime@PLT
	xorl	%ecx, %ecx
	movq	%r15, %r9
	xorl	%r8d, %r8d
	leaq	-83504(%rbp), %rax
	pushq	%rdx
	movq	%r14, %rdi
	movq	%r12, %rdx
	pushq	%rax
	movq	-84224(%rbp), %rsi
	call	kat_evp.constprop.0
	leaq	-77872(%rbp), %rsi
	movl	$1, %edi
	call	clock_gettime@PLT
	vxorpd	%xmm7, %xmm7, %xmm7
	movq	-77872(%rbp), %rax
	popq	%rcx
	subq	-81968(%rbp), %rax
	popq	%rsi
	vmovsd	-84216(%rbp), %xmm2
	vcvtsi2sdq	%rax, %xmm7, %xmm0
	movq	-77864(%rbp), %rax
	subq	-81960(%rbp), %rax
	vcvtsi2sdq	%rax, %xmm7, %xmm1
	vfmadd132sd	.LC71(%rip), %xmm1, %xmm0
	vaddsd	%xmm0, %xmm2, %xmm2
.L142:
	cmpl	%r13d, %ebx
	jl	.L143
	vxorpd	%xmm6, %xmm6, %xmm6
	movl	-84232(%rbp), %r9d
	movq	-84224(%rbp), %r10
	leaq	.LC72(%rip), %rdi
	vcvtsi2sdl	%r13d, %xmm6, %xmm0
	movl	$1, %eax
	movl	%r9d, -84240(%rbp)
	movq	%r10, -84216(%rbp)
	vmovsd	%xmm0, -84232(%rbp)
	vdivsd	%xmm0, %xmm2, %xmm0
	call	printf@PLT
	call	EVP_CIPHER_CTX_new@PLT
	xorl	%ecx, %ecx
	movl	$12, %edx
	movl	$9, %esi
	movq	%rax, %rbx
	xorl	%eax, %eax
	movq	%rbx, %rdi
	movl	%eax, -83824(%rbp)
	call	EVP_CIPHER_CTX_ctrl@PLT
	call	EVP_aes_256_gcm@PLT
	movq	%r14, %rcx
	xorl	%edx, %edx
	movq	%rbx, %rdi
	movq	-84216(%rbp), %r8
	movq	%rax, %rsi
	xorl	%r14d, %r14d
	call	EVP_EncryptInit_ex@PLT
	movl	-84240(%rbp), %r9d
	leaq	-83824(%rbp), %rax
	movq	%r12, -84216(%rbp)
	movl	%r14d, %r12d
	movq	%rax, %r14
	movl	%r9d, -84224(%rbp)
	jmp	.L144
.L145:
	movq	-84216(%rbp), %rcx
	movq	%r14, %rdx
	movq	%r15, %rsi
	movq	%rbx, %rdi
	movl	$4096, %r8d
	addl	$1, %r12d
	call	EVP_EncryptUpdate@PLT
	movslq	-83824(%rbp), %rsi
	movq	%r14, %rdx
	movq	%rbx, %rdi
	addq	%r15, %rsi
	call	EVP_EncryptFinal_ex@PLT
	leaq	-83504(%rbp), %rcx
	movl	$16, %edx
	movq	%rbx, %rdi
	movl	$16, %esi
	call	EVP_CIPHER_CTX_ctrl@PLT
.L144:
	cmpl	%r13d, %r12d
	jl	.L145
	movl	-84224(%rbp), %r9d
	movq	-84216(%rbp), %r12
	movq	$0x000000000, -84216(%rbp)
	movq	%r12, -84224(%rbp)
	movl	%r9d, %r14d
	jmp	.L146
.L147:
	leaq	-81968(%rbp), %rsi
	movl	$1, %edi
	leaq	-83824(%rbp), %r12
	addl	$1, %r14d
	call	clock_gettime@PLT
	movq	%r12, %rdx
	movq	%r15, %rsi
	movq	%rbx, %rdi
	movq	-84224(%rbp), %rcx
	movl	$4096, %r8d
	call	EVP_EncryptUpdate@PLT
	movslq	-83824(%rbp), %rsi
	movq	%r12, %rdx
	movq	%rbx, %rdi
	addq	%r15, %rsi
	call	EVP_EncryptFinal_ex@PLT
	leaq	-83504(%rbp), %rcx
	movl	$16, %edx
	movq	%rbx, %rdi
	movl	$16, %esi
	call	EVP_CIPHER_CTX_ctrl@PLT
	leaq	-77872(%rbp), %rsi
	movl	$1, %edi
	call	clock_gettime@PLT
	vxorpd	%xmm7, %xmm7, %xmm7
	movq	-77872(%rbp), %rax
	subq	-81968(%rbp), %rax
	vcvtsi2sdq	%rax, %xmm7, %xmm0
	movq	-77864(%rbp), %rax
	subq	-81960(%rbp), %rax
	vcvtsi2sdq	%rax, %xmm7, %xmm1
	vfmadd132sd	.LC71(%rip), %xmm1, %xmm0
	vaddsd	-84216(%rbp), %xmm0, %xmm6
	vmovsd	%xmm6, -84216(%rbp)
.L146:
	cmpl	%r13d, %r14d
	jl	.L147
	movq	%rbx, %rdi
	call	EVP_CIPHER_CTX_free@PLT
	leaq	.LC73(%rip), %rdi
	movl	$1, %eax
	vmovsd	-84216(%rbp), %xmm7
	vdivsd	-84232(%rbp), %xmm7, %xmm0
	call	printf@PLT
	xorl	%eax, %eax
	jmp	.L87
.L217:
	leaq	.LC30(%rip), %rbx
	leaq	.LC31(%rip), %rdi
	movl	%eax, -84216(%rbp)
	movq	%rbx, %rsi
	call	fopen@PLT
	movl	-84216(%rbp), %r8d
	testq	%rax, %rax
	movq	%rax, %r12
	je	.L226
.L91:
	leaq	-65584(%rbp), %rbx
	movq	%r12, %rcx
	movl	$65535, %edx
	movl	$1, %esi
	movq	%rbx, %rdi
	movl	%r8d, -84224(%rbp)
	call	fread@PLT
	movq	%r12, %rdi
	movb	$0, -65584(%rbp,%rax)
	call	fclose@PLT
	xorl	%r9d, %r9d
	movl	$16711935, %eax
	movq	%rbx, %rdi
	movl	-84224(%rbp), %r8d
	movl	%r9d, -84216(%rbp)
	vpbroadcastd	%eax, %ymm5
	vmovdqa	%ymm5, -84304(%rbp)
	movl	%r8d, -84252(%rbp)
	vzeroupper
	.p2align 4
	.p2align 3
.L93:
	leaq	.LC51(%rip), %rsi
	call	strstr@PLT
	movq	%rax, %rbx
	testq	%rax, %rax
	je	.L227
	movb	$0, -83888(%rbp)
	vpxor	%xmm0, %xmm0, %xmm0
	leaq	6(%rbx), %rdi
	xorl	%eax, %eax
	movb	$0, -83568(%rbp)
	vpxor	%xmm1, %xmm1, %xmm1
	leaq	-83952(%rbp), %rdx
	leaq	.LC34(%rip), %rsi
	movb	$0, -83968(%rbp)
	vmovdqa	%xmm1, -84144(%rbp)
	vmovdqa64	%zmm0, -83952(%rbp)
	vmovdqu	%xmm1, -84135(%rbp)
	vmovdqa64	%zmm0, -83696(%rbp)
	vmovdqa64	%zmm0, -83632(%rbp)
	vmovdqu	%ymm0, -84000(%rbp)
	vzeroupper
	call	__isoc99_sscanf@PLT
	movq	%rbx, %rdi
	xorl	%r14d, %r14d
	leaq	.LC35(%rip), %rsi
	call	strstr@PLT
	leaq	-84144(%rbp), %rdx
	leaq	.LC36(%rip), %rsi
	leaq	5(%rax), %rdi
	xorl	%eax, %eax
	call	__isoc99_sscanf@PLT
	leaq	.LC37(%rip), %rsi
	movq	%rbx, %rdi
	call	strstr@PLT
	testq	%rax, %rax
	je	.L94
	leaq	-83696(%rbp), %r12
	leaq	5(%rax), %rdi
	xorl	%eax, %eax
	movq	%r12, %rdx
	leaq	.LC38(%rip), %rsi
	call	__isoc99_sscanf@PLT
	movq	%r12, %rdi
	call	strlen@PLT
	shrq	%rax
	movq	%rax, %r14
.L94:
	movq	%rbx, %rdi
	leaq	.LC39(%rip), %rsi
	call	strstr@PLT
	movq	%rbx, %rdi
	leaq	.LC40(%rip), %rsi
	movq	%rax, %r12
	call	strstr@PLT
	movq	%rax, %rbx
	testq	%r12, %r12
	je	.L160
	cmpq	%rax, %r12
	jnb	.L160
	leaq	-84000(%rbp), %r13
	leaq	6(%r12), %rdi
	xorl	%eax, %eax
	movq	%r13, %rdx
	leaq	.LC41(%rip), %rsi
	call	__isoc99_sscanf@PLT
	movq	%r13, %rdi
	call	strlen@PLT
	shrq	%rax
	movq	%rax, %r12
.L95:
	vmovdqa32	-84304(%rbp), %ymm16
	vpxor	%xmm0, %xmm0, %xmm0
	vmovdqa	-83952(%rbp), %ymm1
	movl	$1616928864, %eax
	vmovdqa	-83920(%rbp), %ymm2
	vpbroadcastd	%eax, %ymm15
	vmovdqa64	%zmm0, -83824(%rbp)
	movl	$1077952576, %eax
	vmovdqa64	%zmm0, -83760(%rbp)
	vpxor	%xmm0, %xmm0, %xmm0
	vpbroadcastd	%eax, %ymm14
	movl	$-48, %eax
	vpandq	%ymm16, %ymm2, %ymm3
	vpsrlw	$8, %ymm2, %ymm2
	vmovdqa	%xmm0, -84192(%rbp)
	vpandq	%ymm16, %ymm1, %ymm0
	vpackuswb	%ymm3, %ymm0, %ymm0
	vpsrlw	$8, %ymm1, %ymm1
	leaq	-84208(%rbp), %r13
	vpermq	$216, %ymm0, %ymm0
	vpackuswb	%ymm2, %ymm1, %ymm1
	movq	%r13, %rsi
	vextracti32x4	$0x1, %ymm0, %xmm3
	vpmovsxbw	%xmm0, %ymm4
	vpermq	$216, %ymm1, %ymm1
	vpmovsxbw	%xmm3, %ymm3
	vpmovsxwd	%xmm4, %ymm8
	vextracti32x4	$0x1, %ymm4, %xmm4
	vpmovsxwd	%xmm3, %ymm6
	vpcmpb	$6, %ymm14, %ymm0, %k2
	vextracti32x4	$0x1, %ymm3, %xmm3
	vpcmpb	$6, %ymm15, %ymm0, %k1
	vpmovsxwd	%xmm4, %ymm4
	vpbroadcastd	%eax, %ymm0
	movl	$-55, %eax
	vpmovsxwd	%xmm3, %ymm3
	vpbroadcastd	%eax, %ymm5
	vpaddd	%ymm0, %ymm8, %ymm2
	movl	$-87, %eax
	vpaddd	%ymm0, %ymm4, %ymm11
	vpaddd	%ymm0, %ymm6, %ymm9
	kshiftrd	$16, %k2, %k3
	vpbroadcastd	%eax, %ymm7
	vpaddd	%ymm0, %ymm3, %ymm10
	vpaddd	%ymm5, %ymm8, %ymm2{%k2}
	kshiftrw	$8, %k2, %k2
	movl	$-252645136, %eax
	vpaddd	%ymm5, %ymm4, %ymm11{%k2}
	vpaddd	%ymm5, %ymm6, %ymm9{%k3}
	kshiftrw	$8, %k3, %k3
	kshiftrd	$16, %k1, %k2
	vpaddd	%ymm5, %ymm3, %ymm10{%k3}
	vpaddd	%ymm7, %ymm8, %ymm2{%k1}
	kshiftrw	$8, %k1, %k1
	vpaddd	%ymm7, %ymm6, %ymm9{%k2}
	vpaddd	%ymm7, %ymm4, %ymm11{%k1}
	kshiftrw	$8, %k2, %k2
	vpmovsxbw	%xmm1, %ymm4
	vpaddd	%ymm7, %ymm3, %ymm10{%k2}
	vextracti32x4	$0x1, %ymm1, %xmm3
	vpmovsxwd	%xmm4, %ymm13
	vpcmpb	$6, %ymm14, %ymm1, %k2
	vpmovsxbw	%xmm3, %ymm3
	vextracti32x4	$0x1, %ymm4, %xmm4
	vpmovsxwd	%xmm3, %ymm12
	vpmovsxwd	%xmm4, %ymm4
	vextracti32x4	$0x1, %ymm3, %xmm3
	vpcmpb	$6, %ymm15, %ymm1, %k1
	vpmovsxwd	%xmm3, %ymm3
	vpaddd	%ymm0, %ymm13, %ymm1
	vpaddd	%ymm0, %ymm4, %ymm8
	vpaddd	%ymm5, %ymm13, %ymm1{%k2}
	kshiftrd	$16, %k2, %k3
	kshiftrw	$8, %k2, %k2
	vpaddd	%ymm0, %ymm12, %ymm6
	vpaddd	%ymm5, %ymm4, %ymm8{%k2}
	vpaddd	%ymm0, %ymm3, %ymm0
	vpaddd	%ymm5, %ymm12, %ymm6{%k3}
	kshiftrw	$8, %k3, %k3
	kshiftrd	$16, %k1, %k2
	vpaddd	%ymm5, %ymm3, %ymm0{%k3}
	vmovdqa	%ymm8, %ymm5
	vpaddd	%ymm7, %ymm13, %ymm1{%k1}
	kshiftrw	$8, %k1, %k1
	vpaddd	%ymm7, %ymm12, %ymm6{%k2}
	vpaddd	%ymm7, %ymm4, %ymm5{%k1}
	kshiftrw	$8, %k2, %k2
	vpaddd	%ymm7, %ymm3, %ymm0{%k2}
	leaq	-84143(%rbp), %rcx
	vmovdqa	.LC48(%rip), %ymm7
	leaq	-84196(%rbp), %rdi
	vmovdqa	%ymm7, %ymm3
	vpermt2w	%ymm11, %ymm7, %ymm2
	vpermt2w	%ymm5, %ymm7, %ymm1
	vpermi2w	%ymm10, %ymm9, %ymm3
	vpandq	%ymm16, %ymm2, %ymm2
	vpandq	%ymm16, %ymm3, %ymm3
	vpackuswb	%ymm3, %ymm2, %ymm2
	vpbroadcastd	%eax, %ymm3
	vpermq	$216, %ymm2, %ymm2
	vpsllw	$4, %ymm2, %ymm2
	vpandq	%ymm2, %ymm3, %ymm3
	vmovdqa	%ymm7, %ymm2
	vpermi2w	%ymm0, %ymm6, %ymm2
	vpandq	%ymm16, %ymm1, %ymm0
	vpandq	%ymm16, %ymm2, %ymm1
	vpackuswb	%ymm1, %ymm0, %ymm0
	vpermq	$216, %ymm0, %ymm0
	vpaddb	%ymm0, %ymm3, %ymm0
	vmovdqa	%ymm0, -84080(%rbp)
	jmp	.L102
	.p2align 4,,10
	.p2align 3
.L229:
	subl	$87, %eax
	movsbl	%r8b, %edx
	cmpb	$96, %r8b
	jle	.L99
.L230:
	subl	$87, %edx
.L100:
	sall	$4, %eax
	addq	$1, %rsi
	addq	$2, %rcx
	addl	%edx, %eax
	movb	%al, -1(%rsi)
	cmpq	%rsi, %rdi
	je	.L228
.L102:
	movsbl	-1(%rcx), %eax
	movzbl	(%rcx), %r8d
	movl	%eax, %edx
	cmpb	$96, %al
	jg	.L229
	leal	-55(%rax), %r9d
	subl	$48, %eax
	cmpb	$65, %dl
	movsbl	%r8b, %edx
	cmovge	%r9d, %eax
	cmpb	$96, %r8b
	jg	.L230
.L99:
	leal	-55(%rdx), %r9d
	subl	$48, %edx
	cmpb	$65, %r8b
	cmovge	%r9d, %edx
	jmp	.L100
	.p2align 4,,10
	.p2align 3
.L228:
	leaq	-83824(%rbp), %r15
	testq	%r14, %r14
	jne	.L231
.L103:
	leaq	-84192(%rbp), %rax
	movq	%rax, -84224(%rbp)
	testq	%r12, %r12
	jne	.L232
.L104:
	xorl	%eax, %eax
	leaq	-81968(%rbp), %rdi
	movl	%r14d, %esi
	movq	%r15, %rdx
	movl	$512, %ecx
	rep stosq
	leaq	-81968(%rbp), %rax
	movq	%rax, %rdi
	cmpl	$8, %r14d
	jnb	.L233
.L105:
	xorl	%ecx, %ecx
	testb	$4, %sil
	je	.L108
	movl	(%rdx), %ecx
	movl	%ecx, (%rdi)
	movl	$4, %ecx
.L108:
	testb	$2, %sil
	je	.L109
	movzwl	(%rdx,%rcx), %r8d
	movw	%r8w, (%rdi,%rcx)
	addq	$2, %rcx
.L109:
	andl	$1, %esi
	je	.L110
	movzbl	(%rdx,%rcx), %edx
	movb	%dl, (%rdi,%rcx)
.L110:
	movq	%rax, -84240(%rbp)
	leaq	-84080(%rbp), %rax
	leaq	-83504(%rbp), %rdi
	movq	%r13, %rdx
	movq	%rax, -84248(%rbp)
	movq	%rax, %rsi
	vzeroupper
	call	couloir_init
	leaq	-77872(%rbp), %rax
	movq	-84224(%rbp), %rcx
	movq	-84240(%rbp), %rsi
	movq	%rax, %rdx
	leaq	-84176(%rbp), %r9
	movq	%r12, %r8
	movq	%rax, -84232(%rbp)
	call	couloir_msg
	xorl	%eax, %eax
	movl	$512, %ecx
	movl	%r14d, %esi
	leaq	-73776(%rbp), %r9
	leaq	-69680(%rbp), %rdx
	movq	%r9, %rdi
	rep stosq
	leaq	-69680(%rbp), %rdi
	movl	$512, %ecx
	rep stosq
	movq	%rdx, %rdi
	movq	%r15, %rax
	cmpl	$8, %r14d
	jnb	.L234
.L111:
	xorl	%ecx, %ecx
	testb	$4, %sil
	je	.L114
	movl	(%rax), %ecx
	movl	%ecx, (%rdi)
	movl	$4, %ecx
.L114:
	testb	$2, %sil
	je	.L115
	movzwl	(%rax,%rcx), %r8d
	movw	%r8w, (%rdi,%rcx)
	addq	$2, %rcx
.L115:
	andl	$1, %esi
	je	.L116
	movzbl	(%rax,%rcx), %eax
	movb	%al, (%rdi,%rcx)
.L116:
	subq	$8, %rsp
	movq	%r12, %r8
	movq	%r13, %rsi
	movq	-84248(%rbp), %rdi
	leaq	-84160(%rbp), %rax
	movq	-84224(%rbp), %rcx
	pushq	%rax
	movq	%r9, -84240(%rbp)
	call	kat_evp.constprop.0
	popq	%rdi
	movq	-84240(%rbp), %r9
	testl	%eax, %eax
	popq	%r8
	jne	.L235
	movl	-84216(%rbp), %eax
	movq	-84232(%rbp), %rdi
	movl	$4096, %edx
	movq	%r9, %rsi
	leal	1(%rax), %r12d
	call	memcmp@PLT
	testl	%eax, %eax
	jne	.L118
	vmovdqa	-84176(%rbp), %xmm0
	vpxorq	-84160(%rbp), %xmm0, %xmm0
	vptest	%xmm0, %xmm0
	jne	.L118
	addl	$1, -84252(%rbp)
.L121:
	movl	%r12d, -84216(%rbp)
	leaq	4(%rbx), %rdi
	jmp	.L93
	.p2align 4,,10
	.p2align 3
.L160:
	xorl	%r12d, %r12d
	jmp	.L95
	.p2align 4,,10
	.p2align 3
.L118:
	movl	-84216(%rbp), %esi
	leaq	.LC50(%rip), %rdi
	xorl	%eax, %eax
	call	printf@PLT
	jmp	.L121
.L233:
	movl	%r14d, %edi
	xorl	%edx, %edx
	andl	$-8, %edi
.L106:
	movl	%edx, %ecx
	addl	$8, %edx
	movq	(%r15,%rcx), %r8
	movq	%r8, (%rax,%rcx)
	cmpl	%edi, %edx
	jb	.L106
	leaq	(%rax,%rdx), %rdi
	addq	%r15, %rdx
	jmp	.L105
.L232:
	leaq	-84000(%rbp), %rdi
	movq	%r12, %rdx
	movq	%rax, %rsi
	call	hex_vers
	jmp	.L104
.L231:
	leaq	-83696(%rbp), %rdi
	movq	%r14, %rdx
	movq	%r15, %rsi
	call	hex_vers
	jmp	.L103
.L234:
	movl	%r14d, %r10d
	xorl	%eax, %eax
	andl	$-8, %r10d
.L112:
	movl	%eax, %ecx
	addl	$8, %eax
	movq	(%r15,%rcx), %rdi
	movq	%rdi, (%rdx,%rcx)
	cmpl	%r10d, %eax
	jb	.L112
	leaq	(%rdx,%rax), %rdi
	addq	%r15, %rax
	jmp	.L111
.L219:
	leaq	-73776(%rbp), %r14
	xorl	%eax, %eax
	vmovdqa	.LC54(%rip), %ymm0
	movl	$512, %ecx
	movq	%r14, %rdi
	leaq	-83824(%rbp), %r13
	rep stosq
	movq	%r13, %rdx
	movl	$5, %eax
	vmovdqa	%ymm0, -81968(%rbp)
	.p2align 4
	.p2align 4
	.p2align 3
.L130:
	movb	%al, (%rdx)
	addl	$3, %eax
	addq	$1, %rdx
	cmpb	$41, %al
	jne	.L130
	leaq	-81968(%rbp), %r12
	movq	%r13, %rdx
	leaq	-77872(%rbp), %rdi
	vzeroupper
	movq	%r12, %rsi
	leaq	-69680(%rbp), %rbx
	leaq	-83696(%rbp), %r15
	call	couloir_init
	movq	%r15, %r9
	xorl	%r8d, %r8d
	xorl	%ecx, %ecx
	movq	%rbx, %rdx
	movq	%r14, %rsi
	call	couloir_msg
	xorl	%ecx, %ecx
	xorl	%r8d, %r8d
	movq	%r14, %rdx
	leaq	-83504(%rbp), %r10
	pushq	%rax
	leaq	-65584(%rbp), %r9
	movq	%r13, %rsi
	pushq	%r10
	movq	%r12, %rdi
	movq	%r10, -84224(%rbp)
	movq	%r9, -84216(%rbp)
	call	kat_evp.constprop.0
	movq	-84216(%rbp), %rsi
	movl	$4096, %edx
	movq	%rbx, %rdi
	call	memcmp@PLT
	popq	%rdx
	popq	%rcx
	testl	%eax, %eax
	jne	.L164
	movq	-84224(%rbp), %rsi
	movq	%r15, %rdi
	movl	$16, %edx
	call	memcmp@PLT
	leaq	.LC26(%rip), %rsi
	movl	%eax, %r15d
	testl	%eax, %eax
	jne	.L164
.L131:
	leaq	.LC64(%rip), %rdi
	xorl	%eax, %eax
	call	printf@PLT
	movl	%r15d, %eax
	xorl	$1, %eax
	jmp	.L87
.L164:
	movl	$1, %r15d
	leaq	.LC25(%rip), %rsi
	jmp	.L131
.L220:
	vmovdqa	.LC66(%rip), %ymm0
	leaq	-83824(%rbp), %r13
	movl	$2, %eax
	movq	%r13, %rdx
	vmovdqa	%ymm0, -81968(%rbp)
	.p2align 4
	.p2align 4
	.p2align 3
.L133:
	movb	%al, (%rdx)
	addl	$11, %eax
	addq	$1, %rdx
	cmpb	$-122, %al
	jne	.L133
	movl	$16, %eax
	leaq	-73776(%rbp), %r14
	vmovdqa32	.LC22(%rip), %zmm3
	vmovdqa64	.LC59(%rip), %zmm5
	vpbroadcastd	%eax, %zmm8
	movl	$64, %eax
	movq	%r14, %rbx
	vpbroadcastd	%eax, %zmm7
	movl	$32, %eax
	leaq	-69680(%rbp), %r12
	vpbroadcastd	%eax, %zmm6
	movl	$48, %eax
	vpbroadcastd	%eax, %zmm4
	.p2align 4
	.p2align 3
.L134:
	vmovdqa32	%zmm3, %zmm2
	vpaddd	%zmm8, %zmm3, %zmm1
	addq	$64, %rbx
	vmovdqa64	%zmm2, %zmm0
	vpaddd	%zmm7, %zmm3, %zmm3
	vpermt2w	%zmm1, %zmm5, %zmm0
	vpaddd	%zmm6, %zmm2, %zmm1
	vpaddd	%zmm4, %zmm2, %zmm2
	vpermt2w	%zmm2, %zmm5, %zmm1
	vpmovwb	%zmm0, %ymm0
	vpmovwb	%zmm1, %ymm1
	vinserti64x4	$0x1, %ymm1, %zmm0, %zmm0
	vmovdqa64	%zmm0, -64(%rbx)
	cmpq	%r12, %rbx
	jne	.L134
	leaq	-81968(%rbp), %rax
	leaq	-77872(%rbp), %rdi
	movq	%r13, %rdx
	movq	%rax, -84224(%rbp)
	movq	%rax, %rsi
	leaq	-83696(%rbp), %r12
	vzeroupper
	call	couloir_init
	movq	%rbx, %rdx
	movq	%r12, %r9
	xorl	%r8d, %r8d
	xorl	%ecx, %ecx
	movq	%r14, %rsi
	call	couloir_msg
	xorl	%r8d, %r8d
	xorl	%ecx, %ecx
	movq	%r14, %rdx
	pushq	%r10
	leaq	-83504(%rbp), %r10
	movq	-84224(%rbp), %rdi
	movq	%r13, %rsi
	pushq	%r10
	leaq	-65584(%rbp), %r9
	movq	%r10, -84232(%rbp)
	movq	%r9, -84216(%rbp)
	call	kat_evp.constprop.0
	movq	-84216(%rbp), %rsi
	movq	%rbx, %rdi
	movl	$4096, %edx
	call	memcmp@PLT
	popq	%r11
	popq	%rbx
	leaq	.LC24(%rip), %rbx
	testl	%eax, %eax
	jne	.L135
	movq	-84232(%rbp), %rsi
	movl	$16, %edx
	movq	%r12, %rdi
	call	memcmp@PLT
	testl	%eax, %eax
	jne	.L135
	movl	$1, %r15d
	leaq	.LC23(%rip), %rbx
.L135:
	movq	%rbx, %rsi
	leaq	.LC67(%rip), %rdi
	xorl	%eax, %eax
	call	printf@PLT
	movl	%r15d, %eax
	xorl	$1, %eax
	jmp	.L87
.L227:
	movl	-84216(%rbp), %ebx
	movl	-84252(%rbp), %r8d
	xorl	%eax, %eax
	leaq	.LC52(%rip), %rdi
	movl	%ebx, %edx
	movl	%r8d, %esi
	movl	%r8d, -84216(%rbp)
	call	printf@PLT
	movl	-84216(%rbp), %r8d
	cmpl	%r8d, %ebx
	setne	%al
	cmpl	$20, %ebx
	setne	%dl
	orl	%edx, %eax
	movzbl	%al, %eax
	jmp	.L87
.L235:
	movl	$1, %eax
	jmp	.L87
.L216:
	movq	(%rsi), %rdx
	movq	stderr(%rip), %rdi
	xorl	%eax, %eax
	leaq	.LC28(%rip), %rsi
	call	fprintf@PLT
.L89:
	movl	$2, %eax
	jmp	.L87
.L225:
	movq	16(%r12), %rdi
	movl	$10, %edx
	xorl	%esi, %esi
	movl	%eax, -84216(%rbp)
	call	strtol@PLT
	movl	-84216(%rbp), %r9d
	movl	%eax, %r13d
	jmp	.L137
.L222:
	movq	16(%r12), %rdi
	movl	$10, %edx
	xorl	%esi, %esi
	movl	%eax, -84216(%rbp)
	call	strtol@PLT
	movl	-84216(%rbp), %r10d
	movl	%eax, %r13d
	jmp	.L150
.L226:
	movq	%rbx, %rsi
	leaq	.LC32(%rip), %rdi
	call	fopen@PLT
	movq	%rax, %r12
	testq	%rax, %rax
	je	.L214
	movl	-84216(%rbp), %r8d
	jmp	.L91
	.cfi_endproc
	.section	.text.unlikely
	.cfi_startproc
	.type	main.cold, @function
main.cold:
.LFSB6944:
.L214:
	.cfi_escape 0xf,0x3,0x76,0x58,0x6
	.cfi_escape 0x10,0x3,0x2,0x76,0x50
	.cfi_escape 0x10,0x6,0x2,0x76,0
	.cfi_escape 0x10,0xc,0x2,0x76,0x60
	.cfi_escape 0x10,0xd,0x2,0x76,0x68
	.cfi_escape 0x10,0xe,0x2,0x76,0x70
	.cfi_escape 0x10,0xf,0x2,0x76,0x78
	leaq	.LC33(%rip), %rdi
	call	perror@PLT
	movl	$2, %eax
	jmp	.L87
	.cfi_endproc
.LFE6944:
	.section	.text.startup
	.size	main, .-main
	.section	.text.unlikely
	.size	main.cold, .-main.cold
.LCOLDE81:
	.section	.text.startup
.LHOTE81:
	.section	.rodata
	.align 8
	.type	RCON, @object
	.size	RCON, 11
RCON:
	.string	""
	.ascii	"\001\002\004\b\020 @\200\0336"
	.align 32
	.type	SBOX, @object
	.size	SBOX, 256
SBOX:
	.string	"c|w{\362ko\3050\001g+\376\327\253v\312\202\311}\372YG\360\255\324\242\257\234\244r\300\267\375\223&6?\367\3144\245\345\361q\3301\025\004\307#\303\030\226\005\232\007\022\200\342\353'\262u\t\203,\032\033nZ\240R;\326\263)\343/\204S\321"
	.ascii	"\355 \374\261[j\313\2769JLX\317\320\357\252\373CM3\205E\371\002"
	.ascii	"\177P<\237\250Q\243@\217\222\2358\365\274\266\332!\020\377\363"
	.ascii	"\322\315\f\023\354_\227D\027\304\247~=d]\031s`\201O\334\"*\220"
	.ascii	"\210F\356\270\024\336^\013\333\3402:\nI\006$\\\302\323\254b\221"
	.ascii	"\225\344y\347\3107m\215\325N\251lV\364\352ez\256\b\272x%.\034"
	.ascii	"\246\264\306\350\335t\037K\275\213\212p>\265fH\003\366\016a5"
	.ascii	"W\271\206\301\035\236\341\370\230\021i\331\216\224\233\036\207"
	.ascii	"\351\316U(\337\214\241\211\r\277\346BhA\231-\017\260T\273\026"
	.section	.rodata.cst8,"aM",@progbits,8
	.align 8
.LC0:
	.value	255
	.value	255
	.value	255
	.value	255
	.section	.rodata.cst16,"aM",@progbits,16
	.align 16
.LC2:
	.byte	0
	.byte	8
	.byte	4
	.byte	12
	.byte	2
	.byte	10
	.byte	6
	.byte	14
	.byte	1
	.byte	9
	.byte	5
	.byte	13
	.byte	3
	.byte	11
	.byte	7
	.byte	15
	.align 16
.LC7:
	.long	-1
	.long	0
	.long	0
	.long	0
	.section	.rodata
	.align 64
.LC8:
	.long	2
	.long	0
	.long	0
	.long	0
	.long	3
	.long	0
	.long	0
	.long	0
	.long	4
	.long	0
	.long	0
	.long	0
	.long	5
	.long	0
	.long	0
	.long	0
	.section	.rodata.cst16
	.align 16
.LC9:
	.long	117835012
	.long	185207048
	.long	252579084
	.long	66051
	.set	.LC10,.LC2
	.section	.rodata
	.align 64
.LC13:
	.long	4
	.long	0
	.long	0
	.long	0
	.long	4
	.long	0
	.long	0
	.long	0
	.long	4
	.long	0
	.long	0
	.long	0
	.long	4
	.long	0
	.long	0
	.long	0
	.align 64
.LC14:
	.long	8
	.long	0
	.long	0
	.long	0
	.long	8
	.long	0
	.long	0
	.long	0
	.long	8
	.long	0
	.long	0
	.long	0
	.long	8
	.long	0
	.long	0
	.long	0
	.align 64
.LC15:
	.long	12
	.long	0
	.long	0
	.long	0
	.long	12
	.long	0
	.long	0
	.long	0
	.long	12
	.long	0
	.long	0
	.long	0
	.long	12
	.long	0
	.long	0
	.long	0
	.align 64
.LC16:
	.long	16
	.long	0
	.long	0
	.long	0
	.long	16
	.long	0
	.long	0
	.long	0
	.long	16
	.long	0
	.long	0
	.long	0
	.long	16
	.long	0
	.long	0
	.long	0
	.align 64
.LC17:
	.long	20
	.long	0
	.long	0
	.long	0
	.long	20
	.long	0
	.long	0
	.long	0
	.long	20
	.long	0
	.long	0
	.long	0
	.long	20
	.long	0
	.long	0
	.long	0
	.align 64
.LC18:
	.long	24
	.long	0
	.long	0
	.long	0
	.long	24
	.long	0
	.long	0
	.long	0
	.long	24
	.long	0
	.long	0
	.long	0
	.long	24
	.long	0
	.long	0
	.long	0
	.align 64
.LC19:
	.long	28
	.long	0
	.long	0
	.long	0
	.long	28
	.long	0
	.long	0
	.long	0
	.long	28
	.long	0
	.long	0
	.long	0
	.long	28
	.long	0
	.long	0
	.long	0
	.align 64
.LC20:
	.long	32
	.long	0
	.long	0
	.long	0
	.long	32
	.long	0
	.long	0
	.long	0
	.long	32
	.long	0
	.long	0
	.long	0
	.long	32
	.long	0
	.long	0
	.long	0
	.align 64
.LC22:
	.long	0
	.long	1
	.long	2
	.long	3
	.long	4
	.long	5
	.long	6
	.long	7
	.long	8
	.long	9
	.long	10
	.long	11
	.long	12
	.long	13
	.long	14
	.long	15
	.set	.LC48,.LC59
	.section	.rodata.cst32,"aM",@progbits,32
	.align 32
.LC54:
	.byte	1
	.byte	8
	.byte	15
	.byte	22
	.byte	29
	.byte	36
	.byte	43
	.byte	50
	.byte	57
	.byte	64
	.byte	71
	.byte	78
	.byte	85
	.byte	92
	.byte	99
	.byte	106
	.byte	113
	.byte	120
	.byte	127
	.byte	-122
	.byte	-115
	.byte	-108
	.byte	-101
	.byte	-94
	.byte	-87
	.byte	-80
	.byte	-73
	.byte	-66
	.byte	-59
	.byte	-52
	.byte	-45
	.byte	-38
	.section	.rodata
	.align 64
.LC59:
	.value	0
	.value	2
	.value	4
	.value	6
	.value	8
	.value	10
	.value	12
	.value	14
	.value	16
	.value	18
	.value	20
	.value	22
	.value	24
	.value	26
	.value	28
	.value	30
	.value	32
	.value	34
	.value	36
	.value	38
	.value	40
	.value	42
	.value	44
	.value	46
	.value	48
	.value	50
	.value	52
	.value	54
	.value	56
	.value	58
	.value	60
	.value	62
	.section	.rodata.cst32
	.align 32
.LC66:
	.byte	3
	.byte	8
	.byte	13
	.byte	18
	.byte	23
	.byte	28
	.byte	33
	.byte	38
	.byte	43
	.byte	48
	.byte	53
	.byte	58
	.byte	63
	.byte	68
	.byte	73
	.byte	78
	.byte	83
	.byte	88
	.byte	93
	.byte	98
	.byte	103
	.byte	108
	.byte	113
	.byte	118
	.byte	123
	.byte	-128
	.byte	-123
	.byte	-118
	.byte	-113
	.byte	-108
	.byte	-103
	.byte	-98
	.align 32
.LC69:
	.byte	4
	.byte	13
	.byte	22
	.byte	31
	.byte	40
	.byte	49
	.byte	58
	.byte	67
	.byte	76
	.byte	85
	.byte	94
	.byte	103
	.byte	112
	.byte	121
	.byte	-126
	.byte	-117
	.byte	-108
	.byte	-99
	.byte	-90
	.byte	-81
	.byte	-72
	.byte	-63
	.byte	-54
	.byte	-45
	.byte	-36
	.byte	-27
	.byte	-18
	.byte	-9
	.byte	0
	.byte	9
	.byte	18
	.byte	27
	.section	.rodata.cst8
	.align 8
.LC71:
	.long	0
	.long	1104006501
	.ident	"GCC: (Debian 14.2.0-19) 14.2.0"
	.section	.note.GNU-stack,"",@progbits
