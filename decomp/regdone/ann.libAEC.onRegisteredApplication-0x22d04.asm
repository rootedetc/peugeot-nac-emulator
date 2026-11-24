
usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

00022d04 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference>:
   22d04: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   22d08: e1a05000     	mov	r5, r0
   22d0c: e59f4ec0     	ldr	r4, [pc, #0xec0]        @ 0x23bd4 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xed0> ; lit@0x23bd4 =0x299d4
   22d10: e24dde92     	sub	sp, sp, #2336
   22d14: e59f3ebc     	ldr	r3, [pc, #0xebc]        @ 0x23bd8 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xed4> ; lit@0x23bd8 =0x6e0
   22d18: e1a06001     	mov	r6, r1
   22d1c: e08f4004     	add	r4, pc, r4
   22d20: e24dd00c     	sub	sp, sp, #12
   22d24: e1a07002     	mov	r7, r2
   22d28: e7940003     	ldr	r0, [r4, r3] ; [r4+0x6e0] 0x4cdd8 SYM __stack_chk_guard
   22d2c: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x4cdd8 SYM __stack_chk_guard
   22d30: e58d0024     	str	r0, [sp, #0x24]
   22d34: e58d1924     	str	r1, [sp, #0x924]
   22d38: e5d521cc     	ldrb	r2, [r5, #0x1cc]
   22d3c: e3520000     	cmp	r2, #0
   22d40: 1a000049     	bne	0x22e6c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x168> @ imm = #0x124
   22d44: e59f5e90     	ldr	r5, [pc, #0xe90]        @ 0x23bdc <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xed8> ; lit@0x23bdc =0x7f0
   22d48: e7940005     	ldr	r0, [r4, r5] ; [r4+0x7f0] 0x4cee8 SYM APP_MGR_DLT_CONTEXT
   22d4c: e5907008     	ldr	r7, [r0, #0x8] ; [r0+0x8] 0x4cef0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvb15CallerReferenceENS_4ListIb
   22d50: e3570000     	cmp	r7, #0
   22d54: 0a00003c     	beq	0x22e4c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x148> @ imm = #0xf0
   22d58: e1d780d0     	ldrsb	r8, [r7]
   22d5c: e3580001     	cmp	r8, #1
   22d60: da000039     	ble	0x22e4c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x148> @ imm = #0xe4
   22d64: e28d9f43     	add	r9, sp, #268
   22d68: e3a02002     	mov	r2, #2
   22d6c: e1a01009     	mov	r1, r9
   22d70: ebffbb95     	bl	0x11bcc <dlt_user_log_write_start@plt> @ imm = #-0x111ac
   22d74: e3500000     	cmp	r0, #0
   22d78: da000033     	ble	0x22e4c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x148> @ imm = #0xcc
   22d7c: e59fae5c     	ldr	r10, [pc, #0xe5c]       @ 0x23be0 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xedc> ; lit@0x23be0 =0x188fc
   22d80: e1a00009     	mov	r0, r9
   22d84: e08f100a     	add	r1, pc, r10
   22d88: ebffbf49     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x102dc
   22d8c: e5966008     	ldr	r6, [r6, #0x8]
   22d90: e596b000     	ldr	r11, [r6]
   22d94: e58d60b0     	str	r6, [sp, #0xb0]
   22d98: e28bc001     	add	r12, r11, #1
   22d9c: e35c0001     	cmp	r12, #1
   22da0: 9a000004     	bls	0x22db8 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xb4> @ imm = #0x10
   22da4: e1962f9f     	ldrex	r2, [r6]
   22da8: e2822001     	add	r2, r2, #1
   22dac: e1861f92     	strex	r1, r2, [r6]
   22db0: e3310000     	teq	r1, #0
   22db4: 1afffffa     	bne	0x22da4 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xa0> @ imm = #-0x18
   22db8: e28de0b8     	add	lr, sp, #184
   22dbc: e28db0c8     	add	r11, sp, #200
   22dc0: e24e6008     	sub	r6, lr, #8
   22dc4: e1a0000b     	mov	r0, r11
   22dc8: e1a01006     	mov	r1, r6
   22dcc: ebffbcbc     	bl	0x120c4 <_ZNK7QString11toLocal8BitEv@plt> @ imm = #-0x10d10
   22dd0: e59d40c8     	ldr	r4, [sp, #0xc8]
   22dd4: e1a00009     	mov	r0, r9
   22dd8: e594300c     	ldr	r3, [r4, #0xc] ; [r4+0xc] 0x4c704 SYM dlt_user_log_write_int32
   22ddc: e0841003     	add	r1, r4, r3
   22de0: ebffbf33     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x10334
   22de4: e59f1df8     	ldr	r1, [pc, #0xdf8]        @ 0x23be4 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xee0> ; lit@0x23be4 =0x18728
   22de8: e1a00009     	mov	r0, r9
   22dec: e08f1001     	add	r1, pc, r1
   22df0: ebffbf2f     	bl	0x12ab4 <dlt_user_log_write_string@plt> @ imm = #-0x10344
   22df4: e59d00c8     	ldr	r0, [sp, #0xc8]
   22df8: e5902000     	ldr	r2, [r0]
   22dfc: e3520000     	cmp	r2, #0
   22e00: 0a000172     	beq	0x233d0 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x6cc> @ imm = #0x5c8
   22e04: e3720001     	cmn	r2, #1
   22e08: 0a000006     	beq	0x22e28 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x124> @ imm = #0x18
   22e0c: e1905f9f     	ldrex	r5, [r0]
   22e10: e2455001     	sub	r5, r5, #1
   22e14: e1802f95     	strex	r2, r5, [r0]
   22e18: e3320000     	teq	r2, #0
   22e1c: 1afffffa     	bne	0x22e0c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x108> @ imm = #-0x18
   22e20: e3550000     	cmp	r5, #0
   22e24: 0a000168     	beq	0x233cc <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x6c8> @ imm = #0x5a0
   22e28: e59d00b0     	ldr	r0, [sp, #0xb0]
   22e2c: e5907000     	ldr	r7, [r0]
   22e30: e3570000     	cmp	r7, #0
   22e34: 1a00027f     	bne	0x23838 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xb34> @ imm = #0x9fc
   22e38: e3a01002     	mov	r1, #2
   22e3c: e3a02004     	mov	r2, #4
   22e40: ebffbcf6     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x10c28
   22e44: e1a00009     	mov	r0, r9
   22e48: ebffbd51     	bl	0x12394 <dlt_user_log_write_finish@plt> @ imm = #-0x10abc
   22e4c: e59d7024     	ldr	r7, [sp, #0x24]
   22e50: e59d0924     	ldr	r0, [sp, #0x924]
   22e54: e597a000     	ldr	r10, [r7] ; [r7+0x0] 0x4cef0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvb15CallerReferenceENS_4ListIb
   22e58: e150000a     	cmp	r0, r10
   22e5c: 1a00043a     	bne	0x23f4c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x1248> @ imm = #0x10e8
   22e60: e28dde92     	add	sp, sp, #2336
   22e64: e28dd00c     	add	sp, sp, #12
   22e68: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
   22e6c: e59f0d74     	ldr	r0, [pc, #0xd74]        @ 0x23be8 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xee4> ; lit@0x23be8 =0x19040
   22e70: f2c00010     	vmov.i32	d16, #0x0
   22e74: e3a01000     	mov	r1, #0
   22e78: e28db0c8     	add	r11, sp, #200
   22e7c: e08f9000     	add	r9, pc, r0
   22e80: edcb0b00     	vstr	d16, [r11]
   22e84: e28da058     	add	r10, sp, #88
   22e88: edca0b00     	vstr	d16, [r10]
   22e8c: e1a00009     	mov	r0, r9
   22e90: ebffbc91     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10dbc
   22e94: e3a01000     	mov	r1, #0
   22e98: e58d00d0     	str	r0, [sp, #0xd0]
   22e9c: e1a00009     	mov	r0, r9
   22ea0: ebffbc8d     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10dcc
   22ea4: e59fcd40     	ldr	r12, [pc, #0xd40]       @ 0x23bec <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xee8> ; lit@0x23bec =0x1900c
   22ea8: e3a01000     	mov	r1, #0
   22eac: e58d00d8     	str	r0, [sp, #0xd8]
   22eb0: e08f000c     	add	r0, pc, r12
   22eb4: ebffbc88     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10de0
   22eb8: e59fed30     	ldr	lr, [pc, #0xd30]        @ 0x23bf0 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xeec> ; lit@0x23bf0 =0x18ff8
   22ebc: e3a01000     	mov	r1, #0
   22ec0: e58d00dc     	str	r0, [sp, #0xdc]
   22ec4: e08f000e     	add	r0, pc, lr
   22ec8: ebffbc83     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10df4
   22ecc: e59f3d20     	ldr	r3, [pc, #0xd20]        @ 0x23bf4 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xef0> ; lit@0x23bf4 =0x18fe4
   22ed0: e3a01000     	mov	r1, #0
   22ed4: e58d00e0     	str	r0, [sp, #0xe0]
   22ed8: e08f0003     	add	r0, pc, r3
   22edc: ebffbc7e     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10e08
   22ee0: e59f2d10     	ldr	r2, [pc, #0xd10]        @ 0x23bf8 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xef4> ; lit@0x23bf8 =0x18fd0
   22ee4: e3a01000     	mov	r1, #0
   22ee8: e58d00e4     	str	r0, [sp, #0xe4]
   22eec: e08f0002     	add	r0, pc, r2
   22ef0: ebffbc79     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10e1c
   22ef4: e59f8d00     	ldr	r8, [pc, #0xd00]        @ 0x23bfc <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xef8> ; lit@0x23bfc =0x18fbc
   22ef8: e3a01000     	mov	r1, #0
   22efc: e58d00e8     	str	r0, [sp, #0xe8]
   22f00: e08f0008     	add	r0, pc, r8
   22f04: ebffbc74     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10e30
   22f08: e58d00ec     	str	r0, [sp, #0xec]
   22f0c: e3a01000     	mov	r1, #0
   22f10: e59f0ce8     	ldr	r0, [pc, #0xce8]        @ 0x23c00 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xefc> ; lit@0x23c00 =0x18fa8
   22f14: e08f0000     	add	r0, pc, r0
   22f18: ebffbc6f     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10e44
   22f1c: e59f9ce0     	ldr	r9, [pc, #0xce0]        @ 0x23c04 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xf00> ; lit@0x23c04 =0x18f94
   22f20: e3a01000     	mov	r1, #0
   22f24: e58d00f0     	str	r0, [sp, #0xf0]
   22f28: e08f0009     	add	r0, pc, r9
   22f2c: ebffbc6a     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10e58
   22f30: e59fccd0     	ldr	r12, [pc, #0xcd0]       @ 0x23c08 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xf04> ; lit@0x23c08 =0x18f80
   22f34: e3a01000     	mov	r1, #0
   22f38: e58d00f4     	str	r0, [sp, #0xf4]
   22f3c: e08f000c     	add	r0, pc, r12
   22f40: ebffbc65     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10e6c
   22f44: e59fecc0     	ldr	lr, [pc, #0xcc0]        @ 0x23c0c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xf08> ; lit@0x23c0c =0x18f6c
   22f48: e3a01000     	mov	r1, #0
   22f4c: e58d00f8     	str	r0, [sp, #0xf8]
   22f50: e08f000e     	add	r0, pc, lr
   22f54: ebffbc60     	bl	0x120dc <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10e80
   22f58: e59f2cb0     	ldr	r2, [pc, #0xcb0]        @ 0x23c10 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xf0c> ; lit@0x23c10 =0x7c4
   22f5c: e3a03000     	mov	r3, #0
   22f60: e58d00fc     	str	r0, [sp, #0xfc]
   22f64: e3a01001     	mov	r1, #1
   22f68: e58d3074     	str	r3, [sp, #0x74]
   22f6c: e28d8078     	add	r8, sp, #120
   22f70: e5cd1100     	strb	r1, [sp, #0x100]
   22f74: e58d3078     	str	r3, [sp, #0x78]
   22f78: e7949002     	ldr	r9, [r4, r2] ; [r4+0x7c4] 0x4cebc SYM _ZN10QArrayData11shared_nullE
   22f7c: e595000c     	ldr	r0, [r5, #0xc]
   22f80: e58d9020     	str	r9, [sp, #0x20]
   22f84: e58d907c     	str	r9, [sp, #0x7c]
   22f88: ebffbf11     	bl	0x12bd4 <_ZN14CPolicyManager19getApplicationStateEv@plt> @ imm = #-0x103bc
   22f8c: e58d0074     	str	r0, [sp, #0x74]
   22f90: e28d90a8     	add	r9, sp, #168
   22f94: e59d0020     	ldr	r0, [sp, #0x20]
   22f98: e1a01006     	mov	r1, r6
   22f9c: e59dc020     	ldr	r12, [sp, #0x20]
   22fa0: e2498008     	sub	r8, r9, #8
   22fa4: e58d8028     	str	r8, [sp, #0x28]
   22fa8: e2858018     	add	r8, r5, #24
   22fac: e58d00a0     	str	r0, [sp, #0xa0]
   22fb0: e28d00a0     	add	r0, sp, #160
   22fb4: e58dc0a4     	str	r12, [sp, #0xa4]
   22fb8: e58dc0a8     	str	r12, [sp, #0xa8]
   22fbc: e58dc0ac     	str	r12, [sp, #0xac]
   22fc0: ebffbdb9     	bl	0x126ac <_ZN7QStringaSERKS_@plt> @ imm = #-0x1091c
   22fc4: e2490004     	sub	r0, r9, #4
   22fc8: e2861004     	add	r1, r6, #4
   22fcc: ebffbdb6     	bl	0x126ac <_ZN7QStringaSERKS_@plt> @ imm = #-0x10928
   22fd0: e1a00009     	mov	r0, r9
   22fd4: e2861008     	add	r1, r6, #8
   22fd8: ebffbdb3     	bl	0x126ac <_ZN7QStringaSERKS_@plt> @ imm = #-0x10934
   22fdc: e2890004     	add	r0, r9, #4
   22fe0: e286100c     	add	r1, r6, #12
   22fe4: ebffbdb0     	bl	0x126ac <_ZN7QStringaSERKS_@plt> @ imm = #-0x10940
   22fe8: e1a00008     	mov	r0, r8
   22fec: e28d10a0     	add	r1, sp, #160
   22ff0: e1a0200b     	mov	r2, r11
   22ff4: ebffbd76     	bl	0x125d4 <_ZN16CDatabaseHandler14getApplicationEN26NApplicationControlService20SApplicationMetadataER16SAppExtendedInfo@plt> @ imm = #-0x10a28
   22ff8: e58d0030     	str	r0, [sp, #0x30]
   22ffc: e59d00ac     	ldr	r0, [sp, #0xac]
   23000: e590e000     	ldr	lr, [r0] ; [r0+0x0] 0x4cebc SYM _ZN10QArrayData11shared_nullE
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
   23168: e599c000     	ldr	r12, [r9] ; [r9+0x0] 0x4cebc SYM _ZN10QArrayData11shared_nullE
   2316c: e59c2004     	ldr	r2, [r12, #0x4] ; [r12+0x4] 0x4cec0 SYM _ZN13PrivateLoggerD1Ev
   23170: e3520000     	cmp	r2, #0
   23174: 1a00022e     	bne	0x23a34 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xd30> @ imm = #0x8b8
   23178: e28d8078     	add	r8, sp, #120
   2317c: e59fca58     	ldr	r12, [pc, #0xa58]       @ 0x23bdc <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xed8> ; lit@0x23bdc =0x7f0
   23180: e794000c     	ldr	r0, [r4, r12] ; [r4+0x7f0] 0x4cee8 SYM APP_MGR_DLT_CONTEXT
   23184: e5901008     	ldr	r1, [r0, #0x8] ; [r0+0x8] 0x4cef0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvb15CallerReferenceENS_4ListIb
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
   231c8: e7940009     	ldr	r0, [r4, r9] ; [r4+0x940] 0x4d038 SYM _ZZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metat
   231cc: e58d0020     	str	r0, [sp, #0x20]
   231d0: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x4d038 SYM _ZZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metat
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
   23230: e590a000     	ldr	r10, [r0] ; [r0+0x0] 0x4cef0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvb15CallerReferenceENS_4ListIb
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
   23300: e3a01002     	mov	r1, #2
   23304: e3a02004     	mov	r2, #4
   23308: ebffbbc4     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x110f0
   2330c: e59d00e0     	ldr	r0, [sp, #0xe0]
   23310: e5903000     	ldr	r3, [r0]
   23314: e3530000     	cmp	r3, #0
   23318: 1a00011a     	bne	0x23788 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xa84> @ imm = #0x468
   2331c: e3a01002     	mov	r1, #2
   23320: e3a02004     	mov	r2, #4
   23324: ebffbbbd     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1110c
   23328: e59d00dc     	ldr	r0, [sp, #0xdc]
   2332c: e5902000     	ldr	r2, [r0]
   23330: e3520000     	cmp	r2, #0
   23334: 1a000108     	bne	0x2375c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xa58> @ imm = #0x420
   23338: e3a01002     	mov	r1, #2
   2333c: e3a02004     	mov	r2, #4
   23340: ebffbbb6     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x11128
   23344: e59d00d8     	ldr	r0, [sp, #0xd8]
   23348: e5909000     	ldr	r9, [r0]
   2334c: e3590000     	cmp	r9, #0
   23350: 1a0000f6     	bne	0x23730 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xa2c> @ imm = #0x3d8
   23354: e3a01002     	mov	r1, #2
   23358: e3a02004     	mov	r2, #4
   2335c: ebffbbaf     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x11144
   23360: e59d00d0     	ldr	r0, [sp, #0xd0]
   23364: e590b000     	ldr	r11, [r0]
   23368: e35b0000     	cmp	r11, #0
   2336c: 1a000126     	bne	0x2380c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xb08> @ imm = #0x498
   23370: e3a01002     	mov	r1, #2
   23374: e3a02004     	mov	r2, #4
   23378: ebffbba8     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x11160
   2337c: eafffeb2     	b	0x22e4c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x148> @ imm = #-0x538
   23380: e59d00ac     	ldr	r0, [sp, #0xac]
   23384: e3a01002     	mov	r1, #2
   23388: e3a02004     	mov	r2, #4
   2338c: ebffbba3     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x11174
   23390: e59d00a8     	ldr	r0, [sp, #0xa8]
   23394: e5902000     	ldr	r2, [r0]
   23398: e3520000     	cmp	r2, #0
   2339c: 0affff27     	beq	0x23040 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x33c> @ imm = #-0x364
   233a0: e3720001     	cmn	r2, #1
   233a4: 0affff28     	beq	0x2304c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x348> @ imm = #-0x360
   233a8: e1903f9f     	ldrex	r3, [r0]
   233ac: e2433001     	sub	r3, r3, #1
   233b0: e1802f93     	strex	r2, r3, [r0]
   233b4: e3320000     	teq	r2, #0
   233b8: 1afffffa     	bne	0x233a8 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x6a4> @ imm = #-0x18
   233bc: e3530000     	cmp	r3, #0
   233c0: 1affff21     	bne	0x2304c <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x348> @ imm = #-0x37c
   233c4: e59d00a8     	ldr	r0, [sp, #0xa8]
   233c8: eaffff1c     	b	0x23040 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x33c> @ imm = #-0x390
   233cc: e59d00c8     	ldr	r0, [sp, #0xc8]
   233d0: e3a01001     	mov	r1, #1
   233d4: e3a02004     	mov	r2, #4
   233d8: ebffbb90     	bl	0x12220 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x111c0
   233dc: eafffe91     	b	0x22e28 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x124> @ imm = #-0x5bc
   233e0: e59f17f4     	ldr	r1, [pc, #0x7f4]        @ 0x23bdc <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xed8> ; lit@0x23bdc =0x7f0
   233e4: e7940001     	ldr	r0, [r4, r1] ; [r4+0x7f0] 0x4cee8 SYM APP_MGR_DLT_CONTEXT
   233e8: e5902008     	ldr	r2, [r0, #0x8] ; [r0+0x8] 0x4cef0 SYM _ZN9QtPrivate11QSlotObjectIM19CApplicationManagerFvb15CallerReferenceENS_4ListIb
   233ec: e3520000     	cmp	r2, #0
   233f0: 0a000040     	beq	0x234f8 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x7f4> @ imm = #0x100
   233f4: e1d230d0     	ldrsb	r3, [r2]
   233f8: e3530001     	cmp	r3, #1
   233fc: da00003d     	ble	0x234f8 <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x7f4> @ imm = #0xf4
