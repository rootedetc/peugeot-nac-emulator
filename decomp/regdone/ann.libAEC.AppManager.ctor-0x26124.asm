
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

00026124 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager>:
   26124: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   26128: e1a08002     	mov	r8, r2
   2612c: e59f4330     	ldr	r4, [pc, #0x330]        @ 0x26464 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x340> ; lit@0x26464 =0x265b4
   26130: e24dde87     	sub	sp, sp, #2160
   26134: e59f332c     	ldr	r3, [pc, #0x32c]        @ 0x26468 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x344> ; lit@0x26468 =0x6e0
   26138: e24dd00c     	sub	sp, sp, #12
   2613c: e08f4004     	add	r4, pc, r4
   26140: e1a06001     	mov	r6, r1
   26144: e3a01000     	mov	r1, #0
   26148: e1a05000     	mov	r5, r0
   2614c: e7942003     	ldr	r2, [r4, r3] ; [r4+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   26150: e2807018     	add	r7, r0, #24
   26154: e59fa310     	ldr	r10, [pc, #0x310]       @ 0x2646c <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x348> ; lit@0x2646c =0x7b4
   26158: e5929000     	ldr	r9, [r2] ; [r2+0x0] 0x4cdd8 SYM __stack_chk_guard
   2615c: e58d201c     	str	r2, [sp, #0x1c]
   26160: e58d9874     	str	r9, [sp, #0x874]
   26164: ebffb183     	bl	0x12778 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x139f4
   26168: e59f1300     	ldr	r1, [pc, #0x300]        @ 0x26470 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x34c> ; lit@0x26470 =0x6e8
   2616c: e1a00007     	mov	r0, r7
   26170: e794b001     	ldr	r11, [r4, r1] ; [r4+0x6e8] 0x4cde0 SYM _ZTV19CApplicationManager
   26174: e5856008     	str	r6, [r5, #0x8]
   26178: e28bc008     	add	r12, r11, #8
   2617c: e585800c     	str	r8, [r5, #0xc]
   26180: e585c000     	str	r12, [r5]
   26184: e794600a     	ldr	r6, [r4, r10] ; [r4+0x7b4] 0x4ceac SYM _ZN9QListData11shared_nullE
   26188: e5856010     	str	r6, [r5, #0x10]
   2618c: ebffb176     	bl	0x1276c <_ZN16CDatabaseHandlerC1Ev@plt> @ imm = #-0x13a28
   26190: e59fe2dc     	ldr	lr, [pc, #0x2dc]        @ 0x26474 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x350> ; lit@0x26474 =0x6c4
   26194: e2858e1d     	add	r8, r5, #464
   26198: e3a02000     	mov	r2, #0
   2619c: e1a01005     	mov	r1, r5
   261a0: e1a00008     	mov	r0, r8
   261a4: e794300e     	ldr	r3, [r4, lr] ; [r4+0x6c4] 0x4cdbc SYM _ZN12QMapDataBase11shared_nullE
   261a8: e5c521cc     	strb	r2, [r5, #0x1cc]
   261ac: e58531c8     	str	r3, [r5, #0x1c8]
   261b0: ebffb06b     	bl	0x12364 <_ZN6QTimerC1EP7QObject@plt> @ imm = #-0x13e54
   261b4: e59f02bc     	ldr	r0, [pc, #0x2bc]        @ 0x26478 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x354> ; lit@0x26478 =0x7f0
   261b8: e59f92bc     	ldr	r9, [pc, #0x2bc]        @ 0x2647c <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x358> ; lit@0x2647c =0x15890
   261bc: e59fa2bc     	ldr	r10, [pc, #0x2bc]       @ 0x26480 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x35c> ; lit@0x26480 =0x15894
   261c0: e794b000     	ldr	r11, [r4, r0] ; [r4+0x7f0] 0x4cee8 SYM APP_MGR_DLT_CONTEXT
   261c4: e08f1009     	add	r1, pc, r9
   261c8: e08f200a     	add	r2, pc, r10
   261cc: e1a0000b     	mov	r0, r11
   261d0: ebffb10b     	bl	0x12604 <dlt_register_context@plt> @ imm = #-0x13bd4
   261d4: e59b1008     	ldr	r1, [r11, #0x8] ; [r11+0x8] 0x4cef0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvb15CallerReferenceENS_4ListIb
   261d8: e3510000     	cmp	r1, #0
   261dc: 0a000002     	beq	0x261ec <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0xc8> @ imm = #0x8
   261e0: e1d1c0d0     	ldrsb	r12, [r1]
   261e4: e35c0003     	cmp	r12, #3
   261e8: ca000081     	bgt	0x263f4 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x2d0> @ imm = #0x204
   261ec: e59fa290     	ldr	r10, [pc, #0x290]       @ 0x26484 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x360> ; lit@0x26484 =0x9f0
   261f0: e3a03000     	mov	r3, #0
   261f4: e59f228c     	ldr	r2, [pc, #0x28c]        @ 0x26488 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x364> ; lit@0x26488 =0x768
   261f8: e3a00010     	mov	r0, #16
   261fc: e5959008     	ldr	r9, [r5, #0x8]
   26200: e794b00a     	ldr	r11, [r4, r10] ; [r4+0x9f0] 0x4d0e8 SYM _ZN28CApplicationExecutionControl21databasePathAvailableE7QString
   26204: e58d3030     	str	r3, [sp, #0x30]
   26208: e58db02c     	str	r11, [sp, #0x2c]
   2620c: e7941002     	ldr	r1, [r4, r2] ; [r4+0x768] 0x4ce60 SYM _ZN16CDatabaseHandler23onDatabasePathAvailableE7QString
   26210: e58d3038     	str	r3, [sp, #0x38]
   26214: e58d1034     	str	r1, [sp, #0x34]
   26218: ebffae6e     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x14648
   2621c: e59f6268     	ldr	r6, [pc, #0x268]        @ 0x2648c <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x368> ; lit@0x2648c =0x758
   26220: e3a0c001     	mov	r12, #1
   26224: e59d3038     	ldr	r3, [sp, #0x38]
   26228: e1a01009     	mov	r1, r9
   2622c: e59d2034     	ldr	r2, [sp, #0x34]
   26230: e28da034     	add	r10, sp, #52
   26234: e580c000     	str	r12, [r0]
   26238: e3a0b000     	mov	r11, #0
   2623c: e794e006     	ldr	lr, [r4, r6] ; [r4+0x758] 0x4ce50 SYM _ZN9QtPrivate11QSlotObjectIM16CDatabaseHandlerFv7QStringENS_4ListIS2_vEEvE4implE
   26240: e28d6028     	add	r6, sp, #40
   26244: e59fc244     	ldr	r12, [pc, #0x244]       @ 0x26490 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x36c> ; lit@0x26490 =0x7a4
   26248: e5802008     	str	r2, [r0, #0x8]
   2624c: e28d202c     	add	r2, sp, #44
   26250: e58de018     	str	lr, [sp, #0x18]
   26254: e59d9018     	ldr	r9, [sp, #0x18]
   26258: e580300c     	str	r3, [r0, #0xc]
   2625c: e1a03007     	mov	r3, r7
   26260: e5809004     	str	r9, [r0, #0x4]
   26264: e28d9020     	add	r9, sp, #32
   26268: e58d0004     	str	r0, [sp, #0x4]
   2626c: e58da000     	str	r10, [sp]
   26270: e1a00009     	mov	r0, r9
   26274: e58db008     	str	r11, [sp, #0x8]
   26278: e58db00c     	str	r11, [sp, #0xc]
   2627c: e794a00c     	ldr	r10, [r4, r12] ; [r4+0x7a4] 0x4ce9c SYM _ZN28CApplicationExecutionControl16staticMetaObjectE
   26280: e58da010     	str	r10, [sp, #0x10]
   26284: ebffb096     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x13da8
   26288: e1a00009     	mov	r0, r9
   2628c: ebffb292     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x135b8
   26290: e59f11fc     	ldr	r1, [pc, #0x1fc]        @ 0x26494 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x370> ; lit@0x26494 =0x83c
   26294: e3a03000     	mov	r3, #0
   26298: e59f21f8     	ldr	r2, [pc, #0x1f8]        @ 0x26498 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x374> ; lit@0x26498 =0x6c8
   2629c: e3a00010     	mov	r0, #16
   262a0: e794b001     	ldr	r11, [r4, r1] ; [r4+0x83c] 0x4cf34 SYM _ZN16CDatabaseHandler13databaseReadyEb
   262a4: e58d3040     	str	r3, [sp, #0x40]
   262a8: e58db03c     	str	r11, [sp, #0x3c]
   262ac: e794e002     	ldr	lr, [r4, r2] ; [r4+0x6c8] 0x4cdc0 SYM _ZN19CApplicationManager15onDatabaseReadyEb
   262b0: e58d3048     	str	r3, [sp, #0x48]
   262b4: e58de044     	str	lr, [sp, #0x44]
   262b8: ebffae46     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x146e8
   262bc: e1a03000     	mov	r3, r0
   262c0: e59f11d4     	ldr	r1, [pc, #0x1d4]        @ 0x2649c <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x378> ; lit@0x2649c =0x87c
   262c4: e28d0e87     	add	r0, sp, #2160
   262c8: e59db044     	ldr	r11, [sp, #0x44]
   262cc: e2802008     	add	r2, r0, #8
   262d0: e3a0a001     	mov	r10, #1
   262d4: e59fe1c4     	ldr	lr, [pc, #0x1c4]        @ 0x264a0 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x37c> ; lit@0x264a0 =0x92c
   262d8: e3a0c000     	mov	r12, #0
   262dc: e5329830     	ldr	r9, [r2, #-0x830]! ; [r2+0x-830] 0x25c68 =0xe3320000
   262e0: e583a000     	str	r10, [r3]
   262e4: e7941001     	ldr	r1, [r4, r1] ; [r4+0x87c] 0x4cf74 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvbENS_4ListIbvEEvE4implEiPNS_1
   262e8: e242a004     	sub	r10, r2, #4
   262ec: e583900c     	str	r9, [r3, #0xc]
   262f0: e2469004     	sub	r9, r6, #4
   262f4: e583b008     	str	r11, [r3, #0x8]
   262f8: e242200c     	sub	r2, r2, #12
   262fc: e5831004     	str	r1, [r3, #0x4]
   26300: e1a00009     	mov	r0, r9
   26304: e58d3004     	str	r3, [sp, #0x4]
   26308: e1a01007     	mov	r1, r7
   2630c: e58da000     	str	r10, [sp]
   26310: e1a03005     	mov	r3, r5
   26314: e58dc008     	str	r12, [sp, #0x8]
   26318: e58dc00c     	str	r12, [sp, #0xc]
   2631c: e794b00e     	ldr	r11, [r4, lr] ; [r4+0x92c] 0x4d024 SYM _ZN16CDatabaseHandler16staticMetaObjectE
   26320: e58db010     	str	r11, [sp, #0x10]
   26324: ebffb06e     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x13e48
   26328: e1a00009     	mov	r0, r9
   2632c: ebffb26a     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x13658
   26330: e59fc16c     	ldr	r12, [pc, #0x16c]       @ 0x264a4 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x380> ; lit@0x264a4 =0x9a8
   26334: e3a03000     	mov	r3, #0
   26338: e59f2168     	ldr	r2, [pc, #0x168]        @ 0x264a8 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x384> ; lit@0x264a8 =0x888
   2633c: e3a00010     	mov	r0, #16
   26340: e794a00c     	ldr	r10, [r4, r12] ; [r4+0x9a8] 0x4d0a0 SYM _ZN6QTimer7timeoutENS_14QPrivateSignalE
   26344: e58d3050     	str	r3, [sp, #0x50]
   26348: e58da04c     	str	r10, [sp, #0x4c]
   2634c: e7941002     	ldr	r1, [r4, r2] ; [r4+0x888] 0x4cf80 SYM _ZN19CApplicationManager29onTimeoutNotificationHandlingEv
   26350: e58d3058     	str	r3, [sp, #0x58]
   26354: e58d1054     	str	r1, [sp, #0x54]
   26358: ebffae1e     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x14788
   2635c: e59f9148     	ldr	r9, [pc, #0x148]        @ 0x264ac <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x388> ; lit@0x264ac =0x8f8
   26360: e28dee87     	add	lr, sp, #2160
   26364: e28e2008     	add	r2, lr, #8
   26368: e1a0c000     	mov	r12, r0
   2636c: e59d3054     	ldr	r3, [sp, #0x54]
   26370: e3a0b001     	mov	r11, #1
   26374: e5321820     	ldr	r1, [r2, #-0x820]! ; [r2+0x-820] 0x25c88 =0xe190cf9f
   26378: e3a0e000     	mov	lr, #0
   2637c: e58cb000     	str	r11, [r12]
   26380: e1a00006     	mov	r0, r6
   26384: e794b009     	ldr	r11, [r4, r9] ; [r4+0x8f8] 0x4cff0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvvEvvE4implEiPNS_15QSlotObject
   26388: e242a004     	sub	r10, r2, #4
   2638c: e59f911c     	ldr	r9, [pc, #0x11c]        @ 0x264b0 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x38c> ; lit@0x264b0 =0x970
   26390: e242200c     	sub	r2, r2, #12
   26394: e58c100c     	str	r1, [r12, #0xc]
   26398: e1a01008     	mov	r1, r8
   2639c: e58c3008     	str	r3, [r12, #0x8]
   263a0: e1a03005     	mov	r3, r5
   263a4: e58cb004     	str	r11, [r12, #0x4]
   263a8: e88d5400     	stm	sp, {r10, r12, lr}
   263ac: e58de00c     	str	lr, [sp, #0xc]
   263b0: e7944009     	ldr	r4, [r4, r9] ; [r4+0x970] 0x4d068 SYM _ZN6QTimer16staticMetaObjectE
   263b4: e58d4010     	str	r4, [sp, #0x10]
   263b8: ebffb049     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x13edc
   263bc: e1a00006     	mov	r0, r6
   263c0: ebffb245     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x136ec
   263c4: e59d801c     	ldr	r8, [sp, #0x1c]
   263c8: e1a00005     	mov	r0, r5
   263cc: e59d7874     	ldr	r7, [sp, #0x874]
   263d0: e5d5c1e4     	ldrb	r12, [r5, #0x1e4]
   263d4: e5986000     	ldr	r6, [r8]
   263d8: e38ca001     	orr	r10, r12, #1
   263dc: e5c5a1e4     	strb	r10, [r5, #0x1e4]
   263e0: e1570006     	cmp	r7, r6
   263e4: 1a000010     	bne	0x2642c <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x308> @ imm = #0x40
   263e8: e28dde87     	add	sp, sp, #2160
   263ec: e28dd00c     	add	sp, sp, #12
   263f0: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   263f4: e28d605c     	add	r6, sp, #92
   263f8: e1a0000b     	mov	r0, r11
   263fc: e3a02004     	mov	r2, #4
   26400: e1a01006     	mov	r1, r6
   26404: ebffadf0     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x14840
   26408: e3500000     	cmp	r0, #0
   2640c: daffff76     	ble	0x261ec <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0xc8> @ imm = #-0x228
   26410: e59fe09c     	ldr	lr, [pc, #0x9c]         @ 0x264b4 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x390> ; lit@0x264b4 =0x15658
   26414: e1a00006     	mov	r0, r6
   26418: e08f100e     	add	r1, pc, lr
   2641c: ebffb1a4     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x13970
   26420: e1a00006     	mov	r0, r6
   26424: ebffafda     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x14098
   26428: eaffff6f     	b	0x261ec <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0xc8> @ imm = #-0x244
   2642c: ebffb041     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x13efc
   26430: e1a00008     	mov	r0, r8
   26434: ebffae98     	bl	0x11e9c <_ZN6QTimerD1Ev@plt> @ imm = #-0x145a0
   26438: e2850f72     	add	r0, r5, #456
   2643c: ebffaffb     	bl	0x12430 <_ZN4QMapIyN19CApplicationManager16SApplicationDataEED1Ev@plt> @ imm = #-0x14014
   26440: e1a00007     	mov	r0, r7
   26444: ebffaf7e     	bl	0x12244 <_ZN16CDatabaseHandlerD1Ev@plt> @ imm = #-0x14208
   26448: e2850010     	add	r0, r5, #16
   2644c: ebffaef5     	bl	0x12028 <_ZN5QListIyED1Ev@plt> @ imm = #-0x1442c
   26450: e1a00005     	mov	r0, r5
   26454: ebffb1d2     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0x138b8
   26458: ebffb03c     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0x13f10
   2645c: eafffff5     	b	0x26438 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x314> @ imm = #-0x2c
   26460: eafffff8     	b	0x26448 <_ZN19CApplicationManagerC2ER28CApplicationExecutionControlR14CPolicyManager+0x324> @ imm = #-0x20
   26464: 000265b4     	strheq	r6, [r2], -r4
   26468: 000006e0     	andeq	r0, r0, r0, ror #13
   2646c: 000007b4     	strheq	r0, [r0], -r4
   26470: 000006e8     	andeq	r0, r0, r8, ror #13
   26474: 000006c4     	andeq	r0, r0, r4, asr #13
   26478: 000007f0     	strdeq	r0, r1, [r0], -r0
   2647c: 00015890     	muleq	r1, r0, r8
   26480: 00015894     	muleq	r1, r4, r8
   26484: 000009f0     	strdeq	r0, r1, [r0], -r0
   26488: 00000768     	andeq	r0, r0, r8, ror #14
   2648c: 00000758     	andeq	r0, r0, r8, asr r7
   26490: 000007a4     	andeq	r0, r0, r4, lsr #15
   26494: 0000083c     	andeq	r0, r0, r12, lsr r8
   26498: 000006c8     	andeq	r0, r0, r8, asr #13
   2649c: 0000087c     	andeq	r0, r0, r12, ror r8
   264a0: 0000092c     	andeq	r0, r0, r12, lsr #18
   264a4: 000009a8     	andeq	r0, r0, r8, lsr #19
   264a8: 00000888     	andeq	r0, r0, r8, lsl #17
   264ac: 000008f8     	strdeq	r0, r1, [r0], -r8
   264b0: 00000970     	andeq	r0, r0, r0, ror r9
   264b4: 00015658     	andeq	r5, r1, r8, asr r6
