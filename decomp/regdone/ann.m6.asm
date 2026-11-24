   22d44: e59f5e90     	ldr	r5, [pc, #0xe90]        @ 0x23bdc <_ZN19CApplicationManager23onRegisteredApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0xed8> ; lit@0x23bdc =0x7f0
   22d48: e7940005     	ldr	r0, [r4, r5]
   22d4c: e5907008     	ldr	r7, [r0, #0x8]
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
   22dd8: e594300c     	ldr	r3, [r4, #0xc]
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
   22e54: e597a000     	ldr	r10, [r7]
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
   22f78: e7949002     	ldr	r9, [r4, r2]
   22f7c: e595000c     	ldr	r0, [r5, #0xc]
   22f80: e58d9020     	str	r9, [sp, #0x20]
   22f84: e58d907c     	str	r9, [sp, #0x7c]
   22f88: ebffbf11     	bl	0x12bd4 <_ZN14CPolicyManager19getApplicationStateEv@plt> @ imm = #-0x103bc
   22f8c: e58d0074     	str	r0, [sp, #0x74]
