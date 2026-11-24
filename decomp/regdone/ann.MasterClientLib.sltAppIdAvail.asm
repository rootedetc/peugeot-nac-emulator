
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/UIFramework/HMIMasterClientLib/libHMIMasterClientLib.so.1.0.0:	file format elf32-littlearm

Disassembly of section .text:

375fa43c <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy>:
375fa43c: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
375fa440: ed2d8b02     	vpush	{d8}
375fa444: e1a0a000     	mov	r10, r0
375fa448: e59f4564     	ldr	r4, [pc, #0x564]        @ 0x375fa9b4 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x578> ; lit@0x375fa9b4 =0x12130
375fa44c: ec432b18     	vmov	d8, r2, r3
375fa450: e59f1560     	ldr	r1, [pc, #0x560]        @ 0x375fa9b8 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x57c> ; lit@0x375fa9b8 =0x30c
375fa454: e24ddf4f     	sub	sp, sp, #316
375fa458: e08f4004     	add	r4, pc, r4
375fa45c: e28d7068     	add	r7, sp, #104
375fa460: e28d8038     	add	r8, sp, #56
375fa464: e7940001     	ldr	r0, [r4, r1] ; [r4+0x30c] 0x3760c89c SYM __stack_chk_guard
375fa468: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x3760c89c SYM __stack_chk_guard
375fa46c: e58d0008     	str	r0, [sp, #0x8]
375fa470: e58d3134     	str	r3, [sp, #0x134]
375fa474: ebfff3e5     	bl	0x375f7410 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x306c
375fa478: e59f253c     	ldr	r2, [pc, #0x53c]        @ 0x375fa9bc <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x580> ; lit@0x375fa9bc =0x7f34
375fa47c: e3a01004     	mov	r1, #4
375fa480: e1a05000     	mov	r5, r0
375fa484: e08f0002     	add	r0, pc, r2
375fa488: ebfff3aa     	bl	0x375f7338 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x3158
375fa48c: e1a01005     	mov	r1, r5
375fa490: e1a02008     	mov	r2, r8
375fa494: e3a03004     	mov	r3, #4
375fa498: e58d0038     	str	r0, [sp, #0x38]
375fa49c: e1a00007     	mov	r0, r7
375fa4a0: ebfff3fb     	bl	0x375f7494 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x3014
375fa4a4: e59f6514     	ldr	r6, [pc, #0x514]        @ 0x375fa9c0 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x584> ; lit@0x375fa9c0 =0x7f14
375fa4a8: e1a00007     	mov	r0, r7
375fa4ac: e08f1006     	add	r1, pc, r6
375fa4b0: ebfff382     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x31f8
375fa4b4: e28d5058     	add	r5, sp, #88
375fa4b8: e59a9008     	ldr	r9, [r10, #0x8]
375fa4bc: e1a0b000     	mov	r11, r0
375fa4c0: e2891010     	add	r1, r9, #16
375fa4c4: e1a00005     	mov	r0, r5
375fa4c8: ebfff361     	bl	0x375f7254 <_ZN7QString13toUtf8_helperERKS_@plt> @ imm = #-0x327c
375fa4cc: e59de058     	ldr	lr, [sp, #0x58]
375fa4d0: e28d6048     	add	r6, sp, #72
375fa4d4: e28d9028     	add	r9, sp, #40
375fa4d8: e1a00006     	mov	r0, r6
375fa4dc: e59ec00c     	ldr	r12, [lr, #0xc]
375fa4e0: e1a03009     	mov	r3, r9
375fa4e4: e59e2004     	ldr	r2, [lr, #0x4]
375fa4e8: e08e100c     	add	r1, lr, r12
375fa4ec: ebfff382     	bl	0x375f72fc <_ZNSsC1EPKcjRKSaIcE@plt> @ imm = #-0x31f8
375fa4f0: e59d0058     	ldr	r0, [sp, #0x58]
375fa4f4: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x375fa9c0 =0x7f14
375fa4f8: e3510000     	cmp	r1, #0
375fa4fc: 1a000092     	bne	0x375fa74c <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x310> @ imm = #0x248
375fa500: e3a01001     	mov	r1, #1
375fa504: e3a02004     	mov	r2, #4
375fa508: ebfff3ed     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x304c
375fa50c: e1a0000b     	mov	r0, r11
375fa510: e1a01006     	mov	r1, r6
375fa514: ebfff42c     	bl	0x375f75cc <_ZN6logger9LogBufferlsERKSs@plt> @ imm = #-0x2f50
375fa518: e59f04a4     	ldr	r0, [pc, #0x4a4]        @ 0x375fa9c4 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x588> ; lit@0x375fa9c4 =0x248
375fa51c: e59de048     	ldr	lr, [sp, #0x48]
375fa520: e7942000     	ldr	r2, [r4, r0] ; [r4+0x248] 0x3760c7d8 SYM _ZNSs4_Rep20_S_empty_rep_storageE
375fa524: e24e000c     	sub	r0, lr, #12
375fa528: e1500002     	cmp	r0, r2
375fa52c: 1a0000e3     	bne	0x375fa8c0 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x484> @ imm = #0x38c
375fa530: e1a0000b     	mov	r0, r11
375fa534: e59fb48c     	ldr	r11, [pc, #0x48c]       @ 0x375fa9c8 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x58c> ; lit@0x375fa9c8 =0x7ffc
375fa538: e08f100b     	add	r1, pc, r11
375fa53c: ebfff35f     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x3284
375fa540: ec532b18     	vmov	r2, r3, d8
375fa544: ebfff47d     	bl	0x375f7740 <_ZN6logger9LogBufferlsEy@plt> @ imm = #-0x2e0c
375fa548: e59f247c     	ldr	r2, [pc, #0x47c]        @ 0x375fa9cc <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x590> ; lit@0x375fa9cc =0x7fc8
375fa54c: e08f1002     	add	r1, pc, r2
375fa550: ebfff35a     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x3298
375fa554: e1a00007     	mov	r0, r7
375fa558: ebfff44e     	bl	0x375f7698 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x2ec8
375fa55c: e59d0038     	ldr	r0, [sp, #0x38]
375fa560: e5907000     	ldr	r7, [r0] ; [r0+0x0] 0x376023c0 "HMCL"
375fa564: e3570000     	cmp	r7, #0
375fa568: 1a00006c     	bne	0x375fa720 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x2e4> @ imm = #0x1b0
375fa56c: e3a01002     	mov	r1, #2
375fa570: e3a02004     	mov	r2, #4
375fa574: ebfff3d2     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x30b8
375fa578: e59aa008     	ldr	r10, [r10, #0x8]
375fa57c: e59a700c     	ldr	r7, [r10, #0xc]
375fa580: e3570000     	cmp	r7, #0
375fa584: 0a00005d     	beq	0x375fa700 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x2c4> @ imm = #0x174
375fa588: e59f0440     	ldr	r0, [pc, #0x440]        @ 0x375fa9d0 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x594> ; lit@0x375fa9d0 =0x2b8
375fa58c: e28aa014     	add	r10, r10, #20
375fa590: e794e000     	ldr	lr, [r4, r0] ; [r4+0x2b8] 0x3760c848 SYM _ZZN11QMetaTypeIdIN20ClientIdentification8ClientIdEE14qt_metatype_idEvE11metatyp
375fa594: e58de00c     	str	lr, [sp, #0xc]
375fa598: e59eb000     	ldr	r11, [lr] ; [r14+0x0] 0x3760c848 SYM _ZZN11QMetaTypeIdIN20ClientIdentification8ClientIdEE14qt_metatype_idEvE11metatyp
375fa59c: f57ff05f     	dmb	sy
375fa5a0: e35b0000     	cmp	r11, #0
375fa5a4: 11a0100b     	movne	r1, r11
375fa5a8: 0a000099     	beq	0x375fa814 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x3d8> @ imm = #0x264
375fa5ac: e1a0200a     	mov	r2, r10
375fa5b0: e1a00009     	mov	r0, r9
375fa5b4: e3a03000     	mov	r3, #0
375fa5b8: e59fa414     	ldr	r10, [pc, #0x414]       @ 0x375fa9d4 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x598> ; lit@0x375fa9d4 =0x364
375fa5bc: ebfff44a     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x2ed8
375fa5c0: e59db030     	ldr	r11, [sp, #0x30]
375fa5c4: e59d1040     	ldr	r1, [sp, #0x40]
375fa5c8: e3a03000     	mov	r3, #0
375fa5cc: e5dde033     	ldrb	lr, [sp, #0x33]
375fa5d0: ed8d8b08     	vstr	d8, [sp, #32]
375fa5d4: e7dd101b     	bfi	r1, r11, #0, #30
375fa5d8: e7ddb013     	bfi	r11, r3, #0, #30
375fa5dc: e7e0235e     	ubfx	r2, lr, #0x6, #0x1
375fa5e0: e58d1040     	str	r1, [sp, #0x40]
375fa5e4: e1a0cc21     	lsr	r12, r1, #24
375fa5e8: e1a003ae     	lsr	r0, lr, #7
375fa5ec: e7c6c312     	bfi	r12, r2, #6, #1
375fa5f0: e7e51c5b     	ubfx	r1, r11, #0x18, #0x6
375fa5f4: e58db030     	str	r11, [sp, #0x30]
375fa5f8: eddd0b0a     	vldr	d16, [sp, #40]
375fa5fc: e381b080     	orr	r11, r1, #128
375fa600: e58d3028     	str	r3, [sp, #0x28]
375fa604: e5cdb033     	strb	r11, [sp, #0x33]
375fa608: edcd0b0e     	vstr	d16, [sp, #56]
375fa60c: e7c7c390     	bfi	r12, r0, #7, #1
375fa610: e59f33c0     	ldr	r3, [pc, #0x3c0]        @ 0x375fa9d8 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x59c> ; lit@0x375fa9d8 =0x22c
375fa614: e5cdc043     	strb	r12, [sp, #0x43]
375fa618: e794e00a     	ldr	lr, [r4, r10] ; [r4+0x364] 0x3760c8f4 SYM _ZN9QListData11shared_nullE
375fa61c: e58de014     	str	lr, [sp, #0x14]
375fa620: e794a003     	ldr	r10, [r4, r3] ; [r4+0x22c] 0x3760c7bc SYM _ZZN11QMetaTypeIdI12QDBusVariantE14qt_metatype_idEvE11metatype_id
375fa624: e59a1000     	ldr	r1, [r10] ; [r10+0x0] 0x3760c7bc SYM _ZZN11QMetaTypeIdI12QDBusVariantE14qt_metatype_idEvE11metatype_id
375fa628: f57ff05f     	dmb	sy
375fa62c: e3510000     	cmp	r1, #0
375fa630: 0a000055     	beq	0x375fa78c <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x350> @ imm = #0x154
375fa634: e1a00005     	mov	r0, r5
375fa638: e1a02008     	mov	r2, r8
375fa63c: e3a03000     	mov	r3, #0
375fa640: ebfff429     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x2f5c
375fa644: e28da014     	add	r10, sp, #20
375fa648: e1a01005     	mov	r1, r5
375fa64c: e1a0000a     	mov	r0, r10
375fa650: ebfff374     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x3230
375fa654: e1a00006     	mov	r0, r6
375fa658: e3a01005     	mov	r1, #5
375fa65c: e28d2020     	add	r2, sp, #32
375fa660: e3a03000     	mov	r3, #0
375fa664: ebfff420     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x2f80
375fa668: e1a0000a     	mov	r0, r10
375fa66c: e1a01006     	mov	r1, r6
375fa670: ebfff36c     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x3250
375fa674: e1a00006     	mov	r0, r6
375fa678: e28d6018     	add	r6, sp, #24
375fa67c: ebfff345     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x32ec
375fa680: e1a00005     	mov	r0, r5
375fa684: ebfff343     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x32f4
375fa688: e59f034c     	ldr	r0, [pc, #0x34c]        @ 0x375fa9dc <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x5a0> ; lit@0x375fa9dc =0x34c
375fa68c: e1a01007     	mov	r1, r7
375fa690: e3a02000     	mov	r2, #0
375fa694: e1a03005     	mov	r3, r5
375fa698: e7944000     	ldr	r4, [r4, r0] ; [r4+0x34c] 0x3760c8dc SYM _ZZZN17ClientBrokerProxy25sltApplicationIdAvailableERK12QDBusVariantyENKUlvE_clE
375fa69c: e1a00006     	mov	r0, r6
375fa6a0: e58da000     	str	r10, [sp]
375fa6a4: e58d4058     	str	r4, [sp, #0x58]
375fa6a8: ebfff409     	bl	0x375f76d4 <_ZN22QDBusAbstractInterface20callWithArgumentListEN5QDBus8CallModeERK7QStringRK5QListI8QVariantE@plt> @ imm = #-0x2fdc
375fa6ac: e1a00006     	mov	r0, r6
375fa6b0: ebfff3b0     	bl	0x375f7578 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x3140
375fa6b4: e59d0058     	ldr	r0, [sp, #0x58]
375fa6b8: e5905000     	ldr	r5, [r0] ; [r0+0x0] 0x375fa9c0 =0x7f14
375fa6bc: e3550000     	cmp	r5, #0
375fa6c0: 0a00002d     	beq	0x375fa77c <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x340> @ imm = #0xb4
375fa6c4: e3750001     	cmn	r5, #1
375fa6c8: 0a000006     	beq	0x375fa6e8 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x2ac> @ imm = #0x18
375fa6cc: e1907f9f     	ldrex	r7, [r0]
375fa6d0: e2477001     	sub	r7, r7, #1
375fa6d4: e1802f97     	strex	r2, r7, [r0]
375fa6d8: e3320000     	teq	r2, #0
375fa6dc: 1afffffa     	bne	0x375fa6cc <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x290> @ imm = #-0x18
375fa6e0: e3570000     	cmp	r7, #0
375fa6e4: 0a000023     	beq	0x375fa778 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x33c> @ imm = #0x8c
375fa6e8: e1a0000a     	mov	r0, r10
375fa6ec: ebfff365     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x326c
375fa6f0: e1a00008     	mov	r0, r8
375fa6f4: ebfff327     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x3364
375fa6f8: e1a00009     	mov	r0, r9
375fa6fc: ebfff325     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x336c
375fa700: e59d9008     	ldr	r9, [sp, #0x8]
375fa704: e59d8134     	ldr	r8, [sp, #0x134]
375fa708: e599a000     	ldr	r10, [r9]
375fa70c: e158000a     	cmp	r8, r10
375fa710: 1a00007b     	bne	0x375fa904 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x4c8> @ imm = #0x1ec
375fa714: e28ddf4f     	add	sp, sp, #316
375fa718: ecbd8b02     	vpop	{d8}
375fa71c: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
375fa720: e3770001     	cmn	r7, #1
375fa724: 0affff93     	beq	0x375fa578 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x13c> @ imm = #-0x1b4
375fa728: e190cf9f     	ldrex	r12, [r0]
375fa72c: e24cc001     	sub	r12, r12, #1
375fa730: e1802f9c     	strex	r2, r12, [r0]
375fa734: e3320000     	teq	r2, #0
375fa738: 1afffffa     	bne	0x375fa728 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x2ec> @ imm = #-0x18
375fa73c: e35c0000     	cmp	r12, #0
375fa740: 1affff8c     	bne	0x375fa578 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x13c> @ imm = #-0x1d0
375fa744: e59d0038     	ldr	r0, [sp, #0x38]
375fa748: eaffff87     	b	0x375fa56c <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x130> @ imm = #-0x1e4
375fa74c: e3710001     	cmn	r1, #1
375fa750: 0affff6d     	beq	0x375fa50c <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0xd0> @ imm = #-0x24c
375fa754: e1903f9f     	ldrex	r3, [r0]
375fa758: e2433001     	sub	r3, r3, #1
375fa75c: e1802f93     	strex	r2, r3, [r0]
375fa760: e3320000     	teq	r2, #0
375fa764: 1afffffa     	bne	0x375fa754 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x318> @ imm = #-0x18
375fa768: e3530000     	cmp	r3, #0
375fa76c: 1affff66     	bne	0x375fa50c <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0xd0> @ imm = #-0x268
375fa770: e59d0058     	ldr	r0, [sp, #0x58]
375fa774: eaffff61     	b	0x375fa500 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0xc4> @ imm = #-0x27c
375fa778: e59d0058     	ldr	r0, [sp, #0x58]
375fa77c: e3a01002     	mov	r1, #2
375fa780: e3a02004     	mov	r2, #4
375fa784: ebfff34e     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x32c8
375fa788: eaffffd6     	b	0x375fa6e8 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x2ac> @ imm = #-0xa8
375fa78c: e28db01c     	add	r11, sp, #28
375fa790: e59fc248     	ldr	r12, [pc, #0x248]       @ 0x375fa9e0 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x5a4> ; lit@0x375fa9e0 =0x7be0
375fa794: e1a0000b     	mov	r0, r11
375fa798: e08f100c     	add	r1, pc, r12
375fa79c: ebfff366     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x3268
375fa7a0: e59f123c     	ldr	r1, [pc, #0x23c]        @ 0x375fa9e4 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x5a8> ; lit@0x375fa9e4 =0x380
375fa7a4: e3003103     	movw	r3, #0x103
375fa7a8: e59f2238     	ldr	r2, [pc, #0x238]        @ 0x375fa9e8 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x5ac> ; lit@0x375fa9e8 =0x350
375fa7ac: e3a0e000     	mov	lr, #0
375fa7b0: e1a0000b     	mov	r0, r11
375fa7b4: e7941001     	ldr	r1, [r4, r1]
375fa7b8: e7942002     	ldr	r2, [r4, r2]
375fa7bc: e58d3000     	str	r3, [sp]
375fa7c0: e3a03010     	mov	r3, #16
375fa7c4: e58de004     	str	lr, [sp, #0x4]
375fa7c8: ebfff3d6     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x30a8
375fa7cc: e1a0b000     	mov	r11, r0
375fa7d0: e59d001c     	ldr	r0, [sp, #0x1c]
375fa7d4: e590c000     	ldr	r12, [r0]
375fa7d8: e35c0000     	cmp	r12, #0
375fa7dc: 0a00002e     	beq	0x375fa89c <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x460> @ imm = #0xb8
375fa7e0: e37c0001     	cmn	r12, #1
375fa7e4: 0a000006     	beq	0x375fa804 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x3c8> @ imm = #0x18
375fa7e8: e1903f9f     	ldrex	r3, [r0]
375fa7ec: e2433001     	sub	r3, r3, #1
375fa7f0: e1801f93     	strex	r1, r3, [r0]
375fa7f4: e3310000     	teq	r1, #0
375fa7f8: 1afffffa     	bne	0x375fa7e8 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy+0x3ac> @ imm = #-0x18
375fa7fc: e3530000     	cmp	r3, #0
