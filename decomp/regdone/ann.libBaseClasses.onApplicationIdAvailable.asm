
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/libBaseClasses.so:	file format elf32-littlearm

Disassembly of section .text:

36c28880 <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy>:
36c28880: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
36c28884: e24dde85     	sub	sp, sp, #2128
36c28888: e59f4174     	ldr	r4, [pc, #0x174]        @ 0x36c28a04 <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x184> ; lit@0x36c28a04 =0x80c8
36c2888c: e24dd00c     	sub	sp, sp, #12
36c28890: e59fc170     	ldr	r12, [pc, #0x170]       @ 0x36c28a08 <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x188> ; lit@0x36c28a08 =0x1e0
36c28894: e28d5028     	add	r5, sp, #40
36c28898: e08f4004     	add	r4, pc, r4
36c2889c: e14520f8     	strd	r2, r3, [r5, #-8]
36c288a0: e5901014     	ldr	r1, [r0, #0x14]
36c288a4: e1a06000     	mov	r6, r0
36c288a8: e794000c     	ldr	r0, [r4, r12] ; [r4+0x1e0] 0x36c30b48 SYM __stack_chk_guard
36c288ac: e3510000     	cmp	r1, #0
36c288b0: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x36c30b48 SYM __stack_chk_guard
36c288b4: e58d001c     	str	r0, [sp, #0x1c]
36c288b8: e58d3854     	str	r3, [sp, #0x854]
36c288bc: 0a000042     	beq	0x36c289cc <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x14c> @ imm = #0x108
36c288c0: e59fa144     	ldr	r10, [pc, #0x144]       @ 0x36c28a0c <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x18c> ; lit@0x36c28a0c =0x1dc
36c288c4: e3a00010     	mov	r0, #16
36c288c8: e3a07000     	mov	r7, #0
36c288cc: e596900c     	ldr	r9, [r6, #0xc]
36c288d0: e3a02050     	mov	r2, #80
36c288d4: e3a08001     	mov	r8, #1
36c288d8: e794b00a     	ldr	r11, [r4, r10] ; [r4+0x1dc] 0x36c30b44 SYM _ZN20IUSerSwitchDetection13errorDetectedEN20NUserSwitchDetection26EUserSwitchDet
36c288dc: e58d2034     	str	r2, [sp, #0x34]
36c288e0: e58d8038     	str	r8, [sp, #0x38]
36c288e4: e58db02c     	str	r11, [sp, #0x2c]
36c288e8: e58d1018     	str	r1, [sp, #0x18]
36c288ec: e58d7030     	str	r7, [sp, #0x30]
36c288f0: ebfff7f4     	bl	0x36c268c8 <_Znwj@plt>  @ imm = #-0x2030
36c288f4: e28d1e85     	add	r1, sp, #2128
36c288f8: e59fb110     	ldr	r11, [pc, #0x110]       @ 0x36c28a10 <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x190> ; lit@0x36c28a10 =0x25c
36c288fc: e2812008     	add	r2, r1, #8
36c28900: e1a03009     	mov	r3, r9
36c28904: e59d1018     	ldr	r1, [sp, #0x18]
36c28908: e532a820     	ldr	r10, [r2, #-0x820]!
36c2890c: e59d9034     	ldr	r9, [sp, #0x34]
36c28910: e242e004     	sub	lr, r2, #4
36c28914: e242200c     	sub	r2, r2, #12
36c28918: e1a0c000     	mov	r12, r0
36c2891c: e1a00005     	mov	r0, r5
36c28920: e58c8000     	str	r8, [r12]
36c28924: e794b00b     	ldr	r11, [r4, r11] ; [r4+0x25c] 0x36c30bc4 SYM _ZN9QtPrivate11QSlotObjectIM20ApplicationLifecycleFvN20NUserSwitchDetection26EUs
36c28928: e59f80e4     	ldr	r8, [pc, #0xe4]         @ 0x36c28a14 <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x194> ; lit@0x36c28a14 =0x1c0
36c2892c: e58ca00c     	str	r10, [r12, #0xc]
36c28930: e58cb004     	str	r11, [r12, #0x4]
36c28934: e58c9008     	str	r9, [r12, #0x8]
36c28938: e58de000     	str	lr, [sp]
36c2893c: e58dc004     	str	r12, [sp, #0x4]
36c28940: e58d7008     	str	r7, [sp, #0x8]
36c28944: e58d700c     	str	r7, [sp, #0xc]
36c28948: e794c008     	ldr	r12, [r4, r8] ; [r4+0x1c0] 0x36c30b28 SYM _ZN20IUSerSwitchDetection16staticMetaObjectE
36c2894c: e58dc010     	str	r12, [sp, #0x10]
36c28950: ebfff881     	bl	0x36c26b5c <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x1dfc
36c28954: e1a00005     	mov	r0, r5
36c28958: ebfff8fd     	bl	0x36c26d54 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1c0c
36c2895c: e5960014     	ldr	r0, [r6, #0x14]
36c28960: e2451008     	sub	r1, r5, #8
36c28964: e1a02006     	mov	r2, r6
36c28968: e5903000     	ldr	r3, [r0]
36c2896c: e593a030     	ldr	r10, [r3, #0x30] ; [r3+0x30] 0x36c30b78 SYM _ZN15IControlService13errorDetectedEN26NApplicationControlService32EApplicationC
36c28970: e12fff3a     	blx	r10
36c28974: e1500007     	cmp	r0, r7
36c28978: 0a000013     	beq	0x36c289cc <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x14c> @ imm = #0x4c
36c2897c: e59f0094     	ldr	r0, [pc, #0x94]         @ 0x36c28a18 <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x198> ; lit@0x36c28a18 =0x1fc
36c28980: e7940000     	ldr	r0, [r4, r0] ; [r4+0x1fc] 0x36c30b64 SYM APP_LCY_DLT_CONTEXT
36c28984: e5904008     	ldr	r4, [r0, #0x8] ; [r0+0x8] 0x36c30b6c SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19S
36c28988: e1540007     	cmp	r4, r7
36c2898c: 0a00000e     	beq	0x36c289cc <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x14c> @ imm = #0x38
36c28990: e1d410d0     	ldrsb	r1, [r4]
36c28994: e3510001     	cmp	r1, #1
36c28998: da00000b     	ble	0x36c289cc <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x14c> @ imm = #0x2c
36c2899c: e28d903c     	add	r9, sp, #60
36c289a0: e3a02002     	mov	r2, #2
36c289a4: e1a01009     	mov	r1, r9
36c289a8: ebfff7c3     	bl	0x36c268bc <dlt_user_log_write_start@plt> @ imm = #-0x20f4
36c289ac: e1500007     	cmp	r0, r7
36c289b0: da000005     	ble	0x36c289cc <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x14c> @ imm = #0x14
36c289b4: e59f7060     	ldr	r7, [pc, #0x60]         @ 0x36c28a1c <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x19c> ; lit@0x36c28a1c =0x5448
36c289b8: e1a00009     	mov	r0, r9
36c289bc: e08f1007     	add	r1, pc, r7
36c289c0: ebfff8c5     	bl	0x36c26cdc <dlt_user_log_write_string@plt> @ imm = #-0x1cec
36c289c4: e1a00009     	mov	r0, r9
36c289c8: ebfff848     	bl	0x36c26af0 <dlt_user_log_write_finish@plt> @ imm = #-0x1ee0
36c289cc: e596000c     	ldr	r0, [r6, #0xc]
36c289d0: e14520d8     	ldrd	r2, r3, [r5, #-8]
36c289d4: e5905000     	ldr	r5, [r0]
36c289d8: e595603c     	ldr	r6, [r5, #0x3c]
36c289dc: e12fff36     	blx	r6
36c289e0: e59db01c     	ldr	r11, [sp, #0x1c]
36c289e4: e59d2854     	ldr	r2, [sp, #0x854]
36c289e8: e59b8000     	ldr	r8, [r11] ; [r11+0x0] 0x36c30bc4 SYM _ZN9QtPrivate11QSlotObjectIM20ApplicationLifecycleFvN20NUserSwitchDetection26EUs
36c289ec: e1520008     	cmp	r2, r8
36c289f0: 1a000002     	bne	0x36c28a00 <_ZN27ApplicationLifecyclePrivate24onApplicationIdAvailableEy+0x180> @ imm = #0x8
36c289f4: e28dde85     	add	sp, sp, #2128
36c289f8: e28dd00c     	add	sp, sp, #12
36c289fc: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
36c28a00: ebfff85e     	bl	0x36c26b80 <__stack_chk_fail@plt> @ imm = #-0x1e88
36c28a04: 000080c8     	andeq	r8, r0, r8, asr #1
36c28a08: 000001e0     	andeq	r0, r0, r0, ror #3
36c28a0c: 000001dc     	ldrdeq	r0, r1, [r0], -r12
36c28a10: 0000025c     	andeq	r0, r0, r12, asr r2
36c28a14: 000001c0     	andeq	r0, r0, r0, asr #3
36c28a18: 000001fc     	strdeq	r0, r1, [r0], -r12
36c28a1c: 00005448     	andeq	r5, r0, r8, asr #8

36c28a20 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle>:
36c28a20: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
36c28a24: e24dde85     	sub	sp, sp, #2128
36c28a28: e59f51a0     	ldr	r5, [pc, #0x1a0]        @ 0x36c28bd0 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1b0> ; lit@0x36c28bd0 =0x7f28
36c28a2c: e24dd004     	sub	sp, sp, #4
36c28a30: e59f319c     	ldr	r3, [pc, #0x19c]        @ 0x36c28bd4 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1b4> ; lit@0x36c28bd4 =0x1e0
36c28a34: e1a04000     	mov	r4, r0
36c28a38: e08f5005     	add	r5, pc, r5
36c28a3c: e1a06001     	mov	r6, r1
36c28a40: e3a08000     	mov	r8, #0
36c28a44: e3a09001     	mov	r9, #1
36c28a48: e7957003     	ldr	r7, [r5, r3] ; [r5+0x1e0] 0x36c30b48 SYM __stack_chk_guard
36c28a4c: e5972000     	ldr	r2, [r7] ; [r7+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28a50: e58d284c     	str	r2, [sp, #0x84c]
36c28a54: ebfff876     	bl	0x36c26c34 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x1e28
36c28a58: e59fc178     	ldr	r12, [pc, #0x178]       @ 0x36c28bd8 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1b8> ; lit@0x36c28bd8 =0x274
36c28a5c: e59f0178     	ldr	r0, [pc, #0x178]        @ 0x36c28bdc <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1bc> ; lit@0x36c28bdc =0x254
36c28a60: e59f1178     	ldr	r1, [pc, #0x178]        @ 0x36c28be0 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1c0> ; lit@0x36c28be0 =0x1fc
36c28a64: e795200c     	ldr	r2, [r5, r12] ; [r5+0x274] 0x36c30bdc SYM _ZTV27IUserSwitchDetectionHandler
36c28a68: e7953000     	ldr	r3, [r5, r0] ; [r5+0x254] 0x36c30bbc SYM _ZTV27ApplicationLifecyclePrivate
36c28a6c: e5c48018     	strb	r8, [r4, #0x18]
36c28a70: e2830008     	add	r0, r3, #8
36c28a74: e58d201c     	str	r2, [sp, #0x1c]
36c28a78: e584600c     	str	r6, [r4, #0xc]
36c28a7c: e283604c     	add	r6, r3, #76
36c28a80: e5840000     	str	r0, [r4]
36c28a84: e5c49019     	strb	r9, [r4, #0x19]
36c28a88: e5846008     	str	r6, [r4, #0x8]
36c28a8c: e5848010     	str	r8, [r4, #0x10]
36c28a90: e5848014     	str	r8, [r4, #0x14]
36c28a94: e5c4901a     	strb	r9, [r4, #0x1a]
36c28a98: e7959001     	ldr	r9, [r5, r1] ; [r5+0x1fc] 0x36c30b64 SYM APP_LCY_DLT_CONTEXT
36c28a9c: e59fc140     	ldr	r12, [pc, #0x140]       @ 0x36c28be4 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1c4> ; lit@0x36c28be4 =0x53b0
36c28aa0: e59f3140     	ldr	r3, [pc, #0x140]        @ 0x36c28be8 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1c8> ; lit@0x36c28be8 =0x53ac
36c28aa4: e08f100c     	add	r1, pc, r12
36c28aa8: e1a00009     	mov	r0, r9
36c28aac: e08f2003     	add	r2, pc, r3
36c28ab0: ebfff83e     	bl	0x36c26bb0 <dlt_register_context@plt> @ imm = #-0x1f08
36c28ab4: e599e008     	ldr	lr, [r9, #0x8] ; [r9+0x8] 0x36c30b6c SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19S
36c28ab8: e35e0000     	cmp	lr, #0
36c28abc: 0a000002     	beq	0x36c28acc <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0xac> @ imm = #0x8
36c28ac0: e1de10d0     	ldrsb	r1, [lr]
36c28ac4: e3510003     	cmp	r1, #3
36c28ac8: ca00002b     	bgt	0x36c28b7c <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x15c> @ imm = #0xac
36c28acc: e59f8118     	ldr	r8, [pc, #0x118]        @ 0x36c28bec <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1cc> ; lit@0x36c28bec =0x1f0
36c28ad0: e3a09000     	mov	r9, #0
36c28ad4: e59fc114     	ldr	r12, [pc, #0x114]       @ 0x36c28bf0 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1d0> ; lit@0x36c28bf0 =0x26c
36c28ad8: e3a00010     	mov	r0, #16
36c28adc: e7953008     	ldr	r3, [r5, r8] ; [r5+0x1f0] 0x36c30b58 SYM _ZN27ApplicationLifecyclePrivate15startProcessingEv
36c28ae0: e58d9028     	str	r9, [sp, #0x28]
36c28ae4: e58d3024     	str	r3, [sp, #0x24]
36c28ae8: e795e00c     	ldr	lr, [r5, r12] ; [r5+0x26c] 0x36c30bd4 SYM _ZN27ApplicationLifecyclePrivate17onStartProcessingEv
36c28aec: e58d9030     	str	r9, [sp, #0x30]
36c28af0: e58de02c     	str	lr, [sp, #0x2c]
36c28af4: ebfff773     	bl	0x36c268c8 <_Znwj@plt>  @ imm = #-0x2234
36c28af8: e59f10f4     	ldr	r1, [pc, #0xf4]         @ 0x36c28bf4 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1d4> ; lit@0x36c28bf4 =0x1d8
36c28afc: e1a0c000     	mov	r12, r0
36c28b00: e59d3030     	ldr	r3, [sp, #0x30]
36c28b04: e3a06001     	mov	r6, #1
36c28b08: e59d002c     	ldr	r0, [sp, #0x2c]
36c28b0c: e3a0e000     	mov	lr, #0
36c28b10: e58c6000     	str	r6, [r12]
36c28b14: e28d902c     	add	r9, sp, #44
36c28b18: e7951001     	ldr	r1, [r5, r1] ; [r5+0x1d8] 0x36c30b40 SYM _ZN9QtPrivate11QSlotObjectIM27ApplicationLifecyclePrivateFvvEvvE4implEiPNS_15QSl
36c28b1c: e28d6020     	add	r6, sp, #32
36c28b20: e59f80d0     	ldr	r8, [pc, #0xd0]         @ 0x36c28bf8 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1d8> ; lit@0x36c28bf8 =0x240
36c28b24: e28d2024     	add	r2, sp, #36
36c28b28: e58c0008     	str	r0, [r12, #0x8]
36c28b2c: e1a00006     	mov	r0, r6
36c28b30: e58c1004     	str	r1, [r12, #0x4]
36c28b34: e1a01004     	mov	r1, r4
36c28b38: e58c300c     	str	r3, [r12, #0xc]
36c28b3c: e1a03004     	mov	r3, r4
36c28b40: e88d5200     	stm	sp, {r9, r12, lr}
36c28b44: e58de00c     	str	lr, [sp, #0xc]
36c28b48: e7955008     	ldr	r5, [r5, r8] ; [r5+0x240] 0x36c30ba8 SYM _ZN27ApplicationLifecyclePrivate16staticMetaObjectE
36c28b4c: e58d5010     	str	r5, [sp, #0x10]
36c28b50: ebfff801     	bl	0x36c26b5c <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x1ffc
36c28b54: e1a00006     	mov	r0, r6
36c28b58: ebfff87d     	bl	0x36c26d54 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1e0c
36c28b5c: e1a00004     	mov	r0, r4
36c28b60: e59d484c     	ldr	r4, [sp, #0x84c]
36c28b64: e5977000     	ldr	r7, [r7] ; [r7+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28b68: e1540007     	cmp	r4, r7
36c28b6c: 1a000010     	bne	0x36c28bb4 <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x194> @ imm = #0x40
36c28b70: e28dde85     	add	sp, sp, #2128
36c28b74: e28dd004     	add	sp, sp, #4
36c28b78: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
36c28b7c: e28d6034     	add	r6, sp, #52
36c28b80: e1a00009     	mov	r0, r9
36c28b84: e3a02004     	mov	r2, #4
36c28b88: e1a01006     	mov	r1, r6
36c28b8c: ebfff74a     	bl	0x36c268bc <dlt_user_log_write_start@plt> @ imm = #-0x22d8
36c28b90: e3500000     	cmp	r0, #0
36c28b94: daffffcc     	ble	0x36c28acc <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0xac> @ imm = #-0xd0
36c28b98: e59f205c     	ldr	r2, [pc, #0x5c]         @ 0x36c28bfc <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0x1dc> ; lit@0x36c28bfc =0x52d0
36c28b9c: e1a00006     	mov	r0, r6
36c28ba0: e08f1002     	add	r1, pc, r2
36c28ba4: ebfff84c     	bl	0x36c26cdc <dlt_user_log_write_string@plt> @ imm = #-0x1ed0
36c28ba8: e1a00006     	mov	r0, r6
36c28bac: ebfff7cf     	bl	0x36c26af0 <dlt_user_log_write_finish@plt> @ imm = #-0x20c4
36c28bb0: eaffffc5     	b	0x36c28acc <_ZN27ApplicationLifecyclePrivateC2ER20ApplicationLifecycle+0xac> @ imm = #-0xec
36c28bb4: ebfff7f1     	bl	0x36c26b80 <__stack_chk_fail@plt> @ imm = #-0x203c
36c28bb8: e59d201c     	ldr	r2, [sp, #0x1c]
36c28bbc: e1a00004     	mov	r0, r4
36c28bc0: e282c008     	add	r12, r2, #8
36c28bc4: e584c008     	str	r12, [r4, #0x8]
36c28bc8: ebfff852     	bl	0x36c26d18 <_ZN7QObjectD2Ev@plt> @ imm = #-0x1eb8
36c28bcc: ebfff7ee     	bl	0x36c26b8c <__cxa_end_cleanup@plt> @ imm = #-0x2048
36c28bd0: 00007f28     	andeq	r7, r0, r8, lsr #30
36c28bd4: 000001e0     	andeq	r0, r0, r0, ror #3
36c28bd8: 00000274     	andeq	r0, r0, r4, ror r2
36c28bdc: 00000254     	andeq	r0, r0, r4, asr r2
36c28be0: 000001fc     	strdeq	r0, r1, [r0], -r12
36c28be4: 000053b0     	strheq	r5, [r0], -r0
36c28be8: 000053ac     	andeq	r5, r0, r12, lsr #7
36c28bec: 000001f0     	strdeq	r0, r1, [r0], -r0
36c28bf0: 0000026c     	andeq	r0, r0, r12, ror #4
36c28bf4: 000001d8     	ldrdeq	r0, r1, [r0], -r8
36c28bf8: 00000240     	andeq	r0, r0, r0, asr #4
36c28bfc: 000052d0     	ldrdeq	r5, r6, [r0], -r0

36c28c00 <_ZN27ApplicationLifecyclePrivate5startEv>:
36c28c00: e92d40f0     	push	{r4, r5, r6, r7, lr}
36c28c04: e24dde82     	sub	sp, sp, #2080
36c28c08: e59f4130     	ldr	r4, [pc, #0x130]        @ 0x36c28d40 <_ZN27ApplicationLifecyclePrivate5startEv+0x140> ; lit@0x36c28d40 =0x7d48
36c28c0c: e24dd004     	sub	sp, sp, #4
36c28c10: e59f312c     	ldr	r3, [pc, #0x12c]        @ 0x36c28d44 <_ZN27ApplicationLifecyclePrivate5startEv+0x144> ; lit@0x36c28d44 =0x1e0
36c28c14: e1a06000     	mov	r6, r0
36c28c18: e08f4004     	add	r4, pc, r4
36c28c1c: e7945003     	ldr	r5, [r4, r3] ; [r4+0x1e0] 0x36c30b48 SYM __stack_chk_guard
36c28c20: e5951000     	ldr	r1, [r5] ; [r5+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28c24: e58d181c     	str	r1, [sp, #0x81c]
36c28c28: e5d02018     	ldrb	r2, [r0, #0x18]
36c28c2c: e21270ff     	ands	r7, r2, #255
36c28c30: 13a00002     	movne	r0, #2
36c28c34: 0a000006     	beq	0x36c28c54 <_ZN27ApplicationLifecyclePrivate5startEv+0x54> @ imm = #0x18
36c28c38: e59d681c     	ldr	r6, [sp, #0x81c]
36c28c3c: e5955000     	ldr	r5, [r5] ; [r5+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28c40: e1560005     	cmp	r6, r5
36c28c44: 1a00003c     	bne	0x36c28d3c <_ZN27ApplicationLifecyclePrivate5startEv+0x13c> @ imm = #0xf0
36c28c48: e28dde82     	add	sp, sp, #2080
36c28c4c: e28dd004     	add	sp, sp, #4
36c28c50: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
36c28c54: e59f00ec     	ldr	r0, [pc, #0xec]         @ 0x36c28d48 <_ZN27ApplicationLifecyclePrivate5startEv+0x148> ; lit@0x36c28d48 =0x1f8
36c28c58: e794c000     	ldr	r12, [r4, r0] ; [r4+0x1f8] 0x36c30b60 SYM _ZN16QCoreApplication4selfE
36c28c5c: e59c0000     	ldr	r0, [r12] ; [r12+0x0] 0x36c30b60 SYM _ZN16QCoreApplication4selfE
36c28c60: ebfff739     	bl	0x36c2694c <_ZNK7QObject6threadEv@plt> @ imm = #-0x231c
36c28c64: e1a01007     	mov	r1, r7
36c28c68: ebfff79a     	bl	0x36c26ad8 <_ZN13ThreadMonitor16addThreadMonitorEP7QThreadi@plt> @ imm = #-0x2198
36c28c6c: e3500000     	cmp	r0, #0
36c28c70: 0a000013     	beq	0x36c28cc4 <_ZN27ApplicationLifecyclePrivate5startEv+0xc4> @ imm = #0x4c
36c28c74: e59fe0d0     	ldr	lr, [pc, #0xd0]         @ 0x36c28d4c <_ZN27ApplicationLifecyclePrivate5startEv+0x14c> ; lit@0x36c28d4c =0x1fc
36c28c78: e794000e     	ldr	r0, [r4, lr] ; [r4+0x1fc] 0x36c30b64 SYM APP_LCY_DLT_CONTEXT
36c28c7c: e5903008     	ldr	r3, [r0, #0x8] ; [r0+0x8] 0x36c30b6c SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19S
36c28c80: e3530000     	cmp	r3, #0
36c28c84: 0a00000e     	beq	0x36c28cc4 <_ZN27ApplicationLifecyclePrivate5startEv+0xc4> @ imm = #0x38
36c28c88: e1d310d0     	ldrsb	r1, [r3]
36c28c8c: e3510001     	cmp	r1, #1
36c28c90: da00000b     	ble	0x36c28cc4 <_ZN27ApplicationLifecyclePrivate5startEv+0xc4> @ imm = #0x2c
36c28c94: e28d7004     	add	r7, sp, #4
36c28c98: e3a02002     	mov	r2, #2
36c28c9c: e1a01007     	mov	r1, r7
36c28ca0: ebfff705     	bl	0x36c268bc <dlt_user_log_write_start@plt> @ imm = #-0x23ec
36c28ca4: e3500000     	cmp	r0, #0
36c28ca8: da000005     	ble	0x36c28cc4 <_ZN27ApplicationLifecyclePrivate5startEv+0xc4> @ imm = #0x14
36c28cac: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x36c28d50 <_ZN27ApplicationLifecyclePrivate5startEv+0x150> ; lit@0x36c28d50 =0x51f8
36c28cb0: e1a00007     	mov	r0, r7
36c28cb4: e08f1002     	add	r1, pc, r2
36c28cb8: ebfff807     	bl	0x36c26cdc <dlt_user_log_write_string@plt> @ imm = #-0x1fe4
36c28cbc: e1a00007     	mov	r0, r7
36c28cc0: ebfff78a     	bl	0x36c26af0 <dlt_user_log_write_finish@plt> @ imm = #-0x21d8
36c28cc4: e5d6001a     	ldrb	r0, [r6, #0x1a]
36c28cc8: e3500000     	cmp	r0, #0
36c28ccc: 1a00000b     	bne	0x36c28d00 <_ZN27ApplicationLifecyclePrivate5startEv+0x100> @ imm = #0x2c
36c28cd0: e59fc074     	ldr	r12, [pc, #0x74]        @ 0x36c28d4c <_ZN27ApplicationLifecyclePrivate5startEv+0x14c> ; lit@0x36c28d4c =0x1fc
36c28cd4: e794000c     	ldr	r0, [r4, r12] ; [r4+0x1fc] 0x36c30b64 SYM APP_LCY_DLT_CONTEXT
36c28cd8: e5904008     	ldr	r4, [r0, #0x8] ; [r0+0x8] 0x36c30b6c SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19S
36c28cdc: e3540000     	cmp	r4, #0
36c28ce0: 0a000002     	beq	0x36c28cf0 <_ZN27ApplicationLifecyclePrivate5startEv+0xf0> @ imm = #0x8
36c28ce4: e1d4e0d0     	ldrsb	lr, [r4]
36c28ce8: e35e0003     	cmp	lr, #3
36c28cec: ca000005     	bgt	0x36c28d08 <_ZN27ApplicationLifecyclePrivate5startEv+0x108> @ imm = #0x14
36c28cf0: e1a00006     	mov	r0, r6
36c28cf4: ebfff71d     	bl	0x36c26970 <_ZN27ApplicationLifecyclePrivate15startProcessingEv@plt> @ imm = #-0x238c
36c28cf8: e3a00000     	mov	r0, #0
36c28cfc: eaffffcd     	b	0x36c28c38 <_ZN27ApplicationLifecyclePrivate5startEv+0x38> @ imm = #-0xcc
36c28d00: ebfff75c     	bl	0x36c26a78 <_ZN12LifeSignBase11signalReadyEv@plt> @ imm = #-0x2290
36c28d04: eafffff9     	b	0x36c28cf0 <_ZN27ApplicationLifecyclePrivate5startEv+0xf0> @ imm = #-0x1c
36c28d08: e28d7004     	add	r7, sp, #4
36c28d0c: e3a02004     	mov	r2, #4
36c28d10: e1a01007     	mov	r1, r7
36c28d14: ebfff6e8     	bl	0x36c268bc <dlt_user_log_write_start@plt> @ imm = #-0x2460
36c28d18: e3500000     	cmp	r0, #0
36c28d1c: dafffff3     	ble	0x36c28cf0 <_ZN27ApplicationLifecyclePrivate5startEv+0xf0> @ imm = #-0x34
36c28d20: e59f302c     	ldr	r3, [pc, #0x2c]         @ 0x36c28d54 <_ZN27ApplicationLifecyclePrivate5startEv+0x154> ; lit@0x36c28d54 =0x51cc
36c28d24: e1a00007     	mov	r0, r7
36c28d28: e08f1003     	add	r1, pc, r3
36c28d2c: ebfff7ea     	bl	0x36c26cdc <dlt_user_log_write_string@plt> @ imm = #-0x2058
36c28d30: e1a00007     	mov	r0, r7
36c28d34: ebfff76d     	bl	0x36c26af0 <dlt_user_log_write_finish@plt> @ imm = #-0x224c
36c28d38: eaffffec     	b	0x36c28cf0 <_ZN27ApplicationLifecyclePrivate5startEv+0xf0> @ imm = #-0x50
36c28d3c: ebfff78f     	bl	0x36c26b80 <__stack_chk_fail@plt> @ imm = #-0x21c4
36c28d40: 00007d48     	andeq	r7, r0, r8, asr #26
36c28d44: 000001e0     	andeq	r0, r0, r0, ror #3
36c28d48: 000001f8     	strdeq	r0, r1, [r0], -r8
36c28d4c: 000001fc     	strdeq	r0, r1, [r0], -r12
36c28d50: 000051f8     	strdeq	r5, r6, [r0], -r8
36c28d54: 000051cc     	andeq	r5, r0, r12, asr #3

36c28d58 <_ZN27ApplicationLifecyclePrivate17confirmUserChangeEi>:
36c28d58: e59f304c     	ldr	r3, [pc, #0x4c]         @ 0x36c28dac <_ZN27ApplicationLifecyclePrivate17confirmUserChangeEi+0x54> ; lit@0x36c28dac =0x7c00
36c28d5c: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x36c28db0 <_ZN27ApplicationLifecyclePrivate17confirmUserChangeEi+0x58> ; lit@0x36c28db0 =0x1e0
36c28d60: e08f3003     	add	r3, pc, r3
36c28d64: e5900014     	ldr	r0, [r0, #0x14]
36c28d68: e92d4010     	push	{r4, lr}
36c28d6c: e24dd008     	sub	sp, sp, #8
36c28d70: e7934002     	ldr	r4, [r3, r2] ; [r3+0x1e0] 0x36c30b48 SYM __stack_chk_guard
36c28d74: e3500000     	cmp	r0, #0
36c28d78: e594c000     	ldr	r12, [r4] ; [r4+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28d7c: e58dc004     	str	r12, [sp, #0x4]
36c28d80: 0a000002     	beq	0x36c28d90 <_ZN27ApplicationLifecyclePrivate17confirmUserChangeEi+0x38> @ imm = #0x8
36c28d84: e590e000     	ldr	lr, [r0]
36c28d88: e59e303c     	ldr	r3, [lr, #0x3c]
36c28d8c: e12fff33     	blx	r3
36c28d90: e59d0004     	ldr	r0, [sp, #0x4]
36c28d94: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28d98: e1500001     	cmp	r0, r1
36c28d9c: 1a000001     	bne	0x36c28da8 <_ZN27ApplicationLifecyclePrivate17confirmUserChangeEi+0x50> @ imm = #0x4
36c28da0: e28dd008     	add	sp, sp, #8
36c28da4: e8bd8010     	pop	{r4, pc}
36c28da8: ebfff774     	bl	0x36c26b80 <__stack_chk_fail@plt> @ imm = #-0x2230
36c28dac: 00007c00     	andeq	r7, r0, r0, lsl #24
36c28db0: 000001e0     	andeq	r0, r0, r0, ror #3

36c28db4 <_ZN27ApplicationLifecyclePrivate15confirmUserStopEi>:
36c28db4: e59f304c     	ldr	r3, [pc, #0x4c]         @ 0x36c28e08 <_ZN27ApplicationLifecyclePrivate15confirmUserStopEi+0x54> ; lit@0x36c28e08 =0x7ba4
36c28db8: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x36c28e0c <_ZN27ApplicationLifecyclePrivate15confirmUserStopEi+0x58> ; lit@0x36c28e0c =0x1e0
36c28dbc: e08f3003     	add	r3, pc, r3
36c28dc0: e5900014     	ldr	r0, [r0, #0x14]
36c28dc4: e92d4010     	push	{r4, lr}
36c28dc8: e24dd008     	sub	sp, sp, #8
36c28dcc: e7934002     	ldr	r4, [r3, r2] ; [r3+0x1e0] 0x36c30b48 SYM __stack_chk_guard
36c28dd0: e3500000     	cmp	r0, #0
36c28dd4: e594c000     	ldr	r12, [r4] ; [r4+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28dd8: e58dc004     	str	r12, [sp, #0x4]
36c28ddc: 0a000002     	beq	0x36c28dec <_ZN27ApplicationLifecyclePrivate15confirmUserStopEi+0x38> @ imm = #0x8
36c28de0: e590e000     	ldr	lr, [r0]
36c28de4: e59e3038     	ldr	r3, [lr, #0x38]
36c28de8: e12fff33     	blx	r3
36c28dec: e59d0004     	ldr	r0, [sp, #0x4]
36c28df0: e5941000     	ldr	r1, [r4] ; [r4+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28df4: e1500001     	cmp	r0, r1
36c28df8: 1a000001     	bne	0x36c28e04 <_ZN27ApplicationLifecyclePrivate15confirmUserStopEi+0x50> @ imm = #0x4
36c28dfc: e28dd008     	add	sp, sp, #8
36c28e00: e8bd8010     	pop	{r4, pc}
36c28e04: ebfff75d     	bl	0x36c26b80 <__stack_chk_fail@plt> @ imm = #-0x228c
36c28e08: 00007ba4     	andeq	r7, r0, r4, lsr #23
36c28e0c: 000001e0     	andeq	r0, r0, r0, ror #3

36c28e10 <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv>:
36c28e10: e59f309c     	ldr	r3, [pc, #0x9c]         @ 0x36c28eb4 <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv+0xa4> ; lit@0x36c28eb4 =0x7b48
36c28e14: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x36c28eb8 <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv+0xa8> ; lit@0x36c28eb8 =0x1e0
36c28e18: e08f3003     	add	r3, pc, r3
36c28e1c: e59f2098     	ldr	r2, [pc, #0x98]         @ 0x36c28ebc <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv+0xac> ; lit@0x36c28ebc =0x1fc
36c28e20: e92d4070     	push	{r4, r5, r6, lr}
36c28e24: e1a05000     	mov	r5, r0
36c28e28: e7934001     	ldr	r4, [r3, r1] ; [r3+0x1e0] 0x36c30b48 SYM __stack_chk_guard
36c28e2c: e24dde82     	sub	sp, sp, #2080
36c28e30: e5940000     	ldr	r0, [r4] ; [r4+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28e34: e58d081c     	str	r0, [sp, #0x81c]
36c28e38: e7930002     	ldr	r0, [r3, r2] ; [r3+0x1fc] 0x36c30b64 SYM APP_LCY_DLT_CONTEXT
36c28e3c: e5906008     	ldr	r6, [r0, #0x8] ; [r0+0x8] 0x36c30b6c SYM _ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19S
36c28e40: e3560000     	cmp	r6, #0
36c28e44: 0a000002     	beq	0x36c28e54 <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv+0x44> @ imm = #0x8
36c28e48: e1d6c0d0     	ldrsb	r12, [r6]
36c28e4c: e35c0004     	cmp	r12, #4
36c28e50: ca000009     	bgt	0x36c28e7c <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv+0x6c> @ imm = #0x24
36c28e54: e595000c     	ldr	r0, [r5, #0xc]
36c28e58: e5903000     	ldr	r3, [r0]
36c28e5c: e5935038     	ldr	r5, [r3, #0x38] ; [r3+0x38] 0x36c309a0 SYM _ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv
36c28e60: e12fff35     	blx	r5
36c28e64: e59d181c     	ldr	r1, [sp, #0x81c]
36c28e68: e5942000     	ldr	r2, [r4] ; [r4+0x0] 0x36c30b48 SYM __stack_chk_guard
36c28e6c: e1510002     	cmp	r1, r2
36c28e70: 1a00000e     	bne	0x36c28eb0 <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv+0xa0> @ imm = #0x38
36c28e74: e28dde82     	add	sp, sp, #2080
36c28e78: e8bd8070     	pop	{r4, r5, r6, pc}
36c28e7c: e28d6004     	add	r6, sp, #4
36c28e80: e3a02005     	mov	r2, #5
36c28e84: e1a01006     	mov	r1, r6
36c28e88: ebfff68b     	bl	0x36c268bc <dlt_user_log_write_start@plt> @ imm = #-0x25d4
36c28e8c: e3500000     	cmp	r0, #0
36c28e90: daffffef     	ble	0x36c28e54 <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv+0x44> @ imm = #-0x44
36c28e94: e59fe024     	ldr	lr, [pc, #0x24]         @ 0x36c28ec0 <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv+0xb0> ; lit@0x36c28ec0 =0x50b4
36c28e98: e1a00006     	mov	r0, r6
36c28e9c: e08f100e     	add	r1, pc, lr
36c28ea0: ebfff78d     	bl	0x36c26cdc <dlt_user_log_write_string@plt> @ imm = #-0x21cc
36c28ea4: e1a00006     	mov	r0, r6
36c28ea8: ebfff710     	bl	0x36c26af0 <dlt_user_log_write_finish@plt> @ imm = #-0x23c0
36c28eac: eaffffe8     	b	0x36c28e54 <_ZN27ApplicationLifecyclePrivate16onForceTerminateEv+0x44> @ imm = #-0x60
36c28eb0: ebfff732     	bl	0x36c26b80 <__stack_chk_fail@plt> @ imm = #-0x2338
36c28eb4: 00007b48     	andeq	r7, r0, r8, asr #22
36c28eb8: 000001e0     	andeq	r0, r0, r0, ror #3
36c28ebc: 000001fc     	strdeq	r0, r1, [r0], -r12
36c28ec0: 000050b4     	strheq	r5, [r0], -r4
