
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Domains/libHmiAfwkBase.so.1.0.0:	file format elf32-littlearm

Disassembly of section .text:

37523f24 <_ZN11HmiAfwkBaseC2EP7QObject>:
37523f24: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
37523f28: e24dd0d8     	sub	sp, sp, #216
37523f2c: e59f5174     	ldr	r5, [pc, #0x174]        @ 0x375240a8 <_ZN11HmiAfwkBaseC2EP7QObject+0x184> ; lit@0x375240a8 =0xd534
37523f30: e1a04000     	mov	r4, r0
37523f34: e59f3170     	ldr	r3, [pc, #0x170]        @ 0x375240ac <_ZN11HmiAfwkBaseC2EP7QObject+0x188> ; lit@0x375240ac =0x128
37523f38: e3a07000     	mov	r7, #0
37523f3c: e08f5005     	add	r5, pc, r5
37523f40: e3e08000     	mvn	r8, #0
37523f44: e7956003     	ldr	r6, [r5, r3] ; [r5+0x128] 0x375315a0 SYM __stack_chk_guard
37523f48: e5962000     	ldr	r2, [r6] ; [r6+0x0] 0x375315a0 SYM __stack_chk_guard
37523f4c: e58d20d4     	str	r2, [sp, #0xd4]
37523f50: ebfffee4     	bl	0x37523ae8 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x470
37523f54: e59f0154     	ldr	r0, [pc, #0x154]        @ 0x375240b0 <_ZN11HmiAfwkBaseC2EP7QObject+0x18c> ; lit@0x375240b0 =0x144
37523f58: f2c00010     	vmov.i32	d16, #0x0
37523f5c: e59f1150     	ldr	r1, [pc, #0x150]        @ 0x375240b4 <_ZN11HmiAfwkBaseC2EP7QObject+0x190> ; lit@0x375240b4 =0x150
37523f60: e3a0c003     	mov	r12, #3
37523f64: e7953000     	ldr	r3, [r5, r0] ; [r5+0x0] 0x37531478 =0x37531320
37523f68: edc40b04     	vstr	d16, [r4, #16]
37523f6c: e584c008     	str	r12, [r4, #0x8]
37523f70: e2832008     	add	r2, r3, #8
37523f74: e5847018     	str	r7, [r4, #0x18]
37523f78: e5842000     	str	r2, [r4]
37523f7c: e584701c     	str	r7, [r4, #0x1c]
37523f80: e7955001     	ldr	r5, [r5, r1] ; [r5+0x150] 0x375315c8 SYM _ZN10QArrayData11shared_nullE
37523f84: e5847028     	str	r7, [r4, #0x28]
37523f88: e5847030     	str	r7, [r4, #0x30]
37523f8c: e5845020     	str	r5, [r4, #0x20]
37523f90: e5847038     	str	r7, [r4, #0x38]
37523f94: e584703c     	str	r7, [r4, #0x3c]
37523f98: e5847040     	str	r7, [r4, #0x40]
37523f9c: e5c47044     	strb	r7, [r4, #0x44]
37523fa0: e5c47045     	strb	r7, [r4, #0x45]
37523fa4: e5c47046     	strb	r7, [r4, #0x46]
37523fa8: e5c47047     	strb	r7, [r4, #0x47]
37523fac: e5c47048     	strb	r7, [r4, #0x48]
37523fb0: e5c47049     	strb	r7, [r4, #0x49]
37523fb4: e5c4704a     	strb	r7, [r4, #0x4a]
37523fb8: e5848024     	str	r8, [r4, #0x24]
37523fbc: e584802c     	str	r8, [r4, #0x2c]
37523fc0: e5848034     	str	r8, [r4, #0x34]
37523fc4: ebfffe76     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x628
37523fc8: e59fe0e8     	ldr	lr, [pc, #0xe8]         @ 0x375240b8 <_ZN11HmiAfwkBaseC2EP7QObject+0x194> ; lit@0x375240b8 =0x3fd8
37523fcc: e1a08000     	mov	r8, r0
37523fd0: e3a01004     	mov	r1, #4
37523fd4: e08f000e     	add	r0, pc, lr
37523fd8: ebfffe80     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x600
37523fdc: e28d5008     	add	r5, sp, #8
37523fe0: e28d7004     	add	r7, sp, #4
37523fe4: e58d0004     	str	r0, [sp, #0x4]
37523fe8: e1a01008     	mov	r1, r8
37523fec: e1a00005     	mov	r0, r5
37523ff0: e1a02007     	mov	r2, r7
37523ff4: e3a03004     	mov	r3, #4
37523ff8: ebfffe45     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x6ec
37523ffc: e59f10b8     	ldr	r1, [pc, #0xb8]         @ 0x375240bc <_ZN11HmiAfwkBaseC2EP7QObject+0x198> ; lit@0x375240bc =0x3fc4
37524000: e1a00005     	mov	r0, r5
37524004: e08f1001     	add	r1, pc, r1
37524008: ebfffeef     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x444
3752400c: e1a00005     	mov	r0, r5
37524010: ebfffe69     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x65c
37524014: e59d0004     	ldr	r0, [sp, #0x4]
37524018: e590c000     	ldr	r12, [r0] ; [r0+0x0] 0x375315c8 SYM _ZN10QArrayData11shared_nullE
3752401c: e35c0000     	cmp	r12, #0
37524020: 1a000009     	bne	0x3752404c <_ZN11HmiAfwkBaseC2EP7QObject+0x128> @ imm = #0x24
37524024: e3a01002     	mov	r1, #2
37524028: e3a02004     	mov	r2, #4
3752402c: ebfffe74     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x630
37524030: e59d20d4     	ldr	r2, [sp, #0xd4]
37524034: e1a00004     	mov	r0, r4
37524038: e5964000     	ldr	r4, [r6] ; [r6+0x0] 0x375315a0 SYM __stack_chk_guard
3752403c: e1520004     	cmp	r2, r4
37524040: 1a00000c     	bne	0x37524078 <_ZN11HmiAfwkBaseC2EP7QObject+0x154> @ imm = #0x30
37524044: e28dd0d8     	add	sp, sp, #216
37524048: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
3752404c: e37c0001     	cmn	r12, #1
37524050: 0afffff6     	beq	0x37524030 <_ZN11HmiAfwkBaseC2EP7QObject+0x10c> @ imm = #-0x28
37524054: e1907f9f     	ldrex	r7, [r0]
37524058: e2477001     	sub	r7, r7, #1
3752405c: e1802f97     	strex	r2, r7, [r0]
37524060: e3320000     	teq	r2, #0
37524064: 1afffffa     	bne	0x37524054 <_ZN11HmiAfwkBaseC2EP7QObject+0x130> @ imm = #-0x18
37524068: e3570000     	cmp	r7, #0
3752406c: 1affffef     	bne	0x37524030 <_ZN11HmiAfwkBaseC2EP7QObject+0x10c> @ imm = #-0x44
37524070: e59d0004     	ldr	r0, [sp, #0x4]
37524074: eaffffea     	b	0x37524024 <_ZN11HmiAfwkBaseC2EP7QObject+0x100> @ imm = #-0x58
37524078: ebfffe82     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x5f8
3752407c: e1a00005     	mov	r0, r5
37524080: ebfffe4d     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x6cc
37524084: e1a00007     	mov	r0, r7
37524088: ebfffec3     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x4f4
3752408c: e2840020     	add	r0, r4, #32
37524090: ebfffe9d     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x58c
37524094: e1a00004     	mov	r0, r4
37524098: ebfffeb9     	bl	0x37523b84 <_ZN7QObjectD2Ev@plt> @ imm = #-0x51c
3752409c: ebfffe7c     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x610
375240a0: eafffff7     	b	0x37524084 <_ZN11HmiAfwkBaseC2EP7QObject+0x160> @ imm = #-0x24
375240a4: eafffff8     	b	0x3752408c <_ZN11HmiAfwkBaseC2EP7QObject+0x168> @ imm = #-0x20
375240a8: 0000d534     	andeq	sp, r0, r4, lsr r5
375240ac: 00000128     	andeq	r0, r0, r8, lsr #2
375240b0: 00000144     	andeq	r0, r0, r4, asr #2
375240b4: 00000150     	andeq	r0, r0, r0, asr r1
375240b8: 00003fd8     	ldrdeq	r3, r4, [r0], -r8
375240bc: 00003fc4     	andeq	r3, r0, r4, asr #31

375240c0 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE>:
375240c0: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
375240c4: e24dd0fc     	sub	sp, sp, #252
375240c8: e59f4320     	ldr	r4, [pc, #0x320]        @ 0x375243f0 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x330> ; lit@0x375243f0 =0xd398
375240cc: e1a09001     	mov	r9, r1
375240d0: e59f331c     	ldr	r3, [pc, #0x31c]        @ 0x375243f4 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x334> ; lit@0x375243f4 =0x128
375240d4: e28d5028     	add	r5, sp, #40
375240d8: e08f4004     	add	r4, pc, r4
375240dc: e28db014     	add	r11, sp, #20
375240e0: e7946003     	ldr	r6, [r4, r3] ; [r4+0x128] 0x375315a0 SYM __stack_chk_guard
375240e4: e5960000     	ldr	r0, [r6] ; [r6+0x0] 0x375315a0 SYM __stack_chk_guard
375240e8: e58d00f4     	str	r0, [sp, #0xf4]
375240ec: ebfffe2c     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x750
375240f0: e59f1300     	ldr	r1, [pc, #0x300]        @ 0x375243f8 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x338> ; lit@0x375243f8 =0x3eb4
375240f4: e1a07000     	mov	r7, r0
375240f8: e08f0001     	add	r0, pc, r1
375240fc: e3a01004     	mov	r1, #4
