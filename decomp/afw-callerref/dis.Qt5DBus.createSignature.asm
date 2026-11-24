
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/libQt5DBus.so.5.5.0:	file format elf32-littlearm

Disassembly of section .text:

363a0684 <_ZN20QDBusArgumentPrivate15createSignatureEi>:
363a0684: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
363a0688: e24dd044     	sub	sp, sp, #68
363a068c: e1a06000     	mov	r6, r0
363a0690: e1a0a001     	mov	r10, r1
363a0694: ebff09d1     	bl	0x36362de0 <_Z17qdbus_loadLibDBusv@plt> @ imm = #-0x3d8bc
363a0698: e59f7354     	ldr	r7, [pc, #0x354]        @ 0x363a09f4 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x370>
363a069c: e08f7007     	add	r7, pc, r7
363a06a0: e3500000     	cmp	r0, #0
363a06a4: 0a0000a6     	beq	0x363a0944 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x2c0> @ imm = #0x298
363a06a8: e59f2348     	ldr	r2, [pc, #0x348]        @ 0x363a09f8 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x374>
363a06ac: e28db040     	add	r11, sp, #64
363a06b0: e3a0005c     	mov	r0, #92
363a06b4: e3a05000     	mov	r5, #0
363a06b8: e28d8018     	add	r8, sp, #24
363a06bc: e28d9014     	add	r9, sp, #20
363a06c0: e7972002     	ldr	r2, [r7, r2]
363a06c4: e52b2030     	str	r2, [r11, #-0x30]!
363a06c8: e58d200c     	str	r2, [sp, #0xc]
363a06cc: ebff0627     	bl	0x36361f70 <_Znwj@plt>  @ imm = #-0x3e764
363a06d0: e59fe324     	ldr	lr, [pc, #0x324]        @ 0x363a09fc <_ZN20QDBusArgumentPrivate15createSignatureEi+0x378>
363a06d4: e3a0c001     	mov	r12, #1
363a06d8: e1a02005     	mov	r2, r5
363a06dc: e1a0100a     	mov	r1, r10
363a06e0: e1a04000     	mov	r4, r0
363a06e4: e1a00008     	mov	r0, r8
363a06e8: e584c008     	str	r12, [r4, #0x8]
363a06ec: e5845004     	str	r5, [r4, #0x4]
363a06f0: e584500c     	str	r5, [r4, #0xc]
363a06f4: e797e00e     	ldr	lr, [r7, lr]
363a06f8: e5c4c059     	strb	r12, [r4, #0x59]
363a06fc: e28e3008     	add	r3, lr, #8
363a0700: e59de00c     	ldr	lr, [sp, #0xc]
363a0704: e5843000     	str	r3, [r4]
363a0708: e584b050     	str	r11, [r4, #0x50]
363a070c: e584e054     	str	lr, [r4, #0x54]
363a0710: e584504c     	str	r5, [r4, #0x4c]
363a0714: e5c45058     	strb	r5, [r4, #0x58]
363a0718: e5c4505a     	strb	r5, [r4, #0x5a]
363a071c: e5845010     	str	r5, [r4, #0x10]
363a0720: ebff0eb2     	bl	0x363641f0 <_ZN8QVariantC1EiPKv@plt> @ imm = #-0x3c538
363a0724: e1a01004     	mov	r1, r4
363a0728: e1a00009     	mov	r0, r9
363a072c: ebff0b55     	bl	0x36363488 <_ZN13QDBusArgumentC1EP20QDBusArgumentPrivate@plt> @ imm = #-0x3d2ac
363a0730: e1a00008     	mov	r0, r8
363a0734: ebff0acf     	bl	0x36363278 <_ZNK8QVariant8userTypeEv@plt> @ imm = #-0x3d4c4
363a0738: e1a07000     	mov	r7, r0
363a073c: e1a00008     	mov	r0, r8
363a0740: ebff0cee     	bl	0x36363b00 <_ZNK8QVariant9constDataEv@plt> @ imm = #-0x3cc48
363a0744: e1a01007     	mov	r1, r7
363a0748: e1a02000     	mov	r2, r0
363a074c: e1a00009     	mov	r0, r9
363a0750: ebff1011     	bl	0x3636479c <_ZN13QDBusMetaType8marshallER13QDBusArgumentiPKv@plt> @ imm = #-0x3bfbc
363a0754: e5943000     	ldr	r3, [r4]
363a0758: e1a00004     	mov	r0, r4
363a075c: e58d5014     	str	r5, [sp, #0x14]
363a0760: e5d44059     	ldrb	r4, [r4, #0x59]
363a0764: e5933004     	ldr	r3, [r3, #0x4]
363a0768: e12fff33     	blx	r3
363a076c: e59d3010     	ldr	r3, [sp, #0x10]
363a0770: e5932004     	ldr	r2, [r3, #0x4]
363a0774: e1520005     	cmp	r2, r5
363a0778: 1a000029     	bne	0x363a0824 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x1a0> @ imm = #0xa4
363a077c: e28d402c     	add	r4, sp, #44
363a0780: e59f2278     	ldr	r2, [pc, #0x278]        @ 0x363a0a00 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x37c>
363a0784: e1a0000a     	mov	r0, r10
363a0788: e3a03000     	mov	r3, #0
363a078c: e3a01002     	mov	r1, #2
363a0790: e08f2002     	add	r2, pc, r2
363a0794: e58d102c     	str	r1, [sp, #0x2c]
363a0798: e58d203c     	str	r2, [sp, #0x3c]
363a079c: e58d3030     	str	r3, [sp, #0x30]
363a07a0: e58d3034     	str	r3, [sp, #0x34]
363a07a4: e58d3038     	str	r3, [sp, #0x38]
363a07a8: ebff0c14     	bl	0x36363800 <_ZN9QMetaType8typeNameEi@plt> @ imm = #-0x3cfb0
363a07ac: e59d3010     	ldr	r3, [sp, #0x10]
363a07b0: e5931004     	ldr	r1, [r3, #0x4]
363a07b4: e3510000     	cmp	r1, #0
363a07b8: e1a02000     	mov	r2, r0
363a07bc: 1a000073     	bne	0x363a0990 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x30c> @ imm = #0x1cc
363a07c0: e59f323c     	ldr	r3, [pc, #0x23c]        @ 0x363a0a04 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x380>
363a07c4: e08f3003     	add	r3, pc, r3
363a07c8: e59f1238     	ldr	r1, [pc, #0x238]        @ 0x363a0a08 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x384>
363a07cc: e1a00004     	mov	r0, r4
363a07d0: e08f1001     	add	r1, pc, r1
363a07d4: ebff0849     	bl	0x36362900 <_ZNK14QMessageLogger7warningEPKcz@plt> @ imm = #-0x3dedc
363a07d8: e59f122c     	ldr	r1, [pc, #0x22c]        @ 0x363a0a0c <_ZN20QDBusArgumentPrivate15createSignatureEi+0x388>
363a07dc: e1a00006     	mov	r0, r6
363a07e0: e3e02000     	mvn	r2, #0
363a07e4: e08f1001     	add	r1, pc, r1
363a07e8: ebff0f22     	bl	0x36364478 <_ZN10QByteArrayC1EPKci@plt> @ imm = #-0x3c378
363a07ec: e1a00009     	mov	r0, r9
363a07f0: ebff0a04     	bl	0x36363008 <_ZN13QDBusArgumentD1Ev@plt> @ imm = #-0x3d7f0
363a07f4: e1a00008     	mov	r0, r8
363a07f8: ebff0894     	bl	0x36362a50 <_ZN8QVariantD1Ev@plt> @ imm = #-0x3ddb0
363a07fc: e59d0010     	ldr	r0, [sp, #0x10]
363a0800: e5903000     	ldr	r3, [r0]
363a0804: e3530000     	cmp	r3, #0
363a0808: 1a000055     	bne	0x363a0964 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x2e0> @ imm = #0x154
363a080c: e3a01001     	mov	r1, #1
363a0810: e3a02004     	mov	r2, #4
363a0814: ebff0956     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3daa8
363a0818: e1a00006     	mov	r0, r6
363a081c: e28dd044     	add	sp, sp, #68
363a0820: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
363a0824: e3540000     	cmp	r4, #0
363a0828: 0affffd3     	beq	0x363a077c <_ZN20QDBusArgumentPrivate15createSignatureEi+0xf8> @ imm = #-0xb4
363a082c: e593400c     	ldr	r4, [r3, #0xc]
363a0830: e0934004     	adds	r4, r3, r4
363a0834: 0a00006c     	beq	0x363a09ec <_ZN20QDBusArgumentPrivate15createSignatureEi+0x368> @ imm = #0x1b0
363a0838: e7d41005     	ldrb	r1, [r4, r5]
363a083c: e3510000     	cmp	r1, #0
363a0840: 0a000002     	beq	0x363a0850 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x1cc> @ imm = #0x8
363a0844: e2855001     	add	r5, r5, #1
363a0848: e1520005     	cmp	r2, r5
363a084c: 1afffff9     	bne	0x363a0838 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x1b4> @ imm = #-0x1c
363a0850: e3750001     	cmn	r5, #1
363a0854: 11a01005     	movne	r1, r5
363a0858: 1a000002     	bne	0x363a0868 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x1e4> @ imm = #0x8
363a085c: e1a00004     	mov	r0, r4
363a0860: ebff0d24     	bl	0x36363cf8 <strlen@plt> @ imm = #-0x3cb70
363a0864: e1a01000     	mov	r1, r0
363a0868: e1a00004     	mov	r0, r4
363a086c: e28d4040     	add	r4, sp, #64
363a0870: ebff0aad     	bl	0x3636332c <_ZN7QString17fromLatin1_helperEPKci@plt> @ imm = #-0x3d54c
363a0874: e5240014     	str	r0, [r4, #-0x14]!
363a0878: e1a00004     	mov	r0, r4
363a087c: ebff07a7     	bl	0x36362720 <_ZN9QDBusUtil22isValidSingleSignatureERK7QString@plt> @ imm = #-0x3e164
363a0880: e1a05000     	mov	r5, r0
363a0884: e59d002c     	ldr	r0, [sp, #0x2c]
363a0888: e5902000     	ldr	r2, [r0]
363a088c: e3520000     	cmp	r2, #0
363a0890: 1a000041     	bne	0x363a099c <_ZN20QDBusArgumentPrivate15createSignatureEi+0x318> @ imm = #0x104
363a0894: e3a01002     	mov	r1, #2
363a0898: e3a02004     	mov	r2, #4
363a089c: ebff0934     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3db30
363a08a0: e3550000     	cmp	r5, #0
363a08a4: 0affffb5     	beq	0x363a0780 <_ZN20QDBusArgumentPrivate15createSignatureEi+0xfc> @ imm = #-0x12c
363a08a8: e59d3010     	ldr	r3, [sp, #0x10]
363a08ac: e593200c     	ldr	r2, [r3, #0xc]
363a08b0: e0831002     	add	r1, r3, r2
363a08b4: e7d32002     	ldrb	r2, [r3, r2]
363a08b8: e3520061     	cmp	r2, #97
363a08bc: 0a000041     	beq	0x363a09c8 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x344> @ imm = #0x104
363a08c0: e3520028     	cmp	r2, #40
363a08c4: 0a000044     	beq	0x363a09dc <_ZN20QDBusArgumentPrivate15createSignatureEi+0x358> @ imm = #0x110
363a08c8: e59f2140     	ldr	r2, [pc, #0x140]        @ 0x363a0a10 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x38c>
363a08cc: e1a0000a     	mov	r0, r10
363a08d0: e3a01002     	mov	r1, #2
363a08d4: e3a03000     	mov	r3, #0
363a08d8: e08f2002     	add	r2, pc, r2
363a08dc: e58d102c     	str	r1, [sp, #0x2c]
363a08e0: e58d203c     	str	r2, [sp, #0x3c]
363a08e4: e58d3030     	str	r3, [sp, #0x30]
363a08e8: e58d3034     	str	r3, [sp, #0x34]
363a08ec: e58d3038     	str	r3, [sp, #0x38]
363a08f0: ebff0bc2     	bl	0x36363800 <_ZN9QMetaType8typeNameEi@plt> @ imm = #-0x3d0f8
363a08f4: e59d3010     	ldr	r3, [sp, #0x10]
363a08f8: e593500c     	ldr	r5, [r3, #0xc]
363a08fc: e0835005     	add	r5, r3, r5
363a0900: e1a07000     	mov	r7, r0
363a0904: e1a00005     	mov	r0, r5
363a0908: ebff09d6     	bl	0x36363068 <_ZN13QDBusMetaType15signatureToTypeEPKc@plt> @ imm = #-0x3d8a8
363a090c: ebff0bbb     	bl	0x36363800 <_ZN9QMetaType8typeNameEi@plt> @ imm = #-0x3d114
363a0910: e59f10fc     	ldr	r1, [pc, #0xfc]         @ 0x363a0a14 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x390>
363a0914: e1a02007     	mov	r2, r7
363a0918: e1a03005     	mov	r3, r5
363a091c: e08f1001     	add	r1, pc, r1
363a0920: e58d0000     	str	r0, [sp]
363a0924: e1a00004     	mov	r0, r4
363a0928: ebff07f4     	bl	0x36362900 <_ZNK14QMessageLogger7warningEPKcz@plt> @ imm = #-0x3e030
363a092c: e59f10e4     	ldr	r1, [pc, #0xe4]         @ 0x363a0a18 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x394>
363a0930: e1a00006     	mov	r0, r6
363a0934: e3e02000     	mvn	r2, #0
363a0938: e08f1001     	add	r1, pc, r1
363a093c: ebff0ecd     	bl	0x36364478 <_ZN10QByteArrayC1EPKci@plt> @ imm = #-0x3c4cc
363a0940: eaffffa9     	b	0x363a07ec <_ZN20QDBusArgumentPrivate15createSignatureEi+0x168> @ imm = #-0x15c
363a0944: e59f10d0     	ldr	r1, [pc, #0xd0]         @ 0x363a0a1c <_ZN20QDBusArgumentPrivate15createSignatureEi+0x398>
363a0948: e1a00006     	mov	r0, r6
363a094c: e3e02000     	mvn	r2, #0
363a0950: e08f1001     	add	r1, pc, r1
363a0954: ebff0ec7     	bl	0x36364478 <_ZN10QByteArrayC1EPKci@plt> @ imm = #-0x3c4e4
363a0958: e1a00006     	mov	r0, r6
363a095c: e28dd044     	add	sp, sp, #68
363a0960: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
363a0964: e3730001     	cmn	r3, #1
363a0968: 0affffaa     	beq	0x363a0818 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x194> @ imm = #-0x158
363a096c: e1903f9f     	ldrex	r3, [r0]
363a0970: e2433001     	sub	r3, r3, #1
363a0974: e1802f93     	strex	r2, r3, [r0]
363a0978: e3320000     	teq	r2, #0
363a097c: 1afffffa     	bne	0x363a096c <_ZN20QDBusArgumentPrivate15createSignatureEi+0x2e8> @ imm = #-0x18
363a0980: e3530000     	cmp	r3, #0
363a0984: 1affffa3     	bne	0x363a0818 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x194> @ imm = #-0x174
363a0988: e59d0010     	ldr	r0, [sp, #0x10]
363a098c: eaffff9e     	b	0x363a080c <_ZN20QDBusArgumentPrivate15createSignatureEi+0x188> @ imm = #-0x188
363a0990: e593100c     	ldr	r1, [r3, #0xc]
363a0994: e0833001     	add	r3, r3, r1
363a0998: eaffff8a     	b	0x363a07c8 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x144> @ imm = #-0x1d8
363a099c: e3720001     	cmn	r2, #1
363a09a0: 0affffbe     	beq	0x363a08a0 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x21c> @ imm = #-0x108
363a09a4: e1902f9f     	ldrex	r2, [r0]
363a09a8: e2422001     	sub	r2, r2, #1
363a09ac: e1801f92     	strex	r1, r2, [r0]
363a09b0: e3310000     	teq	r1, #0
363a09b4: 1afffffa     	bne	0x363a09a4 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x320> @ imm = #-0x18
363a09b8: e3520000     	cmp	r2, #0
363a09bc: 1affffb7     	bne	0x363a08a0 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x21c> @ imm = #-0x124
363a09c0: e59d002c     	ldr	r0, [sp, #0x2c]
363a09c4: eaffffb2     	b	0x363a0894 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x210> @ imm = #-0x138
363a09c8: e5d12001     	ldrb	r2, [r1, #0x1]
363a09cc: e3520079     	cmp	r2, #121
363a09d0: 0affffbc     	beq	0x363a08c8 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x244> @ imm = #-0x110
363a09d4: e3520073     	cmp	r2, #115
363a09d8: 0affffba     	beq	0x363a08c8 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x244> @ imm = #-0x118
363a09dc: e5863000     	str	r3, [r6]
363a09e0: e59d300c     	ldr	r3, [sp, #0xc]
363a09e4: e58d3010     	str	r3, [sp, #0x10]
363a09e8: eaffff7f     	b	0x363a07ec <_ZN20QDBusArgumentPrivate15createSignatureEi+0x168> @ imm = #-0x204
363a09ec: e1a01004     	mov	r1, r4
363a09f0: eaffff9c     	b	0x363a0868 <_ZN20QDBusArgumentPrivate15createSignatureEi+0x1e4> @ imm = #-0x190
363a09f4: 0002ac1c     	andeq	r10, r2, r12, lsl r12
363a09f8: 00001020     	andeq	r1, r0, r0, lsr #32
363a09fc: 000012a0     	andeq	r1, r0, r0, lsr #5
363a0a00: 0001a474     	andeq	r10, r1, r4, ror r4
363a0a04: 0001d858     	andeq	sp, r1, r8, asr r8
363a0a08: 0001d854     	andeq	sp, r1, r4, asr r8
363a0a0c: 0001d12c     	andeq	sp, r1, r12, lsr #2
363a0a10: 0001a32c     	andeq	r10, r1, r12, lsr #6
363a0a14: 0001d778     	andeq	sp, r1, r8, ror r7
363a0a18: 0001cfd8     	ldrdeq	r12, sp, [r1], -r8
363a0a1c: 0001cfc0     	andeq	r12, r1, r0, asr #31
