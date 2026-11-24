3778eaec: e59f32c8     	ldr	r3, [pc, #0x2c8]        @ 0x3778edbc <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2d0> ; lit@0x3778edbc =0x626d4
3778eaf0: e59f22c8     	ldr	r2, [pc, #0x2c8]        @ 0x3778edc0 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2d4> ; lit@0x3778edc0 =0x16d8
3778eaf4: e08f3003     	add	r3, pc, r3
3778eaf8: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
3778eafc: e2804008     	add	r4, r0, #8
3778eb00: e7937002     	ldr	r7, [r3, r2] ; [r3+0x16d8] 0x377f28a8 SYM __stack_chk_guard
3778eb04: e24dd02c     	sub	sp, sp, #44
3778eb08: e1a09000     	mov	r9, r0
3778eb0c: e1a00004     	mov	r0, r4
3778eb10: e1a05001     	mov	r5, r1
3778eb14: e5976000     	ldr	r6, [r7] ; [r7+0x0] 0x377f28a8 SYM __stack_chk_guard
3778eb18: e58d6024     	str	r6, [sp, #0x24]
3778eb1c: ebff3968     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x31a60
3778eb20: e1a01005     	mov	r1, r5
3778eb24: e5908020     	ldr	r8, [r0, #0x20]
3778eb28: e1a00004     	mov	r0, r4
3778eb2c: ebff3964     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x31a70
3778eb30: e5900014     	ldr	r0, [r0, #0x14]
3778eb34: e5901000     	ldr	r1, [r0]
3778eb38: e58d0000     	str	r0, [sp]
3778eb3c: e281a001     	add	r10, r1, #1
3778eb40: e35a0001     	cmp	r10, #1
3778eb44: 9a000004     	bls	0x3778eb5c <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x70> @ imm = #0x10
3778eb48: e1902f9f     	ldrex	r2, [r0]
3778eb4c: e2822001     	add	r2, r2, #1
3778eb50: e1801f92     	strex	r1, r2, [r0]
3778eb54: e3310000     	teq	r1, #0
3778eb58: 1afffffa     	bne	0x3778eb48 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x5c> @ imm = #-0x18
3778eb5c: e1a00004     	mov	r0, r4
3778eb60: e1a01005     	mov	r1, r5
3778eb64: ebff3956     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x31aa8
3778eb68: e28d6004     	add	r6, sp, #4
3778eb6c: e280101c     	add	r1, r0, #28
3778eb70: e1a00006     	mov	r0, r6
3778eb74: ebff328c     	bl	0x3775b5ac <_ZN20ClientIdentification8ClientIdC1ERKS0_@plt> @ imm = #-0x335d0
3778eb78: e3580001     	cmp	r8, #1
3778eb7c: 0a00003c     	beq	0x3778ec74 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x188> @ imm = #0xf0
3778eb80: e28d400c     	add	r4, sp, #12
3778eb84: e59fb238     	ldr	r11, [pc, #0x238]       @ 0x3778edc4 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2d8> ; lit@0x3778edc4 =0x43bfc
3778eb88: e28d1010     	add	r1, sp, #16
3778eb8c: e3a03000     	mov	r3, #0
3778eb90: e1a00004     	mov	r0, r4
3778eb94: e08fc00b     	add	r12, pc, r11
3778eb98: e3a0e002     	mov	lr, #2
3778eb9c: e58dc020     	str	r12, [sp, #0x20]
3778eba0: e58de010     	str	lr, [sp, #0x10]
3778eba4: e58d3014     	str	r3, [sp, #0x14]
3778eba8: e58d3018     	str	r3, [sp, #0x18]
3778ebac: e58d301c     	str	r3, [sp, #0x1c]
3778ebb0: ebff3499     	bl	0x3775be1c <_ZNK14QMessageLogger8criticalEv@plt> @ imm = #-0x32d9c
3778ebb4: e59f920c     	ldr	r9, [pc, #0x20c]        @ 0x3778edc8 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2dc> ; lit@0x3778edc8 =0x4704c
3778ebb8: e1a00004     	mov	r0, r4
3778ebbc: e08f1009     	add	r1, pc, r9
3778ebc0: ebff2da2     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x34978
3778ebc4: e59da000     	ldr	r10, [sp]
3778ebc8: e1a05000     	mov	r5, r0
3778ebcc: e59a100c     	ldr	r1, [r10, #0xc]
3778ebd0: e59a2004     	ldr	r2, [r10, #0x4]
3778ebd4: e08a1001     	add	r1, r10, r1
3778ebd8: ebff302a     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x33f58
3778ebdc: e5950000     	ldr	r0, [r5]
3778ebe0: e5d02014     	ldrb	r2, [r0, #0x14]
3778ebe4: e3520000     	cmp	r2, #0
3778ebe8: 1a00001e     	bne	0x3778ec68 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x17c> @ imm = #0x78
3778ebec: e59fb1d8     	ldr	r11, [pc, #0x1d8]       @ 0x3778edcc <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2e0> ; lit@0x3778edcc =0x47024
3778ebf0: e1a00005     	mov	r0, r5
3778ebf4: e08f100b     	add	r1, pc, r11
3778ebf8: ebff2d94     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x349b0
3778ebfc: e1a09000     	mov	r9, r0
3778ec00: e1a01008     	mov	r1, r8
3778ec04: e5900000     	ldr	r0, [r0]
3778ec08: ebff350d     	bl	0x3775c044 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x32bcc
3778ec0c: e5990000     	ldr	r0, [r9] ; [r9+0x0] 0x3778edc8 =0x4704c
3778ec10: e5d08014     	ldrb	r8, [r0, #0x14] ; [r0+0x14] 0x3778eddc =0x46f2c
3778ec14: e3580000     	cmp	r8, #0
3778ec18: 1a00000f     	bne	0x3778ec5c <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x170> @ imm = #0x3c
3778ec1c: e59fc1ac     	ldr	r12, [pc, #0x1ac]       @ 0x3778edd0 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2e4> ; lit@0x3778edd0 =0x473fc
3778ec20: e1a00009     	mov	r0, r9
3778ec24: e08f100c     	add	r1, pc, r12
3778ec28: ebff2d88     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x349e0
3778ec2c: e1a00004     	mov	r0, r4
3778ec30: ebff3854     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x31eb0
3778ec34: e1a00006     	mov	r0, r6
3778ec38: ebff33c3     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x330f4
3778ec3c: e1a0000d     	mov	r0, sp
3778ec40: ebff33c1     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x330fc
3778ec44: e59d6024     	ldr	r6, [sp, #0x24]
3778ec48: e5977000     	ldr	r7, [r7] ; [r7+0x0] 0x377f28a8 SYM __stack_chk_guard
3778ec4c: e1560007     	cmp	r6, r7
3778ec50: 1a000049     	bne	0x3778ed7c <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x290> @ imm = #0x124
3778ec54: e28dd02c     	add	sp, sp, #44
3778ec58: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
3778ec5c: e3a01020     	mov	r1, #32
3778ec60: ebff2ff3     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x34034
3778ec64: eaffffec     	b	0x3778ec1c <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x130> @ imm = #-0x50
3778ec68: e3a01020     	mov	r1, #32
3778ec6c: ebff2ff0     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x34040
3778ec70: eaffffdd     	b	0x3778ebec <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x100> @ imm = #-0x8c
3778ec74: e59f0158     	ldr	r0, [pc, #0x158]        @ 0x3778edd4 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2e8> ; lit@0x3778edd4 =0x43b0c
3778ec78: e28da008     	add	r10, sp, #8
3778ec7c: e28d8010     	add	r8, sp, #16
3778ec80: e3a02000     	mov	r2, #0
3778ec84: e08fe000     	add	lr, pc, r0
3778ec88: e1a0000a     	mov	r0, r10
3778ec8c: e1a01008     	mov	r1, r8
3778ec90: e3a03002     	mov	r3, #2
3778ec94: e58de020     	str	lr, [sp, #0x20]
3778ec98: e58d3010     	str	r3, [sp, #0x10]
3778ec9c: e58d2014     	str	r2, [sp, #0x14]
3778eca0: e58d2018     	str	r2, [sp, #0x18]
3778eca4: e58d201c     	str	r2, [sp, #0x1c]
3778eca8: ebff36ec     	bl	0x3775c860 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x32450
3778ecac: e59f1124     	ldr	r1, [pc, #0x124]        @ 0x3778edd8 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2ec> ; lit@0x3778edd8 =0x46f54
3778ecb0: e1a0000a     	mov	r0, r10
3778ecb4: e08f1001     	add	r1, pc, r1
3778ecb8: ebff2d64     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x34a70
3778ecbc: e59dc000     	ldr	r12, [sp]
3778ecc0: e1a0b000     	mov	r11, r0
3778ecc4: e59ce00c     	ldr	lr, [r12, #0xc] ; [r12+0xc] 0x3778eddc =0x46f2c
3778ecc8: e59c2004     	ldr	r2, [r12, #0x4] ; [r12+0x4] 0x3778edd4 =0x43b0c
3778eccc: e08c100e     	add	r1, r12, lr
3778ecd0: ebff2fec     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x34050
3778ecd4: e59b0000     	ldr	r0, [r11] ; [r11+0x0] 0x3778edd4 =0x43b0c
3778ecd8: e5d03014     	ldrb	r3, [r0, #0x14] ; [r0+0x14] 0x3778ede8 =0xe59f2128
3778ecdc: e3530000     	cmp	r3, #0
3778ece0: 1a000022     	bne	0x3778ed70 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x284> @ imm = #0x88
3778ece4: e59f20f0     	ldr	r2, [pc, #0xf0]         @ 0x3778eddc <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2f0> ; lit@0x3778eddc =0x46f2c
3778ece8: e1a0000b     	mov	r0, r11
3778ecec: e08f1002     	add	r1, pc, r2
3778ecf0: ebff2d56     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x34aa8
3778ecf4: e1a0b000     	mov	r11, r0
3778ecf8: e3a01001     	mov	r1, #1
3778ecfc: e5900000     	ldr	r0, [r0] ; [r0+0x0] 0x3778edd4 =0x43b0c
3778ed00: ebff34cf     	bl	0x3775c044 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x32cc4
3778ed04: e59b0000     	ldr	r0, [r11] ; [r11+0x0] 0x3778edd4 =0x43b0c
3778ed08: e5d01014     	ldrb	r1, [r0, #0x14] ; [r0+0x14] 0x3778ede8 =0xe59f2128
3778ed0c: e3510000     	cmp	r1, #0
3778ed10: 1a000013     	bne	0x3778ed64 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x278> @ imm = #0x4c
3778ed14: e59fc0c4     	ldr	r12, [pc, #0xc4]        @ 0x3778ede0 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2f4> ; lit@0x3778ede0 =0x47304
3778ed18: e1a0000b     	mov	r0, r11
3778ed1c: e08f100c     	add	r1, pc, r12
3778ed20: ebff2d4a     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x34ad8
3778ed24: e1a0000a     	mov	r0, r10
3778ed28: ebff3816     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x31fa8
3778ed2c: e1a00004     	mov	r0, r4
3778ed30: e1a01005     	mov	r1, r5
3778ed34: ebff38e2     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x31c78
3778ed38: e3a04002     	mov	r4, #2
3778ed3c: e1a01005     	mov	r1, r5
3778ed40: e5804020     	str	r4, [r0, #0x20]
3778ed44: e1a00008     	mov	r0, r8
3778ed48: ebff3217     	bl	0x3775b5ac <_ZN20ClientIdentification8ClientIdC1ERKS0_@plt> @ imm = #-0x337a4
3778ed4c: e1a00009     	mov	r0, r9
3778ed50: e1a01008     	mov	r1, r8
3778ed54: ebff367f     	bl	0x3775c758 <_ZN12ClientBroker22sltRequestSettingsSyncEN20ClientIdentification8ClientIdE@plt> @ imm = #-0x32604
3778ed58: e1a00008     	mov	r0, r8
3778ed5c: ebff337a     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x33218
3778ed60: eaffffb3     	b	0x3778ec34 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x148> @ imm = #-0x134
3778ed64: e3a01020     	mov	r1, #32
3778ed68: ebff2fb1     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x3413c
3778ed6c: eaffffe8     	b	0x3778ed14 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x228> @ imm = #-0x60
3778ed70: e3a01020     	mov	r1, #32
3778ed74: ebff2fae     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x34148
3778ed78: eaffffd9     	b	0x3778ece4 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x1f8> @ imm = #-0x9c
3778ed7c: ebff2f49     	bl	0x3775aaa8 <__stack_chk_fail@plt> @ imm = #-0x342dc
3778ed80: e1a0000d     	mov	r0, sp
3778ed84: ebff3370     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x33240
3778ed88: ebff36c3     	bl	0x3775c89c <__cxa_end_cleanup@plt> @ imm = #-0x324f4
3778ed8c: e1a00004     	mov	r0, r4
3778ed90: ebff37fc     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x32010
3778ed94: e1a00006     	mov	r0, r6
3778ed98: ebff336b     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x33254
3778ed9c: eafffff7     	b	0x3778ed80 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x294> @ imm = #-0x24
3778eda0: eafffffb     	b	0x3778ed94 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2a8> @ imm = #-0x14
3778eda4: e1a0000a     	mov	r0, r10
3778eda8: ebff37f6     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x32028
3778edac: eafffff8     	b	0x3778ed94 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2a8> @ imm = #-0x20
3778edb0: e1a00008     	mov	r0, r8
3778edb4: ebff3364     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x33270
3778edb8: eafffff5     	b	0x3778ed94 <_ZN12ClientBroker21sltInitializationDoneEN20ClientIdentification8ClientIdE+0x2a8> @ imm = #-0x2c
3778edbc: 000626d4     	ldrdeq	r2, r3, [r6], -r4
3778edc0: 000016d8     	ldrdeq	r1, r2, [r0], -r8
3778edc4: 00043bfc     	strdeq	r3, r4, [r4], -r12
3778edc8: 0004704c     	andeq	r7, r4, r12, asr #32
3778edcc: 00047024     	andeq	r7, r4, r4, lsr #32
3778edd0: 000473fc     	strdeq	r7, r8, [r4], -r12
3778edd4: 00043b0c     	andeq	r3, r4, r12, lsl #22
3778edd8: 00046f54     	andeq	r6, r4, r4, asr pc
3778eddc: 00046f2c     	andeq	r6, r4, r12, lsr #30
3778ede0: 00047304     	andeq	r7, r4, r4, lsl #6

3778ede4 <_ZN12ClientBroker21sltInitializationDoneE12QDBusVariant>:
