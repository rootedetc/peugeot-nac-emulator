37789704: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
37789708: e1a0b003     	mov	r11, r3
3778970c: e59fe430     	ldr	lr, [pc, #0x430]        @ 0x37789b44 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x440> ; lit@0x37789b44 =0x67aac
37789710: e1a08002     	mov	r8, r2
37789714: e59fc42c     	ldr	r12, [pc, #0x42c]       @ 0x37789b48 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x444> ; lit@0x37789b48 =0x16d8
37789718: e2804008     	add	r4, r0, #8
3778971c: e08f500e     	add	r5, pc, lr
37789720: e24dd02c     	sub	sp, sp, #44
37789724: e1a09000     	mov	r9, r0
37789728: e1a00004     	mov	r0, r4
3778972c: e1a03005     	mov	r3, r5
37789730: e1a05001     	mov	r5, r1
37789734: e793200c     	ldr	r2, [r3, r12] ; [r3+0x16d8] 0x377f28a8 SYM __stack_chk_guard
37789738: e5dda050     	ldrb	r10, [sp, #0x50]
3778973c: e5923000     	ldr	r3, [r2] ; [r2+0x0] 0x377f28a8 SYM __stack_chk_guard
37789740: e58d2000     	str	r2, [sp]
37789744: e58d3024     	str	r3, [sp, #0x24]
37789748: ebff4e5d     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2c68c
3778974c: e5907020     	ldr	r7, [r0, #0x20]
37789750: e3570000     	cmp	r7, #0
37789754: 1a00008c     	bne	0x3778998c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x288> @ imm = #0x230
37789758: e1a01005     	mov	r1, r5
3778975c: e1a00004     	mov	r0, r4
37789760: ebff4e57     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2c6a4
37789764: e1a01008     	mov	r1, r8
37789768: e28d2010     	add	r2, sp, #16
3778976c: e58d2004     	str	r2, [sp, #0x4]
37789770: e28d600c     	add	r6, sp, #12
37789774: e2800014     	add	r0, r0, #20
37789778: ebff4cd4     	bl	0x3775cad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x2ccb0
3778977c: e1a01005     	mov	r1, r5
37789780: e1a00004     	mov	r0, r4
37789784: ebff4e4e     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2c6c8
37789788: e1a0100b     	mov	r1, r11
3778978c: e2800018     	add	r0, r0, #24
37789790: ebff4cce     	bl	0x3775cad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x2ccc8
37789794: e1a01005     	mov	r1, r5
37789798: e1a00004     	mov	r0, r4
3778979c: ebff4e48     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2c6e0
377897a0: e59f33a4     	ldr	r3, [pc, #0x3a4]        @ 0x37789b4c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x448> ; lit@0x37789b4c =0x48fe4
377897a4: e3a0c001     	mov	r12, #1
377897a8: e28d1010     	add	r1, sp, #16
377897ac: e08f2003     	add	r2, pc, r3
377897b0: e3a03002     	mov	r3, #2
377897b4: e580c020     	str	r12, [r0, #0x20]
377897b8: e1a00006     	mov	r0, r6
377897bc: e58d7014     	str	r7, [sp, #0x14]
377897c0: e58d7018     	str	r7, [sp, #0x18]
377897c4: e58d701c     	str	r7, [sp, #0x1c]
377897c8: e59f7380     	ldr	r7, [pc, #0x380]        @ 0x37789b50 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x44c> ; lit@0x37789b50 =0x4c42c
377897cc: e58d2020     	str	r2, [sp, #0x20]
377897d0: e58d3010     	str	r3, [sp, #0x10]
377897d4: ebff4c21     	bl	0x3775c860 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x2cf7c
377897d8: e1a00006     	mov	r0, r6
377897dc: e08f1007     	add	r1, pc, r7
377897e0: ebff429a     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f598
377897e4: e598e000     	ldr	lr, [r8]
377897e8: e1a07000     	mov	r7, r0
377897ec: e59e100c     	ldr	r1, [lr, #0xc] ; [r14+0xc] 0x37789b50 =0x4c42c
377897f0: e59e2004     	ldr	r2, [lr, #0x4] ; [r14+0x4] 0x37789b48 =0x16d8
377897f4: e08e1001     	add	r1, lr, r1
377897f8: ebff4522     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x2eb78
377897fc: e5970000     	ldr	r0, [r7] ; [r7+0x0] 0x37789b50 =0x4c42c
37789800: e5d02014     	ldrb	r2, [r0, #0x14] ; [r0+0x14] 0x37789b64 =0x4c35c
37789804: e3520000     	cmp	r2, #0
37789808: 1a0000bc     	bne	0x37789b00 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x3fc> @ imm = #0x2f0
3778980c: e59fc340     	ldr	r12, [pc, #0x340]       @ 0x37789b54 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x450> ; lit@0x37789b54 =0x4c404
37789810: e1a00007     	mov	r0, r7
37789814: e08f100c     	add	r1, pc, r12
37789818: ebff428c     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f5d0
3778981c: e1a07000     	mov	r7, r0
37789820: e3a01000     	mov	r1, #0
37789824: e5900000     	ldr	r0, [r0] ; [r0+0x0] 0x37789b50 =0x4c42c
37789828: ebff4a05     	bl	0x3775c044 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x2d7ec
3778982c: e5970000     	ldr	r0, [r7] ; [r7+0x0] 0x37789b50 =0x4c42c
37789830: e5d03014     	ldrb	r3, [r0, #0x14] ; [r0+0x14] 0x37789b64 =0x4c35c
37789834: e3530000     	cmp	r3, #0
37789838: 1a0000b3     	bne	0x37789b0c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x408> @ imm = #0x2cc
3778983c: e59fe314     	ldr	lr, [pc, #0x314]        @ 0x37789b58 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x454> ; lit@0x37789b58 =0x4c3d8
37789840: e1a00007     	mov	r0, r7
37789844: e08f100e     	add	r1, pc, lr
37789848: ebff4280     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f600
3778984c: e5988000     	ldr	r8, [r8]
37789850: e1a07000     	mov	r7, r0
37789854: e598100c     	ldr	r1, [r8, #0xc]
37789858: e5982004     	ldr	r2, [r8, #0x4]
3778985c: e0881001     	add	r1, r8, r1
37789860: ebff4508     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x2ebe0
37789864: e5970000     	ldr	r0, [r7] ; [r7+0x0] 0x37789b50 =0x4c42c
37789868: e5d02014     	ldrb	r2, [r0, #0x14] ; [r0+0x14] 0x37789b64 =0x4c35c
3778986c: e3520000     	cmp	r2, #0
37789870: 1a0000a8     	bne	0x37789b18 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x414> @ imm = #0x2a0
37789874: e59fc2e0     	ldr	r12, [pc, #0x2e0]       @ 0x37789b5c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x458> ; lit@0x37789b5c =0x4c3b4
37789878: e1a00007     	mov	r0, r7
3778987c: e08f100c     	add	r1, pc, r12
37789880: ebff4272     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f638
37789884: e1a07000     	mov	r7, r0
37789888: e1a01005     	mov	r1, r5
3778988c: e1a00004     	mov	r0, r4
37789890: ebff4e0b     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2c7d4
37789894: e280101c     	add	r1, r0, #28
37789898: e1a00007     	mov	r0, r7
3778989c: ebff42b0     	bl	0x3775a364 <_ZN20ClientIdentificationlsER6QDebugRKNS_8ClientIdE@plt> @ imm = #-0x2f540
377898a0: e59f32b8     	ldr	r3, [pc, #0x2b8]        @ 0x37789b60 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x45c> ; lit@0x37789b60 =0x4c394
377898a4: e08f1003     	add	r1, pc, r3
377898a8: ebff4268     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f660
377898ac: e1a08000     	mov	r8, r0
377898b0: e1a01005     	mov	r1, r5
377898b4: e1a00004     	mov	r0, r4
377898b8: ebff4e01     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2c7fc
377898bc: e590e018     	ldr	lr, [r0, #0x18] ; [r0+0x18] 0x37789b68 =0x48fd4
377898c0: e1a00008     	mov	r0, r8
377898c4: e59e100c     	ldr	r1, [lr, #0xc] ; [r14+0xc] 0x37789b74 =0x4c240
377898c8: e59e2004     	ldr	r2, [lr, #0x4] ; [r14+0x4] 0x37789b6c =0x4c3d0
377898cc: e08e1001     	add	r1, lr, r1
377898d0: ebff44ec     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x2ec50
377898d4: e5980000     	ldr	r0, [r8] ; [r8+0x0] 0x37789b50 =0x4c42c
377898d8: e5d02014     	ldrb	r2, [r0, #0x14] ; [r0+0x14] 0x37789b64 =0x4c35c
377898dc: e3520000     	cmp	r2, #0
377898e0: 1a000068     	bne	0x37789a88 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x384> @ imm = #0x1a0
377898e4: e59fc278     	ldr	r12, [pc, #0x278]       @ 0x37789b64 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x460> ; lit@0x37789b64 =0x4c35c
377898e8: e1a00008     	mov	r0, r8
377898ec: e08f100c     	add	r1, pc, r12
377898f0: ebff4256     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f6a8
377898f4: e1a07000     	mov	r7, r0
377898f8: e35a0000     	cmp	r10, #0
377898fc: e59f0264     	ldr	r0, [pc, #0x264]        @ 0x37789b68 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x464> ; lit@0x37789b68 =0x48fd4
37789900: e08f1000     	add	r1, pc, r0
37789904: e5970000     	ldr	r0, [r7] ; [r7+0x0] 0x37789b50 =0x4c42c
37789908: 1a00005b     	bne	0x37789a7c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x378> @ imm = #0x16c
3778990c: ebff4a80     	bl	0x3775c314 <_ZN11QTextStreamlsEPKc@plt> @ imm = #-0x2d600
37789910: e5970000     	ldr	r0, [r7] ; [r7+0x0] 0x37789b50 =0x4c42c
37789914: e5d08014     	ldrb	r8, [r0, #0x14] ; [r0+0x14] 0x37789b64 =0x4c35c
37789918: e3580000     	cmp	r8, #0
3778991c: 1a00005c     	bne	0x37789a94 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x390> @ imm = #0x170
37789920: e59fe244     	ldr	lr, [pc, #0x244]        @ 0x37789b6c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x468> ; lit@0x37789b6c =0x4c3d0
37789924: e1a00007     	mov	r0, r7
37789928: e08f100e     	add	r1, pc, lr
3778992c: ebff4247     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f6e4
37789930: e1a00006     	mov	r0, r6
37789934: ebff4d13     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2cbb4
37789938: e1a0100b     	mov	r1, r11
3778993c: e2890018     	add	r0, r9, #24
37789940: ebff49ec     	bl	0x3775c0f8 <_ZN19QDBusServiceWatcher17addWatchedServiceERK7QString@plt> @ imm = #-0x2d850
37789944: e599600c     	ldr	r6, [r9, #0xc]
37789948: e1a01005     	mov	r1, r5
3778994c: e1a00004     	mov	r0, r4
37789950: e596b000     	ldr	r11, [r6]
37789954: e59b705c     	ldr	r7, [r11, #0x5c]
37789958: ebff4dd9     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2c89c
3778995c: e1a01000     	mov	r1, r0
37789960: e1a00006     	mov	r0, r6
37789964: e12fff37     	blx	r7
37789968: e35a0000     	cmp	r10, #0
3778996c: 1a00004b     	bne	0x37789aa0 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x39c> @ imm = #0x12c
37789970: e59d4000     	ldr	r4, [sp]
37789974: e59d9024     	ldr	r9, [sp, #0x24]
37789978: e5941000     	ldr	r1, [r4]
3778997c: e1590001     	cmp	r9, r1
37789980: 1a000067     	bne	0x37789b24 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x420> @ imm = #0x19c
37789984: e28dd02c     	add	sp, sp, #44
37789988: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
3778998c: e59f01dc     	ldr	r0, [pc, #0x1dc]        @ 0x37789b70 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x46c> ; lit@0x37789b70 =0x48df4
37789990: e28d600c     	add	r6, sp, #12
37789994: e28d1010     	add	r1, sp, #16
37789998: e3a0c000     	mov	r12, #0
3778999c: e08fe000     	add	lr, pc, r0
377899a0: e1a00006     	mov	r0, r6
377899a4: e3a09002     	mov	r9, #2
377899a8: e58de020     	str	lr, [sp, #0x20]
377899ac: e58d9010     	str	r9, [sp, #0x10]
377899b0: e58dc014     	str	r12, [sp, #0x14]
377899b4: e58dc018     	str	r12, [sp, #0x18]
377899b8: e58dc01c     	str	r12, [sp, #0x1c]
377899bc: ebff4916     	bl	0x3775be1c <_ZNK14QMessageLogger8criticalEv@plt> @ imm = #-0x2dba8
377899c0: e59f11ac     	ldr	r1, [pc, #0x1ac]        @ 0x37789b74 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x470> ; lit@0x37789b74 =0x4c240
377899c4: e1a00006     	mov	r0, r6
377899c8: e08f1001     	add	r1, pc, r1
377899cc: ebff421f     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f784
377899d0: e598b000     	ldr	r11, [r8] ; [r8+0x0] 0x37789b64 =0x4c35c
377899d4: e1a04000     	mov	r4, r0
377899d8: e59b500c     	ldr	r5, [r11, #0xc] ; [r11+0xc] 0x37789b70 =0x48df4
377899dc: e59b2004     	ldr	r2, [r11, #0x4] ; [r11+0x4] 0x37789b68 =0x48fd4
377899e0: e08b1005     	add	r1, r11, r5
377899e4: ebff44a7     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x2ed64
377899e8: e5940000     	ldr	r0, [r4] ; [r4+0x0] 0x37789b70 =0x48df4
377899ec: e5d02014     	ldrb	r2, [r0, #0x14] ; [r0+0x14] 0x37789b84 =0x48e4c
377899f0: e3520000     	cmp	r2, #0
377899f4: 1a000038     	bne	0x37789adc <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x3d8> @ imm = #0xe0
377899f8: e59fa178     	ldr	r10, [pc, #0x178]       @ 0x37789b78 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x474> ; lit@0x37789b78 =0x4c218
377899fc: e1a00004     	mov	r0, r4
37789a00: e08f100a     	add	r1, pc, r10
37789a04: ebff4211     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f7bc
37789a08: e1a09000     	mov	r9, r0
37789a0c: e1a01007     	mov	r1, r7
37789a10: e5900000     	ldr	r0, [r0] ; [r0+0x0] 0x37789b70 =0x48df4
37789a14: ebff498a     	bl	0x3775c044 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x2d9d8
37789a18: e5990000     	ldr	r0, [r9] ; [r9+0x0] 0x37789b70 =0x48df4
37789a1c: e5d03014     	ldrb	r3, [r0, #0x14] ; [r0+0x14] 0x37789b84 =0x48e4c
37789a20: e3530000     	cmp	r3, #0
37789a24: 1a00002f     	bne	0x37789ae8 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x3e4> @ imm = #0xbc
37789a28: e59f714c     	ldr	r7, [pc, #0x14c]        @ 0x37789b7c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x478> ; lit@0x37789b7c =0x4c1ec
37789a2c: e1a00009     	mov	r0, r9
37789a30: e08f1007     	add	r1, pc, r7
37789a34: ebff4205     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f7ec
37789a38: e5988000     	ldr	r8, [r8] ; [r8+0x0] 0x37789b64 =0x4c35c
37789a3c: e1a04000     	mov	r4, r0
37789a40: e598e00c     	ldr	lr, [r8, #0xc] ; [r8+0xc] 0x37789b70 =0x48df4
37789a44: e5982004     	ldr	r2, [r8, #0x4] ; [r8+0x4] 0x37789b68 =0x48fd4
37789a48: e088100e     	add	r1, r8, lr
37789a4c: ebff448d     	bl	0x3775ac88 <_ZN6QDebug9putStringEPK5QCharj@plt> @ imm = #-0x2edcc
37789a50: e5940000     	ldr	r0, [r4] ; [r4+0x0] 0x37789b70 =0x48df4
37789a54: e5d0c014     	ldrb	r12, [r0, #0x14] ; [r0+0x14] 0x37789b84 =0x48e4c
37789a58: e35c0000     	cmp	r12, #0
37789a5c: 1a000024     	bne	0x37789af4 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x3f0> @ imm = #0x90
37789a60: e59f1118     	ldr	r1, [pc, #0x118]        @ 0x37789b80 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x47c> ; lit@0x37789b80 =0x4c784
37789a64: e1a00004     	mov	r0, r4
37789a68: e08f1001     	add	r1, pc, r1
37789a6c: ebff41f7     	bl	0x3775a250 <_ZN6QDebuglsEPKc@plt> @ imm = #-0x2f824
37789a70: e1a00006     	mov	r0, r6
37789a74: ebff4cc3     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2ccf4
37789a78: eaffffbc     	b	0x37789970 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x26c> @ imm = #-0x110
37789a7c: e59f3100     	ldr	r3, [pc, #0x100]        @ 0x37789b84 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x480> ; lit@0x37789b84 =0x48e4c
37789a80: e08f1003     	add	r1, pc, r3
37789a84: eaffffa0     	b	0x3778990c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x208> @ imm = #-0x180
37789a88: e3a01020     	mov	r1, #32
37789a8c: ebff4468     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2ee60
37789a90: eaffff93     	b	0x377898e4 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x1e0> @ imm = #-0x1b4
37789a94: e3a01020     	mov	r1, #32
37789a98: ebff4465     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2ee6c
37789a9c: eaffff9f     	b	0x37789920 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x21c> @ imm = #-0x184
37789aa0: e1a01005     	mov	r1, r5
37789aa4: e1a00004     	mov	r0, r4
37789aa8: ebff4d85     	bl	0x3775d0c4 <_ZN4QMapIN20ClientIdentification8ClientIdE16BrokerDescriptorEixERKS1_@plt> @ imm = #-0x2c9ec
37789aac: e599a00c     	ldr	r10, [r9, #0xc] ; [r9+0xc] 0x37789b7c =0x4c1ec
37789ab0: e1a01005     	mov	r1, r5
37789ab4: e3a05001     	mov	r5, #1
37789ab8: e5c05010     	strb	r5, [r0, #0x10]
37789abc: e28d0010     	add	r0, sp, #16
37789ac0: ebff46b9     	bl	0x3775b5ac <_ZN20ClientIdentification8ClientIdC1ERKS0_@plt> @ imm = #-0x2e51c
37789ac4: e1a0000a     	mov	r0, r10
37789ac8: e28d1010     	add	r1, sp, #16
37789acc: ebff4af1     	bl	0x3775c698 <_ZN9HMIMaster31setHMIInternalApplicationClientEN20ClientIdentification8ClientIdE@plt> @ imm = #-0x2d43c
37789ad0: e28d0010     	add	r0, sp, #16
37789ad4: ebff481c     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x2df90
37789ad8: eaffffa4     	b	0x37789970 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x26c> @ imm = #-0x170
37789adc: e3a01020     	mov	r1, #32
37789ae0: ebff4453     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2eeb4
37789ae4: eaffffc3     	b	0x377899f8 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x2f4> @ imm = #-0xf4
37789ae8: e3a01020     	mov	r1, #32
37789aec: ebff4450     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2eec0
37789af0: eaffffcc     	b	0x37789a28 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x324> @ imm = #-0xd0
37789af4: e3a01020     	mov	r1, #32
37789af8: ebff444d     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2eecc
37789afc: eaffffd7     	b	0x37789a60 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x35c> @ imm = #-0xa4
37789b00: e3a01020     	mov	r1, #32
37789b04: ebff444a     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2eed8
37789b08: eaffff3f     	b	0x3778980c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x108> @ imm = #-0x304
37789b0c: e3a01020     	mov	r1, #32
37789b10: ebff4447     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2eee4
37789b14: eaffff48     	b	0x3778983c <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x138> @ imm = #-0x2e0
37789b18: e3a01020     	mov	r1, #32
37789b1c: ebff4444     	bl	0x3775ac34 <_ZN11QTextStreamlsEc@plt> @ imm = #-0x2eef0
37789b20: eaffff53     	b	0x37789874 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x170> @ imm = #-0x2b4
37789b24: ebff43df     	bl	0x3775aaa8 <__stack_chk_fail@plt> @ imm = #-0x2f084
37789b28: e28d0010     	add	r0, sp, #16
37789b2c: ebff4806     	bl	0x3775bb4c <_ZN7QStringD1Ev@plt> @ imm = #-0x2dfe8
37789b30: ebff4b59     	bl	0x3775c89c <__cxa_end_cleanup@plt> @ imm = #-0x2d29c
37789b34: e1a00006     	mov	r0, r6
37789b38: ebff4c92     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x2cdb8
37789b3c: ebff4b56     	bl	0x3775c89c <__cxa_end_cleanup@plt> @ imm = #-0x2d2a8
37789b40: eafffffb     	b	0x37789b34 <_ZN12ClientBroker15sltStartSessionEN20ClientIdentification8ClientIdE7QStringS2_b+0x430> @ imm = #-0x14
37789b44: 00067aac     	andeq	r7, r6, r12, lsr #21
37789b48: 000016d8     	ldrdeq	r1, r2, [r0], -r8
37789b4c: 00048fe4     	andeq	r8, r4, r4, ror #31
37789b50: 0004c42c     	andeq	r12, r4, r12, lsr #8
37789b54: 0004c404     	andeq	r12, r4, r4, lsl #8
37789b58: 0004c3d8     	ldrdeq	r12, sp, [r4], -r8
37789b5c: 0004c3b4     	strheq	r12, [r4], -r4
37789b60: 0004c394     	muleq	r4, r4, r3
37789b64: 0004c35c     	andeq	r12, r4, r12, asr r3
37789b68: 00048fd4     	ldrdeq	r8, r9, [r4], -r4
37789b6c: 0004c3d0     	ldrdeq	r12, sp, [r4], -r0
37789b70: 00048df4     	strdeq	r8, r9, [r4], -r4
37789b74: 0004c240     	andeq	r12, r4, r0, asr #4
37789b78: 0004c218     	andeq	r12, r4, r8, lsl r2
37789b7c: 0004c1ec     	andeq	r12, r4, r12, ror #3
37789b80: 0004c784     	andeq	r12, r4, r4, lsl #15
37789b84: 00048e4c     	andeq	r8, r4, r12, asr #28

37789b88 <_ZN12ClientBroker15sltStartSessionE12QDBusVariant7QStringS1_b>:
