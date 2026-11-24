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
