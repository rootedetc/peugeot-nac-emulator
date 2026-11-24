   23000: e590e000     	ldr	lr, [r0]
   23004: e35e0000     	cmp	lr, #0
   23008: 0a0000dd     	beq	0x23384 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x680> @ imm = #0x374
   2300c: e37e0001     	cmn	lr, #1
   23010: 0a000006     	beq	0x23030 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x32c> @ imm = #0x18
   23014: e1901f9f     	ldrex	r1, [r0]
   23018: e2411001     	sub	r1, r1, #1
   2301c: e1802f91     	strex	r2, r1, [r0]
   23020: e3320000     	teq	r2, #0
   23024: 1afffffa     	bne	0x23014 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x310> @ imm = #-0x18
   23028: e3510000     	cmp	r1, #0
   2302c: 0a0000d3     	beq	0x23380 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x67c> @ imm = #0x34c
   23030: e59d00a8     	ldr	r0, [sp, #0xa8]
   23034: e5902000     	ldr	r2, [r0]
   23038: e3520000     	cmp	r2, #0
   2303c: 1a0000d7     	bne	0x233a0 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x69c> @ imm = #0x35c
   23040: e3a01002     	mov	r1, #2
   23044: e3a02004     	mov	r2, #4
   23048: ebffbc74     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x10e30
   2304c: e59d00a4     	ldr	r0, [sp, #0xa4]
   23050: e5909000     	ldr	r9, [r0]
   23054: e3590000     	cmp	r9, #0
   23058: 1a000167     	bne	0x235fc <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x8f8> @ imm = #0x59c
   2305c: e3a01002     	mov	r1, #2
   23060: e3a02004     	mov	r2, #4
   23064: ebffbc6d     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x10e4c
   23068: e59d00a0     	ldr	r0, [sp, #0xa0]
   2306c: e590c000     	ldr	r12, [r0]
   23070: e35c0000     	cmp	r12, #0
   23074: 1a0001d9     	bne	0x237e0 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xadc> @ imm = #0x764
   23078: e3a01002     	mov	r1, #2
   2307c: e3a02004     	mov	r2, #4
   23080: e28d8078     	add	r8, sp, #120
   23084: ebffbc65     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x10e6c
   23088: e59d0030     	ldr	r0, [sp, #0x30]
   2308c: e3500000     	cmp	r0, #0
   23090: 0a0000d2     	beq	0x233e0 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x6dc> @ imm = #0x348
   23094: e5958010     	ldr	r8, [r5, #0x10]
   23098: e1cb00d0     	ldrd	r0, r1, [r11]
   2309c: e598300c     	ldr	r3, [r8, #0xc]
   230a0: e5982008     	ldr	r2, [r8, #0x8]
   230a4: e283c004     	add	r12, r3, #4
   230a8: e1ca00f0     	strd	r0, r1, [r10]
   230ac: e2829004     	add	r9, r2, #4
   230b0: e088c10c     	add	r12, r8, r12, lsl #2
   230b4: e088e109     	add	lr, r8, r9, lsl #2
   230b8: e15c000e     	cmp	r12, lr
   230bc: 0a00000e     	beq	0x230fc <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x3f8> @ imm = #0x38
   230c0: e7988109     	ldr	r8, [r8, r9, lsl #2]
   230c4: e1c820d0     	ldrd	r2, r3, [r8]
   230c8: e1510003     	cmp	r1, r3
   230cc: 01500002     	cmpeq	r0, r2
   230d0: 1a000005     	bne	0x230ec <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x3e8> @ imm = #0x14
   230d4: ea0001ed     	b	0x23890 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xb8c> @ imm = #0x7b4
   230d8: e5939004     	ldr	r9, [r3, #0x4]
   230dc: e1c980d0     	ldrd	r8, r9, [r9]
   230e0: e1510009     	cmp	r1, r9
   230e4: 01500008     	cmpeq	r0, r8
   230e8: 0a0001e8     	beq	0x23890 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xb8c> @ imm = #0x7a0
   230ec: e1a0300e     	mov	r3, lr
   230f0: e28ee004     	add	lr, lr, #4
   230f4: e15c000e     	cmp	r12, lr
   230f8: 1afffff6     	bne	0x230d8 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x3d4> @ imm = #-0x28
   230fc: e2850010     	add	r0, r5, #16
   23100: e1a0100a     	mov	r1, r10
   23104: e28d8078     	add	r8, sp, #120
   23108: ebffbcb0     	bl	0x123d0 <_ZN5QListIyE6appendERKy@plt> @ imm = #-0x10d40
   2310c: e3a00001     	mov	r0, #1
   23110: e58d0078     	str	r0, [sp, #0x78]
   23114: e59581c8     	ldr	r8, [r5, #0x1c8]
   23118: e1a0100a     	mov	r1, r10
   2311c: e1a00008     	mov	r0, r8
   23120: ebffbbcc     	bl	0x12058 <_ZNK8QMapDataIyN19CApplicationManager16SApplicationDataEE8findNodeERKy@plt> @ imm = #-0x110d0
   23124: e3500000     	cmp	r0, #0
   23128: 0a000012     	beq	0x23178 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x474> @ imm = #0x48
   2312c: e5982000     	ldr	r2, [r8]
   23130: e2859f72     	add	r9, r5, #456
   23134: e58d9028     	str	r9, [sp, #0x28]
   23138: e3520001     	cmp	r2, #1
   2313c: 9a000003     	bls	0x23150 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x44c> @ imm = #0xc
   23140: e1a00009     	mov	r0, r9
   23144: e28d8078     	add	r8, sp, #120
   23148: ebffbb1a     	bl	0x11db8 <_ZN4QMapIyN19CApplicationManager16SApplicationDataEE13detach_helperEv@plt> @ imm = #-0x11398
   2314c: e59581c8     	ldr	r8, [r5, #0x1c8]
   23150: e1a00008     	mov	r0, r8
   23154: e1a0100a     	mov	r1, r10
   23158: ebffbbbe     	bl	0x12058 <_ZNK8QMapDataIyN19CApplicationManager16SApplicationDataEE8findNodeERKy@plt> @ imm = #-0x11108
   2315c: e3500000     	cmp	r0, #0
   23160: 12809018     	addne	r9, r0, #24
   23164: 0a000275     	beq	0x23b40 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xe3c> @ imm = #0x9d4
   23168: e599c000     	ldr	r12, [r9]
   2316c: e59c2004     	ldr	r2, [r12, #0x4]
   23170: e3520000     	cmp	r2, #0
   23174: 1a00022e     	bne	0x23a34 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xd30> @ imm = #0x8b8
   23178: e28d8078     	add	r8, sp, #120
   2317c: e59fca58     	ldr	r12, [pc, #0xa58]       @ 0x23bdc <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xed8> ; lit@0x23bdc =0x7f0
   23180: e794000c     	ldr	r0, [r4, r12]
   23184: e5901008     	ldr	r1, [r0, #0x8]
   23188: e3510000     	cmp	r1, #0
   2318c: 0a000002     	beq	0x2319c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x498> @ imm = #0x8
   23190: e1d190d0     	ldrsb	r9, [r1]
   23194: e3590003     	cmp	r9, #3
   23198: ca0001e7     	bgt	0x2393c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xc38> @ imm = #0x79c
   2319c: e28d9080     	add	r9, sp, #128
   231a0: e1ca20d0     	ldrd	r2, r3, [r10]
   231a4: e1a00009     	mov	r0, r9
   231a8: ebffbef2     	bl	0x12d78 <_ZN8QVariantC1Ey@plt> @ imm = #-0x10438
   231ac: e2876008     	add	r6, r7, #8
   231b0: e1a01009     	mov	r1, r9
   231b4: e1a00006     	mov	r0, r6
   231b8: ebffbd08     	bl	0x125e0 <_ZN12QDBusMessagelsERK8QVariant@plt> @ imm = #-0x10be0
   231bc: e1a00009     	mov	r0, r9
   231c0: ebffbbb0     	bl	0x12088 <_ZN8QVariantD1Ev@plt> @ imm = #-0x11140
   231c4: e59f9a48     	ldr	r9, [pc, #0xa48]        @ 0x23c14 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xf10> ; lit@0x23c14 =0x940
   231c8: e7940009     	ldr	r0, [r4, r9]
   231cc: e58d0020     	str	r0, [sp, #0x20]
   231d0: e5901000     	ldr	r1, [r0]
   231d4: f57ff05f     	dmb	sy
   231d8: e3510000     	cmp	r1, #0
   231dc: 0a0001ae     	beq	0x2389c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xb98> @ imm = #0x6b8
   231e0: e28d4090     	add	r4, sp, #144
   231e4: e2482004     	sub	r2, r8, #4
   231e8: e3a03000     	mov	r3, #0
   231ec: e1a00004     	mov	r0, r4
   231f0: ebffbc9a     	bl	0x12460 <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x10d98
   231f4: e1a00006     	mov	r0, r6
   231f8: e1a01004     	mov	r1, r4
   231fc: ebffbcf7     	bl	0x125e0 <_ZN12QDBusMessagelsERK8QVariant@plt> @ imm = #-0x10c24
   23200: e1a00004     	mov	r0, r4
   23204: ebffbb9f     	bl	0x12088 <_ZN8QVariantD1Ev@plt> @ imm = #-0x11184
   23208: e1a00007     	mov	r0, r7
   2320c: ebffbea6     	bl	0x12cac <_ZN15CallerReference4sendEv@plt> @ imm = #-0x10568
   23210: e1ca20d0     	ldrd	r2, r3, [r10]
   23214: e1a00005     	mov	r0, r5
   23218: e28d50b0     	add	r5, sp, #176
   2321c: e58d5000     	str	r5, [sp]
   23220: e3a07004     	mov	r7, #4
   23224: e58d70b0     	str	r7, [sp, #0xb0]
   23228: ebffbcbf     	bl	0x1252c <_ZN19CApplicationManager19applicationLaunchedEyRKN29NApplicationManagementService35EApplicationManagementServiceErrorsE@plt> @ imm = #-0x10d04
   2322c: e59d007c     	ldr	r0, [sp, #0x7c]
   23230: e590a000     	ldr	r10, [r0]
   23234: e35a0000     	cmp	r10, #0
   23238: 1a0000e4     	bne	0x235d0 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x8cc> @ imm = #0x390
   2323c: e3a01001     	mov	r1, #1
   23240: e3a02004     	mov	r2, #4
   23244: ebffbbf5     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1102c
   23248: e59d00fc     	ldr	r0, [sp, #0xfc]
   2324c: e5906000     	ldr	r6, [r0]
   23250: e3560000     	cmp	r6, #0
   23254: 1a00012a     	bne	0x23704 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xa00> @ imm = #0x4a8
   23258: e3a01002     	mov	r1, #2
   2325c: e3a02004     	mov	r2, #4
   23260: ebffbbee     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x11048
   23264: e59d00f8     	ldr	r0, [sp, #0xf8]
   23268: e5903000     	ldr	r3, [r0]
   2326c: e3530000     	cmp	r3, #0
   23270: 1a000118     	bne	0x236d8 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x9d4> @ imm = #0x460
   23274: e3a01002     	mov	r1, #2
   23278: e3a02004     	mov	r2, #4
   2327c: ebffbbe7     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x11064
   23280: e59d00f4     	ldr	r0, [sp, #0xf4]
   23284: e5902000     	ldr	r2, [r0]
   23288: e3520000     	cmp	r2, #0
   2328c: 1a000106     	bne	0x236ac <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x9a8> @ imm = #0x418
   23290: e3a01002     	mov	r1, #2
   23294: e3a02004     	mov	r2, #4
   23298: ebffbbe0     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x11080
   2329c: e59d00f0     	ldr	r0, [sp, #0xf0]
   232a0: e5909000     	ldr	r9, [r0]
   232a4: e3590000     	cmp	r9, #0
   232a8: 1a0000f4     	bne	0x23680 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x97c> @ imm = #0x3d0
   232ac: e3a01002     	mov	r1, #2
   232b0: e3a02004     	mov	r2, #4
   232b4: ebffbbd9     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1109c
   232b8: e59d00ec     	ldr	r0, [sp, #0xec]
   232bc: e5905000     	ldr	r5, [r0]
   232c0: e3550000     	cmp	r5, #0
   232c4: 1a0000e2     	bne	0x23654 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x950> @ imm = #0x388
   232c8: e3a01002     	mov	r1, #2
   232cc: e3a02004     	mov	r2, #4
   232d0: ebffbbd2     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x110b8
   232d4: e59d00e8     	ldr	r0, [sp, #0xe8]
   232d8: e590a000     	ldr	r10, [r0]
   232dc: e35a0000     	cmp	r10, #0
   232e0: 1a0000d0     	bne	0x23628 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x924> @ imm = #0x340
   232e4: e3a01002     	mov	r1, #2
   232e8: e3a02004     	mov	r2, #4
   232ec: ebffbbcb     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x110d4
   232f0: e59d00e4     	ldr	r0, [sp, #0xe4]
   232f4: e5906000     	ldr	r6, [r0]
   232f8: e3560000     	cmp	r6, #0
   232fc: 1a00012c     	bne	0x237b4 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xab0> @ imm = #0x4b0
