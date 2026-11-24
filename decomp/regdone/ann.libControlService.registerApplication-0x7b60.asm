
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/libControlService.so:	file format elf32-littlearm

Disassembly of section .text:

00007b60 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE>:
    7b60: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
    7b64: e1a06000     	mov	r6, r0
    7b68: e59f42a4     	ldr	r4, [pc, #0x2a4]        @ 0x7e14 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2b4> ; lit@0x7e14 =0xe778
    7b6c: e24ddd21     	sub	sp, sp, #2112
    7b70: e59f32a0     	ldr	r3, [pc, #0x2a0]        @ 0x7e18 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2b8> ; lit@0x7e18 =0x228
    7b74: e24dd00c     	sub	sp, sp, #12
    7b78: e08f4004     	add	r4, pc, r4
    7b7c: e59f2298     	ldr	r2, [pc, #0x298]        @ 0x7e1c <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2bc> ; lit@0x7e1c =0x2c8
    7b80: e1a08001     	mov	r8, r1
    7b84: e7945003     	ldr	r5, [r4, r3] ; [r4+0x228] 0x16520 SYM __stack_chk_guard
    7b88: e5950000     	ldr	r0, [r5] ; [r5+0x0] 0x16520 SYM __stack_chk_guard
    7b8c: e58d0844     	str	r0, [sp, #0x844]
    7b90: e7947002     	ldr	r7, [r4, r2] ; [r4+0x2c8] 0x165c0 SYM controlServiceContext
    7b94: e5979008     	ldr	r9, [r7, #0x8] ; [r7+0x8] 0x165c8 SYM _ITM_registerTMCloneTable
    7b98: e3590000     	cmp	r9, #0
    7b9c: 0a000002     	beq	0x7bac <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x4c> @ imm = #0x8
    7ba0: e1d9c0d0     	ldrsb	r12, [r9]
    7ba4: e35c0003     	cmp	r12, #3
    7ba8: ca00000b     	bgt	0x7bdc <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x7c> @ imm = #0x2c
    7bac: e5d63038     	ldrb	r3, [r6, #0x38]
    7bb0: e3530000     	cmp	r3, #0
    7bb4: 03a04004     	moveq	r4, #4
    7bb8: 1a000018     	bne	0x7c20 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0xc0> @ imm = #0x60
    7bbc: e59d9844     	ldr	r9, [sp, #0x844]
    7bc0: e1a00004     	mov	r0, r4
    7bc4: e5955000     	ldr	r5, [r5] ; [r5+0x0] 0x16520 SYM __stack_chk_guard
    7bc8: e1590005     	cmp	r9, r5
    7bcc: 1a000083     	bne	0x7de0 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x280> @ imm = #0x20c
    7bd0: e28ddd21     	add	sp, sp, #2112
    7bd4: e28dd00c     	add	sp, sp, #12
    7bd8: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
    7bdc: e28d902c     	add	r9, sp, #44
    7be0: e1a00007     	mov	r0, r7
    7be4: e3a02004     	mov	r2, #4
    7be8: e1a01009     	mov	r1, r9
    7bec: ebfff70b     	bl	0x5820 <dlt_user_log_write_start@plt> @ imm = #-0x23d4
    7bf0: e3500000     	cmp	r0, #0
    7bf4: daffffec     	ble	0x7bac <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x4c> @ imm = #-0x50
    7bf8: e59fe220     	ldr	lr, [pc, #0x220]        @ 0x7e20 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2c0> ; lit@0x7e20 =0x4bcc
    7bfc: e1a00009     	mov	r0, r9
    7c00: e08f100e     	add	r1, pc, lr
    7c04: ebfff822     	bl	0x5c94 <dlt_user_log_write_string@plt> @ imm = #-0x1f78
    7c08: e1a00009     	mov	r0, r9
    7c0c: ebfff799     	bl	0x5a78 <dlt_user_log_write_finish@plt> @ imm = #-0x219c
    7c10: e5d63038     	ldrb	r3, [r6, #0x38]
    7c14: e3530000     	cmp	r3, #0
    7c18: 03a04004     	moveq	r4, #4
    7c1c: 0affffe6     	beq	0x7bbc <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x5c> @ imm = #-0x68
    7c20: e59f21fc     	ldr	r2, [pc, #0x1fc]        @ 0x7e24 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2c4> ; lit@0x7e24 =0x258
    7c24: e59f01fc     	ldr	r0, [pc, #0x1fc]        @ 0x7e28 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2c8> ; lit@0x7e28 =0x2a4
    7c28: e7941002     	ldr	r1, [r4, r2]
    7c2c: e58d100c     	str	r1, [sp, #0xc]
    7c30: e7944000     	ldr	r4, [r4, r0]
    7c34: e5941000     	ldr	r1, [r4]
    7c38: f57ff05f     	dmb	sy
    7c3c: e3510000     	cmp	r1, #0
    7c40: 0a00005a     	beq	0x7db0 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x250> @ imm = #0x168
    7c44: e28d4018     	add	r4, sp, #24
    7c48: e1a02008     	mov	r2, r8
    7c4c: e3a03000     	mov	r3, #0
    7c50: e28d900c     	add	r9, sp, #12
    7c54: e1a00004     	mov	r0, r4
    7c58: ebfff795     	bl	0x5ab4 <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x21ac
    7c5c: e244900c     	sub	r9, r4, #12
    7c60: e1a01004     	mov	r1, r4
    7c64: e1a00009     	mov	r0, r9
    7c68: ebfff7b8     	bl	0x5b50 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x2120
    7c6c: e1a00004     	mov	r0, r4
    7c70: ebfff747     	bl	0x5994 <_ZN8QVariantD1Ev@plt> @ imm = #-0x22e4
    7c74: e59f81b0     	ldr	r8, [pc, #0x1b0]        @ 0x7e2c <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2cc> ; lit@0x7e2c =0x4b74
    7c78: e3a01015     	mov	r1, #21
    7c7c: e08f0008     	add	r0, pc, r8
    7c80: ebfff74c     	bl	0x59b8 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x22d0
    7c84: e2448004     	sub	r8, r4, #4
    7c88: e58d0010     	str	r0, [sp, #0x10]
    7c8c: e2444008     	sub	r4, r4, #8
    7c90: e286101c     	add	r1, r6, #28
    7c94: e58d4000     	str	r4, [sp]
    7c98: e1a00008     	mov	r0, r8
    7c9c: e2862020     	add	r2, r6, #32
    7ca0: e2863024     	add	r3, r6, #36
    7ca4: ebfff7a0     	bl	0x5b2c <_ZN12QDBusMessage16createMethodCallERK7QStringS2_S2_S2_@plt> @ imm = #-0x2180
    7ca8: e59de00c     	ldr	lr, [sp, #0xc]
    7cac: e59e200c     	ldr	r2, [lr, #0xc] ; [r14+0xc] 0x7e2c =0x4b74
    7cb0: e59e3008     	ldr	r3, [lr, #0x8] ; [r14+0x8] 0x7e28 =0x2a4
    7cb4: e0630002     	rsb	r0, r3, r2
    7cb8: e3500000     	cmp	r0, #0
    7cbc: da000002     	ble	0x7ccc <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x16c> @ imm = #0x8
    7cc0: e1a00008     	mov	r0, r8
    7cc4: e1a01009     	mov	r1, r9
    7cc8: ebfff842     	bl	0x5dd8 <_ZN12QDBusMessage12setArgumentsERK5QListI8QVariantE@plt> @ imm = #-0x1ef8
    7ccc: e59f115c     	ldr	r1, [pc, #0x15c]        @ 0x7e30 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2d0> ; lit@0x7e30 =0x4a18
    7cd0: e2860028     	add	r0, r6, #40
    7cd4: e1a02006     	mov	r2, r6
    7cd8: e59f6154     	ldr	r6, [pc, #0x154]        @ 0x7e34 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2d4> ; lit@0x7e34 =0x4b18
    7cdc: e08fc001     	add	r12, pc, r1
    7ce0: e3e0e000     	mvn	lr, #0
    7ce4: e1a01008     	mov	r1, r8
    7ce8: e58de004     	str	lr, [sp, #0x4]
    7cec: e58dc000     	str	r12, [sp]
    7cf0: e08f3006     	add	r3, pc, r6
    7cf4: ebfff7c5     	bl	0x5c10 <_ZNK15QDBusConnection16callWithCallbackERK12QDBusMessageP7QObjectPKcS6_i@plt> @ imm = #-0x20ec
    7cf8: e1a06000     	mov	r6, r0
    7cfc: e1a00008     	mov	r0, r8
    7d00: ebfff73e     	bl	0x5a00 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x2308
    7d04: e59d0010     	ldr	r0, [sp, #0x10]
    7d08: e5904000     	ldr	r4, [r0]
    7d0c: e3540000     	cmp	r4, #0
    7d10: 1a00001b     	bne	0x7d84 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x224> @ imm = #0x6c
    7d14: e3a01002     	mov	r1, #2
    7d18: e3a02004     	mov	r2, #4
    7d1c: ebfff743     	bl	0x5a30 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x22f4
    7d20: e3560000     	cmp	r6, #0
    7d24: 1a00002b     	bne	0x7dd8 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x278> @ imm = #0xac
    7d28: e5972008     	ldr	r2, [r7, #0x8] ; [r7+0x8] 0x165c8 SYM _ITM_registerTMCloneTable
    7d2c: e3520000     	cmp	r2, #0
    7d30: 0a00000f     	beq	0x7d74 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x214> @ imm = #0x3c
    7d34: e1d230d0     	ldrsb	r3, [r2]
    7d38: e3530001     	cmp	r3, #1
    7d3c: da00000c     	ble	0x7d74 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x214> @ imm = #0x30
    7d40: e1a00007     	mov	r0, r7
    7d44: e28d702c     	add	r7, sp, #44
    7d48: e3a02002     	mov	r2, #2
    7d4c: e1a01007     	mov	r1, r7
    7d50: ebfff6b2     	bl	0x5820 <dlt_user_log_write_start@plt> @ imm = #-0x2538
    7d54: e3500000     	cmp	r0, #0
    7d58: da000005     	ble	0x7d74 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x214> @ imm = #0x14
    7d5c: e59f10d4     	ldr	r1, [pc, #0xd4]         @ 0x7e38 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2d8> ; lit@0x7e38 =0x4b18
    7d60: e1a00007     	mov	r0, r7
    7d64: e08f1001     	add	r1, pc, r1
    7d68: ebfff7c9     	bl	0x5c94 <dlt_user_log_write_string@plt> @ imm = #-0x20dc
    7d6c: e1a00007     	mov	r0, r7
    7d70: ebfff740     	bl	0x5a78 <dlt_user_log_write_finish@plt> @ imm = #-0x2300
    7d74: e3a04001     	mov	r4, #1
    7d78: e1a00009     	mov	r0, r9
    7d7c: ebfff7cd     	bl	0x5cb8 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x20cc
    7d80: eaffff8d     	b	0x7bbc <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x5c> @ imm = #-0x1cc
    7d84: e3740001     	cmn	r4, #1
    7d88: 0affffe4     	beq	0x7d20 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x1c0> @ imm = #-0x70
    7d8c: e1908f9f     	ldrex	r8, [r0]
    7d90: e2488001     	sub	r8, r8, #1
    7d94: e1801f98     	strex	r1, r8, [r0]
    7d98: e3310000     	teq	r1, #0
    7d9c: 1afffffa     	bne	0x7d8c <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x22c> @ imm = #-0x18
    7da0: e3580000     	cmp	r8, #0
    7da4: 1affffdd     	bne	0x7d20 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x1c0> @ imm = #-0x8c
    7da8: e59d0010     	ldr	r0, [sp, #0x10]
    7dac: eaffffd8     	b	0x7d14 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x1b4> @ imm = #-0xa0
    7db0: e59fc084     	ldr	r12, [pc, #0x84]        @ 0x7e3c <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x2dc> ; lit@0x7e3c =0x4874
    7db4: e3e01000     	mvn	r1, #0
    7db8: e3a02001     	mov	r2, #1
    7dbc: e28d900c     	add	r9, sp, #12
    7dc0: e08f000c     	add	r0, pc, r12
    7dc4: ebfff776     	bl	0x5ba4 <_Z17qRegisterMetaTypeIN26NApplicationControlService20SApplicationMetadataEEiPKcPT_N9QtPrivate21MetaTypeDefinedHelperIS4_Xaasr12QMetaTypeId2IS4_E7DefinedntsrS9_9IsBuiltInEE11DefinedTypeE@plt> @ imm = #-0x2228
    7dc8: f57ff05f     	dmb	sy
    7dcc: e5840000     	str	r0, [r4]
    7dd0: e1a01000     	mov	r1, r0
    7dd4: eaffff9a     	b	0x7c44 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0xe4> @ imm = #-0x198
    7dd8: e3a04000     	mov	r4, #0
    7ddc: eaffffe5     	b	0x7d78 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x218> @ imm = #-0x6c
    7de0: ebfff74b     	bl	0x5b14 <__stack_chk_fail@plt> @ imm = #-0x22d4
    7de4: e1a00008     	mov	r0, r8
    7de8: ebfff704     	bl	0x5a00 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x23f0
    7dec: e1a00004     	mov	r0, r4
    7df0: ebfff7d4     	bl	0x5d48 <_ZN7QStringD1Ev@plt> @ imm = #-0x20b0
    7df4: e1a00009     	mov	r0, r9
    7df8: ebfff7ae     	bl	0x5cb8 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x2148
    7dfc: ebfff747     	bl	0x5b20 <__cxa_end_cleanup@plt> @ imm = #-0x22e4
    7e00: eafffffb     	b	0x7df4 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x294> @ imm = #-0x14
    7e04: eafffff8     	b	0x7dec <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x28c> @ imm = #-0x20
    7e08: e1a00004     	mov	r0, r4
    7e0c: ebfff6e0     	bl	0x5994 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2480
    7e10: eafffff7     	b	0x7df4 <_ZN15CControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE+0x294> @ imm = #-0x24
    7e14: 0000e778     	andeq	lr, r0, r8, ror r7
    7e18: 00000228     	andeq	r0, r0, r8, lsr #4
    7e1c: 000002c8     	andeq	r0, r0, r8, asr #5
    7e20: 00004bcc     	andeq	r4, r0, r12, asr #23
    7e24: 00000258     	andeq	r0, r0, r8, asr r2
    7e28: 000002a4     	andeq	r0, r0, r4, lsr #5
    7e2c: 00004b74     	andeq	r4, r0, r4, ror r11
    7e30: 00004a18     	andeq	r4, r0, r8, lsl r10
    7e34: 00004b18     	andeq	r4, r0, r8, lsl r11
    7e38: 00004b18     	andeq	r4, r0, r8, lsl r11
    7e3c: 00004874     	andeq	r4, r0, r4, ror r8
