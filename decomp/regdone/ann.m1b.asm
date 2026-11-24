3778a400: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
3778a404: e24dd034     	sub	sp, sp, #52
3778a408: e59f82d4     	ldr	r8, [pc, #0x2d4]        @ 0x3778a6e4 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2e4> ; lit@0x3778a6e4 =0x66db0
3778a40c: e2806008     	add	r6, r0, #8
3778a410: e59fc2d0     	ldr	r12, [pc, #0x2d0]       @ 0x3778a6e8 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2e8> ; lit@0x3778a6e8 =0x16d8
3778a414: e1a07000     	mov	r7, r0
3778a418: e08f8008     	add	r8, pc, r8
3778a41c: e1cd20f0     	strd	r2, r3, [sp]
3778a420: e1a00006     	mov	r0, r6
3778a424: e1a0a001     	mov	r10, r1
3778a428: e798900c     	ldr	r9, [r8, r12] ; [r8+0x16d8] 0x377f28a8 SYM __stack_chk_guard
3778a42c: e5993000     	ldr	r3, [r9] ; [r9+0x0] 0x377f28a8 SYM __stack_chk_guard
3778a430: e58d302c     	str	r3, [sp, #0x2c]
3778a434: ebff4b22     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2d378
3778a438: e5900014     	ldr	r0, [r0, #0x14]
3778a43c: e5902000     	ldr	r2, [r0]
3778a440: e58d0008     	str	r0, [sp, #0x8]
3778a444: e2821001     	add	r1, r2, #1
3778a448: e3510001     	cmp	r1, #1
3778a44c: 9a000004     	bls	0x3778a464 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x64> @ imm = #0x10
3778a450: e1902f9f     	ldrex	r2, [r0]
3778a454: e2822001     	add	r2, r2, #1
3778a458: e1801f92     	strex	r1, r2, [r0]
3778a45c: e3310000     	teq	r1, #0
3778a460: 1afffffa     	bne	0x3778a450 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x50> @ imm = #-0x18
3778a464: e59f4280     	ldr	r4, [pc, #0x280]        @ 0x3778a6ec <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2ec> ; lit@0x3778a6ec =0x4831c
3778a468: e28d5018     	add	r5, sp, #24
3778a46c: e3a0c000     	mov	r12, #0
3778a470: e3a0e002     	mov	lr, #2
3778a474: e08fb004     	add	r11, pc, r4
3778a478: e28d400c     	add	r4, sp, #12
3778a47c: e1a01005     	mov	r1, r5
3778a480: e58de018     	str	lr, [sp, #0x18]
3778a484: e1a00004     	mov	r0, r4
3778a488: e58db028     	str	r11, [sp, #0x28]
3778a48c: e58dc01c     	str	r12, [sp, #0x1c]
3778a490: e58dc020     	str	r12, [sp, #0x20]
3778a494: e58dc024     	str	r12, [sp, #0x24]
3778a498: ebff48f0     	bl	0x3775c860 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x2dc40
3778a49c: e59f324c     	ldr	r3, [pc, #0x24c]        @ 0x3778a6f0 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2f0> ; lit@0x3778a6f0 =0x4b764
3778a4a0: e1a00004     	mov	r0, r4
3778a4a4: e08f1003     	add	r1, pc, r3
3778a4a8: ebff3f68     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x30260
3778a4ac: e59de008     	ldr	lr, [sp, #0x8]
3778a4b0: e1a0b000     	mov	r11, r0
3778a4b4: e59e100c     	ldr	r1, [lr, #0xc]
3778a4b8: e59e2004     	ldr	r2, [lr, #0x4]
3778a4bc: e08e1001     	add	r1, lr, r1
3778a4c0: ebff41f0     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x2f840
3778a4c4: e59b0000     	ldr	r0, [r11] ; [r11+0x0] 0x3778a6ec =0x4831c
3778a4c8: e5d02014     	ldrb	r2, [r0, #0x14] ; [r0+0x14] 0x3778a700 =0x481c8
3778a4cc: e3520000     	cmp	r2, #0
3778a4d0: 1a000057     	bne	0x3778a634 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x234> @ imm = #0x15c
3778a4d4: e59fc218     	ldr	r12, [pc, #0x218]       @ 0x3778a6f4 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2f4> ; lit@0x3778a6f4 =0x4b7cc
3778a4d8: e1a0000b     	mov	r0, r11
3778a4dc: e08f100c     	add	r1, pc, r12
3778a4e0: ebff3f5a     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x30298
3778a4e4: e1a0b000     	mov	r11, r0
3778a4e8: e1cd20d0     	ldrd	r2, r3, [sp]
3778a4ec: e5900000     	ldr	r0, [r0] ; [r0+0x0] 0x3778a6ec =0x4831c
3778a4f0: ebff46dc     	bl	0x3775c068 <_ZN11QTextStreamlsEy@plt> @ imm = #-0x2e490
3778a4f4: e59b0000     	ldr	r0, [r11] ; [r11+0x0] 0x3778a6ec =0x4831c
3778a4f8: e5d03014     	ldrb	r3, [r0, #0x14] ; [r0+0x14] 0x3778a700 =0x481c8
3778a4fc: e3530000     	cmp	r3, #0
3778a500: 1a00004e     	bne	0x3778a640 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x240> @ imm = #0x138
3778a504: e59fe1ec     	ldr	lr, [pc, #0x1ec]        @ 0x3778a6f8 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2f8> ; lit@0x3778a6f8 =0x4bce0
3778a508: e1a0000b     	mov	r0, r11
3778a50c: e08f100e     	add	r1, pc, lr
3778a510: ebff3f4e     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x302c8
3778a514: e1a00004     	mov	r0, r4
3778a518: ebff4a1a     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2d798
3778a51c: e1a00006     	mov	r0, r6
3778a520: e1a0100a     	mov	r1, r10
3778a524: ebff4ae6     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2d468
3778a528: e1cd20d0     	ldrd	r2, r3, [sp]
3778a52c: e1a0100a     	mov	r1, r10
3778a530: e1c020f0     	strd	r2, r3, [r0]
3778a534: e1a00006     	mov	r0, r6
3778a538: ebff4ae1     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2d47c
3778a53c: e597a014     	ldr	r10, [r7, #0x14]
3778a540: e3a06001     	mov	r6, #1
3778a544: e5c06011     	strb	r6, [r0, #0x11]
3778a548: e35a0000     	cmp	r10, #0
3778a54c: 0a00003e     	beq	0x3778a64c <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x24c> @ imm = #0xf8
3778a550: e59fc1a4     	ldr	r12, [pc, #0x1a4]       @ 0x3778a6fc <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2fc> ; lit@0x3778a6fc =0x1848
3778a554: e1a00004     	mov	r0, r4
3778a558: e1a0100d     	mov	r1, sp
3778a55c: e798b00c     	ldr	r11, [r8, r12] ; [r8+0x1848] 0x377f2a18 SYM _ZN9QListData11shared_nullE
3778a560: e58db00c     	str	r11, [sp, #0xc]
3778a564: ebff3f8a     	bl	0x3775a394 <_ZN5QListIyE6appendERKy@plt> @ imm = #-0x301d8
3778a568: e28d6014     	add	r6, sp, #20
3778a56c: e1a01005     	mov	r1, r5
3778a570: e3a03002     	mov	r3, #2
3778a574: e58db014     	str	r11, [sp, #0x14]
3778a578: e1a00006     	mov	r0, r6
3778a57c: e58d3018     	str	r3, [sp, #0x18]
3778a580: ebff3f98     	bl	0x3775a3e8 <_ZN5QListIiE6appendERKi@plt> @ imm = #-0x301a0
3778a584: e1a00006     	mov	r0, r6
3778a588: e1a01005     	mov	r1, r5
3778a58c: e3a0e00a     	mov	lr, #10
3778a590: e58de018     	str	lr, [sp, #0x18]
3778a594: ebff3f93     	bl	0x3775a3e8 <_ZN5QListIiE6appendERKi@plt> @ imm = #-0x301b4
3778a598: e5970014     	ldr	r0, [r7, #0x14]
3778a59c: e1a01004     	mov	r1, r4
3778a5a0: e1a02006     	mov	r2, r6
3778a5a4: e590a000     	ldr	r10, [r0] ; [r0+0x0] 0x3778a6ec =0x4831c
3778a5a8: e59a8038     	ldr	r8, [r10, #0x38] ; [r10+0x38] 0x3778a724 =0xe28d6008
3778a5ac: e12fff38     	blx	r8
3778a5b0: e3500000     	cmp	r0, #0
3778a5b4: 0a000012     	beq	0x3778a604 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x204> @ imm = #0x48
3778a5b8: e59f0140     	ldr	r0, [pc, #0x140]        @ 0x3778a700 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x300> ; lit@0x3778a700 =0x481c8
3778a5bc: e28d7010     	add	r7, sp, #16
3778a5c0: e1a01005     	mov	r1, r5
3778a5c4: e3a02002     	mov	r2, #2
3778a5c8: e08fc000     	add	r12, pc, r0
3778a5cc: e1a00007     	mov	r0, r7
3778a5d0: e3a05000     	mov	r5, #0
3778a5d4: e58d2018     	str	r2, [sp, #0x18]
3778a5d8: e58dc028     	str	r12, [sp, #0x28]
3778a5dc: e58d501c     	str	r5, [sp, #0x1c]
3778a5e0: e58d5020     	str	r5, [sp, #0x20]
3778a5e4: e58d5024     	str	r5, [sp, #0x24]
3778a5e8: ebff460b     	bl	0x3775be1c <_ZNK14QMessageLogger8criticalEv@plt> @ imm = #-0x2e7d4
3778a5ec: e59f1110     	ldr	r1, [pc, #0x110]        @ 0x3778a704 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x304> ; lit@0x3778a704 =0x4b6d4
3778a5f0: e1a00007     	mov	r0, r7
3778a5f4: e08f1001     	add	r1, pc, r1
3778a5f8: ebff3f14     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x303b0
3778a5fc: e1a00007     	mov	r0, r7
3778a600: ebff49e0     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2d880
3778a604: e1a00006     	mov	r0, r6
3778a608: ebff4ba3     	bl	0x3775d49c <_ZN5QListIiED1Ev@plt> @ imm = #-0x2d174
3778a60c: e1a00004     	mov	r0, r4
3778a610: ebff4544     	bl	0x3775bb28 <_ZN5QListIyED1Ev@plt> @ imm = #-0x2eaf0
3778a614: e28d0008     	add	r0, sp, #8
3778a618: ebff454b     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x2ead4
3778a61c: e59d602c     	ldr	r6, [sp, #0x2c]
3778a620: e5999000     	ldr	r9, [r9] ; [r9+0x0] 0x377f28a8 SYM __stack_chk_guard
3778a624: e1560009     	cmp	r6, r9
3778a628: 1a00001a     	bne	0x3778a698 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x298> @ imm = #0x68
3778a62c: e28dd034     	add	sp, sp, #52
3778a630: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
3778a634: e3a01020     	mov	r1, #32
3778a638: ebff417d     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2fa0c
3778a63c: eaffffa4     	b	0x3778a4d4 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0xd4> @ imm = #-0x170
3778a640: e3a01020     	mov	r1, #32
3778a644: ebff417a     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2fa18
3778a648: eaffffad     	b	0x3778a504 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x104> @ imm = #-0x14c
3778a64c: e28d6014     	add	r6, sp, #20
3778a650: e59f80b0     	ldr	r8, [pc, #0xb0]         @ 0x3778a708 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x308> ; lit@0x3778a708 =0x48130
3778a654: e1a01005     	mov	r1, r5
3778a658: e3a04002     	mov	r4, #2
3778a65c: e1a00006     	mov	r0, r6
3778a660: e08f7008     	add	r7, pc, r8
3778a664: e58da01c     	str	r10, [sp, #0x1c]
3778a668: e58da020     	str	r10, [sp, #0x20]
3778a66c: e58da024     	str	r10, [sp, #0x24]
3778a670: e58d7028     	str	r7, [sp, #0x28]
3778a674: e58d4018     	str	r4, [sp, #0x18]
3778a678: ebff45e7     	bl	0x3775be1c <_ZNK14QMessageLogger8criticalEv@plt> @ imm = #-0x2e864
3778a67c: e59f5088     	ldr	r5, [pc, #0x88]         @ 0x3778a70c <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x30c> ; lit@0x3778a70c =0x4b678
3778a680: e1a00006     	mov	r0, r6
3778a684: e08f1005     	add	r1, pc, r5
3778a688: ebff3ef0     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x30440
3778a68c: e1a00006     	mov	r0, r6
3778a690: ebff49bc     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2d910
3778a694: eaffffde     	b	0x3778a614 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x214> @ imm = #-0x88
3778a698: ebff4102     	bl	0x3775aaa8 <__stack_chk_fail@plt> @ imm = #-0x2fbf8
3778a69c: e1a00006     	mov	r0, r6
3778a6a0: ebff49b8     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2d920
3778a6a4: e28d0008     	add	r0, sp, #8
3778a6a8: ebff4527     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x2eb64
3778a6ac: ebff487a     	bl	0x3775c89c <__cxa_end_cleanup@plt> @ imm = #-0x2de18
3778a6b0: e1a00006     	mov	r0, r6
3778a6b4: ebff4b78     	bl	0x3775d49c <_ZN5QListIiED1Ev@plt> @ imm = #-0x2d220
3778a6b8: e1a00004     	mov	r0, r4
3778a6bc: ebff4519     	bl	0x3775bb28 <_ZN5QListIyED1Ev@plt> @ imm = #-0x2eb9c
3778a6c0: eafffff7     	b	0x3778a6a4 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2a4> @ imm = #-0x24
3778a6c4: eafffffb     	b	0x3778a6b8 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2b8> @ imm = #-0x14
3778a6c8: e1a00004     	mov	r0, r4
3778a6cc: ebff49ad     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2d94c
3778a6d0: eafffff3     	b	0x3778a6a4 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2a4> @ imm = #-0x34
3778a6d4: eafffff2     	b	0x3778a6a4 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2a4> @ imm = #-0x38
3778a6d8: e1a00007     	mov	r0, r7
3778a6dc: ebff49a9     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2d95c
3778a6e0: eafffff2     	b	0x3778a6b0 <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy+0x2b0> @ imm = #-0x38
3778a6e4: 00066db0     	strheq	r6, [r6], -r0
3778a6e8: 000016d8     	ldrdeq	r1, r2, [r0], -r8
3778a6ec: 0004831c     	andeq	r8, r4, r12, lsl r3
3778a6f0: 0004b764     	andeq	r11, r4, r4, ror #14
3778a6f4: 0004b7cc     	andeq	r11, r4, r12, asr #15
3778a6f8: 0004bce0     	andeq	r11, r4, r0, ror #25
3778a6fc: 00001848     	andeq	r1, r0, r8, asr #16
3778a700: 000481c8     	andeq	r8, r4, r8, asr #3
3778a704: 0004b6d4     	ldrdeq	r11, r12, [r4], -r4
3778a708: 00048130     	andeq	r8, r4, r0, lsr r1
3778a70c: 0004b678     	andeq	r11, r4, r8, ror r6

3778a710 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty>:
3778a710: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
3778a714: e1a05003     	mov	r5, r3
3778a718: e59fe134     	ldr	lr, [pc, #0x134]        @ 0x3778a854 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0x144> ; lit@0x3778a854 =0x66aa0
3778a71c: e24dd024     	sub	sp, sp, #36
3778a720: e59fc130     	ldr	r12, [pc, #0x130]       @ 0x3778a858 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0x148> ; lit@0x3778a858 =0x16d8
3778a724: e28d6008     	add	r6, sp, #8
3778a728: e08f800e     	add	r8, pc, lr
3778a72c: e28d7004     	add	r7, sp, #4
3778a730: e1a09000     	mov	r9, r0
3778a734: e1a00006     	mov	r0, r6
3778a738: e1a03008     	mov	r3, r8
3778a73c: e798800c     	ldr	r8, [r8, r12] ; [r8+0x16d8] 0x377f28a8 SYM __stack_chk_guard
3778a740: e1a04002     	mov	r4, r2
3778a744: e5983000     	ldr	r3, [r8] ; [r8+0x0] 0x377f28a8 SYM __stack_chk_guard
3778a748: e58d301c     	str	r3, [sp, #0x1c]
3778a74c: ebff4873     	bl	0x3775c920 <_ZN8QVariantC1ERKS_@plt> @ imm = #-0x2de34
3778a750: e1a01006     	mov	r1, r6
3778a754: e1a00007     	mov	r0, r7
3778a758: ebff411a     	bl	0x3775abc8 <_ZN20ClientIdentification8ClientIdC1E12QDBusVariant@plt> @ imm = #-0x2fb98
3778a75c: e1a00006     	mov	r0, r6
3778a760: ebff433a     	bl	0x3775b450 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2f318
3778a764: e1a00006     	mov	r0, r6
3778a768: e1a01007     	mov	r1, r7
3778a76c: ebff438e     	bl	0x3775b5ac <_ZN20ClientIdentification8ClientIdC1ERKS0_@plt> @ imm = #-0x2f1c8
3778a770: e1a00009     	mov	r0, r9
3778a774: e1a01006     	mov	r1, r6
3778a778: e1a02004     	mov	r2, r4
3778a77c: e1a03005     	mov	r3, r5
3778a780: ebff3fb1     	bl	0x3775a64c <_ZN12ClientBroker25sltApplicationIdAvailableEN20ClientIdentification8ClientIdEy@plt> @ imm = #-0x3013c
3778a784: e59d0008     	ldr	r0, [sp, #0x8]
3778a788: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x377d2798 "default"
3778a78c: e3510000     	cmp	r1, #0
3778a790: 1a00000f     	bne	0x3778a7d4 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0xc4> @ imm = #0x3c
3778a794: e3a01002     	mov	r1, #2
3778a798: e3a02004     	mov	r2, #4
3778a79c: ebff45cb     	bl	0x3775bed0 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2e8d4
3778a7a0: e59d0004     	ldr	r0, [sp, #0x4]
3778a7a4: e5902000     	ldr	r2, [r0]
3778a7a8: e3520000     	cmp	r2, #0
3778a7ac: 1a000013     	bne	0x3778a800 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0xf0> @ imm = #0x4c
3778a7b0: e3a01002     	mov	r1, #2
3778a7b4: e3a02004     	mov	r2, #4
3778a7b8: ebff45c4     	bl	0x3775bed0 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2e8f0
3778a7bc: e59d001c     	ldr	r0, [sp, #0x1c]
3778a7c0: e598e000     	ldr	lr, [r8] ; [r8+0x0] 0x377f28a8 SYM __stack_chk_guard
3778a7c4: e150000e     	cmp	r0, lr
3778a7c8: 1a000017     	bne	0x3778a82c <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0x11c> @ imm = #0x5c
3778a7cc: e28dd024     	add	sp, sp, #36
3778a7d0: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
3778a7d4: e3710001     	cmn	r1, #1
3778a7d8: 0afffff0     	beq	0x3778a7a0 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0x90> @ imm = #-0x40
3778a7dc: e1906f9f     	ldrex	r6, [r0]
3778a7e0: e2466001     	sub	r6, r6, #1
3778a7e4: e1802f96     	strex	r2, r6, [r0]
3778a7e8: e3320000     	teq	r2, #0
3778a7ec: 1afffffa     	bne	0x3778a7dc <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0xcc> @ imm = #-0x18
3778a7f0: e3560000     	cmp	r6, #0
3778a7f4: 1affffe9     	bne	0x3778a7a0 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0x90> @ imm = #-0x5c
3778a7f8: e59d0008     	ldr	r0, [sp, #0x8]
3778a7fc: eaffffe4     	b	0x3778a794 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0x84> @ imm = #-0x70
3778a800: e3720001     	cmn	r2, #1
3778a804: 0affffec     	beq	0x3778a7bc <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0xac> @ imm = #-0x50
3778a808: e1907f9f     	ldrex	r7, [r0]
3778a80c: e2477001     	sub	r7, r7, #1
3778a810: e1802f97     	strex	r2, r7, [r0]
3778a814: e3320000     	teq	r2, #0
3778a818: 1afffffa     	bne	0x3778a808 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0xf8> @ imm = #-0x18
3778a81c: e3570000     	cmp	r7, #0
3778a820: 1affffe5     	bne	0x3778a7bc <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0xac> @ imm = #-0x6c
3778a824: e59d0004     	ldr	r0, [sp, #0x4]
3778a828: eaffffe0     	b	0x3778a7b0 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0xa0> @ imm = #-0x80
3778a82c: ebff409d     	bl	0x3775aaa8 <__stack_chk_fail@plt> @ imm = #-0x2fd8c
3778a830: e1a00006     	mov	r0, r6
3778a834: ebff44c4     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x2ecf0
3778a838: e1a00007     	mov	r0, r7
3778a83c: ebff44c2     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x2ecf8
3778a840: ebff4815     	bl	0x3775c89c <__cxa_end_cleanup@plt> @ imm = #-0x2dfac
3778a844: eafffffb     	b	0x3778a838 <_ZN12ClientBroker25sltApplicationIdAvailableE12QDBusVarianty+0x128> @ imm = #-0x14
3778a848: e1a00006     	mov	r0, r6
3778a84c: ebff42ff     	bl	0x3775b450 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2f404
3778a850: ebff4811     	bl	0x3775c89c <__cxa_end_cleanup@plt> @ imm = #-0x2dfbc
3778a854: 00066aa0     	andeq	r6, r6, r0, lsr #21
3778a858: 000016d8     	ldrdeq	r1, r2, [r0], -r8

3778a85c <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString>:
3778a85c: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
3778a860: e1a08002     	mov	r8, r2
3778a864: e59fe420     	ldr	lr, [pc, #0x420]        @ 0x3778ac8c <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x430> ; lit@0x3778ac8c =0x66954
3778a868: e24dd03c     	sub	sp, sp, #60
3778a86c: e59fc41c     	ldr	r12, [pc, #0x41c]       @ 0x3778ac90 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x434> ; lit@0x3778ac90 =0x16d8
3778a870: e28d4020     	add	r4, sp, #32
3778a874: e08f600e     	add	r6, pc, lr
3778a878: e1a07003     	mov	r7, r3
3778a87c: e28d500c     	add	r5, sp, #12
3778a880: e1a09000     	mov	r9, r0
3778a884: e796200c     	ldr	r2, [r6, r12] ; [r6+0x16d8] 0x377f28a8 SYM __stack_chk_guard
3778a888: e1a03006     	mov	r3, r6
3778a88c: e1a00004     	mov	r0, r4
3778a890: e5923000     	ldr	r3, [r2] ; [r2+0x0] 0x377f28a8 SYM __stack_chk_guard
3778a894: e58d2004     	str	r2, [sp, #0x4]
3778a898: e58d3034     	str	r3, [sp, #0x34]
3778a89c: ebff481f     	bl	0x3775c920 <_ZN8QVariantC1ERKS_@plt> @ imm = #-0x2df84
3778a8a0: e1a01004     	mov	r1, r4
3778a8a4: e1a00005     	mov	r0, r5
3778a8a8: ebff40c6     	bl	0x3775abc8 <_ZN20ClientIdentification8ClientIdC1E12QDBusVariant@plt> @ imm = #-0x2fce8
3778a8ac: e289a008     	add	r10, r9, #8
3778a8b0: e1a00004     	mov	r0, r4
3778a8b4: ebff42e5     	bl	0x3775b450 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2f46c
3778a8b8: e1a01005     	mov	r1, r5
3778a8bc: e1a0000a     	mov	r0, r10
3778a8c0: ebff49ff     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2d804
3778a8c4: e5906020     	ldr	r6, [r0, #0x20] ; [r0+0x20] 0x3778a70c =0x4b678
3778a8c8: e1a01005     	mov	r1, r5
3778a8cc: e1a0000a     	mov	r0, r10
3778a8d0: ebff49fb     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2d814
3778a8d4: e5900014     	ldr	r0, [r0, #0x14] ; [r0+0x14] 0x3778a700 =0x481c8
3778a8d8: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x3778a700 =0x481c8
3778a8dc: e58d0010     	str	r0, [sp, #0x10]
3778a8e0: e281b001     	add	r11, r1, #1
3778a8e4: e35b0001     	cmp	r11, #1
3778a8e8: 9a000004     	bls	0x3778a900 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0xa4> @ imm = #0x10
3778a8ec: e1902f9f     	ldrex	r2, [r0]
3778a8f0: e2822001     	add	r2, r2, #1
3778a8f4: e1801f92     	strex	r1, r2, [r0]
3778a8f8: e3310000     	teq	r1, #0
3778a8fc: 1afffffa     	bne	0x3778a8ec <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x90> @ imm = #-0x18
3778a900: e246e001     	sub	lr, r6, #1
3778a904: e35e0001     	cmp	lr, #1
3778a908: 9a00005d     	bls	0x3778aa84 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x228> @ imm = #0x174
3778a90c: e28d901c     	add	r9, sp, #28
3778a910: e59fc37c     	ldr	r12, [pc, #0x37c]       @ 0x3778ac94 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x438> ; lit@0x3778ac94 =0x47e70
3778a914: e1a01004     	mov	r1, r4
3778a918: e3a02000     	mov	r2, #0
3778a91c: e1a00009     	mov	r0, r9
3778a920: e08f300c     	add	r3, pc, r12
3778a924: e3a04002     	mov	r4, #2
3778a928: e58d3030     	str	r3, [sp, #0x30]
3778a92c: e58d4020     	str	r4, [sp, #0x20]
3778a930: e58d2024     	str	r2, [sp, #0x24]
3778a934: e58d2028     	str	r2, [sp, #0x28]
3778a938: e58d202c     	str	r2, [sp, #0x2c]
3778a93c: ebff4536     	bl	0x3775be1c <_ZNK14QMessageLogger8criticalEv@plt> @ imm = #-0x2eb28
3778a940: e59fa350     	ldr	r10, [pc, #0x350]       @ 0x3778ac98 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x43c> ; lit@0x3778ac98 =0x4b2c0
3778a944: e1a00009     	mov	r0, r9
3778a948: e08f100a     	add	r1, pc, r10
3778a94c: ebff3e3f     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x30704
3778a950: e59de010     	ldr	lr, [sp, #0x10]
3778a954: e1a0b000     	mov	r11, r0
3778a958: e59e100c     	ldr	r1, [lr, #0xc]
3778a95c: e59e2004     	ldr	r2, [lr, #0x4]
3778a960: e08e1001     	add	r1, lr, r1
3778a964: ebff40c7     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x2fce4
3778a968: e59b0000     	ldr	r0, [r11] ; [r11+0x0] 0x377d2798 "default"
3778a96c: e5d0c014     	ldrb	r12, [r0, #0x14] ; [r0+0x14] 0x377d27ac "nPauseApplication"
3778a970: e35c0000     	cmp	r12, #0
3778a974: 1a00003f     	bne	0x3778aa78 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x21c> @ imm = #0xfc
3778a978: e59f331c     	ldr	r3, [pc, #0x31c]        @ 0x3778ac9c <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x440> ; lit@0x3778ac9c =0x4b298
3778a97c: e1a0000b     	mov	r0, r11
3778a980: e08f1003     	add	r1, pc, r3
3778a984: ebff3e31     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x3073c
3778a988: e1a04000     	mov	r4, r0
3778a98c: e1a01006     	mov	r1, r6
3778a990: e5900000     	ldr	r0, [r0] ; [r0+0x0] 0x377d2798 "default"
3778a994: ebff45aa     	bl	0x3775c044 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x2e958
3778a998: e5940000     	ldr	r0, [r4] ; [r4+0x0] 0x377d2798 "default"
3778a99c: e5d06014     	ldrb	r6, [r0, #0x14] ; [r0+0x14] 0x377d27ac "nPauseApplication"
3778a9a0: e3560000     	cmp	r6, #0
3778a9a4: 1a000030     	bne	0x3778aa6c <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x210> @ imm = #0xc0
3778a9a8: e59f22f0     	ldr	r2, [pc, #0x2f0]        @ 0x3778aca0 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x444> ; lit@0x3778aca0 =0x4b39c
3778a9ac: e1a00004     	mov	r0, r4
3778a9b0: e08f1002     	add	r1, pc, r2
3778a9b4: ebff3e25     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x3076c
3778a9b8: e1a0a000     	mov	r10, r0
3778a9bc: e1a01008     	mov	r1, r8
3778a9c0: e5900000     	ldr	r0, [r0] ; [r0+0x0] 0x377d2798 "default"
3778a9c4: ebff459e     	bl	0x3775c044 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x2e988
3778a9c8: e59a0000     	ldr	r0, [r10] ; [r10+0x0] 0x377d2798 "default"
3778a9cc: e5d08014     	ldrb	r8, [r0, #0x14] ; [r0+0x14] 0x377d27ac "nPauseApplication"
3778a9d0: e3580000     	cmp	r8, #0
3778a9d4: 1a000021     	bne	0x3778aa60 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x204> @ imm = #0x84
3778a9d8: e59fb2c4     	ldr	r11, [pc, #0x2c4]       @ 0x3778aca4 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x448> ; lit@0x3778aca4 =0x48fac
3778a9dc: e1a0000a     	mov	r0, r10
3778a9e0: e08f100b     	add	r1, pc, r11
3778a9e4: ebff3e19     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x3079c
3778a9e8: e5977000     	ldr	r7, [r7]
3778a9ec: e1a04000     	mov	r4, r0
3778a9f0: e597e00c     	ldr	lr, [r7, #0xc]
3778a9f4: e5972004     	ldr	r2, [r7, #0x4]
3778a9f8: e087100e     	add	r1, r7, lr
3778a9fc: ebff40a1     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x2fd7c
3778aa00: e5940000     	ldr	r0, [r4] ; [r4+0x0] 0x377d2798 "default"
3778aa04: e5d01014     	ldrb	r1, [r0, #0x14] ; [r0+0x14] 0x377d27ac "nPauseApplication"
3778aa08: e3510000     	cmp	r1, #0
3778aa0c: 1a000010     	bne	0x3778aa54 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x1f8> @ imm = #0x40
3778aa10: e59fc290     	ldr	r12, [pc, #0x290]       @ 0x3778aca8 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x44c> ; lit@0x3778aca8 =0x4b7d4
3778aa14: e1a00004     	mov	r0, r4
3778aa18: e08f100c     	add	r1, pc, r12
3778aa1c: ebff3e0b     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x307d4
3778aa20: e1a00009     	mov	r0, r9
3778aa24: ebff48d7     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2dca4
3778aa28: e28d0010     	add	r0, sp, #16
3778aa2c: ebff4446     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x2eee8
3778aa30: e1a00005     	mov	r0, r5
3778aa34: ebff4444     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x2eef0
3778aa38: e59d8004     	ldr	r8, [sp, #0x4]
3778aa3c: e59d5034     	ldr	r5, [sp, #0x34]
3778aa40: e5984000     	ldr	r4, [r8] ; [r8+0x0] 0x377d27ac "nPauseApplication"
3778aa44: e1550004     	cmp	r5, r4
3778aa48: 1a00007a     	bne	0x3778ac38 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x3dc> @ imm = #0x1e8
3778aa4c: e28dd03c     	add	sp, sp, #60
3778aa50: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
3778aa54: e3a01020     	mov	r1, #32
3778aa58: ebff4075     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2fe2c
3778aa5c: eaffffeb     	b	0x3778aa10 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x1b4> @ imm = #-0x54
3778aa60: e3a01020     	mov	r1, #32
3778aa64: ebff4072     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2fe38
3778aa68: eaffffda     	b	0x3778a9d8 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x17c> @ imm = #-0x98
3778aa6c: e3a01020     	mov	r1, #32
3778aa70: ebff406f     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2fe44
3778aa74: eaffffcb     	b	0x3778a9a8 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x14c> @ imm = #-0xd4
3778aa78: e3a01020     	mov	r1, #32
3778aa7c: ebff406c     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2fe50
3778aa80: eaffffbc     	b	0x3778a978 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x11c> @ imm = #-0x110
3778aa84: e59f0220     	ldr	r0, [pc, #0x220]        @ 0x3778acac <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x450> ; lit@0x3778acac =0x47cfc
3778aa88: e28da014     	add	r10, sp, #20
3778aa8c: e1a01004     	mov	r1, r4
3778aa90: e3a0b000     	mov	r11, #0
3778aa94: e08f3000     	add	r3, pc, r0
3778aa98: e1a0000a     	mov	r0, r10
3778aa9c: e3a02002     	mov	r2, #2
3778aaa0: e58d3030     	str	r3, [sp, #0x30]
3778aaa4: e58d2020     	str	r2, [sp, #0x20]
3778aaa8: e58db024     	str	r11, [sp, #0x24]
3778aaac: e58db028     	str	r11, [sp, #0x28]
3778aab0: e58db02c     	str	r11, [sp, #0x2c]
3778aab4: ebff4769     	bl	0x3775c860 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x2e25c
3778aab8: e59fe1f0     	ldr	lr, [pc, #0x1f0]        @ 0x3778acb0 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x454> ; lit@0x3778acb0 =0x4b148
3778aabc: e1a0000a     	mov	r0, r10
3778aac0: e08f100e     	add	r1, pc, lr
3778aac4: ebff3de1     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x3087c
3778aac8: e59dc010     	ldr	r12, [sp, #0x10]
3778aacc: e1a0b000     	mov	r11, r0
3778aad0: e59c100c     	ldr	r1, [r12, #0xc] ; [r12+0xc] 0x3778acb4 =0x4b120
3778aad4: e59c2004     	ldr	r2, [r12, #0x4] ; [r12+0x4] 0x3778acac =0x47cfc
3778aad8: e08c1001     	add	r1, r12, r1
3778aadc: ebff4069     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x2fe5c
3778aae0: e59b0000     	ldr	r0, [r11] ; [r11+0x0] 0x377d2798 "default"
3778aae4: e5d03014     	ldrb	r3, [r0, #0x14] ; [r0+0x14] 0x377d27ac "nPauseApplication"
3778aae8: e3530000     	cmp	r3, #0
3778aaec: 1a00004e     	bne	0x3778ac2c <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x3d0> @ imm = #0x138
3778aaf0: e59f21bc     	ldr	r2, [pc, #0x1bc]        @ 0x3778acb4 <_ZN12ClientBroker21sltAddStatusLineGroupE12QDBusVarianti7QString+0x458> ; lit@0x3778acb4 =0x4b120
3778aaf4: e1a0000b     	mov	r0, r11
3778aaf8: e08f1002     	add	r1, pc, r2
3778aafc: ebff3dd3     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x308b4
3778ab00: e1a0b000     	mov	r11, r0
3778ab04: e1a01006     	mov	r1, r6
3778ab08: e5900000     	ldr	r0, [r0] ; [r0+0x0] 0x377d2798 "default"
3778ab0c: ebff454c     	bl	0x3775c044 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x2ead0
