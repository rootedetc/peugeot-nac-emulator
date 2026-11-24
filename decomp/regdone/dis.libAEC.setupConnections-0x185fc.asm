
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

000185fc <_ZN28CApplicationExecutionControl16setupConnectionsEv>:
   185fc: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
   18600: e24ddf81     	sub	sp, sp, #516
   18604: e59f5e90     	ldr	r5, [pc, #0xe90]        @ 0x1949c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xea0>
   18608: e3a04000     	mov	r4, #0
   1860c: e59f1e8c     	ldr	r1, [pc, #0xe8c]        @ 0x194a0 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xea4>
   18610: e3a07001     	mov	r7, #1
   18614: e08f5005     	add	r5, pc, r5
   18618: e58d0020     	str	r0, [sp, #0x20]
   1861c: e59f2e80     	ldr	r2, [pc, #0xe80]        @ 0x194a4 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xea8>
   18620: e3a00010     	mov	r0, #16
   18624: e7956001     	ldr	r6, [r5, r1]
   18628: e59da020     	ldr	r10, [sp, #0x20]
   1862c: e59f3e74     	ldr	r3, [pc, #0xe74]        @ 0x194a8 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xeac>
   18630: e596e000     	ldr	lr, [r6]
   18634: e28ac020     	add	r12, r10, #32
   18638: e58d6034     	str	r6, [sp, #0x34]
   1863c: e28ab02c     	add	r11, r10, #44
   18640: e58dc028     	str	r12, [sp, #0x28]
   18644: e08a9000     	add	r9, r10, r0
   18648: e58db030     	str	r11, [sp, #0x30]
   1864c: e28a8060     	add	r8, r10, #96
   18650: e58de1fc     	str	lr, [sp, #0x1fc]
   18654: e28d6f7d     	add	r6, sp, #500
   18658: e7951002     	ldr	r1, [r5, r2]
   1865c: e58d4040     	str	r4, [sp, #0x40]
   18660: e58d103c     	str	r1, [sp, #0x3c]
   18664: e7952003     	ldr	r2, [r5, r3]
   18668: e58d4048     	str	r4, [sp, #0x48]
   1866c: e58d2044     	str	r2, [sp, #0x44]
   18670: ebffe558     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6aa0
   18674: e59fee30     	ldr	lr, [pc, #0xe30]        @ 0x194ac <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xeb0>
   18678: e1a01009     	mov	r1, r9
   1867c: e59da048     	ldr	r10, [sp, #0x48]
   18680: e1a03008     	mov	r3, r8
   18684: e59db044     	ldr	r11, [sp, #0x44]
   18688: e28d203c     	add	r2, sp, #60
   1868c: e1a0c000     	mov	r12, r0
   18690: e1a00006     	mov	r0, r6
   18694: e58c7000     	str	r7, [r12]
   18698: e795e00e     	ldr	lr, [r5, lr]
   1869c: e58cb008     	str	r11, [r12, #0x8]
   186a0: e58ca00c     	str	r10, [r12, #0xc]
   186a4: e58de018     	str	lr, [sp, #0x18]
   186a8: e59db018     	ldr	r11, [sp, #0x18]
   186ac: e59fedfc     	ldr	lr, [pc, #0xdfc]        @ 0x194b0 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xeb4>
   186b0: e58cb004     	str	r11, [r12, #0x4]
   186b4: e58dc004     	str	r12, [sp, #0x4]
   186b8: e28dc044     	add	r12, sp, #68
   186bc: e58d4008     	str	r4, [sp, #0x8]
   186c0: e58dc000     	str	r12, [sp]
   186c4: e58d400c     	str	r4, [sp, #0xc]
   186c8: e795a00e     	ldr	r10, [r5, lr]
   186cc: e59fbde0     	ldr	r11, [pc, #0xde0]       @ 0x194b4 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xeb8>
   186d0: e58da010     	str	r10, [sp, #0x10]
   186d4: e58da018     	str	r10, [sp, #0x18]
   186d8: ebffe781     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x61fc
   186dc: e1a00006     	mov	r0, r6
   186e0: ebffe97d     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5a0c
   186e4: e59f1dcc     	ldr	r1, [pc, #0xdcc]        @ 0x194b8 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xebc>
   186e8: e59f3dcc     	ldr	r3, [pc, #0xdcc]        @ 0x194bc <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xec0>
   186ec: e3a00010     	mov	r0, #16
   186f0: e7952001     	ldr	r2, [r5, r1]
   186f4: e58d4050     	str	r4, [sp, #0x50]
   186f8: e58d204c     	str	r2, [sp, #0x4c]
   186fc: e795a003     	ldr	r10, [r5, r3]
   18700: e58d4058     	str	r4, [sp, #0x58]
   18704: e58da054     	str	r10, [sp, #0x54]
   18708: ebffe532     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6b38
   1870c: e59de058     	ldr	lr, [sp, #0x58]
   18710: e1a01008     	mov	r1, r8
   18714: e59d2054     	ldr	r2, [sp, #0x54]
   18718: e1a03009     	mov	r3, r9
   1871c: e1a0c000     	mov	r12, r0
   18720: e1a00006     	mov	r0, r6
   18724: e58c7000     	str	r7, [r12]
   18728: e795b00b     	ldr	r11, [r5, r11]
   1872c: e58ce00c     	str	lr, [r12, #0xc]
   18730: e59fed88     	ldr	lr, [pc, #0xd88]        @ 0x194c0 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xec4>
   18734: e58c2008     	str	r2, [r12, #0x8]
   18738: e28d204c     	add	r2, sp, #76
   1873c: e58cb004     	str	r11, [r12, #0x4]
   18740: e58dc004     	str	r12, [sp, #0x4]
   18744: e28dc054     	add	r12, sp, #84
   18748: e58d4008     	str	r4, [sp, #0x8]
   1874c: e58dc000     	str	r12, [sp]
   18750: e58d400c     	str	r4, [sp, #0xc]
   18754: e795b00e     	ldr	r11, [r5, lr]
   18758: e58db010     	str	r11, [sp, #0x10]
   1875c: ebffe760     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6280
   18760: e1a00006     	mov	r0, r6
   18764: ebffe95c     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5a90
   18768: e59f1d54     	ldr	r1, [pc, #0xd54]        @ 0x194c4 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xec8>
   1876c: e58da05c     	str	r10, [sp, #0x5c]
   18770: e3a00010     	mov	r0, #16
   18774: e58d4060     	str	r4, [sp, #0x60]
   18778: e7953001     	ldr	r3, [r5, r1]
   1877c: e58d4068     	str	r4, [sp, #0x68]
   18780: e59fad40     	ldr	r10, [pc, #0xd40]       @ 0x194c8 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xecc>
   18784: e58d3064     	str	r3, [sp, #0x64]
   18788: ebffe512     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6bb8
   1878c: e59de068     	ldr	lr, [sp, #0x68]
   18790: e1a01009     	mov	r1, r9
   18794: e59d2064     	ldr	r2, [sp, #0x64]
   18798: e59d3020     	ldr	r3, [sp, #0x20]
   1879c: e1a0c000     	mov	r12, r0
   187a0: e1a00006     	mov	r0, r6
   187a4: e58c7000     	str	r7, [r12]
   187a8: e795a00a     	ldr	r10, [r5, r10]
   187ac: e58ce00c     	str	lr, [r12, #0xc]
   187b0: e59de018     	ldr	lr, [sp, #0x18]
   187b4: e58c2008     	str	r2, [r12, #0x8]
   187b8: e28d205c     	add	r2, sp, #92
   187bc: e58ca004     	str	r10, [r12, #0x4]
   187c0: e58de010     	str	lr, [sp, #0x10]
   187c4: e58dc004     	str	r12, [sp, #0x4]
   187c8: e28dc064     	add	r12, sp, #100
   187cc: e58d4008     	str	r4, [sp, #0x8]
   187d0: e58dc000     	str	r12, [sp]
   187d4: e58d400c     	str	r4, [sp, #0xc]
   187d8: e58da02c     	str	r10, [sp, #0x2c]
   187dc: ebffe740     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6300
   187e0: e1a00006     	mov	r0, r6
   187e4: ebffe93c     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5b10
   187e8: e59f1cdc     	ldr	r1, [pc, #0xcdc]        @ 0x194cc <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xed0>
   187ec: e59f3cdc     	ldr	r3, [pc, #0xcdc]        @ 0x194d0 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xed4>
   187f0: e3a00010     	mov	r0, #16
   187f4: e7952001     	ldr	r2, [r5, r1]
   187f8: e58d4070     	str	r4, [sp, #0x70]
   187fc: e58d206c     	str	r2, [sp, #0x6c]
   18800: e795a003     	ldr	r10, [r5, r3]
   18804: e58d4078     	str	r4, [sp, #0x78]
   18808: e58da074     	str	r10, [sp, #0x74]
   1880c: ebffe4f1     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6c3c
   18810: e59facbc     	ldr	r10, [pc, #0xcbc]       @ 0x194d4 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xed8>
   18814: e1a01009     	mov	r1, r9
   18818: e59de074     	ldr	lr, [sp, #0x74]
   1881c: e1a03008     	mov	r3, r8
   18820: e59d2078     	ldr	r2, [sp, #0x78]
   18824: e1a0c000     	mov	r12, r0
   18828: e1a00006     	mov	r0, r6
   1882c: e58c7000     	str	r7, [r12]
   18830: e795a00a     	ldr	r10, [r5, r10]
   18834: e58ce008     	str	lr, [r12, #0x8]
   18838: e59de018     	ldr	lr, [sp, #0x18]
   1883c: e58c200c     	str	r2, [r12, #0xc]
   18840: e28d206c     	add	r2, sp, #108
   18844: e58ca004     	str	r10, [r12, #0x4]
   18848: e58de010     	str	lr, [sp, #0x10]
   1884c: e58dc004     	str	r12, [sp, #0x4]
   18850: e28dc074     	add	r12, sp, #116
   18854: e58d4008     	str	r4, [sp, #0x8]
   18858: e58dc000     	str	r12, [sp]
   1885c: e58d400c     	str	r4, [sp, #0xc]
   18860: ebffe71f     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6384
   18864: e1a00006     	mov	r0, r6
   18868: ebffe91b     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5b94
   1886c: e59f1c64     	ldr	r1, [pc, #0xc64]        @ 0x194d8 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xedc>
   18870: e59f3c64     	ldr	r3, [pc, #0xc64]        @ 0x194dc <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xee0>
   18874: e3a00010     	mov	r0, #16
   18878: e7952001     	ldr	r2, [r5, r1]
   1887c: e58d4080     	str	r4, [sp, #0x80]
   18880: e58d207c     	str	r2, [sp, #0x7c]
   18884: e795a003     	ldr	r10, [r5, r3]
   18888: e58d4088     	str	r4, [sp, #0x88]
   1888c: e58da084     	str	r10, [sp, #0x84]
   18890: ebffe4d0     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6cc0
   18894: e59fac44     	ldr	r10, [pc, #0xc44]       @ 0x194e0 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xee4>
   18898: e1a01008     	mov	r1, r8
   1889c: e59de088     	ldr	lr, [sp, #0x88]
   188a0: e1a03009     	mov	r3, r9
   188a4: e59d2084     	ldr	r2, [sp, #0x84]
   188a8: e1a0c000     	mov	r12, r0
   188ac: e1a00006     	mov	r0, r6
   188b0: e58c7000     	str	r7, [r12]
   188b4: e795a00a     	ldr	r10, [r5, r10]
   188b8: e58c2008     	str	r2, [r12, #0x8]
   188bc: e28d207c     	add	r2, sp, #124
   188c0: e58ce00c     	str	lr, [r12, #0xc]
   188c4: e28de084     	add	lr, sp, #132
   188c8: e58ca004     	str	r10, [r12, #0x4]
   188cc: e58de000     	str	lr, [sp]
   188d0: e58dc004     	str	r12, [sp, #0x4]
   188d4: e58db010     	str	r11, [sp, #0x10]
   188d8: e58d4008     	str	r4, [sp, #0x8]
   188dc: e58d400c     	str	r4, [sp, #0xc]
   188e0: ebffe6ff     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6404
   188e4: e1a00006     	mov	r0, r6
   188e8: ebffe8fb     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5c14
   188ec: e59f1bf0     	ldr	r1, [pc, #0xbf0]        @ 0x194e4 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xee8>
   188f0: e59f3bf0     	ldr	r3, [pc, #0xbf0]        @ 0x194e8 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xeec>
   188f4: e3a00010     	mov	r0, #16
   188f8: e59fabec     	ldr	r10, [pc, #0xbec]       @ 0x194ec <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xef0>
   188fc: e795c001     	ldr	r12, [r5, r1]
   18900: e58d4090     	str	r4, [sp, #0x90]
   18904: e58dc08c     	str	r12, [sp, #0x8c]
   18908: e7952003     	ldr	r2, [r5, r3]
   1890c: e58d4098     	str	r4, [sp, #0x98]
   18910: e58d2094     	str	r2, [sp, #0x94]
   18914: ebffe4af     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6d44
   18918: e59de094     	ldr	lr, [sp, #0x94]
   1891c: e1a01009     	mov	r1, r9
   18920: e59d2098     	ldr	r2, [sp, #0x98]
   18924: e59d3020     	ldr	r3, [sp, #0x20]
   18928: e1a0c000     	mov	r12, r0
   1892c: e1a00006     	mov	r0, r6
   18930: e58c7000     	str	r7, [r12]
   18934: e795a00a     	ldr	r10, [r5, r10]
   18938: e58ce008     	str	lr, [r12, #0x8]
   1893c: e58c200c     	str	r2, [r12, #0xc]
   18940: e28d208c     	add	r2, sp, #140
   18944: e58ca004     	str	r10, [r12, #0x4]
   18948: e58da024     	str	r10, [sp, #0x24]
   1894c: e59da018     	ldr	r10, [sp, #0x18]
   18950: e58dc004     	str	r12, [sp, #0x4]
   18954: e28dc094     	add	r12, sp, #148
   18958: e58d4008     	str	r4, [sp, #0x8]
   1895c: e58dc000     	str	r12, [sp]
   18960: e58da010     	str	r10, [sp, #0x10]
   18964: e58d400c     	str	r4, [sp, #0xc]
   18968: ebffe6dd     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x648c
   1896c: e1a00006     	mov	r0, r6
   18970: ebffe8d9     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5c9c
   18974: e59f1b74     	ldr	r1, [pc, #0xb74]        @ 0x194f0 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xef4>
   18978: e59f3b74     	ldr	r3, [pc, #0xb74]        @ 0x194f4 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xef8>
   1897c: e3a00010     	mov	r0, #16
   18980: e7952001     	ldr	r2, [r5, r1]
   18984: e58d40a0     	str	r4, [sp, #0xa0]
   18988: e58d209c     	str	r2, [sp, #0x9c]
   1898c: e795c003     	ldr	r12, [r5, r3]
   18990: e58d40a8     	str	r4, [sp, #0xa8]
   18994: e58dc0a4     	str	r12, [sp, #0xa4]
   18998: ebffe48e     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6dc8
   1899c: e59feb54     	ldr	lr, [pc, #0xb54]        @ 0x194f8 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xefc>
   189a0: e1a01009     	mov	r1, r9
   189a4: e59d20a8     	ldr	r2, [sp, #0xa8]
   189a8: e59d30a4     	ldr	r3, [sp, #0xa4]
   189ac: e1a0c000     	mov	r12, r0
   189b0: e1a00006     	mov	r0, r6
   189b4: e58c7000     	str	r7, [r12]
   189b8: e795e00e     	ldr	lr, [r5, lr]
   189bc: e58c3008     	str	r3, [r12, #0x8]
   189c0: e1a03008     	mov	r3, r8
   189c4: e58c200c     	str	r2, [r12, #0xc]
   189c8: e28d209c     	add	r2, sp, #156
   189cc: e58ce004     	str	lr, [r12, #0x4]
   189d0: e58dc004     	str	r12, [sp, #0x4]
   189d4: e58da010     	str	r10, [sp, #0x10]
   189d8: e28da0a4     	add	r10, sp, #164
   189dc: e58d4008     	str	r4, [sp, #0x8]
   189e0: e58d400c     	str	r4, [sp, #0xc]
   189e4: e58da000     	str	r10, [sp]
   189e8: ebffe6bd     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x650c
   189ec: e1a00006     	mov	r0, r6
   189f0: ebffe8b9     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5d1c
   189f4: e59f1b00     	ldr	r1, [pc, #0xb00]        @ 0x194fc <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf00>
   189f8: e59fcb00     	ldr	r12, [pc, #0xb00]       @ 0x19500 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf04>
   189fc: e3a00010     	mov	r0, #16
   18a00: e7952001     	ldr	r2, [r5, r1]
   18a04: e58d40b0     	str	r4, [sp, #0xb0]
   18a08: e58d20ac     	str	r2, [sp, #0xac]
   18a0c: e795300c     	ldr	r3, [r5, r12]
   18a10: e58d40b8     	str	r4, [sp, #0xb8]
   18a14: e58d30b4     	str	r3, [sp, #0xb4]
   18a18: ebffe46e     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6e48
   18a1c: e59fcae0     	ldr	r12, [pc, #0xae0]       @ 0x19504 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf08>
   18a20: e28de0b4     	add	lr, sp, #180
   18a24: e59d10b8     	ldr	r1, [sp, #0xb8]
   18a28: e59d30b4     	ldr	r3, [sp, #0xb4]
   18a2c: e1a0a000     	mov	r10, r0
   18a30: e1a00006     	mov	r0, r6
   18a34: e58a7000     	str	r7, [r10]
   18a38: e795200c     	ldr	r2, [r5, r12]
   18a3c: e58a3008     	str	r3, [r10, #0x8]
   18a40: e1a03008     	mov	r3, r8
   18a44: e58a100c     	str	r1, [r10, #0xc]
   18a48: e58a2004     	str	r2, [r10, #0x4]
   18a4c: e28d20ac     	add	r2, sp, #172
   18a50: e58da004     	str	r10, [sp, #0x4]
   18a54: e59faaac     	ldr	r10, [pc, #0xaac]       @ 0x19508 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf0c>
   18a58: e58de000     	str	lr, [sp]
   18a5c: e58d4008     	str	r4, [sp, #0x8]
   18a60: e58d400c     	str	r4, [sp, #0xc]
   18a64: e795c00a     	ldr	r12, [r5, r10]
   18a68: e59d1020     	ldr	r1, [sp, #0x20]
   18a6c: e58dc010     	str	r12, [sp, #0x10]
   18a70: e58dc01c     	str	r12, [sp, #0x1c]
   18a74: ebffe69a     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6598
   18a78: e1a00006     	mov	r0, r6
   18a7c: ebffe896     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5da8
   18a80: e59f1a84     	ldr	r1, [pc, #0xa84]        @ 0x1950c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf10>
   18a84: e59f3a84     	ldr	r3, [pc, #0xa84]        @ 0x19510 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf14>
   18a88: e3a00010     	mov	r0, #16
   18a8c: e7952001     	ldr	r2, [r5, r1]
   18a90: e58d40c0     	str	r4, [sp, #0xc0]
   18a94: e58d20bc     	str	r2, [sp, #0xbc]
   18a98: e795a003     	ldr	r10, [r5, r3]
   18a9c: e58d40c8     	str	r4, [sp, #0xc8]
   18aa0: e58da0c4     	str	r10, [sp, #0xc4]
   18aa4: ebffe44b     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6ed4
   18aa8: e59fca64     	ldr	r12, [pc, #0xa64]       @ 0x19514 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf18>
   18aac: e59d10c8     	ldr	r1, [sp, #0xc8]
   18ab0: e59d30c4     	ldr	r3, [sp, #0xc4]
   18ab4: e1a02000     	mov	r2, r0
   18ab8: e1a00006     	mov	r0, r6
   18abc: e5827000     	str	r7, [r2]
   18ac0: e795a00c     	ldr	r10, [r5, r12]
   18ac4: e59dc01c     	ldr	r12, [sp, #0x1c]
   18ac8: e5823008     	str	r3, [r2, #0x8]
   18acc: e1a03008     	mov	r3, r8
   18ad0: e582100c     	str	r1, [r2, #0xc]
   18ad4: e582a004     	str	r10, [r2, #0x4]
   18ad8: e28da0c4     	add	r10, sp, #196
   18adc: e59d1020     	ldr	r1, [sp, #0x20]
   18ae0: e58dc010     	str	r12, [sp, #0x10]
   18ae4: e58d2004     	str	r2, [sp, #0x4]
   18ae8: e28d20bc     	add	r2, sp, #188
   18aec: e58d4008     	str	r4, [sp, #0x8]
   18af0: e58d400c     	str	r4, [sp, #0xc]
   18af4: e58da000     	str	r10, [sp]
   18af8: ebffe679     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x661c
   18afc: e1a00006     	mov	r0, r6
   18b00: ebffe875     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5e2c
   18b04: e59f2a0c     	ldr	r2, [pc, #0xa0c]        @ 0x19518 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf1c>
   18b08: e59f1a0c     	ldr	r1, [pc, #0xa0c]        @ 0x1951c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf20>
   18b0c: e3a00010     	mov	r0, #16
   18b10: e7953002     	ldr	r3, [r5, r2]
   18b14: e58d40d0     	str	r4, [sp, #0xd0]
   18b18: e58d30cc     	str	r3, [sp, #0xcc]
   18b1c: e795c001     	ldr	r12, [r5, r1]
   18b20: e58d40d8     	str	r4, [sp, #0xd8]
   18b24: e58dc0d4     	str	r12, [sp, #0xd4]
   18b28: ebffe42a     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6f58
   18b2c: e59f29ec     	ldr	r2, [pc, #0x9ec]        @ 0x19520 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf24>
   18b30: e59d30d8     	ldr	r3, [sp, #0xd8]
   18b34: e59d10d4     	ldr	r1, [sp, #0xd4]
   18b38: e1a0a000     	mov	r10, r0
   18b3c: e1a00006     	mov	r0, r6
   18b40: e58a7000     	str	r7, [r10]
   18b44: e795c002     	ldr	r12, [r5, r2]
   18b48: e28d20cc     	add	r2, sp, #204
   18b4c: e58a1008     	str	r1, [r10, #0x8]
   18b50: e1a01008     	mov	r1, r8
   18b54: e58a300c     	str	r3, [r10, #0xc]
   18b58: e1a03009     	mov	r3, r9
   18b5c: e58ac004     	str	r12, [r10, #0x4]
   18b60: e58db010     	str	r11, [sp, #0x10]
   18b64: e58da004     	str	r10, [sp, #0x4]
   18b68: e28da0d4     	add	r10, sp, #212
   18b6c: e58d4008     	str	r4, [sp, #0x8]
   18b70: e58d400c     	str	r4, [sp, #0xc]
   18b74: e58da000     	str	r10, [sp]
   18b78: ebffe659     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x669c
   18b7c: e1a00006     	mov	r0, r6
   18b80: ebffe855     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5eac
   18b84: e59f2998     	ldr	r2, [pc, #0x998]        @ 0x19524 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf28>
   18b88: e59f3998     	ldr	r3, [pc, #0x998]        @ 0x19528 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf2c>
   18b8c: e3a00010     	mov	r0, #16
   18b90: e59fa994     	ldr	r10, [pc, #0x994]       @ 0x1952c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf30>
   18b94: e7951002     	ldr	r1, [r5, r2]
   18b98: e58d40e0     	str	r4, [sp, #0xe0]
   18b9c: e58d10dc     	str	r1, [sp, #0xdc]
   18ba0: e795c003     	ldr	r12, [r5, r3]
   18ba4: e58d40e8     	str	r4, [sp, #0xe8]
   18ba8: e58dc0e4     	str	r12, [sp, #0xe4]
   18bac: ebffe409     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x6fdc
   18bb0: e59d30e8     	ldr	r3, [sp, #0xe8]
   18bb4: e59d10e4     	ldr	r1, [sp, #0xe4]
   18bb8: e1a02000     	mov	r2, r0
   18bbc: e1a00006     	mov	r0, r6
   18bc0: e5827000     	str	r7, [r2]
   18bc4: e795a00a     	ldr	r10, [r5, r10]
   18bc8: e5821008     	str	r1, [r2, #0x8]
   18bcc: e1a01008     	mov	r1, r8
   18bd0: e582300c     	str	r3, [r2, #0xc]
   18bd4: e582a004     	str	r10, [r2, #0x4]
   18bd8: e59d3020     	ldr	r3, [sp, #0x20]
   18bdc: e98d0014     	stmib	sp, {r2, r4}
   18be0: e28d20e4     	add	r2, sp, #228
   18be4: e58db010     	str	r11, [sp, #0x10]
   18be8: e58d400c     	str	r4, [sp, #0xc]
   18bec: e58d2000     	str	r2, [sp]
   18bf0: e28d20dc     	add	r2, sp, #220
   18bf4: ebffe63a     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6718
   18bf8: e1a00006     	mov	r0, r6
   18bfc: ebffe836     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5f28
   18c00: e59fc928     	ldr	r12, [pc, #0x928]       @ 0x19530 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf34>
   18c04: e59f1928     	ldr	r1, [pc, #0x928]        @ 0x19534 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf38>
   18c08: e3a00010     	mov	r0, #16
   18c0c: e795300c     	ldr	r3, [r5, r12]
   18c10: e58d40f0     	str	r4, [sp, #0xf0]
   18c14: e58d30ec     	str	r3, [sp, #0xec]
   18c18: e7952001     	ldr	r2, [r5, r1]
   18c1c: e58d40f8     	str	r4, [sp, #0xf8]
   18c20: e58d20f4     	str	r2, [sp, #0xf4]
   18c24: ebffe3eb     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x7054
   18c28: e59de024     	ldr	lr, [sp, #0x24]
   18c2c: e1a01008     	mov	r1, r8
   18c30: e59dc0f8     	ldr	r12, [sp, #0xf8]
   18c34: e59d3020     	ldr	r3, [sp, #0x20]
   18c38: e1a02000     	mov	r2, r0
   18c3c: e1a00006     	mov	r0, r6
   18c40: e582e004     	str	lr, [r2, #0x4]
   18c44: e59de0f4     	ldr	lr, [sp, #0xf4]
   18c48: e582c00c     	str	r12, [r2, #0xc]
   18c4c: e28dc0f4     	add	r12, sp, #244
   18c50: e5827000     	str	r7, [r2]
   18c54: e582e008     	str	lr, [r2, #0x8]
   18c58: e58dc000     	str	r12, [sp]
   18c5c: e58db010     	str	r11, [sp, #0x10]
   18c60: e58d2004     	str	r2, [sp, #0x4]
   18c64: e28d20ec     	add	r2, sp, #236
   18c68: e58d4008     	str	r4, [sp, #0x8]
   18c6c: e58d400c     	str	r4, [sp, #0xc]
   18c70: ebffe61b     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6794
   18c74: e1a00006     	mov	r0, r6
   18c78: ebffe817     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x5fa4
   18c7c: e59f18b4     	ldr	r1, [pc, #0x8b4]        @ 0x19538 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf3c>
   18c80: e59f38b4     	ldr	r3, [pc, #0x8b4]        @ 0x1953c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf40>
   18c84: e3a00010     	mov	r0, #16
   18c88: e7952001     	ldr	r2, [r5, r1]
   18c8c: e58d4100     	str	r4, [sp, #0x100]
   18c90: e58d20fc     	str	r2, [sp, #0xfc]
   18c94: e795c003     	ldr	r12, [r5, r3]
   18c98: e58d4108     	str	r4, [sp, #0x108]
   18c9c: e58dc104     	str	r12, [sp, #0x104]
   18ca0: ebffe3cc     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x70d0
   18ca4: e59de104     	ldr	lr, [sp, #0x104]
   18ca8: e1a01009     	mov	r1, r9
   18cac: e59d2108     	ldr	r2, [sp, #0x108]
   18cb0: e59d3020     	ldr	r3, [sp, #0x20]
   18cb4: e1a0c000     	mov	r12, r0
   18cb8: e1a00006     	mov	r0, r6
   18cbc: e58ca004     	str	r10, [r12, #0x4]
   18cc0: e59da018     	ldr	r10, [sp, #0x18]
   18cc4: e58ce008     	str	lr, [r12, #0x8]
   18cc8: e58c200c     	str	r2, [r12, #0xc]
   18ccc: e28d20fc     	add	r2, sp, #252
   18cd0: e58c7000     	str	r7, [r12]
   18cd4: e58da010     	str	r10, [sp, #0x10]
   18cd8: e58dc004     	str	r12, [sp, #0x4]
   18cdc: e28dcf41     	add	r12, sp, #260
   18ce0: e58d4008     	str	r4, [sp, #0x8]
   18ce4: e58dc000     	str	r12, [sp]
   18ce8: e58d400c     	str	r4, [sp, #0xc]
   18cec: ebffe5fc     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6810
   18cf0: e1a00006     	mov	r0, r6
   18cf4: ebffe7f8     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x6020
   18cf8: e59f1840     	ldr	r1, [pc, #0x840]        @ 0x19540 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf44>
   18cfc: e59f3840     	ldr	r3, [pc, #0x840]        @ 0x19544 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf48>
   18d00: e3a00010     	mov	r0, #16
   18d04: e7952001     	ldr	r2, [r5, r1]
   18d08: e58d4110     	str	r4, [sp, #0x110]
   18d0c: e58d210c     	str	r2, [sp, #0x10c]
   18d10: e795a003     	ldr	r10, [r5, r3]
   18d14: e58d4118     	str	r4, [sp, #0x118]
   18d18: e58da114     	str	r10, [sp, #0x114]
   18d1c: ebffe3ad     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x714c
   18d20: e59fc820     	ldr	r12, [pc, #0x820]       @ 0x19548 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf4c>
   18d24: e59d3118     	ldr	r3, [sp, #0x118]
   18d28: e59d1114     	ldr	r1, [sp, #0x114]
   18d2c: e1a02000     	mov	r2, r0
   18d30: e1a00006     	mov	r0, r6
   18d34: e5827000     	str	r7, [r2]
   18d38: e795c00c     	ldr	r12, [r5, r12]
   18d3c: e5821008     	str	r1, [r2, #0x8]
   18d40: e1a01008     	mov	r1, r8
   18d44: e582300c     	str	r3, [r2, #0xc]
   18d48: e1a03009     	mov	r3, r9
   18d4c: e582c004     	str	r12, [r2, #0x4]
   18d50: e28dcf45     	add	r12, sp, #276
   18d54: e58db010     	str	r11, [sp, #0x10]
   18d58: e58dc000     	str	r12, [sp]
   18d5c: e58d2004     	str	r2, [sp, #0x4]
   18d60: e28d2f43     	add	r2, sp, #268
   18d64: e58d4008     	str	r4, [sp, #0x8]
   18d68: e58d400c     	str	r4, [sp, #0xc]
   18d6c: ebffe5dc     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6890
   18d70: e1a00006     	mov	r0, r6
   18d74: ebffe7d8     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x60a0
   18d78: e59f27cc     	ldr	r2, [pc, #0x7cc]        @ 0x1954c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf50>
   18d7c: e58d4120     	str	r4, [sp, #0x120]
   18d80: e3a00010     	mov	r0, #16
   18d84: e58da11c     	str	r10, [sp, #0x11c]
   18d88: e795a002     	ldr	r10, [r5, r2]
   18d8c: e58d4128     	str	r4, [sp, #0x128]
   18d90: e58da124     	str	r10, [sp, #0x124]
   18d94: ebffe38f     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x71c4
   18d98: e59fe7b0     	ldr	lr, [pc, #0x7b0]        @ 0x19550 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf54>
   18d9c: e1a01009     	mov	r1, r9
   18da0: e59d2128     	ldr	r2, [sp, #0x128]
   18da4: e59d3124     	ldr	r3, [sp, #0x124]
   18da8: e1a0c000     	mov	r12, r0
   18dac: e1a00006     	mov	r0, r6
   18db0: e58c7000     	str	r7, [r12]
   18db4: e795a00e     	ldr	r10, [r5, lr]
   18db8: e59de018     	ldr	lr, [sp, #0x18]
   18dbc: e58c3008     	str	r3, [r12, #0x8]
   18dc0: e58c200c     	str	r2, [r12, #0xc]
   18dc4: e28d2f47     	add	r2, sp, #284
   18dc8: e58ca004     	str	r10, [r12, #0x4]
   18dcc: e59d3020     	ldr	r3, [sp, #0x20]
   18dd0: e58de010     	str	lr, [sp, #0x10]
   18dd4: e58dc004     	str	r12, [sp, #0x4]
   18dd8: e28dcf49     	add	r12, sp, #292
   18ddc: e58d4008     	str	r4, [sp, #0x8]
   18de0: e58dc000     	str	r12, [sp]
   18de4: e58d400c     	str	r4, [sp, #0xc]
   18de8: ebffe5bd     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x690c
   18dec: e1a00006     	mov	r0, r6
   18df0: ebffe7b9     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x611c
   18df4: e59f1758     	ldr	r1, [pc, #0x758]        @ 0x19554 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf58>
   18df8: e59f3758     	ldr	r3, [pc, #0x758]        @ 0x19558 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf5c>
   18dfc: e3a00010     	mov	r0, #16
   18e00: e7952001     	ldr	r2, [r5, r1]
   18e04: e58d4130     	str	r4, [sp, #0x130]
   18e08: e58d2024     	str	r2, [sp, #0x24]
   18e0c: e58d212c     	str	r2, [sp, #0x12c]
   18e10: e795a003     	ldr	r10, [r5, r3]
   18e14: e58d4138     	str	r4, [sp, #0x138]
   18e18: e58da134     	str	r10, [sp, #0x134]
   18e1c: ebffe36d     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x724c
   18e20: e59f3734     	ldr	r3, [pc, #0x734]        @ 0x1955c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf60>
   18e24: e59dc134     	ldr	r12, [sp, #0x134]
   18e28: e59d1138     	ldr	r1, [sp, #0x138]
   18e2c: e1a02000     	mov	r2, r0
   18e30: e1a00006     	mov	r0, r6
   18e34: e5827000     	str	r7, [r2]
   18e38: e7953003     	ldr	r3, [r5, r3]
   18e3c: e582c008     	str	r12, [r2, #0x8]
   18e40: e582100c     	str	r1, [r2, #0xc]
   18e44: e1a01008     	mov	r1, r8
   18e48: e5823004     	str	r3, [r2, #0x4]
   18e4c: e1a03009     	mov	r3, r9
   18e50: e98d0014     	stmib	sp, {r2, r4}
   18e54: e28d2f4d     	add	r2, sp, #308
   18e58: e58db010     	str	r11, [sp, #0x10]
   18e5c: e58d400c     	str	r4, [sp, #0xc]
   18e60: e58d2000     	str	r2, [sp]
   18e64: e28d2f4b     	add	r2, sp, #300
   18e68: ebffe59d     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x698c
   18e6c: e1a00006     	mov	r0, r6
   18e70: ebffe799     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x619c
   18e74: e59f16e4     	ldr	r1, [pc, #0x6e4]        @ 0x19560 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf64>
   18e78: e58d4140     	str	r4, [sp, #0x140]
   18e7c: e3a00010     	mov	r0, #16
   18e80: e58da13c     	str	r10, [sp, #0x13c]
   18e84: e795a001     	ldr	r10, [r5, r1]
   18e88: e58d4148     	str	r4, [sp, #0x148]
   18e8c: e58da144     	str	r10, [sp, #0x144]
   18e90: ebffe350     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x72c0
   18e94: e59d2148     	ldr	r2, [sp, #0x148]
   18e98: e1a01009     	mov	r1, r9
   18e9c: e59de02c     	ldr	lr, [sp, #0x2c]
   18ea0: e59d9144     	ldr	r9, [sp, #0x144]
   18ea4: e59da018     	ldr	r10, [sp, #0x18]
   18ea8: e59d3020     	ldr	r3, [sp, #0x20]
   18eac: e1a0c000     	mov	r12, r0
   18eb0: e1a00006     	mov	r0, r6
   18eb4: e58ce004     	str	lr, [r12, #0x4]
   18eb8: e58c200c     	str	r2, [r12, #0xc]
   18ebc: e28d2f4f     	add	r2, sp, #316
   18ec0: e58c9008     	str	r9, [r12, #0x8]
   18ec4: e58c7000     	str	r7, [r12]
   18ec8: e58da010     	str	r10, [sp, #0x10]
   18ecc: e58dc004     	str	r12, [sp, #0x4]
   18ed0: e28dcf51     	add	r12, sp, #324
   18ed4: e58d4008     	str	r4, [sp, #0x8]
   18ed8: e58dc000     	str	r12, [sp]
   18edc: e58d400c     	str	r4, [sp, #0xc]
   18ee0: ebffe57f     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6a04
   18ee4: e1a00006     	mov	r0, r6
   18ee8: ebffe77b     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x6214
   18eec: e59f3670     	ldr	r3, [pc, #0x670]        @ 0x19564 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf68>
   18ef0: e59d0024     	ldr	r0, [sp, #0x24]
   18ef4: e58d4150     	str	r4, [sp, #0x150]
   18ef8: e59f9668     	ldr	r9, [pc, #0x668]        @ 0x19568 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf6c>
   18efc: e58d014c     	str	r0, [sp, #0x14c]
   18f00: e3a00010     	mov	r0, #16
   18f04: e7951003     	ldr	r1, [r5, r3]
   18f08: e58d4158     	str	r4, [sp, #0x158]
   18f0c: e58d1154     	str	r1, [sp, #0x154]
   18f10: ebffe330     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x7340
   18f14: e59de158     	ldr	lr, [sp, #0x158]
   18f18: e1a01008     	mov	r1, r8
   18f1c: e59d2154     	ldr	r2, [sp, #0x154]
   18f20: e59d3030     	ldr	r3, [sp, #0x30]
   18f24: e1a0a000     	mov	r10, r0
   18f28: e1a00006     	mov	r0, r6
   18f2c: e58a7000     	str	r7, [r10]
   18f30: e795c009     	ldr	r12, [r5, r9]
   18f34: e58ae00c     	str	lr, [r10, #0xc]
   18f38: e58a2008     	str	r2, [r10, #0x8]
   18f3c: e28d2f53     	add	r2, sp, #332
   18f40: e58ac004     	str	r12, [r10, #0x4]
   18f44: e58db010     	str	r11, [sp, #0x10]
   18f48: e58da004     	str	r10, [sp, #0x4]
   18f4c: e28daf55     	add	r10, sp, #340
   18f50: e58d4008     	str	r4, [sp, #0x8]
   18f54: e58d400c     	str	r4, [sp, #0xc]
   18f58: e58da000     	str	r10, [sp]
   18f5c: ebffe560     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6a80
   18f60: e1a00006     	mov	r0, r6
   18f64: ebffe75c     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x6290
   18f68: e59f15fc     	ldr	r1, [pc, #0x5fc]        @ 0x1956c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf70>
   18f6c: e59f35fc     	ldr	r3, [pc, #0x5fc]        @ 0x19570 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf74>
   18f70: e3a00010     	mov	r0, #16
   18f74: e7959001     	ldr	r9, [r5, r1]
   18f78: e58d4160     	str	r4, [sp, #0x160]
   18f7c: e58d915c     	str	r9, [sp, #0x15c]
   18f80: e7952003     	ldr	r2, [r5, r3]
   18f84: e58d4168     	str	r4, [sp, #0x168]
   18f88: e58d2164     	str	r2, [sp, #0x164]
   18f8c: ebffe311     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x73bc
   18f90: e59fe5dc     	ldr	lr, [pc, #0x5dc]        @ 0x19574 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf78>
   18f94: e1a03008     	mov	r3, r8
   18f98: e59d9168     	ldr	r9, [sp, #0x168]
   18f9c: e59d2164     	ldr	r2, [sp, #0x164]
   18fa0: e59d1028     	ldr	r1, [sp, #0x28]
   18fa4: e1a0c000     	mov	r12, r0
   18fa8: e1a00006     	mov	r0, r6
   18fac: e58c7000     	str	r7, [r12]
   18fb0: e795a00e     	ldr	r10, [r5, lr]
   18fb4: e59fe5bc     	ldr	lr, [pc, #0x5bc]        @ 0x19578 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf7c>
   18fb8: e58c2008     	str	r2, [r12, #0x8]
   18fbc: e28d2f57     	add	r2, sp, #348
   18fc0: e58ca004     	str	r10, [r12, #0x4]
   18fc4: e58c900c     	str	r9, [r12, #0xc]
   18fc8: e58dc004     	str	r12, [sp, #0x4]
   18fcc: e28dcf59     	add	r12, sp, #356
   18fd0: e58d4008     	str	r4, [sp, #0x8]
   18fd4: e58dc000     	str	r12, [sp]
   18fd8: e58d400c     	str	r4, [sp, #0xc]
   18fdc: e795900e     	ldr	r9, [r5, lr]
   18fe0: e58d9010     	str	r9, [sp, #0x10]
   18fe4: ebffe53e     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6b08
   18fe8: e1a00006     	mov	r0, r6
   18fec: ebffe73a     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x6318
   18ff0: e59f1584     	ldr	r1, [pc, #0x584]        @ 0x1957c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf80>
   18ff4: e59f3584     	ldr	r3, [pc, #0x584]        @ 0x19580 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf84>
   18ff8: e3a00010     	mov	r0, #16
   18ffc: e7952001     	ldr	r2, [r5, r1]
   19000: e58d4170     	str	r4, [sp, #0x170]
   19004: e58d216c     	str	r2, [sp, #0x16c]
   19008: e795a003     	ldr	r10, [r5, r3]
   1900c: e58d4178     	str	r4, [sp, #0x178]
   19010: e58da174     	str	r10, [sp, #0x174]
   19014: ebffe2ef     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x7444
   19018: e59fa564     	ldr	r10, [pc, #0x564]       @ 0x19584 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf88>
   1901c: e1a01008     	mov	r1, r8
   19020: e59de174     	ldr	lr, [sp, #0x174]
   19024: e59d2178     	ldr	r2, [sp, #0x178]
   19028: e59d3028     	ldr	r3, [sp, #0x28]
   1902c: e1a0c000     	mov	r12, r0
   19030: e1a00006     	mov	r0, r6
   19034: e58c7000     	str	r7, [r12]
   19038: e795a00a     	ldr	r10, [r5, r10]
   1903c: e58ce008     	str	lr, [r12, #0x8]
   19040: e58c200c     	str	r2, [r12, #0xc]
   19044: e28d2f5b     	add	r2, sp, #364
   19048: e58ca004     	str	r10, [r12, #0x4]
   1904c: e58db010     	str	r11, [sp, #0x10]
   19050: e58dc004     	str	r12, [sp, #0x4]
   19054: e28dcf5d     	add	r12, sp, #372
   19058: e58d4008     	str	r4, [sp, #0x8]
   1905c: e58dc000     	str	r12, [sp]
   19060: e58d400c     	str	r4, [sp, #0xc]
   19064: ebffe51e     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6b88
   19068: e1a00006     	mov	r0, r6
   1906c: ebffe71a     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x6398
   19070: e59f1510     	ldr	r1, [pc, #0x510]        @ 0x19588 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf8c>
   19074: e59f3510     	ldr	r3, [pc, #0x510]        @ 0x1958c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf90>
   19078: e3a00010     	mov	r0, #16
   1907c: e7952001     	ldr	r2, [r5, r1]
   19080: e58d4180     	str	r4, [sp, #0x180]
   19084: e58d217c     	str	r2, [sp, #0x17c]
   19088: e795a003     	ldr	r10, [r5, r3]
   1908c: e58d4188     	str	r4, [sp, #0x188]
   19090: e58da184     	str	r10, [sp, #0x184]
   19094: ebffe2cf     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x74c4
   19098: e59fa4f0     	ldr	r10, [pc, #0x4f0]       @ 0x19590 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf94>
   1909c: e1a03008     	mov	r3, r8
   190a0: e59de184     	ldr	lr, [sp, #0x184]
   190a4: e59d2188     	ldr	r2, [sp, #0x188]
   190a8: e59d1028     	ldr	r1, [sp, #0x28]
   190ac: e1a0c000     	mov	r12, r0
   190b0: e1a00006     	mov	r0, r6
   190b4: e58c7000     	str	r7, [r12]
   190b8: e795a00a     	ldr	r10, [r5, r10]
   190bc: e58ce008     	str	lr, [r12, #0x8]
   190c0: e58c200c     	str	r2, [r12, #0xc]
   190c4: e28d2f5f     	add	r2, sp, #380
   190c8: e58ca004     	str	r10, [r12, #0x4]
   190cc: e58d9010     	str	r9, [sp, #0x10]
   190d0: e58dc004     	str	r12, [sp, #0x4]
   190d4: e28dcf61     	add	r12, sp, #388
   190d8: e58d4008     	str	r4, [sp, #0x8]
   190dc: e58dc000     	str	r12, [sp]
   190e0: e58d400c     	str	r4, [sp, #0xc]
   190e4: ebffe4fe     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6c08
   190e8: e1a00006     	mov	r0, r6
   190ec: ebffe6fa     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x6418
   190f0: e59f149c     	ldr	r1, [pc, #0x49c]        @ 0x19594 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf98>
   190f4: e59f349c     	ldr	r3, [pc, #0x49c]        @ 0x19598 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xf9c>
   190f8: e3a00010     	mov	r0, #16
   190fc: e7952001     	ldr	r2, [r5, r1]
   19100: e58d4190     	str	r4, [sp, #0x190]
   19104: e58d218c     	str	r2, [sp, #0x18c]
   19108: e795a003     	ldr	r10, [r5, r3]
   1910c: e58d4198     	str	r4, [sp, #0x198]
   19110: e58da194     	str	r10, [sp, #0x194]
   19114: ebffe2af     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x7544
   19118: e59fa47c     	ldr	r10, [pc, #0x47c]       @ 0x1959c <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xfa0>
   1911c: e1a03008     	mov	r3, r8
   19120: e59de198     	ldr	lr, [sp, #0x198]
   19124: e59d2194     	ldr	r2, [sp, #0x194]
   19128: e59d1028     	ldr	r1, [sp, #0x28]
   1912c: e1a0c000     	mov	r12, r0
   19130: e1a00006     	mov	r0, r6
   19134: e58c7000     	str	r7, [r12]
   19138: e795a00a     	ldr	r10, [r5, r10]
   1913c: e58ce00c     	str	lr, [r12, #0xc]
   19140: e58c2008     	str	r2, [r12, #0x8]
   19144: e28d2f63     	add	r2, sp, #396
   19148: e58ca004     	str	r10, [r12, #0x4]
   1914c: e58dc004     	str	r12, [sp, #0x4]
   19150: e58d9010     	str	r9, [sp, #0x10]
   19154: e28d9f65     	add	r9, sp, #404
   19158: e58d4008     	str	r4, [sp, #0x8]
   1915c: e58d400c     	str	r4, [sp, #0xc]
   19160: e58d9000     	str	r9, [sp]
   19164: ebffe4de     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6c88
   19168: e1a00006     	mov	r0, r6
   1916c: ebffe6da     	bl	0x12cdc <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x6498
   19170: e59f1428     	ldr	r1, [pc, #0x428]        @ 0x195a0 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xfa4>
   19174: e59f3428     	ldr	r3, [pc, #0x428]        @ 0x195a4 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xfa8>
   19178: e3a00010     	mov	r0, #16
   1917c: e795c001     	ldr	r12, [r5, r1]
   19180: e58d41a0     	str	r4, [sp, #0x1a0]
   19184: e58dc19c     	str	r12, [sp, #0x19c]
   19188: e7952003     	ldr	r2, [r5, r3]
   1918c: e58d41a8     	str	r4, [sp, #0x1a8]
   19190: e58d21a4     	str	r2, [sp, #0x1a4]
   19194: ebffe28f     	bl	0x11bd8 <_Znwj@plt>     @ imm = #-0x75c4
   19198: e59fe408     	ldr	lr, [pc, #0x408]        @ 0x195a8 <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xfac>
   1919c: e1a03008     	mov	r3, r8
   191a0: e59d91a8     	ldr	r9, [sp, #0x1a8]
   191a4: e28d2f67     	add	r2, sp, #412
   191a8: e59da1a4     	ldr	r10, [sp, #0x1a4]
   191ac: e59d1030     	ldr	r1, [sp, #0x30]
   191b0: e1a0c000     	mov	r12, r0
   191b4: e1a00006     	mov	r0, r6
   191b8: e58c7000     	str	r7, [r12]
   191bc: e795e00e     	ldr	lr, [r5, lr]
   191c0: e58ca008     	str	r10, [r12, #0x8]
   191c4: e58c900c     	str	r9, [r12, #0xc]
   191c8: e58de018     	str	lr, [sp, #0x18]
   191cc: e59da018     	ldr	r10, [sp, #0x18]
   191d0: e59fe3d4     	ldr	lr, [pc, #0x3d4]        @ 0x195ac <_ZN28CApplicationExecutionControl16setupConnectionsEv+0xfb0>
   191d4: e58ca004     	str	r10, [r12, #0x4]
   191d8: e58dc004     	str	r12, [sp, #0x4]
   191dc: e28dcf69     	add	r12, sp, #420
   191e0: e58d4008     	str	r4, [sp, #0x8]
   191e4: e58dc000     	str	r12, [sp]
   191e8: e58d400c     	str	r4, [sp, #0xc]
   191ec: e795900e     	ldr	r9, [r5, lr]
   191f0: e58d9010     	str	r9, [sp, #0x10]
   191f4: e58d9018     	str	r9, [sp, #0x18]
   191f8: ebffe4b9     	bl	0x124e4 <_ZN7QObject11connectImplEPKS_PPvS1_S3_PN9QtPrivate15QSlotObjectBaseEN2Qt14ConnectionTypeEPKiPK11QMetaObject@plt> @ imm = #-0x6d1c
   191fc: e1a00006     	mov	r0, r6
