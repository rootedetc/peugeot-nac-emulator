
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

0001f9fc <_Z38registerApplicationControlServiceTypesv>:
   1f9fc: e92d4070     	push	{r4, r5, r6, lr}
   1fa00: e24dd008     	sub	sp, sp, #8
   1fa04: e59f4268     	ldr	r4, [pc, #0x268]        @ 0x1fc74 <_Z38registerApplicationControlServiceTypesv+0x278>
   1fa08: e59f3268     	ldr	r3, [pc, #0x268]        @ 0x1fc78 <_Z38registerApplicationControlServiceTypesv+0x27c>
   1fa0c: e1a0000d     	mov	r0, sp
   1fa10: e08f4004     	add	r4, pc, r4
   1fa14: e59f1260     	ldr	r1, [pc, #0x260]        @ 0x1fc7c <_Z38registerApplicationControlServiceTypesv+0x280>
   1fa18: e7946003     	ldr	r6, [r4, r3]
   1fa1c: e08f1001     	add	r1, pc, r1
   1fa20: e5962000     	ldr	r2, [r6]
   1fa24: e58d2004     	str	r2, [sp, #0x4]
   1fa28: ebffcc27     	bl	0x12acc <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0xcf64
   1fa2c: e1a0000d     	mov	r0, sp
   1fa30: e3a01005     	mov	r1, #5
   1fa34: ebffc942     	bl	0x11f44 <_ZN9QMetaType25registerNormalizedTypedefERK10QByteArrayi@plt> @ imm = #-0xdaf8
   1fa38: e59d0000     	ldr	r0, [sp]
   1fa3c: e5905000     	ldr	r5, [r0]
   1fa40: e3550000     	cmp	r5, #0
   1fa44: 1a00007b     	bne	0x1fc38 <_Z38registerApplicationControlServiceTypesv+0x23c> @ imm = #0x1ec
   1fa48: e3a01001     	mov	r1, #1
   1fa4c: e3a02004     	mov	r2, #4
   1fa50: ebffc9f2     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xd838
   1fa54: e59f0224     	ldr	r0, [pc, #0x224]        @ 0x1fc80 <_Z38registerApplicationControlServiceTypesv+0x284>
   1fa58: e3a01000     	mov	r1, #0
   1fa5c: e3a02001     	mov	r2, #1
   1fa60: e08f0000     	add	r0, pc, r0
   1fa64: ebffc99f     	bl	0x120e8 <_Z17qRegisterMetaTypeIN26NApplicationControlService17EApplicationStateEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xd984
   1fa68: e59f3214     	ldr	r3, [pc, #0x214]        @ 0x1fc84 <_Z38registerApplicationControlServiceTypesv+0x288>
   1fa6c: e7945003     	ldr	r5, [r4, r3]
   1fa70: e5950000     	ldr	r0, [r5]
   1fa74: f57ff05f     	dmb	sy
   1fa78: e3500000     	cmp	r0, #0
   1fa7c: 1a000006     	bne	0x1fa9c <_Z38registerApplicationControlServiceTypesv+0xa0> @ imm = #0x18
   1fa80: e59fe200     	ldr	lr, [pc, #0x200]        @ 0x1fc88 <_Z38registerApplicationControlServiceTypesv+0x28c>
   1fa84: e3e01000     	mvn	r1, #0
   1fa88: e3a02001     	mov	r2, #1
   1fa8c: e08f000e     	add	r0, pc, lr
   1fa90: ebffc994     	bl	0x120e8 <_Z17qRegisterMetaTypeIN26NApplicationControlService17EApplicationStateEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xd9b0
   1fa94: f57ff05f     	dmb	sy
   1fa98: e5850000     	str	r0, [r5]
   1fa9c: e59f11e8     	ldr	r1, [pc, #0x1e8]        @ 0x1fc8c <_Z38registerApplicationControlServiceTypesv+0x290>
   1faa0: e59f21e8     	ldr	r2, [pc, #0x1e8]        @ 0x1fc90 <_Z38registerApplicationControlServiceTypesv+0x294>
   1faa4: e7941001     	ldr	r1, [r4, r1]
   1faa8: e7942002     	ldr	r2, [r4, r2]
   1faac: ebffc86a     	bl	0x11c5c <_ZN13QDBusMetaType25registerMarshallOperatorsEiPFvR13QDBusArgumentPKvEPFvRKS0_PvE@plt> @ imm = #-0xde58
   1fab0: e59fc1dc     	ldr	r12, [pc, #0x1dc]       @ 0x1fc94 <_Z38registerApplicationControlServiceTypesv+0x298>
   1fab4: e3a01000     	mov	r1, #0
   1fab8: e3a02001     	mov	r2, #1
   1fabc: e08f000c     	add	r0, pc, r12
   1fac0: ebffcbb0     	bl	0x12988 <_Z17qRegisterMetaTypeIN26NApplicationControlService12EStartupModeEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xd140
   1fac4: e59f01cc     	ldr	r0, [pc, #0x1cc]        @ 0x1fc98 <_Z38registerApplicationControlServiceTypesv+0x29c>
   1fac8: e7945000     	ldr	r5, [r4, r0]
   1facc: e5950000     	ldr	r0, [r5]
   1fad0: f57ff05f     	dmb	sy
   1fad4: e3500000     	cmp	r0, #0
   1fad8: 1a000006     	bne	0x1faf8 <_Z38registerApplicationControlServiceTypesv+0xfc> @ imm = #0x18
   1fadc: e59f31b8     	ldr	r3, [pc, #0x1b8]        @ 0x1fc9c <_Z38registerApplicationControlServiceTypesv+0x2a0>
   1fae0: e3e01000     	mvn	r1, #0
   1fae4: e3a02001     	mov	r2, #1
   1fae8: e08f0003     	add	r0, pc, r3
   1faec: ebffcba5     	bl	0x12988 <_Z17qRegisterMetaTypeIN26NApplicationControlService12EStartupModeEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xd16c
   1faf0: f57ff05f     	dmb	sy
   1faf4: e5850000     	str	r0, [r5]
   1faf8: e59fe1a0     	ldr	lr, [pc, #0x1a0]        @ 0x1fca0 <_Z38registerApplicationControlServiceTypesv+0x2a4>
   1fafc: e59f21a0     	ldr	r2, [pc, #0x1a0]        @ 0x1fca4 <_Z38registerApplicationControlServiceTypesv+0x2a8>
   1fb00: e794100e     	ldr	r1, [r4, lr]
   1fb04: e7942002     	ldr	r2, [r4, r2]
   1fb08: ebffc853     	bl	0x11c5c <_ZN13QDBusMetaType25registerMarshallOperatorsEiPFvR13QDBusArgumentPKvEPFvRKS0_PvE@plt> @ imm = #-0xdeb4
   1fb0c: e59f1194     	ldr	r1, [pc, #0x194]        @ 0x1fca8 <_Z38registerApplicationControlServiceTypesv+0x2ac>
   1fb10: e3a02001     	mov	r2, #1
   1fb14: e08f0001     	add	r0, pc, r1
   1fb18: e3a01000     	mov	r1, #0
   1fb1c: ebffcc47     	bl	0x12c40 <_Z17qRegisterMetaTypeIN26NApplicationControlService19SApplicationContextEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xcee4
   1fb20: e59fc184     	ldr	r12, [pc, #0x184]       @ 0x1fcac <_Z38registerApplicationControlServiceTypesv+0x2b0>
   1fb24: e794500c     	ldr	r5, [r4, r12]
   1fb28: e5950000     	ldr	r0, [r5]
   1fb2c: f57ff05f     	dmb	sy
   1fb30: e3500000     	cmp	r0, #0
   1fb34: 1a000006     	bne	0x1fb54 <_Z38registerApplicationControlServiceTypesv+0x158> @ imm = #0x18
   1fb38: e59f0170     	ldr	r0, [pc, #0x170]        @ 0x1fcb0 <_Z38registerApplicationControlServiceTypesv+0x2b4>
   1fb3c: e3e01000     	mvn	r1, #0
   1fb40: e3a02001     	mov	r2, #1
   1fb44: e08f0000     	add	r0, pc, r0
   1fb48: ebffcc3c     	bl	0x12c40 <_Z17qRegisterMetaTypeIN26NApplicationControlService19SApplicationContextEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xcf10
   1fb4c: f57ff05f     	dmb	sy
   1fb50: e5850000     	str	r0, [r5]
   1fb54: e59fe158     	ldr	lr, [pc, #0x158]        @ 0x1fcb4 <_Z38registerApplicationControlServiceTypesv+0x2b8>
   1fb58: e59f3158     	ldr	r3, [pc, #0x158]        @ 0x1fcb8 <_Z38registerApplicationControlServiceTypesv+0x2bc>
   1fb5c: e794100e     	ldr	r1, [r4, lr]
   1fb60: e7942003     	ldr	r2, [r4, r3]
   1fb64: ebffc83c     	bl	0x11c5c <_ZN13QDBusMetaType25registerMarshallOperatorsEiPFvR13QDBusArgumentPKvEPFvRKS0_PvE@plt> @ imm = #-0xdf10
   1fb68: e59f214c     	ldr	r2, [pc, #0x14c]        @ 0x1fcbc <_Z38registerApplicationControlServiceTypesv+0x2c0>
   1fb6c: e3a01000     	mov	r1, #0
   1fb70: e08f0002     	add	r0, pc, r2
   1fb74: e3a02001     	mov	r2, #1
   1fb78: ebffcad7     	bl	0x126dc <_Z17qRegisterMetaTypeIN26NApplicationControlService20SApplicationMetadataEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xd4a4
   1fb7c: e59f113c     	ldr	r1, [pc, #0x13c]        @ 0x1fcc0 <_Z38registerApplicationControlServiceTypesv+0x2c4>
   1fb80: e7945001     	ldr	r5, [r4, r1]
   1fb84: e5950000     	ldr	r0, [r5]
   1fb88: f57ff05f     	dmb	sy
   1fb8c: e3500000     	cmp	r0, #0
   1fb90: 1a000006     	bne	0x1fbb0 <_Z38registerApplicationControlServiceTypesv+0x1b4> @ imm = #0x18
   1fb94: e59fc128     	ldr	r12, [pc, #0x128]       @ 0x1fcc4 <_Z38registerApplicationControlServiceTypesv+0x2c8>
   1fb98: e3e01000     	mvn	r1, #0
   1fb9c: e3a02001     	mov	r2, #1
   1fba0: e08f000c     	add	r0, pc, r12
   1fba4: ebffcacc     	bl	0x126dc <_Z17qRegisterMetaTypeIN26NApplicationControlService20SApplicationMetadataEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xd4d0
   1fba8: f57ff05f     	dmb	sy
   1fbac: e5850000     	str	r0, [r5]
   1fbb0: e59fe110     	ldr	lr, [pc, #0x110]        @ 0x1fcc8 <_Z38registerApplicationControlServiceTypesv+0x2cc>
   1fbb4: e59f3110     	ldr	r3, [pc, #0x110]        @ 0x1fccc <_Z38registerApplicationControlServiceTypesv+0x2d0>
   1fbb8: e794100e     	ldr	r1, [r4, lr]
   1fbbc: e7942003     	ldr	r2, [r4, r3]
   1fbc0: ebffc825     	bl	0x11c5c <_ZN13QDBusMetaType25registerMarshallOperatorsEiPFvR13QDBusArgumentPKvEPFvRKS0_PvE@plt> @ imm = #-0xdf6c
   1fbc4: e59f0104     	ldr	r0, [pc, #0x104]        @ 0x1fcd0 <_Z38registerApplicationControlServiceTypesv+0x2d4>
   1fbc8: e3a01000     	mov	r1, #0
   1fbcc: e3a02001     	mov	r2, #1
   1fbd0: e08f0000     	add	r0, pc, r0
   1fbd4: ebffc868     	bl	0x11d7c <_Z17qRegisterMetaTypeIN26NApplicationControlService32EApplicationControlServiceErrorsEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xde60
   1fbd8: e59f20f4     	ldr	r2, [pc, #0xf4]         @ 0x1fcd4 <_Z38registerApplicationControlServiceTypesv+0x2d8>
   1fbdc: e7945002     	ldr	r5, [r4, r2]
   1fbe0: e5950000     	ldr	r0, [r5]
   1fbe4: f57ff05f     	dmb	sy
   1fbe8: e3500000     	cmp	r0, #0
   1fbec: 1a000006     	bne	0x1fc0c <_Z38registerApplicationControlServiceTypesv+0x210> @ imm = #0x18
   1fbf0: e59f10e0     	ldr	r1, [pc, #0xe0]         @ 0x1fcd8 <_Z38registerApplicationControlServiceTypesv+0x2dc>
   1fbf4: e3a02001     	mov	r2, #1
   1fbf8: e08f0001     	add	r0, pc, r1
   1fbfc: e3e01000     	mvn	r1, #0
   1fc00: ebffc85d     	bl	0x11d7c <_Z17qRegisterMetaTypeIN26NApplicationControlService32EApplicationControlServiceErrorsEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xde8c
   1fc04: f57ff05f     	dmb	sy
   1fc08: e5850000     	str	r0, [r5]
   1fc0c: e59fc0c8     	ldr	r12, [pc, #0xc8]        @ 0x1fcdc <_Z38registerApplicationControlServiceTypesv+0x2e0>
   1fc10: e59fe0c8     	ldr	lr, [pc, #0xc8]         @ 0x1fce0 <_Z38registerApplicationControlServiceTypesv+0x2e4>
   1fc14: e794100c     	ldr	r1, [r4, r12]
   1fc18: e794200e     	ldr	r2, [r4, lr]
   1fc1c: ebffc80e     	bl	0x11c5c <_ZN13QDBusMetaType25registerMarshallOperatorsEiPFvR13QDBusArgumentPKvEPFvRKS0_PvE@plt> @ imm = #-0xdfc8
   1fc20: e59d4004     	ldr	r4, [sp, #0x4]
   1fc24: e5966000     	ldr	r6, [r6]
   1fc28: e1540006     	cmp	r4, r6
   1fc2c: 1a00000c     	bne	0x1fc64 <_Z38registerApplicationControlServiceTypesv+0x268> @ imm = #0x30
   1fc30: e28dd008     	add	sp, sp, #8
   1fc34: e8bd8070     	pop	{r4, r5, r6, pc}
   1fc38: e3750001     	cmn	r5, #1
   1fc3c: 0affff84     	beq	0x1fa54 <_Z38registerApplicationControlServiceTypesv+0x58> @ imm = #-0x1f0
   1fc40: e190cf9f     	ldrex	r12, [r0]
   1fc44: e24cc001     	sub	r12, r12, #1
   1fc48: e1802f9c     	strex	r2, r12, [r0]
   1fc4c: e3320000     	teq	r2, #0
   1fc50: 1afffffa     	bne	0x1fc40 <_Z38registerApplicationControlServiceTypesv+0x244> @ imm = #-0x18
   1fc54: e35c0000     	cmp	r12, #0
   1fc58: 1affff7d     	bne	0x1fa54 <_Z38registerApplicationControlServiceTypesv+0x58> @ imm = #-0x20c
   1fc5c: e59d0000     	ldr	r0, [sp]
   1fc60: eaffff78     	b	0x1fa48 <_Z38registerApplicationControlServiceTypesv+0x4c> @ imm = #-0x220
   1fc64: ebffca33     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xd734
   1fc68: e1a0000d     	mov	r0, sp
   1fc6c: ebffcae2     	bl	0x127fc <_ZN10QByteArrayD1Ev@plt> @ imm = #-0xd478
   1fc70: ebffca36     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0xd728
   1fc74: 0002cce0     	andeq	r12, r2, r0, ror #25
   1fc78: 000006e0     	andeq	r0, r0, r0, ror #13
   1fc7c: 0001b84c     	andeq	r11, r1, r12, asr #16
   1fc80: 0001b3d8     	ldrdeq	r11, r12, [r1], -r8
   1fc84: 00000924     	andeq	r0, r0, r4, lsr #18
   1fc88: 0001b3ac     	andeq	r11, r1, r12, lsr #7
   1fc8c: 000006ac     	andeq	r0, r0, r12, lsr #13
   1fc90: 00000870     	andeq	r0, r0, r0, ror r8
   1fc94: 0001b710     	andeq	r11, r1, r0, lsl r7
   1fc98: 000006d0     	ldrdeq	r0, r1, [r0], -r0
   1fc9c: 0001b6e4     	andeq	r11, r1, r4, ror #13
   1fca0: 00000738     	andeq	r0, r0, r8, lsr r7
   1fca4: 00000728     	andeq	r0, r0, r8, lsr #14
   1fca8: 0001b6e4     	andeq	r11, r1, r4, ror #13
   1fcac: 00000940     	andeq	r0, r0, r0, asr #18
   1fcb0: 0001b6b4     	strheq	r11, [r1], -r4
   1fcb4: 000008dc     	ldrdeq	r0, r1, [r0], -r12
   1fcb8: 000008c0     	andeq	r0, r0, r0, asr #17
   1fcbc: 0001b2f8     	strdeq	r11, r12, [r1], -r8
   1fcc0: 000008c4     	andeq	r0, r0, r4, asr #17
   1fcc4: 0001b2c8     	andeq	r11, r1, r8, asr #5
   1fcc8: 0000070c     	andeq	r0, r0, r12, lsl #14
   1fccc: 00000874     	andeq	r0, r0, r4, ror r8
   1fcd0: 0001b658     	andeq	r11, r1, r8, asr r6
   1fcd4: 00000678     	andeq	r0, r0, r8, ror r6
   1fcd8: 0001b630     	andeq	r11, r1, r0, lsr r6
   1fcdc: 00000844     	andeq	r0, r0, r4, asr #16
   1fce0: 00000884     	andeq	r0, r0, r4, lsl #17

0001fce4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService12EStartupModeELb1EE8DestructEPv>:
   1fce4: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x1fd20 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService12EStartupModeELb1EE8DestructEPv+0x3c>
   1fce8: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x1fd24 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService12EStartupModeELb1EE8DestructEPv+0x40>
   1fcec: e08f3003     	add	r3, pc, r3
   1fcf0: e52de004     	str	lr, [sp, #-0x4]!
   1fcf4: e24dd00c     	sub	sp, sp, #12
   1fcf8: e7930002     	ldr	r0, [r3, r2]
   1fcfc: e5901000     	ldr	r1, [r0]
   1fd00: e58d1004     	str	r1, [sp, #0x4]
   1fd04: e59dc004     	ldr	r12, [sp, #0x4]
   1fd08: e5903000     	ldr	r3, [r0]
   1fd0c: e15c0003     	cmp	r12, r3
   1fd10: 1a000001     	bne	0x1fd1c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService12EStartupModeELb1EE8DestructEPv+0x38> @ imm = #0x4
   1fd14: e28dd00c     	add	sp, sp, #12
   1fd18: e49df004     	ldr	pc, [sp], #4
   1fd1c: ebffca05     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xd7ec
   1fd20: 0002ca04     	andeq	r12, r2, r4, lsl #20
   1fd24: 000006e0     	andeq	r0, r0, r0, ror #13

0001fd28 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService12EStartupModeELb1EE9ConstructEPvPKv>:
   1fd28: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x1fd78 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService12EStartupModeELb1EE9ConstructEPvPKv+0x50>
   1fd2c: e3510000     	cmp	r1, #0
   1fd30: e59f2044     	ldr	r2, [pc, #0x44]         @ 0x1fd7c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService12EStartupModeELb1EE9ConstructEPvPKv+0x54>
   1fd34: e08f3003     	add	r3, pc, r3
   1fd38: e52de004     	str	lr, [sp, #-0x4]!
   1fd3c: e24dd00c     	sub	sp, sp, #12
   1fd40: e793c002     	ldr	r12, [r3, r2]
   1fd44: e59c3000     	ldr	r3, [r12]
   1fd48: e58d3004     	str	r3, [sp, #0x4]
   1fd4c: 0a000002     	beq	0x1fd5c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService12EStartupModeELb1EE9ConstructEPvPKv+0x34> @ imm = #0x8
   1fd50: e3500000     	cmp	r0, #0
   1fd54: 15913000     	ldrne	r3, [r1]
   1fd58: 15803000     	strne	r3, [r0]
   1fd5c: e59d1004     	ldr	r1, [sp, #0x4]
   1fd60: e59c2000     	ldr	r2, [r12]
   1fd64: e1510002     	cmp	r1, r2
   1fd68: 1a000001     	bne	0x1fd74 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService12EStartupModeELb1EE9ConstructEPvPKv+0x4c> @ imm = #0x4
   1fd6c: e28dd00c     	add	sp, sp, #12
   1fd70: e49df004     	ldr	pc, [sp], #4
   1fd74: ebffc9ef     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xd844
   1fd78: 0002c9bc     	strheq	r12, [r2], -r12
   1fd7c: 000006e0     	andeq	r0, r0, r0, ror #13

0001fd80 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv>:
   1fd80: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x1fdbc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv+0x3c>
   1fd84: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x1fdc0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv+0x40>
   1fd88: e08f3003     	add	r3, pc, r3
   1fd8c: e52de004     	str	lr, [sp, #-0x4]!
   1fd90: e24dd00c     	sub	sp, sp, #12
   1fd94: e7930002     	ldr	r0, [r3, r2]
   1fd98: e5901000     	ldr	r1, [r0]
   1fd9c: e58d1004     	str	r1, [sp, #0x4]
   1fda0: e59dc004     	ldr	r12, [sp, #0x4]
   1fda4: e5903000     	ldr	r3, [r0]
   1fda8: e15c0003     	cmp	r12, r3
   1fdac: 1a000001     	bne	0x1fdb8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv+0x38> @ imm = #0x4
   1fdb0: e28dd00c     	add	sp, sp, #12
   1fdb4: e49df004     	ldr	pc, [sp], #4
   1fdb8: ebffc9de     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xd888
   1fdbc: 0002c968     	andeq	r12, r2, r8, ror #18
   1fdc0: 000006e0     	andeq	r0, r0, r0, ror #13

0001fdc4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv>:
   1fdc4: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x1fe14 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x50>
   1fdc8: e3510000     	cmp	r1, #0
   1fdcc: e59f2044     	ldr	r2, [pc, #0x44]         @ 0x1fe18 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x54>
   1fdd0: e08f3003     	add	r3, pc, r3
   1fdd4: e52de004     	str	lr, [sp, #-0x4]!
   1fdd8: e24dd00c     	sub	sp, sp, #12
   1fddc: e793c002     	ldr	r12, [r3, r2]
   1fde0: e59c3000     	ldr	r3, [r12]
   1fde4: e58d3004     	str	r3, [sp, #0x4]
   1fde8: 0a000002     	beq	0x1fdf8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x34> @ imm = #0x8
   1fdec: e3500000     	cmp	r0, #0
   1fdf0: 15913000     	ldrne	r3, [r1]
   1fdf4: 15803000     	strne	r3, [r0]
   1fdf8: e59d1004     	ldr	r1, [sp, #0x4]
   1fdfc: e59c2000     	ldr	r2, [r12]
   1fe00: e1510002     	cmp	r1, r2
   1fe04: 1a000001     	bne	0x1fe10 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x4c> @ imm = #0x4
   1fe08: e28dd00c     	add	sp, sp, #12
   1fe0c: e49df004     	ldr	pc, [sp], #4
   1fe10: ebffc9c8     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xd8e0
   1fe14: 0002c920     	andeq	r12, r2, r0, lsr #18
   1fe18: 000006e0     	andeq	r0, r0, r0, ror #13

0001fe1c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIyLb1EE8DestructEPv>:
   1fe1c: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x1fe58 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIyLb1EE8DestructEPv+0x3c>
   1fe20: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x1fe5c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIyLb1EE8DestructEPv+0x40>
   1fe24: e08f3003     	add	r3, pc, r3
   1fe28: e52de004     	str	lr, [sp, #-0x4]!
   1fe2c: e24dd00c     	sub	sp, sp, #12
   1fe30: e7930002     	ldr	r0, [r3, r2]
   1fe34: e5901000     	ldr	r1, [r0]
   1fe38: e58d1004     	str	r1, [sp, #0x4]
   1fe3c: e59dc004     	ldr	r12, [sp, #0x4]
   1fe40: e5903000     	ldr	r3, [r0]
   1fe44: e15c0003     	cmp	r12, r3
   1fe48: 1a000001     	bne	0x1fe54 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIyLb1EE8DestructEPv+0x38> @ imm = #0x4
   1fe4c: e28dd00c     	add	sp, sp, #12
   1fe50: e49df004     	ldr	pc, [sp], #4
   1fe54: ebffc9b7     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xd924
   1fe58: 0002c8cc     	andeq	r12, r2, r12, asr #17
   1fe5c: 000006e0     	andeq	r0, r0, r0, ror #13

0001fe60 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIyLb1EE9ConstructEPvPKv>:
   1fe60: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x1feb0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIyLb1EE9ConstructEPvPKv+0x50>
   1fe64: e3510000     	cmp	r1, #0
   1fe68: e59f2044     	ldr	r2, [pc, #0x44]         @ 0x1feb4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIyLb1EE9ConstructEPvPKv+0x54>
   1fe6c: e08f3003     	add	r3, pc, r3
   1fe70: e52de004     	str	lr, [sp, #-0x4]!
   1fe74: e24dd00c     	sub	sp, sp, #12
   1fe78: e793c002     	ldr	r12, [r3, r2]
   1fe7c: e59c3000     	ldr	r3, [r12]
   1fe80: e58d3004     	str	r3, [sp, #0x4]
   1fe84: 0a000002     	beq	0x1fe94 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIyLb1EE9ConstructEPvPKv+0x34> @ imm = #0x8
   1fe88: e3500000     	cmp	r0, #0
   1fe8c: 11c120d0     	ldrdne	r2, r3, [r1]
   1fe90: 11c020f0     	strdne	r2, r3, [r0]
   1fe94: e59d2004     	ldr	r2, [sp, #0x4]
   1fe98: e59c1000     	ldr	r1, [r12]
   1fe9c: e1520001     	cmp	r2, r1
   1fea0: 1a000001     	bne	0x1feac <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIyLb1EE9ConstructEPvPKv+0x4c> @ imm = #0x4
   1fea4: e28dd00c     	add	sp, sp, #12
   1fea8: e49df004     	ldr	pc, [sp], #4
   1feac: ebffc9a1     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xd97c
   1feb0: 0002c884     	andeq	r12, r2, r4, lsl #17
   1feb4: 000006e0     	andeq	r0, r0, r0, ror #13

0001feb8 <_Z19qDBusMarshallHelperIN26NApplicationControlService32EApplicationControlServiceErrorsEEvR13QDBusArgumentPKT_>:
   1feb8: e59f3054     	ldr	r3, [pc, #0x54]         @ 0x1ff14 <_Z19qDBusMarshallHelperIN26NApplicationControlService32EApplicationControlServiceErrorsEEvR13QDBusArgumentPKT_+0x5c>
   1febc: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x1ff18 <_Z19qDBusMarshallHelperIN26NApplicationControlService32EApplicationControlServiceErrorsEEvR13QDBusArgumentPKT_+0x60>
   1fec0: e08f3003     	add	r3, pc, r3
   1fec4: e92d4070     	push	{r4, r5, r6, lr}
   1fec8: e1a06001     	mov	r6, r1
   1fecc: e7934002     	ldr	r4, [r3, r2]
   1fed0: e24dd008     	sub	sp, sp, #8
   1fed4: e1a05000     	mov	r5, r0
   1fed8: e5941000     	ldr	r1, [r4]
   1fedc: e58d1004     	str	r1, [sp, #0x4]
   1fee0: ebffc8b9     	bl	0x121cc <_ZN13QDBusArgument14beginStructureEv@plt> @ imm = #-0xdd1c
   1fee4: e1a00005     	mov	r0, r5
   1fee8: e5961000     	ldr	r1, [r6]
   1feec: ebffcae1     	bl	0x12a78 <_ZN13QDBusArgumentlsEi@plt> @ imm = #-0xd47c
   1fef0: e59d0004     	ldr	r0, [sp, #0x4]
   1fef4: e594c000     	ldr	r12, [r4]
   1fef8: e150000c     	cmp	r0, r12
   1fefc: 1a000003     	bne	0x1ff10 <_Z19qDBusMarshallHelperIN26NApplicationControlService32EApplicationControlServiceErrorsEEvR13QDBusArgumentPKT_+0x58> @ imm = #0xc
   1ff00: e1a00005     	mov	r0, r5
   1ff04: e28dd008     	add	sp, sp, #8
   1ff08: e8bd4070     	pop	{r4, r5, r6, lr}
   1ff0c: eaffc78e     	b	0x11d4c <_ZN13QDBusArgument12endStructureEv@plt> @ imm = #-0xe1c8
   1ff10: ebffc988     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xd9e0
   1ff14: 0002c830     	andeq	r12, r2, r0, lsr r8
   1ff18: 000006e0     	andeq	r0, r0, r0, ror #13

0001ff1c <_Z21qDBusDemarshallHelperIN26NApplicationControlService32EApplicationControlServiceErrorsEEvRK13QDBusArgumentPT_>:
   1ff1c: e59f305c     	ldr	r3, [pc, #0x5c]         @ 0x1ff80 <_Z21qDBusDemarshallHelperIN26NApplicationControlService32EApplicationControlServiceErrorsEEvRK13QDBusArgumentPT_+0x64>
   1ff20: e59f205c     	ldr	r2, [pc, #0x5c]         @ 0x1ff84 <_Z21qDBusDemarshallHelperIN26NApplicationControlService32EApplicationControlServiceErrorsEEvRK13QDBusArgumentPT_+0x68>
   1ff24: e08f3003     	add	r3, pc, r3
   1ff28: e92d4070     	push	{r4, r5, r6, lr}
   1ff2c: e1a06001     	mov	r6, r1
   1ff30: e7934002     	ldr	r4, [r3, r2]
   1ff34: e24dd008     	sub	sp, sp, #8
   1ff38: e1a05000     	mov	r5, r0
   1ff3c: e5941000     	ldr	r1, [r4]
   1ff40: e58d1004     	str	r1, [sp, #0x4]
   1ff44: ebffc9ab     	bl	0x125f8 <_ZNK13QDBusArgument14beginStructureEv@plt> @ imm = #-0xd954
   1ff48: e1a0100d     	mov	r1, sp
   1ff4c: e1a00005     	mov	r0, r5
   1ff50: ebffc801     	bl	0x11f5c <_ZNK13QDBusArgumentrsERi@plt> @ imm = #-0xdffc
   1ff54: e1a00005     	mov	r0, r5
   1ff58: ebffc970     	bl	0x12520 <_ZNK13QDBusArgument12endStructureEv@plt> @ imm = #-0xda40
   1ff5c: e59d0004     	ldr	r0, [sp, #0x4]
   1ff60: e594c000     	ldr	r12, [r4]
   1ff64: e59d3000     	ldr	r3, [sp]
   1ff68: e150000c     	cmp	r0, r12
   1ff6c: e5863000     	str	r3, [r6]
   1ff70: 1a000001     	bne	0x1ff7c <_Z21qDBusDemarshallHelperIN26NApplicationControlService32EApplicationControlServiceErrorsEEvRK13QDBusArgumentPT_+0x60> @ imm = #0x4
   1ff74: e28dd008     	add	sp, sp, #8
   1ff78: e8bd8070     	pop	{r4, r5, r6, pc}
   1ff7c: ebffc96d     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xda4c
   1ff80: 0002c7cc     	andeq	r12, r2, r12, asr #15
   1ff84: 000006e0     	andeq	r0, r0, r0, ror #13

0001ff88 <_Z19qDBusMarshallHelperIN26NApplicationControlService17EApplicationStateEEvR13QDBusArgumentPKT_>:
   1ff88: e59f3054     	ldr	r3, [pc, #0x54]         @ 0x1ffe4 <_Z19qDBusMarshallHelperIN26NApplicationControlService17EApplicationStateEEvR13QDBusArgumentPKT_+0x5c>
   1ff8c: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x1ffe8 <_Z19qDBusMarshallHelperIN26NApplicationControlService17EApplicationStateEEvR13QDBusArgumentPKT_+0x60>
   1ff90: e08f3003     	add	r3, pc, r3
   1ff94: e92d4070     	push	{r4, r5, r6, lr}
   1ff98: e1a06001     	mov	r6, r1
   1ff9c: e7934002     	ldr	r4, [r3, r2]
   1ffa0: e24dd008     	sub	sp, sp, #8
   1ffa4: e1a05000     	mov	r5, r0
   1ffa8: e5941000     	ldr	r1, [r4]
   1ffac: e58d1004     	str	r1, [sp, #0x4]
   1ffb0: ebffc885     	bl	0x121cc <_ZN13QDBusArgument14beginStructureEv@plt> @ imm = #-0xddec
   1ffb4: e1a00005     	mov	r0, r5
   1ffb8: e5961000     	ldr	r1, [r6]
   1ffbc: ebffcaad     	bl	0x12a78 <_ZN13QDBusArgumentlsEi@plt> @ imm = #-0xd54c
   1ffc0: e59d0004     	ldr	r0, [sp, #0x4]
   1ffc4: e594c000     	ldr	r12, [r4]
   1ffc8: e150000c     	cmp	r0, r12
   1ffcc: 1a000003     	bne	0x1ffe0 <_Z19qDBusMarshallHelperIN26NApplicationControlService17EApplicationStateEEvR13QDBusArgumentPKT_+0x58> @ imm = #0xc
   1ffd0: e1a00005     	mov	r0, r5
   1ffd4: e28dd008     	add	sp, sp, #8
   1ffd8: e8bd4070     	pop	{r4, r5, r6, lr}
   1ffdc: eaffc75a     	b	0x11d4c <_ZN13QDBusArgument12endStructureEv@plt> @ imm = #-0xe298
   1ffe0: ebffc954     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xdab0
   1ffe4: 0002c760     	andeq	r12, r2, r0, ror #14
   1ffe8: 000006e0     	andeq	r0, r0, r0, ror #13

0001ffec <_Z19qDBusMarshallHelperIN26NApplicationControlService12EStartupModeEEvR13QDBusArgumentPKT_>:
   1ffec: e59f3054     	ldr	r3, [pc, #0x54]         @ 0x20048 <_Z19qDBusMarshallHelperIN26NApplicationControlService12EStartupModeEEvR13QDBusArgumentPKT_+0x5c>
   1fff0: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x2004c <_Z19qDBusMarshallHelperIN26NApplicationControlService12EStartupModeEEvR13QDBusArgumentPKT_+0x60>
   1fff4: e08f3003     	add	r3, pc, r3
   1fff8: e92d4070     	push	{r4, r5, r6, lr}
   1fffc: e1a06001     	mov	r6, r1
   20000: e7934002     	ldr	r4, [r3, r2]
   20004: e24dd008     	sub	sp, sp, #8
   20008: e1a05000     	mov	r5, r0
   2000c: e5941000     	ldr	r1, [r4]
   20010: e58d1004     	str	r1, [sp, #0x4]
   20014: ebffc86c     	bl	0x121cc <_ZN13QDBusArgument14beginStructureEv@plt> @ imm = #-0xde50
   20018: e1a00005     	mov	r0, r5
   2001c: e5961000     	ldr	r1, [r6]
   20020: ebffca94     	bl	0x12a78 <_ZN13QDBusArgumentlsEi@plt> @ imm = #-0xd5b0
   20024: e59d0004     	ldr	r0, [sp, #0x4]
   20028: e594c000     	ldr	r12, [r4]
   2002c: e150000c     	cmp	r0, r12
   20030: 1a000003     	bne	0x20044 <_Z19qDBusMarshallHelperIN26NApplicationControlService12EStartupModeEEvR13QDBusArgumentPKT_+0x58> @ imm = #0xc
   20034: e1a00005     	mov	r0, r5
   20038: e28dd008     	add	sp, sp, #8
   2003c: e8bd4070     	pop	{r4, r5, r6, lr}
   20040: eaffc741     	b	0x11d4c <_ZN13QDBusArgument12endStructureEv@plt> @ imm = #-0xe2fc
   20044: ebffc93b     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xdb14
   20048: 0002c6fc     	strdeq	r12, sp, [r2], -r12
   2004c: 000006e0     	andeq	r0, r0, r0, ror #13

00020050 <_Z21qDBusDemarshallHelperIN26NApplicationControlService12EStartupModeEEvRK13QDBusArgumentPT_>:
   20050: e59f305c     	ldr	r3, [pc, #0x5c]         @ 0x200b4 <_Z21qDBusDemarshallHelperIN26NApplicationControlService12EStartupModeEEvRK13QDBusArgumentPT_+0x64>
   20054: e59f205c     	ldr	r2, [pc, #0x5c]         @ 0x200b8 <_Z21qDBusDemarshallHelperIN26NApplicationControlService12EStartupModeEEvRK13QDBusArgumentPT_+0x68>
   20058: e08f3003     	add	r3, pc, r3
   2005c: e92d4070     	push	{r4, r5, r6, lr}
   20060: e1a06001     	mov	r6, r1
   20064: e7934002     	ldr	r4, [r3, r2]
   20068: e24dd008     	sub	sp, sp, #8
   2006c: e1a05000     	mov	r5, r0
   20070: e5941000     	ldr	r1, [r4]
   20074: e58d1004     	str	r1, [sp, #0x4]
   20078: ebffc95e     	bl	0x125f8 <_ZNK13QDBusArgument14beginStructureEv@plt> @ imm = #-0xda88
   2007c: e1a0100d     	mov	r1, sp
   20080: e1a00005     	mov	r0, r5
   20084: ebffc7b4     	bl	0x11f5c <_ZNK13QDBusArgumentrsERi@plt> @ imm = #-0xe130
   20088: e1a00005     	mov	r0, r5
   2008c: ebffc923     	bl	0x12520 <_ZNK13QDBusArgument12endStructureEv@plt> @ imm = #-0xdb74
   20090: e59d0004     	ldr	r0, [sp, #0x4]
   20094: e594c000     	ldr	r12, [r4]
   20098: e59d3000     	ldr	r3, [sp]
   2009c: e150000c     	cmp	r0, r12
   200a0: e5863000     	str	r3, [r6]
   200a4: 1a000001     	bne	0x200b0 <_Z21qDBusDemarshallHelperIN26NApplicationControlService12EStartupModeEEvRK13QDBusArgumentPT_+0x60> @ imm = #0x4
   200a8: e28dd008     	add	sp, sp, #8
   200ac: e8bd8070     	pop	{r4, r5, r6, pc}
   200b0: ebffc920     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xdb80
   200b4: 0002c698     	muleq	r2, r8, r6
   200b8: 000006e0     	andeq	r0, r0, r0, ror #13

000200bc <_Z21qDBusDemarshallHelperIN26NApplicationControlService17EApplicationStateEEvRK13QDBusArgumentPT_>:
   200bc: e59f305c     	ldr	r3, [pc, #0x5c]         @ 0x20120 <_Z21qDBusDemarshallHelperIN26NApplicationControlService17EApplicationStateEEvRK13QDBusArgumentPT_+0x64>
   200c0: e59f205c     	ldr	r2, [pc, #0x5c]         @ 0x20124 <_Z21qDBusDemarshallHelperIN26NApplicationControlService17EApplicationStateEEvRK13QDBusArgumentPT_+0x68>
   200c4: e08f3003     	add	r3, pc, r3
   200c8: e92d4070     	push	{r4, r5, r6, lr}
   200cc: e1a06001     	mov	r6, r1
   200d0: e7934002     	ldr	r4, [r3, r2]
   200d4: e24dd008     	sub	sp, sp, #8
   200d8: e1a05000     	mov	r5, r0
   200dc: e5941000     	ldr	r1, [r4]
   200e0: e58d1004     	str	r1, [sp, #0x4]
   200e4: ebffc943     	bl	0x125f8 <_ZNK13QDBusArgument14beginStructureEv@plt> @ imm = #-0xdaf4
   200e8: e1a0100d     	mov	r1, sp
   200ec: e1a00005     	mov	r0, r5
   200f0: ebffc799     	bl	0x11f5c <_ZNK13QDBusArgumentrsERi@plt> @ imm = #-0xe19c
   200f4: e1a00005     	mov	r0, r5
   200f8: ebffc908     	bl	0x12520 <_ZNK13QDBusArgument12endStructureEv@plt> @ imm = #-0xdbe0
   200fc: e59d0004     	ldr	r0, [sp, #0x4]
   20100: e594c000     	ldr	r12, [r4]
   20104: e59d3000     	ldr	r3, [sp]
   20108: e150000c     	cmp	r0, r12
   2010c: e5863000     	str	r3, [r6]
   20110: 1a000001     	bne	0x2011c <_Z21qDBusDemarshallHelperIN26NApplicationControlService17EApplicationStateEEvRK13QDBusArgumentPT_+0x60> @ imm = #0x4
   20114: e28dd008     	add	sp, sp, #8
   20118: e8bd8070     	pop	{r4, r5, r6, pc}
   2011c: ebffc905     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xdbec
   20120: 0002c62c     	andeq	r12, r2, r12, lsr #12
   20124: 000006e0     	andeq	r0, r0, r0, ror #13

00020128 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv>:
   20128: e59f2098     	ldr	r2, [pc, #0x98]         @ 0x201c8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0xa0>
   2012c: e59f1098     	ldr	r1, [pc, #0x98]         @ 0x201cc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0xa4>
   20130: e08f2002     	add	r2, pc, r2
   20134: e5903008     	ldr	r3, [r0, #0x8]
   20138: e52de004     	str	lr, [sp, #-0x4]!
   2013c: e24dd00c     	sub	sp, sp, #12
   20140: e7922001     	ldr	r2, [r2, r1]
   20144: e5931000     	ldr	r1, [r3]
   20148: e592c000     	ldr	r12, [r2]
   2014c: e3510000     	cmp	r1, #0
   20150: e58dc004     	str	r12, [sp, #0x4]
   20154: 1a000009     	bne	0x20180 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x58> @ imm = #0x24
   20158: e59de004     	ldr	lr, [sp, #0x4]
   2015c: e592c000     	ldr	r12, [r2]
   20160: e15e000c     	cmp	lr, r12
   20164: 1a000014     	bne	0x201bc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x94> @ imm = #0x50
   20168: e1a00003     	mov	r0, r3
   2016c: e3a01001     	mov	r1, #1
   20170: e3a02004     	mov	r2, #4
   20174: e28dd00c     	add	sp, sp, #12
   20178: e49de004     	ldr	lr, [sp], #4
   2017c: eaffc827     	b	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xdf64
   20180: e3710001     	cmn	r1, #1
   20184: 0a000006     	beq	0x201a4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x7c> @ imm = #0x18
   20188: e1931f9f     	ldrex	r1, [r3]
   2018c: e2411001     	sub	r1, r1, #1
   20190: e183cf91     	strex	r12, r1, [r3]
   20194: e33c0000     	teq	r12, #0
   20198: 1afffffa     	bne	0x20188 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x60> @ imm = #-0x18
   2019c: e3510000     	cmp	r1, #0
   201a0: 0a000006     	beq	0x201c0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x98> @ imm = #0x18
   201a4: e59d0004     	ldr	r0, [sp, #0x4]
   201a8: e5922000     	ldr	r2, [r2]
   201ac: e1500002     	cmp	r0, r2
   201b0: 1a000001     	bne	0x201bc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x94> @ imm = #0x4
   201b4: e28dd00c     	add	sp, sp, #12
   201b8: e49df004     	ldr	pc, [sp], #4
   201bc: ebffc8dd     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xdc8c
   201c0: e5903008     	ldr	r3, [r0, #0x8]
   201c4: eaffffe3     	b	0x20158 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x30> @ imm = #-0x74
   201c8: 0002c5c0     	andeq	r12, r2, r0, asr #11
   201cc: 000006e0     	andeq	r0, r0, r0, ror #13

000201d0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv>:
   201d0: e59f30b4     	ldr	r3, [pc, #0xb4]         @ 0x2028c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xbc>
   201d4: e3510000     	cmp	r1, #0
   201d8: e59f20b0     	ldr	r2, [pc, #0xb0]         @ 0x20290 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xc0>
   201dc: e08f3003     	add	r3, pc, r3
   201e0: e92d4070     	push	{r4, r5, r6, lr}
   201e4: e1a04000     	mov	r4, r0
   201e8: e7935002     	ldr	r5, [r3, r2]
   201ec: e24dd008     	sub	sp, sp, #8
   201f0: e5950000     	ldr	r0, [r5]
   201f4: e58d0004     	str	r0, [sp, #0x4]
   201f8: 0a000017     	beq	0x2025c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x8c> @ imm = #0x5c
   201fc: e3540000     	cmp	r4, #0
   20200: 0a00000e     	beq	0x20240 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #0x38
   20204: e59fc088     	ldr	r12, [pc, #0x88]        @ 0x20294 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xc4>
   20208: e3a02000     	mov	r2, #0
   2020c: e5842000     	str	r2, [r4]
   20210: e1510004     	cmp	r1, r4
   20214: e5842004     	str	r2, [r4, #0x4]
   20218: e793300c     	ldr	r3, [r3, r12]
   2021c: e5843008     	str	r3, [r4, #0x8]
   20220: 0a000006     	beq	0x20240 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #0x18
   20224: e5912000     	ldr	r2, [r1]
   20228: e2846008     	add	r6, r4, #8
   2022c: e5913004     	ldr	r3, [r1, #0x4]
   20230: e2811008     	add	r1, r1, #8
   20234: e1a00006     	mov	r0, r6
   20238: e884000c     	stm	r4, {r2, r3}
   2023c: ebffc9c2     	bl	0x1294c <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0xd8f8
   20240: e59d6004     	ldr	r6, [sp, #0x4]
   20244: e1a00004     	mov	r0, r4
   20248: e5954000     	ldr	r4, [r5]
   2024c: e1560004     	cmp	r6, r4
   20250: 1a000009     	bne	0x2027c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xac> @ imm = #0x24
   20254: e28dd008     	add	sp, sp, #8
   20258: e8bd8070     	pop	{r4, r5, r6, pc}
   2025c: e3540000     	cmp	r4, #0
   20260: 0afffff6     	beq	0x20240 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #-0x28
   20264: e59f6028     	ldr	r6, [pc, #0x28]         @ 0x20294 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xc4>
   20268: e5841000     	str	r1, [r4]
   2026c: e5841004     	str	r1, [r4, #0x4]
   20270: e7931006     	ldr	r1, [r3, r6]
   20274: e5841008     	str	r1, [r4, #0x8]
   20278: eafffff0     	b	0x20240 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #-0x40
   2027c: ebffc8ad     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xdd4c
   20280: e1a00006     	mov	r0, r6
   20284: ebffc95c     	bl	0x127fc <_ZN10QByteArrayD1Ev@plt> @ imm = #-0xda90
   20288: ebffc8b0     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0xdd40
   2028c: 0002c514     	andeq	r12, r2, r4, lsl r5
   20290: 000006e0     	andeq	r0, r0, r0, ror #13
   20294: 000007c4     	andeq	r0, r0, r4, asr #15

00020298 <_Z19qDBusMarshallHelperIN26NApplicationControlService19SApplicationContextEEvR13QDBusArgumentPKT_>:
   20298: e59f3038     	ldr	r3, [pc, #0x38]         @ 0x202d8 <_Z19qDBusMarshallHelperIN26NApplicationControlService19SApplicationContextEEvR13QDBusArgumentPKT_+0x40>
   2029c: e59f2038     	ldr	r2, [pc, #0x38]         @ 0x202dc <_Z19qDBusMarshallHelperIN26NApplicationControlService19SApplicationContextEEvR13QDBusArgumentPKT_+0x44>
   202a0: e08f3003     	add	r3, pc, r3
   202a4: e52de004     	str	lr, [sp, #-0x4]!
   202a8: e24dd00c     	sub	sp, sp, #12
   202ac: e793c002     	ldr	r12, [r3, r2]
   202b0: e59ce000     	ldr	lr, [r12]
   202b4: e58de004     	str	lr, [sp, #0x4]
   202b8: e59d2004     	ldr	r2, [sp, #0x4]
   202bc: e59c3000     	ldr	r3, [r12]
   202c0: e1520003     	cmp	r2, r3
   202c4: 1a000002     	bne	0x202d4 <_Z19qDBusMarshallHelperIN26NApplicationControlService19SApplicationContextEEvR13QDBusArgumentPKT_+0x3c> @ imm = #0x8
   202c8: e28dd00c     	add	sp, sp, #12
   202cc: e49de004     	ldr	lr, [sp], #4
   202d0: eaffc6c1     	b	0x11ddc <_ZlsR13QDBusArgumentRKN26NApplicationControlService19SApplicationContextE@plt> @ imm = #-0xe4fc
   202d4: ebffc897     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xdda4
   202d8: 0002c450     	andeq	r12, r2, r0, asr r4
   202dc: 000006e0     	andeq	r0, r0, r0, ror #13

000202e0 <_Z21qDBusDemarshallHelperIN26NApplicationControlService19SApplicationContextEEvRK13QDBusArgumentPT_>:
   202e0: e59f3038     	ldr	r3, [pc, #0x38]         @ 0x20320 <_Z21qDBusDemarshallHelperIN26NApplicationControlService19SApplicationContextEEvRK13QDBusArgumentPT_+0x40>
