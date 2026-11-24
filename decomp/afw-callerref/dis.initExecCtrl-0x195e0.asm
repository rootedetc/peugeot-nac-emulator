
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

000195e0 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv>:
   195e0: e59f32d4     	ldr	r3, [pc, #0x2d4]        @ 0x198bc <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2dc>
   195e4: e59f12d4     	ldr	r1, [pc, #0x2d4]        @ 0x198c0 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2e0>
   195e8: e08f3003     	add	r3, pc, r3
   195ec: e59f22d0     	ldr	r2, [pc, #0x2d0]        @ 0x198c4 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2e4>
   195f0: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
   195f4: e24dde82     	sub	sp, sp, #2080
   195f8: e7938001     	ldr	r8, [r3, r1]
   195fc: e1a06000     	mov	r6, r0
   19600: e24dd00c     	sub	sp, sp, #12
   19604: e5980000     	ldr	r0, [r8]
   19608: e58d0824     	str	r0, [sp, #0x824]
   1960c: e7937002     	ldr	r7, [r3, r2]
   19610: e5974008     	ldr	r4, [r7, #0x8]
   19614: e3540000     	cmp	r4, #0
   19618: 0a000002     	beq	0x19628 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x48> @ imm = #0x8
   1961c: e1d450d0     	ldrsb	r5, [r4]
   19620: e3550004     	cmp	r5, #4
   19624: ca000081     	bgt	0x19830 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x250> @ imm = #0x204
   19628: e28d5008     	add	r5, sp, #8
   1962c: e2454004     	sub	r4, r5, #4
   19630: e1a00004     	mov	r0, r4
   19634: ebffe39b     	bl	0x124a8 <_ZN15QDBusConnection9systemBusEv@plt> @ imm = #-0x7194
   19638: e59f3288     	ldr	r3, [pc, #0x288]        @ 0x198c8 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2e8>
   1963c: e3a01038     	mov	r1, #56
   19640: e08f0003     	add	r0, pc, r3
   19644: ebffe2a4     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x7570
   19648: e58d0008     	str	r0, [sp, #0x8]
   1964c: e1a01005     	mov	r1, r5
   19650: e1a00004     	mov	r0, r4
   19654: e2862020     	add	r2, r6, #32
   19658: e3a03030     	mov	r3, #48
   1965c: ebffe337     	bl	0x12340 <_ZN15QDBusConnection14registerObjectERK7QStringP7QObject6QFlagsINS_14RegisterOptionEE@plt> @ imm = #-0x7324
   19660: e1a09000     	mov	r9, r0
   19664: e59d0008     	ldr	r0, [sp, #0x8]
   19668: e590e000     	ldr	lr, [r0]
   1966c: e35e0000     	cmp	lr, #0
   19670: 1a000044     	bne	0x19788 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x1a8> @ imm = #0x110
   19674: e3a01002     	mov	r1, #2
   19678: e3a02004     	mov	r2, #4
   1967c: ebffe2e7     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x7464
   19680: e1a00004     	mov	r0, r4
   19684: ebffe22b     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x7754
   19688: e1a00004     	mov	r0, r4
   1968c: ebffe385     	bl	0x124a8 <_ZN15QDBusConnection9systemBusEv@plt> @ imm = #-0x71ec
   19690: e59f1234     	ldr	r1, [pc, #0x234]        @ 0x198cc <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2ec>
   19694: e08f0001     	add	r0, pc, r1
   19698: e3a0103b     	mov	r1, #59
   1969c: ebffe28e     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x75c8
   196a0: e58d0008     	str	r0, [sp, #0x8]
   196a4: e1a01005     	mov	r1, r5
   196a8: e1a00004     	mov	r0, r4
   196ac: e2862010     	add	r2, r6, #16
   196b0: e3a03030     	mov	r3, #48
   196b4: ebffe321     	bl	0x12340 <_ZN15QDBusConnection14registerObjectERK7QStringP7QObject6QFlagsINS_14RegisterOptionEE@plt> @ imm = #-0x737c
   196b8: e59d3008     	ldr	r3, [sp, #0x8]
   196bc: e0000009     	and	r0, r0, r9
   196c0: e6ef9070     	uxtb	r9, r0
   196c4: e593c000     	ldr	r12, [r3]
   196c8: e35c0000     	cmp	r12, #0
   196cc: 1a000022     	bne	0x1975c <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x17c> @ imm = #0x88
   196d0: e1a00003     	mov	r0, r3
   196d4: e3a01002     	mov	r1, #2
   196d8: e3a02004     	mov	r2, #4
   196dc: ebffe2cf     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x74c4
   196e0: e1a00004     	mov	r0, r4
   196e4: ebffe213     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x77b4
   196e8: e3590000     	cmp	r9, #0
   196ec: 1a000030     	bne	0x197b4 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x1d4> @ imm = #0xc0
   196f0: e5976008     	ldr	r6, [r7, #0x8]
   196f4: e3560000     	cmp	r6, #0
   196f8: 0a00000f     	beq	0x1973c <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x15c> @ imm = #0x3c
   196fc: e1d640d0     	ldrsb	r4, [r6]
   19700: e3540000     	cmp	r4, #0
   19704: da00000c     	ble	0x1973c <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x15c> @ imm = #0x30
   19708: e1a00007     	mov	r0, r7
   1970c: e28d700c     	add	r7, sp, #12
   19710: e3a02001     	mov	r2, #1
   19714: e1a01007     	mov	r1, r7
   19718: ebffe12b     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x7b54
   1971c: e3500000     	cmp	r0, #0
   19720: da000005     	ble	0x1973c <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x15c> @ imm = #0x14
   19724: e59f51a4     	ldr	r5, [pc, #0x1a4]        @ 0x198d0 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2f0>
   19728: e1a00007     	mov	r0, r7
   1972c: e08f1005     	add	r1, pc, r5
   19730: ebffe4df     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x6c84
   19734: e1a00007     	mov	r0, r7
   19738: ebffe315     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x73ac
   1973c: e59de824     	ldr	lr, [sp, #0x824]
   19740: e1a00009     	mov	r0, r9
   19744: e5988000     	ldr	r8, [r8]
   19748: e15e0008     	cmp	lr, r8
   1974c: 1a00004a     	bne	0x1987c <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x29c> @ imm = #0x128
   19750: e28dde82     	add	sp, sp, #2080
   19754: e28dd00c     	add	sp, sp, #12
   19758: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
   1975c: e37c0001     	cmn	r12, #1
   19760: 0affffde     	beq	0x196e0 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x100> @ imm = #-0x88
   19764: e193ef9f     	ldrex	lr, [r3]
   19768: e24ee001     	sub	lr, lr, #1
   1976c: e1831f9e     	strex	r1, lr, [r3]
   19770: e3310000     	teq	r1, #0
   19774: 1afffffa     	bne	0x19764 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x184> @ imm = #-0x18
   19778: e35e0000     	cmp	lr, #0
   1977c: 1affffd7     	bne	0x196e0 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x100> @ imm = #-0xa4
   19780: e59d3008     	ldr	r3, [sp, #0x8]
   19784: eaffffd1     	b	0x196d0 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0xf0> @ imm = #-0xbc
   19788: e37e0001     	cmn	lr, #1
   1978c: 0affffbb     	beq	0x19680 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0xa0> @ imm = #-0x114
   19790: e1902f9f     	ldrex	r2, [r0]
   19794: e2422001     	sub	r2, r2, #1
   19798: e1801f92     	strex	r1, r2, [r0]
   1979c: e3310000     	teq	r1, #0
   197a0: 1afffffa     	bne	0x19790 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x1b0> @ imm = #-0x18
   197a4: e3520000     	cmp	r2, #0
   197a8: 1affffb4     	bne	0x19680 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0xa0> @ imm = #-0x130
   197ac: e59d0008     	ldr	r0, [sp, #0x8]
   197b0: eaffffaf     	b	0x19674 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x94> @ imm = #-0x144
   197b4: e1a00006     	mov	r0, r6
   197b8: e2864f92     	add	r4, r6, #584
   197bc: ebffe4a7     	bl	0x12a60 <_ZN28CApplicationExecutionControl16setupConnectionsEv@plt> @ imm = #-0x6d64
   197c0: e59f210c     	ldr	r2, [pc, #0x10c]        @ 0x198d4 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2f4>
   197c4: e3a01028     	mov	r1, #40
   197c8: e08f0002     	add	r0, pc, r2
   197cc: ebffe242     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x76f8
   197d0: e1a01005     	mov	r1, r5
   197d4: e58d0008     	str	r0, [sp, #0x8]
   197d8: e1a00004     	mov	r0, r4
   197dc: ebffe580     	bl	0x12de4 <_ZN7QObject13setObjectNameERK7QString@plt> @ imm = #-0x6a00
   197e0: e59d0008     	ldr	r0, [sp, #0x8]
   197e4: e5901000     	ldr	r1, [r0]
   197e8: e3510000     	cmp	r1, #0
   197ec: 0a00001e     	beq	0x1986c <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x28c> @ imm = #0x78
   197f0: e3710001     	cmn	r1, #1
   197f4: 0a000006     	beq	0x19814 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x234> @ imm = #0x18
   197f8: e190cf9f     	ldrex	r12, [r0]
   197fc: e24cc001     	sub	r12, r12, #1
   19800: e1801f9c     	strex	r1, r12, [r0]
   19804: e3310000     	teq	r1, #0
   19808: 1afffffa     	bne	0x197f8 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x218> @ imm = #-0x18
   1980c: e35c0000     	cmp	r12, #0
   19810: 0a000014     	beq	0x19868 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x288> @ imm = #0x50
   19814: e286002c     	add	r0, r6, #44
   19818: e1a01004     	mov	r1, r4
   1981c: ebffe207     	bl	0x12040 <_ZN7QObject12moveToThreadEP7QThread@plt> @ imm = #-0x77e4
   19820: e2860060     	add	r0, r6, #96
   19824: e1a01004     	mov	r1, r4
   19828: ebffe204     	bl	0x12040 <_ZN7QObject12moveToThreadEP7QThread@plt> @ imm = #-0x77f0
   1982c: eaffffc2     	b	0x1973c <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x15c> @ imm = #-0xf8
   19830: e28d900c     	add	r9, sp, #12
   19834: e1a00007     	mov	r0, r7
   19838: e3a02005     	mov	r2, #5
   1983c: e1a01009     	mov	r1, r9
   19840: ebffe0e1     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x7c7c
   19844: e3500000     	cmp	r0, #0
   19848: daffff76     	ble	0x19628 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x48> @ imm = #-0x228
   1984c: e59fc084     	ldr	r12, [pc, #0x84]        @ 0x198d8 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2f8>
   19850: e1a00009     	mov	r0, r9
   19854: e08f100c     	add	r1, pc, r12
   19858: ebffe495     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x6dac
   1985c: e1a00009     	mov	r0, r9
   19860: ebffe2cb     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x74d4
   19864: eaffff6f     	b	0x19628 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x48> @ imm = #-0x244
   19868: e59d0008     	ldr	r0, [sp, #0x8]
   1986c: e3a01002     	mov	r1, #2
   19870: e3a02004     	mov	r2, #4
   19874: ebffe269     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x765c
   19878: eaffffe5     	b	0x19814 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x234> @ imm = #-0x6c
   1987c: ebffe32d     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x734c
   19880: e1a00005     	mov	r0, r5
   19884: ebffe502     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0x6bf8
   19888: e1a00004     	mov	r0, r4
   1988c: ebffe1a9     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x795c
   19890: ebffe32e     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0x7348
   19894: eafffffb     	b	0x19888 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2a8> @ imm = #-0x14
   19898: e1a00005     	mov	r0, r5
   1989c: ebffe4fc     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0x6c10
   198a0: e1a00004     	mov	r0, r4
   198a4: ebffe1a3     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x7974
   198a8: ebffe328     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0x7360
   198ac: eafffffb     	b	0x198a0 <_ZN28CApplicationExecutionControl26initializeExecutionControlEv+0x2c0> @ imm = #-0x14
   198b0: e1a00005     	mov	r0, r5
   198b4: ebffe4f6     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0x6c28
   198b8: ebffe324     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0x7370
   198bc: 00033108     	andeq	r3, r3, r8, lsl #2
   198c0: 000006e0     	andeq	r0, r0, r0, ror #13
   198c4: 0000072c     	andeq	r0, r0, r12, lsr #14
   198c8: 00021974     	andeq	r1, r2, r4, ror r9
   198cc: 0002195c     	andeq	r1, r2, r12, asr r9
   198d0: 00021900     	andeq	r1, r2, r0, lsl #18
   198d4: 000212e0     	andeq	r1, r2, r0, ror #5
   198d8: 00021724     	andeq	r1, r2, r4, lsr #14
