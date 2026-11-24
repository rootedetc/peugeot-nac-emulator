
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

00032f80 <qt_plugin_instance>:
   32f80: e92d40f0     	push	{r4, r5, r6, r7, lr}
   32f84: e24dd00c     	sub	sp, sp, #12
   32f88: e59f41e8     	ldr	r4, [pc, #0x1e8]        @ 0x33178 <qt_plugin_instance+0x1f8>
   32f8c: e59f31e8     	ldr	r3, [pc, #0x1e8]        @ 0x3317c <qt_plugin_instance+0x1fc>
   32f90: e08f4004     	add	r4, pc, r4
   32f94: e59f61e4     	ldr	r6, [pc, #0x1e4]        @ 0x33180 <qt_plugin_instance+0x200>
   32f98: e7945003     	ldr	r5, [r4, r3]
   32f9c: e08f6006     	add	r6, pc, r6
   32fa0: e5960000     	ldr	r0, [r6]
   32fa4: e5952000     	ldr	r2, [r5]
   32fa8: e2107001     	ands	r7, r0, #1
   32fac: e58d2004     	str	r2, [sp, #0x4]
   32fb0: 0a000013     	beq	0x33004 <qt_plugin_instance+0x84> @ imm = #0x4c
   32fb4: e59f31c8     	ldr	r3, [pc, #0x1c8]        @ 0x33184 <qt_plugin_instance+0x204>
   32fb8: e08f6003     	add	r6, pc, r3
   32fbc: e5960004     	ldr	r0, [r6, #0x4]
   32fc0: e3500000     	cmp	r0, #0
   32fc4: 0a00001d     	beq	0x33040 <qt_plugin_instance+0xc0> @ imm = #0x74
   32fc8: e5902004     	ldr	r2, [r0, #0x4]
   32fcc: e3520000     	cmp	r2, #0
   32fd0: 0a00001a     	beq	0x33040 <qt_plugin_instance+0xc0> @ imm = #0x68
   32fd4: e5967008     	ldr	r7, [r6, #0x8]
   32fd8: e3570000     	cmp	r7, #0
   32fdc: 0a000017     	beq	0x33040 <qt_plugin_instance+0xc0> @ imm = #0x5c
   32fe0: e59f71a0     	ldr	r7, [pc, #0x1a0]        @ 0x33188 <qt_plugin_instance+0x208>
   32fe4: e08f0007     	add	r0, pc, r7
   32fe8: e5900008     	ldr	r0, [r0, #0x8]
   32fec: e59dc004     	ldr	r12, [sp, #0x4]
   32ff0: e5955000     	ldr	r5, [r5]
   32ff4: e15c0005     	cmp	r12, r5
   32ff8: 1a000053     	bne	0x3314c <qt_plugin_instance+0x1cc> @ imm = #0x14c
   32ffc: e28dd00c     	add	sp, sp, #12
   33000: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
   33004: e1a00006     	mov	r0, r6
   33008: ebff7f12     	bl	0x12c58 <__cxa_guard_acquire@plt> @ imm = #-0x203b8
   3300c: e3500000     	cmp	r0, #0
   33010: 0affffe7     	beq	0x32fb4 <qt_plugin_instance+0x34> @ imm = #-0x64
   33014: e1a00006     	mov	r0, r6
   33018: e5867004     	str	r7, [r6, #0x4]
   3301c: e5867008     	str	r7, [r6, #0x8]
   33020: ebff7c51     	bl	0x1216c <__cxa_guard_release@plt> @ imm = #-0x20ebc
   33024: e59f1160     	ldr	r1, [pc, #0x160]        @ 0x3318c <qt_plugin_instance+0x20c>
   33028: e59fc160     	ldr	r12, [pc, #0x160]       @ 0x33190 <qt_plugin_instance+0x210>
   3302c: e2860004     	add	r0, r6, #4
   33030: e08f200c     	add	r2, pc, r12
   33034: e7941001     	ldr	r1, [r4, r1]
   33038: ebff7b0a     	bl	0x11c68 <__aeabi_atexit@plt> @ imm = #-0x213d8
   3303c: eaffffdc     	b	0x32fb4 <qt_plugin_instance+0x34> @ imm = #-0x90
   33040: e3a00f96     	mov	r0, #600
   33044: ebff7ae3     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x21474
   33048: e1a06000     	mov	r6, r0
   3304c: ebff7d09     	bl	0x12478 <_ZN28CApplicationExecutionControlC1Ev@plt> @ imm = #-0x20bdc
   33050: e3560000     	cmp	r6, #0
   33054: 0a00003d     	beq	0x33150 <qt_plugin_instance+0x1d0> @ imm = #0xf4
   33058: e1a00006     	mov	r0, r6
   3305c: ebff7f72     	bl	0x12e2c <_ZN15QtSharedPointer20ExternalRefCountData9getAndRefEPK7QObject@plt> @ imm = #-0x20238
   33060: e59f112c     	ldr	r1, [pc, #0x12c]        @ 0x33194 <qt_plugin_instance+0x214>
   33064: e08f3001     	add	r3, pc, r1
   33068: e593c004     	ldr	r12, [r3, #0x4]
   3306c: e150000c     	cmp	r0, r12
   33070: 0a000033     	beq	0x33144 <qt_plugin_instance+0x1c4> @ imm = #0xcc
   33074: e3500000     	cmp	r0, #0
   33078: 01a04000     	moveq	r4, r0
   3307c: 0a000008     	beq	0x330a4 <qt_plugin_instance+0x124> @ imm = #0x20
   33080: e1903f9f     	ldrex	r3, [r0]
   33084: e2833001     	add	r3, r3, #1
   33088: e1802f93     	strex	r2, r3, [r0]
   3308c: e3320000     	teq	r2, #0
   33090: 1afffffa     	bne	0x33080 <qt_plugin_instance+0x100> @ imm = #-0x18
   33094: e59f20fc     	ldr	r2, [pc, #0xfc]         @ 0x33198 <qt_plugin_instance+0x218>
   33098: e1a04000     	mov	r4, r0
   3309c: e08f7002     	add	r7, pc, r2
   330a0: e597c004     	ldr	r12, [r7, #0x4]
   330a4: e35c0000     	cmp	r12, #0
   330a8: 0a000006     	beq	0x330c8 <qt_plugin_instance+0x148> @ imm = #0x18
   330ac: e19c0f9f     	ldrex	r0, [r12]
   330b0: e2400001     	sub	r0, r0, #1
   330b4: e18c1f90     	strex	r1, r0, [r12]
   330b8: e3310000     	teq	r1, #0
   330bc: 1afffffa     	bne	0x330ac <qt_plugin_instance+0x12c> @ imm = #-0x18
   330c0: e3500000     	cmp	r0, #0
   330c4: 0a000017     	beq	0x33128 <qt_plugin_instance+0x1a8> @ imm = #0x5c
   330c8: e59f10cc     	ldr	r1, [pc, #0xcc]         @ 0x3319c <qt_plugin_instance+0x21c>
   330cc: e08f3001     	add	r3, pc, r1
   330d0: e9830050     	stmib	r3, {r4, r6}
   330d4: e3540000     	cmp	r4, #0
   330d8: 0a000006     	beq	0x330f8 <qt_plugin_instance+0x178> @ imm = #0x18
   330dc: e1946f9f     	ldrex	r6, [r4]
   330e0: e2466001     	sub	r6, r6, #1
   330e4: e1842f96     	strex	r2, r6, [r4]
   330e8: e3320000     	teq	r2, #0
   330ec: 1afffffa     	bne	0x330dc <qt_plugin_instance+0x15c> @ imm = #-0x18
   330f0: e3560000     	cmp	r6, #0
   330f4: 0a000008     	beq	0x3311c <qt_plugin_instance+0x19c> @ imm = #0x20
   330f8: e59f40a0     	ldr	r4, [pc, #0xa0]         @ 0x331a0 <qt_plugin_instance+0x220>
   330fc: e08f2004     	add	r2, pc, r4
   33100: e5920004     	ldr	r0, [r2, #0x4]
   33104: e3500000     	cmp	r0, #0
   33108: 0affffb7     	beq	0x32fec <qt_plugin_instance+0x6c> @ imm = #-0x124
   3310c: e5900004     	ldr	r0, [r0, #0x4]
   33110: e3500000     	cmp	r0, #0
   33114: 1affffb1     	bne	0x32fe0 <qt_plugin_instance+0x60> @ imm = #-0x13c
   33118: eaffffb3     	b	0x32fec <qt_plugin_instance+0x6c> @ imm = #-0x134
   3311c: e1a00004     	mov	r0, r4
   33120: ebff7ca7     	bl	0x123c4 <_ZdlPv@plt>    @ imm = #-0x20d64
   33124: eafffff3     	b	0x330f8 <qt_plugin_instance+0x178> @ imm = #-0x34
   33128: e59fe074     	ldr	lr, [pc, #0x74]         @ 0x331a4 <qt_plugin_instance+0x224>
   3312c: e08fc00e     	add	r12, pc, lr
   33130: e59c0004     	ldr	r0, [r12, #0x4]
   33134: e3500000     	cmp	r0, #0
   33138: 0affffe2     	beq	0x330c8 <qt_plugin_instance+0x148> @ imm = #-0x78
   3313c: ebff7ca0     	bl	0x123c4 <_ZdlPv@plt>    @ imm = #-0x20d80
   33140: eaffffe0     	b	0x330c8 <qt_plugin_instance+0x148> @ imm = #-0x80
   33144: e1a04000     	mov	r4, r0
   33148: eaffffe1     	b	0x330d4 <qt_plugin_instance+0x154> @ imm = #-0x7c
   3314c: ebff7cf9     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x20c1c
   33150: e59fe050     	ldr	lr, [pc, #0x50]         @ 0x331a8 <qt_plugin_instance+0x228>
   33154: e08f400e     	add	r4, pc, lr
   33158: e594c004     	ldr	r12, [r4, #0x4]
   3315c: e35c0000     	cmp	r12, #0
   33160: 0affffe4     	beq	0x330f8 <qt_plugin_instance+0x178> @ imm = #-0x70
   33164: e1a04006     	mov	r4, r6
   33168: eaffffcf     	b	0x330ac <qt_plugin_instance+0x12c> @ imm = #-0xc4
   3316c: e1a00006     	mov	r0, r6
   33170: ebff7c93     	bl	0x123c4 <_ZdlPv@plt>    @ imm = #-0x20db4
   33174: ebff7cf5     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0x20c2c
   33178: 00019760     	andeq	r9, r1, r0, ror #14
   3317c: 000006e0     	andeq	r0, r0, r0, ror #13
   33180: 0001a444     	andeq	r10, r1, r4, asr #8
   33184: 0001a428     	andeq	r10, r1, r8, lsr #8
   33188: 0001a3fc     	strdeq	r10, r11, [r1], -r12
   3318c: 000008b8     	strheq	r0, [r0], -r8
   33190: 0001a0b4     	strheq	r10, [r1], -r4
   33194: 0001a37c     	andeq	r10, r1, r12, ror r3
   33198: 0001a344     	andeq	r10, r1, r4, asr #6
   3319c: 0001a314     	andeq	r10, r1, r4, lsl r3
   331a0: 0001a2e4     	andeq	r10, r1, r4, ror #5
   331a4: 0001a2b4     	strheq	r10, [r1], -r4
   331a8: 0001a28c     	andeq	r10, r1, r12, lsl #5
