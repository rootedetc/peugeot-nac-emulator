
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

0001dfb8 <_Z41registerApplicationManagementServiceTypesv>:
   1dfb8: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
   1dfbc: e24dd00c     	sub	sp, sp, #12
   1dfc0: e59f4468     	ldr	r4, [pc, #0x468]        @ 0x1e430 <_Z41registerApplicationManagementServiceTypesv+0x478>
   1dfc4: e59f3468     	ldr	r3, [pc, #0x468]        @ 0x1e434 <_Z41registerApplicationManagementServiceTypesv+0x47c>
   1dfc8: e1a0000d     	mov	r0, sp
   1dfcc: e08f4004     	add	r4, pc, r4
   1dfd0: e59f1460     	ldr	r1, [pc, #0x460]        @ 0x1e438 <_Z41registerApplicationManagementServiceTypesv+0x480>
   1dfd4: e7946003     	ldr	r6, [r4, r3]
   1dfd8: e08f1001     	add	r1, pc, r1
   1dfdc: e5962000     	ldr	r2, [r6]
   1dfe0: e58d2004     	str	r2, [sp, #0x4]
   1dfe4: ebffd2b8     	bl	0x12acc <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0xb520
   1dfe8: e1a0000d     	mov	r0, sp
   1dfec: e3a01000     	mov	r1, #0
   1dff0: e3a02001     	mov	r2, #1
   1dff4: ebffd26c     	bl	0x129ac <_Z27qRegisterNormalizedMetaTypeI5QListIyEEiRK10QByteArrayPT_N9QtPrivate21MetaTypeDefinedHelperIS5_Xaasr12QMetaTypeId2IS5_E7DefinedntsrSA_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xb650
   1dff8: e59d0000     	ldr	r0, [sp]
   1dffc: e5905000     	ldr	r5, [r0]
   1e000: e3550000     	cmp	r5, #0
   1e004: 1a00004d     	bne	0x1e140 <_Z41registerApplicationManagementServiceTypesv+0x188> @ imm = #0x134
   1e008: e3a01001     	mov	r1, #1
   1e00c: e3a02004     	mov	r2, #4
   1e010: ebffd082     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xbdf8
   1e014: e59f0420     	ldr	r0, [pc, #0x420]        @ 0x1e43c <_Z41registerApplicationManagementServiceTypesv+0x484>
   1e018: e7945000     	ldr	r5, [r4, r0]
   1e01c: e5950000     	ldr	r0, [r5]
   1e020: e3500000     	cmp	r0, #0
   1e024: 0a00008c     	beq	0x1e25c <_Z41registerApplicationManagementServiceTypesv+0x2a4> @ imm = #0x230
   1e028: e59f2410     	ldr	r2, [pc, #0x410]        @ 0x1e440 <_Z41registerApplicationManagementServiceTypesv+0x488>
   1e02c: e59f7410     	ldr	r7, [pc, #0x410]        @ 0x1e444 <_Z41registerApplicationManagementServiceTypesv+0x48c>
   1e030: e7941002     	ldr	r1, [r4, r2]
   1e034: e7942007     	ldr	r2, [r4, r7]
   1e038: ebffcf07     	bl	0x11c5c <_ZN13QDBusMetaType25registerMarshallOperatorsEiPFvR13QDBusArgumentPKvEPFvRKS0_PvE@plt> @ imm = #-0xc3e4
   1e03c: e59fc404     	ldr	r12, [pc, #0x404]       @ 0x1e448 <_Z41registerApplicationManagementServiceTypesv+0x490>
   1e040: e1a0000d     	mov	r0, sp
   1e044: e08f100c     	add	r1, pc, r12
   1e048: ebffd29f     	bl	0x12acc <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0xb584
   1e04c: e1a0000d     	mov	r0, sp
   1e050: e3a01000     	mov	r1, #0
   1e054: e3a02001     	mov	r2, #1
   1e058: ebffd343     	bl	0x12d6c <_Z27qRegisterNormalizedMetaTypeI5QListIiEEiRK10QByteArrayPT_N9QtPrivate21MetaTypeDefinedHelperIS5_Xaasr12QMetaTypeId2IS5_E7DefinedntsrSA_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xb2f4
   1e05c: e59d0000     	ldr	r0, [sp]
   1e060: e590e000     	ldr	lr, [r0]
   1e064: e35e0000     	cmp	lr, #0
   1e068: 1a000029     	bne	0x1e114 <_Z41registerApplicationManagementServiceTypesv+0x15c> @ imm = #0xa4
   1e06c: e3a01001     	mov	r1, #1
   1e070: e3a02004     	mov	r2, #4
   1e074: ebffd069     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xbe5c
   1e078: e59f03cc     	ldr	r0, [pc, #0x3cc]        @ 0x1e44c <_Z41registerApplicationManagementServiceTypesv+0x494>
   1e07c: e7947000     	ldr	r7, [r4, r0]
   1e080: e5970000     	ldr	r0, [r7]
   1e084: e3500000     	cmp	r0, #0
   1e088: 0a000037     	beq	0x1e16c <_Z41registerApplicationManagementServiceTypesv+0x1b4> @ imm = #0xdc
   1e08c: e59fe3bc     	ldr	lr, [pc, #0x3bc]        @ 0x1e450 <_Z41registerApplicationManagementServiceTypesv+0x498>
   1e090: e59f33bc     	ldr	r3, [pc, #0x3bc]        @ 0x1e454 <_Z41registerApplicationManagementServiceTypesv+0x49c>
   1e094: e794100e     	ldr	r1, [r4, lr]
   1e098: e7942003     	ldr	r2, [r4, r3]
   1e09c: ebffceee     	bl	0x11c5c <_ZN13QDBusMetaType25registerMarshallOperatorsEiPFvR13QDBusArgumentPKvEPFvRKS0_PvE@plt> @ imm = #-0xc448
   1e0a0: e59f03b0     	ldr	r0, [pc, #0x3b0]        @ 0x1e458 <_Z41registerApplicationManagementServiceTypesv+0x4a0>
   1e0a4: e3a01000     	mov	r1, #0
   1e0a8: e3a02001     	mov	r2, #1
   1e0ac: e08f0000     	add	r0, pc, r0
   1e0b0: ebffcf28     	bl	0x11d58 <_Z17qRegisterMetaTypeIN29NApplicationManagementService35EApplicationManagementServiceErrorsEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xc360
   1e0b4: e59f13a0     	ldr	r1, [pc, #0x3a0]        @ 0x1e45c <_Z41registerApplicationManagementServiceTypesv+0x4a4>
   1e0b8: e7948001     	ldr	r8, [r4, r1]
   1e0bc: e5980000     	ldr	r0, [r8]
   1e0c0: f57ff05f     	dmb	sy
   1e0c4: e3500000     	cmp	r0, #0
   1e0c8: 1a000006     	bne	0x1e0e8 <_Z41registerApplicationManagementServiceTypesv+0x130> @ imm = #0x18
   1e0cc: e59fc38c     	ldr	r12, [pc, #0x38c]       @ 0x1e460 <_Z41registerApplicationManagementServiceTypesv+0x4a8>
   1e0d0: e3e01000     	mvn	r1, #0
   1e0d4: e3a02001     	mov	r2, #1
   1e0d8: e08f000c     	add	r0, pc, r12
   1e0dc: ebffcf1d     	bl	0x11d58 <_Z17qRegisterMetaTypeIN29NApplicationManagementService35EApplicationManagementServiceErrorsEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xc38c
   1e0e0: f57ff05f     	dmb	sy
   1e0e4: e5880000     	str	r0, [r8]
   1e0e8: e59f2374     	ldr	r2, [pc, #0x374]        @ 0x1e464 <_Z41registerApplicationManagementServiceTypesv+0x4ac>
   1e0ec: e59f9374     	ldr	r9, [pc, #0x374]        @ 0x1e468 <_Z41registerApplicationManagementServiceTypesv+0x4b0>
   1e0f0: e7941002     	ldr	r1, [r4, r2]
   1e0f4: e7942009     	ldr	r2, [r4, r9]
   1e0f8: ebffced7     	bl	0x11c5c <_ZN13QDBusMetaType25registerMarshallOperatorsEiPFvR13QDBusArgumentPKvEPFvRKS0_PvE@plt> @ imm = #-0xc4a4
   1e0fc: e59d4004     	ldr	r4, [sp, #0x4]
   1e100: e5966000     	ldr	r6, [r6]
   1e104: e1540006     	cmp	r4, r6
   1e108: 1a0000bb     	bne	0x1e3fc <_Z41registerApplicationManagementServiceTypesv+0x444> @ imm = #0x2ec
   1e10c: e28dd00c     	add	sp, sp, #12
   1e110: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
   1e114: e37e0001     	cmn	lr, #1
   1e118: 0affffd6     	beq	0x1e078 <_Z41registerApplicationManagementServiceTypesv+0xc0> @ imm = #-0xa8
   1e11c: e1903f9f     	ldrex	r3, [r0]
   1e120: e2433001     	sub	r3, r3, #1
   1e124: e1802f93     	strex	r2, r3, [r0]
   1e128: e3320000     	teq	r2, #0
   1e12c: 1afffffa     	bne	0x1e11c <_Z41registerApplicationManagementServiceTypesv+0x164> @ imm = #-0x18
   1e130: e3530000     	cmp	r3, #0
   1e134: 1affffcf     	bne	0x1e078 <_Z41registerApplicationManagementServiceTypesv+0xc0> @ imm = #-0xc4
   1e138: e59d0000     	ldr	r0, [sp]
   1e13c: eaffffca     	b	0x1e06c <_Z41registerApplicationManagementServiceTypesv+0xb4> @ imm = #-0xd8
   1e140: e3750001     	cmn	r5, #1
   1e144: 0affffb2     	beq	0x1e014 <_Z41registerApplicationManagementServiceTypesv+0x5c> @ imm = #-0x138
   1e148: e1907f9f     	ldrex	r7, [r0]
   1e14c: e2477001     	sub	r7, r7, #1
   1e150: e1802f97     	strex	r2, r7, [r0]
   1e154: e3320000     	teq	r2, #0
   1e158: 1afffffa     	bne	0x1e148 <_Z41registerApplicationManagementServiceTypesv+0x190> @ imm = #-0x18
   1e15c: e3570000     	cmp	r7, #0
   1e160: 1affffab     	bne	0x1e014 <_Z41registerApplicationManagementServiceTypesv+0x5c> @ imm = #-0x154
   1e164: e59d0000     	ldr	r0, [sp]
   1e168: eaffffa6     	b	0x1e008 <_Z41registerApplicationManagementServiceTypesv+0x50> @ imm = #-0x168
   1e16c: e3a00002     	mov	r0, #2
   1e170: ebffd156     	bl	0x126d0 <_ZN9QMetaType8typeNameEi@plt> @ imm = #-0xbaa8
   1e174: e2509000     	subs	r9, r0, #0
   1e178: 0a00009c     	beq	0x1e3f0 <_Z41registerApplicationManagementServiceTypesv+0x438> @ imm = #0x270
   1e17c: ebffd1fb     	bl	0x12970 <strlen@plt>    @ imm = #-0xb814
   1e180: e2801009     	add	r1, r0, #9
   1e184: e1a05000     	mov	r5, r0
   1e188: e59f82dc     	ldr	r8, [pc, #0x2dc]        @ 0x1e46c <_Z41registerApplicationManagementServiceTypesv+0x4b4>
   1e18c: e794c008     	ldr	r12, [r4, r8]
   1e190: e59c2000     	ldr	r2, [r12]
   1e194: e58dc000     	str	r12, [sp]
   1e198: e3520001     	cmp	r2, #1
   1e19c: 9a000087     	bls	0x1e3c0 <_Z41registerApplicationManagementServiceTypesv+0x408> @ imm = #0x21c
   1e1a0: e59cc004     	ldr	r12, [r12, #0x4]
   1e1a4: e3a02001     	mov	r2, #1
   1e1a8: e1a0000d     	mov	r0, sp
   1e1ac: e151000c     	cmp	r1, r12
   1e1b0: 31a0100c     	movlo	r1, r12
   1e1b4: e0811002     	add	r1, r1, r2
   1e1b8: ebffd2b2     	bl	0x12c88 <_ZN10QByteArray11reallocDataEj6QFlagsIN10QArrayData16AllocationOptionEE@plt> @ imm = #-0xb538
   1e1bc: e59f22ac     	ldr	r2, [pc, #0x2ac]        @ 0x1e470 <_Z41registerApplicationManagementServiceTypesv+0x4b8>
   1e1c0: e1a0000d     	mov	r0, sp
   1e1c4: e08f1002     	add	r1, pc, r2
   1e1c8: e3a02005     	mov	r2, #5
   1e1cc: ebffd1e1     	bl	0x12958 <_ZN10QByteArray6appendEPKci@plt> @ imm = #-0xb87c
   1e1d0: e3a0103c     	mov	r1, #60
   1e1d4: ebffcfc6     	bl	0x120f4 <_ZN10QByteArray6appendEc@plt> @ imm = #-0xc0e8
   1e1d8: e1a01009     	mov	r1, r9
   1e1dc: e1a02005     	mov	r2, r5
   1e1e0: ebffd1dc     	bl	0x12958 <_ZN10QByteArray6appendEPKci@plt> @ imm = #-0xb890
   1e1e4: e1a0000d     	mov	r0, sp
   1e1e8: e3a0103e     	mov	r1, #62
   1e1ec: ebffd098     	bl	0x12454 <_ZNK10QByteArray8endsWithEc@plt> @ imm = #-0xbda0
   1e1f0: e3500000     	cmp	r0, #0
   1e1f4: 1a000058     	bne	0x1e35c <_Z41registerApplicationManagementServiceTypesv+0x3a4> @ imm = #0x160
   1e1f8: e1a0000d     	mov	r0, sp
   1e1fc: e3a0103e     	mov	r1, #62
   1e200: ebffcfbb     	bl	0x120f4 <_ZN10QByteArray6appendEc@plt> @ imm = #-0xc114
   1e204: e1a0000d     	mov	r0, sp
   1e208: e3e01000     	mvn	r1, #0
   1e20c: e3a02001     	mov	r2, #1
   1e210: ebffd2d5     	bl	0x12d6c <_Z27qRegisterNormalizedMetaTypeI5QListIiEEiRK10QByteArrayPT_N9QtPrivate21MetaTypeDefinedHelperIS5_Xaasr12QMetaTypeId2IS5_E7DefinedntsrSA_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0xb4ac
   1e214: e1a09000     	mov	r9, r0
   1e218: f57ff05f     	dmb	sy
   1e21c: e59d0000     	ldr	r0, [sp]
   1e220: e5879000     	str	r9, [r7]
   1e224: e5907000     	ldr	r7, [r0]
   1e228: e3570000     	cmp	r7, #0
   1e22c: 0a00004f     	beq	0x1e370 <_Z41registerApplicationManagementServiceTypesv+0x3b8> @ imm = #0x13c
   1e230: e3770001     	cmn	r7, #1
   1e234: 0a000006     	beq	0x1e254 <_Z41registerApplicationManagementServiceTypesv+0x29c> @ imm = #0x18
   1e238: e1905f9f     	ldrex	r5, [r0]
   1e23c: e2455001     	sub	r5, r5, #1
   1e240: e1801f95     	strex	r1, r5, [r0]
   1e244: e3310000     	teq	r1, #0
   1e248: 1afffffa     	bne	0x1e238 <_Z41registerApplicationManagementServiceTypesv+0x280> @ imm = #-0x18
   1e24c: e3550000     	cmp	r5, #0
   1e250: 0a000045     	beq	0x1e36c <_Z41registerApplicationManagementServiceTypesv+0x3b4> @ imm = #0x114
   1e254: e1a00009     	mov	r0, r9
   1e258: eaffff8b     	b	0x1e08c <_Z41registerApplicationManagementServiceTypesv+0xd4> @ imm = #-0x1d4
   1e25c: e3a00005     	mov	r0, #5
   1e260: ebffd11a     	bl	0x126d0 <_ZN9QMetaType8typeNameEi@plt> @ imm = #-0xbb98
   1e264: e2509000     	subs	r9, r0, #0
   1e268: 0a00005d     	beq	0x1e3e4 <_Z41registerApplicationManagementServiceTypesv+0x42c> @ imm = #0x174
   1e26c: ebffd1bf     	bl	0x12970 <strlen@plt>    @ imm = #-0xb904
   1e270: e280c009     	add	r12, r0, #9
   1e274: e1a08000     	mov	r8, r0
