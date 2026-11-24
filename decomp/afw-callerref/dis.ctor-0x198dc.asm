
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

000198dc <_ZN28CApplicationExecutionControlC2Ev>:
   198dc: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   198e0: e24dde83     	sub	sp, sp, #2096
   198e4: e59f5240     	ldr	r5, [pc, #0x240]        @ 0x19b2c <_ZN28CApplicationExecutionControlC2Ev+0x250>
   198e8: e24dd004     	sub	sp, sp, #4
   198ec: e59f323c     	ldr	r3, [pc, #0x23c]        @ 0x19b30 <_ZN28CApplicationExecutionControlC2Ev+0x254>
   198f0: e3a01000     	mov	r1, #0
   198f4: e08f5005     	add	r5, pc, r5
   198f8: e1a04000     	mov	r4, r0
   198fc: e2808010     	add	r8, r0, #16
   19900: e59f722c     	ldr	r7, [pc, #0x22c]        @ 0x19b34 <_ZN28CApplicationExecutionControlC2Ev+0x258>
   19904: e7952003     	ldr	r2, [r5, r3]
   19908: e3a09000     	mov	r9, #0
   1990c: e5926000     	ldr	r6, [r2]
   19910: e58d2008     	str	r2, [sp, #0x8]
   19914: e58d682c     	str	r6, [sp, #0x82c]
   19918: ebffe396     	bl	0x12778 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x71a8
   1991c: e59fc214     	ldr	r12, [pc, #0x214]       @ 0x19b38 <_ZN28CApplicationExecutionControlC2Ev+0x25c>
   19920: e1a00008     	mov	r0, r8
   19924: e795a007     	ldr	r10, [r5, r7]
   19928: e1a01009     	mov	r1, r9
   1992c: e795b00c     	ldr	r11, [r5, r12]
   19930: e28a3008     	add	r3, r10, #8
   19934: e5849008     	str	r9, [r4, #0x8]
   19938: e5843000     	str	r3, [r4]
   1993c: e584900c     	str	r9, [r4, #0xc]
   19940: e58db00c     	str	r11, [sp, #0xc]
   19944: ebffe442     	bl	0x12a54 <_ZN29CApplicationManagementServiceC1EP7QObject@plt> @ imm = #-0x6ef8
   19948: e2849020     	add	r9, r4, #32
   1994c: e3a01000     	mov	r1, #0
   19950: e1a00009     	mov	r0, r9
   19954: ebffe294     	bl	0x123ac <_ZN26CApplicationControlServiceC1EP7QObject@plt> @ imm = #-0x75b0
   19958: e284602c     	add	r6, r4, #44
   1995c: e1a01004     	mov	r1, r4
   19960: e1a00006     	mov	r0, r6
   19964: ebffe485     	bl	0x12b80 <_ZN14CPolicyManagerC1ERK28CApplicationExecutionControl@plt> @ imm = #-0x6dec
   19968: e284a060     	add	r10, r4, #96
   1996c: e1a01004     	mov	r1, r4
   19970: e1a02006     	mov	r2, r6
   19974: e1a0000a     	mov	r0, r10
   19978: ebffe504     	bl	0x12d90 <_ZN19CApplicationManagerC1ER28CApplicationExecutionControlR14CPolicyManager@plt> @ imm = #-0x6bf0
   1997c: e284bf92     	add	r11, r4, #584
   19980: e3a01000     	mov	r1, #0
   19984: e1a0000b     	mov	r0, r11
   19988: ebffe119     	bl	0x11df4 <_ZN7QThreadC1EP7QObject@plt> @ imm = #-0x7b9c
   1998c: e59f01a8     	ldr	r0, [pc, #0x1a8]        @ 0x19b3c <_ZN28CApplicationExecutionControlC2Ev+0x260>
   19990: e3a01000     	mov	r1, #0
   19994: e5c41250     	strb	r1, [r4, #0x250]
   19998: e5c41251     	strb	r1, [r4, #0x251]
   1999c: e5c41252     	strb	r1, [r4, #0x252]
   199a0: e7950000     	ldr	r0, [r5, r0]
   199a4: e5902008     	ldr	r2, [r0, #0x8]
   199a8: e3520000     	cmp	r2, #0
   199ac: 0a000002     	beq	0x199bc <_ZN28CApplicationExecutionControlC2Ev+0xe0> @ imm = #0x8
   199b0: e1d270d0     	ldrsb	r7, [r2]
   199b4: e3570003     	cmp	r7, #3
   199b8: ca00002d     	bgt	0x19a74 <_ZN28CApplicationExecutionControlC2Ev+0x198> @ imm = #0xb4
   199bc: e28d7010     	add	r7, sp, #16
   199c0: e59f3178     	ldr	r3, [pc, #0x178]        @ 0x19b40 <_ZN28CApplicationExecutionControlC2Ev+0x264>
   199c4: e1a00007     	mov	r0, r7
   199c8: e08f1003     	add	r1, pc, r3
   199cc: ebffe43e     	bl	0x12acc <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x6f08
   199d0: e59f116c     	ldr	r1, [pc, #0x16c]        @ 0x19b44 <_ZN28CApplicationExecutionControlC2Ev+0x268>
   199d4: e3a0e003     	mov	lr, #3
   199d8: e59f2168     	ldr	r2, [pc, #0x168]        @ 0x19b48 <_ZN28CApplicationExecutionControlC2Ev+0x26c>
   199dc: e3a0c000     	mov	r12, #0
   199e0: e1a00007     	mov	r0, r7
   199e4: e3a03018     	mov	r3, #24
   199e8: e7951001     	ldr	r1, [r5, r1]
   199ec: e7952002     	ldr	r2, [r5, r2]
   199f0: e58de000     	str	lr, [sp]
   199f4: e58dc004     	str	r12, [sp, #0x4]
   199f8: ebffe307     	bl	0x1261c <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x73e4
   199fc: e59d0010     	ldr	r0, [sp, #0x10]
   19a00: e5907000     	ldr	r7, [r0]
   19a04: e3570000     	cmp	r7, #0
   19a08: 1a00000e     	bne	0x19a48 <_ZN28CApplicationExecutionControlC2Ev+0x16c> @ imm = #0x38
   19a0c: e3a01001     	mov	r1, #1
   19a10: e3a02004     	mov	r2, #4
   19a14: ebffe201     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x77fc
   19a18: e1a00004     	mov	r0, r4
   19a1c: ebffe4d8     	bl	0x12d84 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv@plt> @ imm = #-0x6ca0
   19a20: e5c40251     	strb	r0, [r4, #0x251]
   19a24: e1a00004     	mov	r0, r4
   19a28: e59d4008     	ldr	r4, [sp, #0x8]
   19a2c: e59d882c     	ldr	r8, [sp, #0x82c]
   19a30: e5945000     	ldr	r5, [r4]
   19a34: e1580005     	cmp	r8, r5
   19a38: 1a00001a     	bne	0x19aa8 <_ZN28CApplicationExecutionControlC2Ev+0x1cc> @ imm = #0x68
   19a3c: e28dde83     	add	sp, sp, #2096
   19a40: e28dd004     	add	sp, sp, #4
   19a44: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   19a48: e3770001     	cmn	r7, #1
   19a4c: 0afffff1     	beq	0x19a18 <_ZN28CApplicationExecutionControlC2Ev+0x13c> @ imm = #-0x3c
   19a50: e1903f9f     	ldrex	r3, [r0]
   19a54: e2433001     	sub	r3, r3, #1
   19a58: e1802f93     	strex	r2, r3, [r0]
   19a5c: e3320000     	teq	r2, #0
   19a60: 1afffffa     	bne	0x19a50 <_ZN28CApplicationExecutionControlC2Ev+0x174> @ imm = #-0x18
   19a64: e3530000     	cmp	r3, #0
   19a68: 1affffea     	bne	0x19a18 <_ZN28CApplicationExecutionControlC2Ev+0x13c> @ imm = #-0x58
   19a6c: e59d0010     	ldr	r0, [sp, #0x10]
   19a70: eaffffe5     	b	0x19a0c <_ZN28CApplicationExecutionControlC2Ev+0x130> @ imm = #-0x6c
   19a74: e28d7014     	add	r7, sp, #20
   19a78: e3a02004     	mov	r2, #4
   19a7c: e1a01007     	mov	r1, r7
   19a80: ebffe051     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x7ebc
   19a84: e3500000     	cmp	r0, #0
   19a88: daffffcb     	ble	0x199bc <_ZN28CApplicationExecutionControlC2Ev+0xe0> @ imm = #-0xd4
   19a8c: e59fc0b8     	ldr	r12, [pc, #0xb8]        @ 0x19b4c <_ZN28CApplicationExecutionControlC2Ev+0x270>
   19a90: e1a00007     	mov	r0, r7
   19a94: e08f100c     	add	r1, pc, r12
   19a98: ebffe405     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x6fec
   19a9c: e1a00007     	mov	r0, r7
   19aa0: ebffe23b     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x7714
   19aa4: eaffffc4     	b	0x199bc <_ZN28CApplicationExecutionControlC2Ev+0xe0> @ imm = #-0xf0
   19aa8: ebffe2a2     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x7578
   19aac: e1a00006     	mov	r0, r6
   19ab0: ebffe1c8     	bl	0x121d8 <_ZN14CPolicyManagerD1Ev@plt> @ imm = #-0x78e0
   19ab4: e59f6094     	ldr	r6, [pc, #0x94]         @ 0x19b50 <_ZN28CApplicationExecutionControlC2Ev+0x274>
   19ab8: e1a00009     	mov	r0, r9
   19abc: e7959006     	ldr	r9, [r5, r6]
   19ac0: e289a008     	add	r10, r9, #8
   19ac4: e584a020     	str	r10, [r4, #0x20]
   19ac8: ebffe222     	bl	0x12358 <_ZN21ICommunicationChannelD2Ev@plt> @ imm = #-0x7778
   19acc: e59fb080     	ldr	r11, [pc, #0x80]        @ 0x19b54 <_ZN28CApplicationExecutionControlC2Ev+0x278>
   19ad0: e1a00008     	mov	r0, r8
   19ad4: e795100b     	ldr	r1, [r5, r11]
   19ad8: e281e008     	add	lr, r1, #8
   19adc: e584e010     	str	lr, [r4, #0x10]
   19ae0: ebffe21c     	bl	0x12358 <_ZN21ICommunicationChannelD2Ev@plt> @ imm = #-0x7790
   19ae4: e59d000c     	ldr	r0, [sp, #0xc]
   19ae8: e2802008     	add	r2, r0, #8
   19aec: e1a00004     	mov	r0, r4
   19af0: e5842000     	str	r2, [r4]
   19af4: ebffe42a     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0x6f58
   19af8: ebffe294     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0x75b0
   19afc: eaffffec     	b	0x19ab4 <_ZN28CApplicationExecutionControlC2Ev+0x1d8> @ imm = #-0x50
   19b00: eafffff1     	b	0x19acc <_ZN28CApplicationExecutionControlC2Ev+0x1f0> @ imm = #-0x3c
   19b04: eafffff6     	b	0x19ae4 <_ZN28CApplicationExecutionControlC2Ev+0x208> @ imm = #-0x28
   19b08: e1a00007     	mov	r0, r7
   19b0c: ebffe33a     	bl	0x127fc <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x7318
   19b10: e1a0000b     	mov	r0, r11
   19b14: ebffe2b4     	bl	0x125ec <_ZN7QThreadD1Ev@plt> @ imm = #-0x7530
   19b18: e1a0000a     	mov	r0, r10
   19b1c: ebffe17a     	bl	0x1210c <_ZN19CApplicationManagerD1Ev@plt> @ imm = #-0x7a18
   19b20: eaffffe1     	b	0x19aac <_ZN28CApplicationExecutionControlC2Ev+0x1d0> @ imm = #-0x7c
   19b24: eafffff9     	b	0x19b10 <_ZN28CApplicationExecutionControlC2Ev+0x234> @ imm = #-0x1c
   19b28: eafffffa     	b	0x19b18 <_ZN28CApplicationExecutionControlC2Ev+0x23c> @ imm = #-0x18
   19b2c: 00032dfc     	strdeq	r2, r3, [r3], -r12
   19b30: 000006e0     	andeq	r0, r0, r0, ror #13
   19b34: 00000818     	andeq	r0, r0, r8, lsl r8
   19b38: 00000990     	muleq	r0, r0, r9
   19b3c: 0000072c     	andeq	r0, r0, r12, lsr #14
   19b40: 00020b54     	andeq	r0, r2, r4, asr r11
   19b44: 00000708     	andeq	r0, r0, r8, lsl #14
   19b48: 0000069c     	muleq	r0, r12, r6
   19b4c: 000215e4     	andeq	r1, r2, r4, ror #11
   19b50: 00000814     	andeq	r0, r0, r4, lsl r8
   19b54: 000006a4     	andeq	r0, r0, r4, lsr #13
