
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/lib/ovip/AppFwk/Core/private/Extensions/libAEC.so:	file format elf32-littlearm

Disassembly of section .text:

00034288 <_ZN26CApplicationControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference>:
   34288: e59fc054     	ldr	r12, [pc, #0x54]        @ 0x342e4 <_ZN26CApplicationControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x5c>
   3428c: e92d4030     	push	{r4, r5, lr}
   34290: e08fc00c     	add	r12, pc, r12
   34294: e59f404c     	ldr	r4, [pc, #0x4c]         @ 0x342e8 <_ZN26CApplicationControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x60>
   34298: e24dd014     	sub	sp, sp, #20
   3429c: e59fe048     	ldr	lr, [pc, #0x48]         @ 0x342ec <_ZN26CApplicationControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x64>
   342a0: e3a05000     	mov	r5, #0
   342a4: e1a0300d     	mov	r3, sp
   342a8: e79c4004     	ldr	r4, [r12, r4]
   342ac: e98d0006     	stmib	sp, {r1, r2}
   342b0: e3a02001     	mov	r2, #1
   342b4: e58d5000     	str	r5, [sp]
   342b8: e5941000     	ldr	r1, [r4]
   342bc: e58d100c     	str	r1, [sp, #0xc]
   342c0: e79c100e     	ldr	r1, [r12, lr]
   342c4: ebff7670     	bl	0x11c8c <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x22640
   342c8: e59d200c     	ldr	r2, [sp, #0xc]
   342cc: e5943000     	ldr	r3, [r4]
   342d0: e1520003     	cmp	r2, r3
   342d4: 1a000001     	bne	0x342e0 <_ZN26CApplicationControlService19registerApplicationERKN26NApplicationControlService20SApplicationMetadataE15CallerReference+0x58> @ imm = #0x4
   342d8: e28dd014     	add	sp, sp, #20
   342dc: e8bd8030     	pop	{r4, r5, pc}
   342e0: ebff7894     	bl	0x12538 <__stack_chk_fail@plt> @ imm = #-0x21db0
   342e4: 00018460     	andeq	r8, r1, r0, ror #8
   342e8: 000006e0     	andeq	r0, r0, r0, ror #13
   342ec: 00000724     	andeq	r0, r0, r4, lsr #14
