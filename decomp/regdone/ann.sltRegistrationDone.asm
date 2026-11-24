
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/UIFramework/HMIApplicationBaseClass/libHMIApplicationBaseClassLib.so.1.0.0:	file format elf32-littlearm

Disassembly of section .text:

377f13e4 <_ZN22HMIApplicationMainBase19sltRegistrationDoneEy>:
377f13e4: e59f1070     	ldr	r1, [pc, #0x70]         @ 0x377f145c <_ZN22HMIApplicationMainBase19sltRegistrationDoneEy+0x78> ; lit@0x377f145c =0x21ad4
377f13e8: e59fc070     	ldr	r12, [pc, #0x70]        @ 0x377f1460 <_ZN22HMIApplicationMainBase19sltRegistrationDoneEy+0x7c> ; lit@0x377f1460 =0x690
377f13ec: e08f1001     	add	r1, pc, r1
377f13f0: e92d40f0     	push	{r4, r5, r6, r7, lr}
377f13f4: e24dd00c     	sub	sp, sp, #12
377f13f8: e791700c     	ldr	r7, [r1, r12] ; [r1+0x690] 0x37813558 SYM __stack_chk_guard
377f13fc: e1a06000     	mov	r6, r0
377f1400: e1a04002     	mov	r4, r2
377f1404: e1a05003     	mov	r5, r3
377f1408: e2800008     	add	r0, r0, #8
377f140c: e597e000     	ldr	lr, [r7] ; [r7+0x0] 0x37813558 SYM __stack_chk_guard
377f1410: e58de004     	str	lr, [sp, #0x4]
377f1414: ebfff89e     	bl	0x377ef694 <_ZN10AppIdOwner8setAppIdEy@plt> @ imm = #-0x1d88
377f1418: e596001c     	ldr	r0, [r6, #0x1c]
377f141c: e1a02004     	mov	r2, r4
377f1420: e1a03005     	mov	r3, r5
377f1424: ebfffa47     	bl	0x377efd48 <_ZN18HMIMasterClientLib25sltApplicationIdAvailableEy@plt> @ imm = #-0x16e4
377f1428: e5961000     	ldr	r1, [r6]
377f142c: e1a02004     	mov	r2, r4
377f1430: e1a03005     	mov	r3, r5
377f1434: e1a00006     	mov	r0, r6
377f1438: e591603c     	ldr	r6, [r1, #0x3c] ; [r1+0x3c] 0x37812f04 SYM _ZN11QDataStreamlsEx
377f143c: e12fff36     	blx	r6
377f1440: e59d2004     	ldr	r2, [sp, #0x4]
377f1444: e5973000     	ldr	r3, [r7] ; [r7+0x0] 0x37813558 SYM __stack_chk_guard
377f1448: e1520003     	cmp	r2, r3
377f144c: 1a000001     	bne	0x377f1458 <_ZN22HMIApplicationMainBase19sltRegistrationDoneEy+0x74> @ imm = #0x4
377f1450: e28dd00c     	add	sp, sp, #12
377f1454: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
377f1458: ebfff7fd     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x200c
377f145c: 00021ad4     	ldrdeq	r1, r2, [r2], -r4
377f1460: 00000690     	muleq	r0, r0, r6

377f1464 <_ZN22HMIApplicationMainBase17sltContextChangedEN26NApplicationControlService19SApplicationContextE>:
377f1464: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x377f14ac <_ZN22HMIApplicationMainBase17sltContextChangedEN26NApplicationControlService19SApplicationContextE+0x48> ; lit@0x377f14ac =0x21a54
377f1468: e59fc040     	ldr	r12, [pc, #0x40]        @ 0x377f14b0 <_ZN22HMIApplicationMainBase17sltContextChangedEN26NApplicationControlService19SApplicationContextE+0x4c> ; lit@0x377f14b0 =0x690
377f146c: e08f3003     	add	r3, pc, r3
377f1470: e5902000     	ldr	r2, [r0]
377f1474: e92d4010     	push	{r4, lr}
377f1478: e24dd008     	sub	sp, sp, #8
377f147c: e793400c     	ldr	r4, [r3, r12] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f1480: e5923040     	ldr	r3, [r2, #0x40]
377f1484: e594e000     	ldr	lr, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1488: e58de004     	str	lr, [sp, #0x4]
377f148c: e12fff33     	blx	r3
377f1490: e59d0004     	ldr	r0, [sp, #0x4]
377f1494: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1498: e1500001     	cmp	r0, r1
377f149c: 1a000001     	bne	0x377f14a8 <_ZN22HMIApplicationMainBase17sltContextChangedEN26NApplicationControlService19SApplicationContextE+0x44> @ imm = #0x4
377f14a0: e28dd008     	add	sp, sp, #8
377f14a4: e8bd8010     	pop	{r4, pc}
377f14a8: ebfff7e9     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x205c
377f14ac: 00021a54     	andeq	r1, r2, r4, asr r10
377f14b0: 00000690     	muleq	r0, r0, r6

377f14b4 <_ZN22HMIApplicationMainBase21sltUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE>:
377f14b4: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x377f14fc <_ZN22HMIApplicationMainBase21sltUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE+0x48> ; lit@0x377f14fc =0x21a04
377f14b8: e59fc040     	ldr	r12, [pc, #0x40]        @ 0x377f1500 <_ZN22HMIApplicationMainBase21sltUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE+0x4c> ; lit@0x377f1500 =0x690
377f14bc: e08f3003     	add	r3, pc, r3
377f14c0: e5902000     	ldr	r2, [r0]
377f14c4: e92d4010     	push	{r4, lr}
377f14c8: e24dd008     	sub	sp, sp, #8
377f14cc: e793400c     	ldr	r4, [r3, r12] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f14d0: e5923044     	ldr	r3, [r2, #0x44]
377f14d4: e594e000     	ldr	lr, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f14d8: e58de004     	str	lr, [sp, #0x4]
377f14dc: e12fff33     	blx	r3
377f14e0: e59d0004     	ldr	r0, [sp, #0x4]
377f14e4: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f14e8: e1500001     	cmp	r0, r1
377f14ec: 1a000001     	bne	0x377f14f8 <_ZN22HMIApplicationMainBase21sltUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE+0x44> @ imm = #0x4
377f14f0: e28dd008     	add	sp, sp, #8
377f14f4: e8bd8010     	pop	{r4, pc}
377f14f8: ebfff7d5     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x20ac
377f14fc: 00021a04     	andeq	r1, r2, r4, lsl #20
377f1500: 00000690     	muleq	r0, r0, r6

377f1504 <_ZN22HMIApplicationMainBase11sltUserStopEN20NUserSwitchDetection10SHumanUserE>:
377f1504: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x377f154c <_ZN22HMIApplicationMainBase11sltUserStopEN20NUserSwitchDetection10SHumanUserE+0x48> ; lit@0x377f154c =0x219b4
377f1508: e59fc040     	ldr	r12, [pc, #0x40]        @ 0x377f1550 <_ZN22HMIApplicationMainBase11sltUserStopEN20NUserSwitchDetection10SHumanUserE+0x4c> ; lit@0x377f1550 =0x690
377f150c: e08f3003     	add	r3, pc, r3
377f1510: e5902000     	ldr	r2, [r0]
377f1514: e92d4010     	push	{r4, lr}
377f1518: e24dd008     	sub	sp, sp, #8
377f151c: e793400c     	ldr	r4, [r3, r12] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f1520: e5923048     	ldr	r3, [r2, #0x48]
377f1524: e594e000     	ldr	lr, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1528: e58de004     	str	lr, [sp, #0x4]
377f152c: e12fff33     	blx	r3
377f1530: e59d0004     	ldr	r0, [sp, #0x4]
377f1534: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1538: e1500001     	cmp	r0, r1
377f153c: 1a000001     	bne	0x377f1548 <_ZN22HMIApplicationMainBase11sltUserStopEN20NUserSwitchDetection10SHumanUserE+0x44> @ imm = #0x4
377f1540: e28dd008     	add	sp, sp, #8
377f1544: e8bd8010     	pop	{r4, pc}
377f1548: ebfff7c1     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x20fc
377f154c: 000219b4     	strheq	r1, [r2], -r4
377f1550: 00000690     	muleq	r0, r0, r6

377f1554 <_ZN22HMIApplicationMainBase22sltUserSynchronizationEN20NUserSwitchDetection10SHumanUserE>:
377f1554: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x377f159c <_ZN22HMIApplicationMainBase22sltUserSynchronizationEN20NUserSwitchDetection10SHumanUserE+0x48> ; lit@0x377f159c =0x21964
377f1558: e59fc040     	ldr	r12, [pc, #0x40]        @ 0x377f15a0 <_ZN22HMIApplicationMainBase22sltUserSynchronizationEN20NUserSwitchDetection10SHumanUserE+0x4c> ; lit@0x377f15a0 =0x690
377f155c: e08f3003     	add	r3, pc, r3
377f1560: e5902000     	ldr	r2, [r0]
377f1564: e92d4010     	push	{r4, lr}
377f1568: e24dd008     	sub	sp, sp, #8
377f156c: e793400c     	ldr	r4, [r3, r12] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f1570: e592304c     	ldr	r3, [r2, #0x4c]
377f1574: e594e000     	ldr	lr, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1578: e58de004     	str	lr, [sp, #0x4]
377f157c: e12fff33     	blx	r3
377f1580: e59d0004     	ldr	r0, [sp, #0x4]
377f1584: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1588: e1500001     	cmp	r0, r1
377f158c: 1a000001     	bne	0x377f1598 <_ZN22HMIApplicationMainBase22sltUserSynchronizationEN20NUserSwitchDetection10SHumanUserE+0x44> @ imm = #0x4
377f1590: e28dd008     	add	sp, sp, #8
377f1594: e8bd8010     	pop	{r4, pc}
377f1598: ebfff7ad     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x214c
377f159c: 00021964     	andeq	r1, r2, r4, ror #18
377f15a0: 00000690     	muleq	r0, r0, r6

377f15a4 <_ZN22HMIApplicationMainBase21sltUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE>:
377f15a4: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x377f15ec <_ZN22HMIApplicationMainBase21sltUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x48> ; lit@0x377f15ec =0x21914
377f15a8: e59fc040     	ldr	r12, [pc, #0x40]        @ 0x377f15f0 <_ZN22HMIApplicationMainBase21sltUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x4c> ; lit@0x377f15f0 =0x690
377f15ac: e08f3003     	add	r3, pc, r3
377f15b0: e5902000     	ldr	r2, [r0]
377f15b4: e92d4010     	push	{r4, lr}
377f15b8: e24dd008     	sub	sp, sp, #8
377f15bc: e793400c     	ldr	r4, [r3, r12] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f15c0: e5923050     	ldr	r3, [r2, #0x50]
377f15c4: e594e000     	ldr	lr, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f15c8: e58de004     	str	lr, [sp, #0x4]
377f15cc: e12fff33     	blx	r3
377f15d0: e59d0004     	ldr	r0, [sp, #0x4]
377f15d4: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f15d8: e1500001     	cmp	r0, r1
377f15dc: 1a000001     	bne	0x377f15e8 <_ZN22HMIApplicationMainBase21sltUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x44> @ imm = #0x4
377f15e0: e28dd008     	add	sp, sp, #8
377f15e4: e8bd8010     	pop	{r4, pc}
377f15e8: ebfff799     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x219c
377f15ec: 00021914     	andeq	r1, r2, r4, lsl r9
377f15f0: 00000690     	muleq	r0, r0, r6

377f15f4 <_ZN22HMIApplicationMainBase15sltControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE>:
377f15f4: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x377f163c <_ZN22HMIApplicationMainBase15sltControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x48> ; lit@0x377f163c =0x218c4
377f15f8: e59fc040     	ldr	r12, [pc, #0x40]        @ 0x377f1640 <_ZN22HMIApplicationMainBase15sltControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x4c> ; lit@0x377f1640 =0x690
377f15fc: e08f3003     	add	r3, pc, r3
377f1600: e5902000     	ldr	r2, [r0]
377f1604: e92d4010     	push	{r4, lr}
377f1608: e24dd008     	sub	sp, sp, #8
377f160c: e793400c     	ldr	r4, [r3, r12] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f1610: e5923054     	ldr	r3, [r2, #0x54]
377f1614: e594e000     	ldr	lr, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1618: e58de004     	str	lr, [sp, #0x4]
377f161c: e12fff33     	blx	r3
377f1620: e59d0004     	ldr	r0, [sp, #0x4]
377f1624: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1628: e1500001     	cmp	r0, r1
377f162c: 1a000001     	bne	0x377f1638 <_ZN22HMIApplicationMainBase15sltControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x44> @ imm = #0x4
377f1630: e28dd008     	add	sp, sp, #8
377f1634: e8bd8010     	pop	{r4, pc}
377f1638: ebfff785     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x21ec
377f163c: 000218c4     	andeq	r1, r2, r4, asr #17
377f1640: 00000690     	muleq	r0, r0, r6

377f1644 <_ZN22HMIApplicationMainBase13getUniverseIDEv>:
377f1644: e59f303c     	ldr	r3, [pc, #0x3c]         @ 0x377f1688 <_ZN22HMIApplicationMainBase13getUniverseIDEv+0x44> ; lit@0x377f1688 =0x21874
377f1648: e59f203c     	ldr	r2, [pc, #0x3c]         @ 0x377f168c <_ZN22HMIApplicationMainBase13getUniverseIDEv+0x48> ; lit@0x377f168c =0x690
377f164c: e08f3003     	add	r3, pc, r3
377f1650: e52de004     	str	lr, [sp, #-0x4]!
377f1654: e24dd00c     	sub	sp, sp, #12
377f1658: e7931002     	ldr	r1, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f165c: e591c000     	ldr	r12, [r1] ; [r1+0x0] 0x37813558 SYM __stack_chk_guard
377f1660: e58dc004     	str	r12, [sp, #0x4]
377f1664: e59de004     	ldr	lr, [sp, #0x4]
377f1668: e5913000     	ldr	r3, [r1] ; [r1+0x0] 0x37813558 SYM __stack_chk_guard
377f166c: e15e0003     	cmp	lr, r3
377f1670: 1a000003     	bne	0x377f1684 <_ZN22HMIApplicationMainBase13getUniverseIDEv+0x40> @ imm = #0xc
377f1674: e2800038     	add	r0, r0, #56
377f1678: e28dd00c     	add	sp, sp, #12
377f167c: e49de004     	ldr	lr, [sp], #4
377f1680: eafff87b     	b	0x377ef874 <_ZN19ConfigurationClient13getUniverseIDEv@plt> @ imm = #-0x1e14
377f1684: ebfff772     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x2238
377f1688: 00021874     	andeq	r1, r2, r4, ror r8
377f168c: 00000690     	muleq	r0, r0, r6

377f1690 <_ZN22HMIApplicationMainBase15getResourcePathEv>:
377f1690: e59f3044     	ldr	r3, [pc, #0x44]         @ 0x377f16dc <_ZN22HMIApplicationMainBase15getResourcePathEv+0x4c> ; lit@0x377f16dc =0x21824
377f1694: e2811038     	add	r1, r1, #56
377f1698: e59f2040     	ldr	r2, [pc, #0x40]         @ 0x377f16e0 <_ZN22HMIApplicationMainBase15getResourcePathEv+0x50> ; lit@0x377f16e0 =0x690
377f169c: e08f3003     	add	r3, pc, r3
377f16a0: e92d4030     	push	{r4, r5, lr}
377f16a4: e24dd00c     	sub	sp, sp, #12
377f16a8: e7934002     	ldr	r4, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f16ac: e1a05000     	mov	r5, r0
377f16b0: e594c000     	ldr	r12, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f16b4: e58dc004     	str	r12, [sp, #0x4]
377f16b8: ebfff8b8     	bl	0x377ef9a0 <_ZN19ConfigurationClient15getResourcePathEv@plt> @ imm = #-0x1d20
377f16bc: e59d1004     	ldr	r1, [sp, #0x4]
377f16c0: e1a00005     	mov	r0, r5
377f16c4: e5943000     	ldr	r3, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f16c8: e1510003     	cmp	r1, r3
377f16cc: 1a000001     	bne	0x377f16d8 <_ZN22HMIApplicationMainBase15getResourcePathEv+0x48> @ imm = #0x4
377f16d0: e28dd00c     	add	sp, sp, #12
377f16d4: e8bd8030     	pop	{r4, r5, pc}
377f16d8: ebfff75d     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x228c
377f16dc: 00021824     	andeq	r1, r2, r4, lsr #16
377f16e0: 00000690     	muleq	r0, r0, r6

377f16e4 <_ZN22HMIApplicationMainBaseC2EP11HmiAfwkBase7QString>:
377f16e4: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
377f16e8: e1a0a002     	mov	r10, r2
377f16ec: e59f44fc     	ldr	r4, [pc, #0x4fc]        @ 0x377f1bf0 <_ZN22HMIApplicationMainBaseC2EP11HmiAfwkBase7QString+0x50c> ; lit@0x377f1bf0 =0x217c4
377f16f0: e24dd034     	sub	sp, sp, #52
377f16f4: e59f34f8     	ldr	r3, [pc, #0x4f8]        @ 0x377f1bf4 <_ZN22HMIApplicationMainBaseC2EP11HmiAfwkBase7QString+0x510> ; lit@0x377f1bf4 =0x690
377f16f8: e2809008     	add	r9, r0, #8
377f16fc: e08f4004     	add	r4, pc, r4
377f1700: e1a08001     	mov	r8, r1
377f1704: e3a01000     	mov	r1, #0
377f1708: e1a05000     	mov	r5, r0
377f170c: e7947003     	ldr	r7, [r4, r3] ; [r4+0x690] 0x37813558 SYM __stack_chk_guard
377f1710: e5972000     	ldr	r2, [r7] ; [r7+0x0] 0x37813558 SYM __stack_chk_guard
377f1714: e58d202c     	str	r2, [sp, #0x2c]
377f1718: ebfff81c     	bl	0x377ef790 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x1f90
377f171c: e1a00009     	mov	r0, r9
377f1720: ebfff775     	bl	0x377ef4fc <_ZN10AppIdOwnerC2Ev@plt> @ imm = #-0x222c
377f1724: e59f14cc     	ldr	r1, [pc, #0x4cc]        @ 0x377f1bf8 <_ZN22HMIApplicationMainBaseC2EP11HmiAfwkBase7QString+0x514> ; lit@0x377f1bf8 =0x4e4
377f1728: e3a0000c     	mov	r0, #12
377f172c: e7946001     	ldr	r6, [r4, r1] ; [r4+0x4e4] 0x378133ac SYM _ZTV22HMIApplicationMainBase
377f1730: e286b008     	add	r11, r6, #8
377f1734: e286c068     	add	r12, r6, #104
377f1738: e585b000     	str	r11, [r5]
377f173c: e585c008     	str	r12, [r5, #0x8]
377f1740: ebfff7f7     	bl	0x377ef724 <_Znwj@plt>  @ imm = #-0x2024
377f1744: e1a0100a     	mov	r1, r10
377f1748: e1a06000     	mov	r6, r0
377f174c: ebfff8e1     	bl	0x377efad8 <_ZN18HMIMasterClientLibC1ERK7QString@plt> @ imm = #-0x1c7c
377f1750: e285a020     	add	r10, r5, #32
377f1754: e585601c     	str	r6, [r5, #0x1c]
377f1758: e1a01006     	mov	r1, r6
377f175c: e1a0000a     	mov	r0, r10
377f1760: ebfff831     	bl	0x377ef82c <_ZN15CLanguageClientC1ER18HMIMasterClientLib@plt> @ imm = #-0x1f3c
377f1764: e2856038     	add	r6, r5, #56
377f1768: e1a00006     	mov	r0, r6
377f176c: ebfff8d3     	bl	0x377efac0 <_ZN19ConfigurationClientC1Ev@plt> @ imm = #-0x1cb4
377f1770: e285b088     	add	r11, r5, #136
377f1774: e3a01001     	mov	r1, #1
377f1778: e1a0000b     	mov	r0, r11
377f177c: ebfff782     	bl	0x377ef58c <_ZN8QVariantC1Eb@plt> @ imm = #-0x21f8
377f1780: e1a00005     	mov	r0, r5
377f1784: e1a01008     	mov	r1, r8
377f1788: ebfff815     	bl	0x377ef7e4 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase@plt> @ imm = #-0x1fac
377f178c: e59fe468     	ldr	lr, [pc, #0x468]        @ 0x377f1bfc <_ZN22HMIApplicationMainBaseC2EP11HmiAfwkBase7QString+0x518> ; lit@0x377f1bfc =0x4a0
377f1790: e3a03000     	mov	r3, #0
377f1794: e59f8464     	ldr	r8, [pc, #0x464]        @ 0x377f1c00 <_ZN22HMIApplicationMainBaseC2EP11HmiAfwkBase7QString+0x51c> ; lit@0x377f1c00 =0x57c
377f1798: e3a00010     	mov	r0, #16
377f179c: e794200e     	ldr	r2, [r4, lr] ; [r4+0x4a0] 0x37813368 SYM _ZN19ConfigurationClient18sgnAmbianceChangedEv
377f17a0: e58d3020     	str	r3, [sp, #0x20]
377f17a4: e58d201c     	str	r2, [sp, #0x1c]
377f17a8: e7941008     	ldr	r1, [r4, r8] ; [r4+0x57c] 0x37813444 SYM _ZN22HMIApplicationMainBase22sgnResourcePathChangedEv
377f17ac: e58d3028     	str	r3, [sp, #0x28]
377f17b0: e58d1024     	str	r1, [sp, #0x24]
377f17b4: ebfff7da     	bl	0x377ef724 <_Znwj@plt>  @ imm = #-0x2098
377f17b8: e59f1444     	ldr	r1, [pc, #0x444]        @ 0x377f1c04 <_ZN22HMIApplicationMainBaseC2EP11HmiAfwkBase7QString+0x520> ; lit@0x377f1c04 =0x5cc
377f17bc: e1a03000     	mov	r3, r0
377f17c0: e59d2028     	ldr	r2, [sp, #0x28]
377f17c4: e3a0e001     	mov	lr, #1
377f17c8: e59d0024     	ldr	r0, [sp, #0x24]
377f17cc: e3a0c000     	mov	r12, #0
377f17d0: e583e000     	str	lr, [r3]
377f17d4: e28d8018     	add	r8, sp, #24
377f17d8: e7941001     	ldr	r1, [r4, r1] ; [r4+0x5cc] 0x37813494 SYM _ZN9QtPrivate11QSlotObjectIM22HMIApplicationMainBaseFvvENS_4ListIIEEEvE4implEiPN
377f17dc: e59fe424     	ldr	lr, [pc, #0x424]        @ 0x377f1c08 <_ZN22HMIApplicationMainBaseC2EP11HmiAfwkBase7QString+0x524> ; lit@0x377f1c08 =0x594
377f17e0: e5830008     	str	r0, [r3, #0x8]
377f17e4: e1a00008     	mov	r0, r8
377f17e8: e5831004     	str	r1, [r3, #0x4]
377f17ec: e1a01006     	mov	r1, r6
377f17f0: e583200c     	str	r2, [r3, #0xc]
377f17f4: e28d201c     	add	r2, sp, #28
377f17f8: e58d3004     	str	r3, [sp, #0x4]
377f17fc: e28d3024     	add	r3, sp, #36
