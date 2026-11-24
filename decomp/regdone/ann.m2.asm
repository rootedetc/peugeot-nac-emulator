3775e4d4: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
3775e4d8: e24dd024     	sub	sp, sp, #36
3775e4dc: e59f70cc     	ldr	r7, [pc, #0xcc]         @ 0x3775e5b0 <_ZN9HMIMaster18onRegistrationDoneEy+0xdc> ; lit@0x3775e5b0 =0x92cdc
3775e4e0: e28d6004     	add	r6, sp, #4
3775e4e4: e59fe0c8     	ldr	lr, [pc, #0xc8]         @ 0x3775e5b4 <_ZN9HMIMaster18onRegistrationDoneEy+0xe0> ; lit@0x3775e5b4 =0x16d8
3775e4e8: e1a05003     	mov	r5, r3
3775e4ec: e08f8007     	add	r8, pc, r7
3775e4f0: e59fc0c0     	ldr	r12, [pc, #0xc0]        @ 0x3775e5b8 <_ZN9HMIMaster18onRegistrationDoneEy+0xe4> ; lit@0x3775e5b8 =0x74288
3775e4f4: e28d1008     	add	r1, sp, #8
3775e4f8: e1a09000     	mov	r9, r0
3775e4fc: e798700e     	ldr	r7, [r8, lr] ; [r8+0x16d8] 0x377f28a8 SYM __stack_chk_guard
3775e500: e1a03008     	mov	r3, r8
3775e504: e1a00006     	mov	r0, r6
3775e508: e08fc00c     	add	r12, pc, r12
3775e50c: e1a04002     	mov	r4, r2
3775e510: e3a02002     	mov	r2, #2
3775e514: e5978000     	ldr	r8, [r7] ; [r7+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e518: e3a03000     	mov	r3, #0
3775e51c: e58dc018     	str	r12, [sp, #0x18]
3775e520: e58d2008     	str	r2, [sp, #0x8]
3775e524: e58d300c     	str	r3, [sp, #0xc]
3775e528: e58d3010     	str	r3, [sp, #0x10]
3775e52c: e58d801c     	str	r8, [sp, #0x1c]
3775e530: e58d3014     	str	r3, [sp, #0x14]
3775e534: ebfff8c9     	bl	0x3775c860 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x1cdc
3775e538: e59f107c     	ldr	r1, [pc, #0x7c]         @ 0x3775e5bc <_ZN9HMIMaster18onRegistrationDoneEy+0xe8> ; lit@0x3775e5bc =0x74298
3775e53c: e1a00006     	mov	r0, r6
3775e540: e08f1001     	add	r1, pc, r1
3775e544: ebffef41     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x42fc
3775e548: e1a08000     	mov	r8, r0
3775e54c: e1a02004     	mov	r2, r4
3775e550: e1a03005     	mov	r3, r5
3775e554: e5900000     	ldr	r0, [r0]
3775e558: ebfff6c2     	bl	0x3775c068 <_ZN11QTextStreamlsEy@plt> @ imm = #-0x24f8
3775e55c: e5980000     	ldr	r0, [r8] ; [r8+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e560: e5d0e014     	ldrb	lr, [r0, #0x14] ; [r0+0x14] 0x377f28bc SYM _ZN9HMIMaster25sltTemperatureUnitChangedEN6MyEnum16ETemperatureUnitE
3775e564: e35e0000     	cmp	lr, #0
3775e568: 1a000009     	bne	0x3775e594 <_ZN9HMIMaster18onRegistrationDoneEy+0xc0> @ imm = #0x24
3775e56c: e1a00006     	mov	r0, r6
3775e570: ebfffa04     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x17f0
3775e574: e1a00009     	mov	r0, r9
3775e578: ebfff240     	bl	0x3775ae80 <_ZN9HMIMaster21sgnHMIMasterRegistredEv@plt> @ imm = #-0x3700
3775e57c: e59d001c     	ldr	r0, [sp, #0x1c]
3775e580: e5976000     	ldr	r6, [r7] ; [r7+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e584: e1500006     	cmp	r0, r6
3775e588: 1a000004     	bne	0x3775e5a0 <_ZN9HMIMaster18onRegistrationDoneEy+0xcc> @ imm = #0x10
3775e58c: e28dd024     	add	sp, sp, #36
3775e590: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
3775e594: e3a01020     	mov	r1, #32
3775e598: ebfff1a5     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x396c
3775e59c: eafffff2     	b	0x3775e56c <_ZN9HMIMaster18onRegistrationDoneEy+0x98> @ imm = #-0x38
3775e5a0: ebfff140     	bl	0x3775aaa8 <__stack_chk_fail@plt> @ imm = #-0x3b00
3775e5a4: e1a00006     	mov	r0, r6
3775e5a8: ebfff9f6     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x1828
3775e5ac: ebfff8ba     	bl	0x3775c89c <__cxa_end_cleanup@plt> @ imm = #-0x1d18
3775e5b0: 00092cdc     	ldrdeq	r2, r3, [r9], -r12
3775e5b4: 000016d8     	ldrdeq	r1, r2, [r0], -r8
3775e5b8: 00074288     	andeq	r4, r7, r8, lsl #5
3775e5bc: 00074298     	muleq	r7, r8, r2

3775e5c0 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE>:
3775e5c0: e59f3118     	ldr	r3, [pc, #0x118]        @ 0x3775e6e0 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0x120> ; lit@0x3775e6e0 =0x92c00
3775e5c4: e59f2118     	ldr	r2, [pc, #0x118]        @ 0x3775e6e4 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0x124> ; lit@0x3775e6e4 =0x16d8
3775e5c8: e08f3003     	add	r3, pc, r3
3775e5cc: e59fc114     	ldr	r12, [pc, #0x114]       @ 0x3775e6e8 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0x128> ; lit@0x3775e6e8 =0x7419c
3775e5d0: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
3775e5d4: e24dd020     	sub	sp, sp, #32
3775e5d8: e7935002     	ldr	r5, [r3, r2] ; [r3+0x16d8] 0x377f28a8 SYM __stack_chk_guard
3775e5dc: e28d4004     	add	r4, sp, #4
3775e5e0: e1a08000     	mov	r8, r0
3775e5e4: e1a06001     	mov	r6, r1
3775e5e8: e1a00004     	mov	r0, r4
3775e5ec: e28d1008     	add	r1, sp, #8
3775e5f0: e5952000     	ldr	r2, [r5] ; [r5+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e5f4: e08f700c     	add	r7, pc, r12
3775e5f8: e3a0e002     	mov	lr, #2
3775e5fc: e3a0c000     	mov	r12, #0
3775e600: e58d7018     	str	r7, [sp, #0x18]
3775e604: e58de008     	str	lr, [sp, #0x8]
3775e608: e58dc00c     	str	r12, [sp, #0xc]
3775e60c: e58dc010     	str	r12, [sp, #0x10]
3775e610: e58d201c     	str	r2, [sp, #0x1c]
3775e614: e58dc014     	str	r12, [sp, #0x14]
3775e618: ebfff890     	bl	0x3775c860 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x1dc0
3775e61c: e59f10c8     	ldr	r1, [pc, #0xc8]         @ 0x3775e6ec <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0x12c> ; lit@0x3775e6ec =0x741d4
3775e620: e1a00004     	mov	r0, r4
3775e624: e08f1001     	add	r1, pc, r1
3775e628: ebffef08     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x43e0
3775e62c: e1a07000     	mov	r7, r0
3775e630: e5961000     	ldr	r1, [r6] ; [r6+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e634: e5900000     	ldr	r0, [r0] ; [r0+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e638: ebfff681     	bl	0x3775c044 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x25fc
3775e63c: e5970000     	ldr	r0, [r7] ; [r7+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e640: e5d0e014     	ldrb	lr, [r0, #0x14] ; [r0+0x14] 0x377f28bc SYM _ZN9HMIMaster25sltTemperatureUnitChangedEN6MyEnum16ETemperatureUnitE
3775e644: e35e0000     	cmp	lr, #0
3775e648: 1a000013     	bne	0x3775e69c <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0xdc> @ imm = #0x4c
3775e64c: e1a00004     	mov	r0, r4
3775e650: ebfff9cc     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x18d0
3775e654: e5960000     	ldr	r0, [r6] ; [r6+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e658: e3500001     	cmp	r0, #1
3775e65c: 0a000016     	beq	0x3775e6bc <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0xfc> @ imm = #0x58
3775e660: e3500002     	cmp	r0, #2
3775e664: 0a00000f     	beq	0x3775e6a8 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0xe8> @ imm = #0x3c
3775e668: e3500000     	cmp	r0, #0
3775e66c: 0a000005     	beq	0x3775e688 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0xc8> @ imm = #0x14
3775e670: e59d101c     	ldr	r1, [sp, #0x1c]
3775e674: e5955000     	ldr	r5, [r5] ; [r5+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e678: e1510005     	cmp	r1, r5
3775e67c: 1a000013     	bne	0x3775e6d0 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0x110> @ imm = #0x4c
3775e680: e28dd020     	add	sp, sp, #32
3775e684: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
3775e688: e5984000     	ldr	r4, [r8] ; [r8+0x0] 0x377f28a8 SYM __stack_chk_guard
3775e68c: e1a00008     	mov	r0, r8
3775e690: e5948034     	ldr	r8, [r4, #0x34] ; [r4+0x34] 0x377f28dc SYM _ZN12ClientBroker20sgnShowInternalPanelEi
3775e694: e12fff38     	blx	r8
3775e698: eafffff4     	b	0x3775e670 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0xb0> @ imm = #-0x30
3775e69c: e3a01020     	mov	r1, #32
3775e6a0: ebfff163     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x3a74
3775e6a4: eaffffe8     	b	0x3775e64c <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0x8c> @ imm = #-0x60
3775e6a8: e5986000     	ldr	r6, [r8] ; [r8+0x0] 0x377f28dc SYM _ZN12ClientBroker20sgnShowInternalPanelEi
3775e6ac: e1a00008     	mov	r0, r8
3775e6b0: e5963030     	ldr	r3, [r6, #0x30] ; [r6+0x30] 0x377f290c SYM _ZN19SettingsDataService33sgnPrivacyModeAvailabilityChangedEv
3775e6b4: e12fff33     	blx	r3
3775e6b8: eaffffec     	b	0x3775e670 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0xb0> @ imm = #-0x50
3775e6bc: e598c000     	ldr	r12, [r8] ; [r8+0x0] 0x377f28dc SYM _ZN12ClientBroker20sgnShowInternalPanelEi
3775e6c0: e1a00008     	mov	r0, r8
3775e6c4: e59c2038     	ldr	r2, [r12, #0x38] ; [r12+0x38] 0x377f2914 SYM _ZN15QSocketNotifier9activatedEiNS_14QPrivateSignalE
3775e6c8: e12fff32     	blx	r2
3775e6cc: eaffffe7     	b	0x3775e670 <_ZN9HMIMaster16onContextChangedEN26NApplicationControlService19SApplicationContextE+0xb0> @ imm = #-0x64
3775e6d0: ebfff0f4     	bl	0x3775aaa8 <__stack_chk_fail@plt> @ imm = #-0x3c30
3775e6d4: e1a00004     	mov	r0, r4
3775e6d8: ebfff9aa     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x1958
3775e6dc: ebfff86e     	bl	0x3775c89c <__cxa_end_cleanup@plt> @ imm = #-0x1e48
3775e6e0: 00092c00     	andeq	r2, r9, r0, lsl #24
3775e6e4: 000016d8     	ldrdeq	r1, r2, [r0], -r8
3775e6e8: 0007419c     	muleq	r7, r12, r1
3775e6ec: 000741d4     	ldrdeq	r4, r5, [r7], -r4

3775e6f0 <_ZN9HMIMaster10onUserStopEN20NUserSwitchDetection10SHumanUserE>:
3775e6f0: e59f3114     	ldr	r3, [pc, #0x114]        @ 0x3775e80c <_ZN9HMIMaster10onUserStopEN20NUserSwitchDetection10SHumanUserE+0x11c> ; lit@0x3775e80c =0x92ad0
3775e6f4: e59f2114     	ldr	r2, [pc, #0x114]        @ 0x3775e810 <_ZN9HMIMaster10onUserStopEN20NUserSwitchDetection10SHumanUserE+0x120> ; lit@0x3775e810 =0x16d8
3775e6f8: e08f3003     	add	r3, pc, r3
3775e6fc: e59fc110     	ldr	r12, [pc, #0x110]       @ 0x3775e814 <_ZN9HMIMaster10onUserStopEN20NUserSwitchDetection10SHumanUserE+0x124> ; lit@0x3775e814 =0x7406c
