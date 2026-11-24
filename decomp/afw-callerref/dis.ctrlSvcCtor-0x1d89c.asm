
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

0001d89c <_ZN26CApplicationControlServiceC2EP7QObject>:
   1d89c: e92d4070     	push	{r4, r5, r6, lr}
   1d8a0: e24dde82     	sub	sp, sp, #2080
   1d8a4: e59f40c4     	ldr	r4, [pc, #0xc4]         @ 0x1d970 <_ZN26CApplicationControlServiceC2EP7QObject+0xd4>
   1d8a8: e3a01000     	mov	r1, #0
   1d8ac: e59f30c0     	ldr	r3, [pc, #0xc0]         @ 0x1d974 <_ZN26CApplicationControlServiceC2EP7QObject+0xd8>
   1d8b0: e1a05000     	mov	r5, r0
   1d8b4: e08f4004     	add	r4, pc, r4
   1d8b8: e7946003     	ldr	r6, [r4, r3]
   1d8bc: e5962000     	ldr	r2, [r6]
   1d8c0: e58d281c     	str	r2, [sp, #0x81c]
   1d8c4: ebffd3ab     	bl	0x12778 <_ZN7QObjectC2EPS_@plt> @ imm = #-0xb154
   1d8c8: e2850008     	add	r0, r5, #8
   1d8cc: ebffd1ae     	bl	0x11f8c <_ZN12QDBusContextC2Ev@plt> @ imm = #-0xb948
   1d8d0: e59f00a0     	ldr	r0, [pc, #0xa0]         @ 0x1d978 <_ZN26CApplicationControlServiceC2EP7QObject+0xdc>
   1d8d4: e7941000     	ldr	r1, [r4, r0]
   1d8d8: e281c008     	add	r12, r1, #8
   1d8dc: e585c000     	str	r12, [r5]
   1d8e0: ebffd269     	bl	0x1228c <_Z38registerApplicationControlServiceTypesv@plt> @ imm = #-0xb65c
   1d8e4: e59fe090     	ldr	lr, [pc, #0x90]         @ 0x1d97c <_ZN26CApplicationControlServiceC2EP7QObject+0xe0>
   1d8e8: e794000e     	ldr	r0, [r4, lr]
   1d8ec: e5904008     	ldr	r4, [r0, #0x8]
   1d8f0: e3540000     	cmp	r4, #0
   1d8f4: 0a000002     	beq	0x1d904 <_ZN26CApplicationControlServiceC2EP7QObject+0x68> @ imm = #0x8
   1d8f8: e1d430d0     	ldrsb	r3, [r4]
   1d8fc: e3530003     	cmp	r3, #3
   1d900: ca000006     	bgt	0x1d920 <_ZN26CApplicationControlServiceC2EP7QObject+0x84> @ imm = #0x18
   1d904: e59d181c     	ldr	r1, [sp, #0x81c]
   1d908: e1a00005     	mov	r0, r5
   1d90c: e5965000     	ldr	r5, [r6]
   1d910: e1510005     	cmp	r1, r5
   1d914: 1a00000e     	bne	0x1d954 <_ZN26CApplicationControlServiceC2EP7QObject+0xb8> @ imm = #0x38
   1d918: e28dde82     	add	sp, sp, #2080
   1d91c: e8bd8070     	pop	{r4, r5, r6, pc}
   1d920: e28d4004     	add	r4, sp, #4
   1d924: e3a02004     	mov	r2, #4
   1d928: e1a01004     	mov	r1, r4
   1d92c: ebffd0a6     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0xbd68
   1d930: e3500000     	cmp	r0, #0
   1d934: dafffff2     	ble	0x1d904 <_ZN26CApplicationControlServiceC2EP7QObject+0x68> @ imm = #-0x38
   1d938: e59f2040     	ldr	r2, [pc, #0x40]         @ 0x1d980 <_ZN26CApplicationControlServiceC2EP7QObject+0xe4>
   1d93c: e1a00004     	mov	r0, r4
   1d940: e08f1002     	add	r1, pc, r2
   1d944: ebffd45a     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0xae98
   1d948: e1a00004     	mov	r0, r4
   1d94c: ebffd290     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0xb5c0
   1d950: eaffffeb     	b	0x1d904 <_ZN26CApplicationControlServiceC2EP7QObject+0x68> @ imm = #-0x54
   1d954: ebffd2f7     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xb424
   1d958: e1a00005     	mov	r0, r5
   1d95c: ebffd27d     	bl	0x12358 <_ZN21ICommunicationChannelD2Ev@plt> @ imm = #-0xb60c
   1d960: ebffd2fa     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0xb418
   1d964: e1a00005     	mov	r0, r5
   1d968: ebffd48d     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0xadcc
   1d96c: ebffd2f7     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0xb424
   1d970: 0002ee3c     	andeq	lr, r2, r12, lsr lr
   1d974: 000006e0     	andeq	r0, r0, r0, ror #13
   1d978: 00000814     	andeq	r0, r0, r4, lsl r8
   1d97c: 0000072c     	andeq	r0, r0, r12, lsr #14
   1d980: 0001d778     	andeq	sp, r1, r8, ror r7
