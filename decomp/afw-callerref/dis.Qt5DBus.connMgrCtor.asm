
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/libQt5DBus.so.5.5.0:	file format elf32-littlearm

Disassembly of section .text:

36364db4 <_ZN22QDBusConnectionManagerC2Ev>:
36364db4: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
36364db8: e3a01000     	mov	r1, #0
36364dbc: e24dd04c     	sub	sp, sp, #76
36364dc0: e59f51a0     	ldr	r5, [pc, #0x1a0]        @ 0x36364f68 <_ZN22QDBusConnectionManagerC2Ev+0x1b4>
36364dc4: e1a04000     	mov	r4, r0
36364dc8: ebfffaf8     	bl	0x363639b0 <_ZN13QDaemonThreadC2EP7QObject@plt> @ imm = #-0x1420
36364dcc: e59f3198     	ldr	r3, [pc, #0x198]        @ 0x36364f6c <_ZN22QDBusConnectionManagerC2Ev+0x1b8>
36364dd0: e08f5005     	add	r5, pc, r5
36364dd4: e1a00004     	mov	r0, r4
36364dd8: e3a01000     	mov	r1, #0
36364ddc: e1a06001     	mov	r6, r1
36364de0: e3a09001     	mov	r9, #1
36364de4: e7953003     	ldr	r3, [r5, r3]
36364de8: e3a08003     	mov	r8, #3
36364dec: e28d7040     	add	r7, sp, #64
36364df0: e2833008     	add	r3, r3, #8
36364df4: e4803008     	str	r3, [r0], #8
36364df8: ebfff609     	bl	0x36362624 <_ZN6QMutexC1ENS_13RecursionModeE@plt> @ imm = #-0x27dc
36364dfc: e59f316c     	ldr	r3, [pc, #0x16c]        @ 0x36364f70 <_ZN22QDBusConnectionManagerC2Ev+0x1bc>
36364e00: e1a01006     	mov	r1, r6
36364e04: e2840010     	add	r0, r4, #16
36364e08: e7953003     	ldr	r3, [r5, r3]
36364e0c: e584300c     	str	r3, [r4, #0xc]
36364e10: ebfff603     	bl	0x36362624 <_ZN6QMutexC1ENS_13RecursionModeE@plt> @ imm = #-0x27f4
36364e14: e1a01006     	mov	r1, r6
36364e18: e284001c     	add	r0, r4, #28
36364e1c: ebfff600     	bl	0x36362624 <_ZN6QMutexC1ENS_13RecursionModeE@plt> @ imm = #-0x2800
36364e20: e59f114c     	ldr	r1, [pc, #0x14c]        @ 0x36364f74 <_ZN22QDBusConnectionManagerC2Ev+0x1c0>
36364e24: e59f214c     	ldr	r2, [pc, #0x14c]        @ 0x36364f78 <_ZN22QDBusConnectionManagerC2Ev+0x1c4>
36364e28: e3a00010     	mov	r0, #16
36364e2c: e59f3148     	ldr	r3, [pc, #0x148]        @ 0x36364f7c <_ZN22QDBusConnectionManagerC2Ev+0x1c8>
36364e30: e7951001     	ldr	r1, [r5, r1]
36364e34: e5841020     	str	r1, [r4, #0x20]
36364e38: e7952002     	ldr	r2, [r5, r2]
36364e3c: e58d602c     	str	r6, [sp, #0x2c]
36364e40: e58d2028     	str	r2, [sp, #0x28]
36364e44: e7953003     	ldr	r3, [r5, r3]
36364e48: e58d6034     	str	r6, [sp, #0x34]
36364e4c: e58d3030     	str	r3, [sp, #0x30]
36364e50: ebfff446     	bl	0x36361f70 <_Znwj@plt>  @ imm = #-0x2ee8
36364e54: e59f3124     	ldr	r3, [pc, #0x124]        @ 0x36364f80 <_ZN22QDBusConnectionManagerC2Ev+0x1cc>
36364e58: e1a01004     	mov	r1, r4
36364e5c: e59d2034     	ldr	r2, [sp, #0x34]
36364e60: e59da030     	ldr	r10, [sp, #0x30]
36364e64: e59fe118     	ldr	lr, [pc, #0x118]        @ 0x36364f84 <_ZN22QDBusConnectionManagerC2Ev+0x1d0>
36364e68: e1a0c000     	mov	r12, r0
36364e6c: e1a00007     	mov	r0, r7
36364e70: e58c9000     	str	r9, [r12]
36364e74: e7953003     	ldr	r3, [r5, r3]
36364e78: e58c200c     	str	r2, [r12, #0xc]
36364e7c: e28d2028     	add	r2, sp, #40
36364e80: e98c0408     	stmib	r12, {r3, r10}
36364e84: e1a03004     	mov	r3, r4
36364e88: e58dc004     	str	r12, [sp, #0x4]
36364e8c: e28dc030     	add	r12, sp, #48
36364e90: e58d600c     	str	r6, [sp, #0xc]
36364e94: e28da024     	add	r10, sp, #36
36364e98: e58dc000     	str	r12, [sp]
36364e9c: e58d8008     	str	r8, [sp, #0x8]
36364ea0: e795c00e     	ldr	r12, [r5, lr]
36364ea4: e58dc010     	str	r12, [sp, #0x10]
36364ea8: e58dc01c     	str	r12, [sp, #0x1c]
36364eac: ebfff95a     	bl	0x3636341c <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x1a98
36364eb0: e1a00007     	mov	r0, r7
36364eb4: ebfffd81     	bl	0x363644c0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x9fc
36364eb8: e59f20c8     	ldr	r2, [pc, #0xc8]         @ 0x36364f88 <_ZN22QDBusConnectionManagerC2Ev+0x1d4>
36364ebc: e59f30c8     	ldr	r3, [pc, #0xc8]         @ 0x36364f8c <_ZN22QDBusConnectionManagerC2Ev+0x1d8>
36364ec0: e3a00010     	mov	r0, #16
36364ec4: e7952002     	ldr	r2, [r5, r2]
36364ec8: e58d603c     	str	r6, [sp, #0x3c]
36364ecc: e58d2038     	str	r2, [sp, #0x38]
36364ed0: e7953003     	ldr	r3, [r5, r3]
36364ed4: e58d6044     	str	r6, [sp, #0x44]
36364ed8: e58d3040     	str	r3, [sp, #0x40]
36364edc: ebfff423     	bl	0x36361f70 <_Znwj@plt>  @ imm = #-0x2f74
36364ee0: e59fe0a8     	ldr	lr, [pc, #0xa8]         @ 0x36364f90 <_ZN22QDBusConnectionManagerC2Ev+0x1dc>
36364ee4: e1a03004     	mov	r3, r4
36364ee8: e59d2040     	ldr	r2, [sp, #0x40]
36364eec: e1a01004     	mov	r1, r4
36364ef0: e59db044     	ldr	r11, [sp, #0x44]
36364ef4: e1a0c000     	mov	r12, r0
36364ef8: e1a0000a     	mov	r0, r10
36364efc: e58c9000     	str	r9, [r12]
36364f00: e795900e     	ldr	r9, [r5, lr]
36364f04: e59fe088     	ldr	lr, [pc, #0x88]         @ 0x36364f94 <_ZN22QDBusConnectionManagerC2Ev+0x1e0>
36364f08: e58c2008     	str	r2, [r12, #0x8]
36364f0c: e28d2038     	add	r2, sp, #56
36364f10: e58c9004     	str	r9, [r12, #0x4]
36364f14: e58cb00c     	str	r11, [r12, #0xc]
36364f18: e88d1080     	stm	sp, {r7, r12}
36364f1c: e58d8008     	str	r8, [sp, #0x8]
36364f20: e795c00e     	ldr	r12, [r5, lr]
36364f24: e59de01c     	ldr	lr, [sp, #0x1c]
36364f28: e58dc00c     	str	r12, [sp, #0xc]
36364f2c: e58de010     	str	lr, [sp, #0x10]
36364f30: ebfff939     	bl	0x3636341c <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x1b1c
36364f34: e1a0000a     	mov	r0, r10
36364f38: ebfffd60     	bl	0x363644c0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0xa80
36364f3c: e1a00004     	mov	r0, r4
36364f40: e1a01004     	mov	r1, r4
36364f44: ebfff6a3     	bl	0x363629d8 <_ZN7QObject12moveToThreadEP7QThread@plt> @ imm = #-0x2574
36364f48: e1a00004     	mov	r0, r4
36364f4c: e5846018     	str	r6, [r4, #0x18]
36364f50: e3a01007     	mov	r1, #7
36364f54: e5846014     	str	r6, [r4, #0x14]
36364f58: ebfffaaf     	bl	0x36363a1c <_ZN7QThread5startENS_8PriorityE@plt> @ imm = #-0x1544
36364f5c: e1a00004     	mov	r0, r4
36364f60: e28dd04c     	add	sp, sp, #76
36364f64: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
36364f68: 000664e8     	andeq	r6, r6, r8, ror #9
36364f6c: 00001244     	andeq	r1, r0, r4, asr #4
36364f70: 000011f8     	strdeq	r1, r2, [r0], -r8
36364f74: 00001020     	andeq	r1, r0, r0, lsr #32
36364f78: 000013cc     	andeq	r1, r0, r12, asr #7
36364f7c: 00001264     	andeq	r1, r0, r4, ror #4
36364f80: 00000dc4     	andeq	r0, r0, r4, asr #27
36364f84: 00001114     	andeq	r1, r0, r4, lsl r1
36364f88: 0000112c     	andeq	r1, r0, r12, lsr #2
36364f8c: 00001218     	andeq	r1, r0, r8, lsl r2
36364f90: 00001370     	andeq	r1, r0, r0, ror r3
36364f94: 00001054     	andeq	r1, r0, r4, asr r0
