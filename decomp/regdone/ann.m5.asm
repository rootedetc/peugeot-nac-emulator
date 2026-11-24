   20af0: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   20af4: e24dde85     	sub	sp, sp, #2128
   20af8: e59f42cc     	ldr	r4, [pc, #0x2cc]        @ 0x20dcc <_ZN19CApplicationManager15onDatabaseReadyEb+0x2dc> ; lit@0x20dcc =0x2bbe8
   20afc: e24dd00c     	sub	sp, sp, #12
   20b00: e59f32c8     	ldr	r3, [pc, #0x2c8]        @ 0x20dd0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x2e0> ; lit@0x20dd0 =0x6e0
   20b04: e1a05000     	mov	r5, r0
   20b08: e08f4004     	add	r4, pc, r4
   20b0c: e7946003     	ldr	r6, [r4, r3] ; [r4+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   20b10: e5962000     	ldr	r2, [r6] ; [r6+0x0] 0x4cdd8 SYM __stack_chk_guard
   20b14: e58d2854     	str	r2, [sp, #0x854]
   20b18: e5c011cc     	strb	r1, [r0, #0x1cc]
   20b1c: e5d011cc     	ldrb	r1, [r0, #0x1cc]
   20b20: e3510000     	cmp	r1, #0
   20b24: 1a00001a     	bne	0x20b94 <_ZN19CApplicationManager15onDatabaseReadyEb+0xa4> @ imm = #0x68
   20b28: e59f02a4     	ldr	r0, [pc, #0x2a4]        @ 0x20dd4 <_ZN19CApplicationManager15onDatabaseReadyEb+0x2e4> ; lit@0x20dd4 =0x7f0
   20b2c: e7940000     	ldr	r0, [r4, r0] ; [r4+0x7f0] 0x4cee8 SYM APP_MGR_DLT_CONTEXT
   20b30: e5907008     	ldr	r7, [r0, #0x8] ; [r0+0x8] 0x4cef0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvb15CallerReferenceENS_4ListIb
   20b34: e3570000     	cmp	r7, #0
   20b38: 0a00000e     	beq	0x20b78 <_ZN19CApplicationManager15onDatabaseReadyEb+0x88> @ imm = #0x38
   20b3c: e1d780d0     	ldrsb	r8, [r7]
   20b40: e3580000     	cmp	r8, #0
   20b44: da00000b     	ble	0x20b78 <_ZN19CApplicationManager15onDatabaseReadyEb+0x88> @ imm = #0x2c
   20b48: e28d903c     	add	r9, sp, #60
   20b4c: e3a02001     	mov	r2, #1
   20b50: e1a01009     	mov	r1, r9
   20b54: ebffc41c     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0xef90
   20b58: e3500000     	cmp	r0, #0
   20b5c: da000005     	ble	0x20b78 <_ZN19CApplicationManager15onDatabaseReadyEb+0x88> @ imm = #0x14
   20b60: e59fa270     	ldr	r10, [pc, #0x270]       @ 0x20dd8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x2e8> ; lit@0x20dd8 =0x1a7d0
   20b64: e1a00009     	mov	r0, r9
   20b68: e08f100a     	add	r1, pc, r10
   20b6c: ebffc7d0     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0xe0c0
   20b70: e1a00009     	mov	r0, r9
   20b74: ebffc606     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0xe7e8
   20b78: e59d2854     	ldr	r2, [sp, #0x854]
   20b7c: e5966000     	ldr	r6, [r6] ; [r6+0x0] 0x4cdd8 SYM __stack_chk_guard
   20b80: e1520006     	cmp	r2, r6
   20b84: 1a000089     	bne	0x20db0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x2c0> @ imm = #0x224
   20b88: e28dde85     	add	sp, sp, #2128
   20b8c: e28dd00c     	add	sp, sp, #12
   20b90: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   20b94: e28db038     	add	r11, sp, #56
   20b98: ebffc7e6     	bl	0x12b38 <_ZN19CApplicationManager18startPolicyManagerEv@plt> @ imm = #-0xe068
   20b9c: e24b800c     	sub	r8, r11, #12
   20ba0: e1a00008     	mov	r0, r8
   20ba4: ebffc63f     	bl	0x124a8 <_ZN15QDBusConnection9systemBusEv@plt> @ imm = #-0xe704
   20ba8: e59fc22c     	ldr	r12, [pc, #0x22c]       @ 0x20ddc <_ZN19CApplicationManager15onDatabaseReadyEb+0x2ec> ; lit@0x20ddc =0x19ef8
   20bac: e3a01028     	mov	r1, #40
   20bb0: e08f000c     	add	r0, pc, r12
   20bb4: ebffc548     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xeae0
   20bb8: e24ba004     	sub	r10, r11, #4
   20bbc: e58d0034     	str	r0, [sp, #0x34]
   20bc0: e1a00008     	mov	r0, r8
   20bc4: e1a0100a     	mov	r1, r10
   20bc8: ebffc774     	bl	0x129a0 <_ZN15QDBusConnection15registerServiceERK7QString@plt> @ imm = #-0xe230
   20bcc: e1a07000     	mov	r7, r0
   20bd0: e59d0034     	ldr	r0, [sp, #0x34]
   20bd4: e590e000     	ldr	lr, [r0] ; [r0+0x0] 0x3aab0 "com.ovip.afw.ApplicationExecutionControl"
   20bd8: e35e0000     	cmp	lr, #0
   20bdc: 0a00006f     	beq	0x20da0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x2b0> @ imm = #0x1bc
   20be0: e37e0001     	cmn	lr, #1
   20be4: 0a000006     	beq	0x20c04 <_ZN19CApplicationManager15onDatabaseReadyEb+0x114> @ imm = #0x18
   20be8: e1903f9f     	ldrex	r3, [r0]
   20bec: e2433001     	sub	r3, r3, #1
   20bf0: e1801f93     	strex	r1, r3, [r0]
   20bf4: e3310000     	teq	r1, #0
   20bf8: 1afffffa     	bne	0x20be8 <_ZN19CApplicationManager15onDatabaseReadyEb+0xf8> @ imm = #-0x18
   20bfc: e3530000     	cmp	r3, #0
   20c00: 0a000065     	beq	0x20d9c <_ZN19CApplicationManager15onDatabaseReadyEb+0x2ac> @ imm = #0x194
   20c04: e1a00008     	mov	r0, r8
   20c08: ebffc4ca     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0xecd8
   20c0c: e59f21c0     	ldr	r2, [pc, #0x1c0]        @ 0x20dd4 <_ZN19CApplicationManager15onDatabaseReadyEb+0x2e4> ; lit@0x20dd4 =0x7f0
   20c10: e3570000     	cmp	r7, #0
   20c14: e7949002     	ldr	r9, [r4, r2] ; [r4+0x7f0] 0x4cee8 SYM APP_MGR_DLT_CONTEXT
   20c18: 1a000012     	bne	0x20c68 <_ZN19CApplicationManager15onDatabaseReadyEb+0x178> @ imm = #0x48
   20c1c: e5991008     	ldr	r1, [r9, #0x8] ; [r9+0x8] 0x4cef0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvb15CallerReferenceENS_4ListIb
   20c20: e3510000     	cmp	r1, #0
   20c24: 0a00000f     	beq	0x20c68 <_ZN19CApplicationManager15onDatabaseReadyEb+0x178> @ imm = #0x3c
   20c28: e1d100d0     	ldrsb	r0, [r1]
   20c2c: e3500000     	cmp	r0, #0
   20c30: da00000c     	ble	0x20c68 <_ZN19CApplicationManager15onDatabaseReadyEb+0x178> @ imm = #0x30
   20c34: e28db03c     	add	r11, sp, #60
   20c38: e1a00009     	mov	r0, r9
   20c3c: e3a02001     	mov	r2, #1
   20c40: e1a0100b     	mov	r1, r11
   20c44: ebffc3e0     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0xf080
   20c48: e3500000     	cmp	r0, #0
   20c4c: da000005     	ble	0x20c68 <_ZN19CApplicationManager15onDatabaseReadyEb+0x178> @ imm = #0x14
   20c50: e59fc188     	ldr	r12, [pc, #0x188]       @ 0x20de0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x2f0> ; lit@0x20de0 =0x1a63c
   20c54: e1a0000b     	mov	r0, r11
   20c58: e08f100c     	add	r1, pc, r12
   20c5c: ebffc794     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0xe1b0
   20c60: e1a0000b     	mov	r0, r11
   20c64: ebffc5ca     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0xe8d8
   20c68: e5950008     	ldr	r0, [r5, #0x8]
   20c6c: e3a07000     	mov	r7, #0
   20c70: ebffc729     	bl	0x1291c <_ZN28CApplicationExecutionControl37getApplicationExecutionControlBackendEv@plt> @ imm = #-0xe35c
   20c74: e59f2168     	ldr	r2, [pc, #0x168]        @ 0x20de4 <_ZN19CApplicationManager15onDatabaseReadyEb+0x2f4> ; lit@0x20de4 =0x7bc
   20c78: e59f3168     	ldr	r3, [pc, #0x168]        @ 0x20de8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x2f8> ; lit@0x20de8 =0x908
   20c7c: e794b002     	ldr	r11, [r4, r2] ; [r4+0x7bc] 0x4ceb4 SYM _ZN35IApplicationExecutionControlBackend19applicationLaunchedEyN35NApplicationEx
   20c80: e58d7030     	str	r7, [sp, #0x30]
   20c84: e58db02c     	str	r11, [sp, #0x2c]
   20c88: e28db028     	add	r11, sp, #40
   20c8c: e794c003     	ldr	r12, [r4, r3] ; [r4+0x908] 0x4d000 SYM _ZN19CApplicationManager21onApplicationLaunchedEyN35NApplicationExecutionControl
   20c90: e58d7038     	str	r7, [sp, #0x38]
   20c94: e58dc034     	str	r12, [sp, #0x34]
   20c98: e1a01000     	mov	r1, r0
   20c9c: e3a00010     	mov	r0, #16
   20ca0: e58d101c     	str	r1, [sp, #0x1c]
   20ca4: ebffc3cb     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0xf0d4
   20ca8: e59d1034     	ldr	r1, [sp, #0x34]
   20cac: e3a03001     	mov	r3, #1
   20cb0: e59d2038     	ldr	r2, [sp, #0x38]
   20cb4: e59fe130     	ldr	lr, [pc, #0x130]        @ 0x20dec <_ZN19CApplicationManager15onDatabaseReadyEb+0x2fc> ; lit@0x20dec =0x78c
   20cb8: e58d1020     	str	r1, [sp, #0x20]
   20cbc: e58d2024     	str	r2, [sp, #0x24]
   20cc0: e1a02008     	mov	r2, r8
   20cc4: e59d101c     	ldr	r1, [sp, #0x1c]
   20cc8: e1a0c000     	mov	r12, r0
   20ccc: e1a0000b     	mov	r0, r11
   20cd0: e58c3000     	str	r3, [r12]
   20cd4: e1a03005     	mov	r3, r5
   20cd8: e794800e     	ldr	r8, [r4, lr] ; [r4+0x78c] 0x4ce84 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvyN35NApplicationExecutionCont
   20cdc: e59fe10c     	ldr	lr, [pc, #0x10c]        @ 0x20df0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x300> ; lit@0x20df0 =0x6ec
   20ce0: e58d8018     	str	r8, [sp, #0x18]
   20ce4: e59d8020     	ldr	r8, [sp, #0x20]
   20ce8: e58c8008     	str	r8, [r12, #0x8]
   20cec: e59d8018     	ldr	r8, [sp, #0x18]
   20cf0: e58c8004     	str	r8, [r12, #0x4]
   20cf4: e59d8024     	ldr	r8, [sp, #0x24]
   20cf8: e58c800c     	str	r8, [r12, #0xc]
   20cfc: e58dc004     	str	r12, [sp, #0x4]
   20d00: e58da000     	str	r10, [sp]
   20d04: e58d7008     	str	r7, [sp, #0x8]
   20d08: e58d700c     	str	r7, [sp, #0xc]
   20d0c: e794400e     	ldr	r4, [r4, lr] ; [r4+0x6ec] 0x4cde4 SYM _ZN35IApplicationExecutionControlBackend16staticMetaObjectE
   20d10: e58d4010     	str	r4, [sp, #0x10]
   20d14: ebffc5f2     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0xe838
   20d18: e1a0000b     	mov	r0, r11
   20d1c: ebffc7ee     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0xe048
   20d20: e599a008     	ldr	r10, [r9, #0x8] ; [r9+0x8] 0x4cef0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvb15CallerReferenceENS_4ListIb
   20d24: e15a0007     	cmp	r10, r7
   20d28: 0affff92     	beq	0x20b78 <_ZN19CApplicationManager15onDatabaseReadyEb+0x88> @ imm = #-0x1b8
   20d2c: e1da00d0     	ldrsb	r0, [r10]
   20d30: e3500003     	cmp	r0, #3
   20d34: daffff8f     	ble	0x20b78 <_ZN19CApplicationManager15onDatabaseReadyEb+0x88> @ imm = #-0x1c4
   20d38: e1a00009     	mov	r0, r9
   20d3c: e28d903c     	add	r9, sp, #60
   20d40: e3a02004     	mov	r2, #4
   20d44: e1a01009     	mov	r1, r9
   20d48: ebffc39f     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0xf184
   20d4c: e1500007     	cmp	r0, r7
   20d50: daffff88     	ble	0x20b78 <_ZN19CApplicationManager15onDatabaseReadyEb+0x88> @ imm = #-0x1e0
   20d54: e59f7098     	ldr	r7, [pc, #0x98]         @ 0x20df4 <_ZN19CApplicationManager15onDatabaseReadyEb+0x304> ; lit@0x20df4 =0x1a588
   20d58: e1a00009     	mov	r0, r9
   20d5c: e08f1007     	add	r1, pc, r7
   20d60: ebffc753     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0xe2b4
   20d64: e595500c     	ldr	r5, [r5, #0xc]
   20d68: e1a00009     	mov	r0, r9
   20d6c: e595c010     	ldr	r12, [r5, #0x10]
   20d70: e25cb002     	subs	r11, r12, #2
   20d74: e27b3000     	rsbs	r3, r11, #0
   20d78: e0b3100b     	adcs	r1, r3, r11
   20d7c: ebffc40a     	bl	0x11dac <dlt_user_log_write_bool@plt> @ imm = #-0xefd8
   20d80: e59f1070     	ldr	r1, [pc, #0x70]         @ 0x20df8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x308> ; lit@0x20df8 =0x1a5ac
   20d84: e1a00009     	mov	r0, r9
   20d88: e08f1001     	add	r1, pc, r1
   20d8c: ebffc748     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0xe2e0
   20d90: e1a00009     	mov	r0, r9
   20d94: ebffc57e     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0xea08
   20d98: eaffff76     	b	0x20b78 <_ZN19CApplicationManager15onDatabaseReadyEb+0x88> @ imm = #-0x228
   20d9c: e59d0034     	ldr	r0, [sp, #0x34]
   20da0: e3a01002     	mov	r1, #2
   20da4: e3a02004     	mov	r2, #4
   20da8: ebffc51c     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xeb90
   20dac: eaffff94     	b	0x20c04 <_ZN19CApplicationManager15onDatabaseReadyEb+0x114> @ imm = #-0x1b0
   20db0: ebffc5e0     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xe880
   20db4: e1a0000a     	mov	r0, r10
   20db8: ebffc7b5     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe12c
   20dbc: e1a00008     	mov	r0, r8
   20dc0: ebffc45c     	bl	0x11f38 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0xee90
   20dc4: ebffc5e1     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0xe87c
   20dc8: eafffffb     	b	0x20dbc <_ZN19CApplicationManager15onDatabaseReadyEb+0x2cc> @ imm = #-0x14
   20dcc: 0002bbe8     	andeq	r11, r2, r8, ror #23
   20dd0: 000006e0     	andeq	r0, r0, r0, ror #13
   20dd4: 000007f0     	strdeq	r0, r1, [r0], -r0
   20dd8: 0001a7d0     	ldrdeq	r10, r11, [r1], -r0
   20ddc: 00019ef8     	strdeq	r9, r10, [r1], -r8
   20de0: 0001a63c     	andeq	r10, r1, r12, lsr r6
   20de4: 000007bc     	strheq	r0, [r0], -r12
   20de8: 00000908     	andeq	r0, r0, r8, lsl #18
   20dec: 0000078c     	andeq	r0, r0, r12, lsl #15
   20df0: 000006ec     	andeq	r0, r0, r12, ror #13
   20df4: 0001a588     	andeq	r10, r1, r8, lsl #11
   20df8: 0001a5ac     	andeq	r10, r1, r12, lsr #11
   20dfc: e59f3420     	ldr	r3, [pc, #0x420]        @ 0x21224 <_ZN19CApplicationManager15onDatabaseReadyEb+0x734> ; lit@0x21224 =0x2b8ec
   20e00: e59f2420     	ldr	r2, [pc, #0x420]        @ 0x21228 <_ZN19CApplicationManager15onDatabaseReadyEb+0x738> ; lit@0x21228 =0x6e0
   20e04: e08f3003     	add	r3, pc, r3
   20e08: e92d47f0     	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   20e0c: e1a09000     	mov	r9, r0
   20e10: e590600c     	ldr	r6, [r0, #0xc]
   20e14: e24dd008     	sub	sp, sp, #8
   20e18: e5907008     	ldr	r7, [r0, #0x8]
   20e1c: e793a002     	ldr	r10, [r3, r2] ; [r3+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   20e20: e2861004     	add	r1, r6, #4
   20e24: e2870004     	add	r0, r7, #4
   20e28: e0896101     	add	r6, r9, r1, lsl #2
   20e2c: e0897100     	add	r7, r9, r0, lsl #2
   20e30: e59a4000     	ldr	r4, [r10] ; [r10+0x0] 0x4cdd8 SYM __stack_chk_guard
   20e34: e1570006     	cmp	r7, r6
   20e38: 12468004     	subne	r8, r6, #4
   20e3c: e58d4004     	str	r4, [sp, #0x4]
   20e40: 11a05006     	movne	r5, r6
   20e44: 1a00004e     	bne	0x20f84 <_ZN19CApplicationManager15onDatabaseReadyEb+0x494> @ imm = #0x138
   20e48: ea0000ce     	b	0x21188 <_ZN19CApplicationManager15onDatabaseReadyEb+0x698> @ imm = #0x338
   20e4c: e3a01002     	mov	r1, #2
   20e50: e3a02004     	mov	r2, #4
   20e54: ebffc4f1     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xec3c
   20e58: e5940030     	ldr	r0, [r4, #0x30] ; [r4+0x30] 0x4ce08 SYM _ZN19CApplicationManager25onUnregisteredApplicationERKy
   20e5c: e5902000     	ldr	r2, [r0] ; [r0+0x0] 0x4ce08 SYM _ZN19CApplicationManager25onUnregisteredApplicationERKy
   20e60: e3520000     	cmp	r2, #0
   20e64: 1a0000b1     	bne	0x21130 <_ZN19CApplicationManager15onDatabaseReadyEb+0x640> @ imm = #0x2c4
   20e68: e3a01002     	mov	r1, #2
   20e6c: e3a02004     	mov	r2, #4
   20e70: ebffc4ea     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xec58
   20e74: e594002c     	ldr	r0, [r4, #0x2c] ; [r4+0x2c] 0x4ce04 SYM _Z19qDBusMarshallHelperIN26NApplicationControlService20SApplicationMetadataEEvR1
   20e78: e590c000     	ldr	r12, [r0] ; [r0+0x0] 0x4ce04 SYM _Z19qDBusMarshallHelperIN26NApplicationControlService20SApplicationMetadataEEvR1
   20e7c: e35c0000     	cmp	r12, #0
   20e80: 1a0000b5     	bne	0x2115c <_ZN19CApplicationManager15onDatabaseReadyEb+0x66c> @ imm = #0x2d4
   20e84: e3a01002     	mov	r1, #2
   20e88: e3a02004     	mov	r2, #4
   20e8c: ebffc4e3     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xec74
   20e90: e5940028     	ldr	r0, [r4, #0x28] ; [r4+0x28] 0x4ce00 SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperI15CallerReferenceLb1EE8DestructE
   20e94: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x4ce00 SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperI15CallerReferenceLb1EE8DestructE
   20e98: e3530000     	cmp	r3, #0
   20e9c: 1a000098     	bne	0x21104 <_ZN19CApplicationManager15onDatabaseReadyEb+0x614> @ imm = #0x260
   20ea0: e3a01002     	mov	r1, #2
   20ea4: e3a02004     	mov	r2, #4
   20ea8: ebffc4dc     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xec90
   20eac: e5940024     	ldr	r0, [r4, #0x24] ; [r4+0x24] 0x4cdfc SYM _ZN17QtMetaTypePrivate19IteratorOwnerCommonIN5QListIiE14const_iteratorEE7advance
   20eb0: e5902000     	ldr	r2, [r0] ; [r0+0x0] 0x4cdfc SYM _ZN17QtMetaTypePrivate19IteratorOwnerCommonIN5QListIiE14const_iteratorEE7advance
   20eb4: e3520000     	cmp	r2, #0
   20eb8: 1a000086     	bne	0x210d8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x5e8> @ imm = #0x218
   20ebc: e3a01002     	mov	r1, #2
   20ec0: e3a02004     	mov	r2, #4
   20ec4: ebffc4d5     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xecac
   20ec8: e5940020     	ldr	r0, [r4, #0x20] ; [r4+0x20] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   20ecc: e590e000     	ldr	lr, [r0] ; [r0+0x0] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   20ed0: e35e0000     	cmp	lr, #0
   20ed4: 1a000074     	bne	0x210ac <_ZN19CApplicationManager15onDatabaseReadyEb+0x5bc> @ imm = #0x1d0
   20ed8: e3a01002     	mov	r1, #2
   20edc: e3a02004     	mov	r2, #4
   20ee0: ebffc4ce     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xecc8
   20ee4: e594001c     	ldr	r0, [r4, #0x1c] ; [r4+0x1c] 0x4cdf4 SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32E
   20ee8: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x4cdf4 SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32E
   20eec: e3510000     	cmp	r1, #0
   20ef0: 1a000062     	bne	0x21080 <_ZN19CApplicationManager15onDatabaseReadyEb+0x590> @ imm = #0x188
   20ef4: e3a01002     	mov	r1, #2
   20ef8: e3a02004     	mov	r2, #4
   20efc: ebffc4c7     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xece4
   20f00: e5940018     	ldr	r0, [r4, #0x18] ; [r4+0x18] 0x4cdf0 SYM _ZZN13PrivateLogger14privateContextEvE1c
   20f04: e5902000     	ldr	r2, [r0] ; [r0+0x0] 0x4cdf0 SYM _ZZN13PrivateLogger14privateContextEvE1c
   20f08: e3520000     	cmp	r2, #0
   20f0c: 1a000050     	bne	0x21054 <_ZN19CApplicationManager15onDatabaseReadyEb+0x564> @ imm = #0x140
   20f10: e3a01002     	mov	r1, #2
   20f14: e3a02004     	mov	r2, #4
   20f18: ebffc4c0     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xed00
   20f1c: e5940014     	ldr	r0, [r4, #0x14] ; [r4+0x14] 0x4cdec SYM _ZN14CPolicyManager20policyManagerStoppedEv
   20f20: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x4cdec SYM _ZN14CPolicyManager20policyManagerStoppedEv
   20f24: e3530000     	cmp	r3, #0
   20f28: 1a00003e     	bne	0x21028 <_ZN19CApplicationManager15onDatabaseReadyEb+0x538> @ imm = #0xf8
   20f2c: e3a01002     	mov	r1, #2
   20f30: e3a02004     	mov	r2, #4
   20f34: ebffc4b9     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xed1c
   20f38: e5940010     	ldr	r0, [r4, #0x10] ; [r4+0x10] 0x4cde8 SYM _ZN17QtMetaTypePrivate23QSequentialIterableImpl15moveToBeginImplI5QListIiEEEvPKv
   20f3c: e590c000     	ldr	r12, [r0] ; [r0+0x0] 0x4cde8 SYM _ZN17QtMetaTypePrivate23QSequentialIterableImpl15moveToBeginImplI5QListIiEEEvPKv
   20f40: e35c0000     	cmp	r12, #0
   20f44: 1a00002c     	bne	0x20ffc <_ZN19CApplicationManager15onDatabaseReadyEb+0x50c> @ imm = #0xb0
   20f48: e3a01002     	mov	r1, #2
   20f4c: e3a02004     	mov	r2, #4
   20f50: ebffc4b2     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xed38
   20f54: e5940008     	ldr	r0, [r4, #0x8] ; [r4+0x8] 0x4cde0 SYM _ZTV19CApplicationManager
   20f58: e5902000     	ldr	r2, [r0] ; [r0+0x0] 0x4cde0 SYM _ZTV19CApplicationManager
   20f5c: e3520000     	cmp	r2, #0
   20f60: 1a00001a     	bne	0x20fd0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x4e0> @ imm = #0x68
   20f64: e3a01002     	mov	r1, #2
   20f68: e3a02004     	mov	r2, #4
   20f6c: ebffc4ab     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xed54
   20f70: e1a00004     	mov	r0, r4
   20f74: ebffc512     	bl	0x123c4 <_ZdlPv@plt>    @ imm = #-0xebb8
   20f78: e2455004     	sub	r5, r5, #4
   20f7c: e1570005     	cmp	r7, r5
   20f80: 0a000080     	beq	0x21188 <_ZN19CApplicationManager15onDatabaseReadyEb+0x698> @ imm = #0x200
   20f84: e066c005     	rsb	r12, r6, r5
   20f88: e798400c     	ldr	r4, [r8, r12]
   20f8c: e3540000     	cmp	r4, #0
   20f90: 0afffff8     	beq	0x20f78 <_ZN19CApplicationManager15onDatabaseReadyEb+0x488> @ imm = #-0x20
   20f94: e5940034     	ldr	r0, [r4, #0x34] ; [r4+0x34] 0x4ce0c SYM _Z19qDBusMarshallHelperI5QListIiEEvR13QDBusArgumentPKT_
   20f98: e590e000     	ldr	lr, [r0] ; [r0+0x0] 0x4ce0c SYM _Z19qDBusMarshallHelperI5QListIiEEvR13QDBusArgumentPKT_
   20f9c: e35e0000     	cmp	lr, #0
   20fa0: 0affffa9     	beq	0x20e4c <_ZN19CApplicationManager15onDatabaseReadyEb+0x35c> @ imm = #-0x15c
   20fa4: e37e0001     	cmn	lr, #1
   20fa8: 0affffaa     	beq	0x20e58 <_ZN19CApplicationManager15onDatabaseReadyEb+0x368> @ imm = #-0x158
   20fac: e1903f9f     	ldrex	r3, [r0]
   20fb0: e2433001     	sub	r3, r3, #1
   20fb4: e1802f93     	strex	r2, r3, [r0]
   20fb8: e3320000     	teq	r2, #0
   20fbc: 1afffffa     	bne	0x20fac <_ZN19CApplicationManager15onDatabaseReadyEb+0x4bc> @ imm = #-0x18
   20fc0: e3530000     	cmp	r3, #0
   20fc4: 1affffa3     	bne	0x20e58 <_ZN19CApplicationManager15onDatabaseReadyEb+0x368> @ imm = #-0x174
   20fc8: e5940034     	ldr	r0, [r4, #0x34] ; [r4+0x34] 0x4ce0c SYM _Z19qDBusMarshallHelperI5QListIiEEvR13QDBusArgumentPKT_
   20fcc: eaffff9e     	b	0x20e4c <_ZN19CApplicationManager15onDatabaseReadyEb+0x35c> @ imm = #-0x188
   20fd0: e3720001     	cmn	r2, #1
   20fd4: 0affffe5     	beq	0x20f70 <_ZN19CApplicationManager15onDatabaseReadyEb+0x480> @ imm = #-0x6c
   20fd8: e1903f9f     	ldrex	r3, [r0]
   20fdc: e2433001     	sub	r3, r3, #1
   20fe0: e1802f93     	strex	r2, r3, [r0]
   20fe4: e3320000     	teq	r2, #0
   20fe8: 1afffffa     	bne	0x20fd8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x4e8> @ imm = #-0x18
   20fec: e3530000     	cmp	r3, #0
   20ff0: 1affffde     	bne	0x20f70 <_ZN19CApplicationManager15onDatabaseReadyEb+0x480> @ imm = #-0x88
   20ff4: e5940008     	ldr	r0, [r4, #0x8] ; [r4+0x8] 0x4cde0 SYM _ZTV19CApplicationManager
   20ff8: eaffffd9     	b	0x20f64 <_ZN19CApplicationManager15onDatabaseReadyEb+0x474> @ imm = #-0x9c
   20ffc: e37c0001     	cmn	r12, #1
   21000: 0affffd3     	beq	0x20f54 <_ZN19CApplicationManager15onDatabaseReadyEb+0x464> @ imm = #-0xb4
   21004: e190ef9f     	ldrex	lr, [r0]
   21008: e24ee001     	sub	lr, lr, #1
   2100c: e1802f9e     	strex	r2, lr, [r0]
   21010: e3320000     	teq	r2, #0
   21014: 1afffffa     	bne	0x21004 <_ZN19CApplicationManager15onDatabaseReadyEb+0x514> @ imm = #-0x18
   21018: e35e0000     	cmp	lr, #0
   2101c: 1affffcc     	bne	0x20f54 <_ZN19CApplicationManager15onDatabaseReadyEb+0x464> @ imm = #-0xd0
   21020: e5940010     	ldr	r0, [r4, #0x10] ; [r4+0x10] 0x4cde8 SYM _ZN17QtMetaTypePrivate23QSequentialIterableImpl15moveToBeginImplI5QListIiEEEvPKv
   21024: eaffffc7     	b	0x20f48 <_ZN19CApplicationManager15onDatabaseReadyEb+0x458> @ imm = #-0xe4
   21028: e3730001     	cmn	r3, #1
   2102c: 0affffc1     	beq	0x20f38 <_ZN19CApplicationManager15onDatabaseReadyEb+0x448> @ imm = #-0xfc
   21030: e1901f9f     	ldrex	r1, [r0]
   21034: e2411001     	sub	r1, r1, #1
   21038: e1802f91     	strex	r2, r1, [r0]
   2103c: e3320000     	teq	r2, #0
   21040: 1afffffa     	bne	0x21030 <_ZN19CApplicationManager15onDatabaseReadyEb+0x540> @ imm = #-0x18
   21044: e3510000     	cmp	r1, #0
   21048: 1affffba     	bne	0x20f38 <_ZN19CApplicationManager15onDatabaseReadyEb+0x448> @ imm = #-0x118
   2104c: e5940014     	ldr	r0, [r4, #0x14] ; [r4+0x14] 0x4cdec SYM _ZN14CPolicyManager20policyManagerStoppedEv
   21050: eaffffb5     	b	0x20f2c <_ZN19CApplicationManager15onDatabaseReadyEb+0x43c> @ imm = #-0x12c
   21054: e3720001     	cmn	r2, #1
   21058: 0affffaf     	beq	0x20f1c <_ZN19CApplicationManager15onDatabaseReadyEb+0x42c> @ imm = #-0x144
   2105c: e190ef9f     	ldrex	lr, [r0]
   21060: e24ee001     	sub	lr, lr, #1
   21064: e1802f9e     	strex	r2, lr, [r0]
   21068: e3320000     	teq	r2, #0
   2106c: 1afffffa     	bne	0x2105c <_ZN19CApplicationManager15onDatabaseReadyEb+0x56c> @ imm = #-0x18
   21070: e35e0000     	cmp	lr, #0
   21074: 1affffa8     	bne	0x20f1c <_ZN19CApplicationManager15onDatabaseReadyEb+0x42c> @ imm = #-0x160
   21078: e5940018     	ldr	r0, [r4, #0x18] ; [r4+0x18] 0x4cdf0 SYM _ZZN13PrivateLogger14privateContextEvE1c
   2107c: eaffffa3     	b	0x20f10 <_ZN19CApplicationManager15onDatabaseReadyEb+0x420> @ imm = #-0x174
   21080: e3710001     	cmn	r1, #1
   21084: 0affff9d     	beq	0x20f00 <_ZN19CApplicationManager15onDatabaseReadyEb+0x410> @ imm = #-0x18c
   21088: e190cf9f     	ldrex	r12, [r0]
   2108c: e24cc001     	sub	r12, r12, #1
   21090: e1802f9c     	strex	r2, r12, [r0]
   21094: e3320000     	teq	r2, #0
   21098: 1afffffa     	bne	0x21088 <_ZN19CApplicationManager15onDatabaseReadyEb+0x598> @ imm = #-0x18
   2109c: e35c0000     	cmp	r12, #0
   210a0: 1affff96     	bne	0x20f00 <_ZN19CApplicationManager15onDatabaseReadyEb+0x410> @ imm = #-0x1a8
   210a4: e594001c     	ldr	r0, [r4, #0x1c] ; [r4+0x1c] 0x4cdf4 SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32E
   210a8: eaffff91     	b	0x20ef4 <_ZN19CApplicationManager15onDatabaseReadyEb+0x404> @ imm = #-0x1bc
   210ac: e37e0001     	cmn	lr, #1
   210b0: 0affff8b     	beq	0x20ee4 <_ZN19CApplicationManager15onDatabaseReadyEb+0x3f4> @ imm = #-0x1d4
   210b4: e1903f9f     	ldrex	r3, [r0]
   210b8: e2433001     	sub	r3, r3, #1
   210bc: e1802f93     	strex	r2, r3, [r0]
   210c0: e3320000     	teq	r2, #0
   210c4: 1afffffa     	bne	0x210b4 <_ZN19CApplicationManager15onDatabaseReadyEb+0x5c4> @ imm = #-0x18
   210c8: e3530000     	cmp	r3, #0
   210cc: 1affff84     	bne	0x20ee4 <_ZN19CApplicationManager15onDatabaseReadyEb+0x3f4> @ imm = #-0x1f0
   210d0: e5940020     	ldr	r0, [r4, #0x20] ; [r4+0x20] 0x4cdf8 SYM _ZN16CDatabaseHandler13sDBFieldNamesE
   210d4: eaffff7f     	b	0x20ed8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x3e8> @ imm = #-0x204
   210d8: e3720001     	cmn	r2, #1
   210dc: 0affff79     	beq	0x20ec8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x3d8> @ imm = #-0x21c
   210e0: e190cf9f     	ldrex	r12, [r0]
   210e4: e24cc001     	sub	r12, r12, #1
   210e8: e1802f9c     	strex	r2, r12, [r0]
   210ec: e3320000     	teq	r2, #0
   210f0: 1afffffa     	bne	0x210e0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x5f0> @ imm = #-0x18
   210f4: e35c0000     	cmp	r12, #0
   210f8: 1affff72     	bne	0x20ec8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x3d8> @ imm = #-0x238
   210fc: e5940024     	ldr	r0, [r4, #0x24] ; [r4+0x24] 0x4cdfc SYM _ZN17QtMetaTypePrivate19IteratorOwnerCommonIN5QListIiE14const_iteratorEE7advance
   21100: eaffff6d     	b	0x20ebc <_ZN19CApplicationManager15onDatabaseReadyEb+0x3cc> @ imm = #-0x24c
   21104: e3730001     	cmn	r3, #1
   21108: 0affff67     	beq	0x20eac <_ZN19CApplicationManager15onDatabaseReadyEb+0x3bc> @ imm = #-0x264
   2110c: e1901f9f     	ldrex	r1, [r0]
   21110: e2411001     	sub	r1, r1, #1
   21114: e1802f91     	strex	r2, r1, [r0]
   21118: e3320000     	teq	r2, #0
   2111c: 1afffffa     	bne	0x2110c <_ZN19CApplicationManager15onDatabaseReadyEb+0x61c> @ imm = #-0x18
   21120: e3510000     	cmp	r1, #0
   21124: 1affff60     	bne	0x20eac <_ZN19CApplicationManager15onDatabaseReadyEb+0x3bc> @ imm = #-0x280
   21128: e5940028     	ldr	r0, [r4, #0x28] ; [r4+0x28] 0x4ce00 SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperI15CallerReferenceLb1EE8DestructE
   2112c: eaffff5b     	b	0x20ea0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x3b0> @ imm = #-0x294
   21130: e3720001     	cmn	r2, #1
   21134: 0affff4e     	beq	0x20e74 <_ZN19CApplicationManager15onDatabaseReadyEb+0x384> @ imm = #-0x2c8
   21138: e1901f9f     	ldrex	r1, [r0]
   2113c: e2411001     	sub	r1, r1, #1
   21140: e1802f91     	strex	r2, r1, [r0]
   21144: e3320000     	teq	r2, #0
   21148: 1afffffa     	bne	0x21138 <_ZN19CApplicationManager15onDatabaseReadyEb+0x648> @ imm = #-0x18
   2114c: e3510000     	cmp	r1, #0
   21150: 1affff47     	bne	0x20e74 <_ZN19CApplicationManager15onDatabaseReadyEb+0x384> @ imm = #-0x2e4
   21154: e5940030     	ldr	r0, [r4, #0x30] ; [r4+0x30] 0x4ce08 SYM _ZN19CApplicationManager25onUnregisteredApplicationERKy
   21158: eaffff42     	b	0x20e68 <_ZN19CApplicationManager15onDatabaseReadyEb+0x378> @ imm = #-0x2f8
   2115c: e37c0001     	cmn	r12, #1
   21160: 0affff4a     	beq	0x20e90 <_ZN19CApplicationManager15onDatabaseReadyEb+0x3a0> @ imm = #-0x2d8
   21164: e190ef9f     	ldrex	lr, [r0]
   21168: e24ee001     	sub	lr, lr, #1
   2116c: e1802f9e     	strex	r2, lr, [r0]
   21170: e3320000     	teq	r2, #0
   21174: 1afffffa     	bne	0x21164 <_ZN19CApplicationManager15onDatabaseReadyEb+0x674> @ imm = #-0x18
   21178: e35e0000     	cmp	lr, #0
   2117c: 1affff43     	bne	0x20e90 <_ZN19CApplicationManager15onDatabaseReadyEb+0x3a0> @ imm = #-0x2f4
   21180: e594002c     	ldr	r0, [r4, #0x2c] ; [r4+0x2c] 0x4ce04 SYM _Z19qDBusMarshallHelperIN26NApplicationControlService20SApplicationMetadataEEvR1
   21184: eaffff3e     	b	0x20e84 <_ZN19CApplicationManager15onDatabaseReadyEb+0x394> @ imm = #-0x308
   21188: e59d5004     	ldr	r5, [sp, #0x4]
   2118c: e59a8000     	ldr	r8, [r10] ; [r10+0x0] 0x4cdd8 SYM __stack_chk_guard
   21190: e1550008     	cmp	r5, r8
   21194: 1a000018     	bne	0x211fc <_ZN19CApplicationManager15onDatabaseReadyEb+0x70c> @ imm = #0x60
   21198: e1a00009     	mov	r0, r9
   2119c: e28dd008     	add	sp, sp, #8
   211a0: e8bd47f0     	pop	{r4, r5, r6, r7, r8, r9, r10, lr}
   211a4: eaffc54f     	b	0x126e8 <_ZN9QListData7disposeEPNS_4DataE@plt> @ imm = #-0xeac4
   211a8: e2840030     	add	r0, r4, #48
   211ac: ebffc6b8     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe520
   211b0: e284002c     	add	r0, r4, #44
   211b4: ebffc6b6     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe528
   211b8: e2840028     	add	r0, r4, #40
   211bc: ebffc6b4     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe530
   211c0: e2840024     	add	r0, r4, #36
   211c4: ebffc6b2     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe538
   211c8: e2840020     	add	r0, r4, #32
   211cc: ebffc6b0     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe540
   211d0: e284001c     	add	r0, r4, #28
   211d4: ebffc6ae     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe548
   211d8: e2840018     	add	r0, r4, #24
   211dc: ebffc6ac     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe550
   211e0: e2840014     	add	r0, r4, #20
   211e4: ebffc6aa     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe558
   211e8: e2840010     	add	r0, r4, #16
   211ec: ebffc6a8     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe560
   211f0: e2840008     	add	r0, r4, #8
   211f4: ebffc6a6     	bl	0x12c94 <_ZN7QStringD1Ev@plt> @ imm = #-0xe568
   211f8: ebffc4d4     	bl	0x12550 <__cxa_end_cleanup@plt> @ imm = #-0xecb0
   211fc: ebffc4cd     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0xeccc
   21200: eafffffa     	b	0x211f0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x700> @ imm = #-0x18
   21204: eafffff7     	b	0x211e8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x6f8> @ imm = #-0x24
   21208: eafffff4     	b	0x211e0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x6f0> @ imm = #-0x30
   2120c: eafffff1     	b	0x211d8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x6e8> @ imm = #-0x3c
   21210: eaffffee     	b	0x211d0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x6e0> @ imm = #-0x48
   21214: eaffffeb     	b	0x211c8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x6d8> @ imm = #-0x54
   21218: eaffffe8     	b	0x211c0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x6d0> @ imm = #-0x60
   2121c: eaffffe5     	b	0x211b8 <_ZN19CApplicationManager15onDatabaseReadyEb+0x6c8> @ imm = #-0x6c
   21220: eaffffe2     	b	0x211b0 <_ZN19CApplicationManager15onDatabaseReadyEb+0x6c0> @ imm = #-0x78
   21224: 0002b8ec     	andeq	r11, r2, r12, ror #17
   21228: 000006e0     	andeq	r0, r0, r0, ror #13

0002122c <_ZN19CApplicationManager27onRequestApplicationDetailsERK5QListIyERKS0_IiE15CallerReference>:
