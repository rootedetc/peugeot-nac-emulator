# libHMIMasterLib.so.1.0.0  sha256 0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec
# objdump -d --arch-name=arm (Apple LLVM 21.0.0); virtual addresses as shipped (44.07.33.32)

## 1. HMIMaster::forceInputNotification(int) @0x3776003c
3776003c <_ZN9HMIMaster22forceInputNotificationEi>:
3776003c: e59f303c     	ldr	r3, [pc, #0x3c]         @ 0x37760080 <_ZN9HMIMaster22forceInputNotificationEi+0x44>
37760040: e59f203c     	ldr	r2, [pc, #0x3c]         @ 0x37760084 <_ZN9HMIMaster22forceInputNotificationEi+0x48>
37760044: e08f3003     	add	r3, pc, r3
37760048: e52de004     	str	lr, [sp, #-0x4]!
3776004c: e24dd00c     	sub	sp, sp, #12
37760050: e793c002     	ldr	r12, [r3, r2]
37760054: e59ce000     	ldr	lr, [r12]
37760058: e58de004     	str	lr, [sp, #0x4]
3776005c: e59d2004     	ldr	r2, [sp, #0x4]
37760060: e59c3000     	ldr	r3, [r12]
37760064: e1520003     	cmp	r2, r3
37760068: 1a000003     	bne	0x3776007c <_ZN9HMIMaster22forceInputNotificationEi+0x40> @ imm = #0xc
3776006c: e2800fa9     	add	r0, r0, #676
37760070: e28dd00c     	add	sp, sp, #12
37760074: e49de004     	ldr	lr, [sp], #4
37760078: eafff3c3     	b	0x3775cf8c <_ZN14CommandManager22triggerKeyboardCommandEi@plt> @ imm = #-0x30f4
3776007c: ebffea89     	bl	0x3775aaa8 <__stack_chk_fail@plt> @ imm = #-0x55dc
37760080: 00091184     	andeq	r1, r9, r4, lsl #3
37760084: 000016d8     	ldrdeq	r1, r2, [r0], -r8

## 2. CommandManager::triggerKeyboardCommand(int) @0x377719ac - the 4+1 byte InputCommand it builds
377719ac <_ZN14CommandManager22triggerKeyboardCommandEi>:
377719ac: e59f3194     	ldr	r3, [pc, #0x194]        @ 0x37771b48 <_ZN14CommandManager22triggerKeyboardCommandEi+0x19c>
377719b0: e59fc194     	ldr	r12, [pc, #0x194]       @ 0x37771b4c <_ZN14CommandManager22triggerKeyboardCommandEi+0x1a0>
377719b4: e08f3003     	add	r3, pc, r3
377719b8: e59f2190     	ldr	r2, [pc, #0x190]        @ 0x37771b50 <_ZN14CommandManager22triggerKeyboardCommandEi+0x1a4>
377719bc: e92d47f0     	push	{r4, r5, r6, r7, r8, r9, r10, lr}
377719c0: e24dd020     	sub	sp, sp, #32
377719c4: e793600c     	ldr	r6, [r3, r12]
377719c8: e28d7008     	add	r7, sp, #8
377719cc: e1a08000     	mov	r8, r0
377719d0: e1a04001     	mov	r4, r1
377719d4: e1a0000d     	mov	r0, sp
377719d8: e1a01007     	mov	r1, r7
377719dc: e596c000     	ldr	r12, [r6]
377719e0: e08f5002     	add	r5, pc, r2
377719e4: e3a03000     	mov	r3, #0
377719e8: e58d5018     	str	r5, [sp, #0x18]
377719ec: e3a0e002     	mov	lr, #2
377719f0: e28d9004     	add	r9, sp, #4
377719f4: e58de008     	str	lr, [sp, #0x8]
377719f8: e58d300c     	str	r3, [sp, #0xc]
377719fc: e58dc01c     	str	r12, [sp, #0x1c]
37771a00: e58d3010     	str	r3, [sp, #0x10]
37771a04: e58d3014     	str	r3, [sp, #0x14]
37771a08: ebffab94     	bl	0x3775c860 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x151b0
37771a0c: e59f1140     	ldr	r1, [pc, #0x140]        @ 0x37771b54 <_ZN14CommandManager22triggerKeyboardCommandEi+0x1a8>
37771a10: e1a00009     	mov	r0, r9
37771a14: e3a0202f     	mov	r2, #47
37771a18: e59d5000     	ldr	r5, [sp]
37771a1c: e08f1001     	add	r1, pc, r1
37771a20: ebffa339     	bl	0x3775a70c <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x1731c
37771a24: e1a00005     	mov	r0, r5
37771a28: e1a01009     	mov	r1, r9
37771a2c: ebffa225     	bl	0x3775a2c8 <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0x1776c
37771a30: e59d0004     	ldr	r0, [sp, #0x4]
37771a34: e5909000     	ldr	r9, [r0]
37771a38: e3590000     	cmp	r9, #0
37771a3c: 1a000023     	bne	0x37771ad0 <_ZN14CommandManager22triggerKeyboardCommandEi+0x124> @ imm = #0x8c
37771a40: e3a01002     	mov	r1, #2
37771a44: e3a02004     	mov	r2, #4
37771a48: ebffa920     	bl	0x3775bed0 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x15b80
37771a4c: e59d0000     	ldr	r0, [sp]
37771a50: e5d0a014     	ldrb	r10, [r0, #0x14]
37771a54: e35a0000     	cmp	r10, #0
37771a58: 1a00002a     	bne	0x37771b08 <_ZN14CommandManager22triggerKeyboardCommandEi+0x15c> @ imm = #0xa8
37771a5c: e1a01004     	mov	r1, r4

## 3. CommandManager::triggerCommand: setSSWInput(byte1,byte2,byte3) then triggerFilters(byte3, byte4==1)
37771178 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE>:
37771408: e59d000c     	ldr	r0, [sp, #0xc]
3777140c: e5d0e014     	ldrb	lr, [r0, #0x14]
37771410: e35e0000     	cmp	lr, #0
37771414: 1a000125     	bne	0x377718b0 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE+0x738> @ imm = #0x494
37771418: e1a00007     	mov	r0, r7
3777141c: ebffae59     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x1469c
37771420: e1d630d3     	ldrsb	r3, [r6, #3]
37771424: e284001c     	add	r0, r4, #28
37771428: e5d61001     	ldrb	r1, [r6, #0x1]
3777142c: e5d62002     	ldrb	r2, [r6, #0x2]
37771430: ebffa5ba     	bl	0x3775ab20 <_ZN11InputEvents9SSWFilter11setSSWInputEiii@plt> @ imm = #-0x16918
37771434: e5943010     	ldr	r3, [r4, #0x10]
37771438: e593b008     	ldr	r11, [r3, #0x8]
3777143c: e593700c     	ldr	r7, [r3, #0xc]
37771440: e06b8007     	rsb	r8, r11, r7
37771444: e3580000     	cmp	r8, #0
37771448: c2849010     	addgt	r9, r4, #16
3777144c: c3a05000     	movgt	r5, #0
37771450: ca00000f     	bgt	0x37771494 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE+0x31c> @ imm = #0x3c
37771454: ea0000a6     	b	0x377716f4 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE+0x57c> @ imm = #0x298
37771458: e1a0000a     	mov	r0, r10
3777145c: ebffab8b     	bl	0x3775c290 <_ZN9QListData7disposeEPNS_4DataE@plt> @ imm = #-0x151d4
37771460: e5943010     	ldr	r3, [r4, #0x10]
37771464: e593b008     	ldr	r11, [r3, #0x8]
37771468: e085a00b     	add	r10, r5, r11
3777146c: e2855001     	add	r5, r5, #1
37771470: e28a0004     	add	r0, r10, #4
37771474: e7930100     	ldr	r0, [r3, r0, lsl #2]
37771478: e5902000     	ldr	r2, [r0]
3777147c: e5921008     	ldr	r1, [r2, #0x8]
37771480: e12fff31     	<unknown>
37771484: e1550008     	cmp	r5, r8
37771488: 0a000099     	beq	0x377716f4 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE+0x57c> @ imm = #0x264
3777148c: e5943010     	ldr	r3, [r4, #0x10]
37771490: e593b008     	ldr	r11, [r3, #0x8]
37771494: e593c000     	ldr	r12, [r3]
37771498: e35c0001     	cmp	r12, #1
3777149c: 9afffff1     	bls	0x37771468 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE+0x2f0> @ imm = #-0x3c
377714a0: e28bb004     	add	r11, r11, #4
377714a4: e5931004     	ldr	r1, [r3, #0x4]
377714a8: e1a00009     	mov	r0, r9
377714ac: e083710b     	add	r7, r3, r11, lsl #2
377714b0: ebffaad4     	bl	0x3775c008 <_ZN9QListData6detachEi@plt> @ imm = #-0x154b0
377714b4: e5943010     	ldr	r3, [r4, #0x10]
377714b8: e593200c     	ldr	r2, [r3, #0xc]
37771178 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE>:
377715c8: e3510000     	cmp	r1, #0
377715cc: 1a0000d6     	bne	0x3777192c <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE+0x7b4> @ imm = #0x358
377715d0: e28d5014     	add	r5, sp, #20
377715d4: e59fc3cc     	ldr	r12, [pc, #0x3cc]       @ 0x377719a8 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE+0x830>
377715d8: e3a02026     	mov	r2, #38
377715dc: e08f100c     	add	r1, pc, r12
377715e0: e1a00005     	mov	r0, r5
377715e4: ebffa448     	bl	0x3775a70c <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x16ee0
377715e8: e1a00008     	mov	r0, r8
377715ec: e1a01005     	mov	r1, r5
377715f0: ebffa334     	bl	0x3775a2c8 <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0x17330
377715f4: e59d0014     	ldr	r0, [sp, #0x14]
377715f8: e5905000     	ldr	r5, [r0]
377715fc: e3550000     	cmp	r5, #0
37771600: 1a000030     	bne	0x377716c8 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE+0x550> @ imm = #0xc0
37771604: e3a01002     	mov	r1, #2
37771608: e3a02004     	mov	r2, #4
3777160c: ebffaa2f     	bl	0x3775bed0 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x15744
37771610: e59d000c     	ldr	r0, [sp, #0xc]
37771614: e5d06014     	ldrb	r6, [r0, #0x14]
37771618: e3560000     	cmp	r6, #0
3777161c: 1a0000bf     	bne	0x37771920 <_ZN14CommandManager14triggerCommandERKN5uifwk7command12InputCommandE+0x7a8> @ imm = #0x2fc
37771620: e1a00007     	mov	r0, r7
37771624: ebffadd7     	bl	0x3775cd88 <_ZN6QDebugD1Ev@plt> @ imm = #-0x148a4
37771628: e59d3004     	ldr	r3, [sp, #0x4]
3777162c: e59d702c     	ldr	r7, [sp, #0x2c]

## 4. CommandManager::triggerFilters @0x37770b24 - filter loop, emit call, ret=local_84
37770b24 <_ZN14CommandManager14triggerFiltersEib>:
37770b24: e59fc634     	ldr	r12, [pc, #0x634]       @ 0x37771160 <_ZN14CommandManager14triggerFiltersEib+0x63c>
37770b28: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
37770b2c: e1a04000     	mov	r4, r0
37770b30: e59f062c     	ldr	r0, [pc, #0x62c]        @ 0x37771164 <_ZN14CommandManager14triggerFiltersEib+0x640>
37770b34: e24dd06c     	sub	sp, sp, #108
37770b38: e08f500c     	add	r5, pc, r12
37770b3c: e594300c     	ldr	r3, [r4, #0xc]
37770b40: e58d1014     	str	r1, [sp, #0x14]
37770b44: e58d2018     	str	r2, [sp, #0x18]
37770b48: e1a02005     	mov	r2, r5
37770b4c: e7956000     	ldr	r6, [r5, r0]
37770b50: e593100c     	ldr	r1, [r3, #0xc]
37770b54: e5932008     	ldr	r2, [r3, #0x8]
37770b58: e5967000     	ldr	r7, [r6]
37770b5c: e0628001     	rsb	r8, r2, r1
37770b60: e58d602c     	str	r6, [sp, #0x2c]
37770b64: e3580000     	cmp	r8, #0
37770b68: e58d7064     	str	r7, [sp, #0x64]
37770b6c: d3a07000     	movle	r7, #0
37770b70: d58d700c     	strle	r7, [sp, #0xc]
37770b74: da000161     	ble	0x37771100 <_ZN14CommandManager14triggerFiltersEib+0x5dc> @ imm = #0x584
37770b78: e59f95e8     	ldr	r9, [pc, #0x5e8]        @ 0x37771168 <_ZN14CommandManager14triggerFiltersEib+0x644>
37770b7c: e3a05000     	mov	r5, #0
37770b24 <_ZN14CommandManager14triggerFiltersEib>:
37770e40: e28a9004     	add	r9, r10, #4
37770e44: e1a02008     	mov	r2, r8
37770e48: e58d9000     	str	r9, [sp]
37770e4c: e28d3044     	add	r3, sp, #68
37770e50: e1a00004     	mov	r0, r4
37770e54: e1a0100b     	mov	r1, r11
37770e58: ebffac28     	bl	0x3775bf00 <_ZN14CommandManager19sgnInputCmdReceivedEN20ClientIdentification8ClientIdERKN11InputEvents11SOutputLineERKNS2_11SExtraParamERKNS2_10SInputLineE@plt> @ imm = #-0x14f60
37770e5c: e59d0050     	ldr	r0, [sp, #0x50]
37770e60: e590b000     	ldr	r11, [r0]
37770e64: e35b0000     	cmp	r11, #0
37770e68: 1a00008a     	bne	0x37771098 <_ZN14CommandManager14triggerFiltersEib+0x574> @ imm = #0x228
37770e6c: e3a01002     	mov	r1, #2
37770e70: e3a02004     	mov	r2, #4
37770e74: ebffac15     	bl	0x3775bed0 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x14fac
37770e78: e3a01001     	mov	r1, #1
37770e7c: e58d100c     	str	r1, [sp, #0xc]
37770e80: e594700c     	ldr	r7, [r4, #0xc]
37770e84: e2855001     	add	r5, r5, #1
37770e88: e597900c     	ldr	r9, [r7, #0xc]
37770e8c: e597a008     	ldr	r10, [r7, #0x8]
37770e90: e06a8009     	rsb	r8, r10, r9
37770e94: e1550008     	cmp	r5, r8
37770e98: aa000098     	bge	0x37771100 <_ZN14CommandManager14triggerFiltersEib+0x5dc> @ imm = #0x260
37770e9c: e284900c     	add	r9, r4, #12
37770ea0: e3a07000     	mov	r7, #0
37770ea4: e5942010     	ldr	r2, [r4, #0x10]
37770ea8: e5928008     	ldr	r8, [r2, #0x8]
37770eac: e592a00c     	ldr	r10, [r2, #0xc]
37770eb0: e068b00a     	rsb	r11, r8, r10
37770eb4: e15b0007     	cmp	r11, r7
37770eb8: daffff3e     	ble	0x37770bb8 <_ZN14CommandManager14triggerFiltersEib+0x94> @ imm = #-0x308
37770ebc: e5920000     	ldr	r0, [r2]
37770ec0: e3500001     	cmp	r0, #1
37770ec4: 9a00001b     	bls	0x37770f38 <_ZN14CommandManager14triggerFiltersEib+0x414> @ imm = #0x6c
37770b24 <_ZN14CommandManager14triggerFiltersEib>:
377710fc: eaffff4f     	b	0x37770e40 <_ZN14CommandManager14triggerFiltersEib+0x31c> @ imm = #-0x2c4
37771100: e59d502c     	ldr	r5, [sp, #0x2c]
37771104: e59d4064     	ldr	r4, [sp, #0x64]
37771108: e59d000c     	ldr	r0, [sp, #0xc]
3777110c: e5956000     	ldr	r6, [r5]
37771110: e1540006     	cmp	r4, r6
37771114: 1a000010     	bne	0x3777115c <_ZN14CommandManager14triggerFiltersEib+0x638> @ imm = #0x40
37771118: e28dd06c     	add	sp, sp, #108
3777111c: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}

## 5. InputEvents::SSWFilter::acceptInput @0x3776e1d0 - accepts only when filter+4 == 1 (or ==2)
3776e1d0 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE>:
3776e1d0: e59f311c     	ldr	r3, [pc, #0x11c]        @ 0x3776e2f4 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x124>
3776e1d4: e59f211c     	ldr	r2, [pc, #0x11c]        @ 0x3776e2f8 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x128>
3776e1d8: e08f3003     	add	r3, pc, r3
3776e1dc: e92d40f0     	push	{r4, r5, r6, r7, lr}
3776e1e0: e1a06001     	mov	r6, r1
3776e1e4: e7935002     	ldr	r5, [r3, r2]
3776e1e8: e1a04000     	mov	r4, r0
3776e1ec: e5901004     	ldr	r1, [r0, #0x4]
3776e1f0: e24dd00c     	sub	sp, sp, #12
3776e1f4: e5950000     	ldr	r0, [r5]
3776e1f8: e3510002     	cmp	r1, #2
3776e1fc: 13a07000     	movne	r7, #0
3776e200: e58d0004     	str	r0, [sp, #0x4]
3776e204: 0a000031     	beq	0x3776e2d0 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x100> @ imm = #0xc4
3776e208: e594e00c     	ldr	lr, [r4, #0xc]
3776e20c: e1a00006     	mov	r0, r6
3776e210: e35e0000     	cmp	lr, #0
3776e214: ba000013     	blt	0x3776e268 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x98> @ imm = #0x4c
3776e218: ebffb8fa     	bl	0x3775c608 <_ZNK11InputEvents10SInputLine12getPressTypeEv@plt> @ imm = #-0x11c18
3776e21c: e350001b     	cmp	r0, #27
3776e220: 0a000013     	beq	0x3776e274 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0xa4> @ imm = #0x4c
3776e224: e1a00006     	mov	r0, r6
3776e228: ebffb8f6     	bl	0x3775c608 <_ZNK11InputEvents10SInputLine12getPressTypeEv@plt> @ imm = #-0x11c28
3776e22c: e250301c     	subs	r3, r0, #28
3776e230: e2732000     	rsbs	r2, r3, #0
3776e234: e0b2c003     	adcs	r12, r2, r3
3776e238: e594e004     	ldr	lr, [r4, #0x4]
3776e23c: e00c7007     	and	r7, r12, r7
3776e240: e35e0001     	cmp	lr, #1
3776e244: 0a00000f     	beq	0x3776e288 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0xb8> @ imm = #0x3c
3776e248: e3a0c000     	mov	r12, #0
3776e24c: e59d2004     	ldr	r2, [sp, #0x4]
3776e250: e18c0007     	orr	r0, r12, r7
3776e254: e5955000     	ldr	r5, [r5]
3776e258: e1520005     	cmp	r2, r5
3776e25c: 1a000023     	bne	0x3776e2f0 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x120> @ imm = #0x8c
3776e260: e28dd00c     	add	sp, sp, #12
3776e264: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
3776e268: ebffb8e6     	bl	0x3775c608 <_ZNK11InputEvents10SInputLine12getPressTypeEv@plt> @ imm = #-0x11c68
3776e26c: e350001a     	cmp	r0, #26
3776e270: 1a000010     	bne	0x3776e2b8 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0xe8> @ imm = #0x40
3776e274: e594e004     	ldr	lr, [r4, #0x4]
3776e278: e3a0c001     	mov	r12, #1
3776e27c: e00c7007     	and	r7, r12, r7
3776e280: e35e0001     	cmp	lr, #1
3776e284: 1affffef     	bne	0x3776e248 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x78> @ imm = #-0x44
3776e288: e1a00006     	mov	r0, r6
3776e28c: ebffb48d     	bl	0x3775b4c8 <_ZNK11InputEvents10SInputLine11getHnetFluxEv@plt> @ imm = #-0x12dcc
3776e290: e5941008     	ldr	r1, [r4, #0x8]
3776e294: e1500001     	cmp	r0, r1
3776e298: 1affffea     	bne	0x3776e248 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x78> @ imm = #-0x58
3776e29c: e1a00006     	mov	r0, r6
3776e2a0: ebffb8d8     	bl	0x3775c608 <_ZNK11InputEvents10SInputLine12getPressTypeEv@plt> @ imm = #-0x11ca0
3776e2a4: e594400c     	ldr	r4, [r4, #0xc]
3776e2a8: e0506004     	subs	r6, r0, r4
3776e2ac: e2760000     	rsbs	r0, r6, #0
3776e2b0: e0b0c006     	adcs	r12, r0, r6
3776e2b4: eaffffe4     	b	0x3776e24c <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x7c> @ imm = #-0x70
3776e2b8: e1a00006     	mov	r0, r6
3776e2bc: ebffb8d1     	bl	0x3775c608 <_ZNK11InputEvents10SInputLine12getPressTypeEv@plt> @ imm = #-0x11cbc
3776e2c0: e250101e     	subs	r1, r0, #30
3776e2c4: e2710000     	rsbs	r0, r1, #0
3776e2c8: e0b0c001     	adcs	r12, r0, r1
3776e2cc: eaffffd9     	b	0x3776e238 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x68> @ imm = #-0x9c
3776e2d0: e1a00006     	mov	r0, r6
3776e2d4: ebffb47b     	bl	0x3775b4c8 <_ZNK11InputEvents10SInputLine11getHnetFluxEv@plt> @ imm = #-0x12e14
3776e2d8: e5947008     	ldr	r7, [r4, #0x8]
3776e2dc: e240c030     	sub	r12, r0, #48
3776e2e0: e05c3007     	subs	r3, r12, r7
3776e2e4: e2732000     	rsbs	r2, r3, #0
3776e2e8: e0b27003     	adcs	r7, r2, r3
3776e2ec: eaffffc5     	b	0x3776e208 <_ZNK11InputEvents9SSWFilter11acceptInputERKNS_10SInputLineERKNS_11SOutputLineE+0x38> @ imm = #-0xec
3776e2f0: ebffb1ec     	bl	0x3775aaa8 <__stack_chk_fail@plt> @ imm = #-0x13850

## 6. InputEvents::SSWFilter::setSSWInput @0x3776e36c - writes filter+4/+8/+0xc
3776e36c <_ZN11InputEvents9SSWFilter11setSSWInputEiii>:
3776e36c: e59fc03c     	ldr	r12, [pc, #0x3c]        @ 0x3776e3b0 <_ZN11InputEvents9SSWFilter11setSSWInputEiii+0x44>
3776e370: e92d4010     	push	{r4, lr}
3776e374: e08fc00c     	add	r12, pc, r12
3776e378: e59f4034     	ldr	r4, [pc, #0x34]         @ 0x3776e3b4 <_ZN11InputEvents9SSWFilter11setSSWInputEiii+0x48>
3776e37c: e24dd008     	sub	sp, sp, #8
3776e380: e79cc004     	ldr	r12, [r12, r4]
3776e384: e9800006     	stmib	r0, {r1, r2}
3776e388: e580300c     	str	r3, [r0, #0xc]
3776e38c: e59c2000     	ldr	r2, [r12]
3776e390: e58d2004     	str	r2, [sp, #0x4]
3776e394: e59d0004     	ldr	r0, [sp, #0x4]
3776e398: e59c3000     	ldr	r3, [r12]
3776e39c: e1500003     	cmp	r0, r3
3776e3a0: 1a000001     	bne	0x3776e3ac <_ZN11InputEvents9SSWFilter11setSSWInputEiii+0x40> @ imm = #0x4
3776e3a4: e28dd008     	add	sp, sp, #8
3776e3a8: e8bd8010     	pop	{r4, pc}
3776e3ac: ebffb1bd     	bl	0x3775aaa8 <__stack_chk_fail@plt> @ imm = #-0x1390c
3776e3b0: 00082e54     	andeq	r2, r8, r4, asr lr
3776e3b4: 000016d8     	ldrdeq	r1, r2, [r0], -r8

## 7. uifwk::command::CommandReader::readCommand(int) @0x3776e934 - 5-byte read -> consumer->commandReceived
3776e934 <_ZN5uifwk7command13CommandReader11readCommandEi>:
3776e934: e59f3460     	ldr	r3, [pc, #0x460]        @ 0x3776ed9c <_ZN5uifwk7command13CommandReader11readCommandEi+0x468>
3776e938: e59f2460     	ldr	r2, [pc, #0x460]        @ 0x3776eda0 <_ZN5uifwk7command13CommandReader11readCommandEi+0x46c>
3776e93c: e08f3003     	add	r3, pc, r3
3776e940: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
3776e944: e24dd034     	sub	sp, sp, #52
3776e948: e7935002     	ldr	r5, [r3, r2]
3776e94c: e1a06001     	mov	r6, r1
3776e950: e1a04000     	mov	r4, r0
3776e954: e3a01000     	mov	r1, #0
3776e958: e5900008     	ldr	r0, [r0, #0x8]
3776e95c: e5957000     	ldr	r7, [r5]
3776e960: e58d702c     	str	r7, [sp, #0x2c]
3776e964: ebffb6e2     	bl	0x3775c4f4 <_ZN15QSocketNotifier10setEnabledEb@plt> @ imm = #-0x12478
3776e968: e3760001     	cmn	r6, #1
3776e96c: 0a000022     	beq	0x3776e9fc <_ZN5uifwk7command13CommandReader11readCommandEi+0xc8> @ imm = #0x88
3776e970: e1a00006     	mov	r0, r6
3776e974: e28d1024     	add	r1, sp, #36
3776e978: e3a02005     	mov	r2, #5
3776e97c: ebffba09     	bl	0x3775d1a8 <read@plt>   @ imm = #-0x117dc
3776e980: e3500003     	cmp	r0, #3
3776e984: e1a06000     	mov	r6, r0
3776e988: 9a000060     	bls	0x3776eb10 <_ZN5uifwk7command13CommandReader11readCommandEi+0x1dc> @ imm = #0x180
3776e98c: e3500004     	cmp	r0, #4
3776e990: 128d6010     	addne	r6, sp, #16
3776e994: 0a00008e     	beq	0x3776ebd4 <_ZN5uifwk7command13CommandReader11readCommandEi+0x2a0> @ imm = #0x238
3776e998: e5dd0026     	ldrb	r0, [sp, #0x26]
3776e99c: e1a01006     	mov	r1, r6
3776e9a0: e594300c     	ldr	r3, [r4, #0xc]
3776e9a4: e5dd7024     	ldrb	r7, [sp, #0x24]
3776e9a8: e5dd6025     	ldrb	r6, [sp, #0x25]
3776e9ac: e5ddc027     	ldrb	r12, [sp, #0x27]
3776e9b0: e5dd2028     	ldrb	r2, [sp, #0x28]
3776e9b4: e5cd0012     	strb	r0, [sp, #0x12]
3776e9b8: e1a00003     	mov	r0, r3
3776e9bc: e5cd7010     	strb	r7, [sp, #0x10]
3776e9c0: e5cd6011     	strb	r6, [sp, #0x11]
3776e9c4: e5cdc013     	strb	r12, [sp, #0x13]
3776e9c8: e5cd2014     	strb	r2, [sp, #0x14]
3776e9cc: e5939000     	ldr	r9, [r3]
3776e9d0: e5998008     	ldr	r8, [r9, #0x8]
3776e9d4: e12fff38     	<unknown>
3776e9d8: e5940008     	ldr	r0, [r4, #0x8]
3776e9dc: e3a01001     	mov	r1, #1
