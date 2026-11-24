
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/libQt5DBus.so.5.5.0:	file format elf32-littlearm

Disassembly of section .text:

363905a8 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv>:
363905a8: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
363905ac: e24dd05c     	sub	sp, sp, #92
363905b0: e59f5694     	ldr	r5, [pc, #0x694]        @ 0x36390c4c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6a4>
363905b4: e1a09001     	mov	r9, r1
363905b8: e58d0018     	str	r0, [sp, #0x18]
363905bc: e1a04003     	mov	r4, r3
363905c0: e59f0688     	ldr	r0, [pc, #0x688]        @ 0x36390c50 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6a8>
363905c4: e08f5005     	add	r5, pc, r5
363905c8: e58d2008     	str	r2, [sp, #0x8]
363905cc: e7950000     	ldr	r0, [r5, r0]
363905d0: ebff4882     	bl	0x363627e0 <_ZNK11QMetaObject11methodCountEv@plt> @ imm = #-0x2ddf8
363905d4: e59d2008     	ldr	r2, [sp, #0x8]
363905d8: e1500002     	cmp	r0, r2
363905dc: da000001     	ble	0x363905e8 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x40> @ imm = #0x4
363905e0: e28dd05c     	add	sp, sp, #92
363905e4: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
363905e8: e5993000     	ldr	r3, [r9]
363905ec: e1a00009     	mov	r0, r9
363905f0: e28d6038     	add	r6, sp, #56
363905f4: e5933000     	ldr	r3, [r3]
363905f8: e12fff33     	blx	r3
363905fc: e59d2008     	ldr	r2, [sp, #0x8]
36390600: e1a01000     	mov	r1, r0
36390604: e58d001c     	str	r0, [sp, #0x1c]
36390608: e1a00006     	mov	r0, r6
3639060c: ebff4ba0     	bl	0x36363494 <_ZNK11QMetaObject6methodEi@plt> @ imm = #-0x2d180
36390610: e59f363c     	ldr	r3, [pc, #0x63c]        @ 0x36390c54 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6ac>
36390614: e1a01009     	mov	r1, r9
36390618: e7950003     	ldr	r0, [r5, r3]
3639061c: ebff4fd4     	bl	0x36364574 <_ZNK11QMetaObject4castEP7QObject@plt> @ imm = #-0x2c0b0
36390620: e28d1028     	add	r1, sp, #40
36390624: e28d202c     	add	r2, sp, #44
36390628: e3500000     	cmp	r0, #0
3639062c: e1a00006     	mov	r0, r6
36390630: 15993004     	ldrne	r3, [r9, #0x4]
36390634: 15939008     	ldrne	r9, [r3, #0x8]
36390638: e59f3618     	ldr	r3, [pc, #0x618]        @ 0x36390c58 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6b0>
3639063c: e7953003     	ldr	r3, [r5, r3]
36390640: e58d3028     	str	r3, [sp, #0x28]
36390644: e58d302c     	str	r3, [sp, #0x2c]
36390648: ebff47a1     	bl	0x363624d4 <_Z24qDBusParametersForMethodRK11QMetaMethodR7QVectorIiER7QString@plt> @ imm = #-0x2e17c
3639064c: e3700001     	cmn	r0, #1
36390650: 0a000053     	beq	0x363907a4 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x1fc> @ imm = #0x14c
36390654: e59d3028     	ldr	r3, [sp, #0x28]
36390658: e2801001     	add	r1, r0, #1
3639065c: e5932004     	ldr	r2, [r3, #0x4]
36390660: e1510002     	cmp	r1, r2
36390664: 0a000096     	beq	0x363908c4 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x31c> @ imm = #0x258
36390668: e59f25ec     	ldr	r2, [pc, #0x5ec]        @ 0x36390c5c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6b4>
3639066c: e3a03000     	mov	r3, #0
36390670: e59d001c     	ldr	r0, [sp, #0x1c]
36390674: e3a01002     	mov	r1, #2
36390678: e08f2002     	add	r2, pc, r2
3639067c: e58d3044     	str	r3, [sp, #0x44]
36390680: e58d2050     	str	r2, [sp, #0x50]
36390684: e58d3048     	str	r3, [sp, #0x48]
36390688: e58d304c     	str	r3, [sp, #0x4c]
3639068c: e58d1040     	str	r1, [sp, #0x40]
36390690: ebff5029     	bl	0x3636473c <_ZNK11QMetaObject9classNameEv@plt> @ imm = #-0x2bf5c
36390694: e1a01006     	mov	r1, r6
36390698: e1a04000     	mov	r4, r0
3639069c: e28d0034     	add	r0, sp, #52
363906a0: ebff46d1     	bl	0x363621ec <_ZNK11QMetaMethod15methodSignatureEv@plt> @ imm = #-0x2e4bc
363906a4: e59d3034     	ldr	r3, [sp, #0x34]
363906a8: e59f15b0     	ldr	r1, [pc, #0x5b0]        @ 0x36390c60 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6b8>
363906ac: e28d0040     	add	r0, sp, #64
363906b0: e1a02004     	mov	r2, r4
363906b4: e593c00c     	ldr	r12, [r3, #0xc]
363906b8: e08f1001     	add	r1, pc, r1
363906bc: e083300c     	add	r3, r3, r12
363906c0: ebff488e     	bl	0x36362900 <_ZNK14QMessageLogger7warningEPKcz@plt> @ imm = #-0x2ddc8
363906c4: e59d0034     	ldr	r0, [sp, #0x34]
363906c8: e5903000     	ldr	r3, [r0]
363906cc: e3530000     	cmp	r3, #0
363906d0: 1a000012     	bne	0x36390720 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x178> @ imm = #0x48
363906d4: e3a01001     	mov	r1, #1
363906d8: e3a02004     	mov	r2, #4
363906dc: ebff49a4     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2d970
363906e0: e59d002c     	ldr	r0, [sp, #0x2c]
363906e4: e5903000     	ldr	r3, [r0]
363906e8: e3530000     	cmp	r3, #0
363906ec: 1a000021     	bne	0x36390778 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x1d0> @ imm = #0x84
363906f0: e3a01002     	mov	r1, #2
363906f4: e3a02004     	mov	r2, #4
363906f8: ebff499d     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2d98c
363906fc: e59d0028     	ldr	r0, [sp, #0x28]
36390700: e5903000     	ldr	r3, [r0]
36390704: e3530000     	cmp	r3, #0
36390708: 1a00000f     	bne	0x3639074c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x1a4> @ imm = #0x3c
3639070c: e3a01004     	mov	r1, #4
36390710: e1a02001     	mov	r2, r1
36390714: ebff4996     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2d9a8
36390718: e28dd05c     	add	sp, sp, #92
3639071c: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
36390720: e3730001     	cmn	r3, #1
36390724: 0affffed     	beq	0x363906e0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x138> @ imm = #-0x4c
36390728: e1903f9f     	ldrex	r3, [r0]
3639072c: e2433001     	sub	r3, r3, #1
36390730: e1802f93     	strex	r2, r3, [r0]
36390734: e3320000     	teq	r2, #0
36390738: 1afffffa     	bne	0x36390728 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x180> @ imm = #-0x18
3639073c: e3530000     	cmp	r3, #0
36390740: 1affffe6     	bne	0x363906e0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x138> @ imm = #-0x68
36390744: e59d0034     	ldr	r0, [sp, #0x34]
36390748: eaffffe1     	b	0x363906d4 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x12c> @ imm = #-0x7c
3639074c: e3730001     	cmn	r3, #1
36390750: 0affffa2     	beq	0x363905e0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x38> @ imm = #-0x178
36390754: e1903f9f     	ldrex	r3, [r0]
36390758: e2433001     	sub	r3, r3, #1
3639075c: e1802f93     	strex	r2, r3, [r0]
36390760: e3320000     	teq	r2, #0
36390764: 1afffffa     	bne	0x36390754 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x1ac> @ imm = #-0x18
36390768: e3530000     	cmp	r3, #0
3639076c: 1affff9b     	bne	0x363905e0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x38> @ imm = #-0x194
36390770: e59d0028     	ldr	r0, [sp, #0x28]
36390774: eaffffe4     	b	0x3639070c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x164> @ imm = #-0x70
36390778: e3730001     	cmn	r3, #1
3639077c: 0affffde     	beq	0x363906fc <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x154> @ imm = #-0x88
36390780: e1903f9f     	ldrex	r3, [r0]
36390784: e2433001     	sub	r3, r3, #1
36390788: e1802f93     	strex	r2, r3, [r0]
3639078c: e3320000     	teq	r2, #0
36390790: 1afffffa     	bne	0x36390780 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x1d8> @ imm = #-0x18
36390794: e3530000     	cmp	r3, #0
36390798: 1affffd7     	bne	0x363906fc <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x154> @ imm = #-0xa4
3639079c: e59d002c     	ldr	r0, [sp, #0x2c]
363907a0: eaffffd2     	b	0x363906f0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x148> @ imm = #-0xb8
363907a4: e59f24b8     	ldr	r2, [pc, #0x4b8]        @ 0x36390c64 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6bc>
363907a8: e3a03000     	mov	r3, #0
363907ac: e59d001c     	ldr	r0, [sp, #0x1c]
363907b0: e3a01002     	mov	r1, #2
363907b4: e08f2002     	add	r2, pc, r2
363907b8: e58d3044     	str	r3, [sp, #0x44]
363907bc: e58d2050     	str	r2, [sp, #0x50]
363907c0: e58d3048     	str	r3, [sp, #0x48]
363907c4: e58d304c     	str	r3, [sp, #0x4c]
363907c8: e58d1040     	str	r1, [sp, #0x40]
363907cc: ebff4fda     	bl	0x3636473c <_ZNK11QMetaObject9classNameEv@plt> @ imm = #-0x2c098
363907d0: e1a01006     	mov	r1, r6
363907d4: e1a05000     	mov	r5, r0
363907d8: e28d0030     	add	r0, sp, #48
363907dc: ebff4682     	bl	0x363621ec <_ZNK11QMetaMethod15methodSignatureEv@plt> @ imm = #-0x2e5f8
363907e0: e59d402c     	ldr	r4, [sp, #0x2c]
363907e4: e59d3030     	ldr	r3, [sp, #0x30]
363907e8: e5942000     	ldr	r2, [r4]
363907ec: e593600c     	ldr	r6, [r3, #0xc]
363907f0: e2822001     	add	r2, r2, #1
363907f4: e3520001     	cmp	r2, #1
363907f8: e0836006     	add	r6, r3, r6
363907fc: 9a000004     	bls	0x36390814 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x26c> @ imm = #0x10
36390800: e1943f9f     	ldrex	r3, [r4]
36390804: e2833001     	add	r3, r3, #1
36390808: e1842f93     	strex	r2, r3, [r4]
3639080c: e3320000     	teq	r2, #0
36390810: 1afffffa     	bne	0x36390800 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x258> @ imm = #-0x18
36390814: e594100c     	ldr	r1, [r4, #0xc]
36390818: e28d0034     	add	r0, sp, #52
3639081c: e5942004     	ldr	r2, [r4, #0x4]
36390820: e0841001     	add	r1, r4, r1
36390824: ebff460a     	bl	0x36362054 <_ZN7QString18toLocal8Bit_helperEPK5QChari@plt> @ imm = #-0x2e7d8
36390828: e59dc034     	ldr	r12, [sp, #0x34]
3639082c: e59f1434     	ldr	r1, [pc, #0x434]        @ 0x36390c68 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6c0>
36390830: e1a03006     	mov	r3, r6
36390834: e28d0040     	add	r0, sp, #64
36390838: e1a02005     	mov	r2, r5
3639083c: e59ce00c     	ldr	lr, [r12, #0xc]
36390840: e08f1001     	add	r1, pc, r1
36390844: e08cc00e     	add	r12, r12, lr
36390848: e58dc000     	str	r12, [sp]
3639084c: ebff482b     	bl	0x36362900 <_ZNK14QMessageLogger7warningEPKcz@plt> @ imm = #-0x2df54
36390850: e59d0034     	ldr	r0, [sp, #0x34]
36390854: e5903000     	ldr	r3, [r0]
36390858: e3530000     	cmp	r3, #0
3639085c: 1a0000c8     	bne	0x36390b84 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x5dc> @ imm = #0x320
36390860: e3a01001     	mov	r1, #1
36390864: e3a02004     	mov	r2, #4
36390868: ebff4941     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2dafc
3639086c: e5943000     	ldr	r3, [r4]
36390870: e3530000     	cmp	r3, #0
36390874: 1a0000b8     	bne	0x36390b5c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x5b4> @ imm = #0x2e0
36390878: e1a00004     	mov	r0, r4
3639087c: e3a01002     	mov	r1, #2
36390880: e3a02004     	mov	r2, #4
36390884: ebff493a     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2db18
36390888: e59d0030     	ldr	r0, [sp, #0x30]
3639088c: e5903000     	ldr	r3, [r0]
36390890: e3530000     	cmp	r3, #0
36390894: 0affff8e     	beq	0x363906d4 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x12c> @ imm = #-0x1c8
36390898: e3730001     	cmn	r3, #1
3639089c: 0affff8f     	beq	0x363906e0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x138> @ imm = #-0x1c4
363908a0: e1903f9f     	ldrex	r3, [r0]
363908a4: e2433001     	sub	r3, r3, #1
363908a8: e1802f93     	strex	r2, r3, [r0]
363908ac: e3320000     	teq	r2, #0
363908b0: 1afffffa     	bne	0x363908a0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x2f8> @ imm = #-0x18
363908b4: e3530000     	cmp	r3, #0
363908b8: 059d0030     	ldreq	r0, [sp, #0x30]
363908bc: 1affff87     	bne	0x363906e0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x138> @ imm = #-0x1e4
363908c0: eaffff83     	b	0x363906d4 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x12c> @ imm = #-0x1f4
363908c4: e59f23a0     	ldr	r2, [pc, #0x3a0]        @ 0x36390c6c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6c4>
363908c8: e0830100     	add	r0, r3, r0, lsl #2
363908cc: e593300c     	ldr	r3, [r3, #0xc]
363908d0: e795b002     	ldr	r11, [r5, r2]
363908d4: e7908003     	ldr	r8, [r0, r3]
363908d8: e59ba000     	ldr	r10, [r11]
363908dc: f57ff05f     	dmb	sy
363908e0: e35a0000     	cmp	r10, #0
363908e4: 11a0300a     	movne	r3, r10
363908e8: 0a0000b0     	beq	0x36390bb0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x608> @ imm = #0x2c0
363908ec: e1580003     	cmp	r8, r3
363908f0: 0affff5c     	beq	0x36390668 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0xc0> @ imm = #-0x290
363908f4: e59f2374     	ldr	r2, [pc, #0x374]        @ 0x36390c70 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6c8>
363908f8: e28d3030     	add	r3, sp, #48
363908fc: e58d3010     	str	r3, [sp, #0x10]
36390900: e28d0030     	add	r0, sp, #48
36390904: e59d3028     	ldr	r3, [sp, #0x28]
36390908: e7952002     	ldr	r2, [r5, r2]
3639090c: e58d2030     	str	r2, [sp, #0x30]
36390910: e5933004     	ldr	r3, [r3, #0x4]
36390914: e2431001     	sub	r1, r3, #1
36390918: e58d3014     	str	r3, [sp, #0x14]
3639091c: ebff4c71     	bl	0x36363ae8 <_ZN5QListI8QVariantE7reserveEi@plt> @ imm = #-0x2ce3c
36390920: e59d3014     	ldr	r3, [sp, #0x14]
36390924: e3530001     	cmp	r3, #1
36390928: da00005d     	ble	0x36390aa4 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x4fc> @ imm = #0x174
3639092c: e28d7040     	add	r7, sp, #64
36390930: e58d9024     	str	r9, [sp, #0x24]
36390934: e3a06001     	mov	r6, #1
36390938: e1a09004     	mov	r9, r4
3639093c: e28d3034     	add	r3, sp, #52
36390940: e58d3020     	str	r3, [sp, #0x20]
36390944: e59d3028     	ldr	r3, [sp, #0x28]
36390948: e1a00007     	mov	r0, r7
3639094c: e5b92004     	ldr	r2, [r9, #0x4]!
36390950: e0831106     	add	r1, r3, r6, lsl #2
36390954: e593300c     	ldr	r3, [r3, #0xc]
36390958: e7911003     	ldr	r1, [r1, r3]
3639095c: ebff4e23     	bl	0x363641f0 <_ZN8QVariantC1EiPKv@plt> @ imm = #-0x2c774
36390960: e59d3030     	ldr	r3, [sp, #0x30]
36390964: e5932000     	ldr	r2, [r3]
36390968: e3520001     	cmp	r2, #1
3639096c: 9a000059     	bls	0x36390ad8 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x530> @ imm = #0x164
36390970: e3e02102     	mvn	r2, #-2147483648
36390974: e58d2034     	str	r2, [sp, #0x34]
36390978: e593a008     	ldr	r10, [r3, #0x8]
3639097c: e28d1034     	add	r1, sp, #52
36390980: e3a02001     	mov	r2, #1
36390984: e28d0030     	add	r0, sp, #48
36390988: e28aa004     	add	r10, r10, #4
3639098c: e083a10a     	add	r10, r3, r10, lsl #2
36390990: e58da00c     	str	r10, [sp, #0xc]
36390994: ebff4ec6     	bl	0x363644b4 <_ZN9QListData11detach_growEPii@plt> @ imm = #-0x2c4e8
36390998: e59d2030     	ldr	r2, [sp, #0x30]
3639099c: e5923008     	ldr	r3, [r2, #0x8]
363909a0: e2833004     	add	r3, r3, #4
363909a4: e082b103     	add	r11, r2, r3, lsl #2
363909a8: e1a08000     	mov	r8, r0
363909ac: e59d0034     	ldr	r0, [sp, #0x34]
363909b0: e1a01100     	lsl	r1, r0, #2
363909b4: e08b5001     	add	r5, r11, r1
363909b8: e15b0005     	cmp	r11, r5
363909bc: 0a000059     	beq	0x36390b28 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x580> @ imm = #0x164
363909c0: e59da00c     	ldr	r10, [sp, #0xc]
363909c4: e24a4004     	sub	r4, r10, #4
363909c8: e3a00010     	mov	r0, #16
363909cc: ebff4567     	bl	0x36361f70 <_Znwj@plt>  @ imm = #-0x2ea64
363909d0: e5b41004     	ldr	r1, [r4, #0x4]!
363909d4: e1a0a000     	mov	r10, r0
363909d8: ebff47a7     	bl	0x3636287c <_ZN8QVariantC1ERKS_@plt> @ imm = #-0x2e164
363909dc: e48ba004     	str	r10, [r11], #4
363909e0: e155000b     	cmp	r5, r11
363909e4: 1afffff7     	bne	0x363909c8 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x420> @ imm = #-0x24
363909e8: e59d2030     	ldr	r2, [sp, #0x30]
363909ec: e59d0034     	ldr	r0, [sp, #0x34]
363909f0: e5925008     	ldr	r5, [r2, #0x8]
363909f4: e1a01100     	lsl	r1, r0, #2
363909f8: e2855004     	add	r5, r5, #4
363909fc: e0825105     	add	r5, r2, r5, lsl #2
36390a00: e592400c     	ldr	r4, [r2, #0xc]
36390a04: e2800001     	add	r0, r0, #1
36390a08: e59d300c     	ldr	r3, [sp, #0xc]
36390a0c: e2844004     	add	r4, r4, #4
36390a10: e0855100     	add	r5, r5, r0, lsl #2
36390a14: e083a001     	add	r10, r3, r1
36390a18: e0824104     	add	r4, r2, r4, lsl #2
36390a1c: e1550004     	cmp	r5, r4
36390a20: 124aa004     	subne	r10, r10, #4
36390a24: 0a000007     	beq	0x36390a48 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x4a0> @ imm = #0x1c
36390a28: e3a00010     	mov	r0, #16
36390a2c: ebff454f     	bl	0x36361f70 <_Znwj@plt>  @ imm = #-0x2eac4
36390a30: e5ba1004     	ldr	r1, [r10, #0x4]!
36390a34: e1a0b000     	mov	r11, r0
36390a38: ebff478f     	bl	0x3636287c <_ZN8QVariantC1ERKS_@plt> @ imm = #-0x2e1c4
36390a3c: e485b004     	str	r11, [r5], #4
36390a40: e1540005     	cmp	r4, r5
36390a44: 1afffff7     	bne	0x36390a28 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x480> @ imm = #-0x24
36390a48: e5983000     	ldr	r3, [r8]
36390a4c: e3530000     	cmp	r3, #0
36390a50: 1a00002a     	bne	0x36390b00 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x558> @ imm = #0xa8
36390a54: e1a00008     	mov	r0, r8
36390a58: ebfffd9e     	bl	0x363900d8 <_ZN20QDBusAbstractAdaptorD0Ev+0x1c> @ imm = #-0x988
36390a5c: e59d3030     	ldr	r3, [sp, #0x30]
36390a60: e3a00010     	mov	r0, #16
36390a64: e59d5034     	ldr	r5, [sp, #0x34]
36390a68: e5934008     	ldr	r4, [r3, #0x8]
36390a6c: e2844004     	add	r4, r4, #4
36390a70: e0834104     	add	r4, r3, r4, lsl #2
36390a74: ebff453d     	bl	0x36361f70 <_Znwj@plt>  @ imm = #-0x2eb0c
36390a78: e1a01007     	mov	r1, r7
36390a7c: e1a08000     	mov	r8, r0
36390a80: ebff477d     	bl	0x3636287c <_ZN8QVariantC1ERKS_@plt> @ imm = #-0x2e20c
36390a84: e7848105     	str	r8, [r4, r5, lsl #2]
36390a88: e1a00007     	mov	r0, r7
36390a8c: e2866001     	add	r6, r6, #1
36390a90: ebff47ee     	bl	0x36362a50 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2e048
36390a94: e59d3014     	ldr	r3, [sp, #0x14]
36390a98: e1560003     	cmp	r6, r3
36390a9c: 1affffa8     	bne	0x36390944 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x39c> @ imm = #-0x160
36390aa0: e59d9024     	ldr	r9, [sp, #0x24]
36390aa4: e28d2030     	add	r2, sp, #48
36390aa8: e59d0018     	ldr	r0, [sp, #0x18]
36390aac: e58d2000     	str	r2, [sp]
36390ab0: e1a01009     	mov	r1, r9
36390ab4: e59d3008     	ldr	r3, [sp, #0x8]
36390ab8: e59d201c     	ldr	r2, [sp, #0x1c]
36390abc: ebff48c1     	bl	0x36362dc8 <_ZN21QDBusAdaptorConnector11relaySignalEP7QObjectPK11QMetaObjectiRK5QListI8QVariantE@plt> @ imm = #-0x2dcfc
36390ac0: e59d0030     	ldr	r0, [sp, #0x30]
36390ac4: e5903000     	ldr	r3, [r0]
36390ac8: e3530000     	cmp	r3, #0
36390acc: 1a000017     	bne	0x36390b30 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x588> @ imm = #0x5c
36390ad0: ebfffd80     	bl	0x363900d8 <_ZN20QDBusAbstractAdaptorD0Ev+0x1c> @ imm = #-0xa00
36390ad4: eaffff01     	b	0x363906e0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x138> @ imm = #-0x3fc
36390ad8: e28d0030     	add	r0, sp, #48
36390adc: ebff4e7d     	bl	0x363644d8 <_ZN9QListData6appendEv@plt> @ imm = #-0x2c60c
36390ae0: e1a04000     	mov	r4, r0
36390ae4: e3a00010     	mov	r0, #16
36390ae8: ebff4520     	bl	0x36361f70 <_Znwj@plt>  @ imm = #-0x2eb80
36390aec: e1a01007     	mov	r1, r7
36390af0: e1a05000     	mov	r5, r0
36390af4: ebff4760     	bl	0x3636287c <_ZN8QVariantC1ERKS_@plt> @ imm = #-0x2e280
36390af8: e5845000     	str	r5, [r4]
36390afc: eaffffe1     	b	0x36390a88 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x4e0> @ imm = #-0x7c
36390b00: e3730001     	cmn	r3, #1
36390b04: 0affffd4     	beq	0x36390a5c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x4b4> @ imm = #-0xb0
36390b08: e1983f9f     	ldrex	r3, [r8]
36390b0c: e2433001     	sub	r3, r3, #1
36390b10: e1882f93     	strex	r2, r3, [r8]
36390b14: e3320000     	teq	r2, #0
36390b18: 1afffffa     	bne	0x36390b08 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x560> @ imm = #-0x18
36390b1c: e3530000     	cmp	r3, #0
36390b20: 1affffcd     	bne	0x36390a5c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x4b4> @ imm = #-0xcc
36390b24: eaffffca     	b	0x36390a54 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x4ac> @ imm = #-0xd8
36390b28: e1a0500b     	mov	r5, r11
36390b2c: eaffffb3     	b	0x36390a00 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x458> @ imm = #-0x134
36390b30: e3730001     	cmn	r3, #1
36390b34: 0afffee9     	beq	0x363906e0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x138> @ imm = #-0x45c
36390b38: e1903f9f     	ldrex	r3, [r0]
36390b3c: e2433001     	sub	r3, r3, #1
36390b40: e1802f93     	strex	r2, r3, [r0]
36390b44: e3320000     	teq	r2, #0
36390b48: 1afffffa     	bne	0x36390b38 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x590> @ imm = #-0x18
36390b4c: e3530000     	cmp	r3, #0
36390b50: 1afffee2     	bne	0x363906e0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x138> @ imm = #-0x478
36390b54: e59d0030     	ldr	r0, [sp, #0x30]
36390b58: eaffffdc     	b	0x36390ad0 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x528> @ imm = #-0x90
36390b5c: e3730001     	cmn	r3, #1
36390b60: 0affff48     	beq	0x36390888 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x2e0> @ imm = #-0x2e0
36390b64: e1943f9f     	ldrex	r3, [r4]
36390b68: e2433001     	sub	r3, r3, #1
36390b6c: e1842f93     	strex	r2, r3, [r4]
36390b70: e3320000     	teq	r2, #0
36390b74: 1afffffa     	bne	0x36390b64 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x5bc> @ imm = #-0x18
36390b78: e3530000     	cmp	r3, #0
36390b7c: 1affff41     	bne	0x36390888 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x2e0> @ imm = #-0x2fc
36390b80: eaffff3c     	b	0x36390878 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x2d0> @ imm = #-0x310
36390b84: e3730001     	cmn	r3, #1
36390b88: 0affff37     	beq	0x3639086c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x2c4> @ imm = #-0x324
36390b8c: e1903f9f     	ldrex	r3, [r0]
36390b90: e2433001     	sub	r3, r3, #1
36390b94: e1802f93     	strex	r2, r3, [r0]
36390b98: e3320000     	teq	r2, #0
36390b9c: 1afffffa     	bne	0x36390b8c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x5e4> @ imm = #-0x18
36390ba0: e3530000     	cmp	r3, #0
36390ba4: 1affff30     	bne	0x3639086c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x2c4> @ imm = #-0x340
36390ba8: e59d0034     	ldr	r0, [sp, #0x34]
36390bac: eaffff2b     	b	0x36390860 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x2b8> @ imm = #-0x354
36390bb0: e28d7040     	add	r7, sp, #64
36390bb4: e59f10b8     	ldr	r1, [pc, #0xb8]         @ 0x36390c74 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6cc>
36390bb8: e1a00007     	mov	r0, r7
36390bbc: e08f1001     	add	r1, pc, r1
36390bc0: ebff4d0f     	bl	0x36364004 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2cbc4
36390bc4: e59fc0ac     	ldr	r12, [pc, #0xac]        @ 0x36390c78 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6d0>
36390bc8: e59f10ac     	ldr	r1, [pc, #0xac]         @ 0x36390c7c <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x6d4>
36390bcc: e1a00007     	mov	r0, r7
36390bd0: e3002103     	movw	r2, #0x103
36390bd4: e3a03004     	mov	r3, #4
36390bd8: e795c00c     	ldr	r12, [r5, r12]
36390bdc: e7951001     	ldr	r1, [r5, r1]
36390be0: e58d2000     	str	r2, [sp]
36390be4: e58da004     	str	r10, [sp, #0x4]
36390be8: e1a0200c     	mov	r2, r12
36390bec: ebff4abb     	bl	0x363636e0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x2d514
36390bf0: e1a07000     	mov	r7, r0
36390bf4: e59d0040     	ldr	r0, [sp, #0x40]
36390bf8: e5903000     	ldr	r3, [r0]
36390bfc: e3530000     	cmp	r3, #0
36390c00: 1a000006     	bne	0x36390c20 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x678> @ imm = #0x18
36390c04: e3a01001     	mov	r1, #1
36390c08: e3a02004     	mov	r2, #4
36390c0c: ebff4858     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2dea0
36390c10: f57ff05f     	dmb	sy
36390c14: e58b7000     	str	r7, [r11]
36390c18: e1a03007     	mov	r3, r7
36390c1c: eaffff32     	b	0x363908ec <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x344> @ imm = #-0x338
36390c20: e3730001     	cmn	r3, #1
36390c24: 0afffff9     	beq	0x36390c10 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x668> @ imm = #-0x1c
36390c28: e1903f9f     	ldrex	r3, [r0]
36390c2c: e2433001     	sub	r3, r3, #1
36390c30: e1802f93     	strex	r2, r3, [r0]
36390c34: e3320000     	teq	r2, #0
36390c38: 1afffffa     	bne	0x36390c28 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x680> @ imm = #-0x18
36390c3c: e3530000     	cmp	r3, #0
36390c40: 1afffff2     	bne	0x36390c10 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x668> @ imm = #-0x38
36390c44: e59d0040     	ldr	r0, [sp, #0x40]
36390c48: eaffffed     	b	0x36390c04 <_ZN21QDBusAdaptorConnector5relayEP7QObjectiPPv+0x65c> @ imm = #-0x4c
36390c4c: 0003acf4     	strdeq	r10, r11, [r3], -r4
36390c50: 0000107c     	andeq	r1, r0, r12, ror r0
36390c54: 000012a4     	andeq	r1, r0, r4, lsr #5
36390c58: 00001020     	andeq	r1, r0, r0, lsr #32
36390c5c: 0002a58c     	andeq	r10, r2, r12, lsl #11
36390c60: 0002ca78     	andeq	r12, r2, r8, ror r10
36390c64: 0002a450     	andeq	r10, r2, r0, asr r4
36390c68: 0002c8b8     	strheq	r12, [r2], -r8
36390c6c: 00000e70     	andeq	r0, r0, r0, ror lr
36390c70: 00000ff8     	strdeq	r0, r1, [r0], -r8
36390c74: 0002a794     	muleq	r2, r4, r7
36390c78: 0000108c     	andeq	r1, r0, r12, lsl #1
36390c7c: 00001014     	andeq	r1, r0, r4, lsl r0
