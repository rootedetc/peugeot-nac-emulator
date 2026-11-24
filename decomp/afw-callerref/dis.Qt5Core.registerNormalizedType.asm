
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/libQt5Core.so.5.5.0:	file format elf32-littlearm

Disassembly of section .text:

35ea41f4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject>:
35ea41f4: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
35ea41f8: e1a0a003     	mov	r10, r3
35ea41fc: e59f459c     	ldr	r4, [pc, #0x59c]        @ 0x35ea47a0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5ac>
35ea4200: e24dd074     	sub	sp, sp, #116
35ea4204: e59f6598     	ldr	r6, [pc, #0x598]        @ 0x35ea47a4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5b0>
35ea4208: e1a07000     	mov	r7, r0
35ea420c: e08f4004     	add	r4, pc, r4
35ea4210: e58d1010     	str	r1, [sp, #0x10]
35ea4214: e08f6006     	add	r6, pc, r6
35ea4218: e1a09002     	mov	r9, r2
35ea421c: e5943008     	ldr	r3, [r4, #0x8]
35ea4220: e3730001     	cmn	r3, #1
35ea4224: ba00009a     	blt	0x35ea4494 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x2a0> @ imm = #0x268
35ea4228: e5943000     	ldr	r3, [r4]
35ea422c: e3130001     	tst	r3, #1
35ea4230: 0a00009a     	beq	0x35ea44a0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x2ac> @ imm = #0x268
35ea4234: e5972000     	ldr	r2, [r7]
35ea4238: e5925004     	ldr	r5, [r2, #0x4]
35ea423c: e3550000     	cmp	r5, #0
35ea4240: 0a000093     	beq	0x35ea4494 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x2a0> @ imm = #0x24c
35ea4244: e59d4010     	ldr	r4, [sp, #0x10]
35ea4248: e3590000     	cmp	r9, #0
35ea424c: 13540000     	cmpne	r4, #0
35ea4250: 13a0c000     	movne	r12, #0
35ea4254: 03a0c001     	moveq	r12, #1
35ea4258: 0a00008d     	beq	0x35ea4494 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x2a0> @ imm = #0x234
35ea425c: e59f4544     	ldr	r4, [pc, #0x544]        @ 0x35ea47a8 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5b4>
35ea4260: e1a0800c     	mov	r8, r12
35ea4264: e592b00c     	ldr	r11, [r2, #0xc]
35ea4268: e59f153c     	ldr	r1, [pc, #0x53c]        @ 0x35ea47ac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5b8>
35ea426c: e08f4004     	add	r4, pc, r4
35ea4270: e082b00b     	add	r11, r2, r11
35ea4274: e2844004     	add	r4, r4, #4
35ea4278: e08f1001     	add	r1, pc, r1
35ea427c: ea000004     	b	0x35ea4294 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0xa0> @ imm = #0x10
35ea4280: e284400c     	add	r4, r4, #12
35ea4284: e5141004     	ldr	r1, [r4, #-0x4]
35ea4288: e2888001     	add	r8, r8, #1
35ea428c: e3510000     	cmp	r1, #0
35ea4290: 0a000007     	beq	0x35ea42b4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0xc0> @ imm = #0x1c
35ea4294: e5943000     	ldr	r3, [r4]
35ea4298: e1550003     	cmp	r5, r3
35ea429c: 1afffff7     	bne	0x35ea4280 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x8c> @ imm = #-0x24
35ea42a0: e1a0000b     	mov	r0, r11
35ea42a4: e1a02005     	mov	r2, r5
35ea42a8: ebf87a51     	bl	0x35cc2bf4 <memcmp@plt> @ imm = #-0x1e16bc
35ea42ac: e3500000     	cmp	r0, #0
35ea42b0: 1afffff2     	bne	0x35ea4280 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x8c> @ imm = #-0x38
35ea42b4: e59f24f4     	ldr	r2, [pc, #0x4f4]        @ 0x35ea47b0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5bc>
35ea42b8: e088c088     	add	r12, r8, r8, lsl #1
35ea42bc: e08f2002     	add	r2, pc, r2
35ea42c0: e082c10c     	add	r12, r2, r12, lsl #2
35ea42c4: e59c4008     	ldr	r4, [r12, #0x8]
35ea42c8: e3540000     	cmp	r4, #0
35ea42cc: 1a000085     	bne	0x35ea44e8 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x2f4> @ imm = #0x214
35ea42d0: e59f24dc     	ldr	r2, [pc, #0x4dc]        @ 0x35ea47b4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5c0>
35ea42d4: e08f2002     	add	r2, pc, r2
35ea42d8: e592200c     	ldr	r2, [r2, #0xc]
35ea42dc: e3720001     	cmn	r2, #1
35ea42e0: b58d4018     	strlt	r4, [sp, #0x18]
35ea42e4: b1a0000b     	movlt	r0, r11
35ea42e8: ba000009     	blt	0x35ea4314 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x120> @ imm = #0x24
35ea42ec: ebffe84b     	bl	0x35e9e420 <_ZN15QVarLengthArrayI13QArgumentTypeLi10EE7reallocEii+0x1c4c> @ imm = #-0x5ed4
35ea42f0: e3500000     	cmp	r0, #0
35ea42f4: e58d0018     	str	r0, [sp, #0x18]
35ea42f8: 0a000001     	beq	0x35ea4304 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x110> @ imm = #0x4
35ea42fc: e3100001     	tst	r0, #1
35ea4300: 0a000086     	beq	0x35ea4520 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x32c> @ imm = #0x218
35ea4304: e5972000     	ldr	r2, [r7]
35ea4308: e592000c     	ldr	r0, [r2, #0xc]
35ea430c: e5925004     	ldr	r5, [r2, #0x4]
35ea4310: e0820000     	add	r0, r2, r0
35ea4314: e28d2070     	add	r2, sp, #112
35ea4318: e1a01005     	mov	r1, r5
35ea431c: e3e0b000     	mvn	r11, #0
35ea4320: e522b050     	str	r11, [r2, #-0x50]!
35ea4324: ebffe9d2     	bl	0x35e9ea74 <_ZN15QVarLengthArrayI13QArgumentTypeLi10EE7reallocEii+0x22a0> @ imm = #-0x58b8
35ea4328: e2504000     	subs	r4, r0, #0
35ea432c: 0a000089     	beq	0x35ea4558 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x364> @ imm = #0x224
35ea4330: e3540b01     	cmp	r4, #1024
35ea4334: ba0000e3     	blt	0x35ea46c8 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x4d4> @ imm = #0x38c
35ea4338: e59f5478     	ldr	r5, [pc, #0x478]        @ 0x35ea47b8 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5c4>
35ea433c: e244bb01     	sub	r11, r4, #1024
35ea4340: e59d0098     	ldr	r0, [sp, #0x98]
35ea4344: e08f5005     	add	r5, pc, r5
35ea4348: e08bb18b     	add	r11, r11, r11, lsl #3
35ea434c: e5953004     	ldr	r3, [r5, #0x4]
35ea4350: e1a0b10b     	lsl	r11, r11, #2
35ea4354: e593100c     	ldr	r1, [r3, #0xc]
35ea4358: e0831001     	add	r1, r3, r1
35ea435c: e081200b     	add	r2, r1, r11
35ea4360: e5928014     	ldr	r8, [r2, #0x14]
35ea4364: e5929010     	ldr	r9, [r2, #0x10]
35ea4368: e1580000     	cmp	r8, r0
35ea436c: 0a000017     	beq	0x35ea43d0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x1dc> @ imm = #0x5c
35ea4370: e5932000     	ldr	r2, [r3]
35ea4374: e3520001     	cmp	r2, #1
35ea4378: 9a00000c     	bls	0x35ea43b0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x1bc> @ imm = #0x30
35ea437c: e5932008     	ldr	r2, [r3, #0x8]
35ea4380: e7fe2052     	ubfx	r2, r2, #0x0, #0x1f
35ea4384: e3520000     	cmp	r2, #0
35ea4388: 0a0000d9     	beq	0x35ea46f4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x500> @ imm = #0x364
35ea438c: e5931004     	ldr	r1, [r3, #0x4]
35ea4390: e2850004     	add	r0, r5, #4
35ea4394: e3a03000     	mov	r3, #0
35ea4398: ebf85561     	bl	0x35cb9924 <_ZN7QVectorI15QCustomTypeInfoE11reallocDataEii6QFlagsIN10QArrayData16AllocationOptionEE@plt> @ imm = #-0x1eaa7c
35ea439c: e59f3418     	ldr	r3, [pc, #0x418]        @ 0x35ea47bc <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5c8>
35ea43a0: e08f3003     	add	r3, pc, r3
35ea43a4: e5933004     	ldr	r3, [r3, #0x4]
35ea43a8: e593100c     	ldr	r1, [r3, #0xc]
35ea43ac: e0831001     	add	r1, r3, r1
35ea43b0: e081b00b     	add	r11, r1, r11
35ea43b4: e59d209c     	ldr	r2, [sp, #0x9c]
35ea43b8: e59d0098     	ldr	r0, [sp, #0x98]
35ea43bc: e59b3014     	ldr	r3, [r11, #0x14]
35ea43c0: e3520000     	cmp	r2, #0
35ea43c4: 158b2018     	strne	r2, [r11, #0x18]
35ea43c8: e1833000     	orr	r3, r3, r0
35ea43cc: e58b3014     	str	r3, [r11, #0x14]
35ea43d0: e59d3018     	ldr	r3, [sp, #0x18]
35ea43d4: e3530000     	cmp	r3, #0
35ea43d8: 0a000001     	beq	0x35ea43e4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x1f0> @ imm = #0x4
35ea43dc: e3130001     	tst	r3, #1
35ea43e0: 1a000058     	bne	0x35ea4548 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x354> @ imm = #0x160
35ea43e4: e3540b01     	cmp	r4, #1024
35ea43e8: ba000042     	blt	0x35ea44f8 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x304> @ imm = #0x108
35ea43ec: e159000a     	cmp	r9, r10
35ea43f0: 1a0000d5     	bne	0x35ea474c <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x558> @ imm = #0x354
35ea43f4: e59d2098     	ldr	r2, [sp, #0x98]
35ea43f8: e0283002     	eor	r3, r8, r2
35ea43fc: e31300ff     	tst	r3, #255
35ea4400: 0a000043     	beq	0x35ea4514 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x320> @ imm = #0x10c
35ea4404: e59f33b4     	ldr	r3, [pc, #0x3b4]        @ 0x35ea47c0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5cc>
35ea4408: e2081007     	and	r1, r8, #7
35ea440c: e2022007     	and	r2, r2, #7
35ea4410: e1510002     	cmp	r1, r2
35ea4414: e7961003     	ldr	r1, [r6, r3]
35ea4418: e58d1028     	str	r1, [sp, #0x28]
35ea441c: 0a000005     	beq	0x35ea4438 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x244> @ imm = #0x14
35ea4420: e28d6028     	add	r6, sp, #40
35ea4424: e59f1398     	ldr	r1, [pc, #0x398]        @ 0x35ea47c4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5d0>
35ea4428: e1a00006     	mov	r0, r6
35ea442c: e08f1001     	add	r1, pc, r1
35ea4430: ebf87ac1     	bl	0x35cc2f3c <_ZN10QByteArray6appendEPKc@plt> @ imm = #-0x1e14fc
35ea4434: e59d1028     	ldr	r1, [sp, #0x28]
35ea4438: e5972000     	ldr	r2, [r7]
35ea443c: e3a03002     	mov	r3, #2
35ea4440: e58d3048     	str	r3, [sp, #0x48]
35ea4444: e1a03004     	mov	r3, r4
35ea4448: e59d4098     	ldr	r4, [sp, #0x98]
35ea444c: e3a0c000     	mov	r12, #0
35ea4450: e58dc04c     	str	r12, [sp, #0x4c]
35ea4454: e28d0048     	add	r0, sp, #72
35ea4458: e592e00c     	ldr	lr, [r2, #0xc]
35ea445c: e58d8000     	str	r8, [sp]
35ea4460: e58d4004     	str	r4, [sp, #0x4]
35ea4464: e082200e     	add	r2, r2, lr
35ea4468: e591400c     	ldr	r4, [r1, #0xc]
35ea446c: e59fe354     	ldr	lr, [pc, #0x354]        @ 0x35ea47c8 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5d4>
35ea4470: e0814004     	add	r4, r1, r4
35ea4474: e59f1350     	ldr	r1, [pc, #0x350]        @ 0x35ea47cc <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5d8>
35ea4478: e58d4008     	str	r4, [sp, #0x8]
35ea447c: e08fe00e     	add	lr, pc, lr
35ea4480: e08f1001     	add	r1, pc, r1
35ea4484: e58dc050     	str	r12, [sp, #0x50]
35ea4488: e58dc054     	str	r12, [sp, #0x54]
35ea448c: e58de058     	str	lr, [sp, #0x58]
35ea4490: ebf8598b     	bl	0x35cbaac4 <_ZNK14QMessageLogger5fatalEPKcz@plt> @ imm = #-0x1e99d4
35ea4494: e3e00000     	mvn	r0, #0
35ea4498: e28dd074     	add	sp, sp, #116
35ea449c: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
35ea44a0: e1a00004     	mov	r0, r4
35ea44a4: ebf87aaa     	bl	0x35cc2f54 <__cxa_guard_acquire@plt> @ imm = #-0x1e1558
35ea44a8: e3500000     	cmp	r0, #0
35ea44ac: 0affff60     	beq	0x35ea4234 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x40> @ imm = #-0x280
35ea44b0: e59f3308     	ldr	r3, [pc, #0x308]        @ 0x35ea47c0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5cc>
35ea44b4: e1a00004     	mov	r0, r4
35ea44b8: e3e02000     	mvn	r2, #0
35ea44bc: e7963003     	ldr	r3, [r6, r3]
35ea44c0: e5842008     	str	r2, [r4, #0x8]
35ea44c4: e5843004     	str	r3, [r4, #0x4]
35ea44c8: ebf859fb     	bl	0x35cbacbc <__cxa_guard_release@plt> @ imm = #-0x1e9814
35ea44cc: e59f12fc     	ldr	r1, [pc, #0x2fc]        @ 0x35ea47d0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5dc>
35ea44d0: e59f22fc     	ldr	r2, [pc, #0x2fc]        @ 0x35ea47d4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5e0>
35ea44d4: e2840004     	add	r0, r4, #4
35ea44d8: e08f1001     	add	r1, pc, r1
35ea44dc: e08f2002     	add	r2, pc, r2
35ea44e0: ebf84cc0     	bl	0x35cb77e8 <__aeabi_atexit@plt> @ imm = #-0x1ecd00
35ea44e4: eaffff52     	b	0x35ea4234 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x40> @ imm = #-0x2b8
35ea44e8: e3540b01     	cmp	r4, #1024
35ea44ec: e3a08000     	mov	r8, #0
35ea44f0: e1a09008     	mov	r9, r8
35ea44f4: aaffffbc     	bge	0x35ea43ec <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x1f8> @ imm = #-0x110
35ea44f8: e1a00004     	mov	r0, r4
35ea44fc: ebf852aa     	bl	0x35cb8fac <_ZN9QMetaType6sizeOfEi@plt> @ imm = #-0x1eb558
35ea4500: e1a09000     	mov	r9, r0
35ea4504: e1a00004     	mov	r0, r4
35ea4508: ebf86fdb     	bl	0x35cc047c <_ZN9QMetaType9typeFlagsEi@plt> @ imm = #-0x1e4094
35ea450c: e1a08000     	mov	r8, r0
35ea4510: eaffffb5     	b	0x35ea43ec <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x1f8> @ imm = #-0x12c
35ea4514: e1a00004     	mov	r0, r4
35ea4518: e28dd074     	add	sp, sp, #116
35ea451c: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
35ea4520: e3c00001     	bic	r0, r0, #1
35ea4524: ebf873d9     	bl	0x35cc1490 <_ZN14QReadWriteLock12lockForWriteEv@plt> @ imm = #-0x1e309c
35ea4528: e5972000     	ldr	r2, [r7]
35ea452c: e59d1018     	ldr	r1, [sp, #0x18]
35ea4530: e592000c     	ldr	r0, [r2, #0xc]
35ea4534: e3811001     	orr	r1, r1, #1
35ea4538: e5925004     	ldr	r5, [r2, #0x4]
35ea453c: e0820000     	add	r0, r2, r0
35ea4540: e58d1018     	str	r1, [sp, #0x18]
35ea4544: eaffff72     	b	0x35ea4314 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x120> @ imm = #-0x238
35ea4548: e3c30001     	bic	r0, r3, #1
35ea454c: e58d0018     	str	r0, [sp, #0x18]
35ea4550: ebf87761     	bl	0x35cc22dc <_ZN14QReadWriteLock6unlockEv@plt> @ imm = #-0x1e227c
35ea4554: eaffffa2     	b	0x35ea43e4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x1f0> @ imm = #-0x178
35ea4558: e59f1260     	ldr	r1, [pc, #0x260]        @ 0x35ea47c0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5cc>
35ea455c: e28dc048     	add	r12, sp, #72
35ea4560: e59f2270     	ldr	r2, [pc, #0x270]        @ 0x35ea47d8 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5e4>
35ea4564: e28de028     	add	lr, sp, #40
35ea4568: e59f326c     	ldr	r3, [pc, #0x26c]        @ 0x35ea47dc <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5e8>
35ea456c: e3a05004     	mov	r5, #4
35ea4570: e7961001     	ldr	r1, [r6, r1]
35ea4574: e28d8064     	add	r8, sp, #100
35ea4578: e58d4038     	str	r4, [sp, #0x38]
35ea457c: e58d4040     	str	r4, [sp, #0x40]
35ea4580: e58d1064     	str	r1, [sp, #0x64]
35ea4584: e58db068     	str	r11, [sp, #0x68]
35ea4588: e7961002     	ldr	r1, [r6, r2]
35ea458c: e58dc014     	str	r12, [sp, #0x14]
35ea4590: e59f2248     	ldr	r2, [pc, #0x248]        @ 0x35ea47e0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5ec>
35ea4594: e58d1028     	str	r1, [sp, #0x28]
35ea4598: e7961003     	ldr	r1, [r6, r3]
35ea459c: e59f3240     	ldr	r3, [pc, #0x240]        @ 0x35ea47e4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5f0>
35ea45a0: e58d102c     	str	r1, [sp, #0x2c]
35ea45a4: e7962002     	ldr	r2, [r6, r2]
35ea45a8: e58d2030     	str	r2, [sp, #0x30]
35ea45ac: e7963003     	ldr	r3, [r6, r3]
35ea45b0: e58d503c     	str	r5, [sp, #0x3c]
35ea45b4: e58d3034     	str	r3, [sp, #0x34]
35ea45b8: e8be000f     	ldm	lr!, {r0, r1, r2, r3}
35ea45bc: e8ac000f     	stm	r12!, {r0, r1, r2, r3}
35ea45c0: e89e0007     	ldm	lr, {r0, r1, r2}
35ea45c4: e88c0007     	stm	r12, {r0, r1, r2}
35ea45c8: e1a01007     	mov	r1, r7
35ea45cc: e1a00008     	mov	r0, r8
35ea45d0: ebf87258     	bl	0x35cc0f38 <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0x1e36a0
35ea45d4: e59d2010     	ldr	r2, [sp, #0x10]
35ea45d8: e59d3020     	ldr	r3, [sp, #0x20]
35ea45dc: e59d0098     	ldr	r0, [sp, #0x98]
35ea45e0: e58d2054     	str	r2, [sp, #0x54]
35ea45e4: e153000b     	cmp	r3, r11
35ea45e8: e59d209c     	ldr	r2, [sp, #0x9c]
35ea45ec: e58d404c     	str	r4, [sp, #0x4c]
35ea45f0: e58d4048     	str	r4, [sp, #0x48]
35ea45f4: e58db068     	str	r11, [sp, #0x68]
35ea45f8: e58d9050     	str	r9, [sp, #0x50]
35ea45fc: e58da058     	str	r10, [sp, #0x58]
35ea4600: e58d005c     	str	r0, [sp, #0x5c]
35ea4604: e58d2060     	str	r2, [sp, #0x60]
35ea4608: 0a000031     	beq	0x35ea46d4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x4e0> @ imm = #0xc4
35ea460c: e59f61d4     	ldr	r6, [pc, #0x1d4]        @ 0x35ea47e8 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5f4>
35ea4610: e2837b01     	add	r7, r3, #1024
35ea4614: e08f6006     	add	r6, pc, r6
35ea4618: e596c004     	ldr	r12, [r6, #0x4]
35ea461c: e59c2000     	ldr	r2, [r12]
35ea4620: e3520001     	cmp	r2, #1
35ea4624: 9a00000b     	bls	0x35ea4658 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x464> @ imm = #0x2c
35ea4628: e59c2008     	ldr	r2, [r12, #0x8]
35ea462c: e7fe2052     	ubfx	r2, r2, #0x0, #0x1f
35ea4630: e3520000     	cmp	r2, #0
35ea4634: 0a000036     	beq	0x35ea4714 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x520> @ imm = #0xd8
35ea4638: e2860004     	add	r0, r6, #4
35ea463c: e59c1004     	ldr	r1, [r12, #0x4]
35ea4640: e1a03004     	mov	r3, r4
35ea4644: ebf854b6     	bl	0x35cb9924 <_ZN7QVectorI15QCustomTypeInfoE11reallocDataEii6QFlagsIN10QArrayData16AllocationOptionEE@plt> @ imm = #-0x1ead28
35ea4648: e59f219c     	ldr	r2, [pc, #0x19c]        @ 0x35ea47ec <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5f8>
35ea464c: e59d3020     	ldr	r3, [sp, #0x20]
35ea4650: e08f2002     	add	r2, pc, r2
35ea4654: e592c004     	ldr	r12, [r2, #0x4]
35ea4658: e28de048     	add	lr, sp, #72
35ea465c: e59c600c     	ldr	r6, [r12, #0xc]
35ea4660: e0834183     	add	r4, r3, r3, lsl #3
35ea4664: e8be000f     	ldm	lr!, {r0, r1, r2, r3}
35ea4668: e08cc006     	add	r12, r12, r6
35ea466c: e08c4104     	add	r4, r12, r4, lsl #2
35ea4670: e1a0c004     	mov	r12, r4
35ea4674: e8ac000f     	stm	r12!, {r0, r1, r2, r3}
35ea4678: e89e0007     	ldm	lr, {r0, r1, r2}
35ea467c: e88c0007     	stm	r12, {r0, r1, r2}
35ea4680: e284001c     	add	r0, r4, #28
35ea4684: e1a01008     	mov	r1, r8
35ea4688: ebf8722a     	bl	0x35cc0f38 <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0x1e3758
35ea468c: e59d3068     	ldr	r3, [sp, #0x68]
35ea4690: e5843020     	str	r3, [r4, #0x20]
35ea4694: e1a00008     	mov	r0, r8
35ea4698: ebf86f7d     	bl	0x35cc0494 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x1e420c
35ea469c: e59d3018     	ldr	r3, [sp, #0x18]
35ea46a0: e3530000     	cmp	r3, #0
35ea46a4: 0a000004     	beq	0x35ea46bc <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x4c8> @ imm = #0x10
35ea46a8: e3130001     	tst	r3, #1
35ea46ac: 0a000002     	beq	0x35ea46bc <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x4c8> @ imm = #0x8
35ea46b0: e3c30001     	bic	r0, r3, #1
35ea46b4: e58d0018     	str	r0, [sp, #0x18]
35ea46b8: ebf87707     	bl	0x35cc22dc <_ZN14QReadWriteLock6unlockEv@plt> @ imm = #-0x1e23e4
35ea46bc: e1a00007     	mov	r0, r7
35ea46c0: e28dd074     	add	sp, sp, #116
35ea46c4: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
35ea46c8: e3a08000     	mov	r8, #0
35ea46cc: e1a09008     	mov	r9, r8
35ea46d0: eaffff3e     	b	0x35ea43d0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x1dc> @ imm = #-0x308
35ea46d4: e59f0114     	ldr	r0, [pc, #0x114]        @ 0x35ea47f0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x5fc>
35ea46d8: e28d1048     	add	r1, sp, #72
35ea46dc: e08f0000     	add	r0, pc, r0
35ea46e0: e5b03004     	ldr	r3, [r0, #0x4]!
35ea46e4: e5935004     	ldr	r5, [r3, #0x4]
35ea46e8: e2857b01     	add	r7, r5, #1024
35ea46ec: ebf85123     	bl	0x35cb8b80 <_ZN7QVectorI15QCustomTypeInfoE6appendERKS0_@plt> @ imm = #-0x1ebb74
35ea46f0: eaffffe7     	b	0x35ea4694 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x4a0> @ imm = #-0x64
35ea46f4: e3a01004     	mov	r1, #4
35ea46f8: e3a00024     	mov	r0, #36
35ea46fc: e3a03002     	mov	r3, #2
35ea4700: ebf872db     	bl	0x35cc1274 <_ZN10QArrayData8allocateEjjj6QFlagsINS_16AllocationOptionEE@plt> @ imm = #-0x1e3494
35ea4704: e590100c     	ldr	r1, [r0, #0xc]
35ea4708: e5850004     	str	r0, [r5, #0x4]
35ea470c: e0801001     	add	r1, r0, r1
35ea4710: eaffff26     	b	0x35ea43b0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x1bc> @ imm = #-0x368
35ea4714: e3a03002     	mov	r3, #2
35ea4718: e1a01005     	mov	r1, r5
35ea471c: e3a00024     	mov	r0, #36
35ea4720: ebf872d3     	bl	0x35cc1274 <_ZN10QArrayData8allocateEjjj6QFlagsINS_16AllocationOptionEE@plt> @ imm = #-0x1e34b4
35ea4724: e59d3020     	ldr	r3, [sp, #0x20]
35ea4728: e1a0c000     	mov	r12, r0
35ea472c: e5860004     	str	r0, [r6, #0x4]
35ea4730: eaffffc8     	b	0x35ea4658 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x464> @ imm = #-0xe0
35ea4734: e28d0018     	add	r0, sp, #24
35ea4738: ebf84a8c     	bl	0x35cb7170 <_ZN12QWriteLocker6unlockEv@plt> @ imm = #-0x1ed5d0
35ea473c: ebf86699     	bl	0x35cbe1a8 <__cxa_end_cleanup@plt> @ imm = #-0x1e659c
35ea4740: e1a00008     	mov	r0, r8
35ea4744: ebf86f52     	bl	0x35cc0494 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x1e42b8
35ea4748: eafffff9     	b	0x35ea4734 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x540> @ imm = #-0x1c
35ea474c: e5972000     	ldr	r2, [r7]
35ea4750: e3a0c000     	mov	r12, #0
35ea4754: e3a03002     	mov	r3, #2
35ea4758: e58dc04c     	str	r12, [sp, #0x4c]
35ea475c: e58d3048     	str	r3, [sp, #0x48]
35ea4760: e28d0048     	add	r0, sp, #72
35ea4764: e592100c     	ldr	r1, [r2, #0xc]
35ea4768: e1a03004     	mov	r3, r4
35ea476c: e59fe080     	ldr	lr, [pc, #0x80]         @ 0x35ea47f4 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x600>
35ea4770: e0822001     	add	r2, r2, r1
35ea4774: e59f107c     	ldr	r1, [pc, #0x7c]         @ 0x35ea47f8 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject+0x604>
35ea4778: e88d0600     	stm	sp, {r9, r10}
35ea477c: e08fe00e     	add	lr, pc, lr
35ea4780: e08f1001     	add	r1, pc, r1
35ea4784: e58dc050     	str	r12, [sp, #0x50]
35ea4788: e58dc054     	str	r12, [sp, #0x54]
35ea478c: e58de058     	str	lr, [sp, #0x58]
35ea4790: ebf858cb     	bl	0x35cbaac4 <_ZNK14QMessageLogger5fatalEPKcz@plt> @ imm = #-0x1e9cd4
35ea4794: e1a00006     	mov	r0, r6
35ea4798: ebf86f3d     	bl	0x35cc0494 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x1e430c
35ea479c: ebf86681     	bl	0x35cbe1a8 <__cxa_end_cleanup@plt> @ imm = #-0x1e65fc
35ea47a0: 0022070c     	eoreq	r0, r2, r12, lsl #14
35ea47a4: 00218544     	eoreq	r8, r1, r4, asr #10
35ea47a8: 00211f38     	eoreq	r1, r1, r8, lsr pc
35ea47ac: 00171b24     	andseq	r1, r7, r4, lsr #22
35ea47b0: 00211ee8     	eoreq	r1, r1, r8, ror #29
35ea47b4: 00220644     	eoreq	r0, r2, r4, asr #12
35ea47b8: 002205d4     	<unknown>
35ea47bc: 00220578     	eoreq	r0, r2, r8, ror r5
35ea47c0: 00004c38     	andeq	r4, r0, r8, lsr r12
35ea47c4: 00171de8     	andseq	r1, r7, r8, ror #27
35ea47c8: 000cf90c     	andeq	pc, r12, r12, lsl #18
35ea47cc: 00171f00     	andseq	r1, r7, r0, lsl #30
35ea47d0: ffffa378     	<unknown>
35ea47d4: 0021d68c     	eoreq	sp, r1, r12, lsl #13
35ea47d8: 00004d64     	andeq	r4, r0, r4, ror #26
35ea47dc: 000050bc     	strheq	r5, [r0], -r12
35ea47e0: 0000504c     	andeq	r5, r0, r12, asr #32
35ea47e4: 00004c5c     	andeq	r4, r0, r12, asr r12
35ea47e8: 00220304     	eoreq	r0, r2, r4, lsl #6
35ea47ec: 002202c8     	eoreq	r0, r2, r8, asr #5
35ea47f0: 0022023c     	eoreq	r0, r2, r12, lsr r2
35ea47f4: 000cf60c     	andeq	pc, r12, r12, lsl #12
35ea47f8: 00171a00     	andseq	r1, r7, r0, lsl #20
