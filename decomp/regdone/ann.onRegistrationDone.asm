
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/UIFramework/HMIApplicationBaseClass/libHMIApplicationBaseClassLib.so.1.0.0:	file format elf32-littlearm

Disassembly of section .text:

377f0260 <_ZN22HMIApplicationMainBase18onRegistrationDoneEy>:
377f0260: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x377f029c <_ZN22HMIApplicationMainBase18onRegistrationDoneEy+0x3c> ; lit@0x377f029c =0x22c58
377f0264: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x377f02a0 <_ZN22HMIApplicationMainBase18onRegistrationDoneEy+0x40> ; lit@0x377f02a0 =0x690
377f0268: e08f3003     	add	r3, pc, r3
377f026c: e52de004     	str	lr, [sp, #-0x4]!
377f0270: e24dd00c     	sub	sp, sp, #12
377f0274: e7930002     	ldr	r0, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f0278: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f027c: e58d1004     	str	r1, [sp, #0x4]
377f0280: e59dc004     	ldr	r12, [sp, #0x4]
377f0284: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f0288: e15c0003     	cmp	r12, r3
377f028c: 1a000001     	bne	0x377f0298 <_ZN22HMIApplicationMainBase18onRegistrationDoneEy+0x38> @ imm = #0x4
377f0290: e28dd00c     	add	sp, sp, #12
377f0294: e49df004     	ldr	pc, [sp], #4
377f0298: ebfffc6d     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0xe4c
377f029c: 00022c58     	andeq	r2, r2, r8, asr r12
377f02a0: 00000690     	muleq	r0, r0, r6

377f02a4 <_ZN22HMIApplicationMainBase16onContextChangedERKN26NApplicationControlService19SApplicationContextE>:
377f02a4: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x377f02e0 <_ZN22HMIApplicationMainBase16onContextChangedERKN26NApplicationControlService19SApplicationContextE+0x3c> ; lit@0x377f02e0 =0x22c14
377f02a8: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x377f02e4 <_ZN22HMIApplicationMainBase16onContextChangedERKN26NApplicationControlService19SApplicationContextE+0x40> ; lit@0x377f02e4 =0x690
377f02ac: e08f3003     	add	r3, pc, r3
377f02b0: e52de004     	str	lr, [sp, #-0x4]!
377f02b4: e24dd00c     	sub	sp, sp, #12
377f02b8: e7930002     	ldr	r0, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f02bc: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f02c0: e58d1004     	str	r1, [sp, #0x4]
377f02c4: e59dc004     	ldr	r12, [sp, #0x4]
377f02c8: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f02cc: e15c0003     	cmp	r12, r3
377f02d0: 1a000001     	bne	0x377f02dc <_ZN22HMIApplicationMainBase16onContextChangedERKN26NApplicationControlService19SApplicationContextE+0x38> @ imm = #0x4
377f02d4: e28dd00c     	add	sp, sp, #12
377f02d8: e49df004     	ldr	pc, [sp], #4
377f02dc: ebfffc5c     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0xe90
377f02e0: 00022c14     	andeq	r2, r2, r4, lsl r12
377f02e4: 00000690     	muleq	r0, r0, r6

377f02e8 <_ZN22HMIApplicationMainBase21onUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE>:
377f02e8: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x377f0324 <_ZN22HMIApplicationMainBase21onUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x3c> ; lit@0x377f0324 =0x22bd0
377f02ec: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x377f0328 <_ZN22HMIApplicationMainBase21onUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x40> ; lit@0x377f0328 =0x690
377f02f0: e08f3003     	add	r3, pc, r3
377f02f4: e52de004     	str	lr, [sp, #-0x4]!
377f02f8: e24dd00c     	sub	sp, sp, #12
377f02fc: e7930002     	ldr	r0, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f0300: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f0304: e58d1004     	str	r1, [sp, #0x4]
377f0308: e59dc004     	ldr	r12, [sp, #0x4]
377f030c: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f0310: e15c0003     	cmp	r12, r3
377f0314: 1a000001     	bne	0x377f0320 <_ZN22HMIApplicationMainBase21onUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x38> @ imm = #0x4
377f0318: e28dd00c     	add	sp, sp, #12
377f031c: e49df004     	ldr	pc, [sp], #4
377f0320: ebfffc4b     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0xed4
377f0324: 00022bd0     	ldrdeq	r2, r3, [r2], -r0
377f0328: 00000690     	muleq	r0, r0, r6

377f032c <_ZN22HMIApplicationMainBase20onUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE>:
377f032c: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x377f0368 <_ZN22HMIApplicationMainBase20onUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x3c> ; lit@0x377f0368 =0x22b8c
377f0330: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x377f036c <_ZN22HMIApplicationMainBase20onUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x40> ; lit@0x377f036c =0x690
377f0334: e08f3003     	add	r3, pc, r3
377f0338: e52de004     	str	lr, [sp, #-0x4]!
377f033c: e24dd00c     	sub	sp, sp, #12
377f0340: e7930002     	ldr	r0, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f0344: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f0348: e58d1004     	str	r1, [sp, #0x4]
377f034c: e59dc004     	ldr	r12, [sp, #0x4]
377f0350: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f0354: e15c0003     	cmp	r12, r3
377f0358: 1a000001     	bne	0x377f0364 <_ZN22HMIApplicationMainBase20onUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x38> @ imm = #0x4
377f035c: e28dd00c     	add	sp, sp, #12
377f0360: e49df004     	ldr	pc, [sp], #4
377f0364: ebfffc3a     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0xf18
377f0368: 00022b8c     	andeq	r2, r2, r12, lsl #23
377f036c: 00000690     	muleq	r0, r0, r6

377f0370 <_ZN22HMIApplicationMainBase14onControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE>:
377f0370: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x377f03ac <_ZN22HMIApplicationMainBase14onControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x3c> ; lit@0x377f03ac =0x22b48
377f0374: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x377f03b0 <_ZN22HMIApplicationMainBase14onControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x40> ; lit@0x377f03b0 =0x690
377f0378: e08f3003     	add	r3, pc, r3
377f037c: e52de004     	str	lr, [sp, #-0x4]!
377f0380: e24dd00c     	sub	sp, sp, #12
377f0384: e7930002     	ldr	r0, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f0388: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f038c: e58d1004     	str	r1, [sp, #0x4]
377f0390: e59dc004     	ldr	r12, [sp, #0x4]
377f0394: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x37813558 SYM __stack_chk_guard
377f0398: e15c0003     	cmp	r12, r3
377f039c: 1a000001     	bne	0x377f03a8 <_ZN22HMIApplicationMainBase14onControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x38> @ imm = #0x4
377f03a0: e28dd00c     	add	sp, sp, #12
377f03a4: e49df004     	ldr	pc, [sp], #4
377f03a8: ebfffc29     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0xf5c
377f03ac: 00022b48     	andeq	r2, r2, r8, asr #22
377f03b0: 00000690     	muleq	r0, r0, r6

377f03b4 <_ZN22HMIApplicationMainBase18initializationDoneEv>:
377f03b4: e59f303c     	ldr	r3, [pc, #0x3c]         @ 0x377f03f8 <_ZN22HMIApplicationMainBase18initializationDoneEv+0x44> ; lit@0x377f03f8 =0x22b04
377f03b8: e59f203c     	ldr	r2, [pc, #0x3c]         @ 0x377f03fc <_ZN22HMIApplicationMainBase18initializationDoneEv+0x48> ; lit@0x377f03fc =0x690
377f03bc: e08f3003     	add	r3, pc, r3
377f03c0: e52de004     	str	lr, [sp, #-0x4]!
377f03c4: e24dd00c     	sub	sp, sp, #12
377f03c8: e7931002     	ldr	r1, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f03cc: e591c000     	ldr	r12, [r1] ; [r1+0x0] 0x37813558 SYM __stack_chk_guard
377f03d0: e58dc004     	str	r12, [sp, #0x4]
377f03d4: e59de004     	ldr	lr, [sp, #0x4]
377f03d8: e5913000     	ldr	r3, [r1] ; [r1+0x0] 0x37813558 SYM __stack_chk_guard
377f03dc: e15e0003     	cmp	lr, r3
377f03e0: 1a000003     	bne	0x377f03f4 <_ZN22HMIApplicationMainBase18initializationDoneEv+0x40> @ imm = #0xc
377f03e4: e590001c     	ldr	r0, [r0, #0x1c]
377f03e8: e28dd00c     	add	sp, sp, #12
377f03ec: e49de004     	ldr	lr, [sp], #4
377f03f0: eafffe1b     	b	0x377efc64 <_ZN18HMIMasterClientLib21sltInitializationDoneEv@plt> @ imm = #-0x794
377f03f4: ebfffc16     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0xfa8
377f03f8: 00022b04     	andeq	r2, r2, r4, lsl #22
377f03fc: 00000690     	muleq	r0, r0, r6

377f0400 <_ZNK22HMIApplicationMainBase18getHMIMasterClientEv>:
377f0400: e59f3038     	ldr	r3, [pc, #0x38]         @ 0x377f0440 <_ZNK22HMIApplicationMainBase18getHMIMasterClientEv+0x40> ; lit@0x377f0440 =0x22ab8
377f0404: e59f2038     	ldr	r2, [pc, #0x38]         @ 0x377f0444 <_ZNK22HMIApplicationMainBase18getHMIMasterClientEv+0x44> ; lit@0x377f0444 =0x690
377f0408: e08f3003     	add	r3, pc, r3
377f040c: e590001c     	ldr	r0, [r0, #0x1c]
377f0410: e52de004     	str	lr, [sp, #-0x4]!
377f0414: e24dd00c     	sub	sp, sp, #12
377f0418: e7931002     	ldr	r1, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f041c: e591c000     	ldr	r12, [r1] ; [r1+0x0] 0x37813558 SYM __stack_chk_guard
377f0420: e58dc004     	str	r12, [sp, #0x4]
377f0424: e59d2004     	ldr	r2, [sp, #0x4]
377f0428: e5913000     	ldr	r3, [r1] ; [r1+0x0] 0x37813558 SYM __stack_chk_guard
377f042c: e1520003     	cmp	r2, r3
377f0430: 1a000001     	bne	0x377f043c <_ZNK22HMIApplicationMainBase18getHMIMasterClientEv+0x3c> @ imm = #0x4
377f0434: e28dd00c     	add	sp, sp, #12
377f0438: e49df004     	ldr	pc, [sp], #4
377f043c: ebfffc04     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0xff0
377f0440: 00022ab8     	strheq	r2, [r2], -r8
377f0444: 00000690     	muleq	r0, r0, r6

377f0448 <_ZN22HMIApplicationMainBase20setContextPropertiesERN5uifwk7screens13ScreenManagerE>:
377f0448: e59f323c     	ldr	r3, [pc, #0x23c]        @ 0x377f068c <_ZN22HMIApplicationMainBase20setContextPropertiesERN5uifwk7screens13ScreenManagerE+0x244> ; lit@0x377f068c =0x22a70
377f044c: e59f223c     	ldr	r2, [pc, #0x23c]        @ 0x377f0690 <_ZN22HMIApplicationMainBase20setContextPropertiesERN5uifwk7screens13ScreenManagerE+0x248> ; lit@0x377f0690 =0x690
377f0450: e08f3003     	add	r3, pc, r3
377f0454: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
377f0458: e1a08000     	mov	r8, r0
377f045c: e7937002     	ldr	r7, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f0460: e24dd0dc     	sub	sp, sp, #220
377f0464: e1a06001     	mov	r6, r1
377f0468: e28d5008     	add	r5, sp, #8
377f046c: e28d4004     	add	r4, sp, #4
377f0470: e5970000     	ldr	r0, [r7] ; [r7+0x0] 0x37813558 SYM __stack_chk_guard
377f0474: e58d00d4     	str	r0, [sp, #0xd4]
377f0478: ebfffcdf     	bl	0x377ef7fc <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0xc84
377f047c: e59f1210     	ldr	r1, [pc, #0x210]        @ 0x377f0694 <_ZN22HMIApplicationMainBase20setContextPropertiesERN5uifwk7screens13ScreenManagerE+0x24c> ; lit@0x377f0694 =0x153d4
377f0480: e1a09000     	mov	r9, r0
377f0484: e08f0001     	add	r0, pc, r1
377f0488: e3a01004     	mov	r1, #4
377f048c: ebfffc65     	bl	0x377ef628 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xe6c
377f0490: e1a01009     	mov	r1, r9
377f0494: e1a02004     	mov	r2, r4
377f0498: e3a03004     	mov	r3, #4
377f049c: e58d0004     	str	r0, [sp, #0x4]
377f04a0: e1a00005     	mov	r0, r5
377f04a4: ebfffd10     	bl	0x377ef8ec <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0xbc0
377f04a8: e59fc1e8     	ldr	r12, [pc, #0x1e8]       @ 0x377f0698 <_ZN22HMIApplicationMainBase20setContextPropertiesERN5uifwk7screens13ScreenManagerE+0x250> ; lit@0x377f0698 =0x153b0
377f04ac: e1a00005     	mov	r0, r5
377f04b0: e08f100c     	add	r1, pc, r12
377f04b4: ebfffc04     	bl	0x377ef4cc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0xff0
377f04b8: e1a00005     	mov	r0, r5
377f04bc: ebfffe18     	bl	0x377efd24 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x7a0
377f04c0: e59d0004     	ldr	r0, [sp, #0x4]
377f04c4: e5905000     	ldr	r5, [r0] ; [r0+0x0] 0x37805860 "HAMB"
377f04c8: e3550000     	cmp	r5, #0
377f04cc: 1a000038     	bne	0x377f05b4 <_ZN22HMIApplicationMainBase20setContextPropertiesERN5uifwk7screens13ScreenManagerE+0x16c> @ imm = #0xe0
377f04d0: e3a01002     	mov	r1, #2
377f04d4: e3a02004     	mov	r2, #4
377f04d8: ebfffd24     	bl	0x377ef970 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xb70
377f04dc: e59f31b8     	ldr	r3, [pc, #0x1b8]        @ 0x377f069c <_ZN22HMIApplicationMainBase20setContextPropertiesERN5uifwk7screens13ScreenManagerE+0x254> ; lit@0x377f069c =0x153b0
377f04e0: e3a0100f     	mov	r1, #15
377f04e4: e08f0003     	add	r0, pc, r3
377f04e8: ebfffc4e     	bl	0x377ef628 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xec8
377f04ec: e1a01004     	mov	r1, r4
377f04f0: e598201c     	ldr	r2, [r8, #0x1c]
377f04f4: e58d0004     	str	r0, [sp, #0x4]
377f04f8: e1a00006     	mov	r0, r6
377f04fc: ebfffb8c     	bl	0x377ef334 <_ZN5uifwk7screens13ScreenManager18setContextPropertyERK7QStringP7QObject@plt> @ imm = #-0x11d0
