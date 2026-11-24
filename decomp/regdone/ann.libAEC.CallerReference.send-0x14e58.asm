
usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

00014e58 <_ZN15CallerReference4sendEv>:
   14e58: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   14e5c: e1a07000     	mov	r7, r0
   14e60: e59f5a2c     	ldr	r5, [pc, #0xa2c]        @ 0x15894 <_ZN15CallerReference4sendEv+0xa3c> ; lit@0x15894 =0x37880
   14e64: e24dde85     	sub	sp, sp, #2128
   14e68: e59f3a28     	ldr	r3, [pc, #0xa28]        @ 0x15898 <_ZN15CallerReference4sendEv+0xa40> ; lit@0x15898 =0x6e0
   14e6c: e24dd004     	sub	sp, sp, #4
   14e70: e08f5005     	add	r5, pc, r5
   14e74: e7958003     	ldr	r8, [r5, r3] ; [r5+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   14e78: e5980000     	ldr	r0, [r8] ; [r8+0x0] 0x4cdd8 SYM __stack_chk_guard
   14e7c: e58d084c     	str	r0, [sp, #0x84c]
   14e80: e5d71014     	ldrb	r1, [r7, #0x14]
   14e84: e3510000     	cmp	r1, #0
   14e88: 0a000036     	beq	0x14f68 <_ZN15CallerReference4sendEv+0x110> @ imm = #0xd8
   14e8c: e28da020     	add	r10, sp, #32
   14e90: e59fba04     	ldr	r11, [pc, #0xa04]       @ 0x1589c <_ZN15CallerReference4sendEv+0xa44> ; lit@0x1589c =0x8b0
   14e94: e24a900c     	sub	r9, r10, #12
   14e98: e287100c     	add	r1, r7, #12
   14e9c: e1a00009     	mov	r0, r9
   14ea0: ebfff6bb     	bl	0x12994 <_ZN15QDBusConnectionC1ERK7QString@plt> @ imm = #-0x2514
   14ea4: e5970010     	ldr	r0, [r7, #0x10]
   14ea8: e795600b     	ldr	r6, [r5, r11] ; [r5+0x8b0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   14eac: e3500000     	cmp	r0, #0
   14eb0: e596c000     	ldr	r12, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   14eb4: 0a000064     	beq	0x1504c <_ZN15CallerReference4sendEv+0x1f4> @ imm = #0x190
   14eb8: e21ca001     	ands	r10, r12, #1
   14ebc: 0a0000d6     	beq	0x1521c <_ZN15CallerReference4sendEv+0x3c4> @ imm = #0x358
   14ec0: e59f09d8     	ldr	r0, [pc, #0x9d8]        @ 0x158a0 <_ZN15CallerReference4sendEv+0xa48> ; lit@0x158a0 =0x6f8
   14ec4: e795b000     	ldr	r11, [r5, r0] ; [r5+0x6f8] 0x4cdf0 SYM _ZZN13PrivateLogger14privateContextEvE1c
   14ec8: e59b0008     	ldr	r0, [r11, #0x8] ; [r11+0x8] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   14ecc: e3500000     	cmp	r0, #0
   14ed0: 0a000015     	beq	0x14f2c <_ZN15CallerReference4sendEv+0xd4> @ imm = #0x54
   14ed4: e5961000     	ldr	r1, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   14ed8: e211a001     	ands	r10, r1, #1
   14edc: 0a000051     	beq	0x15028 <_ZN15CallerReference4sendEv+0x1d0> @ imm = #0x144
   14ee0: e1d040d0     	ldrsb	r4, [r0]
   14ee4: e3540003     	cmp	r4, #3
   14ee8: da00000f     	ble	0x14f2c <_ZN15CallerReference4sendEv+0xd4> @ imm = #0x3c
   14eec: e5961000     	ldr	r1, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   14ef0: e211a001     	ands	r10, r1, #1
   14ef4: 0a0000d5     	beq	0x15250 <_ZN15CallerReference4sendEv+0x3f8> @ imm = #0x354
   14ef8: e28d5034     	add	r5, sp, #52
   14efc: e1a0000b     	mov	r0, r11
   14f00: e3a02004     	mov	r2, #4
   14f04: e1a01005     	mov	r1, r5
   14f08: ebfff32f     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x3344
   14f0c: e3500000     	cmp	r0, #0
   14f10: da000005     	ble	0x14f2c <_ZN15CallerReference4sendEv+0xd4> @ imm = #0x14
   14f14: e59fb988     	ldr	r11, [pc, #0x988]       @ 0x158a4 <_ZN15CallerReference4sendEv+0xa4c> ; lit@0x158a4 =0x25610
   14f18: e1a00005     	mov	r0, r5
   14f1c: e08f100b     	add	r1, pc, r11
   14f20: ebfff6e3     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x2474
   14f24: e1a00005     	mov	r0, r5
   14f28: ebfff519     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x2b9c
   14f2c: e5972010     	ldr	r2, [r7, #0x10]
   14f30: e2871008     	add	r1, r7, #8
   14f34: e59fc96c     	ldr	r12, [pc, #0x96c]       @ 0x158a8 <_ZN15CallerReference4sendEv+0xa50> ; lit@0x158a8 =0x2561c
   14f38: e3e0a000     	mvn	r10, #0
   14f3c: e59f7968     	ldr	r7, [pc, #0x968]        @ 0x158ac <_ZN15CallerReference4sendEv+0xa54> ; lit@0x158ac =0x25630
   14f40: e1a00009     	mov	r0, r9
   14f44: e58da004     	str	r10, [sp, #0x4]
   14f48: e08f300c     	add	r3, pc, r12
   14f4c: e08f4007     	add	r4, pc, r7
   14f50: e58d4000     	str	r4, [sp]
   14f54: ebfff65b     	bl	0x128c8 <_ZNK15QDBusConnection16callWithCallbackERK12QDBusMessageP7QObjectPKcS6_i@plt> @ imm = #-0x2694
   14f58: e1a07000     	mov	r7, r0
   14f5c: e1a00009     	mov	r0, r9
   14f60: ebfff3f4     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x3030
   14f64: ea000020     	b	0x14fec <_ZN15CallerReference4sendEv+0x194> @ imm = #0x80
   14f68: e59f292c     	ldr	r2, [pc, #0x92c]        @ 0x1589c <_ZN15CallerReference4sendEv+0xa44> ; lit@0x1589c =0x8b0
   14f6c: e7956002     	ldr	r6, [r5, r2] ; [r5+0x8b0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   14f70: e5964000     	ldr	r4, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   14f74: e2147001     	ands	r7, r4, #1
   14f78: 0a000023     	beq	0x1500c <_ZN15CallerReference4sendEv+0x1b4> @ imm = #0x8c
   14f7c: e59f991c     	ldr	r9, [pc, #0x91c]        @ 0x158a0 <_ZN15CallerReference4sendEv+0xa48> ; lit@0x158a0 =0x6f8
   14f80: e7954009     	ldr	r4, [r5, r9] ; [r5+0x6f8] 0x4cdf0 SYM _ZZN13PrivateLogger14privateContextEvE1c
   14f84: e594b008     	ldr	r11, [r4, #0x8] ; [r4+0x8] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   14f88: e35b0000     	cmp	r11, #0
   14f8c: 0a000015     	beq	0x14fe8 <_ZN15CallerReference4sendEv+0x190> @ imm = #0x54
   14f90: e5960000     	ldr	r0, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   14f94: e2107001     	ands	r7, r0, #1
   14f98: 0a0000a6     	beq	0x15238 <_ZN15CallerReference4sendEv+0x3e0> @ imm = #0x298
   14f9c: e1dbc0d0     	ldrsb	r12, [r11]
   14fa0: e35c0002     	cmp	r12, #2
   14fa4: da00000f     	ble	0x14fe8 <_ZN15CallerReference4sendEv+0x190> @ imm = #0x3c
   14fa8: e5963000     	ldr	r3, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   14fac: e2137001     	ands	r7, r3, #1
   14fb0: 0a0000c1     	beq	0x152bc <_ZN15CallerReference4sendEv+0x464> @ imm = #0x304
   14fb4: e28d5034     	add	r5, sp, #52
   14fb8: e1a00004     	mov	r0, r4
   14fbc: e3a02003     	mov	r2, #3
   14fc0: e1a01005     	mov	r1, r5
   14fc4: ebfff300     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x3400
   14fc8: e3500000     	cmp	r0, #0
   14fcc: da000005     	ble	0x14fe8 <_ZN15CallerReference4sendEv+0x190> @ imm = #0x14
   14fd0: e59f48d8     	ldr	r4, [pc, #0x8d8]        @ 0x158b0 <_ZN15CallerReference4sendEv+0xa58> ; lit@0x158b0 =0x2562c
   14fd4: e1a00005     	mov	r0, r5
   14fd8: e08f1004     	add	r1, pc, r4
   14fdc: ebfff6b4     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x2530
   14fe0: e1a00005     	mov	r0, r5
   14fe4: ebfff4ea     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x2c58
   14fe8: e3a07000     	mov	r7, #0
   14fec: e59d984c     	ldr	r9, [sp, #0x84c]
   14ff0: e1a00007     	mov	r0, r7
   14ff4: e5988000     	ldr	r8, [r8] ; [r8+0x0] 0x4cdd8 SYM __stack_chk_guard
   14ff8: e1590008     	cmp	r9, r8
   14ffc: 1a0001ff     	bne	0x15800 <_ZN15CallerReference4sendEv+0x9a8> @ imm = #0x7fc
   15000: e28dde85     	add	sp, sp, #2128
   15004: e28dd004     	add	sp, sp, #4
   15008: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   1500c: e1a00006     	mov	r0, r6
   15010: e59fa888     	ldr	r10, [pc, #0x888]       @ 0x158a0 <_ZN15CallerReference4sendEv+0xa48> ; lit@0x158a0 =0x6f8
   15014: ebfff70f     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x23c4
   15018: e3500000     	cmp	r0, #0
   1501c: 1a0000c1     	bne	0x15328 <_ZN15CallerReference4sendEv+0x4d0> @ imm = #0x304
   15020: e795400a     	ldr	r4, [r5, r10] ; [r5+0x6f8] 0x4cdf0 SYM _ZZN13PrivateLogger14privateContextEvE1c
   15024: eaffffd6     	b	0x14f84 <_ZN15CallerReference4sendEv+0x12c> @ imm = #-0xa8
   15028: e1a00006     	mov	r0, r6
   1502c: ebfff709     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x23dc
   15030: e3500000     	cmp	r0, #0
   15034: 1a000109     	bne	0x15460 <_ZN15CallerReference4sendEv+0x608> @ imm = #0x424
   15038: e59b0008     	ldr	r0, [r11, #0x8] ; [r11+0x8] 0x4ce00 SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperI15CallerReferenceLb1EE8DestructE
   1503c: e1d040d0     	ldrsb	r4, [r0]
   15040: e3540003     	cmp	r4, #3
   15044: caffffa8     	bgt	0x14eec <_ZN15CallerReference4sendEv+0x94> @ imm = #-0x160
   15048: eaffffb7     	b	0x14f2c <_ZN15CallerReference4sendEv+0xd4> @ imm = #-0x124
   1504c: e21cb001     	ands	r11, r12, #1
   15050: 0a0000fb     	beq	0x15444 <_ZN15CallerReference4sendEv+0x5ec> @ imm = #0x3ec
   15054: e59f3844     	ldr	r3, [pc, #0x844]        @ 0x158a0 <_ZN15CallerReference4sendEv+0xa48> ; lit@0x158a0 =0x6f8
   15058: e7954003     	ldr	r4, [r5, r3] ; [r5+0x6f8] 0x4cdf0 SYM _ZZN13PrivateLogger14privateContextEvE1c
   1505c: e5942008     	ldr	r2, [r4, #0x8] ; [r4+0x8] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   15060: e3520000     	cmp	r2, #0
   15064: 0a000015     	beq	0x150c0 <_ZN15CallerReference4sendEv+0x268> @ imm = #0x54
   15068: e5960000     	ldr	r0, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   1506c: e210b001     	ands	r11, r0, #1
   15070: 0a000113     	beq	0x154c4 <_ZN15CallerReference4sendEv+0x66c> @ imm = #0x44c
   15074: e1d200d0     	ldrsb	r0, [r2]
   15078: e3500003     	cmp	r0, #3
   1507c: da00000f     	ble	0x150c0 <_ZN15CallerReference4sendEv+0x268> @ imm = #0x3c
   15080: e596b000     	ldr	r11, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15084: e21bb001     	ands	r11, r11, #1
   15088: 0a000113     	beq	0x154dc <_ZN15CallerReference4sendEv+0x684> @ imm = #0x44c
   1508c: e28db034     	add	r11, sp, #52
   15090: e1a00004     	mov	r0, r4
   15094: e3a02004     	mov	r2, #4
   15098: e1a0100b     	mov	r1, r11
   1509c: ebfff2ca     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x34d8
   150a0: e3500000     	cmp	r0, #0
   150a4: da000005     	ble	0x150c0 <_ZN15CallerReference4sendEv+0x268> @ imm = #0x14
   150a8: e59f2804     	ldr	r2, [pc, #0x804]        @ 0x158b4 <_ZN15CallerReference4sendEv+0xa5c> ; lit@0x158b4 =0x254ec
   150ac: e1a0000b     	mov	r0, r11
   150b0: e08f1002     	add	r1, pc, r2
   150b4: ebfff67e     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x2608
   150b8: e1a0000b     	mov	r0, r11
   150bc: ebfff4b4     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x2d30
   150c0: e24a0008     	sub	r0, r10, #8
   150c4: e2872008     	add	r2, r7, #8
   150c8: e58d000c     	str	r0, [sp, #0xc]
   150cc: e1a01009     	mov	r1, r9
   150d0: e3e03000     	mvn	r3, #0
   150d4: e28d0018     	add	r0, sp, #24
   150d8: ebfff372     	bl	0x11ea8 <_ZNK15QDBusConnection9asyncCallERK12QDBusMessagei@plt> @ imm = #-0x3238
   150dc: e28d0018     	add	r0, sp, #24
   150e0: ebfff56e     	bl	0x126a0 <_ZNK16QDBusPendingCall7isErrorEv@plt> @ imm = #-0x2a48
   150e4: e3500000     	cmp	r0, #0
   150e8: 0a0000f3     	beq	0x154bc <_ZN15CallerReference4sendEv+0x664> @ imm = #0x3cc
   150ec: e5967000     	ldr	r7, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   150f0: e217b001     	ands	r11, r7, #1
   150f4: 0a000113     	beq	0x15548 <_ZN15CallerReference4sendEv+0x6f0> @ imm = #0x44c
   150f8: e5940008     	ldr	r0, [r4, #0x8] ; [r4+0x8] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   150fc: e3500000     	cmp	r0, #0
   15100: 0a000041     	beq	0x1520c <_ZN15CallerReference4sendEv+0x3b4> @ imm = #0x104
   15104: e5962000     	ldr	r2, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15108: e2127001     	ands	r7, r2, #1
   1510c: 0a000140     	beq	0x15614 <_ZN15CallerReference4sendEv+0x7bc> @ imm = #0x500
   15110: e1d0e0d0     	ldrsb	lr, [r0]
   15114: e35e0001     	cmp	lr, #1
   15118: da00003b     	ble	0x1520c <_ZN15CallerReference4sendEv+0x3b4> @ imm = #0xec
   1511c: e5962000     	ldr	r2, [r6] ; [r6+0x0] 0x4cfa8 SYM _ZGVZN13PrivateLogger14privateContextEvE1c
   15120: e2127001     	ands	r7, r2, #1
   15124: 0a000157     	beq	0x15688 <_ZN15CallerReference4sendEv+0x830> @ imm = #0x55c
   15128: e28d7034     	add	r7, sp, #52
   1512c: e1a00004     	mov	r0, r4
   15130: e3a02002     	mov	r2, #2
   15134: e1a01007     	mov	r1, r7
   15138: ebfff2a3     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x3574
   1513c: e3500000     	cmp	r0, #0
   15140: da000031     	ble	0x1520c <_ZN15CallerReference4sendEv+0x3b4> @ imm = #0xc4
   15144: e59f576c     	ldr	r5, [pc, #0x76c]        @ 0x158b8 <_ZN15CallerReference4sendEv+0xa60> ; lit@0x158b8 =0x2548c
   15148: e1a00007     	mov	r0, r7
   1514c: e08f1005     	add	r1, pc, r5
   15150: ebfff657     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x26a4
   15154: e28d4024     	add	r4, sp, #36
   15158: e28d1018     	add	r1, sp, #24
   1515c: e1a00004     	mov	r0, r4
   15160: ebfff338     	bl	0x11e48 <_ZNK16QDBusPendingCall5errorEv@plt> @ imm = #-0x3320
   15164: e24a5004     	sub	r5, r10, #4
   15168: e1a01004     	mov	r1, r4
   1516c: e1a00005     	mov	r0, r5
   15170: ebfff331     	bl	0x11e3c <_ZNK10QDBusError7messageEv@plt> @ imm = #-0x333c
   15174: e1a0000a     	mov	r0, r10
   15178: e1a01005     	mov	r1, r5
   1517c: ebfff3d0     	bl	0x120c4 <_ZNK7QString11toLocal8BitEv@plt> @ imm = #-0x30c0
   15180: e59dc020     	ldr	r12, [sp, #0x20]
   15184: e1a00007     	mov	r0, r7
   15188: e59ce00c     	ldr	lr, [r12, #0xc]
   1518c: e08c100e     	add	r1, r12, lr
   15190: ebfff647     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x26e4
   15194: e59d0020     	ldr	r0, [sp, #0x20]
   15198: e590a000     	ldr	r10, [r0] ; [r0+0x0] 0x158a0 =0x6f8
   1519c: e35a0000     	cmp	r10, #0
   151a0: 1a000180     	bne	0x157a8 <_ZN15CallerReference4sendEv+0x950> @ imm = #0x600
   151a4: e3a01001     	mov	r1, #1
   151a8: e3a02004     	mov	r2, #4
   151ac: ebfff41b     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2f94
   151b0: e59d001c     	ldr	r0, [sp, #0x1c]
   151b4: e590b000     	ldr	r11, [r0]
   151b8: e35b0000     	cmp	r11, #0
   151bc: 1a000184     	bne	0x157d4 <_ZN15CallerReference4sendEv+0x97c> @ imm = #0x610
   151c0: e3a01002     	mov	r1, #2
   151c4: e3a02004     	mov	r2, #4
   151c8: ebfff414     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2fb0
   151cc: e59d002c     	ldr	r0, [sp, #0x2c]
   151d0: e5906000     	ldr	r6, [r0]
   151d4: e3560000     	cmp	r6, #0
   151d8: 1a00015c     	bne	0x15750 <_ZN15CallerReference4sendEv+0x8f8> @ imm = #0x570
   151dc: e3a01002     	mov	r1, #2
   151e0: e3a02004     	mov	r2, #4
   151e4: ebfff40d     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2fcc
   151e8: e59d0028     	ldr	r0, [sp, #0x28]
   151ec: e5904000     	ldr	r4, [r0]
   151f0: e3540000     	cmp	r4, #0
   151f4: 1a000160     	bne	0x1577c <_ZN15CallerReference4sendEv+0x924> @ imm = #0x580
   151f8: e3a01002     	mov	r1, #2
   151fc: e3a02004     	mov	r2, #4
   15200: ebfff406     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2fe8
   15204: e1a00007     	mov	r0, r7
   15208: ebfff461     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x2e7c
   1520c: e3a07000     	mov	r7, #0
   15210: e28d0018     	add	r0, sp, #24
   15214: ebfff359     	bl	0x11f80 <_ZN16QDBusPendingCallD1Ev@plt> @ imm = #-0x329c
   15218: eaffff4f     	b	0x14f5c <_ZN15CallerReference4sendEv+0x104> @ imm = #-0x2c4
   1521c: e1a00006     	mov	r0, r6
   15220: ebfff68c     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x25d0
   15224: e59fc674     	ldr	r12, [pc, #0x674]       @ 0x158a0 <_ZN15CallerReference4sendEv+0xa48> ; lit@0x158a0 =0x6f8
   15228: e3500000     	cmp	r0, #0
   1522c: 1a000055     	bne	0x15388 <_ZN15CallerReference4sendEv+0x530> @ imm = #0x154
   15230: e795b00c     	ldr	r11, [r5, r12]
   15234: eaffff23     	b	0x14ec8 <_ZN15CallerReference4sendEv+0x70> @ imm = #-0x374
   15238: e1a00006     	mov	r0, r6
   1523c: ebfff685     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x25ec
   15240: e3500000     	cmp	r0, #0
   15244: 1a000067     	bne	0x153e8 <_ZN15CallerReference4sendEv+0x590> @ imm = #0x19c
   15248: e594b008     	ldr	r11, [r4, #0x8] ; [r4+0x8] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   1524c: eaffff52     	b	0x14f9c <_ZN15CallerReference4sendEv+0x144> @ imm = #-0x2b8
   15250: e1a00006     	mov	r0, r6
   15254: ebfff67f     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x2604
   15258: e3500000     	cmp	r0, #0
   1525c: 0affff25     	beq	0x14ef8 <_ZN15CallerReference4sendEv+0xa0> @ imm = #-0x36c
   15260: e59fc654     	ldr	r12, [pc, #0x654]       @ 0x158bc <_ZN15CallerReference4sendEv+0xa64> ; lit@0x158bc =0x252a8
   15264: e1a0000b     	mov	r0, r11
   15268: e59fe650     	ldr	lr, [pc, #0x650]        @ 0x158c0 <_ZN15CallerReference4sendEv+0xa68> ; lit@0x158c0 =0x252a8
   1526c: e08f100c     	add	r1, pc, r12
   15270: e5cba000     	strb	r10, [r11]
   15274: e08f200e     	add	r2, pc, lr
   15278: e5cba001     	strb	r10, [r11, #0x1]
   1527c: e5cba002     	strb	r10, [r11, #0x2]
   15280: e5cba003     	strb	r10, [r11, #0x3]
   15284: e58ba004     	str	r10, [r11, #0x4]
   15288: e58ba008     	str	r10, [r11, #0x8]
   1528c: e58ba00c     	str	r10, [r11, #0xc]
   15290: e5cba010     	strb	r10, [r11, #0x10]
   15294: ebfff4da     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x2c98
   15298: e1a00006     	mov	r0, r6
   1529c: e59f6620     	ldr	r6, [pc, #0x620]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   152a0: ebfff3b1     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x313c
   152a4: e59f361c     	ldr	r3, [pc, #0x61c]        @ 0x158c8 <_ZN15CallerReference4sendEv+0xa70> ; lit@0x158c8 =0x37e38
   152a8: e1a0000b     	mov	r0, r11
   152ac: e08f2003     	add	r2, pc, r3
   152b0: e7951006     	ldr	r1, [r5, r6]
   152b4: ebfff26b     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x3654
   152b8: eaffff0e     	b	0x14ef8 <_ZN15CallerReference4sendEv+0xa0> @ imm = #-0x3c8
   152bc: e1a00006     	mov	r0, r6
   152c0: ebfff664     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x2670
   152c4: e3500000     	cmp	r0, #0
   152c8: 0affff39     	beq	0x14fb4 <_ZN15CallerReference4sendEv+0x15c> @ imm = #-0x31c
   152cc: e59f15f8     	ldr	r1, [pc, #0x5f8]        @ 0x158cc <_ZN15CallerReference4sendEv+0xa74> ; lit@0x158cc =0x2523c
   152d0: e1a00004     	mov	r0, r4
   152d4: e59fe5f4     	ldr	lr, [pc, #0x5f4]        @ 0x158d0 <_ZN15CallerReference4sendEv+0xa78> ; lit@0x158d0 =0x2523c
   152d8: e08f1001     	add	r1, pc, r1
   152dc: e5c47000     	strb	r7, [r4]
   152e0: e08f200e     	add	r2, pc, lr
   152e4: e5c47001     	strb	r7, [r4, #0x1]
   152e8: e5c47002     	strb	r7, [r4, #0x2]
   152ec: e5c47003     	strb	r7, [r4, #0x3]
   152f0: e5847004     	str	r7, [r4, #0x4]
   152f4: e5847008     	str	r7, [r4, #0x8]
   152f8: e584700c     	str	r7, [r4, #0xc]
   152fc: e5c47010     	strb	r7, [r4, #0x10]
   15300: ebfff4bf     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x2d04
   15304: e1a00006     	mov	r0, r6
   15308: e59f65b4     	ldr	r6, [pc, #0x5b4]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   1530c: ebfff396     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x31a8
   15310: e59f25bc     	ldr	r2, [pc, #0x5bc]        @ 0x158d4 <_ZN15CallerReference4sendEv+0xa7c> ; lit@0x158d4 =0x37dcc
   15314: e1a00004     	mov	r0, r4
   15318: e08f2002     	add	r2, pc, r2
   1531c: e7951006     	ldr	r1, [r5, r6]
   15320: ebfff250     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x36c0
   15324: eaffff22     	b	0x14fb4 <_ZN15CallerReference4sendEv+0x15c> @ imm = #-0x378
   15328: e795400a     	ldr	r4, [r5, r10]
   1532c: e59fb5a4     	ldr	r11, [pc, #0x5a4]       @ 0x158d8 <_ZN15CallerReference4sendEv+0xa80> ; lit@0x158d8 =0x251e0
   15330: e59fc5a4     	ldr	r12, [pc, #0x5a4]       @ 0x158dc <_ZN15CallerReference4sendEv+0xa84> ; lit@0x158dc =0x251e0
   15334: e08f100b     	add	r1, pc, r11
   15338: e1a00004     	mov	r0, r4
   1533c: e08f200c     	add	r2, pc, r12
   15340: e5c47000     	strb	r7, [r4]
   15344: e5c47001     	strb	r7, [r4, #0x1]
   15348: e5c47002     	strb	r7, [r4, #0x2]
   1534c: e5c47003     	strb	r7, [r4, #0x3]
   15350: e5847004     	str	r7, [r4, #0x4]
   15354: e5847008     	str	r7, [r4, #0x8]
   15358: e584700c     	str	r7, [r4, #0xc]
   1535c: e5c47010     	strb	r7, [r4, #0x10]
   15360: ebfff4a7     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x2d64
   15364: e1a00006     	mov	r0, r6
   15368: ebfff37f     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3204
   1536c: e59f3550     	ldr	r3, [pc, #0x550]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   15370: e59f1568     	ldr	r1, [pc, #0x568]        @ 0x158e0 <_ZN15CallerReference4sendEv+0xa88> ; lit@0x158e0 =0x37d6c
   15374: e1a00004     	mov	r0, r4
   15378: e08f2001     	add	r2, pc, r1
   1537c: e7951003     	ldr	r1, [r5, r3]
   15380: ebfff238     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x3720
   15384: eafffefe     	b	0x14f84 <_ZN15CallerReference4sendEv+0x12c> @ imm = #-0x408
   15388: e795b00c     	ldr	r11, [r5, r12]
   1538c: e59fe550     	ldr	lr, [pc, #0x550]        @ 0x158e4 <_ZN15CallerReference4sendEv+0xa8c> ; lit@0x158e4 =0x25180
   15390: e59f2550     	ldr	r2, [pc, #0x550]        @ 0x158e8 <_ZN15CallerReference4sendEv+0xa90> ; lit@0x158e8 =0x25180
   15394: e08f100e     	add	r1, pc, lr
   15398: e1a0000b     	mov	r0, r11
   1539c: e08f2002     	add	r2, pc, r2
   153a0: e5cba000     	strb	r10, [r11]
   153a4: e5cba001     	strb	r10, [r11, #0x1]
   153a8: e5cba002     	strb	r10, [r11, #0x2]
   153ac: e5cba003     	strb	r10, [r11, #0x3]
   153b0: e58ba004     	str	r10, [r11, #0x4]
   153b4: e58ba008     	str	r10, [r11, #0x8]
   153b8: e58ba00c     	str	r10, [r11, #0xc]
   153bc: e5cba010     	strb	r10, [r11, #0x10]
   153c0: ebfff48f     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x2dc4
   153c4: e1a00006     	mov	r0, r6
   153c8: e59f451c     	ldr	r4, [pc, #0x51c]        @ 0x158ec <_ZN15CallerReference4sendEv+0xa94> ; lit@0x158ec =0x37d0c
   153cc: ebfff366     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3268
   153d0: e59f34ec     	ldr	r3, [pc, #0x4ec]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   153d4: e1a0000b     	mov	r0, r11
   153d8: e08f2004     	add	r2, pc, r4
   153dc: e7951003     	ldr	r1, [r5, r3]
   153e0: ebfff220     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x3780
   153e4: eafffeb7     	b	0x14ec8 <_ZN15CallerReference4sendEv+0x70> @ imm = #-0x524
   153e8: e59fe500     	ldr	lr, [pc, #0x500]        @ 0x158f0 <_ZN15CallerReference4sendEv+0xa98> ; lit@0x158f0 =0x25120
   153ec: e1a00004     	mov	r0, r4
   153f0: e59f24fc     	ldr	r2, [pc, #0x4fc]        @ 0x158f4 <_ZN15CallerReference4sendEv+0xa9c> ; lit@0x158f4 =0x25120
   153f4: e08f100e     	add	r1, pc, lr
   153f8: e5c47000     	strb	r7, [r4]
   153fc: e08f2002     	add	r2, pc, r2
   15400: e5c47001     	strb	r7, [r4, #0x1]
   15404: e5c47002     	strb	r7, [r4, #0x2]
   15408: e5c47003     	strb	r7, [r4, #0x3]
   1540c: e5847004     	str	r7, [r4, #0x4]
   15410: e5847008     	str	r7, [r4, #0x8]
   15414: e584700c     	str	r7, [r4, #0xc]
   15418: e5c47010     	strb	r7, [r4, #0x10]
   1541c: ebfff478     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x2e20
   15420: e59f949c     	ldr	r9, [pc, #0x49c]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   15424: e1a00006     	mov	r0, r6
   15428: e59fa4c8     	ldr	r10, [pc, #0x4c8]       @ 0x158f8 <_ZN15CallerReference4sendEv+0xaa0> ; lit@0x158f8 =0x37cb0
   1542c: ebfff34e     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x32c8
   15430: e1a00004     	mov	r0, r4
   15434: e08f200a     	add	r2, pc, r10
   15438: e7951009     	ldr	r1, [r5, r9]
   1543c: ebfff209     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x37dc
   15440: eaffff80     	b	0x15248 <_ZN15CallerReference4sendEv+0x3f0> @ imm = #-0x200
   15444: e1a00006     	mov	r0, r6
   15448: e59f4450     	ldr	r4, [pc, #0x450]        @ 0x158a0 <_ZN15CallerReference4sendEv+0xa48> ; lit@0x158a0 =0x6f8
   1544c: ebfff601     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x27fc
   15450: e3500000     	cmp	r0, #0
   15454: 1a000056     	bne	0x155b4 <_ZN15CallerReference4sendEv+0x75c> @ imm = #0x158
   15458: e7954004     	ldr	r4, [r5, r4]
   1545c: eafffefe     	b	0x1505c <_ZN15CallerReference4sendEv+0x204> @ imm = #-0x408
   15460: e59fc494     	ldr	r12, [pc, #0x494]       @ 0x158fc <_ZN15CallerReference4sendEv+0xaa4> ; lit@0x158fc =0x250a8
   15464: e1a0000b     	mov	r0, r11
   15468: e59fe490     	ldr	lr, [pc, #0x490]        @ 0x15900 <_ZN15CallerReference4sendEv+0xaa8> ; lit@0x15900 =0x250a8
   1546c: e08f100c     	add	r1, pc, r12
   15470: e5cba000     	strb	r10, [r11]
   15474: e08f200e     	add	r2, pc, lr
   15478: e5cba001     	strb	r10, [r11, #0x1]
   1547c: e5cba002     	strb	r10, [r11, #0x2]
   15480: e5cba003     	strb	r10, [r11, #0x3]
   15484: e58ba004     	str	r10, [r11, #0x4]
   15488: e58ba008     	str	r10, [r11, #0x8]
   1548c: e58ba00c     	str	r10, [r11, #0xc]
   15490: e5cba010     	strb	r10, [r11, #0x10]
   15494: ebfff45a     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x2e98
   15498: e1a00006     	mov	r0, r6
   1549c: ebfff332     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3338
   154a0: e59f341c     	ldr	r3, [pc, #0x41c]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   154a4: e59f2458     	ldr	r2, [pc, #0x458]        @ 0x15904 <_ZN15CallerReference4sendEv+0xaac> ; lit@0x15904 =0x37c38
   154a8: e1a0000b     	mov	r0, r11
   154ac: e08f2002     	add	r2, pc, r2
   154b0: e7951003     	ldr	r1, [r5, r3]
   154b4: ebfff1eb     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x3854
   154b8: eafffede     	b	0x15038 <_ZN15CallerReference4sendEv+0x1e0> @ imm = #-0x488
   154bc: e3a07001     	mov	r7, #1
   154c0: eaffff52     	b	0x15210 <_ZN15CallerReference4sendEv+0x3b8> @ imm = #-0x2b8
   154c4: e1a00006     	mov	r0, r6
   154c8: ebfff5e2     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x2878
   154cc: e3500000     	cmp	r0, #0
   154d0: 1a000055     	bne	0x1562c <_ZN15CallerReference4sendEv+0x7d4> @ imm = #0x154
   154d4: e5942008     	ldr	r2, [r4, #0x8] ; [r4+0x8] 0x158a8 =0x2561c
   154d8: eafffee5     	b	0x15074 <_ZN15CallerReference4sendEv+0x21c> @ imm = #-0x46c
   154dc: e1a00006     	mov	r0, r6
   154e0: ebfff5dc     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x2890
   154e4: e3500000     	cmp	r0, #0
   154e8: 0afffee7     	beq	0x1508c <_ZN15CallerReference4sendEv+0x234> @ imm = #-0x464
   154ec: e59f3414     	ldr	r3, [pc, #0x414]        @ 0x15908 <_ZN15CallerReference4sendEv+0xab0> ; lit@0x15908 =0x2501c
   154f0: e1a00004     	mov	r0, r4
   154f4: e59fe410     	ldr	lr, [pc, #0x410]        @ 0x1590c <_ZN15CallerReference4sendEv+0xab4> ; lit@0x1590c =0x2501c
   154f8: e08f1003     	add	r1, pc, r3
   154fc: e5c4b000     	strb	r11, [r4]
   15500: e08f200e     	add	r2, pc, lr
   15504: e5c4b001     	strb	r11, [r4, #0x1]
   15508: e5c4b002     	strb	r11, [r4, #0x2]
   1550c: e5c4b003     	strb	r11, [r4, #0x3]
   15510: e584b004     	str	r11, [r4, #0x4]
   15514: e584b008     	str	r11, [r4, #0x8]
   15518: e584b00c     	str	r11, [r4, #0xc]
   1551c: e5c4b010     	strb	r11, [r4, #0x10]
   15520: ebfff437     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x2f24
   15524: e1a00006     	mov	r0, r6
   15528: ebfff30f     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x33c4
   1552c: e59f1390     	ldr	r1, [pc, #0x390]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   15530: e59fc3d8     	ldr	r12, [pc, #0x3d8]       @ 0x15910 <_ZN15CallerReference4sendEv+0xab8> ; lit@0x15910 =0x37bac
   15534: e1a00004     	mov	r0, r4
   15538: e08f200c     	add	r2, pc, r12
   1553c: e7951001     	ldr	r1, [r5, r1]
   15540: ebfff1c8     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x38e0
   15544: eafffed0     	b	0x1508c <_ZN15CallerReference4sendEv+0x234> @ imm = #-0x4c0
   15548: e1a00006     	mov	r0, r6
   1554c: ebfff5c1     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x28fc
   15550: e3500000     	cmp	r0, #0
   15554: 0afffee7     	beq	0x150f8 <_ZN15CallerReference4sendEv+0x2a0> @ imm = #-0x464
   15558: e59f33b4     	ldr	r3, [pc, #0x3b4]        @ 0x15914 <_ZN15CallerReference4sendEv+0xabc> ; lit@0x15914 =0x24fb0
   1555c: e1a00004     	mov	r0, r4
   15560: e59fe3b0     	ldr	lr, [pc, #0x3b0]        @ 0x15918 <_ZN15CallerReference4sendEv+0xac0> ; lit@0x15918 =0x24fb0
   15564: e08f1003     	add	r1, pc, r3
   15568: e5c4b000     	strb	r11, [r4]
   1556c: e08f200e     	add	r2, pc, lr
   15570: e5c4b001     	strb	r11, [r4, #0x1]
   15574: e5c4b002     	strb	r11, [r4, #0x2]
   15578: e5c4b003     	strb	r11, [r4, #0x3]
   1557c: e584b004     	str	r11, [r4, #0x4]
   15580: e584b008     	str	r11, [r4, #0x8]
   15584: e584b00c     	str	r11, [r4, #0xc]
   15588: e5c4b010     	strb	r11, [r4, #0x10]
   1558c: ebfff41c     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x2f90
   15590: e1a00006     	mov	r0, r6
   15594: ebfff2f4     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3430
   15598: e59f1324     	ldr	r1, [pc, #0x324]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   1559c: e59fc378     	ldr	r12, [pc, #0x378]       @ 0x1591c <_ZN15CallerReference4sendEv+0xac4> ; lit@0x1591c =0x37b40
   155a0: e1a00004     	mov	r0, r4
   155a4: e08f200c     	add	r2, pc, r12
   155a8: e7951001     	ldr	r1, [r5, r1]
   155ac: ebfff1ad     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x394c
   155b0: eafffed0     	b	0x150f8 <_ZN15CallerReference4sendEv+0x2a0> @ imm = #-0x4c0
   155b4: e7954004     	ldr	r4, [r5, r4]
   155b8: e59f1360     	ldr	r1, [pc, #0x360]        @ 0x15920 <_ZN15CallerReference4sendEv+0xac8> ; lit@0x15920 =0x24f54
   155bc: e59fe360     	ldr	lr, [pc, #0x360]        @ 0x15924 <_ZN15CallerReference4sendEv+0xacc> ; lit@0x15924 =0x24f54
   155c0: e08f1001     	add	r1, pc, r1
   155c4: e1a00004     	mov	r0, r4
   155c8: e08f200e     	add	r2, pc, lr
   155cc: e5c4b000     	strb	r11, [r4]
   155d0: e5c4b001     	strb	r11, [r4, #0x1]
   155d4: e5c4b002     	strb	r11, [r4, #0x2]
   155d8: e5c4b003     	strb	r11, [r4, #0x3]
   155dc: e584b004     	str	r11, [r4, #0x4]
   155e0: e584b008     	str	r11, [r4, #0x8]
   155e4: e584b00c     	str	r11, [r4, #0xc]
   155e8: e5c4b010     	strb	r11, [r4, #0x10]
   155ec: ebfff404     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x2ff0
   155f0: e1a00006     	mov	r0, r6
   155f4: ebfff2dc     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3490
   155f8: e59fc2c4     	ldr	r12, [pc, #0x2c4]       @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   155fc: e59f2324     	ldr	r2, [pc, #0x324]        @ 0x15928 <_ZN15CallerReference4sendEv+0xad0> ; lit@0x15928 =0x37ae0
   15600: e1a00004     	mov	r0, r4
   15604: e08f2002     	add	r2, pc, r2
   15608: e795100c     	ldr	r1, [r5, r12]
   1560c: ebfff195     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x39ac
   15610: eafffe91     	b	0x1505c <_ZN15CallerReference4sendEv+0x204> @ imm = #-0x5bc
   15614: e1a00006     	mov	r0, r6
   15618: ebfff58e     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x29c8
   1561c: e3500000     	cmp	r0, #0
   15620: 1a000033     	bne	0x156f4 <_ZN15CallerReference4sendEv+0x89c> @ imm = #0xcc
   15624: e5940008     	ldr	r0, [r4, #0x8] ; [r4+0x8] 0x158a8 =0x2561c
   15628: eafffeb8     	b	0x15110 <_ZN15CallerReference4sendEv+0x2b8> @ imm = #-0x520
   1562c: e59f32f8     	ldr	r3, [pc, #0x2f8]        @ 0x1592c <_ZN15CallerReference4sendEv+0xad4> ; lit@0x1592c =0x24edc
   15630: e1a00004     	mov	r0, r4
   15634: e59fe2f4     	ldr	lr, [pc, #0x2f4]        @ 0x15930 <_ZN15CallerReference4sendEv+0xad8> ; lit@0x15930 =0x24edc
   15638: e08f1003     	add	r1, pc, r3
   1563c: e5c4b000     	strb	r11, [r4]
   15640: e08f200e     	add	r2, pc, lr
   15644: e5c4b001     	strb	r11, [r4, #0x1]
   15648: e5c4b002     	strb	r11, [r4, #0x2]
   1564c: e5c4b003     	strb	r11, [r4, #0x3]
   15650: e584b004     	str	r11, [r4, #0x4]
   15654: e584b008     	str	r11, [r4, #0x8]
   15658: e584b00c     	str	r11, [r4, #0xc]
   1565c: e5c4b010     	strb	r11, [r4, #0x10]
   15660: ebfff3e7     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x3064
   15664: e1a00006     	mov	r0, r6
   15668: ebfff2bf     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3504
   1566c: e59f1250     	ldr	r1, [pc, #0x250]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   15670: e59fc2bc     	ldr	r12, [pc, #0x2bc]       @ 0x15934 <_ZN15CallerReference4sendEv+0xadc> ; lit@0x15934 =0x37a6c
   15674: e1a00004     	mov	r0, r4
   15678: e08f200c     	add	r2, pc, r12
   1567c: e7951001     	ldr	r1, [r5, r1]
   15680: ebfff178     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x3a20
   15684: eaffff92     	b	0x154d4 <_ZN15CallerReference4sendEv+0x67c> @ imm = #-0x1b8
   15688: e1a00006     	mov	r0, r6
   1568c: ebfff571     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x2a3c
   15690: e3500000     	cmp	r0, #0
   15694: 0afffea3     	beq	0x15128 <_ZN15CallerReference4sendEv+0x2d0> @ imm = #-0x574
   15698: e59fb298     	ldr	r11, [pc, #0x298]       @ 0x15938 <_ZN15CallerReference4sendEv+0xae0> ; lit@0x15938 =0x24e70
   1569c: e1a00004     	mov	r0, r4
   156a0: e59f3294     	ldr	r3, [pc, #0x294]        @ 0x1593c <_ZN15CallerReference4sendEv+0xae4> ; lit@0x1593c =0x24e70
   156a4: e08f100b     	add	r1, pc, r11
   156a8: e5c47000     	strb	r7, [r4]
   156ac: e08f2003     	add	r2, pc, r3
   156b0: e5c47001     	strb	r7, [r4, #0x1]
   156b4: e5c47002     	strb	r7, [r4, #0x2]
   156b8: e5c47003     	strb	r7, [r4, #0x3]
   156bc: e5847004     	str	r7, [r4, #0x4]
   156c0: e5847008     	str	r7, [r4, #0x8]
   156c4: e584700c     	str	r7, [r4, #0xc]
   156c8: e5c47010     	strb	r7, [r4, #0x10]
   156cc: ebfff3cc     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x30d0
   156d0: e1a00006     	mov	r0, r6
   156d4: e59f61e8     	ldr	r6, [pc, #0x1e8]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   156d8: ebfff2a3     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x3574
   156dc: e59f125c     	ldr	r1, [pc, #0x25c]        @ 0x15940 <_ZN15CallerReference4sendEv+0xae8> ; lit@0x15940 =0x37a00
   156e0: e1a00004     	mov	r0, r4
   156e4: e08f2001     	add	r2, pc, r1
   156e8: e7951006     	ldr	r1, [r5, r6]
   156ec: ebfff15d     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x3a8c
   156f0: eafffe8c     	b	0x15128 <_ZN15CallerReference4sendEv+0x2d0> @ imm = #-0x5d0
   156f4: e59fb248     	ldr	r11, [pc, #0x248]       @ 0x15944 <_ZN15CallerReference4sendEv+0xaec> ; lit@0x15944 =0x24e14
   156f8: e1a00004     	mov	r0, r4
   156fc: e59f3244     	ldr	r3, [pc, #0x244]        @ 0x15948 <_ZN15CallerReference4sendEv+0xaf0> ; lit@0x15948 =0x24e14
   15700: e08f100b     	add	r1, pc, r11
   15704: e5c47000     	strb	r7, [r4]
   15708: e08f2003     	add	r2, pc, r3
   1570c: e5c47001     	strb	r7, [r4, #0x1]
   15710: e5c47002     	strb	r7, [r4, #0x2]
   15714: e5c47003     	strb	r7, [r4, #0x3]
   15718: e5847004     	str	r7, [r4, #0x4]
   1571c: e5847008     	str	r7, [r4, #0x8]
   15720: e584700c     	str	r7, [r4, #0xc]
   15724: e5c47010     	strb	r7, [r4, #0x10]
   15728: ebfff3b5     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x312c
   1572c: e1a00006     	mov	r0, r6
   15730: ebfff28d     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x35cc
   15734: e59f1188     	ldr	r1, [pc, #0x188]        @ 0x158c4 <_ZN15CallerReference4sendEv+0xa6c> ; lit@0x158c4 =0x7c8
   15738: e59fc20c     	ldr	r12, [pc, #0x20c]       @ 0x1594c <_ZN15CallerReference4sendEv+0xaf4> ; lit@0x1594c =0x379a4
   1573c: e1a00004     	mov	r0, r4
   15740: e08f200c     	add	r2, pc, r12
   15744: e7951001     	ldr	r1, [r5, r1]
   15748: ebfff146     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x3ae8
   1574c: eaffffb4     	b	0x15624 <_ZN15CallerReference4sendEv+0x7cc> @ imm = #-0x130
   15750: e3760001     	cmn	r6, #1
   15754: 0afffea3     	beq	0x151e8 <_ZN15CallerReference4sendEv+0x390> @ imm = #-0x574
   15758: e1905f9f     	ldrex	r5, [r0]
   1575c: e2455001     	sub	r5, r5, #1
   15760: e1801f95     	strex	r1, r5, [r0]
   15764: e3310000     	teq	r1, #0
   15768: 1afffffa     	bne	0x15758 <_ZN15CallerReference4sendEv+0x900> @ imm = #-0x18
   1576c: e3550000     	cmp	r5, #0
   15770: 1afffe9c     	bne	0x151e8 <_ZN15CallerReference4sendEv+0x390> @ imm = #-0x590
   15774: e59d002c     	ldr	r0, [sp, #0x2c]
   15778: eafffe97     	b	0x151dc <_ZN15CallerReference4sendEv+0x384> @ imm = #-0x5a4
   1577c: e3740001     	cmn	r4, #1
   15780: 0afffe9f     	beq	0x15204 <_ZN15CallerReference4sendEv+0x3ac> @ imm = #-0x584
   15784: e1901f9f     	ldrex	r1, [r0]
   15788: e2411001     	sub	r1, r1, #1
   1578c: e1802f91     	strex	r2, r1, [r0]
   15790: e3320000     	teq	r2, #0
   15794: 1afffffa     	bne	0x15784 <_ZN15CallerReference4sendEv+0x92c> @ imm = #-0x18
   15798: e3510000     	cmp	r1, #0
   1579c: 1afffe98     	bne	0x15204 <_ZN15CallerReference4sendEv+0x3ac> @ imm = #-0x5a0
   157a0: e59d0028     	ldr	r0, [sp, #0x28]
   157a4: eafffe93     	b	0x151f8 <_ZN15CallerReference4sendEv+0x3a0> @ imm = #-0x5b4
   157a8: e37a0001     	cmn	r10, #1
   157ac: 0afffe7f     	beq	0x151b0 <_ZN15CallerReference4sendEv+0x358> @ imm = #-0x604
   157b0: e1902f9f     	ldrex	r2, [r0]
   157b4: e2422001     	sub	r2, r2, #1
   157b8: e1801f92     	strex	r1, r2, [r0]
   157bc: e3310000     	teq	r1, #0
   157c0: 1afffffa     	bne	0x157b0 <_ZN15CallerReference4sendEv+0x958> @ imm = #-0x18
   157c4: e3520000     	cmp	r2, #0
   157c8: 1afffe78     	bne	0x151b0 <_ZN15CallerReference4sendEv+0x358> @ imm = #-0x620
   157cc: e59d0020     	ldr	r0, [sp, #0x20]
   157d0: eafffe73     	b	0x151a4 <_ZN15CallerReference4sendEv+0x34c> @ imm = #-0x634
   157d4: e37b0001     	cmn	r11, #1
   157d8: 0afffe7b     	beq	0x151cc <_ZN15CallerReference4sendEv+0x374> @ imm = #-0x614
   157dc: e1903f9f     	ldrex	r3, [r0]
   157e0: e2433001     	sub	r3, r3, #1
   157e4: e1801f93     	strex	r1, r3, [r0]
   157e8: e3310000     	teq	r1, #0
   157ec: 1afffffa     	bne	0x157dc <_ZN15CallerReference4sendEv+0x984> @ imm = #-0x18
   157f0: e3530000     	cmp	r3, #0
   157f4: 1afffe74     	bne	0x151cc <_ZN15CallerReference4sendEv+0x374> @ imm = #-0x630
   157f8: e59d001c     	ldr	r0, [sp, #0x1c]
   157fc: eafffe6f     	b	0x151c0 <_ZN15CallerReference4sendEv+0x368> @ imm = #-0x644
   15800: ebfff34c     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x32d0
   15804: e2840004     	add	r0, r4, #4
   15808: ebfff521     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0x2b7c
   1580c: e28d0018     	add	r0, sp, #24
   15810: ebfff1da     	bl	0x11f80 <_ZN16QDBusPendingCallD1Ev@plt> @ imm = #-0x3898
   15814: e1a00009     	mov	r0, r9
   15818: ebfff1c6     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x38e8
   1581c: ebfff34b     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0x32d4
   15820: e1a0000a     	mov	r0, r10
   15824: ebfff3f4     	bl	0x127fc <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x3030
   15828: e1a00005     	mov	r0, r5
   1582c: ebfff518     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0x2ba0
   15830: e1a00004     	mov	r0, r4
   15834: ebfff120     	bl	0x11cbc <_ZN10QDBusErrorD1Ev@plt> @ imm = #-0x3b80
   15838: eafffff3     	b	0x1580c <_ZN15CallerReference4sendEv+0x9b4> @ imm = #-0x34
   1583c: e1a00006     	mov	r0, r6
   15840: ebfff240     	bl	0x12148 <__cxa_guard_abort@plt> @ imm = #-0x3700
   15844: eafffff0     	b	0x1580c <_ZN15CallerReference4sendEv+0x9b4> @ imm = #-0x40
   15848: e1a00006     	mov	r0, r6
   1584c: ebfff23d     	bl	0x12148 <__cxa_guard_abort@plt> @ imm = #-0x370c
   15850: ebfff33e     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0x3308
   15854: eaffffee     	b	0x15814 <_ZN15CallerReference4sendEv+0x9bc> @ imm = #-0x48
   15858: eafffff7     	b	0x1583c <_ZN15CallerReference4sendEv+0x9e4> @ imm = #-0x24
   1585c: eafffff1     	b	0x15828 <_ZN15CallerReference4sendEv+0x9d0> @ imm = #-0x3c
   15860: eafffff2     	b	0x15830 <_ZN15CallerReference4sendEv+0x9d8> @ imm = #-0x38
   15864: e1a00006     	mov	r0, r6
   15868: ebfff236     	bl	0x12148 <__cxa_guard_abort@plt> @ imm = #-0x3728
   1586c: eaffffe8     	b	0x15814 <_ZN15CallerReference4sendEv+0x9bc> @ imm = #-0x60
   15870: eafffffb     	b	0x15864 <_ZN15CallerReference4sendEv+0xa0c> @ imm = #-0x14
   15874: eafffffa     	b	0x15864 <_ZN15CallerReference4sendEv+0xa0c> @ imm = #-0x18
   15878: eafffff2     	b	0x15848 <_ZN15CallerReference4sendEv+0x9f0> @ imm = #-0x38
   1587c: eafffff8     	b	0x15864 <_ZN15CallerReference4sendEv+0xa0c> @ imm = #-0x20
   15880: eaffffed     	b	0x1583c <_ZN15CallerReference4sendEv+0x9e4> @ imm = #-0x4c
   15884: eaffffe0     	b	0x1580c <_ZN15CallerReference4sendEv+0x9b4> @ imm = #-0x80
   15888: eaffffee     	b	0x15848 <_ZN15CallerReference4sendEv+0x9f0> @ imm = #-0x48
   1588c: eafffff4     	b	0x15864 <_ZN15CallerReference4sendEv+0xa0c> @ imm = #-0x30
   15890: eafffff3     	b	0x15864 <_ZN15CallerReference4sendEv+0xa0c> @ imm = #-0x34
   15894: 00037880     	andeq	r7, r3, r0, lsl #17
   15898: 000006e0     	andeq	r0, r0, r0, ror #13
   1589c: 000008b0     	strheq	r0, [r0], -r0
   158a0: 000006f8     	strdeq	r0, r1, [r0], -r8
   158a4: 00025610     	andeq	r5, r2, r0, lsl r6
   158a8: 0002561c     	andeq	r5, r2, r12, lsl r6
   158ac: 00025630     	andeq	r5, r2, r0, lsr r6
   158b0: 0002562c     	andeq	r5, r2, r12, lsr #12
   158b4: 000254ec     	andeq	r5, r2, r12, ror #9
   158b8: 0002548c     	andeq	r5, r2, r12, lsl #9
   158bc: 000252a8     	andeq	r5, r2, r8, lsr #5
   158c0: 000252a8     	andeq	r5, r2, r8, lsr #5
   158c4: 000007c8     	andeq	r0, r0, r8, asr #15
   158c8: 00037e38     	andeq	r7, r3, r8, lsr lr
   158cc: 0002523c     	andeq	r5, r2, r12, lsr r2
   158d0: 0002523c     	andeq	r5, r2, r12, lsr r2
   158d4: 00037dcc     	andeq	r7, r3, r12, asr #27
   158d8: 000251e0     	andeq	r5, r2, r0, ror #3
   158dc: 000251e0     	andeq	r5, r2, r0, ror #3
   158e0: 00037d6c     	andeq	r7, r3, r12, ror #26
   158e4: 00025180     	andeq	r5, r2, r0, lsl #3
   158e8: 00025180     	andeq	r5, r2, r0, lsl #3
   158ec: 00037d0c     	andeq	r7, r3, r12, lsl #26
   158f0: 00025120     	andeq	r5, r2, r0, lsr #2
   158f4: 00025120     	andeq	r5, r2, r0, lsr #2
   158f8: 00037cb0     	strheq	r7, [r3], -r0
   158fc: 000250a8     	andeq	r5, r2, r8, lsr #1
   15900: 000250a8     	andeq	r5, r2, r8, lsr #1
   15904: 00037c38     	andeq	r7, r3, r8, lsr r12
   15908: 0002501c     	andeq	r5, r2, r12, lsl r0
   1590c: 0002501c     	andeq	r5, r2, r12, lsl r0
   15910: 00037bac     	andeq	r7, r3, r12, lsr #23
   15914: 00024fb0     	strheq	r4, [r2], -r0
   15918: 00024fb0     	strheq	r4, [r2], -r0
   1591c: 00037b40     	andeq	r7, r3, r0, asr #22
   15920: 00024f54     	andeq	r4, r2, r4, asr pc
   15924: 00024f54     	andeq	r4, r2, r4, asr pc
   15928: 00037ae0     	andeq	r7, r3, r0, ror #21
   1592c: 00024edc     	ldrdeq	r4, r5, [r2], -r12
   15930: 00024edc     	ldrdeq	r4, r5, [r2], -r12
   15934: 00037a6c     	andeq	r7, r3, r12, ror #20
   15938: 00024e70     	andeq	r4, r2, r0, ror lr
   1593c: 00024e70     	andeq	r4, r2, r0, ror lr
   15940: 00037a00     	andeq	r7, r3, r0, lsl #20
   15944: 00024e14     	andeq	r4, r2, r4, lsl lr
   15948: 00024e14     	andeq	r4, r2, r4, lsl lr
   1594c: 000379a4     	andeq	r7, r3, r4, lsr #19

00015950 <_ZN5QListI8QVariantED2Ev>:
   15950: e59f30d4     	ldr	r3, [pc, #0xd4]         @ 0x15a2c <_ZN5QListI8QVariantED2Ev+0xdc> ; lit@0x15a2c =0x36d98
   15954: e59f20d4     	ldr	r2, [pc, #0xd4]         @ 0x15a30 <_ZN5QListI8QVariantED2Ev+0xe0> ; lit@0x15a30 =0x6e0
   15958: e08f3003     	add	r3, pc, r3
   1595c: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   15960: e1a0a000     	mov	r10, r0
   15964: e5906000     	ldr	r6, [r0]
   15968: e24dd00c     	sub	sp, sp, #12
   1596c: e793b002     	ldr	r11, [r3, r2] ; [r3+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   15970: e5960000     	ldr	r0, [r6] ; [r6+0x0] 0x158c4 =0x7c8
   15974: e59b1000     	ldr	r1, [r11] ; [r11+0x0] 0x4cdd8 SYM __stack_chk_guard
   15978: e3500000     	cmp	r0, #0
   1597c: e58d1004     	str	r1, [sp, #0x4]
   15980: 1a00001d     	bne	0x159fc <_ZN5QListI8QVariantED2Ev+0xac> @ imm = #0x74
   15984: e5968008     	ldr	r8, [r6, #0x8] ; [r6+0x8] 0x158cc =0x2523c
   15988: e596700c     	ldr	r7, [r6, #0xc] ; [r6+0xc] 0x158d0 =0x2523c
   1598c: e288c004     	add	r12, r8, #4
   15990: e287e004     	add	lr, r7, #4
   15994: e086810c     	add	r8, r6, r12, lsl #2
   15998: e086710e     	add	r7, r6, lr, lsl #2
   1599c: e1580007     	cmp	r8, r7
   159a0: 12479004     	subne	r9, r7, #4
   159a4: 11a04007     	movne	r4, r7
   159a8: 0a00000a     	beq	0x159d8 <_ZN5QListI8QVariantED2Ev+0x88> @ imm = #0x28
   159ac: e0673004     	rsb	r3, r7, r4
   159b0: e7995003     	ldr	r5, [r9, r3]
   159b4: e3550000     	cmp	r5, #0
   159b8: 0a000003     	beq	0x159cc <_ZN5QListI8QVariantED2Ev+0x7c> @ imm = #0xc
   159bc: e1a00005     	mov	r0, r5
   159c0: ebfff1b0     	bl	0x12088 <_ZN8QVariantD1Ev@plt> @ imm = #-0x3940
   159c4: e1a00005     	mov	r0, r5
   159c8: ebfff27d     	bl	0x123c4 <_ZdlPv@plt>    @ imm = #-0x360c
   159cc: e2444004     	sub	r4, r4, #4
   159d0: e1580004     	cmp	r8, r4
   159d4: 1afffff4     	bne	0x159ac <_ZN5QListI8QVariantED2Ev+0x5c> @ imm = #-0x30
   159d8: e1a00006     	mov	r0, r6
   159dc: ebfff341     	bl	0x126e8 <_ZN9QListData7disposeEPNS_4DataE@plt> @ imm = #-0x32fc
   159e0: e59d4004     	ldr	r4, [sp, #0x4]
   159e4: e1a0000a     	mov	r0, r10
   159e8: e59b9000     	ldr	r9, [r11] ; [r11+0x0] 0x4cdd8 SYM __stack_chk_guard
   159ec: e1540009     	cmp	r4, r9
   159f0: 1a00000c     	bne	0x15a28 <_ZN5QListI8QVariantED2Ev+0xd8> @ imm = #0x30
   159f4: e28dd00c     	add	sp, sp, #12
   159f8: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   159fc: e3700001     	cmn	r0, #1
   15a00: 0afffff6     	beq	0x159e0 <_ZN5QListI8QVariantED2Ev+0x90> @ imm = #-0x28
   15a04: e1965f9f     	ldrex	r5, [r6]
   15a08: e2455001     	sub	r5, r5, #1
   15a0c: e1862f95     	strex	r2, r5, [r6]
   15a10: e3320000     	teq	r2, #0
   15a14: 1afffffa     	bne	0x15a04 <_ZN5QListI8QVariantED2Ev+0xb4> @ imm = #-0x18
   15a18: e3550000     	cmp	r5, #0
   15a1c: 1affffef     	bne	0x159e0 <_ZN5QListI8QVariantED2Ev+0x90> @ imm = #-0x44
   15a20: e59a6000     	ldr	r6, [r10]
   15a24: eaffffd6     	b	0x15984 <_ZN5QListI8QVariantED2Ev+0x34> @ imm = #-0xa8
   15a28: ebfff2c2     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x34f8
   15a2c: 00036d98     	muleq	r3, r8, sp
   15a30: 000006e0     	andeq	r0, r0, r0, ror #13
