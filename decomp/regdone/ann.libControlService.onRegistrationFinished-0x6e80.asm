
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/libControlService.so:	file format elf32-littlearm

Disassembly of section .text:

00006e80 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE>:
    6e80: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    6e84: e24dde86     	sub	sp, sp, #2144
    6e88: e59f53bc     	ldr	r5, [pc, #0x3bc]        @ 0x724c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x3cc> ; lit@0x724c =0xf458
    6e8c: e24dd004     	sub	sp, sp, #4
    6e90: e59fc3b8     	ldr	r12, [pc, #0x3b8]       @ 0x7250 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x3d0> ; lit@0x7250 =0x228
    6e94: e1a04000     	mov	r4, r0
    6e98: e08f5005     	add	r5, pc, r5
    6e9c: e1cd21f0     	strd	r2, r3, [sp, #16]
    6ea0: e59f03ac     	ldr	r0, [pc, #0x3ac]        @ 0x7254 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x3d4> ; lit@0x7254 =0x56c0
    6ea4: e3a01013     	mov	r1, #19
    6ea8: e795200c     	ldr	r2, [r5, r12] ; [r5+0x228] 0x16520 SYM __stack_chk_guard
    6eac: e28d9030     	add	r9, sp, #48
    6eb0: e08f0000     	add	r0, pc, r0
    6eb4: e59d6888     	ldr	r6, [sp, #0x888]
    6eb8: e28d7040     	add	r7, sp, #64
    6ebc: e249b004     	sub	r11, r9, #4
    6ec0: e5923000     	ldr	r3, [r2] ; [r2+0x0] 0x16520 SYM __stack_chk_guard
    6ec4: e2478008     	sub	r8, r7, #8
    6ec8: e58d2020     	str	r2, [sp, #0x20]
    6ecc: e3a0a020     	mov	r10, #32
    6ed0: e58d385c     	str	r3, [sp, #0x85c]
    6ed4: ebfffab7     	bl	0x59b8 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x1524
    6ed8: e3a0c000     	mov	r12, #0
    6edc: e3a0e00a     	mov	lr, #10
    6ee0: e1a01008     	mov	r1, r8
    6ee4: e1cd21d0     	ldrd	r2, r3, [sp, #16]
    6ee8: e1cda0b8     	strh	r10, [sp, #8]
    6eec: e88d5000     	stm	sp, {r12, lr}
    6ef0: e58d0038     	str	r0, [sp, #0x38]
    6ef4: e1a0000b     	mov	r0, r11
    6ef8: ebfffafc     	bl	0x5af0 <_ZNK7QString3argEyii5QChar@plt> @ imm = #-0x1410
    6efc: e59d0038     	ldr	r0, [sp, #0x38]
    6f00: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0xc578 " applicationID = %1"
    6f04: e3510000     	cmp	r1, #0
    6f08: 1a000064     	bne	0x70a0 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x220> @ imm = #0x190
    6f0c: e3a01002     	mov	r1, #2
    6f10: e3a02004     	mov	r2, #4
    6f14: ebfffac5     	bl	0x5a30 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x14ec
    6f18: e59fc338     	ldr	r12, [pc, #0x338]       @ 0x7258 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x3d8> ; lit@0x7258 =0x2c8
    6f1c: e795000c     	ldr	r0, [r5, r12] ; [r5+0x2c8] 0x165c0 SYM controlServiceContext
    6f20: e5902008     	ldr	r2, [r0, #0x8] ; [r0+0x8] 0x165c8 SYM _ITM_registerTMCloneTable
    6f24: e58d001c     	str	r0, [sp, #0x1c]
    6f28: e3520000     	cmp	r2, #0
    6f2c: 0a000002     	beq	0x6f3c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0xbc> @ imm = #0x8
    6f30: e1d230d0     	ldrsb	r3, [r2]
    6f34: e3530003     	cmp	r3, #3
    6f38: ca000066     	bgt	0x70d8 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x258> @ imm = #0x198
    6f3c: e1cd01d0     	ldrd	r0, r1, [sp, #16]
    6f40: e1903001     	orrs	r3, r0, r1
    6f44: e1cd21d0     	ldrd	r2, r3, [sp, #16]
    6f48: e1c420f8     	strd	r2, r3, [r4, #8]
    6f4c: 1a00005e     	bne	0x70cc <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x24c> @ imm = #0x178
    6f50: e59da01c     	ldr	r10, [sp, #0x1c]
    6f54: e59a1008     	ldr	r1, [r10, #0x8]
    6f58: e3510000     	cmp	r1, #0
    6f5c: 0a00000f     	beq	0x6fa0 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x120> @ imm = #0x3c
    6f60: e1d1e0d0     	ldrsb	lr, [r1]
    6f64: e35e0001     	cmp	lr, #1
    6f68: da00000c     	ble	0x6fa0 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x120> @ imm = #0x30
    6f6c: e28d9044     	add	r9, sp, #68
    6f70: e1a0000a     	mov	r0, r10
    6f74: e3a02002     	mov	r2, #2
    6f78: e1a01009     	mov	r1, r9
    6f7c: ebfffa27     	bl	0x5820 <dlt_user_log_write_start@plt> @ imm = #-0x1764
    6f80: e3500000     	cmp	r0, #0
    6f84: da000005     	ble	0x6fa0 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x120> @ imm = #0x14
    6f88: e59fc2cc     	ldr	r12, [pc, #0x2cc]       @ 0x725c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x3dc> ; lit@0x725c =0x5628
    6f8c: e1a00009     	mov	r0, r9
    6f90: e08f100c     	add	r1, pc, r12
    6f94: ebfffb3e     	bl	0x5c94 <dlt_user_log_write_string@plt> @ imm = #-0x1308
    6f98: e1a00009     	mov	r0, r9
    6f9c: ebfffab5     	bl	0x5a78 <dlt_user_log_write_finish@plt> @ imm = #-0x152c
    6fa0: e1a00004     	mov	r0, r4
    6fa4: e3a01003     	mov	r1, #3
    6fa8: ebfffa9d     	bl	0x5a24 <_ZN15IControlService13errorDetectedEN26NApplicationControlService32EApplicationControlServiceErrorsE@plt> @ imm = #-0x158c
    6fac: e5942008     	ldr	r2, [r4, #0x8]
    6fb0: e594300c     	ldr	r3, [r4, #0xc]
    6fb4: e1a00004     	mov	r0, r4
    6fb8: ebfffac3     	bl	0x5acc <_ZN15IControlService22applicationIdAvailableEy@plt> @ imm = #-0x14f4
    6fbc: e59f329c     	ldr	r3, [pc, #0x29c]        @ 0x7260 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x3e0> ; lit@0x7260 =0x25c
    6fc0: e2861008     	add	r1, r6, #8
    6fc4: e596a000     	ldr	r10, [r6]
    6fc8: e1a00007     	mov	r0, r7
    6fcc: e5966004     	ldr	r6, [r6, #0x4]
    6fd0: e7955003     	ldr	r5, [r5, r3] ; [r5+0x25c] 0x16554 SYM _ZN10QArrayData11shared_nullE
    6fd4: e58da038     	str	r10, [sp, #0x38]
    6fd8: e58d603c     	str	r6, [sp, #0x3c]
    6fdc: e58d5040     	str	r5, [sp, #0x40]
    6fe0: ebfffb13     	bl	0x5c34 <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0x13b4
    6fe4: e1a00004     	mov	r0, r4
    6fe8: e1a01008     	mov	r1, r8
    6fec: ebfffb64     	bl	0x5d84 <_ZN15CControlService16onUpdateReceivedEN26NApplicationControlService19SApplicationContextE@plt> @ imm = #-0x1270
    6ff0: e59d0040     	ldr	r0, [sp, #0x40]
    6ff4: e5907000     	ldr	r7, [r0]
    6ff8: e3570000     	cmp	r7, #0
    6ffc: 1a00001c     	bne	0x7074 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x1f4> @ imm = #0x70
    7000: e3a01001     	mov	r1, #1
    7004: e3a02004     	mov	r2, #4
    7008: ebfffa88     	bl	0x5a30 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x15e0
    700c: e59d002c     	ldr	r0, [sp, #0x2c]
    7010: e590b000     	ldr	r11, [r0]
    7014: e35b0000     	cmp	r11, #0
    7018: 1a00000a     	bne	0x7048 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x1c8> @ imm = #0x28
    701c: e3a01002     	mov	r1, #2
    7020: e3a02004     	mov	r2, #4
    7024: ebfffa81     	bl	0x5a30 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x15fc
    7028: e59d2020     	ldr	r2, [sp, #0x20]
    702c: e59d085c     	ldr	r0, [sp, #0x85c]
    7030: e5921000     	ldr	r1, [r2]
    7034: e1500001     	cmp	r0, r1
    7038: 1a00006d     	bne	0x71f4 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x374> @ imm = #0x1b4
    703c: e28dde86     	add	sp, sp, #2144
    7040: e28dd004     	add	sp, sp, #4
    7044: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
    7048: e37b0001     	cmn	r11, #1
    704c: 0afffff5     	beq	0x7028 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x1a8> @ imm = #-0x2c
    7050: e1904f9f     	ldrex	r4, [r0]
    7054: e2444001     	sub	r4, r4, #1
    7058: e1802f94     	strex	r2, r4, [r0]
    705c: e3320000     	teq	r2, #0
    7060: 1afffffa     	bne	0x7050 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x1d0> @ imm = #-0x18
    7064: e3540000     	cmp	r4, #0
    7068: 1affffee     	bne	0x7028 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x1a8> @ imm = #-0x48
    706c: e59d002c     	ldr	r0, [sp, #0x2c]
    7070: eaffffe9     	b	0x701c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x19c> @ imm = #-0x5c
    7074: e3770001     	cmn	r7, #1
    7078: 0affffe3     	beq	0x700c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x18c> @ imm = #-0x74
    707c: e1908f9f     	ldrex	r8, [r0]
    7080: e2488001     	sub	r8, r8, #1
    7084: e1802f98     	strex	r2, r8, [r0]
    7088: e3320000     	teq	r2, #0
    708c: 1afffffa     	bne	0x707c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x1fc> @ imm = #-0x18
    7090: e3580000     	cmp	r8, #0
    7094: 1affffdc     	bne	0x700c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x18c> @ imm = #-0x90
    7098: e59d0040     	ldr	r0, [sp, #0x40]
    709c: eaffffd7     	b	0x7000 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x180> @ imm = #-0xa4
    70a0: e3710001     	cmn	r1, #1
    70a4: 0affff9b     	beq	0x6f18 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x98> @ imm = #-0x194
    70a8: e190ef9f     	ldrex	lr, [r0]
    70ac: e24ee001     	sub	lr, lr, #1
    70b0: e1802f9e     	strex	r2, lr, [r0]
    70b4: e3320000     	teq	r2, #0
    70b8: 1afffffa     	bne	0x70a8 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x228> @ imm = #-0x18
    70bc: e35e0000     	cmp	lr, #0
    70c0: 1affff94     	bne	0x6f18 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x98> @ imm = #-0x1b0
    70c4: e59d0038     	ldr	r0, [sp, #0x38]
    70c8: eaffff8f     	b	0x6f0c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x8c> @ imm = #-0x1c4
    70cc: e59d2010     	ldr	r2, [sp, #0x10]
    70d0: e59d3014     	ldr	r3, [sp, #0x14]
    70d4: eaffffb6     	b	0x6fb4 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x134> @ imm = #-0x128
    70d8: e28da044     	add	r10, sp, #68
    70dc: e59d001c     	ldr	r0, [sp, #0x1c]
    70e0: e3a02004     	mov	r2, #4
    70e4: e1a0100a     	mov	r1, r10
    70e8: ebfff9cc     	bl	0x5820 <dlt_user_log_write_start@plt> @ imm = #-0x18d0
    70ec: e3500000     	cmp	r0, #0
    70f0: daffff91     	ble	0x6f3c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0xbc> @ imm = #-0x1bc
    70f4: e59f1168     	ldr	r1, [pc, #0x168]        @ 0x7264 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x3e4> ; lit@0x7264 =0x5488
    70f8: e1a0000a     	mov	r0, r10
    70fc: e08f1001     	add	r1, pc, r1
    7100: ebfffae3     	bl	0x5c94 <dlt_user_log_write_string@plt> @ imm = #-0x1474
    7104: e59de02c     	ldr	lr, [sp, #0x2c]
    7108: e59ec000     	ldr	r12, [lr]
    710c: e58de030     	str	lr, [sp, #0x30]
    7110: e28c0001     	add	r0, r12, #1
    7114: e3500001     	cmp	r0, #1
    7118: 9a000004     	bls	0x7130 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x2b0> @ imm = #0x10
    711c: e19e2f9f     	ldrex	r2, [lr]
    7120: e2822001     	add	r2, r2, #1
    7124: e18e1f92     	strex	r1, r2, [lr]
    7128: e3310000     	teq	r1, #0
    712c: 1afffffa     	bne	0x711c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x29c> @ imm = #-0x18
    7130: e1a01009     	mov	r1, r9
    7134: e28d0034     	add	r0, sp, #52
    7138: e247200c     	sub	r2, r7, #12
    713c: e58d2024     	str	r2, [sp, #0x24]
    7140: ebfffa19     	bl	0x59ac <_ZNK7QString11toLocal8BitEv@plt> @ imm = #-0x179c
    7144: e59d3034     	ldr	r3, [sp, #0x34]
    7148: e1a0000a     	mov	r0, r10
    714c: e593100c     	ldr	r1, [r3, #0xc] ; [r3+0xc] 0x726c =0xe59f2274
    7150: e0831001     	add	r1, r3, r1
    7154: ebffface     	bl	0x5c94 <dlt_user_log_write_string@plt> @ imm = #-0x14c8
    7158: e59d0034     	ldr	r0, [sp, #0x34]
    715c: e590e000     	ldr	lr, [r0]
    7160: e35e0000     	cmp	lr, #0
    7164: 1a00000c     	bne	0x719c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x31c> @ imm = #0x30
    7168: e3a01001     	mov	r1, #1
    716c: e3a02004     	mov	r2, #4
    7170: ebfffa2e     	bl	0x5a30 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1748
    7174: e59d0030     	ldr	r0, [sp, #0x30]
    7178: e5909000     	ldr	r9, [r0]
    717c: e3590000     	cmp	r9, #0
    7180: 1a000010     	bne	0x71c8 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x348> @ imm = #0x40
    7184: e3a01002     	mov	r1, #2
    7188: e3a02004     	mov	r2, #4
    718c: ebfffa27     	bl	0x5a30 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1764
    7190: e1a0000a     	mov	r0, r10
    7194: ebfffa37     	bl	0x5a78 <dlt_user_log_write_finish@plt> @ imm = #-0x1724
    7198: eaffff67     	b	0x6f3c <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0xbc> @ imm = #-0x264
    719c: e37e0001     	cmn	lr, #1
    71a0: 0afffff3     	beq	0x7174 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x2f4> @ imm = #-0x34
    71a4: e190cf9f     	ldrex	r12, [r0]
    71a8: e24cc001     	sub	r12, r12, #1
    71ac: e1802f9c     	strex	r2, r12, [r0]
    71b0: e3320000     	teq	r2, #0
    71b4: 1afffffa     	bne	0x71a4 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x324> @ imm = #-0x18
    71b8: e35c0000     	cmp	r12, #0
    71bc: 1affffec     	bne	0x7174 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x2f4> @ imm = #-0x50
    71c0: e59d0034     	ldr	r0, [sp, #0x34]
    71c4: eaffffe7     	b	0x7168 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x2e8> @ imm = #-0x64
    71c8: e3790001     	cmn	r9, #1
    71cc: 0affffef     	beq	0x7190 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x310> @ imm = #-0x44
    71d0: e1903f9f     	ldrex	r3, [r0]
    71d4: e2433001     	sub	r3, r3, #1
    71d8: e1802f93     	strex	r2, r3, [r0]
    71dc: e3320000     	teq	r2, #0
    71e0: 1afffffa     	bne	0x71d0 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x350> @ imm = #-0x18
    71e4: e3530000     	cmp	r3, #0
    71e8: 1affffe8     	bne	0x7190 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x310> @ imm = #-0x60
    71ec: e59d0030     	ldr	r0, [sp, #0x30]
    71f0: eaffffe3     	b	0x7184 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x304> @ imm = #-0x74
    71f4: ebfffa46     	bl	0x5b14 <__stack_chk_fail@plt> @ imm = #-0x16e8
    71f8: e1a00009     	mov	r0, r9
    71fc: ebfffad1     	bl	0x5d48 <_ZN7QStringD1Ev@plt> @ imm = #-0x14bc
    7200: e1a0000b     	mov	r0, r11
    7204: ebfffacf     	bl	0x5d48 <_ZN7QStringD1Ev@plt> @ imm = #-0x14c4
    7208: ebfffa44     	bl	0x5b20 <__cxa_end_cleanup@plt> @ imm = #-0x16f0
    720c: e28d0034     	add	r0, sp, #52
    7210: ebfffa72     	bl	0x5be0 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x1638
    7214: eafffff7     	b	0x71f8 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x378> @ imm = #-0x24
    7218: e1a00008     	mov	r0, r8
    721c: ebfffac9     	bl	0x5d48 <_ZN7QStringD1Ev@plt> @ imm = #-0x14dc
    7220: ebfffa3e     	bl	0x5b20 <__cxa_end_cleanup@plt> @ imm = #-0x1708
    7224: eafffff5     	b	0x7200 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x380> @ imm = #-0x2c
    7228: e1a00007     	mov	r0, r7
    722c: ebfffa6b     	bl	0x5be0 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x1654
    7230: eafffff2     	b	0x7200 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x380> @ imm = #-0x38
    7234: e1a00007     	mov	r0, r7
    7238: ebfffa68     	bl	0x5be0 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x1660
    723c: eaffffef     	b	0x7200 <_ZN15CControlService22onRegistrationFinishedEyN26NApplicationControlService19SApplicationContextE+0x380> @ imm = #-0x44
    7240: e1a0000b     	mov	r0, r11
    7244: ebfffabf     	bl	0x5d48 <_ZN7QStringD1Ev@plt> @ imm = #-0x1504
    7248: ebfffa34     	bl	0x5b20 <__cxa_end_cleanup@plt> @ imm = #-0x1730
    724c: 0000f458     	andeq	pc, r0, r8, asr r4
    7250: 00000228     	andeq	r0, r0, r8, lsr #4
    7254: 000056c0     	andeq	r5, r0, r0, asr #13
    7258: 000002c8     	andeq	r0, r0, r8, asr #5
    725c: 00005628     	andeq	r5, r0, r8, lsr #12
    7260: 0000025c     	andeq	r0, r0, r12, asr r2
    7264: 00005488     	andeq	r5, r0, r8, lsl #9
