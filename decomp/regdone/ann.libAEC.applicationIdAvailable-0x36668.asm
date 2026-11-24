
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

00036668 <_ZN19CApplicationManager22applicationIdAvailableEyRKN26NApplicationControlService19SApplicationContextE15CallerReference>:
   36668: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x366d8 <_ZN19CApplicationManager22applicationIdAvailableEyRKN26NApplicationControlService19SApplicationContextE15CallerReference+0x70> ; lit@0x366d8 =0x1607c
   3666c: e59fc068     	ldr	r12, [pc, #0x68]        @ 0x366dc <_ZN19CApplicationManager22applicationIdAvailableEyRKN26NApplicationControlService19SApplicationContextE15CallerReference+0x74> ; lit@0x366dc =0x6e0
   36670: e92d40f0     	push	{r4, r5, r6, r7, lr}
   36674: e08f1001     	add	r1, pc, r1
   36678: e24dd024     	sub	sp, sp, #36
   3667c: e3a0e000     	mov	lr, #0
   36680: e1cd20f0     	strd	r2, r3, [sp]
   36684: e3a02006     	mov	r2, #6
   36688: e791400c     	ldr	r4, [r1, r12] ; [r1+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   3668c: e28d300c     	add	r3, sp, #12
   36690: e59d7038     	ldr	r7, [sp, #0x38]
   36694: e59d603c     	ldr	r6, [sp, #0x3c]
   36698: e59fc040     	ldr	r12, [pc, #0x40]        @ 0x366e0 <_ZN19CApplicationManager22applicationIdAvailableEyRKN26NApplicationControlService19SApplicationContextE15CallerReference+0x78> ; lit@0x366e0 =0x674
   3669c: e5945000     	ldr	r5, [r4] ; [r4+0x0] 0x4cdd8 SYM __stack_chk_guard
   366a0: e58d7014     	str	r7, [sp, #0x14]
   366a4: e58d6018     	str	r6, [sp, #0x18]
   366a8: e58d501c     	str	r5, [sp, #0x1c]
   366ac: e58de00c     	str	lr, [sp, #0xc]
   366b0: e58dd010     	str	sp, [sp, #0x10]
   366b4: e791100c     	ldr	r1, [r1, r12] ; [r1+0x674] 0x4cd6c SYM _ZN19CApplicationManager16staticMetaObjectE
   366b8: ebff6d73     	bl	0x11c8c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x24a34
   366bc: e59d201c     	ldr	r2, [sp, #0x1c]
   366c0: e5943000     	ldr	r3, [r4] ; [r4+0x0] 0x4cdd8 SYM __stack_chk_guard
   366c4: e1520003     	cmp	r2, r3
   366c8: 1a000001     	bne	0x366d4 <_ZN19CApplicationManager22applicationIdAvailableEyRKN26NApplicationControlService19SApplicationContextE15CallerReference+0x6c> @ imm = #0x4
   366cc: e28dd024     	add	sp, sp, #36
   366d0: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
   366d4: ebff6f97     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x241a4
   366d8: 0001607c     	andeq	r6, r1, r12, ror r0
   366dc: 000006e0     	andeq	r0, r0, r0, ror #13
   366e0: 00000674     	andeq	r0, r0, r4, ror r6

000366e4 <_ZN19CApplicationManager27applicationDetailsAvailableERK10QByteArray15CallerReference>:
   366e4: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x36740 <_ZN19CApplicationManager27applicationDetailsAvailableERK10QByteArray15CallerReference+0x5c> ; lit@0x36740 =0x16004
   366e8: e92d4030     	push	{r4, r5, lr}
   366ec: e08fc00c     	add	r12, pc, r12
   366f0: e59f404c     	ldr	r4, [pc, #0x4c]         @ 0x36744 <_ZN19CApplicationManager27applicationDetailsAvailableERK10QByteArray15CallerReference+0x60> ; lit@0x36744 =0x6e0
   366f4: e24dd014     	sub	sp, sp, #20
   366f8: e59fe048     	ldr	lr, [pc, #0x48]         @ 0x36748 <_ZN19CApplicationManager27applicationDetailsAvailableERK10QByteArray15CallerReference+0x64> ; lit@0x36748 =0x674
   366fc: e3a05000     	mov	r5, #0
   36700: e1a0300d     	mov	r3, sp
   36704: e79c4004     	ldr	r4, [r12, r4] ; [r12+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   36708: e98d0006     	stmib	sp, {r1, r2}
   3670c: e3a02007     	mov	r2, #7
   36710: e58d5000     	str	r5, [sp]
   36714: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x4cdd8 SYM __stack_chk_guard
   36718: e58d100c     	str	r1, [sp, #0xc]
   3671c: e79c100e     	ldr	r1, [r12, lr] ; [r12+0x674] 0x4cd6c SYM _ZN19CApplicationManager16staticMetaObjectE
   36720: ebff6d59     	bl	0x11c8c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x24a9c
   36724: e59d200c     	ldr	r2, [sp, #0xc]
   36728: e5943000     	ldr	r3, [r4] ; [r4+0x0] 0x4cdd8 SYM __stack_chk_guard
   3672c: e1520003     	cmp	r2, r3
   36730: 1a000001     	bne	0x3673c <_ZN19CApplicationManager27applicationDetailsAvailableERK10QByteArray15CallerReference+0x58> @ imm = #0x4
   36734: e28dd014     	add	sp, sp, #20
   36738: e8bd8030     	pop	{r4, r5, pc}
   3673c: ebff6f7d     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x2420c
   36740: 00016004     	andeq	r6, r1, r4
   36744: 000006e0     	andeq	r0, r0, r0, ror #13
   36748: 00000674     	andeq	r0, r0, r4, ror r6

0003674c <_ZN19CApplicationManager32applicationCapabilitiesAvailableERK10QByteArray>:
   3674c: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x367a8 <_ZN19CApplicationManager32applicationCapabilitiesAvailableERK10QByteArray+0x5c> ; lit@0x367a8 =0x15f98
   36750: e3a02008     	mov	r2, #8
   36754: e92d4030     	push	{r4, r5, lr}
   36758: e08fc00c     	add	r12, pc, r12
   3675c: e59f4048     	ldr	r4, [pc, #0x48]         @ 0x367ac <_ZN19CApplicationManager32applicationCapabilitiesAvailableERK10QByteArray+0x60> ; lit@0x367ac =0x6e0
   36760: e24dd014     	sub	sp, sp, #20
   36764: e59fe044     	ldr	lr, [pc, #0x44]         @ 0x367b0 <_ZN19CApplicationManager32applicationCapabilitiesAvailableERK10QByteArray+0x64> ; lit@0x367b0 =0x674
   36768: e28d3004     	add	r3, sp, #4
   3676c: e3a05000     	mov	r5, #0
   36770: e79c4004     	ldr	r4, [r12, r4] ; [r12+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   36774: e58d1008     	str	r1, [sp, #0x8]
   36778: e58d5004     	str	r5, [sp, #0x4]
   3677c: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x4cdd8 SYM __stack_chk_guard
   36780: e58d100c     	str	r1, [sp, #0xc]
   36784: e79c100e     	ldr	r1, [r12, lr] ; [r12+0x674] 0x4cd6c SYM _ZN19CApplicationManager16staticMetaObjectE
   36788: ebff6d3f     	bl	0x11c8c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x24b04
   3678c: e59d200c     	ldr	r2, [sp, #0xc]
   36790: e5943000     	ldr	r3, [r4] ; [r4+0x0] 0x4cdd8 SYM __stack_chk_guard
   36794: e1520003     	cmp	r2, r3
   36798: 1a000001     	bne	0x367a4 <_ZN19CApplicationManager32applicationCapabilitiesAvailableERK10QByteArray+0x58> @ imm = #0x4
   3679c: e28dd014     	add	sp, sp, #20
   367a0: e8bd8030     	pop	{r4, r5, pc}
   367a4: ebff6f63     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x24274
   367a8: 00015f98     	muleq	r1, r8, pc
   367ac: 000006e0     	andeq	r0, r0, r0, ror #13
   367b0: 00000674     	andeq	r0, r0, r4, ror r6

000367b4 <_ZN19CApplicationManager24applicationListAvailableERK5QListIyE>:
   367b4: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x36810 <_ZN19CApplicationManager24applicationListAvailableERK5QListIyE+0x5c> ; lit@0x36810 =0x15f30
   367b8: e3a02009     	mov	r2, #9
   367bc: e92d4030     	push	{r4, r5, lr}
   367c0: e08fc00c     	add	r12, pc, r12
   367c4: e59f4048     	ldr	r4, [pc, #0x48]         @ 0x36814 <_ZN19CApplicationManager24applicationListAvailableERK5QListIyE+0x60> ; lit@0x36814 =0x6e0
   367c8: e24dd014     	sub	sp, sp, #20
   367cc: e59fe044     	ldr	lr, [pc, #0x44]         @ 0x36818 <_ZN19CApplicationManager24applicationListAvailableERK5QListIyE+0x64> ; lit@0x36818 =0x674
   367d0: e28d3004     	add	r3, sp, #4
   367d4: e3a05000     	mov	r5, #0
   367d8: e79c4004     	ldr	r4, [r12, r4] ; [r12+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   367dc: e58d1008     	str	r1, [sp, #0x8]
   367e0: e58d5004     	str	r5, [sp, #0x4]
   367e4: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x4cdd8 SYM __stack_chk_guard
   367e8: e58d100c     	str	r1, [sp, #0xc]
   367ec: e79c100e     	ldr	r1, [r12, lr] ; [r12+0x674] 0x4cd6c SYM _ZN19CApplicationManager16staticMetaObjectE
   367f0: ebff6d25     	bl	0x11c8c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x24b6c
   367f4: e59d200c     	ldr	r2, [sp, #0xc]
   367f8: e5943000     	ldr	r3, [r4] ; [r4+0x0] 0x4cdd8 SYM __stack_chk_guard
   367fc: e1520003     	cmp	r2, r3
   36800: 1a000001     	bne	0x3680c <_ZN19CApplicationManager24applicationListAvailableERK5QListIyE+0x58> @ imm = #0x4
   36804: e28dd014     	add	sp, sp, #20
   36808: e8bd8030     	pop	{r4, r5, pc}
   3680c: ebff6f49     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x242dc
   36810: 00015f30     	andeq	r5, r1, r0, lsr pc
   36814: 000006e0     	andeq	r0, r0, r0, ror #13
   36818: 00000674     	andeq	r0, r0, r4, ror r6

0003681c <_ZN19CApplicationManager18confirmStopRequestEv>:
   3681c: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x3686c <_ZN19CApplicationManager18confirmStopRequestEv+0x50> ; lit@0x3686c =0x15ecc
   36820: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x36870 <_ZN19CApplicationManager18confirmStopRequestEv+0x54> ; lit@0x36870 =0x6e0
   36824: e08f1001     	add	r1, pc, r1
   36828: e52de004     	str	lr, [sp, #-0x4]!
   3682c: e24dd00c     	sub	sp, sp, #12
   36830: e791c003     	ldr	r12, [r1, r3] ; [r1+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   36834: e59c2000     	ldr	r2, [r12] ; [r12+0x0] 0x4cdd8 SYM __stack_chk_guard
   36838: e58d2004     	str	r2, [sp, #0x4]
   3683c: e59de004     	ldr	lr, [sp, #0x4]
   36840: e59c3000     	ldr	r3, [r12] ; [r12+0x0] 0x4cdd8 SYM __stack_chk_guard
   36844: e15e0003     	cmp	lr, r3
   36848: 1a000006     	bne	0x36868 <_ZN19CApplicationManager18confirmStopRequestEv+0x4c> @ imm = #0x18
   3684c: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x36874 <_ZN19CApplicationManager18confirmStopRequestEv+0x58> ; lit@0x36874 =0x674
   36850: e3a0200a     	mov	r2, #10
   36854: e3a03000     	mov	r3, #0
   36858: e791100c     	ldr	r1, [r1, r12] ; [r1+0x674] 0x4cd6c SYM _ZN19CApplicationManager16staticMetaObjectE
   3685c: e28dd00c     	add	sp, sp, #12
   36860: e49de004     	ldr	lr, [sp], #4
   36864: eaff6d08     	b	0x11c8c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x24be0
   36868: ebff6f32     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x24338
   3686c: 00015ecc     	andeq	r5, r1, r12, asr #29
   36870: 000006e0     	andeq	r0, r0, r0, ror #13
   36874: 00000674     	andeq	r0, r0, r4, ror r6

00036878 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv>:
   36878: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   3687c: ed2d8b02     	vpush	{d8}
   36880: e1a06000     	mov	r6, r0
   36884: e59f4f1c     	ldr	r4, [pc, #0xf1c]        @ 0x377a8 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf30> ; lit@0x377a8 =0x15e5c
   36888: e24dd034     	sub	sp, sp, #52
   3688c: e59fcf18     	ldr	r12, [pc, #0xf18]       @ 0x377ac <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf34> ; lit@0x377ac =0x6e0
   36890: e3510000     	cmp	r1, #0
   36894: e08f4004     	add	r4, pc, r4
   36898: e794500c     	ldr	r5, [r4, r12] ; [r4+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   3689c: e5950000     	ldr	r0, [r5] ; [r5+0x0] 0x4cdd8 SYM __stack_chk_guard
   368a0: e58d002c     	str	r0, [sp, #0x2c]
   368a4: 1a00005c     	bne	0x36a1c <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1a4> @ imm = #0x170
   368a8: e352001c     	cmp	r2, #28
   368ac: 908ff102     	addls	pc, pc, r2, lsl #2
   368b0: ea000052     	b	0x36a00 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x188> @ imm = #0x148
   368b4: ea0002c1     	b	0x373c0 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb48> @ imm = #0xb04
   368b8: ea0002b9     	b	0x373a4 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb2c> @ imm = #0xae4
   368bc: ea0002b2     	b	0x3738c <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb14> @ imm = #0xac8
   368c0: ea0002ac     	b	0x37378 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb00> @ imm = #0xab0
   368c4: ea000017     	b	0x36928 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb0> @ imm = #0x5c
   368c8: ea000297     	b	0x3732c <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xab4> @ imm = #0xa5c
   368cc: ea000265     	b	0x37268 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x9f0> @ imm = #0x994
   368d0: ea000236     	b	0x371b0 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x938> @ imm = #0x8d8
   368d4: ea0002a3     	b	0x37368 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xaf0> @ imm = #0xa8c
   368d8: ea00029e     	b	0x37358 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xae0> @ imm = #0xa78
   368dc: ea00029a     	b	0x3734c <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xad4> @ imm = #0xa68
   368e0: ea000295     	b	0x3733c <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xac4> @ imm = #0xa54
   368e4: ea0002e7     	b	0x37488 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xc10> @ imm = #0xb9c
   368e8: ea0002b7     	b	0x373cc <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb54> @ imm = #0xadc
   368ec: ea0002ed     	b	0x374a8 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xc30> @ imm = #0xbb4
   368f0: ea000192     	b	0x36f40 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x6c8> @ imm = #0x648
   368f4: ea000215     	b	0x37150 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x8d8> @ imm = #0x854
   368f8: ea0001e6     	b	0x37098 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x820> @ imm = #0x798
   368fc: ea0001b5     	b	0x36fd8 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x760> @ imm = #0x6d4
   36900: ea0001b0     	b	0x36fc8 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x750> @ imm = #0x6c0
   36904: ea0001a6     	b	0x36fa4 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x72c> @ imm = #0x698
   36908: ea00019c     	b	0x36f80 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x708> @ imm = #0x670
   3690c: ea000193     	b	0x36f60 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x6e8> @ imm = #0x64c
   36910: ea00018e     	b	0x36f50 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x6d8> @ imm = #0x638
   36914: ea00021c     	b	0x3718c <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x914> @ imm = #0x870
   36918: ea000218     	b	0x37180 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x908> @ imm = #0x860
   3691c: ea000212     	b	0x3716c <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x8f4> @ imm = #0x848
   36920: ea00020e     	b	0x37160 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x8e8> @ imm = #0x838
   36924: ea00021e     	b	0x371a4 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x92c> @ imm = #0x878
   36928: e28d9010     	add	r9, sp, #16
   3692c: e5931004     	ldr	r1, [r3, #0x4]
   36930: e28d7014     	add	r7, sp, #20
   36934: e58d300c     	str	r3, [sp, #0xc]
   36938: e1a00009     	mov	r0, r9
   3693c: ebff70a1     	bl	0x12bc8 <_ZN5QListIyEC1ERKS0_@plt> @ imm = #-0x23d7c
   36940: e59d200c     	ldr	r2, [sp, #0xc]
   36944: e1a00007     	mov	r0, r7
   36948: e3a01000     	mov	r1, #0
   3694c: e592b008     	ldr	r11, [r2, #0x8]
   36950: ebff6f88     	bl	0x12778 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x241e0
   36954: e59f3e54     	ldr	r3, [pc, #0xe54]        @ 0x377b0 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf38> ; lit@0x377b0 =0x8f0
   36958: e28d801c     	add	r8, sp, #28
   3695c: e28b1008     	add	r1, r11, #8
   36960: e1a00008     	mov	r0, r8
   36964: e794a003     	ldr	r10, [r4, r3] ; [r4+0x8f0] 0x4cfe8 SYM _ZTV15CallerReference
   36968: e28ae008     	add	lr, r10, #8
   3696c: e58de014     	str	lr, [sp, #0x14]
   36970: ebff6ffb     	bl	0x12964 <_ZN12QDBusMessageC1ERKS_@plt> @ imm = #-0x24014
   36974: e59b000c     	ldr	r0, [r11, #0xc]
   36978: e5901000     	ldr	r1, [r0]
   3697c: e58d0020     	str	r0, [sp, #0x20]
   36980: e281c001     	add	r12, r1, #1
   36984: e35c0001     	cmp	r12, #1
   36988: 9a000004     	bls	0x369a0 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x128> @ imm = #0x10
   3698c: e1902f9f     	ldrex	r2, [r0]
   36990: e2822001     	add	r2, r2, #1
   36994: e1801f92     	strex	r1, r2, [r0]
   36998: e3310000     	teq	r1, #0
   3699c: 1afffffa     	bne	0x3698c <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x114> @ imm = #-0x18
   369a0: e5db4014     	ldrb	r4, [r11, #0x14]
   369a4: e1a00006     	mov	r0, r6
   369a8: e59b6010     	ldr	r6, [r11, #0x10]
   369ac: e1a01009     	mov	r1, r9
   369b0: e1a02007     	mov	r2, r7
   369b4: e6efb074     	uxtb	r11, r4
   369b8: e5cdb028     	strb	r11, [sp, #0x28]
   369bc: e58d6024     	str	r6, [sp, #0x24]
   369c0: ebff6c78     	bl	0x11ba8 <_ZN19CApplicationManager19sendApplicationListE5QListIyE15CallerReference@plt> @ imm = #-0x24e20
   369c4: e59d0020     	ldr	r0, [sp, #0x20]
   369c8: e28a2008     	add	r2, r10, #8
   369cc: e58d2014     	str	r2, [sp, #0x14]
   369d0: e5903000     	ldr	r3, [r0]
   369d4: e3530000     	cmp	r3, #0
   369d8: 1a00035c     	bne	0x37750 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xed8> @ imm = #0xd70
   369dc: e3a01002     	mov	r1, #2
   369e0: e3a02004     	mov	r2, #4
   369e4: ebff6e0d     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x247cc
   369e8: e1a00008     	mov	r0, r8
   369ec: ebff6df0     	bl	0x121b4 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x24840
   369f0: e1a00007     	mov	r0, r7
   369f4: ebff706a     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0x23e58
   369f8: e1a00009     	mov	r0, r9
   369fc: ebff6d89     	bl	0x12028 <_ZN5QListIyED1Ev@plt> @ imm = #-0x249dc
   36a00: e59d002c     	ldr	r0, [sp, #0x2c]
   36a04: e5955000     	ldr	r5, [r5] ; [r5+0x0] 0x4cdd8 SYM __stack_chk_guard
   36a08: e1500005     	cmp	r0, r5
   36a0c: 1a000452     	bne	0x37b5c <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x12e4> @ imm = #0x1148
   36a10: e28dd034     	add	sp, sp, #52
   36a14: ecbd8b02     	vpop	{d8}
   36a18: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   36a1c: e351000c     	cmp	r1, #12
   36a20: 0a000036     	beq	0x36b00 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x288> @ imm = #0xd8
   36a24: e351000a     	cmp	r1, #10
   36a28: 1afffff4     	bne	0x36a00 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x188> @ imm = #-0x30
   36a2c: e5932004     	ldr	r2, [r3, #0x4] ; [r3+0x4] 0x377b4 =0x964
   36a30: e59f7d7c     	ldr	r7, [pc, #0xd7c]        @ 0x377b4 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf3c> ; lit@0x377b4 =0x964
   36a34: e5931000     	ldr	r1, [r3] ; [r3+0x0] 0x377b0 =0x8f0
   36a38: e5928000     	ldr	r8, [r2] ; [r2+0x0] 0x377b4 =0x964
   36a3c: e7949007     	ldr	r9, [r4, r7] ; [r4+0x964] 0x4d05c SYM _ZN19CApplicationManager18startPolicyManagerEv
   36a40: e1580009     	cmp	r8, r9
   36a44: 0a0002dc     	beq	0x375bc <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xd44> @ imm = #0xb70
   36a48: e59fbd68     	ldr	r11, [pc, #0xd68]       @ 0x377b8 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf40> ; lit@0x377b8 =0x840
   36a4c: e5923000     	ldr	r3, [r2] ; [r2+0x0] 0x377b4 =0x964
   36a50: e794c00b     	ldr	r12, [r4, r11] ; [r4+0x840] 0x4cf38 SYM _ZN19CApplicationManager19applicationLaunchedEyRKN29NApplicationManagementServic
   36a54: e153000c     	cmp	r3, r12
   36a58: 0a0002e2     	beq	0x375e8 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xd70> @ imm = #0xb88
   36a5c: e59f7d58     	ldr	r7, [pc, #0xd58]        @ 0x377bc <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf44> ; lit@0x377bc =0x7e8
   36a60: e7948007     	ldr	r8, [r4, r7] ; [r4+0x7e8] 0x4cee0 SYM _ZN19CApplicationManager18applicationStoppedERKyRKN29NApplicationManagementServi
   36a64: e1530008     	cmp	r3, r8
   36a68: 0a0002d7     	beq	0x375cc <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xd54> @ imm = #0xb5c
   36a6c: e59fad4c     	ldr	r10, [pc, #0xd4c]       @ 0x377c0 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf48> ; lit@0x377c0 =0x848
   36a70: e794b00a     	ldr	r11, [r4, r10] ; [r4+0x848] 0x4cf40 SYM _ZN19CApplicationManager27applicationLaunchPermissionEb
   36a74: e153000b     	cmp	r3, r11
   36a78: 0a0002f6     	beq	0x37658 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xde0> @ imm = #0xbd8
   36a7c: e59f0d40     	ldr	r0, [pc, #0xd40]        @ 0x377c4 <_ZN19CApplicationManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf4c> ; lit@0x377c4 =0x65c
