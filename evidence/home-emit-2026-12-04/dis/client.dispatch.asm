# client-side HOME dispatch (app process), 44.07.33.32
# libHmiAfwkService.so.1.0.0  sha256 b3dd9081676e12ff9ce16e60e750a0c100db7199f56487a4748ac966e8ebc607
# libHmiCommon.so.1.0.0      sha256 2bc00a67463cad20bdf6024cbd5638ed434c7a8a3d29a45d999b5d4a0639f8a8
# libHMIInternalApplication.so.1.0.0 sha256 aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6

## uifwk::CommandManagerImpl::sltInputCmdReceived(QDBusVariant x3) @0x376f5f5c
##   - ClientId::match(this+0xc); on mismatch jumps to 0x376f6180 (no emit)
376f5f5c <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_>:
376f5f5c: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
376f5f60: e1a06001     	mov	r6, r1
376f5f64: e59f5564     	ldr	r5, [pc, #0x564]        @ 0x376f64d0 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x574>
376f5f68: e24dd074     	sub	sp, sp, #116
376f5f6c: e59fc560     	ldr	r12, [pc, #0x560]       @ 0x376f64d4 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x578>
376f5f70: e28d8010     	add	r8, sp, #16
376f5f74: e08f5005     	add	r5, pc, r5
376f5f78: e28d4038     	add	r4, sp, #56
376f5f7c: e1a09000     	mov	r9, r0
376f5f80: e1a00008     	mov	r0, r8
376f5f84: e795100c     	ldr	r1, [r5, r12]
376f5f88: e1a0a002     	mov	r10, r2
376f5f8c: e58d300c     	str	r3, [sp, #0xc]
376f5f90: e5913000     	ldr	r3, [r1]
376f5f94: e58d1008     	str	r1, [sp, #0x8]
376f5f98: e58d306c     	str	r3, [sp, #0x6c]
376f5f9c: ebffad37     	bl	0x376e1480 <_ZN20ClientIdentification8ClientIdC1Ev@plt> @ imm = #-0x14b24
376f5fa0: e1a01006     	mov	r1, r6
376f5fa4: e1a00004     	mov	r0, r4
376f5fa8: ebffab7b     	bl	0x376e0d9c <_ZN8QVariantC1ERKS_@plt> @ imm = #-0x15214
376f5fac: e59f0524     	ldr	r0, [pc, #0x524]        @ 0x376f64d8 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x57c>
376f5fb0: e7957000     	ldr	r7, [r5, r0]
376f5fb4: e5976000     	ldr	r6, [r7]
376f5fb8: f57ff05f     	<unknown>
376f5fbc: e3560000     	cmp	r6, #0
376f5fc0: 0a0000a8     	beq	0x376f6268 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x30c> @ imm = #0x2a0
376f5fc4: e1a00004     	mov	r0, r4
376f5fc8: ebffac5a     	bl	0x376e1138 <_ZNK8QVariant8userTypeEv@plt> @ imm = #-0x14e98
376f5fcc: e1500006     	cmp	r0, r6
376f5fd0: 0a000100     	beq	0x376f63d8 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x47c> @ imm = #0x400
376f5fd4: e28db018     	add	r11, sp, #24
376f5fd8: e1a0000b     	mov	r0, r11
376f5fdc: ebffad2a     	bl	0x376e148c <_ZN13QDBusArgumentC1Ev@plt> @ imm = #-0x14b58
376f5fe0: e1a00004     	mov	r0, r4
376f5fe4: e1a01006     	mov	r1, r6
376f5fe8: e1a0200b     	mov	r2, r11
376f5fec: ebffac4e     	bl	0x376e112c <_ZNK8QVariant7convertEiPv@plt> @ imm = #-0x14ec8
376f5ff0: e3500000     	cmp	r0, #0
376f5ff4: 0a0000dd     	beq	0x376f6370 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x414> @ imm = #0x374
376f5ff8: e59d0018     	ldr	r0, [sp, #0x18]
376f5ffc: e28d6014     	add	r6, sp, #20
376f6000: e3a0e000     	mov	lr, #0
376f6004: e58de018     	str	lr, [sp, #0x18]
376f6008: e58d0014     	str	r0, [sp, #0x14]
376f600c: e1a0000b     	mov	r0, r11
376f6010: ebffac12     	bl	0x376e1060 <_ZN13QDBusArgumentD1Ev@plt> @ imm = #-0x14fb8
376f6014: e1a00006     	mov	r0, r6
376f6018: e1a01008     	mov	r1, r8
376f601c: ebffabdf     	bl	0x376e0fa0 <_ZN20ClientIdentificationrsERK13QDBusArgumentRNS_8ClientIdE@plt> @ imm = #-0x15084
376f6020: e1a00006     	mov	r0, r6
376f6024: ebffac0d     	bl	0x376e1060 <_ZN13QDBusArgumentD1Ev@plt> @ imm = #-0x14fcc
376f6028: e1a00004     	mov	r0, r4
376f602c: ebffab81     	bl	0x376e0e38 <_ZN8QVariantD1Ev@plt> @ imm = #-0x151fc
376f6030: e1a00008     	mov	r0, r8
376f6034: e599100c     	ldr	r1, [r9, #0xc]
376f6038: ebffac2f     	bl	0x376e10fc <_ZNK20ClientIdentification8ClientId5matchERKS0_@plt> @ imm = #-0x14f44
376f603c: e3500000     	cmp	r0, #0
376f6040: 0a00004e     	beq	0x376f6180 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x224> @ imm = #0x138
376f6044: e1a00004     	mov	r0, r4
376f6048: ebffabc2     	bl	0x376e0f58 <_ZN11InputEvents11SOutputLineC1Ev@plt> @ imm = #-0x150f8
376f604c: e28d6048     	add	r6, sp, #72
376f6050: e1a0100a     	mov	r1, r10
376f6054: e1a00006     	mov	r0, r6
376f6058: ebffab4f     	bl	0x376e0d9c <_ZN8QVariantC1ERKS_@plt> @ imm = #-0x152c4
376f605c: e597a000     	ldr	r10, [r7]
376f6060: f57ff05f     	<unknown>
376f6064: e35a0000     	cmp	r10, #0
376f6068: 0a00005d     	beq	0x376f61e4 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x288> @ imm = #0x174
376f606c: e1a00006     	mov	r0, r6
376f6070: ebffac30     	bl	0x376e1138 <_ZNK8QVariant8userTypeEv@plt> @ imm = #-0x14f40
376f6074: e150000a     	cmp	r0, r10
376f6078: 0a0000c5     	beq	0x376f6394 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x438> @ imm = #0x314
376f607c: e28db024     	add	r11, sp, #36
376f6080: e1a0000b     	mov	r0, r11
376f6084: ebffad00     	bl	0x376e148c <_ZN13QDBusArgumentC1Ev@plt> @ imm = #-0x14c00
376f6088: e1a00006     	mov	r0, r6
376f608c: e1a0100a     	mov	r1, r10
376f6090: e1a0200b     	mov	r2, r11
376f6094: ebffac24     	bl	0x376e112c <_ZNK8QVariant7convertEiPv@plt> @ imm = #-0x14f70
376f6098: e3500000     	cmp	r0, #0
376f609c: 0a0000d8     	beq	0x376f6404 <_ZN5uifwk18CommandManagerImpl19sltInputCmdReceivedE12QDBusVariantS1_S1_+0x4a8> @ imm = #0x360
376f60a0: e59d0024     	ldr	r0, [sp, #0x24]
376f60a4: e28da020     	add	r10, sp, #32
376f60a8: e3a01000     	mov	r1, #0
376f60ac: e58d1024     	str	r1, [sp, #0x24]

## uifwk::CommandManagerImpl::inputCmdReceived(out,extra) @0x376f5bcc - ends in ICommandManager::sgnInputCmdReceived
376f5bcc <_ZN5uifwk18CommandManagerImpl16inputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE>:
376f5ddc: e1a00009     	mov	r0, r9
376f5de0: e1a01004     	mov	r1, r4
376f5de4: e1a02007     	mov	r2, r7
376f5de8: ebffabe2     	bl	0x376e0d78 <_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE@plt> @ imm = #-0x15078
376f5dec: e59d4004     	ldr	r4, [sp, #0x4]
376f5df0: e59d90f4     	ldr	r9, [sp, #0xf4]
376f5df4: e5947000     	ldr	r7, [r4]
376f5df8: e1590007     	cmp	r9, r7
376f5dfc: 1a000022     	bne	0x376f5e8c <_ZN5uifwk18CommandManagerImpl16inputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE+0x2c0> @ imm = #0x88
376f5e00: e28dd0fc     	add	sp, sp, #252
376f5e04: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}

## uifwk::ICommandManager::sgnInputCmdReceived(out,extra) @0x376fdf94 - QMetaObject::activate of the carousel-connected signal
376fdf94 <_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE>:
376fdf94: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x376fdff0 <_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE+0x5c>
376fdf98: e92d4030     	push	{r4, r5, lr}
376fdf9c: e08fc00c     	add	r12, pc, r12
376fdfa0: e59f404c     	ldr	r4, [pc, #0x4c]         @ 0x376fdff4 <_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE+0x60>
376fdfa4: e24dd014     	sub	sp, sp, #20
376fdfa8: e59f5048     	ldr	r5, [pc, #0x48]         @ 0x376fdff8 <_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE+0x64>
376fdfac: e3a0e000     	mov	lr, #0
376fdfb0: e1a0300d     	mov	r3, sp
376fdfb4: e79c4004     	ldr	r4, [r12, r4]
376fdfb8: e98d0006     	stmib	sp, {r1, r2}
376fdfbc: e1a0200e     	mov	r2, lr
376fdfc0: e58de000     	str	lr, [sp]
376fdfc4: e5941000     	ldr	r1, [r4]
376fdfc8: e58d100c     	str	r1, [sp, #0xc]
376fdfcc: e79c1005     	ldr	r1, [r12, r5]
376fdfd0: ebff8af9     	bl	0x376e0bbc <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x1d41c
376fdfd4: e59d200c     	ldr	r2, [sp, #0xc]
376fdfd8: e5943000     	ldr	r3, [r4]
376fdfdc: e1520003     	cmp	r2, r3
376fdfe0: 1a000001     	bne	0x376fdfec <_ZN5uifwk15ICommandManager19sgnInputCmdReceivedERKN11InputEvents11SOutputLineERKNS1_11SExtraParamE+0x58> @ imm = #0x4
376fdfe4: e28dd014     	add	sp, sp, #20
376fdfe8: e8bd8030     	pop	{r4, r5, pc}
376fdfec: ebff8c90     	bl	0x376e1234 <__stack_chk_fail@plt> @ imm = #-0x1cdc0
376fdff0: 00010a84     	andeq	r0, r1, r4, lsl #21
376fdff4: 000004b4     	strheq	r0, [r0], -r4
376fdff8: 00000780     	andeq	r0, r0, r0, lsl #15

## ClientIdentification::ClientId::match(ClientId const&) @0x37590ad4 (libHmiCommon)
##   - empty name on either side -> 1; otherwise QString equality of the name
37590ad4 <_ZNK20ClientIdentification8ClientId5matchERKS0_>:
37590ad4: e59f3074     	ldr	r3, [pc, #0x74]         @ 0x37590b50 <_ZNK20ClientIdentification8ClientId5matchERKS0_+0x7c>
37590ad8: e59fc074     	ldr	r12, [pc, #0x74]        @ 0x37590b54 <_ZNK20ClientIdentification8ClientId5matchERKS0_+0x80>
37590adc: e08f3003     	add	r3, pc, r3
37590ae0: e5902000     	ldr	r2, [r0]
37590ae4: e92d4010     	push	{r4, lr}
37590ae8: e24dd008     	sub	sp, sp, #8
37590aec: e793300c     	ldr	r3, [r3, r12]
37590af0: e592c004     	ldr	r12, [r2, #0x4]
37590af4: e5932000     	ldr	r2, [r3]
37590af8: e35c0000     	cmp	r12, #0
37590afc: e58d2004     	str	r2, [sp, #0x4]
37590b00: 0a000003     	beq	0x37590b14 <_ZNK20ClientIdentification8ClientId5matchERKS0_+0x40> @ imm = #0xc
37590b04: e5914000     	ldr	r4, [r1]
37590b08: e594c004     	ldr	r12, [r4, #0x4]
37590b0c: e35c0000     	cmp	r12, #0
37590b10: 1a000006     	bne	0x37590b30 <_ZNK20ClientIdentification8ClientId5matchERKS0_+0x5c> @ imm = #0x18
37590b14: e59d1004     	ldr	r1, [sp, #0x4]
37590b18: e3a00001     	mov	r0, #1
37590b1c: e5932000     	ldr	r2, [r3]
37590b20: e1510002     	cmp	r1, r2
37590b24: 1a000008     	bne	0x37590b4c <_ZNK20ClientIdentification8ClientId5matchERKS0_+0x78> @ imm = #0x20
37590b28: e28dd008     	add	sp, sp, #8
37590b2c: e8bd8010     	pop	{r4, pc}
37590b30: e59de004     	ldr	lr, [sp, #0x4]
37590b34: e5933000     	ldr	r3, [r3]
37590b38: e15e0003     	cmp	lr, r3
37590b3c: 1a000002     	bne	0x37590b4c <_ZNK20ClientIdentification8ClientId5matchERKS0_+0x78> @ imm = #0x8
37590b40: e28dd008     	add	sp, sp, #8
37590b44: e8bd4010     	pop	{r4, lr}
37590b48: eaffdb57     	b	0x375878ac <_ZeqRK7QStringS1_@plt> @ imm = #-0x92a4
37590b4c: ebffdb02     	bl	0x3758775c <__stack_chk_fail@plt> @ imm = #-0x93f8
37590b50: 0004423c     	andeq	r4, r4, r12, lsr r2
37590b54: 00000a28     	andeq	r0, r0, r8, lsr #20
