
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/UIFramework/HMIApplicationBaseClass/libHMIApplicationBaseClassLib.so.1.0.0:	file format elf32-littlearm

Disassembly of section .text:

377f0f90 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase>:
377f0f90: e59f32f0     	ldr	r3, [pc, #0x2f0]        @ 0x377f1288 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x2f8> ; lit@0x377f1288 =0x21f28
377f0f94: e59f22f0     	ldr	r2, [pc, #0x2f0]        @ 0x377f128c <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x2fc> ; lit@0x377f128c =0x690
377f0f98: e08f3003     	add	r3, pc, r3
377f0f9c: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
377f0fa0: e1a06000     	mov	r6, r0
377f0fa4: e7938002     	ldr	r8, [r3, r2] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f0fa8: e24dd010     	sub	sp, sp, #16
377f0fac: e2515000     	subs	r5, r1, #0
377f0fb0: e5980000     	ldr	r0, [r8] ; [r8+0x0] 0x37813558 SYM __stack_chk_guard
377f0fb4: e58d000c     	str	r0, [sp, #0xc]
377f0fb8: 0a0000ab     	beq	0x377f126c <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x2dc> @ imm = #0x2ac
377f0fbc: e59f42cc     	ldr	r4, [pc, #0x2cc]        @ 0x377f1290 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x300> ; lit@0x377f1290 =0x149ec
377f0fc0: e3a07000     	mov	r7, #0
377f0fc4: e59fc2c8     	ldr	r12, [pc, #0x2c8]       @ 0x377f1294 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x304> ; lit@0x377f1294 =0x149cc
377f0fc8: e08f3004     	add	r3, pc, r4
377f0fcc: e28d4008     	add	r4, sp, #8
377f0fd0: e08f200c     	add	r2, pc, r12
377f0fd4: e88d0088     	stm	sp, {r3, r7}
377f0fd8: e1a00004     	mov	r0, r4
377f0fdc: e1a03006     	mov	r3, r6
377f0fe0: ebfffa14     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x17b0
377f0fe4: e1a00004     	mov	r0, r4
377f0fe8: ebfff8bc     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1d10
377f0fec: e59f12a4     	ldr	r1, [pc, #0x2a4]        @ 0x377f1298 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x308> ; lit@0x377f1298 =0x149ec
377f0ff0: e59f22a4     	ldr	r2, [pc, #0x2a4]        @ 0x377f129c <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x30c> ; lit@0x377f129c =0x149c8
377f0ff4: e1a00004     	mov	r0, r4
377f0ff8: e08f3001     	add	r3, pc, r1
377f0ffc: e58d7004     	str	r7, [sp, #0x4]
377f1000: e1a01005     	mov	r1, r5
377f1004: e08f2002     	add	r2, pc, r2
377f1008: e58d3000     	str	r3, [sp]
377f100c: e1a03006     	mov	r3, r6
377f1010: ebfffa08     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x17e0
377f1014: e1a00004     	mov	r0, r4
377f1018: ebfff8b0     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1d40
377f101c: e59f027c     	ldr	r0, [pc, #0x27c]        @ 0x377f12a0 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x310> ; lit@0x377f12a0 =0x149ec
377f1020: e59f327c     	ldr	r3, [pc, #0x27c]        @ 0x377f12a4 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x314> ; lit@0x377f12a4 =0x149cc
377f1024: e1a01005     	mov	r1, r5
377f1028: e08fc000     	add	r12, pc, r0
377f102c: e58d7004     	str	r7, [sp, #0x4]
377f1030: e08f2003     	add	r2, pc, r3
377f1034: e58dc000     	str	r12, [sp]
377f1038: e1a03006     	mov	r3, r6
377f103c: e1a00004     	mov	r0, r4
377f1040: ebfff9fc     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x1810
377f1044: e1a00004     	mov	r0, r4
377f1048: ebfff8a4     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1d70
377f104c: e59f1254     	ldr	r1, [pc, #0x254]        @ 0x377f12a8 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x318> ; lit@0x377f12a8 =0x14a14
377f1050: e59f2254     	ldr	r2, [pc, #0x254]        @ 0x377f12ac <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x31c> ; lit@0x377f12ac =0x149c8
377f1054: e1a03006     	mov	r3, r6
377f1058: e08fc001     	add	r12, pc, r1
377f105c: e1a00004     	mov	r0, r4
377f1060: e1a01005     	mov	r1, r5
377f1064: e08f2002     	add	r2, pc, r2
377f1068: e58dc000     	str	r12, [sp]
377f106c: e58d7004     	str	r7, [sp, #0x4]
377f1070: ebfff9f0     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x1840
377f1074: e1a00004     	mov	r0, r4
377f1078: ebfff898     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1da0
377f107c: e59fc22c     	ldr	r12, [pc, #0x22c]       @ 0x377f12b0 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x320> ; lit@0x377f12b0 =0x14a24
377f1080: e59f022c     	ldr	r0, [pc, #0x22c]        @ 0x377f12b4 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x324> ; lit@0x377f12b4 =0x14a60
377f1084: e1a01005     	mov	r1, r5
377f1088: e08f200c     	add	r2, pc, r12
377f108c: e58d7004     	str	r7, [sp, #0x4]
377f1090: e08f3000     	add	r3, pc, r0
377f1094: e1a00004     	mov	r0, r4
377f1098: e58d3000     	str	r3, [sp]
377f109c: e1a03006     	mov	r3, r6
377f10a0: ebfff9e4     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x1870
377f10a4: e1a00004     	mov	r0, r4
377f10a8: ebfff88c     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1dd0
377f10ac: e59f1204     	ldr	r1, [pc, #0x204]        @ 0x377f12b8 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x328> ; lit@0x377f12b8 =0x14ab8
377f10b0: e59f2204     	ldr	r2, [pc, #0x204]        @ 0x377f12bc <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x32c> ; lit@0x377f12bc =0x14a70
377f10b4: e1a00004     	mov	r0, r4
377f10b8: e08f3001     	add	r3, pc, r1
377f10bc: e58d7004     	str	r7, [sp, #0x4]
377f10c0: e1a01005     	mov	r1, r5
377f10c4: e08f2002     	add	r2, pc, r2
377f10c8: e58d3000     	str	r3, [sp]
377f10cc: e1a03006     	mov	r3, r6
377f10d0: ebfff9d8     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x18a0
377f10d4: e1a00004     	mov	r0, r4
377f10d8: ebfff880     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1e00
377f10dc: e59f01dc     	ldr	r0, [pc, #0x1dc]        @ 0x377f12c0 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x330> ; lit@0x377f12c0 =0x14af4
377f10e0: e59f31dc     	ldr	r3, [pc, #0x1dc]        @ 0x377f12c4 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x334> ; lit@0x377f12c4 =0x14abc
377f10e4: e1a01005     	mov	r1, r5
377f10e8: e08fc000     	add	r12, pc, r0
377f10ec: e58d7004     	str	r7, [sp, #0x4]
377f10f0: e08f2003     	add	r2, pc, r3
377f10f4: e58dc000     	str	r12, [sp]
377f10f8: e1a03006     	mov	r3, r6
377f10fc: e1a00004     	mov	r0, r4
377f1100: ebfff9cc     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x18d0
377f1104: e1a00004     	mov	r0, r4
377f1108: ebfff874     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1e30
377f110c: e59f11b4     	ldr	r1, [pc, #0x1b4]        @ 0x377f12c8 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x338> ; lit@0x377f12c8 =0x14b30
377f1110: e59f21b4     	ldr	r2, [pc, #0x1b4]        @ 0x377f12cc <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x33c> ; lit@0x377f12cc =0x14ae8
377f1114: e1a03006     	mov	r3, r6
377f1118: e08fc001     	add	r12, pc, r1
377f111c: e1a00004     	mov	r0, r4
377f1120: e1a01005     	mov	r1, r5
377f1124: e08f2002     	add	r2, pc, r2
377f1128: e58dc000     	str	r12, [sp]
377f112c: e58d7004     	str	r7, [sp, #0x4]
377f1130: ebfff9c0     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x1900
377f1134: e1a00004     	mov	r0, r4
377f1138: ebfff868     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1e60
377f113c: e59fc18c     	ldr	r12, [pc, #0x18c]       @ 0x377f12d0 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x340> ; lit@0x377f12d0 =0x14b3c
377f1140: e59f018c     	ldr	r0, [pc, #0x18c]        @ 0x377f12d4 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x344> ; lit@0x377f12d4 =0x14b80
377f1144: e1a01005     	mov	r1, r5
377f1148: e08f200c     	add	r2, pc, r12
377f114c: e58d7004     	str	r7, [sp, #0x4]
377f1150: e08f3000     	add	r3, pc, r0
377f1154: e1a00004     	mov	r0, r4
377f1158: e58d3000     	str	r3, [sp]
377f115c: e1a03006     	mov	r3, r6
377f1160: ebfff9b4     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x1930
377f1164: e1a00004     	mov	r0, r4
377f1168: ebfff85c     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1e90
377f116c: e59f1164     	ldr	r1, [pc, #0x164]        @ 0x377f12d8 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x348> ; lit@0x377f12d8 =0x14bf4
377f1170: e59f2164     	ldr	r2, [pc, #0x164]        @ 0x377f12dc <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x34c> ; lit@0x377f12dc =0x14b98
377f1174: e1a00004     	mov	r0, r4
377f1178: e08f3001     	add	r3, pc, r1
377f117c: e58d7004     	str	r7, [sp, #0x4]
377f1180: e1a01005     	mov	r1, r5
377f1184: e08f2002     	add	r2, pc, r2
377f1188: e58d3000     	str	r3, [sp]
377f118c: e1a03006     	mov	r3, r6
377f1190: ebfff9a8     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x1960
377f1194: e1a00004     	mov	r0, r4
377f1198: ebfff850     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1ec0
377f119c: e59f013c     	ldr	r0, [pc, #0x13c]        @ 0x377f12e0 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x350> ; lit@0x377f12e0 =0x14c14
377f11a0: e1a01006     	mov	r1, r6
377f11a4: e1a03005     	mov	r3, r5
377f11a8: e08f2000     	add	r2, pc, r0
377f11ac: e58d7004     	str	r7, [sp, #0x4]
377f11b0: e58d2000     	str	r2, [sp]
377f11b4: e1a00004     	mov	r0, r4
377f11b8: ebfff99e     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x1988
377f11bc: e1a00004     	mov	r0, r4
377f11c0: ebfff846     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1ee8
377f11c4: e59fc118     	ldr	r12, [pc, #0x118]       @ 0x377f12e4 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x354> ; lit@0x377f12e4 =0x14c00
377f11c8: e1a01006     	mov	r1, r6
377f11cc: e1a03005     	mov	r3, r5
377f11d0: e08f200c     	add	r2, pc, r12
377f11d4: e1a00004     	mov	r0, r4
377f11d8: e58d2000     	str	r2, [sp]
377f11dc: e58d7004     	str	r7, [sp, #0x4]
377f11e0: ebfff994     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x19b0
377f11e4: e1a00004     	mov	r0, r4
377f11e8: ebfff83c     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1f10
377f11ec: e59f10f4     	ldr	r1, [pc, #0xf4]         @ 0x377f12e8 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x358> ; lit@0x377f12e8 =0x14be8
377f11f0: e1a03005     	mov	r3, r5
377f11f4: e1a00004     	mov	r0, r4
377f11f8: e08f2001     	add	r2, pc, r1
377f11fc: e58d7004     	str	r7, [sp, #0x4]
377f1200: e1a01006     	mov	r1, r6
377f1204: e58d2000     	str	r2, [sp]
377f1208: ebfff98a     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x19d8
377f120c: e1a00004     	mov	r0, r4
377f1210: ebfff832     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1f38
377f1214: e59f30d0     	ldr	r3, [pc, #0xd0]         @ 0x377f12ec <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x35c> ; lit@0x377f12ec =0x14bd4
377f1218: e1a01006     	mov	r1, r6
377f121c: e1a00004     	mov	r0, r4
377f1220: e08f2003     	add	r2, pc, r3
377f1224: e58d7004     	str	r7, [sp, #0x4]
377f1228: e1a03005     	mov	r3, r5
377f122c: e58d2000     	str	r2, [sp]
377f1230: ebfff980     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x1a00
377f1234: e1a00004     	mov	r0, r4
377f1238: ebfff828     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1f60
377f123c: e59f20ac     	ldr	r2, [pc, #0xac]         @ 0x377f12f0 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x360> ; lit@0x377f12f0 =0x14bcc
377f1240: e1a01006     	mov	r1, r6
377f1244: e1a00004     	mov	r0, r4
377f1248: e08f2002     	add	r2, pc, r2
377f124c: e1a03005     	mov	r3, r5
377f1250: e58d2000     	str	r2, [sp]
377f1254: e58d7004     	str	r7, [sp, #0x4]
377f1258: ebfff976     	bl	0x377ef838 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x1a28
377f125c: e1a00004     	mov	r0, r4
377f1260: ebfff81e     	bl	0x377ef2e0 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1f88
377f1264: e1a00005     	mov	r0, r5
377f1268: ebfff8c4     	bl	0x377ef580 <_ZN11HmiAfwkBase17sendCachedSignalsEv@plt> @ imm = #-0x1cf0
377f126c: e59d700c     	ldr	r7, [sp, #0xc]
377f1270: e5985000     	ldr	r5, [r8] ; [r8+0x0] 0x37813558 SYM __stack_chk_guard
377f1274: e1570005     	cmp	r7, r5
377f1278: 1a000001     	bne	0x377f1284 <_ZN22HMIApplicationMainBase18connectAFwkSignalsEP11HmiAfwkBase+0x2f4> @ imm = #0x4
377f127c: e28dd010     	add	sp, sp, #16
377f1280: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
377f1284: ebfff872     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x1e38
377f1288: 00021f28     	andeq	r1, r2, r8, lsr #30
377f128c: 00000690     	muleq	r0, r0, r6
377f1290: 000149ec     	andeq	r4, r1, r12, ror #19
377f1294: 000149cc     	andeq	r4, r1, r12, asr #19
377f1298: 000149ec     	andeq	r4, r1, r12, ror #19
377f129c: 000149c8     	andeq	r4, r1, r8, asr #19
377f12a0: 000149ec     	andeq	r4, r1, r12, ror #19
377f12a4: 000149cc     	andeq	r4, r1, r12, asr #19
377f12a8: 00014a14     	andeq	r4, r1, r4, lsl r10
377f12ac: 000149c8     	andeq	r4, r1, r8, asr #19
377f12b0: 00014a24     	andeq	r4, r1, r4, lsr #20
377f12b4: 00014a60     	andeq	r4, r1, r0, ror #20
377f12b8: 00014ab8     	strheq	r4, [r1], -r8
377f12bc: 00014a70     	andeq	r4, r1, r0, ror r10
377f12c0: 00014af4     	strdeq	r4, r5, [r1], -r4
377f12c4: 00014abc     	strheq	r4, [r1], -r12
377f12c8: 00014b30     	andeq	r4, r1, r0, lsr r11
377f12cc: 00014ae8     	andeq	r4, r1, r8, ror #21
377f12d0: 00014b3c     	andeq	r4, r1, r12, lsr r11
377f12d4: 00014b80     	andeq	r4, r1, r0, lsl #23
377f12d8: 00014bf4     	strdeq	r4, r5, [r1], -r4
377f12dc: 00014b98     	muleq	r1, r8, r11
377f12e0: 00014c14     	andeq	r4, r1, r4, lsl r12
377f12e4: 00014c00     	andeq	r4, r1, r0, lsl #24
377f12e8: 00014be8     	andeq	r4, r1, r8, ror #23
377f12ec: 00014bd4     	ldrdeq	r4, r5, [r1], -r4
377f12f0: 00014bcc     	andeq	r4, r1, r12, asr #23

377f12f4 <_ZN22HMIApplicationMainBase19sltStartApplicationEv>:
377f12f4: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x377f133c <_ZN22HMIApplicationMainBase19sltStartApplicationEv+0x48> ; lit@0x377f133c =0x21bc4
377f12f8: e59f1040     	ldr	r1, [pc, #0x40]         @ 0x377f1340 <_ZN22HMIApplicationMainBase19sltStartApplicationEv+0x4c> ; lit@0x377f1340 =0x690
377f12fc: e08f3003     	add	r3, pc, r3
377f1300: e5902000     	ldr	r2, [r0]
377f1304: e92d4010     	push	{r4, lr}
377f1308: e24dd008     	sub	sp, sp, #8
377f130c: e7934001     	ldr	r4, [r3, r1] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f1310: e592c030     	ldr	r12, [r2, #0x30] ; [r2+0x30] 0x37805e4c "ervice::SApplicationContext"
377f1314: e594e000     	ldr	lr, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1318: e58de004     	str	lr, [sp, #0x4]
377f131c: e12fff3c     	blx	r12
377f1320: e59d0004     	ldr	r0, [sp, #0x4]
377f1324: e5943000     	ldr	r3, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1328: e1500003     	cmp	r0, r3
377f132c: 1a000001     	bne	0x377f1338 <_ZN22HMIApplicationMainBase19sltStartApplicationEv+0x44> @ imm = #0x4
377f1330: e28dd008     	add	sp, sp, #8
377f1334: e8bd8010     	pop	{r4, pc}
377f1338: ebfff845     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x1eec
377f133c: 00021bc4     	andeq	r1, r2, r4, asr #23
377f1340: 00000690     	muleq	r0, r0, r6

377f1344 <_ZN22HMIApplicationMainBase19sltPauseApplicationEv>:
377f1344: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x377f138c <_ZN22HMIApplicationMainBase19sltPauseApplicationEv+0x48> ; lit@0x377f138c =0x21b74
377f1348: e59f1040     	ldr	r1, [pc, #0x40]         @ 0x377f1390 <_ZN22HMIApplicationMainBase19sltPauseApplicationEv+0x4c> ; lit@0x377f1390 =0x690
377f134c: e08f3003     	add	r3, pc, r3
377f1350: e5902000     	ldr	r2, [r0]
377f1354: e92d4010     	push	{r4, lr}
377f1358: e24dd008     	sub	sp, sp, #8
377f135c: e7934001     	ldr	r4, [r3, r1] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f1360: e592c034     	ldr	r12, [r2, #0x34] ; [r2+0x34] 0x37805e50 "ce::SApplicationContext"
377f1364: e594e000     	ldr	lr, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1368: e58de004     	str	lr, [sp, #0x4]
377f136c: e12fff3c     	blx	r12
377f1370: e59d0004     	ldr	r0, [sp, #0x4]
377f1374: e5943000     	ldr	r3, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f1378: e1500003     	cmp	r0, r3
377f137c: 1a000001     	bne	0x377f1388 <_ZN22HMIApplicationMainBase19sltPauseApplicationEv+0x44> @ imm = #0x4
377f1380: e28dd008     	add	sp, sp, #8
377f1384: e8bd8010     	pop	{r4, pc}
377f1388: ebfff831     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x1f3c
377f138c: 00021b74     	andeq	r1, r2, r4, ror r11
377f1390: 00000690     	muleq	r0, r0, r6

377f1394 <_ZN22HMIApplicationMainBase18sltStopApplicationEv>:
377f1394: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x377f13dc <_ZN22HMIApplicationMainBase18sltStopApplicationEv+0x48> ; lit@0x377f13dc =0x21b24
377f1398: e59f1040     	ldr	r1, [pc, #0x40]         @ 0x377f13e0 <_ZN22HMIApplicationMainBase18sltStopApplicationEv+0x4c> ; lit@0x377f13e0 =0x690
377f139c: e08f3003     	add	r3, pc, r3
377f13a0: e5902000     	ldr	r2, [r0]
377f13a4: e92d4010     	push	{r4, lr}
377f13a8: e24dd008     	sub	sp, sp, #8
377f13ac: e7934001     	ldr	r4, [r3, r1] ; [r3+0x690] 0x37813558 SYM __stack_chk_guard
377f13b0: e592c038     	ldr	r12, [r2, #0x38] ; [r2+0x38] 0x37805e54 "SApplicationContext"
377f13b4: e594e000     	ldr	lr, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f13b8: e58de004     	str	lr, [sp, #0x4]
377f13bc: e12fff3c     	blx	r12
377f13c0: e59d0004     	ldr	r0, [sp, #0x4]
377f13c4: e5943000     	ldr	r3, [r4] ; [r4+0x0] 0x37813558 SYM __stack_chk_guard
377f13c8: e1500003     	cmp	r0, r3
377f13cc: 1a000001     	bne	0x377f13d8 <_ZN22HMIApplicationMainBase18sltStopApplicationEv+0x44> @ imm = #0x4
377f13d0: e28dd008     	add	sp, sp, #8
377f13d4: e8bd8010     	pop	{r4, pc}
377f13d8: ebfff81d     	bl	0x377ef454 <__stack_chk_fail@plt> @ imm = #-0x1f8c
377f13dc: 00021b24     	andeq	r1, r2, r4, lsr #22
377f13e0: 00000690     	muleq	r0, r0, r6
