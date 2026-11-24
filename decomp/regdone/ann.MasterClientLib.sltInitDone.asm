
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/UIFramework/HMIMasterClientLib/libHMIMasterClientLib.so.1.0.0:	file format elf32-littlearm

Disassembly of section .text:

375f9ed8 <_ZN18HMIMasterClientLib21sltInitializationDoneEv>:
375f9ed8: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
375f9edc: e1a09000     	mov	r9, r0
375f9ee0: e59f4510     	ldr	r4, [pc, #0x510]        @ 0x375fa3f8 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x520> ; lit@0x375fa3f8 =0x12698
375f9ee4: e24ddf49     	sub	sp, sp, #292
375f9ee8: e59f350c     	ldr	r3, [pc, #0x50c]        @ 0x375fa3fc <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x524> ; lit@0x375fa3fc =0x30c
375f9eec: e28d7050     	add	r7, sp, #80
375f9ef0: e08f4004     	add	r4, pc, r4
375f9ef4: e28d8020     	add	r8, sp, #32
375f9ef8: e7940003     	ldr	r0, [r4, r3] ; [r4+0x30c] 0x3760c89c SYM __stack_chk_guard
375f9efc: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x3760c89c SYM __stack_chk_guard
375f9f00: e58d0008     	str	r0, [sp, #0x8]
375f9f04: e58d111c     	str	r1, [sp, #0x11c]
375f9f08: ebfff540     	bl	0x375f7410 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x2b00
375f9f0c: e59f24ec     	ldr	r2, [pc, #0x4ec]        @ 0x375fa400 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x528> ; lit@0x375fa400 =0x84a0
375f9f10: e3a01004     	mov	r1, #4
375f9f14: e1a05000     	mov	r5, r0
375f9f18: e08f0002     	add	r0, pc, r2
375f9f1c: ebfff505     	bl	0x375f7338 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x2bec
375f9f20: e1a01005     	mov	r1, r5
375f9f24: e1a02008     	mov	r2, r8
375f9f28: e3a03004     	mov	r3, #4
375f9f2c: e58d0020     	str	r0, [sp, #0x20]
375f9f30: e1a00007     	mov	r0, r7
375f9f34: ebfff556     	bl	0x375f7494 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x2aa8
375f9f38: e59f64c4     	ldr	r6, [pc, #0x4c4]        @ 0x375fa404 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x52c> ; lit@0x375fa404 =0x8480
375f9f3c: e1a00007     	mov	r0, r7
375f9f40: e08f1006     	add	r1, pc, r6
375f9f44: ebfff4dd     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x2c8c
375f9f48: e28d5040     	add	r5, sp, #64
375f9f4c: e599b008     	ldr	r11, [r9, #0x8]
375f9f50: e1a0a000     	mov	r10, r0
375f9f54: e28b1010     	add	r1, r11, #16
375f9f58: e1a00005     	mov	r0, r5
375f9f5c: ebfff4bc     	bl	0x375f7254 <_ZN7QString13toUtf8_helperERKS_@plt> @ imm = #-0x2d10
375f9f60: e59de040     	ldr	lr, [sp, #0x40]
375f9f64: e28d6030     	add	r6, sp, #48
375f9f68: e28db01c     	add	r11, sp, #28
375f9f6c: e1a00006     	mov	r0, r6
375f9f70: e59ec00c     	ldr	r12, [lr, #0xc]
375f9f74: e1a0300b     	mov	r3, r11
375f9f78: e59e2004     	ldr	r2, [lr, #0x4]
375f9f7c: e08e100c     	add	r1, lr, r12
375f9f80: ebfff4dd     	bl	0x375f72fc <_ZNSsC1EPKcjRKSaIcE@plt> @ imm = #-0x2c8c
375f9f84: e59d0040     	ldr	r0, [sp, #0x40]
375f9f88: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x375fa404 =0x8480
375f9f8c: e3530000     	cmp	r3, #0
375f9f90: 1a000081     	bne	0x375fa19c <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x2c4> @ imm = #0x204
375f9f94: e3a01001     	mov	r1, #1
375f9f98: e3a02004     	mov	r2, #4
375f9f9c: ebfff548     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2ae0
375f9fa0: e1a0000a     	mov	r0, r10
375f9fa4: e1a01006     	mov	r1, r6
375f9fa8: ebfff587     	bl	0x375f75cc <_ZN6logger9LogBufferlsERKSs@plt> @ imm = #-0x29e4
375f9fac: e59f0454     	ldr	r0, [pc, #0x454]        @ 0x375fa408 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x530> ; lit@0x375fa408 =0x248
375f9fb0: e59de030     	ldr	lr, [sp, #0x30]
375f9fb4: e7942000     	ldr	r2, [r4, r0] ; [r4+0x248] 0x3760c7d8 SYM _ZNSs4_Rep20_S_empty_rep_storageE
375f9fb8: e24e000c     	sub	r0, lr, #12
375f9fbc: e1500002     	cmp	r0, r2
375f9fc0: 1a0000d2     	bne	0x375fa310 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x438> @ imm = #0x348
375f9fc4: e1a0000a     	mov	r0, r10
375f9fc8: e59fa43c     	ldr	r10, [pc, #0x43c]       @ 0x375fa40c <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x534> ; lit@0x375fa40c =0x854c
375f9fcc: e08f100a     	add	r1, pc, r10
375f9fd0: ebfff4ba     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x2d18
375f9fd4: e1a00007     	mov	r0, r7
375f9fd8: ebfff5ae     	bl	0x375f7698 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x2948
375f9fdc: e59d0020     	ldr	r0, [sp, #0x20]
375f9fe0: e5907000     	ldr	r7, [r0] ; [r0+0x0] 0x376023c0 "HMCL"
375f9fe4: e3570000     	cmp	r7, #0
375f9fe8: 1a000060     	bne	0x375fa170 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x298> @ imm = #0x180
375f9fec: e3a01002     	mov	r1, #2
375f9ff0: e3a02004     	mov	r2, #4
375f9ff4: ebfff532     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2b38
375f9ff8: e5999008     	ldr	r9, [r9, #0x8]
375f9ffc: e599700c     	ldr	r7, [r9, #0xc]
375fa000: e3570000     	cmp	r7, #0
375fa004: 0a000052     	beq	0x375fa154 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x27c> @ imm = #0x148
375fa008: e59f0400     	ldr	r0, [pc, #0x400]        @ 0x375fa410 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x538> ; lit@0x375fa410 =0x2b8
375fa00c: e289a014     	add	r10, r9, #20
375fa010: e7942000     	ldr	r2, [r4, r0] ; [r4+0x2b8] 0x3760c848 SYM _ZZN11QMetaTypeIdIN20ClientIdentification8ClientIdEE14qt_metatype_idEvE11metatyp
375fa014: e58d200c     	str	r2, [sp, #0xc]
375fa018: e5929000     	ldr	r9, [r2] ; [r2+0x0] 0x3760c848 SYM _ZZN11QMetaTypeIdIN20ClientIdentification8ClientIdEE14qt_metatype_idEvE11metatyp
375fa01c: f57ff05f     	dmb	sy
375fa020: e3590000     	cmp	r9, #0
375fa024: 11a01009     	movne	r1, r9
375fa028: 0a00008c     	beq	0x375fa260 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x388> @ imm = #0x230
375fa02c: e1a0200a     	mov	r2, r10
375fa030: e1a00008     	mov	r0, r8
375fa034: e3a03000     	mov	r3, #0
375fa038: ebfff5ab     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x2954
375fa03c: e59da028     	ldr	r10, [sp, #0x28]
375fa040: e59d2038     	ldr	r2, [sp, #0x38]
375fa044: e3a01000     	mov	r1, #0
375fa048: e5ddc02b     	ldrb	r12, [sp, #0x2b]
375fa04c: eddd0b08     	vldr	d16, [sp, #32]
375fa050: e7dd201a     	bfi	r2, r10, #0, #30
375fa054: e59fe3b8     	ldr	lr, [pc, #0x3b8]        @ 0x375fa414 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x53c> ; lit@0x375fa414 =0x364
375fa058: e7dda011     	bfi	r10, r1, #0, #30
375fa05c: e7e0935c     	ubfx	r9, r12, #0x6, #0x1
375fa060: e1a00c22     	lsr	r0, r2, #24
375fa064: e1a0c3ac     	lsr	r12, r12, #7
375fa068: e7c60319     	bfi	r0, r9, #6, #1
375fa06c: e7e53c5a     	ubfx	r3, r10, #0x18, #0x6
375fa070: e58da028     	str	r10, [sp, #0x28]
375fa074: edcd0b0c     	vstr	d16, [sp, #48]
375fa078: e58d2038     	str	r2, [sp, #0x38]
375fa07c: e7c7039c     	bfi	r0, r12, #7, #1
375fa080: e58d1020     	str	r1, [sp, #0x20]
375fa084: e383a080     	orr	r10, r3, #128
375fa088: e5cd003b     	strb	r0, [sp, #0x3b]
375fa08c: e5cda02b     	strb	r10, [sp, #0x2b]
375fa090: e59f1380     	ldr	r1, [pc, #0x380]        @ 0x375fa418 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x540> ; lit@0x375fa418 =0x22c
375fa094: e794200e     	ldr	r2, [r4, lr] ; [r4+0x364] 0x3760c8f4 SYM _ZN9QListData11shared_nullE
375fa098: e58d2014     	str	r2, [sp, #0x14]
375fa09c: e7949001     	ldr	r9, [r4, r1] ; [r4+0x22c] 0x3760c7bc SYM _ZZN11QMetaTypeIdI12QDBusVariantE14qt_metatype_idEvE11metatype_id
375fa0a0: e5991000     	ldr	r1, [r9] ; [r9+0x0] 0x3760c7bc SYM _ZZN11QMetaTypeIdI12QDBusVariantE14qt_metatype_idEvE11metatype_id
375fa0a4: f57ff05f     	dmb	sy
375fa0a8: e3510000     	cmp	r1, #0
375fa0ac: 0a00004a     	beq	0x375fa1dc <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x304> @ imm = #0x128
375fa0b0: e1a00005     	mov	r0, r5
375fa0b4: e1a02006     	mov	r2, r6
375fa0b8: e3a03000     	mov	r3, #0
375fa0bc: ebfff58a     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x29d8
375fa0c0: e28d9014     	add	r9, sp, #20
375fa0c4: e1a01005     	mov	r1, r5
375fa0c8: e1a00009     	mov	r0, r9
375fa0cc: ebfff4d5     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x2cac
375fa0d0: e1a00005     	mov	r0, r5
375fa0d4: e28db018     	add	r11, sp, #24
375fa0d8: ebfff4ae     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2d48
375fa0dc: e59f0338     	ldr	r0, [pc, #0x338]        @ 0x375fa41c <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x544> ; lit@0x375fa41c =0x29c
375fa0e0: e1a01007     	mov	r1, r7
375fa0e4: e3a02000     	mov	r2, #0
375fa0e8: e1a03005     	mov	r3, r5
375fa0ec: e7944000     	ldr	r4, [r4, r0] ; [r4+0x29c] 0x3760c82c SYM _ZZZN17ClientBrokerProxy21sltInitializationDoneERK12QDBusVariantENKUlvE_clEvE15q
375fa0f0: e1a0000b     	mov	r0, r11
375fa0f4: e58d9000     	str	r9, [sp]
375fa0f8: e58d4040     	str	r4, [sp, #0x40]
375fa0fc: ebfff574     	bl	0x375f76d4 <_ZN22QDBusAbstractInterface20callWithArgumentListEN5QDBus8CallModeERK7QStringRK5QListI8QVariantE@plt> @ imm = #-0x2a30
375fa100: e1a0000b     	mov	r0, r11
375fa104: ebfff51b     	bl	0x375f7578 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x2b94
375fa108: e59d0040     	ldr	r0, [sp, #0x40]
375fa10c: e5905000     	ldr	r5, [r0] ; [r0+0x0] 0x375fa41c =0x29c
375fa110: e3550000     	cmp	r5, #0
375fa114: 0a00002c     	beq	0x375fa1cc <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x2f4> @ imm = #0xb0
375fa118: e3750001     	cmn	r5, #1
375fa11c: 0a000006     	beq	0x375fa13c <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x264> @ imm = #0x18
375fa120: e1907f9f     	ldrex	r7, [r0]
375fa124: e2477001     	sub	r7, r7, #1
375fa128: e1801f97     	strex	r1, r7, [r0]
375fa12c: e3310000     	teq	r1, #0
375fa130: 1afffffa     	bne	0x375fa120 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x248> @ imm = #-0x18
375fa134: e3570000     	cmp	r7, #0
375fa138: 0a000022     	beq	0x375fa1c8 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x2f0> @ imm = #0x88
375fa13c: e1a00009     	mov	r0, r9
375fa140: ebfff4d0     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x2cc0
375fa144: e1a00006     	mov	r0, r6
375fa148: ebfff492     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2db8
375fa14c: e1a00008     	mov	r0, r8
375fa150: ebfff490     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2dc0
375fa154: e59d6008     	ldr	r6, [sp, #0x8]
375fa158: e59d811c     	ldr	r8, [sp, #0x11c]
375fa15c: e5961000     	ldr	r1, [r6] ; [r6+0x0] 0x375fa404 =0x8480
375fa160: e1580001     	cmp	r8, r1
375fa164: 1a00007a     	bne	0x375fa354 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x47c> @ imm = #0x1e8
375fa168: e28ddf49     	add	sp, sp, #292
375fa16c: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
375fa170: e3770001     	cmn	r7, #1
375fa174: 0affff9f     	beq	0x375f9ff8 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x120> @ imm = #-0x184
375fa178: e1901f9f     	ldrex	r1, [r0]
375fa17c: e2411001     	sub	r1, r1, #1
375fa180: e1802f91     	strex	r2, r1, [r0]
375fa184: e3320000     	teq	r2, #0
375fa188: 1afffffa     	bne	0x375fa178 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x2a0> @ imm = #-0x18
375fa18c: e3510000     	cmp	r1, #0
375fa190: 1affff98     	bne	0x375f9ff8 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x120> @ imm = #-0x1a0
375fa194: e59d0020     	ldr	r0, [sp, #0x20]
375fa198: eaffff93     	b	0x375f9fec <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x114> @ imm = #-0x1b4
375fa19c: e3730001     	cmn	r3, #1
375fa1a0: 0affff7e     	beq	0x375f9fa0 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0xc8> @ imm = #-0x208
375fa1a4: e1901f9f     	ldrex	r1, [r0]
375fa1a8: e2411001     	sub	r1, r1, #1
375fa1ac: e1802f91     	strex	r2, r1, [r0]
375fa1b0: e3320000     	teq	r2, #0
375fa1b4: 1afffffa     	bne	0x375fa1a4 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x2cc> @ imm = #-0x18
375fa1b8: e3510000     	cmp	r1, #0
375fa1bc: 1affff77     	bne	0x375f9fa0 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0xc8> @ imm = #-0x224
375fa1c0: e59d0040     	ldr	r0, [sp, #0x40]
375fa1c4: eaffff72     	b	0x375f9f94 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0xbc> @ imm = #-0x238
375fa1c8: e59d0040     	ldr	r0, [sp, #0x40]
375fa1cc: e3a01002     	mov	r1, #2
375fa1d0: e3a02004     	mov	r2, #4
375fa1d4: ebfff4ba     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2d18
375fa1d8: eaffffd7     	b	0x375fa13c <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x264> @ imm = #-0xa4
375fa1dc: e59fe23c     	ldr	lr, [pc, #0x23c]        @ 0x375fa420 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x548> ; lit@0x375fa420 =0x8194
375fa1e0: e1a0000b     	mov	r0, r11
375fa1e4: e08f100e     	add	r1, pc, lr
375fa1e8: ebfff4d3     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2cb4
375fa1ec: e59fa230     	ldr	r10, [pc, #0x230]       @ 0x375fa424 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x54c> ; lit@0x375fa424 =0x380
375fa1f0: e300e103     	movw	lr, #0x103
375fa1f4: e59f222c     	ldr	r2, [pc, #0x22c]        @ 0x375fa428 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x550> ; lit@0x375fa428 =0x350
375fa1f8: e3a0c000     	mov	r12, #0
375fa1fc: e1a0000b     	mov	r0, r11
375fa200: e3a03010     	mov	r3, #16
375fa204: e794100a     	ldr	r1, [r4, r10]
375fa208: e7942002     	ldr	r2, [r4, r2]
375fa20c: e58de000     	str	lr, [sp]
375fa210: e58dc004     	str	r12, [sp, #0x4]
375fa214: ebfff543     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x2af4
375fa218: e1a0b000     	mov	r11, r0
375fa21c: e59d001c     	ldr	r0, [sp, #0x1c]
375fa220: e5903000     	ldr	r3, [r0]
375fa224: e3530000     	cmp	r3, #0
375fa228: 0a000034     	beq	0x375fa300 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x428> @ imm = #0xd0
375fa22c: e3730001     	cmn	r3, #1
375fa230: 0a000006     	beq	0x375fa250 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x378> @ imm = #0x18
375fa234: e190af9f     	ldrex	r10, [r0]
375fa238: e24aa001     	sub	r10, r10, #1
375fa23c: e1801f9a     	strex	r1, r10, [r0]
375fa240: e3310000     	teq	r1, #0
375fa244: 1afffffa     	bne	0x375fa234 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x35c> @ imm = #-0x18
375fa248: e35a0000     	cmp	r10, #0
375fa24c: 0a00002a     	beq	0x375fa2fc <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x424> @ imm = #0xa8
375fa250: f57ff05f     	dmb	sy
375fa254: e589b000     	str	r11, [r9]
375fa258: e1a0100b     	mov	r1, r11
375fa25c: eaffff93     	b	0x375fa0b0 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x1d8> @ imm = #-0x1b4
375fa260: e59fe1c4     	ldr	lr, [pc, #0x1c4]        @ 0x375fa42c <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x554> ; lit@0x375fa42c =0x8130
375fa264: e1a00005     	mov	r0, r5
375fa268: e08f100e     	add	r1, pc, lr
375fa26c: ebfff4b2     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2d38
375fa270: e59f31b8     	ldr	r3, [pc, #0x1b8]        @ 0x375fa430 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x558> ; lit@0x375fa430 =0x354
375fa274: e59f21b8     	ldr	r2, [pc, #0x1b8]        @ 0x375fa434 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x55c> ; lit@0x375fa434 =0x2bc
375fa278: e300c103     	movw	r12, #0x103
375fa27c: e1a00005     	mov	r0, r5
375fa280: e7941003     	ldr	r1, [r4, r3]
375fa284: e3a03004     	mov	r3, #4
375fa288: e7942002     	ldr	r2, [r4, r2]
375fa28c: e58d9004     	str	r9, [sp, #0x4]
375fa290: e58dc000     	str	r12, [sp]
375fa294: ebfff523     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x2b74
375fa298: e59d3040     	ldr	r3, [sp, #0x40]
375fa29c: e1a09000     	mov	r9, r0
375fa2a0: e5931000     	ldr	r1, [r3]
375fa2a4: e3510000     	cmp	r1, #0
375fa2a8: 0a00000e     	beq	0x375fa2e8 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x410> @ imm = #0x38
375fa2ac: e3710001     	cmn	r1, #1
375fa2b0: 0a000006     	beq	0x375fa2d0 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x3f8> @ imm = #0x18
375fa2b4: e193ef9f     	ldrex	lr, [r3]
375fa2b8: e24ee001     	sub	lr, lr, #1
375fa2bc: e1830f9e     	strex	r0, lr, [r3]
375fa2c0: e3300000     	teq	r0, #0
375fa2c4: 1afffffa     	bne	0x375fa2b4 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x3dc> @ imm = #-0x18
375fa2c8: e35e0000     	cmp	lr, #0
375fa2cc: 0a000004     	beq	0x375fa2e4 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x40c> @ imm = #0x10
375fa2d0: f57ff05f     	dmb	sy
375fa2d4: e59d000c     	ldr	r0, [sp, #0xc]
375fa2d8: e1a01009     	mov	r1, r9
375fa2dc: e5809000     	str	r9, [r0]
375fa2e0: eaffff51     	b	0x375fa02c <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x154> @ imm = #-0x2bc
375fa2e4: e59d3040     	ldr	r3, [sp, #0x40]
375fa2e8: e1a00003     	mov	r0, r3
375fa2ec: e3a01001     	mov	r1, #1
375fa2f0: e3a02004     	mov	r2, #4
375fa2f4: ebfff472     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2e38
375fa2f8: eafffff4     	b	0x375fa2d0 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x3f8> @ imm = #-0x30
375fa2fc: e59d001c     	ldr	r0, [sp, #0x1c]
375fa300: e3a01001     	mov	r1, #1
375fa304: e3a02004     	mov	r2, #4
375fa308: ebfff46d     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2e4c
375fa30c: eaffffcf     	b	0x375fa250 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x378> @ imm = #-0xc4
375fa310: e59fc120     	ldr	r12, [pc, #0x120]       @ 0x375fa438 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x560> ; lit@0x375fa438 =0x2f4
375fa314: e2802008     	add	r2, r0, #8
375fa318: e794300c     	ldr	r3, [r4, r12]
375fa31c: e3530000     	cmp	r3, #0
375fa320: 0a00002f     	beq	0x375fa3e4 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x50c> @ imm = #0xbc
375fa324: f57ff05f     	dmb	sy
375fa328: e192ef9f     	ldrex	lr, [r2]
375fa32c: e24e3001     	sub	r3, lr, #1
375fa330: e182cf93     	strex	r12, r3, [r2]
375fa334: e35c0000     	cmp	r12, #0
375fa338: 1afffffa     	bne	0x375fa328 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x450> @ imm = #-0x18
375fa33c: f57ff05f     	dmb	sy
375fa340: e35e0000     	cmp	lr, #0
375fa344: caffff1e     	bgt	0x375f9fc4 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0xec> @ imm = #-0x388
375fa348: e1a01005     	mov	r1, r5
375fa34c: ebfff4a7     	bl	0x375f75f0 <_ZNSs4_Rep10_M_destroyERKSaIcE@plt> @ imm = #-0x2d64
375fa350: eaffff1b     	b	0x375f9fc4 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0xec> @ imm = #-0x394
375fa354: ebfff3cd     	bl	0x375f7290 <__stack_chk_fail@plt> @ imm = #-0x30cc
375fa358: e59d9030     	ldr	r9, [sp, #0x30]
375fa35c: e28d1018     	add	r1, sp, #24
375fa360: e249000c     	sub	r0, r9, #12
375fa364: ebfff45c     	bl	0x375f74dc <_ZNSs4_Rep10_M_disposeERKSaIcE@plt> @ imm = #-0x2e90
375fa368: e1a00007     	mov	r0, r7
375fa36c: ebfff4c9     	bl	0x375f7698 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x2cdc
375fa370: e1a00008     	mov	r0, r8
375fa374: ebfff440     	bl	0x375f747c <_ZN7QStringD1Ev@plt> @ imm = #-0x2f00
375fa378: ebfff499     	bl	0x375f75e4 <__cxa_end_cleanup@plt> @ imm = #-0x2d9c
375fa37c: e1a00005     	mov	r0, r5
375fa380: ebfff380     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x3200
375fa384: eafffff7     	b	0x375fa368 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x490> @ imm = #-0x24
375fa388: eafffff6     	b	0x375fa368 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x490> @ imm = #-0x28
375fa38c: e1a00005     	mov	r0, r5
375fa390: ebfff400     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x3000
375fa394: e1a00009     	mov	r0, r9
375fa398: ebfff43a     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x2f18
375fa39c: e1a00006     	mov	r0, r6
375fa3a0: ebfff3fc     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x3010
375fa3a4: e1a00008     	mov	r0, r8
375fa3a8: ebfff3fa     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x3018
375fa3ac: ebfff48c     	bl	0x375f75e4 <__cxa_end_cleanup@plt> @ imm = #-0x2dd0
375fa3b0: e1a0000b     	mov	r0, r11
375fa3b4: e28d9014     	add	r9, sp, #20
375fa3b8: ebfff372     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x3238
375fa3bc: eafffff4     	b	0x375fa394 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x4bc> @ imm = #-0x30
375fa3c0: e1a00005     	mov	r0, r5
375fa3c4: ebfff36f     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x3244
375fa3c8: ebfff485     	bl	0x375f75e4 <__cxa_end_cleanup@plt> @ imm = #-0x2dec
375fa3cc: e28d9014     	add	r9, sp, #20
375fa3d0: eaffffef     	b	0x375fa394 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x4bc> @ imm = #-0x44
375fa3d4: e1a00005     	mov	r0, r5
375fa3d8: ebfff427     	bl	0x375f747c <_ZN7QStringD1Ev@plt> @ imm = #-0x2f64
375fa3dc: eaffffec     	b	0x375fa394 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x4bc> @ imm = #-0x50
375fa3e0: eaffffe2     	b	0x375fa370 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x498> @ imm = #-0x78
375fa3e4: e51ec004     	ldr	r12, [lr, #-0x4]
375fa3e8: e24c1001     	sub	r1, r12, #1
375fa3ec: e50e1004     	str	r1, [lr, #-0x4]
375fa3f0: e1a0e00c     	mov	lr, r12
375fa3f4: eaffffd1     	b	0x375fa340 <_ZN18HMIMasterClientLib21sltInitializationDoneEv+0x468> @ imm = #-0xbc
375fa3f8: 00012698     	muleq	r1, r8, r6
375fa3fc: 0000030c     	andeq	r0, r0, r12, lsl #6
375fa400: 000084a0     	andeq	r8, r0, r0, lsr #9
375fa404: 00008480     	andeq	r8, r0, r0, lsl #9
375fa408: 00000248     	andeq	r0, r0, r8, asr #4
375fa40c: 0000854c     	andeq	r8, r0, r12, asr #10
375fa410: 000002b8     	strheq	r0, [r0], -r8
375fa414: 00000364     	andeq	r0, r0, r4, ror #6
375fa418: 0000022c     	andeq	r0, r0, r12, lsr #4
375fa41c: 0000029c     	muleq	r0, r12, r2
375fa420: 00008194     	muleq	r0, r4, r1
375fa424: 00000380     	andeq	r0, r0, r0, lsl #7
375fa428: 00000350     	andeq	r0, r0, r0, asr r3
375fa42c: 00008130     	andeq	r8, r0, r0, lsr r1
375fa430: 00000354     	andeq	r0, r0, r4, asr r3
375fa434: 000002bc     	strheq	r0, [r0], -r12
375fa438: 000002f4     	strdeq	r0, r1, [r0], -r4
