
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

00015a34 <_ZN15CallerReferenceC2ER21ICommunicationChannel>:
   15a34: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   15a38: e24ddd21     	sub	sp, sp, #2112
   15a3c: e59f7768     	ldr	r7, [pc, #0x768]        @ 0x161ac <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x778>
   15a40: e24dd004     	sub	sp, sp, #4
   15a44: e59f3764     	ldr	r3, [pc, #0x764]        @ 0x161b0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x77c>
   15a48: e1a09001     	mov	r9, r1
   15a4c: e08f7007     	add	r7, pc, r7
   15a50: e3a01000     	mov	r1, #0
   15a54: e1a08000     	mov	r8, r0
   15a58: e1a05000     	mov	r5, r0
   15a5c: e7972003     	ldr	r2, [r7, r3]
   15a60: e5924000     	ldr	r4, [r2]
   15a64: e58d2004     	str	r2, [sp, #0x4]
   15a68: e58d483c     	str	r4, [sp, #0x83c]
   15a6c: ebfff341     	bl	0x12778 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x32fc
   15a70: e59f073c     	ldr	r0, [pc, #0x73c]        @ 0x161b4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x780>
   15a74: e7971000     	ldr	r1, [r7, r0]
   15a78: e2816008     	add	r6, r1, #8
   15a7c: e4886008     	str	r6, [r8], #8
   15a80: e1a00008     	mov	r0, r8
   15a84: ebfff278     	bl	0x1246c <_ZN12QDBusMessageC1Ev@plt> @ imm = #-0x3620
   15a88: e59fa728     	ldr	r10, [pc, #0x728]       @ 0x161b8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x784>
   15a8c: e3a01000     	mov	r1, #0
   15a90: e285b00c     	add	r11, r5, #12
   15a94: e58db008     	str	r11, [sp, #0x8]
   15a98: e08f000a     	add	r0, pc, r10
   15a9c: ebfff18e     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x39c8
   15aa0: e59fc714     	ldr	r12, [pc, #0x714]       @ 0x161bc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x788>
   15aa4: e3a0e000     	mov	lr, #0
   15aa8: e585000c     	str	r0, [r5, #0xc]
   15aac: e5859010     	str	r9, [r5, #0x10]
   15ab0: e5c5e014     	strb	lr, [r5, #0x14]
   15ab4: e797600c     	ldr	r6, [r7, r12]
   15ab8: e5963000     	ldr	r3, [r6]
   15abc: e213a001     	ands	r10, r3, #1
   15ac0: 0a0000a0     	beq	0x15d48 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x314> @ imm = #0x280
   15ac4: e59f26f4     	ldr	r2, [pc, #0x6f4]        @ 0x161c0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x78c>
   15ac8: e7974002     	ldr	r4, [r7, r2]
   15acc: e5940008     	ldr	r0, [r4, #0x8]
   15ad0: e3500000     	cmp	r0, #0
   15ad4: 0a000005     	beq	0x15af0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0xbc> @ imm = #0x14
   15ad8: e596e000     	ldr	lr, [r6]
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
   15b18: e59f36a4     	ldr	r3, [pc, #0x6a4]        @ 0x161c4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x790>
   15b1c: e28da020     	add	r10, sp, #32
   15b20: e1a01000     	mov	r1, r0
   15b24: e24ab00c     	sub	r11, r10, #12
   15b28: e24a0008     	sub	r0, r10, #8
   15b2c: e58d000c     	str	r0, [sp, #0xc]
   15b30: e797e003     	ldr	lr, [r7, r3]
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
   15bac: e596a000     	ldr	r10, [r6]
   15bb0: e3a02001     	mov	r2, #1
   15bb4: e5c52014     	strb	r2, [r5, #0x14]
   15bb8: e01ab002     	ands	r11, r10, r2
   15bbc: 0a00009b     	beq	0x15e30 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x3fc> @ imm = #0x26c
   15bc0: e5943008     	ldr	r3, [r4, #0x8]
   15bc4: e3530000     	cmp	r3, #0
   15bc8: 0a000015     	beq	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #0x54
   15bcc: e5960000     	ldr	r0, [r6]
   15bd0: e210a001     	ands	r10, r0, #1
   15bd4: 0a0000e3     	beq	0x15f68 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x534> @ imm = #0x38c
   15bd8: e1d310d0     	ldrsb	r1, [r3]
   15bdc: e3510004     	cmp	r1, #4
   15be0: da00000f     	ble	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #0x3c
   15be4: e5969000     	ldr	r9, [r6]
   15be8: e219a001     	ands	r10, r9, #1
   15bec: 0a000104     	beq	0x16004 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x5d0> @ imm = #0x410
   15bf0: e28d7024     	add	r7, sp, #36
   15bf4: e1a00004     	mov	r0, r4
   15bf8: e3a02005     	mov	r2, #5
   15bfc: e1a01007     	mov	r1, r7
   15c00: ebffeff1     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x403c
   15c04: e3500000     	cmp	r0, #0
   15c08: da000005     	ble	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #0x14
   15c0c: e59f45b4     	ldr	r4, [pc, #0x5b4]        @ 0x161c8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x794>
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
   15c48: e5960000     	ldr	r0, [r6]
   15c4c: e210b001     	ands	r11, r0, #1
   15c50: 0a000043     	beq	0x15d64 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x330> @ imm = #0x10c
   15c54: e5940008     	ldr	r0, [r4, #0x8]
   15c58: e3500000     	cmp	r0, #0
   15c5c: 0afffff0     	beq	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #-0x40
   15c60: e596a000     	ldr	r10, [r6]
   15c64: e21a9001     	ands	r9, r10, #1
   15c68: 0a0000c4     	beq	0x15f80 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x54c> @ imm = #0x310
   15c6c: e1d0e0d0     	ldrsb	lr, [r0]
   15c70: e35e0004     	cmp	lr, #4
   15c74: daffffea     	ble	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #-0x58
   15c78: e5962000     	ldr	r2, [r6]
   15c7c: e212a001     	ands	r10, r2, #1
   15c80: 0a0000c4     	beq	0x15f98 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x564> @ imm = #0x310
   15c84: e28d7024     	add	r7, sp, #36
   15c88: e1a00004     	mov	r0, r4
   15c8c: e3a02005     	mov	r2, #5
   15c90: e1a01007     	mov	r1, r7
   15c94: ebffefcc     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x40d0
   15c98: e3500000     	cmp	r0, #0
   15c9c: daffffe0     	ble	0x15c24 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1f0> @ imm = #-0x80
   15ca0: e59f4524     	ldr	r4, [pc, #0x524]        @ 0x161cc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x798>
   15ca4: e1a00007     	mov	r0, r7
   15ca8: e08f1004     	add	r1, pc, r4
   15cac: ebfff380     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x3200
   15cb0: eaffffd9     	b	0x15c1c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1e8> @ imm = #-0x9c
   15cb4: e596e000     	ldr	lr, [r6]
   15cb8: e21ea001     	ands	r10, lr, #1
   15cbc: 0a000076     	beq	0x15e9c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x468> @ imm = #0x1d8
   15cc0: e28da024     	add	r10, sp, #36
   15cc4: e1a00004     	mov	r0, r4
   15cc8: e3a02004     	mov	r2, #4
   15ccc: e1a0100a     	mov	r1, r10
   15cd0: ebffefbd     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x410c
   15cd4: e3500000     	cmp	r0, #0
   15cd8: daffff84     	ble	0x15af0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0xbc> @ imm = #-0x1f0
   15cdc: e59fc4ec     	ldr	r12, [pc, #0x4ec]       @ 0x161d0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x79c>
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
   15d08: e5940008     	ldr	r0, [r4, #0x8]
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
   15d4c: e59f446c     	ldr	r4, [pc, #0x46c]        @ 0x161c0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x78c>
   15d50: ebfff3c0     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x3100
   15d54: e3500000     	cmp	r0, #0
   15d58: 1a00006a     	bne	0x15f08 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x4d4> @ imm = #0x1a8
   15d5c: e7974004     	ldr	r4, [r7, r4]
   15d60: eaffff59     	b	0x15acc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x98> @ imm = #-0x29c
   15d64: e1a00006     	mov	r0, r6
   15d68: ebfff3ba     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x3118
   15d6c: e3500000     	cmp	r0, #0
   15d70: 0affffb7     	beq	0x15c54 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x220> @ imm = #-0x124
   15d74: e59fe458     	ldr	lr, [pc, #0x458]        @ 0x161d4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a0>
   15d78: e1a00004     	mov	r0, r4
   15d7c: e59f3454     	ldr	r3, [pc, #0x454]        @ 0x161d8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a4>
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
   15db4: e59f1420     	ldr	r1, [pc, #0x420]        @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8>
   15db8: e59f2420     	ldr	r2, [pc, #0x420]        @ 0x161e0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7ac>
   15dbc: e1a00004     	mov	r0, r4
   15dc0: e08f2002     	add	r2, pc, r2
   15dc4: e7971001     	ldr	r1, [r7, r1]
   15dc8: ebffefa6     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x4168
   15dcc: eaffffa0     	b	0x15c54 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x220> @ imm = #-0x180
   15dd0: e59f340c     	ldr	r3, [pc, #0x40c]        @ 0x161e4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7b0>
   15dd4: e1a00004     	mov	r0, r4
   15dd8: e59f2408     	ldr	r2, [pc, #0x408]        @ 0x161e8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7b4>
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
   15e0c: e59fb3c8     	ldr	r11, [pc, #0x3c8]       @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8>
   15e10: ebfff0d5     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3cac
   15e14: e59f13d0     	ldr	r1, [pc, #0x3d0]        @ 0x161ec <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7b8>
   15e18: e1a00004     	mov	r0, r4
   15e1c: e08f2001     	add	r2, pc, r1
   15e20: e797100b     	ldr	r1, [r7, r11]
   15e24: ebffef8f     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x41c4
   15e28: e5940008     	ldr	r0, [r4, #0x8]
   15e2c: eaffffb6     	b	0x15d0c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x2d8> @ imm = #-0x128
   15e30: e1a00006     	mov	r0, r6
   15e34: ebfff387     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x31e4
   15e38: e3500000     	cmp	r0, #0
   15e3c: 0affff5f     	beq	0x15bc0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x18c> @ imm = #-0x284
   15e40: e59fc3a8     	ldr	r12, [pc, #0x3a8]       @ 0x161f0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7bc>
   15e44: e1a00004     	mov	r0, r4
   15e48: e59f33a4     	ldr	r3, [pc, #0x3a4]        @ 0x161f4 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7c0>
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
   15e7c: e59f9374     	ldr	r9, [pc, #0x374]        @ 0x161f8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7c4>
   15e80: ebfff0b9     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3d1c
   15e84: e59f1350     	ldr	r1, [pc, #0x350]        @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8>
   15e88: e1a00004     	mov	r0, r4
   15e8c: e08f2009     	add	r2, pc, r9
   15e90: e7971001     	ldr	r1, [r7, r1]
   15e94: ebffef73     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x4234
   15e98: eaffff48     	b	0x15bc0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x18c> @ imm = #-0x2e0
   15e9c: e1a00006     	mov	r0, r6
   15ea0: ebfff36c     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x3250
   15ea4: e3500000     	cmp	r0, #0
   15ea8: 0affff84     	beq	0x15cc0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x28c> @ imm = #-0x1f0
   15eac: e59f3348     	ldr	r3, [pc, #0x348]        @ 0x161fc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7c8>
   15eb0: e1a00004     	mov	r0, r4
   15eb4: e59f2344     	ldr	r2, [pc, #0x344]        @ 0x16200 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7cc>
   15eb8: e08f1003     	add	r1, pc, r3
   15ebc: e5c4a000     	strb	r10, [r4]
   15ec0: e08f2002     	add	r2, pc, r2
   15ec4: e5c4a001     	strb	r10, [r4, #0x1]
   15ec8: e5c4a002     	strb	r10, [r4, #0x2]
   15ecc: e5c4a003     	strb	r10, [r4, #0x3]
   15ed0: e584a004     	str	r10, [r4, #0x4]
   15ed4: e584a008     	str	r10, [r4, #0x8]
   15ed8: e584a00c     	str	r10, [r4, #0xc]
   15edc: e5c4a010     	strb	r10, [r4, #0x10]
   15ee0: ebfff1c7     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x38e4
   15ee4: e1a00006     	mov	r0, r6
   15ee8: e59fb2ec     	ldr	r11, [pc, #0x2ec]       @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8>
   15eec: ebfff09e     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3d88
   15ef0: e59f130c     	ldr	r1, [pc, #0x30c]        @ 0x16204 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7d0>
   15ef4: e1a00004     	mov	r0, r4
   15ef8: e08f2001     	add	r2, pc, r1
   15efc: e797100b     	ldr	r1, [r7, r11]
   15f00: ebffef58     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x42a0
   15f04: eaffff6d     	b	0x15cc0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x28c> @ imm = #-0x24c
   15f08: e7974004     	ldr	r4, [r7, r4]
   15f0c: e59f02f4     	ldr	r0, [pc, #0x2f4]        @ 0x16208 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7d4>
   15f10: e59fb2f4     	ldr	r11, [pc, #0x2f4]       @ 0x1620c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7d8>
   15f14: e08f1000     	add	r1, pc, r0
   15f18: e1a00004     	mov	r0, r4
   15f1c: e08f200b     	add	r2, pc, r11
   15f20: e5c4a000     	strb	r10, [r4]
   15f24: e5c4a001     	strb	r10, [r4, #0x1]
   15f28: e5c4a002     	strb	r10, [r4, #0x2]
   15f2c: e5c4a003     	strb	r10, [r4, #0x3]
   15f30: e584a004     	str	r10, [r4, #0x4]
   15f34: e584a008     	str	r10, [r4, #0x8]
   15f38: e584a00c     	str	r10, [r4, #0xc]
   15f3c: e5c4a010     	strb	r10, [r4, #0x10]
   15f40: ebfff1af     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x3944
   15f44: e1a00006     	mov	r0, r6
   15f48: ebfff087     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3de4
   15f4c: e59f1288     	ldr	r1, [pc, #0x288]        @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8>
   15f50: e59fc2b8     	ldr	r12, [pc, #0x2b8]       @ 0x16210 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7dc>
   15f54: e1a00004     	mov	r0, r4
   15f58: e08f200c     	add	r2, pc, r12
   15f5c: e7971001     	ldr	r1, [r7, r1]
   15f60: ebffef40     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x4300
   15f64: eafffed8     	b	0x15acc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x98> @ imm = #-0x4a0
   15f68: e1a00006     	mov	r0, r6
   15f6c: ebfff339     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x331c
   15f70: e3500000     	cmp	r0, #0
   15f74: 1a000054     	bne	0x160cc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x698> @ imm = #0x150
   15f78: e5943008     	ldr	r3, [r4, #0x8]
   15f7c: eaffff15     	b	0x15bd8 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1a4> @ imm = #-0x3ac
   15f80: e1a00006     	mov	r0, r6
   15f84: ebfff333     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x3334
   15f88: e3500000     	cmp	r0, #0
   15f8c: 1a000037     	bne	0x16070 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x63c> @ imm = #0xdc
   15f90: e5940008     	ldr	r0, [r4, #0x8]
   15f94: eaffff34     	b	0x15c6c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x238> @ imm = #-0x330
   15f98: e1a00006     	mov	r0, r6
   15f9c: ebfff32d     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x334c
   15fa0: e3500000     	cmp	r0, #0
   15fa4: 0affff36     	beq	0x15c84 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x250> @ imm = #-0x328
   15fa8: e59f9264     	ldr	r9, [pc, #0x264]        @ 0x16214 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7e0>
   15fac: e1a00004     	mov	r0, r4
   15fb0: e59fc260     	ldr	r12, [pc, #0x260]       @ 0x16218 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7e4>
   15fb4: e08f1009     	add	r1, pc, r9
   15fb8: e5c4a000     	strb	r10, [r4]
   15fbc: e08f200c     	add	r2, pc, r12
   15fc0: e5c4a001     	strb	r10, [r4, #0x1]
   15fc4: e5c4a002     	strb	r10, [r4, #0x2]
   15fc8: e5c4a003     	strb	r10, [r4, #0x3]
   15fcc: e584a004     	str	r10, [r4, #0x4]
   15fd0: e584a008     	str	r10, [r4, #0x8]
   15fd4: e584a00c     	str	r10, [r4, #0xc]
   15fd8: e5c4a010     	strb	r10, [r4, #0x10]
   15fdc: ebfff188     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x39e0
   15fe0: e1a00006     	mov	r0, r6
   15fe4: e59f61f0     	ldr	r6, [pc, #0x1f0]        @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8>
   15fe8: e59fb22c     	ldr	r11, [pc, #0x22c]       @ 0x1621c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7e8>
   15fec: ebfff05e     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3e88
   15ff0: e1a00004     	mov	r0, r4
   15ff4: e08f200b     	add	r2, pc, r11
   15ff8: e7971006     	ldr	r1, [r7, r6]
   15ffc: ebffef19     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x439c
   16000: eaffff1f     	b	0x15c84 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x250> @ imm = #-0x384
   16004: e1a00006     	mov	r0, r6
   16008: ebfff312     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x33b8
   1600c: e3500000     	cmp	r0, #0
   16010: 0afffef6     	beq	0x15bf0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1bc> @ imm = #-0x428
   16014: e59fe204     	ldr	lr, [pc, #0x204]        @ 0x16220 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7ec>
   16018: e1a00004     	mov	r0, r4
   1601c: e59f2200     	ldr	r2, [pc, #0x200]        @ 0x16224 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7f0>
   16020: e08f100e     	add	r1, pc, lr
   16024: e5c4a000     	strb	r10, [r4]
   16028: e08f2002     	add	r2, pc, r2
   1602c: e5c4a001     	strb	r10, [r4, #0x1]
   16030: e5c4a002     	strb	r10, [r4, #0x2]
   16034: e5c4a003     	strb	r10, [r4, #0x3]
   16038: e584a004     	str	r10, [r4, #0x4]
   1603c: e584a008     	str	r10, [r4, #0x8]
   16040: e584a00c     	str	r10, [r4, #0xc]
   16044: e5c4a010     	strb	r10, [r4, #0x10]
   16048: ebfff16d     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x3a4c
   1604c: e1a00006     	mov	r0, r6
   16050: e59f6184     	ldr	r6, [pc, #0x184]        @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8>
   16054: e59fb1cc     	ldr	r11, [pc, #0x1cc]       @ 0x16228 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7f4>
   16058: ebfff043     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3ef4
   1605c: e1a00004     	mov	r0, r4
   16060: e08f200b     	add	r2, pc, r11
   16064: e7971006     	ldr	r1, [r7, r6]
   16068: ebffeefe     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x4408
   1606c: eafffedf     	b	0x15bf0 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x1bc> @ imm = #-0x484
   16070: e59fc1b4     	ldr	r12, [pc, #0x1b4]       @ 0x1622c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7f8>
   16074: e1a00004     	mov	r0, r4
   16078: e59fb1b0     	ldr	r11, [pc, #0x1b0]       @ 0x16230 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7fc>
   1607c: e08f100c     	add	r1, pc, r12
   16080: e5c49000     	strb	r9, [r4]
   16084: e08f200b     	add	r2, pc, r11
   16088: e5c49001     	strb	r9, [r4, #0x1]
   1608c: e5c49002     	strb	r9, [r4, #0x2]
   16090: e5c49003     	strb	r9, [r4, #0x3]
   16094: e5849004     	str	r9, [r4, #0x4]
   16098: e5849008     	str	r9, [r4, #0x8]
   1609c: e584900c     	str	r9, [r4, #0xc]
   160a0: e5c49010     	strb	r9, [r4, #0x10]
   160a4: ebfff156     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x3aa8
   160a8: e1a00006     	mov	r0, r6
   160ac: ebfff02e     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3f48
   160b0: e59f3124     	ldr	r3, [pc, #0x124]        @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8>
   160b4: e59f1178     	ldr	r1, [pc, #0x178]        @ 0x16234 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x800>
   160b8: e1a00004     	mov	r0, r4
   160bc: e08f2001     	add	r2, pc, r1
   160c0: e7971003     	ldr	r1, [r7, r3]
   160c4: ebffeee7     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x4464
   160c8: eaffffb0     	b	0x15f90 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x55c> @ imm = #-0x140
   160cc: e59fe164     	ldr	lr, [pc, #0x164]        @ 0x16238 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x804>
   160d0: e1a00004     	mov	r0, r4
   160d4: e59f2160     	ldr	r2, [pc, #0x160]        @ 0x1623c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x808>
   160d8: e08f100e     	add	r1, pc, lr
   160dc: e5c4a000     	strb	r10, [r4]
   160e0: e08f2002     	add	r2, pc, r2
   160e4: e5c4a001     	strb	r10, [r4, #0x1]
   160e8: e5c4a002     	strb	r10, [r4, #0x2]
   160ec: e5c4a003     	strb	r10, [r4, #0x3]
   160f0: e584a004     	str	r10, [r4, #0x4]
   160f4: e584a008     	str	r10, [r4, #0x8]
   160f8: e584a00c     	str	r10, [r4, #0xc]
   160fc: e5c4a010     	strb	r10, [r4, #0x10]
   16100: ebfff13f     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x3b04
   16104: e1a00006     	mov	r0, r6
   16108: e59fb0cc     	ldr	r11, [pc, #0xcc]        @ 0x161dc <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x7a8>
   1610c: ebfff016     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3fa8
   16110: e59fc128     	ldr	r12, [pc, #0x128]       @ 0x16240 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x80c>
   16114: e1a00004     	mov	r0, r4
   16118: e08f200c     	add	r2, pc, r12
   1611c: e797100b     	ldr	r1, [r7, r11]
   16120: ebffeed0     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x44c0
   16124: eaffff93     	b	0x15f78 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x544> @ imm = #-0x1b4
   16128: ebfff102     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x3bf8
   1612c: e1a00006     	mov	r0, r6
   16130: ebfff004     	bl	0x12148 <__cxa_guard_abort@plt> @ imm = #-0x3ff0
   16134: e59d0008     	ldr	r0, [sp, #0x8]
   16138: ebfff2d5     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0x34ac
   1613c: e1a00008     	mov	r0, r8
   16140: ebfff01b     	bl	0x121b4 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x3f94
   16144: e1a00005     	mov	r0, r5
   16148: ebfff295     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0x35ac
   1614c: ebfff0ff     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0x3c04
   16150: eafffff5     	b	0x1612c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x6f8> @ imm = #-0x2c
   16154: eafffff4     	b	0x1612c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x6f8> @ imm = #-0x30
   16158: eafffff3     	b	0x1612c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x6f8> @ imm = #-0x34
   1615c: eafffff2     	b	0x1612c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x6f8> @ imm = #-0x38
   16160: eafffff1     	b	0x1612c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x6f8> @ imm = #-0x3c
   16164: eafffff6     	b	0x16144 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x710> @ imm = #-0x28
   16168: e1a0000a     	mov	r0, r10
   1616c: ebffef71     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x423c
   16170: eaffffef     	b	0x16134 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x700> @ imm = #-0x44
   16174: e1a0000b     	mov	r0, r11
   16178: ebfff00d     	bl	0x121b4 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x3fcc
   1617c: e28d0018     	add	r0, sp, #24
   16180: ebfff269     	bl	0x12b2c <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x365c
   16184: eaffffea     	b	0x16134 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x700> @ imm = #-0x58
   16188: eafffffb     	b	0x1617c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x748> @ imm = #-0x14
   1618c: e1a00009     	mov	r0, r9
   16190: ebfff2bf     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0x3504
   16194: eafffff3     	b	0x16168 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x734> @ imm = #-0x34
   16198: eaffffe7     	b	0x1613c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x708> @ imm = #-0x64
   1619c: eaffffe2     	b	0x1612c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x6f8> @ imm = #-0x78
   161a0: eaffffe1     	b	0x1612c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x6f8> @ imm = #-0x7c
   161a4: eaffffe2     	b	0x16134 <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x700> @ imm = #-0x78
   161a8: eaffffdf     	b	0x1612c <_ZN15CallerReferenceC2ER21ICommunicationChannel+0x6f8> @ imm = #-0x84
   161ac: 00036ca4     	andeq	r6, r3, r4, lsr #25
   161b0: 000006e0     	andeq	r0, r0, r0, ror #13
   161b4: 000008f0     	strdeq	r0, r1, [r0], -r0
   161b8: 00026424     	andeq	r6, r2, r4, lsr #8
   161bc: 000008b0     	strheq	r0, [r0], -r0
   161c0: 000006f8     	strdeq	r0, r1, [r0], -r8
   161c4: 000007b4     	strheq	r0, [r0], -r4
   161c8: 00024ac4     	andeq	r4, r2, r4, asr #21
   161cc: 00024a50     	andeq	r4, r2, r0, asr r10
   161d0: 000249d0     	ldrdeq	r4, r5, [r2], -r0
   161d4: 00024794     	muleq	r2, r4, r7
   161d8: 00024794     	muleq	r2, r4, r7
   161dc: 000007c8     	andeq	r0, r0, r8, asr #15
   161e0: 00037324     	andeq	r7, r3, r4, lsr #6
   161e4: 00024738     	andeq	r4, r2, r8, lsr r7
   161e8: 00024738     	andeq	r4, r2, r8, lsr r7
   161ec: 000372c8     	andeq	r7, r3, r8, asr #5
   161f0: 000246c8     	andeq	r4, r2, r8, asr #13
   161f4: 000246c8     	andeq	r4, r2, r8, asr #13
   161f8: 00037258     	andeq	r7, r3, r8, asr r2
   161fc: 0002465c     	andeq	r4, r2, r12, asr r6
   16200: 0002465c     	andeq	r4, r2, r12, asr r6
   16204: 000371ec     	andeq	r7, r3, r12, ror #3
   16208: 00024600     	andeq	r4, r2, r0, lsl #12
   1620c: 00024600     	andeq	r4, r2, r0, lsl #12
   16210: 0003718c     	andeq	r7, r3, r12, lsl #3
   16214: 00024560     	andeq	r4, r2, r0, ror #10
   16218: 00024560     	andeq	r4, r2, r0, ror #10
   1621c: 000370f0     	strdeq	r7, r8, [r3], -r0
   16220: 000244f4     	strdeq	r4, r5, [r2], -r4
   16224: 000244f4     	strdeq	r4, r5, [r2], -r4
   16228: 00037084     	andeq	r7, r3, r4, lsl #1
   1622c: 00024498     	muleq	r2, r8, r4
   16230: 00024498     	muleq	r2, r8, r4
   16234: 00037028     	andeq	r7, r3, r8, lsr #32
   16238: 0002443c     	andeq	r4, r2, r12, lsr r4
   1623c: 0002443c     	andeq	r4, r2, r12, lsr r4
   16240: 00036fcc     	andeq	r6, r3, r12, asr #31
