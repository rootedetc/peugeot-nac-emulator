
usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

0001da60 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE>:
   1da60: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   1da64: e1a0a000     	mov	r10, r0
   1da68: e59f5238     	ldr	r5, [pc, #0x238]        @ 0x1dca8 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x248>   ; literal 0x1dca8 = 0x2ec78
   1da6c: e24dde85     	sub	sp, sp, #2128
   1da70: e59f3234     	ldr	r3, [pc, #0x234]        @ 0x1dcac <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x24c>   ; literal 0x1dcac = 0x6e0
   1da74: e24dd004     	sub	sp, sp, #4
   1da78: e08f5005     	add	r5, pc, r5
   1da7c: e59f222c     	ldr	r2, [pc, #0x22c]        @ 0x1dcb0 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x250>   ; literal 0x1dcb0 = 0x72c
   1da80: e1a0b001     	mov	r11, r1
   1da84: e7959003     	ldr	r9, [r5, r3]
   1da88: e5990000     	ldr	r0, [r9]
   1da8c: e58d084c     	str	r0, [sp, #0x84c]
   1da90: e7950002     	ldr	r0, [r5, r2]
   1da94: e5904008     	ldr	r4, [r0, #0x8]
   1da98: e3540000     	cmp	r4, #0
   1da9c: 0a000002     	beq	0x1daac <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x4c> @ imm = #0x8
   1daa0: e1d460d0     	ldrsb	r6, [r4]
   1daa4: e3560003     	cmp	r6, #3
   1daa8: ca00005b     	bgt	0x1dc1c <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x1bc> @ imm = #0x16c
   1daac: e28d7010     	add	r7, sp, #16
   1dab0: e28d6020     	add	r6, sp, #32
   1dab4: e247800c     	sub	r8, r7, #12
   1dab8: e2464004     	sub	r4, r6, #4
   1dabc: e1a0100a     	mov	r1, r10
   1dac0: e1a00008     	mov	r0, r8
   1dac4: ebffd47b     	bl	0x12cb8 <_ZN15CallerReferenceC1ER21ICommunicationChannel@plt> @ imm = #-0xae14
   1dac8: e1a00004     	mov	r0, r4
   1dacc: e3a01000     	mov	r1, #0
   1dad0: ebffd328     	bl	0x12778 <_ZN7QObjectC2EPS_@plt> @ imm = #-0xb360
   1dad4: e59fc1d8     	ldr	r12, [pc, #0x1d8]       @ 0x1dcb4 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x254>   ; literal 0x1dcb4 = 0x8f0
   1dad8: e2860004     	add	r0, r6, #4
   1dadc: e2471004     	sub	r1, r7, #4
   1dae0: e795500c     	ldr	r5, [r5, r12]
   1dae4: e285e008     	add	lr, r5, #8
   1dae8: e58de01c     	str	lr, [sp, #0x1c]
   1daec: ebffd39c     	bl	0x12964 <_ZN12QDBusMessageC1ERKS_@plt> @ imm = #-0xb190
   1daf0: e59d3010     	ldr	r3, [sp, #0x10]
   1daf4: e5932000     	ldr	r2, [r3]   ; [r3=0x1dcac+0x0] = 0x6e0
   1daf8: e58d3028     	str	r3, [sp, #0x28]
   1dafc: e2820001     	add	r0, r2, #1
   1db00: e3500001     	cmp	r0, #1
   1db04: 9a000004     	bls	0x1db1c <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0xbc> @ imm = #0x10
   1db08: e1932f9f     	ldrex	r2, [r3]
   1db0c: e2822001     	add	r2, r2, #1
   1db10: e1831f92     	strex	r1, r2, [r3]
   1db14: e3310000     	teq	r1, #0
   1db18: 1afffffa     	bne	0x1db08 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0xa8> @ imm = #-0x18
   1db1c: e5ddc018     	ldrb	r12, [sp, #0x18]
   1db20: e1a0000a     	mov	r0, r10
   1db24: e59da014     	ldr	r10, [sp, #0x14]
   1db28: e1a0100b     	mov	r1, r11
   1db2c: e1a02004     	mov	r2, r4
   1db30: e6efb07c     	uxtb	r11, r12
   1db34: e5cdb030     	strb	r11, [sp, #0x30]
   1db38: e58da02c     	str	r10, [sp, #0x2c]
   1db3c: ebffd1f0     	bl	0x12304 <_ZN26CApplicationControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference@plt> @ imm = #-0xb840
   1db40: e59d0028     	ldr	r0, [sp, #0x28]
   1db44: e2851008     	add	r1, r5, #8
   1db48: e58d101c     	str	r1, [sp, #0x1c]
   1db4c: e590e000     	ldr	lr, [r0]
   1db50: e35e0000     	cmp	lr, #0
   1db54: 1a00001a     	bne	0x1dbc4 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x164> @ imm = #0x68
   1db58: e3a01002     	mov	r1, #2
   1db5c: e3a02004     	mov	r2, #4
   1db60: ebffd1ae     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xb948
   1db64: e2860004     	add	r0, r6, #4
   1db68: ebffd191     	bl	0x121b4 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0xb9bc
   1db6c: e1a00004     	mov	r0, r4
   1db70: ebffd40b     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0xafd4
   1db74: e59d0010     	ldr	r0, [sp, #0x10]
   1db78: e2854008     	add	r4, r5, #8
   1db7c: e58d4004     	str	r4, [sp, #0x4]
   1db80: e5906000     	ldr	r6, [r0]
   1db84: e3560000     	cmp	r6, #0
   1db88: 1a000018     	bne	0x1dbf0 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x190> @ imm = #0x60
   1db8c: e3a01002     	mov	r1, #2
   1db90: e3a02004     	mov	r2, #4
   1db94: ebffd1a1     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xb97c
   1db98: e2470004     	sub	r0, r7, #4
   1db9c: ebffd184     	bl	0x121b4 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0xb9f0
   1dba0: e1a00008     	mov	r0, r8
   1dba4: ebffd3fe     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0xb008
   1dba8: e59d884c     	ldr	r8, [sp, #0x84c]
   1dbac: e5999000     	ldr	r9, [r9]
   1dbb0: e1580009     	cmp	r8, r9
   1dbb4: 1a000025     	bne	0x1dc50 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x1f0> @ imm = #0x94
   1dbb8: e28dde85     	add	sp, sp, #2128
   1dbbc: e28dd004     	add	sp, sp, #4
   1dbc0: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   1dbc4: e37e0001     	cmn	lr, #1
   1dbc8: 0affffe5     	beq	0x1db64 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x104> @ imm = #-0x6c
   1dbcc: e1903f9f     	ldrex	r3, [r0]
   1dbd0: e2433001     	sub	r3, r3, #1
   1dbd4: e1802f93     	strex	r2, r3, [r0]
   1dbd8: e3320000     	teq	r2, #0
   1dbdc: 1afffffa     	bne	0x1dbcc <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x16c> @ imm = #-0x18
   1dbe0: e3530000     	cmp	r3, #0
   1dbe4: 1affffde     	bne	0x1db64 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x104> @ imm = #-0x88
   1dbe8: e59d0028     	ldr	r0, [sp, #0x28]
   1dbec: eaffffd9     	b	0x1db58 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0xf8> @ imm = #-0x9c
   1dbf0: e3760001     	cmn	r6, #1
   1dbf4: 0affffe7     	beq	0x1db98 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x138> @ imm = #-0x64
   1dbf8: e1905f9f     	ldrex	r5, [r0]
   1dbfc: e2455001     	sub	r5, r5, #1
   1dc00: e1802f95     	strex	r2, r5, [r0]
   1dc04: e3320000     	teq	r2, #0
   1dc08: 1afffffa     	bne	0x1dbf8 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x198> @ imm = #-0x18
   1dc0c: e3550000     	cmp	r5, #0
   1dc10: 1affffe0     	bne	0x1db98 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x138> @ imm = #-0x80
   1dc14: e59d0010     	ldr	r0, [sp, #0x10]
   1dc18: eaffffdb     	b	0x1db8c <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x12c> @ imm = #-0x94
   1dc1c: e28d7034     	add	r7, sp, #52
   1dc20: e3a02004     	mov	r2, #4
   1dc24: e1a01007     	mov	r1, r7
   1dc28: ebffcfe7     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0xc064
   1dc2c: e3500000     	cmp	r0, #0
   1dc30: daffff9d     	ble	0x1daac <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x4c> @ imm = #-0x18c
   1dc34: e59f807c     	ldr	r8, [pc, #0x7c]         @ 0x1dcb8 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x258>   ; literal 0x1dcb8 = 0x1d4f0
   1dc38: e1a00007     	mov	r0, r7
   1dc3c: e08f1008     	add	r1, pc, r8
   1dc40: ebffd39b     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0xb194
   1dc44: e1a00007     	mov	r0, r7
   1dc48: ebffd1d1     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0xb8bc
   1dc4c: eaffff96     	b	0x1daac <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x4c> @ imm = #-0x1a8
   1dc50: ebffd238     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xb720
   1dc54: e1a00008     	mov	r0, r8
   1dc58: ebffd3d1     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0xb0bc
   1dc5c: ebffd23b     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0xb714
   1dc60: e2880008     	add	r0, r8, #8
   1dc64: ebffd152     	bl	0x121b4 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0xbab8
   1dc68: eafffff9     	b	0x1dc54 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x1f4> @ imm = #-0x1c
   1dc6c: e1a00004     	mov	r0, r4
   1dc70: ebffd3cb     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0xb0d4
   1dc74: e1a00008     	mov	r0, r8
   1dc78: ebffd2b5     	bl	0x12754 <_ZN15CallerReferenceD1Ev@plt> @ imm = #-0xb52c
   1dc7c: ebffd233     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0xb734
   1dc80: e2860004     	add	r0, r6, #4
   1dc84: ebffd14a     	bl	0x121b4 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0xbad8
   1dc88: eafffff7     	b	0x1dc6c <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x20c> @ imm = #-0x24
   1dc8c: e1a00004     	mov	r0, r4
   1dc90: ebffd2af     	bl	0x12754 <_ZN15CallerReferenceD1Ev@plt> @ imm = #-0xb544
   1dc94: eafffff6     	b	0x1dc74 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x214> @ imm = #-0x28
   1dc98: e1a00004     	mov	r0, r4
   1dc9c: ebffd3c0     	bl	0x12ba4 <_ZN7QObjectD2Ev@plt> @ imm = #-0xb100
   1dca0: eafffff3     	b	0x1dc74 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x214> @ imm = #-0x34
   1dca4: eafffff2     	b	0x1dc74 <_ZN26CApplicationControlService21onRegisterApplicationERKN26NApplicationControlService20SApplicationMetadataERyRNS0_19SApplicationContextE+0x214> @ imm = #-0x38
   1dca8: 0002ec78     	andeq	lr, r2, r8, ror r12
   1dcac: 000006e0     	andeq	r0, r0, r0, ror #13
   1dcb0: 0000072c     	andeq	r0, r0, r12, lsr #14
   1dcb4: 000008f0     	strdeq	r0, r1, [r0], -r0
   1dcb8: 0001d4f0     	strdeq	sp, lr, [r1], -r0
