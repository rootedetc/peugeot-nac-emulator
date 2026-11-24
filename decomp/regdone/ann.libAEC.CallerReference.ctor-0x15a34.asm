
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

00015a34 <_ZN15CallerReferenceC2ER21ICommunicationChannel>:
   15a34: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   15a38: e24ddd21     	sub	sp, sp, #2112
   15a3c: e59f7768     	ldr	r7, [pc, #0x768]        @ 0x161ac <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x778> ; lit@0x161ac =0x36ca4
   15a40: e24dd004     	sub	sp, sp, #4
   15a44: e59f3764     	ldr	r3, [pc, #0x764]        @ 0x161b0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x77c> ; lit@0x161b0 =0x6e0
   15a48: e1a09001     	mov	r9, r1
   15a4c: e08f7007     	add	r7, pc, r7
   15a50: e3a01000     	mov	r1, #0
   15a54: e1a08000     	mov	r8, r0
   15a58: e1a05000     	mov	r5, r0
   15a5c: e7972003     	ldr	r2, [r7, r3] ; [r7+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   15a60: e5924000     	ldr	r4, [r2] ; [r2+0x0] 0x4cdd8 SYM __stack_chk_guard
   15a64: e58d2004     	str	r2, [sp, #0x4]
   15a68: e58d483c     	str	r4, [sp, #0x83c]
   15a6c: ebfff341     	bl	0x12778 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x32fc
   15a70: e59f073c     	ldr	r0, [pc, #0x73c]        @ 0x161b4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x780> ; lit@0x161b4 =0x8f0
   15a74: e7971000     	ldr	r1, [r7, r0] ; [r7+0x8f0] 0x4cfe8 SYM _ZTV15CallerReference
   15a78: e2816008     	add	r6, r1, #8
   15a7c: e4886008     	str	r6, [r8], #8
   15a80: e1a00008     	mov	r0, r8
   15a84: ebfff278     	bl	0x1246c <_ZN12QDBusMessageC1Ev@plt> @ imm = #-0x3620
   15a88: e59fa728     	ldr	r10, [pc, #0x728]       @ 0x161b8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x784> ; lit@0x161b8 =0x26424
   15a8c: e3a01000     	mov	r1, #0
   15a90: e285b00c     	add	r11, r5, #12
   15a94: e58db008     	str	r11, [sp, #0x8]
   15a98: e08f000a     	add	r0, pc, r10
   15a9c: ebfff18e     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x39c8
   15aa0: e59fc714     	ldr	r12, [pc, #0x714]       @ 0x161bc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x788> ; lit@0x161bc =0x8b0
   15aa4: e3a0e000     	mov	lr, #0
   15aa8: e585000c     	str	r0, [r5, #0xc]
   15aac: e5859010     	str	r9, [r5, #0x10]
   15ab0: e5c5e014     	strb	lr, [r5, #0x14]
   15ab4: e797600c     	ldr	r6, [r7, r12] ; [r7+0x8b0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15ab8: e5963000     	ldr	r3, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15abc: e213a001     	ands	r10, r3, #1
   15ac0: 0a0000a0     	beq	0x15d48 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x314> @ imm = #0x280
   15ac4: e59f26f4     	ldr	r2, [pc, #0x6f4]        @ 0x161c0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x78c> ; lit@0x161c0 =0x6f8
   15ac8: e7974002     	ldr	r4, [r7, r2] ; [r7+0x6f8] 0x4cdf0 SYM _ZZN13PrivateLogger14privateContextEvE1c
   15acc: e5940008     	ldr	r0, [r4, #0x8] ; [r4+0x8] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   15ad0: e3500000     	cmp	r0, #0
   15ad4: 0a000005     	beq	0x15af0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0xbc> @ imm = #0x14
   15ad8: e596e000     	ldr	lr, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15adc: e21ea001     	ands	r10, lr, #1
   15ae0: 0a000084     	beq	0x15cf8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x2c4> @ imm = #0x210
   15ae4: e1d0c0d0     	ldrsb	r12, [r0]
   15ae8: e35c0003     	cmp	r12, #3
   15aec: ca000070     	bgt	0x15cb4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x280> @ imm = #0x1c0
   15af0: e2899008     	add	r9, r9, #8
   15af4: e1a00009     	mov	r0, r9
   15af8: ebfff1e0     	bl	0x12280 <_ZNK12QDBusContext14calledFromDBusEv@plt> @ imm = #-0x3880
   15afc: e3500000     	cmp	r0, #0
   15b00: 0a000050     	beq	0x15c48 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x214> @ imm = #0x140
   15b04: e1a00009     	mov	r0, r9
   15b08: e3a01001     	mov	r1, #1
   15b0c: ebfff097     	bl	0x11d70 <_ZNK12QDBusContext15setDelayedReplyEb@plt> @ imm = #-0x3da4
   15b10: e1a00009     	mov	r0, r9
   15b14: ebfff3fe     	bl	0x12b14 <_ZNK12QDBusContext7messageEv@plt> @ imm = #-0x3008
   15b18: e59f36a4     	ldr	r3, [pc, #0x6a4]        @ 0x161c4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x790> ; lit@0x161c4 =0x7b4
   15b1c: e28da020     	add	r10, sp, #32
   15b20: e1a01000     	mov	r1, r0
   15b24: e24ab00c     	sub	r11, r10, #12
   15b28: e24a0008     	sub	r0, r10, #8
   15b2c: e58d000c     	str	r0, [sp, #0xc]
   15b30: e797e003     	ldr	lr, [r7, r3] ; [r7+0x7b4] 0x4ceac SYM _ZN9QListData11shared_nullE
   15b34: e1a0000b     	mov	r0, r11
   15b38: e28d2018     	add	r2, sp, #24
   15b3c: e58de018     	str	lr, [sp, #0x18]
   15b40: ebfff4ad     	bl	0x12dfc <_ZNK12QDBusMessage11createReplyERK5QListI8QVariantE@plt> @ imm = #-0x2d4c
   15b44: e1a00008     	mov	r0, r8
   15b48: e1a0100b     	mov	r1, r11
   15b4c: ebfff2c1     	bl	0x12658 <_ZN12QDBusMessageaSERKS_@plt> @ imm = #-0x34fc
   15b50: e1a0000b     	mov	r0, r11
   15b54: ebfff196     	bl	0x121b4 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x39a8
   15b58: e28d0018     	add	r0, sp, #24
   15b5c: ebfff3f2     	bl	0x12b2c <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x3038
   15b60: e1a0000a     	mov	r0, r10
   15b64: e1a01009     	mov	r1, r9
   15b68: ebfff05c     	bl	0x11ce0 <_ZNK12QDBusContext10connectionEv@plt> @ imm = #-0x3e90
   15b6c: e24a9004     	sub	r9, r10, #4
   15b70: e1a0100a     	mov	r1, r10
   15b74: e1a00009     	mov	r0, r9
   15b78: ebfff2ef     	bl	0x1273c <_ZNK15QDBusConnection4nameEv@plt> @ imm = #-0x3444
   15b7c: e59d0008     	ldr	r0, [sp, #0x8]
   15b80: e1a01009     	mov	r1, r9
   15b84: ebfff2c8     	bl	0x126ac <_ZN7QStringaSERKS_@plt> @ imm = #-0x34e0
   15b88: e59d001c     	ldr	r0, [sp, #0x1c]
   15b8c: e5901000     	ldr	r1, [r0]
   15b90: e3510000     	cmp	r1, #0
   15b94: 1a000060     	bne	0x15d1c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x2e8> @ imm = #0x180
   15b98: e3a01002     	mov	r1, #2
   15b9c: e3a02004     	mov	r2, #4
   15ba0: ebfff19e     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3988
   15ba4: e1a0000a     	mov	r0, r10
   15ba8: ebfff0e2     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x3c78
   15bac: e596a000     	ldr	r10, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15bb0: e3a02001     	mov	r2, #1
   15bb4: e5c52014     	strb	r2, [r5, #0x14]
   15bb8: e01ab002     	ands	r11, r10, r2
   15bbc: 0a00009b     	beq	0x15e30 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x3fc> @ imm = #0x26c
   15bc0: e5943008     	ldr	r3, [r4, #0x8] ; [r4+0x8] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   15bc4: e3530000     	cmp	r3, #0
   15bc8: 0a000015     	beq	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #0x54
   15bcc: e5960000     	ldr	r0, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15bd0: e210a001     	ands	r10, r0, #1
   15bd4: 0a0000e3     	beq	0x15f68 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x534> @ imm = #0x38c
   15bd8: e1d310d0     	ldrsb	r1, [r3]
   15bdc: e3510004     	cmp	r1, #4
   15be0: da00000f     	ble	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #0x3c
   15be4: e5969000     	ldr	r9, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15be8: e219a001     	ands	r10, r9, #1
   15bec: 0a000104     	beq	0x16004 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x5d0> @ imm = #0x410
   15bf0: e28d7024     	add	r7, sp, #36
   15bf4: e1a00004     	mov	r0, r4
   15bf8: e3a02005     	mov	r2, #5
   15bfc: e1a01007     	mov	r1, r7
   15c00: ebffeff1     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x403c
   15c04: e3500000     	cmp	r0, #0
   15c08: da000005     	ble	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #0x14
   15c0c: e59f45b4     	ldr	r4, [pc, #0x5b4]        @ 0x161c8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x794> ; lit@0x161c8 =0x24ac4
   15c10: e1a00007     	mov	r0, r7
   15c14: e08f1004     	add	r1, pc, r4
   15c18: ebfff3a5     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x316c
   15c1c: e1a00007     	mov	r0, r7
   15c20: ebfff1db     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x3894
   15c24: e1a00005     	mov	r0, r5
   15c28: e59d5004     	ldr	r5, [sp, #0x4]
   15c2c: e59d883c     	ldr	r8, [sp, #0x83c]
   15c30: e5957000     	ldr	r7, [r5]
   15c34: e1580007     	cmp	r8, r7
   15c38: 1a00013a     	bne	0x16128 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x6f4> @ imm = #0x4e8
   15c3c: e28ddd21     	add	sp, sp, #2112
   15c40: e28dd004     	add	sp, sp, #4
   15c44: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   15c48: e5960000     	ldr	r0, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15c4c: e210b001     	ands	r11, r0, #1
   15c50: 0a000043     	beq	0x15d64 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x330> @ imm = #0x10c
   15c54: e5940008     	ldr	r0, [r4, #0x8] ; [r4+0x8] 0x161d0 =0x249d0
   15c58: e3500000     	cmp	r0, #0
   15c5c: 0afffff0     	beq	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #-0x40
   15c60: e596a000     	ldr	r10, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15c64: e21a9001     	ands	r9, r10, #1
   15c68: 0a0000c4     	beq	0x15f80 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x54c> @ imm = #0x310
   15c6c: e1d0e0d0     	ldrsb	lr, [r0]
   15c70: e35e0004     	cmp	lr, #4
   15c74: daffffea     	ble	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #-0x58
   15c78: e5962000     	ldr	r2, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15c7c: e212a001     	ands	r10, r2, #1
   15c80: 0a0000c4     	beq	0x15f98 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x564> @ imm = #0x310
   15c84: e28d7024     	add	r7, sp, #36
   15c88: e1a00004     	mov	r0, r4
   15c8c: e3a02005     	mov	r2, #5
   15c90: e1a01007     	mov	r1, r7
   15c94: ebffefcc     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x40d0
   15c98: e3500000     	cmp	r0, #0
   15c9c: daffffe0     	ble	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #-0x80
   15ca0: e59f4524     	ldr	r4, [pc, #0x524]        @ 0x161cc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x798> ; lit@0x161cc =0x24a50
   15ca4: e1a00007     	mov	r0, r7
   15ca8: e08f1004     	add	r1, pc, r4
   15cac: ebfff380     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x3200
   15cb0: eaffffd9     	b	0x15c1c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1e8> @ imm = #-0x9c
   15cb4: e596e000     	ldr	lr, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15cb8: e21ea001     	ands	r10, lr, #1
   15cbc: 0a000076     	beq	0x15e9c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x468> @ imm = #0x1d8
   15cc0: e28da024     	add	r10, sp, #36
   15cc4: e1a00004     	mov	r0, r4
   15cc8: e3a02004     	mov	r2, #4
   15ccc: e1a0100a     	mov	r1, r10
   15cd0: ebffefbd     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x410c
   15cd4: e3500000     	cmp	r0, #0
   15cd8: daffff84     	ble	0x15af0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0xbc> @ imm = #-0x1f0
   15cdc: e59fc4ec     	ldr	r12, [pc, #0x4ec]       @ 0x161d0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x79c> ; lit@0x161d0 =0x249d0
   15ce0: e1a0000a     	mov	r0, r10
   15ce4: e08f100c     	add	r1, pc, r12
   15ce8: ebfff371     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x323c
   15cec: e1a0000a     	mov	r0, r10
   15cf0: ebfff1a7     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x3964
   15cf4: eaffff7d     	b	0x15af0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0xbc> @ imm = #-0x20c
   15cf8: e1a00006     	mov	r0, r6
   15cfc: ebfff3d5     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x30ac
   15d00: e3500000     	cmp	r0, #0
   15d04: 1a000031     	bne	0x15dd0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x39c> @ imm = #0xc4
   15d08: e5940008     	ldr	r0, [r4, #0x8] ; [r4+0x8] 0x161d4 =0x24794
   15d0c: e1d0c0d0     	ldrsb	r12, [r0]
   15d10: e35c0003     	cmp	r12, #3
   15d14: caffffe6     	bgt	0x15cb4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x280> @ imm = #-0x68
   15d18: eaffff74     	b	0x15af0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0xbc> @ imm = #-0x230
   15d1c: e3710001     	cmn	r1, #1
   15d20: 0affff9f     	beq	0x15ba4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x170> @ imm = #-0x184
   15d24: e1909f9f     	ldrex	r9, [r0]
   15d28: e2499001     	sub	r9, r9, #1
   15d2c: e1802f99     	strex	r2, r9, [r0]
   15d30: e3320000     	teq	r2, #0
   15d34: 1afffffa     	bne	0x15d24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x2f0> @ imm = #-0x18
   15d38: e3590000     	cmp	r9, #0
   15d3c: 1affff98     	bne	0x15ba4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x170> @ imm = #-0x1a0
   15d40: e59d001c     	ldr	r0, [sp, #0x1c]
   15d44: eaffff93     	b	0x15b98 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x164> @ imm = #-0x1b4
   15d48: e1a00006     	mov	r0, r6
   15d4c: e59f446c     	ldr	r4, [pc, #0x46c]        @ 0x161c0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x78c> ; lit@0x161c0 =0x6f8
   15d50: ebfff3c0     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x3100
   15d54: e3500000     	cmp	r0, #0
   15d58: 1a00006a     	bne	0x15f08 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x4d4> @ imm = #0x1a8
   15d5c: e7974004     	ldr	r4, [r7, r4] ; [r7+0x6f8] 0x4cdf0 SYM _ZZN13PrivateLogger14privateContextEvE1c
   15d60: eaffff59     	b	0x15acc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x98> @ imm = #-0x29c
   15d64: e1a00006     	mov	r0, r6
   15d68: ebfff3ba     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x3118
   15d6c: e3500000     	cmp	r0, #0
   15d70: 0affffb7     	beq	0x15c54 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x220> @ imm = #-0x124
   15d74: e59fe458     	ldr	lr, [pc, #0x458]        @ 0x161d4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a0> ; lit@0x161d4 =0x24794
   15d78: e1a00004     	mov	r0, r4
   15d7c: e59f3454     	ldr	r3, [pc, #0x454]        @ 0x161d8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a4> ; lit@0x161d8 =0x24794
   15d80: e08f100e     	add	r1, pc, lr
   15d84: e5c4b000     	strb	r11, [r4]
   15d88: e08f2003     	add	r2, pc, r3
   15d8c: e5c4b001     	strb	r11, [r4, #0x1]
   15d90: e5c4b002     	strb	r11, [r4, #0x2]
   15d94: e5c4b003     	strb	r11, [r4, #0x3]
   15d98: e584b004     	str	r11, [r4, #0x4]
   15d9c: e584b008     	str	r11, [r4, #0x8]
   15da0: e584b00c     	str	r11, [r4, #0xc]
   15da4: e5c4b010     	strb	r11, [r4, #0x10]
   15da8: ebfff215     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x37ac
   15dac: e1a00006     	mov	r0, r6
   15db0: ebfff0ed     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3c4c
   15db4: e59f1420     	ldr	r1, [pc, #0x420]        @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8> ; lit@0x161dc =0x7c8
   15db8: e59f2420     	ldr	r2, [pc, #0x420]        @ 0x161e0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7ac> ; lit@0x161e0 =0x37324
   15dbc: e1a00004     	mov	r0, r4
   15dc0: e08f2002     	add	r2, pc, r2
   15dc4: e7971001     	ldr	r1, [r7, r1] ; [r7+0x7c8] 0x4cec0 SYM _ZN13PrivateLoggerD1Ev
   15dc8: ebffefa6     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x4168
   15dcc: eaffffa0     	b	0x15c54 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x220> @ imm = #-0x180
   15dd0: e59f340c     	ldr	r3, [pc, #0x40c]        @ 0x161e4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7b0> ; lit@0x161e4 =0x24738
   15dd4: e1a00004     	mov	r0, r4
   15dd8: e59f2408     	ldr	r2, [pc, #0x408]        @ 0x161e8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7b4> ; lit@0x161e8 =0x24738
   15ddc: e08f1003     	add	r1, pc, r3
   15de0: e5c4a000     	strb	r10, [r4]
   15de4: e08f2002     	add	r2, pc, r2
   15de8: e5c4a001     	strb	r10, [r4, #0x1]
   15dec: e5c4a002     	strb	r10, [r4, #0x2]
   15df0: e5c4a003     	strb	r10, [r4, #0x3]
   15df4: e584a004     	str	r10, [r4, #0x4]
   15df8: e584a008     	str	r10, [r4, #0x8]
   15dfc: e584a00c     	str	r10, [r4, #0xc]
   15e00: e5c4a010     	strb	r10, [r4, #0x10]
   15e04: ebfff1fe     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x3808
   15e08: e1a00006     	mov	r0, r6
   15e0c: e59fb3c8     	ldr	r11, [pc, #0x3c8]       @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8> ; lit@0x161dc =0x7c8
   15e10: ebfff0d5     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3cac
   15e14: e59f13d0     	ldr	r1, [pc, #0x3d0]        @ 0x161ec <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7b8> ; lit@0x161ec =0x372c8
   15e18: e1a00004     	mov	r0, r4
   15e1c: e08f2001     	add	r2, pc, r1
   15e20: e797100b     	ldr	r1, [r7, r11] ; [r7+0x7c8] 0x4cec0 SYM _ZN13PrivateLoggerD1Ev
   15e24: ebffef8f     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x41c4
   15e28: e5940008     	ldr	r0, [r4, #0x8] ; [r4+0x8] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   15e2c: eaffffb6     	b	0x15d0c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x2d8> @ imm = #-0x128
   15e30: e1a00006     	mov	r0, r6
   15e34: ebfff387     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x31e4
   15e38: e3500000     	cmp	r0, #0
   15e3c: 0affff5f     	beq	0x15bc0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x18c> @ imm = #-0x284
   15e40: e59fc3a8     	ldr	r12, [pc, #0x3a8]       @ 0x161f0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7bc> ; lit@0x161f0 =0x246c8
   15e44: e1a00004     	mov	r0, r4
   15e48: e59f33a4     	ldr	r3, [pc, #0x3a4]        @ 0x161f4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7c0> ; lit@0x161f4 =0x246c8
   15e4c: e08f100c     	add	r1, pc, r12
   15e50: e5c4b000     	strb	r11, [r4]
   15e54: e08f2003     	add	r2, pc, r3
   15e58: e5c4b001     	strb	r11, [r4, #0x1]
   15e5c: e5c4b002     	strb	r11, [r4, #0x2]
   15e60: e5c4b003     	strb	r11, [r4, #0x3]
   15e64: e584b004     	str	r11, [r4, #0x4]
   15e68: e584b008     	str	r11, [r4, #0x8]
   15e6c: e584b00c     	str	r11, [r4, #0xc]
   15e70: e5c4b010     	strb	r11, [r4, #0x10]
   15e74: ebfff1e2     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x3878
   15e78: e1a00006     	mov	r0, r6
   15e7c: e59f9374     	ldr	r9, [pc, #0x374]        @ 0x161f8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7c4> ; lit@0x161f8 =0x37258
