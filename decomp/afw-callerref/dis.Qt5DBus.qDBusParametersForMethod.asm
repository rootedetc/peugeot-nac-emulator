
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/libQt5DBus.so.5.5.0:	file format elf32-littlearm

Disassembly of section .text:

3639f5a0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString>:
3639f5a0: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
3639f5a4: e24dd034     	sub	sp, sp, #52
3639f5a8: e59f7890     	ldr	r7, [pc, #0x890]        @ 0x3639fe40 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8a0>
3639f5ac: e1a0a001     	mov	r10, r1
3639f5b0: e58d201c     	str	r2, [sp, #0x1c]
3639f5b4: e1a06000     	mov	r6, r0
3639f5b8: ebff1189     	bl	0x36363be4 <_ZN15QDBusMetaTypeId4initEv@plt> @ imm = #-0x3b9dc
3639f5bc: e59f3880     	ldr	r3, [pc, #0x880]        @ 0x3639fe44 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8a4>
3639f5c0: e08f7007     	add	r7, pc, r7
3639f5c4: e59a5000     	ldr	r5, [r10]
3639f5c8: e7972003     	ldr	r2, [r7, r3]
3639f5cc: e5921000     	ldr	r1, [r2]
3639f5d0: e58a2000     	str	r2, [r10]
3639f5d4: e3510000     	cmp	r1, #0
3639f5d8: 0a0000b7     	beq	0x3639f8bc <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x31c> @ imm = #0x2dc
3639f5dc: e3710001     	cmn	r1, #1
3639f5e0: 01a04002     	moveq	r4, r2
3639f5e4: 0a000006     	beq	0x3639f604 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x64> @ imm = #0x18
3639f5e8: e1923f9f     	ldrex	r3, [r2]
3639f5ec: e2833001     	add	r3, r3, #1
3639f5f0: e1821f93     	strex	r1, r3, [r2]
3639f5f4: e3310000     	teq	r1, #0
3639f5f8: 1afffffa     	bne	0x3639f5e8 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x48> @ imm = #-0x18
3639f5fc: e59a4000     	ldr	r4, [r10]
3639f600: e5941000     	ldr	r1, [r4]
3639f604: e3510000     	cmp	r1, #0
3639f608: 1a0000bf     	bne	0x3639f90c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x36c> @ imm = #0x2fc
3639f60c: e3a01004     	mov	r1, #4
3639f610: e1a00004     	mov	r0, r4
3639f614: e1a02001     	mov	r2, r1
3639f618: ebff0dd5     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3c8ac
3639f61c: e5953000     	ldr	r3, [r5]
3639f620: e3530000     	cmp	r3, #0
3639f624: 1a0000c4     	bne	0x3639f93c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x39c> @ imm = #0x310
3639f628: e3a01004     	mov	r1, #4
3639f62c: e1a00005     	mov	r0, r5
3639f630: e1a02001     	mov	r2, r1
3639f634: ebff0dce     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3c8c8
3639f638: e28d0030     	add	r0, sp, #48
3639f63c: e58d0014     	str	r0, [sp, #0x14]
3639f640: e59d1014     	ldr	r1, [sp, #0x14]
3639f644: e3a08000     	mov	r8, #0
3639f648: e1a0000a     	mov	r0, r10
3639f64c: e5218004     	str	r8, [r1, #-0x4]!
3639f650: e58d1014     	str	r1, [sp, #0x14]
3639f654: ebff0d42     	bl	0x36362b64 <_ZN7QVectorIiE6appendERKi@plt> @ imm = #-0x3caf8
3639f658: e5963000     	ldr	r3, [r6]
3639f65c: e5934008     	ldr	r4, [r3, #0x8]
3639f660: e593b00c     	ldr	r11, [r3, #0xc]
3639f664: e2844004     	add	r4, r4, #4
3639f668: e28bb004     	add	r11, r11, #4
3639f66c: e0834104     	add	r4, r3, r4, lsl #2
3639f670: e083b10b     	add	r11, r3, r11, lsl #2
3639f674: e154000b     	cmp	r4, r11
3639f678: 0a0001e5     	beq	0x3639fe14 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x874> @ imm = #0x794
3639f67c: e59f27c4     	ldr	r2, [pc, #0x7c4]        @ 0x3639fe48 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8a8>
3639f680: e2845004     	add	r5, r4, #4
3639f684: e28d6028     	add	r6, sp, #40
3639f688: e1a09008     	mov	r9, r8
3639f68c: e08f2002     	add	r2, pc, r2
3639f690: e58d2018     	str	r2, [sp, #0x18]
3639f694: ea00001b     	b	0x3639f708 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x168> @ imm = #0x6c
3639f698: e3580000     	cmp	r8, #0
3639f69c: 1a0000f4     	bne	0x3639fa74 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4d4> @ imm = #0x3d0
3639f6a0: e1a00004     	mov	r0, r4
3639f6a4: ebff1112     	bl	0x36363af4 <_ZN9QMetaType4typeERK10QByteArray@plt> @ imm = #-0x3bbb8
3639f6a8: e3500000     	cmp	r0, #0
3639f6ac: e58d0028     	str	r0, [sp, #0x28]
3639f6b0: 0a000133     	beq	0x3639fb84 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x5e4> @ imm = #0x4cc
3639f6b4: e59f3790     	ldr	r3, [pc, #0x790]        @ 0x3639fe4c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8ac>
3639f6b8: e7973003     	ldr	r3, [r7, r3]
3639f6bc: e58d3010     	str	r3, [sp, #0x10]
3639f6c0: e593c000     	ldr	r12, [r3]
3639f6c4: f57ff05f     	dmb	sy
3639f6c8: e35c0000     	cmp	r12, #0
3639f6cc: 0a000043     	beq	0x3639f7e0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x240> @ imm = #0x10c
3639f6d0: e59d0028     	ldr	r0, [sp, #0x28]
3639f6d4: e150000c     	cmp	r0, r12
3639f6d8: 0a00005f     	beq	0x3639f85c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x2bc> @ imm = #0x17c
3639f6dc: ebff1197     	bl	0x36363d40 <_ZN13QDBusMetaType15typeToSignatureEi@plt> @ imm = #-0x3b9a4
3639f6e0: e3500000     	cmp	r0, #0
3639f6e4: 0a000189     	beq	0x3639fd10 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x770> @ imm = #0x624
3639f6e8: e1a0000a     	mov	r0, r10
3639f6ec: e1a01006     	mov	r1, r6
3639f6f0: e2844004     	add	r4, r4, #4
3639f6f4: ebff0d1a     	bl	0x36362b64 <_ZN7QVectorIiE6appendERKi@plt> @ imm = #-0x3cb98
3639f6f8: e15b0004     	cmp	r11, r4
3639f6fc: e2899001     	add	r9, r9, #1
3639f700: e2855004     	add	r5, r5, #4
3639f704: 0a000032     	beq	0x3639f7d4 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x234> @ imm = #0xc8
3639f708: e1a00004     	mov	r0, r4
3639f70c: e3a0102a     	mov	r1, #42
3639f710: ebff0ef0     	bl	0x363632d8 <_ZNK10QByteArray8endsWithEc@plt> @ imm = #-0x3c440
3639f714: e3500000     	cmp	r0, #0
3639f718: 1a0000a7     	bne	0x3639f9bc <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x41c> @ imm = #0x29c
3639f71c: e1a00004     	mov	r0, r4
3639f720: e3a01026     	mov	r1, #38
3639f724: ebff0eeb     	bl	0x363632d8 <_ZNK10QByteArray8endsWithEc@plt> @ imm = #-0x3c454
3639f728: e3500000     	cmp	r0, #0
3639f72c: 0affffd9     	beq	0x3639f698 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0xf8> @ imm = #-0x9c
3639f730: e5153004     	ldr	r3, [r5, #-0x4]
3639f734: e5932000     	ldr	r2, [r3]
3639f738: e58d3024     	str	r3, [sp, #0x24]
3639f73c: e2822001     	add	r2, r2, #1
3639f740: e3520001     	cmp	r2, #1
3639f744: 9a000004     	bls	0x3639f75c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x1bc> @ imm = #0x10
3639f748: e1932f9f     	ldrex	r2, [r3]
3639f74c: e2822001     	add	r2, r2, #1
3639f750: e1831f92     	strex	r1, r2, [r3]
3639f754: e3310000     	teq	r1, #0
3639f758: 1afffffa     	bne	0x3639f748 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x1a8> @ imm = #-0x18
3639f75c: e5153004     	ldr	r3, [r5, #-0x4]
3639f760: e28d8024     	add	r8, sp, #36
3639f764: e1a00008     	mov	r0, r8
3639f768: e5931004     	ldr	r1, [r3, #0x4]
3639f76c: e2411001     	sub	r1, r1, #1
3639f770: ebff1085     	bl	0x3636398c <_ZN10QByteArray8truncateEi@plt> @ imm = #-0x3bdec
3639f774: e1a00008     	mov	r0, r8
3639f778: ebff10dd     	bl	0x36363af4 <_ZN9QMetaType4typeERK10QByteArray@plt> @ imm = #-0x3bc8c
3639f77c: e3500000     	cmp	r0, #0
3639f780: e1a03000     	mov	r3, r0
3639f784: e58d0028     	str	r0, [sp, #0x28]
3639f788: 0a000124     	beq	0x3639fc20 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x680> @ imm = #0x490
3639f78c: ebff116b     	bl	0x36363d40 <_ZN13QDBusMetaType15typeToSignatureEi@plt> @ imm = #-0x3ba54
3639f790: e3500000     	cmp	r0, #0
3639f794: 0a000155     	beq	0x3639fcf0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x750> @ imm = #0x554
3639f798: e1a0000a     	mov	r0, r10
3639f79c: e1a01006     	mov	r1, r6
3639f7a0: ebff0cef     	bl	0x36362b64 <_ZN7QVectorIiE6appendERKi@plt> @ imm = #-0x3cc44
3639f7a4: e59d0024     	ldr	r0, [sp, #0x24]
3639f7a8: e5903000     	ldr	r3, [r0]
3639f7ac: e3530000     	cmp	r3, #0
3639f7b0: 1a00002b     	bne	0x3639f864 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x2c4> @ imm = #0xac
3639f7b4: e3a01001     	mov	r1, #1
3639f7b8: e3a02004     	mov	r2, #4
3639f7bc: ebff0d6c     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3ca50
3639f7c0: e2844004     	add	r4, r4, #4
3639f7c4: e3a08001     	mov	r8, #1
3639f7c8: e15b0004     	cmp	r11, r4
3639f7cc: e2855004     	add	r5, r5, #4
3639f7d0: 1affffcc     	bne	0x3639f708 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x168> @ imm = #-0xd0
3639f7d4: e1a00009     	mov	r0, r9
3639f7d8: e28dd034     	add	sp, sp, #52
3639f7dc: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
3639f7e0: e59d0014     	ldr	r0, [sp, #0x14]
3639f7e4: e59d1018     	ldr	r1, [sp, #0x18]
3639f7e8: e58dc00c     	str	r12, [sp, #0xc]
3639f7ec: ebff1204     	bl	0x36364004 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x3b7f0
3639f7f0: e59dc00c     	ldr	r12, [sp, #0xc]
3639f7f4: e300e103     	movw	lr, #0x103
3639f7f8: e59f1650     	ldr	r1, [pc, #0x650]        @ 0x3639fe50 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8b0>
3639f7fc: e3a03004     	mov	r3, #4
3639f800: e59f264c     	ldr	r2, [pc, #0x64c]        @ 0x3639fe54 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8b4>
3639f804: e59d0014     	ldr	r0, [sp, #0x14]
3639f808: e7971001     	ldr	r1, [r7, r1]
3639f80c: e7972002     	ldr	r2, [r7, r2]
3639f810: e58dc004     	str	r12, [sp, #0x4]
3639f814: e58de000     	str	lr, [sp]
3639f818: ebff0fb0     	bl	0x363636e0 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x3c140
3639f81c: e1a0c000     	mov	r12, r0
3639f820: e59d002c     	ldr	r0, [sp, #0x2c]
3639f824: e5902000     	ldr	r2, [r0]
3639f828: e3520000     	cmp	r2, #0
3639f82c: 1a000017     	bne	0x3639f890 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x2f0> @ imm = #0x5c
3639f830: e3a01001     	mov	r1, #1
3639f834: e3a02004     	mov	r2, #4
3639f838: e58dc00c     	str	r12, [sp, #0xc]
3639f83c: ebff0d4c     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3cad0
3639f840: e59dc00c     	ldr	r12, [sp, #0xc]
3639f844: f57ff05f     	dmb	sy
3639f848: e59d0010     	ldr	r0, [sp, #0x10]
3639f84c: e580c000     	str	r12, [r0]
3639f850: e59d0028     	ldr	r0, [sp, #0x28]
3639f854: e150000c     	cmp	r0, r12
3639f858: 1affff9f     	bne	0x3639f6dc <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x13c> @ imm = #-0x184
3639f85c: e3a08001     	mov	r8, #1
3639f860: eaffffa0     	b	0x3639f6e8 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x148> @ imm = #-0x180
3639f864: e3730001     	cmn	r3, #1
3639f868: 0affffd4     	beq	0x3639f7c0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x220> @ imm = #-0xb0
3639f86c: e1903f9f     	ldrex	r3, [r0]
3639f870: e2433001     	sub	r3, r3, #1
3639f874: e1802f93     	strex	r2, r3, [r0]
3639f878: e3320000     	teq	r2, #0
3639f87c: 1afffffa     	bne	0x3639f86c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x2cc> @ imm = #-0x18
3639f880: e3530000     	cmp	r3, #0
3639f884: 1affffcd     	bne	0x3639f7c0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x220> @ imm = #-0xcc
3639f888: e59d0024     	ldr	r0, [sp, #0x24]
3639f88c: eaffffc8     	b	0x3639f7b4 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x214> @ imm = #-0xe0
3639f890: e3720001     	cmn	r2, #1
3639f894: 0affffea     	beq	0x3639f844 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x2a4> @ imm = #-0x58
3639f898: e1902f9f     	ldrex	r2, [r0]
3639f89c: e2422001     	sub	r2, r2, #1
3639f8a0: e1801f92     	strex	r1, r2, [r0]
3639f8a4: e3310000     	teq	r1, #0
3639f8a8: 1afffffa     	bne	0x3639f898 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x2f8> @ imm = #-0x18
3639f8ac: e3520000     	cmp	r2, #0
3639f8b0: 1affffe3     	bne	0x3639f844 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x2a4> @ imm = #-0x74
3639f8b4: e59d002c     	ldr	r0, [sp, #0x2c]
3639f8b8: eaffffdc     	b	0x3639f830 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x290> @ imm = #-0x90
3639f8bc: e5d2300b     	ldrb	r3, [r2, #0xb]
3639f8c0: e1b033a3     	lsrs	r3, r3, #7
3639f8c4: 0a000026     	beq	0x3639f964 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x3c4> @ imm = #0x98
3639f8c8: e5922008     	ldr	r2, [r2, #0x8]
3639f8cc: e3a00004     	mov	r0, #4
3639f8d0: e1a03001     	mov	r3, r1
3639f8d4: e1a01000     	mov	r1, r0
3639f8d8: e3c22102     	bic	r2, r2, #-2147483648
3639f8dc: ebff1129     	bl	0x36363d88 <_ZN10QArrayData8allocateEjjj6QFlagsINS_16AllocationOptionEE@plt> @ imm = #-0x3bb5c
3639f8e0: e5d0300b     	ldrb	r3, [r0, #0xb]
3639f8e4: e1a04000     	mov	r4, r0
3639f8e8: e3833080     	orr	r3, r3, #128
3639f8ec: e5c0300b     	strb	r3, [r0, #0xb]
3639f8f0: e5943008     	ldr	r3, [r4, #0x8]
3639f8f4: e7fe3053     	ubfx	r3, r3, #0x0, #0x1f
3639f8f8: e3530000     	cmp	r3, #0
3639f8fc: 1a000021     	bne	0x3639f988 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x3e8> @ imm = #0x84
3639f900: e5941000     	ldr	r1, [r4]
3639f904: e3510000     	cmp	r1, #0
3639f908: 0affff3f     	beq	0x3639f60c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x6c> @ imm = #-0x304
3639f90c: e3710001     	cmn	r1, #1
3639f910: 0affff41     	beq	0x3639f61c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x7c> @ imm = #-0x2fc
3639f914: e1943f9f     	ldrex	r3, [r4]
3639f918: e2433001     	sub	r3, r3, #1
3639f91c: e1842f93     	strex	r2, r3, [r4]
3639f920: e3320000     	teq	r2, #0
3639f924: 1afffffa     	bne	0x3639f914 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x374> @ imm = #-0x18
3639f928: e3530000     	cmp	r3, #0
3639f92c: 0affff36     	beq	0x3639f60c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x6c> @ imm = #-0x328
3639f930: e5953000     	ldr	r3, [r5]
3639f934: e3530000     	cmp	r3, #0
3639f938: 0affff3a     	beq	0x3639f628 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x88> @ imm = #-0x318
3639f93c: e3730001     	cmn	r3, #1
3639f940: 0affff3c     	beq	0x3639f638 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x98> @ imm = #-0x310
3639f944: e1953f9f     	ldrex	r3, [r5]
3639f948: e2433001     	sub	r3, r3, #1
3639f94c: e1852f93     	strex	r2, r3, [r5]
3639f950: e3320000     	teq	r2, #0
3639f954: 1afffffa     	bne	0x3639f944 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x3a4> @ imm = #-0x18
3639f958: e3530000     	cmp	r3, #0
3639f95c: 1affff35     	bne	0x3639f638 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x98> @ imm = #-0x32c
3639f960: eaffff30     	b	0x3639f628 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x88> @ imm = #-0x340
3639f964: e3a00004     	mov	r0, #4
3639f968: e5922004     	ldr	r2, [r2, #0x4]
3639f96c: e1a01000     	mov	r1, r0
3639f970: ebff1104     	bl	0x36363d88 <_ZN10QArrayData8allocateEjjj6QFlagsINS_16AllocationOptionEE@plt> @ imm = #-0x3bbf0
3639f974: e1a04000     	mov	r4, r0
3639f978: e5943008     	ldr	r3, [r4, #0x8]
3639f97c: e7fe3053     	ubfx	r3, r3, #0x0, #0x1f
3639f980: e3530000     	cmp	r3, #0
3639f984: 0affffdd     	beq	0x3639f900 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x360> @ imm = #-0x8c
3639f988: e59a3000     	ldr	r3, [r10]
3639f98c: e594000c     	ldr	r0, [r4, #0xc]
3639f990: e5932004     	ldr	r2, [r3, #0x4]
3639f994: e0840000     	add	r0, r4, r0
3639f998: e593100c     	ldr	r1, [r3, #0xc]
3639f99c: e1a02102     	lsl	r2, r2, #2
3639f9a0: e0831001     	add	r1, r3, r1
3639f9a4: ebff109d     	bl	0x36363c20 <memcpy@plt> @ imm = #-0x3bd8c
3639f9a8: e59a3000     	ldr	r3, [r10]
3639f9ac: e5941000     	ldr	r1, [r4]
3639f9b0: e5933004     	ldr	r3, [r3, #0x4]
3639f9b4: e5843004     	str	r3, [r4, #0x4]
3639f9b8: eaffff11     	b	0x3639f604 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x64> @ imm = #-0x3bc
3639f9bc: e5943000     	ldr	r3, [r4]
3639f9c0: e593200c     	ldr	r2, [r3, #0xc]
3639f9c4: e5931004     	ldr	r1, [r3, #0x4]
3639f9c8: e0935002     	adds	r5, r3, r2
3639f9cc: 0a00010d     	beq	0x3639fe08 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x868> @ imm = #0x434
3639f9d0: e3510000     	cmp	r1, #0
3639f9d4: 0a000058     	beq	0x3639fb3c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x59c> @ imm = #0x160
3639f9d8: e7d34002     	ldrb	r4, [r3, r2]
3639f9dc: e3540000     	cmp	r4, #0
3639f9e0: 0a000056     	beq	0x3639fb40 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x5a0> @ imm = #0x158
3639f9e4: e3a03000     	mov	r3, #0
3639f9e8: e2833001     	add	r3, r3, #1
3639f9ec: e1510003     	cmp	r1, r3
3639f9f0: 1a000054     	bne	0x3639fb48 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x5a8> @ imm = #0x150
3639f9f4: e1a04001     	mov	r4, r1
3639f9f8: e281101c     	add	r1, r1, #28
3639f9fc: e3a02000     	mov	r2, #0
3639fa00: e59d0014     	ldr	r0, [sp, #0x14]
3639fa04: ebff0e06     	bl	0x36363224 <_ZN7QStringC1EiN2Qt14InitializationE@plt> @ imm = #-0x3c7e8
3639fa08: e59d302c     	ldr	r3, [sp, #0x2c]
3639fa0c: e59f0444     	ldr	r0, [pc, #0x444]        @ 0x3639fe58 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8b8>
3639fa10: e3a0101c     	mov	r1, #28
3639fa14: e593600c     	ldr	r6, [r3, #0xc]
3639fa18: e08f0000     	add	r0, pc, r0
3639fa1c: e0836006     	add	r6, r3, r6
3639fa20: e1a02006     	mov	r2, r6
3639fa24: ebff0a5c     	bl	0x3636239c <_ZN21QAbstractConcatenable14appendLatin1ToEPKciP5QChar@plt> @ imm = #-0x3d690
3639fa28: e1a00005     	mov	r0, r5
3639fa2c: e1a01004     	mov	r1, r4
3639fa30: e2862038     	add	r2, r6, #56
3639fa34: ebff0a58     	bl	0x3636239c <_ZN21QAbstractConcatenable14appendLatin1ToEPKciP5QChar@plt> @ imm = #-0x3d6a0
3639fa38: e59d301c     	ldr	r3, [sp, #0x1c]
3639fa3c: e5930000     	ldr	r0, [r3]
3639fa40: e5903000     	ldr	r3, [r0]
3639fa44: e59d202c     	ldr	r2, [sp, #0x2c]
3639fa48: e59d101c     	ldr	r1, [sp, #0x1c]
3639fa4c: e3530000     	cmp	r3, #0
3639fa50: e58d002c     	str	r0, [sp, #0x2c]
3639fa54: e5812000     	str	r2, [r1]
3639fa58: 1a00002c     	bne	0x3639fb10 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x570> @ imm = #0xb0
3639fa5c: e3a01002     	mov	r1, #2
3639fa60: e3a02004     	mov	r2, #4
3639fa64: ebff0cc2     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3ccf8
3639fa68: e3e00000     	mvn	r0, #0
3639fa6c: e28dd034     	add	sp, sp, #52
3639fa70: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
3639fa74: e5943000     	ldr	r3, [r4]
3639fa78: e593200c     	ldr	r2, [r3, #0xc]
3639fa7c: e5931004     	ldr	r1, [r3, #0x4]
3639fa80: e0935002     	adds	r5, r3, r2
3639fa84: 0a0000e4     	beq	0x3639fe1c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x87c> @ imm = #0x390
3639fa88: e3510000     	cmp	r1, #0
3639fa8c: 0a000033     	beq	0x3639fb60 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x5c0> @ imm = #0xcc
3639fa90: e7d34002     	ldrb	r4, [r3, r2]
3639fa94: e3540000     	cmp	r4, #0
3639fa98: 0a000031     	beq	0x3639fb64 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x5c4> @ imm = #0xc4
3639fa9c: e1a03000     	mov	r3, r0
3639faa0: e2833001     	add	r3, r3, #1
3639faa4: e1510003     	cmp	r1, r3
3639faa8: 1a00002f     	bne	0x3639fb6c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x5cc> @ imm = #0xbc
3639faac: e1a04001     	mov	r4, r1
3639fab0: e2811050     	add	r1, r1, #80
3639fab4: e3a02000     	mov	r2, #0
3639fab8: e59d0014     	ldr	r0, [sp, #0x14]
3639fabc: ebff0dd8     	bl	0x36363224 <_ZN7QStringC1EiN2Qt14InitializationE@plt> @ imm = #-0x3c8a0
3639fac0: e59d302c     	ldr	r3, [sp, #0x2c]
3639fac4: e59f0390     	ldr	r0, [pc, #0x390]        @ 0x3639fe5c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8bc>
3639fac8: e3a01050     	mov	r1, #80
3639facc: e593600c     	ldr	r6, [r3, #0xc]
3639fad0: e08f0000     	add	r0, pc, r0
3639fad4: e0836006     	add	r6, r3, r6
3639fad8: e1a02006     	mov	r2, r6
3639fadc: ebff0a2e     	bl	0x3636239c <_ZN21QAbstractConcatenable14appendLatin1ToEPKciP5QChar@plt> @ imm = #-0x3d748
3639fae0: e28620a0     	add	r2, r6, #160
3639fae4: e1a00005     	mov	r0, r5
3639fae8: e1a01004     	mov	r1, r4
3639faec: ebff0a2a     	bl	0x3636239c <_ZN21QAbstractConcatenable14appendLatin1ToEPKciP5QChar@plt> @ imm = #-0x3d758
3639faf0: e59d101c     	ldr	r1, [sp, #0x1c]
3639faf4: e59d202c     	ldr	r2, [sp, #0x2c]
3639faf8: e5910000     	ldr	r0, [r1]
3639fafc: e5903000     	ldr	r3, [r0]
3639fb00: e58d002c     	str	r0, [sp, #0x2c]
3639fb04: e3530000     	cmp	r3, #0
3639fb08: e5812000     	str	r2, [r1]
3639fb0c: 0affffd2     	beq	0x3639fa5c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4bc> @ imm = #-0xb8
3639fb10: e3730001     	cmn	r3, #1
3639fb14: 0affffd3     	beq	0x3639fa68 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4c8> @ imm = #-0xb4
3639fb18: e1903f9f     	ldrex	r3, [r0]
3639fb1c: e2433001     	sub	r3, r3, #1
3639fb20: e1802f93     	strex	r2, r3, [r0]
3639fb24: e3320000     	teq	r2, #0
3639fb28: 1afffffa     	bne	0x3639fb18 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x578> @ imm = #-0x18
3639fb2c: e3530000     	cmp	r3, #0
3639fb30: 1affffcc     	bne	0x3639fa68 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4c8> @ imm = #-0xd0
3639fb34: e59d002c     	ldr	r0, [sp, #0x2c]
3639fb38: eaffffc7     	b	0x3639fa5c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4bc> @ imm = #-0xe4
3639fb3c: e1a04001     	mov	r4, r1
3639fb40: e3a0101c     	mov	r1, #28
3639fb44: eaffffac     	b	0x3639f9fc <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x45c> @ imm = #-0x150
3639fb48: e7d52003     	ldrb	r2, [r5, r3]
3639fb4c: e3520000     	cmp	r2, #0
3639fb50: 1affffa4     	bne	0x3639f9e8 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x448> @ imm = #-0x170
3639fb54: e1a04003     	mov	r4, r3
3639fb58: e283101c     	add	r1, r3, #28
3639fb5c: eaffffa6     	b	0x3639f9fc <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x45c> @ imm = #-0x168
3639fb60: e1a04001     	mov	r4, r1
3639fb64: e3a01050     	mov	r1, #80
3639fb68: eaffffd1     	b	0x3639fab4 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x514> @ imm = #-0xbc
3639fb6c: e7d52003     	ldrb	r2, [r5, r3]
3639fb70: e3520000     	cmp	r2, #0
3639fb74: 1affffc9     	bne	0x3639faa0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x500> @ imm = #-0xdc
3639fb78: e1a04003     	mov	r4, r3
3639fb7c: e2831050     	add	r1, r3, #80
3639fb80: eaffffcb     	b	0x3639fab4 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x514> @ imm = #-0xd4
3639fb84: e5943000     	ldr	r3, [r4]
3639fb88: e593200c     	ldr	r2, [r3, #0xc]
3639fb8c: e5931004     	ldr	r1, [r3, #0x4]
3639fb90: e0934002     	adds	r4, r3, r2
3639fb94: 0a00001b     	beq	0x3639fc08 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x668> @ imm = #0x6c
3639fb98: e3510000     	cmp	r1, #0
3639fb9c: 0a000019     	beq	0x3639fc08 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x668> @ imm = #0x64
3639fba0: e7d33002     	ldrb	r3, [r3, r2]
3639fba4: e3530000     	cmp	r3, #0
3639fba8: 0a000016     	beq	0x3639fc08 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x668> @ imm = #0x58
3639fbac: e2888001     	add	r8, r8, #1
3639fbb0: e1510008     	cmp	r1, r8
3639fbb4: 1a000015     	bne	0x3639fc10 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x670> @ imm = #0x54
3639fbb8: e1a08001     	mov	r8, r1
3639fbbc: e288102b     	add	r1, r8, #43
3639fbc0: e3a02000     	mov	r2, #0
3639fbc4: e59d0014     	ldr	r0, [sp, #0x14]
3639fbc8: ebff0d95     	bl	0x36363224 <_ZN7QStringC1EiN2Qt14InitializationE@plt> @ imm = #-0x3c9ac
3639fbcc: e59d302c     	ldr	r3, [sp, #0x2c]
3639fbd0: e59f0288     	ldr	r0, [pc, #0x288]        @ 0x3639fe60 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8c0>
3639fbd4: e3a0102b     	mov	r1, #43
3639fbd8: e593500c     	ldr	r5, [r3, #0xc]
3639fbdc: e08f0000     	add	r0, pc, r0
3639fbe0: e0835005     	add	r5, r3, r5
3639fbe4: e1a02005     	mov	r2, r5
3639fbe8: ebff09eb     	bl	0x3636239c <_ZN21QAbstractConcatenable14appendLatin1ToEPKciP5QChar@plt> @ imm = #-0x3d854
3639fbec: e1a00004     	mov	r0, r4
3639fbf0: e2852056     	add	r2, r5, #86
3639fbf4: e1a01008     	mov	r1, r8
3639fbf8: ebff09e7     	bl	0x3636239c <_ZN21QAbstractConcatenable14appendLatin1ToEPKciP5QChar@plt> @ imm = #-0x3d864
3639fbfc: e59d201c     	ldr	r2, [sp, #0x1c]
3639fc00: e5920000     	ldr	r0, [r2]
3639fc04: eaffff8d     	b	0x3639fa40 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4a0> @ imm = #-0x1cc
3639fc08: e3a0102b     	mov	r1, #43
3639fc0c: eaffffeb     	b	0x3639fbc0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x620> @ imm = #-0x54
3639fc10: e7d43008     	ldrb	r3, [r4, r8]
3639fc14: e3530000     	cmp	r3, #0
3639fc18: 1affffe3     	bne	0x3639fbac <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x60c> @ imm = #-0x74
3639fc1c: eaffffe6     	b	0x3639fbbc <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x61c> @ imm = #-0x68
3639fc20: e5942000     	ldr	r2, [r4]
3639fc24: e592000c     	ldr	r0, [r2, #0xc]
3639fc28: e5921004     	ldr	r1, [r2, #0x4]
3639fc2c: e0925000     	adds	r5, r2, r0
3639fc30: 0a00007f     	beq	0x3639fe34 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x894> @ imm = #0x1fc
3639fc34: e3510000     	cmp	r1, #0
3639fc38: 0a00005c     	beq	0x3639fdb0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x810> @ imm = #0x170
3639fc3c: e7d24000     	ldrb	r4, [r2, r0]
3639fc40: e3540000     	cmp	r4, #0
3639fc44: 0a00005a     	beq	0x3639fdb4 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x814> @ imm = #0x168
3639fc48: e2833001     	add	r3, r3, #1
3639fc4c: e1510003     	cmp	r1, r3
3639fc50: 1a000059     	bne	0x3639fdbc <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x81c> @ imm = #0x164
3639fc54: e1a04001     	mov	r4, r1
3639fc58: e281102c     	add	r1, r1, #44
3639fc5c: e3a02000     	mov	r2, #0
3639fc60: e59d0014     	ldr	r0, [sp, #0x14]
3639fc64: ebff0d6e     	bl	0x36363224 <_ZN7QStringC1EiN2Qt14InitializationE@plt> @ imm = #-0x3ca48
3639fc68: e59d302c     	ldr	r3, [sp, #0x2c]
3639fc6c: e59f01f0     	ldr	r0, [pc, #0x1f0]        @ 0x3639fe64 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8c4>
3639fc70: e3a0102c     	mov	r1, #44
3639fc74: e593600c     	ldr	r6, [r3, #0xc]
3639fc78: e08f0000     	add	r0, pc, r0
3639fc7c: e0836006     	add	r6, r3, r6
3639fc80: e1a02006     	mov	r2, r6
3639fc84: ebff09c4     	bl	0x3636239c <_ZN21QAbstractConcatenable14appendLatin1ToEPKciP5QChar@plt> @ imm = #-0x3d8f0
3639fc88: e1a00005     	mov	r0, r5
3639fc8c: e1a01004     	mov	r1, r4
3639fc90: e2862058     	add	r2, r6, #88
3639fc94: ebff09c0     	bl	0x3636239c <_ZN21QAbstractConcatenable14appendLatin1ToEPKciP5QChar@plt> @ imm = #-0x3d900
3639fc98: e59d201c     	ldr	r2, [sp, #0x1c]
3639fc9c: e59d102c     	ldr	r1, [sp, #0x2c]
3639fca0: e59d001c     	ldr	r0, [sp, #0x1c]
3639fca4: e5923000     	ldr	r3, [r2]
3639fca8: e5932000     	ldr	r2, [r3]
3639fcac: e58d302c     	str	r3, [sp, #0x2c]
3639fcb0: e3520000     	cmp	r2, #0
3639fcb4: e5801000     	str	r1, [r0]
3639fcb8: 0a000050     	beq	0x3639fe00 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x860> @ imm = #0x140
3639fcbc: e3720001     	cmn	r2, #1
3639fcc0: 0a00000a     	beq	0x3639fcf0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x750> @ imm = #0x28
3639fcc4: e1932f9f     	ldrex	r2, [r3]
3639fcc8: e2422001     	sub	r2, r2, #1
3639fccc: e1831f92     	strex	r1, r2, [r3]
3639fcd0: e3310000     	teq	r1, #0
3639fcd4: 1afffffa     	bne	0x3639fcc4 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x724> @ imm = #-0x18
3639fcd8: e3520000     	cmp	r2, #0
3639fcdc: 1a000003     	bne	0x3639fcf0 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x750> @ imm = #0xc
3639fce0: e59d002c     	ldr	r0, [sp, #0x2c]
3639fce4: e3a01002     	mov	r1, #2
3639fce8: e3a02004     	mov	r2, #4
3639fcec: ebff0c20     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3cf80
3639fcf0: e59d0024     	ldr	r0, [sp, #0x24]
3639fcf4: e5903000     	ldr	r3, [r0]
3639fcf8: e3530000     	cmp	r3, #0
3639fcfc: 1a000034     	bne	0x3639fdd4 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x834> @ imm = #0xd0
3639fd00: e3a01001     	mov	r1, #1
3639fd04: e3a02004     	mov	r2, #4
3639fd08: ebff0c19     	bl	0x36362d74 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3cf9c
3639fd0c: eaffff55     	b	0x3639fa68 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4c8> @ imm = #-0x2ac
3639fd10: e5943000     	ldr	r3, [r4]
3639fd14: e593200c     	ldr	r2, [r3, #0xc]
3639fd18: e5931004     	ldr	r1, [r3, #0x4]
3639fd1c: e0935002     	adds	r5, r3, r2
3639fd20: 0a000040     	beq	0x3639fe28 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x888> @ imm = #0x100
3639fd24: e3510000     	cmp	r1, #0
3639fd28: 0a000017     	beq	0x3639fd8c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x7ec> @ imm = #0x5c
3639fd2c: e7d34002     	ldrb	r4, [r3, r2]
3639fd30: e3540000     	cmp	r4, #0
3639fd34: 0a000015     	beq	0x3639fd90 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x7f0> @ imm = #0x54
3639fd38: e1a03000     	mov	r3, r0
3639fd3c: e2833001     	add	r3, r3, #1
3639fd40: e1510003     	cmp	r1, r3
3639fd44: 1a000013     	bne	0x3639fd98 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x7f8> @ imm = #0x4c
3639fd48: e1a04001     	mov	r4, r1
3639fd4c: e2811033     	add	r1, r1, #51
3639fd50: e3a02000     	mov	r2, #0
3639fd54: e59d0014     	ldr	r0, [sp, #0x14]
3639fd58: ebff0d31     	bl	0x36363224 <_ZN7QStringC1EiN2Qt14InitializationE@plt> @ imm = #-0x3cb3c
3639fd5c: e59d302c     	ldr	r3, [sp, #0x2c]
3639fd60: e59f0100     	ldr	r0, [pc, #0x100]        @ 0x3639fe68 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x8c8>
3639fd64: e3a01033     	mov	r1, #51
3639fd68: e593600c     	ldr	r6, [r3, #0xc]
3639fd6c: e08f0000     	add	r0, pc, r0
3639fd70: e0836006     	add	r6, r3, r6
3639fd74: e1a02006     	mov	r2, r6
3639fd78: ebff0987     	bl	0x3636239c <_ZN21QAbstractConcatenable14appendLatin1ToEPKciP5QChar@plt> @ imm = #-0x3d9e4
3639fd7c: e1a00005     	mov	r0, r5
3639fd80: e1a01004     	mov	r1, r4
3639fd84: e2862066     	add	r2, r6, #102
3639fd88: eaffff57     	b	0x3639faec <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x54c> @ imm = #-0x2a4
3639fd8c: e1a04001     	mov	r4, r1
3639fd90: e3a01033     	mov	r1, #51
3639fd94: eaffffed     	b	0x3639fd50 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x7b0> @ imm = #-0x4c
3639fd98: e7d52003     	ldrb	r2, [r5, r3]
3639fd9c: e3520000     	cmp	r2, #0
3639fda0: 1affffe5     	bne	0x3639fd3c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x79c> @ imm = #-0x6c
3639fda4: e1a04003     	mov	r4, r3
3639fda8: e2831033     	add	r1, r3, #51
3639fdac: eaffffe7     	b	0x3639fd50 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x7b0> @ imm = #-0x64
3639fdb0: e1a04001     	mov	r4, r1
3639fdb4: e3a0102c     	mov	r1, #44
3639fdb8: eaffffa7     	b	0x3639fc5c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x6bc> @ imm = #-0x164
3639fdbc: e7d52003     	ldrb	r2, [r5, r3]
3639fdc0: e3520000     	cmp	r2, #0
3639fdc4: 1affff9f     	bne	0x3639fc48 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x6a8> @ imm = #-0x184
3639fdc8: e1a04003     	mov	r4, r3
3639fdcc: e283102c     	add	r1, r3, #44
3639fdd0: eaffffa1     	b	0x3639fc5c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x6bc> @ imm = #-0x17c
3639fdd4: e3730001     	cmn	r3, #1
3639fdd8: 0affff22     	beq	0x3639fa68 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4c8> @ imm = #-0x378
3639fddc: e1903f9f     	ldrex	r3, [r0]
3639fde0: e2433001     	sub	r3, r3, #1
3639fde4: e1802f93     	strex	r2, r3, [r0]
3639fde8: e3320000     	teq	r2, #0
3639fdec: 1afffffa     	bne	0x3639fddc <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x83c> @ imm = #-0x18
3639fdf0: e3530000     	cmp	r3, #0
3639fdf4: 1affff1b     	bne	0x3639fa68 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4c8> @ imm = #-0x394
3639fdf8: e59d0024     	ldr	r0, [sp, #0x24]
3639fdfc: eaffffbf     	b	0x3639fd00 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x760> @ imm = #-0x104
3639fe00: e1a00003     	mov	r0, r3
3639fe04: eaffffb6     	b	0x3639fce4 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x744> @ imm = #-0x128
3639fe08: e3a0101c     	mov	r1, #28
3639fe0c: e1a04005     	mov	r4, r5
3639fe10: eafffef9     	b	0x3639f9fc <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x45c> @ imm = #-0x41c
3639fe14: e1a00008     	mov	r0, r8
3639fe18: eaffff13     	b	0x3639fa6c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x4cc> @ imm = #-0x3b4
3639fe1c: e3a01050     	mov	r1, #80
3639fe20: e1a04005     	mov	r4, r5
3639fe24: eaffff22     	b	0x3639fab4 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x514> @ imm = #-0x378
3639fe28: e3a01033     	mov	r1, #51
3639fe2c: e1a04005     	mov	r4, r5
3639fe30: eaffffc6     	b	0x3639fd50 <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x7b0> @ imm = #-0xe8
3639fe34: e3a0102c     	mov	r1, #44
3639fe38: e1a04005     	mov	r4, r5
3639fe3c: eaffff86     	b	0x3639fc5c <_Z24qDBusParametersForMethodRK5QListI10QByteArrayER7QVectorIiER7QString+0x6bc> @ imm = #-0x1e8
3639fe40: 0002bcf8     	strdeq	r11, r12, [r2], -r8
3639fe44: 00001020     	andeq	r1, r0, r0, lsr #32
3639fe48: 0001bcc4     	andeq	r11, r1, r4, asr #25
3639fe4c: 00000e70     	andeq	r0, r0, r0, ror lr
3639fe50: 00001014     	andeq	r1, r0, r4, lsl r0
3639fe54: 0000108c     	andeq	r1, r0, r12, lsl #1
3639fe58: 0001e440     	andeq	lr, r1, r0, asr #8
3639fe5c: 0001e3d8     	ldrdeq	lr, pc, [r1], -r8
3639fe60: 0001e320     	andeq	lr, r1, r0, lsr #6
3639fe64: 0001e200     	andeq	lr, r1, r0, lsl #4
3639fe68: 0001e1bc     	strheq	lr, [r1], -r12
