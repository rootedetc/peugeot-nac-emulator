
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/UIFramework/HMIMasterClientLib/libHMIMasterClientLib.so.1.0.0:	file format elf32-littlearm

Disassembly of section .text:

375f86ec <_ZN18HMIMasterClientLib16connectToServiceEv>:
375f86ec: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
375f86f0: e24ddfe9     	sub	sp, sp, #932
375f86f4: e59f4ee8     	ldr	r4, [pc, #0xee8]        @ 0x375f95e4 <_ZN18HMIMasterClientLib16connectToServiceEv+0xef8> ; lit@0x375f95e4 =0x13e84
375f86f8: e28d104c     	add	r1, sp, #76
375f86fc: e59f3ee4     	ldr	r3, [pc, #0xee4]        @ 0x375f95e8 <_ZN18HMIMasterClientLib16connectToServiceEv+0xefc> ; lit@0x375f95e8 =0x30c
375f8700: e1a05000     	mov	r5, r0
375f8704: e08f4004     	add	r4, pc, r4
375f8708: e58d1020     	str	r1, [sp, #0x20]
375f870c: e1a00001     	mov	r0, r1
375f8710: e7942003     	ldr	r2, [r4, r3] ; [r4+0x30c] 0x3760c89c SYM __stack_chk_guard
375f8714: e5926000     	ldr	r6, [r2] ; [r2+0x0] 0x3760c89c SYM __stack_chk_guard
375f8718: e58d2028     	str	r2, [sp, #0x28]
375f871c: e58d639c     	str	r6, [sp, #0x39c]
375f8720: ebfffaaa     	bl	0x375f71d0 <_ZN15QDBusConnection9systemBusEv@plt> @ imm = #-0x1558
375f8724: ebfffb39     	bl	0x375f7410 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x131c
375f8728: e1a08000     	mov	r8, r0
375f872c: e59f0eb8     	ldr	r0, [pc, #0xeb8]        @ 0x375f95ec <_ZN18HMIMasterClientLib16connectToServiceEv+0xf00> ; lit@0x375f95ec =0x9c84
375f8730: e3a01004     	mov	r1, #4
375f8734: e08f0000     	add	r0, pc, r0
375f8738: ebfffafe     	bl	0x375f7338 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x1408
375f873c: e28d7f4e     	add	r7, sp, #312
375f8740: e28d6f4a     	add	r6, sp, #296
375f8744: e58d0128     	str	r0, [sp, #0x128]
375f8748: e1a01008     	mov	r1, r8
375f874c: e1a00007     	mov	r0, r7
375f8750: e1a02006     	mov	r2, r6
375f8754: e3a03004     	mov	r3, #4
375f8758: ebfffb4d     	bl	0x375f7494 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x12cc
375f875c: e59f9e8c     	ldr	r9, [pc, #0xe8c]        @ 0x375f95f0 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf04> ; lit@0x375f95f0 =0x9c5c
375f8760: e1a00007     	mov	r0, r7
375f8764: e08f1009     	add	r1, pc, r9
375f8768: ebfffad4     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x14b0
375f876c: e28da064     	add	r10, sp, #100
375f8770: e595c008     	ldr	r12, [r5, #0x8]
375f8774: e1a0b000     	mov	r11, r0
375f8778: e28c1010     	add	r1, r12, #16
375f877c: e1a0000a     	mov	r0, r10
375f8780: ebfffab3     	bl	0x375f7254 <_ZN7QString13toUtf8_helperERKS_@plt> @ imm = #-0x1534
375f8784: e59de064     	ldr	lr, [sp, #0x64]
375f8788: e28d8060     	add	r8, sp, #96
375f878c: e28d3038     	add	r3, sp, #56
375f8790: e1a00008     	mov	r0, r8
375f8794: e59e100c     	ldr	r1, [lr, #0xc]
375f8798: e59e2004     	ldr	r2, [lr, #0x4]
375f879c: e08e1001     	add	r1, lr, r1
375f87a0: ebfffad5     	bl	0x375f72fc <_ZNSsC1EPKcjRKSaIcE@plt> @ imm = #-0x14ac
375f87a4: e59d0064     	ldr	r0, [sp, #0x64]
375f87a8: e590a000     	ldr	r10, [r0] ; [r0+0x0] 0x376023c0 "HMCL"
375f87ac: e35a0000     	cmp	r10, #0
375f87b0: 1a0001b4     	bne	0x375f8e88 <_ZN18HMIMasterClientLib16connectToServiceEv+0x79c> @ imm = #0x6d0
375f87b4: e3a01001     	mov	r1, #1
375f87b8: e3a02004     	mov	r2, #4
375f87bc: ebfffb40     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1300
375f87c0: e1a01008     	mov	r1, r8
375f87c4: e1a0000b     	mov	r0, r11
375f87c8: ebfffb7f     	bl	0x375f75cc <_ZN6logger9LogBufferlsERKSs@plt> @ imm = #-0x1204
375f87cc: e59f2e20     	ldr	r2, [pc, #0xe20]        @ 0x375f95f4 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf08> ; lit@0x375f95f4 =0x248
375f87d0: e59d9060     	ldr	r9, [sp, #0x60]
375f87d4: e7948002     	ldr	r8, [r4, r2] ; [r4+0x248] 0x3760c7d8 SYM _ZNSs4_Rep20_S_empty_rep_storageE
375f87d8: e249000c     	sub	r0, r9, #12
375f87dc: e1500008     	cmp	r0, r8
375f87e0: 1a0002e1     	bne	0x375f936c <_ZN18HMIMasterClientLib16connectToServiceEv+0xc80> @ imm = #0xb84
375f87e4: e1a0000b     	mov	r0, r11
375f87e8: e59fbe08     	ldr	r11, [pc, #0xe08]       @ 0x375f95f8 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf0c> ; lit@0x375f95f8 =0x9c94
375f87ec: e08f100b     	add	r1, pc, r11
375f87f0: ebfffab2     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x1538
375f87f4: e1a00007     	mov	r0, r7
375f87f8: ebfffba6     	bl	0x375f7698 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1168
375f87fc: e59d0128     	ldr	r0, [sp, #0x128]
375f8800: e5907000     	ldr	r7, [r0] ; [r0+0x0] 0x376023c0 "HMCL"
375f8804: e3570000     	cmp	r7, #0
375f8808: 1a0001bf     	bne	0x375f8f0c <_ZN18HMIMasterClientLib16connectToServiceEv+0x820> @ imm = #0x6fc
375f880c: e3a01002     	mov	r1, #2
375f8810: e3a02004     	mov	r2, #4
375f8814: ebfffb2a     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1358
375f8818: e3a00008     	mov	r0, #8
375f881c: ebfffae3     	bl	0x375f73b0 <_Znwj@plt>  @ imm = #-0x1474
375f8820: e59f1dd4     	ldr	r1, [pc, #0xdd4]        @ 0x375f95fc <_ZN18HMIMasterClientLib16connectToServiceEv+0xf10> ; lit@0x375f95fc =0x238
375f8824: e3a0a000     	mov	r10, #0
375f8828: e59f2dd0     	ldr	r2, [pc, #0xdd0]        @ 0x375f9600 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf14> ; lit@0x375f9600 =0x37c
375f882c: e28d304c     	add	r3, sp, #76
375f8830: e1a07000     	mov	r7, r0
375f8834: e7941001     	ldr	r1, [r4, r1] ; [r4+0x238] 0x3760c7c8 SYM UIFWK_DBUS_SERVICE_NAME
375f8838: e7942002     	ldr	r2, [r4, r2] ; [r4+0x37c] 0x3760c90c SYM UIFWK_OBJECT_PUBLIC_BROKER_NAME
375f883c: e58da000     	str	r10, [sp]
375f8840: ebfffb37     	bl	0x375f7524 <_ZN17ClientBrokerProxyC1ERK7QStringS2_RK15QDBusConnectionP7QObject@plt> @ imm = #-0x1324
375f8844: e5950008     	ldr	r0, [r5, #0x8]
375f8848: e580700c     	str	r7, [r0, #0xc]
375f884c: ebfffaef     	bl	0x375f7410 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x1444
375f8850: e59f3dac     	ldr	r3, [pc, #0xdac]        @ 0x375f9604 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf18> ; lit@0x375f9604 =0x9b5c
375f8854: e1a09000     	mov	r9, r0
375f8858: e3a01004     	mov	r1, #4
375f885c: e08f0003     	add	r0, pc, r3
375f8860: ebfffab4     	bl	0x375f7338 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x1530
375f8864: e28d7f81     	add	r7, sp, #516
375f8868: e58d0128     	str	r0, [sp, #0x128]
375f886c: e1a01009     	mov	r1, r9
375f8870: e1a02006     	mov	r2, r6
375f8874: e1a00007     	mov	r0, r7
375f8878: e3a03004     	mov	r3, #4
375f887c: ebfffb04     	bl	0x375f7494 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x13f0
375f8880: e59fcd80     	ldr	r12, [pc, #0xd80]       @ 0x375f9608 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf1c> ; lit@0x375f9608 =0x9b38
375f8884: e1a00007     	mov	r0, r7
375f8888: e08f100c     	add	r1, pc, r12
375f888c: ebfffa8b     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x15d4
375f8890: e28db06c     	add	r11, sp, #108
375f8894: e595e008     	ldr	lr, [r5, #0x8]
375f8898: e1a09000     	mov	r9, r0
375f889c: e28e1010     	add	r1, lr, #16
375f88a0: e1a0000b     	mov	r0, r11
375f88a4: ebfffa6a     	bl	0x375f7254 <_ZN7QString13toUtf8_helperERKS_@plt> @ imm = #-0x1658
375f88a8: e59d106c     	ldr	r1, [sp, #0x6c]
375f88ac: e28da068     	add	r10, sp, #104
375f88b0: e28d3040     	add	r3, sp, #64
375f88b4: e1a0000a     	mov	r0, r10
375f88b8: e591c00c     	ldr	r12, [r1, #0xc] ; [r1+0xc] 0x376023d4 "ientLib["
375f88bc: e5912004     	ldr	r2, [r1, #0x4] ; [r1+0x4] 0x376023cc "MasterClientLib["
375f88c0: e081100c     	add	r1, r1, r12
375f88c4: ebfffa8c     	bl	0x375f72fc <_ZNSsC1EPKcjRKSaIcE@plt> @ imm = #-0x15d0
375f88c8: e59d006c     	ldr	r0, [sp, #0x6c]
375f88cc: e590b000     	ldr	r11, [r0]
375f88d0: e35b0000     	cmp	r11, #0
375f88d4: 1a000181     	bne	0x375f8ee0 <_ZN18HMIMasterClientLib16connectToServiceEv+0x7f4> @ imm = #0x604
375f88d8: e3a01001     	mov	r1, #1
375f88dc: e3a02004     	mov	r2, #4
375f88e0: ebfffaf7     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1424
375f88e4: e1a0100a     	mov	r1, r10
375f88e8: e1a00009     	mov	r0, r9
375f88ec: ebfffb36     	bl	0x375f75cc <_ZN6logger9LogBufferlsERKSs@plt> @ imm = #-0x1328
375f88f0: e59de068     	ldr	lr, [sp, #0x68]
375f88f4: e24e000c     	sub	r0, lr, #12
375f88f8: e1500008     	cmp	r0, r8
375f88fc: 1a0002ab     	bne	0x375f93b0 <_ZN18HMIMasterClientLib16connectToServiceEv+0xcc4> @ imm = #0xaac
375f8900: e1a00009     	mov	r0, r9
375f8904: e59f9d00     	ldr	r9, [pc, #0xd00]        @ 0x375f960c <_ZN18HMIMasterClientLib16connectToServiceEv+0xf20> ; lit@0x375f960c =0x9b90
375f8908: e08f1009     	add	r1, pc, r9
375f890c: ebfffa6b     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x1654
375f8910: e1a00007     	mov	r0, r7
375f8914: ebfffb5f     	bl	0x375f7698 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1284
375f8918: e59d0128     	ldr	r0, [sp, #0x128]
375f891c: e5907000     	ldr	r7, [r0]
375f8920: e3570000     	cmp	r7, #0
375f8924: 1a000162     	bne	0x375f8eb4 <_ZN18HMIMasterClientLib16connectToServiceEv+0x7c8> @ imm = #0x588
375f8928: e3a01002     	mov	r1, #2
375f892c: e3a02004     	mov	r2, #4
375f8930: ebfffae3     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1474
375f8934: e5950008     	ldr	r0, [r5, #0x8]
375f8938: e590b00c     	ldr	r11, [r0, #0xc]
375f893c: e35b0000     	cmp	r11, #0
375f8940: 0a000237     	beq	0x375f9224 <_ZN18HMIMasterClientLib16connectToServiceEv+0xb38> @ imm = #0x8dc
375f8944: e59facc4     	ldr	r10, [pc, #0xcc4]       @ 0x375f9610 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf24> ; lit@0x375f9610 =0x260
375f8948: e3a0c000     	mov	r12, #0
375f894c: e59f8cc0     	ldr	r8, [pc, #0xcc0]        @ 0x375f9614 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf28> ; lit@0x375f9614 =0x2f0
375f8950: e3a00010     	mov	r0, #16
375f8954: e794200a     	ldr	r2, [r4, r10] ; [r4+0x260] 0x3760c7f0 SYM _ZN17ClientBrokerProxy23sgnLanguageChangeResultERK12QDBusVariantRK7QStringS2_
375f8958: e58dc09c     	str	r12, [sp, #0x9c]
375f895c: e58d2098     	str	r2, [sp, #0x98]
375f8960: e794e008     	ldr	lr, [r4, r8] ; [r4+0x2f0] 0x3760c880 SYM _ZN18HMIMasterClientLib27sltEmitLanguageChangeResultE12QDBusVariantRK7QStringS0_
375f8964: e58dc0a4     	str	r12, [sp, #0xa4]
375f8968: e58de0a0     	str	lr, [sp, #0xa0]
375f896c: ebfffa8f     	bl	0x375f73b0 <_Znwj@plt>  @ imm = #-0x15c4
375f8970: e59f7ca0     	ldr	r7, [pc, #0xca0]        @ 0x375f9618 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf2c> ; lit@0x375f9618 =0x344
375f8974: e1a09000     	mov	r9, r0
375f8978: e59d30a4     	ldr	r3, [sp, #0xa4]
375f897c: e3a01001     	mov	r1, #1
375f8980: e59d00a0     	ldr	r0, [sp, #0xa0]
375f8984: e3a0a000     	mov	r10, #0
375f8988: e5891000     	str	r1, [r9]
375f898c: e1a0100b     	mov	r1, r11
375f8990: e794c007     	ldr	r12, [r4, r7] ; [r4+0x344] 0x3760c8d4 SYM _ZN9QtPrivate11QSlotObjectIM18HMIMasterClientLibFv12QDBusVariantRK7QStringS2_ENS
375f8994: e28de0a0     	add	lr, sp, #160
375f8998: e59fbc7c     	ldr	r11, [pc, #0xc7c]       @ 0x375f961c <_ZN18HMIMasterClientLib16connectToServiceEv+0xf30> ; lit@0x375f961c =0x2d0
375f899c: e28d8050     	add	r8, sp, #80
375f89a0: e5890008     	str	r0, [r9, #0x8]
375f89a4: e28d2098     	add	r2, sp, #152
375f89a8: e589300c     	str	r3, [r9, #0xc]
375f89ac: e1a00008     	mov	r0, r8
375f89b0: e589c004     	str	r12, [r9, #0x4]
375f89b4: e1a03005     	mov	r3, r5
375f89b8: e58d9004     	str	r9, [sp, #0x4]
375f89bc: e58de000     	str	lr, [sp]
375f89c0: e58da008     	str	r10, [sp, #0x8]
375f89c4: e58da00c     	str	r10, [sp, #0xc]
375f89c8: e794700b     	ldr	r7, [r4, r11] ; [r4+0x2d0] 0x3760c860 SYM _ZN17ClientBrokerProxy16staticMetaObjectE
375f89cc: e58d7010     	str	r7, [sp, #0x10]
375f89d0: ebfff9f5     	bl	0x375f71ac <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x182c
375f89d4: e1a00008     	mov	r0, r8
375f89d8: ebfffa05     	bl	0x375f71f4 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x17ec
375f89dc: e59f1c3c     	ldr	r1, [pc, #0xc3c]        @ 0x375f9620 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf34> ; lit@0x375f9620 =0x220
375f89e0: e59f2c3c     	ldr	r2, [pc, #0xc3c]        @ 0x375f9624 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf38> ; lit@0x375f9624 =0x264
375f89e4: e3a03000     	mov	r3, #0
375f89e8: e595a008     	ldr	r10, [r5, #0x8]
375f89ec: e3a00010     	mov	r0, #16
375f89f0: e7948001     	ldr	r8, [r4, r1] ; [r4+0x220] 0x3760c7b0 SYM _ZN17ClientBrokerProxy27sgnLanguageListUpdateResultERK12QDBusVariantS2_jS2_
375f89f4: e58d30ac     	str	r3, [sp, #0xac]
375f89f8: e59ab00c     	ldr	r11, [r10, #0xc]
375f89fc: e58d80a8     	str	r8, [sp, #0xa8]
375f8a00: e794c002     	ldr	r12, [r4, r2] ; [r4+0x264] 0x3760c7f4 SYM _ZN18HMIMasterClientLib31sltEmitLanguageListUpdateResultE12QDBusVariantS0_jS0_
375f8a04: e58d30b4     	str	r3, [sp, #0xb4]
375f8a08: e58dc0b0     	str	r12, [sp, #0xb0]
375f8a0c: ebfffa67     	bl	0x375f73b0 <_Znwj@plt>  @ imm = #-0x1664
375f8a10: e59f3c10     	ldr	r3, [pc, #0xc10]        @ 0x375f9628 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf3c> ; lit@0x375f9628 =0x374
375f8a14: e1a09000     	mov	r9, r0
375f8a18: e59d20b4     	ldr	r2, [sp, #0xb4]
375f8a1c: e3a00001     	mov	r0, #1
375f8a20: e59de0b0     	ldr	lr, [sp, #0xb0]
375f8a24: e28da054     	add	r10, sp, #84
375f8a28: e5890000     	str	r0, [r9]
375f8a2c: e1a0100b     	mov	r1, r11
375f8a30: e7948003     	ldr	r8, [r4, r3] ; [r4+0x374] 0x3760c904 SYM _ZN9QtPrivate11QSlotObjectIM18HMIMasterClientLibFv12QDBusVariantS2_jS2_ENS_4List
375f8a34: e3a0b000     	mov	r11, #0
375f8a38: e589200c     	str	r2, [r9, #0xc]
375f8a3c: e28dc0b0     	add	r12, sp, #176
375f8a40: e589e008     	str	lr, [r9, #0x8]
375f8a44: e1a0000a     	mov	r0, r10
375f8a48: e5898004     	str	r8, [r9, #0x4]
375f8a4c: e28d20a8     	add	r2, sp, #168
375f8a50: e1a03005     	mov	r3, r5
375f8a54: e58d9004     	str	r9, [sp, #0x4]
375f8a58: e58d7010     	str	r7, [sp, #0x10]
375f8a5c: e58dc000     	str	r12, [sp]
375f8a60: e58db008     	str	r11, [sp, #0x8]
375f8a64: e58db00c     	str	r11, [sp, #0xc]
375f8a68: ebfff9cf     	bl	0x375f71ac <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x18c4
375f8a6c: e1a0000a     	mov	r0, r10
375f8a70: e59fabb4     	ldr	r10, [pc, #0xbb4]       @ 0x375f962c <_ZN18HMIMasterClientLib16connectToServiceEv+0xf40> ; lit@0x375f962c =0x21c
375f8a74: ebfff9de     	bl	0x375f71f4 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x1888
375f8a78: e59f1bb0     	ldr	r1, [pc, #0xbb0]        @ 0x375f9630 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf44> ; lit@0x375f9630 =0x2b4
375f8a7c: e3a03000     	mov	r3, #0
375f8a80: e5959008     	ldr	r9, [r5, #0x8]
375f8a84: e3a00010     	mov	r0, #16
375f8a88: e7942001     	ldr	r2, [r4, r1] ; [r4+0x2b4] 0x3760c844 SYM _ZN17ClientBrokerProxy21sgnInitializeLanguageERK12QDBusVariantS2_j
375f8a8c: e58d30bc     	str	r3, [sp, #0xbc]
375f8a90: e599b00c     	ldr	r11, [r9, #0xc]
375f8a94: e58d20b8     	str	r2, [sp, #0xb8]
375f8a98: e794800a     	ldr	r8, [r4, r10] ; [r4+0x21c] 0x3760c7ac SYM _ZN18HMIMasterClientLib25sltEmitInitializeLanguageE12QDBusVariantS0_j
375f8a9c: e58d30c4     	str	r3, [sp, #0xc4]
375f8aa0: e58d80c0     	str	r8, [sp, #0xc0]
375f8aa4: ebfffa41     	bl	0x375f73b0 <_Znwj@plt>  @ imm = #-0x16fc
375f8aa8: e59fab84     	ldr	r10, [pc, #0xb84]       @ 0x375f9634 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf48> ; lit@0x375f9634 =0x2ec
375f8aac: e1a0c000     	mov	r12, r0
375f8ab0: e59d20c4     	ldr	r2, [sp, #0xc4]
375f8ab4: e3a00001     	mov	r0, #1
375f8ab8: e59de0c0     	ldr	lr, [sp, #0xc0]
375f8abc: e28d9058     	add	r9, sp, #88
375f8ac0: e58c0000     	str	r0, [r12]
375f8ac4: e1a0100b     	mov	r1, r11
375f8ac8: e794300a     	ldr	r3, [r4, r10] ; [r4+0x2ec] 0x3760c87c SYM _ZN9QtPrivate11QSlotObjectIM18HMIMasterClientLibFv12QDBusVariantS2_jENS_4ListIIR
375f8acc: e3a0b000     	mov	r11, #0
375f8ad0: e58c200c     	str	r2, [r12, #0xc]
375f8ad4: e1a00009     	mov	r0, r9
375f8ad8: e58ce008     	str	lr, [r12, #0x8]
375f8adc: e28d20b8     	add	r2, sp, #184
375f8ae0: e58c3004     	str	r3, [r12, #0x4]
375f8ae4: e1a03005     	mov	r3, r5
375f8ae8: e58d7010     	str	r7, [sp, #0x10]
375f8aec: e28d70c0     	add	r7, sp, #192
375f8af0: e58dc004     	str	r12, [sp, #0x4]
375f8af4: e58d7000     	str	r7, [sp]
375f8af8: e58db008     	str	r11, [sp, #0x8]
375f8afc: e58db00c     	str	r11, [sp, #0xc]
375f8b00: ebfff9a9     	bl	0x375f71ac <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x195c
375f8b04: e1a00009     	mov	r0, r9
375f8b08: ebfff9b9     	bl	0x375f71f4 <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x191c
375f8b0c: e5958008     	ldr	r8, [r5, #0x8]
375f8b10: e59f1b20     	ldr	r1, [pc, #0xb20]        @ 0x375f9638 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf4c> ; lit@0x375f9638 =0x2b8
375f8b14: e288a014     	add	r10, r8, #20
375f8b18: e598000c     	ldr	r0, [r8, #0xc] ; [r8+0xc] 0x3760c7b8 SYM _ITM_deregisterTMCloneTable
375f8b1c: e794c001     	ldr	r12, [r4, r1] ; [r4+0x2b8] 0x3760c848 SYM _ZZN11QMetaTypeIdIN20ClientIdentification8ClientIdEE14qt_metatype_idEvE11metatyp
375f8b20: e58d0024     	str	r0, [sp, #0x24]
375f8b24: e58dc01c     	str	r12, [sp, #0x1c]
375f8b28: e59c1000     	ldr	r1, [r12] ; [r12+0x0] 0x3760c848 SYM _ZZN11QMetaTypeIdIN20ClientIdentification8ClientIdEE14qt_metatype_idEvE11metatyp
375f8b2c: f57ff05f     	dmb	sy
375f8b30: e3510000     	cmp	r1, #0
375f8b34: 0a000183     	beq	0x375f9148 <_ZN18HMIMasterClientLib16connectToServiceEv+0xa5c> @ imm = #0x60c
375f8b38: e28d90c8     	add	r9, sp, #200
375f8b3c: e1a0200a     	mov	r2, r10
375f8b40: e3a03000     	mov	r3, #0
375f8b44: e1a00009     	mov	r0, r9
375f8b48: ebfffae7     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x1464
375f8b4c: e59da0d0     	ldr	r10, [sp, #0xd0]
375f8b50: e3a03000     	mov	r3, #0
375f8b54: e59d2130     	ldr	r2, [sp, #0x130]
375f8b58: eddd0b32     	vldr	d16, [sp, #200]
375f8b5c: e5ddb0d3     	ldrb	r11, [sp, #0xd3]
375f8b60: edcd0b4a     	vstr	d16, [sp, #296]
375f8b64: e7dd201a     	bfi	r2, r10, #0, #30
375f8b68: e59feacc     	ldr	lr, [pc, #0xacc]        @ 0x375f963c <_ZN18HMIMasterClientLib16connectToServiceEv+0xf50> ; lit@0x375f963c =0x364
375f8b6c: e7dda013     	bfi	r10, r3, #0, #30
375f8b70: e7e0735b     	ubfx	r7, r11, #0x6, #0x1
375f8b74: e1a00c22     	lsr	r0, r2, #24
375f8b78: e1a013ab     	lsr	r1, r11, #7
375f8b7c: e7e58c5a     	ubfx	r8, r10, #0x18, #0x6
375f8b80: e7c60317     	bfi	r0, r7, #6, #1
375f8b84: e58da0d0     	str	r10, [sp, #0xd0]
375f8b88: e7c70391     	bfi	r0, r1, #7, #1
375f8b8c: e58d2130     	str	r2, [sp, #0x130]
375f8b90: e388c080     	orr	r12, r8, #128
375f8b94: e5cd0133     	strb	r0, [sp, #0x133]
375f8b98: e5cdc0d3     	strb	r12, [sp, #0xd3]
375f8b9c: e58d30c8     	str	r3, [sp, #0xc8]
375f8ba0: e59faa98     	ldr	r10, [pc, #0xa98]       @ 0x375f9640 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf54> ; lit@0x375f9640 =0x22c
375f8ba4: e794300e     	ldr	r3, [r4, lr] ; [r4+0x364] 0x3760c8f4 SYM _ZN9QListData11shared_nullE
375f8ba8: e58d302c     	str	r3, [sp, #0x2c]
375f8bac: e58d3074     	str	r3, [sp, #0x74]
375f8bb0: e794200a     	ldr	r2, [r4, r10] ; [r4+0x22c] 0x3760c7bc SYM _ZZN11QMetaTypeIdI12QDBusVariantE14qt_metatype_idEvE11metatype_id
375f8bb4: e58d2018     	str	r2, [sp, #0x18]
375f8bb8: e5921000     	ldr	r1, [r2] ; [r2+0x0] 0x3760c7bc SYM _ZZN11QMetaTypeIdI12QDBusVariantE14qt_metatype_idEvE11metatype_id
375f8bbc: f57ff05f     	dmb	sy
375f8bc0: e3510000     	cmp	r1, #0
375f8bc4: 0a00013c     	beq	0x375f90bc <_ZN18HMIMasterClientLib16connectToServiceEv+0x9d0> @ imm = #0x4f0
375f8bc8: e28d70e8     	add	r7, sp, #232
375f8bcc: e1a02006     	mov	r2, r6
375f8bd0: e3a03000     	mov	r3, #0
375f8bd4: e1a00007     	mov	r0, r7
375f8bd8: ebfffac3     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x14f4
375f8bdc: e28d8074     	add	r8, sp, #116
375f8be0: e1a01007     	mov	r1, r7
375f8be4: e1a00008     	mov	r0, r8
375f8be8: ebfffa0e     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x17c8
375f8bec: e1a00007     	mov	r0, r7
375f8bf0: e28da078     	add	r10, sp, #120
375f8bf4: ebfff9e7     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x1864
375f8bf8: e59fca44     	ldr	r12, [pc, #0xa44]       @ 0x375f9644 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf58> ; lit@0x375f9644 =0x278
375f8bfc: e28dbf46     	add	r11, sp, #280
375f8c00: e59d1024     	ldr	r1, [sp, #0x24]
375f8c04: e3a02000     	mov	r2, #0
375f8c08: e1a0000a     	mov	r0, r10
375f8c0c: e794c00c     	ldr	r12, [r4, r12] ; [r4+0x278] 0x3760c808 SYM _ZZZN17ClientBrokerProxy14allocateBrokerERK12QDBusVariantENKUlvE_clEvE15qstring_
375f8c10: e1a0300b     	mov	r3, r11
375f8c14: e58d8000     	str	r8, [sp]
375f8c18: e58dc118     	str	r12, [sp, #0x118]
375f8c1c: ebfffaac     	bl	0x375f76d4 <_ZN22QDBusAbstractInterface20callWithArgumentListEN5QDBus8CallModeERK7QStringRK5QListI8QVariantE@plt> @ imm = #-0x1550
375f8c20: e1a0000a     	mov	r0, r10
375f8c24: ebfffa53     	bl	0x375f7578 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x16b4
375f8c28: e59d0118     	ldr	r0, [sp, #0x118]
375f8c2c: e5902000     	ldr	r2, [r0] ; [r0+0x0] 0x375f9640 =0x22c
375f8c30: e3520000     	cmp	r2, #0
375f8c34: 0a0000c0     	beq	0x375f8f3c <_ZN18HMIMasterClientLib16connectToServiceEv+0x850> @ imm = #0x300
375f8c38: e3720001     	cmn	r2, #1
375f8c3c: 0a000006     	beq	0x375f8c5c <_ZN18HMIMasterClientLib16connectToServiceEv+0x570> @ imm = #0x18
375f8c40: e190ef9f     	ldrex	lr, [r0]
375f8c44: e24ee001     	sub	lr, lr, #1
375f8c48: e1802f9e     	strex	r2, lr, [r0]
375f8c4c: e3320000     	teq	r2, #0
375f8c50: 1afffffa     	bne	0x375f8c40 <_ZN18HMIMasterClientLib16connectToServiceEv+0x554> @ imm = #-0x18
375f8c54: e35e0000     	cmp	lr, #0
375f8c58: 0a0000b6     	beq	0x375f8f38 <_ZN18HMIMasterClientLib16connectToServiceEv+0x84c> @ imm = #0x2d8
375f8c5c: e1a00008     	mov	r0, r8
375f8c60: ebfffa08     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x17e0
375f8c64: e1a00006     	mov	r0, r6
375f8c68: ebfff9ca     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x18d8
375f8c6c: e1a00009     	mov	r0, r9
375f8c70: ebfff9c8     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x18e0
375f8c74: e5959008     	ldr	r9, [r5, #0x8]
375f8c78: e59d801c     	ldr	r8, [sp, #0x1c]
375f8c7c: e289a014     	add	r10, r9, #20
375f8c80: e599300c     	ldr	r3, [r9, #0xc]
375f8c84: e5981000     	ldr	r1, [r8]
375f8c88: e58d3024     	str	r3, [sp, #0x24]
375f8c8c: f57ff05f     	dmb	sy
375f8c90: e3510000     	cmp	r1, #0
375f8c94: 0a0000e5     	beq	0x375f9030 <_ZN18HMIMasterClientLib16connectToServiceEv+0x944> @ imm = #0x394
375f8c98: e28d90d8     	add	r9, sp, #216
375f8c9c: e1a0200a     	mov	r2, r10
375f8ca0: e3a03000     	mov	r3, #0
375f8ca4: e1a00009     	mov	r0, r9
375f8ca8: ebfffa8f     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x15c4
375f8cac: e59da0e0     	ldr	r10, [sp, #0xe0]
375f8cb0: e28d105c     	add	r1, sp, #92
375f8cb4: e59dc0f0     	ldr	r12, [sp, #0xf0]
375f8cb8: e5dd30e3     	ldrb	r3, [sp, #0xe3]
375f8cbc: e7ddc01a     	bfi	r12, r10, #0, #30
375f8cc0: e58dc0f0     	str	r12, [sp, #0xf0]
375f8cc4: e7e08353     	ubfx	r8, r3, #0x6, #0x1
375f8cc8: e5955008     	ldr	r5, [r5, #0x8]
375f8ccc: e1a00c2c     	lsr	r0, r12, #24
375f8cd0: e1a0e3a3     	lsr	lr, r3, #7
375f8cd4: e3a0c000     	mov	r12, #0
375f8cd8: e1cd2dd8     	ldrd	r2, r3, [sp, #216]
375f8cdc: e7dda01c     	bfi	r10, r12, #0, #30
375f8ce0: e7c60318     	bfi	r0, r8, #6, #1
375f8ce4: e58da0e0     	str	r10, [sp, #0xe0]
375f8ce8: e7e5ac5a     	ubfx	r10, r10, #0x18, #0x6
375f8cec: e7c7039e     	bfi	r0, lr, #7, #1
375f8cf0: e58d101c     	str	r1, [sp, #0x1c]
375f8cf4: e5cd00f3     	strb	r0, [sp, #0xf3]
375f8cf8: e38a1080     	orr	r1, r10, #128
375f8cfc: e28d005c     	add	r0, sp, #92
375f8d00: e5cd10e3     	strb	r1, [sp, #0xe3]
375f8d04: e28d104c     	add	r1, sp, #76
375f8d08: e2858010     	add	r8, r5, #16
375f8d0c: e58dc0d8     	str	r12, [sp, #0xd8]
375f8d10: e1cd2ef8     	strd	r2, r3, [sp, #232]
375f8d14: ebfff975     	bl	0x375f72f0 <_ZNK15QDBusConnection11baseServiceEv@plt> @ imm = #-0x1a2c
375f8d18: e59d302c     	ldr	r3, [sp, #0x2c]
375f8d1c: e3a05000     	mov	r5, #0
375f8d20: e59d0018     	ldr	r0, [sp, #0x18]
375f8d24: e5cd504b     	strb	r5, [sp, #0x4b]
375f8d28: e58d3084     	str	r3, [sp, #0x84]
375f8d2c: e5901000     	ldr	r1, [r0]
375f8d30: f57ff05f     	dmb	sy
375f8d34: e3510000     	cmp	r1, #0
375f8d38: 0a000099     	beq	0x375f8fa4 <_ZN18HMIMasterClientLib16connectToServiceEv+0x8b8> @ imm = #0x264
375f8d3c: e1a00006     	mov	r0, r6
375f8d40: e1a02007     	mov	r2, r7
375f8d44: e3a03000     	mov	r3, #0
375f8d48: ebfffa67     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x1664
375f8d4c: e28d5084     	add	r5, sp, #132
375f8d50: e1a01006     	mov	r1, r6
375f8d54: e1a00005     	mov	r0, r5
375f8d58: ebfff9b2     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x1938
375f8d5c: e1a0000b     	mov	r0, r11
375f8d60: e1a02008     	mov	r2, r8
375f8d64: e3a0100a     	mov	r1, #10
375f8d68: e3a03000     	mov	r3, #0
375f8d6c: ebfffa5e     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x1688
375f8d70: e1a00005     	mov	r0, r5
375f8d74: e1a0100b     	mov	r1, r11
375f8d78: ebfff9aa     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x1958
375f8d7c: e28d8f42     	add	r8, sp, #264
375f8d80: e3a0100a     	mov	r1, #10
375f8d84: e28d205c     	add	r2, sp, #92
375f8d88: e3a03000     	mov	r3, #0
375f8d8c: e1a00008     	mov	r0, r8
375f8d90: ebfffa55     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x16ac
375f8d94: e1a00005     	mov	r0, r5
375f8d98: e1a01008     	mov	r1, r8
375f8d9c: ebfff9a1     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x197c
375f8da0: e28da0f8     	add	r10, sp, #248
375f8da4: e3a01001     	mov	r1, #1
375f8da8: e28d204b     	add	r2, sp, #75
375f8dac: e3a03000     	mov	r3, #0
375f8db0: e1a0000a     	mov	r0, r10
375f8db4: ebfffa4c     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x16d0
375f8db8: e1a00005     	mov	r0, r5
375f8dbc: e1a0100a     	mov	r1, r10
375f8dc0: ebfff998     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x19a0
375f8dc4: e1a0000a     	mov	r0, r10
375f8dc8: ebfff972     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x1a38
375f8dcc: e1a00008     	mov	r0, r8
375f8dd0: ebfff970     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x1a40
375f8dd4: e1a0000b     	mov	r0, r11
375f8dd8: e59fb868     	ldr	r11, [pc, #0x868]       @ 0x375f9648 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf5c> ; lit@0x375f9648 =0x26c
375f8ddc: ebfff96d     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x1a4c
375f8de0: e1a00006     	mov	r0, r6
375f8de4: e28d8088     	add	r8, sp, #136
375f8de8: ebfff96a     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x1a58
375f8dec: e59d1024     	ldr	r1, [sp, #0x24]
375f8df0: e794400b     	ldr	r4, [r4, r11] ; [r4+0x26c] 0x3760c7fc SYM _ZZZN17ClientBrokerProxy15sltStartSessionERK12QDBusVariantRK7QStringS5_bENKUlvE_
375f8df4: e3a02000     	mov	r2, #0
375f8df8: e1a03006     	mov	r3, r6
375f8dfc: e1a00008     	mov	r0, r8
375f8e00: e58d5000     	str	r5, [sp]
375f8e04: e58d4128     	str	r4, [sp, #0x128]
375f8e08: ebfffa31     	bl	0x375f76d4 <_ZN22QDBusAbstractInterface20callWithArgumentListEN5QDBus8CallModeERK7QStringRK5QListI8QVariantE@plt> @ imm = #-0x173c
375f8e0c: e1a00008     	mov	r0, r8
375f8e10: ebfff9d8     	bl	0x375f7578 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x18a0
375f8e14: e59d0128     	ldr	r0, [sp, #0x128]
375f8e18: e5906000     	ldr	r6, [r0] ; [r0+0x0] 0x3760c89c SYM __stack_chk_guard
375f8e1c: e3560000     	cmp	r6, #0
375f8e20: 1a000054     	bne	0x375f8f78 <_ZN18HMIMasterClientLib16connectToServiceEv+0x88c> @ imm = #0x150
375f8e24: e3a01002     	mov	r1, #2
375f8e28: e3a02004     	mov	r2, #4
375f8e2c: ebfff9a4     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1970
375f8e30: e1a00005     	mov	r0, r5
375f8e34: ebfff993     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x19b4
375f8e38: e59d005c     	ldr	r0, [sp, #0x5c]
375f8e3c: e5903000     	ldr	r3, [r0]
375f8e40: e3530000     	cmp	r3, #0
375f8e44: 1a000040     	bne	0x375f8f4c <_ZN18HMIMasterClientLib16connectToServiceEv+0x860> @ imm = #0x100
375f8e48: e3a01002     	mov	r1, #2
375f8e4c: e3a02004     	mov	r2, #4
375f8e50: ebfff99b     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1994
375f8e54: e1a00007     	mov	r0, r7
375f8e58: ebfff94e     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x1ac8
375f8e5c: e1a00009     	mov	r0, r9
375f8e60: ebfff94c     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x1ad0
375f8e64: e28d004c     	add	r0, sp, #76
375f8e68: ebfff9f2     	bl	0x375f7638 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x1838
375f8e6c: e59d9028     	ldr	r9, [sp, #0x28]
375f8e70: e59d739c     	ldr	r7, [sp, #0x39c]
375f8e74: e5992000     	ldr	r2, [r9]
375f8e78: e1570002     	cmp	r7, r2
375f8e7c: 1a000139     	bne	0x375f9368 <_ZN18HMIMasterClientLib16connectToServiceEv+0xc7c> @ imm = #0x4e4
375f8e80: e28ddfe9     	add	sp, sp, #932
375f8e84: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
375f8e88: e37a0001     	cmn	r10, #1
375f8e8c: 0afffe4b     	beq	0x375f87c0 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd4> @ imm = #-0x6d4
375f8e90: e1903f9f     	ldrex	r3, [r0]
375f8e94: e2433001     	sub	r3, r3, #1
375f8e98: e1802f93     	strex	r2, r3, [r0]
375f8e9c: e3320000     	teq	r2, #0
375f8ea0: 1afffffa     	bne	0x375f8e90 <_ZN18HMIMasterClientLib16connectToServiceEv+0x7a4> @ imm = #-0x18
375f8ea4: e3530000     	cmp	r3, #0
375f8ea8: 1afffe44     	bne	0x375f87c0 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd4> @ imm = #-0x6f0
375f8eac: e59d0064     	ldr	r0, [sp, #0x64]
375f8eb0: eafffe3f     	b	0x375f87b4 <_ZN18HMIMasterClientLib16connectToServiceEv+0xc8> @ imm = #-0x704
375f8eb4: e3770001     	cmn	r7, #1
375f8eb8: 0afffe9d     	beq	0x375f8934 <_ZN18HMIMasterClientLib16connectToServiceEv+0x248> @ imm = #-0x58c
375f8ebc: e190af9f     	ldrex	r10, [r0]
375f8ec0: e24aa001     	sub	r10, r10, #1
375f8ec4: e1802f9a     	strex	r2, r10, [r0]
375f8ec8: e3320000     	teq	r2, #0
375f8ecc: 1afffffa     	bne	0x375f8ebc <_ZN18HMIMasterClientLib16connectToServiceEv+0x7d0> @ imm = #-0x18
375f8ed0: e35a0000     	cmp	r10, #0
375f8ed4: 1afffe96     	bne	0x375f8934 <_ZN18HMIMasterClientLib16connectToServiceEv+0x248> @ imm = #-0x5a8
375f8ed8: e59d0128     	ldr	r0, [sp, #0x128]
375f8edc: eafffe91     	b	0x375f8928 <_ZN18HMIMasterClientLib16connectToServiceEv+0x23c> @ imm = #-0x5bc
375f8ee0: e37b0001     	cmn	r11, #1
375f8ee4: 0afffe7e     	beq	0x375f88e4 <_ZN18HMIMasterClientLib16connectToServiceEv+0x1f8> @ imm = #-0x608
375f8ee8: e1903f9f     	ldrex	r3, [r0]
375f8eec: e2433001     	sub	r3, r3, #1
375f8ef0: e1802f93     	strex	r2, r3, [r0]
375f8ef4: e3320000     	teq	r2, #0
375f8ef8: 1afffffa     	bne	0x375f8ee8 <_ZN18HMIMasterClientLib16connectToServiceEv+0x7fc> @ imm = #-0x18
375f8efc: e3530000     	cmp	r3, #0
375f8f00: 1afffe77     	bne	0x375f88e4 <_ZN18HMIMasterClientLib16connectToServiceEv+0x1f8> @ imm = #-0x624
375f8f04: e59d006c     	ldr	r0, [sp, #0x6c]
375f8f08: eafffe72     	b	0x375f88d8 <_ZN18HMIMasterClientLib16connectToServiceEv+0x1ec> @ imm = #-0x638
375f8f0c: e3770001     	cmn	r7, #1
375f8f10: 0afffe40     	beq	0x375f8818 <_ZN18HMIMasterClientLib16connectToServiceEv+0x12c> @ imm = #-0x700
375f8f14: e190ef9f     	ldrex	lr, [r0]
375f8f18: e24ee001     	sub	lr, lr, #1
375f8f1c: e1802f9e     	strex	r2, lr, [r0]
375f8f20: e3320000     	teq	r2, #0
375f8f24: 1afffffa     	bne	0x375f8f14 <_ZN18HMIMasterClientLib16connectToServiceEv+0x828> @ imm = #-0x18
375f8f28: e35e0000     	cmp	lr, #0
375f8f2c: 1afffe39     	bne	0x375f8818 <_ZN18HMIMasterClientLib16connectToServiceEv+0x12c> @ imm = #-0x71c
375f8f30: e59d0128     	ldr	r0, [sp, #0x128]
375f8f34: eafffe34     	b	0x375f880c <_ZN18HMIMasterClientLib16connectToServiceEv+0x120> @ imm = #-0x730
375f8f38: e59d0118     	ldr	r0, [sp, #0x118]
375f8f3c: e3a01002     	mov	r1, #2
375f8f40: e3a02004     	mov	r2, #4
375f8f44: ebfff95e     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1a88
375f8f48: eaffff43     	b	0x375f8c5c <_ZN18HMIMasterClientLib16connectToServiceEv+0x570> @ imm = #-0x2f4
375f8f4c: e3730001     	cmn	r3, #1
375f8f50: 0affffbf     	beq	0x375f8e54 <_ZN18HMIMasterClientLib16connectToServiceEv+0x768> @ imm = #-0x104
375f8f54: e190cf9f     	ldrex	r12, [r0]
375f8f58: e24cc001     	sub	r12, r12, #1
375f8f5c: e1802f9c     	strex	r2, r12, [r0]
375f8f60: e3320000     	teq	r2, #0
375f8f64: 1afffffa     	bne	0x375f8f54 <_ZN18HMIMasterClientLib16connectToServiceEv+0x868> @ imm = #-0x18
375f8f68: e35c0000     	cmp	r12, #0
375f8f6c: 1affffb8     	bne	0x375f8e54 <_ZN18HMIMasterClientLib16connectToServiceEv+0x768> @ imm = #-0x120
375f8f70: e59d005c     	ldr	r0, [sp, #0x5c]
375f8f74: eaffffb3     	b	0x375f8e48 <_ZN18HMIMasterClientLib16connectToServiceEv+0x75c> @ imm = #-0x134
375f8f78: e3760001     	cmn	r6, #1
375f8f7c: 0affffab     	beq	0x375f8e30 <_ZN18HMIMasterClientLib16connectToServiceEv+0x744> @ imm = #-0x154
375f8f80: e190af9f     	ldrex	r10, [r0]
375f8f84: e24aa001     	sub	r10, r10, #1
375f8f88: e1802f9a     	strex	r2, r10, [r0]
375f8f8c: e3320000     	teq	r2, #0
375f8f90: 1afffffa     	bne	0x375f8f80 <_ZN18HMIMasterClientLib16connectToServiceEv+0x894> @ imm = #-0x18
375f8f94: e35a0000     	cmp	r10, #0
375f8f98: 1affffa4     	bne	0x375f8e30 <_ZN18HMIMasterClientLib16connectToServiceEv+0x744> @ imm = #-0x170
375f8f9c: e59d0128     	ldr	r0, [sp, #0x128]
375f8fa0: eaffff9f     	b	0x375f8e24 <_ZN18HMIMasterClientLib16connectToServiceEv+0x738> @ imm = #-0x184
375f8fa4: e28d508c     	add	r5, sp, #140
375f8fa8: e59fe69c     	ldr	lr, [pc, #0x69c]        @ 0x375f964c <_ZN18HMIMasterClientLib16connectToServiceEv+0xf60> ; lit@0x375f964c =0x93c8
375f8fac: e1a00005     	mov	r0, r5
375f8fb0: e08f100e     	add	r1, pc, lr
375f8fb4: ebfff960     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x1a80
375f8fb8: e59fa690     	ldr	r10, [pc, #0x690]       @ 0x375f9650 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf64> ; lit@0x375f9650 =0x380
375f8fbc: e3003103     	movw	r3, #0x103
375f8fc0: e59f268c     	ldr	r2, [pc, #0x68c]        @ 0x375f9654 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf68> ; lit@0x375f9654 =0x350
375f8fc4: e3a0c000     	mov	r12, #0
375f8fc8: e1a00005     	mov	r0, r5
375f8fcc: e794100a     	ldr	r1, [r4, r10]
375f8fd0: e7942002     	ldr	r2, [r4, r2]
375f8fd4: e58d3000     	str	r3, [sp]
375f8fd8: e3a03010     	mov	r3, #16
375f8fdc: e58dc004     	str	r12, [sp, #0x4]
375f8fe0: ebfff9d0     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x18c0
375f8fe4: e1a05000     	mov	r5, r0
375f8fe8: e59d008c     	ldr	r0, [sp, #0x8c]
375f8fec: e5901000     	ldr	r1, [r0]
375f8ff0: e3510000     	cmp	r1, #0
375f8ff4: 0a000077     	beq	0x375f91d8 <_ZN18HMIMasterClientLib16connectToServiceEv+0xaec> @ imm = #0x1dc
375f8ff8: e3710001     	cmn	r1, #1
375f8ffc: 0a000006     	beq	0x375f901c <_ZN18HMIMasterClientLib16connectToServiceEv+0x930> @ imm = #0x18
375f9000: e190ef9f     	ldrex	lr, [r0]
375f9004: e24ee001     	sub	lr, lr, #1
375f9008: e1801f9e     	strex	r1, lr, [r0]
375f900c: e3310000     	teq	r1, #0
375f9010: 1afffffa     	bne	0x375f9000 <_ZN18HMIMasterClientLib16connectToServiceEv+0x914> @ imm = #-0x18
375f9014: e35e0000     	cmp	lr, #0
375f9018: 0a00006d     	beq	0x375f91d4 <_ZN18HMIMasterClientLib16connectToServiceEv+0xae8> @ imm = #0x1b4
375f901c: f57ff05f     	dmb	sy
375f9020: e59d0018     	ldr	r0, [sp, #0x18]
375f9024: e1a01005     	mov	r1, r5
375f9028: e5805000     	str	r5, [r0]
375f902c: eaffff42     	b	0x375f8d3c <_ZN18HMIMasterClientLib16connectToServiceEv+0x650> @ imm = #-0x2f8
375f9030: e28d9080     	add	r9, sp, #128
375f9034: e59f161c     	ldr	r1, [pc, #0x61c]        @ 0x375f9658 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf6c> ; lit@0x375f9658 =0x935c
375f9038: e1a00009     	mov	r0, r9
375f903c: e08f1001     	add	r1, pc, r1
375f9040: ebfff93d     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x1b0c
375f9044: e59fe610     	ldr	lr, [pc, #0x610]        @ 0x375f965c <_ZN18HMIMasterClientLib16connectToServiceEv+0xf70> ; lit@0x375f965c =0x354
375f9048: e3008103     	movw	r8, #0x103
375f904c: e59f260c     	ldr	r2, [pc, #0x60c]        @ 0x375f9660 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf74> ; lit@0x375f9660 =0x2bc
375f9050: e3a0c000     	mov	r12, #0
375f9054: e1a00009     	mov	r0, r9
375f9058: e3a03004     	mov	r3, #4
375f905c: e794100e     	ldr	r1, [r4, lr]
375f9060: e7942002     	ldr	r2, [r4, r2]
375f9064: e58d8000     	str	r8, [sp]
375f9068: e58dc004     	str	r12, [sp, #0x4]
375f906c: ebfff9ad     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x194c
375f9070: e1a09000     	mov	r9, r0
375f9074: e59d0080     	ldr	r0, [sp, #0x80]
375f9078: e5903000     	ldr	r3, [r0]
375f907c: e3530000     	cmp	r3, #0
375f9080: 0a000059     	beq	0x375f91ec <_ZN18HMIMasterClientLib16connectToServiceEv+0xb00> @ imm = #0x164
375f9084: e3730001     	cmn	r3, #1
375f9088: 0a000006     	beq	0x375f90a8 <_ZN18HMIMasterClientLib16connectToServiceEv+0x9bc> @ imm = #0x18
375f908c: e190ef9f     	ldrex	lr, [r0]
375f9090: e24ee001     	sub	lr, lr, #1
375f9094: e1801f9e     	strex	r1, lr, [r0]
375f9098: e3310000     	teq	r1, #0
375f909c: 1afffffa     	bne	0x375f908c <_ZN18HMIMasterClientLib16connectToServiceEv+0x9a0> @ imm = #-0x18
375f90a0: e35e0000     	cmp	lr, #0
375f90a4: 0a00004f     	beq	0x375f91e8 <_ZN18HMIMasterClientLib16connectToServiceEv+0xafc> @ imm = #0x13c
375f90a8: f57ff05f     	dmb	sy
375f90ac: e59d001c     	ldr	r0, [sp, #0x1c]
375f90b0: e1a01009     	mov	r1, r9
375f90b4: e5809000     	str	r9, [r0]
375f90b8: eafffef6     	b	0x375f8c98 <_ZN18HMIMasterClientLib16connectToServiceEv+0x5ac> @ imm = #-0x428
375f90bc: e28d707c     	add	r7, sp, #124
375f90c0: e59fb59c     	ldr	r11, [pc, #0x59c]       @ 0x375f9664 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf78> ; lit@0x375f9664 =0x92b0
375f90c4: e1a00007     	mov	r0, r7
375f90c8: e08f100b     	add	r1, pc, r11
375f90cc: ebfff91a     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x1b98
375f90d0: e59fe578     	ldr	lr, [pc, #0x578]        @ 0x375f9650 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf64> ; lit@0x375f9650 =0x380
375f90d4: e3008103     	movw	r8, #0x103
375f90d8: e59fa574     	ldr	r10, [pc, #0x574]       @ 0x375f9654 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf68> ; lit@0x375f9654 =0x350
375f90dc: e3a0c000     	mov	r12, #0
375f90e0: e1a00007     	mov	r0, r7
375f90e4: e3a03010     	mov	r3, #16
375f90e8: e794100e     	ldr	r1, [r4, lr]
375f90ec: e794200a     	ldr	r2, [r4, r10]
375f90f0: e58d8000     	str	r8, [sp]
375f90f4: e58dc004     	str	r12, [sp, #0x4]
375f90f8: ebfff98a     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x19d8
375f90fc: e1a07000     	mov	r7, r0
375f9100: e59d007c     	ldr	r0, [sp, #0x7c]
375f9104: e5901000     	ldr	r1, [r0]
375f9108: e3510000     	cmp	r1, #0
375f910c: 0a00003b     	beq	0x375f9200 <_ZN18HMIMasterClientLib16connectToServiceEv+0xb14> @ imm = #0xec
375f9110: e3710001     	cmn	r1, #1
375f9114: 0a000006     	beq	0x375f9134 <_ZN18HMIMasterClientLib16connectToServiceEv+0xa48> @ imm = #0x18
375f9118: e1903f9f     	ldrex	r3, [r0]
375f911c: e2433001     	sub	r3, r3, #1
375f9120: e1801f93     	strex	r1, r3, [r0]
375f9124: e3310000     	teq	r1, #0
375f9128: 1afffffa     	bne	0x375f9118 <_ZN18HMIMasterClientLib16connectToServiceEv+0xa2c> @ imm = #-0x18
375f912c: e3530000     	cmp	r3, #0
375f9130: 0a000031     	beq	0x375f91fc <_ZN18HMIMasterClientLib16connectToServiceEv+0xb10> @ imm = #0xc4
375f9134: f57ff05f     	dmb	sy
375f9138: e59d0018     	ldr	r0, [sp, #0x18]
375f913c: e1a01007     	mov	r1, r7
375f9140: e5807000     	str	r7, [r0]
375f9144: eafffe9f     	b	0x375f8bc8 <_ZN18HMIMasterClientLib16connectToServiceEv+0x4dc> @ imm = #-0x584
375f9148: e28d8070     	add	r8, sp, #112
375f914c: e59fe514     	ldr	lr, [pc, #0x514]        @ 0x375f9668 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf7c> ; lit@0x375f9668 =0x9244
375f9150: e1a00008     	mov	r0, r8
375f9154: e08f100e     	add	r1, pc, lr
375f9158: ebfff8f7     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x1c24
375f915c: e59f94f8     	ldr	r9, [pc, #0x4f8]        @ 0x375f965c <_ZN18HMIMasterClientLib16connectToServiceEv+0xf70> ; lit@0x375f965c =0x354
375f9160: e3003103     	movw	r3, #0x103
375f9164: e59f24f4     	ldr	r2, [pc, #0x4f4]        @ 0x375f9660 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf74> ; lit@0x375f9660 =0x2bc
375f9168: e3a0b000     	mov	r11, #0
375f916c: e1a00008     	mov	r0, r8
375f9170: e7941009     	ldr	r1, [r4, r9]
375f9174: e7942002     	ldr	r2, [r4, r2]
375f9178: e58d3000     	str	r3, [sp]
375f917c: e3a03004     	mov	r3, #4
375f9180: e58db004     	str	r11, [sp, #0x4]
375f9184: ebfff967     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x1a64
375f9188: e1a07000     	mov	r7, r0
375f918c: e59d0070     	ldr	r0, [sp, #0x70]
375f9190: e5901000     	ldr	r1, [r0]
375f9194: e3510000     	cmp	r1, #0
375f9198: 0a00001d     	beq	0x375f9214 <_ZN18HMIMasterClientLib16connectToServiceEv+0xb28> @ imm = #0x74
375f919c: e3710001     	cmn	r1, #1
375f91a0: 0a000006     	beq	0x375f91c0 <_ZN18HMIMasterClientLib16connectToServiceEv+0xad4> @ imm = #0x18
375f91a4: e1908f9f     	ldrex	r8, [r0]
375f91a8: e2488001     	sub	r8, r8, #1
375f91ac: e1801f98     	strex	r1, r8, [r0]
375f91b0: e3310000     	teq	r1, #0
375f91b4: 1afffffa     	bne	0x375f91a4 <_ZN18HMIMasterClientLib16connectToServiceEv+0xab8> @ imm = #-0x18
375f91b8: e3580000     	cmp	r8, #0
375f91bc: 0a000013     	beq	0x375f9210 <_ZN18HMIMasterClientLib16connectToServiceEv+0xb24> @ imm = #0x4c
375f91c0: f57ff05f     	dmb	sy
375f91c4: e59dc01c     	ldr	r12, [sp, #0x1c]
375f91c8: e1a01007     	mov	r1, r7
375f91cc: e58c7000     	str	r7, [r12]
375f91d0: eafffe58     	b	0x375f8b38 <_ZN18HMIMasterClientLib16connectToServiceEv+0x44c> @ imm = #-0x6a0
375f91d4: e59d008c     	ldr	r0, [sp, #0x8c]
375f91d8: e3a01001     	mov	r1, #1
375f91dc: e3a02004     	mov	r2, #4
375f91e0: ebfff8b7     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1d24
375f91e4: eaffff8c     	b	0x375f901c <_ZN18HMIMasterClientLib16connectToServiceEv+0x930> @ imm = #-0x1d0
375f91e8: e59d0080     	ldr	r0, [sp, #0x80]
375f91ec: e3a01001     	mov	r1, #1
375f91f0: e3a02004     	mov	r2, #4
375f91f4: ebfff8b2     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1d38
375f91f8: eaffffaa     	b	0x375f90a8 <_ZN18HMIMasterClientLib16connectToServiceEv+0x9bc> @ imm = #-0x158
375f91fc: e59d007c     	ldr	r0, [sp, #0x7c]
375f9200: e3a01001     	mov	r1, #1
375f9204: e3a02004     	mov	r2, #4
375f9208: ebfff8ad     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1d4c
375f920c: eaffffc8     	b	0x375f9134 <_ZN18HMIMasterClientLib16connectToServiceEv+0xa48> @ imm = #-0xe0
375f9210: e59d0070     	ldr	r0, [sp, #0x70]
375f9214: e3a01001     	mov	r1, #1
375f9218: e3a02004     	mov	r2, #4
375f921c: ebfff8a8     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1d60
375f9220: eaffffe6     	b	0x375f91c0 <_ZN18HMIMasterClientLib16connectToServiceEv+0xad4> @ imm = #-0x68
375f9224: ebfff879     	bl	0x375f7410 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x1e1c
375f9228: e59f243c     	ldr	r2, [pc, #0x43c]        @ 0x375f966c <_ZN18HMIMasterClientLib16connectToServiceEv+0xf80> ; lit@0x375f966c =0x9184
375f922c: e1a09000     	mov	r9, r0
375f9230: e3a01004     	mov	r1, #4
375f9234: e08f0002     	add	r0, pc, r2
375f9238: ebfff83e     	bl	0x375f7338 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x1f08
375f923c: e28d7e2d     	add	r7, sp, #720
375f9240: e58d0128     	str	r0, [sp, #0x128]
375f9244: e1a01009     	mov	r1, r9
375f9248: e1a02006     	mov	r2, r6
375f924c: e1a00007     	mov	r0, r7
375f9250: e3a03002     	mov	r3, #2
375f9254: ebfff88e     	bl	0x375f7494 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x1dc8
375f9258: e59fc410     	ldr	r12, [pc, #0x410]       @ 0x375f9670 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf84> ; lit@0x375f9670 =0x9160
375f925c: e1a00007     	mov	r0, r7
375f9260: e08f100c     	add	r1, pc, r12
375f9264: ebfff815     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x1fac
375f9268: e5955008     	ldr	r5, [r5, #0x8]
375f926c: e28da094     	add	r10, sp, #148
375f9270: e1a0b000     	mov	r11, r0
375f9274: e2851010     	add	r1, r5, #16
375f9278: e1a0000a     	mov	r0, r10
375f927c: ebfff7f4     	bl	0x375f7254 <_ZN7QString13toUtf8_helperERKS_@plt> @ imm = #-0x2030
375f9280: e59de094     	ldr	lr, [sp, #0x94]
375f9284: e28d9090     	add	r9, sp, #144
375f9288: e28d3048     	add	r3, sp, #72
375f928c: e1a00009     	mov	r0, r9
375f9290: e59e100c     	ldr	r1, [lr, #0xc] ; [r14+0xc] 0x375f9674 =0x91e4
375f9294: e59e2004     	ldr	r2, [lr, #0x4] ; [r14+0x4] 0x375f966c =0x9184
375f9298: e08e1001     	add	r1, lr, r1
375f929c: ebfff816     	bl	0x375f72fc <_ZNSsC1EPKcjRKSaIcE@plt> @ imm = #-0x1fa8
375f92a0: e59d0094     	ldr	r0, [sp, #0x94]
375f92a4: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x375f965c =0x354
375f92a8: e3530000     	cmp	r3, #0
375f92ac: 1a000017     	bne	0x375f9310 <_ZN18HMIMasterClientLib16connectToServiceEv+0xc24> @ imm = #0x5c
375f92b0: e3a01001     	mov	r1, #1
375f92b4: e3a02004     	mov	r2, #4
375f92b8: ebfff881     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1dfc
375f92bc: e1a01009     	mov	r1, r9
375f92c0: e1a0000b     	mov	r0, r11
375f92c4: ebfff8c0     	bl	0x375f75cc <_ZN6logger9LogBufferlsERKSs@plt> @ imm = #-0x1d00
375f92c8: e59dc090     	ldr	r12, [sp, #0x90]
375f92cc: e24c000c     	sub	r0, r12, #12
375f92d0: e1500008     	cmp	r0, r8
375f92d4: 1a000046     	bne	0x375f93f4 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd08> @ imm = #0x118
375f92d8: e1a0000b     	mov	r0, r11
375f92dc: e59fb390     	ldr	r11, [pc, #0x390]       @ 0x375f9674 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf88> ; lit@0x375f9674 =0x91e4
375f92e0: e08f100b     	add	r1, pc, r11
375f92e4: ebfff7f5     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x202c
375f92e8: e1a00007     	mov	r0, r7
375f92ec: ebfff8e9     	bl	0x375f7698 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1c5c
375f92f0: e59d0128     	ldr	r0, [sp, #0x128]
375f92f4: e5906000     	ldr	r6, [r0] ; [r0+0x0] 0x376023c0 "HMCL"
375f92f8: e3560000     	cmp	r6, #0
375f92fc: 1a00000e     	bne	0x375f933c <_ZN18HMIMasterClientLib16connectToServiceEv+0xc50> @ imm = #0x38
375f9300: e3a01002     	mov	r1, #2
375f9304: e3a02004     	mov	r2, #4
375f9308: ebfff86d     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1e4c
375f930c: eafffed4     	b	0x375f8e64 <_ZN18HMIMasterClientLib16connectToServiceEv+0x778> @ imm = #-0x4b0
375f9310: e3730001     	cmn	r3, #1
375f9314: 0affffe8     	beq	0x375f92bc <_ZN18HMIMasterClientLib16connectToServiceEv+0xbd0> @ imm = #-0x60
375f9318: e190af9f     	ldrex	r10, [r0]
375f931c: e24aa001     	sub	r10, r10, #1
375f9320: e1802f9a     	strex	r2, r10, [r0]
375f9324: e3320000     	teq	r2, #0
375f9328: 1afffffa     	bne	0x375f9318 <_ZN18HMIMasterClientLib16connectToServiceEv+0xc2c> @ imm = #-0x18
375f932c: e35a0000     	cmp	r10, #0
375f9330: 1affffe1     	bne	0x375f92bc <_ZN18HMIMasterClientLib16connectToServiceEv+0xbd0> @ imm = #-0x7c
375f9334: e59d0094     	ldr	r0, [sp, #0x94]
375f9338: eaffffdc     	b	0x375f92b0 <_ZN18HMIMasterClientLib16connectToServiceEv+0xbc4> @ imm = #-0x90
375f933c: e3760001     	cmn	r6, #1
375f9340: 0afffec7     	beq	0x375f8e64 <_ZN18HMIMasterClientLib16connectToServiceEv+0x778> @ imm = #-0x4e4
375f9344: e1907f9f     	ldrex	r7, [r0]
375f9348: e2477001     	sub	r7, r7, #1
375f934c: e1802f97     	strex	r2, r7, [r0]
375f9350: e3320000     	teq	r2, #0
375f9354: 1afffffa     	bne	0x375f9344 <_ZN18HMIMasterClientLib16connectToServiceEv+0xc58> @ imm = #-0x18
375f9358: e3570000     	cmp	r7, #0
375f935c: 1afffec0     	bne	0x375f8e64 <_ZN18HMIMasterClientLib16connectToServiceEv+0x778> @ imm = #-0x500
375f9360: e59d0128     	ldr	r0, [sp, #0x128]
375f9364: eaffffe5     	b	0x375f9300 <_ZN18HMIMasterClientLib16connectToServiceEv+0xc14> @ imm = #-0x6c
375f9368: ebfff7c8     	bl	0x375f7290 <__stack_chk_fail@plt> @ imm = #-0x20e0
375f936c: e59fc304     	ldr	r12, [pc, #0x304]       @ 0x375f9678 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf8c> ; lit@0x375f9678 =0x2f4
375f9370: e280e008     	add	lr, r0, #8
375f9374: e794100c     	ldr	r1, [r4, r12]
375f9378: e3510000     	cmp	r1, #0
375f937c: 0a00002d     	beq	0x375f9438 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd4c> @ imm = #0xb4
375f9380: f57ff05f     	dmb	sy
375f9384: e19e2f9f     	ldrex	r2, [lr]
375f9388: e2429001     	sub	r9, r2, #1
375f938c: e18ecf99     	strex	r12, r9, [lr]
375f9390: e35c0000     	cmp	r12, #0
375f9394: 1afffffa     	bne	0x375f9384 <_ZN18HMIMasterClientLib16connectToServiceEv+0xc98> @ imm = #-0x18
375f9398: f57ff05f     	dmb	sy
375f939c: e3520000     	cmp	r2, #0
375f93a0: cafffd0f     	bgt	0x375f87e4 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf8> @ imm = #-0xbc4
375f93a4: e28d1f46     	add	r1, sp, #280
375f93a8: ebfff890     	bl	0x375f75f0 <_ZNSs4_Rep10_M_destroyERKSaIcE@plt> @ imm = #-0x1dc0
375f93ac: eafffd0c     	b	0x375f87e4 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf8> @ imm = #-0xbd0
375f93b0: e59f12c0     	ldr	r1, [pc, #0x2c0]        @ 0x375f9678 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf8c> ; lit@0x375f9678 =0x2f4
375f93b4: e2802008     	add	r2, r0, #8
375f93b8: e794a001     	ldr	r10, [r4, r1]
375f93bc: e35a0000     	cmp	r10, #0
375f93c0: 0a000082     	beq	0x375f95d0 <_ZN18HMIMasterClientLib16connectToServiceEv+0xee4> @ imm = #0x208
375f93c4: f57ff05f     	dmb	sy
375f93c8: e1923f9f     	ldrex	r3, [r2]
375f93cc: e243e001     	sub	lr, r3, #1
375f93d0: e1821f9e     	strex	r1, lr, [r2]
375f93d4: e3510000     	cmp	r1, #0
375f93d8: 1afffffa     	bne	0x375f93c8 <_ZN18HMIMasterClientLib16connectToServiceEv+0xcdc> @ imm = #-0x18
375f93dc: f57ff05f     	dmb	sy
375f93e0: e3530000     	cmp	r3, #0
375f93e4: cafffd45     	bgt	0x375f8900 <_ZN18HMIMasterClientLib16connectToServiceEv+0x214> @ imm = #-0xaec
375f93e8: e28d1f46     	add	r1, sp, #280
375f93ec: ebfff87f     	bl	0x375f75f0 <_ZNSs4_Rep10_M_destroyERKSaIcE@plt> @ imm = #-0x1e04
375f93f0: eafffd42     	b	0x375f8900 <_ZN18HMIMasterClientLib16connectToServiceEv+0x214> @ imm = #-0xaf8
375f93f4: e59f827c     	ldr	r8, [pc, #0x27c]        @ 0x375f9678 <_ZN18HMIMasterClientLib16connectToServiceEv+0xf8c> ; lit@0x375f9678 =0x2f4
375f93f8: e2802008     	add	r2, r0, #8
375f93fc: e7944008     	ldr	r4, [r4, r8]
375f9400: e3540000     	cmp	r4, #0
375f9404: 0a000010     	beq	0x375f944c <_ZN18HMIMasterClientLib16connectToServiceEv+0xd60> @ imm = #0x40
375f9408: f57ff05f     	dmb	sy
375f940c: e1929f9f     	ldrex	r9, [r2]
375f9410: e2493001     	sub	r3, r9, #1
375f9414: e1821f93     	strex	r1, r3, [r2]
375f9418: e3510000     	cmp	r1, #0
375f941c: 1afffffa     	bne	0x375f940c <_ZN18HMIMasterClientLib16connectToServiceEv+0xd20> @ imm = #-0x18
375f9420: f57ff05f     	dmb	sy
375f9424: e3590000     	cmp	r9, #0
375f9428: caffffaa     	bgt	0x375f92d8 <_ZN18HMIMasterClientLib16connectToServiceEv+0xbec> @ imm = #-0x158
375f942c: e28d1f46     	add	r1, sp, #280
375f9430: ebfff86e     	bl	0x375f75f0 <_ZNSs4_Rep10_M_destroyERKSaIcE@plt> @ imm = #-0x1e48
375f9434: eaffffa7     	b	0x375f92d8 <_ZN18HMIMasterClientLib16connectToServiceEv+0xbec> @ imm = #-0x164
375f9438: e519a004     	ldr	r10, [r9, #-0x4]
375f943c: e24a3001     	sub	r3, r10, #1
375f9440: e5093004     	str	r3, [r9, #-0x4]
375f9444: e1a0200a     	mov	r2, r10
375f9448: eaffffd3     	b	0x375f939c <_ZN18HMIMasterClientLib16connectToServiceEv+0xcb0> @ imm = #-0xb4
375f944c: e51c5004     	ldr	r5, [r12, #-0x4]
375f9450: e245e001     	sub	lr, r5, #1
375f9454: e50ce004     	str	lr, [r12, #-0x4]
375f9458: e1a09005     	mov	r9, r5
375f945c: eafffff0     	b	0x375f9424 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd38> @ imm = #-0x40
375f9460: e1a00007     	mov	r0, r7
375f9464: ebfff88b     	bl	0x375f7698 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1dd4
375f9468: e1a00006     	mov	r0, r6
375f946c: ebfff802     	bl	0x375f747c <_ZN7QStringD1Ev@plt> @ imm = #-0x1ff8
375f9470: e28d004c     	add	r0, sp, #76
375f9474: ebfff86f     	bl	0x375f7638 <_ZN15QDBusConnectionD1Ev@plt> @ imm = #-0x1e44
375f9478: ebfff859     	bl	0x375f75e4 <__cxa_end_cleanup@plt> @ imm = #-0x1e9c
375f947c: eafffff9     	b	0x375f9468 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd7c> @ imm = #-0x1c
375f9480: e1a0000b     	mov	r0, r11
375f9484: ebfff7fc     	bl	0x375f747c <_ZN7QStringD1Ev@plt> @ imm = #-0x2010
375f9488: e1a00008     	mov	r0, r8
375f948c: ebfff7fd     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x200c
375f9490: e1a00006     	mov	r0, r6
375f9494: ebfff7bf     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2104
375f9498: e1a00009     	mov	r0, r9
375f949c: ebfff7bd     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x210c
375f94a0: eafffff2     	b	0x375f9470 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd84> @ imm = #-0x38
375f94a4: e1a00007     	mov	r0, r7
375f94a8: ebfff7ba     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2118
375f94ac: eafffff5     	b	0x375f9488 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd9c> @ imm = #-0x2c
375f94b0: eaffffec     	b	0x375f9468 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd7c> @ imm = #-0x50
375f94b4: e1a00007     	mov	r0, r7
375f94b8: ebfff7a1     	bl	0x375f7344 <_ZdlPv@plt> @ imm = #-0x217c
375f94bc: eaffffeb     	b	0x375f9470 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd84> @ imm = #-0x54
375f94c0: e28d8074     	add	r8, sp, #116
375f94c4: eaffffef     	b	0x375f9488 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd9c> @ imm = #-0x44
375f94c8: e59d5068     	ldr	r5, [sp, #0x68]
375f94cc: e28d103c     	add	r1, sp, #60
375f94d0: e245000c     	sub	r0, r5, #12
375f94d4: ebfff800     	bl	0x375f74dc <_ZNSs4_Rep10_M_disposeERKSaIcE@plt> @ imm = #-0x2000
375f94d8: eaffffe0     	b	0x375f9460 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd74> @ imm = #-0x80
375f94dc: e1a0000b     	mov	r0, r11
375f94e0: ebfff728     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2360
375f94e4: eaffffdd     	b	0x375f9460 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd74> @ imm = #-0x8c
375f94e8: eaffffdc     	b	0x375f9460 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd74> @ imm = #-0x90
375f94ec: e1a0000a     	mov	r0, r10
375f94f0: ebfff724     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2370
375f94f4: eaffffd9     	b	0x375f9460 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd74> @ imm = #-0x9c
375f94f8: eaffffd8     	b	0x375f9460 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd74> @ imm = #-0xa0
375f94fc: eaffffd9     	b	0x375f9468 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd7c> @ imm = #-0x9c
375f9500: eaffffda     	b	0x375f9470 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd84> @ imm = #-0x98
375f9504: e1a00007     	mov	r0, r7
375f9508: e28d8074     	add	r8, sp, #116
375f950c: ebfff71d     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x238c
375f9510: eaffffdc     	b	0x375f9488 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd9c> @ imm = #-0x90
375f9514: e1a00009     	mov	r0, r9
375f9518: ebfff71a     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2398
375f951c: eaffffd3     	b	0x375f9470 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd84> @ imm = #-0xb4
375f9520: e59de060     	ldr	lr, [sp, #0x60]
375f9524: e28d1034     	add	r1, sp, #52
375f9528: e24e000c     	sub	r0, lr, #12
375f952c: ebfff7ea     	bl	0x375f74dc <_ZNSs4_Rep10_M_disposeERKSaIcE@plt> @ imm = #-0x2058
375f9530: eaffffca     	b	0x375f9460 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd74> @ imm = #-0xd8
375f9534: e1a00008     	mov	r0, r8
375f9538: ebfff712     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x23b8
375f953c: eaffffcb     	b	0x375f9470 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd84> @ imm = #-0xd4
375f9540: e1a00007     	mov	r0, r7
375f9544: ebfff793     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x21b4
375f9548: e1a00009     	mov	r0, r9
375f954c: ebfff791     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x21bc
375f9550: eaffffc6     	b	0x375f9470 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd84> @ imm = #-0xe8
375f9554: e28d5084     	add	r5, sp, #132
375f9558: e1a00005     	mov	r0, r5
375f955c: ebfff7c9     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x20dc
375f9560: e28d005c     	add	r0, sp, #92
375f9564: ebfff7c4     	bl	0x375f747c <_ZN7QStringD1Ev@plt> @ imm = #-0x20f0
375f9568: eafffff4     	b	0x375f9540 <_ZN18HMIMasterClientLib16connectToServiceEv+0xe54> @ imm = #-0x30
375f956c: e1a00006     	mov	r0, r6
375f9570: ebfff788     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x21e0
375f9574: eafffff7     	b	0x375f9558 <_ZN18HMIMasterClientLib16connectToServiceEv+0xe6c> @ imm = #-0x24
375f9578: e1a0000b     	mov	r0, r11
375f957c: ebfff785     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x21ec
375f9580: eafffff9     	b	0x375f956c <_ZN18HMIMasterClientLib16connectToServiceEv+0xe80> @ imm = #-0x1c
375f9584: e1a00008     	mov	r0, r8
375f9588: ebfff782     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x21f8
375f958c: eafffff9     	b	0x375f9578 <_ZN18HMIMasterClientLib16connectToServiceEv+0xe8c> @ imm = #-0x1c
375f9590: e1a0000a     	mov	r0, r10
375f9594: ebfff77f     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2204
375f9598: eafffff9     	b	0x375f9584 <_ZN18HMIMasterClientLib16connectToServiceEv+0xe98> @ imm = #-0x1c
375f959c: e1a00006     	mov	r0, r6
375f95a0: ebfff7b5     	bl	0x375f747c <_ZN7QStringD1Ev@plt> @ imm = #-0x212c
375f95a4: eaffffeb     	b	0x375f9558 <_ZN18HMIMasterClientLib16connectToServiceEv+0xe6c> @ imm = #-0x54
375f95a8: e1a00005     	mov	r0, r5
375f95ac: e28d5084     	add	r5, sp, #132
375f95b0: ebfff6f4     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2430
375f95b4: eaffffe7     	b	0x375f9558 <_ZN18HMIMasterClientLib16connectToServiceEv+0xe6c> @ imm = #-0x64
375f95b8: e59d0090     	ldr	r0, [sp, #0x90]
375f95bc: e28d1044     	add	r1, sp, #68
375f95c0: e240000c     	sub	r0, r0, #12
375f95c4: ebfff7c4     	bl	0x375f74dc <_ZNSs4_Rep10_M_disposeERKSaIcE@plt> @ imm = #-0x20f0
375f95c8: eaffffa4     	b	0x375f9460 <_ZN18HMIMasterClientLib16connectToServiceEv+0xd74> @ imm = #-0x170
375f95cc: eaffffc6     	b	0x375f94ec <_ZN18HMIMasterClientLib16connectToServiceEv+0xe00> @ imm = #-0xe8
375f95d0: e51ec004     	ldr	r12, [lr, #-0x4]
375f95d4: e24cb001     	sub	r11, r12, #1
375f95d8: e50eb004     	str	r11, [lr, #-0x4]
375f95dc: e1a0300c     	mov	r3, r12
375f95e0: eaffff7e     	b	0x375f93e0 <_ZN18HMIMasterClientLib16connectToServiceEv+0xcf4> @ imm = #-0x208
375f95e4: 00013e84     	andeq	r3, r1, r4, lsl #29
375f95e8: 0000030c     	andeq	r0, r0, r12, lsl #6
375f95ec: 00009c84     	andeq	r9, r0, r4, lsl #25
375f95f0: 00009c5c     	andeq	r9, r0, r12, asr r12
375f95f4: 00000248     	andeq	r0, r0, r8, asr #4
375f95f8: 00009c94     	muleq	r0, r4, r12
375f95fc: 00000238     	andeq	r0, r0, r8, lsr r2
375f9600: 0000037c     	andeq	r0, r0, r12, ror r3
375f9604: 00009b5c     	andeq	r9, r0, r12, asr r11
375f9608: 00009b38     	andeq	r9, r0, r8, lsr r11
375f960c: 00009b90     	muleq	r0, r0, r11
375f9610: 00000260     	andeq	r0, r0, r0, ror #4
375f9614: 000002f0     	strdeq	r0, r1, [r0], -r0
375f9618: 00000344     	andeq	r0, r0, r4, asr #6
375f961c: 000002d0     	ldrdeq	r0, r1, [r0], -r0
375f9620: 00000220     	andeq	r0, r0, r0, lsr #4
375f9624: 00000264     	andeq	r0, r0, r4, ror #4
375f9628: 00000374     	andeq	r0, r0, r4, ror r3
375f962c: 0000021c     	andeq	r0, r0, r12, lsl r2
375f9630: 000002b4     	strheq	r0, [r0], -r4
375f9634: 000002ec     	andeq	r0, r0, r12, ror #5
375f9638: 000002b8     	strheq	r0, [r0], -r8
375f963c: 00000364     	andeq	r0, r0, r4, ror #6
375f9640: 0000022c     	andeq	r0, r0, r12, lsr #4
375f9644: 00000278     	andeq	r0, r0, r8, ror r2
375f9648: 0000026c     	andeq	r0, r0, r12, ror #4
375f964c: 000093c8     	andeq	r9, r0, r8, asr #7
375f9650: 00000380     	andeq	r0, r0, r0, lsl #7
375f9654: 00000350     	andeq	r0, r0, r0, asr r3
375f9658: 0000935c     	andeq	r9, r0, r12, asr r3
375f965c: 00000354     	andeq	r0, r0, r4, asr r3
375f9660: 000002bc     	strheq	r0, [r0], -r12
375f9664: 000092b0     	strheq	r9, [r0], -r0
375f9668: 00009244     	andeq	r9, r0, r4, asr #4
375f966c: 00009184     	andeq	r9, r0, r4, lsl #3
375f9670: 00009160     	andeq	r9, r0, r0, ror #2
375f9674: 000091e4     	andeq	r9, r0, r4, ror #3
375f9678: 000002f4     	strdeq	r0, r1, [r0], -r4

375f967c <_ZN18HMIMasterClientLib21disconnectFromServiceEv>:
375f967c: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
375f9680: e1a07000     	mov	r7, r0
375f9684: e59f47fc     	ldr	r4, [pc, #0x7fc]        @ 0x375f9e88 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x80c> ; lit@0x375f9e88 =0x12ef4
375f9688: e24ddf4f     	sub	sp, sp, #316
375f968c: e59f37f8     	ldr	r3, [pc, #0x7f8]        @ 0x375f9e8c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x810> ; lit@0x375f9e8c =0x30c
375f9690: e28d8068     	add	r8, sp, #104
375f9694: e08f4004     	add	r4, pc, r4
375f9698: e28d9038     	add	r9, sp, #56
375f969c: e7940003     	ldr	r0, [r4, r3] ; [r4+0x30c] 0x3760c89c SYM __stack_chk_guard
375f96a0: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x3760c89c SYM __stack_chk_guard
375f96a4: e58d0014     	str	r0, [sp, #0x14]
375f96a8: e58d1134     	str	r1, [sp, #0x134]
375f96ac: ebfff757     	bl	0x375f7410 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x22a4
375f96b0: e59f27d8     	ldr	r2, [pc, #0x7d8]        @ 0x375f9e90 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x814> ; lit@0x375f9e90 =0x8cfc
375f96b4: e3a01004     	mov	r1, #4
375f96b8: e1a05000     	mov	r5, r0
375f96bc: e08f0002     	add	r0, pc, r2
375f96c0: ebfff71c     	bl	0x375f7338 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x2390
375f96c4: e1a01005     	mov	r1, r5
375f96c8: e1a02009     	mov	r2, r9
375f96cc: e3a03004     	mov	r3, #4
375f96d0: e58d0038     	str	r0, [sp, #0x38]
375f96d4: e1a00008     	mov	r0, r8
375f96d8: ebfff76d     	bl	0x375f7494 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x224c
375f96dc: e59f67b0     	ldr	r6, [pc, #0x7b0]        @ 0x375f9e94 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x818> ; lit@0x375f9e94 =0x8cdc
375f96e0: e1a00008     	mov	r0, r8
375f96e4: e08f1006     	add	r1, pc, r6
375f96e8: ebfff6f4     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x2430
375f96ec: e28d5058     	add	r5, sp, #88
375f96f0: e597b008     	ldr	r11, [r7, #0x8]
375f96f4: e1a0a000     	mov	r10, r0
375f96f8: e28b1010     	add	r1, r11, #16
375f96fc: e1a00005     	mov	r0, r5
375f9700: ebfff6d3     	bl	0x375f7254 <_ZN7QString13toUtf8_helperERKS_@plt> @ imm = #-0x24b4
375f9704: e59de058     	ldr	lr, [sp, #0x58]
375f9708: e28d6048     	add	r6, sp, #72
375f970c: e28d3034     	add	r3, sp, #52
375f9710: e28dc034     	add	r12, sp, #52
375f9714: e1a00006     	mov	r0, r6
375f9718: e58dc010     	str	r12, [sp, #0x10]
375f971c: e59e100c     	ldr	r1, [lr, #0xc]
375f9720: e59e2004     	ldr	r2, [lr, #0x4]
375f9724: e08e1001     	add	r1, lr, r1
375f9728: ebfff6f3     	bl	0x375f72fc <_ZNSsC1EPKcjRKSaIcE@plt> @ imm = #-0x2434
375f972c: e59d0058     	ldr	r0, [sp, #0x58]
375f9730: e5903000     	ldr	r3, [r0] ; [r0+0x0] 0x375f9e94 =0x8cdc
375f9734: e3530000     	cmp	r3, #0
375f9738: 1a0000d1     	bne	0x375f9a84 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x408> @ imm = #0x344
375f973c: e3a01001     	mov	r1, #1
375f9740: e3a02004     	mov	r2, #4
375f9744: ebfff75e     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2288
375f9748: e1a0000a     	mov	r0, r10
375f974c: e1a01006     	mov	r1, r6
375f9750: ebfff79d     	bl	0x375f75cc <_ZN6logger9LogBufferlsERKSs@plt> @ imm = #-0x218c
375f9754: e59f073c     	ldr	r0, [pc, #0x73c]        @ 0x375f9e98 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x81c> ; lit@0x375f9e98 =0x248
375f9758: e59de048     	ldr	lr, [sp, #0x48]
375f975c: e7942000     	ldr	r2, [r4, r0] ; [r4+0x248] 0x3760c7d8 SYM _ZNSs4_Rep20_S_empty_rep_storageE
375f9760: e24e000c     	sub	r0, lr, #12
375f9764: e1500002     	cmp	r0, r2
375f9768: 1a000185     	bne	0x375f9d84 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x708> @ imm = #0x614
375f976c: e1a0000a     	mov	r0, r10
375f9770: e59fa724     	ldr	r10, [pc, #0x724]       @ 0x375f9e9c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x820> ; lit@0x375f9e9c =0x8d80
375f9774: e08f100a     	add	r1, pc, r10
375f9778: ebfff6d0     	bl	0x375f72c0 <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x24c0
375f977c: e1a00008     	mov	r0, r8
375f9780: ebfff7c4     	bl	0x375f7698 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x20f0
375f9784: e59d0038     	ldr	r0, [sp, #0x38]
375f9788: e5908000     	ldr	r8, [r0] ; [r0+0x0] 0x375f9678 =0x2f4
375f978c: e3580000     	cmp	r8, #0
375f9790: 1a0000b0     	bne	0x375f9a58 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x3dc> @ imm = #0x2c0
375f9794: e3a01002     	mov	r1, #2
375f9798: e3a02004     	mov	r2, #4
375f979c: ebfff748     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x22e0
375f97a0: e5978008     	ldr	r8, [r7, #0x8]
375f97a4: e598b00c     	ldr	r11, [r8, #0xc] ; [r8+0xc] 0x375f9684 =0xe59f47fc
375f97a8: e35b0000     	cmp	r11, #0
375f97ac: 0a0000a0     	beq	0x375f9a34 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x3b8> @ imm = #0x280
375f97b0: e59f06e8     	ldr	r0, [pc, #0x6e8]        @ 0x375f9ea0 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x824> ; lit@0x375f9ea0 =0x2b8
375f97b4: e2888014     	add	r8, r8, #20
375f97b8: e7943000     	ldr	r3, [r4, r0] ; [r4+0x2b8] 0x3760c848 SYM _ZZN11QMetaTypeIdIN20ClientIdentification8ClientIdEE14qt_metatype_idEvE11metatyp
375f97bc: e58d3018     	str	r3, [sp, #0x18]
375f97c0: e593a000     	ldr	r10, [r3] ; [r3+0x0] 0x3760c848 SYM _ZZN11QMetaTypeIdIN20ClientIdentification8ClientIdEE14qt_metatype_idEvE11metatyp
375f97c4: f57ff05f     	dmb	sy
375f97c8: e35a0000     	cmp	r10, #0
375f97cc: 11a0100a     	movne	r1, r10
375f97d0: 0a0000e3     	beq	0x375f9b64 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x4e8> @ imm = #0x38c
375f97d4: e1a02008     	mov	r2, r8
375f97d8: e1a00009     	mov	r0, r9
375f97dc: e3a03000     	mov	r3, #0
375f97e0: ebfff7c1     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x20fc
375f97e4: e59d8040     	ldr	r8, [sp, #0x40]
375f97e8: e59d3050     	ldr	r3, [sp, #0x50]
375f97ec: e3a01000     	mov	r1, #0
375f97f0: e5dda043     	ldrb	r10, [sp, #0x43]
375f97f4: e7dd3018     	bfi	r3, r8, #0, #30
375f97f8: e58d3050     	str	r3, [sp, #0x50]
375f97fc: e7e0c35a     	ubfx	r12, r10, #0x6, #0x1
375f9800: e7dd8011     	bfi	r8, r1, #0, #30
375f9804: e1a00c23     	lsr	r0, r3, #24
375f9808: e1a023aa     	lsr	r2, r10, #7
375f980c: e7c6031c     	bfi	r0, r12, #6, #1
375f9810: e59fa68c     	ldr	r10, [pc, #0x68c]       @ 0x375f9ea4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x828> ; lit@0x375f9ea4 =0x364
375f9814: e7c70392     	bfi	r0, r2, #7, #1
375f9818: e1cd23d8     	ldrd	r2, r3, [sp, #56]
375f981c: e7e5ec58     	ubfx	lr, r8, #0x18, #0x6
375f9820: e58d8040     	str	r8, [sp, #0x40]
375f9824: e5cd0053     	strb	r0, [sp, #0x53]
375f9828: e38e8080     	orr	r8, lr, #128
375f982c: e1cd24f8     	strd	r2, r3, [sp, #72]
375f9830: e5cd8043     	strb	r8, [sp, #0x43]
375f9834: e58d1038     	str	r1, [sp, #0x38]
375f9838: e59f3668     	ldr	r3, [pc, #0x668]        @ 0x375f9ea8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x82c> ; lit@0x375f9ea8 =0x22c
375f983c: e794100a     	ldr	r1, [r4, r10] ; [r4+0x364] 0x3760c8f4 SYM _ZN9QListData11shared_nullE
375f9840: e58d1020     	str	r1, [sp, #0x20]
375f9844: e58d102c     	str	r1, [sp, #0x2c]
375f9848: e794c003     	ldr	r12, [r4, r3] ; [r4+0x22c] 0x3760c7bc SYM _ZZN11QMetaTypeIdI12QDBusVariantE14qt_metatype_idEvE11metatype_id
375f984c: e58dc01c     	str	r12, [sp, #0x1c]
375f9850: e59c1000     	ldr	r1, [r12] ; [r12+0x0] 0x3760c7bc SYM _ZZN11QMetaTypeIdI12QDBusVariantE14qt_metatype_idEvE11metatype_id
375f9854: f57ff05f     	dmb	sy
375f9858: e3510000     	cmp	r1, #0
375f985c: 0a00009e     	beq	0x375f9adc <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x460> @ imm = #0x278
375f9860: e1a00005     	mov	r0, r5
375f9864: e1a02006     	mov	r2, r6
375f9868: e3a03000     	mov	r3, #0
375f986c: ebfff79e     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x2188
375f9870: e28d802c     	add	r8, sp, #44
375f9874: e1a01005     	mov	r1, r5
375f9878: e1a00008     	mov	r0, r8
375f987c: ebfff6e9     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x245c
375f9880: e1a00005     	mov	r0, r5
375f9884: e28da030     	add	r10, sp, #48
375f9888: ebfff6c2     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x24f8
375f988c: e59fc618     	ldr	r12, [pc, #0x618]       @ 0x375f9eac <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x830> ; lit@0x375f9eac =0x2cc
375f9890: e1a0100b     	mov	r1, r11
375f9894: e3a02000     	mov	r2, #0
375f9898: e1a03005     	mov	r3, r5
375f989c: e1a0000a     	mov	r0, r10
375f98a0: e794b00c     	ldr	r11, [r4, r12] ; [r4+0x2cc] 0x3760c85c SYM _ZZZN17ClientBrokerProxy14sltStopSessionERK12QDBusVariantENKUlvE_clEvE15qstring_
375f98a4: e58d8000     	str	r8, [sp]
375f98a8: e58db058     	str	r11, [sp, #0x58]
375f98ac: ebfff788     	bl	0x375f76d4 <_ZN22QDBusAbstractInterface20callWithArgumentListEN5QDBus8CallModeERK7QStringRK5QListI8QVariantE@plt> @ imm = #-0x21e0
375f98b0: e1a0000a     	mov	r0, r10
375f98b4: ebfff72f     	bl	0x375f7578 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x2344
375f98b8: e59d0058     	ldr	r0, [sp, #0x58]
375f98bc: e5901000     	ldr	r1, [r0] ; [r0+0x0] 0x375f9ea4 =0x364
375f98c0: e3510000     	cmp	r1, #0
375f98c4: 1a000079     	bne	0x375f9ab0 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x434> @ imm = #0x1e4
375f98c8: e3a01002     	mov	r1, #2
375f98cc: e3a02004     	mov	r2, #4
375f98d0: ebfff6fb     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2414
375f98d4: e1a00008     	mov	r0, r8
375f98d8: ebfff6ea     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x2458
375f98dc: e1a00006     	mov	r0, r6
375f98e0: ebfff6ac     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2550
375f98e4: e1a00009     	mov	r0, r9
375f98e8: ebfff6aa     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2558
375f98ec: e5972008     	ldr	r2, [r7, #0x8]
375f98f0: e59d1018     	ldr	r1, [sp, #0x18]
375f98f4: e282b014     	add	r11, r2, #20
375f98f8: e592000c     	ldr	r0, [r2, #0xc]
375f98fc: e591c000     	ldr	r12, [r1]
375f9900: e58d0024     	str	r0, [sp, #0x24]
375f9904: f57ff05f     	dmb	sy
375f9908: e35c0000     	cmp	r12, #0
375f990c: 11a0100c     	movne	r1, r12
375f9910: 0a0000e1     	beq	0x375f9c9c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x620> @ imm = #0x384
375f9914: e1a0200b     	mov	r2, r11
375f9918: e1a00009     	mov	r0, r9
375f991c: e3a03000     	mov	r3, #0
375f9920: ebfff771     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x223c
375f9924: e5ddc043     	ldrb	r12, [sp, #0x43]
375f9928: e59db040     	ldr	r11, [sp, #0x40]
375f992c: e3a02000     	mov	r2, #0
375f9930: e59d3050     	ldr	r3, [sp, #0x50]
375f9934: e7e0e35c     	ubfx	lr, r12, #0x6, #0x1
375f9938: e1a013ac     	lsr	r1, r12, #7
375f993c: eddd0b0e     	vldr	d16, [sp, #56]
375f9940: e7dd301b     	bfi	r3, r11, #0, #30
375f9944: e59dc020     	ldr	r12, [sp, #0x20]
375f9948: e7ddb012     	bfi	r11, r2, #0, #30
375f994c: e58d2038     	str	r2, [sp, #0x38]
375f9950: e59d201c     	ldr	r2, [sp, #0x1c]
375f9954: e1a00c23     	lsr	r0, r3, #24
375f9958: e58db040     	str	r11, [sp, #0x40]
375f995c: e7c6031e     	bfi	r0, lr, #6, #1
375f9960: e7e5bc5b     	ubfx	r11, r11, #0x18, #0x6
375f9964: e58d3050     	str	r3, [sp, #0x50]
375f9968: e7c70391     	bfi	r0, r1, #7, #1
375f996c: e38b3080     	orr	r3, r11, #128
375f9970: e5cd0053     	strb	r0, [sp, #0x53]
375f9974: edcd0b12     	vstr	d16, [sp, #72]
375f9978: e5cd3043     	strb	r3, [sp, #0x43]
375f997c: e58dc02c     	str	r12, [sp, #0x2c]
375f9980: e5921000     	ldr	r1, [r2]
375f9984: f57ff05f     	dmb	sy
375f9988: e3510000     	cmp	r1, #0
375f998c: 0a0000a0     	beq	0x375f9c14 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x598> @ imm = #0x280
375f9990: e1a00005     	mov	r0, r5
375f9994: e1a02006     	mov	r2, r6
375f9998: e3a03000     	mov	r3, #0
375f999c: ebfff752     	bl	0x375f76ec <_ZN8QVariantC1EiPKvj@plt> @ imm = #-0x22b8
375f99a0: e1a00008     	mov	r0, r8
375f99a4: e1a01005     	mov	r1, r5
375f99a8: ebfff69e     	bl	0x375f7428 <_ZN5QListI8QVariantE6appendERKS0_@plt> @ imm = #-0x2588
375f99ac: e1a00005     	mov	r0, r5
375f99b0: ebfff678     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2620
375f99b4: e59fc4f4     	ldr	r12, [pc, #0x4f4]       @ 0x375f9eb0 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x834> ; lit@0x375f9eb0 =0x328
375f99b8: e59d1024     	ldr	r1, [sp, #0x24]
375f99bc: e1a0000a     	mov	r0, r10
375f99c0: e3a02000     	mov	r2, #0
375f99c4: e1a03005     	mov	r3, r5
375f99c8: e794400c     	ldr	r4, [r4, r12] ; [r4+0x328] 0x3760c8b8 SYM _ZZZN17ClientBrokerProxy16deallocateBrokerERK12QDBusVariantENKUlvE_clEvE15qstrin
375f99cc: e58d8000     	str	r8, [sp]
375f99d0: e58d4058     	str	r4, [sp, #0x58]
375f99d4: ebfff73e     	bl	0x375f76d4 <_ZN22QDBusAbstractInterface20callWithArgumentListEN5QDBus8CallModeERK7QStringRK5QListI8QVariantE@plt> @ imm = #-0x2308
375f99d8: e1a0000a     	mov	r0, r10
375f99dc: ebfff6e5     	bl	0x375f7578 <_ZN12QDBusMessageD1Ev@plt> @ imm = #-0x246c
375f99e0: e59d0058     	ldr	r0, [sp, #0x58]
375f99e4: e5905000     	ldr	r5, [r0] ; [r0+0x0] 0x375f9ea4 =0x364
375f99e8: e3550000     	cmp	r5, #0
375f99ec: 1a00007d     	bne	0x375f9be8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x56c> @ imm = #0x1f4
375f99f0: e3a01002     	mov	r1, #2
375f99f4: e3a02004     	mov	r2, #4
375f99f8: ebfff6b1     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x253c
375f99fc: e1a00008     	mov	r0, r8
375f9a00: ebfff6a0     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x2580
375f9a04: e1a00006     	mov	r0, r6
375f9a08: ebfff662     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2678
375f9a0c: e1a00009     	mov	r0, r9
375f9a10: ebfff660     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2680
375f9a14: e5978008     	ldr	r8, [r7, #0x8]
375f9a18: e598000c     	ldr	r0, [r8, #0xc]
375f9a1c: e3500000     	cmp	r0, #0
375f9a20: 0a000003     	beq	0x375f9a34 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x3b8> @ imm = #0xc
375f9a24: e5909000     	ldr	r9, [r0]
375f9a28: e5996010     	ldr	r6, [r9, #0x10]
375f9a2c: e12fff36     	blx	r6
375f9a30: e5978008     	ldr	r8, [r7, #0x8]
375f9a34: e59d3014     	ldr	r3, [sp, #0x14]
375f9a38: e3a01000     	mov	r1, #0
375f9a3c: e59d7134     	ldr	r7, [sp, #0x134]
375f9a40: e588100c     	str	r1, [r8, #0xc]
375f9a44: e593b000     	ldr	r11, [r3] ; [r3+0x0] 0x3760c89c SYM __stack_chk_guard
375f9a48: e157000b     	cmp	r7, r11
375f9a4c: 1a0000dd     	bne	0x375f9dc8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x74c> @ imm = #0x374
375f9a50: e28ddf4f     	add	sp, sp, #316
375f9a54: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
375f9a58: e3780001     	cmn	r8, #1
375f9a5c: 0affff4f     	beq	0x375f97a0 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x124> @ imm = #-0x2c4
375f9a60: e190bf9f     	ldrex	r11, [r0]
375f9a64: e24bb001     	sub	r11, r11, #1
375f9a68: e1802f9b     	strex	r2, r11, [r0]
375f9a6c: e3320000     	teq	r2, #0
375f9a70: 1afffffa     	bne	0x375f9a60 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x3e4> @ imm = #-0x18
375f9a74: e35b0000     	cmp	r11, #0
375f9a78: 1affff48     	bne	0x375f97a0 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x124> @ imm = #-0x2e0
375f9a7c: e59d0038     	ldr	r0, [sp, #0x38]
375f9a80: eaffff43     	b	0x375f9794 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x118> @ imm = #-0x2f4
375f9a84: e3730001     	cmn	r3, #1
375f9a88: 0affff2e     	beq	0x375f9748 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0xcc> @ imm = #-0x348
375f9a8c: e190bf9f     	ldrex	r11, [r0]
375f9a90: e24bb001     	sub	r11, r11, #1
375f9a94: e1802f9b     	strex	r2, r11, [r0]
375f9a98: e3320000     	teq	r2, #0
375f9a9c: 1afffffa     	bne	0x375f9a8c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x410> @ imm = #-0x18
375f9aa0: e35b0000     	cmp	r11, #0
375f9aa4: 1affff27     	bne	0x375f9748 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0xcc> @ imm = #-0x364
375f9aa8: e59d0058     	ldr	r0, [sp, #0x58]
375f9aac: eaffff22     	b	0x375f973c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0xc0> @ imm = #-0x378
375f9ab0: e3710001     	cmn	r1, #1
375f9ab4: 0affff86     	beq	0x375f98d4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x258> @ imm = #-0x1e8
375f9ab8: e1903f9f     	ldrex	r3, [r0]
375f9abc: e2433001     	sub	r3, r3, #1
375f9ac0: e1802f93     	strex	r2, r3, [r0]
375f9ac4: e3320000     	teq	r2, #0
375f9ac8: 1afffffa     	bne	0x375f9ab8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x43c> @ imm = #-0x18
375f9acc: e3530000     	cmp	r3, #0
375f9ad0: 1affff7f     	bne	0x375f98d4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x258> @ imm = #-0x204
375f9ad4: e59d0058     	ldr	r0, [sp, #0x58]
375f9ad8: eaffff7a     	b	0x375f98c8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x24c> @ imm = #-0x218
375f9adc: e59fa3d0     	ldr	r10, [pc, #0x3d0]       @ 0x375f9eb4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x838> ; lit@0x375f9eb4 =0x8894
375f9ae0: e28d0034     	add	r0, sp, #52
375f9ae4: e08f100a     	add	r1, pc, r10
375f9ae8: ebfff693     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x25b4
375f9aec: e59fe3c4     	ldr	lr, [pc, #0x3c4]        @ 0x375f9eb8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x83c> ; lit@0x375f9eb8 =0x380
375f9af0: e3008103     	movw	r8, #0x103
375f9af4: e59f23c0     	ldr	r2, [pc, #0x3c0]        @ 0x375f9ebc <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x840> ; lit@0x375f9ebc =0x350
375f9af8: e3a0c000     	mov	r12, #0
375f9afc: e28d0034     	add	r0, sp, #52
375f9b00: e3a03010     	mov	r3, #16
375f9b04: e794100e     	ldr	r1, [r4, lr]
375f9b08: e7942002     	ldr	r2, [r4, r2]
375f9b0c: e58d8000     	str	r8, [sp]
375f9b10: e58dc004     	str	r12, [sp, #0x4]
375f9b14: ebfff703     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x23f4
375f9b18: e1a0a000     	mov	r10, r0
375f9b1c: e59d0034     	ldr	r0, [sp, #0x34]
375f9b20: e5903000     	ldr	r3, [r0]
375f9b24: e3530000     	cmp	r3, #0
375f9b28: 0a00008c     	beq	0x375f9d60 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x6e4> @ imm = #0x230
375f9b2c: e3730001     	cmn	r3, #1
375f9b30: 0a000006     	beq	0x375f9b50 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x4d4> @ imm = #0x18
375f9b34: e190ef9f     	ldrex	lr, [r0]
375f9b38: e24ee001     	sub	lr, lr, #1
375f9b3c: e1801f9e     	strex	r1, lr, [r0]
375f9b40: e3310000     	teq	r1, #0
375f9b44: 1afffffa     	bne	0x375f9b34 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x4b8> @ imm = #-0x18
375f9b48: e35e0000     	cmp	lr, #0
375f9b4c: 0a000082     	beq	0x375f9d5c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x6e0> @ imm = #0x208
375f9b50: f57ff05f     	dmb	sy
375f9b54: e59d001c     	ldr	r0, [sp, #0x1c]
375f9b58: e1a0100a     	mov	r1, r10
375f9b5c: e580a000     	str	r10, [r0]
375f9b60: eaffff3e     	b	0x375f9860 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x1e4> @ imm = #-0x308
375f9b64: e59f2354     	ldr	r2, [pc, #0x354]        @ 0x375f9ec0 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x844> ; lit@0x375f9ec0 =0x882c
375f9b68: e1a00005     	mov	r0, r5
375f9b6c: e08f1002     	add	r1, pc, r2
375f9b70: ebfff671     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x263c
375f9b74: e59f3348     	ldr	r3, [pc, #0x348]        @ 0x375f9ec4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x848> ; lit@0x375f9ec4 =0x2bc
375f9b78: e59f1348     	ldr	r1, [pc, #0x348]        @ 0x375f9ec8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x84c> ; lit@0x375f9ec8 =0x354
375f9b7c: e300c103     	movw	r12, #0x103
375f9b80: e1a00005     	mov	r0, r5
375f9b84: e7942003     	ldr	r2, [r4, r3]
375f9b88: e3a03004     	mov	r3, #4
375f9b8c: e7941001     	ldr	r1, [r4, r1]
375f9b90: e58da004     	str	r10, [sp, #0x4]
375f9b94: e58dc000     	str	r12, [sp]
375f9b98: ebfff6e2     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x2478
375f9b9c: e1a0a000     	mov	r10, r0
375f9ba0: e59d0058     	ldr	r0, [sp, #0x58]
375f9ba4: e590e000     	ldr	lr, [r0] ; [r0+0x0] 0x375f9ea4 =0x364
375f9ba8: e35e0000     	cmp	lr, #0
375f9bac: 0a000070     	beq	0x375f9d74 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x6f8> @ imm = #0x1c0
375f9bb0: e37e0001     	cmn	lr, #1
375f9bb4: 0a000006     	beq	0x375f9bd4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x558> @ imm = #0x18
375f9bb8: e1902f9f     	ldrex	r2, [r0]
375f9bbc: e2422001     	sub	r2, r2, #1
375f9bc0: e1801f92     	strex	r1, r2, [r0]
375f9bc4: e3310000     	teq	r1, #0
375f9bc8: 1afffffa     	bne	0x375f9bb8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x53c> @ imm = #-0x18
375f9bcc: e3520000     	cmp	r2, #0
375f9bd0: 0a000066     	beq	0x375f9d70 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x6f4> @ imm = #0x198
375f9bd4: f57ff05f     	dmb	sy
375f9bd8: e59d0018     	ldr	r0, [sp, #0x18]
375f9bdc: e1a0100a     	mov	r1, r10
375f9be0: e580a000     	str	r10, [r0]
375f9be4: eafffefa     	b	0x375f97d4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x158> @ imm = #-0x418
375f9be8: e3750001     	cmn	r5, #1
375f9bec: 0affff82     	beq	0x375f99fc <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x380> @ imm = #-0x1f8
375f9bf0: e190af9f     	ldrex	r10, [r0]
375f9bf4: e24aa001     	sub	r10, r10, #1
375f9bf8: e1802f9a     	strex	r2, r10, [r0]
375f9bfc: e3320000     	teq	r2, #0
375f9c00: 1afffffa     	bne	0x375f9bf0 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x574> @ imm = #-0x18
375f9c04: e35a0000     	cmp	r10, #0
375f9c08: 1affff7b     	bne	0x375f99fc <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x380> @ imm = #-0x214
375f9c0c: e59d0058     	ldr	r0, [sp, #0x58]
375f9c10: eaffff76     	b	0x375f99f0 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x374> @ imm = #-0x228
375f9c14: e59fe2b0     	ldr	lr, [pc, #0x2b0]        @ 0x375f9ecc <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x850> ; lit@0x375f9ecc =0x875c
375f9c18: e28d0034     	add	r0, sp, #52
375f9c1c: e08f100e     	add	r1, pc, lr
375f9c20: ebfff645     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x26ec
375f9c24: e59f3290     	ldr	r3, [pc, #0x290]        @ 0x375f9ebc <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x840> ; lit@0x375f9ebc =0x350
375f9c28: e300b103     	movw	r11, #0x103
375f9c2c: e59f1284     	ldr	r1, [pc, #0x284]        @ 0x375f9eb8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x83c> ; lit@0x375f9eb8 =0x380
375f9c30: e3a0c000     	mov	r12, #0
375f9c34: e28d0034     	add	r0, sp, #52
375f9c38: e7942003     	ldr	r2, [r4, r3]
375f9c3c: e3a03010     	mov	r3, #16
375f9c40: e7941001     	ldr	r1, [r4, r1]
375f9c44: e58db000     	str	r11, [sp]
375f9c48: e58dc004     	str	r12, [sp, #0x4]
375f9c4c: ebfff6b5     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x252c
375f9c50: e1a0b000     	mov	r11, r0
375f9c54: e59d0034     	ldr	r0, [sp, #0x34]
375f9c58: e5902000     	ldr	r2, [r0]
375f9c5c: e3520000     	cmp	r2, #0
375f9c60: 0a000039     	beq	0x375f9d4c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x6d0> @ imm = #0xe4
375f9c64: e3720001     	cmn	r2, #1
375f9c68: 0a000006     	beq	0x375f9c88 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x60c> @ imm = #0x18
375f9c6c: e190ef9f     	ldrex	lr, [r0]
375f9c70: e24ee001     	sub	lr, lr, #1
375f9c74: e1801f9e     	strex	r1, lr, [r0]
375f9c78: e3310000     	teq	r1, #0
375f9c7c: 1afffffa     	bne	0x375f9c6c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x5f0> @ imm = #-0x18
375f9c80: e35e0000     	cmp	lr, #0
375f9c84: 0a00002f     	beq	0x375f9d48 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x6cc> @ imm = #0xbc
375f9c88: f57ff05f     	dmb	sy
375f9c8c: e59d001c     	ldr	r0, [sp, #0x1c]
375f9c90: e1a0100b     	mov	r1, r11
375f9c94: e580b000     	str	r11, [r0]
375f9c98: eaffff3c     	b	0x375f9990 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x314> @ imm = #-0x310
375f9c9c: e59fe22c     	ldr	lr, [pc, #0x22c]        @ 0x375f9ed0 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x854> ; lit@0x375f9ed0 =0x86f0
375f9ca0: e1a00005     	mov	r0, r5
375f9ca4: e58dc00c     	str	r12, [sp, #0xc]
375f9ca8: e08f100e     	add	r1, pc, lr
375f9cac: ebfff622     	bl	0x375f753c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2778
375f9cb0: e59f320c     	ldr	r3, [pc, #0x20c]        @ 0x375f9ec4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x848> ; lit@0x375f9ec4 =0x2bc
375f9cb4: e59f120c     	ldr	r1, [pc, #0x20c]        @ 0x375f9ec8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x84c> ; lit@0x375f9ec8 =0x354
375f9cb8: e300c103     	movw	r12, #0x103
375f9cbc: e1a00005     	mov	r0, r5
375f9cc0: e7942003     	ldr	r2, [r4, r3]
375f9cc4: e59d300c     	ldr	r3, [sp, #0xc]
375f9cc8: e7941001     	ldr	r1, [r4, r1]
375f9ccc: e58dc000     	str	r12, [sp]
375f9cd0: e58d3004     	str	r3, [sp, #0x4]
375f9cd4: e3a03004     	mov	r3, #4
375f9cd8: ebfff692     	bl	0x375f7728 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x25b8
375f9cdc: e59d2058     	ldr	r2, [sp, #0x58]
375f9ce0: e1a0c000     	mov	r12, r0
375f9ce4: e5920000     	ldr	r0, [r2]
375f9ce8: e3500000     	cmp	r0, #0
375f9cec: 0a00000e     	beq	0x375f9d2c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x6b0> @ imm = #0x38
375f9cf0: e3700001     	cmn	r0, #1
375f9cf4: 0a000006     	beq	0x375f9d14 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x698> @ imm = #0x18
375f9cf8: e192ef9f     	ldrex	lr, [r2]
375f9cfc: e24ee001     	sub	lr, lr, #1
375f9d00: e1820f9e     	strex	r0, lr, [r2]
375f9d04: e3300000     	teq	r0, #0
375f9d08: 1afffffa     	bne	0x375f9cf8 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x67c> @ imm = #-0x18
375f9d0c: e35e0000     	cmp	lr, #0
375f9d10: 0a000004     	beq	0x375f9d28 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x6ac> @ imm = #0x10
375f9d14: f57ff05f     	dmb	sy
375f9d18: e59d1018     	ldr	r1, [sp, #0x18]
375f9d1c: e581c000     	str	r12, [r1]
375f9d20: e1a0100c     	mov	r1, r12
375f9d24: eafffefa     	b	0x375f9914 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x298> @ imm = #-0x418
375f9d28: e59d2058     	ldr	r2, [sp, #0x58]
375f9d2c: e1a00002     	mov	r0, r2
375f9d30: e3a01001     	mov	r1, #1
375f9d34: e3a02004     	mov	r2, #4
375f9d38: e58dc00c     	str	r12, [sp, #0xc]
375f9d3c: ebfff5e0     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2880
375f9d40: e59dc00c     	ldr	r12, [sp, #0xc]
375f9d44: eafffff2     	b	0x375f9d14 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x698> @ imm = #-0x38
375f9d48: e59d0034     	ldr	r0, [sp, #0x34]
375f9d4c: e3a01001     	mov	r1, #1
375f9d50: e3a02004     	mov	r2, #4
375f9d54: ebfff5da     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2898
375f9d58: eaffffca     	b	0x375f9c88 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x60c> @ imm = #-0xd8
375f9d5c: e59d0034     	ldr	r0, [sp, #0x34]
375f9d60: e3a01001     	mov	r1, #1
375f9d64: e3a02004     	mov	r2, #4
375f9d68: ebfff5d5     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x28ac
375f9d6c: eaffff77     	b	0x375f9b50 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x4d4> @ imm = #-0x224
375f9d70: e59d0058     	ldr	r0, [sp, #0x58]
375f9d74: e3a01001     	mov	r1, #1
375f9d78: e3a02004     	mov	r2, #4
375f9d7c: ebfff5d0     	bl	0x375f74c4 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x28c0
375f9d80: eaffff93     	b	0x375f9bd4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x558> @ imm = #-0x1b4
375f9d84: e59fc148     	ldr	r12, [pc, #0x148]       @ 0x375f9ed4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x858> ; lit@0x375f9ed4 =0x2f4
375f9d88: e280b008     	add	r11, r0, #8
375f9d8c: e794100c     	ldr	r1, [r4, r12]
375f9d90: e3510000     	cmp	r1, #0
375f9d94: 0a000036     	beq	0x375f9e74 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x7f8> @ imm = #0xd8
375f9d98: f57ff05f     	dmb	sy
375f9d9c: e19bef9f     	ldrex	lr, [r11]
375f9da0: e24e1001     	sub	r1, lr, #1
375f9da4: e18bcf91     	strex	r12, r1, [r11]
375f9da8: e35c0000     	cmp	r12, #0
375f9dac: 1afffffa     	bne	0x375f9d9c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x720> @ imm = #-0x18
375f9db0: f57ff05f     	dmb	sy
375f9db4: e35e0000     	cmp	lr, #0
375f9db8: cafffe6b     	bgt	0x375f976c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0xf0> @ imm = #-0x654
375f9dbc: e1a01005     	mov	r1, r5
375f9dc0: ebfff60a     	bl	0x375f75f0 <_ZNSs4_Rep10_M_destroyERKSaIcE@plt> @ imm = #-0x27d8
375f9dc4: eafffe68     	b	0x375f976c <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0xf0> @ imm = #-0x660
375f9dc8: ebfff530     	bl	0x375f7290 <__stack_chk_fail@plt> @ imm = #-0x2b40
375f9dcc: e59d2048     	ldr	r2, [sp, #0x48]
375f9dd0: e28d1030     	add	r1, sp, #48
375f9dd4: e242000c     	sub	r0, r2, #12
375f9dd8: ebfff5bf     	bl	0x375f74dc <_ZNSs4_Rep10_M_disposeERKSaIcE@plt> @ imm = #-0x2904
375f9ddc: e1a00008     	mov	r0, r8
375f9de0: ebfff62c     	bl	0x375f7698 <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x2750
375f9de4: e1a00009     	mov	r0, r9
375f9de8: ebfff5a3     	bl	0x375f747c <_ZN7QStringD1Ev@plt> @ imm = #-0x2974
375f9dec: ebfff5fc     	bl	0x375f75e4 <__cxa_end_cleanup@plt> @ imm = #-0x2810
375f9df0: e1a00005     	mov	r0, r5
375f9df4: ebfff4e3     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2c74
375f9df8: eafffff7     	b	0x375f9ddc <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x760> @ imm = #-0x24
375f9dfc: eafffff6     	b	0x375f9ddc <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x760> @ imm = #-0x28
375f9e00: e1a00005     	mov	r0, r5
375f9e04: ebfff59c     	bl	0x375f747c <_ZN7QStringD1Ev@plt> @ imm = #-0x2990
375f9e08: e1a00008     	mov	r0, r8
375f9e0c: ebfff59d     	bl	0x375f7488 <_ZN5QListI8QVariantED1Ev@plt> @ imm = #-0x298c
375f9e10: e1a00006     	mov	r0, r6
375f9e14: ebfff55f     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2a84
375f9e18: e1a00009     	mov	r0, r9
375f9e1c: ebfff55d     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2a8c
375f9e20: ebfff5ef     	bl	0x375f75e4 <__cxa_end_cleanup@plt> @ imm = #-0x2844
375f9e24: eaffffee     	b	0x375f9de4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x768> @ imm = #-0x48
375f9e28: e1a00005     	mov	r0, r5
375f9e2c: ebfff559     	bl	0x375f7398 <_ZN8QVariantD1Ev@plt> @ imm = #-0x2a9c
375f9e30: eafffff4     	b	0x375f9e08 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x78c> @ imm = #-0x30
375f9e34: e28d802c     	add	r8, sp, #44
375f9e38: eafffff2     	b	0x375f9e08 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x78c> @ imm = #-0x38
375f9e3c: eafffff1     	b	0x375f9e08 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x78c> @ imm = #-0x3c
375f9e40: eafffff8     	b	0x375f9e28 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x7ac> @ imm = #-0x20
375f9e44: eaffffed     	b	0x375f9e00 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x784> @ imm = #-0x4c
375f9e48: e28d0034     	add	r0, sp, #52
375f9e4c: e28d802c     	add	r8, sp, #44
375f9e50: ebfff4cc     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2cd0
375f9e54: eaffffeb     	b	0x375f9e08 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x78c> @ imm = #-0x54
375f9e58: e28d0034     	add	r0, sp, #52
375f9e5c: ebfff4c9     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2cdc
375f9e60: eaffffe8     	b	0x375f9e08 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x78c> @ imm = #-0x60
375f9e64: e1a00005     	mov	r0, r5
375f9e68: ebfff4c6     	bl	0x375f7188 <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2ce8
375f9e6c: ebfff5dc     	bl	0x375f75e4 <__cxa_end_cleanup@plt> @ imm = #-0x2890
375f9e70: eafffffb     	b	0x375f9e64 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x7e8> @ imm = #-0x14
375f9e74: e51e3004     	ldr	r3, [lr, #-0x4]
375f9e78: e2432001     	sub	r2, r3, #1
375f9e7c: e50e2004     	str	r2, [lr, #-0x4]
375f9e80: e1a0e003     	mov	lr, r3
375f9e84: eaffffca     	b	0x375f9db4 <_ZN18HMIMasterClientLib21disconnectFromServiceEv+0x738> @ imm = #-0xd8
375f9e88: 00012ef4     	strdeq	r2, r3, [r1], -r4
375f9e8c: 0000030c     	andeq	r0, r0, r12, lsl #6
375f9e90: 00008cfc     	strdeq	r8, r9, [r0], -r12
375f9e94: 00008cdc     	ldrdeq	r8, r9, [r0], -r12
375f9e98: 00000248     	andeq	r0, r0, r8, asr #4
375f9e9c: 00008d80     	andeq	r8, r0, r0, lsl #27
375f9ea0: 000002b8     	strheq	r0, [r0], -r8
375f9ea4: 00000364     	andeq	r0, r0, r4, ror #6
375f9ea8: 0000022c     	andeq	r0, r0, r12, lsr #4
375f9eac: 000002cc     	andeq	r0, r0, r12, asr #5
375f9eb0: 00000328     	andeq	r0, r0, r8, lsr #6
375f9eb4: 00008894     	muleq	r0, r4, r8
375f9eb8: 00000380     	andeq	r0, r0, r0, lsl #7
375f9ebc: 00000350     	andeq	r0, r0, r0, asr r3
375f9ec0: 0000882c     	andeq	r8, r0, r12, lsr #16
375f9ec4: 000002bc     	strheq	r0, [r0], -r12
375f9ec8: 00000354     	andeq	r0, r0, r4, asr r3
375f9ecc: 0000875c     	andeq	r8, r0, r12, asr r7
375f9ed0: 000086f0     	strdeq	r8, r9, [r0], -r0
375f9ed4: 000002f4     	strdeq	r0, r1, [r0], -r4
