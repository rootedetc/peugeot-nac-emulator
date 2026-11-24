
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Domains/libHmiAfwkBase.so.1.0.0:	file format elf32-littlearm

Disassembly of section .init:

375238e8 <_init>:
375238e8: e92d4008     	push	{r3, lr}
375238ec: eb0000c2     	bl	0x37523bfc              @ imm = #0x308
375238f0: e8bd8008     	pop	{r3, pc}

Disassembly of section .plt:

375238f4 <.plt>:
375238f4: e52de004     	str	lr, [sp, #-0x4]!
375238f8: e59fe004     	ldr	lr, [pc, #0x4]          @ 0x37523904 <.plt+0x10>
375238fc: e08fe00e     	add	lr, pc, lr
37523900: e5bef008     	ldr	pc, [lr, #0x8]!
37523904: 0000db74     	andeq	sp, r0, r4, ror r11

37523908 <_ZN11HmiAfwkBase19sgnRegistrationDoneEy@plt>:
37523908: e28fc600     	add	r12, pc, #0, #12
3752390c: e28cca0d     	add	r12, r12, #53248
37523910: e5bcfb74     	ldr	pc, [r12, #0xb74]!

37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt>:
37523914: e28fc600     	add	r12, pc, #0, #12
37523918: e28cca0d     	add	r12, r12, #53248
3752391c: e5bcfb6c     	ldr	pc, [r12, #0xb6c]!

37523920 <_ZN7QString13toUtf8_helperERKS_@plt>:
37523920: e28fc600     	add	r12, pc, #0, #12
37523924: e28cca0d     	add	r12, r12, #53248
37523928: e5bcfb64     	ldr	pc, [r12, #0xb64]!

3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt>:
3752392c: e28fc600     	add	r12, pc, #0, #12
37523930: e28cca0d     	add	r12, r12, #53248
37523934: e5bcfb5c     	ldr	pc, [r12, #0xb5c]!

37523938 <_ZN11HmiAfwkBase19sgnStartApplicationEv@plt>:
37523938: e28fc600     	add	r12, pc, #0, #12
3752393c: e28cca0d     	add	r12, r12, #53248
37523940: e5bcfb54     	ldr	pc, [r12, #0xb54]!

37523944 <_ZN11HmiAfwkBase21sgnUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE@plt>:
37523944: e28fc600     	add	r12, pc, #0, #12
37523948: e28cca0d     	add	r12, r12, #53248
3752394c: e5bcfb4c     	ldr	pc, [r12, #0xb4c]!

37523950 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt>:
37523950: e28fc600     	add	r12, pc, #0, #12
37523954: e28cca0d     	add	r12, r12, #53248
37523958: e5bcfb44     	ldr	pc, [r12, #0xb44]!

3752395c <_ZN11HmiAfwkBase31sgnApplicationMetadataAvailableEN26NApplicationControlService20SApplicationMetadataE@plt>:
3752395c: e28fc600     	add	r12, pc, #0, #12
37523960: e28cca0d     	add	r12, r12, #53248
37523964: e5bcfb3c     	ldr	pc, [r12, #0xb3c]!

37523968 <_ZN6QDebugD1Ev@plt>:
37523968: e28fc600     	add	r12, pc, #0, #12
3752396c: e28cca0d     	add	r12, r12, #53248
37523970: e5bcfb34     	ldr	pc, [r12, #0xb34]!

37523974 <_ZN26NApplicationControlService20SApplicationMetadataD1Ev@plt>:
37523974: e28fc600     	add	r12, pc, #0, #12
37523978: e28cca0d     	add	r12, r12, #53248
3752397c: e5bcfb2c     	ldr	pc, [r12, #0xb2c]!

37523980 <_ZN11HmiAfwkBase21sgnUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE@plt>:
37523980: e28fc600     	add	r12, pc, #0, #12
37523984: e28cca0d     	add	r12, r12, #53248
37523988: e5bcfb24     	ldr	pc, [r12, #0xb24]!

3752398c <_ZN6logger9LogBufferlsEy@plt>:
3752398c: e28fc600     	add	r12, pc, #0, #12
37523990: e28cca0d     	add	r12, r12, #53248
37523994: e5bcfb1c     	ldr	pc, [r12, #0xb1c]!

37523998 <_ZNK11QObjectData17dynamicMetaObjectEv@plt>:
37523998: e28fc600     	add	r12, pc, #0, #12
3752399c: e28cca0d     	add	r12, r12, #53248
375239a0: e5bcfb14     	ldr	pc, [r12, #0xb14]!

375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt>:
375239a4: e28fc600     	add	r12, pc, #0, #12
375239a8: e28cca0d     	add	r12, r12, #53248
375239ac: e5bcfb0c     	ldr	pc, [r12, #0xb0c]!

375239b0 <_ZN11HmiAfwkBase12sgnHMIPausedEv@plt>:
375239b0: e28fc600     	add	r12, pc, #0, #12
375239b4: e28cca0d     	add	r12, r12, #53248
375239b8: e5bcfb04     	ldr	pc, [r12, #0xb04]!

375239bc <_ZN6logger9LogBufferD1Ev@plt>:
375239bc: e28fc600     	add	r12, pc, #0, #12
375239c0: e28cca0d     	add	r12, r12, #53248
375239c4: e5bcfafc     	ldr	pc, [r12, #0xafc]!

375239c8 <_ZN11QTextStreamlsEi@plt>:
375239c8: e28fc600     	add	r12, pc, #0, #12
375239cc: e28cca0d     	add	r12, r12, #53248
375239d0: e5bcfaf4     	ldr	pc, [r12, #0xaf4]!

375239d4 <_ZN6logger9LogBufferlsEi@plt>:
375239d4: e28fc600     	add	r12, pc, #0, #12
375239d8: e28cca0d     	add	r12, r12, #53248
375239dc: e5bcfaec     	ldr	pc, [r12, #0xaec]!

375239e0 <_ZN7QString16fromAscii_helperEPKci@plt>:
375239e0: e28fc600     	add	r12, pc, #0, #12
375239e4: e28cca0d     	add	r12, r12, #53248
375239e8: e5bcfae4     	ldr	pc, [r12, #0xae4]!

375239ec <_ZNSs4_Rep10_M_disposeERKSaIcE@plt>:
375239ec: e28fc600     	add	r12, pc, #0, #12
375239f0: e28cca0d     	add	r12, r12, #53248
375239f4: e5bcfadc     	ldr	pc, [r12, #0xadc]!

375239f8 <_ZN11HmiAfwkBase17sgnContextChangedEN26NApplicationControlService19SApplicationContextE@plt>:
375239f8: e28fc600     	add	r12, pc, #0, #12
375239fc: e28cca0d     	add	r12, r12, #53248
37523a00: e5bcfad4     	ldr	pc, [r12, #0xad4]!

37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt>:
37523a04: e28fc600     	add	r12, pc, #0, #12
37523a08: e28cca0d     	add	r12, r12, #53248
37523a0c: e5bcfacc     	ldr	pc, [r12, #0xacc]!

37523a10 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv@plt>:
37523a10: e28fc600     	add	r12, pc, #0, #12
37523a14: e28cca0d     	add	r12, r12, #53248
37523a18: e5bcfac4     	ldr	pc, [r12, #0xac4]!

37523a1c <_ZNSs4_Rep10_M_destroyERKSaIcE@plt>:
37523a1c: e28fc600     	add	r12, pc, #0, #12
37523a20: e28cca0d     	add	r12, r12, #53248
37523a24: e5bcfabc     	ldr	pc, [r12, #0xabc]!

37523a28 <_ZN11HmiAfwkBase22sgnUserSynchronizationEN20NUserSwitchDetection10SHumanUserE@plt>:
37523a28: e28fc600     	add	r12, pc, #0, #12
37523a2c: e28cca0d     	add	r12, r12, #53248
37523a30: e5bcfab4     	ldr	pc, [r12, #0xab4]!

37523a34 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv@plt>:
37523a34: e28fc600     	add	r12, pc, #0, #12
37523a38: e28cca0d     	add	r12, r12, #53248
37523a3c: e5bcfaac     	ldr	pc, [r12, #0xaac]!

37523a40 <_ZN11HmiAfwkBase18sgnConfirmUserStopEi@plt>:
37523a40: e28fc600     	add	r12, pc, #0, #12
37523a44: e28cca0d     	add	r12, r12, #53248
37523a48: e5bcfaa4     	ldr	pc, [r12, #0xaa4]!

37523a4c <_ZN13IServiceWatch14serviceStartedEv@plt>:
37523a4c: e28fc600     	add	r12, pc, #0, #12
37523a50: e28cca0d     	add	r12, r12, #53248
37523a54: e5bcfa9c     	ldr	pc, [r12, #0xa9c]!

37523a58 <_ZdlPv@plt>:
37523a58: e28fc600     	add	r12, pc, #0, #12
37523a5c: e28cca0d     	add	r12, r12, #53248
37523a60: e5bcfa94     	ldr	pc, [r12, #0xa94]!

37523a64 <_ZN11HmiAfwkBaseD1Ev@plt>:
37523a64: e28fc600     	add	r12, pc, #0, #12
37523a68: e28cca0d     	add	r12, r12, #53248
37523a6c: e5bcfa8c     	ldr	pc, [r12, #0xa8c]!

37523a70 <_ZN11HmiAfwkBase13sgnHMIStoppedEv@plt>:
37523a70: e28fc600     	add	r12, pc, #0, #12
37523a74: e28cca0d     	add	r12, r12, #53248
37523a78: e5bcfa84     	ldr	pc, [r12, #0xa84]!

37523a7c <_ZN11QTextStreamlsEc@plt>:
37523a7c: e28fc600     	add	r12, pc, #0, #12
37523a80: e28cca0d     	add	r12, r12, #53248
37523a84: e5bcfa7c     	ldr	pc, [r12, #0xa7c]!

37523a88 <__stack_chk_fail@plt>:
37523a88: e28fc600     	add	r12, pc, #0, #12
37523a8c: e28cca0d     	add	r12, r12, #53248
37523a90: e5bcfa74     	ldr	pc, [r12, #0xa74]!

37523a94 <__cxa_end_cleanup@plt>:
37523a94: e28fc600     	add	r12, pc, #0, #12
37523a98: e28cca0d     	add	r12, r12, #53248
37523a9c: e5bcfa6c     	ldr	pc, [r12, #0xa6c]!

37523aa0 <_ZN6logger9LogBufferlsERKSs@plt>:
37523aa0: e28fc600     	add	r12, pc, #0, #12
37523aa4: e28cca0d     	add	r12, r12, #53248
37523aa8: e5bcfa64     	ldr	pc, [r12, #0xa64]!

37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt>:
37523aac: e28fc600     	add	r12, pc, #0, #12
37523ab0: e28cca0d     	add	r12, r12, #53248
37523ab4: e5bcfa5c     	ldr	pc, [r12, #0xa5c]!

37523ab8 <_ZN13IServiceWatch14serviceStoppedEv@plt>:
37523ab8: e28fc600     	add	r12, pc, #0, #12
37523abc: e28cca0d     	add	r12, r12, #53248
37523ac0: e5bcfa54     	ldr	pc, [r12, #0xa54]!

37523ac4 <_ZN11HmiAfwkBase20sgnConfirmUserChangeEi@plt>:
37523ac4: e28fc600     	add	r12, pc, #0, #12
37523ac8: e28cca0d     	add	r12, r12, #53248
37523acc: e5bcfa4c     	ldr	pc, [r12, #0xa4c]!

37523ad0 <_ZN7QStringaSERKS_@plt>:
37523ad0: e28fc600     	add	r12, pc, #0, #12
37523ad4: e28cca0d     	add	r12, r12, #53248
37523ad8: e5bcfa44     	ldr	pc, [r12, #0xa44]!

37523adc <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv@plt>:
37523adc: e28fc600     	add	r12, pc, #0, #12
37523ae0: e28cca0d     	add	r12, r12, #53248
37523ae4: e5bcfa3c     	ldr	pc, [r12, #0xa3c]!

37523ae8 <_ZN7QObjectC2EPS_@plt>:
37523ae8: e28fc600     	add	r12, pc, #0, #12
37523aec: e28cca0d     	add	r12, r12, #53248
37523af0: e5bcfa34     	ldr	pc, [r12, #0xa34]!

37523af4 <_ZN7QString15fromUtf8_helperEPKci@plt>:
37523af4: e28fc600     	add	r12, pc, #0, #12
37523af8: e28cca0d     	add	r12, r12, #53248
37523afc: e5bcfa2c     	ldr	pc, [r12, #0xa2c]!

37523b00 <_ZN11HmiAfwkBase11sgnUserStopEN20NUserSwitchDetection10SHumanUserE@plt>:
37523b00: e28fc600     	add	r12, pc, #0, #12
37523b04: e28cca0d     	add	r12, r12, #53248
37523b08: e5bcfa24     	ldr	pc, [r12, #0xa24]!

37523b0c <_ZN10QByteArrayD1Ev@plt>:
37523b0c: e28fc600     	add	r12, pc, #0, #12
37523b10: e28cca0d     	add	r12, r12, #53248
37523b14: e5bcfa1c     	ldr	pc, [r12, #0xa1c]!

37523b18 <_ZN11HmiAfwkBase19sgnPauseApplicationEv@plt>:
37523b18: e28fc600     	add	r12, pc, #0, #12
37523b1c: e28cca0d     	add	r12, r12, #53248
37523b20: e5bcfa14     	ldr	pc, [r12, #0xa14]!

37523b24 <_ZN11HmiAfwkBase15sgnControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE@plt>:
37523b24: e28fc600     	add	r12, pc, #0, #12
37523b28: e28cca0d     	add	r12, r12, #53248
37523b2c: e5bcfa0c     	ldr	pc, [r12, #0xa0c]!

37523b30 <_ZN7QObject11qt_metacastEPKc@plt>:
37523b30: e28fc600     	add	r12, pc, #0, #12
37523b34: e28cca0d     	add	r12, r12, #53248
37523b38: e5bcfa04     	ldr	pc, [r12, #0xa04]!

37523b3c <_ZN10QByteArrayaSERKS_@plt>:
37523b3c: e28fc600     	add	r12, pc, #0, #12
37523b40: e28cca0d     	add	r12, r12, #53248
37523b44: e5bcf9fc     	ldr	pc, [r12, #0x9fc]!

37523b48 <_ZN11HmiAfwkBase13sgnHMIStartedEv@plt>:
37523b48: e28fc600     	add	r12, pc, #0, #12
37523b4c: e28cca0d     	add	r12, r12, #53248
37523b50: e5bcf9f4     	ldr	pc, [r12, #0x9f4]!

37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt>:
37523b54: e28fc600     	add	r12, pc, #0, #12
37523b58: e28cca0d     	add	r12, r12, #53248
37523b5c: e5bcf9ec     	ldr	pc, [r12, #0x9ec]!

37523b60 <__gxx_personality_v0@plt>:
37523b60: e28fc600     	add	r12, pc, #0, #12
37523b64: e28cca0d     	add	r12, r12, #53248
37523b68: e5bcf9e4     	ldr	pc, [r12, #0x9e4]!

37523b6c <_ZN11QTextStreamlsERK7QString@plt>:
37523b6c: e28fc600     	add	r12, pc, #0, #12
37523b70: e28cca0d     	add	r12, r12, #53248
37523b74: e5bcf9dc     	ldr	pc, [r12, #0x9dc]!

37523b78 <strcmp@plt>:
37523b78: e28fc600     	add	r12, pc, #0, #12
37523b7c: e28cca0d     	add	r12, r12, #53248
37523b80: e5bcf9d4     	ldr	pc, [r12, #0x9d4]!

37523b84 <_ZN7QObjectD2Ev@plt>:
37523b84: e28fc600     	add	r12, pc, #0, #12
37523b88: e28cca0d     	add	r12, r12, #53248
37523b8c: e5bcf9cc     	ldr	pc, [r12, #0x9cc]!

37523b90 <_ZNSsC1EPKcjRKSaIcE@plt>:
37523b90: e28fc600     	add	r12, pc, #0, #12
37523b94: e28cca0d     	add	r12, r12, #53248
37523b98: e5bcf9c4     	ldr	pc, [r12, #0x9c4]!

37523b9c <_ZN7QStringD1Ev@plt>:
37523b9c: e28fc600     	add	r12, pc, #0, #12
37523ba0: e28cca0d     	add	r12, r12, #53248
37523ba4: e5bcf9bc     	ldr	pc, [r12, #0x9bc]!

37523ba8 <_ZN11HmiAfwkBase18sgnStopApplicationEv@plt>:
37523ba8: e28fc600     	add	r12, pc, #0, #12
37523bac: e28cca0d     	add	r12, r12, #53248
37523bb0: e5bcf9b4     	ldr	pc, [r12, #0x9b4]!

37523bb4 <__gmon_start__@plt>:
37523bb4: e28fc600     	add	r12, pc, #0, #12
37523bb8: e28cca0d     	add	r12, r12, #53248
37523bbc: e5bcf9ac     	ldr	pc, [r12, #0x9ac]!

37523bc0 <__cxa_finalize@plt>:
37523bc0: e28fc600     	add	r12, pc, #0, #12
37523bc4: e28cca0d     	add	r12, r12, #53248
37523bc8: e5bcf9a4     	ldr	pc, [r12, #0x9a4]!

37523bcc <_ZN6logger9LogBufferlsEPKc@plt>:
37523bcc: e28fc600     	add	r12, pc, #0, #12
37523bd0: e28cca0d     	add	r12, r12, #53248
37523bd4: e5bcf99c     	ldr	pc, [r12, #0x99c]!

37523bd8 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE@plt>:
37523bd8: e28fc600     	add	r12, pc, #0, #12
37523bdc: e28cca0d     	add	r12, r12, #53248
37523be0: e5bcf994     	ldr	pc, [r12, #0x994]!

37523be4 <_ZNK14QMessageLogger8criticalEv@plt>:
37523be4: e28fc600     	add	r12, pc, #0, #12
37523be8: e28cca0d     	add	r12, r12, #53248
37523bec: e5bcf98c     	ldr	pc, [r12, #0x98c]!
37523bf0: e28fc600     	add	r12, pc, #0, #12
37523bf4: e28cca0d     	add	r12, r12, #53248
37523bf8: e5bcf984     	ldr	pc, [r12, #0x984]!

Disassembly of section .text:

37523bfc <.text>:
37523bfc: e59f3014     	ldr	r3, [pc, #0x14]         @ 0x37523c18 <.text+0x1c>
37523c00: e59f2014     	ldr	r2, [pc, #0x14]         @ 0x37523c1c <.text+0x20>
37523c04: e08f3003     	add	r3, pc, r3
37523c08: e7932002     	ldr	r2, [r3, r2]
37523c0c: e3520000     	cmp	r2, #0
37523c10: 012fff1e     	bxeq	lr
37523c14: eaffffe6     	b	0x37523bb4 <__gmon_start__@plt> @ imm = #-0x68
37523c18: 0000d86c     	andeq	sp, r0, r12, ror #16
37523c1c: 000001b8     	strheq	r0, [r0], -r8
37523c20: e59f203c     	ldr	r2, [pc, #0x3c]         @ 0x37523c64 <.text+0x68>
37523c24: e59f003c     	ldr	r0, [pc, #0x3c]         @ 0x37523c68 <.text+0x6c>
37523c28: e08f2002     	add	r2, pc, r2
37523c2c: e08f0000     	add	r0, pc, r0
37523c30: e2822003     	add	r2, r2, #3
37523c34: e0602002     	rsb	r2, r0, r2
37523c38: e92d4008     	push	{r3, lr}
37523c3c: e3520006     	cmp	r2, #6
37523c40: e59f3024     	ldr	r3, [pc, #0x24]         @ 0x37523c6c <.text+0x70>
37523c44: e08f3003     	add	r3, pc, r3
37523c48: 98bd8008     	popls	{r3, pc}
37523c4c: e59f201c     	ldr	r2, [pc, #0x1c]         @ 0x37523c70 <.text+0x74>
37523c50: e7933002     	ldr	r3, [r3, r2]
37523c54: e3530000     	cmp	r3, #0
37523c58: 08bd8008     	popeq	{r3, pc}
37523c5c: e12fff33     	blx	r3
37523c60: e8bd8008     	pop	{r3, pc}
37523c64: 0000da1c     	andeq	sp, r0, r12, lsl r10
37523c68: 0000da18     	andeq	sp, r0, r8, lsl r10
37523c6c: 0000d82c     	andeq	sp, r0, r12, lsr #16
37523c70: 000001ac     	andeq	r0, r0, r12, lsr #3
37523c74: e92d4008     	push	{r3, lr}
37523c78: e59f0040     	ldr	r0, [pc, #0x40]         @ 0x37523cc0 <.text+0xc4>
37523c7c: e59f3040     	ldr	r3, [pc, #0x40]         @ 0x37523cc4 <.text+0xc8>
37523c80: e08f0000     	add	r0, pc, r0
37523c84: e59f203c     	ldr	r2, [pc, #0x3c]         @ 0x37523cc8 <.text+0xcc>
37523c88: e08f3003     	add	r3, pc, r3
37523c8c: e0603003     	rsb	r3, r0, r3
37523c90: e08f2002     	add	r2, pc, r2
37523c94: e1a03143     	asr	r3, r3, #2
37523c98: e0833fa3     	add	r3, r3, r3, lsr #31
37523c9c: e1b030c3     	asrs	r3, r3, #1
37523ca0: 08bd8008     	popeq	{r3, pc}
37523ca4: e59f1020     	ldr	r1, [pc, #0x20]         @ 0x37523ccc <.text+0xd0>
37523ca8: e7922001     	ldr	r2, [r2, r1]
37523cac: e3520000     	cmp	r2, #0
37523cb0: 08bd8008     	popeq	{r3, pc}
37523cb4: e1a01003     	mov	r1, r3
37523cb8: e12fff32     	blx	r2
37523cbc: e8bd8008     	pop	{r3, pc}
37523cc0: 0000d9c4     	andeq	sp, r0, r4, asr #19
37523cc4: 0000d9bc     	strheq	sp, [r0], -r12
37523cc8: 0000d7e0     	andeq	sp, r0, r0, ror #15
37523ccc: 000001bc     	strheq	r0, [r0], -r12
37523cd0: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x37523d24 <.text+0x128>
37523cd4: e92d4008     	push	{r3, lr}
37523cd8: e08f2002     	add	r2, pc, r2
37523cdc: e59f3044     	ldr	r3, [pc, #0x44]         @ 0x37523d28 <.text+0x12c>
37523ce0: e5d22000     	ldrb	r2, [r2]
37523ce4: e08f3003     	add	r3, pc, r3
37523ce8: e3520000     	cmp	r2, #0
37523cec: 18bd8008     	popne	{r3, pc}
37523cf0: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x37523d2c <.text+0x130>
37523cf4: e7933002     	ldr	r3, [r3, r2]
37523cf8: e3530000     	cmp	r3, #0
37523cfc: 0a000002     	beq	0x37523d0c <.text+0x110> @ imm = #0x8
37523d00: e59f3028     	ldr	r3, [pc, #0x28]         @ 0x37523d30 <.text+0x134>
37523d04: e79f0003     	ldr	r0, [pc, r3]
37523d08: ebffffac     	bl	0x37523bc0 <__cxa_finalize@plt> @ imm = #-0x150
37523d0c: ebffffc3     	bl	0x37523c20 <.text+0x24> @ imm = #-0xf4
37523d10: e59f301c     	ldr	r3, [pc, #0x1c]         @ 0x37523d34 <.text+0x138>
37523d14: e3a02001     	mov	r2, #1
37523d18: e08f3003     	add	r3, pc, r3
37523d1c: e5c32000     	strb	r2, [r3]
37523d20: e8bd8008     	pop	{r3, pc}
37523d24: 0000d96c     	andeq	sp, r0, r12, ror #18
37523d28: 0000d78c     	andeq	sp, r0, r12, lsl #15
37523d2c: 000001c0     	andeq	r0, r0, r0, asr #3
37523d30: 0000d93c     	andeq	sp, r0, r12, lsr r9
37523d34: 0000d92c     	andeq	sp, r0, r12, lsr #18
37523d38: e59f0034     	ldr	r0, [pc, #0x34]         @ 0x37523d74 <.text+0x178>
37523d3c: e92d4008     	push	{r3, lr}
37523d40: e08f0000     	add	r0, pc, r0
37523d44: e59f302c     	ldr	r3, [pc, #0x2c]         @ 0x37523d78 <.text+0x17c>
37523d48: e5902000     	ldr	r2, [r0]
37523d4c: e08f3003     	add	r3, pc, r3
37523d50: e3520000     	cmp	r2, #0
37523d54: 0a000004     	beq	0x37523d6c <.text+0x170> @ imm = #0x10
37523d58: e59f201c     	ldr	r2, [pc, #0x1c]         @ 0x37523d7c <.text+0x180>
37523d5c: e7933002     	ldr	r3, [r3, r2]
37523d60: e3530000     	cmp	r3, #0
37523d64: 0a000000     	beq	0x37523d6c <.text+0x170> @ imm = #0x0
37523d68: e12fff33     	blx	r3
37523d6c: e8bd4008     	pop	{r3, lr}
37523d70: eaffffbf     	b	0x37523c74 <.text+0x78> @ imm = #-0x104
37523d74: 0000d498     	muleq	r0, r8, r4
37523d78: 0000d724     	andeq	sp, r0, r4, lsr #14
37523d7c: 00000170     	andeq	r0, r0, r0, ror r1

37523d80 <_ZN11HmiAfwkBaseD2Ev>:
37523d80: e59f3130     	ldr	r3, [pc, #0x130]        @ 0x37523eb8 <_ZN11HmiAfwkBaseD2Ev+0x138>
37523d84: e59f1130     	ldr	r1, [pc, #0x130]        @ 0x37523ebc <_ZN11HmiAfwkBaseD2Ev+0x13c>
37523d88: e08f3003     	add	r3, pc, r3
37523d8c: e59f212c     	ldr	r2, [pc, #0x12c]        @ 0x37523ec0 <_ZN11HmiAfwkBaseD2Ev+0x140>
37523d90: e92d4070     	push	{r4, r5, r6, lr}
37523d94: e1a04000     	mov	r4, r0
37523d98: e7936001     	ldr	r6, [r3, r1]
37523d9c: e24dd0d8     	sub	sp, sp, #216
37523da0: e5960000     	ldr	r0, [r6]
37523da4: e58d00d4     	str	r0, [sp, #0xd4]
37523da8: e7935002     	ldr	r5, [r3, r2]
37523dac: e285c008     	add	r12, r5, #8
37523db0: e584c000     	str	r12, [r4]
37523db4: ebfffefa     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x418
37523db8: e59f3104     	ldr	r3, [pc, #0x104]        @ 0x37523ec4 <_ZN11HmiAfwkBaseD2Ev+0x144>
37523dbc: e3a01004     	mov	r1, #4
37523dc0: e1a05000     	mov	r5, r0
37523dc4: e08f0003     	add	r0, pc, r3
37523dc8: ebffff04     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x3f0
37523dcc: e1a01005     	mov	r1, r5
37523dd0: e28d5008     	add	r5, sp, #8
37523dd4: e28d2004     	add	r2, sp, #4
37523dd8: e3a03004     	mov	r3, #4
37523ddc: e58d0004     	str	r0, [sp, #0x4]
37523de0: e1a00005     	mov	r0, r5
37523de4: ebfffeca     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x4d8
37523de8: e59f10d8     	ldr	r1, [pc, #0xd8]         @ 0x37523ec8 <_ZN11HmiAfwkBaseD2Ev+0x148>
37523dec: e1a00005     	mov	r0, r5
37523df0: e08f1001     	add	r1, pc, r1
37523df4: ebffff74     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x230
37523df8: e1a00005     	mov	r0, r5
37523dfc: ebfffeee     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x448
37523e00: e59d0004     	ldr	r0, [sp, #0x4]
37523e04: e5902000     	ldr	r2, [r0]
37523e08: e3520000     	cmp	r2, #0
37523e0c: 1a000012     	bne	0x37523e5c <_ZN11HmiAfwkBaseD2Ev+0xdc> @ imm = #0x48
37523e10: e3a01002     	mov	r1, #2
37523e14: e3a02004     	mov	r2, #4
37523e18: ebfffef9     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x41c
37523e1c: e5940020     	ldr	r0, [r4, #0x20]
37523e20: e590c000     	ldr	r12, [r0]
37523e24: e35c0000     	cmp	r12, #0
37523e28: 1a000016     	bne	0x37523e88 <_ZN11HmiAfwkBaseD2Ev+0x108> @ imm = #0x58
37523e2c: e3a01001     	mov	r1, #1
37523e30: e3a02004     	mov	r2, #4
37523e34: ebfffef2     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x438
37523e38: e1a00004     	mov	r0, r4
37523e3c: ebffff50     	bl	0x37523b84 <_ZN7QObjectD2Ev@plt> @ imm = #-0x2c0
37523e40: e1a00004     	mov	r0, r4
37523e44: e59d40d4     	ldr	r4, [sp, #0xd4]
37523e48: e5966000     	ldr	r6, [r6]
37523e4c: e1540006     	cmp	r4, r6
37523e50: 1a000017     	bne	0x37523eb4 <_ZN11HmiAfwkBaseD2Ev+0x134> @ imm = #0x5c
37523e54: e28dd0d8     	add	sp, sp, #216
37523e58: e8bd8070     	pop	{r4, r5, r6, pc}
37523e5c: e3720001     	cmn	r2, #1
37523e60: 0affffed     	beq	0x37523e1c <_ZN11HmiAfwkBaseD2Ev+0x9c> @ imm = #-0x4c
37523e64: e190ef9f     	ldrex	lr, [r0]
37523e68: e24ee001     	sub	lr, lr, #1
37523e6c: e1802f9e     	strex	r2, lr, [r0]
37523e70: e3320000     	teq	r2, #0
37523e74: 1afffffa     	bne	0x37523e64 <_ZN11HmiAfwkBaseD2Ev+0xe4> @ imm = #-0x18
37523e78: e35e0000     	cmp	lr, #0
37523e7c: 1affffe6     	bne	0x37523e1c <_ZN11HmiAfwkBaseD2Ev+0x9c> @ imm = #-0x68
37523e80: e59d0004     	ldr	r0, [sp, #0x4]
37523e84: eaffffe1     	b	0x37523e10 <_ZN11HmiAfwkBaseD2Ev+0x90> @ imm = #-0x7c
37523e88: e37c0001     	cmn	r12, #1
37523e8c: 0affffe9     	beq	0x37523e38 <_ZN11HmiAfwkBaseD2Ev+0xb8> @ imm = #-0x5c
37523e90: e1903f9f     	ldrex	r3, [r0]
37523e94: e2433001     	sub	r3, r3, #1
37523e98: e1802f93     	strex	r2, r3, [r0]
37523e9c: e3320000     	teq	r2, #0
37523ea0: 1afffffa     	bne	0x37523e90 <_ZN11HmiAfwkBaseD2Ev+0x110> @ imm = #-0x18
37523ea4: e3530000     	cmp	r3, #0
37523ea8: 1affffe2     	bne	0x37523e38 <_ZN11HmiAfwkBaseD2Ev+0xb8> @ imm = #-0x78
37523eac: e5940020     	ldr	r0, [r4, #0x20]
37523eb0: eaffffdd     	b	0x37523e2c <_ZN11HmiAfwkBaseD2Ev+0xac> @ imm = #-0x8c
37523eb4: ebfffef3     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x434
37523eb8: 0000d6e8     	andeq	sp, r0, r8, ror #13
37523ebc: 00000128     	andeq	r0, r0, r8, lsr #2
37523ec0: 00000144     	andeq	r0, r0, r4, asr #2
37523ec4: 000041e8     	andeq	r4, r0, r8, ror #3
37523ec8: 000041c4     	andeq	r4, r0, r4, asr #3

37523ecc <_ZN11HmiAfwkBaseD0Ev>:
37523ecc: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x37523f1c <_ZN11HmiAfwkBaseD0Ev+0x50>
37523ed0: e59f2048     	ldr	r2, [pc, #0x48]         @ 0x37523f20 <_ZN11HmiAfwkBaseD0Ev+0x54>
37523ed4: e08f3003     	add	r3, pc, r3
37523ed8: e92d4030     	push	{r4, r5, lr}
37523edc: e24dd00c     	sub	sp, sp, #12
37523ee0: e7934002     	ldr	r4, [r3, r2]
37523ee4: e1a05000     	mov	r5, r0
37523ee8: e5941000     	ldr	r1, [r4]
37523eec: e58d1004     	str	r1, [sp, #0x4]
37523ef0: ebfffedb     	bl	0x37523a64 <_ZN11HmiAfwkBaseD1Ev@plt> @ imm = #-0x494
37523ef4: e1a00005     	mov	r0, r5
37523ef8: ebfffed6     	bl	0x37523a58 <_ZdlPv@plt> @ imm = #-0x4a8
37523efc: e59dc004     	ldr	r12, [sp, #0x4]
37523f00: e5943000     	ldr	r3, [r4]
37523f04: e1a00005     	mov	r0, r5
37523f08: e15c0003     	cmp	r12, r3
37523f0c: 1a000001     	bne	0x37523f18 <_ZN11HmiAfwkBaseD0Ev+0x4c> @ imm = #0x4
37523f10: e28dd00c     	add	sp, sp, #12
37523f14: e8bd8030     	pop	{r4, r5, pc}
37523f18: ebfffeda     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x498
37523f1c: 0000d59c     	muleq	r0, r12, r5
37523f20: 00000128     	andeq	r0, r0, r8, lsr #2

37523f24 <_ZN11HmiAfwkBaseC2EP7QObject>:
37523f24: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
37523f28: e24dd0d8     	sub	sp, sp, #216
37523f2c: e59f5174     	ldr	r5, [pc, #0x174]        @ 0x375240a8 <_ZN11HmiAfwkBaseC2EP7QObject+0x184>
37523f30: e1a04000     	mov	r4, r0
37523f34: e59f3170     	ldr	r3, [pc, #0x170]        @ 0x375240ac <_ZN11HmiAfwkBaseC2EP7QObject+0x188>
37523f38: e3a07000     	mov	r7, #0
37523f3c: e08f5005     	add	r5, pc, r5
37523f40: e3e08000     	mvn	r8, #0
37523f44: e7956003     	ldr	r6, [r5, r3]
37523f48: e5962000     	ldr	r2, [r6]
37523f4c: e58d20d4     	str	r2, [sp, #0xd4]
37523f50: ebfffee4     	bl	0x37523ae8 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x470
37523f54: e59f0154     	ldr	r0, [pc, #0x154]        @ 0x375240b0 <_ZN11HmiAfwkBaseC2EP7QObject+0x18c>
37523f58: f2c00010     	vmov.i32	d16, #0x0
37523f5c: e59f1150     	ldr	r1, [pc, #0x150]        @ 0x375240b4 <_ZN11HmiAfwkBaseC2EP7QObject+0x190>
37523f60: e3a0c003     	mov	r12, #3
37523f64: e7953000     	ldr	r3, [r5, r0]
37523f68: edc40b04     	vstr	d16, [r4, #16]
37523f6c: e584c008     	str	r12, [r4, #0x8]
37523f70: e2832008     	add	r2, r3, #8
37523f74: e5847018     	str	r7, [r4, #0x18]
37523f78: e5842000     	str	r2, [r4]
37523f7c: e584701c     	str	r7, [r4, #0x1c]
37523f80: e7955001     	ldr	r5, [r5, r1]
37523f84: e5847028     	str	r7, [r4, #0x28]
37523f88: e5847030     	str	r7, [r4, #0x30]
37523f8c: e5845020     	str	r5, [r4, #0x20]
37523f90: e5847038     	str	r7, [r4, #0x38]
37523f94: e584703c     	str	r7, [r4, #0x3c]
37523f98: e5847040     	str	r7, [r4, #0x40]
37523f9c: e5c47044     	strb	r7, [r4, #0x44]
37523fa0: e5c47045     	strb	r7, [r4, #0x45]
37523fa4: e5c47046     	strb	r7, [r4, #0x46]
37523fa8: e5c47047     	strb	r7, [r4, #0x47]
37523fac: e5c47048     	strb	r7, [r4, #0x48]
37523fb0: e5c47049     	strb	r7, [r4, #0x49]
37523fb4: e5c4704a     	strb	r7, [r4, #0x4a]
37523fb8: e5848024     	str	r8, [r4, #0x24]
37523fbc: e584802c     	str	r8, [r4, #0x2c]
37523fc0: e5848034     	str	r8, [r4, #0x34]
37523fc4: ebfffe76     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x628
37523fc8: e59fe0e8     	ldr	lr, [pc, #0xe8]         @ 0x375240b8 <_ZN11HmiAfwkBaseC2EP7QObject+0x194>
37523fcc: e1a08000     	mov	r8, r0
37523fd0: e3a01004     	mov	r1, #4
37523fd4: e08f000e     	add	r0, pc, lr
37523fd8: ebfffe80     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x600
37523fdc: e28d5008     	add	r5, sp, #8
37523fe0: e28d7004     	add	r7, sp, #4
37523fe4: e58d0004     	str	r0, [sp, #0x4]
37523fe8: e1a01008     	mov	r1, r8
37523fec: e1a00005     	mov	r0, r5
37523ff0: e1a02007     	mov	r2, r7
37523ff4: e3a03004     	mov	r3, #4
37523ff8: ebfffe45     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x6ec
37523ffc: e59f10b8     	ldr	r1, [pc, #0xb8]         @ 0x375240bc <_ZN11HmiAfwkBaseC2EP7QObject+0x198>
37524000: e1a00005     	mov	r0, r5
37524004: e08f1001     	add	r1, pc, r1
37524008: ebfffeef     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x444
3752400c: e1a00005     	mov	r0, r5
37524010: ebfffe69     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x65c
37524014: e59d0004     	ldr	r0, [sp, #0x4]
37524018: e590c000     	ldr	r12, [r0]
3752401c: e35c0000     	cmp	r12, #0
37524020: 1a000009     	bne	0x3752404c <_ZN11HmiAfwkBaseC2EP7QObject+0x128> @ imm = #0x24
37524024: e3a01002     	mov	r1, #2
37524028: e3a02004     	mov	r2, #4
3752402c: ebfffe74     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x630
37524030: e59d20d4     	ldr	r2, [sp, #0xd4]
37524034: e1a00004     	mov	r0, r4
37524038: e5964000     	ldr	r4, [r6]
3752403c: e1520004     	cmp	r2, r4
37524040: 1a00000c     	bne	0x37524078 <_ZN11HmiAfwkBaseC2EP7QObject+0x154> @ imm = #0x30
37524044: e28dd0d8     	add	sp, sp, #216
37524048: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
3752404c: e37c0001     	cmn	r12, #1
37524050: 0afffff6     	beq	0x37524030 <_ZN11HmiAfwkBaseC2EP7QObject+0x10c> @ imm = #-0x28
37524054: e1907f9f     	ldrex	r7, [r0]
37524058: e2477001     	sub	r7, r7, #1
3752405c: e1802f97     	strex	r2, r7, [r0]
37524060: e3320000     	teq	r2, #0
37524064: 1afffffa     	bne	0x37524054 <_ZN11HmiAfwkBaseC2EP7QObject+0x130> @ imm = #-0x18
37524068: e3570000     	cmp	r7, #0
3752406c: 1affffef     	bne	0x37524030 <_ZN11HmiAfwkBaseC2EP7QObject+0x10c> @ imm = #-0x44
37524070: e59d0004     	ldr	r0, [sp, #0x4]
37524074: eaffffea     	b	0x37524024 <_ZN11HmiAfwkBaseC2EP7QObject+0x100> @ imm = #-0x58
37524078: ebfffe82     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x5f8
3752407c: e1a00005     	mov	r0, r5
37524080: ebfffe4d     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x6cc
37524084: e1a00007     	mov	r0, r7
37524088: ebfffec3     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x4f4
3752408c: e2840020     	add	r0, r4, #32
37524090: ebfffe9d     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x58c
37524094: e1a00004     	mov	r0, r4
37524098: ebfffeb9     	bl	0x37523b84 <_ZN7QObjectD2Ev@plt> @ imm = #-0x51c
3752409c: ebfffe7c     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x610
375240a0: eafffff7     	b	0x37524084 <_ZN11HmiAfwkBaseC2EP7QObject+0x160> @ imm = #-0x24
375240a4: eafffff8     	b	0x3752408c <_ZN11HmiAfwkBaseC2EP7QObject+0x168> @ imm = #-0x20
375240a8: 0000d534     	andeq	sp, r0, r4, lsr r5
375240ac: 00000128     	andeq	r0, r0, r8, lsr #2
375240b0: 00000144     	andeq	r0, r0, r4, asr #2
375240b4: 00000150     	andeq	r0, r0, r0, asr r1
375240b8: 00003fd8     	ldrdeq	r3, r4, [r0], -r8
375240bc: 00003fc4     	andeq	r3, r0, r4, asr #31

375240c0 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE>:
375240c0: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
375240c4: e24dd0fc     	sub	sp, sp, #252
375240c8: e59f4320     	ldr	r4, [pc, #0x320]        @ 0x375243f0 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x330>
375240cc: e1a09001     	mov	r9, r1
375240d0: e59f331c     	ldr	r3, [pc, #0x31c]        @ 0x375243f4 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x334>
375240d4: e28d5028     	add	r5, sp, #40
375240d8: e08f4004     	add	r4, pc, r4
375240dc: e28db014     	add	r11, sp, #20
375240e0: e7946003     	ldr	r6, [r4, r3]
375240e4: e5960000     	ldr	r0, [r6]
375240e8: e58d00f4     	str	r0, [sp, #0xf4]
375240ec: ebfffe2c     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x750
375240f0: e59f1300     	ldr	r1, [pc, #0x300]        @ 0x375243f8 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x338>
375240f4: e1a07000     	mov	r7, r0
375240f8: e08f0001     	add	r0, pc, r1
375240fc: e3a01004     	mov	r1, #4
37524100: ebfffe36     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x728
37524104: e1a01007     	mov	r1, r7
37524108: e1a0200b     	mov	r2, r11
3752410c: e3a03004     	mov	r3, #4
37524110: e58d0014     	str	r0, [sp, #0x14]
37524114: e1a00005     	mov	r0, r5
37524118: ebfffdfd     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x80c
3752411c: e59f22d8     	ldr	r2, [pc, #0x2d8]        @ 0x375243fc <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x33c>
37524120: e1a00005     	mov	r0, r5
37524124: e08f1002     	add	r1, pc, r2
37524128: ebfffea7     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x564
3752412c: e28da01c     	add	r10, sp, #28
37524130: e1a07000     	mov	r7, r0
37524134: e1a01009     	mov	r1, r9
37524138: e1a0000a     	mov	r0, r10
3752413c: ebfffdf7     	bl	0x37523920 <_ZN7QString13toUtf8_helperERKS_@plt> @ imm = #-0x824
37524140: e59de01c     	ldr	lr, [sp, #0x1c]
37524144: e28d8018     	add	r8, sp, #24
37524148: e28d3008     	add	r3, sp, #8
3752414c: e1a00008     	mov	r0, r8
37524150: e59ec00c     	ldr	r12, [lr, #0xc]
37524154: e59e2004     	ldr	r2, [lr, #0x4]
37524158: e08e100c     	add	r1, lr, r12
3752415c: ebfffe8b     	bl	0x37523b90 <_ZNSsC1EPKcjRKSaIcE@plt> @ imm = #-0x5d4
37524160: e59d001c     	ldr	r0, [sp, #0x1c]
37524164: e590a000     	ldr	r10, [r0]
37524168: e35a0000     	cmp	r10, #0
3752416c: 1a00003d     	bne	0x37524268 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x1a8> @ imm = #0xf4
37524170: e3a01001     	mov	r1, #1
37524174: e3a02004     	mov	r2, #4
37524178: ebfffe21     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x77c
3752417c: e1a01008     	mov	r1, r8
37524180: e1a00007     	mov	r0, r7
37524184: ebfffe45     	bl	0x37523aa0 <_ZN6logger9LogBufferlsERKSs@plt> @ imm = #-0x6ec
37524188: e59f0270     	ldr	r0, [pc, #0x270]        @ 0x37524400 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x340>
3752418c: e59de018     	ldr	lr, [sp, #0x18]
37524190: e7948000     	ldr	r8, [r4, r0]
37524194: e24e000c     	sub	r0, lr, #12
37524198: e1500008     	cmp	r0, r8
3752419c: 1a000064     	bne	0x37524334 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x274> @ imm = #0x190
375241a0: e1a00007     	mov	r0, r7
375241a4: e59f7258     	ldr	r7, [pc, #0x258]        @ 0x37524404 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x344>
375241a8: e08f1007     	add	r1, pc, r7
375241ac: ebfffe86     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x5e8
375241b0: e28da024     	add	r10, sp, #36
375241b4: e1a07000     	mov	r7, r0
375241b8: e2891008     	add	r1, r9, #8
375241bc: e1a0000a     	mov	r0, r10
375241c0: ebfffdd6     	bl	0x37523920 <_ZN7QString13toUtf8_helperERKS_@plt> @ imm = #-0x8a8
375241c4: e59de024     	ldr	lr, [sp, #0x24]
375241c8: e28d9020     	add	r9, sp, #32
375241cc: e28d3010     	add	r3, sp, #16
375241d0: e1a00009     	mov	r0, r9
375241d4: e59e100c     	ldr	r1, [lr, #0xc]
375241d8: e59e2004     	ldr	r2, [lr, #0x4]
375241dc: e08e1001     	add	r1, lr, r1
375241e0: ebfffe6a     	bl	0x37523b90 <_ZNSsC1EPKcjRKSaIcE@plt> @ imm = #-0x658
375241e4: e59d0024     	ldr	r0, [sp, #0x24]
375241e8: e5902000     	ldr	r2, [r0]
375241ec: e3520000     	cmp	r2, #0
375241f0: 1a000032     	bne	0x375242c0 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x200> @ imm = #0xc8
375241f4: e3a01001     	mov	r1, #1
375241f8: e3a02004     	mov	r2, #4
375241fc: ebfffe00     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x800
37524200: e1a01009     	mov	r1, r9
37524204: e1a00007     	mov	r0, r7
37524208: ebfffe24     	bl	0x37523aa0 <_ZN6logger9LogBufferlsERKSs@plt> @ imm = #-0x770
3752420c: e59dc020     	ldr	r12, [sp, #0x20]
37524210: e24c000c     	sub	r0, r12, #12
37524214: e1500008     	cmp	r0, r8
37524218: 1a000034     	bne	0x375242f0 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x230> @ imm = #0xd0
3752421c: e59fa1e4     	ldr	r10, [pc, #0x1e4]       @ 0x37524408 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x348>
37524220: e1a00007     	mov	r0, r7
37524224: e08f100a     	add	r1, pc, r10
37524228: ebfffe67     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x664
3752422c: e1a00005     	mov	r0, r5
37524230: ebfffde1     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x87c
37524234: e59d0014     	ldr	r0, [sp, #0x14]
37524238: e5905000     	ldr	r5, [r0]
3752423c: e3550000     	cmp	r5, #0
37524240: 1a000013     	bne	0x37524294 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x1d4> @ imm = #0x4c
37524244: e3a01002     	mov	r1, #2
37524248: e3a02004     	mov	r2, #4
3752424c: ebfffdec     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x850
37524250: e59d00f4     	ldr	r0, [sp, #0xf4]
37524254: e5966000     	ldr	r6, [r6]
37524258: e1500006     	cmp	r0, r6
3752425c: 1a000022     	bne	0x375242ec <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x22c> @ imm = #0x88
37524260: e28dd0fc     	add	sp, sp, #252
37524264: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
37524268: e37a0001     	cmn	r10, #1
3752426c: 0affffc2     	beq	0x3752417c <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0xbc> @ imm = #-0xf8
37524270: e1903f9f     	ldrex	r3, [r0]
37524274: e2433001     	sub	r3, r3, #1
37524278: e1801f93     	strex	r1, r3, [r0]
3752427c: e3310000     	teq	r1, #0
37524280: 1afffffa     	bne	0x37524270 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x1b0> @ imm = #-0x18
37524284: e3530000     	cmp	r3, #0
37524288: 1affffbb     	bne	0x3752417c <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0xbc> @ imm = #-0x114
3752428c: e59d001c     	ldr	r0, [sp, #0x1c]
37524290: eaffffb6     	b	0x37524170 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0xb0> @ imm = #-0x128
37524294: e3750001     	cmn	r5, #1
37524298: 0affffec     	beq	0x37524250 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x190> @ imm = #-0x50
3752429c: e190bf9f     	ldrex	r11, [r0]
375242a0: e24bb001     	sub	r11, r11, #1
375242a4: e1802f9b     	strex	r2, r11, [r0]
375242a8: e3320000     	teq	r2, #0
375242ac: 1afffffa     	bne	0x3752429c <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x1dc> @ imm = #-0x18
375242b0: e35b0000     	cmp	r11, #0
375242b4: 1affffe5     	bne	0x37524250 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x190> @ imm = #-0x6c
375242b8: e59d0014     	ldr	r0, [sp, #0x14]
375242bc: eaffffe0     	b	0x37524244 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x184> @ imm = #-0x80
375242c0: e3720001     	cmn	r2, #1
375242c4: 0affffcd     	beq	0x37524200 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x140> @ imm = #-0xcc
375242c8: e1903f9f     	ldrex	r3, [r0]
375242cc: e2433001     	sub	r3, r3, #1
375242d0: e1802f93     	strex	r2, r3, [r0]
375242d4: e3320000     	teq	r2, #0
375242d8: 1afffffa     	bne	0x375242c8 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x208> @ imm = #-0x18
375242dc: e3530000     	cmp	r3, #0
375242e0: 1affffc6     	bne	0x37524200 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x140> @ imm = #-0xe8
375242e4: e59d0024     	ldr	r0, [sp, #0x24]
375242e8: eaffffc1     	b	0x375241f4 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x134> @ imm = #-0xfc
375242ec: ebfffde5     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x86c
375242f0: e59f8114     	ldr	r8, [pc, #0x114]        @ 0x3752440c <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x34c>
375242f4: e280e008     	add	lr, r0, #8
375242f8: e7944008     	ldr	r4, [r4, r8]
375242fc: e3540000     	cmp	r4, #0
37524300: 0a000035     	beq	0x375243dc <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x31c> @ imm = #0xd4
37524304: f57ff05f     	dmb	sy
37524308: e19e2f9f     	ldrex	r2, [lr]
3752430c: e2423001     	sub	r3, r2, #1
37524310: e18ecf93     	strex	r12, r3, [lr]
37524314: e35c0000     	cmp	r12, #0
37524318: 1afffffa     	bne	0x37524308 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x248> @ imm = #-0x18
3752431c: f57ff05f     	dmb	sy
37524320: e3520000     	cmp	r2, #0
37524324: caffffbc     	bgt	0x3752421c <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x15c> @ imm = #-0x110
37524328: e1a0100a     	mov	r1, r10
3752432c: ebfffdba     	bl	0x37523a1c <_ZNSs4_Rep10_M_destroyERKSaIcE@plt> @ imm = #-0x918
37524330: eaffffb9     	b	0x3752421c <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x15c> @ imm = #-0x11c
37524334: e59f10d0     	ldr	r1, [pc, #0xd0]         @ 0x3752440c <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x34c>
37524338: e2802008     	add	r2, r0, #8
3752433c: e794c001     	ldr	r12, [r4, r1]
37524340: e35c0000     	cmp	r12, #0
37524344: 0a000013     	beq	0x37524398 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x2d8> @ imm = #0x4c
37524348: f57ff05f     	dmb	sy
3752434c: e192ef9f     	ldrex	lr, [r2]
37524350: e24e1001     	sub	r1, lr, #1
37524354: e182cf91     	strex	r12, r1, [r2]
37524358: e35c0000     	cmp	r12, #0
3752435c: 1afffffa     	bne	0x3752434c <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x28c> @ imm = #-0x18
37524360: f57ff05f     	dmb	sy
37524364: e35e0000     	cmp	lr, #0
37524368: caffff8c     	bgt	0x375241a0 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0xe0> @ imm = #-0x1d0
3752436c: e28d1024     	add	r1, sp, #36
37524370: ebfffda9     	bl	0x37523a1c <_ZNSs4_Rep10_M_destroyERKSaIcE@plt> @ imm = #-0x95c
37524374: eaffff89     	b	0x375241a0 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0xe0> @ imm = #-0x1dc
37524378: e1a0000a     	mov	r0, r10
3752437c: ebfffde2     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x878
37524380: e1a00005     	mov	r0, r5
37524384: ebfffd8c     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x9d0
37524388: e1a0000b     	mov	r0, r11
3752438c: ebfffe02     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x7f8
37524390: ebfffdbf     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x904
37524394: eafffff9     	b	0x37524380 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x2c0> @ imm = #-0x1c
37524398: e51ea004     	ldr	r10, [lr, #-0x4]
3752439c: e24a3001     	sub	r3, r10, #1
375243a0: e50e3004     	str	r3, [lr, #-0x4]
375243a4: e1a0e00a     	mov	lr, r10
375243a8: eaffffed     	b	0x37524364 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x2a4> @ imm = #-0x4c
375243ac: eafffff5     	b	0x37524388 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x2c8> @ imm = #-0x2c
375243b0: e59d7020     	ldr	r7, [sp, #0x20]
375243b4: e28d100c     	add	r1, sp, #12
375243b8: e247000c     	sub	r0, r7, #12
375243bc: ebfffd8a     	bl	0x375239ec <_ZNSs4_Rep10_M_disposeERKSaIcE@plt> @ imm = #-0x9d8
375243c0: eaffffee     	b	0x37524380 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x2c0> @ imm = #-0x48
375243c4: eaffffeb     	b	0x37524378 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x2b8> @ imm = #-0x54
375243c8: e59d8018     	ldr	r8, [sp, #0x18]
375243cc: e28d1004     	add	r1, sp, #4
375243d0: e248000c     	sub	r0, r8, #12
375243d4: ebfffd84     	bl	0x375239ec <_ZNSs4_Rep10_M_disposeERKSaIcE@plt> @ imm = #-0x9f0
375243d8: eaffffe8     	b	0x37524380 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x2c0> @ imm = #-0x60
375243dc: e51c9004     	ldr	r9, [r12, #-0x4]
375243e0: e2491001     	sub	r1, r9, #1
375243e4: e50c1004     	str	r1, [r12, #-0x4]
375243e8: e1a02009     	mov	r2, r9
375243ec: eaffffcb     	b	0x37524320 <_ZN11HmiAfwkBase32emitApplicationMetadataAvailableERKN26NApplicationControlService20SApplicationMetadataE+0x260> @ imm = #-0xd4
375243f0: 0000d398     	muleq	r0, r8, r3
375243f4: 00000128     	andeq	r0, r0, r8, lsr #2
375243f8: 00003eb4     	strheq	r3, [r0], -r4
375243fc: 00003eb8     	strheq	r3, [r0], -r8
37524400: 0000011c     	andeq	r0, r0, r12, lsl r1
37524404: 00003e64     	andeq	r3, r0, r4, ror #28
37524408: 00003dec     	andeq	r3, r0, r12, ror #27
3752440c: 0000016c     	andeq	r0, r0, r12, ror #2

37524410 <_ZN11HmiAfwkBase20emitStartApplicationEv>:
37524410: e59f30f8     	ldr	r3, [pc, #0xf8]         @ 0x37524510 <_ZN11HmiAfwkBase20emitStartApplicationEv+0x100>
37524414: e59f20f8     	ldr	r2, [pc, #0xf8]         @ 0x37524514 <_ZN11HmiAfwkBase20emitStartApplicationEv+0x104>
37524418: e08f3003     	add	r3, pc, r3
3752441c: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
37524420: e1a06000     	mov	r6, r0
37524424: e7935002     	ldr	r5, [r3, r2]
37524428: e24dd0d8     	sub	sp, sp, #216
3752442c: e28d4008     	add	r4, sp, #8
37524430: e28d7004     	add	r7, sp, #4
37524434: e5950000     	ldr	r0, [r5]
37524438: e58d00d4     	str	r0, [sp, #0xd4]
3752443c: ebfffd58     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0xaa0
37524440: e59f10d0     	ldr	r1, [pc, #0xd0]         @ 0x37524518 <_ZN11HmiAfwkBase20emitStartApplicationEv+0x108>
37524444: e1a08000     	mov	r8, r0
37524448: e08f0001     	add	r0, pc, r1
3752444c: e3a01004     	mov	r1, #4
37524450: ebfffd62     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xa78
37524454: e1a01008     	mov	r1, r8
37524458: e1a02007     	mov	r2, r7
3752445c: e3a03004     	mov	r3, #4
37524460: e58d0004     	str	r0, [sp, #0x4]
37524464: e1a00004     	mov	r0, r4
37524468: ebfffd29     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0xb5c
3752446c: e59fc0a8     	ldr	r12, [pc, #0xa8]        @ 0x3752451c <_ZN11HmiAfwkBase20emitStartApplicationEv+0x10c>
37524470: e1a00004     	mov	r0, r4
37524474: e08f100c     	add	r1, pc, r12
37524478: ebfffdd3     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x8b4
3752447c: e1a00004     	mov	r0, r4
37524480: ebfffd4d     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0xacc
37524484: e59d0004     	ldr	r0, [sp, #0x4]
37524488: e5904000     	ldr	r4, [r0]
3752448c: e3540000     	cmp	r4, #0
37524490: 1a00000c     	bne	0x375244c8 <_ZN11HmiAfwkBase20emitStartApplicationEv+0xb8> @ imm = #0x30
37524494: e3a01002     	mov	r1, #2
37524498: e3a02004     	mov	r2, #4
3752449c: ebfffd58     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xaa0
375244a0: e3a0e000     	mov	lr, #0
375244a4: e1a00006     	mov	r0, r6
375244a8: e586e008     	str	lr, [r6, #0x8]
375244ac: ebfffd21     	bl	0x37523938 <_ZN11HmiAfwkBase19sgnStartApplicationEv@plt> @ imm = #-0xb7c
375244b0: e59d60d4     	ldr	r6, [sp, #0xd4]
375244b4: e5953000     	ldr	r3, [r5]
375244b8: e1560003     	cmp	r6, r3
375244bc: 1a00000c     	bne	0x375244f4 <_ZN11HmiAfwkBase20emitStartApplicationEv+0xe4> @ imm = #0x30
375244c0: e28dd0d8     	add	sp, sp, #216
375244c4: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
375244c8: e3740001     	cmn	r4, #1
375244cc: 0afffff3     	beq	0x375244a0 <_ZN11HmiAfwkBase20emitStartApplicationEv+0x90> @ imm = #-0x34
375244d0: e1907f9f     	ldrex	r7, [r0]
375244d4: e2477001     	sub	r7, r7, #1
375244d8: e1801f97     	strex	r1, r7, [r0]
375244dc: e3310000     	teq	r1, #0
375244e0: 1afffffa     	bne	0x375244d0 <_ZN11HmiAfwkBase20emitStartApplicationEv+0xc0> @ imm = #-0x18
375244e4: e3570000     	cmp	r7, #0
375244e8: 1affffec     	bne	0x375244a0 <_ZN11HmiAfwkBase20emitStartApplicationEv+0x90> @ imm = #-0x50
375244ec: e59d0004     	ldr	r0, [sp, #0x4]
375244f0: eaffffe7     	b	0x37524494 <_ZN11HmiAfwkBase20emitStartApplicationEv+0x84> @ imm = #-0x64
375244f4: ebfffd63     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0xa74
375244f8: e1a00004     	mov	r0, r4
375244fc: ebfffd2e     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0xb48
37524500: e1a00007     	mov	r0, r7
37524504: ebfffda4     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x970
37524508: ebfffd61     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0xa7c
3752450c: eafffffb     	b	0x37524500 <_ZN11HmiAfwkBase20emitStartApplicationEv+0xf0> @ imm = #-0x14
37524510: 0000d058     	andeq	sp, r0, r8, asr r0
37524514: 00000128     	andeq	r0, r0, r8, lsr #2
37524518: 00003b64     	andeq	r3, r0, r4, ror #22
3752451c: 00003ba0     	andeq	r3, r0, r0, lsr #23

37524520 <_ZN11HmiAfwkBase20emitPauseApplicationEv>:
37524520: e59f30f8     	ldr	r3, [pc, #0xf8]         @ 0x37524620 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0x100>
37524524: e59f20f8     	ldr	r2, [pc, #0xf8]         @ 0x37524624 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0x104>
37524528: e08f3003     	add	r3, pc, r3
3752452c: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
37524530: e1a06000     	mov	r6, r0
37524534: e7935002     	ldr	r5, [r3, r2]
37524538: e24dd0d8     	sub	sp, sp, #216
3752453c: e28d4008     	add	r4, sp, #8
37524540: e28d7004     	add	r7, sp, #4
37524544: e5950000     	ldr	r0, [r5]
37524548: e58d00d4     	str	r0, [sp, #0xd4]
3752454c: ebfffd14     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0xbb0
37524550: e59f10d0     	ldr	r1, [pc, #0xd0]         @ 0x37524628 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0x108>
37524554: e1a08000     	mov	r8, r0
37524558: e08f0001     	add	r0, pc, r1
3752455c: e3a01004     	mov	r1, #4
37524560: ebfffd1e     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xb88
37524564: e1a01008     	mov	r1, r8
37524568: e1a02007     	mov	r2, r7
3752456c: e3a03004     	mov	r3, #4
37524570: e58d0004     	str	r0, [sp, #0x4]
37524574: e1a00004     	mov	r0, r4
37524578: ebfffce5     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0xc6c
3752457c: e59fc0a8     	ldr	r12, [pc, #0xa8]        @ 0x3752462c <_ZN11HmiAfwkBase20emitPauseApplicationEv+0x10c>
37524580: e1a00004     	mov	r0, r4
37524584: e08f100c     	add	r1, pc, r12
37524588: ebfffd8f     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x9c4
3752458c: e1a00004     	mov	r0, r4
37524590: ebfffd09     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0xbdc
37524594: e59d0004     	ldr	r0, [sp, #0x4]
37524598: e5904000     	ldr	r4, [r0]
3752459c: e3540000     	cmp	r4, #0
375245a0: 1a00000c     	bne	0x375245d8 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0xb8> @ imm = #0x30
375245a4: e3a01002     	mov	r1, #2
375245a8: e3a02004     	mov	r2, #4
375245ac: ebfffd14     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xbb0
375245b0: e3a0e002     	mov	lr, #2
375245b4: e1a00006     	mov	r0, r6
375245b8: e586e008     	str	lr, [r6, #0x8]
375245bc: ebfffd55     	bl	0x37523b18 <_ZN11HmiAfwkBase19sgnPauseApplicationEv@plt> @ imm = #-0xaac
375245c0: e59d60d4     	ldr	r6, [sp, #0xd4]
375245c4: e5953000     	ldr	r3, [r5]
375245c8: e1560003     	cmp	r6, r3
375245cc: 1a00000c     	bne	0x37524604 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0xe4> @ imm = #0x30
375245d0: e28dd0d8     	add	sp, sp, #216
375245d4: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
375245d8: e3740001     	cmn	r4, #1
375245dc: 0afffff3     	beq	0x375245b0 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0x90> @ imm = #-0x34
375245e0: e1907f9f     	ldrex	r7, [r0]
375245e4: e2477001     	sub	r7, r7, #1
375245e8: e1801f97     	strex	r1, r7, [r0]
375245ec: e3310000     	teq	r1, #0
375245f0: 1afffffa     	bne	0x375245e0 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0xc0> @ imm = #-0x18
375245f4: e3570000     	cmp	r7, #0
375245f8: 1affffec     	bne	0x375245b0 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0x90> @ imm = #-0x50
375245fc: e59d0004     	ldr	r0, [sp, #0x4]
37524600: eaffffe7     	b	0x375245a4 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0x84> @ imm = #-0x64
37524604: ebfffd1f     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0xb84
37524608: e1a00004     	mov	r0, r4
3752460c: ebfffcea     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0xc58
37524610: e1a00007     	mov	r0, r7
37524614: ebfffd60     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0xa80
37524618: ebfffd1d     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0xb8c
3752461c: eafffffb     	b	0x37524610 <_ZN11HmiAfwkBase20emitPauseApplicationEv+0xf0> @ imm = #-0x14
37524620: 0000cf48     	andeq	r12, r0, r8, asr #30
37524624: 00000128     	andeq	r0, r0, r8, lsr #2
37524628: 00003a54     	andeq	r3, r0, r4, asr r10
3752462c: 00003ab4     	strheq	r3, [r0], -r4

37524630 <_ZN11HmiAfwkBase19emitStopApplicationEv>:
37524630: e59f30f8     	ldr	r3, [pc, #0xf8]         @ 0x37524730 <_ZN11HmiAfwkBase19emitStopApplicationEv+0x100>
37524634: e59f20f8     	ldr	r2, [pc, #0xf8]         @ 0x37524734 <_ZN11HmiAfwkBase19emitStopApplicationEv+0x104>
37524638: e08f3003     	add	r3, pc, r3
3752463c: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
37524640: e1a06000     	mov	r6, r0
37524644: e7935002     	ldr	r5, [r3, r2]
37524648: e24dd0d8     	sub	sp, sp, #216
3752464c: e28d4008     	add	r4, sp, #8
37524650: e28d7004     	add	r7, sp, #4
37524654: e5950000     	ldr	r0, [r5]
37524658: e58d00d4     	str	r0, [sp, #0xd4]
3752465c: ebfffcd0     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0xcc0
37524660: e59f10d0     	ldr	r1, [pc, #0xd0]         @ 0x37524738 <_ZN11HmiAfwkBase19emitStopApplicationEv+0x108>
37524664: e1a08000     	mov	r8, r0
37524668: e08f0001     	add	r0, pc, r1
3752466c: e3a01004     	mov	r1, #4
37524670: ebfffcda     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xc98
37524674: e1a01008     	mov	r1, r8
37524678: e1a02007     	mov	r2, r7
3752467c: e3a03004     	mov	r3, #4
37524680: e58d0004     	str	r0, [sp, #0x4]
37524684: e1a00004     	mov	r0, r4
37524688: ebfffca1     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0xd7c
3752468c: e59fc0a8     	ldr	r12, [pc, #0xa8]        @ 0x3752473c <_ZN11HmiAfwkBase19emitStopApplicationEv+0x10c>
37524690: e1a00004     	mov	r0, r4
37524694: e08f100c     	add	r1, pc, r12
37524698: ebfffd4b     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0xad4
3752469c: e1a00004     	mov	r0, r4
375246a0: ebfffcc5     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0xcec
375246a4: e59d0004     	ldr	r0, [sp, #0x4]
375246a8: e5904000     	ldr	r4, [r0]
375246ac: e3540000     	cmp	r4, #0
375246b0: 1a00000c     	bne	0x375246e8 <_ZN11HmiAfwkBase19emitStopApplicationEv+0xb8> @ imm = #0x30
375246b4: e3a01002     	mov	r1, #2
375246b8: e3a02004     	mov	r2, #4
375246bc: ebfffcd0     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xcc0
375246c0: e3a0e001     	mov	lr, #1
375246c4: e1a00006     	mov	r0, r6
375246c8: e586e008     	str	lr, [r6, #0x8]
375246cc: ebfffd35     	bl	0x37523ba8 <_ZN11HmiAfwkBase18sgnStopApplicationEv@plt> @ imm = #-0xb2c
375246d0: e59d60d4     	ldr	r6, [sp, #0xd4]
375246d4: e5953000     	ldr	r3, [r5]
375246d8: e1560003     	cmp	r6, r3
375246dc: 1a00000c     	bne	0x37524714 <_ZN11HmiAfwkBase19emitStopApplicationEv+0xe4> @ imm = #0x30
375246e0: e28dd0d8     	add	sp, sp, #216
375246e4: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
375246e8: e3740001     	cmn	r4, #1
375246ec: 0afffff3     	beq	0x375246c0 <_ZN11HmiAfwkBase19emitStopApplicationEv+0x90> @ imm = #-0x34
375246f0: e1907f9f     	ldrex	r7, [r0]
375246f4: e2477001     	sub	r7, r7, #1
375246f8: e1801f97     	strex	r1, r7, [r0]
375246fc: e3310000     	teq	r1, #0
37524700: 1afffffa     	bne	0x375246f0 <_ZN11HmiAfwkBase19emitStopApplicationEv+0xc0> @ imm = #-0x18
37524704: e3570000     	cmp	r7, #0
37524708: 1affffec     	bne	0x375246c0 <_ZN11HmiAfwkBase19emitStopApplicationEv+0x90> @ imm = #-0x50
3752470c: e59d0004     	ldr	r0, [sp, #0x4]
37524710: eaffffe7     	b	0x375246b4 <_ZN11HmiAfwkBase19emitStopApplicationEv+0x84> @ imm = #-0x64
37524714: ebfffcdb     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0xc94
37524718: e1a00004     	mov	r0, r4
3752471c: ebfffca6     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0xd68
37524720: e1a00007     	mov	r0, r7
37524724: ebfffd1c     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0xb90
37524728: ebfffcd9     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0xc9c
3752472c: eafffffb     	b	0x37524720 <_ZN11HmiAfwkBase19emitStopApplicationEv+0xf0> @ imm = #-0x14
37524730: 0000ce38     	andeq	r12, r0, r8, lsr lr
37524734: 00000128     	andeq	r0, r0, r8, lsr #2
37524738: 00003944     	andeq	r3, r0, r4, asr #18
3752473c: 000039c8     	andeq	r3, r0, r8, asr #19

37524740 <_ZN11HmiAfwkBase20emitRegistrationDoneEy>:
37524740: e59f1128     	ldr	r1, [pc, #0x128]        @ 0x37524870 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0x130>
37524744: e92d47f0     	push	{r4, r5, r6, r7, r8, r9, r10, lr}
37524748: e08f6001     	add	r6, pc, r1
3752474c: e1a07000     	mov	r7, r0
37524750: e59f011c     	ldr	r0, [pc, #0x11c]        @ 0x37524874 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0x134>
37524754: e1a05003     	mov	r5, r3
37524758: e1a03006     	mov	r3, r6
3752475c: e24dd0d8     	sub	sp, sp, #216
37524760: e1a04002     	mov	r4, r2
37524764: e7938000     	ldr	r8, [r3, r0]
37524768: e28d6008     	add	r6, sp, #8
3752476c: e28d9004     	add	r9, sp, #4
37524770: e5983000     	ldr	r3, [r8]
37524774: e58d30d4     	str	r3, [sp, #0xd4]
37524778: ebfffc89     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0xddc
3752477c: e59f20f4     	ldr	r2, [pc, #0xf4]         @ 0x37524878 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0x138>
37524780: e3a01004     	mov	r1, #4
37524784: e1a0a000     	mov	r10, r0
37524788: e08f0002     	add	r0, pc, r2
3752478c: ebfffc93     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xdb4
37524790: e1a0100a     	mov	r1, r10
37524794: e1a02009     	mov	r2, r9
37524798: e3a03004     	mov	r3, #4
3752479c: e58d0004     	str	r0, [sp, #0x4]
375247a0: e1a00006     	mov	r0, r6
375247a4: ebfffc5a     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0xe98
375247a8: e59fc0cc     	ldr	r12, [pc, #0xcc]        @ 0x3752487c <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0x13c>
375247ac: e1a00006     	mov	r0, r6
375247b0: e08f100c     	add	r1, pc, r12
375247b4: ebfffd04     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0xbf0
375247b8: e1a02004     	mov	r2, r4
375247bc: e1a03005     	mov	r3, r5
375247c0: ebfffc71     	bl	0x3752398c <_ZN6logger9LogBufferlsEy@plt> @ imm = #-0xe3c
375247c4: e59fe0b4     	ldr	lr, [pc, #0xb4]         @ 0x37524880 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0x140>
375247c8: e08f100e     	add	r1, pc, lr
375247cc: ebfffcfe     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0xc08
375247d0: e1a00006     	mov	r0, r6
375247d4: ebfffc78     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0xe20
375247d8: e59d0004     	ldr	r0, [sp, #0x4]
375247dc: e5909000     	ldr	r9, [r0]
375247e0: e3590000     	cmp	r9, #0
375247e4: 1a00000f     	bne	0x37524828 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0xe8> @ imm = #0x3c
375247e8: e3a01002     	mov	r1, #2
375247ec: e3a02004     	mov	r2, #4
375247f0: ebfffc83     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xdf4
375247f4: e1c741f0     	strd	r4, r5, [r7, #16]
375247f8: e1a02004     	mov	r2, r4
375247fc: e1a03005     	mov	r3, r5
37524800: e3a04001     	mov	r4, #1
37524804: e1a00007     	mov	r0, r7
37524808: e5c74044     	strb	r4, [r7, #0x44]
3752480c: ebfffc3d     	bl	0x37523908 <_ZN11HmiAfwkBase19sgnRegistrationDoneEy@plt> @ imm = #-0xf0c
37524810: e59d50d4     	ldr	r5, [sp, #0xd4]
37524814: e5981000     	ldr	r1, [r8]
37524818: e1550001     	cmp	r5, r1
3752481c: 1a00000c     	bne	0x37524854 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0x114> @ imm = #0x30
37524820: e28dd0d8     	add	sp, sp, #216
37524824: e8bd87f0     	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
37524828: e3790001     	cmn	r9, #1
3752482c: 0afffff0     	beq	0x375247f4 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0xb4> @ imm = #-0x40
37524830: e1906f9f     	ldrex	r6, [r0]
37524834: e2466001     	sub	r6, r6, #1
37524838: e1801f96     	strex	r1, r6, [r0]
3752483c: e3310000     	teq	r1, #0
37524840: 1afffffa     	bne	0x37524830 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0xf0> @ imm = #-0x18
37524844: e3560000     	cmp	r6, #0
37524848: 1affffe9     	bne	0x375247f4 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0xb4> @ imm = #-0x5c
3752484c: e59d0004     	ldr	r0, [sp, #0x4]
37524850: eaffffe4     	b	0x375247e8 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0xa8> @ imm = #-0x70
37524854: ebfffc8b     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0xdd4
37524858: e1a00006     	mov	r0, r6
3752485c: ebfffc56     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0xea8
37524860: e1a00009     	mov	r0, r9
37524864: ebfffccc     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0xcd0
37524868: ebfffc89     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0xddc
3752486c: eafffffb     	b	0x37524860 <_ZN11HmiAfwkBase20emitRegistrationDoneEy+0x120> @ imm = #-0x14
37524870: 0000cd28     	andeq	r12, r0, r8, lsr #26
37524874: 00000128     	andeq	r0, r0, r8, lsr #2
37524878: 00003824     	andeq	r3, r0, r4, lsr #16
3752487c: 000038d0     	ldrdeq	r3, r4, [r0], -r0
37524880: 000038dc     	ldrdeq	r3, r4, [r0], -r12

37524884 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE>:
37524884: e92d47f0     	push	{r4, r5, r6, r7, r8, r9, r10, lr}
37524888: e1a04000     	mov	r4, r0
3752488c: e59f71a4     	ldr	r7, [pc, #0x1a4]        @ 0x37524a38 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x1b4>
37524890: e24dd0e0     	sub	sp, sp, #224
37524894: e59f31a0     	ldr	r3, [pc, #0x1a0]        @ 0x37524a3c <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x1b8>
37524898: e1a05001     	mov	r5, r1
3752489c: e08f7007     	add	r7, pc, r7
375248a0: e28d6010     	add	r6, sp, #16
375248a4: e28d8004     	add	r8, sp, #4
375248a8: e7979003     	ldr	r9, [r7, r3]
375248ac: e5990000     	ldr	r0, [r9]
375248b0: e58d00dc     	str	r0, [sp, #0xdc]
375248b4: ebfffc3a     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0xf18
375248b8: e59f1180     	ldr	r1, [pc, #0x180]        @ 0x37524a40 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x1bc>
375248bc: e1a0a000     	mov	r10, r0
375248c0: e08f0001     	add	r0, pc, r1
375248c4: e3a01004     	mov	r1, #4
375248c8: ebfffc44     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xef0
375248cc: e1a0100a     	mov	r1, r10
375248d0: e1a02008     	mov	r2, r8
375248d4: e3a03004     	mov	r3, #4
375248d8: e58d0004     	str	r0, [sp, #0x4]
375248dc: e1a00006     	mov	r0, r6
375248e0: ebfffc0b     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0xfd4
375248e4: e59f2158     	ldr	r2, [pc, #0x158]        @ 0x37524a44 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x1c0>
375248e8: e1a00006     	mov	r0, r6
375248ec: e08f1002     	add	r1, pc, r2
375248f0: ebfffcb5     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0xd2c
375248f4: e1a00006     	mov	r0, r6
375248f8: ebfffc2f     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0xf44
375248fc: e59d0004     	ldr	r0, [sp, #0x4]
37524900: e590c000     	ldr	r12, [r0]
37524904: e35c0000     	cmp	r12, #0
37524908: 1a00002a     	bne	0x375249b8 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x134> @ imm = #0xa8
3752490c: e3a01002     	mov	r1, #2
37524910: e3a02004     	mov	r2, #4
37524914: ebfffc3a     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xf18
37524918: e2843018     	add	r3, r4, #24
3752491c: e1550003     	cmp	r5, r3
37524920: 02846020     	addeq	r6, r4, #32
37524924: 0a000007     	beq	0x37524948 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0xc4> @ imm = #0x1c
37524928: e595a000     	ldr	r10, [r5]
3752492c: e2856008     	add	r6, r5, #8
37524930: e5952004     	ldr	r2, [r5, #0x4]
37524934: e2840020     	add	r0, r4, #32
37524938: e1a01006     	mov	r1, r6
3752493c: e584a018     	str	r10, [r4, #0x18]
37524940: e584201c     	str	r2, [r4, #0x1c]
37524944: ebfffc7c     	bl	0x37523b3c <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0xe10
37524948: e59fe0f8     	ldr	lr, [pc, #0xf8]         @ 0x37524a48 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x1c4>
3752494c: e1a01006     	mov	r1, r6
37524950: e595c000     	ldr	r12, [r5]
37524954: e3a00001     	mov	r0, #1
37524958: e5c40045     	strb	r0, [r4, #0x45]
3752495c: e28d000c     	add	r0, sp, #12
37524960: e797600e     	ldr	r6, [r7, lr]
37524964: e5957004     	ldr	r7, [r5, #0x4]
37524968: e58dc004     	str	r12, [sp, #0x4]
3752496c: e58d600c     	str	r6, [sp, #0xc]
37524970: e58d7008     	str	r7, [sp, #0x8]
37524974: ebfffc70     	bl	0x37523b3c <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0xe40
37524978: e1a00004     	mov	r0, r4
3752497c: e1a01008     	mov	r1, r8
37524980: ebfffc1c     	bl	0x375239f8 <_ZN11HmiAfwkBase17sgnContextChangedEN26NApplicationControlService19SApplicationContextE@plt> @ imm = #-0xf90
37524984: e59d000c     	ldr	r0, [sp, #0xc]
37524988: e5908000     	ldr	r8, [r0]
3752498c: e3580000     	cmp	r8, #0
37524990: 1a000013     	bne	0x375249e4 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x160> @ imm = #0x4c
37524994: e3a01001     	mov	r1, #1
37524998: e3a02004     	mov	r2, #4
3752499c: ebfffc18     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xfa0
375249a0: e59d50dc     	ldr	r5, [sp, #0xdc]
375249a4: e5999000     	ldr	r9, [r9]
375249a8: e1550009     	cmp	r5, r9
375249ac: 1a000017     	bne	0x37524a10 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x18c> @ imm = #0x5c
375249b0: e28dd0e0     	add	sp, sp, #224
375249b4: e8bd87f0     	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
375249b8: e37c0001     	cmn	r12, #1
375249bc: 0affffd5     	beq	0x37524918 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x94> @ imm = #-0xac
375249c0: e190ef9f     	ldrex	lr, [r0]
375249c4: e24ee001     	sub	lr, lr, #1
375249c8: e1802f9e     	strex	r2, lr, [r0]
375249cc: e3320000     	teq	r2, #0
375249d0: 1afffffa     	bne	0x375249c0 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x13c> @ imm = #-0x18
375249d4: e35e0000     	cmp	lr, #0
375249d8: 1affffce     	bne	0x37524918 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x94> @ imm = #-0xc8
375249dc: e59d0004     	ldr	r0, [sp, #0x4]
375249e0: eaffffc9     	b	0x3752490c <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x88> @ imm = #-0xdc
375249e4: e3780001     	cmn	r8, #1
375249e8: 0affffec     	beq	0x375249a0 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x11c> @ imm = #-0x50
375249ec: e1904f9f     	ldrex	r4, [r0]
375249f0: e2444001     	sub	r4, r4, #1
375249f4: e1802f94     	strex	r2, r4, [r0]
375249f8: e3320000     	teq	r2, #0
375249fc: 1afffffa     	bne	0x375249ec <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x168> @ imm = #-0x18
37524a00: e3540000     	cmp	r4, #0
37524a04: 1affffe5     	bne	0x375249a0 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x11c> @ imm = #-0x6c
37524a08: e59d000c     	ldr	r0, [sp, #0xc]
37524a0c: eaffffe0     	b	0x37524994 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x110> @ imm = #-0x80
37524a10: ebfffc1c     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0xf90
37524a14: e2880008     	add	r0, r8, #8
37524a18: ebfffc3b     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0xf14
37524a1c: ebfffc1c     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0xf90
37524a20: e1a00006     	mov	r0, r6
37524a24: ebfffbe4     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1070
37524a28: e1a00008     	mov	r0, r8
37524a2c: ebfffc5a     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0xe98
37524a30: ebfffc17     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0xfa4
37524a34: eafffffb     	b	0x37524a28 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE+0x1a4> @ imm = #-0x14
37524a38: 0000cbd4     	ldrdeq	r12, sp, [r0], -r4
37524a3c: 00000128     	andeq	r0, r0, r8, lsr #2
37524a40: 000036ec     	andeq	r3, r0, r12, ror #13
37524a44: 000037bc     	strheq	r3, [r0], -r12
37524a48: 00000150     	andeq	r0, r0, r0, asr r1

37524a4c <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE>:
37524a4c: e59f3144     	ldr	r3, [pc, #0x144]        @ 0x37524b98 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x14c>
37524a50: e59f2144     	ldr	r2, [pc, #0x144]        @ 0x37524b9c <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x150>
37524a54: e08f3003     	add	r3, pc, r3
37524a58: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
37524a5c: e1a05000     	mov	r5, r0
37524a60: e7938002     	ldr	r8, [r3, r2]
37524a64: e24dd0dc     	sub	sp, sp, #220
37524a68: e1a04001     	mov	r4, r1
37524a6c: e28d6008     	add	r6, sp, #8
37524a70: e5980000     	ldr	r0, [r8]
37524a74: e58d00d4     	str	r0, [sp, #0xd4]
37524a78: ebfffbc9     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x10dc
37524a7c: e59f111c     	ldr	r1, [pc, #0x11c]        @ 0x37524ba0 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x154>
37524a80: e1a09000     	mov	r9, r0
37524a84: e08f0001     	add	r0, pc, r1
37524a88: e3a01004     	mov	r1, #4
37524a8c: ebfffbd3     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10b4
37524a90: e1a01009     	mov	r1, r9
37524a94: e1a0200d     	mov	r2, sp
37524a98: e3a03004     	mov	r3, #4
37524a9c: e58d0000     	str	r0, [sp]
37524aa0: e1a00006     	mov	r0, r6
37524aa4: ebfffb9a     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x1198
37524aa8: e59f70f4     	ldr	r7, [pc, #0xf4]         @ 0x37524ba4 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x158>
37524aac: e1a00006     	mov	r0, r6
37524ab0: e08f1007     	add	r1, pc, r7
37524ab4: ebfffc44     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0xef0
37524ab8: e5941000     	ldr	r1, [r4]
37524abc: ebfffbc4     	bl	0x375239d4 <_ZN6logger9LogBufferlsEi@plt> @ imm = #-0x10f0
37524ac0: e59fc0e0     	ldr	r12, [pc, #0xe0]        @ 0x37524ba8 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x15c>
37524ac4: e08f100c     	add	r1, pc, r12
37524ac8: ebfffc3f     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0xf04
37524acc: e5941004     	ldr	r1, [r4, #0x4]
37524ad0: ebfffbbf     	bl	0x375239d4 <_ZN6logger9LogBufferlsEi@plt> @ imm = #-0x1104
37524ad4: e59fe0d0     	ldr	lr, [pc, #0xd0]         @ 0x37524bac <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x160>
37524ad8: e08f100e     	add	r1, pc, lr
37524adc: ebfffc3a     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0xf18
37524ae0: e1a00006     	mov	r0, r6
37524ae4: ebfffbb4     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1130
37524ae8: e59d0000     	ldr	r0, [sp]
37524aec: e5906000     	ldr	r6, [r0]
37524af0: e3560000     	cmp	r6, #0
37524af4: 1a000015     	bne	0x37524b50 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x104> @ imm = #0x54
37524af8: e3a01002     	mov	r1, #2
37524afc: e3a02004     	mov	r2, #4
37524b00: ebfffbbf     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1104
37524b04: e2853024     	add	r3, r5, #36
37524b08: e1a00005     	mov	r0, r5
37524b0c: e1540003     	cmp	r4, r3
37524b10: e1a0100d     	mov	r1, sp
37524b14: 1894000c     	ldmne	r4, {r2, r3}
37524b18: 15852024     	strne	r2, [r5, #0x24]
37524b1c: 15853028     	strne	r3, [r5, #0x28]
37524b20: e5942000     	ldr	r2, [r4]
37524b24: e5943004     	ldr	r3, [r4, #0x4]
37524b28: e3a04001     	mov	r4, #1
37524b2c: e5c54046     	strb	r4, [r5, #0x46]
37524b30: e88d000c     	stm	sp, {r2, r3}
37524b34: ebfffb82     	bl	0x37523944 <_ZN11HmiAfwkBase21sgnUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x11f8
37524b38: e59d50d4     	ldr	r5, [sp, #0xd4]
37524b3c: e5982000     	ldr	r2, [r8]
37524b40: e1550002     	cmp	r5, r2
37524b44: 1a00000c     	bne	0x37524b7c <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x130> @ imm = #0x30
37524b48: e28dd0dc     	add	sp, sp, #220
37524b4c: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
37524b50: e3760001     	cmn	r6, #1
37524b54: 0affffea     	beq	0x37524b04 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0xb8> @ imm = #-0x58
37524b58: e1903f9f     	ldrex	r3, [r0]
37524b5c: e2433001     	sub	r3, r3, #1
37524b60: e1802f93     	strex	r2, r3, [r0]
37524b64: e3320000     	teq	r2, #0
37524b68: 1afffffa     	bne	0x37524b58 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x10c> @ imm = #-0x18
37524b6c: e3530000     	cmp	r3, #0
37524b70: 1affffe3     	bne	0x37524b04 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0xb8> @ imm = #-0x74
37524b74: e59d0000     	ldr	r0, [sp]
37524b78: eaffffde     	b	0x37524af8 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0xac> @ imm = #-0x88
37524b7c: ebfffbc1     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x10fc
37524b80: e1a00006     	mov	r0, r6
37524b84: ebfffb8c     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x11d0
37524b88: e1a0000d     	mov	r0, sp
37524b8c: ebfffc02     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0xff8
37524b90: ebfffbbf     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x1104
37524b94: eafffffb     	b	0x37524b88 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE+0x13c> @ imm = #-0x14
37524b98: 0000ca1c     	andeq	r12, r0, r12, lsl r10
37524b9c: 00000128     	andeq	r0, r0, r8, lsr #2
37524ba0: 00003528     	andeq	r3, r0, r8, lsr #10
37524ba4: 00003620     	andeq	r3, r0, r0, lsr #12
37524ba8: 00003548     	andeq	r3, r0, r8, asr #10
37524bac: 00003538     	andeq	r3, r0, r8, lsr r5

37524bb0 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE>:
37524bb0: e59f3144     	ldr	r3, [pc, #0x144]        @ 0x37524cfc <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x14c>
37524bb4: e59f2144     	ldr	r2, [pc, #0x144]        @ 0x37524d00 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x150>
37524bb8: e08f3003     	add	r3, pc, r3
37524bbc: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
37524bc0: e1a05000     	mov	r5, r0
37524bc4: e7938002     	ldr	r8, [r3, r2]
37524bc8: e24dd0dc     	sub	sp, sp, #220
37524bcc: e1a04001     	mov	r4, r1
37524bd0: e28d6008     	add	r6, sp, #8
37524bd4: e5980000     	ldr	r0, [r8]
37524bd8: e58d00d4     	str	r0, [sp, #0xd4]
37524bdc: ebfffb70     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x1240
37524be0: e59f111c     	ldr	r1, [pc, #0x11c]        @ 0x37524d04 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x154>
37524be4: e1a09000     	mov	r9, r0
37524be8: e08f0001     	add	r0, pc, r1
37524bec: e3a01004     	mov	r1, #4
37524bf0: ebfffb7a     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x1218
37524bf4: e1a01009     	mov	r1, r9
37524bf8: e1a0200d     	mov	r2, sp
37524bfc: e3a03004     	mov	r3, #4
37524c00: e58d0000     	str	r0, [sp]
37524c04: e1a00006     	mov	r0, r6
37524c08: ebfffb41     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x12fc
37524c0c: e59f70f4     	ldr	r7, [pc, #0xf4]         @ 0x37524d08 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x158>
37524c10: e1a00006     	mov	r0, r6
37524c14: e08f1007     	add	r1, pc, r7
37524c18: ebfffbeb     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x1054
37524c1c: e5941000     	ldr	r1, [r4]
37524c20: ebfffb6b     	bl	0x375239d4 <_ZN6logger9LogBufferlsEi@plt> @ imm = #-0x1254
37524c24: e59fc0e0     	ldr	r12, [pc, #0xe0]        @ 0x37524d0c <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x15c>
37524c28: e08f100c     	add	r1, pc, r12
37524c2c: ebfffbe6     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x1068
37524c30: e5941004     	ldr	r1, [r4, #0x4]
37524c34: ebfffb66     	bl	0x375239d4 <_ZN6logger9LogBufferlsEi@plt> @ imm = #-0x1268
37524c38: e59fe0d0     	ldr	lr, [pc, #0xd0]         @ 0x37524d10 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x160>
37524c3c: e08f100e     	add	r1, pc, lr
37524c40: ebfffbe1     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x107c
37524c44: e1a00006     	mov	r0, r6
37524c48: ebfffb5b     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1294
37524c4c: e59d0000     	ldr	r0, [sp]
37524c50: e5906000     	ldr	r6, [r0]
37524c54: e3560000     	cmp	r6, #0
37524c58: 1a000015     	bne	0x37524cb4 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x104> @ imm = #0x54
37524c5c: e3a01002     	mov	r1, #2
37524c60: e3a02004     	mov	r2, #4
37524c64: ebfffb66     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1268
37524c68: e285302c     	add	r3, r5, #44
37524c6c: e1a00005     	mov	r0, r5
37524c70: e1540003     	cmp	r4, r3
37524c74: e1a0100d     	mov	r1, sp
37524c78: 1894000c     	ldmne	r4, {r2, r3}
37524c7c: 1585202c     	strne	r2, [r5, #0x2c]
37524c80: 15853030     	strne	r3, [r5, #0x30]
37524c84: e5942000     	ldr	r2, [r4]
37524c88: e5943004     	ldr	r3, [r4, #0x4]
37524c8c: e3a04001     	mov	r4, #1
37524c90: e5c54047     	strb	r4, [r5, #0x47]
37524c94: e88d000c     	stm	sp, {r2, r3}
37524c98: ebfffb98     	bl	0x37523b00 <_ZN11HmiAfwkBase11sgnUserStopEN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x11a0
37524c9c: e59d50d4     	ldr	r5, [sp, #0xd4]
37524ca0: e5982000     	ldr	r2, [r8]
37524ca4: e1550002     	cmp	r5, r2
37524ca8: 1a00000c     	bne	0x37524ce0 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x130> @ imm = #0x30
37524cac: e28dd0dc     	add	sp, sp, #220
37524cb0: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
37524cb4: e3760001     	cmn	r6, #1
37524cb8: 0affffea     	beq	0x37524c68 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0xb8> @ imm = #-0x58
37524cbc: e1903f9f     	ldrex	r3, [r0]
37524cc0: e2433001     	sub	r3, r3, #1
37524cc4: e1802f93     	strex	r2, r3, [r0]
37524cc8: e3320000     	teq	r2, #0
37524ccc: 1afffffa     	bne	0x37524cbc <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x10c> @ imm = #-0x18
37524cd0: e3530000     	cmp	r3, #0
37524cd4: 1affffe3     	bne	0x37524c68 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0xb8> @ imm = #-0x74
37524cd8: e59d0000     	ldr	r0, [sp]
37524cdc: eaffffde     	b	0x37524c5c <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0xac> @ imm = #-0x88
37524ce0: ebfffb68     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1260
37524ce4: e1a00006     	mov	r0, r6
37524ce8: ebfffb33     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1334
37524cec: e1a0000d     	mov	r0, sp
37524cf0: ebfffba9     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x115c
37524cf4: ebfffb66     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x1268
37524cf8: eafffffb     	b	0x37524cec <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE+0x13c> @ imm = #-0x14
37524cfc: 0000c8b8     	strheq	r12, [r0], -r8
37524d00: 00000128     	andeq	r0, r0, r8, lsr #2
37524d04: 000033c4     	andeq	r3, r0, r4, asr #7
37524d08: 000034e4     	andeq	r3, r0, r4, ror #9
37524d0c: 000033e4     	andeq	r3, r0, r4, ror #7
37524d10: 000033d4     	ldrdeq	r3, r4, [r0], -r4

37524d14 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE>:
37524d14: e59f3144     	ldr	r3, [pc, #0x144]        @ 0x37524e60 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x14c>
37524d18: e59f2144     	ldr	r2, [pc, #0x144]        @ 0x37524e64 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x150>
37524d1c: e08f3003     	add	r3, pc, r3
37524d20: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
37524d24: e1a05000     	mov	r5, r0
37524d28: e7938002     	ldr	r8, [r3, r2]
37524d2c: e24dd0dc     	sub	sp, sp, #220
37524d30: e1a04001     	mov	r4, r1
37524d34: e28d6008     	add	r6, sp, #8
37524d38: e5980000     	ldr	r0, [r8]
37524d3c: e58d00d4     	str	r0, [sp, #0xd4]
37524d40: ebfffb17     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x13a4
37524d44: e59f111c     	ldr	r1, [pc, #0x11c]        @ 0x37524e68 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x154>
37524d48: e1a09000     	mov	r9, r0
37524d4c: e08f0001     	add	r0, pc, r1
37524d50: e3a01004     	mov	r1, #4
37524d54: ebfffb21     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x137c
37524d58: e1a01009     	mov	r1, r9
37524d5c: e1a0200d     	mov	r2, sp
37524d60: e3a03004     	mov	r3, #4
37524d64: e58d0000     	str	r0, [sp]
37524d68: e1a00006     	mov	r0, r6
37524d6c: ebfffae8     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x1460
37524d70: e59f70f4     	ldr	r7, [pc, #0xf4]         @ 0x37524e6c <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x158>
37524d74: e1a00006     	mov	r0, r6
37524d78: e08f1007     	add	r1, pc, r7
37524d7c: ebfffb92     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x11b8
37524d80: e5941000     	ldr	r1, [r4]
37524d84: ebfffb12     	bl	0x375239d4 <_ZN6logger9LogBufferlsEi@plt> @ imm = #-0x13b8
37524d88: e59fc0e0     	ldr	r12, [pc, #0xe0]        @ 0x37524e70 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x15c>
37524d8c: e08f100c     	add	r1, pc, r12
37524d90: ebfffb8d     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x11cc
37524d94: e5941004     	ldr	r1, [r4, #0x4]
37524d98: ebfffb0d     	bl	0x375239d4 <_ZN6logger9LogBufferlsEi@plt> @ imm = #-0x13cc
37524d9c: e59fe0d0     	ldr	lr, [pc, #0xd0]         @ 0x37524e74 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x160>
37524da0: e08f100e     	add	r1, pc, lr
37524da4: ebfffb88     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x11e0
37524da8: e1a00006     	mov	r0, r6
37524dac: ebfffb02     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x13f8
37524db0: e59d0000     	ldr	r0, [sp]
37524db4: e5906000     	ldr	r6, [r0]
37524db8: e3560000     	cmp	r6, #0
37524dbc: 1a000015     	bne	0x37524e18 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x104> @ imm = #0x54
37524dc0: e3a01002     	mov	r1, #2
37524dc4: e3a02004     	mov	r2, #4
37524dc8: ebfffb0d     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x13cc
37524dcc: e2853034     	add	r3, r5, #52
37524dd0: e1a00005     	mov	r0, r5
37524dd4: e1540003     	cmp	r4, r3
37524dd8: e1a0100d     	mov	r1, sp
37524ddc: 1894000c     	ldmne	r4, {r2, r3}
37524de0: 15852034     	strne	r2, [r5, #0x34]
37524de4: 15853038     	strne	r3, [r5, #0x38]
37524de8: e5942000     	ldr	r2, [r4]
37524dec: e5943004     	ldr	r3, [r4, #0x4]
37524df0: e3a04001     	mov	r4, #1
37524df4: e5c54048     	strb	r4, [r5, #0x48]
37524df8: e88d000c     	stm	sp, {r2, r3}
37524dfc: ebfffb09     	bl	0x37523a28 <_ZN11HmiAfwkBase22sgnUserSynchronizationEN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x13dc
37524e00: e59d50d4     	ldr	r5, [sp, #0xd4]
37524e04: e5982000     	ldr	r2, [r8]
37524e08: e1550002     	cmp	r5, r2
37524e0c: 1a00000c     	bne	0x37524e44 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x130> @ imm = #0x30
37524e10: e28dd0dc     	add	sp, sp, #220
37524e14: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
37524e18: e3760001     	cmn	r6, #1
37524e1c: 0affffea     	beq	0x37524dcc <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0xb8> @ imm = #-0x58
37524e20: e1903f9f     	ldrex	r3, [r0]
37524e24: e2433001     	sub	r3, r3, #1
37524e28: e1802f93     	strex	r2, r3, [r0]
37524e2c: e3320000     	teq	r2, #0
37524e30: 1afffffa     	bne	0x37524e20 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x10c> @ imm = #-0x18
37524e34: e3530000     	cmp	r3, #0
37524e38: 1affffe3     	bne	0x37524dcc <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0xb8> @ imm = #-0x74
37524e3c: e59d0000     	ldr	r0, [sp]
37524e40: eaffffde     	b	0x37524dc0 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0xac> @ imm = #-0x88
37524e44: ebfffb0f     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x13c4
37524e48: e1a00006     	mov	r0, r6
37524e4c: ebfffada     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1498
37524e50: e1a0000d     	mov	r0, sp
37524e54: ebfffb50     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x12c0
37524e58: ebfffb0d     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x13cc
37524e5c: eafffffb     	b	0x37524e50 <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE+0x13c> @ imm = #-0x14
37524e60: 0000c754     	andeq	r12, r0, r4, asr r7
37524e64: 00000128     	andeq	r0, r0, r8, lsr #2
37524e68: 00003260     	andeq	r3, r0, r0, ror #4
37524e6c: 0000339c     	muleq	r0, r12, r3
37524e70: 00003280     	andeq	r3, r0, r0, lsl #5
37524e74: 00003270     	andeq	r3, r0, r0, ror r2

37524e78 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE>:
37524e78: e59f31f8     	ldr	r3, [pc, #0x1f8]        @ 0x37525078 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x200>
37524e7c: e59fc1f8     	ldr	r12, [pc, #0x1f8]       @ 0x3752507c <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x204>
37524e80: e08f3003     	add	r3, pc, r3
37524e84: e59f21f4     	ldr	r2, [pc, #0x1f4]        @ 0x37525080 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x208>
37524e88: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
37524e8c: e24dd02c     	sub	sp, sp, #44
37524e90: e793800c     	ldr	r8, [r3, r12]
37524e94: e08f9002     	add	r9, pc, r2
37524e98: e28d7004     	add	r7, sp, #4
37524e9c: e1a04000     	mov	r4, r0
37524ea0: e1a05001     	mov	r5, r1
37524ea4: e28d1010     	add	r1, sp, #16
37524ea8: e5982000     	ldr	r2, [r8]
37524eac: e1a00007     	mov	r0, r7
37524eb0: e3a03000     	mov	r3, #0
37524eb4: e58d9020     	str	r9, [sp, #0x20]
37524eb8: e3a0c002     	mov	r12, #2
37524ebc: e28d6008     	add	r6, sp, #8
37524ec0: e58d2024     	str	r2, [sp, #0x24]
37524ec4: e58dc010     	str	r12, [sp, #0x10]
37524ec8: e58d3014     	str	r3, [sp, #0x14]
37524ecc: e58d3018     	str	r3, [sp, #0x18]
37524ed0: e58d301c     	str	r3, [sp, #0x1c]
37524ed4: ebfffb42     	bl	0x37523be4 <_ZNK14QMessageLogger8criticalEv@plt> @ imm = #-0x12f8
37524ed8: e59f11a4     	ldr	r1, [pc, #0x1a4]        @ 0x37525084 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x20c>
37524edc: e1a00006     	mov	r0, r6
37524ee0: e3a02024     	mov	r2, #36
37524ee4: e59d9004     	ldr	r9, [sp, #0x4]
37524ee8: e08f1001     	add	r1, pc, r1
37524eec: ebfffb00     	bl	0x37523af4 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x1400
37524ef0: e1a00009     	mov	r0, r9
37524ef4: e1a01006     	mov	r1, r6
37524ef8: ebfffb1b     	bl	0x37523b6c <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0x1394
37524efc: e59d0008     	ldr	r0, [sp, #0x8]
37524f00: e5906000     	ldr	r6, [r0]
37524f04: e3560000     	cmp	r6, #0
37524f08: 1a00002e     	bne	0x37524fc8 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x150> @ imm = #0xb8
37524f0c: e3a01002     	mov	r1, #2
37524f10: e3a02004     	mov	r2, #4
37524f14: ebfffaba     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1518
37524f18: e59d0004     	ldr	r0, [sp, #0x4]
37524f1c: e5d0c014     	ldrb	r12, [r0, #0x14]
37524f20: e35c0000     	cmp	r12, #0
37524f24: 1a000045     	bne	0x37525040 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x1c8> @ imm = #0x114
37524f28: e1a01005     	mov	r1, r5
37524f2c: ebfffaa5     	bl	0x375239c8 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x156c
37524f30: e59d6004     	ldr	r6, [sp, #0x4]
37524f34: e5d60014     	ldrb	r0, [r6, #0x14]
37524f38: e3500000     	cmp	r0, #0
37524f3c: 1a00003a     	bne	0x3752502c <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x1b4> @ imm = #0xe8
37524f40: e28d900c     	add	r9, sp, #12
37524f44: e59f313c     	ldr	r3, [pc, #0x13c]        @ 0x37525088 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x210>
37524f48: e3a02001     	mov	r2, #1
37524f4c: e08f1003     	add	r1, pc, r3
37524f50: e1a00009     	mov	r0, r9
37524f54: ebfffae6     	bl	0x37523af4 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x1468
37524f58: e1a00006     	mov	r0, r6
37524f5c: e1a01009     	mov	r1, r9
37524f60: ebfffb01     	bl	0x37523b6c <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0x13fc
37524f64: e59d000c     	ldr	r0, [sp, #0xc]
37524f68: e5902000     	ldr	r2, [r0]
37524f6c: e3520000     	cmp	r2, #0
37524f70: 1a00001f     	bne	0x37524ff4 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x17c> @ imm = #0x7c
37524f74: e3a01002     	mov	r1, #2
37524f78: e3a02004     	mov	r2, #4
37524f7c: ebfffaa0     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1580
37524f80: e59d0004     	ldr	r0, [sp, #0x4]
37524f84: e5d01014     	ldrb	r1, [r0, #0x14]
37524f88: e3510000     	cmp	r1, #0
37524f8c: 1a000023     	bne	0x37525020 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x1a8> @ imm = #0x8c
37524f90: e1a00007     	mov	r0, r7
37524f94: e3a07001     	mov	r7, #1
37524f98: ebfffa72     	bl	0x37523968 <_ZN6QDebugD1Ev@plt> @ imm = #-0x1638
37524f9c: e584503c     	str	r5, [r4, #0x3c]
37524fa0: e1a01005     	mov	r1, r5
37524fa4: e1a00004     	mov	r0, r4
37524fa8: e5c47049     	strb	r7, [r4, #0x49]
37524fac: ebfffa73     	bl	0x37523980 <_ZN11HmiAfwkBase21sgnUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE@plt> @ imm = #-0x1634
37524fb0: e59d4024     	ldr	r4, [sp, #0x24]
37524fb4: e5985000     	ldr	r5, [r8]
37524fb8: e1540005     	cmp	r4, r5
37524fbc: 1a000023     	bne	0x37525050 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x1d8> @ imm = #0x8c
37524fc0: e28dd02c     	add	sp, sp, #44
37524fc4: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
37524fc8: e3760001     	cmn	r6, #1
37524fcc: 0affffd1     	beq	0x37524f18 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0xa0> @ imm = #-0xbc
37524fd0: e190ef9f     	ldrex	lr, [r0]
37524fd4: e24ee001     	sub	lr, lr, #1
37524fd8: e1801f9e     	strex	r1, lr, [r0]
37524fdc: e3310000     	teq	r1, #0
37524fe0: 1afffffa     	bne	0x37524fd0 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x158> @ imm = #-0x18
37524fe4: e35e0000     	cmp	lr, #0
37524fe8: 1affffca     	bne	0x37524f18 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0xa0> @ imm = #-0xd8
37524fec: e59d0008     	ldr	r0, [sp, #0x8]
37524ff0: eaffffc5     	b	0x37524f0c <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x94> @ imm = #-0xec
37524ff4: e3720001     	cmn	r2, #1
37524ff8: 0affffe0     	beq	0x37524f80 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x108> @ imm = #-0x80
37524ffc: e1909f9f     	ldrex	r9, [r0]
37525000: e2499001     	sub	r9, r9, #1
37525004: e1801f99     	strex	r1, r9, [r0]
37525008: e3310000     	teq	r1, #0
3752500c: 1afffffa     	bne	0x37524ffc <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x184> @ imm = #-0x18
37525010: e3590000     	cmp	r9, #0
37525014: 1affffd9     	bne	0x37524f80 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x108> @ imm = #-0x9c
37525018: e59d000c     	ldr	r0, [sp, #0xc]
3752501c: eaffffd4     	b	0x37524f74 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0xfc> @ imm = #-0xb0
37525020: e3a01020     	mov	r1, #32
37525024: ebfffa94     	bl	0x37523a7c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x15b0
37525028: eaffffd8     	b	0x37524f90 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x118> @ imm = #-0xa0
3752502c: e1a00006     	mov	r0, r6
37525030: e3a01020     	mov	r1, #32
37525034: ebfffa90     	bl	0x37523a7c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x15c0
37525038: e59d6004     	ldr	r6, [sp, #0x4]
3752503c: eaffffbf     	b	0x37524f40 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0xc8> @ imm = #-0x104
37525040: e3a01020     	mov	r1, #32
37525044: ebfffa8c     	bl	0x37523a7c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x15d0
37525048: e59d0004     	ldr	r0, [sp, #0x4]
3752504c: eaffffb5     	b	0x37524f28 <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0xb0> @ imm = #-0x12c
37525050: ebfffa8c     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x15d0
37525054: e1a00009     	mov	r0, r9
37525058: ebfffacf     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x14c4
3752505c: e1a00007     	mov	r0, r7
37525060: ebfffa40     	bl	0x37523968 <_ZN6QDebugD1Ev@plt> @ imm = #-0x1700
37525064: ebfffa8a     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x15d8
37525068: e1a00006     	mov	r0, r6
3752506c: ebfffaca     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x14d8
37525070: eafffff9     	b	0x3752505c <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x1e4> @ imm = #-0x1c
37525074: eafffff8     	b	0x3752505c <_ZN11HmiAfwkBase22emitUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x1e4> @ imm = #-0x20
37525078: 0000c5f0     	strdeq	r12, sp, [r0], -r0
3752507c: 00000128     	andeq	r0, r0, r8, lsr #2
37525080: 000032a8     	andeq	r3, r0, r8, lsr #5
37525084: 0000325c     	andeq	r3, r0, r12, asr r2
37525088: 00003158     	andeq	r3, r0, r8, asr r1

3752508c <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE>:
3752508c: e59f31f8     	ldr	r3, [pc, #0x1f8]        @ 0x3752528c <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x200>
37525090: e59fc1f8     	ldr	r12, [pc, #0x1f8]       @ 0x37525290 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x204>
37525094: e08f3003     	add	r3, pc, r3
37525098: e59f21f4     	ldr	r2, [pc, #0x1f4]        @ 0x37525294 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x208>
3752509c: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
375250a0: e24dd02c     	sub	sp, sp, #44
375250a4: e793800c     	ldr	r8, [r3, r12]
375250a8: e08f9002     	add	r9, pc, r2
375250ac: e28d7004     	add	r7, sp, #4
375250b0: e1a04000     	mov	r4, r0
375250b4: e1a05001     	mov	r5, r1
375250b8: e28d1010     	add	r1, sp, #16
375250bc: e5982000     	ldr	r2, [r8]
375250c0: e1a00007     	mov	r0, r7
375250c4: e3a03000     	mov	r3, #0
375250c8: e58d9020     	str	r9, [sp, #0x20]
375250cc: e3a0c002     	mov	r12, #2
375250d0: e28d6008     	add	r6, sp, #8
375250d4: e58d2024     	str	r2, [sp, #0x24]
375250d8: e58dc010     	str	r12, [sp, #0x10]
375250dc: e58d3014     	str	r3, [sp, #0x14]
375250e0: e58d3018     	str	r3, [sp, #0x18]
375250e4: e58d301c     	str	r3, [sp, #0x1c]
375250e8: ebfffabd     	bl	0x37523be4 <_ZNK14QMessageLogger8criticalEv@plt> @ imm = #-0x150c
375250ec: e59f11a4     	ldr	r1, [pc, #0x1a4]        @ 0x37525298 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x20c>
375250f0: e1a00006     	mov	r0, r6
375250f4: e3a0201e     	mov	r2, #30
375250f8: e59d9004     	ldr	r9, [sp, #0x4]
375250fc: e08f1001     	add	r1, pc, r1
37525100: ebfffa7b     	bl	0x37523af4 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x1614
37525104: e1a00009     	mov	r0, r9
37525108: e1a01006     	mov	r1, r6
3752510c: ebfffa96     	bl	0x37523b6c <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0x15a8
37525110: e59d0008     	ldr	r0, [sp, #0x8]
37525114: e5906000     	ldr	r6, [r0]
37525118: e3560000     	cmp	r6, #0
3752511c: 1a00002e     	bne	0x375251dc <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x150> @ imm = #0xb8
37525120: e3a01002     	mov	r1, #2
37525124: e3a02004     	mov	r2, #4
37525128: ebfffa35     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x172c
3752512c: e59d0004     	ldr	r0, [sp, #0x4]
37525130: e5d0c014     	ldrb	r12, [r0, #0x14]
37525134: e35c0000     	cmp	r12, #0
37525138: 1a000045     	bne	0x37525254 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x1c8> @ imm = #0x114
3752513c: e1a01005     	mov	r1, r5
37525140: ebfffa20     	bl	0x375239c8 <_ZN11QTextStreamlsEi@plt> @ imm = #-0x1780
37525144: e59d6004     	ldr	r6, [sp, #0x4]
37525148: e5d60014     	ldrb	r0, [r6, #0x14]
3752514c: e3500000     	cmp	r0, #0
37525150: 1a00003a     	bne	0x37525240 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x1b4> @ imm = #0xe8
37525154: e28d900c     	add	r9, sp, #12
37525158: e59f313c     	ldr	r3, [pc, #0x13c]        @ 0x3752529c <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x210>
3752515c: e3a02001     	mov	r2, #1
37525160: e08f1003     	add	r1, pc, r3
37525164: e1a00009     	mov	r0, r9
37525168: ebfffa61     	bl	0x37523af4 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x167c
3752516c: e1a00006     	mov	r0, r6
37525170: e1a01009     	mov	r1, r9
37525174: ebfffa7c     	bl	0x37523b6c <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0x1610
37525178: e59d000c     	ldr	r0, [sp, #0xc]
3752517c: e5902000     	ldr	r2, [r0]
37525180: e3520000     	cmp	r2, #0
37525184: 1a00001f     	bne	0x37525208 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x17c> @ imm = #0x7c
37525188: e3a01002     	mov	r1, #2
3752518c: e3a02004     	mov	r2, #4
37525190: ebfffa1b     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1794
37525194: e59d0004     	ldr	r0, [sp, #0x4]
37525198: e5d01014     	ldrb	r1, [r0, #0x14]
3752519c: e3510000     	cmp	r1, #0
375251a0: 1a000023     	bne	0x37525234 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x1a8> @ imm = #0x8c
375251a4: e1a00007     	mov	r0, r7
375251a8: e3a07001     	mov	r7, #1
375251ac: ebfff9ed     	bl	0x37523968 <_ZN6QDebugD1Ev@plt> @ imm = #-0x184c
375251b0: e5845040     	str	r5, [r4, #0x40]
375251b4: e1a01005     	mov	r1, r5
375251b8: e1a00004     	mov	r0, r4
375251bc: e5c4704a     	strb	r7, [r4, #0x4a]
375251c0: ebfffa57     	bl	0x37523b24 <_ZN11HmiAfwkBase15sgnControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE@plt> @ imm = #-0x16a4
375251c4: e59d4024     	ldr	r4, [sp, #0x24]
375251c8: e5985000     	ldr	r5, [r8]
375251cc: e1540005     	cmp	r4, r5
375251d0: 1a000023     	bne	0x37525264 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x1d8> @ imm = #0x8c
375251d4: e28dd02c     	add	sp, sp, #44
375251d8: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
375251dc: e3760001     	cmn	r6, #1
375251e0: 0affffd1     	beq	0x3752512c <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0xa0> @ imm = #-0xbc
375251e4: e190ef9f     	ldrex	lr, [r0]
375251e8: e24ee001     	sub	lr, lr, #1
375251ec: e1801f9e     	strex	r1, lr, [r0]
375251f0: e3310000     	teq	r1, #0
375251f4: 1afffffa     	bne	0x375251e4 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x158> @ imm = #-0x18
375251f8: e35e0000     	cmp	lr, #0
375251fc: 1affffca     	bne	0x3752512c <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0xa0> @ imm = #-0xd8
37525200: e59d0008     	ldr	r0, [sp, #0x8]
37525204: eaffffc5     	b	0x37525120 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x94> @ imm = #-0xec
37525208: e3720001     	cmn	r2, #1
3752520c: 0affffe0     	beq	0x37525194 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x108> @ imm = #-0x80
37525210: e1909f9f     	ldrex	r9, [r0]
37525214: e2499001     	sub	r9, r9, #1
37525218: e1801f99     	strex	r1, r9, [r0]
3752521c: e3310000     	teq	r1, #0
37525220: 1afffffa     	bne	0x37525210 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x184> @ imm = #-0x18
37525224: e3590000     	cmp	r9, #0
37525228: 1affffd9     	bne	0x37525194 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x108> @ imm = #-0x9c
3752522c: e59d000c     	ldr	r0, [sp, #0xc]
37525230: eaffffd4     	b	0x37525188 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0xfc> @ imm = #-0xb0
37525234: e3a01020     	mov	r1, #32
37525238: ebfffa0f     	bl	0x37523a7c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x17c4
3752523c: eaffffd8     	b	0x375251a4 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x118> @ imm = #-0xa0
37525240: e1a00006     	mov	r0, r6
37525244: e3a01020     	mov	r1, #32
37525248: ebfffa0b     	bl	0x37523a7c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x17d4
3752524c: e59d6004     	ldr	r6, [sp, #0x4]
37525250: eaffffbf     	b	0x37525154 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0xc8> @ imm = #-0x104
37525254: e3a01020     	mov	r1, #32
37525258: ebfffa07     	bl	0x37523a7c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x17e4
3752525c: e59d0004     	ldr	r0, [sp, #0x4]
37525260: eaffffb5     	b	0x3752513c <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0xb0> @ imm = #-0x12c
37525264: ebfffa07     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x17e4
37525268: e1a00009     	mov	r0, r9
3752526c: ebfffa4a     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x16d8
37525270: e1a00007     	mov	r0, r7
37525274: ebfff9bb     	bl	0x37523968 <_ZN6QDebugD1Ev@plt> @ imm = #-0x1914
37525278: ebfffa05     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x17ec
3752527c: e1a00006     	mov	r0, r6
37525280: ebfffa45     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x16ec
37525284: eafffff9     	b	0x37525270 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x1e4> @ imm = #-0x1c
37525288: eafffff8     	b	0x37525270 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x1e4> @ imm = #-0x20
3752528c: 0000c3dc     	ldrdeq	r12, sp, [r0], -r12
37525290: 00000128     	andeq	r0, r0, r8, lsr #2
37525294: 00003094     	muleq	r0, r4, r0
37525298: 00003070     	andeq	r3, r0, r0, ror r0
3752529c: 00002f44     	andeq	r2, r0, r4, asr #30

375252a0 <_ZN11HmiAfwkBase17sendCachedSignalsEv>:
375252a0: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
375252a4: e1a04000     	mov	r4, r0
375252a8: e59f72fc     	ldr	r7, [pc, #0x2fc]        @ 0x375255ac <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x30c>
375252ac: e24dd0e4     	sub	sp, sp, #228
375252b0: e59f32f8     	ldr	r3, [pc, #0x2f8]        @ 0x375255b0 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x310>
375252b4: e28d5010     	add	r5, sp, #16
375252b8: e08f7007     	add	r7, pc, r7
375252bc: e28d6004     	add	r6, sp, #4
375252c0: e7978003     	ldr	r8, [r7, r3]
375252c4: e5980000     	ldr	r0, [r8]
375252c8: e58d00dc     	str	r0, [sp, #0xdc]
375252cc: ebfff9b4     	bl	0x375239a4 <_ZN6logger9qtlogging7QLogger11getInstanceEv@plt> @ imm = #-0x1930
375252d0: e59f12dc     	ldr	r1, [pc, #0x2dc]        @ 0x375255b4 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x314>
375252d4: e1a09000     	mov	r9, r0
375252d8: e08f0001     	add	r0, pc, r1
375252dc: e3a01004     	mov	r1, #4
375252e0: ebfff9be     	bl	0x375239e0 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x1908
375252e4: e1a01009     	mov	r1, r9
375252e8: e1a02006     	mov	r2, r6
375252ec: e3a03004     	mov	r3, #4
375252f0: e58d0004     	str	r0, [sp, #0x4]
375252f4: e1a00005     	mov	r0, r5
375252f8: ebfff985     	bl	0x37523914 <_ZN6logger9qtlogging7QLogger3logERK7QStringNS_8loglevel9ELogLevelE@plt> @ imm = #-0x19ec
375252fc: e59f22b4     	ldr	r2, [pc, #0x2b4]        @ 0x375255b8 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x318>
37525300: e1a00005     	mov	r0, r5
37525304: e08f1002     	add	r1, pc, r2
37525308: ebfffa2f     	bl	0x37523bcc <_ZN6logger9LogBufferlsEPKc@plt> @ imm = #-0x1744
3752530c: e1a00005     	mov	r0, r5
37525310: ebfff9a9     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x195c
37525314: e59d0004     	ldr	r0, [sp, #0x4]
37525318: e5905000     	ldr	r5, [r0]
3752531c: e3550000     	cmp	r5, #0
37525320: 1a00002b     	bne	0x375253d4 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x134> @ imm = #0xac
37525324: e3a01002     	mov	r1, #2
37525328: e3a02004     	mov	r2, #4
3752532c: ebfff9b4     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1930
37525330: e594e008     	ldr	lr, [r4, #0x8]
37525334: e35e0001     	cmp	lr, #1
37525338: 0a000089     	beq	0x37525564 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x2c4> @ imm = #0x224
3752533c: e35e0002     	cmp	lr, #2
37525340: 0a000084     	beq	0x37525558 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x2b8> @ imm = #0x210
37525344: e35e0000     	cmp	lr, #0
37525348: 0a00002c     	beq	0x37525400 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x160> @ imm = #0xb0
3752534c: e5d43044     	ldrb	r3, [r4, #0x44]
37525350: e3a00003     	mov	r0, #3
37525354: e5840008     	str	r0, [r4, #0x8]
37525358: e3530000     	cmp	r3, #0
3752535c: 1a00002a     	bne	0x3752540c <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x16c> @ imm = #0xa8
37525360: e5d41045     	ldrb	r1, [r4, #0x45]
37525364: e3510000     	cmp	r1, #0
37525368: 1a00002f     	bne	0x3752542c <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x18c> @ imm = #0xbc
3752536c: e5d42047     	ldrb	r2, [r4, #0x47]
37525370: e3520000     	cmp	r2, #0
37525374: 1a000050     	bne	0x375254bc <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x21c> @ imm = #0x140
37525378: e5d4c046     	ldrb	r12, [r4, #0x46]
3752537c: e35c0000     	cmp	r12, #0
37525380: 1a000058     	bne	0x375254e8 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x248> @ imm = #0x160
37525384: e5d4e048     	ldrb	lr, [r4, #0x48]
37525388: e35e0000     	cmp	lr, #0
3752538c: 1a000060     	bne	0x37525514 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x274> @ imm = #0x180
37525390: e5d47049     	ldrb	r7, [r4, #0x49]
37525394: e3570000     	cmp	r7, #0
37525398: 1a000068     	bne	0x37525540 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x2a0> @ imm = #0x1a0
3752539c: e5d4104a     	ldrb	r1, [r4, #0x4a]
375253a0: e3510000     	cmp	r1, #0
375253a4: 0a000004     	beq	0x375253bc <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x11c> @ imm = #0x10
375253a8: e1a00004     	mov	r0, r4
375253ac: e5941040     	ldr	r1, [r4, #0x40]
375253b0: ebfff9db     	bl	0x37523b24 <_ZN11HmiAfwkBase15sgnControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE@plt> @ imm = #-0x1894
375253b4: e3a00000     	mov	r0, #0
375253b8: e5c4004a     	strb	r0, [r4, #0x4a]
375253bc: e59d40dc     	ldr	r4, [sp, #0xdc]
375253c0: e5988000     	ldr	r8, [r8]
375253c4: e1540008     	cmp	r4, r8
375253c8: 1a00006d     	bne	0x37525584 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x2e4> @ imm = #0x1b4
375253cc: e28dd0e4     	add	sp, sp, #228
375253d0: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
375253d4: e3750001     	cmn	r5, #1
375253d8: 0affffd4     	beq	0x37525330 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x90> @ imm = #-0xb0
375253dc: e190cf9f     	ldrex	r12, [r0]
375253e0: e24cc001     	sub	r12, r12, #1
375253e4: e1802f9c     	strex	r2, r12, [r0]
375253e8: e3320000     	teq	r2, #0
375253ec: 1afffffa     	bne	0x375253dc <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x13c> @ imm = #-0x18
375253f0: e35c0000     	cmp	r12, #0
375253f4: 1affffcd     	bne	0x37525330 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x90> @ imm = #-0xcc
375253f8: e59d0004     	ldr	r0, [sp, #0x4]
375253fc: eaffffc8     	b	0x37525324 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x84> @ imm = #-0xe0
37525400: e1a00004     	mov	r0, r4
37525404: ebfff94b     	bl	0x37523938 <_ZN11HmiAfwkBase19sgnStartApplicationEv@plt> @ imm = #-0x1ad4
37525408: eaffffcf     	b	0x3752534c <_ZN11HmiAfwkBase17sendCachedSignalsEv+0xac> @ imm = #-0xc4
3752540c: e1a00004     	mov	r0, r4
37525410: e1c421d0     	ldrd	r2, r3, [r4, #16]
37525414: ebfff93b     	bl	0x37523908 <_ZN11HmiAfwkBase19sgnRegistrationDoneEy@plt> @ imm = #-0x1b14
37525418: e5d41045     	ldrb	r1, [r4, #0x45]
3752541c: e3a09000     	mov	r9, #0
37525420: e5c49044     	strb	r9, [r4, #0x44]
37525424: e3510000     	cmp	r1, #0
37525428: 0affffcf     	beq	0x3752536c <_ZN11HmiAfwkBase17sendCachedSignalsEv+0xcc> @ imm = #-0xc4
3752542c: e59f2188     	ldr	r2, [pc, #0x188]        @ 0x375255bc <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x31c>
37525430: e3a05000     	mov	r5, #0
37525434: e284c018     	add	r12, r4, #24
37525438: e58d5004     	str	r5, [sp, #0x4]
3752543c: e58d5008     	str	r5, [sp, #0x8]
37525440: e156000c     	cmp	r6, r12
37525444: e7977002     	ldr	r7, [r7, r2]
37525448: e58d700c     	str	r7, [sp, #0xc]
3752544c: 0a000005     	beq	0x37525468 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x1c8> @ imm = #0x14
37525450: e5942018     	ldr	r2, [r4, #0x18]
37525454: e28d000c     	add	r0, sp, #12
37525458: e594301c     	ldr	r3, [r4, #0x1c]
3752545c: e2841020     	add	r1, r4, #32
37525460: e98d000c     	stmib	sp, {r2, r3}
37525464: ebfff9b4     	bl	0x37523b3c <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0x1930
37525468: e1a00004     	mov	r0, r4
3752546c: e1a01006     	mov	r1, r6
37525470: ebfff960     	bl	0x375239f8 <_ZN11HmiAfwkBase17sgnContextChangedEN26NApplicationControlService19SApplicationContextE@plt> @ imm = #-0x1a80
37525474: e59d000c     	ldr	r0, [sp, #0xc]
37525478: e5909000     	ldr	r9, [r0]
3752547c: e3590000     	cmp	r9, #0
37525480: 0a00003b     	beq	0x37525574 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x2d4> @ imm = #0xec
37525484: e3790001     	cmn	r9, #1
37525488: 0a000006     	beq	0x375254a8 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x208> @ imm = #0x18
3752548c: e1901f9f     	ldrex	r1, [r0]
37525490: e2411001     	sub	r1, r1, #1
37525494: e1802f91     	strex	r2, r1, [r0]
37525498: e3320000     	teq	r2, #0
3752549c: 1afffffa     	bne	0x3752548c <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x1ec> @ imm = #-0x18
375254a0: e3510000     	cmp	r1, #0
375254a4: 0a000031     	beq	0x37525570 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x2d0> @ imm = #0xc4
375254a8: e5d42047     	ldrb	r2, [r4, #0x47]
375254ac: e3a00000     	mov	r0, #0
375254b0: e5c40045     	strb	r0, [r4, #0x45]
375254b4: e3520000     	cmp	r2, #0
375254b8: 0affffae     	beq	0x37525378 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0xd8> @ imm = #-0x148
375254bc: e594202c     	ldr	r2, [r4, #0x2c]
375254c0: e1a00004     	mov	r0, r4
375254c4: e5943030     	ldr	r3, [r4, #0x30]
375254c8: e1a01006     	mov	r1, r6
375254cc: e3a05000     	mov	r5, #0
375254d0: e98d000c     	stmib	sp, {r2, r3}
375254d4: ebfff989     	bl	0x37523b00 <_ZN11HmiAfwkBase11sgnUserStopEN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x19dc
375254d8: e5d4c046     	ldrb	r12, [r4, #0x46]
375254dc: e5c45047     	strb	r5, [r4, #0x47]
375254e0: e35c0000     	cmp	r12, #0
375254e4: 0affffa6     	beq	0x37525384 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0xe4> @ imm = #-0x168
375254e8: e5943028     	ldr	r3, [r4, #0x28]
375254ec: e1a00004     	mov	r0, r4
375254f0: e5942024     	ldr	r2, [r4, #0x24]
375254f4: e1a01006     	mov	r1, r6
375254f8: e98d000c     	stmib	sp, {r2, r3}
375254fc: ebfff910     	bl	0x37523944 <_ZN11HmiAfwkBase21sgnUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x1bc0
37525500: e5d4e048     	ldrb	lr, [r4, #0x48]
37525504: e3a03000     	mov	r3, #0
37525508: e5c43046     	strb	r3, [r4, #0x46]
3752550c: e35e0000     	cmp	lr, #0
37525510: 0affff9e     	beq	0x37525390 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0xf0> @ imm = #-0x188
37525514: e5942034     	ldr	r2, [r4, #0x34]
37525518: e1a01006     	mov	r1, r6
3752551c: e5943038     	ldr	r3, [r4, #0x38]
37525520: e1a00004     	mov	r0, r4
37525524: e3a06000     	mov	r6, #0
37525528: e98d000c     	stmib	sp, {r2, r3}
3752552c: ebfff93d     	bl	0x37523a28 <_ZN11HmiAfwkBase22sgnUserSynchronizationEN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x1b0c
37525530: e5d47049     	ldrb	r7, [r4, #0x49]
37525534: e5c46048     	strb	r6, [r4, #0x48]
37525538: e3570000     	cmp	r7, #0
3752553c: 0affff96     	beq	0x3752539c <_ZN11HmiAfwkBase17sendCachedSignalsEv+0xfc> @ imm = #-0x1a8
37525540: e1a00004     	mov	r0, r4
37525544: e594103c     	ldr	r1, [r4, #0x3c]
37525548: ebfff90c     	bl	0x37523980 <_ZN11HmiAfwkBase21sgnUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE@plt> @ imm = #-0x1bd0
3752554c: e3a09000     	mov	r9, #0
37525550: e5c49049     	strb	r9, [r4, #0x49]
37525554: eaffff90     	b	0x3752539c <_ZN11HmiAfwkBase17sendCachedSignalsEv+0xfc> @ imm = #-0x1c0
37525558: e1a00004     	mov	r0, r4
3752555c: ebfff96d     	bl	0x37523b18 <_ZN11HmiAfwkBase19sgnPauseApplicationEv@plt> @ imm = #-0x1a4c
37525560: eaffff79     	b	0x3752534c <_ZN11HmiAfwkBase17sendCachedSignalsEv+0xac> @ imm = #-0x21c
37525564: e1a00004     	mov	r0, r4
37525568: ebfff98e     	bl	0x37523ba8 <_ZN11HmiAfwkBase18sgnStopApplicationEv@plt> @ imm = #-0x19c8
3752556c: eaffff76     	b	0x3752534c <_ZN11HmiAfwkBase17sendCachedSignalsEv+0xac> @ imm = #-0x228
37525570: e59d000c     	ldr	r0, [sp, #0xc]
37525574: e3a01001     	mov	r1, #1
37525578: e3a02004     	mov	r2, #4
3752557c: ebfff920     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1b80
37525580: eaffffc8     	b	0x375254a8 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x208> @ imm = #-0xe0
37525584: ebfff93f     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1b04
37525588: e1a00006     	mov	r0, r6
3752558c: ebfff982     	bl	0x37523b9c <_ZN7QStringD1Ev@plt> @ imm = #-0x19f8
37525590: ebfff93f     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x1b04
37525594: e1a00005     	mov	r0, r5
37525598: ebfff907     	bl	0x375239bc <_ZN6logger9LogBufferD1Ev@plt> @ imm = #-0x1be4
3752559c: eafffff9     	b	0x37525588 <_ZN11HmiAfwkBase17sendCachedSignalsEv+0x2e8> @ imm = #-0x1c
375255a0: e2860008     	add	r0, r6, #8
375255a4: ebfff958     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x1aa0
375255a8: ebfff939     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x1b1c
375255ac: 0000c1b8     	strheq	r12, [r0], -r8
375255b0: 00000128     	andeq	r0, r0, r8, lsr #2
375255b4: 00002cd4     	ldrdeq	r2, r3, [r0], -r4
375255b8: 00002e88     	andeq	r2, r0, r8, lsl #29
375255bc: 00000150     	andeq	r0, r0, r0, asr r1

375255c0 <_ZN10QByteArrayD2Ev>:
375255c0: e59f2084     	ldr	r2, [pc, #0x84]         @ 0x3752564c <_ZN10QByteArrayD2Ev+0x8c>
375255c4: e59f1084     	ldr	r1, [pc, #0x84]         @ 0x37525650 <_ZN10QByteArrayD2Ev+0x90>
375255c8: e08f2002     	add	r2, pc, r2
375255cc: e92d4030     	push	{r4, r5, lr}
375255d0: e1a04000     	mov	r4, r0
375255d4: e5900000     	ldr	r0, [r0]
375255d8: e24dd00c     	sub	sp, sp, #12
375255dc: e7925001     	ldr	r5, [r2, r1]
375255e0: e5903000     	ldr	r3, [r0]
375255e4: e595c000     	ldr	r12, [r5]
375255e8: e3530000     	cmp	r3, #0
375255ec: e58dc004     	str	r12, [sp, #0x4]
375255f0: 1a000009     	bne	0x3752561c <_ZN10QByteArrayD2Ev+0x5c> @ imm = #0x24
375255f4: e3a01001     	mov	r1, #1
375255f8: e3a02004     	mov	r2, #4
375255fc: ebfff900     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1c00
37525600: e59d1004     	ldr	r1, [sp, #0x4]
37525604: e1a00004     	mov	r0, r4
37525608: e5954000     	ldr	r4, [r5]
3752560c: e1510004     	cmp	r1, r4
37525610: 1a00000c     	bne	0x37525648 <_ZN10QByteArrayD2Ev+0x88> @ imm = #0x30
37525614: e28dd00c     	add	sp, sp, #12
37525618: e8bd8030     	pop	{r4, r5, pc}
3752561c: e3730001     	cmn	r3, #1
37525620: 0afffff6     	beq	0x37525600 <_ZN10QByteArrayD2Ev+0x40> @ imm = #-0x28
37525624: e1902f9f     	ldrex	r2, [r0]
37525628: e2422001     	sub	r2, r2, #1
3752562c: e1801f92     	strex	r1, r2, [r0]
37525630: e3310000     	teq	r1, #0
37525634: 1afffffa     	bne	0x37525624 <_ZN10QByteArrayD2Ev+0x64> @ imm = #-0x18
37525638: e3520000     	cmp	r2, #0
3752563c: 1affffef     	bne	0x37525600 <_ZN10QByteArrayD2Ev+0x40> @ imm = #-0x44
37525640: e5940000     	ldr	r0, [r4]
37525644: eaffffea     	b	0x375255f4 <_ZN10QByteArrayD2Ev+0x34> @ imm = #-0x58
37525648: ebfff90e     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1bc8
3752564c: 0000bea8     	andeq	r11, r0, r8, lsr #29
37525650: 00000128     	andeq	r0, r0, r8, lsr #2

37525654 <_ZN7QStringD2Ev>:
37525654: e59f2084     	ldr	r2, [pc, #0x84]         @ 0x375256e0 <_ZN7QStringD2Ev+0x8c>
37525658: e59f1084     	ldr	r1, [pc, #0x84]         @ 0x375256e4 <_ZN7QStringD2Ev+0x90>
3752565c: e08f2002     	add	r2, pc, r2
37525660: e92d4030     	push	{r4, r5, lr}
37525664: e1a04000     	mov	r4, r0
37525668: e5900000     	ldr	r0, [r0]
3752566c: e24dd00c     	sub	sp, sp, #12
37525670: e7925001     	ldr	r5, [r2, r1]
37525674: e5903000     	ldr	r3, [r0]
37525678: e595c000     	ldr	r12, [r5]
3752567c: e3530000     	cmp	r3, #0
37525680: e58dc004     	str	r12, [sp, #0x4]
37525684: 1a000009     	bne	0x375256b0 <_ZN7QStringD2Ev+0x5c> @ imm = #0x24
37525688: e3a01002     	mov	r1, #2
3752568c: e3a02004     	mov	r2, #4
37525690: ebfff8db     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1c94
37525694: e59d1004     	ldr	r1, [sp, #0x4]
37525698: e1a00004     	mov	r0, r4
3752569c: e5954000     	ldr	r4, [r5]
375256a0: e1510004     	cmp	r1, r4
375256a4: 1a00000c     	bne	0x375256dc <_ZN7QStringD2Ev+0x88> @ imm = #0x30
375256a8: e28dd00c     	add	sp, sp, #12
375256ac: e8bd8030     	pop	{r4, r5, pc}
375256b0: e3730001     	cmn	r3, #1
375256b4: 0afffff6     	beq	0x37525694 <_ZN7QStringD2Ev+0x40> @ imm = #-0x28
375256b8: e1902f9f     	ldrex	r2, [r0]
375256bc: e2422001     	sub	r2, r2, #1
375256c0: e1801f92     	strex	r1, r2, [r0]
375256c4: e3310000     	teq	r1, #0
375256c8: 1afffffa     	bne	0x375256b8 <_ZN7QStringD2Ev+0x64> @ imm = #-0x18
375256cc: e3520000     	cmp	r2, #0
375256d0: 1affffef     	bne	0x37525694 <_ZN7QStringD2Ev+0x40> @ imm = #-0x44
375256d4: e5940000     	ldr	r0, [r4]
375256d8: eaffffea     	b	0x37525688 <_ZN7QStringD2Ev+0x34> @ imm = #-0x58
375256dc: ebfff8e9     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1c5c
375256e0: 0000be14     	andeq	r11, r0, r4, lsl lr
375256e4: 00000128     	andeq	r0, r0, r8, lsr #2

375256e8 <_ZNK11HmiAfwkBase10metaObjectEv>:
375256e8: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x37525758 <_ZNK11HmiAfwkBase10metaObjectEv+0x70>
375256ec: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x3752575c <_ZNK11HmiAfwkBase10metaObjectEv+0x74>
375256f0: e08f3003     	add	r3, pc, r3
375256f4: e5900004     	ldr	r0, [r0, #0x4]
375256f8: e52de004     	str	lr, [sp, #-0x4]!
375256fc: e24dd00c     	sub	sp, sp, #12
37525700: e7932002     	ldr	r2, [r3, r2]
37525704: e590c018     	ldr	r12, [r0, #0x18]
37525708: e5921000     	ldr	r1, [r2]
3752570c: e35c0000     	cmp	r12, #0
37525710: e58d1004     	str	r1, [sp, #0x4]
37525714: 0a000006     	beq	0x37525734 <_ZNK11HmiAfwkBase10metaObjectEv+0x4c> @ imm = #0x18
37525718: e59de004     	ldr	lr, [sp, #0x4]
3752571c: e5923000     	ldr	r3, [r2]
37525720: e15e0003     	cmp	lr, r3
37525724: 1a00000a     	bne	0x37525754 <_ZNK11HmiAfwkBase10metaObjectEv+0x6c> @ imm = #0x28
37525728: e28dd00c     	add	sp, sp, #12
3752572c: e49de004     	ldr	lr, [sp], #4
37525730: eafff898     	b	0x37523998 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x1da0
37525734: e59dc004     	ldr	r12, [sp, #0x4]
37525738: e5922000     	ldr	r2, [r2]
3752573c: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x37525760 <_ZNK11HmiAfwkBase10metaObjectEv+0x78>
37525740: e15c0002     	cmp	r12, r2
37525744: e7930000     	ldr	r0, [r3, r0]
37525748: 1a000001     	bne	0x37525754 <_ZNK11HmiAfwkBase10metaObjectEv+0x6c> @ imm = #0x4
3752574c: e28dd00c     	add	sp, sp, #12
37525750: e49df004     	ldr	pc, [sp], #4
37525754: ebfff8cb     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1cd4
37525758: 0000bd80     	andeq	r11, r0, r0, lsl #27
3752575c: 00000128     	andeq	r0, r0, r8, lsr #2
37525760: 00000158     	andeq	r0, r0, r8, asr r1

37525764 <_ZN11HmiAfwkBase31sgnApplicationMetadataAvailableEN26NApplicationControlService20SApplicationMetadataE>:
37525764: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x375257c0 <_ZN11HmiAfwkBase31sgnApplicationMetadataAvailableEN26NApplicationControlService20SApplicationMetadataE+0x5c>
37525768: e92d4030     	push	{r4, r5, lr}
3752576c: e08fc00c     	add	r12, pc, r12
37525770: e59f404c     	ldr	r4, [pc, #0x4c]         @ 0x375257c4 <_ZN11HmiAfwkBase31sgnApplicationMetadataAvailableEN26NApplicationControlService20SApplicationMetadataE+0x60>
37525774: e24dd014     	sub	sp, sp, #20
37525778: e59f5048     	ldr	r5, [pc, #0x48]         @ 0x375257c8 <_ZN11HmiAfwkBase31sgnApplicationMetadataAvailableEN26NApplicationControlService20SApplicationMetadataE+0x64>
3752577c: e3a0e000     	mov	lr, #0
37525780: e1a0200e     	mov	r2, lr
37525784: e28d3004     	add	r3, sp, #4
37525788: e79c4004     	ldr	r4, [r12, r4]
3752578c: e58d1008     	str	r1, [sp, #0x8]
37525790: e58de004     	str	lr, [sp, #0x4]
37525794: e5941000     	ldr	r1, [r4]
37525798: e58d100c     	str	r1, [sp, #0xc]
3752579c: e79c1005     	ldr	r1, [r12, r5]
375257a0: ebfff861     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x1e7c
375257a4: e59d200c     	ldr	r2, [sp, #0xc]
375257a8: e5943000     	ldr	r3, [r4]
375257ac: e1520003     	cmp	r2, r3
375257b0: 1a000001     	bne	0x375257bc <_ZN11HmiAfwkBase31sgnApplicationMetadataAvailableEN26NApplicationControlService20SApplicationMetadataE+0x58> @ imm = #0x4
375257b4: e28dd014     	add	sp, sp, #20
375257b8: e8bd8030     	pop	{r4, r5, pc}
375257bc: ebfff8b1     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1d3c
375257c0: 0000bd04     	andeq	r11, r0, r4, lsl #26
375257c4: 00000128     	andeq	r0, r0, r8, lsr #2
375257c8: 00000158     	andeq	r0, r0, r8, asr r1

375257cc <_ZN11HmiAfwkBase19sgnStartApplicationEv>:
375257cc: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x3752581c <_ZN11HmiAfwkBase19sgnStartApplicationEv+0x50>
375257d0: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x37525820 <_ZN11HmiAfwkBase19sgnStartApplicationEv+0x54>
375257d4: e08f1001     	add	r1, pc, r1
375257d8: e52de004     	str	lr, [sp, #-0x4]!
375257dc: e24dd00c     	sub	sp, sp, #12
375257e0: e791c003     	ldr	r12, [r1, r3]
375257e4: e59c2000     	ldr	r2, [r12]
375257e8: e58d2004     	str	r2, [sp, #0x4]
375257ec: e59de004     	ldr	lr, [sp, #0x4]
375257f0: e59c3000     	ldr	r3, [r12]
375257f4: e15e0003     	cmp	lr, r3
375257f8: 1a000006     	bne	0x37525818 <_ZN11HmiAfwkBase19sgnStartApplicationEv+0x4c> @ imm = #0x18
375257fc: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x37525824 <_ZN11HmiAfwkBase19sgnStartApplicationEv+0x58>
37525800: e3a02001     	mov	r2, #1
37525804: e3a03000     	mov	r3, #0
37525808: e791100c     	ldr	r1, [r1, r12]
3752580c: e28dd00c     	add	sp, sp, #12
37525810: e49de004     	ldr	lr, [sp], #4
37525814: eafff844     	b	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x1ef0
37525818: ebfff89a     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1d98
3752581c: 0000bc9c     	muleq	r0, r12, r12
37525820: 00000128     	andeq	r0, r0, r8, lsr #2
37525824: 00000158     	andeq	r0, r0, r8, asr r1

37525828 <_ZN11HmiAfwkBase19sgnPauseApplicationEv>:
37525828: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x37525878 <_ZN11HmiAfwkBase19sgnPauseApplicationEv+0x50>
3752582c: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x3752587c <_ZN11HmiAfwkBase19sgnPauseApplicationEv+0x54>
37525830: e08f1001     	add	r1, pc, r1
37525834: e52de004     	str	lr, [sp, #-0x4]!
37525838: e24dd00c     	sub	sp, sp, #12
3752583c: e791c003     	ldr	r12, [r1, r3]
37525840: e59c2000     	ldr	r2, [r12]
37525844: e58d2004     	str	r2, [sp, #0x4]
37525848: e59de004     	ldr	lr, [sp, #0x4]
3752584c: e59c3000     	ldr	r3, [r12]
37525850: e15e0003     	cmp	lr, r3
37525854: 1a000006     	bne	0x37525874 <_ZN11HmiAfwkBase19sgnPauseApplicationEv+0x4c> @ imm = #0x18
37525858: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x37525880 <_ZN11HmiAfwkBase19sgnPauseApplicationEv+0x58>
3752585c: e3a02002     	mov	r2, #2
37525860: e3a03000     	mov	r3, #0
37525864: e791100c     	ldr	r1, [r1, r12]
37525868: e28dd00c     	add	sp, sp, #12
3752586c: e49de004     	ldr	lr, [sp], #4
37525870: eafff82d     	b	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x1f4c
37525874: ebfff883     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1df4
37525878: 0000bc40     	andeq	r11, r0, r0, asr #24
3752587c: 00000128     	andeq	r0, r0, r8, lsr #2
37525880: 00000158     	andeq	r0, r0, r8, asr r1

37525884 <_ZN11HmiAfwkBase18sgnStopApplicationEv>:
37525884: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x375258d4 <_ZN11HmiAfwkBase18sgnStopApplicationEv+0x50>
37525888: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x375258d8 <_ZN11HmiAfwkBase18sgnStopApplicationEv+0x54>
3752588c: e08f1001     	add	r1, pc, r1
37525890: e52de004     	str	lr, [sp, #-0x4]!
37525894: e24dd00c     	sub	sp, sp, #12
37525898: e791c003     	ldr	r12, [r1, r3]
3752589c: e59c2000     	ldr	r2, [r12]
375258a0: e58d2004     	str	r2, [sp, #0x4]
375258a4: e59de004     	ldr	lr, [sp, #0x4]
375258a8: e59c3000     	ldr	r3, [r12]
375258ac: e15e0003     	cmp	lr, r3
375258b0: 1a000006     	bne	0x375258d0 <_ZN11HmiAfwkBase18sgnStopApplicationEv+0x4c> @ imm = #0x18
375258b4: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x375258dc <_ZN11HmiAfwkBase18sgnStopApplicationEv+0x58>
375258b8: e3a02003     	mov	r2, #3
375258bc: e3a03000     	mov	r3, #0
375258c0: e791100c     	ldr	r1, [r1, r12]
375258c4: e28dd00c     	add	sp, sp, #12
375258c8: e49de004     	ldr	lr, [sp], #4
375258cc: eafff816     	b	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x1fa8
375258d0: ebfff86c     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1e50
375258d4: 0000bbe4     	andeq	r11, r0, r4, ror #23
375258d8: 00000128     	andeq	r0, r0, r8, lsr #2
375258dc: 00000158     	andeq	r0, r0, r8, asr r1

375258e0 <_ZN11HmiAfwkBase19sgnRegistrationDoneEy>:
375258e0: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x37525940 <_ZN11HmiAfwkBase19sgnRegistrationDoneEy+0x60>
375258e4: e92d4010     	push	{r4, lr}
375258e8: e08f1001     	add	r1, pc, r1
375258ec: e59f4050     	ldr	r4, [pc, #0x50]         @ 0x37525944 <_ZN11HmiAfwkBase19sgnRegistrationDoneEy+0x64>
375258f0: e24dd018     	sub	sp, sp, #24
375258f4: e3a0e000     	mov	lr, #0
375258f8: e59fc048     	ldr	r12, [pc, #0x48]        @ 0x37525948 <_ZN11HmiAfwkBase19sgnRegistrationDoneEy+0x68>
375258fc: e1cd20f0     	strd	r2, r3, [sp]
37525900: e3a02004     	mov	r2, #4
37525904: e7914004     	ldr	r4, [r1, r4]
37525908: e28d300c     	add	r3, sp, #12
3752590c: e58de00c     	str	lr, [sp, #0xc]
37525910: e58dd010     	str	sp, [sp, #0x10]
37525914: e594e000     	ldr	lr, [r4]
37525918: e58de014     	str	lr, [sp, #0x14]
3752591c: e791100c     	ldr	r1, [r1, r12]
37525920: ebfff801     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x1ffc
37525924: e59d2014     	ldr	r2, [sp, #0x14]
37525928: e5943000     	ldr	r3, [r4]
3752592c: e1520003     	cmp	r2, r3
37525930: 1a000001     	bne	0x3752593c <_ZN11HmiAfwkBase19sgnRegistrationDoneEy+0x5c> @ imm = #0x4
37525934: e28dd018     	add	sp, sp, #24
37525938: e8bd8010     	pop	{r4, pc}
3752593c: ebfff851     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1ebc
37525940: 0000bb88     	andeq	r11, r0, r8, lsl #23
37525944: 00000128     	andeq	r0, r0, r8, lsr #2
37525948: 00000158     	andeq	r0, r0, r8, asr r1

3752594c <_ZN11HmiAfwkBase17sgnContextChangedEN26NApplicationControlService19SApplicationContextE>:
3752594c: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x375259a8 <_ZN11HmiAfwkBase17sgnContextChangedEN26NApplicationControlService19SApplicationContextE+0x5c>
37525950: e3a02005     	mov	r2, #5
37525954: e92d4030     	push	{r4, r5, lr}
37525958: e08fc00c     	add	r12, pc, r12
3752595c: e59f4048     	ldr	r4, [pc, #0x48]         @ 0x375259ac <_ZN11HmiAfwkBase17sgnContextChangedEN26NApplicationControlService19SApplicationContextE+0x60>
37525960: e24dd014     	sub	sp, sp, #20
37525964: e59fe044     	ldr	lr, [pc, #0x44]         @ 0x375259b0 <_ZN11HmiAfwkBase17sgnContextChangedEN26NApplicationControlService19SApplicationContextE+0x64>
37525968: e28d3004     	add	r3, sp, #4
3752596c: e3a05000     	mov	r5, #0
37525970: e79c4004     	ldr	r4, [r12, r4]
37525974: e58d1008     	str	r1, [sp, #0x8]
37525978: e58d5004     	str	r5, [sp, #0x4]
3752597c: e5941000     	ldr	r1, [r4]
37525980: e58d100c     	str	r1, [sp, #0xc]
37525984: e79c100e     	ldr	r1, [r12, lr]
37525988: ebfff7e7     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x2064
3752598c: e59d200c     	ldr	r2, [sp, #0xc]
37525990: e5943000     	ldr	r3, [r4]
37525994: e1520003     	cmp	r2, r3
37525998: 1a000001     	bne	0x375259a4 <_ZN11HmiAfwkBase17sgnContextChangedEN26NApplicationControlService19SApplicationContextE+0x58> @ imm = #0x4
3752599c: e28dd014     	add	sp, sp, #20
375259a0: e8bd8030     	pop	{r4, r5, pc}
375259a4: ebfff837     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1f24
375259a8: 0000bb18     	andeq	r11, r0, r8, lsl r11
375259ac: 00000128     	andeq	r0, r0, r8, lsr #2
375259b0: 00000158     	andeq	r0, r0, r8, asr r1

375259b4 <_ZN11HmiAfwkBase21sgnUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE>:
375259b4: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x37525a10 <_ZN11HmiAfwkBase21sgnUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE+0x5c>
375259b8: e3a02006     	mov	r2, #6
375259bc: e92d4030     	push	{r4, r5, lr}
375259c0: e08fc00c     	add	r12, pc, r12
375259c4: e59f4048     	ldr	r4, [pc, #0x48]         @ 0x37525a14 <_ZN11HmiAfwkBase21sgnUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE+0x60>
375259c8: e24dd014     	sub	sp, sp, #20
375259cc: e59fe044     	ldr	lr, [pc, #0x44]         @ 0x37525a18 <_ZN11HmiAfwkBase21sgnUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE+0x64>
375259d0: e28d3004     	add	r3, sp, #4
375259d4: e3a05000     	mov	r5, #0
375259d8: e79c4004     	ldr	r4, [r12, r4]
375259dc: e58d1008     	str	r1, [sp, #0x8]
375259e0: e58d5004     	str	r5, [sp, #0x4]
375259e4: e5941000     	ldr	r1, [r4]
375259e8: e58d100c     	str	r1, [sp, #0xc]
375259ec: e79c100e     	ldr	r1, [r12, lr]
375259f0: ebfff7cd     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x20cc
375259f4: e59d200c     	ldr	r2, [sp, #0xc]
375259f8: e5943000     	ldr	r3, [r4]
375259fc: e1520003     	cmp	r2, r3
37525a00: 1a000001     	bne	0x37525a0c <_ZN11HmiAfwkBase21sgnUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE+0x58> @ imm = #0x4
37525a04: e28dd014     	add	sp, sp, #20
37525a08: e8bd8030     	pop	{r4, r5, pc}
37525a0c: ebfff81d     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1f8c
37525a10: 0000bab0     	strheq	r11, [r0], -r0
37525a14: 00000128     	andeq	r0, r0, r8, lsr #2
37525a18: 00000158     	andeq	r0, r0, r8, asr r1

37525a1c <_ZN11HmiAfwkBase11sgnUserStopEN20NUserSwitchDetection10SHumanUserE>:
37525a1c: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x37525a78 <_ZN11HmiAfwkBase11sgnUserStopEN20NUserSwitchDetection10SHumanUserE+0x5c>
37525a20: e3a02007     	mov	r2, #7
37525a24: e92d4030     	push	{r4, r5, lr}
37525a28: e08fc00c     	add	r12, pc, r12
37525a2c: e59f4048     	ldr	r4, [pc, #0x48]         @ 0x37525a7c <_ZN11HmiAfwkBase11sgnUserStopEN20NUserSwitchDetection10SHumanUserE+0x60>
37525a30: e24dd014     	sub	sp, sp, #20
37525a34: e59fe044     	ldr	lr, [pc, #0x44]         @ 0x37525a80 <_ZN11HmiAfwkBase11sgnUserStopEN20NUserSwitchDetection10SHumanUserE+0x64>
37525a38: e28d3004     	add	r3, sp, #4
37525a3c: e3a05000     	mov	r5, #0
37525a40: e79c4004     	ldr	r4, [r12, r4]
37525a44: e58d1008     	str	r1, [sp, #0x8]
37525a48: e58d5004     	str	r5, [sp, #0x4]
37525a4c: e5941000     	ldr	r1, [r4]
37525a50: e58d100c     	str	r1, [sp, #0xc]
37525a54: e79c100e     	ldr	r1, [r12, lr]
37525a58: ebfff7b3     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x2134
37525a5c: e59d200c     	ldr	r2, [sp, #0xc]
37525a60: e5943000     	ldr	r3, [r4]
37525a64: e1520003     	cmp	r2, r3
37525a68: 1a000001     	bne	0x37525a74 <_ZN11HmiAfwkBase11sgnUserStopEN20NUserSwitchDetection10SHumanUserE+0x58> @ imm = #0x4
37525a6c: e28dd014     	add	sp, sp, #20
37525a70: e8bd8030     	pop	{r4, r5, pc}
37525a74: ebfff803     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x1ff4
37525a78: 0000ba48     	andeq	r11, r0, r8, asr #20
37525a7c: 00000128     	andeq	r0, r0, r8, lsr #2
37525a80: 00000158     	andeq	r0, r0, r8, asr r1

37525a84 <_ZN11HmiAfwkBase22sgnUserSynchronizationEN20NUserSwitchDetection10SHumanUserE>:
37525a84: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x37525ae0 <_ZN11HmiAfwkBase22sgnUserSynchronizationEN20NUserSwitchDetection10SHumanUserE+0x5c>
37525a88: e3a02008     	mov	r2, #8
37525a8c: e92d4030     	push	{r4, r5, lr}
37525a90: e08fc00c     	add	r12, pc, r12
37525a94: e59f4048     	ldr	r4, [pc, #0x48]         @ 0x37525ae4 <_ZN11HmiAfwkBase22sgnUserSynchronizationEN20NUserSwitchDetection10SHumanUserE+0x60>
37525a98: e24dd014     	sub	sp, sp, #20
37525a9c: e59fe044     	ldr	lr, [pc, #0x44]         @ 0x37525ae8 <_ZN11HmiAfwkBase22sgnUserSynchronizationEN20NUserSwitchDetection10SHumanUserE+0x64>
37525aa0: e28d3004     	add	r3, sp, #4
37525aa4: e3a05000     	mov	r5, #0
37525aa8: e79c4004     	ldr	r4, [r12, r4]
37525aac: e58d1008     	str	r1, [sp, #0x8]
37525ab0: e58d5004     	str	r5, [sp, #0x4]
37525ab4: e5941000     	ldr	r1, [r4]
37525ab8: e58d100c     	str	r1, [sp, #0xc]
37525abc: e79c100e     	ldr	r1, [r12, lr]
37525ac0: ebfff799     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x219c
37525ac4: e59d200c     	ldr	r2, [sp, #0xc]
37525ac8: e5943000     	ldr	r3, [r4]
37525acc: e1520003     	cmp	r2, r3
37525ad0: 1a000001     	bne	0x37525adc <_ZN11HmiAfwkBase22sgnUserSynchronizationEN20NUserSwitchDetection10SHumanUserE+0x58> @ imm = #0x4
37525ad4: e28dd014     	add	sp, sp, #20
37525ad8: e8bd8030     	pop	{r4, r5, pc}
37525adc: ebfff7e9     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x205c
37525ae0: 0000b9e0     	andeq	r11, r0, r0, ror #19
37525ae4: 00000128     	andeq	r0, r0, r8, lsr #2
37525ae8: 00000158     	andeq	r0, r0, r8, asr r1

37525aec <_ZN11HmiAfwkBase21sgnUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE>:
37525aec: e92d4030     	push	{r4, r5, lr}
37525af0: e24dd01c     	sub	sp, sp, #28
37525af4: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x37525b54 <_ZN11HmiAfwkBase21sgnUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x68>
37525af8: e3a0c000     	mov	r12, #0
37525afc: e59fe054     	ldr	lr, [pc, #0x54]         @ 0x37525b58 <_ZN11HmiAfwkBase21sgnUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x6c>
37525b00: e3a02009     	mov	r2, #9
37525b04: e08f4004     	add	r4, pc, r4
37525b08: e58d1004     	str	r1, [sp, #0x4]
37525b0c: e59f5048     	ldr	r5, [pc, #0x48]         @ 0x37525b5c <_ZN11HmiAfwkBase21sgnUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x70>
37525b10: e28d300c     	add	r3, sp, #12
37525b14: e1a01004     	mov	r1, r4
37525b18: e794400e     	ldr	r4, [r4, lr]
37525b1c: e58dc00c     	str	r12, [sp, #0xc]
37525b20: e28dc004     	add	r12, sp, #4
37525b24: e58dc010     	str	r12, [sp, #0x10]
37525b28: e594e000     	ldr	lr, [r4]
37525b2c: e58de014     	str	lr, [sp, #0x14]
37525b30: e7911005     	ldr	r1, [r1, r5]
37525b34: ebfff77c     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x2210
37525b38: e59d2014     	ldr	r2, [sp, #0x14]
37525b3c: e5943000     	ldr	r3, [r4]
37525b40: e1520003     	cmp	r2, r3
37525b44: 1a000001     	bne	0x37525b50 <_ZN11HmiAfwkBase21sgnUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE+0x64> @ imm = #0x4
37525b48: e28dd01c     	add	sp, sp, #28
37525b4c: e8bd8030     	pop	{r4, r5, pc}
37525b50: ebfff7cc     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x20d0
37525b54: 0000b96c     	andeq	r11, r0, r12, ror #18
37525b58: 00000128     	andeq	r0, r0, r8, lsr #2
37525b5c: 00000158     	andeq	r0, r0, r8, asr r1

37525b60 <_ZN11HmiAfwkBase15sgnControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE>:
37525b60: e92d4030     	push	{r4, r5, lr}
37525b64: e24dd01c     	sub	sp, sp, #28
37525b68: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x37525bc8 <_ZN11HmiAfwkBase15sgnControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x68>
37525b6c: e3a0c000     	mov	r12, #0
37525b70: e59fe054     	ldr	lr, [pc, #0x54]         @ 0x37525bcc <_ZN11HmiAfwkBase15sgnControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x6c>
37525b74: e3a0200a     	mov	r2, #10
37525b78: e08f4004     	add	r4, pc, r4
37525b7c: e58d1004     	str	r1, [sp, #0x4]
37525b80: e59f5048     	ldr	r5, [pc, #0x48]         @ 0x37525bd0 <_ZN11HmiAfwkBase15sgnControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x70>
37525b84: e28d300c     	add	r3, sp, #12
37525b88: e1a01004     	mov	r1, r4
37525b8c: e794400e     	ldr	r4, [r4, lr]
37525b90: e58dc00c     	str	r12, [sp, #0xc]
37525b94: e28dc004     	add	r12, sp, #4
37525b98: e58dc010     	str	r12, [sp, #0x10]
37525b9c: e594e000     	ldr	lr, [r4]
37525ba0: e58de014     	str	lr, [sp, #0x14]
37525ba4: e7911005     	ldr	r1, [r1, r5]
37525ba8: ebfff75f     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x2284
37525bac: e59d2014     	ldr	r2, [sp, #0x14]
37525bb0: e5943000     	ldr	r3, [r4]
37525bb4: e1520003     	cmp	r2, r3
37525bb8: 1a000001     	bne	0x37525bc4 <_ZN11HmiAfwkBase15sgnControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE+0x64> @ imm = #0x4
37525bbc: e28dd01c     	add	sp, sp, #28
37525bc0: e8bd8030     	pop	{r4, r5, pc}
37525bc4: ebfff7af     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x2144
37525bc8: 0000b8f8     	strdeq	r11, r12, [r0], -r8
37525bcc: 00000128     	andeq	r0, r0, r8, lsr #2
37525bd0: 00000158     	andeq	r0, r0, r8, asr r1

37525bd4 <_ZN11HmiAfwkBase13sgnHMIStartedEv>:
37525bd4: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x37525c24 <_ZN11HmiAfwkBase13sgnHMIStartedEv+0x50>
37525bd8: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x37525c28 <_ZN11HmiAfwkBase13sgnHMIStartedEv+0x54>
37525bdc: e08f1001     	add	r1, pc, r1
37525be0: e52de004     	str	lr, [sp, #-0x4]!
37525be4: e24dd00c     	sub	sp, sp, #12
37525be8: e791c003     	ldr	r12, [r1, r3]
37525bec: e59c2000     	ldr	r2, [r12]
37525bf0: e58d2004     	str	r2, [sp, #0x4]
37525bf4: e59de004     	ldr	lr, [sp, #0x4]
37525bf8: e59c3000     	ldr	r3, [r12]
37525bfc: e15e0003     	cmp	lr, r3
37525c00: 1a000006     	bne	0x37525c20 <_ZN11HmiAfwkBase13sgnHMIStartedEv+0x4c> @ imm = #0x18
37525c04: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x37525c2c <_ZN11HmiAfwkBase13sgnHMIStartedEv+0x58>
37525c08: e3a0200b     	mov	r2, #11
37525c0c: e3a03000     	mov	r3, #0
37525c10: e791100c     	ldr	r1, [r1, r12]
37525c14: e28dd00c     	add	sp, sp, #12
37525c18: e49de004     	ldr	lr, [sp], #4
37525c1c: eafff742     	b	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x22f8
37525c20: ebfff798     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x21a0
37525c24: 0000b894     	muleq	r0, r4, r8
37525c28: 00000128     	andeq	r0, r0, r8, lsr #2
37525c2c: 00000158     	andeq	r0, r0, r8, asr r1

37525c30 <_ZN11HmiAfwkBase12sgnHMIPausedEv>:
37525c30: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x37525c80 <_ZN11HmiAfwkBase12sgnHMIPausedEv+0x50>
37525c34: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x37525c84 <_ZN11HmiAfwkBase12sgnHMIPausedEv+0x54>
37525c38: e08f1001     	add	r1, pc, r1
37525c3c: e52de004     	str	lr, [sp, #-0x4]!
37525c40: e24dd00c     	sub	sp, sp, #12
37525c44: e791c003     	ldr	r12, [r1, r3]
37525c48: e59c2000     	ldr	r2, [r12]
37525c4c: e58d2004     	str	r2, [sp, #0x4]
37525c50: e59de004     	ldr	lr, [sp, #0x4]
37525c54: e59c3000     	ldr	r3, [r12]
37525c58: e15e0003     	cmp	lr, r3
37525c5c: 1a000006     	bne	0x37525c7c <_ZN11HmiAfwkBase12sgnHMIPausedEv+0x4c> @ imm = #0x18
37525c60: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x37525c88 <_ZN11HmiAfwkBase12sgnHMIPausedEv+0x58>
37525c64: e3a0200c     	mov	r2, #12
37525c68: e3a03000     	mov	r3, #0
37525c6c: e791100c     	ldr	r1, [r1, r12]
37525c70: e28dd00c     	add	sp, sp, #12
37525c74: e49de004     	ldr	lr, [sp], #4
37525c78: eafff72b     	b	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x2354
37525c7c: ebfff781     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x21fc
37525c80: 0000b838     	andeq	r11, r0, r8, lsr r8
37525c84: 00000128     	andeq	r0, r0, r8, lsr #2
37525c88: 00000158     	andeq	r0, r0, r8, asr r1

37525c8c <_ZN11HmiAfwkBase13sgnHMIStoppedEv>:
37525c8c: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x37525cdc <_ZN11HmiAfwkBase13sgnHMIStoppedEv+0x50>
37525c90: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x37525ce0 <_ZN11HmiAfwkBase13sgnHMIStoppedEv+0x54>
37525c94: e08f1001     	add	r1, pc, r1
37525c98: e52de004     	str	lr, [sp, #-0x4]!
37525c9c: e24dd00c     	sub	sp, sp, #12
37525ca0: e791c003     	ldr	r12, [r1, r3]
37525ca4: e59c2000     	ldr	r2, [r12]
37525ca8: e58d2004     	str	r2, [sp, #0x4]
37525cac: e59de004     	ldr	lr, [sp, #0x4]
37525cb0: e59c3000     	ldr	r3, [r12]
37525cb4: e15e0003     	cmp	lr, r3
37525cb8: 1a000006     	bne	0x37525cd8 <_ZN11HmiAfwkBase13sgnHMIStoppedEv+0x4c> @ imm = #0x18
37525cbc: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x37525ce4 <_ZN11HmiAfwkBase13sgnHMIStoppedEv+0x58>
37525cc0: e3a0200d     	mov	r2, #13
37525cc4: e3a03000     	mov	r3, #0
37525cc8: e791100c     	ldr	r1, [r1, r12]
37525ccc: e28dd00c     	add	sp, sp, #12
37525cd0: e49de004     	ldr	lr, [sp], #4
37525cd4: eafff714     	b	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x23b0
37525cd8: ebfff76a     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x2258
37525cdc: 0000b7dc     	ldrdeq	r11, r12, [r0], -r12
37525ce0: 00000128     	andeq	r0, r0, r8, lsr #2
37525ce4: 00000158     	andeq	r0, r0, r8, asr r1

37525ce8 <_ZN11HmiAfwkBase20sgnConfirmUserChangeEi>:
37525ce8: e92d4030     	push	{r4, r5, lr}
37525cec: e24dd01c     	sub	sp, sp, #28
37525cf0: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x37525d50 <_ZN11HmiAfwkBase20sgnConfirmUserChangeEi+0x68>
37525cf4: e3a0c000     	mov	r12, #0
37525cf8: e59fe054     	ldr	lr, [pc, #0x54]         @ 0x37525d54 <_ZN11HmiAfwkBase20sgnConfirmUserChangeEi+0x6c>
37525cfc: e3a0200e     	mov	r2, #14
37525d00: e08f4004     	add	r4, pc, r4
37525d04: e58d1004     	str	r1, [sp, #0x4]
37525d08: e59f5048     	ldr	r5, [pc, #0x48]         @ 0x37525d58 <_ZN11HmiAfwkBase20sgnConfirmUserChangeEi+0x70>
37525d0c: e28d300c     	add	r3, sp, #12
37525d10: e1a01004     	mov	r1, r4
37525d14: e794400e     	ldr	r4, [r4, lr]
37525d18: e58dc00c     	str	r12, [sp, #0xc]
37525d1c: e28dc004     	add	r12, sp, #4
37525d20: e58dc010     	str	r12, [sp, #0x10]
37525d24: e594e000     	ldr	lr, [r4]
37525d28: e58de014     	str	lr, [sp, #0x14]
37525d2c: e7911005     	ldr	r1, [r1, r5]
37525d30: ebfff6fd     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x240c
37525d34: e59d2014     	ldr	r2, [sp, #0x14]
37525d38: e5943000     	ldr	r3, [r4]
37525d3c: e1520003     	cmp	r2, r3
37525d40: 1a000001     	bne	0x37525d4c <_ZN11HmiAfwkBase20sgnConfirmUserChangeEi+0x64> @ imm = #0x4
37525d44: e28dd01c     	add	sp, sp, #28
37525d48: e8bd8030     	pop	{r4, r5, pc}
37525d4c: ebfff74d     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x22cc
37525d50: 0000b770     	andeq	r11, r0, r0, ror r7
37525d54: 00000128     	andeq	r0, r0, r8, lsr #2
37525d58: 00000158     	andeq	r0, r0, r8, asr r1

37525d5c <_ZN11HmiAfwkBase18sgnConfirmUserStopEi>:
37525d5c: e92d4030     	push	{r4, r5, lr}
37525d60: e24dd01c     	sub	sp, sp, #28
37525d64: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x37525dc4 <_ZN11HmiAfwkBase18sgnConfirmUserStopEi+0x68>
37525d68: e3a0c000     	mov	r12, #0
37525d6c: e59fe054     	ldr	lr, [pc, #0x54]         @ 0x37525dc8 <_ZN11HmiAfwkBase18sgnConfirmUserStopEi+0x6c>
37525d70: e3a0200f     	mov	r2, #15
37525d74: e08f4004     	add	r4, pc, r4
37525d78: e58d1004     	str	r1, [sp, #0x4]
37525d7c: e59f5048     	ldr	r5, [pc, #0x48]         @ 0x37525dcc <_ZN11HmiAfwkBase18sgnConfirmUserStopEi+0x70>
37525d80: e28d300c     	add	r3, sp, #12
37525d84: e1a01004     	mov	r1, r4
37525d88: e794400e     	ldr	r4, [r4, lr]
37525d8c: e58dc00c     	str	r12, [sp, #0xc]
37525d90: e28dc004     	add	r12, sp, #4
37525d94: e58dc010     	str	r12, [sp, #0x10]
37525d98: e594e000     	ldr	lr, [r4]
37525d9c: e58de014     	str	lr, [sp, #0x14]
37525da0: e7911005     	ldr	r1, [r1, r5]
37525da4: ebfff6e0     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x2480
37525da8: e59d2014     	ldr	r2, [sp, #0x14]
37525dac: e5943000     	ldr	r3, [r4]
37525db0: e1520003     	cmp	r2, r3
37525db4: 1a000001     	bne	0x37525dc0 <_ZN11HmiAfwkBase18sgnConfirmUserStopEi+0x64> @ imm = #0x4
37525db8: e28dd01c     	add	sp, sp, #28
37525dbc: e8bd8030     	pop	{r4, r5, pc}
37525dc0: ebfff730     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x2340
37525dc4: 0000b6fc     	strdeq	r11, r12, [r0], -r12
37525dc8: 00000128     	andeq	r0, r0, r8, lsr #2
37525dcc: 00000158     	andeq	r0, r0, r8, asr r1

37525dd0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv>:
37525dd0: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
37525dd4: e1a06000     	mov	r6, r0
37525dd8: e59f4aac     	ldr	r4, [pc, #0xaac]        @ 0x3752688c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xabc>
37525ddc: e24dd024     	sub	sp, sp, #36
37525de0: e59fcaa8     	ldr	r12, [pc, #0xaa8]       @ 0x37526890 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xac0>
37525de4: e3510000     	cmp	r1, #0
37525de8: e08f4004     	add	r4, pc, r4
37525dec: e794500c     	ldr	r5, [r4, r12]
37525df0: e5950000     	ldr	r0, [r5]
37525df4: e58d001c     	str	r0, [sp, #0x1c]
37525df8: 1a00004d     	bne	0x37525f34 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x164> @ imm = #0x134
37525dfc: e352000f     	cmp	r2, #15
37525e00: 908ff102     	addls	pc, pc, r2, lsl #2
37525e04: ea000044     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #0x110
37525e08: ea00000e     	b	0x37525e48 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x78> @ imm = #0x38
37525e0c: ea000103     	b	0x37526220 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x450> @ imm = #0x40c
37525e10: ea0000ff     	b	0x37526214 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x444> @ imm = #0x3fc
37525e14: ea0000f3     	b	0x375261e8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x418> @ imm = #0x3cc
37525e18: ea0000ed     	b	0x375261d4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x404> @ imm = #0x3b4
37525e1c: ea0000d0     	b	0x37526164 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x394> @ imm = #0x340
37525e20: ea0000c7     	b	0x37526144 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x374> @ imm = #0x31c
37525e24: ea0000be     	b	0x37526124 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x354> @ imm = #0x2f8
37525e28: ea0000b5     	b	0x37526104 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x334> @ imm = #0x2d4
37525e2c: ea0000af     	b	0x375260f0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x320> @ imm = #0x2bc
37525e30: ea0000a9     	b	0x375260dc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x30c> @ imm = #0x2a4
37525e34: ea0000a5     	b	0x375260d0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x300> @ imm = #0x294
37525e38: ea0000a1     	b	0x375260c4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2f4> @ imm = #0x284
37525e3c: ea0000f1     	b	0x37526208 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x438> @ imm = #0x3c4
37525e40: ea0000eb     	b	0x375261f4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x424> @ imm = #0x3ac
37525e44: ea000099     	b	0x375260b0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2e0> @ imm = #0x264
37525e48: e59f9a44     	ldr	r9, [pc, #0xa44]        @ 0x37526894 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xac4>
37525e4c: e28d700c     	add	r7, sp, #12
37525e50: e5938004     	ldr	r8, [r3, #0x4]
37525e54: e7944009     	ldr	r4, [r4, r9]
37525e58: e1580007     	cmp	r8, r7
37525e5c: e58d400c     	str	r4, [sp, #0xc]
37525e60: e58d4010     	str	r4, [sp, #0x10]
37525e64: e58d4014     	str	r4, [sp, #0x14]
37525e68: e58d4018     	str	r4, [sp, #0x18]
37525e6c: 0a00000b     	beq	0x37525ea0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xd0> @ imm = #0x2c
37525e70: e1a01008     	mov	r1, r8
37525e74: e1a00007     	mov	r0, r7
37525e78: ebfff714     	bl	0x37523ad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x23b0
37525e7c: e2881004     	add	r1, r8, #4
37525e80: e28d0010     	add	r0, sp, #16
37525e84: ebfff711     	bl	0x37523ad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x23bc
37525e88: e2881008     	add	r1, r8, #8
37525e8c: e28d0014     	add	r0, sp, #20
37525e90: ebfff70e     	bl	0x37523ad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x23c8
37525e94: e288100c     	add	r1, r8, #12
37525e98: e28d0018     	add	r0, sp, #24
37525e9c: ebfff70b     	bl	0x37523ad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x23d4
37525ea0: e1a00006     	mov	r0, r6
37525ea4: e1a01007     	mov	r1, r7
37525ea8: ebfff6ab     	bl	0x3752395c <_ZN11HmiAfwkBase31sgnApplicationMetadataAvailableEN26NApplicationControlService20SApplicationMetadataE@plt> @ imm = #-0x2554
37525eac: e59d0018     	ldr	r0, [sp, #0x18]
37525eb0: e5903000     	ldr	r3, [r0]
37525eb4: e3530000     	cmp	r3, #0
37525eb8: 1a000217     	bne	0x3752671c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x94c> @ imm = #0x85c
37525ebc: e3a01002     	mov	r1, #2
37525ec0: e3a02004     	mov	r2, #4
37525ec4: ebfff6ce     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x24c8
37525ec8: e59d0014     	ldr	r0, [sp, #0x14]
37525ecc: e5902000     	ldr	r2, [r0]
37525ed0: e3520000     	cmp	r2, #0
37525ed4: 1a000205     	bne	0x375266f0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x920> @ imm = #0x814
37525ed8: e3a01002     	mov	r1, #2
37525edc: e3a02004     	mov	r2, #4
37525ee0: ebfff6c7     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x24e4
37525ee4: e59d0010     	ldr	r0, [sp, #0x10]
37525ee8: e5906000     	ldr	r6, [r0]
37525eec: e3560000     	cmp	r6, #0
37525ef0: 1a0001f3     	bne	0x375266c4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x8f4> @ imm = #0x7cc
37525ef4: e3a01002     	mov	r1, #2
37525ef8: e3a02004     	mov	r2, #4
37525efc: ebfff6c0     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x2500
37525f00: e59d000c     	ldr	r0, [sp, #0xc]
37525f04: e5901000     	ldr	r1, [r0]
37525f08: e3510000     	cmp	r1, #0
37525f0c: 1a0001e1     	bne	0x37526698 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x8c8> @ imm = #0x784
37525f10: e3a01002     	mov	r1, #2
37525f14: e3a02004     	mov	r2, #4
37525f18: ebfff6b9     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x251c
37525f1c: e59d801c     	ldr	r8, [sp, #0x1c]
37525f20: e5955000     	ldr	r5, [r5]
37525f24: e1580005     	cmp	r8, r5
37525f28: 1a000247     	bne	0x3752684c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa7c> @ imm = #0x91c
37525f2c: e28dd024     	add	sp, sp, #36
37525f30: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
37525f34: e351000c     	cmp	r1, #12
37525f38: 0a00004a     	beq	0x37526068 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x298> @ imm = #0x128
37525f3c: e351000a     	cmp	r1, #10
37525f40: 1afffff5     	bne	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x2c
37525f44: e5932004     	ldr	r2, [r3, #0x4]
37525f48: e59f7948     	ldr	r7, [pc, #0x948]        @ 0x37526898 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xac8>
37525f4c: e5931000     	ldr	r1, [r3]
37525f50: e5928000     	ldr	r8, [r2]
37525f54: e7949007     	ldr	r9, [r4, r7]
37525f58: e1580009     	cmp	r8, r9
37525f5c: 0a000167     	beq	0x37526500 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x730> @ imm = #0x59c
37525f60: e59f6934     	ldr	r6, [pc, #0x934]        @ 0x3752689c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xacc>
37525f64: e5923000     	ldr	r3, [r2]
37525f68: e7940006     	ldr	r0, [r4, r6]
37525f6c: e1530000     	cmp	r3, r0
37525f70: 0a0001c1     	beq	0x3752667c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x8ac> @ imm = #0x704
37525f74: e59f9924     	ldr	r9, [pc, #0x924]        @ 0x375268a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xad0>
37525f78: e794c009     	ldr	r12, [r4, r9]
37525f7c: e153000c     	cmp	r3, r12
37525f80: 0a0001b6     	beq	0x37526660 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x890> @ imm = #0x6d8
37525f84: e59f0918     	ldr	r0, [pc, #0x918]        @ 0x375268a4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xad4>
37525f88: e7947000     	ldr	r7, [r4, r0]
37525f8c: e1530007     	cmp	r3, r7
37525f90: 0a0001ab     	beq	0x37526644 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x874> @ imm = #0x6ac
37525f94: e59fc90c     	ldr	r12, [pc, #0x90c]       @ 0x375268a8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xad8>
37525f98: e794600c     	ldr	r6, [r4, r12]
37525f9c: e1530006     	cmp	r3, r6
37525fa0: 0a0001a0     	beq	0x37526628 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x858> @ imm = #0x680
37525fa4: e59f7900     	ldr	r7, [pc, #0x900]        @ 0x375268ac <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xadc>
37525fa8: e7948007     	ldr	r8, [r4, r7]
37525fac: e1530008     	cmp	r3, r8
37525fb0: 0a000195     	beq	0x3752660c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x83c> @ imm = #0x654
37525fb4: e59f68f4     	ldr	r6, [pc, #0x8f4]        @ 0x375268b0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xae0>
37525fb8: e7940006     	ldr	r0, [r4, r6]
37525fbc: e1530000     	cmp	r3, r0
37525fc0: 0a00018a     	beq	0x375265f0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x820> @ imm = #0x628
37525fc4: e59f88e8     	ldr	r8, [pc, #0x8e8]        @ 0x375268b4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xae4>
37525fc8: e7949008     	ldr	r9, [r4, r8]
37525fcc: e1530009     	cmp	r3, r9
37525fd0: 0a00017f     	beq	0x375265d4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x804> @ imm = #0x5fc
37525fd4: e59f08dc     	ldr	r0, [pc, #0x8dc]        @ 0x375268b8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xae8>
37525fd8: e7947000     	ldr	r7, [r4, r0]
37525fdc: e1530007     	cmp	r3, r7
37525fe0: 0a000174     	beq	0x375265b8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x7e8> @ imm = #0x5d0
37525fe4: e59f98d0     	ldr	r9, [pc, #0x8d0]        @ 0x375268bc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xaec>
37525fe8: e794c009     	ldr	r12, [r4, r9]
37525fec: e153000c     	cmp	r3, r12
37525ff0: 0a00015b     	beq	0x37526564 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x794> @ imm = #0x56c
37525ff4: e59f78c4     	ldr	r7, [pc, #0x8c4]        @ 0x375268c0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xaf0>
37525ff8: e7948007     	ldr	r8, [r4, r7]
37525ffc: e1530008     	cmp	r3, r8
37526000: 0a000150     	beq	0x37526548 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x778> @ imm = #0x540
37526004: e59fc8b8     	ldr	r12, [pc, #0x8b8]       @ 0x375268c4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xaf4>
37526008: e794600c     	ldr	r6, [r4, r12]
3752600c: e1530006     	cmp	r3, r6
37526010: 0a000145     	beq	0x3752652c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x75c> @ imm = #0x514
37526014: e59f88ac     	ldr	r8, [pc, #0x8ac]        @ 0x375268c8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xaf8>
37526018: e7949008     	ldr	r9, [r4, r8]
3752601c: e1530009     	cmp	r3, r9
37526020: 0a00013a     	beq	0x37526510 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x740> @ imm = #0x4e8
37526024: e59f68a0     	ldr	r6, [pc, #0x8a0]        @ 0x375268cc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xafc>
37526028: e7940006     	ldr	r0, [r4, r6]
3752602c: e1530000     	cmp	r3, r0
37526030: 0a000159     	beq	0x3752659c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x7cc> @ imm = #0x564
37526034: e59f9894     	ldr	r9, [pc, #0x894]        @ 0x375268d0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb00>
37526038: e794c009     	ldr	r12, [r4, r9]
3752603c: e153000c     	cmp	r3, r12
37526040: 0a00014e     	beq	0x37526580 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x7b0> @ imm = #0x538
37526044: e59f0888     	ldr	r0, [pc, #0x888]        @ 0x375268d4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb04>
37526048: e7944000     	ldr	r4, [r4, r0]
3752604c: e1530004     	cmp	r3, r4
37526050: 1affffb1     	bne	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x13c
37526054: e5922004     	ldr	r2, [r2, #0x4]
37526058: e3520000     	cmp	r2, #0
3752605c: 03a0200f     	moveq	r2, #15
37526060: 05812000     	streq	r2, [r1]
37526064: eaffffac     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x150
37526068: e352000a     	cmp	r2, #10
3752606c: 908ff102     	addls	pc, pc, r2, lsl #2
37526070: ea00000a     	b	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #0x28
37526074: ea000106     	b	0x37526494 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x6c4> @ imm = #0x418
37526078: ea000008     	b	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #0x20
3752607c: ea000007     	b	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #0x1c
37526080: ea000006     	b	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #0x18
37526084: ea000005     	b	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #0x14
37526088: ea0000e6     	b	0x37526428 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x658> @ imm = #0x398
3752608c: ea0000a5     	b	0x37526328 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x558> @ imm = #0x294
37526090: ea000097     	b	0x375262f4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x524> @ imm = #0x25c
37526094: ea0000c8     	b	0x375263bc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5ec> @ imm = #0x320
37526098: ea000070     	b	0x37526260 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x490> @ imm = #0x1c0
3752609c: ea000062     	b	0x3752622c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x45c> @ imm = #0x188
375260a0: e5939000     	ldr	r9, [r3]
375260a4: e3e00000     	mvn	r0, #0
375260a8: e5890000     	str	r0, [r9]
375260ac: eaffff9a     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x198
375260b0: e5938004     	ldr	r8, [r3, #0x4]
375260b4: e1a00006     	mov	r0, r6
375260b8: e5981000     	ldr	r1, [r8]
375260bc: ebfff65f     	bl	0x37523a40 <_ZN11HmiAfwkBase18sgnConfirmUserStopEi@plt> @ imm = #-0x2684
375260c0: eaffff95     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x1ac
375260c4: e1a00006     	mov	r0, r6
375260c8: ebfff638     	bl	0x375239b0 <_ZN11HmiAfwkBase12sgnHMIPausedEv@plt> @ imm = #-0x2720
375260cc: eaffff92     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x1b8
375260d0: e1a00006     	mov	r0, r6
375260d4: ebfff69b     	bl	0x37523b48 <_ZN11HmiAfwkBase13sgnHMIStartedEv@plt> @ imm = #-0x2594
375260d8: eaffff8f     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x1c4
375260dc: e593e004     	ldr	lr, [r3, #0x4]
375260e0: e1a00006     	mov	r0, r6
375260e4: e59e1000     	ldr	r1, [lr]
375260e8: ebfff68d     	bl	0x37523b24 <_ZN11HmiAfwkBase15sgnControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE@plt> @ imm = #-0x25cc
375260ec: eaffff8a     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x1d8
375260f0: e5931004     	ldr	r1, [r3, #0x4]
375260f4: e1a00006     	mov	r0, r6
375260f8: e5911000     	ldr	r1, [r1]
375260fc: ebfff61f     	bl	0x37523980 <_ZN11HmiAfwkBase21sgnUserDetectionErrorEN20NUserSwitchDetection26EUserSwitchDetectionErrorsE@plt> @ imm = #-0x2784
37526100: eaffff85     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x1ec
37526104: e5932004     	ldr	r2, [r3, #0x4]
37526108: e1a00006     	mov	r0, r6
3752610c: e28d100c     	add	r1, sp, #12
37526110: e892000c     	ldm	r2, {r2, r3}
37526114: e58d200c     	str	r2, [sp, #0xc]
37526118: e58d3010     	str	r3, [sp, #0x10]
3752611c: ebfff641     	bl	0x37523a28 <_ZN11HmiAfwkBase22sgnUserSynchronizationEN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x26fc
37526120: eaffff7d     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x20c
37526124: e593c004     	ldr	r12, [r3, #0x4]
37526128: e1a00006     	mov	r0, r6
3752612c: e28d100c     	add	r1, sp, #12
37526130: e89c000c     	ldm	r12, {r2, r3}
37526134: e58d200c     	str	r2, [sp, #0xc]
37526138: e58d3010     	str	r3, [sp, #0x10]
3752613c: ebfff66f     	bl	0x37523b00 <_ZN11HmiAfwkBase11sgnUserStopEN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x2644
37526140: eaffff75     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x22c
37526144: e5934004     	ldr	r4, [r3, #0x4]
37526148: e1a00006     	mov	r0, r6
3752614c: e28d100c     	add	r1, sp, #12
37526150: e894000c     	ldm	r4, {r2, r3}
37526154: e58d200c     	str	r2, [sp, #0xc]
37526158: e58d3010     	str	r3, [sp, #0x10]
3752615c: ebfff5f8     	bl	0x37523944 <_ZN11HmiAfwkBase21sgnUserChangeDetectedEN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x2820
37526160: eaffff6d     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x24c
37526164: e59f9728     	ldr	r9, [pc, #0x728]        @ 0x37526894 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xac4>
37526168: e3a00000     	mov	r0, #0
3752616c: e5938004     	ldr	r8, [r3, #0x4]
37526170: e28d700c     	add	r7, sp, #12
37526174: e58d000c     	str	r0, [sp, #0xc]
37526178: e58d0010     	str	r0, [sp, #0x10]
3752617c: e1580007     	cmp	r8, r7
37526180: e794e009     	ldr	lr, [r4, r9]
37526184: e58de014     	str	lr, [sp, #0x14]
37526188: 0a000006     	beq	0x375261a8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x3d8> @ imm = #0x18
3752618c: e5982000     	ldr	r2, [r8]
37526190: e2881008     	add	r1, r8, #8
37526194: e598c004     	ldr	r12, [r8, #0x4]
37526198: e28d0014     	add	r0, sp, #20
3752619c: e58d200c     	str	r2, [sp, #0xc]
375261a0: e58dc010     	str	r12, [sp, #0x10]
375261a4: ebfff664     	bl	0x37523b3c <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0x2670
375261a8: e1a00006     	mov	r0, r6
375261ac: e1a01007     	mov	r1, r7
375261b0: ebfff610     	bl	0x375239f8 <_ZN11HmiAfwkBase17sgnContextChangedEN26NApplicationControlService19SApplicationContextE@plt> @ imm = #-0x27c0
375261b4: e59d0014     	ldr	r0, [sp, #0x14]
375261b8: e5906000     	ldr	r6, [r0]
375261bc: e3560000     	cmp	r6, #0
375261c0: 1a000160     	bne	0x37526748 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x978> @ imm = #0x580
375261c4: e3a01001     	mov	r1, #1
375261c8: e3a02004     	mov	r2, #4
375261cc: ebfff60c     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x27d0
375261d0: eaffff51     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x2bc
375261d4: e5931004     	ldr	r1, [r3, #0x4]
375261d8: e1a00006     	mov	r0, r6
375261dc: e1c120d0     	ldrd	r2, r3, [r1]
375261e0: ebfff5c8     	bl	0x37523908 <_ZN11HmiAfwkBase19sgnRegistrationDoneEy@plt> @ imm = #-0x28e0
375261e4: eaffff4c     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x2d0
375261e8: e1a00006     	mov	r0, r6
375261ec: ebfff66d     	bl	0x37523ba8 <_ZN11HmiAfwkBase18sgnStopApplicationEv@plt> @ imm = #-0x264c
375261f0: eaffff49     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x2dc
375261f4: e5933004     	ldr	r3, [r3, #0x4]
375261f8: e1a00006     	mov	r0, r6
375261fc: e5931000     	ldr	r1, [r3]
37526200: ebfff62f     	bl	0x37523ac4 <_ZN11HmiAfwkBase20sgnConfirmUserChangeEi@plt> @ imm = #-0x2744
37526204: eaffff44     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x2f0
37526208: e1a00006     	mov	r0, r6
3752620c: ebfff617     	bl	0x37523a70 <_ZN11HmiAfwkBase13sgnHMIStoppedEv@plt> @ imm = #-0x27a4
37526210: eaffff41     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x2fc
37526214: e1a00006     	mov	r0, r6
37526218: ebfff63e     	bl	0x37523b18 <_ZN11HmiAfwkBase19sgnPauseApplicationEv@plt> @ imm = #-0x2708
3752621c: eaffff3e     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x308
37526220: e1a00006     	mov	r0, r6
37526224: ebfff5c3     	bl	0x37523938 <_ZN11HmiAfwkBase19sgnStartApplicationEv@plt> @ imm = #-0x28f4
37526228: eaffff3b     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x314
3752622c: e5931004     	ldr	r1, [r3, #0x4]
37526230: e5917000     	ldr	r7, [r1]
37526234: e3570000     	cmp	r7, #0
37526238: 1affff98     	bne	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #-0x1a0
3752623c: e59f8694     	ldr	r8, [pc, #0x694]        @ 0x375268d8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb08>
37526240: e5939000     	ldr	r9, [r3]
37526244: e7948008     	ldr	r8, [r4, r8]
37526248: e5986000     	ldr	r6, [r8]
3752624c: f57ff05f     	dmb	sy
37526250: e3560000     	cmp	r6, #0
37526254: 0a00015c     	beq	0x375267cc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x9fc> @ imm = #0x570
37526258: e5896000     	str	r6, [r9]
3752625c: eaffff2e     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x348
37526260: e5936004     	ldr	r6, [r3, #0x4]
37526264: e5960000     	ldr	r0, [r6]
37526268: e3500000     	cmp	r0, #0
3752626c: 1affff8b     	bne	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #-0x1d4
37526270: e59f7664     	ldr	r7, [pc, #0x664]        @ 0x375268dc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb0c>
37526274: e5939000     	ldr	r9, [r3]
37526278: e7948007     	ldr	r8, [r4, r7]
3752627c: e5986000     	ldr	r6, [r8]
37526280: f57ff05f     	dmb	sy
37526284: e3560000     	cmp	r6, #0
37526288: 1afffff2     	bne	0x37526258 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x488> @ imm = #-0x38
3752628c: e28d700c     	add	r7, sp, #12
37526290: e59fe648     	ldr	lr, [pc, #0x648]        @ 0x375268e0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb10>
37526294: e1a00007     	mov	r0, r7
37526298: e08f100e     	add	r1, pc, lr
3752629c: ebfff62c     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2750
375262a0: e59f163c     	ldr	r1, [pc, #0x63c]        @ 0x375268e4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb14>
375262a4: e59f263c     	ldr	r2, [pc, #0x63c]        @ 0x375268e8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb18>
375262a8: e300c113     	movw	r12, #0x113
375262ac: e1a00007     	mov	r0, r7
375262b0: e3a03004     	mov	r3, #4
375262b4: e7941001     	ldr	r1, [r4, r1]
375262b8: e7942002     	ldr	r2, [r4, r2]
375262bc: e58d6004     	str	r6, [sp, #0x4]
375262c0: e58dc000     	str	r12, [sp]
375262c4: ebfff5f8     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x2820
375262c8: e1a06000     	mov	r6, r0
375262cc: e59d000c     	ldr	r0, [sp, #0xc]
375262d0: e5904000     	ldr	r4, [r0]
375262d4: e3540000     	cmp	r4, #0
375262d8: 1a000125     	bne	0x37526774 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x9a4> @ imm = #0x494
375262dc: e3a01001     	mov	r1, #1
375262e0: e3a02004     	mov	r2, #4
375262e4: ebfff5c6     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x28e8
375262e8: f57ff05f     	dmb	sy
375262ec: e5886000     	str	r6, [r8]
375262f0: eaffffd8     	b	0x37526258 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x488> @ imm = #-0xa0
375262f4: e5937004     	ldr	r7, [r3, #0x4]
375262f8: e5978000     	ldr	r8, [r7]
375262fc: e3580000     	cmp	r8, #0
37526300: 1affff66     	bne	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #-0x268
37526304: e59f05e0     	ldr	r0, [pc, #0x5e0]        @ 0x375268ec <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb1c>
37526308: e5939000     	ldr	r9, [r3]
3752630c: e7946000     	ldr	r6, [r4, r0]
37526310: e5968000     	ldr	r8, [r6]
37526314: f57ff05f     	dmb	sy
37526318: e3580000     	cmp	r8, #0
3752631c: 0a00013a     	beq	0x3752680c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa3c> @ imm = #0x4e8
37526320: e5898000     	str	r8, [r9]
37526324: eafffefc     	b	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x410
37526328: e5939004     	ldr	r9, [r3, #0x4]
3752632c: e5997000     	ldr	r7, [r9]
37526330: e3570000     	cmp	r7, #0
37526334: 1affff59     	bne	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #-0x29c
37526338: e59f85ac     	ldr	r8, [pc, #0x5ac]        @ 0x375268ec <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb1c>
3752633c: e5939000     	ldr	r9, [r3]
37526340: e7946008     	ldr	r6, [r4, r8]
37526344: e5968000     	ldr	r8, [r6]
37526348: f57ff05f     	dmb	sy
3752634c: e3580000     	cmp	r8, #0
37526350: 1afffff2     	bne	0x37526320 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x550> @ imm = #-0x38
37526354: e28d700c     	add	r7, sp, #12
37526358: e59f0590     	ldr	r0, [pc, #0x590]        @ 0x375268f0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb20>
3752635c: e08f1000     	add	r1, pc, r0
37526360: e1a00007     	mov	r0, r7
37526364: ebfff5fa     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2818
37526368: e59f1584     	ldr	r1, [pc, #0x584]        @ 0x375268f4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb24>
3752636c: e59f2584     	ldr	r2, [pc, #0x584]        @ 0x375268f8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb28>
37526370: e300c103     	movw	r12, #0x103
37526374: e1a00007     	mov	r0, r7
37526378: e3a03008     	mov	r3, #8
3752637c: e7941001     	ldr	r1, [r4, r1]
37526380: e7942002     	ldr	r2, [r4, r2]
37526384: e58d8004     	str	r8, [sp, #0x4]
37526388: e58dc000     	str	r12, [sp]
3752638c: ebfff5c6     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x28e8
37526390: e1a08000     	mov	r8, r0
37526394: e59d000c     	ldr	r0, [sp, #0xc]
37526398: e5904000     	ldr	r4, [r0]
3752639c: e3540000     	cmp	r4, #0
375263a0: 1a0000fe     	bne	0x375267a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x9d0> @ imm = #0x3f8
375263a4: e3a01001     	mov	r1, #1
375263a8: e3a02004     	mov	r2, #4
375263ac: ebfff594     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x29b0
375263b0: f57ff05f     	dmb	sy
375263b4: e5868000     	str	r8, [r6]
375263b8: eaffffd8     	b	0x37526320 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x550> @ imm = #-0xa0
375263bc: e5939004     	ldr	r9, [r3, #0x4]
375263c0: e5998000     	ldr	r8, [r9]
375263c4: e3580000     	cmp	r8, #0
375263c8: 1affff34     	bne	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #-0x330
375263cc: e59f6518     	ldr	r6, [pc, #0x518]        @ 0x375268ec <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb1c>
375263d0: e5939000     	ldr	r9, [r3]
375263d4: e7946006     	ldr	r6, [r4, r6]
375263d8: e5968000     	ldr	r8, [r6]
375263dc: f57ff05f     	dmb	sy
375263e0: e3580000     	cmp	r8, #0
375263e4: 1affffcd     	bne	0x37526320 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x550> @ imm = #-0xcc
375263e8: e59f350c     	ldr	r3, [pc, #0x50c]        @ 0x375268fc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb2c>
375263ec: e28d700c     	add	r7, sp, #12
375263f0: e08f1003     	add	r1, pc, r3
375263f4: e1a00007     	mov	r0, r7
375263f8: ebfff5d5     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x28ac
375263fc: e59f14f0     	ldr	r1, [pc, #0x4f0]        @ 0x375268f4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb24>
37526400: e59f24f0     	ldr	r2, [pc, #0x4f0]        @ 0x375268f8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb28>
37526404: e300c103     	movw	r12, #0x103
37526408: e1a00007     	mov	r0, r7
3752640c: e3a03008     	mov	r3, #8
37526410: e7941001     	ldr	r1, [r4, r1]
37526414: e7942002     	ldr	r2, [r4, r2]
37526418: e58d8004     	str	r8, [sp, #0x4]
3752641c: e58dc000     	str	r12, [sp]
37526420: ebfff5a1     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x297c
37526424: eaffffd9     	b	0x37526390 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c0> @ imm = #-0x9c
37526428: e5936004     	ldr	r6, [r3, #0x4]
3752642c: e5969000     	ldr	r9, [r6]
37526430: e3590000     	cmp	r9, #0
37526434: 1affff19     	bne	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #-0x39c
37526438: e59f74c0     	ldr	r7, [pc, #0x4c0]        @ 0x37526900 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb30>
3752643c: e5939000     	ldr	r9, [r3]
37526440: e7948007     	ldr	r8, [r4, r7]
37526444: e5986000     	ldr	r6, [r8]
37526448: f57ff05f     	dmb	sy
3752644c: e3560000     	cmp	r6, #0
37526450: 1affff80     	bne	0x37526258 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x488> @ imm = #-0x200
37526454: e28d700c     	add	r7, sp, #12
37526458: e59f04a4     	ldr	r0, [pc, #0x4a4]        @ 0x37526904 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb34>
3752645c: e08f1000     	add	r1, pc, r0
37526460: e1a00007     	mov	r0, r7
37526464: ebfff5ba     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2918
37526468: e59f1498     	ldr	r1, [pc, #0x498]        @ 0x37526908 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb38>
3752646c: e59f2498     	ldr	r2, [pc, #0x498]        @ 0x3752690c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb3c>
37526470: e300c103     	movw	r12, #0x103
37526474: e1a00007     	mov	r0, r7
37526478: e3a0300c     	mov	r3, #12
3752647c: e7941001     	ldr	r1, [r4, r1]
37526480: e7942002     	ldr	r2, [r4, r2]
37526484: e58d6004     	str	r6, [sp, #0x4]
37526488: e58dc000     	str	r12, [sp]
3752648c: ebfff586     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x29e8
37526490: eaffff8c     	b	0x375262c8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x4f8> @ imm = #-0x1d0
37526494: e5938004     	ldr	r8, [r3, #0x4]
37526498: e5986000     	ldr	r6, [r8]
3752649c: e3560000     	cmp	r6, #0
375264a0: 1afffefe     	bne	0x375260a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x2d0> @ imm = #-0x408
375264a4: e59f7464     	ldr	r7, [pc, #0x464]        @ 0x37526910 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb40>
375264a8: e5939000     	ldr	r9, [r3]
375264ac: e7948007     	ldr	r8, [r4, r7]
375264b0: e5986000     	ldr	r6, [r8]
375264b4: f57ff05f     	dmb	sy
375264b8: e3560000     	cmp	r6, #0
375264bc: 1affff65     	bne	0x37526258 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x488> @ imm = #-0x26c
375264c0: e28d700c     	add	r7, sp, #12
375264c4: e59fe448     	ldr	lr, [pc, #0x448]        @ 0x37526914 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb44>
375264c8: e1a00007     	mov	r0, r7
375264cc: e08f100e     	add	r1, pc, lr
375264d0: ebfff59f     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2984
375264d4: e59f143c     	ldr	r1, [pc, #0x43c]        @ 0x37526918 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb48>
375264d8: e59f243c     	ldr	r2, [pc, #0x43c]        @ 0x3752691c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb4c>
375264dc: e300c103     	movw	r12, #0x103
375264e0: e1a00007     	mov	r0, r7
375264e4: e3a03010     	mov	r3, #16
375264e8: e7941001     	ldr	r1, [r4, r1]
375264ec: e7942002     	ldr	r2, [r4, r2]
375264f0: e58d6004     	str	r6, [sp, #0x4]
375264f4: e58dc000     	str	r12, [sp]
375264f8: ebfff56b     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x2a54
375264fc: eaffff71     	b	0x375262c8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x4f8> @ imm = #-0x23c
37526500: e592c004     	ldr	r12, [r2, #0x4]
37526504: e35c0000     	cmp	r12, #0
37526508: 0581c000     	streq	r12, [r1]
3752650c: eafffe93     	b	0x37525f60 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x190> @ imm = #-0x5b4
37526510: e592c004     	ldr	r12, [r2, #0x4]
37526514: e35c0000     	cmp	r12, #0
37526518: 1afffec9     	bne	0x37526044 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x274> @ imm = #-0x4dc
3752651c: e3a0300c     	mov	r3, #12
37526520: e5813000     	str	r3, [r1]
37526524: e5923000     	ldr	r3, [r2]
37526528: eafffebd     	b	0x37526024 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x254> @ imm = #-0x50c
3752652c: e5920004     	ldr	r0, [r2, #0x4]
37526530: e3500000     	cmp	r0, #0
37526534: 1afffebe     	bne	0x37526034 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x264> @ imm = #-0x508
37526538: e3a0700b     	mov	r7, #11
3752653c: e5817000     	str	r7, [r1]
37526540: e5923000     	ldr	r3, [r2]
37526544: eafffeb2     	b	0x37526014 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x244> @ imm = #-0x538
37526548: e5929004     	ldr	r9, [r2, #0x4]
3752654c: e3590000     	cmp	r9, #0
37526550: 1afffeb3     	bne	0x37526024 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x254> @ imm = #-0x534
37526554: e3a0300a     	mov	r3, #10
37526558: e5813000     	str	r3, [r1]
3752655c: e5923000     	ldr	r3, [r2]
37526560: eafffea7     	b	0x37526004 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x234> @ imm = #-0x564
37526564: e5926004     	ldr	r6, [r2, #0x4]
37526568: e3560000     	cmp	r6, #0
3752656c: 1afffea8     	bne	0x37526014 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x244> @ imm = #-0x560
37526570: e3a00009     	mov	r0, #9
37526574: e5810000     	str	r0, [r1]
37526578: e5923000     	ldr	r3, [r2]
3752657c: eafffe9c     	b	0x37525ff4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x224> @ imm = #-0x590
37526580: e5923004     	ldr	r3, [r2, #0x4]
37526584: e3530000     	cmp	r3, #0
37526588: 1afffe63     	bne	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x674
3752658c: e3a0600e     	mov	r6, #14
37526590: e5816000     	str	r6, [r1]
37526594: e5923000     	ldr	r3, [r2]
37526598: eafffea9     	b	0x37526044 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x274> @ imm = #-0x55c
3752659c: e5927004     	ldr	r7, [r2, #0x4]
375265a0: e3570000     	cmp	r7, #0
375265a4: 1afffe5c     	bne	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x690
375265a8: e3a0800d     	mov	r8, #13
375265ac: e5818000     	str	r8, [r1]
375265b0: e5923000     	ldr	r3, [r2]
375265b4: eafffe9e     	b	0x37526034 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x264> @ imm = #-0x588
375265b8: e5928004     	ldr	r8, [r2, #0x4]
375265bc: e3580000     	cmp	r8, #0
375265c0: 1afffe8f     	bne	0x37526004 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x234> @ imm = #-0x5c4
375265c4: e3a03008     	mov	r3, #8
375265c8: e5813000     	str	r3, [r1]
375265cc: e5923000     	ldr	r3, [r2]
375265d0: eafffe83     	b	0x37525fe4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x214> @ imm = #-0x5f4
375265d4: e592c004     	ldr	r12, [r2, #0x4]
375265d8: e35c0000     	cmp	r12, #0
375265dc: 1afffe84     	bne	0x37525ff4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x224> @ imm = #-0x5f0
375265e0: e3a06007     	mov	r6, #7
375265e4: e5816000     	str	r6, [r1]
375265e8: e5923000     	ldr	r3, [r2]
375265ec: eafffe78     	b	0x37525fd4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x204> @ imm = #-0x620
375265f0: e5927004     	ldr	r7, [r2, #0x4]
375265f4: e3570000     	cmp	r7, #0
375265f8: 1afffe79     	bne	0x37525fe4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x214> @ imm = #-0x61c
375265fc: e3a03006     	mov	r3, #6
37526600: e5813000     	str	r3, [r1]
37526604: e5923000     	ldr	r3, [r2]
37526608: eafffe6d     	b	0x37525fc4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1f4> @ imm = #-0x64c
3752660c: e5929004     	ldr	r9, [r2, #0x4]
37526610: e3590000     	cmp	r9, #0
37526614: 1afffe6e     	bne	0x37525fd4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x204> @ imm = #-0x648
37526618: e3a0c005     	mov	r12, #5
3752661c: e581c000     	str	r12, [r1]
37526620: e5923000     	ldr	r3, [r2]
37526624: eafffe62     	b	0x37525fb4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1e4> @ imm = #-0x678
37526628: e5920004     	ldr	r0, [r2, #0x4]
3752662c: e3500000     	cmp	r0, #0
37526630: 1afffe63     	bne	0x37525fc4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1f4> @ imm = #-0x674
37526634: e3a03004     	mov	r3, #4
37526638: e5813000     	str	r3, [r1]
3752663c: e5923000     	ldr	r3, [r2]
37526640: eafffe57     	b	0x37525fa4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1d4> @ imm = #-0x6a4
37526644: e5928004     	ldr	r8, [r2, #0x4]
37526648: e3580000     	cmp	r8, #0
3752664c: 1afffe58     	bne	0x37525fb4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1e4> @ imm = #-0x6a0
37526650: e3a09003     	mov	r9, #3
37526654: e5819000     	str	r9, [r1]
37526658: e5923000     	ldr	r3, [r2]
3752665c: eafffe4c     	b	0x37525f94 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1c4> @ imm = #-0x6d0
37526660: e5926004     	ldr	r6, [r2, #0x4]
37526664: e3560000     	cmp	r6, #0
37526668: 1afffe4d     	bne	0x37525fa4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1d4> @ imm = #-0x6cc
3752666c: e3a03002     	mov	r3, #2
37526670: e5813000     	str	r3, [r1]
37526674: e5923000     	ldr	r3, [r2]
37526678: eafffe41     	b	0x37525f84 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1b4> @ imm = #-0x6fc
3752667c: e5927004     	ldr	r7, [r2, #0x4]
37526680: e3570000     	cmp	r7, #0
37526684: 1afffe42     	bne	0x37525f94 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1c4> @ imm = #-0x6f8
37526688: e3a08001     	mov	r8, #1
3752668c: e5818000     	str	r8, [r1]
37526690: e5923000     	ldr	r3, [r2]
37526694: eafffe36     	b	0x37525f74 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1a4> @ imm = #-0x728
37526698: e3710001     	cmn	r1, #1
3752669c: 0afffe1e     	beq	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x788
375266a0: e1909f9f     	ldrex	r9, [r0]
375266a4: e2499001     	sub	r9, r9, #1
375266a8: e1802f99     	strex	r2, r9, [r0]
375266ac: e3320000     	teq	r2, #0
375266b0: 1afffffa     	bne	0x375266a0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x8d0> @ imm = #-0x18
375266b4: e3590000     	cmp	r9, #0
375266b8: 1afffe17     	bne	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x7a4
375266bc: e59d000c     	ldr	r0, [sp, #0xc]
375266c0: eafffe12     	b	0x37525f10 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x140> @ imm = #-0x7b8
375266c4: e3760001     	cmn	r6, #1
375266c8: 0afffe0c     	beq	0x37525f00 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x130> @ imm = #-0x7d0
375266cc: e1907f9f     	ldrex	r7, [r0]
375266d0: e2477001     	sub	r7, r7, #1
375266d4: e1802f97     	strex	r2, r7, [r0]
375266d8: e3320000     	teq	r2, #0
375266dc: 1afffffa     	bne	0x375266cc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x8fc> @ imm = #-0x18
375266e0: e3570000     	cmp	r7, #0
375266e4: 1afffe05     	bne	0x37525f00 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x130> @ imm = #-0x7ec
375266e8: e59d0010     	ldr	r0, [sp, #0x10]
375266ec: eafffe00     	b	0x37525ef4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x124> @ imm = #-0x800
375266f0: e3720001     	cmn	r2, #1
375266f4: 0afffdfa     	beq	0x37525ee4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x114> @ imm = #-0x818
375266f8: e190cf9f     	ldrex	r12, [r0]
375266fc: e24cc001     	sub	r12, r12, #1
37526700: e1802f9c     	strex	r2, r12, [r0]
37526704: e3320000     	teq	r2, #0
37526708: 1afffffa     	bne	0x375266f8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x928> @ imm = #-0x18
3752670c: e35c0000     	cmp	r12, #0
37526710: 1afffdf3     	bne	0x37525ee4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x114> @ imm = #-0x834
37526714: e59d0014     	ldr	r0, [sp, #0x14]
37526718: eafffdee     	b	0x37525ed8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x108> @ imm = #-0x848
3752671c: e3730001     	cmn	r3, #1
37526720: 0afffde8     	beq	0x37525ec8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8> @ imm = #-0x860
37526724: e190ef9f     	ldrex	lr, [r0]
37526728: e24ee001     	sub	lr, lr, #1
3752672c: e1802f9e     	strex	r2, lr, [r0]
37526730: e3320000     	teq	r2, #0
37526734: 1afffffa     	bne	0x37526724 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x954> @ imm = #-0x18
37526738: e35e0000     	cmp	lr, #0
3752673c: 1afffde1     	bne	0x37525ec8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8> @ imm = #-0x87c
37526740: e59d0018     	ldr	r0, [sp, #0x18]
37526744: eafffddc     	b	0x37525ebc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xec> @ imm = #-0x890
37526748: e3760001     	cmn	r6, #1
3752674c: 0afffdf2     	beq	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x838
37526750: e1907f9f     	ldrex	r7, [r0]
37526754: e2477001     	sub	r7, r7, #1
37526758: e1802f97     	strex	r2, r7, [r0]
3752675c: e3320000     	teq	r2, #0
37526760: 1afffffa     	bne	0x37526750 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x980> @ imm = #-0x18
37526764: e3570000     	cmp	r7, #0
37526768: 1afffdeb     	bne	0x37525f1c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x14c> @ imm = #-0x854
3752676c: e59d0014     	ldr	r0, [sp, #0x14]
37526770: eafffe93     	b	0x375261c4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x3f4> @ imm = #-0x5b4
37526774: e3740001     	cmn	r4, #1
37526778: 0afffeda     	beq	0x375262e8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x518> @ imm = #-0x498
3752677c: e1907f9f     	ldrex	r7, [r0]
37526780: e2477001     	sub	r7, r7, #1
37526784: e1801f97     	strex	r1, r7, [r0]
37526788: e3310000     	teq	r1, #0
3752678c: 1afffffa     	bne	0x3752677c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x9ac> @ imm = #-0x18
37526790: e3570000     	cmp	r7, #0
37526794: 1afffed3     	bne	0x375262e8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x518> @ imm = #-0x4b4
37526798: e59d000c     	ldr	r0, [sp, #0xc]
3752679c: eafffece     	b	0x375262dc <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x50c> @ imm = #-0x4c8
375267a0: e3740001     	cmn	r4, #1
375267a4: 0affff01     	beq	0x375263b0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5e0> @ imm = #-0x3fc
375267a8: e190ef9f     	ldrex	lr, [r0]
375267ac: e24ee001     	sub	lr, lr, #1
375267b0: e1801f9e     	strex	r1, lr, [r0]
375267b4: e3310000     	teq	r1, #0
375267b8: 1afffffa     	bne	0x375267a8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x9d8> @ imm = #-0x18
375267bc: e35e0000     	cmp	lr, #0
375267c0: 1afffefa     	bne	0x375263b0 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5e0> @ imm = #-0x418
375267c4: e59d000c     	ldr	r0, [sp, #0xc]
375267c8: eafffef5     	b	0x375263a4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5d4> @ imm = #-0x42c
375267cc: e28d700c     	add	r7, sp, #12
375267d0: e59fe148     	ldr	lr, [pc, #0x148]        @ 0x37526920 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb50>
375267d4: e1a00007     	mov	r0, r7
375267d8: e08f100e     	add	r1, pc, lr
375267dc: ebfff4dc     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2c90
375267e0: e59f113c     	ldr	r1, [pc, #0x13c]        @ 0x37526924 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb54>
375267e4: e59f213c     	ldr	r2, [pc, #0x13c]        @ 0x37526928 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb58>
375267e8: e300c113     	movw	r12, #0x113
375267ec: e1a00007     	mov	r0, r7
375267f0: e3a03004     	mov	r3, #4
375267f4: e7941001     	ldr	r1, [r4, r1]
375267f8: e7942002     	ldr	r2, [r4, r2]
375267fc: e58d6004     	str	r6, [sp, #0x4]
37526800: e58dc000     	str	r12, [sp]
37526804: ebfff4a8     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x2d60
37526808: eafffeae     	b	0x375262c8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x4f8> @ imm = #-0x548
3752680c: e28d700c     	add	r7, sp, #12
37526810: e59fe114     	ldr	lr, [pc, #0x114]        @ 0x3752692c <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb5c>
37526814: e1a00007     	mov	r0, r7
37526818: e08f100e     	add	r1, pc, lr
3752681c: ebfff4cc     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x2cd0
37526820: e59f10cc     	ldr	r1, [pc, #0xcc]         @ 0x375268f4 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb24>
37526824: e59f20cc     	ldr	r2, [pc, #0xcc]         @ 0x375268f8 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb28>
37526828: e300c103     	movw	r12, #0x103
3752682c: e1a00007     	mov	r0, r7
37526830: e3a03008     	mov	r3, #8
37526834: e7941001     	ldr	r1, [r4, r1]
37526838: e7942002     	ldr	r2, [r4, r2]
3752683c: e58d8004     	str	r8, [sp, #0x4]
37526840: e58dc000     	str	r12, [sp]
37526844: ebfff498     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x2da0
37526848: eafffed0     	b	0x37526390 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c0> @ imm = #-0x4c0
3752684c: ebfff48d     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x2dcc
37526850: e1a00007     	mov	r0, r7
37526854: ebfff4ac     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2d50
37526858: ebfff48d     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x2dcc
3752685c: eafffffb     	b	0x37526850 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa80> @ imm = #-0x14
37526860: eafffffa     	b	0x37526850 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa80> @ imm = #-0x18
37526864: e1a00007     	mov	r0, r7
37526868: ebfff441     	bl	0x37523974 <_ZN26NApplicationControlService20SApplicationMetadataD1Ev@plt> @ imm = #-0x2efc
3752686c: ebfff488     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x2de0
37526870: e2870008     	add	r0, r7, #8
37526874: ebfff4a4     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x2d70
37526878: ebfff485     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x2dec
3752687c: eafffff3     	b	0x37526850 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa80> @ imm = #-0x34
37526880: eafffff2     	b	0x37526850 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa80> @ imm = #-0x38
37526884: eafffff1     	b	0x37526850 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa80> @ imm = #-0x3c
37526888: eafffff0     	b	0x37526850 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa80> @ imm = #-0x40
3752688c: 0000b688     	andeq	r11, r0, r8, lsl #13
37526890: 00000128     	andeq	r0, r0, r8, lsr #2
37526894: 00000150     	andeq	r0, r0, r0, asr r1
37526898: 0000012c     	andeq	r0, r0, r12, lsr #2
3752689c: 00000118     	andeq	r0, r0, r8, lsl r1
375268a0: 00000190     	muleq	r0, r0, r1
375268a4: 000001b4     	strheq	r0, [r0], -r4
375268a8: 0000010c     	andeq	r0, r0, r12, lsl #2
375268ac: 0000013c     	andeq	r0, r0, r12, lsr r1
375268b0: 00000124     	andeq	r0, r0, r4, lsr #2
375268b4: 0000018c     	andeq	r0, r0, r12, lsl #3
375268b8: 0000014c     	andeq	r0, r0, r12, asr #2
375268bc: 00000130     	andeq	r0, r0, r0, lsr r1
375268c0: 00000194     	muleq	r0, r4, r1
375268c4: 00000198     	muleq	r0, r8, r1
375268c8: 00000138     	andeq	r0, r0, r8, lsr r1
375268cc: 00000168     	andeq	r0, r0, r8, ror #2
375268d0: 00000178     	andeq	r0, r0, r8, ror r1
375268d4: 00000154     	andeq	r0, r0, r4, asr r1
375268d8: 00000110     	andeq	r0, r0, r0, lsl r1
375268dc: 000001b0     	strheq	r0, [r0], -r0
375268e0: 00002658     	andeq	r2, r0, r8, asr r6
375268e4: 00000160     	andeq	r0, r0, r0, ror #2
375268e8: 000001a8     	andeq	r0, r0, r8, lsr #3
375268ec: 00000108     	andeq	r0, r0, r8, lsl #2
375268f0: 000025c8     	andeq	r2, r0, r8, asr #11
375268f4: 00000114     	andeq	r0, r0, r4, lsl r1
375268f8: 000001a0     	andeq	r0, r0, r0, lsr #3
375268fc: 00002534     	andeq	r2, r0, r4, lsr r5
37526900: 0000019c     	muleq	r0, r12, r1
37526904: 000023f0     	strdeq	r2, r3, [r0], -r0
37526908: 00000184     	andeq	r0, r0, r4, lsl #3
3752690c: 00000140     	andeq	r0, r0, r0, asr #2
37526910: 00000188     	andeq	r0, r0, r8, lsl #3
37526914: 000023b0     	strheq	r2, [r0], -r0
37526918: 000001c4     	andeq	r0, r0, r4, asr #3
3752691c: 00000148     	andeq	r0, r0, r8, asr #2
37526920: 000020d8     	ldrdeq	r2, r3, [r0], -r8
37526924: 00000134     	andeq	r0, r0, r4, lsr r1
37526928: 0000017c     	andeq	r0, r0, r12, ror r1
3752692c: 0000210c     	andeq	r2, r0, r12, lsl #2

37526930 <_ZN11HmiAfwkBase11qt_metacastEPKc>:
37526930: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x375269c4 <_ZN11HmiAfwkBase11qt_metacastEPKc+0x94>
37526934: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x375269c8 <_ZN11HmiAfwkBase11qt_metacastEPKc+0x98>
37526938: e08f3003     	add	r3, pc, r3
3752693c: e92d4070     	push	{r4, r5, r6, lr}
37526940: e1a06000     	mov	r6, r0
37526944: e7934002     	ldr	r4, [r3, r2]
37526948: e24dd008     	sub	sp, sp, #8
3752694c: e2515000     	subs	r5, r1, #0
37526950: e5940000     	ldr	r0, [r4]
37526954: e58d0004     	str	r0, [sp, #0x4]
37526958: 0a000016     	beq	0x375269b8 <_ZN11HmiAfwkBase11qt_metacastEPKc+0x88> @ imm = #0x58
3752695c: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x375269cc <_ZN11HmiAfwkBase11qt_metacastEPKc+0x9c>
37526960: e1a00005     	mov	r0, r5
37526964: e08fc001     	add	r12, pc, r1
37526968: e28c1e1e     	add	r1, r12, #480
3752696c: ebfff481     	bl	0x37523b78 <strcmp@plt> @ imm = #-0x2dfc
37526970: e3500000     	cmp	r0, #0
37526974: 01a00006     	moveq	r0, r6
37526978: 1a000005     	bne	0x37526994 <_ZN11HmiAfwkBase11qt_metacastEPKc+0x64> @ imm = #0x14
3752697c: e59d5004     	ldr	r5, [sp, #0x4]
37526980: e5942000     	ldr	r2, [r4]
37526984: e1550002     	cmp	r5, r2
37526988: 1a00000c     	bne	0x375269c0 <_ZN11HmiAfwkBase11qt_metacastEPKc+0x90> @ imm = #0x30
3752698c: e28dd008     	add	sp, sp, #8
37526990: e8bd8070     	pop	{r4, r5, r6, pc}
37526994: e59de004     	ldr	lr, [sp, #0x4]
37526998: e5943000     	ldr	r3, [r4]
3752699c: e15e0003     	cmp	lr, r3
375269a0: 1a000006     	bne	0x375269c0 <_ZN11HmiAfwkBase11qt_metacastEPKc+0x90> @ imm = #0x18
375269a4: e1a00006     	mov	r0, r6
375269a8: e1a01005     	mov	r1, r5
375269ac: e28dd008     	add	sp, sp, #8
375269b0: e8bd4070     	pop	{r4, r5, r6, lr}
375269b4: eafff45d     	b	0x37523b30 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x2e8c
375269b8: e1a00005     	mov	r0, r5
375269bc: eaffffee     	b	0x3752697c <_ZN11HmiAfwkBase11qt_metacastEPKc+0x4c> @ imm = #-0x48
375269c0: ebfff430     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x2f40
375269c4: 0000ab38     	andeq	r10, r0, r8, lsr r11
375269c8: 00000128     	andeq	r0, r0, r8, lsr #2
375269cc: 0000184c     	andeq	r1, r0, r12, asr #16

375269d0 <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv>:
375269d0: e59fc08c     	ldr	r12, [pc, #0x8c]        @ 0x37526a64 <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv+0x94>
375269d4: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
375269d8: e08fc00c     	add	r12, pc, r12
375269dc: e59fe084     	ldr	lr, [pc, #0x84]         @ 0x37526a68 <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv+0x98>
375269e0: e24dd008     	sub	sp, sp, #8
375269e4: e1a08000     	mov	r8, r0
375269e8: e1a06001     	mov	r6, r1
375269ec: e1a07003     	mov	r7, r3
375269f0: e79c500e     	ldr	r5, [r12, lr]
375269f4: e5954000     	ldr	r4, [r5]
375269f8: e58d4004     	str	r4, [sp, #0x4]
375269fc: ebfff3d3     	bl	0x37523950 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x30b4
37526a00: e2504000     	subs	r4, r0, #0
37526a04: ba000004     	blt	0x37526a1c <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #0x10
37526a08: e3560000     	cmp	r6, #0
37526a0c: 1a000009     	bne	0x37526a38 <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv+0x68> @ imm = #0x24
37526a10: e354000f     	cmp	r4, #15
37526a14: da00000b     	ble	0x37526a48 <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv+0x78> @ imm = #0x2c
37526a18: e2444010     	sub	r4, r4, #16
37526a1c: e59d2004     	ldr	r2, [sp, #0x4]
37526a20: e1a00004     	mov	r0, r4
37526a24: e5953000     	ldr	r3, [r5]
37526a28: e1520003     	cmp	r2, r3
37526a2c: 1a00000b     	bne	0x37526a60 <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv+0x90> @ imm = #0x2c
37526a30: e28dd008     	add	sp, sp, #8
37526a34: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
37526a38: e356000c     	cmp	r6, #12
37526a3c: 1afffff6     	bne	0x37526a1c <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #-0x28
37526a40: e354000f     	cmp	r4, #15
37526a44: cafffff3     	bgt	0x37526a18 <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x34
37526a48: e1a00008     	mov	r0, r8
37526a4c: e1a01006     	mov	r1, r6
37526a50: e1a03007     	mov	r3, r7
37526a54: e1a02004     	mov	r2, r4
37526a58: ebfff3ec     	bl	0x37523a10 <_ZN11HmiAfwkBase18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv@plt> @ imm = #-0x3050
37526a5c: eaffffed     	b	0x37526a18 <_ZN11HmiAfwkBase11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x4c
37526a60: ebfff408     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x2fe0
37526a64: 0000aa98     	muleq	r0, r8, r10
37526a68: 00000128     	andeq	r0, r0, r8, lsr #2

37526a6c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv>:
37526a6c: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x37526aa8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv+0x3c>
37526a70: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x37526aac <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv+0x40>
37526a74: e08f3003     	add	r3, pc, r3
37526a78: e52de004     	str	lr, [sp, #-0x4]!
37526a7c: e24dd00c     	sub	sp, sp, #12
37526a80: e7930002     	ldr	r0, [r3, r2]
37526a84: e5901000     	ldr	r1, [r0]
37526a88: e58d1004     	str	r1, [sp, #0x4]
37526a8c: e59dc004     	ldr	r12, [sp, #0x4]
37526a90: e5903000     	ldr	r3, [r0]
37526a94: e15c0003     	cmp	r12, r3
37526a98: 1a000001     	bne	0x37526aa4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv+0x38> @ imm = #0x4
37526a9c: e28dd00c     	add	sp, sp, #12
37526aa0: e49df004     	ldr	pc, [sp], #4
37526aa4: ebfff3f7     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3024
37526aa8: 0000a9fc     	strdeq	r10, r11, [r0], -r12
37526aac: 00000128     	andeq	r0, r0, r8, lsr #2

37526ab0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv>:
37526ab0: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x37526b00 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x50>
37526ab4: e3510000     	cmp	r1, #0
37526ab8: e59f2044     	ldr	r2, [pc, #0x44]         @ 0x37526b04 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x54>
37526abc: e08f3003     	add	r3, pc, r3
37526ac0: e52de004     	str	lr, [sp, #-0x4]!
37526ac4: e24dd00c     	sub	sp, sp, #12
37526ac8: e793c002     	ldr	r12, [r3, r2]
37526acc: e59c3000     	ldr	r3, [r12]
37526ad0: e58d3004     	str	r3, [sp, #0x4]
37526ad4: 0a000002     	beq	0x37526ae4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x34> @ imm = #0x8
37526ad8: e3500000     	cmp	r0, #0
37526adc: 15913000     	ldrne	r3, [r1]
37526ae0: 15803000     	strne	r3, [r0]
37526ae4: e59d1004     	ldr	r1, [sp, #0x4]
37526ae8: e59c2000     	ldr	r2, [r12]
37526aec: e1510002     	cmp	r1, r2
37526af0: 1a000001     	bne	0x37526afc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x4c> @ imm = #0x4
37526af4: e28dd00c     	add	sp, sp, #12
37526af8: e49df004     	ldr	pc, [sp], #4
37526afc: ebfff3e1     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x307c
37526b00: 0000a9b4     	strheq	r10, [r0], -r4
37526b04: 00000128     	andeq	r0, r0, r8, lsr #2

37526b08 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE8DestructEPv>:
37526b08: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x37526b44 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE8DestructEPv+0x3c>
37526b0c: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x37526b48 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE8DestructEPv+0x40>
37526b10: e08f3003     	add	r3, pc, r3
37526b14: e52de004     	str	lr, [sp, #-0x4]!
37526b18: e24dd00c     	sub	sp, sp, #12
37526b1c: e7930002     	ldr	r0, [r3, r2]
37526b20: e5901000     	ldr	r1, [r0]
37526b24: e58d1004     	str	r1, [sp, #0x4]
37526b28: e59dc004     	ldr	r12, [sp, #0x4]
37526b2c: e5903000     	ldr	r3, [r0]
37526b30: e15c0003     	cmp	r12, r3
37526b34: 1a000001     	bne	0x37526b40 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE8DestructEPv+0x38> @ imm = #0x4
37526b38: e28dd00c     	add	sp, sp, #12
37526b3c: e49df004     	ldr	pc, [sp], #4
37526b40: ebfff3d0     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x30c0
37526b44: 0000a960     	andeq	r10, r0, r0, ror #18
37526b48: 00000128     	andeq	r0, r0, r8, lsr #2

37526b4c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv>:
37526b4c: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x37526b9c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv+0x50>
37526b50: e3510000     	cmp	r1, #0
37526b54: e59f2044     	ldr	r2, [pc, #0x44]         @ 0x37526ba0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv+0x54>
37526b58: e08f3003     	add	r3, pc, r3
37526b5c: e52de004     	str	lr, [sp, #-0x4]!
37526b60: e24dd00c     	sub	sp, sp, #12
37526b64: e793c002     	ldr	r12, [r3, r2]
37526b68: e59c3000     	ldr	r3, [r12]
37526b6c: e58d3004     	str	r3, [sp, #0x4]
37526b70: 0a000002     	beq	0x37526b80 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv+0x34> @ imm = #0x8
37526b74: e3500000     	cmp	r0, #0
37526b78: 15913000     	ldrne	r3, [r1]
37526b7c: 15803000     	strne	r3, [r0]
37526b80: e59d1004     	ldr	r1, [sp, #0x4]
37526b84: e59c2000     	ldr	r2, [r12]
37526b88: e1510002     	cmp	r1, r2
37526b8c: 1a000001     	bne	0x37526b98 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv+0x4c> @ imm = #0x4
37526b90: e28dd00c     	add	sp, sp, #12
37526b94: e49df004     	ldr	pc, [sp], #4
37526b98: ebfff3ba     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3118
37526b9c: 0000a918     	andeq	r10, r0, r8, lsl r9
37526ba0: 00000128     	andeq	r0, r0, r8, lsr #2

37526ba4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE8DestructEPv>:
37526ba4: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x37526be0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE8DestructEPv+0x3c>
37526ba8: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x37526be4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE8DestructEPv+0x40>
37526bac: e08f3003     	add	r3, pc, r3
37526bb0: e52de004     	str	lr, [sp, #-0x4]!
37526bb4: e24dd00c     	sub	sp, sp, #12
37526bb8: e7930002     	ldr	r0, [r3, r2]
37526bbc: e5901000     	ldr	r1, [r0]
37526bc0: e58d1004     	str	r1, [sp, #0x4]
37526bc4: e59dc004     	ldr	r12, [sp, #0x4]
37526bc8: e5903000     	ldr	r3, [r0]
37526bcc: e15c0003     	cmp	r12, r3
37526bd0: 1a000001     	bne	0x37526bdc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE8DestructEPv+0x38> @ imm = #0x4
37526bd4: e28dd00c     	add	sp, sp, #12
37526bd8: e49df004     	ldr	pc, [sp], #4
37526bdc: ebfff3a9     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x315c
37526be0: 0000a8c4     	andeq	r10, r0, r4, asr #17
37526be4: 00000128     	andeq	r0, r0, r8, lsr #2

37526be8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv>:
37526be8: e59f3064     	ldr	r3, [pc, #0x64]         @ 0x37526c54 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x6c>
37526bec: e3510000     	cmp	r1, #0
37526bf0: e59f2060     	ldr	r2, [pc, #0x60]         @ 0x37526c58 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x70>
37526bf4: e08f3003     	add	r3, pc, r3
37526bf8: e52de004     	str	lr, [sp, #-0x4]!
37526bfc: e24dd00c     	sub	sp, sp, #12
37526c00: e7933002     	ldr	r3, [r3, r2]
37526c04: e593c000     	ldr	r12, [r3]
37526c08: e58dc004     	str	r12, [sp, #0x4]
37526c0c: 0a00000a     	beq	0x37526c3c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x54> @ imm = #0x28
37526c10: e3500000     	cmp	r0, #0
37526c14: 1591c000     	ldrne	r12, [r1]
37526c18: 15911004     	ldrne	r1, [r1, #0x4]
37526c1c: 1580c000     	strne	r12, [r0]
37526c20: 15801004     	strne	r1, [r0, #0x4]
37526c24: e59d2004     	ldr	r2, [sp, #0x4]
37526c28: e5933000     	ldr	r3, [r3]
37526c2c: e1520003     	cmp	r2, r3
37526c30: 1a000006     	bne	0x37526c50 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x68> @ imm = #0x18
37526c34: e28dd00c     	add	sp, sp, #12
37526c38: e49df004     	ldr	pc, [sp], #4
37526c3c: e3500000     	cmp	r0, #0
37526c40: 15801004     	strne	r1, [r0, #0x4]
37526c44: 13e0c000     	mvnne	r12, #0
37526c48: 1580c000     	strne	r12, [r0]
37526c4c: eafffff4     	b	0x37526c24 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x3c> @ imm = #-0x30
37526c50: ebfff38c     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x31d0
37526c54: 0000a87c     	andeq	r10, r0, r12, ror r8
37526c58: 00000128     	andeq	r0, r0, r8, lsr #2

37526c5c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv>:
37526c5c: e59f30a8     	ldr	r3, [pc, #0xa8]         @ 0x37526d0c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xb0>
37526c60: e2512000     	subs	r2, r1, #0
37526c64: e59f10a4     	ldr	r1, [pc, #0xa4]         @ 0x37526d10 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xb4>
37526c68: e08f3003     	add	r3, pc, r3
37526c6c: e92d4030     	push	{r4, r5, lr}
37526c70: e1a04000     	mov	r4, r0
37526c74: e7935001     	ldr	r5, [r3, r1]
37526c78: e24dd00c     	sub	sp, sp, #12
37526c7c: e5950000     	ldr	r0, [r5]
37526c80: e58d0004     	str	r0, [sp, #0x4]
37526c84: 0a000017     	beq	0x37526ce8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x8c> @ imm = #0x5c
37526c88: e3540000     	cmp	r4, #0
37526c8c: 0a00000e     	beq	0x37526ccc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #0x38
37526c90: e59f007c     	ldr	r0, [pc, #0x7c]         @ 0x37526d14 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xb8>
37526c94: e3a01000     	mov	r1, #0
37526c98: e5841000     	str	r1, [r4]
37526c9c: e1520004     	cmp	r2, r4
37526ca0: e5841004     	str	r1, [r4, #0x4]
37526ca4: e7933000     	ldr	r3, [r3, r0]
37526ca8: e5843008     	str	r3, [r4, #0x8]
37526cac: 0a000006     	beq	0x37526ccc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #0x18
37526cb0: e592e000     	ldr	lr, [r2]
37526cb4: e2821008     	add	r1, r2, #8
37526cb8: e5922004     	ldr	r2, [r2, #0x4]
37526cbc: e2840008     	add	r0, r4, #8
37526cc0: e584e000     	str	lr, [r4]
37526cc4: e5842004     	str	r2, [r4, #0x4]
37526cc8: ebfff39b     	bl	0x37523b3c <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0x3194
37526ccc: e59d1004     	ldr	r1, [sp, #0x4]
37526cd0: e1a00004     	mov	r0, r4
37526cd4: e5954000     	ldr	r4, [r5]
37526cd8: e1510004     	cmp	r1, r4
37526cdc: 1a000009     	bne	0x37526d08 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xac> @ imm = #0x24
37526ce0: e28dd00c     	add	sp, sp, #12
37526ce4: e8bd8030     	pop	{r4, r5, pc}
37526ce8: e3540000     	cmp	r4, #0
37526cec: 0afffff6     	beq	0x37526ccc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #-0x28
37526cf0: e59fc01c     	ldr	r12, [pc, #0x1c]        @ 0x37526d14 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xb8>
37526cf4: e5842000     	str	r2, [r4]
37526cf8: e5842004     	str	r2, [r4, #0x4]
37526cfc: e793300c     	ldr	r3, [r3, r12]
37526d00: e5843008     	str	r3, [r4, #0x8]
37526d04: eafffff0     	b	0x37526ccc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #-0x40
37526d08: ebfff35e     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3288
37526d0c: 0000a808     	andeq	r10, r0, r8, lsl #16
37526d10: 00000128     	andeq	r0, r0, r8, lsr #2
37526d14: 00000150     	andeq	r0, r0, r0, asr r1

37526d18 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv>:
37526d18: e59f30b8     	ldr	r3, [pc, #0xb8]         @ 0x37526dd8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0xc0>
37526d1c: e59f20b8     	ldr	r2, [pc, #0xb8]         @ 0x37526ddc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0xc4>
37526d20: e08f3003     	add	r3, pc, r3
37526d24: e92d4070     	push	{r4, r5, r6, lr}
37526d28: e2516000     	subs	r6, r1, #0
37526d2c: e7935002     	ldr	r5, [r3, r2]
37526d30: e24dd008     	sub	sp, sp, #8
37526d34: e1a04000     	mov	r4, r0
37526d38: e595c000     	ldr	r12, [r5]
37526d3c: e58dc004     	str	r12, [sp, #0x4]
37526d40: 0a00001a     	beq	0x37526db0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0x98> @ imm = #0x68
37526d44: e3500000     	cmp	r0, #0
37526d48: 0a000011     	beq	0x37526d94 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0x7c> @ imm = #0x44
37526d4c: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x37526de0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0xc8>
37526d50: e1560000     	cmp	r6, r0
37526d54: e7933002     	ldr	r3, [r3, r2]
37526d58: e5803000     	str	r3, [r0]
37526d5c: e5803004     	str	r3, [r0, #0x4]
37526d60: e5803008     	str	r3, [r0, #0x8]
37526d64: e580300c     	str	r3, [r0, #0xc]
37526d68: 0a000009     	beq	0x37526d94 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0x7c> @ imm = #0x24
37526d6c: ebfff357     	bl	0x37523ad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x32a4
37526d70: e2861004     	add	r1, r6, #4
37526d74: e2840004     	add	r0, r4, #4
37526d78: ebfff354     	bl	0x37523ad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x32b0
37526d7c: e2861008     	add	r1, r6, #8
37526d80: e2840008     	add	r0, r4, #8
37526d84: ebfff351     	bl	0x37523ad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x32bc
37526d88: e286100c     	add	r1, r6, #12
37526d8c: e284000c     	add	r0, r4, #12
37526d90: ebfff34e     	bl	0x37523ad0 <_ZN7QStringaSERKS_@plt> @ imm = #-0x32c8
37526d94: e59d6004     	ldr	r6, [sp, #0x4]
37526d98: e1a00004     	mov	r0, r4
37526d9c: e5954000     	ldr	r4, [r5]
37526da0: e1560004     	cmp	r6, r4
37526da4: 1a00000a     	bne	0x37526dd4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0xbc> @ imm = #0x28
37526da8: e28dd008     	add	sp, sp, #8
37526dac: e8bd8070     	pop	{r4, r5, r6, pc}
37526db0: e3500000     	cmp	r0, #0
37526db4: 0afffff6     	beq	0x37526d94 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0x7c> @ imm = #-0x28
37526db8: e59f0020     	ldr	r0, [pc, #0x20]         @ 0x37526de0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0xc8>
37526dbc: e7931000     	ldr	r1, [r3, r0]
37526dc0: e5841000     	str	r1, [r4]
37526dc4: e5841004     	str	r1, [r4, #0x4]
37526dc8: e5841008     	str	r1, [r4, #0x8]
37526dcc: e584100c     	str	r1, [r4, #0xc]
37526dd0: eaffffef     	b	0x37526d94 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE9ConstructEPvPKv+0x7c> @ imm = #-0x44
37526dd4: ebfff32b     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3354
37526dd8: 0000a750     	andeq	r10, r0, r0, asr r7
37526ddc: 00000128     	andeq	r0, r0, r8, lsr #2
37526de0: 00000150     	andeq	r0, r0, r0, asr r1

37526de4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv>:
37526de4: e59f3170     	ldr	r3, [pc, #0x170]        @ 0x37526f5c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x178>
37526de8: e59f2170     	ldr	r2, [pc, #0x170]        @ 0x37526f60 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x17c>
37526dec: e08f3003     	add	r3, pc, r3
37526df0: e92d4030     	push	{r4, r5, lr}
37526df4: e1a04000     	mov	r4, r0
37526df8: e590000c     	ldr	r0, [r0, #0xc]
37526dfc: e24dd00c     	sub	sp, sp, #12
37526e00: e7935002     	ldr	r5, [r3, r2]
37526e04: e5901000     	ldr	r1, [r0]
37526e08: e595c000     	ldr	r12, [r5]
37526e0c: e3510000     	cmp	r1, #0
37526e10: e58dc004     	str	r12, [sp, #0x4]
37526e14: 1a00001d     	bne	0x37526e90 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0xac> @ imm = #0x74
37526e18: e3a01002     	mov	r1, #2
37526e1c: e3a02004     	mov	r2, #4
37526e20: ebfff2f7     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3424
37526e24: e5940008     	ldr	r0, [r4, #0x8]
37526e28: e5902000     	ldr	r2, [r0]
37526e2c: e3520000     	cmp	r2, #0
37526e30: 1a00003b     	bne	0x37526f24 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x140> @ imm = #0xec
37526e34: e3a01002     	mov	r1, #2
37526e38: e3a02004     	mov	r2, #4
37526e3c: ebfff2f0     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3440
37526e40: e5940004     	ldr	r0, [r4, #0x4]
37526e44: e590c000     	ldr	r12, [r0]
37526e48: e35c0000     	cmp	r12, #0
37526e4c: 1a000029     	bne	0x37526ef8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x114> @ imm = #0xa4
37526e50: e3a01002     	mov	r1, #2
37526e54: e3a02004     	mov	r2, #4
37526e58: ebfff2e9     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x345c
37526e5c: e5940000     	ldr	r0, [r4]
37526e60: e5902000     	ldr	r2, [r0]
37526e64: e3520000     	cmp	r2, #0
37526e68: 1a000013     	bne	0x37526ebc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0xd8> @ imm = #0x4c
37526e6c: e59de004     	ldr	lr, [sp, #0x4]
37526e70: e5955000     	ldr	r5, [r5]
37526e74: e15e0005     	cmp	lr, r5
37526e78: 1a000034     	bne	0x37526f50 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x16c> @ imm = #0xd0
37526e7c: e3a01002     	mov	r1, #2
37526e80: e3a02004     	mov	r2, #4
37526e84: e28dd00c     	add	sp, sp, #12
37526e88: e8bd4030     	pop	{r4, r5, lr}
37526e8c: eafff2dc     	b	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3490
37526e90: e3710001     	cmn	r1, #1
37526e94: 0affffe2     	beq	0x37526e24 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x40> @ imm = #-0x78
37526e98: e1903f9f     	ldrex	r3, [r0]
37526e9c: e2433001     	sub	r3, r3, #1
37526ea0: e1802f93     	strex	r2, r3, [r0]
37526ea4: e3320000     	teq	r2, #0
37526ea8: 1afffffa     	bne	0x37526e98 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0xb4> @ imm = #-0x18
37526eac: e3530000     	cmp	r3, #0
37526eb0: 1affffdb     	bne	0x37526e24 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x40> @ imm = #-0x94
37526eb4: e594000c     	ldr	r0, [r4, #0xc]
37526eb8: eaffffd6     	b	0x37526e18 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x34> @ imm = #-0xa8
37526ebc: e3720001     	cmn	r2, #1
37526ec0: 0a000006     	beq	0x37526ee0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0xfc> @ imm = #0x18
37526ec4: e1901f9f     	ldrex	r1, [r0]
37526ec8: e2411001     	sub	r1, r1, #1
37526ecc: e1802f91     	strex	r2, r1, [r0]
37526ed0: e3320000     	teq	r2, #0
37526ed4: 1afffffa     	bne	0x37526ec4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0xe0> @ imm = #-0x18
37526ed8: e3510000     	cmp	r1, #0
37526edc: 0a00001c     	beq	0x37526f54 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x170> @ imm = #0x70
37526ee0: e59d0004     	ldr	r0, [sp, #0x4]
37526ee4: e5954000     	ldr	r4, [r5]
37526ee8: e1500004     	cmp	r0, r4
37526eec: 1a000017     	bne	0x37526f50 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x16c> @ imm = #0x5c
37526ef0: e28dd00c     	add	sp, sp, #12
37526ef4: e8bd8030     	pop	{r4, r5, pc}
37526ef8: e37c0001     	cmn	r12, #1
37526efc: 0affffd6     	beq	0x37526e5c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x78> @ imm = #-0xa8
37526f00: e1903f9f     	ldrex	r3, [r0]
37526f04: e2433001     	sub	r3, r3, #1
37526f08: e1802f93     	strex	r2, r3, [r0]
37526f0c: e3320000     	teq	r2, #0
37526f10: 1afffffa     	bne	0x37526f00 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x11c> @ imm = #-0x18
37526f14: e3530000     	cmp	r3, #0
37526f18: 1affffcf     	bne	0x37526e5c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x78> @ imm = #-0xc4
37526f1c: e5940004     	ldr	r0, [r4, #0x4]
37526f20: eaffffca     	b	0x37526e50 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x6c> @ imm = #-0xd8
37526f24: e3720001     	cmn	r2, #1
37526f28: 0affffc4     	beq	0x37526e40 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x5c> @ imm = #-0xf0
37526f2c: e1901f9f     	ldrex	r1, [r0]
37526f30: e2411001     	sub	r1, r1, #1
37526f34: e1802f91     	strex	r2, r1, [r0]
37526f38: e3320000     	teq	r2, #0
37526f3c: 1afffffa     	bne	0x37526f2c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x148> @ imm = #-0x18
37526f40: e3510000     	cmp	r1, #0
37526f44: 1affffbd     	bne	0x37526e40 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x5c> @ imm = #-0x10c
37526f48: e5940008     	ldr	r0, [r4, #0x8]
37526f4c: eaffffb8     	b	0x37526e34 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x50> @ imm = #-0x120
37526f50: ebfff2cc     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x34d0
37526f54: e5940000     	ldr	r0, [r4]
37526f58: eaffffc3     	b	0x37526e6c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService20SApplicationMetadataELb1EE8DestructEPv+0x88> @ imm = #-0xf4
37526f5c: 0000a684     	andeq	r10, r0, r4, lsl #13
37526f60: 00000128     	andeq	r0, r0, r8, lsr #2

37526f64 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv>:
37526f64: e59f2098     	ldr	r2, [pc, #0x98]         @ 0x37527004 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0xa0>
37526f68: e59f1098     	ldr	r1, [pc, #0x98]         @ 0x37527008 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0xa4>
37526f6c: e08f2002     	add	r2, pc, r2
37526f70: e5903008     	ldr	r3, [r0, #0x8]
37526f74: e52de004     	str	lr, [sp, #-0x4]!
37526f78: e24dd00c     	sub	sp, sp, #12
37526f7c: e7922001     	ldr	r2, [r2, r1]
37526f80: e5931000     	ldr	r1, [r3]
37526f84: e592c000     	ldr	r12, [r2]
37526f88: e3510000     	cmp	r1, #0
37526f8c: e58dc004     	str	r12, [sp, #0x4]
37526f90: 1a000009     	bne	0x37526fbc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x58> @ imm = #0x24
37526f94: e59de004     	ldr	lr, [sp, #0x4]
37526f98: e592c000     	ldr	r12, [r2]
37526f9c: e15e000c     	cmp	lr, r12
37526fa0: 1a000014     	bne	0x37526ff8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x94> @ imm = #0x50
37526fa4: e1a00003     	mov	r0, r3
37526fa8: e3a01001     	mov	r1, #1
37526fac: e3a02004     	mov	r2, #4
37526fb0: e28dd00c     	add	sp, sp, #12
37526fb4: e49de004     	ldr	lr, [sp], #4
37526fb8: eafff291     	b	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x35bc
37526fbc: e3710001     	cmn	r1, #1
37526fc0: 0a000006     	beq	0x37526fe0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x7c> @ imm = #0x18
37526fc4: e1931f9f     	ldrex	r1, [r3]
37526fc8: e2411001     	sub	r1, r1, #1
37526fcc: e183cf91     	strex	r12, r1, [r3]
37526fd0: e33c0000     	teq	r12, #0
37526fd4: 1afffffa     	bne	0x37526fc4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x60> @ imm = #-0x18
37526fd8: e3510000     	cmp	r1, #0
37526fdc: 0a000006     	beq	0x37526ffc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x98> @ imm = #0x18
37526fe0: e59d0004     	ldr	r0, [sp, #0x4]
37526fe4: e5922000     	ldr	r2, [r2]
37526fe8: e1500002     	cmp	r0, r2
37526fec: 1a000001     	bne	0x37526ff8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x94> @ imm = #0x4
37526ff0: e28dd00c     	add	sp, sp, #12
37526ff4: e49df004     	ldr	pc, [sp], #4
37526ff8: ebfff2a2     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3578
37526ffc: e5903008     	ldr	r3, [r0, #0x8]
37527000: eaffffe3     	b	0x37526f94 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x30> @ imm = #-0x74
37527004: 0000a504     	andeq	r10, r0, r4, lsl #10
37527008: 00000128     	andeq	r0, r0, r8, lsr #2

3752700c <_ZN26NApplicationControlService20SApplicationMetadataD2Ev>:
3752700c: e59f315c     	ldr	r3, [pc, #0x15c]        @ 0x37527170 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x164>
37527010: e59f215c     	ldr	r2, [pc, #0x15c]        @ 0x37527174 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x168>
37527014: e08f3003     	add	r3, pc, r3
37527018: e92d4030     	push	{r4, r5, lr}
3752701c: e1a04000     	mov	r4, r0
37527020: e590000c     	ldr	r0, [r0, #0xc]
37527024: e24dd00c     	sub	sp, sp, #12
37527028: e7935002     	ldr	r5, [r3, r2]
3752702c: e5901000     	ldr	r1, [r0]
37527030: e595c000     	ldr	r12, [r5]
37527034: e3510000     	cmp	r1, #0
37527038: e58dc004     	str	r12, [sp, #0x4]
3752703c: 1a00001e     	bne	0x375270bc <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0xb0> @ imm = #0x78
37527040: e3a01002     	mov	r1, #2
37527044: e3a02004     	mov	r2, #4
37527048: ebfff26d     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x364c
3752704c: e5940008     	ldr	r0, [r4, #0x8]
37527050: e5902000     	ldr	r2, [r0]
37527054: e3520000     	cmp	r2, #0
37527058: 1a000038     	bne	0x37527140 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x134> @ imm = #0xe0
3752705c: e3a01002     	mov	r1, #2
37527060: e3a02004     	mov	r2, #4
37527064: ebfff266     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3668
37527068: e5940004     	ldr	r0, [r4, #0x4]
3752706c: e590c000     	ldr	r12, [r0]
37527070: e35c0000     	cmp	r12, #0
37527074: 1a000026     	bne	0x37527114 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x108> @ imm = #0x98
37527078: e3a01002     	mov	r1, #2
3752707c: e3a02004     	mov	r2, #4
37527080: ebfff25f     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3684
37527084: e5940000     	ldr	r0, [r4]
37527088: e5902000     	ldr	r2, [r0]
3752708c: e3520000     	cmp	r2, #0
37527090: 1a000014     	bne	0x375270e8 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0xdc> @ imm = #0x50
37527094: e3a01002     	mov	r1, #2
37527098: e3a02004     	mov	r2, #4
3752709c: ebfff258     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x36a0
375270a0: e59dc004     	ldr	r12, [sp, #0x4]
375270a4: e1a00004     	mov	r0, r4
375270a8: e5954000     	ldr	r4, [r5]
375270ac: e15c0004     	cmp	r12, r4
375270b0: 1a00002d     	bne	0x3752716c <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x160> @ imm = #0xb4
375270b4: e28dd00c     	add	sp, sp, #12
375270b8: e8bd8030     	pop	{r4, r5, pc}
375270bc: e3710001     	cmn	r1, #1
375270c0: 0affffe1     	beq	0x3752704c <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x40> @ imm = #-0x7c
375270c4: e1903f9f     	ldrex	r3, [r0]
375270c8: e2433001     	sub	r3, r3, #1
375270cc: e1802f93     	strex	r2, r3, [r0]
375270d0: e3320000     	teq	r2, #0
375270d4: 1afffffa     	bne	0x375270c4 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0xb8> @ imm = #-0x18
375270d8: e3530000     	cmp	r3, #0
375270dc: 1affffda     	bne	0x3752704c <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x40> @ imm = #-0x98
375270e0: e594000c     	ldr	r0, [r4, #0xc]
375270e4: eaffffd5     	b	0x37527040 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x34> @ imm = #-0xac
375270e8: e3720001     	cmn	r2, #1
375270ec: 0affffeb     	beq	0x375270a0 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x94> @ imm = #-0x54
375270f0: e1901f9f     	ldrex	r1, [r0]
375270f4: e2411001     	sub	r1, r1, #1
375270f8: e1802f91     	strex	r2, r1, [r0]
375270fc: e3320000     	teq	r2, #0
37527100: 1afffffa     	bne	0x375270f0 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0xe4> @ imm = #-0x18
37527104: e3510000     	cmp	r1, #0
37527108: 1affffe4     	bne	0x375270a0 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x94> @ imm = #-0x70
3752710c: e5940000     	ldr	r0, [r4]
37527110: eaffffdf     	b	0x37527094 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x88> @ imm = #-0x84
37527114: e37c0001     	cmn	r12, #1
37527118: 0affffd9     	beq	0x37527084 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x78> @ imm = #-0x9c
3752711c: e1903f9f     	ldrex	r3, [r0]
37527120: e2433001     	sub	r3, r3, #1
37527124: e1802f93     	strex	r2, r3, [r0]
37527128: e3320000     	teq	r2, #0
3752712c: 1afffffa     	bne	0x3752711c <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x110> @ imm = #-0x18
37527130: e3530000     	cmp	r3, #0
37527134: 1affffd2     	bne	0x37527084 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x78> @ imm = #-0xb8
37527138: e5940004     	ldr	r0, [r4, #0x4]
3752713c: eaffffcd     	b	0x37527078 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x6c> @ imm = #-0xcc
37527140: e3720001     	cmn	r2, #1
37527144: 0affffc7     	beq	0x37527068 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x5c> @ imm = #-0xe4
37527148: e1901f9f     	ldrex	r1, [r0]
3752714c: e2411001     	sub	r1, r1, #1
37527150: e1802f91     	strex	r2, r1, [r0]
37527154: e3320000     	teq	r2, #0
37527158: 1afffffa     	bne	0x37527148 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x13c> @ imm = #-0x18
3752715c: e3510000     	cmp	r1, #0
37527160: 1affffc0     	bne	0x37527068 <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x5c> @ imm = #-0x100
37527164: e5940008     	ldr	r0, [r4, #0x8]
37527168: eaffffbb     	b	0x3752705c <_ZN26NApplicationControlService20SApplicationMetadataD2Ev+0x50> @ imm = #-0x114
3752716c: ebfff245     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x36ec
37527170: 0000a45c     	andeq	r10, r0, r12, asr r4
37527174: 00000128     	andeq	r0, r0, r8, lsr #2

37527178 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv>:
37527178: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
3752717c: e24dd010     	sub	sp, sp, #16
37527180: e59f40ec     	ldr	r4, [pc, #0xec]         @ 0x37527274 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xfc>
37527184: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x37527278 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x100>
37527188: e08f4004     	add	r4, pc, r4
3752718c: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x3752727c <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x104>
37527190: e7945002     	ldr	r5, [r4, r2]
37527194: e5951000     	ldr	r1, [r5]
37527198: e58d100c     	str	r1, [sp, #0xc]
3752719c: e7947003     	ldr	r7, [r4, r3]
375271a0: e5976000     	ldr	r6, [r7]
375271a4: f57ff05f     	dmb	sy
375271a8: e3560000     	cmp	r6, #0
375271ac: 11a00006     	movne	r0, r6
375271b0: 0a000005     	beq	0x375271cc <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x54> @ imm = #0x14
375271b4: e59d700c     	ldr	r7, [sp, #0xc]
375271b8: e5953000     	ldr	r3, [r5]
375271bc: e1570003     	cmp	r7, r3
375271c0: 1a000027     	bne	0x37527264 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xec> @ imm = #0x9c
375271c4: e28dd010     	add	sp, sp, #16
375271c8: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
375271cc: e28d8008     	add	r8, sp, #8
375271d0: e59f00a8     	ldr	r0, [pc, #0xa8]         @ 0x37527280 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x108>
375271d4: e08f1000     	add	r1, pc, r0
375271d8: e1a00008     	mov	r0, r8
375271dc: ebfff25c     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x3690
375271e0: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x37527284 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x10c>
375271e4: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x37527288 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x110>
375271e8: e300c103     	movw	r12, #0x103
375271ec: e1a00008     	mov	r0, r8
375271f0: e3a0300c     	mov	r3, #12
375271f4: e7941001     	ldr	r1, [r4, r1]
375271f8: e7942002     	ldr	r2, [r4, r2]
375271fc: e58d6004     	str	r6, [sp, #0x4]
37527200: e58dc000     	str	r12, [sp]
37527204: ebfff228     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x3760
37527208: e1a08000     	mov	r8, r0
3752720c: e59d0008     	ldr	r0, [sp, #0x8]
37527210: e590e000     	ldr	lr, [r0]
37527214: e35e0000     	cmp	lr, #0
37527218: 0a00000d     	beq	0x37527254 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xdc> @ imm = #0x34
3752721c: e37e0001     	cmn	lr, #1
37527220: 0a000006     	beq	0x37527240 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xc8> @ imm = #0x18
37527224: e1904f9f     	ldrex	r4, [r0]
37527228: e2444001     	sub	r4, r4, #1
3752722c: e1801f94     	strex	r1, r4, [r0]
37527230: e3310000     	teq	r1, #0
37527234: 1afffffa     	bne	0x37527224 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xac> @ imm = #-0x18
37527238: e3540000     	cmp	r4, #0
3752723c: 0a000003     	beq	0x37527250 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xd8> @ imm = #0xc
37527240: f57ff05f     	dmb	sy
37527244: e5878000     	str	r8, [r7]
37527248: e1a00008     	mov	r0, r8
3752724c: eaffffd8     	b	0x375271b4 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x3c> @ imm = #-0xa0
37527250: e59d0008     	ldr	r0, [sp, #0x8]
37527254: e3a01001     	mov	r1, #1
37527258: e3a02004     	mov	r2, #4
3752725c: ebfff1e8     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3860
37527260: eafffff6     	b	0x37527240 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xc8> @ imm = #-0x28
37527264: ebfff207     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x37e4
37527268: e1a00008     	mov	r0, r8
3752726c: ebfff226     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x3768
37527270: ebfff207     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x37e4
37527274: 0000a2e8     	andeq	r10, r0, r8, ror #5
37527278: 00000128     	andeq	r0, r0, r8, lsr #2
3752727c: 0000019c     	muleq	r0, r12, r1
37527280: 00001678     	andeq	r1, r0, r8, ror r6
37527284: 00000184     	andeq	r0, r0, r4, lsl #3
37527288: 00000140     	andeq	r0, r0, r0, asr #2

3752728c <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv>:
3752728c: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
37527290: e24dd010     	sub	sp, sp, #16
37527294: e59f40ec     	ldr	r4, [pc, #0xec]         @ 0x37527388 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0xfc>
37527298: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x3752738c <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0x100>
3752729c: e08f4004     	add	r4, pc, r4
375272a0: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x37527390 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0x104>
375272a4: e7945002     	ldr	r5, [r4, r2]
375272a8: e5951000     	ldr	r1, [r5]
375272ac: e58d100c     	str	r1, [sp, #0xc]
375272b0: e7947003     	ldr	r7, [r4, r3]
375272b4: e5976000     	ldr	r6, [r7]
375272b8: f57ff05f     	dmb	sy
375272bc: e3560000     	cmp	r6, #0
375272c0: 11a00006     	movne	r0, r6
375272c4: 0a000005     	beq	0x375272e0 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0x54> @ imm = #0x14
375272c8: e59d700c     	ldr	r7, [sp, #0xc]
375272cc: e5953000     	ldr	r3, [r5]
375272d0: e1570003     	cmp	r7, r3
375272d4: 1a000027     	bne	0x37527378 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0xec> @ imm = #0x9c
375272d8: e28dd010     	add	sp, sp, #16
375272dc: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
375272e0: e28d8008     	add	r8, sp, #8
375272e4: e59f00a8     	ldr	r0, [pc, #0xa8]         @ 0x37527394 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0x108>
375272e8: e08f1000     	add	r1, pc, r0
375272ec: e1a00008     	mov	r0, r8
375272f0: ebfff217     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x37a4
375272f4: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x37527398 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0x10c>
375272f8: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x3752739c <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0x110>
375272fc: e300c103     	movw	r12, #0x103
37527300: e1a00008     	mov	r0, r8
37527304: e3a03010     	mov	r3, #16
37527308: e7941001     	ldr	r1, [r4, r1]
3752730c: e7942002     	ldr	r2, [r4, r2]
37527310: e58d6004     	str	r6, [sp, #0x4]
37527314: e58dc000     	str	r12, [sp]
37527318: ebfff1e3     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x3874
3752731c: e1a08000     	mov	r8, r0
37527320: e59d0008     	ldr	r0, [sp, #0x8]
37527324: e590e000     	ldr	lr, [r0]
37527328: e35e0000     	cmp	lr, #0
3752732c: 0a00000d     	beq	0x37527368 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0xdc> @ imm = #0x34
37527330: e37e0001     	cmn	lr, #1
37527334: 0a000006     	beq	0x37527354 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0xc8> @ imm = #0x18
37527338: e1904f9f     	ldrex	r4, [r0]
3752733c: e2444001     	sub	r4, r4, #1
37527340: e1801f94     	strex	r1, r4, [r0]
37527344: e3310000     	teq	r1, #0
37527348: 1afffffa     	bne	0x37527338 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0xac> @ imm = #-0x18
3752734c: e3540000     	cmp	r4, #0
37527350: 0a000003     	beq	0x37527364 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0xd8> @ imm = #0xc
37527354: f57ff05f     	dmb	sy
37527358: e5878000     	str	r8, [r7]
3752735c: e1a00008     	mov	r0, r8
37527360: eaffffd8     	b	0x375272c8 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0x3c> @ imm = #-0xa0
37527364: e59d0008     	ldr	r0, [sp, #0x8]
37527368: e3a01001     	mov	r1, #1
3752736c: e3a02004     	mov	r2, #4
37527370: ebfff1a3     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3974
37527374: eafffff6     	b	0x37527354 <_ZN11QMetaTypeIdIN26NApplicationControlService20SApplicationMetadataEE14qt_metatype_idEv+0xc8> @ imm = #-0x28
37527378: ebfff1c2     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x38f8
3752737c: e1a00008     	mov	r0, r8
37527380: ebfff1e1     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x387c
37527384: ebfff1c2     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x38f8
37527388: 0000a1d4     	ldrdeq	r10, r11, [r0], -r4
3752738c: 00000128     	andeq	r0, r0, r8, lsr #2
37527390: 00000188     	andeq	r0, r0, r8, lsl #3
37527394: 00001594     	muleq	r0, r4, r5
37527398: 000001c4     	andeq	r0, r0, r4, asr #3
3752739c: 00000148     	andeq	r0, r0, r8, asr #2

375273a0 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv>:
375273a0: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
375273a4: e24dd010     	sub	sp, sp, #16
375273a8: e59f40ec     	ldr	r4, [pc, #0xec]         @ 0x3752749c <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xfc>
375273ac: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x375274a0 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x100>
375273b0: e08f4004     	add	r4, pc, r4
375273b4: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x375274a4 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x104>
375273b8: e7945002     	ldr	r5, [r4, r2]
375273bc: e5951000     	ldr	r1, [r5]
375273c0: e58d100c     	str	r1, [sp, #0xc]
375273c4: e7947003     	ldr	r7, [r4, r3]
375273c8: e5976000     	ldr	r6, [r7]
375273cc: f57ff05f     	dmb	sy
375273d0: e3560000     	cmp	r6, #0
375273d4: 11a00006     	movne	r0, r6
375273d8: 0a000005     	beq	0x375273f4 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x54> @ imm = #0x14
375273dc: e59d700c     	ldr	r7, [sp, #0xc]
375273e0: e5953000     	ldr	r3, [r5]
375273e4: e1570003     	cmp	r7, r3
375273e8: 1a000027     	bne	0x3752748c <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xec> @ imm = #0x9c
375273ec: e28dd010     	add	sp, sp, #16
375273f0: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
375273f4: e28d8008     	add	r8, sp, #8
375273f8: e59f00a8     	ldr	r0, [pc, #0xa8]         @ 0x375274a8 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x108>
375273fc: e08f1000     	add	r1, pc, r0
37527400: e1a00008     	mov	r0, r8
37527404: ebfff1d2     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x38b8
37527408: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x375274ac <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x10c>
3752740c: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x375274b0 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x110>
37527410: e300c113     	movw	r12, #0x113
37527414: e1a00008     	mov	r0, r8
37527418: e3a03004     	mov	r3, #4
3752741c: e7941001     	ldr	r1, [r4, r1]
37527420: e7942002     	ldr	r2, [r4, r2]
37527424: e58d6004     	str	r6, [sp, #0x4]
37527428: e58dc000     	str	r12, [sp]
3752742c: ebfff19e     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x3988
37527430: e1a08000     	mov	r8, r0
37527434: e59d0008     	ldr	r0, [sp, #0x8]
37527438: e590e000     	ldr	lr, [r0]
3752743c: e35e0000     	cmp	lr, #0
37527440: 0a00000d     	beq	0x3752747c <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xdc> @ imm = #0x34
37527444: e37e0001     	cmn	lr, #1
37527448: 0a000006     	beq	0x37527468 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xc8> @ imm = #0x18
3752744c: e1904f9f     	ldrex	r4, [r0]
37527450: e2444001     	sub	r4, r4, #1
37527454: e1801f94     	strex	r1, r4, [r0]
37527458: e3310000     	teq	r1, #0
3752745c: 1afffffa     	bne	0x3752744c <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xac> @ imm = #-0x18
37527460: e3540000     	cmp	r4, #0
37527464: 0a000003     	beq	0x37527478 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xd8> @ imm = #0xc
37527468: f57ff05f     	dmb	sy
3752746c: e5878000     	str	r8, [r7]
37527470: e1a00008     	mov	r0, r8
37527474: eaffffd8     	b	0x375273dc <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x3c> @ imm = #-0xa0
37527478: e59d0008     	ldr	r0, [sp, #0x8]
3752747c: e3a01001     	mov	r1, #1
37527480: e3a02004     	mov	r2, #4
37527484: ebfff15e     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3a88
37527488: eafffff6     	b	0x37527468 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xc8> @ imm = #-0x28
3752748c: ebfff17d     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3a0c
37527490: e1a00008     	mov	r0, r8
37527494: ebfff19c     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x3990
37527498: ebfff17d     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x3a0c
3752749c: 0000a0c0     	andeq	r10, r0, r0, asr #1
375274a0: 00000128     	andeq	r0, r0, r8, lsr #2
375274a4: 00000110     	andeq	r0, r0, r0, lsl r1
375274a8: 000014b4     	strheq	r1, [r0], -r4
375274ac: 00000134     	andeq	r0, r0, r4, lsr r1
375274b0: 0000017c     	andeq	r0, r0, r12, ror r1

375274b4 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv>:
375274b4: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
375274b8: e24dd010     	sub	sp, sp, #16
375274bc: e59f40ec     	ldr	r4, [pc, #0xec]         @ 0x375275b0 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xfc>
375274c0: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x375275b4 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x100>
375274c4: e08f4004     	add	r4, pc, r4
375274c8: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x375275b8 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x104>
375274cc: e7945002     	ldr	r5, [r4, r2]
375274d0: e5951000     	ldr	r1, [r5]
375274d4: e58d100c     	str	r1, [sp, #0xc]
375274d8: e7947003     	ldr	r7, [r4, r3]
375274dc: e5976000     	ldr	r6, [r7]
375274e0: f57ff05f     	dmb	sy
375274e4: e3560000     	cmp	r6, #0
375274e8: 11a00006     	movne	r0, r6
375274ec: 0a000005     	beq	0x37527508 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x54> @ imm = #0x14
375274f0: e59d700c     	ldr	r7, [sp, #0xc]
375274f4: e5953000     	ldr	r3, [r5]
375274f8: e1570003     	cmp	r7, r3
375274fc: 1a000027     	bne	0x375275a0 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xec> @ imm = #0x9c
37527500: e28dd010     	add	sp, sp, #16
37527504: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
37527508: e28d8008     	add	r8, sp, #8
3752750c: e59f00a8     	ldr	r0, [pc, #0xa8]         @ 0x375275bc <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x108>
37527510: e08f1000     	add	r1, pc, r0
37527514: e1a00008     	mov	r0, r8
37527518: ebfff18d     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x39cc
3752751c: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x375275c0 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x10c>
37527520: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x375275c4 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x110>
37527524: e300c113     	movw	r12, #0x113
37527528: e1a00008     	mov	r0, r8
3752752c: e3a03004     	mov	r3, #4
37527530: e7941001     	ldr	r1, [r4, r1]
37527534: e7942002     	ldr	r2, [r4, r2]
37527538: e58d6004     	str	r6, [sp, #0x4]
3752753c: e58dc000     	str	r12, [sp]
37527540: ebfff159     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x3a9c
37527544: e1a08000     	mov	r8, r0
37527548: e59d0008     	ldr	r0, [sp, #0x8]
3752754c: e590e000     	ldr	lr, [r0]
37527550: e35e0000     	cmp	lr, #0
37527554: 0a00000d     	beq	0x37527590 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xdc> @ imm = #0x34
37527558: e37e0001     	cmn	lr, #1
3752755c: 0a000006     	beq	0x3752757c <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xc8> @ imm = #0x18
37527560: e1904f9f     	ldrex	r4, [r0]
37527564: e2444001     	sub	r4, r4, #1
37527568: e1801f94     	strex	r1, r4, [r0]
3752756c: e3310000     	teq	r1, #0
37527570: 1afffffa     	bne	0x37527560 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xac> @ imm = #-0x18
37527574: e3540000     	cmp	r4, #0
37527578: 0a000003     	beq	0x3752758c <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xd8> @ imm = #0xc
3752757c: f57ff05f     	dmb	sy
37527580: e5878000     	str	r8, [r7]
37527584: e1a00008     	mov	r0, r8
37527588: eaffffd8     	b	0x375274f0 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x3c> @ imm = #-0xa0
3752758c: e59d0008     	ldr	r0, [sp, #0x8]
37527590: e3a01001     	mov	r1, #1
37527594: e3a02004     	mov	r2, #4
37527598: ebfff119     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3b9c
3752759c: eafffff6     	b	0x3752757c <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xc8> @ imm = #-0x28
375275a0: ebfff138     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3b20
375275a4: e1a00008     	mov	r0, r8
375275a8: ebfff157     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x3aa4
375275ac: ebfff138     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x3b20
375275b0: 00009fac     	andeq	r9, r0, r12, lsr #31
375275b4: 00000128     	andeq	r0, r0, r8, lsr #2
375275b8: 000001b0     	strheq	r0, [r0], -r0
375275bc: 000013e0     	andeq	r1, r0, r0, ror #7
375275c0: 00000160     	andeq	r0, r0, r0, ror #2
375275c4: 000001a8     	andeq	r0, r0, r8, lsr #3

375275c8 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv>:
375275c8: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
375275cc: e24dd010     	sub	sp, sp, #16
375275d0: e59f40ec     	ldr	r4, [pc, #0xec]         @ 0x375276c4 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xfc>
375275d4: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x375276c8 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x100>
375275d8: e08f4004     	add	r4, pc, r4
375275dc: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x375276cc <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x104>
375275e0: e7945002     	ldr	r5, [r4, r2]
375275e4: e5951000     	ldr	r1, [r5]
375275e8: e58d100c     	str	r1, [sp, #0xc]
375275ec: e7947003     	ldr	r7, [r4, r3]
375275f0: e5976000     	ldr	r6, [r7]
375275f4: f57ff05f     	dmb	sy
375275f8: e3560000     	cmp	r6, #0
375275fc: 11a00006     	movne	r0, r6
37527600: 0a000005     	beq	0x3752761c <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x54> @ imm = #0x14
37527604: e59d700c     	ldr	r7, [sp, #0xc]
37527608: e5953000     	ldr	r3, [r5]
3752760c: e1570003     	cmp	r7, r3
37527610: 1a000027     	bne	0x375276b4 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xec> @ imm = #0x9c
37527614: e28dd010     	add	sp, sp, #16
37527618: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
3752761c: e28d8008     	add	r8, sp, #8
37527620: e59f00a8     	ldr	r0, [pc, #0xa8]         @ 0x375276d0 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x108>
37527624: e08f1000     	add	r1, pc, r0
37527628: e1a00008     	mov	r0, r8
3752762c: ebfff148     	bl	0x37523b54 <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x3ae0
37527630: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x375276d4 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x10c>
37527634: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x375276d8 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x110>
37527638: e300c103     	movw	r12, #0x103
3752763c: e1a00008     	mov	r0, r8
37527640: e3a03008     	mov	r3, #8
37527644: e7941001     	ldr	r1, [r4, r1]
37527648: e7942002     	ldr	r2, [r4, r2]
3752764c: e58d6004     	str	r6, [sp, #0x4]
37527650: e58dc000     	str	r12, [sp]
37527654: ebfff114     	bl	0x37523aac <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x3bb0
37527658: e1a08000     	mov	r8, r0
3752765c: e59d0008     	ldr	r0, [sp, #0x8]
37527660: e590e000     	ldr	lr, [r0]
37527664: e35e0000     	cmp	lr, #0
37527668: 0a00000d     	beq	0x375276a4 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xdc> @ imm = #0x34
3752766c: e37e0001     	cmn	lr, #1
37527670: 0a000006     	beq	0x37527690 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xc8> @ imm = #0x18
37527674: e1904f9f     	ldrex	r4, [r0]
37527678: e2444001     	sub	r4, r4, #1
3752767c: e1801f94     	strex	r1, r4, [r0]
37527680: e3310000     	teq	r1, #0
37527684: 1afffffa     	bne	0x37527674 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xac> @ imm = #-0x18
37527688: e3540000     	cmp	r4, #0
3752768c: 0a000003     	beq	0x375276a0 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xd8> @ imm = #0xc
37527690: f57ff05f     	dmb	sy
37527694: e5878000     	str	r8, [r7]
37527698: e1a00008     	mov	r0, r8
3752769c: eaffffd8     	b	0x37527604 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x3c> @ imm = #-0xa0
375276a0: e59d0008     	ldr	r0, [sp, #0x8]
375276a4: e3a01001     	mov	r1, #1
375276a8: e3a02004     	mov	r2, #4
375276ac: ebfff0d4     	bl	0x37523a04 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x3cb0
375276b0: eafffff6     	b	0x37527690 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xc8> @ imm = #-0x28
375276b4: ebfff0f3     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3c34
375276b8: e1a00008     	mov	r0, r8
375276bc: ebfff112     	bl	0x37523b0c <_ZN10QByteArrayD1Ev@plt> @ imm = #-0x3bb8
375276c0: ebfff0f3     	bl	0x37523a94 <__cxa_end_cleanup@plt> @ imm = #-0x3c34
375276c4: 00009e98     	muleq	r0, r8, lr
375276c8: 00000128     	andeq	r0, r0, r8, lsr #2
375276cc: 00000108     	andeq	r0, r0, r8, lsl #2
375276d0: 00001300     	andeq	r1, r0, r0, lsl #6
375276d4: 00000114     	andeq	r0, r0, r4, lsl r1
375276d8: 000001a0     	andeq	r0, r0, r0, lsr #3

375276dc <_ZNK15IServiceManager10metaObjectEv>:
375276dc: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x3752774c <_ZNK15IServiceManager10metaObjectEv+0x70>
375276e0: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x37527750 <_ZNK15IServiceManager10metaObjectEv+0x74>
375276e4: e08f3003     	add	r3, pc, r3
375276e8: e5900004     	ldr	r0, [r0, #0x4]
375276ec: e52de004     	str	lr, [sp, #-0x4]!
375276f0: e24dd00c     	sub	sp, sp, #12
375276f4: e7932002     	ldr	r2, [r3, r2]
375276f8: e590c018     	ldr	r12, [r0, #0x18]
375276fc: e5921000     	ldr	r1, [r2]
37527700: e35c0000     	cmp	r12, #0
37527704: e58d1004     	str	r1, [sp, #0x4]
37527708: 0a000006     	beq	0x37527728 <_ZNK15IServiceManager10metaObjectEv+0x4c> @ imm = #0x18
3752770c: e59de004     	ldr	lr, [sp, #0x4]
37527710: e5923000     	ldr	r3, [r2]
37527714: e15e0003     	cmp	lr, r3
37527718: 1a00000a     	bne	0x37527748 <_ZNK15IServiceManager10metaObjectEv+0x6c> @ imm = #0x28
3752771c: e28dd00c     	add	sp, sp, #12
37527720: e49de004     	ldr	lr, [sp], #4
37527724: eafff09b     	b	0x37523998 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x3d94
37527728: e59dc004     	ldr	r12, [sp, #0x4]
3752772c: e5922000     	ldr	r2, [r2]
37527730: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x37527754 <_ZNK15IServiceManager10metaObjectEv+0x78>
37527734: e15c0002     	cmp	r12, r2
37527738: e7930000     	ldr	r0, [r3, r0]
3752773c: 1a000001     	bne	0x37527748 <_ZNK15IServiceManager10metaObjectEv+0x6c> @ imm = #0x4
37527740: e28dd00c     	add	sp, sp, #12
37527744: e49df004     	ldr	pc, [sp], #4
37527748: ebfff0ce     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3cc8
3752774c: 00009d8c     	andeq	r9, r0, r12, lsl #27
37527750: 00000128     	andeq	r0, r0, r8, lsr #2
37527754: 00000164     	andeq	r0, r0, r4, ror #2

37527758 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE>:
37527758: e59fc060     	ldr	r12, [pc, #0x60]        @ 0x375277c0 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE+0x68>
3752775c: e92d4030     	push	{r4, r5, lr}
37527760: e08fc00c     	add	r12, pc, r12
37527764: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x375277c4 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE+0x6c>
37527768: e24dd01c     	sub	sp, sp, #28
3752776c: e59f5054     	ldr	r5, [pc, #0x54]         @ 0x375277c8 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE+0x70>
37527770: e3a0e000     	mov	lr, #0
37527774: e58d2004     	str	r2, [sp, #0x4]
37527778: e28d3008     	add	r3, sp, #8
3752777c: e79c4004     	ldr	r4, [r12, r4]
37527780: e1a0200e     	mov	r2, lr
37527784: e58d100c     	str	r1, [sp, #0xc]
37527788: e58de008     	str	lr, [sp, #0x8]
3752778c: e28de004     	add	lr, sp, #4
37527790: e5941000     	ldr	r1, [r4]
37527794: e58de010     	str	lr, [sp, #0x10]
37527798: e58d1014     	str	r1, [sp, #0x14]
3752779c: e79c1005     	ldr	r1, [r12, r5]
375277a0: ebfff061     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x3e7c
375277a4: e59d2014     	ldr	r2, [sp, #0x14]
375277a8: e5943000     	ldr	r3, [r4]
375277ac: e1520003     	cmp	r2, r3
375277b0: 1a000001     	bne	0x375277bc <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE+0x64> @ imm = #0x4
375277b4: e28dd01c     	add	sp, sp, #28
375277b8: e8bd8030     	pop	{r4, r5, pc}
375277bc: ebfff0b1     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3d3c
375277c0: 00009d10     	andeq	r9, r0, r0, lsl sp
375277c4: 00000128     	andeq	r0, r0, r8, lsr #2
375277c8: 00000164     	andeq	r0, r0, r4, ror #2

375277cc <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE>:
375277cc: e59fc060     	ldr	r12, [pc, #0x60]        @ 0x37527834 <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE+0x68>
375277d0: e92d4030     	push	{r4, r5, lr}
375277d4: e08fc00c     	add	r12, pc, r12
375277d8: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x37527838 <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE+0x6c>
375277dc: e24dd01c     	sub	sp, sp, #28
375277e0: e59fe054     	ldr	lr, [pc, #0x54]         @ 0x3752783c <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE+0x70>
375277e4: e3a05000     	mov	r5, #0
375277e8: e58d2004     	str	r2, [sp, #0x4]
375277ec: e28d3008     	add	r3, sp, #8
375277f0: e79c4004     	ldr	r4, [r12, r4]
375277f4: e3a02001     	mov	r2, #1
375277f8: e58d100c     	str	r1, [sp, #0xc]
375277fc: e58d5008     	str	r5, [sp, #0x8]
37527800: e28d5004     	add	r5, sp, #4
37527804: e5941000     	ldr	r1, [r4]
37527808: e58d5010     	str	r5, [sp, #0x10]
3752780c: e58d1014     	str	r1, [sp, #0x14]
37527810: e79c100e     	ldr	r1, [r12, lr]
37527814: ebfff044     	bl	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x3ef0
37527818: e59d2014     	ldr	r2, [sp, #0x14]
3752781c: e5943000     	ldr	r3, [r4]
37527820: e1520003     	cmp	r2, r3
37527824: 1a000001     	bne	0x37527830 <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE+0x64> @ imm = #0x4
37527828: e28dd01c     	add	sp, sp, #28
3752782c: e8bd8030     	pop	{r4, r5, pc}
37527830: ebfff094     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3db0
37527834: 00009c9c     	muleq	r0, r12, r12
37527838: 00000128     	andeq	r0, r0, r8, lsr #2
3752783c: 00000164     	andeq	r0, r0, r4, ror #2

37527840 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv>:
37527840: e59fc0f4     	ldr	r12, [pc, #0xf4]        @ 0x3752793c <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xfc>
37527844: e3510000     	cmp	r1, #0
37527848: e92d4030     	push	{r4, r5, lr}
3752784c: e08fc00c     	add	r12, pc, r12
37527850: e59f40e8     	ldr	r4, [pc, #0xe8]         @ 0x37527940 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x100>
37527854: e24dd00c     	sub	sp, sp, #12
37527858: e79c4004     	ldr	r4, [r12, r4]
3752785c: e5945000     	ldr	r5, [r4]
37527860: e58d5004     	str	r5, [sp, #0x4]
37527864: 1a00000c     	bne	0x3752789c <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #0x30
37527868: e3520000     	cmp	r2, #0
3752786c: 0a000022     	beq	0x375278fc <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xbc> @ imm = #0x88
37527870: e3520001     	cmp	r2, #1
37527874: 1a00000a     	bne	0x375278a4 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x64> @ imm = #0x28
37527878: e59de004     	ldr	lr, [sp, #0x4]
3752787c: e5945000     	ldr	r5, [r4]
37527880: e15e0005     	cmp	lr, r5
37527884: 1a00002b     	bne	0x37527938 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8> @ imm = #0xac
37527888: e9930006     	ldmib	r3, {r1, r2}
3752788c: e5922000     	ldr	r2, [r2]
37527890: e28dd00c     	add	sp, sp, #12
37527894: e8bd4030     	pop	{r4, r5, lr}
37527898: eafff0d4     	b	0x37523bf0 <_ZNK14QMessageLogger8criticalEv@plt+0xc> @ imm = #-0x3cb0
3752789c: e351000a     	cmp	r1, #10
375278a0: 0a000005     	beq	0x375278bc <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x7c> @ imm = #0x14
375278a4: e59d0004     	ldr	r0, [sp, #0x4]
375278a8: e5944000     	ldr	r4, [r4]
375278ac: e1500004     	cmp	r0, r4
375278b0: 1a000020     	bne	0x37527938 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8> @ imm = #0x80
375278b4: e28dd00c     	add	sp, sp, #12
375278b8: e8bd8030     	pop	{r4, r5, pc}
375278bc: e5932004     	ldr	r2, [r3, #0x4]
375278c0: e59f107c     	ldr	r1, [pc, #0x7c]         @ 0x37527944 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x104>
375278c4: e5930000     	ldr	r0, [r3]
375278c8: e5923000     	ldr	r3, [r2]
375278cc: e79c5001     	ldr	r5, [r12, r1]
375278d0: e1530005     	cmp	r3, r5
375278d4: 0a000011     	beq	0x37527920 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xe0> @ imm = #0x44
375278d8: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x37527948 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x108>
375278dc: e79cc001     	ldr	r12, [r12, r1]
375278e0: e153000c     	cmp	r3, r12
375278e4: 1affffee     	bne	0x375278a4 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x64> @ imm = #-0x48
375278e8: e5922004     	ldr	r2, [r2, #0x4]
375278ec: e3520000     	cmp	r2, #0
375278f0: 03a02001     	moveq	r2, #1
375278f4: 05802000     	streq	r2, [r0]
375278f8: eaffffe9     	b	0x375278a4 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x64> @ imm = #-0x5c
375278fc: e59d1004     	ldr	r1, [sp, #0x4]
37527900: e594c000     	ldr	r12, [r4]
37527904: e151000c     	cmp	r1, r12
37527908: 1a00000a     	bne	0x37527938 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8> @ imm = #0x28
3752790c: e9930006     	ldmib	r3, {r1, r2}
37527910: e5922000     	ldr	r2, [r2]
37527914: e28dd00c     	add	sp, sp, #12
37527918: e8bd4030     	pop	{r4, r5, lr}
3752791c: eafff0ad     	b	0x37523bd8 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE@plt> @ imm = #-0x3d4c
37527920: e5923004     	ldr	r3, [r2, #0x4]
37527924: e3530000     	cmp	r3, #0
37527928: 1affffdd     	bne	0x375278a4 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x64> @ imm = #-0x8c
3752792c: e5803000     	str	r3, [r0]
37527930: e5923000     	ldr	r3, [r2]
37527934: eaffffe7     	b	0x375278d8 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x98> @ imm = #-0x64
37527938: ebfff052     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3eb8
3752793c: 00009c24     	andeq	r9, r0, r4, lsr #24
37527940: 00000128     	andeq	r0, r0, r8, lsr #2
37527944: 000001c8     	andeq	r0, r0, r8, asr #3
37527948: 000001cc     	andeq	r0, r0, r12, asr #3

3752794c <_ZN15IServiceManager11qt_metacastEPKc>:
3752794c: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x375279e0 <_ZN15IServiceManager11qt_metacastEPKc+0x94>
37527950: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x375279e4 <_ZN15IServiceManager11qt_metacastEPKc+0x98>
37527954: e08f3003     	add	r3, pc, r3
37527958: e92d4070     	push	{r4, r5, r6, lr}
3752795c: e1a06000     	mov	r6, r0
37527960: e7934002     	ldr	r4, [r3, r2]
37527964: e24dd008     	sub	sp, sp, #8
37527968: e2515000     	subs	r5, r1, #0
3752796c: e5940000     	ldr	r0, [r4]
37527970: e58d0004     	str	r0, [sp, #0x4]
37527974: 0a000016     	beq	0x375279d4 <_ZN15IServiceManager11qt_metacastEPKc+0x88> @ imm = #0x58
37527978: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x375279e8 <_ZN15IServiceManager11qt_metacastEPKc+0x9c>
3752797c: e1a00005     	mov	r0, r5
37527980: e08fc001     	add	r12, pc, r1
37527984: e28c1070     	add	r1, r12, #112
37527988: ebfff07a     	bl	0x37523b78 <strcmp@plt> @ imm = #-0x3e18
3752798c: e3500000     	cmp	r0, #0
37527990: 01a00006     	moveq	r0, r6
37527994: 1a000005     	bne	0x375279b0 <_ZN15IServiceManager11qt_metacastEPKc+0x64> @ imm = #0x14
37527998: e59d5004     	ldr	r5, [sp, #0x4]
3752799c: e5942000     	ldr	r2, [r4]
375279a0: e1550002     	cmp	r5, r2
375279a4: 1a00000c     	bne	0x375279dc <_ZN15IServiceManager11qt_metacastEPKc+0x90> @ imm = #0x30
375279a8: e28dd008     	add	sp, sp, #8
375279ac: e8bd8070     	pop	{r4, r5, r6, pc}
375279b0: e59de004     	ldr	lr, [sp, #0x4]
375279b4: e5943000     	ldr	r3, [r4]
375279b8: e15e0003     	cmp	lr, r3
375279bc: 1a000006     	bne	0x375279dc <_ZN15IServiceManager11qt_metacastEPKc+0x90> @ imm = #0x18
375279c0: e1a00006     	mov	r0, r6
375279c4: e1a01005     	mov	r1, r5
375279c8: e28dd008     	add	sp, sp, #8
375279cc: e8bd4070     	pop	{r4, r5, r6, lr}
375279d0: eafff056     	b	0x37523b30 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x3ea8
375279d4: e1a00005     	mov	r0, r5
375279d8: eaffffee     	b	0x37527998 <_ZN15IServiceManager11qt_metacastEPKc+0x4c> @ imm = #-0x48
375279dc: ebfff029     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x3f5c
375279e0: 00009b1c     	andeq	r9, r0, r12, lsl r11
375279e4: 00000128     	andeq	r0, r0, r8, lsr #2
375279e8: 00000fc8     	andeq	r0, r0, r8, asr #31

375279ec <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv>:
375279ec: e59fc098     	ldr	r12, [pc, #0x98]        @ 0x37527a8c <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0xa0>
375279f0: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
375279f4: e08fc00c     	add	r12, pc, r12
375279f8: e59fe090     	ldr	lr, [pc, #0x90]         @ 0x37527a90 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0xa4>
375279fc: e24dd008     	sub	sp, sp, #8
37527a00: e1a08000     	mov	r8, r0
37527a04: e1a06001     	mov	r6, r1
37527a08: e1a07003     	mov	r7, r3
37527a0c: e79c500e     	ldr	r5, [r12, lr]
37527a10: e5954000     	ldr	r4, [r5]
37527a14: e58d4004     	str	r4, [sp, #0x4]
37527a18: ebffefcc     	bl	0x37523950 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x40d0
37527a1c: e2504000     	subs	r4, r0, #0
37527a20: ba000004     	blt	0x37527a38 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #0x10
37527a24: e3560000     	cmp	r6, #0
37527a28: 1a000009     	bne	0x37527a54 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x68> @ imm = #0x24
37527a2c: e3540001     	cmp	r4, #1
37527a30: da00000e     	ble	0x37527a70 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x84> @ imm = #0x38
37527a34: e2444002     	sub	r4, r4, #2
37527a38: e59d2004     	ldr	r2, [sp, #0x4]
37527a3c: e1a00004     	mov	r0, r4
37527a40: e5953000     	ldr	r3, [r5]
37527a44: e1520003     	cmp	r2, r3
37527a48: 1a00000e     	bne	0x37527a88 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x9c> @ imm = #0x38
37527a4c: e28dd008     	add	sp, sp, #8
37527a50: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
37527a54: e356000c     	cmp	r6, #12
37527a58: 1afffff6     	bne	0x37527a38 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #-0x28
37527a5c: e3540001     	cmp	r4, #1
37527a60: d5973000     	ldrle	r3, [r7]
37527a64: d3e02000     	mvnle	r2, #0
37527a68: d5832000     	strle	r2, [r3]
37527a6c: eafffff0     	b	0x37527a34 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x40
37527a70: e1a00008     	mov	r0, r8
37527a74: e1a01006     	mov	r1, r6
37527a78: e1a03007     	mov	r3, r7
37527a7c: e1a02004     	mov	r2, r4
37527a80: ebfff015     	bl	0x37523adc <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv@plt> @ imm = #-0x3fac
37527a84: eaffffea     	b	0x37527a34 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x58
37527a88: ebffeffe     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x4008
37527a8c: 00009a7c     	andeq	r9, r0, r12, ror r10
37527a90: 00000128     	andeq	r0, r0, r8, lsr #2

37527a94 <_ZN15IServiceManagerD2Ev>:
37527a94: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x37527aec <_ZN15IServiceManagerD2Ev+0x58>
37527a98: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x37527af0 <_ZN15IServiceManagerD2Ev+0x5c>
37527a9c: e08f3003     	add	r3, pc, r3
37527aa0: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x37527af4 <_ZN15IServiceManagerD2Ev+0x60>
37527aa4: e92d4030     	push	{r4, r5, lr}
37527aa8: e24dd00c     	sub	sp, sp, #12
37527aac: e7934001     	ldr	r4, [r3, r1]
37527ab0: e1a05000     	mov	r5, r0
37527ab4: e594c000     	ldr	r12, [r4]
37527ab8: e58dc004     	str	r12, [sp, #0x4]
37527abc: e793e002     	ldr	lr, [r3, r2]
37527ac0: e28e3008     	add	r3, lr, #8
37527ac4: e5803000     	str	r3, [r0]
37527ac8: ebfff02d     	bl	0x37523b84 <_ZN7QObjectD2Ev@plt> @ imm = #-0x3f4c
37527acc: e1a00005     	mov	r0, r5
37527ad0: e59d5004     	ldr	r5, [sp, #0x4]
37527ad4: e5941000     	ldr	r1, [r4]
37527ad8: e1550001     	cmp	r5, r1
37527adc: 1a000001     	bne	0x37527ae8 <_ZN15IServiceManagerD2Ev+0x54> @ imm = #0x4
37527ae0: e28dd00c     	add	sp, sp, #12
37527ae4: e8bd8030     	pop	{r4, r5, pc}
37527ae8: ebffefe6     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x4068
37527aec: 000099d4     	ldrdeq	r9, r10, [r0], -r4
37527af0: 00000128     	andeq	r0, r0, r8, lsr #2
37527af4: 000001a4     	andeq	r0, r0, r4, lsr #3

37527af8 <_ZN15IServiceManagerD0Ev>:
37527af8: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x37527b58 <_ZN15IServiceManagerD0Ev+0x60>
37527afc: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x37527b5c <_ZN15IServiceManagerD0Ev+0x64>
37527b00: e08f3003     	add	r3, pc, r3
37527b04: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x37527b60 <_ZN15IServiceManagerD0Ev+0x68>
37527b08: e92d4030     	push	{r4, r5, lr}
37527b0c: e24dd00c     	sub	sp, sp, #12
37527b10: e7935001     	ldr	r5, [r3, r1]
37527b14: e1a04000     	mov	r4, r0
37527b18: e595c000     	ldr	r12, [r5]
37527b1c: e58dc004     	str	r12, [sp, #0x4]
37527b20: e793e002     	ldr	lr, [r3, r2]
37527b24: e28e3008     	add	r3, lr, #8
37527b28: e5803000     	str	r3, [r0]
37527b2c: ebfff014     	bl	0x37523b84 <_ZN7QObjectD2Ev@plt> @ imm = #-0x3fb0
37527b30: e1a00004     	mov	r0, r4
37527b34: ebffefc7     	bl	0x37523a58 <_ZdlPv@plt> @ imm = #-0x40e4
37527b38: e1a00004     	mov	r0, r4
37527b3c: e59d4004     	ldr	r4, [sp, #0x4]
37527b40: e5951000     	ldr	r1, [r5]
37527b44: e1540001     	cmp	r4, r1
37527b48: 1a000001     	bne	0x37527b54 <_ZN15IServiceManagerD0Ev+0x5c> @ imm = #0x4
37527b4c: e28dd00c     	add	sp, sp, #12
37527b50: e8bd8030     	pop	{r4, r5, pc}
37527b54: ebffefcb     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x40d4
37527b58: 00009970     	andeq	r9, r0, r0, ror r9
37527b5c: 00000128     	andeq	r0, r0, r8, lsr #2
37527b60: 000001a4     	andeq	r0, r0, r4, lsr #3

37527b64 <_ZNK13IServiceWatch10metaObjectEv>:
37527b64: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x37527bd4 <_ZNK13IServiceWatch10metaObjectEv+0x70>
37527b68: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x37527bd8 <_ZNK13IServiceWatch10metaObjectEv+0x74>
37527b6c: e08f3003     	add	r3, pc, r3
37527b70: e5900004     	ldr	r0, [r0, #0x4]
37527b74: e52de004     	str	lr, [sp, #-0x4]!
37527b78: e24dd00c     	sub	sp, sp, #12
37527b7c: e7932002     	ldr	r2, [r3, r2]
37527b80: e590c018     	ldr	r12, [r0, #0x18]
37527b84: e5921000     	ldr	r1, [r2]
37527b88: e35c0000     	cmp	r12, #0
37527b8c: e58d1004     	str	r1, [sp, #0x4]
37527b90: 0a000006     	beq	0x37527bb0 <_ZNK13IServiceWatch10metaObjectEv+0x4c> @ imm = #0x18
37527b94: e59de004     	ldr	lr, [sp, #0x4]
37527b98: e5923000     	ldr	r3, [r2]
37527b9c: e15e0003     	cmp	lr, r3
37527ba0: 1a00000a     	bne	0x37527bd0 <_ZNK13IServiceWatch10metaObjectEv+0x6c> @ imm = #0x28
37527ba4: e28dd00c     	add	sp, sp, #12
37527ba8: e49de004     	ldr	lr, [sp], #4
37527bac: eaffef79     	b	0x37523998 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x421c
37527bb0: e59dc004     	ldr	r12, [sp, #0x4]
37527bb4: e5922000     	ldr	r2, [r2]
37527bb8: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x37527bdc <_ZNK13IServiceWatch10metaObjectEv+0x78>
37527bbc: e15c0002     	cmp	r12, r2
37527bc0: e7930000     	ldr	r0, [r3, r0]
37527bc4: 1a000001     	bne	0x37527bd0 <_ZNK13IServiceWatch10metaObjectEv+0x6c> @ imm = #0x4
37527bc8: e28dd00c     	add	sp, sp, #12
37527bcc: e49df004     	ldr	pc, [sp], #4
37527bd0: ebffefac     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x4150
37527bd4: 00009904     	andeq	r9, r0, r4, lsl #18
37527bd8: 00000128     	andeq	r0, r0, r8, lsr #2
37527bdc: 00000180     	andeq	r0, r0, r0, lsl #3

37527be0 <_ZN13IServiceWatch14serviceStartedEv>:
37527be0: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x37527c30 <_ZN13IServiceWatch14serviceStartedEv+0x50>
37527be4: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x37527c34 <_ZN13IServiceWatch14serviceStartedEv+0x54>
37527be8: e08f1001     	add	r1, pc, r1
37527bec: e52de004     	str	lr, [sp, #-0x4]!
37527bf0: e24dd00c     	sub	sp, sp, #12
37527bf4: e791c003     	ldr	r12, [r1, r3]
37527bf8: e59c2000     	ldr	r2, [r12]
37527bfc: e58d2004     	str	r2, [sp, #0x4]
37527c00: e59de004     	ldr	lr, [sp, #0x4]
37527c04: e59c3000     	ldr	r3, [r12]
37527c08: e15e0003     	cmp	lr, r3
37527c0c: 1a000006     	bne	0x37527c2c <_ZN13IServiceWatch14serviceStartedEv+0x4c> @ imm = #0x18
37527c10: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x37527c38 <_ZN13IServiceWatch14serviceStartedEv+0x58>
37527c14: e3a02000     	mov	r2, #0
37527c18: e1a03002     	mov	r3, r2
37527c1c: e791100c     	ldr	r1, [r1, r12]
37527c20: e28dd00c     	add	sp, sp, #12
37527c24: e49de004     	ldr	lr, [sp], #4
37527c28: eaffef3f     	b	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x4304
37527c2c: ebffef95     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x41ac
37527c30: 00009888     	andeq	r9, r0, r8, lsl #17
37527c34: 00000128     	andeq	r0, r0, r8, lsr #2
37527c38: 00000180     	andeq	r0, r0, r0, lsl #3

37527c3c <_ZN13IServiceWatch14serviceStoppedEv>:
37527c3c: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x37527c8c <_ZN13IServiceWatch14serviceStoppedEv+0x50>
37527c40: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x37527c90 <_ZN13IServiceWatch14serviceStoppedEv+0x54>
37527c44: e08f1001     	add	r1, pc, r1
37527c48: e52de004     	str	lr, [sp, #-0x4]!
37527c4c: e24dd00c     	sub	sp, sp, #12
37527c50: e791c003     	ldr	r12, [r1, r3]
37527c54: e59c2000     	ldr	r2, [r12]
37527c58: e58d2004     	str	r2, [sp, #0x4]
37527c5c: e59de004     	ldr	lr, [sp, #0x4]
37527c60: e59c3000     	ldr	r3, [r12]
37527c64: e15e0003     	cmp	lr, r3
37527c68: 1a000006     	bne	0x37527c88 <_ZN13IServiceWatch14serviceStoppedEv+0x4c> @ imm = #0x18
37527c6c: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x37527c94 <_ZN13IServiceWatch14serviceStoppedEv+0x58>
37527c70: e3a02001     	mov	r2, #1
37527c74: e3a03000     	mov	r3, #0
37527c78: e791100c     	ldr	r1, [r1, r12]
37527c7c: e28dd00c     	add	sp, sp, #12
37527c80: e49de004     	ldr	lr, [sp], #4
37527c84: eaffef28     	b	0x3752392c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x4360
37527c88: ebffef7e     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x4208
37527c8c: 0000982c     	andeq	r9, r0, r12, lsr #16
37527c90: 00000128     	andeq	r0, r0, r8, lsr #2
37527c94: 00000180     	andeq	r0, r0, r0, lsl #3

37527c98 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv>:
37527c98: e59fc0e4     	ldr	r12, [pc, #0xe4]        @ 0x37527d84 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xec>
37527c9c: e3510000     	cmp	r1, #0
37527ca0: e92d4030     	push	{r4, r5, lr}
37527ca4: e08fc00c     	add	r12, pc, r12
37527ca8: e59f40d8     	ldr	r4, [pc, #0xd8]         @ 0x37527d88 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf0>
37527cac: e24dd00c     	sub	sp, sp, #12
37527cb0: e79c4004     	ldr	r4, [r12, r4]
37527cb4: e5945000     	ldr	r5, [r4]
37527cb8: e58d5004     	str	r5, [sp, #0x4]
37527cbc: 1a00000a     	bne	0x37527cec <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x54> @ imm = #0x28
37527cc0: e3520000     	cmp	r2, #0
37527cc4: 0a000020     	beq	0x37527d4c <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb4> @ imm = #0x80
37527cc8: e3520001     	cmp	r2, #1
37527ccc: 1a000008     	bne	0x37527cf4 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #0x20
37527cd0: e59de004     	ldr	lr, [sp, #0x4]
37527cd4: e5945000     	ldr	r5, [r4]
37527cd8: e15e0005     	cmp	lr, r5
37527cdc: 1a000027     	bne	0x37527d80 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xe8> @ imm = #0x9c
37527ce0: e28dd00c     	add	sp, sp, #12
37527ce4: e8bd4030     	pop	{r4, r5, lr}
37527ce8: eaffef72     	b	0x37523ab8 <_ZN13IServiceWatch14serviceStoppedEv@plt> @ imm = #-0x4238
37527cec: e351000a     	cmp	r1, #10
37527cf0: 0a000005     	beq	0x37527d0c <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x74> @ imm = #0x14
37527cf4: e59d0004     	ldr	r0, [sp, #0x4]
37527cf8: e5944000     	ldr	r4, [r4]
37527cfc: e1500004     	cmp	r0, r4
37527d00: 1a00001e     	bne	0x37527d80 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xe8> @ imm = #0x78
37527d04: e28dd00c     	add	sp, sp, #12
37527d08: e8bd8030     	pop	{r4, r5, pc}
37527d0c: e5932004     	ldr	r2, [r3, #0x4]
37527d10: e59f1074     	ldr	r1, [pc, #0x74]         @ 0x37527d8c <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf4>
37527d14: e5930000     	ldr	r0, [r3]
37527d18: e5923000     	ldr	r3, [r2]
37527d1c: e79c5001     	ldr	r5, [r12, r1]
37527d20: e1530005     	cmp	r3, r5
37527d24: 0a00000f     	beq	0x37527d68 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xd0> @ imm = #0x3c
37527d28: e59f1060     	ldr	r1, [pc, #0x60]         @ 0x37527d90 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8>
37527d2c: e79cc001     	ldr	r12, [r12, r1]
37527d30: e153000c     	cmp	r3, r12
37527d34: 1affffee     	bne	0x37527cf4 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #-0x48
37527d38: e5922004     	ldr	r2, [r2, #0x4]
37527d3c: e3520000     	cmp	r2, #0
37527d40: 03a02001     	moveq	r2, #1
37527d44: 05802000     	streq	r2, [r0]
37527d48: eaffffe9     	b	0x37527cf4 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #-0x5c
37527d4c: e59d1004     	ldr	r1, [sp, #0x4]
37527d50: e5943000     	ldr	r3, [r4]
37527d54: e1510003     	cmp	r1, r3
37527d58: 1a000008     	bne	0x37527d80 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xe8> @ imm = #0x20
37527d5c: e28dd00c     	add	sp, sp, #12
37527d60: e8bd4030     	pop	{r4, r5, lr}
37527d64: eaffef38     	b	0x37523a4c <_ZN13IServiceWatch14serviceStartedEv@plt> @ imm = #-0x4320
37527d68: e5923004     	ldr	r3, [r2, #0x4]
37527d6c: e3530000     	cmp	r3, #0
37527d70: 1affffdf     	bne	0x37527cf4 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #-0x84
37527d74: e5803000     	str	r3, [r0]
37527d78: e5923000     	ldr	r3, [r2]
37527d7c: eaffffe9     	b	0x37527d28 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x90> @ imm = #-0x5c
37527d80: ebffef40     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x4300
37527d84: 000097cc     	andeq	r9, r0, r12, asr #15
37527d88: 00000128     	andeq	r0, r0, r8, lsr #2
37527d8c: 0000015c     	andeq	r0, r0, r12, asr r1
37527d90: 00000174     	andeq	r0, r0, r4, ror r1

37527d94 <_ZN13IServiceWatch11qt_metacastEPKc>:
37527d94: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x37527e28 <_ZN13IServiceWatch11qt_metacastEPKc+0x94>
37527d98: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x37527e2c <_ZN13IServiceWatch11qt_metacastEPKc+0x98>
37527d9c: e08f3003     	add	r3, pc, r3
37527da0: e92d4070     	push	{r4, r5, r6, lr}
37527da4: e1a06000     	mov	r6, r0
37527da8: e7934002     	ldr	r4, [r3, r2]
37527dac: e24dd008     	sub	sp, sp, #8
37527db0: e2515000     	subs	r5, r1, #0
37527db4: e5940000     	ldr	r0, [r4]
37527db8: e58d0004     	str	r0, [sp, #0x4]
37527dbc: 0a000016     	beq	0x37527e1c <_ZN13IServiceWatch11qt_metacastEPKc+0x88> @ imm = #0x58
37527dc0: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x37527e30 <_ZN13IServiceWatch11qt_metacastEPKc+0x9c>
37527dc4: e1a00005     	mov	r0, r5
37527dc8: e08fc001     	add	r12, pc, r1
37527dcc: e28c1040     	add	r1, r12, #64
37527dd0: ebffef68     	bl	0x37523b78 <strcmp@plt> @ imm = #-0x4260
37527dd4: e3500000     	cmp	r0, #0
37527dd8: 01a00006     	moveq	r0, r6
37527ddc: 1a000005     	bne	0x37527df8 <_ZN13IServiceWatch11qt_metacastEPKc+0x64> @ imm = #0x14
37527de0: e59d5004     	ldr	r5, [sp, #0x4]
37527de4: e5942000     	ldr	r2, [r4]
37527de8: e1550002     	cmp	r5, r2
37527dec: 1a00000c     	bne	0x37527e24 <_ZN13IServiceWatch11qt_metacastEPKc+0x90> @ imm = #0x30
37527df0: e28dd008     	add	sp, sp, #8
37527df4: e8bd8070     	pop	{r4, r5, r6, pc}
37527df8: e59de004     	ldr	lr, [sp, #0x4]
37527dfc: e5943000     	ldr	r3, [r4]
37527e00: e15e0003     	cmp	lr, r3
37527e04: 1a000006     	bne	0x37527e24 <_ZN13IServiceWatch11qt_metacastEPKc+0x90> @ imm = #0x18
37527e08: e1a00006     	mov	r0, r6
37527e0c: e1a01005     	mov	r1, r5
37527e10: e28dd008     	add	sp, sp, #8
37527e14: e8bd4070     	pop	{r4, r5, r6, lr}
37527e18: eaffef44     	b	0x37523b30 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x42f0
37527e1c: e1a00005     	mov	r0, r5
37527e20: eaffffee     	b	0x37527de0 <_ZN13IServiceWatch11qt_metacastEPKc+0x4c> @ imm = #-0x48
37527e24: ebffef17     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x43a4
37527e28: 000096d4     	ldrdeq	r9, r10, [r0], -r4
37527e2c: 00000128     	andeq	r0, r0, r8, lsr #2
37527e30: 00000ce0     	andeq	r0, r0, r0, ror #25

37527e34 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv>:
37527e34: e59fc098     	ldr	r12, [pc, #0x98]        @ 0x37527ed4 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0xa0>
37527e38: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
37527e3c: e08fc00c     	add	r12, pc, r12
37527e40: e59fe090     	ldr	lr, [pc, #0x90]         @ 0x37527ed8 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0xa4>
37527e44: e24dd008     	sub	sp, sp, #8
37527e48: e1a08000     	mov	r8, r0
37527e4c: e1a06001     	mov	r6, r1
37527e50: e1a07003     	mov	r7, r3
37527e54: e79c500e     	ldr	r5, [r12, lr]
37527e58: e5954000     	ldr	r4, [r5]
37527e5c: e58d4004     	str	r4, [sp, #0x4]
37527e60: ebffeeba     	bl	0x37523950 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x4518
37527e64: e2504000     	subs	r4, r0, #0
37527e68: ba000004     	blt	0x37527e80 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #0x10
37527e6c: e3560000     	cmp	r6, #0
37527e70: 1a000009     	bne	0x37527e9c <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x68> @ imm = #0x24
37527e74: e3540001     	cmp	r4, #1
37527e78: da00000e     	ble	0x37527eb8 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x84> @ imm = #0x38
37527e7c: e2444002     	sub	r4, r4, #2
37527e80: e59d2004     	ldr	r2, [sp, #0x4]
37527e84: e1a00004     	mov	r0, r4
37527e88: e5953000     	ldr	r3, [r5]
37527e8c: e1520003     	cmp	r2, r3
37527e90: 1a00000e     	bne	0x37527ed0 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x9c> @ imm = #0x38
37527e94: e28dd008     	add	sp, sp, #8
37527e98: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
37527e9c: e356000c     	cmp	r6, #12
37527ea0: 1afffff6     	bne	0x37527e80 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #-0x28
37527ea4: e3540001     	cmp	r4, #1
37527ea8: d5973000     	ldrle	r3, [r7]
37527eac: d3e02000     	mvnle	r2, #0
37527eb0: d5832000     	strle	r2, [r3]
37527eb4: eafffff0     	b	0x37527e7c <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x40
37527eb8: e1a00008     	mov	r0, r8
37527ebc: e1a01006     	mov	r1, r6
37527ec0: e1a03007     	mov	r3, r7
37527ec4: e1a02004     	mov	r2, r4
37527ec8: ebffeed9     	bl	0x37523a34 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv@plt> @ imm = #-0x449c
37527ecc: eaffffea     	b	0x37527e7c <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x58
37527ed0: ebffeeec     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x4450
37527ed4: 00009634     	andeq	r9, r0, r4, lsr r6
37527ed8: 00000128     	andeq	r0, r0, r8, lsr #2

37527edc <_ZN13IServiceWatchD2Ev>:
37527edc: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x37527f34 <_ZN13IServiceWatchD2Ev+0x58>
37527ee0: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x37527f38 <_ZN13IServiceWatchD2Ev+0x5c>
37527ee4: e08f3003     	add	r3, pc, r3
37527ee8: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x37527f3c <_ZN13IServiceWatchD2Ev+0x60>
37527eec: e92d4030     	push	{r4, r5, lr}
37527ef0: e24dd00c     	sub	sp, sp, #12
37527ef4: e7934001     	ldr	r4, [r3, r1]
37527ef8: e1a05000     	mov	r5, r0
37527efc: e594c000     	ldr	r12, [r4]
37527f00: e58dc004     	str	r12, [sp, #0x4]
37527f04: e793e002     	ldr	lr, [r3, r2]
37527f08: e28e3008     	add	r3, lr, #8
37527f0c: e5803000     	str	r3, [r0]
37527f10: ebffef1b     	bl	0x37523b84 <_ZN7QObjectD2Ev@plt> @ imm = #-0x4394
37527f14: e1a00005     	mov	r0, r5
37527f18: e59d5004     	ldr	r5, [sp, #0x4]
37527f1c: e5941000     	ldr	r1, [r4]
37527f20: e1550001     	cmp	r5, r1
37527f24: 1a000001     	bne	0x37527f30 <_ZN13IServiceWatchD2Ev+0x54> @ imm = #0x4
37527f28: e28dd00c     	add	sp, sp, #12
37527f2c: e8bd8030     	pop	{r4, r5, pc}
37527f30: ebffeed4     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x44b0
37527f34: 0000958c     	andeq	r9, r0, r12, lsl #11
37527f38: 00000128     	andeq	r0, r0, r8, lsr #2
37527f3c: 00000120     	andeq	r0, r0, r0, lsr #2

37527f40 <_ZN13IServiceWatchD0Ev>:
37527f40: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x37527fa0 <_ZN13IServiceWatchD0Ev+0x60>
37527f44: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x37527fa4 <_ZN13IServiceWatchD0Ev+0x64>
37527f48: e08f3003     	add	r3, pc, r3
37527f4c: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x37527fa8 <_ZN13IServiceWatchD0Ev+0x68>
37527f50: e92d4030     	push	{r4, r5, lr}
37527f54: e24dd00c     	sub	sp, sp, #12
37527f58: e7935001     	ldr	r5, [r3, r1]
37527f5c: e1a04000     	mov	r4, r0
37527f60: e595c000     	ldr	r12, [r5]
37527f64: e58dc004     	str	r12, [sp, #0x4]
37527f68: e793e002     	ldr	lr, [r3, r2]
37527f6c: e28e3008     	add	r3, lr, #8
37527f70: e5803000     	str	r3, [r0]
37527f74: ebffef02     	bl	0x37523b84 <_ZN7QObjectD2Ev@plt> @ imm = #-0x43f8
37527f78: e1a00004     	mov	r0, r4
37527f7c: ebffeeb5     	bl	0x37523a58 <_ZdlPv@plt> @ imm = #-0x452c
37527f80: e1a00004     	mov	r0, r4
37527f84: e59d4004     	ldr	r4, [sp, #0x4]
37527f88: e5951000     	ldr	r1, [r5]
37527f8c: e1540001     	cmp	r4, r1
37527f90: 1a000001     	bne	0x37527f9c <_ZN13IServiceWatchD0Ev+0x5c> @ imm = #0x4
37527f94: e28dd00c     	add	sp, sp, #12
37527f98: e8bd8030     	pop	{r4, r5, pc}
37527f9c: ebffeeb9     	bl	0x37523a88 <__stack_chk_fail@plt> @ imm = #-0x451c
37527fa0: 00009528     	andeq	r9, r0, r8, lsr #10
37527fa4: 00000128     	andeq	r0, r0, r8, lsr #2
37527fa8: 00000120     	andeq	r0, r0, r0, lsr #2

Disassembly of section .fini:

37527fac <_fini>:
37527fac: e92d4008     	push	{r3, lr}
37527fb0: e8bd8008     	pop	{r3, pc}
