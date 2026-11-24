
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/libControlService.so:	file format elf32-littlearm

Disassembly of section .text:

00006404 <_ZN15CControlService19connectToInterfacesEv>:
    6404: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    6408: e1a04000     	mov	r4, r0
    640c: e59f52b8     	ldr	r5, [pc, #0x2b8]        @ 0x66cc <_ZN15CControlService19connectToInterfacesEv+0x2c8> ; lit@0x66cc =0xfed4
    6410: e24dde85     	sub	sp, sp, #2128
    6414: e59f22b4     	ldr	r2, [pc, #0x2b4]        @ 0x66d0 <_ZN15CControlService19connectToInterfacesEv+0x2cc> ; lit@0x66d0 =0x228
    6418: e24dd004     	sub	sp, sp, #4
    641c: e08f5005     	add	r5, pc, r5
    6420: e59f32ac     	ldr	r3, [pc, #0x2ac]        @ 0x66d4 <_ZN15CControlService19connectToInterfacesEv+0x2d0> ; lit@0x66d4 =0x2c8
    6424: e7956002     	ldr	r6, [r5, r2] ; [r5+0x228] 0x16520 SYM __stack_chk_guard
    6428: e5960000     	ldr	r0, [r6] ; [r6+0x0] 0x16520 SYM __stack_chk_guard
    642c: e58d084c     	str	r0, [sp, #0x84c]
    6430: e795a003     	ldr	r10, [r5, r3] ; [r5+0x2c8] 0x165c0 SYM controlServiceContext
    6434: e59a1008     	ldr	r1, [r10, #0x8] ; [r10+0x8] 0x165c8 SYM _ITM_registerTMCloneTable
    6438: e3510000     	cmp	r1, #0
    643c: 0a000002     	beq	0x644c <_ZN15CControlService19connectToInterfacesEv+0x48> @ imm = #0x8
    6440: e1d170d0     	ldrsb	r7, [r1]
    6444: e3570003     	cmp	r7, #3
    6448: ca000085     	bgt	0x6664 <_ZN15CControlService19connectToInterfacesEv+0x260> @ imm = #0x214
    644c: e59fb284     	ldr	r11, [pc, #0x284]       @ 0x66d8 <_ZN15CControlService19connectToInterfacesEv+0x2d4> ; lit@0x66d8 =0x5ec8
    6450: e3a0101e     	mov	r1, #30
    6454: e28d9030     	add	r9, sp, #48
    6458: e08f000b     	add	r0, pc, r11
    645c: e284b010     	add	r11, r4, #16
    6460: ebfffd54     	bl	0x59b8 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xab0
    6464: e59fc270     	ldr	r12, [pc, #0x270]       @ 0x66dc <_ZN15CControlService19connectToInterfacesEv+0x2d8> ; lit@0x66dc =0x5ed0
    6468: e2498004     	sub	r8, r9, #4
    646c: e58d4004     	str	r4, [sp, #0x4]
    6470: e08f200c     	add	r2, pc, r12
    6474: e284101c     	add	r1, r4, #28
    6478: e58d2008     	str	r2, [sp, #0x8]
    647c: e2843024     	add	r3, r4, #36
    6480: e58d8000     	str	r8, [sp]
    6484: e2842020     	add	r2, r4, #32
    6488: e58d002c     	str	r0, [sp, #0x2c]
    648c: e1a0000b     	mov	r0, r11
    6490: ebfffd75     	bl	0x5a6c <_ZN15QDBusConnection7connectERK7QStringS2_S2_S2_P7QObjectPKc@plt> @ imm = #-0xa2c
    6494: e1a07000     	mov	r7, r0
    6498: e59d002c     	ldr	r0, [sp, #0x2c]
    649c: e590e000     	ldr	lr, [r0] ; [r0+0x0] 0x66d8 =0x5ec8
    64a0: e35e0000     	cmp	lr, #0
    64a4: 1a000023     	bne	0x6538 <_ZN15CControlService19connectToInterfacesEv+0x134> @ imm = #0x8c
    64a8: e3a01002     	mov	r1, #2
    64ac: e3a02004     	mov	r2, #4
    64b0: ebfffd5e     	bl	0x5a30 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xa88
    64b4: e3570000     	cmp	r7, #0
    64b8: 1a000029     	bne	0x6564 <_ZN15CControlService19connectToInterfacesEv+0x160> @ imm = #0xa4
    64bc: e59a8008     	ldr	r8, [r10, #0x8] ; [r10+0x8] 0x165c8 SYM _ITM_registerTMCloneTable
    64c0: e3580000     	cmp	r8, #0
    64c4: 0a000013     	beq	0x6518 <_ZN15CControlService19connectToInterfacesEv+0x114> @ imm = #0x4c
    64c8: e1d890d0     	ldrsb	r9, [r8]
    64cc: e3590001     	cmp	r9, #1
    64d0: da000010     	ble	0x6518 <_ZN15CControlService19connectToInterfacesEv+0x114> @ imm = #0x40
    64d4: e28db034     	add	r11, sp, #52
    64d8: e1a0000a     	mov	r0, r10
    64dc: e3a02002     	mov	r2, #2
    64e0: e1a0100b     	mov	r1, r11
    64e4: ebfffccd     	bl	0x5820 <dlt_user_log_write_start@plt> @ imm = #-0xccc
    64e8: e3500000     	cmp	r0, #0
    64ec: da000009     	ble	0x6518 <_ZN15CControlService19connectToInterfacesEv+0x114> @ imm = #0x24
    64f0: e59f21e8     	ldr	r2, [pc, #0x1e8]        @ 0x66e0 <_ZN15CControlService19connectToInterfacesEv+0x2dc> ; lit@0x66e0 =0x5e00
    64f4: e1a0000b     	mov	r0, r11
    64f8: e08f1002     	add	r1, pc, r2
    64fc: ebfffde4     	bl	0x5c94 <dlt_user_log_write_string@plt> @ imm = #-0x870
    6500: e59f11dc     	ldr	r1, [pc, #0x1dc]        @ 0x66e4 <_ZN15CControlService19connectToInterfacesEv+0x2e0> ; lit@0x66e4 =0x5e88
    6504: e1a0000b     	mov	r0, r11
    6508: e08f1001     	add	r1, pc, r1
    650c: ebfffde0     	bl	0x5c94 <dlt_user_log_write_string@plt> @ imm = #-0x880
    6510: e1a0000b     	mov	r0, r11
    6514: ebfffd57     	bl	0x5a78 <dlt_user_log_write_finish@plt> @ imm = #-0xaa4
    6518: e59dc84c     	ldr	r12, [sp, #0x84c]
    651c: e1a00007     	mov	r0, r7
    6520: e5966000     	ldr	r6, [r6] ; [r6+0x0] 0x16520 SYM __stack_chk_guard
    6524: e15c0006     	cmp	r12, r6
    6528: 1a000060     	bne	0x66b0 <_ZN15CControlService19connectToInterfacesEv+0x2ac> @ imm = #0x180
    652c: e28dde85     	add	sp, sp, #2128
    6530: e28dd004     	add	sp, sp, #4
    6534: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
    6538: e37e0001     	cmn	lr, #1
    653c: 0affffdc     	beq	0x64b4 <_ZN15CControlService19connectToInterfacesEv+0xb0> @ imm = #-0x90
    6540: e1903f9f     	ldrex	r3, [r0]
    6544: e2433001     	sub	r3, r3, #1
    6548: e1802f93     	strex	r2, r3, [r0]
    654c: e3320000     	teq	r2, #0
    6550: 1afffffa     	bne	0x6540 <_ZN15CControlService19connectToInterfacesEv+0x13c> @ imm = #-0x18
    6554: e3530000     	cmp	r3, #0
    6558: 1affffd5     	bne	0x64b4 <_ZN15CControlService19connectToInterfacesEv+0xb0> @ imm = #-0xac
    655c: e59d002c     	ldr	r0, [sp, #0x2c]
    6560: eaffffd0     	b	0x64a8 <_ZN15CControlService19connectToInterfacesEv+0xa4> @ imm = #-0xc0
    6564: e59f017c     	ldr	r0, [pc, #0x17c]        @ 0x66e8 <_ZN15CControlService19connectToInterfacesEv+0x2e4> ; lit@0x66e8 =0x5d08
    6568: e3a01028     	mov	r1, #40
    656c: e284a02c     	add	r10, r4, #44
    6570: e08f0000     	add	r0, pc, r0
    6574: ebfffd0f     	bl	0x59b8 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xbc4
    6578: e1a01008     	mov	r1, r8
    657c: e58d002c     	str	r0, [sp, #0x2c]
    6580: e1a0000a     	mov	r0, r10
    6584: ebfffcf9     	bl	0x5970 <_ZN19QDBusServiceWatcher17addWatchedServiceERK7QString@plt> @ imm = #-0xc1c
    6588: e59d002c     	ldr	r0, [sp, #0x2c]
    658c: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x165c0 SYM controlServiceContext
    6590: e3510000     	cmp	r1, #0
    6594: 0a000041     	beq	0x66a0 <_ZN15CControlService19connectToInterfacesEv+0x29c> @ imm = #0x104
    6598: e3710001     	cmn	r1, #1
    659c: 0a000006     	beq	0x65bc <_ZN15CControlService19connectToInterfacesEv+0x1b8> @ imm = #0x18
    65a0: e190cf9f     	ldrex	r12, [r0]
    65a4: e24cc001     	sub	r12, r12, #1
    65a8: e1802f9c     	strex	r2, r12, [r0]
    65ac: e3320000     	teq	r2, #0
    65b0: 1afffffa     	bne	0x65a0 <_ZN15CControlService19connectToInterfacesEv+0x19c> @ imm = #-0x18
    65b4: e35c0000     	cmp	r12, #0
    65b8: 0a000037     	beq	0x669c <_ZN15CControlService19connectToInterfacesEv+0x298> @ imm = #0xdc
    65bc: e1a0000a     	mov	r0, r10
    65c0: e3a01002     	mov	r1, #2
    65c4: ebfffdc7     	bl	0x5ce8 <_ZN19QDBusServiceWatcher12setWatchModeE6QFlagsINS_13WatchModeFlagEE@plt> @ imm = #-0x8e4
    65c8: e1a0000a     	mov	r0, r10
    65cc: e1a0100b     	mov	r1, r11
    65d0: e3a0b000     	mov	r11, #0
    65d4: ebfffd87     	bl	0x5bf8 <_ZN19QDBusServiceWatcher13setConnectionERK15QDBusConnection@plt> @ imm = #-0x9e4
    65d8: e59f210c     	ldr	r2, [pc, #0x10c]        @ 0x66ec <_ZN15CControlService19connectToInterfacesEv+0x2e8> ; lit@0x66ec =0x214
    65dc: e59f310c     	ldr	r3, [pc, #0x10c]        @ 0x66f0 <_ZN15CControlService19connectToInterfacesEv+0x2ec> ; lit@0x66f0 =0x224
    65e0: e3a00010     	mov	r0, #16
    65e4: e7951002     	ldr	r1, [r5, r2] ; [r5+0x214] 0x1650c SYM _ZN19QDBusServiceWatcher19serviceUnregisteredERK7QString
    65e8: e58db028     	str	r11, [sp, #0x28]
    65ec: e58d1024     	str	r1, [sp, #0x24]
    65f0: e795c003     	ldr	r12, [r5, r3] ; [r5+0x224] 0x1651c SYM _ZN15CControlService21onServiceUnregisteredERK7QString
    65f4: e58db030     	str	r11, [sp, #0x30]
    65f8: e58dc02c     	str	r12, [sp, #0x2c]
    65fc: ebfffc8a     	bl	0x582c <_Znwj@plt>      @ imm = #-0xdd8
    6600: e59dc02c     	ldr	r12, [sp, #0x2c]
    6604: e1a0100a     	mov	r1, r10
    6608: e3a03001     	mov	r3, #1
    660c: e59da030     	ldr	r10, [sp, #0x30]
    6610: e249200c     	sub	r2, r9, #12
    6614: e1a0e000     	mov	lr, r0
    6618: e28d0020     	add	r0, sp, #32
    661c: e58e3000     	str	r3, [lr]
    6620: e1a03004     	mov	r3, r4
    6624: e59f40c8     	ldr	r4, [pc, #0xc8]         @ 0x66f4 <_ZN15CControlService19connectToInterfacesEv+0x2f0> ; lit@0x66f4 =0x2b0
    6628: e58d001c     	str	r0, [sp, #0x1c]
    662c: e7959004     	ldr	r9, [r5, r4] ; [r5+0x2b0] 0x165a8 SYM _ZN9QtPrivate11QSlotObjectIM15CControlServiceFvRK7QStringENS_4ListIS4_vEEvE4impl
    6630: e59f40c0     	ldr	r4, [pc, #0xc0]         @ 0x66f8 <_ZN15CControlService19connectToInterfacesEv+0x2f4> ; lit@0x66f8 =0x234
    6634: e58ea00c     	str	r10, [lr, #0xc]
    6638: e98e1200     	stmib	lr, {r9, r12}
    663c: e58de004     	str	lr, [sp, #0x4]
    6640: e58db008     	str	r11, [sp, #0x8]
    6644: e58db00c     	str	r11, [sp, #0xc]
    6648: e58d8000     	str	r8, [sp]
    664c: e7955004     	ldr	r5, [r5, r4] ; [r5+0x234] 0x1652c SYM _ZN19QDBusServiceWatcher16staticMetaObjectE
    6650: e58d5010     	str	r5, [sp, #0x10]
    6654: ebfffd22     	bl	0x5ae4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0xb78
    6658: e59d001c     	ldr	r0, [sp, #0x1c]
    665c: ebfffdbf     	bl	0x5d60 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x904
    6660: eaffffac     	b	0x6518 <_ZN15CControlService19connectToInterfacesEv+0x114> @ imm = #-0x150
    6664: e28d8034     	add	r8, sp, #52
    6668: e1a0000a     	mov	r0, r10
    666c: e3a02004     	mov	r2, #4
    6670: e1a01008     	mov	r1, r8
    6674: ebfffc69     	bl	0x5820 <dlt_user_log_write_start@plt> @ imm = #-0xe5c
    6678: e3500000     	cmp	r0, #0
    667c: daffff72     	ble	0x644c <_ZN15CControlService19connectToInterfacesEv+0x48> @ imm = #-0x238
    6680: e59f9074     	ldr	r9, [pc, #0x74]         @ 0x66fc <_ZN15CControlService19connectToInterfacesEv+0x2f8> ; lit@0x66fc =0x5c70
    6684: e1a00008     	mov	r0, r8
    6688: e08f1009     	add	r1, pc, r9
    668c: ebfffd80     	bl	0x5c94 <dlt_user_log_write_string@plt> @ imm = #-0xa00
    6690: e1a00008     	mov	r0, r8
    6694: ebfffcf7     	bl	0x5a78 <dlt_user_log_write_finish@plt> @ imm = #-0xc24
    6698: eaffff6b     	b	0x644c <_ZN15CControlService19connectToInterfacesEv+0x48> @ imm = #-0x254
    669c: e59d002c     	ldr	r0, [sp, #0x2c]
    66a0: e3a01002     	mov	r1, #2
    66a4: e3a02004     	mov	r2, #4
    66a8: ebfffce0     	bl	0x5a30 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xc80
    66ac: eaffffc2     	b	0x65bc <_ZN15CControlService19connectToInterfacesEv+0x1b8> @ imm = #-0xf8
    66b0: ebfffd17     	bl	0x5b14 <__stack_chk_fail@plt> @ imm = #-0xba4
    66b4: e1a00008     	mov	r0, r8
    66b8: ebfffda2     	bl	0x5d48 <_ZN7QStringD1Ev@plt> @ imm = #-0x978
    66bc: ebfffd17     	bl	0x5b20 <__cxa_end_cleanup@plt> @ imm = #-0xba4
    66c0: e1a00008     	mov	r0, r8
    66c4: ebfffd9f     	bl	0x5d48 <_ZN7QStringD1Ev@plt> @ imm = #-0x984
    66c8: ebfffd14     	bl	0x5b20 <__cxa_end_cleanup@plt> @ imm = #-0xbb0
    66cc: 0000fed4     	<unknown>
    66d0: 00000228     	andeq	r0, r0, r8, lsr #4
    66d4: 000002c8     	andeq	r0, r0, r8, asr #5
    66d8: 00005ec8     	andeq	r5, r0, r8, asr #29
    66dc: 00005ed0     	ldrdeq	r5, r6, [r0], -r0
    66e0: 00005e00     	andeq	r5, r0, r0, lsl #28
    66e4: 00005e88     	andeq	r5, r0, r8, lsl #29
    66e8: 00005d08     	andeq	r5, r0, r8, lsl #26
    66ec: 00000214     	andeq	r0, r0, r4, lsl r2
    66f0: 00000224     	andeq	r0, r0, r4, lsr #4
    66f4: 000002b0     	strheq	r0, [r0], -r0
    66f8: 00000234     	andeq	r0, r0, r4, lsr r2
    66fc: 00005c70     	andeq	r5, r0, r0, ror r12
