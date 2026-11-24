
firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/usr/bin/ovip/Media/MediaApp:	file format elf32-littlearm

Disassembly of section .init:

0000d03c <_init>:
    d03c: e92d4008     	push	{r3, lr}
    d040: eb000268     	bl	0xd9e8                  @ imm = #0x9a0
    d044: e8bd8008     	pop	{r3, pc}

Disassembly of section .plt:

0000d048 <.plt>:
    d048: e52de004     	str	lr, [sp, #-0x4]!
    d04c: e59fe004     	ldr	lr, [pc, #0x4]          @ 0xd058 <.plt+0x10>
    d050: e08fe00e     	add	lr, pc, lr
    d054: e5bef008     	ldr	pc, [lr, #0x8]!
    d058: 0000b618     	andeq	r11, r0, r8, lsl r6

0000d05c <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE@plt>:
    d05c: e28fc600     	add	r12, pc, #0, #12
    d060: e28cca0b     	add	r12, r12, #45056
    d064: e5bcf618     	ldr	pc, [r12, #0x618]!

0000d068 <dlopen@plt>:
    d068: e28fc600     	add	r12, pc, #0, #12
    d06c: e28cca0b     	add	r12, r12, #45056
    d070: e5bcf610     	ldr	pc, [r12, #0x610]!

0000d074 <_ZN20ApplicationLifecycle17confirmUserChangeEi@plt>:
    d074: e28fc600     	add	r12, pc, #0, #12
    d078: e28cca0b     	add	r12, r12, #45056
    d07c: e5bcf608     	ldr	pc, [r12, #0x608]!

0000d080 <_ZN15QGuiApplication13compressEventEP6QEventP7QObjectP14QPostEventList@plt>:
    d080: e28fc600     	add	r12, pc, #0, #12
    d084: e28cca0b     	add	r12, r12, #45056
    d088: e5bcf600     	ldr	pc, [r12, #0x600]!

0000d08c <strsignal@plt>:
    d08c: e28fc600     	add	r12, pc, #0, #12
    d090: e28cca0b     	add	r12, r12, #45056
    d094: e5bcf5f8     	ldr	pc, [r12, #0x5f8]!

0000d098 <_ZN12ModuleTracer18enableConsolePrintEb@plt>:
    d098: e28fc600     	add	r12, pc, #0, #12
    d09c: e28cca0b     	add	r12, r12, #45056
    d0a0: e5bcf5f0     	ldr	pc, [r12, #0x5f0]!

0000d0a4 <_ZN10QByteArrayaSERKS_@plt>:
    d0a4: e28fc600     	add	r12, pc, #0, #12
    d0a8: e28cca0b     	add	r12, r12, #45056
    d0ac: e5bcf5e8     	ldr	pc, [r12, #0x5e8]!

0000d0b0 <backtrace_symbols@plt>:
    d0b0: e28fc600     	add	r12, pc, #0, #12
    d0b4: e28cca0b     	add	r12, r12, #45056
    d0b8: e5bcf5e0     	ldr	pc, [r12, #0x5e0]!

0000d0bc <_ZN11QTextStreamlsERK7QString@plt>:
    d0bc: e28fc600     	add	r12, pc, #0, #12
    d0c0: e28cca0b     	add	r12, r12, #45056
    d0c4: e5bcf5d8     	ldr	pc, [r12, #0x5d8]!

0000d0c8 <dlt_register_app@plt>:
    d0c8: e28fc600     	add	r12, pc, #0, #12
    d0cc: e28cca0b     	add	r12, r12, #45056
    d0d0: e5bcf5d0     	ldr	pc, [r12, #0x5d0]!

0000d0d4 <_ZN11HmiAfwkBase20emitRegistrationDoneEy@plt>:
    d0d4: e28fc600     	add	r12, pc, #0, #12
    d0d8: e28cca0b     	add	r12, r12, #45056
    d0dc: e5bcf5c8     	ldr	pc, [r12, #0x5c8]!

0000d0e0 <_ZN11HmiAfwkBase20emitPauseApplicationEv@plt>:
    d0e0: e28fc600     	add	r12, pc, #0, #12
    d0e4: e28cca0b     	add	r12, r12, #45056
    d0e8: e5bcf5c0     	ldr	pc, [r12, #0x5c0]!

0000d0ec <dlt_user_log_write_finish@plt>:
    d0ec: e28fc600     	add	r12, pc, #0, #12
    d0f0: e28cca0b     	add	r12, r12, #45056
    d0f4: e5bcf5b8     	ldr	pc, [r12, #0x5b8]!

0000d0f8 <__stack_chk_fail@plt>:
    d0f8: e28fc600     	add	r12, pc, #0, #12
    d0fc: e28cca0b     	add	r12, r12, #45056
    d100: e5bcf5b0     	ldr	pc, [r12, #0x5b0]!

0000d104 <dlt_user_log_write_uint@plt>:
    d104: e28fc600     	add	r12, pc, #0, #12
    d108: e28cca0b     	add	r12, r12, #45056
    d10c: e5bcf5a8     	ldr	pc, [r12, #0x5a8]!

0000d110 <_ZN20ApplicationLifecycle5startEj@plt>:
    d110: e28fc600     	add	r12, pc, #0, #12
    d114: e28cca0b     	add	r12, r12, #45056
    d118: e5bcf5a0     	ldr	pc, [r12, #0x5a0]!

0000d11c <_ZN11QTextStreamlsEc@plt>:
    d11c: e28fc600     	add	r12, pc, #0, #12
    d120: e28cca0b     	add	r12, r12, #45056
    d124: e5bcf598     	ldr	pc, [r12, #0x598]!

0000d128 <_ZN20ApplicationLifecycle11qt_metacallEN11QMetaObject4CallEiPPv@plt>:
    d128: e28fc600     	add	r12, pc, #0, #12
    d12c: e28cca0b     	add	r12, r12, #45056
    d130: e5bcf590     	ldr	pc, [r12, #0x590]!

0000d134 <_ZN7QObject10timerEventEP11QTimerEvent@plt>:
    d134: e28fc600     	add	r12, pc, #0, #12
    d138: e28cca0b     	add	r12, r12, #45056
    d13c: e5bcf588     	ldr	pc, [r12, #0x588]!

0000d140 <_ZN15QGuiApplication11qt_metacastEPKc@plt>:
    d140: e28fc600     	add	r12, pc, #0, #12
    d144: e28cca0b     	add	r12, r12, #45056
    d148: e5bcf580     	ldr	pc, [r12, #0x580]!

0000d14c <dlt_register_context@plt>:
    d14c: e28fc600     	add	r12, pc, #0, #12
    d150: e28cca0b     	add	r12, r12, #45056
    d154: e5bcf578     	ldr	pc, [r12, #0x578]!

0000d158 <_ZN16QCoreApplication9postEventEP7QObjectP6QEventi@plt>:
    d158: e28fc600     	add	r12, pc, #0, #12
    d15c: e28cca0b     	add	r12, r12, #45056
    d160: e5bcf570     	ldr	pc, [r12, #0x570]!

0000d164 <_ZN7QObject11customEventEP6QEvent@plt>:
    d164: e28fc600     	add	r12, pc, #0, #12
    d168: e28cca0b     	add	r12, r12, #45056
    d16c: e5bcf568     	ldr	pc, [r12, #0x568]!

0000d170 <_ZN8MediaApp16MediaApplication17onStopApplicationEv@plt>:
    d170: e28fc600     	add	r12, pc, #0, #12
    d174: e28cca0b     	add	r12, r12, #45056
    d178: e5bcf560     	ldr	pc, [r12, #0x560]!

0000d17c <backtrace@plt>:
    d17c: e28fc600     	add	r12, pc, #0, #12
    d180: e28cca0b     	add	r12, r12, #45056
    d184: e5bcf558     	ldr	pc, [r12, #0x558]!

0000d188 <_ZdlPv@plt>:
    d188: e28fc600     	add	r12, pc, #0, #12
    d18c: e28cca0b     	add	r12, r12, #45056
    d190: e5bcf550     	ldr	pc, [r12, #0x550]!

0000d194 <_Znwj@plt>:
    d194: e28fc600     	add	r12, pc, #0, #12
    d198: e28cca0b     	add	r12, r12, #45056
    d19c: e5bcf548     	ldr	pc, [r12, #0x548]!

0000d1a0 <_ZN7QObjectC2EPS_@plt>:
    d1a0: e28fc600     	add	r12, pc, #0, #12
    d1a4: e28cca0b     	add	r12, r12, #45056
    d1a8: e5bcf540     	ldr	pc, [r12, #0x540]!

0000d1ac <raise@plt>:
    d1ac: e28fc600     	add	r12, pc, #0, #12
    d1b0: e28cca0b     	add	r12, r12, #45056
    d1b4: e5bcf538     	ldr	pc, [r12, #0x538]!

0000d1b8 <dlsym@plt>:
    d1b8: e28fc600     	add	r12, pc, #0, #12
    d1bc: e28cca0b     	add	r12, r12, #45056
    d1c0: e5bcf530     	ldr	pc, [r12, #0x530]!

0000d1c4 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt>:
    d1c4: e28fc600     	add	r12, pc, #0, #12
    d1c8: e28cca0b     	add	r12, r12, #45056
    d1cc: e5bcf528     	ldr	pc, [r12, #0x528]!

0000d1d0 <signal@plt>:
    d1d0: e28fc600     	add	r12, pc, #0, #12
    d1d4: e28cca0b     	add	r12, r12, #45056
    d1d8: e5bcf520     	ldr	pc, [r12, #0x520]!

0000d1dc <_ZN6QEvent17registerEventTypeEi@plt>:
    d1dc: e28fc600     	add	r12, pc, #0, #12
    d1e0: e28cca0b     	add	r12, r12, #45056
    d1e4: e5bcf518     	ldr	pc, [r12, #0x518]!

0000d1e8 <_ZN15QGuiApplication4execEv@plt>:
    d1e8: e28fc600     	add	r12, pc, #0, #12
    d1ec: e28cca0b     	add	r12, r12, #45056
    d1f0: e5bcf510     	ldr	pc, [r12, #0x510]!

0000d1f4 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE@plt>:
    d1f4: e28fc600     	add	r12, pc, #0, #12
    d1f8: e28cca0b     	add	r12, r12, #45056
    d1fc: e5bcf508     	ldr	pc, [r12, #0x508]!

0000d200 <strlen@plt>:
    d200: e28fc600     	add	r12, pc, #0, #12
    d204: e28cca0b     	add	r12, r12, #45056
    d208: e5bcf500     	ldr	pc, [r12, #0x500]!

0000d20c <_ZN12QMapDataBase10createNodeEiiP12QMapNodeBaseb@plt>:
    d20c: e28fc600     	add	r12, pc, #0, #12
    d210: e28cca0b     	add	r12, r12, #45056
    d214: e5bcf4f8     	ldr	pc, [r12, #0x4f8]!

0000d218 <_ZN10QArrayData10deallocateEPS_jj@plt>:
    d218: e28fc600     	add	r12, pc, #0, #12
    d21c: e28cca0b     	add	r12, r12, #45056
    d220: e5bcf4f0     	ldr	pc, [r12, #0x4f0]!

0000d224 <_ZN20ApplicationLifecycle11qt_metacastEPKc@plt>:
    d224: e28fc600     	add	r12, pc, #0, #12
    d228: e28cca0b     	add	r12, r12, #45056
    d22c: e5bcf4e8     	ldr	pc, [r12, #0x4e8]!

0000d230 <_ZN20ApplicationLifecycleD2Ev@plt>:
    d230: e28fc600     	add	r12, pc, #0, #12
    d234: e28cca0b     	add	r12, r12, #45056
    d238: e5bcf4e0     	ldr	pc, [r12, #0x4e0]!

0000d23c <_ZN6QEventC1ENS_4TypeE@plt>:
    d23c: e28fc600     	add	r12, pc, #0, #12
    d240: e28cca0b     	add	r12, r12, #45056
    d244: e5bcf4d8     	ldr	pc, [r12, #0x4d8]!

0000d248 <_ZN7QObject16disconnectNotifyERK11QMetaMethod@plt>:
    d248: e28fc600     	add	r12, pc, #0, #12
    d24c: e28cca0b     	add	r12, r12, #45056
    d250: e5bcf4d0     	ldr	pc, [r12, #0x4d0]!

0000d254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt>:
    d254: e28fc600     	add	r12, pc, #0, #12
    d258: e28cca0b     	add	r12, r12, #45056
    d25c: e5bcf4c8     	ldr	pc, [r12, #0x4c8]!

0000d260 <_ZN7QObject11eventFilterEPS_P6QEvent@plt>:
    d260: e28fc600     	add	r12, pc, #0, #12
    d264: e28cca0b     	add	r12, r12, #45056
    d268: e5bcf4c0     	ldr	pc, [r12, #0x4c0]!

0000d26c <__cxa_pure_virtual@plt>:
    d26c: e28fc600     	add	r12, pc, #0, #12
    d270: e28cca0b     	add	r12, r12, #45056
    d274: e5bcf4b8     	ldr	pc, [r12, #0x4b8]!

0000d278 <_ZNK14QMessageLogger5debugEv@plt>:
    d278: e28fc600     	add	r12, pc, #0, #12
    d27c: e28cca0b     	add	r12, r12, #45056
    d280: e5bcf4b0     	ldr	pc, [r12, #0x4b0]!

0000d284 <__cxa_end_cleanup@plt>:
    d284: e28fc600     	add	r12, pc, #0, #12
    d288: e28cca0b     	add	r12, r12, #45056
    d28c: e5bcf4a8     	ldr	pc, [r12, #0x4a8]!

0000d290 <_ZN7QObject13connectNotifyERK11QMetaMethod@plt>:
    d290: e28fc600     	add	r12, pc, #0, #12
    d294: e28cca0b     	add	r12, r12, #45056
    d298: e5bcf4a0     	ldr	pc, [r12, #0x4a0]!

0000d29c <_ZN7QObject5eventEP6QEvent@plt>:
    d29c: e28fc600     	add	r12, pc, #0, #12
    d2a0: e28cca0b     	add	r12, r12, #45056
    d2a4: e5bcf498     	ldr	pc, [r12, #0x498]!

0000d2a8 <_ZN15QGuiApplication6notifyEP7QObjectP6QEvent@plt>:
    d2a8: e28fc600     	add	r12, pc, #0, #12
    d2ac: e28cca0b     	add	r12, r12, #45056
    d2b0: e5bcf490     	ldr	pc, [r12, #0x490]!

0000d2b4 <abort@plt>:
    d2b4: e28fc600     	add	r12, pc, #0, #12
    d2b8: e28cca0b     	add	r12, r12, #45056
    d2bc: e5bcf488     	ldr	pc, [r12, #0x488]!

0000d2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt>:
    d2c0: e28fc600     	add	r12, pc, #0, #12
    d2c4: e28cca0b     	add	r12, r12, #45056
    d2c8: e5bcf480     	ldr	pc, [r12, #0x480]!

0000d2cc <dlt_user_log_write_start@plt>:
    d2cc: e28fc600     	add	r12, pc, #0, #12
    d2d0: e28cca0b     	add	r12, r12, #45056
    d2d4: e5bcf478     	ldr	pc, [r12, #0x478]!

0000d2d8 <_ZN12ModuleTracer19contextRegistrationEPKcS1_@plt>:
    d2d8: e28fc600     	add	r12, pc, #0, #12
    d2dc: e28cca0b     	add	r12, r12, #45056
    d2e0: e5bcf470     	ldr	pc, [r12, #0x470]!

0000d2e4 <_ZN15QtSharedPointer20ExternalRefCountData16setQObjectSharedEPK7QObjectb@plt>:
    d2e4: e28fc600     	add	r12, pc, #0, #12
    d2e8: e28cca0b     	add	r12, r12, #45056
    d2ec: e5bcf468     	ldr	pc, [r12, #0x468]!

0000d2f0 <_ZN12QMapDataBase8freeDataEPS_@plt>:
    d2f0: e28fc600     	add	r12, pc, #0, #12
    d2f4: e28cca0b     	add	r12, r12, #45056
    d2f8: e5bcf460     	ldr	pc, [r12, #0x460]!

0000d2fc <_ZN20ApplicationLifecycle20disableUserDetectionEb@plt>:
    d2fc: e28fc600     	add	r12, pc, #0, #12
    d300: e28cca0b     	add	r12, r12, #45056
    d304: e5bcf458     	ldr	pc, [r12, #0x458]!

0000d308 <_ZN11HmiAfwkBase19emitStopApplicationEv@plt>:
    d308: e28fc600     	add	r12, pc, #0, #12
    d30c: e28cca0b     	add	r12, r12, #45056
    d310: e5bcf450     	ldr	pc, [r12, #0x450]!

0000d314 <_ZN15QGuiApplicationC2ERiPPci@plt>:
    d314: e28fc600     	add	r12, pc, #0, #12
    d318: e28cca0b     	add	r12, r12, #45056
    d31c: e5bcf448     	ldr	pc, [r12, #0x448]!

0000d320 <_ZN12MediaHMIMainC1E14QSharedPointerI16IHMIMediaControlER11HmiAfwkBaseP7QObject@plt>:
    d320: e28fc600     	add	r12, pc, #0, #12
    d324: e28cca0b     	add	r12, r12, #45056
    d328: e5bcf440     	ldr	pc, [r12, #0x440]!

0000d32c <_ZN15QGuiApplication11qt_metacallEN11QMetaObject4CallEiPPv@plt>:
    d32c: e28fc600     	add	r12, pc, #0, #12
    d330: e28cca0b     	add	r12, r12, #45056
    d334: e5bcf438     	ldr	pc, [r12, #0x438]!

0000d338 <_ZN15QGuiApplicationD2Ev@plt>:
    d338: e28fc600     	add	r12, pc, #0, #12
    d33c: e28cca0b     	add	r12, r12, #45056
    d340: e5bcf430     	ldr	pc, [r12, #0x430]!

0000d344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt>:
    d344: e28fc600     	add	r12, pc, #0, #12
    d348: e28cca0b     	add	r12, r12, #45056
    d34c: e5bcf428     	ldr	pc, [r12, #0x428]!

0000d350 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE@plt>:
    d350: e28fc600     	add	r12, pc, #0, #12
    d354: e28cca0b     	add	r12, r12, #45056
    d358: e5bcf420     	ldr	pc, [r12, #0x420]!

0000d35c <_ZN11QMetaObject10ConnectionD1Ev@plt>:
    d35c: e28fc600     	add	r12, pc, #0, #12
    d360: e28cca0b     	add	r12, r12, #45056
    d364: e5bcf418     	ldr	pc, [r12, #0x418]!

0000d368 <dlt_check_library_version@plt>:
    d368: e28fc600     	add	r12, pc, #0, #12
    d36c: e28cca0b     	add	r12, r12, #45056
    d370: e5bcf410     	ldr	pc, [r12, #0x410]!

0000d374 <_ZN7QString15fromUtf8_helperEPKci@plt>:
    d374: e28fc600     	add	r12, pc, #0, #12
    d378: e28cca0b     	add	r12, r12, #45056
    d37c: e5bcf408     	ldr	pc, [r12, #0x408]!

0000d380 <_ZN7QObject10childEventEP11QChildEvent@plt>:
    d380: e28fc600     	add	r12, pc, #0, #12
    d384: e28cca0b     	add	r12, r12, #45056
    d388: e5bcf400     	ldr	pc, [r12, #0x400]!

0000d38c <_ZN8MediaApp16MediaApplicationC1ERKNS_32MediaApplicationBuilderInterfaceE@plt>:
    d38c: e28fc600     	add	r12, pc, #0, #12
    d390: e28cca0b     	add	r12, r12, #45056
    d394: e5bcf3f8     	ldr	pc, [r12, #0x3f8]!

0000d398 <_ZN12ModuleTracer12startLoggingEPKcS1_S1_S1_@plt>:
    d398: e28fc600     	add	r12, pc, #0, #12
    d39c: e28cca0b     	add	r12, r12, #45056
    d3a0: e5bcf3f0     	ldr	pc, [r12, #0x3f0]!

0000d3a4 <_ZN8MediaApp33MediaApplicationProductionBuilderC1Ev@plt>:
    d3a4: e28fc600     	add	r12, pc, #0, #12
    d3a8: e28cca0b     	add	r12, r12, #45056
    d3ac: e5bcf3e8     	ldr	pc, [r12, #0x3e8]!

0000d3b0 <__libc_start_main@plt>:
    d3b0: e28fc600     	add	r12, pc, #0, #12
    d3b4: e28cca0b     	add	r12, r12, #45056
    d3b8: e5bcf3e0     	ldr	pc, [r12, #0x3e0]!

0000d3bc <__gmon_start__@plt>:
    d3bc: e28fc600     	add	r12, pc, #0, #12
    d3c0: e28cca0b     	add	r12, r12, #45056
    d3c4: e5bcf3d8     	ldr	pc, [r12, #0x3d8]!

0000d3c8 <_ZN11HmiAfwkBase20emitStartApplicationEv@plt>:
    d3c8: e28fc600     	add	r12, pc, #0, #12
    d3cc: e28cca0b     	add	r12, r12, #45056
    d3d0: e5bcf3d0     	ldr	pc, [r12, #0x3d0]!

0000d3d4 <_ZN11HmiAfwkBaseC1EP7QObject@plt>:
    d3d4: e28fc600     	add	r12, pc, #0, #12
    d3d8: e28cca0b     	add	r12, r12, #45056
    d3dc: e5bcf3c8     	ldr	pc, [r12, #0x3c8]!

0000d3e0 <_ZN20ApplicationLifecycleC2Ev@plt>:
    d3e0: e28fc600     	add	r12, pc, #0, #12
    d3e4: e28cca0b     	add	r12, r12, #45056
    d3e8: e5bcf3c0     	ldr	pc, [r12, #0x3c0]!

0000d3ec <free@plt>:
    d3ec: e28fc600     	add	r12, pc, #0, #12
    d3f0: e28cca0b     	add	r12, r12, #45056
    d3f4: e5bcf3b8     	ldr	pc, [r12, #0x3b8]!

0000d3f8 <_ZN7QString16fromAscii_helperEPKci@plt>:
    d3f8: e28fc600     	add	r12, pc, #0, #12
    d3fc: e28cca0b     	add	r12, r12, #45056
    d400: e5bcf3b0     	ldr	pc, [r12, #0x3b0]!

0000d404 <_ZltRK7QStringS1_@plt>:
    d404: e28fc600     	add	r12, pc, #0, #12
    d408: e28cca0b     	add	r12, r12, #45056
    d40c: e5bcf3a8     	ldr	pc, [r12, #0x3a8]!

0000d410 <_ZN7QObjectD2Ev@plt>:
    d410: e28fc600     	add	r12, pc, #0, #12
    d414: e28cca0b     	add	r12, r12, #45056
    d418: e5bcf3a0     	ldr	pc, [r12, #0x3a0]!

0000d41c <_ZN16QCoreApplication4quitEv@plt>:
    d41c: e28fc600     	add	r12, pc, #0, #12
    d420: e28cca0b     	add	r12, r12, #45056
    d424: e5bcf398     	ldr	pc, [r12, #0x398]!

0000d428 <__gxx_personality_v0@plt>:
    d428: e28fc600     	add	r12, pc, #0, #12
    d42c: e28cca0b     	add	r12, r12, #45056
    d430: e5bcf390     	ldr	pc, [r12, #0x390]!

0000d434 <_ZN12ModuleTracer19registerApplicationEPKcS1_@plt>:
    d434: e28fc600     	add	r12, pc, #0, #12
    d438: e28cca0b     	add	r12, r12, #45056
    d43c: e5bcf388     	ldr	pc, [r12, #0x388]!

0000d440 <_ZN20ApplicationLifecycle15confirmUserStopEi@plt>:
    d440: e28fc600     	add	r12, pc, #0, #12
    d444: e28cca0b     	add	r12, r12, #45056
    d448: e5bcf380     	ldr	pc, [r12, #0x380]!

0000d44c <_ZN11QMetaObject14normalizedTypeEPKc@plt>:
    d44c: e28fc600     	add	r12, pc, #0, #12
    d450: e28cca0b     	add	r12, r12, #45056
    d454: e5bcf378     	ldr	pc, [r12, #0x378]!

0000d458 <_ZN7QObject11qt_metacastEPKc@plt>:
    d458: e28fc600     	add	r12, pc, #0, #12
    d45c: e28cca0b     	add	r12, r12, #45056
    d460: e5bcf370     	ldr	pc, [r12, #0x370]!

0000d464 <_ZN7QObject10disconnectEPKS_PKcS1_S3_@plt>:
    d464: e28fc600     	add	r12, pc, #0, #12
    d468: e28cca0b     	add	r12, r12, #45056
    d46c: e5bcf368     	ldr	pc, [r12, #0x368]!

0000d470 <strcmp@plt>:
    d470: e28fc600     	add	r12, pc, #0, #12
    d474: e28cca0b     	add	r12, r12, #45056
    d478: e5bcf360     	ldr	pc, [r12, #0x360]!

0000d47c <_ZN15QGuiApplication5eventEP6QEvent@plt>:
    d47c: e28fc600     	add	r12, pc, #0, #12
    d480: e28cca0b     	add	r12, r12, #45056
    d484: e5bcf358     	ldr	pc, [r12, #0x358]!

0000d488 <_ZN12QMapDataBase18recalcMostLeftNodeEv@plt>:
    d488: e28fc600     	add	r12, pc, #0, #12
    d48c: e28cca0b     	add	r12, r12, #45056
    d490: e5bcf350     	ldr	pc, [r12, #0x350]!

0000d494 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE@plt>:
    d494: e28fc600     	add	r12, pc, #0, #12
    d498: e28cca0b     	add	r12, r12, #45056
    d49c: e5bcf348     	ldr	pc, [r12, #0x348]!

0000d4a0 <_ZN6QDebugD1Ev@plt>:
    d4a0: e28fc600     	add	r12, pc, #0, #12
    d4a4: e28cca0b     	add	r12, r12, #45056
    d4a8: e5bcf340     	ldr	pc, [r12, #0x340]!

0000d4ac <exit@plt>:
    d4ac: e28fc600     	add	r12, pc, #0, #12
    d4b0: e28cca0b     	add	r12, r12, #45056
    d4b4: e5bcf338     	ldr	pc, [r12, #0x338]!

0000d4b8 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE@plt>:
    d4b8: e28fc600     	add	r12, pc, #0, #12
    d4bc: e28cca0b     	add	r12, r12, #45056
    d4c0: e5bcf330     	ldr	pc, [r12, #0x330]!

0000d4c4 <_ZN12QMapDataBase10createDataEv@plt>:
    d4c4: e28fc600     	add	r12, pc, #0, #12
    d4c8: e28cca0b     	add	r12, r12, #45056
    d4cc: e5bcf328     	ldr	pc, [r12, #0x328]!

0000d4d0 <dlt_user_log_write_string@plt>:
    d4d0: e28fc600     	add	r12, pc, #0, #12
    d4d4: e28cca0b     	add	r12, r12, #45056
    d4d8: e5bcf320     	ldr	pc, [r12, #0x320]!

0000d4dc <dlt_user_log_write_int@plt>:
    d4dc: e28fc600     	add	r12, pc, #0, #12
    d4e0: e28cca0b     	add	r12, r12, #45056
    d4e4: e5bcf318     	ldr	pc, [r12, #0x318]!

0000d4e8 <_ZN12QMapDataBase8freeTreeEP12QMapNodeBasei@plt>:
    d4e8: e28fc600     	add	r12, pc, #0, #12
    d4ec: e28cca0b     	add	r12, r12, #45056
    d4f0: e5bcf310     	ldr	pc, [r12, #0x310]!

0000d4f4 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt>:
    d4f4: e28fc600     	add	r12, pc, #0, #12
    d4f8: e28cca0b     	add	r12, r12, #45056
    d4fc: e5bcf308     	ldr	pc, [r12, #0x308]!
    d500: e28fc600     	add	r12, pc, #0, #12
    d504: e28cca0b     	add	r12, r12, #45056
    d508: e5bcf300     	ldr	pc, [r12, #0x300]!

Disassembly of section .text:

0000d50c <.text>:
    d50c: e92d4030     	push	{r4, r5, lr}
    d510: e24dd00c     	sub	sp, sp, #12
    d514: e59f406c     	ldr	r4, [pc, #0x6c]         @ 0xd588 <.text+0x7c>
    d518: e59f306c     	ldr	r3, [pc, #0x6c]         @ 0xd58c <.text+0x80>
    d51c: e08f4004     	add	r4, pc, r4
    d520: e59f0068     	ldr	r0, [pc, #0x68]         @ 0xd590 <.text+0x84>
    d524: e59f1068     	ldr	r1, [pc, #0x68]         @ 0xd594 <.text+0x88>
    d528: e7945003     	ldr	r5, [r4, r3]
    d52c: e08f0000     	add	r0, pc, r0
    d530: e08f1001     	add	r1, pc, r1
    d534: e5952000     	ldr	r2, [r5]
    d538: e58d2004     	str	r2, [sp, #0x4]
    d53c: ebffffbc     	bl	0xd434 <_ZN12ModuleTracer19registerApplicationEPKcS1_@plt> @ imm = #-0x110
    d540: e59fc050     	ldr	r12, [pc, #0x50]        @ 0xd598 <.text+0x8c>
    d544: e59f3050     	ldr	r3, [pc, #0x50]         @ 0xd59c <.text+0x90>
    d548: e794200c     	ldr	r2, [r4, r12]
    d54c: e08f1003     	add	r1, pc, r3
    d550: e5c20000     	strb	r0, [r2]
    d554: e59f0044     	ldr	r0, [pc, #0x44]         @ 0xd5a0 <.text+0x94>
    d558: e08f0000     	add	r0, pc, r0
    d55c: ebffff5d     	bl	0xd2d8 <_ZN12ModuleTracer19contextRegistrationEPKcS1_@plt> @ imm = #-0x28c
    d560: e59fc03c     	ldr	r12, [pc, #0x3c]        @ 0xd5a4 <.text+0x98>
    d564: e59d1004     	ldr	r1, [sp, #0x4]
    d568: e5955000     	ldr	r5, [r5]
    d56c: e794400c     	ldr	r4, [r4, r12]
    d570: e1510005     	cmp	r1, r5
    d574: e5840000     	str	r0, [r4]
    d578: 1a000001     	bne	0xd584 <.text+0x78>     @ imm = #0x4
    d57c: e28dd00c     	add	sp, sp, #12
    d580: e8bd8030     	pop	{r4, r5, pc}
    d584: ebfffedb     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x494
    d588: 0000b14c     	andeq	r11, r0, r12, asr #2
    d58c: 0000028c     	andeq	r0, r0, r12, lsl #5
    d590: 0000813c     	andeq	r8, r0, r12, lsr r1
    d594: 0000813c     	andeq	r8, r0, r12, lsr r1
    d598: 00000200     	andeq	r0, r0, r0, lsl #4
    d59c: 00008138     	andeq	r8, r0, r8, lsr r1
    d5a0: 00008124     	andeq	r8, r0, r4, lsr #2
    d5a4: 000001cc     	andeq	r0, r0, r12, asr #3
    d5a8: e92d47f0     	push	{r4, r5, r6, r7, r8, r9, r10, lr}
    d5ac: e24dde86     	sub	sp, sp, #2144
    d5b0: e59f4348     	ldr	r4, [pc, #0x348]        @ 0xd900 <.text+0x3f4>
    d5b4: e24dd008     	sub	sp, sp, #8
    d5b8: e59f3344     	ldr	r3, [pc, #0x344]        @ 0xd904 <.text+0x3f8>
    d5bc: e1a09001     	mov	r9, r1
    d5c0: e08f4004     	add	r4, pc, r4
    d5c4: e58d0004     	str	r0, [sp, #0x4]
    d5c8: e59f5338     	ldr	r5, [pc, #0x338]        @ 0xd908 <.text+0x3fc>
    d5cc: e7948003     	ldr	r8, [r4, r3]
    d5d0: e59f0334     	ldr	r0, [pc, #0x334]        @ 0xd90c <.text+0x400>
    d5d4: e08f7005     	add	r7, pc, r5
    d5d8: e59f1330     	ldr	r1, [pc, #0x330]        @ 0xd910 <.text+0x404>
    d5dc: e5982000     	ldr	r2, [r8]
    d5e0: e08f0000     	add	r0, pc, r0
    d5e4: e59f6328     	ldr	r6, [pc, #0x328]        @ 0xd914 <.text+0x408>
    d5e8: e08f1001     	add	r1, pc, r1
    d5ec: e59fa324     	ldr	r10, [pc, #0x324]       @ 0xd918 <.text+0x40c>
    d5f0: e58d2864     	str	r2, [sp, #0x864]
    d5f4: ebffff5b     	bl	0xd368 <dlt_check_library_version@plt> @ imm = #-0x294
    d5f8: e08f1006     	add	r1, pc, r6
    d5fc: e1a00007     	mov	r0, r7
    d600: ebfffeb0     	bl	0xd0c8 <dlt_register_app@plt> @ imm = #-0x540
    d604: e59fc310     	ldr	r12, [pc, #0x310]       @ 0xd91c <.text+0x410>
    d608: e59f3310     	ldr	r3, [pc, #0x310]        @ 0xd920 <.text+0x414>
    d60c: e08f100c     	add	r1, pc, r12
    d610: e794000a     	ldr	r0, [r4, r10]
    d614: e08f2003     	add	r2, pc, r3
    d618: e59f5304     	ldr	r5, [pc, #0x304]        @ 0xd924 <.text+0x418>
    d61c: ebfffeca     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x4d8
    d620: e59f0300     	ldr	r0, [pc, #0x300]        @ 0xd928 <.text+0x41c>
    d624: e59f2300     	ldr	r2, [pc, #0x300]        @ 0xd92c <.text+0x420>
    d628: e08f1000     	add	r1, pc, r0
    d62c: e59f62fc     	ldr	r6, [pc, #0x2fc]        @ 0xd930 <.text+0x424>
    d630: e08f2002     	add	r2, pc, r2
    d634: e7940005     	ldr	r0, [r4, r5]
    d638: ebfffec3     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x4f4
    d63c: e59fa2f0     	ldr	r10, [pc, #0x2f0]       @ 0xd934 <.text+0x428>
    d640: e59f12f0     	ldr	r1, [pc, #0x2f0]        @ 0xd938 <.text+0x42c>
    d644: e08f200a     	add	r2, pc, r10
    d648: e7940006     	ldr	r0, [r4, r6]
    d64c: e08f1001     	add	r1, pc, r1
    d650: e59f52e4     	ldr	r5, [pc, #0x2e4]        @ 0xd93c <.text+0x430>
    d654: ebfffebc     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x510
    d658: e59fc2e0     	ldr	r12, [pc, #0x2e0]       @ 0xd940 <.text+0x434>
    d65c: e59f32e0     	ldr	r3, [pc, #0x2e0]        @ 0xd944 <.text+0x438>
    d660: e08f2005     	add	r2, pc, r5
    d664: e59f62dc     	ldr	r6, [pc, #0x2dc]        @ 0xd948 <.text+0x43c>
    d668: e08f1003     	add	r1, pc, r3
    d66c: e794000c     	ldr	r0, [r4, r12]
    d670: ebfffeb5     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x52c
    d674: e59f02d0     	ldr	r0, [pc, #0x2d0]        @ 0xd94c <.text+0x440>
    d678: e59f22d0     	ldr	r2, [pc, #0x2d0]        @ 0xd950 <.text+0x444>
    d67c: e59fa2d0     	ldr	r10, [pc, #0x2d0]       @ 0xd954 <.text+0x448>
    d680: e08f1002     	add	r1, pc, r2
    d684: e08f2006     	add	r2, pc, r6
    d688: e7946000     	ldr	r6, [r4, r0]
    d68c: e59f52c4     	ldr	r5, [pc, #0x2c4]        @ 0xd958 <.text+0x44c>
    d690: e1a00006     	mov	r0, r6
    d694: ebfffeac     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x550
    d698: e59fc2bc     	ldr	r12, [pc, #0x2bc]       @ 0xd95c <.text+0x450>
    d69c: e59f12bc     	ldr	r1, [pc, #0x2bc]        @ 0xd960 <.text+0x454>
    d6a0: e08f200c     	add	r2, pc, r12
    d6a4: e794000a     	ldr	r0, [r4, r10]
    d6a8: e08f1001     	add	r1, pc, r1
    d6ac: e59fa2b0     	ldr	r10, [pc, #0x2b0]       @ 0xd964 <.text+0x458>
    d6b0: ebfffea5     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x56c
    d6b4: e59f32ac     	ldr	r3, [pc, #0x2ac]        @ 0xd968 <.text+0x45c>
    d6b8: e59f02ac     	ldr	r0, [pc, #0x2ac]        @ 0xd96c <.text+0x460>
    d6bc: e08f1005     	add	r1, pc, r5
    d6c0: e59f52a8     	ldr	r5, [pc, #0x2a8]        @ 0xd970 <.text+0x464>
    d6c4: e08f2000     	add	r2, pc, r0
    d6c8: e7940003     	ldr	r0, [r4, r3]
    d6cc: ebfffe9e     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x588
    d6d0: e59fc29c     	ldr	r12, [pc, #0x29c]       @ 0xd974 <.text+0x468>
    d6d4: e59f229c     	ldr	r2, [pc, #0x29c]        @ 0xd978 <.text+0x46c>
    d6d8: e794000a     	ldr	r0, [r4, r10]
    d6dc: e08f1002     	add	r1, pc, r2
    d6e0: e08f200c     	add	r2, pc, r12
    d6e4: ebfffe98     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x5a0
    d6e8: e59f328c     	ldr	r3, [pc, #0x28c]        @ 0xd97c <.text+0x470>
    d6ec: e59f128c     	ldr	r1, [pc, #0x28c]        @ 0xd980 <.text+0x474>
    d6f0: e08f2005     	add	r2, pc, r5
    d6f4: e59fa288     	ldr	r10, [pc, #0x288]       @ 0xd984 <.text+0x478>
    d6f8: e7940003     	ldr	r0, [r4, r3]
    d6fc: e08f1001     	add	r1, pc, r1
    d700: ebfffe91     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x5bc
    d704: e59f027c     	ldr	r0, [pc, #0x27c]        @ 0xd988 <.text+0x47c>
    d708: e59f227c     	ldr	r2, [pc, #0x27c]        @ 0xd98c <.text+0x480>
    d70c: e08f100a     	add	r1, pc, r10
    d710: e08f2002     	add	r2, pc, r2
    d714: e7940000     	ldr	r0, [r4, r0]
    d718: ebfffe8b     	bl	0xd14c <dlt_register_context@plt> @ imm = #-0x5d4
    d71c: e3a00000     	mov	r0, #0
    d720: ebfffe5c     	bl	0xd098 <_ZN12ModuleTracer18enableConsolePrintEb@plt> @ imm = #-0x690
    d724: e1a00007     	mov	r0, r7
    d728: e59fc260     	ldr	r12, [pc, #0x260]       @ 0xd990 <.text+0x484>
    d72c: e59f7260     	ldr	r7, [pc, #0x260]        @ 0xd994 <.text+0x488>
    d730: e59f3260     	ldr	r3, [pc, #0x260]        @ 0xd998 <.text+0x48c>
    d734: e08f200c     	add	r2, pc, r12
    d738: e08f1007     	add	r1, pc, r7
    d73c: e08f3003     	add	r3, pc, r3
    d740: ebffff14     	bl	0xd398 <_ZN12ModuleTracer12startLoggingEPKcS1_S1_S1_@plt> @ imm = #-0x3b0
    d744: e5961008     	ldr	r1, [r6, #0x8]
    d748: e3510000     	cmp	r1, #0
    d74c: 0a000002     	beq	0xd75c <.text+0x250>    @ imm = #0x8
    d750: e1d1e0d0     	ldrsb	lr, [r1]
    d754: e35e0003     	cmp	lr, #3
    d758: ca000053     	bgt	0xd8ac <.text+0x3a0>    @ imm = #0x14c
    d75c: e3a00008     	mov	r0, #8
    d760: ebfffe8b     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x5d4
    d764: e3a01000     	mov	r1, #0
    d768: e1a07000     	mov	r7, r0
    d76c: eb0005a5     	bl	0xee08 <_ZN4QMapI7QStringjE13detach_helperEv+0x2c8> @ imm = #0x1694
    d770: e3570000     	cmp	r7, #0
    d774: 0a000003     	beq	0xd788 <.text+0x27c>    @ imm = #0xc
    d778: e1a00007     	mov	r0, r7
    d77c: eb0007d4     	bl	0xf6d4 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x210> @ imm = #0x1f50
    d780: e1a00007     	mov	r0, r7
    d784: eb0007ff     	bl	0xf788 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x2c4> @ imm = #0x1ffc
    d788: e28d500c     	add	r5, sp, #12
    d78c: e28d1004     	add	r1, sp, #4
    d790: e1a02009     	mov	r2, r9
    d794: e1a00005     	mov	r0, r5
    d798: eb000d25     	bl	0x10c34 <_ZN10CMediaMain8startHMIEv+0x220> @ imm = #0x3494
    d79c: e59f01f8     	ldr	r0, [pc, #0x1f8]        @ 0xd99c <.text+0x490>
    d7a0: e596c008     	ldr	r12, [r6, #0x8]
    d7a4: e7944000     	ldr	r4, [r4, r0]
    d7a8: e35c0000     	cmp	r12, #0
    d7ac: e5845000     	str	r5, [r4]
    d7b0: 0a000002     	beq	0xd7c0 <.text+0x2b4>    @ imm = #0x8
    d7b4: e1dc20d0     	ldrsb	r2, [r12]
    d7b8: e3520003     	cmp	r2, #3
    d7bc: ca00002c     	bgt	0xd874 <.text+0x368>    @ imm = #0xb0
    d7c0: e1a01009     	mov	r1, r9
    d7c4: e59d0004     	ldr	r0, [sp, #0x4]
    d7c8: eb0002c0     	bl	0xe2d0 <.text+0xdc4>    @ imm = #0xb00
    d7cc: e1a01000     	mov	r1, r0
    d7d0: e1a00005     	mov	r0, r5
    d7d4: eb000e1d     	bl	0x11050 <_ZN10CMediaMain8startHMIEv+0x63c> @ imm = #0x3874
    d7d8: e1a00005     	mov	r0, r5
    d7dc: eb000b84     	bl	0x105f4 <_ZN10CMediaMain8startATPEv+0xd90> @ imm = #0x2e10
    d7e0: e3570000     	cmp	r7, #0
    d7e4: e1a09000     	mov	r9, r0
    d7e8: 0a000003     	beq	0xd7fc <.text+0x2f0>    @ imm = #0xc
    d7ec: e5971000     	ldr	r1, [r7]
    d7f0: e1a00007     	mov	r0, r7
    d7f4: e5917010     	ldr	r7, [r1, #0x10]
    d7f8: e12fff37     	blx	r7
    d7fc: e596e008     	ldr	lr, [r6, #0x8]
    d800: e35e0000     	cmp	lr, #0
    d804: 0a000002     	beq	0xd814 <.text+0x308>    @ imm = #0x8
    d808: e1de00d0     	ldrsb	r0, [lr]
    d80c: e3500003     	cmp	r0, #3
    d810: ca000009     	bgt	0xd83c <.text+0x330>    @ imm = #0x24
    d814: e1a00005     	mov	r0, r5
    d818: eb000a80     	bl	0x10220 <_ZN10CMediaMain8startATPEv+0x9bc> @ imm = #0x2a00
    d81c: e59d5864     	ldr	r5, [sp, #0x864]
    d820: e5988000     	ldr	r8, [r8]
    d824: e1a00009     	mov	r0, r9
    d828: e1550008     	cmp	r5, r8
    d82c: 1a00002c     	bne	0xd8e4 <.text+0x3d8>    @ imm = #0xb0
    d830: e28dde86     	add	sp, sp, #2144
    d834: e28dd008     	add	sp, sp, #8
    d838: e8bd87f0     	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
    d83c: e28d404c     	add	r4, sp, #76
    d840: e1a00006     	mov	r0, r6
    d844: e3a02004     	mov	r2, #4
    d848: e1a01004     	mov	r1, r4
    d84c: ebfffe9e     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x588
    d850: e3500000     	cmp	r0, #0
    d854: daffffee     	ble	0xd814 <.text+0x308>    @ imm = #-0x48
    d858: e59f6140     	ldr	r6, [pc, #0x140]        @ 0xd9a0 <.text+0x494>
    d85c: e1a00004     	mov	r0, r4
    d860: e08f1006     	add	r1, pc, r6
    d864: ebffff19     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x39c
    d868: e1a00004     	mov	r0, r4
    d86c: ebfffe1e     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x788
    d870: eaffffe7     	b	0xd814 <.text+0x308>    @ imm = #-0x64
    d874: e28da04c     	add	r10, sp, #76
    d878: e1a00006     	mov	r0, r6
    d87c: e3a02004     	mov	r2, #4
    d880: e1a0100a     	mov	r1, r10
    d884: ebfffe90     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x5c0
    d888: e3500000     	cmp	r0, #0
    d88c: daffffcb     	ble	0xd7c0 <.text+0x2b4>    @ imm = #-0xd4
    d890: e59f310c     	ldr	r3, [pc, #0x10c]        @ 0xd9a4 <.text+0x498>
    d894: e1a0000a     	mov	r0, r10
    d898: e08f1003     	add	r1, pc, r3
    d89c: ebffff0b     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x3d4
    d8a0: e1a0000a     	mov	r0, r10
    d8a4: ebfffe10     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x7c0
    d8a8: eaffffc4     	b	0xd7c0 <.text+0x2b4>    @ imm = #-0xf0
    d8ac: e28d504c     	add	r5, sp, #76
    d8b0: e1a00006     	mov	r0, r6
    d8b4: e3a02004     	mov	r2, #4
    d8b8: e1a01005     	mov	r1, r5
    d8bc: ebfffe82     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x5f8
    d8c0: e3500000     	cmp	r0, #0
    d8c4: daffffa4     	ble	0xd75c <.text+0x250>    @ imm = #-0x170
    d8c8: e59fa0d8     	ldr	r10, [pc, #0xd8]        @ 0xd9a8 <.text+0x49c>
    d8cc: e1a00005     	mov	r0, r5
    d8d0: e08f100a     	add	r1, pc, r10
    d8d4: ebfffefd     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x40c
    d8d8: e1a00005     	mov	r0, r5
    d8dc: ebfffe02     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x7f8
    d8e0: eaffff9d     	b	0xd75c <.text+0x250>    @ imm = #-0x18c
    d8e4: ebfffe03     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7f4
    d8e8: e1a00005     	mov	r0, r5
    d8ec: eb000a4b     	bl	0x10220 <_ZN10CMediaMain8startATPEv+0x9bc> @ imm = #0x292c
    d8f0: ebfffe63     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x674
    d8f4: e1a00007     	mov	r0, r7
    d8f8: ebfffe22     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x778
    d8fc: ebfffe60     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x680
    d900: 0000b0a8     	andeq	r11, r0, r8, lsr #1
    d904: 0000028c     	andeq	r0, r0, r12, lsl #5
    d908: 00008094     	muleq	r0, r4, r0
    d90c: 000080d0     	ldrdeq	r8, r9, [r0], -r0
    d910: 000080cc     	andeq	r8, r0, r12, asr #1
    d914: 00008074     	andeq	r8, r0, r4, ror r0
    d918: 00000240     	andeq	r0, r0, r0, asr #4
    d91c: 000080ac     	andeq	r8, r0, r12, lsr #1
    d920: 000080ac     	andeq	r8, r0, r12, lsr #1
    d924: 000001ec     	andeq	r0, r0, r12, ror #3
    d928: 000080bc     	strheq	r8, [r0], -r12
    d92c: 000080bc     	strheq	r8, [r0], -r12
    d930: 00000280     	andeq	r0, r0, r0, lsl #5
    d934: 00008040     	andeq	r8, r0, r0, asr #32
    d938: 00008030     	andeq	r8, r0, r0, lsr r0
    d93c: 000080b4     	strheq	r8, [r0], -r4
    d940: 00000260     	andeq	r0, r0, r0, ror #4
    d944: 000080a4     	andeq	r8, r0, r4, lsr #1
    d948: 000080bc     	strheq	r8, [r0], -r12
    d94c: 00000298     	muleq	r0, r8, r2
    d950: 000080b8     	strheq	r8, [r0], -r8
    d954: 0000024c     	andeq	r0, r0, r12, asr #4
    d958: 000080dc     	ldrdeq	r8, r9, [r0], -r12
    d95c: 000080d4     	ldrdeq	r8, r9, [r0], -r4
    d960: 000080c4     	andeq	r8, r0, r4, asr #1
    d964: 000001e8     	andeq	r0, r0, r8, ror #3
    d968: 00000210     	andeq	r0, r0, r0, lsl r2
    d96c: 000080dc     	ldrdeq	r8, r9, [r0], -r12
    d970: 00008120     	andeq	r8, r0, r0, lsr #2
    d974: 000080f8     	strdeq	r8, r9, [r0], -r8
    d978: 000080f4     	strdeq	r8, r9, [r0], -r4
    d97c: 000002a0     	andeq	r0, r0, r0, lsr #5
    d980: 0000810c     	andeq	r8, r0, r12, lsl #2
    d984: 0000813c     	andeq	r8, r0, r12, lsr r1
    d988: 00000218     	andeq	r0, r0, r8, lsl r2
    d98c: 00008140     	andeq	r8, r0, r0, asr #2
    d990: 0000816c     	andeq	r8, r0, r12, ror #2
    d994: 00008154     	andeq	r8, r0, r4, asr r1
    d998: 00008178     	andeq	r8, r0, r8, ror r1
    d99c: 00000228     	andeq	r0, r0, r8, lsr #4
    d9a0: 000080a8     	andeq	r8, r0, r8, lsr #1
    d9a4: 00008050     	andeq	r8, r0, r0, asr r0
    d9a8: 00008000     	andeq	r8, r0, r0
    d9ac: e3a0b000     	mov	r11, #0
    d9b0: e3a0e000     	mov	lr, #0
    d9b4: e49d1004     	ldr	r1, [sp], #4
    d9b8: e1a0200d     	mov	r2, sp
    d9bc: e52d2004     	str	r2, [sp, #-0x4]!
    d9c0: e52d0004     	str	r0, [sp, #-0x4]!
    d9c4: e59fc010     	ldr	r12, [pc, #0x10]        @ 0xd9dc <.text+0x4d0>
    d9c8: e52dc004     	str	r12, [sp, #-0x4]!
    d9cc: e59f000c     	ldr	r0, [pc, #0xc]          @ 0xd9e0 <.text+0x4d4>
    d9d0: e59f300c     	ldr	r3, [pc, #0xc]          @ 0xd9e4 <.text+0x4d8>
    d9d4: ebfffe75     	bl	0xd3b0 <__libc_start_main@plt> @ imm = #-0x62c
    d9d8: ebfffe35     	bl	0xd2b4 <abort@plt>      @ imm = #-0x72c
    d9dc: 000154f8     	strdeq	r5, r6, [r1], -r8
    d9e0: 0000d5a8     	andeq	sp, r0, r8, lsr #11
    d9e4: 00015494     	muleq	r1, r4, r4
    d9e8: e59f3014     	ldr	r3, [pc, #0x14]         @ 0xda04 <.text+0x4f8>
    d9ec: e59f2014     	ldr	r2, [pc, #0x14]         @ 0xda08 <.text+0x4fc>
    d9f0: e08f3003     	add	r3, pc, r3
    d9f4: e7932002     	ldr	r2, [r3, r2]
    d9f8: e3520000     	cmp	r2, #0
    d9fc: 012fff1e     	bxeq	lr
    da00: eafffe6d     	b	0xd3bc <__gmon_start__@plt> @ imm = #-0x64c
    da04: 0000ac78     	andeq	r10, r0, r8, ror r12
    da08: 00000258     	andeq	r0, r0, r8, asr r2
    da0c: e92d4008     	push	{r3, lr}
    da10: e3080928     	movw	r0, #0x8928
    da14: e59f3024     	ldr	r3, [pc, #0x24]         @ 0xda40 <.text+0x534>
    da18: e3400001     	movt	r0, #0x1
    da1c: e0603003     	rsb	r3, r0, r3
    da20: e3530006     	cmp	r3, #6
    da24: 98bd8008     	popls	{r3, pc}
    da28: e3003000     	movw	r3, #0x0
    da2c: e3403000     	movt	r3, #0x0
    da30: e3530000     	cmp	r3, #0
    da34: 08bd8008     	popeq	{r3, pc}
    da38: e12fff33     	blx	r3
    da3c: e8bd8008     	pop	{r3, pc}
    da40: 0001892b     	andeq	r8, r1, r11, lsr #18
    da44: e92d4008     	push	{r3, lr}
    da48: e3080928     	movw	r0, #0x8928
    da4c: e3083928     	movw	r3, #0x8928
    da50: e3400001     	movt	r0, #0x1
    da54: e3403001     	movt	r3, #0x1
    da58: e0603003     	rsb	r3, r0, r3
    da5c: e1a03143     	asr	r3, r3, #2
    da60: e0833fa3     	add	r3, r3, r3, lsr #31
    da64: e1b010c3     	asrs	r1, r3, #1
    da68: 08bd8008     	popeq	{r3, pc}
    da6c: e3002000     	movw	r2, #0x0
    da70: e3402000     	movt	r2, #0x0
    da74: e3520000     	cmp	r2, #0
    da78: 08bd8008     	popeq	{r3, pc}
    da7c: e12fff32     	blx	r2
    da80: e8bd8008     	pop	{r3, pc}
    da84: e92d4010     	push	{r4, lr}
    da88: e30849c4     	movw	r4, #0x89c4
    da8c: e3404001     	movt	r4, #0x1
    da90: e5d43000     	ldrb	r3, [r4]
    da94: e3530000     	cmp	r3, #0
    da98: 18bd8010     	popne	{r4, pc}
    da9c: ebffffda     	bl	0xda0c <.text+0x500>    @ imm = #-0x98
    daa0: e3a03001     	mov	r3, #1
    daa4: e5c43000     	strb	r3, [r4]
    daa8: e8bd8010     	pop	{r4, pc}
    daac: e308000c     	movw	r0, #0x800c
    dab0: e3400001     	movt	r0, #0x1
    dab4: e92d4008     	push	{r3, lr}
    dab8: e5903000     	ldr	r3, [r0]
    dabc: e3530000     	cmp	r3, #0
    dac0: 0a000004     	beq	0xdad8 <.text+0x5cc>    @ imm = #0x10
    dac4: e3003000     	movw	r3, #0x0
    dac8: e3403000     	movt	r3, #0x0
    dacc: e3530000     	cmp	r3, #0
    dad0: 0a000000     	beq	0xdad8 <.text+0x5cc>    @ imm = #0x0
    dad4: e12fff33     	blx	r3
    dad8: e8bd4008     	pop	{r3, lr}
    dadc: eaffffd8     	b	0xda44 <.text+0x538>    @ imm = #-0xa0
    dae0: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    dae4: e24dd02c     	sub	sp, sp, #44
    dae8: e59f7790     	ldr	r7, [pc, #0x790]        @ 0xe280 <.text+0xd74>
    daec: e28d4008     	add	r4, sp, #8
    daf0: e59f278c     	ldr	r2, [pc, #0x78c]        @ 0xe284 <.text+0xd78>
    daf4: e28d6010     	add	r6, sp, #16
    daf8: e08f7007     	add	r7, pc, r7
    dafc: e59f3784     	ldr	r3, [pc, #0x784]        @ 0xe288 <.text+0xd7c>
    db00: e1a00004     	mov	r0, r4
    db04: e1a01006     	mov	r1, r6
    db08: e7978002     	ldr	r8, [r7, r2]
    db0c: e08f9003     	add	r9, pc, r3
    db10: e3a0b000     	mov	r11, #0
    db14: e58d9020     	str	r9, [sp, #0x20]
    db18: e28d500c     	add	r5, sp, #12
    db1c: e3a0a002     	mov	r10, #2
    db20: e598c000     	ldr	r12, [r8]
    db24: e58da010     	str	r10, [sp, #0x10]
    db28: e58db014     	str	r11, [sp, #0x14]
    db2c: e58db018     	str	r11, [sp, #0x18]
    db30: e58dc024     	str	r12, [sp, #0x24]
    db34: e58db01c     	str	r11, [sp, #0x1c]
    db38: ebfffdce     	bl	0xd278 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x8c8
    db3c: e59f1748     	ldr	r1, [pc, #0x748]        @ 0xe28c <.text+0xd80>
    db40: e1a00005     	mov	r0, r5
    db44: e3a02016     	mov	r2, #22
    db48: e59d9008     	ldr	r9, [sp, #0x8]
    db4c: e08f1001     	add	r1, pc, r1
    db50: ebfffe07     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x7e4
    db54: e1a00009     	mov	r0, r9
    db58: e1a01005     	mov	r1, r5
    db5c: ebfffd56     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0xaa8
    db60: e59d000c     	ldr	r0, [sp, #0xc]
    db64: e590e000     	ldr	lr, [r0]
    db68: e35e0000     	cmp	lr, #0
    db6c: 1a0000ab     	bne	0xde20 <.text+0x914>    @ imm = #0x2ac
    db70: e3a01002     	mov	r1, #2
    db74: e3a02004     	mov	r2, #4
    db78: ebfffda6     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x968
    db7c: e59d0008     	ldr	r0, [sp, #0x8]
    db80: e5d02014     	ldrb	r2, [r0, #0x14]
    db84: e3520000     	cmp	r2, #0
    db88: 1a0000c5     	bne	0xdea4 <.text+0x998>    @ imm = #0x314
    db8c: e1a00004     	mov	r0, r4
    db90: ebfffe42     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0x6f8
    db94: e59f06f4     	ldr	r0, [pc, #0x6f4]        @ 0xe290 <.text+0xd84>
    db98: e3a01001     	mov	r1, #1
    db9c: e08f0000     	add	r0, pc, r0
    dba0: ebfffd30     	bl	0xd068 <dlopen@plt>     @ imm = #-0xb40
    dba4: e2509000     	subs	r9, r0, #0
    dba8: 0a0000e1     	beq	0xdf34 <.text+0xa28>    @ imm = #0x384
    dbac: e59fa6e0     	ldr	r10, [pc, #0x6e0]       @ 0xe294 <.text+0xd88>
    dbb0: e1a00004     	mov	r0, r4
    dbb4: e1a01006     	mov	r1, r6
    dbb8: e3a0e000     	mov	lr, #0
    dbbc: e08fb00a     	add	r11, pc, r10
    dbc0: e3a0c002     	mov	r12, #2
    dbc4: e58db020     	str	r11, [sp, #0x20]
    dbc8: e58dc010     	str	r12, [sp, #0x10]
    dbcc: e58de014     	str	lr, [sp, #0x14]
    dbd0: e58de018     	str	lr, [sp, #0x18]
    dbd4: e58de01c     	str	lr, [sp, #0x1c]
    dbd8: ebfffda6     	bl	0xd278 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x968
    dbdc: e59f16b4     	ldr	r1, [pc, #0x6b4]        @ 0xe298 <.text+0xd8c>
    dbe0: e1a00005     	mov	r0, r5
    dbe4: e3a0202c     	mov	r2, #44
    dbe8: e59da008     	ldr	r10, [sp, #0x8]
    dbec: e08f1001     	add	r1, pc, r1
    dbf0: ebfffddf     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x884
    dbf4: e1a0000a     	mov	r0, r10
    dbf8: e1a01005     	mov	r1, r5
    dbfc: ebfffd2e     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0xb48
    dc00: e59d000c     	ldr	r0, [sp, #0xc]
    dc04: e5903000     	ldr	r3, [r0]
    dc08: e3530000     	cmp	r3, #0
    dc0c: 0a00008f     	beq	0xde50 <.text+0x944>    @ imm = #0x23c
    dc10: e3730001     	cmn	r3, #1
    dc14: 0a000006     	beq	0xdc34 <.text+0x728>    @ imm = #0x18
    dc18: e1902f9f     	ldrex	r2, [r0]
    dc1c: e2422001     	sub	r2, r2, #1
    dc20: e1801f92     	strex	r1, r2, [r0]
    dc24: e3310000     	teq	r1, #0
    dc28: 1afffffa     	bne	0xdc18 <.text+0x70c>    @ imm = #-0x18
    dc2c: e3520000     	cmp	r2, #0
    dc30: 0a000085     	beq	0xde4c <.text+0x940>    @ imm = #0x214
    dc34: e59d0008     	ldr	r0, [sp, #0x8]
    dc38: e5d0b014     	ldrb	r11, [r0, #0x14]
    dc3c: e35b0000     	cmp	r11, #0
    dc40: 1a000089     	bne	0xde6c <.text+0x960>    @ imm = #0x224
    dc44: e1a00004     	mov	r0, r4
    dc48: ebfffe14     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0x7b0
    dc4c: e59f0648     	ldr	r0, [pc, #0x648]        @ 0xe29c <.text+0xd90>
    dc50: e3a01000     	mov	r1, #0
    dc54: e1a02001     	mov	r2, r1
    dc58: e1a03001     	mov	r3, r1
    dc5c: e797a000     	ldr	r10, [r7, r0]
    dc60: e59a0000     	ldr	r0, [r10]
    dc64: ebfffdfe     	bl	0xd464 <_ZN7QObject10disconnectEPKS_PKcS1_S3_@plt> @ imm = #-0x808
    dc68: e59fc630     	ldr	r12, [pc, #0x630]       @ 0xe2a0 <.text+0xd94>
    dc6c: e1a00004     	mov	r0, r4
    dc70: e1a01006     	mov	r1, r6
    dc74: e3a03000     	mov	r3, #0
    dc78: e08fb00c     	add	r11, pc, r12
    dc7c: e3a02002     	mov	r2, #2
    dc80: e58db020     	str	r11, [sp, #0x20]
    dc84: e58d2010     	str	r2, [sp, #0x10]
    dc88: e58d3014     	str	r3, [sp, #0x14]
    dc8c: e58d3018     	str	r3, [sp, #0x18]
    dc90: e58d301c     	str	r3, [sp, #0x1c]
    dc94: ebfffd77     	bl	0xd278 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0xa24
    dc98: e59f1604     	ldr	r1, [pc, #0x604]        @ 0xe2a4 <.text+0xd98>
    dc9c: e1a00005     	mov	r0, r5
    dca0: e3a0201a     	mov	r2, #26
    dca4: e59db008     	ldr	r11, [sp, #0x8]
    dca8: e08f1001     	add	r1, pc, r1
    dcac: ebfffdb0     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x940
    dcb0: e1a0000b     	mov	r0, r11
    dcb4: e1a01005     	mov	r1, r5
    dcb8: ebfffcff     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0xc04
    dcbc: e59d000c     	ldr	r0, [sp, #0xc]
    dcc0: e590e000     	ldr	lr, [r0]
    dcc4: e35e0000     	cmp	lr, #0
    dcc8: 1a00006a     	bne	0xde78 <.text+0x96c>    @ imm = #0x1a8
    dccc: e3a01002     	mov	r1, #2
    dcd0: e3a02004     	mov	r2, #4
    dcd4: ebfffd4f     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xac4
    dcd8: e59d0008     	ldr	r0, [sp, #0x8]
    dcdc: e5d02014     	ldrb	r2, [r0, #0x14]
    dce0: e3520000     	cmp	r2, #0
    dce4: 1a000087     	bne	0xdf08 <.text+0x9fc>    @ imm = #0x21c
    dce8: e1a00004     	mov	r0, r4
    dcec: ebfffdeb     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0x854
    dcf0: e1a00009     	mov	r0, r9
    dcf4: e59f95ac     	ldr	r9, [pc, #0x5ac]        @ 0xe2a8 <.text+0xd9c>
    dcf8: e08f1009     	add	r1, pc, r9
    dcfc: ebfffd2d     	bl	0xd1b8 <dlsym@plt>      @ imm = #-0xb4c
    dd00: e59f35a4     	ldr	r3, [pc, #0x5a4]        @ 0xe2ac <.text+0xda0>
    dd04: e7977003     	ldr	r7, [r7, r3]
    dd08: e5870000     	str	r0, [r7]
    dd0c: ebfffdfb     	bl	0xd500 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt+0xc> @ imm = #-0x814
    dd10: e250b000     	subs	r11, r0, #0
    dd14: 0a0000e2     	beq	0xe0a4 <.text+0xb98>    @ imm = #0x388
    dd18: e28d9004     	add	r9, sp, #4
    dd1c: e59f358c     	ldr	r3, [pc, #0x58c]        @ 0xe2b0 <.text+0xda4>
    dd20: e1a01006     	mov	r1, r6
    dd24: e3a0c000     	mov	r12, #0
    dd28: e1a00009     	mov	r0, r9
    dd2c: e08fe003     	add	lr, pc, r3
    dd30: e3a06002     	mov	r6, #2
    dd34: e58de020     	str	lr, [sp, #0x20]
    dd38: e58d6010     	str	r6, [sp, #0x10]
    dd3c: e58dc014     	str	r12, [sp, #0x14]
    dd40: e58dc018     	str	r12, [sp, #0x18]
    dd44: e58dc01c     	str	r12, [sp, #0x1c]
    dd48: ebfffd4a     	bl	0xd278 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0xad8
    dd4c: e59f1560     	ldr	r1, [pc, #0x560]        @ 0xe2b4 <.text+0xda8>
    dd50: e1a00004     	mov	r0, r4
    dd54: e3a02025     	mov	r2, #37
    dd58: e59d6004     	ldr	r6, [sp, #0x4]
    dd5c: e08f1001     	add	r1, pc, r1
    dd60: ebfffd83     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x9f4
    dd64: e1a00006     	mov	r0, r6
    dd68: e1a01004     	mov	r1, r4
    dd6c: ebfffcd2     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0xcb8
    dd70: e59d0008     	ldr	r0, [sp, #0x8]
    dd74: e5904000     	ldr	r4, [r0]
    dd78: e3540000     	cmp	r4, #0
    dd7c: 1a000056     	bne	0xdedc <.text+0x9d0>    @ imm = #0x158
    dd80: e3a01002     	mov	r1, #2
    dd84: e3a02004     	mov	r2, #4
    dd88: ebfffd22     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xb78
    dd8c: e59d6004     	ldr	r6, [sp, #0x4]
    dd90: e5d60014     	ldrb	r0, [r6, #0x14]
    dd94: e3500000     	cmp	r0, #0
    dd98: 1a00005d     	bne	0xdf14 <.text+0xa08>    @ imm = #0x174
    dd9c: e1a0000b     	mov	r0, r11
    dda0: ebfffd16     	bl	0xd200 <strlen@plt>     @ imm = #-0xba8
    dda4: e1a0100b     	mov	r1, r11
    dda8: e1a02000     	mov	r2, r0
    ddac: e1a00005     	mov	r0, r5
    ddb0: ebfffd6f     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0xa44
    ddb4: e1a00006     	mov	r0, r6
    ddb8: e1a01005     	mov	r1, r5
    ddbc: ebfffcbe     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0xd08
    ddc0: e59d000c     	ldr	r0, [sp, #0xc]
    ddc4: e590b000     	ldr	r11, [r0]
    ddc8: e35b0000     	cmp	r11, #0
    ddcc: 1a000037     	bne	0xdeb0 <.text+0x9a4>    @ imm = #0xdc
    ddd0: e3a01002     	mov	r1, #2
    ddd4: e3a02004     	mov	r2, #4
    ddd8: ebfffd0e     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xbc8
    dddc: e59d0004     	ldr	r0, [sp, #0x4]
    dde0: e5d02014     	ldrb	r2, [r0, #0x14]
    dde4: e3520000     	cmp	r2, #0
    dde8: 1a00004e     	bne	0xdf28 <.text+0xa1c>    @ imm = #0x138
    ddec: e1a00009     	mov	r0, r9
    ddf0: ebfffdaa     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0x958
    ddf4: e5977000     	ldr	r7, [r7]
    ddf8: e3570000     	cmp	r7, #0
    ddfc: 0a000001     	beq	0xde08 <.text+0x8fc>    @ imm = #0x4
    de00: e59a0000     	ldr	r0, [r10]
    de04: e12fff37     	blx	r7
    de08: e59d9024     	ldr	r9, [sp, #0x24]
    de0c: e5988000     	ldr	r8, [r8]
    de10: e1590008     	cmp	r9, r8
    de14: 1a0000fe     	bne	0xe214 <.text+0xd08>    @ imm = #0x3f8
    de18: e28dd02c     	add	sp, sp, #44
    de1c: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
    de20: e37e0001     	cmn	lr, #1
    de24: 0affff54     	beq	0xdb7c <.text+0x670>    @ imm = #-0x2b0
    de28: e1903f9f     	ldrex	r3, [r0]
    de2c: e2433001     	sub	r3, r3, #1
    de30: e1802f93     	strex	r2, r3, [r0]
    de34: e3320000     	teq	r2, #0
    de38: 1afffffa     	bne	0xde28 <.text+0x91c>    @ imm = #-0x18
    de3c: e3530000     	cmp	r3, #0
    de40: 1affff4d     	bne	0xdb7c <.text+0x670>    @ imm = #-0x2cc
    de44: e59d000c     	ldr	r0, [sp, #0xc]
    de48: eaffff48     	b	0xdb70 <.text+0x664>    @ imm = #-0x2e0
    de4c: e59d000c     	ldr	r0, [sp, #0xc]
    de50: e3a01002     	mov	r1, #2
    de54: e3a02004     	mov	r2, #4
    de58: ebfffcee     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xc48
    de5c: e59d0008     	ldr	r0, [sp, #0x8]
    de60: e5d0b014     	ldrb	r11, [r0, #0x14]
    de64: e35b0000     	cmp	r11, #0
    de68: 0affff75     	beq	0xdc44 <.text+0x738>    @ imm = #-0x22c
    de6c: e3a01020     	mov	r1, #32
    de70: ebfffca9     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0xd5c
    de74: eaffff72     	b	0xdc44 <.text+0x738>    @ imm = #-0x238
    de78: e37e0001     	cmn	lr, #1
    de7c: 0affff95     	beq	0xdcd8 <.text+0x7cc>    @ imm = #-0x1ac
    de80: e190cf9f     	ldrex	r12, [r0]
    de84: e24cc001     	sub	r12, r12, #1
    de88: e1801f9c     	strex	r1, r12, [r0]
    de8c: e3310000     	teq	r1, #0
    de90: 1afffffa     	bne	0xde80 <.text+0x974>    @ imm = #-0x18
    de94: e35c0000     	cmp	r12, #0
    de98: 1affff8e     	bne	0xdcd8 <.text+0x7cc>    @ imm = #-0x1c8
    de9c: e59d000c     	ldr	r0, [sp, #0xc]
    dea0: eaffff89     	b	0xdccc <.text+0x7c0>    @ imm = #-0x1dc
    dea4: e3a01020     	mov	r1, #32
    dea8: ebfffc9b     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0xd94
    deac: eaffff36     	b	0xdb8c <.text+0x680>    @ imm = #-0x328
    deb0: e37b0001     	cmn	r11, #1
    deb4: 0affffc8     	beq	0xdddc <.text+0x8d0>    @ imm = #-0xe0
    deb8: e1905f9f     	ldrex	r5, [r0]
    debc: e2455001     	sub	r5, r5, #1
    dec0: e1801f95     	strex	r1, r5, [r0]
    dec4: e3310000     	teq	r1, #0
    dec8: 1afffffa     	bne	0xdeb8 <.text+0x9ac>    @ imm = #-0x18
    decc: e3550000     	cmp	r5, #0
    ded0: 1affffc1     	bne	0xdddc <.text+0x8d0>    @ imm = #-0xfc
    ded4: e59d000c     	ldr	r0, [sp, #0xc]
    ded8: eaffffbc     	b	0xddd0 <.text+0x8c4>    @ imm = #-0x110
    dedc: e3740001     	cmn	r4, #1
    dee0: 0affffa9     	beq	0xdd8c <.text+0x880>    @ imm = #-0x15c
    dee4: e1903f9f     	ldrex	r3, [r0]
    dee8: e2433001     	sub	r3, r3, #1
    deec: e1802f93     	strex	r2, r3, [r0]
    def0: e3320000     	teq	r2, #0
    def4: 1afffffa     	bne	0xdee4 <.text+0x9d8>    @ imm = #-0x18
    def8: e3530000     	cmp	r3, #0
    defc: 1affffa2     	bne	0xdd8c <.text+0x880>    @ imm = #-0x178
    df00: e59d0008     	ldr	r0, [sp, #0x8]
    df04: eaffff9d     	b	0xdd80 <.text+0x874>    @ imm = #-0x18c
    df08: e3a01020     	mov	r1, #32
    df0c: ebfffc82     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0xdf8
    df10: eaffff74     	b	0xdce8 <.text+0x7dc>    @ imm = #-0x230
    df14: e1a00006     	mov	r0, r6
    df18: e3a01020     	mov	r1, #32
    df1c: ebfffc7e     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0xe08
    df20: e59d6004     	ldr	r6, [sp, #0x4]
    df24: eaffff9c     	b	0xdd9c <.text+0x890>    @ imm = #-0x190
    df28: e3a01020     	mov	r1, #32
    df2c: ebfffc7a     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0xe18
    df30: eaffffad     	b	0xddec <.text+0x8e0>    @ imm = #-0x14c
    df34: e58d9014     	str	r9, [sp, #0x14]
    df38: e1a00004     	mov	r0, r4
    df3c: e58d9018     	str	r9, [sp, #0x18]
    df40: e1a01006     	mov	r1, r6
    df44: e58d901c     	str	r9, [sp, #0x1c]
    df48: e3a0c002     	mov	r12, #2
    df4c: e59fa364     	ldr	r10, [pc, #0x364]       @ 0xe2b8 <.text+0xdac>
    df50: e59f9364     	ldr	r9, [pc, #0x364]        @ 0xe2bc <.text+0xdb0>
    df54: e08fe00a     	add	lr, pc, r10
    df58: e58dc010     	str	r12, [sp, #0x10]
    df5c: e58de020     	str	lr, [sp, #0x20]
    df60: ebfffcc4     	bl	0xd278 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0xcf0
    df64: e1a00005     	mov	r0, r5
    df68: e08f1009     	add	r1, pc, r9
    df6c: e3a02033     	mov	r2, #51
    df70: e59db008     	ldr	r11, [sp, #0x8]
    df74: ebfffcfe     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0xc08
    df78: e1a0000b     	mov	r0, r11
    df7c: e1a01005     	mov	r1, r5
    df80: ebfffc4d     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0xecc
    df84: e59d000c     	ldr	r0, [sp, #0xc]
    df88: e5901000     	ldr	r1, [r0]
    df8c: e3510000     	cmp	r1, #0
    df90: 1a000065     	bne	0xe12c <.text+0xc20>    @ imm = #0x194
    df94: e3a01002     	mov	r1, #2
    df98: e3a02004     	mov	r2, #4
    df9c: ebfffc9d     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xd8c
    dfa0: e59d0008     	ldr	r0, [sp, #0x8]
    dfa4: e5d02014     	ldrb	r2, [r0, #0x14]
    dfa8: e3520000     	cmp	r2, #0
    dfac: 1a00008a     	bne	0xe1dc <.text+0xcd0>    @ imm = #0x228
    dfb0: e1a00004     	mov	r0, r4
    dfb4: ebfffd39     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0xb1c
    dfb8: ebfffd50     	bl	0xd500 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt+0xc> @ imm = #-0xac0
    dfbc: e2507000     	subs	r7, r0, #0
    dfc0: 0affff90     	beq	0xde08 <.text+0x8fc>    @ imm = #-0x1c0
    dfc4: e59f02f4     	ldr	r0, [pc, #0x2f4]        @ 0xe2c0 <.text+0xdb4>
    dfc8: e28d9004     	add	r9, sp, #4
    dfcc: e1a01006     	mov	r1, r6
    dfd0: e3a0e000     	mov	lr, #0
    dfd4: e08fa000     	add	r10, pc, r0
    dfd8: e1a00009     	mov	r0, r9
    dfdc: e3a06002     	mov	r6, #2
    dfe0: e58da020     	str	r10, [sp, #0x20]
    dfe4: e58d6010     	str	r6, [sp, #0x10]
    dfe8: e58de014     	str	lr, [sp, #0x14]
    dfec: e58de018     	str	lr, [sp, #0x18]
    dff0: e58de01c     	str	lr, [sp, #0x1c]
    dff4: ebfffc9f     	bl	0xd278 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0xd84
    dff8: e59fc2c4     	ldr	r12, [pc, #0x2c4]       @ 0xe2c4 <.text+0xdb8>
    dffc: e1a00004     	mov	r0, r4
    e000: e3a02031     	mov	r2, #49
    e004: e59db004     	ldr	r11, [sp, #0x4]
    e008: e08f100c     	add	r1, pc, r12
    e00c: ebfffcd8     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0xca0
    e010: e1a0000b     	mov	r0, r11
    e014: e1a01004     	mov	r1, r4
    e018: ebfffc27     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0xf64
    e01c: e59d0008     	ldr	r0, [sp, #0x8]
    e020: e5904000     	ldr	r4, [r0]
    e024: e3540000     	cmp	r4, #0
    e028: 1a000060     	bne	0xe1b0 <.text+0xca4>    @ imm = #0x180
    e02c: e3a01002     	mov	r1, #2
    e030: e3a02004     	mov	r2, #4
    e034: ebfffc77     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xe24
    e038: e59da004     	ldr	r10, [sp, #0x4]
    e03c: e5da1014     	ldrb	r1, [r10, #0x14]
    e040: e3510000     	cmp	r1, #0
    e044: 1a00006a     	bne	0xe1f4 <.text+0xce8>    @ imm = #0x1a8
    e048: e1a00007     	mov	r0, r7
    e04c: ebfffc6b     	bl	0xd200 <strlen@plt>     @ imm = #-0xe54
    e050: e1a01007     	mov	r1, r7
    e054: e1a02000     	mov	r2, r0
    e058: e1a00005     	mov	r0, r5
    e05c: ebfffcc4     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0xcf0
    e060: e1a0000a     	mov	r0, r10
    e064: e1a01005     	mov	r1, r5
    e068: ebfffc13     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0xfb4
    e06c: e59d000c     	ldr	r0, [sp, #0xc]
    e070: e5905000     	ldr	r5, [r0]
    e074: e3550000     	cmp	r5, #0
    e078: 1a000041     	bne	0xe184 <.text+0xc78>    @ imm = #0x104
    e07c: e3a01002     	mov	r1, #2
    e080: e3a02004     	mov	r2, #4
    e084: ebfffc63     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xe74
    e088: e59d0004     	ldr	r0, [sp, #0x4]
    e08c: e5d02014     	ldrb	r2, [r0, #0x14]
    e090: e3520000     	cmp	r2, #0
    e094: 1a00005b     	bne	0xe208 <.text+0xcfc>    @ imm = #0x16c
    e098: e1a00009     	mov	r0, r9
    e09c: ebfffcff     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0xc04
    e0a0: eaffff58     	b	0xde08 <.text+0x8fc>    @ imm = #-0x2a0
    e0a4: e59f021c     	ldr	r0, [pc, #0x21c]        @ 0xe2c8 <.text+0xdbc>
    e0a8: e1a01006     	mov	r1, r6
    e0ac: e58db014     	str	r11, [sp, #0x14]
    e0b0: e3a06002     	mov	r6, #2
    e0b4: e08fe000     	add	lr, pc, r0
    e0b8: e1a00004     	mov	r0, r4
    e0bc: e58db018     	str	r11, [sp, #0x18]
    e0c0: e58db01c     	str	r11, [sp, #0x1c]
    e0c4: e58de020     	str	lr, [sp, #0x20]
    e0c8: e58d6010     	str	r6, [sp, #0x10]
    e0cc: ebfffc69     	bl	0xd278 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0xe5c
    e0d0: e59f11f4     	ldr	r1, [pc, #0x1f4]        @ 0xe2cc <.text+0xdc0>
    e0d4: e1a00005     	mov	r0, r5
    e0d8: e3a02018     	mov	r2, #24
    e0dc: e59d9008     	ldr	r9, [sp, #0x8]
    e0e0: e08f1001     	add	r1, pc, r1
    e0e4: ebfffca2     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0xd78
    e0e8: e1a00009     	mov	r0, r9
    e0ec: e1a01005     	mov	r1, r5
    e0f0: ebfffbf1     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0x103c
    e0f4: e59d000c     	ldr	r0, [sp, #0xc]
    e0f8: e5905000     	ldr	r5, [r0]
    e0fc: e3550000     	cmp	r5, #0
    e100: 1a000014     	bne	0xe158 <.text+0xc4c>    @ imm = #0x50
    e104: e3a01002     	mov	r1, #2
    e108: e3a02004     	mov	r2, #4
    e10c: ebfffc41     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0xefc
    e110: e59d0008     	ldr	r0, [sp, #0x8]
    e114: e5d02014     	ldrb	r2, [r0, #0x14]
    e118: e3520000     	cmp	r2, #0
    e11c: 1a000031     	bne	0xe1e8 <.text+0xcdc>    @ imm = #0xc4
    e120: e1a00004     	mov	r0, r4
    e124: ebfffcdd     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0xc8c
    e128: eaffff31     	b	0xddf4 <.text+0x8e8>    @ imm = #-0x33c
    e12c: e3710001     	cmn	r1, #1
    e130: 0affff9a     	beq	0xdfa0 <.text+0xa94>    @ imm = #-0x198
    e134: e1903f9f     	ldrex	r3, [r0]
    e138: e2433001     	sub	r3, r3, #1
    e13c: e1802f93     	strex	r2, r3, [r0]
    e140: e3320000     	teq	r2, #0
    e144: 1afffffa     	bne	0xe134 <.text+0xc28>    @ imm = #-0x18
    e148: e3530000     	cmp	r3, #0
    e14c: 1affff93     	bne	0xdfa0 <.text+0xa94>    @ imm = #-0x1b4
    e150: e59d000c     	ldr	r0, [sp, #0xc]
    e154: eaffff8e     	b	0xdf94 <.text+0xa88>    @ imm = #-0x1c8
    e158: e3750001     	cmn	r5, #1
    e15c: 0affffeb     	beq	0xe110 <.text+0xc04>    @ imm = #-0x54
    e160: e190cf9f     	ldrex	r12, [r0]
    e164: e24cc001     	sub	r12, r12, #1
    e168: e1802f9c     	strex	r2, r12, [r0]
    e16c: e3320000     	teq	r2, #0
    e170: 1afffffa     	bne	0xe160 <.text+0xc54>    @ imm = #-0x18
    e174: e35c0000     	cmp	r12, #0
    e178: 1affffe4     	bne	0xe110 <.text+0xc04>    @ imm = #-0x70
    e17c: e59d000c     	ldr	r0, [sp, #0xc]
    e180: eaffffdf     	b	0xe104 <.text+0xbf8>    @ imm = #-0x84
    e184: e3750001     	cmn	r5, #1
    e188: 0affffbe     	beq	0xe088 <.text+0xb7c>    @ imm = #-0x108
    e18c: e1907f9f     	ldrex	r7, [r0]
    e190: e2477001     	sub	r7, r7, #1
    e194: e1802f97     	strex	r2, r7, [r0]
    e198: e3320000     	teq	r2, #0
    e19c: 1afffffa     	bne	0xe18c <.text+0xc80>    @ imm = #-0x18
    e1a0: e3570000     	cmp	r7, #0
    e1a4: 1affffb7     	bne	0xe088 <.text+0xb7c>    @ imm = #-0x124
    e1a8: e59d000c     	ldr	r0, [sp, #0xc]
    e1ac: eaffffb2     	b	0xe07c <.text+0xb70>    @ imm = #-0x138
    e1b0: e3740001     	cmn	r4, #1
    e1b4: 0affff9f     	beq	0xe038 <.text+0xb2c>    @ imm = #-0x184
    e1b8: e1903f9f     	ldrex	r3, [r0]
    e1bc: e2433001     	sub	r3, r3, #1
    e1c0: e1801f93     	strex	r1, r3, [r0]
    e1c4: e3310000     	teq	r1, #0
    e1c8: 1afffffa     	bne	0xe1b8 <.text+0xcac>    @ imm = #-0x18
    e1cc: e3530000     	cmp	r3, #0
    e1d0: 1affff98     	bne	0xe038 <.text+0xb2c>    @ imm = #-0x1a0
    e1d4: e59d0008     	ldr	r0, [sp, #0x8]
    e1d8: eaffff93     	b	0xe02c <.text+0xb20>    @ imm = #-0x1b4
    e1dc: e3a01020     	mov	r1, #32
    e1e0: ebfffbcd     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x10cc
    e1e4: eaffff71     	b	0xdfb0 <.text+0xaa4>    @ imm = #-0x23c
    e1e8: e3a01020     	mov	r1, #32
    e1ec: ebfffbca     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x10d8
    e1f0: eaffffca     	b	0xe120 <.text+0xc14>    @ imm = #-0xd8
    e1f4: e1a0000a     	mov	r0, r10
    e1f8: e3a01020     	mov	r1, #32
    e1fc: ebfffbc6     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x10e8
    e200: e59da004     	ldr	r10, [sp, #0x4]
    e204: eaffff8f     	b	0xe048 <.text+0xb3c>    @ imm = #-0x1c4
    e208: e3a01020     	mov	r1, #32
    e20c: ebfffbc2     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x10f8
    e210: eaffffa0     	b	0xe098 <.text+0xb8c>    @ imm = #-0x180
    e214: ebfffbb7     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x1124
    e218: e1a00005     	mov	r0, r5
    e21c: eb000183     	bl	0xe830 <_ZN7QStringD2Ev> @ imm = #0x60c
    e220: e1a00004     	mov	r0, r4
    e224: ebfffc9d     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0xd8c
    e228: ebfffc15     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0xfac
    e22c: eafffff9     	b	0xe218 <.text+0xd0c>    @ imm = #-0x1c
    e230: eafffffa     	b	0xe220 <.text+0xd14>    @ imm = #-0x18
    e234: e1a00004     	mov	r0, r4
    e238: eb00017c     	bl	0xe830 <_ZN7QStringD2Ev> @ imm = #0x5f0
    e23c: e1a00009     	mov	r0, r9
    e240: ebfffc96     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0xda8
    e244: ebfffc0e     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0xfc8
    e248: eafffffb     	b	0xe23c <.text+0xd30>    @ imm = #-0x14
    e24c: e1a00005     	mov	r0, r5
    e250: eb000176     	bl	0xe830 <_ZN7QStringD2Ev> @ imm = #0x5d8
    e254: eafffff8     	b	0xe23c <.text+0xd30>    @ imm = #-0x20
    e258: eafffff0     	b	0xe220 <.text+0xd14>    @ imm = #-0x40
    e25c: eafffff4     	b	0xe234 <.text+0xd28>    @ imm = #-0x30
    e260: eafffff9     	b	0xe24c <.text+0xd40>    @ imm = #-0x1c
    e264: eafffff4     	b	0xe23c <.text+0xd30>    @ imm = #-0x30
    e268: eaffffea     	b	0xe218 <.text+0xd0c>    @ imm = #-0x58
    e26c: eaffffeb     	b	0xe220 <.text+0xd14>    @ imm = #-0x54
    e270: eaffffe8     	b	0xe218 <.text+0xd0c>    @ imm = #-0x60
    e274: eaffffe9     	b	0xe220 <.text+0xd14>    @ imm = #-0x5c
    e278: eaffffe8     	b	0xe220 <.text+0xd14>    @ imm = #-0x60
    e27c: eaffffe5     	b	0xe218 <.text+0xd0c>    @ imm = #-0x6c
    e280: 0000ab70     	andeq	r10, r0, r0, ror r11
    e284: 0000028c     	andeq	r0, r0, r12, lsl #5
    e288: 000079f4     	strdeq	r7, r8, [r0], -r4
    e28c: 000079bc     	strheq	r7, [r0], -r12
    e290: 00007984     	andeq	r7, r0, r4, lsl #19
    e294: 00007944     	andeq	r7, r0, r4, asr #18
    e298: 000079c4     	andeq	r7, r0, r4, asr #19
    e29c: 00000228     	andeq	r0, r0, r8, lsr #4
    e2a0: 00007888     	andeq	r7, r0, r8, lsl #17
    e2a4: 00007938     	andeq	r7, r0, r8, lsr r9
    e2a8: 00007904     	andeq	r7, r0, r4, lsl #18
    e2ac: 0000023c     	andeq	r0, r0, r12, lsr r2
    e2b0: 000077d4     	ldrdeq	r7, r8, [r0], -r4
    e2b4: 000078b4     	strheq	r7, [r0], -r4
    e2b8: 000075ac     	andeq	r7, r0, r12, lsr #11
    e2bc: 000075e0     	andeq	r7, r0, r0, ror #11
    e2c0: 0000752c     	andeq	r7, r0, r12, lsr #10
    e2c4: 00007574     	andeq	r7, r0, r4, ror r5
    e2c8: 0000744c     	andeq	r7, r0, r12, asr #8
    e2cc: 00007558     	andeq	r7, r0, r8, asr r5
    e2d0: e59f3544     	ldr	r3, [pc, #0x544]        @ 0xe81c <.text+0x1310>
    e2d4: e59fc544     	ldr	r12, [pc, #0x544]       @ 0xe820 <.text+0x1314>
    e2d8: e08f3003     	add	r3, pc, r3
    e2dc: e59f2540     	ldr	r2, [pc, #0x540]        @ 0xe824 <.text+0x1318>
    e2e0: e92d47f0     	push	{r4, r5, r6, r7, r8, r9, r10, lr}
    e2e4: e24dd018     	sub	sp, sp, #24
    e2e8: e793a00c     	ldr	r10, [r3, r12]
    e2ec: e1a09000     	mov	r9, r0
    e2f0: e59f0530     	ldr	r0, [pc, #0x530]        @ 0xe828 <.text+0x131c>
    e2f4: e1a06001     	mov	r6, r1
    e2f8: e3a01008     	mov	r1, #8
    e2fc: e59a4000     	ldr	r4, [r10]
    e300: e08f0000     	add	r0, pc, r0
    e304: e58d4014     	str	r4, [sp, #0x14]
    e308: e7935002     	ldr	r5, [r3, r2]
    e30c: e58d500c     	str	r5, [sp, #0xc]
    e310: ebfffc38     	bl	0xd3f8 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xf20
    e314: e59d800c     	ldr	r8, [sp, #0xc]
    e318: e58d0010     	str	r0, [sp, #0x10]
    e31c: e5981000     	ldr	r1, [r8]
    e320: e3510001     	cmp	r1, #1
    e324: 9a000003     	bls	0xe338 <.text+0xe2c>    @ imm = #0xc
    e328: e28d000c     	add	r0, sp, #12
    e32c: e28d5010     	add	r5, sp, #16
    e330: eb000202     	bl	0xeb40 <_ZN4QMapI7QStringjE13detach_helperEv> @ imm = #0x808
    e334: e59d800c     	ldr	r8, [sp, #0xc]
    e338: e598400c     	ldr	r4, [r8, #0xc]
    e33c: e3540000     	cmp	r4, #0
    e340: 0a00010f     	beq	0xe784 <.text+0x1278>   @ imm = #0x43c
    e344: e28d5010     	add	r5, sp, #16
    e348: e3a08000     	mov	r8, #0
    e34c: ea000000     	b	0xe354 <.text+0xe48>    @ imm = #0x0
    e350: e1a0400e     	mov	r4, lr
    e354: e284000c     	add	r0, r4, #12
    e358: e1a01005     	mov	r1, r5
    e35c: ebfffc28     	bl	0xd404 <_ZltRK7QStringS1_@plt> @ imm = #-0xf60
    e360: e3500000     	cmp	r0, #0
    e364: 0594e004     	ldreq	lr, [r4, #0x4]
    e368: 01a08004     	moveq	r8, r4
    e36c: 1594e008     	ldrne	lr, [r4, #0x8]
    e370: 03a07001     	moveq	r7, #1
    e374: 13a07000     	movne	r7, #0
    e378: e35e0000     	cmp	lr, #0
    e37c: 1afffff3     	bne	0xe350 <.text+0xe44>    @ imm = #-0x34
    e380: e3580000     	cmp	r8, #0
    e384: 0a00007d     	beq	0xe580 <.text+0x1074>   @ imm = #0x1f4
    e388: e1a00005     	mov	r0, r5
    e38c: e288100c     	add	r1, r8, #12
    e390: ebfffc1b     	bl	0xd404 <_ZltRK7QStringS1_@plt> @ imm = #-0xf94
    e394: e3500000     	cmp	r0, #0
    e398: 1a000078     	bne	0xe580 <.text+0x1074>   @ imm = #0x1e0
    e39c: e59d0010     	ldr	r0, [sp, #0x10]
    e3a0: e3a03002     	mov	r3, #2
    e3a4: e5883010     	str	r3, [r8, #0x10]
    e3a8: e5905000     	ldr	r5, [r0]
    e3ac: e3550000     	cmp	r5, #0
    e3b0: 1a00008e     	bne	0xe5f0 <.text+0x10e4>   @ imm = #0x238
    e3b4: e3a01002     	mov	r1, #2
    e3b8: e3a02004     	mov	r2, #4
    e3bc: ebfffb95     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x11ac
    e3c0: e59f0464     	ldr	r0, [pc, #0x464]        @ 0xe82c <.text+0x1320>
    e3c4: e3a01005     	mov	r1, #5
    e3c8: e08f0000     	add	r0, pc, r0
    e3cc: ebfffc09     	bl	0xd3f8 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0xfdc
    e3d0: e59d800c     	ldr	r8, [sp, #0xc]
    e3d4: e58d0010     	str	r0, [sp, #0x10]
    e3d8: e5984000     	ldr	r4, [r8]
    e3dc: e3540001     	cmp	r4, #1
    e3e0: 9a000003     	bls	0xe3f4 <.text+0xee8>    @ imm = #0xc
    e3e4: e28d000c     	add	r0, sp, #12
    e3e8: e28d5010     	add	r5, sp, #16
    e3ec: eb0001d3     	bl	0xeb40 <_ZN4QMapI7QStringjE13detach_helperEv> @ imm = #0x74c
    e3f0: e59d800c     	ldr	r8, [sp, #0xc]
    e3f4: e598400c     	ldr	r4, [r8, #0xc]
    e3f8: e3540000     	cmp	r4, #0
    e3fc: 0a0000dd     	beq	0xe778 <.text+0x126c>   @ imm = #0x374
    e400: e28d5010     	add	r5, sp, #16
    e404: e3a08000     	mov	r8, #0
    e408: ea000000     	b	0xe410 <.text+0xf04>    @ imm = #0x0
    e40c: e1a0400e     	mov	r4, lr
    e410: e284000c     	add	r0, r4, #12
    e414: e1a01005     	mov	r1, r5
    e418: ebfffbf9     	bl	0xd404 <_ZltRK7QStringS1_@plt> @ imm = #-0x101c
    e41c: e3500000     	cmp	r0, #0
    e420: 0594e004     	ldreq	lr, [r4, #0x4]
    e424: 01a08004     	moveq	r8, r4
    e428: 1594e008     	ldrne	lr, [r4, #0x8]
    e42c: 03a07001     	moveq	r7, #1
    e430: 13a07000     	movne	r7, #0
    e434: e35e0000     	cmp	lr, #0
    e438: 1afffff3     	bne	0xe40c <.text+0xf00>    @ imm = #-0x34
    e43c: e3580000     	cmp	r8, #0
    e440: 0a00009a     	beq	0xe6b0 <.text+0x11a4>   @ imm = #0x268
    e444: e1a00005     	mov	r0, r5
    e448: e288100c     	add	r1, r8, #12
    e44c: ebfffbec     	bl	0xd404 <_ZltRK7QStringS1_@plt> @ imm = #-0x1050
    e450: e3500000     	cmp	r0, #0
    e454: 1a000095     	bne	0xe6b0 <.text+0x11a4>   @ imm = #0x254
    e458: e59d0010     	ldr	r0, [sp, #0x10]
    e45c: e3a02001     	mov	r2, #1
    e460: e5882010     	str	r2, [r8, #0x10]
    e464: e5903000     	ldr	r3, [r0]
    e468: e3530000     	cmp	r3, #0
    e46c: 1a0000ab     	bne	0xe720 <.text+0x1214>   @ imm = #0x2ac
    e470: e3a01002     	mov	r1, #2
    e474: e3a02004     	mov	r2, #4
    e478: ebfffb66     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1268
    e47c: e3590000     	cmp	r9, #0
    e480: da000074     	ble	0xe658 <.text+0x114c>   @ imm = #0x1d0
    e484: e3a05000     	mov	r5, #0
    e488: e28d7010     	add	r7, sp, #16
    e48c: e1a08005     	mov	r8, r5
    e490: ea00001e     	b	0xe510 <.text+0x1004>   @ imm = #0x78
    e494: e3a01002     	mov	r1, #2
    e498: e3a02004     	mov	r2, #4
    e49c: ebfffb5d     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x128c
    e4a0: e3540000     	cmp	r4, #0
    e4a4: 0a000016     	beq	0xe504 <.text+0xff8>    @ imm = #0x58
    e4a8: e5164004     	ldr	r4, [r6, #-0x4]
    e4ac: e3540000     	cmp	r4, #0
    e4b0: 0a000066     	beq	0xe650 <.text+0x1144>   @ imm = #0x198
    e4b4: e1a00004     	mov	r0, r4
    e4b8: ebfffb50     	bl	0xd200 <strlen@plt>     @ imm = #-0x12c0
    e4bc: e1a01000     	mov	r1, r0
    e4c0: e1a00004     	mov	r0, r4
    e4c4: ebfffbcb     	bl	0xd3f8 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x10d4
    e4c8: e58d0010     	str	r0, [sp, #0x10]
    e4cc: e1a01007     	mov	r1, r7
    e4d0: e59d000c     	ldr	r0, [sp, #0xc]
    e4d4: eb0000fa     	bl	0xe8c4 <_ZN7QStringD2Ev+0x94> @ imm = #0x3e8
    e4d8: e3500000     	cmp	r0, #0
    e4dc: 1590c010     	ldrne	r12, [r0, #0x10]
    e4e0: 01a0c000     	moveq	r12, r0
    e4e4: e59d0010     	ldr	r0, [sp, #0x10]
    e4e8: e188800c     	orr	r8, r8, r12
    e4ec: e5902000     	ldr	r2, [r0]
    e4f0: e3520000     	cmp	r2, #0
    e4f4: 1a000048     	bne	0xe61c <.text+0x1110>   @ imm = #0x120
    e4f8: e3a01002     	mov	r1, #2
    e4fc: e3a02004     	mov	r2, #4
    e500: ebfffb44     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x12f0
    e504: e2855001     	add	r5, r5, #1
    e508: e1550009     	cmp	r5, r9
    e50c: 0a000052     	beq	0xe65c <.text+0x1150>   @ imm = #0x148
    e510: e4964004     	ldr	r4, [r6], #4
    e514: e3540000     	cmp	r4, #0
    e518: 0a00004a     	beq	0xe648 <.text+0x113c>   @ imm = #0x128
    e51c: e1a00004     	mov	r0, r4
    e520: ebfffb36     	bl	0xd200 <strlen@plt>     @ imm = #-0x1328
    e524: e1a01000     	mov	r1, r0
    e528: e1a00004     	mov	r0, r4
    e52c: ebfffbb1     	bl	0xd3f8 <_ZN7QString16fromAscii_helperEPKci@plt> @ imm = #-0x113c
    e530: e58d0010     	str	r0, [sp, #0x10]
    e534: e1a01007     	mov	r1, r7
    e538: e59d000c     	ldr	r0, [sp, #0xc]
    e53c: eb0000e0     	bl	0xe8c4 <_ZN7QStringD2Ev+0x94> @ imm = #0x380
    e540: e1a04000     	mov	r4, r0
    e544: e59d0010     	ldr	r0, [sp, #0x10]
    e548: e5901000     	ldr	r1, [r0]
    e54c: e3510000     	cmp	r1, #0
    e550: 0affffcf     	beq	0xe494 <.text+0xf88>    @ imm = #-0xc4
    e554: e3710001     	cmn	r1, #1
    e558: 0affffd0     	beq	0xe4a0 <.text+0xf94>    @ imm = #-0xc0
    e55c: e190ef9f     	ldrex	lr, [r0]
    e560: e24ee001     	sub	lr, lr, #1
    e564: e1801f9e     	strex	r1, lr, [r0]
    e568: e3310000     	teq	r1, #0
    e56c: 1afffffa     	bne	0xe55c <.text+0x1050>   @ imm = #-0x18
    e570: e35e0000     	cmp	lr, #0
    e574: 1affffc9     	bne	0xe4a0 <.text+0xf94>    @ imm = #-0xdc
    e578: e59d0010     	ldr	r0, [sp, #0x10]
    e57c: eaffffc4     	b	0xe494 <.text+0xf88>    @ imm = #-0xf0
    e580: e59d800c     	ldr	r8, [sp, #0xc]
    e584: e58d7000     	str	r7, [sp]
    e588: e1a00008     	mov	r0, r8
    e58c: e1a03004     	mov	r3, r4
    e590: e3a01014     	mov	r1, #20
    e594: e3a02004     	mov	r2, #4
    e598: e28d5010     	add	r5, sp, #16
    e59c: ebfffb1a     	bl	0xd20c <_ZN12QMapDataBase10createNodeEiiP12QMapNodeBaseb@plt> @ imm = #-0x1398
    e5a0: e370000c     	cmn	r0, #12
    e5a4: 0a00000a     	beq	0xe5d4 <.text+0x10c8>   @ imm = #0x28
    e5a8: e59d3010     	ldr	r3, [sp, #0x10]
    e5ac: e593c000     	ldr	r12, [r3]
    e5b0: e580300c     	str	r3, [r0, #0xc]
    e5b4: e28c2001     	add	r2, r12, #1
    e5b8: e3520001     	cmp	r2, #1
    e5bc: 9a000004     	bls	0xe5d4 <.text+0x10c8>   @ imm = #0x10
    e5c0: e1932f9f     	ldrex	r2, [r3]
    e5c4: e2822001     	add	r2, r2, #1
    e5c8: e1831f92     	strex	r1, r2, [r3]
    e5cc: e3310000     	teq	r1, #0
    e5d0: 1afffffa     	bne	0xe5c0 <.text+0x10b4>   @ imm = #-0x18
    e5d4: e3700010     	cmn	r0, #16
    e5d8: 13a03002     	movne	r3, #2
    e5dc: 15803010     	strne	r3, [r0, #0x10]
    e5e0: e59d0010     	ldr	r0, [sp, #0x10]
    e5e4: e5905000     	ldr	r5, [r0]
    e5e8: e3550000     	cmp	r5, #0
    e5ec: 0affff70     	beq	0xe3b4 <.text+0xea8>    @ imm = #-0x240
    e5f0: e3750001     	cmn	r5, #1
    e5f4: 0affff71     	beq	0xe3c0 <.text+0xeb4>    @ imm = #-0x23c
    e5f8: e1901f9f     	ldrex	r1, [r0]
    e5fc: e2411001     	sub	r1, r1, #1
    e600: e1802f91     	strex	r2, r1, [r0]
    e604: e3320000     	teq	r2, #0
    e608: 1afffffa     	bne	0xe5f8 <.text+0x10ec>   @ imm = #-0x18
    e60c: e3510000     	cmp	r1, #0
    e610: 1affff6a     	bne	0xe3c0 <.text+0xeb4>    @ imm = #-0x258
    e614: e59d0010     	ldr	r0, [sp, #0x10]
    e618: eaffff65     	b	0xe3b4 <.text+0xea8>    @ imm = #-0x26c
    e61c: e3720001     	cmn	r2, #1
    e620: 0affffb7     	beq	0xe504 <.text+0xff8>    @ imm = #-0x124
    e624: e1903f9f     	ldrex	r3, [r0]
    e628: e2433001     	sub	r3, r3, #1
    e62c: e1802f93     	strex	r2, r3, [r0]
    e630: e3320000     	teq	r2, #0
    e634: 1afffffa     	bne	0xe624 <.text+0x1118>   @ imm = #-0x18
    e638: e3530000     	cmp	r3, #0
    e63c: 1affffb0     	bne	0xe504 <.text+0xff8>    @ imm = #-0x140
    e640: e59d0010     	ldr	r0, [sp, #0x10]
    e644: eaffffab     	b	0xe4f8 <.text+0xfec>    @ imm = #-0x154
    e648: e3e01000     	mvn	r1, #0
    e64c: eaffffb5     	b	0xe528 <.text+0x101c>   @ imm = #-0x12c
    e650: e3e01000     	mvn	r1, #0
    e654: eaffff99     	b	0xe4c0 <.text+0xfb4>    @ imm = #-0x19c
    e658: e3a08000     	mov	r8, #0
    e65c: e59d700c     	ldr	r7, [sp, #0xc]
    e660: e5979000     	ldr	r9, [r7]
    e664: e3590000     	cmp	r9, #0
    e668: 1a000037     	bne	0xe74c <.text+0x1240>   @ imm = #0xdc
    e66c: e597000c     	ldr	r0, [r7, #0xc]
    e670: e3500000     	cmp	r0, #0
    e674: 0a000004     	beq	0xe68c <.text+0x1180>   @ imm = #0x10
    e678: eb0000bc     	bl	0xe970 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv> @ imm = #0x2f0
    e67c: e1a00007     	mov	r0, r7
    e680: e597100c     	ldr	r1, [r7, #0xc]
    e684: e3a02004     	mov	r2, #4
    e688: ebfffb96     	bl	0xd4e8 <_ZN12QMapDataBase8freeTreeEP12QMapNodeBasei@plt> @ imm = #-0x11a8
    e68c: e1a00007     	mov	r0, r7
    e690: ebfffb16     	bl	0xd2f0 <_ZN12QMapDataBase8freeDataEPS_@plt> @ imm = #-0x13a8
    e694: e59d1014     	ldr	r1, [sp, #0x14]
    e698: e1a00008     	mov	r0, r8
    e69c: e59aa000     	ldr	r10, [r10]
    e6a0: e151000a     	cmp	r1, r10
    e6a4: 1a000039     	bne	0xe790 <.text+0x1284>   @ imm = #0xe4
    e6a8: e28dd018     	add	sp, sp, #24
    e6ac: e8bd87f0     	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
    e6b0: e59d800c     	ldr	r8, [sp, #0xc]
    e6b4: e58d7000     	str	r7, [sp]
    e6b8: e1a00008     	mov	r0, r8
    e6bc: e1a03004     	mov	r3, r4
    e6c0: e3a01014     	mov	r1, #20
    e6c4: e3a02004     	mov	r2, #4
    e6c8: e28d5010     	add	r5, sp, #16
    e6cc: ebffface     	bl	0xd20c <_ZN12QMapDataBase10createNodeEiiP12QMapNodeBaseb@plt> @ imm = #-0x14c8
    e6d0: e370000c     	cmn	r0, #12
    e6d4: 0a00000a     	beq	0xe704 <.text+0x11f8>   @ imm = #0x28
    e6d8: e59d3010     	ldr	r3, [sp, #0x10]
    e6dc: e5937000     	ldr	r7, [r3]
    e6e0: e580300c     	str	r3, [r0, #0xc]
    e6e4: e287c001     	add	r12, r7, #1
    e6e8: e35c0001     	cmp	r12, #1
    e6ec: 9a000004     	bls	0xe704 <.text+0x11f8>   @ imm = #0x10
    e6f0: e1932f9f     	ldrex	r2, [r3]
    e6f4: e2822001     	add	r2, r2, #1
    e6f8: e1831f92     	strex	r1, r2, [r3]
    e6fc: e3310000     	teq	r1, #0
    e700: 1afffffa     	bne	0xe6f0 <.text+0x11e4>   @ imm = #-0x18
    e704: e3700010     	cmn	r0, #16
    e708: 13a03001     	movne	r3, #1
    e70c: 15803010     	strne	r3, [r0, #0x10]
    e710: e59d0010     	ldr	r0, [sp, #0x10]
    e714: e5903000     	ldr	r3, [r0]
    e718: e3530000     	cmp	r3, #0
    e71c: 0affff53     	beq	0xe470 <.text+0xf64>    @ imm = #-0x2b4
    e720: e3730001     	cmn	r3, #1
    e724: 0affff54     	beq	0xe47c <.text+0xf70>    @ imm = #-0x2b0
    e728: e1905f9f     	ldrex	r5, [r0]
    e72c: e2455001     	sub	r5, r5, #1
    e730: e1802f95     	strex	r2, r5, [r0]
    e734: e3320000     	teq	r2, #0
    e738: 1afffffa     	bne	0xe728 <.text+0x121c>   @ imm = #-0x18
    e73c: e3550000     	cmp	r5, #0
    e740: 1affff4d     	bne	0xe47c <.text+0xf70>    @ imm = #-0x2cc
    e744: e59d0010     	ldr	r0, [sp, #0x10]
    e748: eaffff48     	b	0xe470 <.text+0xf64>    @ imm = #-0x2e0
    e74c: e3790001     	cmn	r9, #1
    e750: 0affffcf     	beq	0xe694 <.text+0x1188>   @ imm = #-0xc4
    e754: e1976f9f     	ldrex	r6, [r7]
    e758: e2466001     	sub	r6, r6, #1
    e75c: e1872f96     	strex	r2, r6, [r7]
    e760: e3320000     	teq	r2, #0
    e764: 1afffffa     	bne	0xe754 <.text+0x1248>   @ imm = #-0x18
    e768: e3560000     	cmp	r6, #0
    e76c: 1affffc8     	bne	0xe694 <.text+0x1188>   @ imm = #-0xe0
    e770: e59d700c     	ldr	r7, [sp, #0xc]
    e774: eaffffbc     	b	0xe66c <.text+0x1160>   @ imm = #-0x110
    e778: e2884008     	add	r4, r8, #8
    e77c: e3a07001     	mov	r7, #1
    e780: eaffffcb     	b	0xe6b4 <.text+0x11a8>   @ imm = #-0xd4
    e784: e2884008     	add	r4, r8, #8
    e788: e3a07001     	mov	r7, #1
    e78c: eaffff7c     	b	0xe584 <.text+0x1078>   @ imm = #-0x210
    e790: ebfffa58     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x16a0
    e794: e1a00005     	mov	r0, r5
    e798: eb000024     	bl	0xe830 <_ZN7QStringD2Ev> @ imm = #0x90
    e79c: e59d400c     	ldr	r4, [sp, #0xc]
    e7a0: e5940000     	ldr	r0, [r4]
    e7a4: e3500000     	cmp	r0, #0
    e7a8: 0a00000a     	beq	0xe7d8 <.text+0x12cc>   @ imm = #0x28
    e7ac: e3700001     	cmn	r0, #1
    e7b0: 0a000006     	beq	0xe7d0 <.text+0x12c4>   @ imm = #0x18
    e7b4: e1948f9f     	ldrex	r8, [r4]
    e7b8: e2488001     	sub	r8, r8, #1
    e7bc: e1842f98     	strex	r2, r8, [r4]
    e7c0: e3320000     	teq	r2, #0
    e7c4: 1afffffa     	bne	0xe7b4 <.text+0x12a8>   @ imm = #-0x18
    e7c8: e3580000     	cmp	r8, #0
    e7cc: 0a000000     	beq	0xe7d4 <.text+0x12c8>   @ imm = #0x0
    e7d0: ebfffaab     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x1554
    e7d4: e59d400c     	ldr	r4, [sp, #0xc]
    e7d8: e594000c     	ldr	r0, [r4, #0xc]
    e7dc: e3500000     	cmp	r0, #0
    e7e0: 0a000004     	beq	0xe7f8 <.text+0x12ec>   @ imm = #0x10
    e7e4: eb000061     	bl	0xe970 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv> @ imm = #0x184
    e7e8: e1a00004     	mov	r0, r4
    e7ec: e594100c     	ldr	r1, [r4, #0xc]
    e7f0: e3a02004     	mov	r2, #4
    e7f4: ebfffb3b     	bl	0xd4e8 <_ZN12QMapDataBase8freeTreeEP12QMapNodeBasei@plt> @ imm = #-0x1314
    e7f8: e1a00004     	mov	r0, r4
    e7fc: ebfffabb     	bl	0xd2f0 <_ZN12QMapDataBase8freeDataEPS_@plt> @ imm = #-0x1514
    e800: eafffff2     	b	0xe7d0 <.text+0x12c4>   @ imm = #-0x38
    e804: eaffffe4     	b	0xe79c <.text+0x1290>   @ imm = #-0x70
    e808: eaffffe1     	b	0xe794 <.text+0x1288>   @ imm = #-0x7c
    e80c: e1a00007     	mov	r0, r7
    e810: eb000006     	bl	0xe830 <_ZN7QStringD2Ev> @ imm = #0x18
    e814: eaffffe0     	b	0xe79c <.text+0x1290>   @ imm = #-0x80
    e818: eafffffb     	b	0xe80c <.text+0x1300>   @ imm = #-0x14
    e81c: 0000a390     	muleq	r0, r0, r3
    e820: 0000028c     	andeq	r0, r0, r12, lsl #5
    e824: 000001a4     	andeq	r0, r0, r4, lsr #3
    e828: 00007354     	andeq	r7, r0, r4, asr r3
    e82c: 00007298     	muleq	r0, r8, r2

0000e830 <_ZN7QStringD2Ev>:
    e830: e59f2084     	ldr	r2, [pc, #0x84]         @ 0xe8bc <_ZN7QStringD2Ev+0x8c>
    e834: e59f1084     	ldr	r1, [pc, #0x84]         @ 0xe8c0 <_ZN7QStringD2Ev+0x90>
    e838: e08f2002     	add	r2, pc, r2
    e83c: e92d4030     	push	{r4, r5, lr}
    e840: e1a04000     	mov	r4, r0
    e844: e5900000     	ldr	r0, [r0]
    e848: e24dd00c     	sub	sp, sp, #12
    e84c: e7925001     	ldr	r5, [r2, r1]
    e850: e5903000     	ldr	r3, [r0]
    e854: e595c000     	ldr	r12, [r5]
    e858: e3530000     	cmp	r3, #0
    e85c: e58dc004     	str	r12, [sp, #0x4]
    e860: 1a000009     	bne	0xe88c <_ZN7QStringD2Ev+0x5c> @ imm = #0x24
    e864: e3a01002     	mov	r1, #2
    e868: e3a02004     	mov	r2, #4
    e86c: ebfffa69     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x165c
    e870: e59d1004     	ldr	r1, [sp, #0x4]
    e874: e1a00004     	mov	r0, r4
    e878: e5954000     	ldr	r4, [r5]
    e87c: e1510004     	cmp	r1, r4
    e880: 1a00000c     	bne	0xe8b8 <_ZN7QStringD2Ev+0x88> @ imm = #0x30
    e884: e28dd00c     	add	sp, sp, #12
    e888: e8bd8030     	pop	{r4, r5, pc}
    e88c: e3730001     	cmn	r3, #1
    e890: 0afffff6     	beq	0xe870 <_ZN7QStringD2Ev+0x40> @ imm = #-0x28
    e894: e1902f9f     	ldrex	r2, [r0]
    e898: e2422001     	sub	r2, r2, #1
    e89c: e1801f92     	strex	r1, r2, [r0]
    e8a0: e3310000     	teq	r1, #0
    e8a4: 1afffffa     	bne	0xe894 <_ZN7QStringD2Ev+0x64> @ imm = #-0x18
    e8a8: e3520000     	cmp	r2, #0
    e8ac: 1affffef     	bne	0xe870 <_ZN7QStringD2Ev+0x40> @ imm = #-0x44
    e8b0: e5940000     	ldr	r0, [r4]
    e8b4: eaffffea     	b	0xe864 <_ZN7QStringD2Ev+0x34> @ imm = #-0x58
    e8b8: ebfffa0e     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x17c8
    e8bc: 00009e30     	andeq	r9, r0, r0, lsr lr
    e8c0: 0000028c     	andeq	r0, r0, r12, lsl #5
    e8c4: e59f309c     	ldr	r3, [pc, #0x9c]         @ 0xe968 <_ZN7QStringD2Ev+0x138>
    e8c8: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0xe96c <_ZN7QStringD2Ev+0x13c>
    e8cc: e08f3003     	add	r3, pc, r3
    e8d0: e92d40f0     	push	{r4, r5, r6, r7, lr}
    e8d4: e24dd00c     	sub	sp, sp, #12
    e8d8: e7937002     	ldr	r7, [r3, r2]
    e8dc: e1a05001     	mov	r5, r1
    e8e0: e590400c     	ldr	r4, [r0, #0xc]
    e8e4: e5970000     	ldr	r0, [r7]
    e8e8: e3540000     	cmp	r4, #0
    e8ec: e58d0004     	str	r0, [sp, #0x4]
    e8f0: 0a000019     	beq	0xe95c <_ZN7QStringD2Ev+0x12c> @ imm = #0x64
    e8f4: e3a06000     	mov	r6, #0
    e8f8: e284000c     	add	r0, r4, #12
    e8fc: e1a01005     	mov	r1, r5
    e900: ebfffabf     	bl	0xd404 <_ZltRK7QStringS1_@plt> @ imm = #-0x1504
    e904: e3500000     	cmp	r0, #0
    e908: 01a06004     	moveq	r6, r4
    e90c: 15944008     	ldrne	r4, [r4, #0x8]
    e910: 05944004     	ldreq	r4, [r4, #0x4]
    e914: e3540000     	cmp	r4, #0
    e918: 1afffff6     	bne	0xe8f8 <_ZN7QStringD2Ev+0xc8> @ imm = #-0x28
    e91c: e3560000     	cmp	r6, #0
    e920: 0a00000b     	beq	0xe954 <_ZN7QStringD2Ev+0x124> @ imm = #0x2c
    e924: e1a00005     	mov	r0, r5
    e928: e286100c     	add	r1, r6, #12
    e92c: ebfffab4     	bl	0xd404 <_ZltRK7QStringS1_@plt> @ imm = #-0x1530
    e930: e3500000     	cmp	r0, #0
    e934: 01a00006     	moveq	r0, r6
    e938: 1a000005     	bne	0xe954 <_ZN7QStringD2Ev+0x124> @ imm = #0x14
    e93c: e59d1004     	ldr	r1, [sp, #0x4]
    e940: e597c000     	ldr	r12, [r7]
    e944: e151000c     	cmp	r1, r12
    e948: 1a000005     	bne	0xe964 <_ZN7QStringD2Ev+0x134> @ imm = #0x14
    e94c: e28dd00c     	add	sp, sp, #12
    e950: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
    e954: e3a00000     	mov	r0, #0
    e958: eafffff7     	b	0xe93c <_ZN7QStringD2Ev+0x10c> @ imm = #-0x24
    e95c: e1a00004     	mov	r0, r4
    e960: eafffff5     	b	0xe93c <_ZN7QStringD2Ev+0x10c> @ imm = #-0x2c
    e964: ebfff9e3     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x1874
    e968: 00009d9c     	muleq	r0, r12, sp
    e96c: 0000028c     	andeq	r0, r0, r12, lsl #5

0000e970 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv>:
    e970: e59f30a0     	ldr	r3, [pc, #0xa0]         @ 0xea18 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0xa8>
    e974: e59f20a0     	ldr	r2, [pc, #0xa0]         @ 0xea1c <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0xac>
    e978: e08f3003     	add	r3, pc, r3
    e97c: e92d4030     	push	{r4, r5, lr}
    e980: e1a04000     	mov	r4, r0
    e984: e7935002     	ldr	r5, [r3, r2]
    e988: e24dd00c     	sub	sp, sp, #12
    e98c: e5950000     	ldr	r0, [r5]
    e990: e58d0004     	str	r0, [sp, #0x4]
    e994: ea000009     	b	0xe9c0 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0x50> @ imm = #0x24
    e998: e3a01002     	mov	r1, #2
    e99c: e3a02004     	mov	r2, #4
    e9a0: ebfffa1c     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1790
    e9a4: e5940004     	ldr	r0, [r4, #0x4]
    e9a8: e3500000     	cmp	r0, #0
    e9ac: 0a000000     	beq	0xe9b4 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0x44> @ imm = #0x0
    e9b0: ebffffee     	bl	0xe970 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv> @ imm = #-0x48
    e9b4: e5944008     	ldr	r4, [r4, #0x8]
    e9b8: e3540000     	cmp	r4, #0
    e9bc: 0a00000e     	beq	0xe9fc <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0x8c> @ imm = #0x38
    e9c0: e594000c     	ldr	r0, [r4, #0xc]
    e9c4: e5901000     	ldr	r1, [r0]
    e9c8: e3510000     	cmp	r1, #0
    e9cc: 0afffff1     	beq	0xe998 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0x28> @ imm = #-0x3c
    e9d0: e3710001     	cmn	r1, #1
    e9d4: 0afffff2     	beq	0xe9a4 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0x34> @ imm = #-0x38
    e9d8: e190cf9f     	ldrex	r12, [r0]
    e9dc: e24cc001     	sub	r12, r12, #1
    e9e0: e1802f9c     	strex	r2, r12, [r0]
    e9e4: e3320000     	teq	r2, #0
    e9e8: 1afffffa     	bne	0xe9d8 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0x68> @ imm = #-0x18
    e9ec: e35c0000     	cmp	r12, #0
    e9f0: 1affffeb     	bne	0xe9a4 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0x34> @ imm = #-0x54
    e9f4: e594000c     	ldr	r0, [r4, #0xc]
    e9f8: eaffffe6     	b	0xe998 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0x28> @ imm = #-0x68
    e9fc: e59d2004     	ldr	r2, [sp, #0x4]
    ea00: e5953000     	ldr	r3, [r5]
    ea04: e1520003     	cmp	r2, r3
    ea08: 1a000001     	bne	0xea14 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv+0xa4> @ imm = #0x4
    ea0c: e28dd00c     	add	sp, sp, #12
    ea10: e8bd8030     	pop	{r4, r5, pc}
    ea14: ebfff9b7     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x1924
    ea18: 00009cf0     	strdeq	r9, r10, [r0], -r0
    ea1c: 0000028c     	andeq	r0, r0, r12, lsl #5

0000ea20 <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE>:
    ea20: e59fc110     	ldr	r12, [pc, #0x110]       @ 0xeb38 <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE+0x118>
    ea24: e59f2110     	ldr	r2, [pc, #0x110]        @ 0xeb3c <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE+0x11c>
    ea28: e08fc00c     	add	r12, pc, r12
    ea2c: e92d40f0     	push	{r4, r5, r6, r7, lr}
    ea30: e24dd014     	sub	sp, sp, #20
    ea34: e79c7002     	ldr	r7, [r12, r2]
    ea38: e3a0e000     	mov	lr, #0
    ea3c: e58de000     	str	lr, [sp]
    ea40: e1a06001     	mov	r6, r1
    ea44: e1a05000     	mov	r5, r0
    ea48: e1a0300e     	mov	r3, lr
    ea4c: e5974000     	ldr	r4, [r7]
    ea50: e1a00001     	mov	r0, r1
    ea54: e3a02004     	mov	r2, #4
    ea58: e3a01014     	mov	r1, #20
    ea5c: e58d400c     	str	r4, [sp, #0xc]
    ea60: ebfff9e9     	bl	0xd20c <_ZN12QMapDataBase10createNodeEiiP12QMapNodeBaseb@plt> @ imm = #-0x185c
    ea64: e370000c     	cmn	r0, #12
    ea68: e1a04000     	mov	r4, r0
    ea6c: 0a00000a     	beq	0xea9c <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE+0x7c> @ imm = #0x28
    ea70: e595300c     	ldr	r3, [r5, #0xc]
    ea74: e5930000     	ldr	r0, [r3]
    ea78: e584300c     	str	r3, [r4, #0xc]
    ea7c: e2801001     	add	r1, r0, #1
    ea80: e3510001     	cmp	r1, #1
    ea84: 9a000004     	bls	0xea9c <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE+0x7c> @ imm = #0x10
    ea88: e1932f9f     	ldrex	r2, [r3]
    ea8c: e2822001     	add	r2, r2, #1
    ea90: e1831f92     	strex	r1, r2, [r3]
    ea94: e3310000     	teq	r1, #0
    ea98: 1afffffa     	bne	0xea88 <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE+0x68> @ imm = #-0x18
    ea9c: e3740010     	cmn	r4, #16
    eaa0: e594c000     	ldr	r12, [r4]
    eaa4: e5950004     	ldr	r0, [r5, #0x4]
    eaa8: 15953010     	ldrne	r3, [r5, #0x10]
    eaac: 15843010     	strne	r3, [r4, #0x10]
    eab0: e5953000     	ldr	r3, [r5]
    eab4: e3130001     	tst	r3, #1
    eab8: 138cc001     	orrne	r12, r12, #1
    eabc: 03ccc001     	biceq	r12, r12, #1
    eac0: e3500000     	cmp	r0, #0
    eac4: e584c000     	str	r12, [r4]
    eac8: 05840004     	streq	r0, [r4, #0x4]
    eacc: 0a000006     	beq	0xeaec <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE+0xcc> @ imm = #0x18
    ead0: e1a01006     	mov	r1, r6
    ead4: ebffffd1     	bl	0xea20 <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE> @ imm = #-0xbc
    ead8: e5902000     	ldr	r2, [r0]
    eadc: e5840004     	str	r0, [r4, #0x4]
    eae0: e2021003     	and	r1, r2, #3
    eae4: e1843001     	orr	r3, r4, r1
    eae8: e5803000     	str	r3, [r0]
    eaec: e5950008     	ldr	r0, [r5, #0x8]
    eaf0: e3500000     	cmp	r0, #0
    eaf4: 05840008     	streq	r0, [r4, #0x8]
    eaf8: 0a000006     	beq	0xeb18 <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE+0xf8> @ imm = #0x18
    eafc: e1a01006     	mov	r1, r6
    eb00: ebffffc6     	bl	0xea20 <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE> @ imm = #-0xe8
    eb04: e5906000     	ldr	r6, [r0]
    eb08: e5840008     	str	r0, [r4, #0x8]
    eb0c: e2065003     	and	r5, r6, #3
    eb10: e184c005     	orr	r12, r4, r5
    eb14: e580c000     	str	r12, [r0]
    eb18: e59d200c     	ldr	r2, [sp, #0xc]
    eb1c: e1a00004     	mov	r0, r4
    eb20: e5977000     	ldr	r7, [r7]
    eb24: e1520007     	cmp	r2, r7
    eb28: 1a000001     	bne	0xeb34 <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE+0x114> @ imm = #0x4
    eb2c: e28dd014     	add	sp, sp, #20
    eb30: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
    eb34: ebfff96f     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x1a44
    eb38: 00009c40     	andeq	r9, r0, r0, asr #24
    eb3c: 0000028c     	andeq	r0, r0, r12, lsl #5

0000eb40 <_ZN4QMapI7QStringjE13detach_helperEv>:
    eb40: e59f30e0     	ldr	r3, [pc, #0xe0]         @ 0xec28 <_ZN4QMapI7QStringjE13detach_helperEv+0xe8>
    eb44: e59f20e0     	ldr	r2, [pc, #0xe0]         @ 0xec2c <_ZN4QMapI7QStringjE13detach_helperEv+0xec>
    eb48: e08f3003     	add	r3, pc, r3
    eb4c: e92d40f0     	push	{r4, r5, r6, r7, lr}
    eb50: e1a06000     	mov	r6, r0
    eb54: e7937002     	ldr	r7, [r3, r2]
    eb58: e24dd00c     	sub	sp, sp, #12
    eb5c: e5970000     	ldr	r0, [r7]
    eb60: e58d0004     	str	r0, [sp, #0x4]
    eb64: ebfffa56     	bl	0xd4c4 <_ZN12QMapDataBase10createDataEv@plt> @ imm = #-0x16a8
    eb68: e5964000     	ldr	r4, [r6]
    eb6c: e1a05000     	mov	r5, r0
    eb70: e594000c     	ldr	r0, [r4, #0xc]
    eb74: e3500000     	cmp	r0, #0
    eb78: 0a000008     	beq	0xeba0 <_ZN4QMapI7QStringjE13detach_helperEv+0x60> @ imm = #0x20
    eb7c: e1a01005     	mov	r1, r5
    eb80: ebffffa6     	bl	0xea20 <_ZNK8QMapNodeI7QStringjE4copyEP8QMapDataIS0_jE> @ imm = #-0x168
    eb84: e285c008     	add	r12, r5, #8
    eb88: e5964000     	ldr	r4, [r6]
    eb8c: e5901000     	ldr	r1, [r0]
    eb90: e585000c     	str	r0, [r5, #0xc]
    eb94: e2013003     	and	r3, r1, #3
    eb98: e183200c     	orr	r2, r3, r12
    eb9c: e5802000     	str	r2, [r0]
    eba0: e594e000     	ldr	lr, [r4]
    eba4: e35e0000     	cmp	lr, #0
    eba8: 1a000012     	bne	0xebf8 <_ZN4QMapI7QStringjE13detach_helperEv+0xb8> @ imm = #0x48
    ebac: e594000c     	ldr	r0, [r4, #0xc]
    ebb0: e3500000     	cmp	r0, #0
    ebb4: 0a000004     	beq	0xebcc <_ZN4QMapI7QStringjE13detach_helperEv+0x8c> @ imm = #0x10
    ebb8: ebffff6c     	bl	0xe970 <_ZN8QMapNodeI7QStringjE14destroySubTreeEv> @ imm = #-0x250
    ebbc: e1a00004     	mov	r0, r4
    ebc0: e594100c     	ldr	r1, [r4, #0xc]
    ebc4: e3a02004     	mov	r2, #4
    ebc8: ebfffa46     	bl	0xd4e8 <_ZN12QMapDataBase8freeTreeEP12QMapNodeBasei@plt> @ imm = #-0x16e8
    ebcc: e1a00004     	mov	r0, r4
    ebd0: ebfff9c6     	bl	0xd2f0 <_ZN12QMapDataBase8freeDataEPS_@plt> @ imm = #-0x18e8
    ebd4: e5865000     	str	r5, [r6]
    ebd8: e59d6004     	ldr	r6, [sp, #0x4]
    ebdc: e5977000     	ldr	r7, [r7]
    ebe0: e1560007     	cmp	r6, r7
    ebe4: 1a00000e     	bne	0xec24 <_ZN4QMapI7QStringjE13detach_helperEv+0xe4> @ imm = #0x38
    ebe8: e1a00005     	mov	r0, r5
    ebec: e28dd00c     	add	sp, sp, #12
    ebf0: e8bd40f0     	pop	{r4, r5, r6, r7, lr}
    ebf4: eafffa23     	b	0xd488 <_ZN12QMapDataBase18recalcMostLeftNodeEv@plt> @ imm = #-0x1774
    ebf8: e37e0001     	cmn	lr, #1
    ebfc: 0afffff4     	beq	0xebd4 <_ZN4QMapI7QStringjE13detach_helperEv+0x94> @ imm = #-0x30
    ec00: e1940f9f     	ldrex	r0, [r4]
    ec04: e2400001     	sub	r0, r0, #1
    ec08: e1842f90     	strex	r2, r0, [r4]
    ec0c: e3320000     	teq	r2, #0
    ec10: 1afffffa     	bne	0xec00 <_ZN4QMapI7QStringjE13detach_helperEv+0xc0> @ imm = #-0x18
    ec14: e3500000     	cmp	r0, #0
    ec18: 1affffed     	bne	0xebd4 <_ZN4QMapI7QStringjE13detach_helperEv+0x94> @ imm = #-0x4c
    ec1c: e5964000     	ldr	r4, [r6]
    ec20: eaffffe1     	b	0xebac <_ZN4QMapI7QStringjE13detach_helperEv+0x6c> @ imm = #-0x7c
    ec24: ebfff933     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x1b34
    ec28: 00009b20     	andeq	r9, r0, r0, lsr #22
    ec2c: 0000028c     	andeq	r0, r0, r12, lsl #5
    ec30: e92d4070     	push	{r4, r5, r6, lr}
    ec34: e24dd008     	sub	sp, sp, #8
    ec38: e59f4050     	ldr	r4, [pc, #0x50]         @ 0xec90 <_ZN4QMapI7QStringjE13detach_helperEv+0x150>
    ec3c: e3a03c05     	mov	r3, #1280
    ec40: e59fc04c     	ldr	r12, [pc, #0x4c]        @ 0xec94 <_ZN4QMapI7QStringjE13detach_helperEv+0x154>
    ec44: e3403005     	movt	r3, #0x5
    ec48: e08f4004     	add	r4, pc, r4
    ec4c: e1a06000     	mov	r6, r0
    ec50: e794500c     	ldr	r5, [r4, r12]
    ec54: e595e000     	ldr	lr, [r5]
    ec58: e58de004     	str	lr, [sp, #0x4]
    ec5c: ebfff9ac     	bl	0xd314 <_ZN15QGuiApplicationC2ERiPPci@plt> @ imm = #-0x1950
    ec60: e59f3030     	ldr	r3, [pc, #0x30]         @ 0xec98 <_ZN4QMapI7QStringjE13detach_helperEv+0x158>
    ec64: e1a00006     	mov	r0, r6
    ec68: e59d1004     	ldr	r1, [sp, #0x4]
    ec6c: e5952000     	ldr	r2, [r5]
    ec70: e7944003     	ldr	r4, [r4, r3]
    ec74: e1510002     	cmp	r1, r2
    ec78: e284c008     	add	r12, r4, #8
    ec7c: e586c000     	str	r12, [r6]
    ec80: 1a000001     	bne	0xec8c <_ZN4QMapI7QStringjE13detach_helperEv+0x14c> @ imm = #0x4
    ec84: e28dd008     	add	sp, sp, #8
    ec88: e8bd8070     	pop	{r4, r5, r6, pc}
    ec8c: ebfff919     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x1b9c
    ec90: 00009a20     	andeq	r9, r0, r0, lsr #20
    ec94: 0000028c     	andeq	r0, r0, r12, lsl #5
    ec98: 00000284     	andeq	r0, r0, r4, lsl #5
    ec9c: e59f3154     	ldr	r3, [pc, #0x154]        @ 0xedf8 <_ZN4QMapI7QStringjE13detach_helperEv+0x2b8>
    eca0: e3a02002     	mov	r2, #2
    eca4: e92d40f0     	push	{r4, r5, r6, r7, lr}
    eca8: e08f3003     	add	r3, pc, r3
    ecac: e59fe148     	ldr	lr, [pc, #0x148]        @ 0xedfc <_ZN4QMapI7QStringjE13detach_helperEv+0x2bc>
    ecb0: e24dd024     	sub	sp, sp, #36
    ecb4: e59fc144     	ldr	r12, [pc, #0x144]       @ 0xee00 <_ZN4QMapI7QStringjE13detach_helperEv+0x2c0>
    ecb8: e28d1008     	add	r1, sp, #8
    ecbc: e1a0000d     	mov	r0, sp
    ecc0: e3a07000     	mov	r7, #0
    ecc4: e793500e     	ldr	r5, [r3, lr]
    ecc8: e08f400c     	add	r4, pc, r12
    eccc: e58d2008     	str	r2, [sp, #0x8]
    ecd0: e28d6004     	add	r6, sp, #4
    ecd4: e58d4018     	str	r4, [sp, #0x18]
    ecd8: e5953000     	ldr	r3, [r5]
    ecdc: e58d700c     	str	r7, [sp, #0xc]
    ece0: e58d7010     	str	r7, [sp, #0x10]
    ece4: e58d301c     	str	r3, [sp, #0x1c]
    ece8: e58d7014     	str	r7, [sp, #0x14]
    ecec: ebfff961     	bl	0xd278 <_ZNK14QMessageLogger5debugEv@plt> @ imm = #-0x1a7c
    ecf0: e59f110c     	ldr	r1, [pc, #0x10c]        @ 0xee04 <_ZN4QMapI7QStringjE13detach_helperEv+0x2c4>
    ecf4: e1a00006     	mov	r0, r6
    ecf8: e3a02029     	mov	r2, #41
    ecfc: e59d4000     	ldr	r4, [sp]
    ed00: e08f1001     	add	r1, pc, r1
    ed04: ebfff99a     	bl	0xd374 <_ZN7QString15fromUtf8_helperEPKci@plt> @ imm = #-0x1998
    ed08: e1a00004     	mov	r0, r4
    ed0c: e1a01006     	mov	r1, r6
    ed10: ebfff8e9     	bl	0xd0bc <_ZN11QTextStreamlsERK7QString@plt> @ imm = #-0x1c5c
    ed14: e59d0004     	ldr	r0, [sp, #0x4]
    ed18: e590c000     	ldr	r12, [r0]
    ed1c: e35c0000     	cmp	r12, #0
    ed20: 1a00000f     	bne	0xed64 <_ZN4QMapI7QStringjE13detach_helperEv+0x224> @ imm = #0x3c
    ed24: e3a01002     	mov	r1, #2
    ed28: e3a02004     	mov	r2, #4
    ed2c: ebfff939     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1b1c
    ed30: e59d0000     	ldr	r0, [sp]
    ed34: e5d07014     	ldrb	r7, [r0, #0x14]
    ed38: e3570000     	cmp	r7, #0
    ed3c: 1a000013     	bne	0xed90 <_ZN4QMapI7QStringjE13detach_helperEv+0x250> @ imm = #0x4c
    ed40: e1a0000d     	mov	r0, sp
    ed44: ebfff9d5     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0x18ac
    ed48: ebfff9b3     	bl	0xd41c <_ZN16QCoreApplication4quitEv@plt> @ imm = #-0x1934
    ed4c: e59d101c     	ldr	r1, [sp, #0x1c]
    ed50: e5955000     	ldr	r5, [r5]
    ed54: e1510005     	cmp	r1, r5
    ed58: 1a00000f     	bne	0xed9c <_ZN4QMapI7QStringjE13detach_helperEv+0x25c> @ imm = #0x3c
    ed5c: e28dd024     	add	sp, sp, #36
    ed60: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
    ed64: e37c0001     	cmn	r12, #1
    ed68: 0afffff0     	beq	0xed30 <_ZN4QMapI7QStringjE13detach_helperEv+0x1f0> @ imm = #-0x40
    ed6c: e1902f9f     	ldrex	r2, [r0]
    ed70: e2422001     	sub	r2, r2, #1
    ed74: e1801f92     	strex	r1, r2, [r0]
    ed78: e3310000     	teq	r1, #0
    ed7c: 1afffffa     	bne	0xed6c <_ZN4QMapI7QStringjE13detach_helperEv+0x22c> @ imm = #-0x18
    ed80: e3520000     	cmp	r2, #0
    ed84: 1affffe9     	bne	0xed30 <_ZN4QMapI7QStringjE13detach_helperEv+0x1f0> @ imm = #-0x5c
    ed88: e59d0004     	ldr	r0, [sp, #0x4]
    ed8c: eaffffe4     	b	0xed24 <_ZN4QMapI7QStringjE13detach_helperEv+0x1e4> @ imm = #-0x70
    ed90: e3a01020     	mov	r1, #32
    ed94: ebfff8e0     	bl	0xd11c <_ZN11QTextStreamlsEc@plt> @ imm = #-0x1c80
    ed98: eaffffe8     	b	0xed40 <_ZN4QMapI7QStringjE13detach_helperEv+0x200> @ imm = #-0x60
    ed9c: ebfff8d5     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x1cac
    eda0: e59de004     	ldr	lr, [sp, #0x4]
    eda4: e59e6000     	ldr	r6, [lr]
    eda8: e3560000     	cmp	r6, #0
    edac: 1a000007     	bne	0xedd0 <_ZN4QMapI7QStringjE13detach_helperEv+0x290> @ imm = #0x1c
    edb0: e59d0004     	ldr	r0, [sp, #0x4]
    edb4: e3a01002     	mov	r1, #2
    edb8: e3a02004     	mov	r2, #4
    edbc: ebfff915     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x1bac
    edc0: e1a0000d     	mov	r0, sp
    edc4: ebfff9b5     	bl	0xd4a0 <_ZN6QDebugD1Ev@plt> @ imm = #-0x192c
    edc8: ebfff92d     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x1b4c
    edcc: eafffffb     	b	0xedc0 <_ZN4QMapI7QStringjE13detach_helperEv+0x280> @ imm = #-0x14
    edd0: e3760001     	cmn	r6, #1
    edd4: 0afffff9     	beq	0xedc0 <_ZN4QMapI7QStringjE13detach_helperEv+0x280> @ imm = #-0x1c
    edd8: e19e0f9f     	ldrex	r0, [lr]
    eddc: e2400001     	sub	r0, r0, #1
    ede0: e18e1f90     	strex	r1, r0, [lr]
    ede4: e3310000     	teq	r1, #0
    ede8: 1afffffa     	bne	0xedd8 <_ZN4QMapI7QStringjE13detach_helperEv+0x298> @ imm = #-0x18
    edec: e3500000     	cmp	r0, #0
    edf0: 1afffff2     	bne	0xedc0 <_ZN4QMapI7QStringjE13detach_helperEv+0x280> @ imm = #-0x38
    edf4: eaffffed     	b	0xedb0 <_ZN4QMapI7QStringjE13detach_helperEv+0x270> @ imm = #-0x4c
    edf8: 000099c0     	andeq	r9, r0, r0, asr #19
    edfc: 0000028c     	andeq	r0, r0, r12, lsl #5
    ee00: 00006838     	andeq	r6, r0, r8, lsr r8
    ee04: 00006c2c     	andeq	r6, r0, r12, lsr #24
    ee08: e92d4070     	push	{r4, r5, r6, lr}
    ee0c: e24dde82     	sub	sp, sp, #2080
    ee10: e59f40a8     	ldr	r4, [pc, #0xa8]         @ 0xeec0 <_ZN4QMapI7QStringjE13detach_helperEv+0x380>
    ee14: e1a05000     	mov	r5, r0
    ee18: e59f30a4     	ldr	r3, [pc, #0xa4]         @ 0xeec4 <_ZN4QMapI7QStringjE13detach_helperEv+0x384>
    ee1c: e08f4004     	add	r4, pc, r4
    ee20: e7946003     	ldr	r6, [r4, r3]
    ee24: e5962000     	ldr	r2, [r6]
    ee28: e58d281c     	str	r2, [sp, #0x81c]
    ee2c: ebfff8db     	bl	0xd1a0 <_ZN7QObjectC2EPS_@plt> @ imm = #-0x1c94
    ee30: e59f0090     	ldr	r0, [pc, #0x90]         @ 0xeec8 <_ZN4QMapI7QStringjE13detach_helperEv+0x388>
    ee34: e59f1090     	ldr	r1, [pc, #0x90]         @ 0xeecc <_ZN4QMapI7QStringjE13detach_helperEv+0x38c>
    ee38: e794c000     	ldr	r12, [r4, r0]
    ee3c: e28c3008     	add	r3, r12, #8
    ee40: e5853000     	str	r3, [r5]
    ee44: e7940001     	ldr	r0, [r4, r1]
    ee48: e5904008     	ldr	r4, [r0, #0x8]
    ee4c: e3540000     	cmp	r4, #0
    ee50: 0a000002     	beq	0xee60 <_ZN4QMapI7QStringjE13detach_helperEv+0x320> @ imm = #0x8
    ee54: e1d4e0d0     	ldrsb	lr, [r4]
    ee58: e35e0003     	cmp	lr, #3
    ee5c: ca000006     	bgt	0xee7c <_ZN4QMapI7QStringjE13detach_helperEv+0x33c> @ imm = #0x18
    ee60: e59d181c     	ldr	r1, [sp, #0x81c]
    ee64: e1a00005     	mov	r0, r5
    ee68: e5965000     	ldr	r5, [r6]
    ee6c: e1510005     	cmp	r1, r5
    ee70: 1a00000e     	bne	0xeeb0 <_ZN4QMapI7QStringjE13detach_helperEv+0x370> @ imm = #0x38
    ee74: e28dde82     	add	sp, sp, #2080
    ee78: e8bd8070     	pop	{r4, r5, r6, pc}
    ee7c: e28d4004     	add	r4, sp, #4
    ee80: e3a02004     	mov	r2, #4
    ee84: e1a01004     	mov	r1, r4
    ee88: ebfff90f     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x1bc4
    ee8c: e3500000     	cmp	r0, #0
    ee90: dafffff2     	ble	0xee60 <_ZN4QMapI7QStringjE13detach_helperEv+0x320> @ imm = #-0x38
    ee94: e59f2034     	ldr	r2, [pc, #0x34]         @ 0xeed0 <_ZN4QMapI7QStringjE13detach_helperEv+0x390>
    ee98: e1a00004     	mov	r0, r4
    ee9c: e08f1002     	add	r1, pc, r2
    eea0: ebfff98a     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x19d8
    eea4: e1a00004     	mov	r0, r4
    eea8: ebfff88f     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x1dc4
    eeac: eaffffeb     	b	0xee60 <_ZN4QMapI7QStringjE13detach_helperEv+0x320> @ imm = #-0x54
    eeb0: ebfff890     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x1dc0
    eeb4: e1a00005     	mov	r0, r5
    eeb8: ebfff954     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x1ab0
    eebc: ebfff8f0     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x1c40
    eec0: 0000984c     	andeq	r9, r0, r12, asr #16
    eec4: 0000028c     	andeq	r0, r0, r12, lsl #5
    eec8: 000001c4     	andeq	r0, r0, r4, asr #3
    eecc: 00000298     	muleq	r0, r8, r2
    eed0: 00006abc     	strheq	r6, [r0], -r12
    eed4: e59f3394     	ldr	r3, [pc, #0x394]        @ 0xf270 <_ZN4QMapI7QStringjE13detach_helperEv+0x730>
    eed8: e59f2394     	ldr	r2, [pc, #0x394]        @ 0xf274 <_ZN4QMapI7QStringjE13detach_helperEv+0x734>
    eedc: e08f3003     	add	r3, pc, r3
    eee0: e92d4ff0     	push	{r4, r5, r6, r7, r8, r9, r10, r11, lr}
    eee4: e1a08000     	mov	r8, r0
    eee8: e7930002     	ldr	r0, [r3, r2]
    eeec: e24dde8f     	sub	sp, sp, #2288
    eef0: e1a07001     	mov	r7, r1
    eef4: e59f137c     	ldr	r1, [pc, #0x37c]        @ 0xf278 <_ZN4QMapI7QStringjE13detach_helperEv+0x738>
    eef8: e24dd004     	sub	sp, sp, #4
    eefc: e5904000     	ldr	r4, [r0]
    ef00: e58d0000     	str	r0, [sp]
    ef04: e58d48ec     	str	r4, [sp, #0x8ec]
    ef08: e7934001     	ldr	r4, [r3, r1]
    ef0c: e5946008     	ldr	r6, [r4, #0x8]
    ef10: e3560000     	cmp	r6, #0
    ef14: 0a00000f     	beq	0xef58 <_ZN4QMapI7QStringjE13detach_helperEv+0x418> @ imm = #0x3c
    ef18: e1d690d0     	ldrsb	r9, [r6]
    ef1c: e3590001     	cmp	r9, #1
    ef20: da00000c     	ble	0xef58 <_ZN4QMapI7QStringjE13detach_helperEv+0x418> @ imm = #0x30
    ef24: e28da0d4     	add	r10, sp, #212
    ef28: e1a00004     	mov	r0, r4
    ef2c: e3a02002     	mov	r2, #2
    ef30: e1a0100a     	mov	r1, r10
    ef34: ebfff8e4     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x1c70
    ef38: e3500000     	cmp	r0, #0
    ef3c: da000005     	ble	0xef58 <_ZN4QMapI7QStringjE13detach_helperEv+0x418> @ imm = #0x14
    ef40: e59fb334     	ldr	r11, [pc, #0x334]       @ 0xf27c <_ZN4QMapI7QStringjE13detach_helperEv+0x73c>
    ef44: e1a0000a     	mov	r0, r10
    ef48: e08f100b     	add	r1, pc, r11
    ef4c: ebfff95f     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1a84
    ef50: e1a0000a     	mov	r0, r10
    ef54: ebfff864     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x1e70
    ef58: e1a00008     	mov	r0, r8
    ef5c: e28d500c     	add	r5, sp, #12
    ef60: ebfff849     	bl	0xd08c <strsignal@plt>  @ imm = #-0x1edc
    ef64: e3a01032     	mov	r1, #50
    ef68: e58d0004     	str	r0, [sp, #0x4]
    ef6c: e1a00005     	mov	r0, r5
    ef70: ebfff881     	bl	0xd17c <backtrace@plt>  @ imm = #-0x1dfc
    ef74: e594c008     	ldr	r12, [r4, #0x8]
    ef78: e35c0000     	cmp	r12, #0
    ef7c: e1a06000     	mov	r6, r0
    ef80: 0a000020     	beq	0xf008 <_ZN4QMapI7QStringjE13detach_helperEv+0x4c8> @ imm = #0x80
    ef84: e1dce0d0     	ldrsb	lr, [r12]
    ef88: e35e0001     	cmp	lr, #1
    ef8c: da00001d     	ble	0xf008 <_ZN4QMapI7QStringjE13detach_helperEv+0x4c8> @ imm = #0x74
    ef90: e28d90d4     	add	r9, sp, #212
    ef94: e1a00004     	mov	r0, r4
    ef98: e3a02002     	mov	r2, #2
    ef9c: e1a01009     	mov	r1, r9
    efa0: ebfff8c9     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x1cdc
    efa4: e3500000     	cmp	r0, #0
    efa8: da000016     	ble	0xf008 <_ZN4QMapI7QStringjE13detach_helperEv+0x4c8> @ imm = #0x58
    efac: e59f32cc     	ldr	r3, [pc, #0x2cc]        @ 0xf280 <_ZN4QMapI7QStringjE13detach_helperEv+0x740>
    efb0: e1a00009     	mov	r0, r9
    efb4: e08f1003     	add	r1, pc, r3
    efb8: ebfff944     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1af0
    efbc: e1a01008     	mov	r1, r8
    efc0: e1a00009     	mov	r0, r9
    efc4: ebfff944     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x1af0
    efc8: e59f22b4     	ldr	r2, [pc, #0x2b4]        @ 0xf284 <_ZN4QMapI7QStringjE13detach_helperEv+0x744>
    efcc: e1a00009     	mov	r0, r9
    efd0: e08f1002     	add	r1, pc, r2
    efd4: ebfff93d     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1b0c
    efd8: e1a01007     	mov	r1, r7
    efdc: e59f72a4     	ldr	r7, [pc, #0x2a4]        @ 0xf288 <_ZN4QMapI7QStringjE13detach_helperEv+0x748>
    efe0: e1a00009     	mov	r0, r9
    efe4: ebfff93c     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x1b10
    efe8: e1a00009     	mov	r0, r9
    efec: e08f1007     	add	r1, pc, r7
    eff0: ebfff936     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1b28
    eff4: e1a00009     	mov	r0, r9
    eff8: e1a01006     	mov	r1, r6
    effc: ebfff936     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x1b28
    f000: e1a00009     	mov	r0, r9
    f004: ebfff838     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x1f20
    f008: e1a00005     	mov	r0, r5
    f00c: e1a01006     	mov	r1, r6
    f010: ebfff826     	bl	0xd0b0 <backtrace_symbols@plt> @ imm = #-0x1f68
    f014: e3500000     	cmp	r0, #0
    f018: 13560001     	cmpne	r6, #1
    f01c: e1a07000     	mov	r7, r0
    f020: 9a00001f     	bls	0xf0a4 <_ZN4QMapI7QStringjE13detach_helperEv+0x564> @ imm = #0x7c
    f024: e59f1260     	ldr	r1, [pc, #0x260]        @ 0xf28c <_ZN4QMapI7QStringjE13detach_helperEv+0x74c>
    f028: e28d50d4     	add	r5, sp, #212
    f02c: e1a0b000     	mov	r11, r0
    f030: e3a0a001     	mov	r10, #1
    f034: e08f9001     	add	r9, pc, r1
    f038: e5940008     	ldr	r0, [r4, #0x8]
    f03c: e3500000     	cmp	r0, #0
    f040: 0a000013     	beq	0xf094 <_ZN4QMapI7QStringjE13detach_helperEv+0x554> @ imm = #0x4c
    f044: e1d0c0d0     	ldrsb	r12, [r0]
    f048: e35c0001     	cmp	r12, #1
    f04c: da000010     	ble	0xf094 <_ZN4QMapI7QStringjE13detach_helperEv+0x554> @ imm = #0x40
    f050: e1a00004     	mov	r0, r4
    f054: e1a01005     	mov	r1, r5
    f058: e3a02002     	mov	r2, #2
    f05c: ebfff89a     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x1d98
    f060: e3500000     	cmp	r0, #0
    f064: da00000a     	ble	0xf094 <_ZN4QMapI7QStringjE13detach_helperEv+0x554> @ imm = #0x28
    f068: e1a01009     	mov	r1, r9
    f06c: e1a00005     	mov	r0, r5
    f070: ebfff916     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1ba8
    f074: e1a0100a     	mov	r1, r10
    f078: e1a00005     	mov	r0, r5
    f07c: ebfff820     	bl	0xd104 <dlt_user_log_write_uint@plt> @ imm = #-0x1f80
    f080: e1a00005     	mov	r0, r5
    f084: e59b1004     	ldr	r1, [r11, #0x4]
    f088: ebfff910     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1bc0
    f08c: e1a00005     	mov	r0, r5
    f090: ebfff815     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x1fac
    f094: e28aa001     	add	r10, r10, #1
    f098: e28bb004     	add	r11, r11, #4
    f09c: e156000a     	cmp	r6, r10
    f0a0: 8affffe4     	bhi	0xf038 <_ZN4QMapI7QStringjE13detach_helperEv+0x4f8> @ imm = #-0x70
    f0a4: e1a00007     	mov	r0, r7
    f0a8: ebfff8cf     	bl	0xd3ec <free@plt>       @ imm = #-0x1cc4
    f0ac: e1a00008     	mov	r0, r8
    f0b0: e3a01000     	mov	r1, #0
    f0b4: ebfff845     	bl	0xd1d0 <signal@plt>     @ imm = #-0x1eec
    f0b8: e3700001     	cmn	r0, #1
    f0bc: 0a000028     	beq	0xf164 <_ZN4QMapI7QStringjE13detach_helperEv+0x624> @ imm = #0xa0
    f0c0: e1a00008     	mov	r0, r8
    f0c4: ebfff838     	bl	0xd1ac <raise@plt>      @ imm = #-0x1f20
    f0c8: e3500000     	cmp	r0, #0
    f0cc: 1a00002e     	bne	0xf18c <_ZN4QMapI7QStringjE13detach_helperEv+0x64c> @ imm = #0xb8
    f0d0: e5946008     	ldr	r6, [r4, #0x8]
    f0d4: e3560000     	cmp	r6, #0
    f0d8: 0a000019     	beq	0xf144 <_ZN4QMapI7QStringjE13detach_helperEv+0x604> @ imm = #0x64
    f0dc: e1d6e0d0     	ldrsb	lr, [r6]
    f0e0: e35e0001     	cmp	lr, #1
    f0e4: da000016     	ble	0xf144 <_ZN4QMapI7QStringjE13detach_helperEv+0x604> @ imm = #0x58
    f0e8: e1a00004     	mov	r0, r4
    f0ec: e28d40d4     	add	r4, sp, #212
    f0f0: e3a02002     	mov	r2, #2
    f0f4: e1a01004     	mov	r1, r4
    f0f8: ebfff873     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x1e34
    f0fc: e3500000     	cmp	r0, #0
    f100: da00000f     	ble	0xf144 <_ZN4QMapI7QStringjE13detach_helperEv+0x604> @ imm = #0x3c
    f104: e59f3184     	ldr	r3, [pc, #0x184]        @ 0xf290 <_ZN4QMapI7QStringjE13detach_helperEv+0x750>
    f108: e1a00004     	mov	r0, r4
    f10c: e08f1003     	add	r1, pc, r3
    f110: ebfff8ee     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1c48
    f114: e1a01008     	mov	r1, r8
    f118: e59f8174     	ldr	r8, [pc, #0x174]        @ 0xf294 <_ZN4QMapI7QStringjE13detach_helperEv+0x754>
    f11c: e1a00004     	mov	r0, r4
    f120: ebfff8ed     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x1c4c
    f124: e1a00004     	mov	r0, r4
    f128: e08f1008     	add	r1, pc, r8
    f12c: ebfff8e7     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1c64
    f130: e1a00004     	mov	r0, r4
    f134: e59d1004     	ldr	r1, [sp, #0x4]
    f138: ebfff8e4     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1c70
    f13c: e1a00004     	mov	r0, r4
    f140: ebfff7e9     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x205c
    f144: e59d7000     	ldr	r7, [sp]
    f148: e59d28ec     	ldr	r2, [sp, #0x8ec]
    f14c: e5971000     	ldr	r1, [r7]
    f150: e1520001     	cmp	r2, r1
    f154: 1a000044     	bne	0xf26c <_ZN4QMapI7QStringjE13detach_helperEv+0x72c> @ imm = #0x110
    f158: e28dde8f     	add	sp, sp, #2288
    f15c: e28dd004     	add	sp, sp, #4
    f160: e8bd8ff0     	pop	{r4, r5, r6, r7, r8, r9, r10, r11, pc}
    f164: e5949008     	ldr	r9, [r4, #0x8]
    f168: e3590000     	cmp	r9, #0
    f16c: 0a000002     	beq	0xf17c <_ZN4QMapI7QStringjE13detach_helperEv+0x63c> @ imm = #0x8
    f170: e1d950d0     	ldrsb	r5, [r9]
    f174: e3550001     	cmp	r5, #1
    f178: ca000023     	bgt	0xf20c <_ZN4QMapI7QStringjE13detach_helperEv+0x6cc> @ imm = #0x8c
    f17c: e1a00008     	mov	r0, r8
    f180: ebfff809     	bl	0xd1ac <raise@plt>      @ imm = #-0x1fdc
    f184: e3500000     	cmp	r0, #0
    f188: 0a000005     	beq	0xf1a4 <_ZN4QMapI7QStringjE13detach_helperEv+0x664> @ imm = #0x14
    f18c: e5940008     	ldr	r0, [r4, #0x8]
    f190: e3500000     	cmp	r0, #0
    f194: 0a000002     	beq	0xf1a4 <_ZN4QMapI7QStringjE13detach_helperEv+0x664> @ imm = #0x8
    f198: e1d060d0     	ldrsb	r6, [r0]
    f19c: e3560001     	cmp	r6, #1
    f1a0: ca000001     	bgt	0xf1ac <_ZN4QMapI7QStringjE13detach_helperEv+0x66c> @ imm = #0x4
    f1a4: e3a00001     	mov	r0, #1
    f1a8: ebfff8bf     	bl	0xd4ac <exit@plt>       @ imm = #-0x1d04
    f1ac: e1a00004     	mov	r0, r4
    f1b0: e28d40d4     	add	r4, sp, #212
    f1b4: e3a02002     	mov	r2, #2
    f1b8: e1a01004     	mov	r1, r4
    f1bc: ebfff842     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x1ef8
    f1c0: e3500000     	cmp	r0, #0
    f1c4: dafffff6     	ble	0xf1a4 <_ZN4QMapI7QStringjE13detach_helperEv+0x664> @ imm = #-0x28
    f1c8: e59fe0c8     	ldr	lr, [pc, #0xc8]         @ 0xf298 <_ZN4QMapI7QStringjE13detach_helperEv+0x758>
    f1cc: e1a00004     	mov	r0, r4
    f1d0: e08f100e     	add	r1, pc, lr
    f1d4: ebfff8bd     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1d0c
    f1d8: e1a01008     	mov	r1, r8
    f1dc: e1a00004     	mov	r0, r4
    f1e0: ebfff8bd     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x1d0c
    f1e4: e59f30b0     	ldr	r3, [pc, #0xb0]         @ 0xf29c <_ZN4QMapI7QStringjE13detach_helperEv+0x75c>
    f1e8: e1a00004     	mov	r0, r4
    f1ec: e08f1003     	add	r1, pc, r3
    f1f0: ebfff8b6     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1d28
    f1f4: e1a00004     	mov	r0, r4
    f1f8: e59d1004     	ldr	r1, [sp, #0x4]
    f1fc: ebfff8b3     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1d34
    f200: e1a00004     	mov	r0, r4
    f204: ebfff7b8     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2120
    f208: eaffffe5     	b	0xf1a4 <_ZN4QMapI7QStringjE13detach_helperEv+0x664> @ imm = #-0x6c
    f20c: e28da0d4     	add	r10, sp, #212
    f210: e1a00004     	mov	r0, r4
    f214: e3a02002     	mov	r2, #2
    f218: e1a0100a     	mov	r1, r10
    f21c: ebfff82a     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x1f58
    f220: e3500000     	cmp	r0, #0
    f224: daffffd4     	ble	0xf17c <_ZN4QMapI7QStringjE13detach_helperEv+0x63c> @ imm = #-0xb0
    f228: e59fc070     	ldr	r12, [pc, #0x70]        @ 0xf2a0 <_ZN4QMapI7QStringjE13detach_helperEv+0x760>
    f22c: e1a0000a     	mov	r0, r10
    f230: e59fb06c     	ldr	r11, [pc, #0x6c]        @ 0xf2a4 <_ZN4QMapI7QStringjE13detach_helperEv+0x764>
    f234: e08f100c     	add	r1, pc, r12
    f238: ebfff8a4     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1d70
    f23c: e1a01008     	mov	r1, r8
    f240: e1a0000a     	mov	r0, r10
    f244: ebfff8a4     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x1d70
    f248: e08f100b     	add	r1, pc, r11
    f24c: e1a0000a     	mov	r0, r10
    f250: ebfff89e     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1d88
    f254: e1a0000a     	mov	r0, r10
    f258: e59d1004     	ldr	r1, [sp, #0x4]
    f25c: ebfff89b     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1d94
    f260: e1a0000a     	mov	r0, r10
    f264: ebfff7a0     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2180
    f268: eaffffc3     	b	0xf17c <_ZN4QMapI7QStringjE13detach_helperEv+0x63c> @ imm = #-0xf4
    f26c: ebfff7a1     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x217c
    f270: 0000978c     	andeq	r9, r0, r12, lsl #15
    f274: 0000028c     	andeq	r0, r0, r12, lsl #5
    f278: 00000298     	muleq	r0, r8, r2
    f27c: 00006a38     	andeq	r6, r0, r8, lsr r10
    f280: 000069f0     	strdeq	r6, r7, [r0], -r0
    f284: 00006a08     	andeq	r6, r0, r8, lsl #20
    f288: 000069f8     	strdeq	r6, r7, [r0], -r8
    f28c: 000069bc     	strheq	r6, [r0], -r12
    f290: 000069b0     	strheq	r6, [r0], -r0
    f294: 00006950     	andeq	r6, r0, r0, asr r9
    f298: 000068ac     	andeq	r6, r0, r12, lsr #17
    f29c: 0000688c     	andeq	r6, r0, r12, lsl #17
    f2a0: 000067f0     	strdeq	r6, r7, [r0], -r0
    f2a4: 00006830     	andeq	r6, r0, r0, lsr r8

0000f2a8 <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi>:
    f2a8: e59f3098     	ldr	r3, [pc, #0x98]         @ 0xf348 <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi+0xa0>
    f2ac: e59f1098     	ldr	r1, [pc, #0x98]         @ 0xf34c <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi+0xa4>
    f2b0: e08f3003     	add	r3, pc, r3
    f2b4: e59f2094     	ldr	r2, [pc, #0x94]         @ 0xf350 <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi+0xa8>
    f2b8: e92d4070     	push	{r4, r5, r6, lr}
    f2bc: e1a05000     	mov	r5, r0
    f2c0: e7934001     	ldr	r4, [r3, r1]
    f2c4: e24dde82     	sub	sp, sp, #2080
    f2c8: e5940000     	ldr	r0, [r4]
    f2cc: e58d081c     	str	r0, [sp, #0x81c]
    f2d0: e7930002     	ldr	r0, [r3, r2]
    f2d4: e5906008     	ldr	r6, [r0, #0x8]
    f2d8: e3560000     	cmp	r6, #0
    f2dc: 0a000002     	beq	0xf2ec <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi+0x44> @ imm = #0x8
    f2e0: e1d6c0d0     	ldrsb	r12, [r6]
    f2e4: e35c0003     	cmp	r12, #3
    f2e8: ca000008     	bgt	0xf310 <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi+0x68> @ imm = #0x20
    f2ec: e1a00005     	mov	r0, r5
    f2f0: e3e01000     	mvn	r1, #0
    f2f4: ebfffef6     	bl	0xeed4 <_ZN4QMapI7QStringjE13detach_helperEv+0x394> @ imm = #-0x428
    f2f8: e59d581c     	ldr	r5, [sp, #0x81c]
    f2fc: e5943000     	ldr	r3, [r4]
    f300: e1550003     	cmp	r5, r3
    f304: 1a00000e     	bne	0xf344 <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi+0x9c> @ imm = #0x38
    f308: e28dde82     	add	sp, sp, #2080
    f30c: e8bd8070     	pop	{r4, r5, r6, pc}
    f310: e28d6004     	add	r6, sp, #4
    f314: e3a02004     	mov	r2, #4
    f318: e1a01006     	mov	r1, r6
    f31c: ebfff7ea     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2058
    f320: e3500000     	cmp	r0, #0
    f324: dafffff0     	ble	0xf2ec <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi+0x44> @ imm = #-0x40
    f328: e59fe024     	ldr	lr, [pc, #0x24]         @ 0xf354 <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi+0xac>
    f32c: e1a00006     	mov	r0, r6
    f330: e08f100e     	add	r1, pc, lr
    f334: ebfff865     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1e6c
    f338: e1a00006     	mov	r0, r6
    f33c: ebfff76a     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2258
    f340: eaffffe9     	b	0xf2ec <_ZN18CMediaCrashHandler19SigabrtMediaHandlerEi+0x44> @ imm = #-0x5c
    f344: ebfff76b     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2254
    f348: 000093b8     	strheq	r9, [r0], -r8
    f34c: 0000028c     	andeq	r0, r0, r12, lsl #5
    f350: 00000298     	muleq	r0, r8, r2
    f354: 000067d8     	ldrdeq	r6, r7, [r0], -r8

0000f358 <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii>:
    f358: e59f30a4     	ldr	r3, [pc, #0xa4]         @ 0xf404 <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii+0xac>
    f35c: e59f20a4     	ldr	r2, [pc, #0xa4]         @ 0xf408 <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii+0xb0>
    f360: e08f3003     	add	r3, pc, r3
    f364: e92d40f0     	push	{r4, r5, r6, r7, lr}
    f368: e1a06000     	mov	r6, r0
    f36c: e7934002     	ldr	r4, [r3, r2]
    f370: e24dde82     	sub	sp, sp, #2080
    f374: e1a05001     	mov	r5, r1
    f378: e59f108c     	ldr	r1, [pc, #0x8c]         @ 0xf40c <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii+0xb4>
    f37c: e24dd004     	sub	sp, sp, #4
    f380: e5940000     	ldr	r0, [r4]
    f384: e58d081c     	str	r0, [sp, #0x81c]
    f388: e7930001     	ldr	r0, [r3, r1]
    f38c: e590c008     	ldr	r12, [r0, #0x8]
    f390: e35c0000     	cmp	r12, #0
    f394: 0a000002     	beq	0xf3a4 <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii+0x4c> @ imm = #0x8
    f398: e1dce0d0     	ldrsb	lr, [r12]
    f39c: e35e0003     	cmp	lr, #3
    f3a0: ca000009     	bgt	0xf3cc <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii+0x74> @ imm = #0x24
    f3a4: e1a00006     	mov	r0, r6
    f3a8: e1a01005     	mov	r1, r5
    f3ac: ebfffec8     	bl	0xeed4 <_ZN4QMapI7QStringjE13detach_helperEv+0x394> @ imm = #-0x4e0
    f3b0: e59d681c     	ldr	r6, [sp, #0x81c]
    f3b4: e5942000     	ldr	r2, [r4]
    f3b8: e1560002     	cmp	r6, r2
    f3bc: 1a00000f     	bne	0xf400 <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii+0xa8> @ imm = #0x3c
    f3c0: e28dde82     	add	sp, sp, #2080
    f3c4: e28dd004     	add	sp, sp, #4
    f3c8: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
    f3cc: e28d7004     	add	r7, sp, #4
    f3d0: e3a02004     	mov	r2, #4
    f3d4: e1a01007     	mov	r1, r7
    f3d8: ebfff7bb     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2114
    f3dc: e3500000     	cmp	r0, #0
    f3e0: daffffef     	ble	0xf3a4 <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii+0x4c> @ imm = #-0x44
    f3e4: e59f3024     	ldr	r3, [pc, #0x24]         @ 0xf410 <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii+0xb8>
    f3e8: e1a00007     	mov	r0, r7
    f3ec: e08f1003     	add	r1, pc, r3
    f3f0: ebfff836     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1f28
    f3f4: e1a00007     	mov	r0, r7
    f3f8: ebfff73b     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2314
    f3fc: eaffffe8     	b	0xf3a4 <_ZN18CMediaCrashHandler18SigfpeMediaHandlerEii+0x4c> @ imm = #-0x60
    f400: ebfff73c     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2310
    f404: 00009308     	andeq	r9, r0, r8, lsl #6
    f408: 0000028c     	andeq	r0, r0, r12, lsl #5
    f40c: 00000298     	muleq	r0, r8, r2
    f410: 00006744     	andeq	r6, r0, r4, asr #14

0000f414 <_ZN18CMediaCrashHandler18SigillMediaHandlerEi>:
    f414: e59f3098     	ldr	r3, [pc, #0x98]         @ 0xf4b4 <_ZN18CMediaCrashHandler18SigillMediaHandlerEi+0xa0>
    f418: e59f1098     	ldr	r1, [pc, #0x98]         @ 0xf4b8 <_ZN18CMediaCrashHandler18SigillMediaHandlerEi+0xa4>
    f41c: e08f3003     	add	r3, pc, r3
    f420: e59f2094     	ldr	r2, [pc, #0x94]         @ 0xf4bc <_ZN18CMediaCrashHandler18SigillMediaHandlerEi+0xa8>
    f424: e92d4070     	push	{r4, r5, r6, lr}
    f428: e1a05000     	mov	r5, r0
    f42c: e7934001     	ldr	r4, [r3, r1]
    f430: e24dde82     	sub	sp, sp, #2080
    f434: e5940000     	ldr	r0, [r4]
    f438: e58d081c     	str	r0, [sp, #0x81c]
    f43c: e7930002     	ldr	r0, [r3, r2]
    f440: e5906008     	ldr	r6, [r0, #0x8]
    f444: e3560000     	cmp	r6, #0
    f448: 0a000002     	beq	0xf458 <_ZN18CMediaCrashHandler18SigillMediaHandlerEi+0x44> @ imm = #0x8
    f44c: e1d6c0d0     	ldrsb	r12, [r6]
    f450: e35c0003     	cmp	r12, #3
    f454: ca000008     	bgt	0xf47c <_ZN18CMediaCrashHandler18SigillMediaHandlerEi+0x68> @ imm = #0x20
    f458: e1a00005     	mov	r0, r5
    f45c: e3e01000     	mvn	r1, #0
    f460: ebfffe9b     	bl	0xeed4 <_ZN4QMapI7QStringjE13detach_helperEv+0x394> @ imm = #-0x594
    f464: e59d581c     	ldr	r5, [sp, #0x81c]
    f468: e5943000     	ldr	r3, [r4]
    f46c: e1550003     	cmp	r5, r3
    f470: 1a00000e     	bne	0xf4b0 <_ZN18CMediaCrashHandler18SigillMediaHandlerEi+0x9c> @ imm = #0x38
    f474: e28dde82     	add	sp, sp, #2080
    f478: e8bd8070     	pop	{r4, r5, r6, pc}
    f47c: e28d6004     	add	r6, sp, #4
    f480: e3a02004     	mov	r2, #4
    f484: e1a01006     	mov	r1, r6
    f488: ebfff78f     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x21c4
    f48c: e3500000     	cmp	r0, #0
    f490: dafffff0     	ble	0xf458 <_ZN18CMediaCrashHandler18SigillMediaHandlerEi+0x44> @ imm = #-0x40
    f494: e59fe024     	ldr	lr, [pc, #0x24]         @ 0xf4c0 <_ZN18CMediaCrashHandler18SigillMediaHandlerEi+0xac>
    f498: e1a00006     	mov	r0, r6
    f49c: e08f100e     	add	r1, pc, lr
    f4a0: ebfff80a     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x1fd8
    f4a4: e1a00006     	mov	r0, r6
    f4a8: ebfff70f     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x23c4
    f4ac: eaffffe9     	b	0xf458 <_ZN18CMediaCrashHandler18SigillMediaHandlerEi+0x44> @ imm = #-0x5c
    f4b0: ebfff710     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x23c0
    f4b4: 0000924c     	andeq	r9, r0, r12, asr #4
    f4b8: 0000028c     	andeq	r0, r0, r12, lsl #5
    f4bc: 00000298     	muleq	r0, r8, r2
    f4c0: 000066bc     	strheq	r6, [r0], -r12

0000f4c4 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi>:
    f4c4: e59f3098     	ldr	r3, [pc, #0x98]         @ 0xf564 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0xa0>
    f4c8: e59f1098     	ldr	r1, [pc, #0x98]         @ 0xf568 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0xa4>
    f4cc: e08f3003     	add	r3, pc, r3
    f4d0: e59f2094     	ldr	r2, [pc, #0x94]         @ 0xf56c <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0xa8>
    f4d4: e92d4070     	push	{r4, r5, r6, lr}
    f4d8: e1a05000     	mov	r5, r0
    f4dc: e7934001     	ldr	r4, [r3, r1]
    f4e0: e24dde82     	sub	sp, sp, #2080
    f4e4: e5940000     	ldr	r0, [r4]
    f4e8: e58d081c     	str	r0, [sp, #0x81c]
    f4ec: e7930002     	ldr	r0, [r3, r2]
    f4f0: e5906008     	ldr	r6, [r0, #0x8]
    f4f4: e3560000     	cmp	r6, #0
    f4f8: 0a000002     	beq	0xf508 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x44> @ imm = #0x8
    f4fc: e1d6c0d0     	ldrsb	r12, [r6]
    f500: e35c0003     	cmp	r12, #3
    f504: ca000008     	bgt	0xf52c <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x68> @ imm = #0x20
    f508: e1a00005     	mov	r0, r5
    f50c: e3e01000     	mvn	r1, #0
    f510: ebfffe6f     	bl	0xeed4 <_ZN4QMapI7QStringjE13detach_helperEv+0x394> @ imm = #-0x644
    f514: e59d581c     	ldr	r5, [sp, #0x81c]
    f518: e5943000     	ldr	r3, [r4]
    f51c: e1550003     	cmp	r5, r3
    f520: 1a00000e     	bne	0xf560 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x9c> @ imm = #0x38
    f524: e28dde82     	add	sp, sp, #2080
    f528: e8bd8070     	pop	{r4, r5, r6, pc}
    f52c: e28d6004     	add	r6, sp, #4
    f530: e3a02004     	mov	r2, #4
    f534: e1a01006     	mov	r1, r6
    f538: ebfff763     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2274
    f53c: e3500000     	cmp	r0, #0
    f540: dafffff0     	ble	0xf508 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x44> @ imm = #-0x40
    f544: e59fe024     	ldr	lr, [pc, #0x24]         @ 0xf570 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0xac>
    f548: e1a00006     	mov	r0, r6
    f54c: e08f100e     	add	r1, pc, lr
    f550: ebfff7de     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2088
    f554: e1a00006     	mov	r0, r6
    f558: ebfff6e3     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2474
    f55c: eaffffe9     	b	0xf508 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x44> @ imm = #-0x5c
    f560: ebfff6e4     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2470
    f564: 0000919c     	muleq	r0, r12, r1
    f568: 0000028c     	andeq	r0, r0, r12, lsl #5
    f56c: 00000298     	muleq	r0, r8, r2
    f570: 00006634     	andeq	r6, r0, r4, lsr r6
    f574: e59f3098     	ldr	r3, [pc, #0x98]         @ 0xf614 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x150>
    f578: e59f1098     	ldr	r1, [pc, #0x98]         @ 0xf618 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x154>
    f57c: e08f3003     	add	r3, pc, r3
    f580: e59f2094     	ldr	r2, [pc, #0x94]         @ 0xf61c <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x158>
    f584: e92d4070     	push	{r4, r5, r6, lr}
    f588: e1a05000     	mov	r5, r0
    f58c: e7934001     	ldr	r4, [r3, r1]
    f590: e24dde82     	sub	sp, sp, #2080
    f594: e5940000     	ldr	r0, [r4]
    f598: e58d081c     	str	r0, [sp, #0x81c]
    f59c: e7930002     	ldr	r0, [r3, r2]
    f5a0: e5906008     	ldr	r6, [r0, #0x8]
    f5a4: e3560000     	cmp	r6, #0
    f5a8: 0a000002     	beq	0xf5b8 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0xf4> @ imm = #0x8
    f5ac: e1d6c0d0     	ldrsb	r12, [r6]
    f5b0: e35c0003     	cmp	r12, #3
    f5b4: ca000008     	bgt	0xf5dc <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x118> @ imm = #0x20
    f5b8: e1a00005     	mov	r0, r5
    f5bc: e3e01000     	mvn	r1, #0
    f5c0: ebfffe43     	bl	0xeed4 <_ZN4QMapI7QStringjE13detach_helperEv+0x394> @ imm = #-0x6f4
    f5c4: e59d581c     	ldr	r5, [sp, #0x81c]
    f5c8: e5943000     	ldr	r3, [r4]
    f5cc: e1550003     	cmp	r5, r3
    f5d0: 1a00000e     	bne	0xf610 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x14c> @ imm = #0x38
    f5d4: e28dde82     	add	sp, sp, #2080
    f5d8: e8bd8070     	pop	{r4, r5, r6, pc}
    f5dc: e28d6004     	add	r6, sp, #4
    f5e0: e3a02004     	mov	r2, #4
    f5e4: e1a01006     	mov	r1, r6
    f5e8: ebfff737     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2324
    f5ec: e3500000     	cmp	r0, #0
    f5f0: dafffff0     	ble	0xf5b8 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0xf4> @ imm = #-0x40
    f5f4: e59fe024     	ldr	lr, [pc, #0x24]         @ 0xf620 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x15c>
    f5f8: e1a00006     	mov	r0, r6
    f5fc: e08f100e     	add	r1, pc, lr
    f600: ebfff7b2     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2138
    f604: e1a00006     	mov	r0, r6
    f608: ebfff6b7     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2524
    f60c: eaffffe9     	b	0xf5b8 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0xf4> @ imm = #-0x5c
    f610: ebfff6b8     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2520
    f614: 000090ec     	andeq	r9, r0, r12, ror #1
    f618: 0000028c     	andeq	r0, r0, r12, lsl #5
    f61c: 00000298     	muleq	r0, r8, r2
    f620: 000065ac     	andeq	r6, r0, r12, lsr #11
    f624: e59f3098     	ldr	r3, [pc, #0x98]         @ 0xf6c4 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x200>
    f628: e59f1098     	ldr	r1, [pc, #0x98]         @ 0xf6c8 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x204>
    f62c: e08f3003     	add	r3, pc, r3
    f630: e59f2094     	ldr	r2, [pc, #0x94]         @ 0xf6cc <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x208>
    f634: e92d4070     	push	{r4, r5, r6, lr}
    f638: e1a05000     	mov	r5, r0
    f63c: e7934001     	ldr	r4, [r3, r1]
    f640: e24dde82     	sub	sp, sp, #2080
    f644: e5940000     	ldr	r0, [r4]
    f648: e58d081c     	str	r0, [sp, #0x81c]
    f64c: e7930002     	ldr	r0, [r3, r2]
    f650: e5906008     	ldr	r6, [r0, #0x8]
    f654: e3560000     	cmp	r6, #0
    f658: 0a000002     	beq	0xf668 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x1a4> @ imm = #0x8
    f65c: e1d6c0d0     	ldrsb	r12, [r6]
    f660: e35c0003     	cmp	r12, #3
    f664: ca000008     	bgt	0xf68c <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x1c8> @ imm = #0x20
    f668: e1a00005     	mov	r0, r5
    f66c: e3e01000     	mvn	r1, #0
    f670: ebfffe17     	bl	0xeed4 <_ZN4QMapI7QStringjE13detach_helperEv+0x394> @ imm = #-0x7a4
    f674: e59d581c     	ldr	r5, [sp, #0x81c]
    f678: e5943000     	ldr	r3, [r4]
    f67c: e1550003     	cmp	r5, r3
    f680: 1a00000e     	bne	0xf6c0 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x1fc> @ imm = #0x38
    f684: e28dde82     	add	sp, sp, #2080
    f688: e8bd8070     	pop	{r4, r5, r6, pc}
    f68c: e28d6004     	add	r6, sp, #4
    f690: e3a02004     	mov	r2, #4
    f694: e1a01006     	mov	r1, r6
    f698: ebfff70b     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x23d4
    f69c: e3500000     	cmp	r0, #0
    f6a0: dafffff0     	ble	0xf668 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x1a4> @ imm = #-0x40
    f6a4: e59fe024     	ldr	lr, [pc, #0x24]         @ 0xf6d0 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x20c>
    f6a8: e1a00006     	mov	r0, r6
    f6ac: e08f100e     	add	r1, pc, lr
    f6b0: ebfff786     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x21e8
    f6b4: e1a00006     	mov	r0, r6
    f6b8: ebfff68b     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x25d4
    f6bc: eaffffe9     	b	0xf668 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x1a4> @ imm = #-0x5c
    f6c0: ebfff68c     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x25d0
    f6c4: 0000903c     	andeq	r9, r0, r12, lsr r0
    f6c8: 0000028c     	andeq	r0, r0, r12, lsl #5
    f6cc: 00000298     	muleq	r0, r8, r2
    f6d0: 00006524     	andeq	r6, r0, r4, lsr #10
    f6d4: e92d4070     	push	{r4, r5, r6, lr}
    f6d8: e24dde82     	sub	sp, sp, #2080
    f6dc: e59f4090     	ldr	r4, [pc, #0x90]         @ 0xf774 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x2b0>
    f6e0: e59f2090     	ldr	r2, [pc, #0x90]         @ 0xf778 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x2b4>
    f6e4: e08f4004     	add	r4, pc, r4
    f6e8: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0xf77c <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x2b8>
    f6ec: e7945002     	ldr	r5, [r4, r2]
    f6f0: e5950000     	ldr	r0, [r5]
    f6f4: e58d081c     	str	r0, [sp, #0x81c]
    f6f8: e7940003     	ldr	r0, [r4, r3]
    f6fc: e5901008     	ldr	r1, [r0, #0x8]
    f700: e3510000     	cmp	r1, #0
    f704: 0a000002     	beq	0xf714 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x250> @ imm = #0x8
    f708: e1d160d0     	ldrsb	r6, [r1]
    f70c: e3560003     	cmp	r6, #3
    f710: ca000009     	bgt	0xf73c <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x278> @ imm = #0x24
    f714: e59fe064     	ldr	lr, [pc, #0x64]         @ 0xf780 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x2bc>
    f718: e3a00006     	mov	r0, #6
    f71c: e794100e     	ldr	r1, [r4, lr]
    f720: ebfff6aa     	bl	0xd1d0 <signal@plt>     @ imm = #-0x2558
    f724: e59d481c     	ldr	r4, [sp, #0x81c]
    f728: e5952000     	ldr	r2, [r5]
    f72c: e1540002     	cmp	r4, r2
    f730: 1a00000e     	bne	0xf770 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x2ac> @ imm = #0x38
    f734: e28dde82     	add	sp, sp, #2080
    f738: e8bd8070     	pop	{r4, r5, r6, pc}
    f73c: e28d6004     	add	r6, sp, #4
    f740: e3a02004     	mov	r2, #4
    f744: e1a01006     	mov	r1, r6
    f748: ebfff6df     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2484
    f74c: e3500000     	cmp	r0, #0
    f750: daffffef     	ble	0xf714 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x250> @ imm = #-0x44
    f754: e59fc028     	ldr	r12, [pc, #0x28]        @ 0xf784 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x2c0>
    f758: e1a00006     	mov	r0, r6
    f75c: e08f100c     	add	r1, pc, r12
    f760: ebfff75a     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2298
    f764: e1a00006     	mov	r0, r6
    f768: ebfff65f     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2684
    f76c: eaffffe8     	b	0xf714 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x250> @ imm = #-0x60
    f770: ebfff660     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2680
    f774: 00008f84     	andeq	r8, r0, r4, lsl #31
    f778: 0000028c     	andeq	r0, r0, r12, lsl #5
    f77c: 00000298     	muleq	r0, r8, r2
    f780: 00000248     	andeq	r0, r0, r8, asr #4
    f784: 0000649c     	muleq	r0, r12, r4
    f788: e92d4070     	push	{r4, r5, r6, lr}
    f78c: e24dde82     	sub	sp, sp, #2080
    f790: e59f40b0     	ldr	r4, [pc, #0xb0]         @ 0xf848 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x384>
    f794: e59f20b0     	ldr	r2, [pc, #0xb0]         @ 0xf84c <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x388>
    f798: e08f4004     	add	r4, pc, r4
    f79c: e59f30ac     	ldr	r3, [pc, #0xac]         @ 0xf850 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x38c>
    f7a0: e7945002     	ldr	r5, [r4, r2]
    f7a4: e5950000     	ldr	r0, [r5]
    f7a8: e58d081c     	str	r0, [sp, #0x81c]
    f7ac: e7940003     	ldr	r0, [r4, r3]
    f7b0: e5901008     	ldr	r1, [r0, #0x8]
    f7b4: e3510000     	cmp	r1, #0
    f7b8: 0a000002     	beq	0xf7c8 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x304> @ imm = #0x8
    f7bc: e1d160d0     	ldrsb	r6, [r1]
    f7c0: e3560003     	cmp	r6, #3
    f7c4: ca000011     	bgt	0xf810 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x34c> @ imm = #0x44
    f7c8: e59fe084     	ldr	lr, [pc, #0x84]         @ 0xf854 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x390>
    f7cc: e3a00008     	mov	r0, #8
    f7d0: e794100e     	ldr	r1, [r4, lr]
    f7d4: ebfff67d     	bl	0xd1d0 <signal@plt>     @ imm = #-0x260c
    f7d8: e59f2078     	ldr	r2, [pc, #0x78]         @ 0xf858 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x394>
    f7dc: e3a00004     	mov	r0, #4
    f7e0: e7941002     	ldr	r1, [r4, r2]
    f7e4: ebfff679     	bl	0xd1d0 <signal@plt>     @ imm = #-0x261c
    f7e8: e59f306c     	ldr	r3, [pc, #0x6c]         @ 0xf85c <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x398>
    f7ec: e3a0000b     	mov	r0, #11
    f7f0: e7941003     	ldr	r1, [r4, r3]
    f7f4: ebfff675     	bl	0xd1d0 <signal@plt>     @ imm = #-0x262c
    f7f8: e59d481c     	ldr	r4, [sp, #0x81c]
    f7fc: e5955000     	ldr	r5, [r5]
    f800: e1540005     	cmp	r4, r5
    f804: 1a00000e     	bne	0xf844 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x380> @ imm = #0x38
    f808: e28dde82     	add	sp, sp, #2080
    f80c: e8bd8070     	pop	{r4, r5, r6, pc}
    f810: e28d6004     	add	r6, sp, #4
    f814: e3a02004     	mov	r2, #4
    f818: e1a01006     	mov	r1, r6
    f81c: ebfff6aa     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2558
    f820: e3500000     	cmp	r0, #0
    f824: daffffe7     	ble	0xf7c8 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x304> @ imm = #-0x64
    f828: e59fc030     	ldr	r12, [pc, #0x30]        @ 0xf860 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x39c>
    f82c: e1a00006     	mov	r0, r6
    f830: e08f100c     	add	r1, pc, r12
    f834: ebfff725     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x236c
    f838: e1a00006     	mov	r0, r6
    f83c: ebfff62a     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2758
    f840: eaffffe0     	b	0xf7c8 <_ZN18CMediaCrashHandler19SigsegvMediaHandlerEi+0x304> @ imm = #-0x80
    f844: ebfff62b     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2754
    f848: 00008ed0     	ldrdeq	r8, r9, [r0], -r0
    f84c: 0000028c     	andeq	r0, r0, r12, lsl #5
    f850: 00000298     	muleq	r0, r8, r2
    f854: 000002a4     	andeq	r0, r0, r4, lsr #5
    f858: 000001bc     	strheq	r0, [r0], -r12
    f85c: 00000264     	andeq	r0, r0, r4, ror #4
    f860: 000063f8     	strdeq	r6, r7, [r0], -r8

0000f864 <_ZN10CMediaMain8startATPEv>:
    f864: e59f3094     	ldr	r3, [pc, #0x94]         @ 0xf900 <_ZN10CMediaMain8startATPEv+0x9c>
    f868: e59f1094     	ldr	r1, [pc, #0x94]         @ 0xf904 <_ZN10CMediaMain8startATPEv+0xa0>
    f86c: e08f3003     	add	r3, pc, r3
    f870: e59f2090     	ldr	r2, [pc, #0x90]         @ 0xf908 <_ZN10CMediaMain8startATPEv+0xa4>
    f874: e92d4030     	push	{r4, r5, lr}
    f878: e24dde82     	sub	sp, sp, #2080
    f87c: e7934001     	ldr	r4, [r3, r1]
    f880: e24dd004     	sub	sp, sp, #4
    f884: e5940000     	ldr	r0, [r4]
    f888: e58d081c     	str	r0, [sp, #0x81c]
    f88c: e7930002     	ldr	r0, [r3, r2]
    f890: e5905008     	ldr	r5, [r0, #0x8]
    f894: e3550000     	cmp	r5, #0
    f898: 0a000002     	beq	0xf8a8 <_ZN10CMediaMain8startATPEv+0x44> @ imm = #0x8
    f89c: e1d5c0d0     	ldrsb	r12, [r5]
    f8a0: e35c0003     	cmp	r12, #3
    f8a4: ca000007     	bgt	0xf8c8 <_ZN10CMediaMain8startATPEv+0x64> @ imm = #0x1c
    f8a8: ebfff88c     	bl	0xdae0 <.text+0x5d4>    @ imm = #-0x1dd0
    f8ac: e59d181c     	ldr	r1, [sp, #0x81c]
    f8b0: e5943000     	ldr	r3, [r4]
    f8b4: e1510003     	cmp	r1, r3
    f8b8: 1a00000f     	bne	0xf8fc <_ZN10CMediaMain8startATPEv+0x98> @ imm = #0x3c
    f8bc: e28dde82     	add	sp, sp, #2080
    f8c0: e28dd004     	add	sp, sp, #4
    f8c4: e8bd8030     	pop	{r4, r5, pc}
    f8c8: e28d5004     	add	r5, sp, #4
    f8cc: e3a02004     	mov	r2, #4
    f8d0: e1a01005     	mov	r1, r5
    f8d4: ebfff67c     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2610
    f8d8: e3500000     	cmp	r0, #0
    f8dc: dafffff1     	ble	0xf8a8 <_ZN10CMediaMain8startATPEv+0x44> @ imm = #-0x3c
    f8e0: e59fe024     	ldr	lr, [pc, #0x24]         @ 0xf90c <_ZN10CMediaMain8startATPEv+0xa8>
    f8e4: e1a00005     	mov	r0, r5
    f8e8: e08f100e     	add	r1, pc, lr
    f8ec: ebfff6f7     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2424
    f8f0: e1a00005     	mov	r0, r5
    f8f4: ebfff5fc     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2810
    f8f8: eaffffea     	b	0xf8a8 <_ZN10CMediaMain8startATPEv+0x44> @ imm = #-0x58
    f8fc: ebfff5fd     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x280c
    f900: 00008dfc     	strdeq	r8, r9, [r0], -r12
    f904: 0000028c     	andeq	r0, r0, r12, lsl #5
    f908: 00000298     	muleq	r0, r8, r2
    f90c: 00006370     	andeq	r6, r0, r0, ror r3
    f910: e59f3094     	ldr	r3, [pc, #0x94]         @ 0xf9ac <_ZN10CMediaMain8startATPEv+0x148>
    f914: e59f1094     	ldr	r1, [pc, #0x94]         @ 0xf9b0 <_ZN10CMediaMain8startATPEv+0x14c>
    f918: e08f3003     	add	r3, pc, r3
    f91c: e59f2090     	ldr	r2, [pc, #0x90]         @ 0xf9b4 <_ZN10CMediaMain8startATPEv+0x150>
    f920: e92d4070     	push	{r4, r5, r6, lr}
    f924: e1a05000     	mov	r5, r0
    f928: e7934001     	ldr	r4, [r3, r1]
    f92c: e24dde82     	sub	sp, sp, #2080
    f930: e5940000     	ldr	r0, [r4]
    f934: e58d081c     	str	r0, [sp, #0x81c]
    f938: e7930002     	ldr	r0, [r3, r2]
    f93c: e5906008     	ldr	r6, [r0, #0x8]
    f940: e3560000     	cmp	r6, #0
    f944: 0a000002     	beq	0xf954 <_ZN10CMediaMain8startATPEv+0xf0> @ imm = #0x8
    f948: e1d6c0d0     	ldrsb	r12, [r6]
    f94c: e35c0003     	cmp	r12, #3
    f950: ca000007     	bgt	0xf974 <_ZN10CMediaMain8startATPEv+0x110> @ imm = #0x1c
    f954: e5950024     	ldr	r0, [r5, #0x24]
    f958: ebfff5e0     	bl	0xd0e0 <_ZN11HmiAfwkBase20emitPauseApplicationEv@plt> @ imm = #-0x2880
    f95c: e59d581c     	ldr	r5, [sp, #0x81c]
    f960: e5943000     	ldr	r3, [r4]
    f964: e1550003     	cmp	r5, r3
    f968: 1a00000e     	bne	0xf9a8 <_ZN10CMediaMain8startATPEv+0x144> @ imm = #0x38
    f96c: e28dde82     	add	sp, sp, #2080
    f970: e8bd8070     	pop	{r4, r5, r6, pc}
    f974: e28d6004     	add	r6, sp, #4
    f978: e3a02004     	mov	r2, #4
    f97c: e1a01006     	mov	r1, r6
    f980: ebfff651     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x26bc
    f984: e3500000     	cmp	r0, #0
    f988: dafffff1     	ble	0xf954 <_ZN10CMediaMain8startATPEv+0xf0> @ imm = #-0x3c
    f98c: e59fe024     	ldr	lr, [pc, #0x24]         @ 0xf9b8 <_ZN10CMediaMain8startATPEv+0x154>
    f990: e1a00006     	mov	r0, r6
    f994: e08f100e     	add	r1, pc, lr
    f998: ebfff6cc     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x24d0
    f99c: e1a00006     	mov	r0, r6
    f9a0: ebfff5d1     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x28bc
    f9a4: eaffffea     	b	0xf954 <_ZN10CMediaMain8startATPEv+0xf0> @ imm = #-0x58
    f9a8: ebfff5d2     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x28b8
    f9ac: 00008d50     	andeq	r8, r0, r0, asr sp
    f9b0: 0000028c     	andeq	r0, r0, r12, lsl #5
    f9b4: 00000298     	muleq	r0, r8, r2
    f9b8: 000062f0     	strdeq	r6, r7, [r0], -r0
    f9bc: e59f3094     	ldr	r3, [pc, #0x94]         @ 0xfa58 <_ZN10CMediaMain8startATPEv+0x1f4>
    f9c0: e59f1094     	ldr	r1, [pc, #0x94]         @ 0xfa5c <_ZN10CMediaMain8startATPEv+0x1f8>
    f9c4: e08f3003     	add	r3, pc, r3
    f9c8: e59f2090     	ldr	r2, [pc, #0x90]         @ 0xfa60 <_ZN10CMediaMain8startATPEv+0x1fc>
    f9cc: e92d4070     	push	{r4, r5, r6, lr}
    f9d0: e1a05000     	mov	r5, r0
    f9d4: e7934001     	ldr	r4, [r3, r1]
    f9d8: e24dde82     	sub	sp, sp, #2080
    f9dc: e5940000     	ldr	r0, [r4]
    f9e0: e58d081c     	str	r0, [sp, #0x81c]
    f9e4: e7930002     	ldr	r0, [r3, r2]
    f9e8: e5906008     	ldr	r6, [r0, #0x8]
    f9ec: e3560000     	cmp	r6, #0
    f9f0: 0a000002     	beq	0xfa00 <_ZN10CMediaMain8startATPEv+0x19c> @ imm = #0x8
    f9f4: e1d6c0d0     	ldrsb	r12, [r6]
    f9f8: e35c0003     	cmp	r12, #3
    f9fc: ca000007     	bgt	0xfa20 <_ZN10CMediaMain8startATPEv+0x1bc> @ imm = #0x1c
    fa00: e5950024     	ldr	r0, [r5, #0x24]
    fa04: ebfff66f     	bl	0xd3c8 <_ZN11HmiAfwkBase20emitStartApplicationEv@plt> @ imm = #-0x2644
    fa08: e59d581c     	ldr	r5, [sp, #0x81c]
    fa0c: e5943000     	ldr	r3, [r4]
    fa10: e1550003     	cmp	r5, r3
    fa14: 1a00000e     	bne	0xfa54 <_ZN10CMediaMain8startATPEv+0x1f0> @ imm = #0x38
    fa18: e28dde82     	add	sp, sp, #2080
    fa1c: e8bd8070     	pop	{r4, r5, r6, pc}
    fa20: e28d6004     	add	r6, sp, #4
    fa24: e3a02004     	mov	r2, #4
    fa28: e1a01006     	mov	r1, r6
    fa2c: ebfff626     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2768
    fa30: e3500000     	cmp	r0, #0
    fa34: dafffff1     	ble	0xfa00 <_ZN10CMediaMain8startATPEv+0x19c> @ imm = #-0x3c
    fa38: e59fe024     	ldr	lr, [pc, #0x24]         @ 0xfa64 <_ZN10CMediaMain8startATPEv+0x200>
    fa3c: e1a00006     	mov	r0, r6
    fa40: e08f100e     	add	r1, pc, lr
    fa44: ebfff6a1     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x257c
    fa48: e1a00006     	mov	r0, r6
    fa4c: ebfff5a6     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2968
    fa50: eaffffea     	b	0xfa00 <_ZN10CMediaMain8startATPEv+0x19c> @ imm = #-0x58
    fa54: ebfff5a7     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2964
    fa58: 00008ca4     	andeq	r8, r0, r4, lsr #25
    fa5c: 0000028c     	andeq	r0, r0, r12, lsl #5
    fa60: 00000298     	muleq	r0, r8, r2
    fa64: 00006268     	andeq	r6, r0, r8, ror #4
    fa68: e59fc0b0     	ldr	r12, [pc, #0xb0]        @ 0xfb20 <_ZN10CMediaMain8startATPEv+0x2bc>
    fa6c: e59f10b0     	ldr	r1, [pc, #0xb0]         @ 0xfb24 <_ZN10CMediaMain8startATPEv+0x2c0>
    fa70: e08fc00c     	add	r12, pc, r12
    fa74: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
    fa78: e1a05002     	mov	r5, r2
    fa7c: e79c4001     	ldr	r4, [r12, r1]
    fa80: e1a07003     	mov	r7, r3
    fa84: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0xfb28 <_ZN10CMediaMain8startATPEv+0x2c4>
    fa88: e24dde82     	sub	sp, sp, #2080
    fa8c: e1a06000     	mov	r6, r0
    fa90: e5943000     	ldr	r3, [r4]
    fa94: e58d381c     	str	r3, [sp, #0x81c]
    fa98: e79c0002     	ldr	r0, [r12, r2]
    fa9c: e5908008     	ldr	r8, [r0, #0x8]
    faa0: e3580000     	cmp	r8, #0
    faa4: 0a000002     	beq	0xfab4 <_ZN10CMediaMain8startATPEv+0x250> @ imm = #0x8
    faa8: e1d8e0d0     	ldrsb	lr, [r8]
    faac: e35e0003     	cmp	lr, #3
    fab0: ca000009     	bgt	0xfadc <_ZN10CMediaMain8startATPEv+0x278> @ imm = #0x24
    fab4: e5960024     	ldr	r0, [r6, #0x24]
    fab8: e1a02005     	mov	r2, r5
    fabc: e1a03007     	mov	r3, r7
    fac0: ebfff583     	bl	0xd0d4 <_ZN11HmiAfwkBase20emitRegistrationDoneEy@plt> @ imm = #-0x29f4
    fac4: e59d081c     	ldr	r0, [sp, #0x81c]
    fac8: e5946000     	ldr	r6, [r4]
    facc: e1500006     	cmp	r0, r6
    fad0: 1a000011     	bne	0xfb1c <_ZN10CMediaMain8startATPEv+0x2b8> @ imm = #0x44
    fad4: e28dde82     	add	sp, sp, #2080
    fad8: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
    fadc: e28d8004     	add	r8, sp, #4
    fae0: e3a02004     	mov	r2, #4
    fae4: e1a01008     	mov	r1, r8
    fae8: ebfff5f7     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2824
    faec: e3500000     	cmp	r0, #0
    faf0: daffffef     	ble	0xfab4 <_ZN10CMediaMain8startATPEv+0x250> @ imm = #-0x44
    faf4: e59fc030     	ldr	r12, [pc, #0x30]        @ 0xfb2c <_ZN10CMediaMain8startATPEv+0x2c8>
    faf8: e1a00008     	mov	r0, r8
    fafc: e08f100c     	add	r1, pc, r12
    fb00: ebfff672     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2638
    fb04: e1a00008     	mov	r0, r8
    fb08: e1a01005     	mov	r1, r5
    fb0c: ebfff672     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x2638
    fb10: e1a00008     	mov	r0, r8
    fb14: ebfff574     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2a30
    fb18: eaffffe5     	b	0xfab4 <_ZN10CMediaMain8startATPEv+0x250> @ imm = #-0x6c
    fb1c: ebfff575     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2a2c
    fb20: 00008bf8     	strdeq	r8, r9, [r0], -r8
    fb24: 0000028c     	andeq	r0, r0, r12, lsl #5
    fb28: 00000298     	muleq	r0, r8, r2
    fb2c: 000061d0     	ldrdeq	r6, r7, [r0], -r0
    fb30: e59f3108     	ldr	r3, [pc, #0x108]        @ 0xfc40 <_ZN10CMediaMain8startATPEv+0x3dc>
    fb34: e59f2108     	ldr	r2, [pc, #0x108]        @ 0xfc44 <_ZN10CMediaMain8startATPEv+0x3e0>
    fb38: e08f3003     	add	r3, pc, r3
    fb3c: e92d40f0     	push	{r4, r5, r6, r7, lr}
    fb40: e1a04000     	mov	r4, r0
    fb44: e7936002     	ldr	r6, [r3, r2]
    fb48: e24dde82     	sub	sp, sp, #2080
    fb4c: e1a05001     	mov	r5, r1
    fb50: e59f10f0     	ldr	r1, [pc, #0xf0]         @ 0xfc48 <_ZN10CMediaMain8startATPEv+0x3e4>
    fb54: e24dd004     	sub	sp, sp, #4
    fb58: e5960000     	ldr	r0, [r6]
    fb5c: e58d081c     	str	r0, [sp, #0x81c]
    fb60: e7930001     	ldr	r0, [r3, r1]
    fb64: e590c008     	ldr	r12, [r0, #0x8]
    fb68: e35c0000     	cmp	r12, #0
    fb6c: 0a000002     	beq	0xfb7c <_ZN10CMediaMain8startATPEv+0x318> @ imm = #0x8
    fb70: e1dce0d0     	ldrsb	lr, [r12]
    fb74: e35e0003     	cmp	lr, #3
    fb78: ca00001f     	bgt	0xfbfc <_ZN10CMediaMain8startATPEv+0x398> @ imm = #0x7c
    fb7c: e5940024     	ldr	r0, [r4, #0x24]
    fb80: e1a01005     	mov	r1, r5
    fb84: ebfff64b     	bl	0xd4b8 <_ZN11HmiAfwkBase18emitContextChangedERKN26NApplicationControlService19SApplicationContextE@plt> @ imm = #-0x26d4
    fb88: e5952000     	ldr	r2, [r5]
    fb8c: e3520001     	cmp	r2, #1
    fb90: 0a000014     	beq	0xfbe8 <_ZN10CMediaMain8startATPEv+0x384> @ imm = #0x50
    fb94: e3520002     	cmp	r2, #2
    fb98: 0a00000d     	beq	0xfbd4 <_ZN10CMediaMain8startATPEv+0x370> @ imm = #0x34
    fb9c: e3520000     	cmp	r2, #0
    fba0: 0a000006     	beq	0xfbc0 <_ZN10CMediaMain8startATPEv+0x35c> @ imm = #0x18
    fba4: e59d081c     	ldr	r0, [sp, #0x81c]
    fba8: e5966000     	ldr	r6, [r6]
    fbac: e1500006     	cmp	r0, r6
    fbb0: 1a000021     	bne	0xfc3c <_ZN10CMediaMain8startATPEv+0x3d8> @ imm = #0x84
    fbb4: e28dde82     	add	sp, sp, #2080
    fbb8: e28dd004     	add	sp, sp, #4
    fbbc: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
    fbc0: e5945000     	ldr	r5, [r4]
    fbc4: e1a00004     	mov	r0, r4
    fbc8: e5954034     	ldr	r4, [r5, #0x34]
    fbcc: e12fff34     	blx	r4
    fbd0: eafffff3     	b	0xfba4 <_ZN10CMediaMain8startATPEv+0x340> @ imm = #-0x34
    fbd4: e5941000     	ldr	r1, [r4]
    fbd8: e1a00004     	mov	r0, r4
    fbdc: e591c030     	ldr	r12, [r1, #0x30]
    fbe0: e12fff3c     	blx	r12
    fbe4: eaffffee     	b	0xfba4 <_ZN10CMediaMain8startATPEv+0x340> @ imm = #-0x48
    fbe8: e594e000     	ldr	lr, [r4]
    fbec: e1a00004     	mov	r0, r4
    fbf0: e59e7038     	ldr	r7, [lr, #0x38]
    fbf4: e12fff37     	blx	r7
    fbf8: eaffffe9     	b	0xfba4 <_ZN10CMediaMain8startATPEv+0x340> @ imm = #-0x5c
    fbfc: e28d7004     	add	r7, sp, #4
    fc00: e3a02004     	mov	r2, #4
    fc04: e1a01007     	mov	r1, r7
    fc08: ebfff5af     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2944
    fc0c: e3500000     	cmp	r0, #0
    fc10: daffffd9     	ble	0xfb7c <_ZN10CMediaMain8startATPEv+0x318> @ imm = #-0x9c
    fc14: e59f3030     	ldr	r3, [pc, #0x30]         @ 0xfc4c <_ZN10CMediaMain8startATPEv+0x3e8>
    fc18: e1a00007     	mov	r0, r7
    fc1c: e08f1003     	add	r1, pc, r3
    fc20: ebfff62a     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2758
    fc24: e1a00007     	mov	r0, r7
    fc28: e5951000     	ldr	r1, [r5]
    fc2c: ebfff534     	bl	0xd104 <dlt_user_log_write_uint@plt> @ imm = #-0x2b30
    fc30: e1a00007     	mov	r0, r7
    fc34: ebfff52c     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2b50
    fc38: eaffffcf     	b	0xfb7c <_ZN10CMediaMain8startATPEv+0x318> @ imm = #-0xc4
    fc3c: ebfff52d     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2b4c
    fc40: 00008b30     	andeq	r8, r0, r0, lsr r11
    fc44: 0000028c     	andeq	r0, r0, r12, lsl #5
    fc48: 00000298     	muleq	r0, r8, r2
    fc4c: 000060e8     	andeq	r6, r0, r8, ror #1
    fc50: e59f30c0     	ldr	r3, [pc, #0xc0]         @ 0xfd18 <_ZN10CMediaMain8startATPEv+0x4b4>
    fc54: e59f20c0     	ldr	r2, [pc, #0xc0]         @ 0xfd1c <_ZN10CMediaMain8startATPEv+0x4b8>
    fc58: e08f3003     	add	r3, pc, r3
    fc5c: e92d40f0     	push	{r4, r5, r6, r7, lr}
    fc60: e1a04000     	mov	r4, r0
    fc64: e7935002     	ldr	r5, [r3, r2]
    fc68: e24dde82     	sub	sp, sp, #2080
    fc6c: e1a06001     	mov	r6, r1
    fc70: e59f10a8     	ldr	r1, [pc, #0xa8]         @ 0xfd20 <_ZN10CMediaMain8startATPEv+0x4bc>
    fc74: e24dd004     	sub	sp, sp, #4
    fc78: e5950000     	ldr	r0, [r5]
    fc7c: e58d081c     	str	r0, [sp, #0x81c]
    fc80: e7930001     	ldr	r0, [r3, r1]
    fc84: e590c008     	ldr	r12, [r0, #0x8]
    fc88: e35c0000     	cmp	r12, #0
    fc8c: 0a000002     	beq	0xfc9c <_ZN10CMediaMain8startATPEv+0x438> @ imm = #0x8
    fc90: e1dce0d0     	ldrsb	lr, [r12]
    fc94: e35e0003     	cmp	lr, #3
    fc98: ca00000d     	bgt	0xfcd4 <_ZN10CMediaMain8startATPEv+0x470> @ imm = #0x34
    fc9c: e1a01006     	mov	r1, r6
    fca0: e5940024     	ldr	r0, [r4, #0x24]
    fca4: ebfff5a9     	bl	0xd350 <_ZN11HmiAfwkBase16emitControlErrorEN26NApplicationControlService32EApplicationControlServiceErrorsE@plt> @ imm = #-0x295c
    fca8: e5942000     	ldr	r2, [r4]
    fcac: e1a00004     	mov	r0, r4
    fcb0: e5924038     	ldr	r4, [r2, #0x38]
    fcb4: e12fff34     	blx	r4
    fcb8: e59d681c     	ldr	r6, [sp, #0x81c]
    fcbc: e5951000     	ldr	r1, [r5]
    fcc0: e1560001     	cmp	r6, r1
    fcc4: 1a000012     	bne	0xfd14 <_ZN10CMediaMain8startATPEv+0x4b0> @ imm = #0x48
    fcc8: e28dde82     	add	sp, sp, #2080
    fccc: e28dd004     	add	sp, sp, #4
    fcd0: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
    fcd4: e28d7004     	add	r7, sp, #4
    fcd8: e3a02004     	mov	r2, #4
    fcdc: e1a01007     	mov	r1, r7
    fce0: ebfff579     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2a1c
    fce4: e3500000     	cmp	r0, #0
    fce8: daffffeb     	ble	0xfc9c <_ZN10CMediaMain8startATPEv+0x438> @ imm = #-0x54
    fcec: e59f3030     	ldr	r3, [pc, #0x30]         @ 0xfd24 <_ZN10CMediaMain8startATPEv+0x4c0>
    fcf0: e1a00007     	mov	r0, r7
    fcf4: e08f1003     	add	r1, pc, r3
    fcf8: ebfff5f4     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2830
    fcfc: e1a00007     	mov	r0, r7
    fd00: e1a01006     	mov	r1, r6
    fd04: ebfff5f4     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x2830
    fd08: e1a00007     	mov	r0, r7
    fd0c: ebfff4f6     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2c28
    fd10: eaffffe1     	b	0xfc9c <_ZN10CMediaMain8startATPEv+0x438> @ imm = #-0x7c
    fd14: ebfff4f7     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2c24
    fd18: 00008a10     	andeq	r8, r0, r0, lsl r10
    fd1c: 0000028c     	andeq	r0, r0, r12, lsl #5
    fd20: 00000298     	muleq	r0, r8, r2
    fd24: 0000604c     	andeq	r6, r0, r12, asr #32
    fd28: e59f30a4     	ldr	r3, [pc, #0xa4]         @ 0xfdd4 <_ZN10CMediaMain8startATPEv+0x570>
    fd2c: e59f20a4     	ldr	r2, [pc, #0xa4]         @ 0xfdd8 <_ZN10CMediaMain8startATPEv+0x574>
    fd30: e08f3003     	add	r3, pc, r3
    fd34: e92d40f0     	push	{r4, r5, r6, r7, lr}
    fd38: e1a06000     	mov	r6, r0
    fd3c: e7934002     	ldr	r4, [r3, r2]
    fd40: e24dde82     	sub	sp, sp, #2080
    fd44: e1a05001     	mov	r5, r1
    fd48: e59f108c     	ldr	r1, [pc, #0x8c]         @ 0xfddc <_ZN10CMediaMain8startATPEv+0x578>
    fd4c: e24dd004     	sub	sp, sp, #4
    fd50: e5940000     	ldr	r0, [r4]
    fd54: e58d081c     	str	r0, [sp, #0x81c]
    fd58: e7930001     	ldr	r0, [r3, r1]
    fd5c: e590c008     	ldr	r12, [r0, #0x8]
    fd60: e35c0000     	cmp	r12, #0
    fd64: 0a000002     	beq	0xfd74 <_ZN10CMediaMain8startATPEv+0x510> @ imm = #0x8
    fd68: e1dce0d0     	ldrsb	lr, [r12]
    fd6c: e35e0003     	cmp	lr, #3
    fd70: ca000009     	bgt	0xfd9c <_ZN10CMediaMain8startATPEv+0x538> @ imm = #0x24
    fd74: e5960024     	ldr	r0, [r6, #0x24]
    fd78: e1a01005     	mov	r1, r5
    fd7c: ebfff51c     	bl	0xd1f4 <_ZN11HmiAfwkBase12emitUserStopERKN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x2b90
    fd80: e59d681c     	ldr	r6, [sp, #0x81c]
    fd84: e5942000     	ldr	r2, [r4]
    fd88: e1560002     	cmp	r6, r2
    fd8c: 1a00000f     	bne	0xfdd0 <_ZN10CMediaMain8startATPEv+0x56c> @ imm = #0x3c
    fd90: e28dde82     	add	sp, sp, #2080
    fd94: e28dd004     	add	sp, sp, #4
    fd98: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
    fd9c: e28d7004     	add	r7, sp, #4
    fda0: e3a02004     	mov	r2, #4
    fda4: e1a01007     	mov	r1, r7
    fda8: ebfff547     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2ae4
    fdac: e3500000     	cmp	r0, #0
    fdb0: daffffef     	ble	0xfd74 <_ZN10CMediaMain8startATPEv+0x510> @ imm = #-0x44
    fdb4: e59f3024     	ldr	r3, [pc, #0x24]         @ 0xfde0 <_ZN10CMediaMain8startATPEv+0x57c>
    fdb8: e1a00007     	mov	r0, r7
    fdbc: e08f1003     	add	r1, pc, r3
    fdc0: ebfff5c2     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x28f8
    fdc4: e1a00007     	mov	r0, r7
    fdc8: ebfff4c7     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2ce4
    fdcc: eaffffe8     	b	0xfd74 <_ZN10CMediaMain8startATPEv+0x510> @ imm = #-0x60
    fdd0: ebfff4c8     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2ce0
    fdd4: 00008938     	andeq	r8, r0, r8, lsr r9
    fdd8: 0000028c     	andeq	r0, r0, r12, lsl #5
    fddc: 00000298     	muleq	r0, r8, r2
    fde0: 00005fb4     	strheq	r5, [r0], -r4
    fde4: e59f30a4     	ldr	r3, [pc, #0xa4]         @ 0xfe90 <_ZN10CMediaMain8startATPEv+0x62c>
    fde8: e59f20a4     	ldr	r2, [pc, #0xa4]         @ 0xfe94 <_ZN10CMediaMain8startATPEv+0x630>
    fdec: e08f3003     	add	r3, pc, r3
    fdf0: e92d40f0     	push	{r4, r5, r6, r7, lr}
    fdf4: e1a06000     	mov	r6, r0
    fdf8: e7934002     	ldr	r4, [r3, r2]
    fdfc: e24dde82     	sub	sp, sp, #2080
    fe00: e1a05001     	mov	r5, r1
    fe04: e59f108c     	ldr	r1, [pc, #0x8c]         @ 0xfe98 <_ZN10CMediaMain8startATPEv+0x634>
    fe08: e24dd004     	sub	sp, sp, #4
    fe0c: e5940000     	ldr	r0, [r4]
    fe10: e58d081c     	str	r0, [sp, #0x81c]
    fe14: e7930001     	ldr	r0, [r3, r1]
    fe18: e590c008     	ldr	r12, [r0, #0x8]
    fe1c: e35c0000     	cmp	r12, #0
    fe20: 0a000002     	beq	0xfe30 <_ZN10CMediaMain8startATPEv+0x5cc> @ imm = #0x8
    fe24: e1dce0d0     	ldrsb	lr, [r12]
    fe28: e35e0003     	cmp	lr, #3
    fe2c: ca000009     	bgt	0xfe58 <_ZN10CMediaMain8startATPEv+0x5f4> @ imm = #0x24
    fe30: e5960024     	ldr	r0, [r6, #0x24]
    fe34: e1a01005     	mov	r1, r5
    fe38: ebfff487     	bl	0xd05c <_ZN11HmiAfwkBase23emitUserSynchronizationERKN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x2de4
    fe3c: e59d681c     	ldr	r6, [sp, #0x81c]
    fe40: e5942000     	ldr	r2, [r4]
    fe44: e1560002     	cmp	r6, r2
    fe48: 1a00000f     	bne	0xfe8c <_ZN10CMediaMain8startATPEv+0x628> @ imm = #0x3c
    fe4c: e28dde82     	add	sp, sp, #2080
    fe50: e28dd004     	add	sp, sp, #4
    fe54: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
    fe58: e28d7004     	add	r7, sp, #4
    fe5c: e3a02004     	mov	r2, #4
    fe60: e1a01007     	mov	r1, r7
    fe64: ebfff518     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2ba0
    fe68: e3500000     	cmp	r0, #0
    fe6c: daffffef     	ble	0xfe30 <_ZN10CMediaMain8startATPEv+0x5cc> @ imm = #-0x44
    fe70: e59f3024     	ldr	r3, [pc, #0x24]         @ 0xfe9c <_ZN10CMediaMain8startATPEv+0x638>
    fe74: e1a00007     	mov	r0, r7
    fe78: e08f1003     	add	r1, pc, r3
    fe7c: ebfff593     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x29b4
    fe80: e1a00007     	mov	r0, r7
    fe84: ebfff498     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2da0
    fe88: eaffffe8     	b	0xfe30 <_ZN10CMediaMain8startATPEv+0x5cc> @ imm = #-0x60
    fe8c: ebfff499     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2d9c
    fe90: 0000887c     	andeq	r8, r0, r12, ror r8
    fe94: 0000028c     	andeq	r0, r0, r12, lsl #5
    fe98: 00000298     	muleq	r0, r8, r2
    fe9c: 00005f18     	andeq	r5, r0, r8, lsl pc
    fea0: e59f30a4     	ldr	r3, [pc, #0xa4]         @ 0xff4c <_ZN10CMediaMain8startATPEv+0x6e8>
    fea4: e59f20a4     	ldr	r2, [pc, #0xa4]         @ 0xff50 <_ZN10CMediaMain8startATPEv+0x6ec>
    fea8: e08f3003     	add	r3, pc, r3
    feac: e92d40f0     	push	{r4, r5, r6, r7, lr}
    feb0: e1a06000     	mov	r6, r0
    feb4: e7934002     	ldr	r4, [r3, r2]
    feb8: e24dde82     	sub	sp, sp, #2080
    febc: e1a05001     	mov	r5, r1
    fec0: e59f108c     	ldr	r1, [pc, #0x8c]         @ 0xff54 <_ZN10CMediaMain8startATPEv+0x6f0>
    fec4: e24dd004     	sub	sp, sp, #4
    fec8: e5940000     	ldr	r0, [r4]
    fecc: e58d081c     	str	r0, [sp, #0x81c]
    fed0: e7930001     	ldr	r0, [r3, r1]
    fed4: e590c008     	ldr	r12, [r0, #0x8]
    fed8: e35c0000     	cmp	r12, #0
    fedc: 0a000002     	beq	0xfeec <_ZN10CMediaMain8startATPEv+0x688> @ imm = #0x8
    fee0: e1dce0d0     	ldrsb	lr, [r12]
    fee4: e35e0003     	cmp	lr, #3
    fee8: ca000009     	bgt	0xff14 <_ZN10CMediaMain8startATPEv+0x6b0> @ imm = #0x24
    feec: e5960024     	ldr	r0, [r6, #0x24]
    fef0: e1a01005     	mov	r1, r5
    fef4: ebfff566     	bl	0xd494 <_ZN11HmiAfwkBase22emitUserChangeDetectedERKN20NUserSwitchDetection10SHumanUserE@plt> @ imm = #-0x2a68
    fef8: e59d681c     	ldr	r6, [sp, #0x81c]
    fefc: e5942000     	ldr	r2, [r4]
    ff00: e1560002     	cmp	r6, r2
    ff04: 1a00000f     	bne	0xff48 <_ZN10CMediaMain8startATPEv+0x6e4> @ imm = #0x3c
    ff08: e28dde82     	add	sp, sp, #2080
    ff0c: e28dd004     	add	sp, sp, #4
    ff10: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
    ff14: e28d7004     	add	r7, sp, #4
    ff18: e3a02004     	mov	r2, #4
    ff1c: e1a01007     	mov	r1, r7
    ff20: ebfff4e9     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2c5c
    ff24: e3500000     	cmp	r0, #0
    ff28: daffffef     	ble	0xfeec <_ZN10CMediaMain8startATPEv+0x688> @ imm = #-0x44
    ff2c: e59f3024     	ldr	r3, [pc, #0x24]         @ 0xff58 <_ZN10CMediaMain8startATPEv+0x6f4>
    ff30: e1a00007     	mov	r0, r7
    ff34: e08f1003     	add	r1, pc, r3
    ff38: ebfff564     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2a70
    ff3c: e1a00007     	mov	r0, r7
    ff40: ebfff469     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2e5c
    ff44: eaffffe8     	b	0xfeec <_ZN10CMediaMain8startATPEv+0x688> @ imm = #-0x60
    ff48: ebfff46a     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2e58
    ff4c: 000087c0     	andeq	r8, r0, r0, asr #15
    ff50: 0000028c     	andeq	r0, r0, r12, lsl #5
    ff54: 00000298     	muleq	r0, r8, r2
    ff58: 00005e88     	andeq	r5, r0, r8, lsl #29
    ff5c: e59f307c     	ldr	r3, [pc, #0x7c]         @ 0xffe0 <_ZN10CMediaMain8startATPEv+0x77c>
    ff60: e3a02004     	mov	r2, #4
    ff64: e92d4070     	push	{r4, r5, r6, lr}
    ff68: e08f3003     	add	r3, pc, r3
    ff6c: e59fe070     	ldr	lr, [pc, #0x70]         @ 0xffe4 <_ZN10CMediaMain8startATPEv+0x780>
    ff70: e24dde82     	sub	sp, sp, #2080
    ff74: e59fc06c     	ldr	r12, [pc, #0x6c]        @ 0xffe8 <_ZN10CMediaMain8startATPEv+0x784>
    ff78: e1a06000     	mov	r6, r0
    ff7c: e28d4004     	add	r4, sp, #4
    ff80: e793500e     	ldr	r5, [r3, lr]
    ff84: e1a01004     	mov	r1, r4
    ff88: e5950000     	ldr	r0, [r5]
    ff8c: e58d081c     	str	r0, [sp, #0x81c]
    ff90: e793000c     	ldr	r0, [r3, r12]
    ff94: ebfff4cc     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2cd0
    ff98: e3500000     	cmp	r0, #0
    ff9c: da000008     	ble	0xffc4 <_ZN10CMediaMain8startATPEv+0x760> @ imm = #0x20
    ffa0: e59f1044     	ldr	r1, [pc, #0x44]         @ 0xffec <_ZN10CMediaMain8startATPEv+0x788>
    ffa4: e1a00004     	mov	r0, r4
    ffa8: e08f1001     	add	r1, pc, r1
    ffac: ebfff547     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2ae4
    ffb0: e1a00004     	mov	r0, r4
    ffb4: e1a01006     	mov	r1, r6
    ffb8: ebfff547     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x2ae4
    ffbc: e1a00004     	mov	r0, r4
    ffc0: ebfff449     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x2edc
    ffc4: e59d281c     	ldr	r2, [sp, #0x81c]
    ffc8: e5953000     	ldr	r3, [r5]
    ffcc: e1520003     	cmp	r2, r3
    ffd0: 1a000001     	bne	0xffdc <_ZN10CMediaMain8startATPEv+0x778> @ imm = #0x4
    ffd4: e28dde82     	add	sp, sp, #2080
    ffd8: e8bd8070     	pop	{r4, r5, r6, pc}
    ffdc: ebfff445     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2eec
    ffe0: 00008700     	andeq	r8, r0, r0, lsl #14
    ffe4: 0000028c     	andeq	r0, r0, r12, lsl #5
    ffe8: 00000298     	muleq	r0, r8, r2
    ffec: 00005e3c     	andeq	r5, r0, r12, lsr lr
    fff0: e59f3074     	ldr	r3, [pc, #0x74]         @ 0x1006c <_ZN10CMediaMain8startATPEv+0x808>
    fff4: e59f2074     	ldr	r2, [pc, #0x74]         @ 0x10070 <_ZN10CMediaMain8startATPEv+0x80c>
    fff8: e08f3003     	add	r3, pc, r3
    fffc: e59fc070     	ldr	r12, [pc, #0x70]        @ 0x10074 <_ZN10CMediaMain8startATPEv+0x810>
   10000: e92d4010     	push	{r4, lr}
   10004: e24dd008     	sub	sp, sp, #8
   10008: e7932002     	ldr	r2, [r3, r2]
   1000c: e5924000     	ldr	r4, [r2]
   10010: e58d4004     	str	r4, [sp, #0x4]
   10014: e793000c     	ldr	r0, [r3, r12]
   10018: e5903008     	ldr	r3, [r0, #0x8]
   1001c: e3530000     	cmp	r3, #0
   10020: 0a000002     	beq	0x10030 <_ZN10CMediaMain8startATPEv+0x7cc> @ imm = #0x8
   10024: e1d3c0d0     	ldrsb	r12, [r3]
   10028: e35c0003     	cmp	r12, #3
   1002c: ca000005     	bgt	0x10048 <_ZN10CMediaMain8startATPEv+0x7e4> @ imm = #0x14
   10030: e59d1004     	ldr	r1, [sp, #0x4]
   10034: e5922000     	ldr	r2, [r2]
   10038: e1510002     	cmp	r1, r2
   1003c: 1a000009     	bne	0x10068 <_ZN10CMediaMain8startATPEv+0x804> @ imm = #0x24
   10040: e28dd008     	add	sp, sp, #8
   10044: e8bd8010     	pop	{r4, pc}
   10048: e59de004     	ldr	lr, [sp, #0x4]
   1004c: e5924000     	ldr	r4, [r2]
   10050: e15e0004     	cmp	lr, r4
   10054: 1a000003     	bne	0x10068 <_ZN10CMediaMain8startATPEv+0x804> @ imm = #0xc
   10058: e1a00001     	mov	r0, r1
   1005c: e28dd008     	add	sp, sp, #8
   10060: e8bd4010     	pop	{r4, lr}
   10064: eaffffbc     	b	0xff5c <_ZN10CMediaMain8startATPEv+0x6f8> @ imm = #-0x110
   10068: ebfff422     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x2f78
   1006c: 00008670     	andeq	r8, r0, r0, ror r6
   10070: 0000028c     	andeq	r0, r0, r12, lsl #5
   10074: 00000298     	muleq	r0, r8, r2
   10078: e59f3114     	ldr	r3, [pc, #0x114]        @ 0x10194 <_ZN10CMediaMain8startATPEv+0x930>
   1007c: e59f1114     	ldr	r1, [pc, #0x114]        @ 0x10198 <_ZN10CMediaMain8startATPEv+0x934>
   10080: e08f3003     	add	r3, pc, r3
   10084: e59f2110     	ldr	r2, [pc, #0x110]        @ 0x1019c <_ZN10CMediaMain8startATPEv+0x938>
   10088: e92d40f0     	push	{r4, r5, r6, r7, lr}
   1008c: e24dde82     	sub	sp, sp, #2080
   10090: e7935001     	ldr	r5, [r3, r1]
   10094: e1a04000     	mov	r4, r0
   10098: e24dd004     	sub	sp, sp, #4
   1009c: e5950000     	ldr	r0, [r5]
   100a0: e58d081c     	str	r0, [sp, #0x81c]
   100a4: e7936002     	ldr	r6, [r3, r2]
   100a8: e5967008     	ldr	r7, [r6, #0x8]
   100ac: e3570000     	cmp	r7, #0
   100b0: 0a000002     	beq	0x100c0 <_ZN10CMediaMain8startATPEv+0x85c> @ imm = #0x8
   100b4: e1d7c0d0     	ldrsb	r12, [r7]
   100b8: e35c0003     	cmp	r12, #3
   100bc: ca000017     	bgt	0x10120 <_ZN10CMediaMain8startATPEv+0x8bc> @ imm = #0x5c
   100c0: e594001c     	ldr	r0, [r4, #0x1c]
   100c4: e3500000     	cmp	r0, #0
   100c8: 0a000009     	beq	0x100f4 <_ZN10CMediaMain8startATPEv+0x890> @ imm = #0x24
   100cc: ebfff427     	bl	0xd170 <_ZN8MediaApp16MediaApplication17onStopApplicationEv@plt> @ imm = #-0x2f64
   100d0: e5940024     	ldr	r0, [r4, #0x24]
   100d4: ebfff48b     	bl	0xd308 <_ZN11HmiAfwkBase19emitStopApplicationEv@plt> @ imm = #-0x2dd4
   100d8: e59d481c     	ldr	r4, [sp, #0x81c]
   100dc: e5955000     	ldr	r5, [r5]
   100e0: e1540005     	cmp	r4, r5
   100e4: 1a000029     	bne	0x10190 <_ZN10CMediaMain8startATPEv+0x92c> @ imm = #0xa4
   100e8: e28dde82     	add	sp, sp, #2080
   100ec: e28dd004     	add	sp, sp, #4
   100f0: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
   100f4: e5963008     	ldr	r3, [r6, #0x8]
   100f8: e3530000     	cmp	r3, #0
   100fc: 0a000002     	beq	0x1010c <_ZN10CMediaMain8startATPEv+0x8a8> @ imm = #0x8
   10100: e1d310d0     	ldrsb	r1, [r3]
   10104: e3510003     	cmp	r1, #3
   10108: ca000012     	bgt	0x10158 <_ZN10CMediaMain8startATPEv+0x8f4> @ imm = #0x48
   1010c: e3a00038     	mov	r0, #56
   10110: e3a0c001     	mov	r12, #1
   10114: e5840034     	str	r0, [r4, #0x34]
   10118: e584c038     	str	r12, [r4, #0x38]
   1011c: eaffffed     	b	0x100d8 <_ZN10CMediaMain8startATPEv+0x874> @ imm = #-0x4c
   10120: e28d7004     	add	r7, sp, #4
   10124: e1a00006     	mov	r0, r6
   10128: e3a02004     	mov	r2, #4
   1012c: e1a01007     	mov	r1, r7
   10130: ebfff465     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2e6c
   10134: e3500000     	cmp	r0, #0
   10138: daffffe0     	ble	0x100c0 <_ZN10CMediaMain8startATPEv+0x85c> @ imm = #-0x80
   1013c: e59fe05c     	ldr	lr, [pc, #0x5c]         @ 0x101a0 <_ZN10CMediaMain8startATPEv+0x93c>
   10140: e1a00007     	mov	r0, r7
   10144: e08f100e     	add	r1, pc, lr
   10148: ebfff4e0     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2c80
   1014c: e1a00007     	mov	r0, r7
   10150: ebfff3e5     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x306c
   10154: eaffffd9     	b	0x100c0 <_ZN10CMediaMain8startATPEv+0x85c> @ imm = #-0x9c
   10158: e1a00006     	mov	r0, r6
   1015c: e28d6004     	add	r6, sp, #4
   10160: e3a02004     	mov	r2, #4
   10164: e1a01006     	mov	r1, r6
   10168: ebfff457     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x2ea4
   1016c: e3500000     	cmp	r0, #0
   10170: daffffe5     	ble	0x1010c <_ZN10CMediaMain8startATPEv+0x8a8> @ imm = #-0x6c
   10174: e59f2028     	ldr	r2, [pc, #0x28]         @ 0x101a4 <_ZN10CMediaMain8startATPEv+0x940>
   10178: e1a00006     	mov	r0, r6
   1017c: e08f1002     	add	r1, pc, r2
   10180: ebfff4d2     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x2cb8
   10184: e1a00006     	mov	r0, r6
   10188: ebfff3d7     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x30a4
   1018c: eaffffde     	b	0x1010c <_ZN10CMediaMain8startATPEv+0x8a8> @ imm = #-0x88
   10190: ebfff3d8     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x30a0
   10194: 000085e8     	andeq	r8, r0, r8, ror #11
   10198: 0000028c     	andeq	r0, r0, r12, lsl #5
   1019c: 00000298     	muleq	r0, r8, r2
   101a0: 00005cd8     	ldrdeq	r5, r6, [r0], -r8
   101a4: 00005cc4     	andeq	r5, r0, r4, asr #25
   101a8: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x10218 <_ZN10CMediaMain8startATPEv+0x9b4>
   101ac: e1a02000     	mov	r2, r0
   101b0: e59f0064     	ldr	r0, [pc, #0x64]         @ 0x1021c <_ZN10CMediaMain8startATPEv+0x9b8>
   101b4: e08f3003     	add	r3, pc, r3
   101b8: e92d4030     	push	{r4, r5, lr}
   101bc: e1a04001     	mov	r4, r1
   101c0: e7935000     	ldr	r5, [r3, r0]
   101c4: e24dd00c     	sub	sp, sp, #12
   101c8: e5951000     	ldr	r1, [r5]
   101cc: e58d1004     	str	r1, [sp, #0x4]
   101d0: ea000001     	b	0x101dc <_ZN10CMediaMain8startATPEv+0x978> @ imm = #0x4
   101d4: e5942004     	ldr	r2, [r4, #0x4]
   101d8: e2844008     	add	r4, r4, #8
   101dc: e3520000     	cmp	r2, #0
   101e0: 0a000002     	beq	0x101f0 <_ZN10CMediaMain8startATPEv+0x98c> @ imm = #0x8
   101e4: e5920004     	ldr	r0, [r2, #0x4]
   101e8: e2821008     	add	r1, r2, #8
   101ec: ebffffed     	bl	0x101a8 <_ZN10CMediaMain8startATPEv+0x944> @ imm = #-0x4c
   101f0: e5944000     	ldr	r4, [r4]
   101f4: e3540000     	cmp	r4, #0
   101f8: 1afffff5     	bne	0x101d4 <_ZN10CMediaMain8startATPEv+0x970> @ imm = #-0x2c
   101fc: e59d2004     	ldr	r2, [sp, #0x4]
   10200: e595c000     	ldr	r12, [r5]
   10204: e152000c     	cmp	r2, r12
   10208: 1a000001     	bne	0x10214 <_ZN10CMediaMain8startATPEv+0x9b0> @ imm = #0x4
   1020c: e28dd00c     	add	sp, sp, #12
   10210: e8bd8030     	pop	{r4, r5, pc}
   10214: ebfff3b7     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x3124
   10218: 000084b4     	strheq	r8, [r0], -r4
   1021c: 0000028c     	andeq	r0, r0, r12, lsl #5
   10220: e59f3258     	ldr	r3, [pc, #0x258]        @ 0x10480 <_ZN10CMediaMain8startATPEv+0xc1c>
   10224: e59f1258     	ldr	r1, [pc, #0x258]        @ 0x10484 <_ZN10CMediaMain8startATPEv+0xc20>
   10228: e08f3003     	add	r3, pc, r3
   1022c: e59f2254     	ldr	r2, [pc, #0x254]        @ 0x10488 <_ZN10CMediaMain8startATPEv+0xc24>
   10230: e92d40f0     	push	{r4, r5, r6, r7, lr}
   10234: e1a05000     	mov	r5, r0
   10238: e7936001     	ldr	r6, [r3, r1]
   1023c: e24dd00c     	sub	sp, sp, #12
   10240: e5900024     	ldr	r0, [r0, #0x24]
   10244: e5964000     	ldr	r4, [r6]
   10248: e3500000     	cmp	r0, #0
   1024c: e58d4004     	str	r4, [sp, #0x4]
   10250: e7937002     	ldr	r7, [r3, r2]
   10254: e287c008     	add	r12, r7, #8
   10258: e585c000     	str	r12, [r5]
   1025c: 0a000002     	beq	0x1026c <_ZN10CMediaMain8startATPEv+0xa08> @ imm = #0x8
   10260: e590e000     	ldr	lr, [r0]
   10264: e59e3010     	ldr	r3, [lr, #0x10]
   10268: e12fff33     	blx	r3
   1026c: e595403c     	ldr	r4, [r5, #0x3c]
   10270: e5940000     	ldr	r0, [r4]
   10274: e3500000     	cmp	r0, #0
   10278: 1a000064     	bne	0x10410 <_ZN10CMediaMain8startATPEv+0xbac> @ imm = #0x190
   1027c: e594700c     	ldr	r7, [r4, #0xc]
   10280: e3570000     	cmp	r7, #0
   10284: 0a000006     	beq	0x102a4 <_ZN10CMediaMain8startATPEv+0xa40> @ imm = #0x18
   10288: e5970004     	ldr	r0, [r7, #0x4]
   1028c: e2871008     	add	r1, r7, #8
   10290: ebffffc4     	bl	0x101a8 <_ZN10CMediaMain8startATPEv+0x944> @ imm = #-0xf0
   10294: e1a00004     	mov	r0, r4
   10298: e1a01007     	mov	r1, r7
   1029c: e3a02004     	mov	r2, #4
   102a0: ebfff490     	bl	0xd4e8 <_ZN12QMapDataBase8freeTreeEP12QMapNodeBasei@plt> @ imm = #-0x2dc0
   102a4: e1a00004     	mov	r0, r4
   102a8: ebfff410     	bl	0xd2f0 <_ZN12QMapDataBase8freeDataEPS_@plt> @ imm = #-0x2fc0
   102ac: e595402c     	ldr	r4, [r5, #0x2c]
   102b0: e3540000     	cmp	r4, #0
   102b4: 0a000010     	beq	0x102fc <_ZN10CMediaMain8startATPEv+0xa98> @ imm = #0x40
   102b8: e284c004     	add	r12, r4, #4
   102bc: e19c2f9f     	ldrex	r2, [r12]
   102c0: e2422001     	sub	r2, r2, #1
   102c4: e18c1f92     	strex	r1, r2, [r12]
   102c8: e3310000     	teq	r1, #0
   102cc: 1afffffa     	bne	0x102bc <_ZN10CMediaMain8startATPEv+0xa58> @ imm = #-0x18
   102d0: e3520000     	cmp	r2, #0
   102d4: 0a000064     	beq	0x1046c <_ZN10CMediaMain8startATPEv+0xc08> @ imm = #0x190
   102d8: e194ef9f     	ldrex	lr, [r4]
   102dc: e24ee001     	sub	lr, lr, #1
   102e0: e1842f9e     	strex	r2, lr, [r4]
   102e4: e3320000     	teq	r2, #0
   102e8: 1afffffa     	bne	0x102d8 <_ZN10CMediaMain8startATPEv+0xa74> @ imm = #-0x18
   102ec: e35e0000     	cmp	lr, #0
   102f0: 1a000001     	bne	0x102fc <_ZN10CMediaMain8startATPEv+0xa98> @ imm = #0x4
   102f4: e1a00004     	mov	r0, r4
   102f8: ebfff3a2     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x3178
   102fc: e5957020     	ldr	r7, [r5, #0x20]
   10300: e3570000     	cmp	r7, #0
   10304: 0a000010     	beq	0x1034c <_ZN10CMediaMain8startATPEv+0xae8> @ imm = #0x40
   10308: e2870004     	add	r0, r7, #4
   1030c: e1904f9f     	ldrex	r4, [r0]
   10310: e2444001     	sub	r4, r4, #1
   10314: e1801f94     	strex	r1, r4, [r0]
   10318: e3310000     	teq	r1, #0
   1031c: 1afffffa     	bne	0x1030c <_ZN10CMediaMain8startATPEv+0xaa8> @ imm = #-0x18
   10320: e3540000     	cmp	r4, #0
   10324: 0a00004c     	beq	0x1045c <_ZN10CMediaMain8startATPEv+0xbf8> @ imm = #0x130
   10328: e197cf9f     	ldrex	r12, [r7]
   1032c: e24cc001     	sub	r12, r12, #1
   10330: e1872f9c     	strex	r2, r12, [r7]
   10334: e3320000     	teq	r2, #0
   10338: 1afffffa     	bne	0x10328 <_ZN10CMediaMain8startATPEv+0xac4> @ imm = #-0x18
   1033c: e35c0000     	cmp	r12, #0
   10340: 1a000001     	bne	0x1034c <_ZN10CMediaMain8startATPEv+0xae8> @ imm = #0x4
   10344: e1a00007     	mov	r0, r7
   10348: ebfff38e     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x31c8
   1034c: e5957018     	ldr	r7, [r5, #0x18]
   10350: e3570000     	cmp	r7, #0
   10354: 0a000010     	beq	0x1039c <_ZN10CMediaMain8startATPEv+0xb38> @ imm = #0x40
   10358: e2873004     	add	r3, r7, #4
   1035c: e1932f9f     	ldrex	r2, [r3]
   10360: e2422001     	sub	r2, r2, #1
   10364: e1831f92     	strex	r1, r2, [r3]
   10368: e3310000     	teq	r1, #0
   1036c: 1afffffa     	bne	0x1035c <_ZN10CMediaMain8startATPEv+0xaf8> @ imm = #-0x18
   10370: e3520000     	cmp	r2, #0
   10374: 0a000034     	beq	0x1044c <_ZN10CMediaMain8startATPEv+0xbe8> @ imm = #0xd0
   10378: e197ef9f     	ldrex	lr, [r7]
   1037c: e24ee001     	sub	lr, lr, #1
   10380: e1872f9e     	strex	r2, lr, [r7]
   10384: e3320000     	teq	r2, #0
   10388: 1afffffa     	bne	0x10378 <_ZN10CMediaMain8startATPEv+0xb14> @ imm = #-0x18
   1038c: e35e0000     	cmp	lr, #0
   10390: 1a000001     	bne	0x1039c <_ZN10CMediaMain8startATPEv+0xb38> @ imm = #0x4
   10394: e1a00007     	mov	r0, r7
   10398: ebfff37a     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x3218
   1039c: e5957010     	ldr	r7, [r5, #0x10]
   103a0: e3570000     	cmp	r7, #0
   103a4: 0a000010     	beq	0x103ec <_ZN10CMediaMain8startATPEv+0xb88> @ imm = #0x40
   103a8: e2870004     	add	r0, r7, #4
   103ac: e190cf9f     	ldrex	r12, [r0]
   103b0: e24cc001     	sub	r12, r12, #1
   103b4: e1801f9c     	strex	r1, r12, [r0]
   103b8: e3310000     	teq	r1, #0
   103bc: 1afffffa     	bne	0x103ac <_ZN10CMediaMain8startATPEv+0xb48> @ imm = #-0x18
   103c0: e35c0000     	cmp	r12, #0
   103c4: 0a00001c     	beq	0x1043c <_ZN10CMediaMain8startATPEv+0xbd8> @ imm = #0x70
   103c8: e1973f9f     	ldrex	r3, [r7]
   103cc: e2433001     	sub	r3, r3, #1
   103d0: e1872f93     	strex	r2, r3, [r7]
   103d4: e3320000     	teq	r2, #0
   103d8: 1afffffa     	bne	0x103c8 <_ZN10CMediaMain8startATPEv+0xb64> @ imm = #-0x18
   103dc: e3530000     	cmp	r3, #0
   103e0: 1a000001     	bne	0x103ec <_ZN10CMediaMain8startATPEv+0xb88> @ imm = #0x4
   103e4: e1a00007     	mov	r0, r7
   103e8: ebfff366     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x3268
   103ec: e1a00005     	mov	r0, r5
   103f0: ebfff38e     	bl	0xd230 <_ZN20ApplicationLifecycleD2Ev@plt> @ imm = #-0x31c8
   103f4: e1a00005     	mov	r0, r5
   103f8: e59d5004     	ldr	r5, [sp, #0x4]
   103fc: e5966000     	ldr	r6, [r6]
   10400: e1550006     	cmp	r5, r6
   10404: 1a00001c     	bne	0x1047c <_ZN10CMediaMain8startATPEv+0xc18> @ imm = #0x70
   10408: e28dd00c     	add	sp, sp, #12
   1040c: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
   10410: e3700001     	cmn	r0, #1
   10414: 0affffa4     	beq	0x102ac <_ZN10CMediaMain8startATPEv+0xa48> @ imm = #-0x170
   10418: e1941f9f     	ldrex	r1, [r4]
   1041c: e2411001     	sub	r1, r1, #1
   10420: e1842f91     	strex	r2, r1, [r4]
   10424: e3320000     	teq	r2, #0
   10428: 1afffffa     	bne	0x10418 <_ZN10CMediaMain8startATPEv+0xbb4> @ imm = #-0x18
   1042c: e3510000     	cmp	r1, #0
   10430: 1affff9d     	bne	0x102ac <_ZN10CMediaMain8startATPEv+0xa48> @ imm = #-0x18c
   10434: e595403c     	ldr	r4, [r5, #0x3c]
   10438: eaffff8f     	b	0x1027c <_ZN10CMediaMain8startATPEv+0xa18> @ imm = #-0x1c4
   1043c: e5971008     	ldr	r1, [r7, #0x8]
   10440: e1a00007     	mov	r0, r7
   10444: e12fff31     	blx	r1
   10448: eaffffde     	b	0x103c8 <_ZN10CMediaMain8startATPEv+0xb64> @ imm = #-0x88
   1044c: e5974008     	ldr	r4, [r7, #0x8]
   10450: e1a00007     	mov	r0, r7
   10454: e12fff34     	blx	r4
   10458: eaffffc6     	b	0x10378 <_ZN10CMediaMain8startATPEv+0xb14> @ imm = #-0xe8
   1045c: e5971008     	ldr	r1, [r7, #0x8]
   10460: e1a00007     	mov	r0, r7
   10464: e12fff31     	blx	r1
   10468: eaffffae     	b	0x10328 <_ZN10CMediaMain8startATPEv+0xac4> @ imm = #-0x148
   1046c: e5943008     	ldr	r3, [r4, #0x8]
   10470: e1a00004     	mov	r0, r4
   10474: e12fff33     	blx	r3
   10478: eaffff96     	b	0x102d8 <_ZN10CMediaMain8startATPEv+0xa74> @ imm = #-0x1a8
   1047c: ebfff31d     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x338c
   10480: 00008440     	andeq	r8, r0, r0, asr #8
   10484: 0000028c     	andeq	r0, r0, r12, lsl #5
   10488: 00000278     	andeq	r0, r0, r8, ror r2
   1048c: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x104dc <_ZN10CMediaMain8startATPEv+0xc78>
   10490: e59f2048     	ldr	r2, [pc, #0x48]         @ 0x104e0 <_ZN10CMediaMain8startATPEv+0xc7c>
   10494: e08f3003     	add	r3, pc, r3
   10498: e92d4030     	push	{r4, r5, lr}
   1049c: e24dd00c     	sub	sp, sp, #12
   104a0: e7934002     	ldr	r4, [r3, r2]
   104a4: e1a05000     	mov	r5, r0
   104a8: e5941000     	ldr	r1, [r4]
   104ac: e58d1004     	str	r1, [sp, #0x4]
   104b0: ebffff5a     	bl	0x10220 <_ZN10CMediaMain8startATPEv+0x9bc> @ imm = #-0x298
   104b4: e1a00005     	mov	r0, r5
   104b8: ebfff332     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x3338
   104bc: e59dc004     	ldr	r12, [sp, #0x4]
   104c0: e5943000     	ldr	r3, [r4]
   104c4: e1a00005     	mov	r0, r5
   104c8: e15c0003     	cmp	r12, r3
   104cc: 1a000001     	bne	0x104d8 <_ZN10CMediaMain8startATPEv+0xc74> @ imm = #0x4
   104d0: e28dd00c     	add	sp, sp, #12
   104d4: e8bd8030     	pop	{r4, r5, pc}
   104d8: ebfff306     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x33e8
   104dc: 000081d4     	ldrdeq	r8, r9, [r0], -r4
   104e0: 0000028c     	andeq	r0, r0, r12, lsl #5
   104e4: e59f2100     	ldr	r2, [pc, #0x100]        @ 0x105ec <_ZN10CMediaMain8startATPEv+0xd88>
   104e8: e3a03000     	mov	r3, #0
   104ec: e92d4070     	push	{r4, r5, r6, lr}
   104f0: e1a05000     	mov	r5, r0
   104f4: e59f00f4     	ldr	r0, [pc, #0xf4]         @ 0x105f0 <_ZN10CMediaMain8startATPEv+0xd8c>
   104f8: e08f2002     	add	r2, pc, r2
   104fc: e24dd008     	sub	sp, sp, #8
   10500: e7926000     	ldr	r6, [r2, r0]
   10504: e5853004     	str	r3, [r5, #0x4]
   10508: e591401c     	ldr	r4, [r1, #0x1c]
   1050c: e5961000     	ldr	r1, [r6]
   10510: e1540003     	cmp	r4, r3
   10514: e5853000     	str	r3, [r5]
   10518: e58d1004     	str	r1, [sp, #0x4]
   1051c: 0a000024     	beq	0x105b4 <_ZN10CMediaMain8startATPEv+0xd50> @ imm = #0x90
   10520: e5943024     	ldr	r3, [r4, #0x24]
   10524: e5941020     	ldr	r1, [r4, #0x20]
   10528: e3530000     	cmp	r3, #0
   1052c: 0a000027     	beq	0x105d0 <_ZN10CMediaMain8startATPEv+0xd6c> @ imm = #0x9c
   10530: e1932f9f     	ldrex	r2, [r3]
   10534: e2822001     	add	r2, r2, #1
   10538: e1830f92     	strex	r0, r2, [r3]
   1053c: e3300000     	teq	r0, #0
   10540: 1afffffa     	bne	0x10530 <_ZN10CMediaMain8startATPEv+0xccc> @ imm = #-0x18
   10544: e2832004     	add	r2, r3, #4
   10548: e1920f9f     	ldrex	r0, [r2]
   1054c: e2800001     	add	r0, r0, #1
   10550: e182cf90     	strex	r12, r0, [r2]
   10554: e33c0000     	teq	r12, #0
   10558: 1afffffa     	bne	0x10548 <_ZN10CMediaMain8startATPEv+0xce4> @ imm = #-0x18
   1055c: e5954004     	ldr	r4, [r5, #0x4]
   10560: e5851000     	str	r1, [r5]
   10564: e3540000     	cmp	r4, #0
   10568: e5853004     	str	r3, [r5, #0x4]
   1056c: 0a000010     	beq	0x105b4 <_ZN10CMediaMain8startATPEv+0xd50> @ imm = #0x40
   10570: e284c004     	add	r12, r4, #4
   10574: e19c0f9f     	ldrex	r0, [r12]
   10578: e2400001     	sub	r0, r0, #1
   1057c: e18c1f90     	strex	r1, r0, [r12]
   10580: e3310000     	teq	r1, #0
   10584: 1afffffa     	bne	0x10574 <_ZN10CMediaMain8startATPEv+0xd10> @ imm = #-0x18
   10588: e3500000     	cmp	r0, #0
   1058c: 0a000011     	beq	0x105d8 <_ZN10CMediaMain8startATPEv+0xd74> @ imm = #0x44
   10590: e1941f9f     	ldrex	r1, [r4]
   10594: e2411001     	sub	r1, r1, #1
   10598: e1842f91     	strex	r2, r1, [r4]
   1059c: e3320000     	teq	r2, #0
   105a0: 1afffffa     	bne	0x10590 <_ZN10CMediaMain8startATPEv+0xd2c> @ imm = #-0x18
   105a4: e3510000     	cmp	r1, #0
   105a8: 1a000001     	bne	0x105b4 <_ZN10CMediaMain8startATPEv+0xd50> @ imm = #0x4
   105ac: e1a00004     	mov	r0, r4
   105b0: ebfff2f4     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x3430
   105b4: e59d2004     	ldr	r2, [sp, #0x4]
   105b8: e1a00005     	mov	r0, r5
   105bc: e5965000     	ldr	r5, [r6]
   105c0: e1520005     	cmp	r2, r5
   105c4: 1a000007     	bne	0x105e8 <_ZN10CMediaMain8startATPEv+0xd84> @ imm = #0x1c
   105c8: e28dd008     	add	sp, sp, #8
   105cc: e8bd8070     	pop	{r4, r5, r6, pc}
   105d0: e885000a     	stm	r5, {r1, r3}
   105d4: eafffff6     	b	0x105b4 <_ZN10CMediaMain8startATPEv+0xd50> @ imm = #-0x28
   105d8: e5943008     	ldr	r3, [r4, #0x8]
   105dc: e1a00004     	mov	r0, r4
   105e0: e12fff33     	blx	r3
   105e4: eaffffe9     	b	0x10590 <_ZN10CMediaMain8startATPEv+0xd2c> @ imm = #-0x5c
   105e8: ebfff2c2     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x34f8
   105ec: 00008170     	andeq	r8, r0, r0, ror r1
   105f0: 0000028c     	andeq	r0, r0, r12, lsl #5
   105f4: e59f3094     	ldr	r3, [pc, #0x94]         @ 0x10690 <_ZN10CMediaMain8startATPEv+0xe2c>
   105f8: e59f1094     	ldr	r1, [pc, #0x94]         @ 0x10694 <_ZN10CMediaMain8startATPEv+0xe30>
   105fc: e08f3003     	add	r3, pc, r3
   10600: e59f2090     	ldr	r2, [pc, #0x90]         @ 0x10698 <_ZN10CMediaMain8startATPEv+0xe34>
   10604: e92d4030     	push	{r4, r5, lr}
   10608: e24dde82     	sub	sp, sp, #2080
   1060c: e7934001     	ldr	r4, [r3, r1]
   10610: e24dd004     	sub	sp, sp, #4
   10614: e5940000     	ldr	r0, [r4]
   10618: e58d081c     	str	r0, [sp, #0x81c]
   1061c: e7930002     	ldr	r0, [r3, r2]
   10620: e5905008     	ldr	r5, [r0, #0x8]
   10624: e3550000     	cmp	r5, #0
   10628: 0a000002     	beq	0x10638 <_ZN10CMediaMain8startATPEv+0xdd4> @ imm = #0x8
   1062c: e1d5c0d0     	ldrsb	r12, [r5]
   10630: e35c0003     	cmp	r12, #3
   10634: ca000007     	bgt	0x10658 <_ZN10CMediaMain8startATPEv+0xdf4> @ imm = #0x1c
   10638: ebfff2ea     	bl	0xd1e8 <_ZN15QGuiApplication4execEv@plt> @ imm = #-0x3458
   1063c: e59d181c     	ldr	r1, [sp, #0x81c]
   10640: e5943000     	ldr	r3, [r4]
   10644: e1510003     	cmp	r1, r3
   10648: 1a00000f     	bne	0x1068c <_ZN10CMediaMain8startATPEv+0xe28> @ imm = #0x3c
   1064c: e28dde82     	add	sp, sp, #2080
   10650: e28dd004     	add	sp, sp, #4
   10654: e8bd8030     	pop	{r4, r5, pc}
   10658: e28d5004     	add	r5, sp, #4
   1065c: e3a02004     	mov	r2, #4
   10660: e1a01005     	mov	r1, r5
   10664: ebfff318     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x33a0
   10668: e3500000     	cmp	r0, #0
   1066c: dafffff1     	ble	0x10638 <_ZN10CMediaMain8startATPEv+0xdd4> @ imm = #-0x3c
   10670: e59fe024     	ldr	lr, [pc, #0x24]         @ 0x1069c <_ZN10CMediaMain8startATPEv+0xe38>
   10674: e1a00005     	mov	r0, r5
   10678: e08f100e     	add	r1, pc, lr
   1067c: ebfff393     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x31b4
   10680: e1a00005     	mov	r0, r5
   10684: ebfff298     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x35a0
   10688: eaffffea     	b	0x10638 <_ZN10CMediaMain8startATPEv+0xdd4> @ imm = #-0x58
   1068c: ebfff299     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x359c
   10690: 0000806c     	andeq	r8, r0, r12, rrx
   10694: 0000028c     	andeq	r0, r0, r12, lsl #5
   10698: 00000298     	muleq	r0, r8, r2
   1069c: 00005814     	andeq	r5, r0, r4, lsl r8
   106a0: e59f3090     	ldr	r3, [pc, #0x90]         @ 0x10738 <_ZN10CMediaMain8startATPEv+0xed4>
   106a4: e59f1090     	ldr	r1, [pc, #0x90]         @ 0x1073c <_ZN10CMediaMain8startATPEv+0xed8>
   106a8: e08f3003     	add	r3, pc, r3
   106ac: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x10740 <_ZN10CMediaMain8startATPEv+0xedc>
   106b0: e92d4030     	push	{r4, r5, lr}
   106b4: e24dde82     	sub	sp, sp, #2080
   106b8: e7934001     	ldr	r4, [r3, r1]
   106bc: e24dd004     	sub	sp, sp, #4
   106c0: e5940000     	ldr	r0, [r4]
   106c4: e58d081c     	str	r0, [sp, #0x81c]
   106c8: e7930002     	ldr	r0, [r3, r2]
   106cc: e5905008     	ldr	r5, [r0, #0x8]
   106d0: e3550000     	cmp	r5, #0
   106d4: 0a000002     	beq	0x106e4 <_ZN10CMediaMain8startATPEv+0xe80> @ imm = #0x8
   106d8: e1d5c0d0     	ldrsb	r12, [r5]
   106dc: e35c0003     	cmp	r12, #3
   106e0: ca000006     	bgt	0x10700 <_ZN10CMediaMain8startATPEv+0xe9c> @ imm = #0x18
   106e4: e59d181c     	ldr	r1, [sp, #0x81c]
   106e8: e5943000     	ldr	r3, [r4]
   106ec: e1510003     	cmp	r1, r3
   106f0: 1a00000f     	bne	0x10734 <_ZN10CMediaMain8startATPEv+0xed0> @ imm = #0x3c
   106f4: e28dde82     	add	sp, sp, #2080
   106f8: e28dd004     	add	sp, sp, #4
   106fc: e8bd8030     	pop	{r4, r5, pc}
   10700: e28d5004     	add	r5, sp, #4
   10704: e3a02004     	mov	r2, #4
   10708: e1a01005     	mov	r1, r5
   1070c: ebfff2ee     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x3448
   10710: e3500000     	cmp	r0, #0
   10714: dafffff2     	ble	0x106e4 <_ZN10CMediaMain8startATPEv+0xe80> @ imm = #-0x38
   10718: e59fe024     	ldr	lr, [pc, #0x24]         @ 0x10744 <_ZN10CMediaMain8startATPEv+0xee0>
   1071c: e1a00005     	mov	r0, r5
   10720: e08f100e     	add	r1, pc, lr
   10724: ebfff369     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x325c
   10728: e1a00005     	mov	r0, r5
   1072c: ebfff26e     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x3648
   10730: eaffffeb     	b	0x106e4 <_ZN10CMediaMain8startATPEv+0xe80> @ imm = #-0x54
   10734: ebfff26f     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x3644
   10738: 00007fc0     	andeq	r7, r0, r0, asr #31
   1073c: 0000028c     	andeq	r0, r0, r12, lsl #5
   10740: 00000298     	muleq	r0, r8, r2
   10744: 0000578c     	andeq	r5, r0, r12, lsl #15
   10748: e59f3090     	ldr	r3, [pc, #0x90]         @ 0x107e0 <_ZN10CMediaMain8startATPEv+0xf7c>
   1074c: e59f1090     	ldr	r1, [pc, #0x90]         @ 0x107e4 <_ZN10CMediaMain8startATPEv+0xf80>
   10750: e08f3003     	add	r3, pc, r3
   10754: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x107e8 <_ZN10CMediaMain8startATPEv+0xf84>
   10758: e92d4030     	push	{r4, r5, lr}
   1075c: e24dde82     	sub	sp, sp, #2080
   10760: e7934001     	ldr	r4, [r3, r1]
   10764: e24dd004     	sub	sp, sp, #4
   10768: e5940000     	ldr	r0, [r4]
   1076c: e58d081c     	str	r0, [sp, #0x81c]
   10770: e7930002     	ldr	r0, [r3, r2]
   10774: e5905008     	ldr	r5, [r0, #0x8]
   10778: e3550000     	cmp	r5, #0
   1077c: 0a000002     	beq	0x1078c <_ZN10CMediaMain8startATPEv+0xf28> @ imm = #0x8
   10780: e1d5c0d0     	ldrsb	r12, [r5]
   10784: e35c0003     	cmp	r12, #3
   10788: ca000006     	bgt	0x107a8 <_ZN10CMediaMain8startATPEv+0xf44> @ imm = #0x18
   1078c: e59d181c     	ldr	r1, [sp, #0x81c]
   10790: e5943000     	ldr	r3, [r4]
   10794: e1510003     	cmp	r1, r3
   10798: 1a00000f     	bne	0x107dc <_ZN10CMediaMain8startATPEv+0xf78> @ imm = #0x3c
   1079c: e28dde82     	add	sp, sp, #2080
   107a0: e28dd004     	add	sp, sp, #4
   107a4: e8bd8030     	pop	{r4, r5, pc}
   107a8: e28d5004     	add	r5, sp, #4
   107ac: e3a02004     	mov	r2, #4
   107b0: e1a01005     	mov	r1, r5
   107b4: ebfff2c4     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x34f0
   107b8: e3500000     	cmp	r0, #0
   107bc: dafffff2     	ble	0x1078c <_ZN10CMediaMain8startATPEv+0xf28> @ imm = #-0x38
   107c0: e59fe024     	ldr	lr, [pc, #0x24]         @ 0x107ec <_ZN10CMediaMain8startATPEv+0xf88>
   107c4: e1a00005     	mov	r0, r5
   107c8: e08f100e     	add	r1, pc, lr
   107cc: ebfff33f     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x3304
   107d0: e1a00005     	mov	r0, r5
   107d4: ebfff244     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x36f0
   107d8: eaffffeb     	b	0x1078c <_ZN10CMediaMain8startATPEv+0xf28> @ imm = #-0x54
   107dc: ebfff245     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x36ec
   107e0: 00007f18     	andeq	r7, r0, r8, lsl pc
   107e4: 0000028c     	andeq	r0, r0, r12, lsl #5
   107e8: 00000298     	muleq	r0, r8, r2
   107ec: 00005704     	andeq	r5, r0, r4, lsl #14
   107f0: e59f3094     	ldr	r3, [pc, #0x94]         @ 0x1088c <_ZN10CMediaMain8startATPEv+0x1028>
   107f4: e59f1094     	ldr	r1, [pc, #0x94]         @ 0x10890 <_ZN10CMediaMain8startATPEv+0x102c>
   107f8: e08f3003     	add	r3, pc, r3
   107fc: e59f2090     	ldr	r2, [pc, #0x90]         @ 0x10894 <_ZN10CMediaMain8startATPEv+0x1030>
   10800: e92d4030     	push	{r4, r5, lr}
   10804: e24dde82     	sub	sp, sp, #2080
   10808: e7934001     	ldr	r4, [r3, r1]
   1080c: e24dd004     	sub	sp, sp, #4
   10810: e5940000     	ldr	r0, [r4]
   10814: e58d081c     	str	r0, [sp, #0x81c]
   10818: e7930002     	ldr	r0, [r3, r2]
   1081c: e5905008     	ldr	r5, [r0, #0x8]
   10820: e3550000     	cmp	r5, #0
   10824: 0a000002     	beq	0x10834 <_ZN10CMediaMain8startATPEv+0xfd0> @ imm = #0x8
   10828: e1d5c0d0     	ldrsb	r12, [r5]
   1082c: e35c0003     	cmp	r12, #3
   10830: ca000007     	bgt	0x10854 <_ZN10CMediaMain8startATPEv+0xff0> @ imm = #0x1c
   10834: ebfff2f8     	bl	0xd41c <_ZN16QCoreApplication4quitEv@plt> @ imm = #-0x3420
   10838: e59d181c     	ldr	r1, [sp, #0x81c]
   1083c: e5943000     	ldr	r3, [r4]
   10840: e1510003     	cmp	r1, r3
   10844: 1a00000f     	bne	0x10888 <_ZN10CMediaMain8startATPEv+0x1024> @ imm = #0x3c
   10848: e28dde82     	add	sp, sp, #2080
   1084c: e28dd004     	add	sp, sp, #4
   10850: e8bd8030     	pop	{r4, r5, pc}
   10854: e28d5004     	add	r5, sp, #4
   10858: e3a02004     	mov	r2, #4
   1085c: e1a01005     	mov	r1, r5
   10860: ebfff299     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x359c
   10864: e3500000     	cmp	r0, #0
   10868: dafffff1     	ble	0x10834 <_ZN10CMediaMain8startATPEv+0xfd0> @ imm = #-0x3c
   1086c: e59fe024     	ldr	lr, [pc, #0x24]         @ 0x10898 <_ZN10CMediaMain8startATPEv+0x1034>
   10870: e1a00005     	mov	r0, r5
   10874: e08f100e     	add	r1, pc, lr
   10878: ebfff314     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x33b0
   1087c: e1a00005     	mov	r0, r5
   10880: ebfff219     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x379c
   10884: eaffffea     	b	0x10834 <_ZN10CMediaMain8startATPEv+0xfd0> @ imm = #-0x58
   10888: ebfff21a     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x3798
   1088c: 00007e70     	andeq	r7, r0, r0, ror lr
   10890: 0000028c     	andeq	r0, r0, r12, lsl #5
   10894: 00000298     	muleq	r0, r8, r2
   10898: 00005678     	andeq	r5, r0, r8, ror r6
   1089c: e59f30a4     	ldr	r3, [pc, #0xa4]         @ 0x10948 <_ZN10CMediaMain8startATPEv+0x10e4>
   108a0: e59f20a4     	ldr	r2, [pc, #0xa4]         @ 0x1094c <_ZN10CMediaMain8startATPEv+0x10e8>
   108a4: e08f3003     	add	r3, pc, r3
   108a8: e92d40f0     	push	{r4, r5, r6, r7, lr}
   108ac: e1a06000     	mov	r6, r0
   108b0: e7934002     	ldr	r4, [r3, r2]
   108b4: e24dde82     	sub	sp, sp, #2080
   108b8: e1a05001     	mov	r5, r1
   108bc: e59f108c     	ldr	r1, [pc, #0x8c]         @ 0x10950 <_ZN10CMediaMain8startATPEv+0x10ec>
   108c0: e24dd004     	sub	sp, sp, #4
   108c4: e5940000     	ldr	r0, [r4]
   108c8: e58d081c     	str	r0, [sp, #0x81c]
   108cc: e7930001     	ldr	r0, [r3, r1]
   108d0: e590c008     	ldr	r12, [r0, #0x8]
   108d4: e35c0000     	cmp	r12, #0
   108d8: 0a000002     	beq	0x108e8 <_ZN10CMediaMain8startATPEv+0x1084> @ imm = #0x8
   108dc: e1dce0d0     	ldrsb	lr, [r12]
   108e0: e35e0003     	cmp	lr, #3
   108e4: ca000009     	bgt	0x10910 <_ZN10CMediaMain8startATPEv+0x10ac> @ imm = #0x24
   108e8: e1a00006     	mov	r0, r6
   108ec: e1a01005     	mov	r1, r5
   108f0: ebfff1df     	bl	0xd074 <_ZN20ApplicationLifecycle17confirmUserChangeEi@plt> @ imm = #-0x3884
   108f4: e59d681c     	ldr	r6, [sp, #0x81c]
   108f8: e5942000     	ldr	r2, [r4]
   108fc: e1560002     	cmp	r6, r2
   10900: 1a00000f     	bne	0x10944 <_ZN10CMediaMain8startATPEv+0x10e0> @ imm = #0x3c
   10904: e28dde82     	add	sp, sp, #2080
   10908: e28dd004     	add	sp, sp, #4
   1090c: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
   10910: e28d7004     	add	r7, sp, #4
   10914: e3a02004     	mov	r2, #4
   10918: e1a01007     	mov	r1, r7
   1091c: ebfff26a     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x3658
   10920: e3500000     	cmp	r0, #0
   10924: daffffef     	ble	0x108e8 <_ZN10CMediaMain8startATPEv+0x1084> @ imm = #-0x44
   10928: e59f3024     	ldr	r3, [pc, #0x24]         @ 0x10954 <_ZN10CMediaMain8startATPEv+0x10f0>
   1092c: e1a00007     	mov	r0, r7
   10930: e08f1003     	add	r1, pc, r3
   10934: ebfff2e5     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x346c
   10938: e1a00007     	mov	r0, r7
   1093c: ebfff1ea     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x3858
   10940: eaffffe8     	b	0x108e8 <_ZN10CMediaMain8startATPEv+0x1084> @ imm = #-0x60
   10944: ebfff1eb     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x3854
   10948: 00007dc4     	andeq	r7, r0, r4, asr #27
   1094c: 0000028c     	andeq	r0, r0, r12, lsl #5
   10950: 00000298     	muleq	r0, r8, r2
   10954: 000055dc     	ldrdeq	r5, r6, [r0], -r12
   10958: e59f30a4     	ldr	r3, [pc, #0xa4]         @ 0x10a04 <_ZN10CMediaMain8startATPEv+0x11a0>
   1095c: e59f20a4     	ldr	r2, [pc, #0xa4]         @ 0x10a08 <_ZN10CMediaMain8startATPEv+0x11a4>
   10960: e08f3003     	add	r3, pc, r3
   10964: e92d40f0     	push	{r4, r5, r6, r7, lr}
   10968: e1a06000     	mov	r6, r0
   1096c: e7934002     	ldr	r4, [r3, r2]
   10970: e24dde82     	sub	sp, sp, #2080
   10974: e1a05001     	mov	r5, r1
   10978: e59f108c     	ldr	r1, [pc, #0x8c]         @ 0x10a0c <_ZN10CMediaMain8startATPEv+0x11a8>
   1097c: e24dd004     	sub	sp, sp, #4
   10980: e5940000     	ldr	r0, [r4]
   10984: e58d081c     	str	r0, [sp, #0x81c]
   10988: e7930001     	ldr	r0, [r3, r1]
   1098c: e590c008     	ldr	r12, [r0, #0x8]
   10990: e35c0000     	cmp	r12, #0
   10994: 0a000002     	beq	0x109a4 <_ZN10CMediaMain8startATPEv+0x1140> @ imm = #0x8
   10998: e1dce0d0     	ldrsb	lr, [r12]
   1099c: e35e0003     	cmp	lr, #3
   109a0: ca000009     	bgt	0x109cc <_ZN10CMediaMain8startATPEv+0x1168> @ imm = #0x24
   109a4: e1a00006     	mov	r0, r6
   109a8: e1a01005     	mov	r1, r5
   109ac: ebfff2a3     	bl	0xd440 <_ZN20ApplicationLifecycle15confirmUserStopEi@plt> @ imm = #-0x3574
   109b0: e59d681c     	ldr	r6, [sp, #0x81c]
   109b4: e5942000     	ldr	r2, [r4]
   109b8: e1560002     	cmp	r6, r2
   109bc: 1a00000f     	bne	0x10a00 <_ZN10CMediaMain8startATPEv+0x119c> @ imm = #0x3c
   109c0: e28dde82     	add	sp, sp, #2080
   109c4: e28dd004     	add	sp, sp, #4
   109c8: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
   109cc: e28d7004     	add	r7, sp, #4
   109d0: e3a02004     	mov	r2, #4
   109d4: e1a01007     	mov	r1, r7
   109d8: ebfff23b     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x3714
   109dc: e3500000     	cmp	r0, #0
   109e0: daffffef     	ble	0x109a4 <_ZN10CMediaMain8startATPEv+0x1140> @ imm = #-0x44
   109e4: e59f3024     	ldr	r3, [pc, #0x24]         @ 0x10a10 <_ZN10CMediaMain8startATPEv+0x11ac>
   109e8: e1a00007     	mov	r0, r7
   109ec: e08f1003     	add	r1, pc, r3
   109f0: ebfff2b6     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x3528
   109f4: e1a00007     	mov	r0, r7
   109f8: ebfff1bb     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x3914
   109fc: eaffffe8     	b	0x109a4 <_ZN10CMediaMain8startATPEv+0x1140> @ imm = #-0x60
   10a00: ebfff1bc     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x3910
   10a04: 00007d08     	andeq	r7, r0, r8, lsl #26
   10a08: 0000028c     	andeq	r0, r0, r12, lsl #5
   10a0c: 00000298     	muleq	r0, r8, r2
   10a10: 00005548     	andeq	r5, r0, r8, asr #10

00010a14 <_ZN10CMediaMain8startHMIEv>:
   10a14: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
   10a18: e1a05000     	mov	r5, r0
   10a1c: e59f61fc     	ldr	r6, [pc, #0x1fc]        @ 0x10c20 <_ZN10CMediaMain8startHMIEv+0x20c>
   10a20: e24dde82     	sub	sp, sp, #2080
   10a24: e59f21f8     	ldr	r2, [pc, #0x1f8]        @ 0x10c24 <_ZN10CMediaMain8startHMIEv+0x210>
   10a28: e24dd00c     	sub	sp, sp, #12
   10a2c: e08f6006     	add	r6, pc, r6
   10a30: e59f31f0     	ldr	r3, [pc, #0x1f0]        @ 0x10c28 <_ZN10CMediaMain8startHMIEv+0x214>
   10a34: e7968002     	ldr	r8, [r6, r2]
   10a38: e5980000     	ldr	r0, [r8]
   10a3c: e58d0824     	str	r0, [sp, #0x824]
   10a40: e7960003     	ldr	r0, [r6, r3]
   10a44: e5901008     	ldr	r1, [r0, #0x8]
   10a48: e3510000     	cmp	r1, #0
   10a4c: 0a000002     	beq	0x10a5c <_ZN10CMediaMain8startHMIEv+0x48> @ imm = #0x8
   10a50: e1d140d0     	ldrsb	r4, [r1]
   10a54: e3540003     	cmp	r4, #3
   10a58: ca000057     	bgt	0x10bbc <_ZN10CMediaMain8startHMIEv+0x1a8> @ imm = #0x15c
   10a5c: e28d4004     	add	r4, sp, #4
   10a60: e1a01005     	mov	r1, r5
   10a64: e1a00004     	mov	r0, r4
   10a68: ebfffe9d     	bl	0x104e4 <_ZN10CMediaMain8startATPEv+0xc80> @ imm = #-0x58c
   10a6c: e3a000c0     	mov	r0, #192
   10a70: e5959024     	ldr	r9, [r5, #0x24]
   10a74: ebfff1c6     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x38e8
   10a78: e1a01004     	mov	r1, r4
   10a7c: e1a02009     	mov	r2, r9
   10a80: e3a03000     	mov	r3, #0
   10a84: e1a07000     	mov	r7, r0
   10a88: ebfff224     	bl	0xd320 <_ZN12MediaHMIMainC1E14QSharedPointerI16IHMIMediaControlER11HmiAfwkBaseP7QObject@plt> @ imm = #-0x3770
   10a8c: e3570000     	cmp	r7, #0
   10a90: 0a000056     	beq	0x10bf0 <_ZN10CMediaMain8startHMIEv+0x1dc> @ imm = #0x158
   10a94: e3a00010     	mov	r0, #16
   10a98: ebfff1bd     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x390c
   10a9c: e370000c     	cmn	r0, #12
   10aa0: e1a04000     	mov	r4, r0
   10aa4: 1580700c     	strne	r7, [r0, #0xc]
   10aa8: 0a000052     	beq	0x10bf8 <_ZN10CMediaMain8startHMIEv+0x1e4> @ imm = #0x148
   10aac: e59fc178     	ldr	r12, [pc, #0x178]       @ 0x10c2c <_ZN10CMediaMain8startHMIEv+0x218>
   10ab0: e3a0e001     	mov	lr, #1
   10ab4: e796600c     	ldr	r6, [r6, r12]
   10ab8: e584e004     	str	lr, [r4, #0x4]
   10abc: e584e000     	str	lr, [r4]
   10ac0: e5846008     	str	r6, [r4, #0x8]
   10ac4: e1a00004     	mov	r0, r4
   10ac8: e1a01007     	mov	r1, r7
   10acc: e3a02001     	mov	r2, #1
   10ad0: ebfff203     	bl	0xd2e4 <_ZN15QtSharedPointer20ExternalRefCountData16setQObjectSharedEPK7QObjectb@plt> @ imm = #-0x37f4
   10ad4: e1a02004     	mov	r2, r4
   10ad8: e595902c     	ldr	r9, [r5, #0x2c]
   10adc: e5857028     	str	r7, [r5, #0x28]
   10ae0: e3590000     	cmp	r9, #0
   10ae4: e585202c     	str	r2, [r5, #0x2c]
   10ae8: 0a000010     	beq	0x10b30 <_ZN10CMediaMain8startHMIEv+0x11c> @ imm = #0x40
   10aec: e2895004     	add	r5, r9, #4
   10af0: e1953f9f     	ldrex	r3, [r5]
   10af4: e2433001     	sub	r3, r3, #1
   10af8: e1851f93     	strex	r1, r3, [r5]
   10afc: e3310000     	teq	r1, #0
   10b00: 1afffffa     	bne	0x10af0 <_ZN10CMediaMain8startHMIEv+0xdc> @ imm = #-0x18
   10b04: e3530000     	cmp	r3, #0
   10b08: 0a000023     	beq	0x10b9c <_ZN10CMediaMain8startHMIEv+0x188> @ imm = #0x8c
   10b0c: e1990f9f     	ldrex	r0, [r9]
   10b10: e2400001     	sub	r0, r0, #1
   10b14: e1892f90     	strex	r2, r0, [r9]
   10b18: e3320000     	teq	r2, #0
   10b1c: 1afffffa     	bne	0x10b0c <_ZN10CMediaMain8startHMIEv+0xf8> @ imm = #-0x18
   10b20: e3500000     	cmp	r0, #0
   10b24: 1a000001     	bne	0x10b30 <_ZN10CMediaMain8startHMIEv+0x11c> @ imm = #0x4
   10b28: e1a00009     	mov	r0, r9
   10b2c: ebfff195     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x39ac
   10b30: e59d7008     	ldr	r7, [sp, #0x8]
   10b34: e3570000     	cmp	r7, #0
   10b38: 0a000010     	beq	0x10b80 <_ZN10CMediaMain8startHMIEv+0x16c> @ imm = #0x40
   10b3c: e2874004     	add	r4, r7, #4
   10b40: e194cf9f     	ldrex	r12, [r4]
   10b44: e24cc001     	sub	r12, r12, #1
   10b48: e1841f9c     	strex	r1, r12, [r4]
   10b4c: e3310000     	teq	r1, #0
   10b50: 1afffffa     	bne	0x10b40 <_ZN10CMediaMain8startHMIEv+0x12c> @ imm = #-0x18
   10b54: e35c0000     	cmp	r12, #0
   10b58: 0a000013     	beq	0x10bac <_ZN10CMediaMain8startHMIEv+0x198> @ imm = #0x4c
   10b5c: e197ef9f     	ldrex	lr, [r7]
   10b60: e24ee001     	sub	lr, lr, #1
   10b64: e1872f9e     	strex	r2, lr, [r7]
   10b68: e3320000     	teq	r2, #0
   10b6c: 1afffffa     	bne	0x10b5c <_ZN10CMediaMain8startHMIEv+0x148> @ imm = #-0x18
   10b70: e35e0000     	cmp	lr, #0
   10b74: 1a000001     	bne	0x10b80 <_ZN10CMediaMain8startHMIEv+0x16c> @ imm = #0x4
   10b78: e1a00007     	mov	r0, r7
   10b7c: ebfff181     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x39fc
   10b80: e59d2824     	ldr	r2, [sp, #0x824]
   10b84: e5988000     	ldr	r8, [r8]
   10b88: e1520008     	cmp	r2, r8
   10b8c: 1a00001c     	bne	0x10c04 <_ZN10CMediaMain8startHMIEv+0x1f0> @ imm = #0x70
   10b90: e28dde82     	add	sp, sp, #2080
   10b94: e28dd00c     	add	sp, sp, #12
   10b98: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
   10b9c: e5991008     	ldr	r1, [r9, #0x8]
   10ba0: e1a00009     	mov	r0, r9
   10ba4: e12fff31     	blx	r1
   10ba8: eaffffd7     	b	0x10b0c <_ZN10CMediaMain8startHMIEv+0xf8> @ imm = #-0xa4
   10bac: e5976008     	ldr	r6, [r7, #0x8]
   10bb0: e1a00007     	mov	r0, r7
   10bb4: e12fff36     	blx	r6
   10bb8: eaffffe7     	b	0x10b5c <_ZN10CMediaMain8startHMIEv+0x148> @ imm = #-0x64
   10bbc: e28d700c     	add	r7, sp, #12
   10bc0: e3a02004     	mov	r2, #4
   10bc4: e1a01007     	mov	r1, r7
   10bc8: ebfff1bf     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x3904
   10bcc: e3500000     	cmp	r0, #0
   10bd0: daffffa1     	ble	0x10a5c <_ZN10CMediaMain8startHMIEv+0x48> @ imm = #-0x17c
   10bd4: e59f9054     	ldr	r9, [pc, #0x54]         @ 0x10c30 <_ZN10CMediaMain8startHMIEv+0x21c>
   10bd8: e1a00007     	mov	r0, r7
   10bdc: e08f1009     	add	r1, pc, r9
   10be0: ebfff23a     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x3718
   10be4: e1a00007     	mov	r0, r7
   10be8: ebfff13f     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x3b04
   10bec: eaffff9a     	b	0x10a5c <_ZN10CMediaMain8startHMIEv+0x48> @ imm = #-0x198
   10bf0: e1a02007     	mov	r2, r7
   10bf4: eaffffb7     	b	0x10ad8 <_ZN10CMediaMain8startHMIEv+0xc4> @ imm = #-0x124
   10bf8: e3500000     	cmp	r0, #0
   10bfc: 0affffb0     	beq	0x10ac4 <_ZN10CMediaMain8startHMIEv+0xb0> @ imm = #-0x140
   10c00: eaffffa9     	b	0x10aac <_ZN10CMediaMain8startHMIEv+0x98> @ imm = #-0x15c
   10c04: ebfff13b     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x3b14
   10c08: e59d0008     	ldr	r0, [sp, #0x8]
   10c0c: eb0004b4     	bl	0x11ee4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE> @ imm = #0x12d0
   10c10: ebfff19b     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x3994
   10c14: e1a00007     	mov	r0, r7
   10c18: ebfff15a     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x3a98
   10c1c: eafffff9     	b	0x10c08 <_ZN10CMediaMain8startHMIEv+0x1f4> @ imm = #-0x1c
   10c20: 00007c3c     	andeq	r7, r0, r12, lsr r12
   10c24: 0000028c     	andeq	r0, r0, r12, lsl #5
   10c28: 00000298     	muleq	r0, r8, r2
   10c2c: 0000027c     	andeq	r0, r0, r12, ror r2
   10c30: 00005380     	andeq	r5, r0, r0, lsl #7
   10c34: e92d47f0     	push	{r4, r5, r6, r7, r8, r9, r10, lr}
   10c38: e1a0a001     	mov	r10, r1
   10c3c: e59f53c4     	ldr	r5, [pc, #0x3c4]        @ 0x11008 <_ZN10CMediaMain8startHMIEv+0x5f4>
   10c40: e24dde83     	sub	sp, sp, #2096
   10c44: e59f33c0     	ldr	r3, [pc, #0x3c0]        @ 0x1100c <_ZN10CMediaMain8startHMIEv+0x5f8>
   10c48: e24dd008     	sub	sp, sp, #8
   10c4c: e08f5005     	add	r5, pc, r5
   10c50: e1a04000     	mov	r4, r0
   10c54: e1a06002     	mov	r6, r2
   10c58: e59f93b0     	ldr	r9, [pc, #0x3b0]        @ 0x11010 <_ZN10CMediaMain8startHMIEv+0x5fc>
   10c5c: e7958003     	ldr	r8, [r5, r3]
   10c60: e3a07000     	mov	r7, #0
   10c64: e5981000     	ldr	r1, [r8]
   10c68: e58d1834     	str	r1, [sp, #0x834]
   10c6c: ebfff1db     	bl	0xd3e0 <_ZN20ApplicationLifecycleC2Ev@plt> @ imm = #-0x3894
   10c70: e59f039c     	ldr	r0, [pc, #0x39c]        @ 0x11014 <_ZN10CMediaMain8startHMIEv+0x600>
   10c74: e59f239c     	ldr	r2, [pc, #0x39c]        @ 0x11018 <_ZN10CMediaMain8startHMIEv+0x604>
   10c78: e795c000     	ldr	r12, [r5, r0]
   10c7c: e584700c     	str	r7, [r4, #0xc]
   10c80: e5847010     	str	r7, [r4, #0x10]
   10c84: e28c3008     	add	r3, r12, #8
   10c88: e5847014     	str	r7, [r4, #0x14]
   10c8c: e5843000     	str	r3, [r4]
   10c90: e5847018     	str	r7, [r4, #0x18]
   10c94: e584701c     	str	r7, [r4, #0x1c]
   10c98: e5847020     	str	r7, [r4, #0x20]
   10c9c: e5847024     	str	r7, [r4, #0x24]
   10ca0: e5847028     	str	r7, [r4, #0x28]
   10ca4: e584702c     	str	r7, [r4, #0x2c]
   10ca8: e5847034     	str	r7, [r4, #0x34]
   10cac: e5847038     	str	r7, [r4, #0x38]
   10cb0: e7950009     	ldr	r0, [r5, r9]
   10cb4: e584003c     	str	r0, [r4, #0x3c]
   10cb8: e7959002     	ldr	r9, [r5, r2]
   10cbc: e5992008     	ldr	r2, [r9, #0x8]
   10cc0: e3520000     	cmp	r2, #0
   10cc4: 0a000002     	beq	0x10cd4 <_ZN10CMediaMain8startHMIEv+0x2c0> @ imm = #0x8
   10cc8: e1d2e0d0     	ldrsb	lr, [r2]
   10ccc: e35e0003     	cmp	lr, #3
   10cd0: ca000090     	bgt	0x10f18 <_ZN10CMediaMain8startHMIEv+0x504> @ imm = #0x240
   10cd4: e3a00008     	mov	r0, #8
   10cd8: ebfff12d     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x3b4c
   10cdc: e1a0100a     	mov	r1, r10
   10ce0: e1a02006     	mov	r2, r6
   10ce4: e1a07000     	mov	r7, r0
   10ce8: ebfff7d0     	bl	0xec30 <_ZN4QMapI7QStringjE13detach_helperEv+0xf0> @ imm = #-0x20c0
   10cec: e3570000     	cmp	r7, #0
   10cf0: 0a0000ab     	beq	0x10fa4 <_ZN10CMediaMain8startHMIEv+0x590> @ imm = #0x2ac
   10cf4: e3a00010     	mov	r0, #16
   10cf8: ebfff125     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x3b6c
   10cfc: e370000c     	cmn	r0, #12
   10d00: e1a06000     	mov	r6, r0
   10d04: 1580700c     	strne	r7, [r0, #0xc]
   10d08: 0a0000a7     	beq	0x10fac <_ZN10CMediaMain8startHMIEv+0x598> @ imm = #0x29c
   10d0c: e59fa308     	ldr	r10, [pc, #0x308]       @ 0x1101c <_ZN10CMediaMain8startHMIEv+0x608>
   10d10: e3a03001     	mov	r3, #1
   10d14: e795500a     	ldr	r5, [r5, r10]
   10d18: e5863004     	str	r3, [r6, #0x4]
   10d1c: e5863000     	str	r3, [r6]
   10d20: e5865008     	str	r5, [r6, #0x8]
   10d24: e1a00006     	mov	r0, r6
   10d28: e1a01007     	mov	r1, r7
   10d2c: e3a02001     	mov	r2, #1
   10d30: ebfff16b     	bl	0xd2e4 <_ZN15QtSharedPointer20ExternalRefCountData16setQObjectSharedEPK7QObjectb@plt> @ imm = #-0x3a54
   10d34: e594a010     	ldr	r10, [r4, #0x10]
   10d38: e584700c     	str	r7, [r4, #0xc]
   10d3c: e35a0000     	cmp	r10, #0
   10d40: e5846010     	str	r6, [r4, #0x10]
   10d44: 0a000010     	beq	0x10d8c <_ZN10CMediaMain8startHMIEv+0x378> @ imm = #0x40
   10d48: e28a0004     	add	r0, r10, #4
   10d4c: e1902f9f     	ldrex	r2, [r0]
   10d50: e2422001     	sub	r2, r2, #1
   10d54: e1801f92     	strex	r1, r2, [r0]
   10d58: e3310000     	teq	r1, #0
   10d5c: 1afffffa     	bne	0x10d4c <_ZN10CMediaMain8startHMIEv+0x338> @ imm = #-0x18
   10d60: e3520000     	cmp	r2, #0
   10d64: 0a000079     	beq	0x10f50 <_ZN10CMediaMain8startHMIEv+0x53c> @ imm = #0x1e4
   10d68: e19aef9f     	ldrex	lr, [r10]
   10d6c: e24ee001     	sub	lr, lr, #1
   10d70: e18a2f9e     	strex	r2, lr, [r10]
   10d74: e3320000     	teq	r2, #0
   10d78: 1afffffa     	bne	0x10d68 <_ZN10CMediaMain8startHMIEv+0x354> @ imm = #-0x18
   10d7c: e35e0000     	cmp	lr, #0
   10d80: 1a000001     	bne	0x10d8c <_ZN10CMediaMain8startHMIEv+0x378> @ imm = #0x4
   10d84: e1a0000a     	mov	r0, r10
   10d88: ebfff0fe     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x3c08
   10d8c: e3a00050     	mov	r0, #80
   10d90: ebfff0ff     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x3c04
   10d94: e1a01004     	mov	r1, r4
   10d98: e1a05000     	mov	r5, r0
   10d9c: ebfff18c     	bl	0xd3d4 <_ZN11HmiAfwkBaseC1EP7QObject@plt> @ imm = #-0x39d0
   10da0: e5845024     	str	r5, [r4, #0x24]
   10da4: e1a00004     	mov	r0, r4
   10da8: e3a01000     	mov	r1, #0
   10dac: ebfff152     	bl	0xd2fc <_ZN20ApplicationLifecycle20disableUserDetectionEb@plt> @ imm = #-0x3ab8
   10db0: e1a00004     	mov	r0, r4
   10db4: e3a0100a     	mov	r1, #10
   10db8: ebfff0d4     	bl	0xd110 <_ZN20ApplicationLifecycle5startEj@plt> @ imm = #-0x3cb0
   10dbc: e5997008     	ldr	r7, [r9, #0x8]
   10dc0: e1a05000     	mov	r5, r0
   10dc4: e3570000     	cmp	r7, #0
   10dc8: 0a000002     	beq	0x10dd8 <_ZN10CMediaMain8startHMIEv+0x3c4> @ imm = #0x8
   10dcc: e1d7c0d0     	ldrsb	r12, [r7]
   10dd0: e35c0003     	cmp	r12, #3
   10dd4: ca000061     	bgt	0x10f60 <_ZN10CMediaMain8startHMIEv+0x54c> @ imm = #0x184
   10dd8: e3550000     	cmp	r5, #0
   10ddc: 0a000007     	beq	0x10e00 <_ZN10CMediaMain8startHMIEv+0x3ec> @ imm = #0x1c
   10de0: e59d1834     	ldr	r1, [sp, #0x834]
   10de4: e1a00004     	mov	r0, r4
   10de8: e5984000     	ldr	r4, [r8]
   10dec: e1510004     	cmp	r1, r4
   10df0: 1a000070     	bne	0x10fb8 <_ZN10CMediaMain8startHMIEv+0x5a4> @ imm = #0x1c0
   10df4: e28dde83     	add	sp, sp, #2096
   10df8: e28dd008     	add	sp, sp, #8
   10dfc: e8bd87f0     	pop	{r4, r5, r6, r7, r8, r9, r10, pc}
   10e00: e28d6008     	add	r6, sp, #8
   10e04: e59fa214     	ldr	r10, [pc, #0x214]       @ 0x11020 <_ZN10CMediaMain8startHMIEv+0x60c>
   10e08: e59f2214     	ldr	r2, [pc, #0x214]        @ 0x11024 <_ZN10CMediaMain8startHMIEv+0x610>
   10e0c: e1a03004     	mov	r3, r4
   10e10: e5941024     	ldr	r1, [r4, #0x24]
   10e14: e08fe00a     	add	lr, pc, r10
   10e18: e58d5004     	str	r5, [sp, #0x4]
   10e1c: e1a00006     	mov	r0, r6
   10e20: e08f2002     	add	r2, pc, r2
   10e24: e58de000     	str	lr, [sp]
   10e28: ebfff0e5     	bl	0xd1c4 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x3c6c
   10e2c: e1a00006     	mov	r0, r6
   10e30: e28d5018     	add	r5, sp, #24
   10e34: ebfff148     	bl	0xd35c <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x3ae0
   10e38: e245700c     	sub	r7, r5, #12
   10e3c: e59f01e4     	ldr	r0, [pc, #0x1e4]        @ 0x11028 <_ZN10CMediaMain8startHMIEv+0x614>
   10e40: e3a09000     	mov	r9, #0
   10e44: e59f31e0     	ldr	r3, [pc, #0x1e0]        @ 0x1102c <_ZN10CMediaMain8startHMIEv+0x618>
   10e48: e5941024     	ldr	r1, [r4, #0x24]
   10e4c: e08fc000     	add	r12, pc, r0
   10e50: e08f2003     	add	r2, pc, r3
   10e54: e1a00007     	mov	r0, r7
   10e58: e58d9004     	str	r9, [sp, #0x4]
   10e5c: e1a03004     	mov	r3, r4
   10e60: e58dc000     	str	r12, [sp]
   10e64: ebfff0d6     	bl	0xd1c4 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x3ca8
   10e68: e1a00007     	mov	r0, r7
   10e6c: e59f61bc     	ldr	r6, [pc, #0x1bc]        @ 0x11030 <_ZN10CMediaMain8startHMIEv+0x61c>
   10e70: ebfff139     	bl	0xd35c <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x3b1c
   10e74: e2457008     	sub	r7, r5, #8
   10e78: e59f21b4     	ldr	r2, [pc, #0x1b4]        @ 0x11034 <_ZN10CMediaMain8startHMIEv+0x620>
   10e7c: e08fa006     	add	r10, pc, r6
   10e80: e5941024     	ldr	r1, [r4, #0x24]
   10e84: e3a0c000     	mov	r12, #0
   10e88: e08f2002     	add	r2, pc, r2
   10e8c: e1a00007     	mov	r0, r7
   10e90: e58da000     	str	r10, [sp]
   10e94: e1a03004     	mov	r3, r4
   10e98: e58dc004     	str	r12, [sp, #0x4]
   10e9c: ebfff0c8     	bl	0xd1c4 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x3ce0
   10ea0: e1a00007     	mov	r0, r7
   10ea4: e2456004     	sub	r6, r5, #4
   10ea8: ebfff12b     	bl	0xd35c <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x3b54
   10eac: e59f0184     	ldr	r0, [pc, #0x184]        @ 0x11038 <_ZN10CMediaMain8startHMIEv+0x624>
   10eb0: e59f3184     	ldr	r3, [pc, #0x184]        @ 0x1103c <_ZN10CMediaMain8startHMIEv+0x628>
   10eb4: e3a0a000     	mov	r10, #0
   10eb8: e5941024     	ldr	r1, [r4, #0x24]
   10ebc: e08f9000     	add	r9, pc, r0
   10ec0: e08f2003     	add	r2, pc, r3
   10ec4: e1a00006     	mov	r0, r6
   10ec8: e58d9000     	str	r9, [sp]
   10ecc: e1a03004     	mov	r3, r4
   10ed0: e58da004     	str	r10, [sp, #0x4]
   10ed4: ebfff0ba     	bl	0xd1c4 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x3d18
   10ed8: e59f7160     	ldr	r7, [pc, #0x160]        @ 0x11040 <_ZN10CMediaMain8startHMIEv+0x62c>
   10edc: e1a00006     	mov	r0, r6
   10ee0: e59f915c     	ldr	r9, [pc, #0x15c]        @ 0x11044 <_ZN10CMediaMain8startHMIEv+0x630>
   10ee4: ebfff11c     	bl	0xd35c <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x3b90
   10ee8: e5941024     	ldr	r1, [r4, #0x24]
   10eec: e3a02000     	mov	r2, #0
   10ef0: e08fc007     	add	r12, pc, r7
   10ef4: e58d2004     	str	r2, [sp, #0x4]
   10ef8: e1a00005     	mov	r0, r5
   10efc: e08f2009     	add	r2, pc, r9
   10f00: e58dc000     	str	r12, [sp]
   10f04: e1a03004     	mov	r3, r4
   10f08: ebfff0ad     	bl	0xd1c4 <_ZN7QObject7connectEPKS_PKcS1_S3_N2Qt14ConnectionTypeE@plt> @ imm = #-0x3d4c
   10f0c: e1a00005     	mov	r0, r5
   10f10: ebfff111     	bl	0xd35c <_ZN11QMetaObject10ConnectionD1Ev@plt> @ imm = #-0x3bbc
   10f14: eaffffb1     	b	0x10de0 <_ZN10CMediaMain8startHMIEv+0x3cc> @ imm = #-0x13c
   10f18: e28d701c     	add	r7, sp, #28
   10f1c: e1a00009     	mov	r0, r9
   10f20: e3a02004     	mov	r2, #4
   10f24: e1a01007     	mov	r1, r7
   10f28: ebfff0e7     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x3c64
   10f2c: e3500000     	cmp	r0, #0
   10f30: daffff67     	ble	0x10cd4 <_ZN10CMediaMain8startHMIEv+0x2c0> @ imm = #-0x264
   10f34: e59fc10c     	ldr	r12, [pc, #0x10c]       @ 0x11048 <_ZN10CMediaMain8startHMIEv+0x634>
   10f38: e1a00007     	mov	r0, r7
   10f3c: e08f100c     	add	r1, pc, r12
   10f40: ebfff162     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x3a78
   10f44: e1a00007     	mov	r0, r7
   10f48: ebfff067     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x3e64
   10f4c: eaffff60     	b	0x10cd4 <_ZN10CMediaMain8startHMIEv+0x2c0> @ imm = #-0x280
   10f50: e59a1008     	ldr	r1, [r10, #0x8]
   10f54: e1a0000a     	mov	r0, r10
   10f58: e12fff31     	blx	r1
   10f5c: eaffff81     	b	0x10d68 <_ZN10CMediaMain8startHMIEv+0x354> @ imm = #-0x1fc
   10f60: e1a00009     	mov	r0, r9
   10f64: e28d901c     	add	r9, sp, #28
   10f68: e3a02004     	mov	r2, #4
   10f6c: e1a01009     	mov	r1, r9
   10f70: ebfff0d5     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x3cac
   10f74: e3500000     	cmp	r0, #0
   10f78: daffff96     	ble	0x10dd8 <_ZN10CMediaMain8startHMIEv+0x3c4> @ imm = #-0x1a8
   10f7c: e59f30c8     	ldr	r3, [pc, #0xc8]         @ 0x1104c <_ZN10CMediaMain8startHMIEv+0x638>
   10f80: e1a00009     	mov	r0, r9
   10f84: e08f1003     	add	r1, pc, r3
   10f88: ebfff150     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x3ac0
   10f8c: e1a00009     	mov	r0, r9
   10f90: e1a01005     	mov	r1, r5
   10f94: ebfff150     	bl	0xd4dc <dlt_user_log_write_int@plt> @ imm = #-0x3ac0
   10f98: e1a00009     	mov	r0, r9
   10f9c: ebfff052     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x3eb8
   10fa0: eaffff8c     	b	0x10dd8 <_ZN10CMediaMain8startHMIEv+0x3c4> @ imm = #-0x1d0
   10fa4: e1a06007     	mov	r6, r7
   10fa8: eaffff61     	b	0x10d34 <_ZN10CMediaMain8startHMIEv+0x320> @ imm = #-0x27c
   10fac: e3500000     	cmp	r0, #0
   10fb0: 0affff5b     	beq	0x10d24 <_ZN10CMediaMain8startHMIEv+0x310> @ imm = #-0x294
   10fb4: eaffff54     	b	0x10d0c <_ZN10CMediaMain8startHMIEv+0x2f8> @ imm = #-0x2b0
   10fb8: ebfff04e     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x3ec8
   10fbc: e1a00007     	mov	r0, r7
   10fc0: ebfff070     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x3e40
   10fc4: e284003c     	add	r0, r4, #60
   10fc8: eb000397     	bl	0x11e2c <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x264> @ imm = #0xe5c
   10fcc: e594002c     	ldr	r0, [r4, #0x2c]
   10fd0: eb00047b     	bl	0x121c4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x2e0> @ imm = #0x11ec
   10fd4: e5940020     	ldr	r0, [r4, #0x20]
   10fd8: eb0003ef     	bl	0x11f9c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xb8> @ imm = #0xfbc
   10fdc: e5940018     	ldr	r0, [r4, #0x18]
   10fe0: eb000449     	bl	0x1210c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x228> @ imm = #0x1124
   10fe4: e5940010     	ldr	r0, [r4, #0x10]
   10fe8: eb000419     	bl	0x12054 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x170> @ imm = #0x1064
   10fec: e1a00004     	mov	r0, r4
   10ff0: ebfff08e     	bl	0xd230 <_ZN20ApplicationLifecycleD2Ev@plt> @ imm = #-0x3dc8
   10ff4: ebfff0a2     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x3d78
   10ff8: eafffff1     	b	0x10fc4 <_ZN10CMediaMain8startHMIEv+0x5b0> @ imm = #-0x3c
   10ffc: e1a00005     	mov	r0, r5
   11000: ebfff060     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x3e80
   11004: eaffffee     	b	0x10fc4 <_ZN10CMediaMain8startHMIEv+0x5b0> @ imm = #-0x48
   11008: 00007a1c     	andeq	r7, r0, r12, lsl r10
   1100c: 0000028c     	andeq	r0, r0, r12, lsl #5
   11010: 000001a4     	andeq	r0, r0, r4, lsr #3
   11014: 00000278     	andeq	r0, r0, r8, ror r2
   11018: 00000298     	muleq	r0, r8, r2
   1101c: 00000274     	andeq	r0, r0, r4, ror r2
   11020: 000051b4     	strheq	r5, [r0], -r4
   11024: 00005194     	muleq	r0, r4, r1
   11028: 0000519c     	muleq	r0, r12, r1
   1102c: 00005188     	andeq	r5, r0, r8, lsl #3
   11030: 00005190     	muleq	r0, r0, r1
   11034: 00005170     	andeq	r5, r0, r0, ror r1
   11038: 00005180     	andeq	r5, r0, r0, lsl #3
   1103c: 0000515c     	andeq	r5, r0, r12, asr r1
   11040: 00005188     	andeq	r5, r0, r8, lsl #3
   11044: 00005160     	andeq	r5, r0, r0, ror #2
   11048: 0000504c     	andeq	r5, r0, r12, asr #32
   1104c: 0000501c     	andeq	r5, r0, r12, lsl r0
   11050: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   11054: e1a05000     	mov	r5, r0
   11058: e59f6190     	ldr	r6, [pc, #0x190]        @ 0x111f0 <_ZN10CMediaMain8startHMIEv+0x7dc>
   1105c: e24dde82     	sub	sp, sp, #2080
   11060: e59f318c     	ldr	r3, [pc, #0x18c]        @ 0x111f4 <_ZN10CMediaMain8startHMIEv+0x7e0>
   11064: e24dd008     	sub	sp, sp, #8
   11068: e08f6006     	add	r6, pc, r6
   1106c: e59f2184     	ldr	r2, [pc, #0x184]        @ 0x111f8 <_ZN10CMediaMain8startHMIEv+0x7e4>
   11070: e1a04001     	mov	r4, r1
   11074: e7967003     	ldr	r7, [r6, r3]
   11078: e5970000     	ldr	r0, [r7]
   1107c: e58d0824     	str	r0, [sp, #0x824]
   11080: e7960002     	ldr	r0, [r6, r2]
   11084: e5908008     	ldr	r8, [r0, #0x8]
   11088: e3580000     	cmp	r8, #0
   1108c: 0a000002     	beq	0x1109c <_ZN10CMediaMain8startHMIEv+0x688> @ imm = #0x8
   11090: e1d8c0d0     	ldrsb	r12, [r8]
   11094: e35c0003     	cmp	r12, #3
   11098: ca000040     	bgt	0x111a0 <_ZN10CMediaMain8startHMIEv+0x78c> @ imm = #0x100
   1109c: e5854030     	str	r4, [r5, #0x30]
   110a0: e3e00000     	mvn	r0, #0
   110a4: ebfff04c     	bl	0xd1dc <_ZN6QEvent17registerEventTypeEi@plt> @ imm = #-0x3ed0
   110a8: e1a04000     	mov	r4, r0
   110ac: e3a0000c     	mov	r0, #12
   110b0: ebfff037     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x3f24
   110b4: e1a01004     	mov	r1, r4
   110b8: e1a08000     	mov	r8, r0
   110bc: ebfff05e     	bl	0xd23c <_ZN6QEventC1ENS_4TypeE@plt> @ imm = #-0x3e88
   110c0: e595003c     	ldr	r0, [r5, #0x3c]
   110c4: e5903000     	ldr	r3, [r0]
   110c8: e3530001     	cmp	r3, #1
   110cc: 9a000002     	bls	0x110dc <_ZN10CMediaMain8startHMIEv+0x6c8> @ imm = #0x8
   110d0: e285003c     	add	r0, r5, #60
   110d4: eb0004a7     	bl	0x12378 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x494> @ imm = #0x129c
   110d8: e595003c     	ldr	r0, [r5, #0x3c]
   110dc: e590300c     	ldr	r3, [r0, #0xc]
   110e0: e3530000     	cmp	r3, #0
   110e4: 0a00003a     	beq	0x111d4 <_ZN10CMediaMain8startHMIEv+0x7c0> @ imm = #0xe8
   110e8: e3a0c000     	mov	r12, #0
   110ec: ea000000     	b	0x110f4 <_ZN10CMediaMain8startHMIEv+0x6e0> @ imm = #0x0
   110f0: e1a03002     	mov	r3, r2
   110f4: e593200c     	ldr	r2, [r3, #0xc]
   110f8: e1540002     	cmp	r4, r2
   110fc: d5932004     	ldrle	r2, [r3, #0x4]
   11100: d1a0c003     	movle	r12, r3
   11104: c5932008     	ldrgt	r2, [r3, #0x8]
   11108: d3a01001     	movle	r1, #1
   1110c: c3a01000     	movgt	r1, #0
   11110: e3520000     	cmp	r2, #0
   11114: 1afffff5     	bne	0x110f0 <_ZN10CMediaMain8startHMIEv+0x6dc> @ imm = #-0x2c
   11118: e35c0000     	cmp	r12, #0
   1111c: 0a000002     	beq	0x1112c <_ZN10CMediaMain8startHMIEv+0x718> @ imm = #0x8
   11120: e59ce00c     	ldr	lr, [r12, #0xc]
   11124: e154000e     	cmp	r4, lr
   11128: aa000017     	bge	0x1118c <_ZN10CMediaMain8startHMIEv+0x778> @ imm = #0x5c
   1112c: e58d1000     	str	r1, [sp]
   11130: e3a02004     	mov	r2, #4
   11134: e3a01018     	mov	r1, #24
   11138: ebfff033     	bl	0xd20c <_ZN12QMapDataBase10createNodeEiiP12QMapNodeBaseb@plt> @ imm = #-0x3f34
   1113c: e370000c     	cmn	r0, #12
   11140: 1580400c     	strne	r4, [r0, #0xc]
   11144: e3700010     	cmn	r0, #16
   11148: 0a000004     	beq	0x11160 <_ZN10CMediaMain8startHMIEv+0x74c> @ imm = #0x10
   1114c: e59f10a8     	ldr	r1, [pc, #0xa8]         @ 0x111fc <_ZN10CMediaMain8startHMIEv+0x7e8>
   11150: e3a04000     	mov	r4, #0
   11154: e7966001     	ldr	r6, [r6, r1]
   11158: e5804014     	str	r4, [r0, #0x14]
   1115c: e5806010     	str	r6, [r0, #0x10]
   11160: e1a00005     	mov	r0, r5
   11164: e1a01008     	mov	r1, r8
   11168: e3a02000     	mov	r2, #0
   1116c: ebffeff9     	bl	0xd158 <_ZN16QCoreApplication9postEventEP7QObjectP6QEventi@plt> @ imm = #-0x401c
   11170: e59d5824     	ldr	r5, [sp, #0x824]
   11174: e5977000     	ldr	r7, [r7]
   11178: e1550007     	cmp	r5, r7
   1117c: 1a00001a     	bne	0x111ec <_ZN10CMediaMain8startHMIEv+0x7d8> @ imm = #0x68
   11180: e28dde82     	add	sp, sp, #2080
   11184: e28dd008     	add	sp, sp, #8
   11188: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   1118c: e59f0068     	ldr	r0, [pc, #0x68]         @ 0x111fc <_ZN10CMediaMain8startHMIEv+0x7e8>
   11190: e7963000     	ldr	r3, [r6, r0]
   11194: e58c2014     	str	r2, [r12, #0x14]
   11198: e58c3010     	str	r3, [r12, #0x10]
   1119c: eaffffef     	b	0x11160 <_ZN10CMediaMain8startHMIEv+0x74c> @ imm = #-0x44
   111a0: e28d800c     	add	r8, sp, #12
   111a4: e3a02004     	mov	r2, #4
   111a8: e1a01008     	mov	r1, r8
   111ac: ebfff046     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x3ee8
   111b0: e3500000     	cmp	r0, #0
   111b4: daffffb8     	ble	0x1109c <_ZN10CMediaMain8startHMIEv+0x688> @ imm = #-0x120
   111b8: e59fe040     	ldr	lr, [pc, #0x40]         @ 0x11200 <_ZN10CMediaMain8startHMIEv+0x7ec>
   111bc: e1a00008     	mov	r0, r8
   111c0: e08f100e     	add	r1, pc, lr
   111c4: ebfff0c1     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x3cfc
   111c8: e1a00008     	mov	r0, r8
   111cc: ebffefc6     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x40e8
   111d0: eaffffb1     	b	0x1109c <_ZN10CMediaMain8startHMIEv+0x688> @ imm = #-0x13c
   111d4: e2803008     	add	r3, r0, #8
   111d8: e3a01001     	mov	r1, #1
   111dc: eaffffd2     	b	0x1112c <_ZN10CMediaMain8startHMIEv+0x718> @ imm = #-0xb8
   111e0: e1a00008     	mov	r0, r8
   111e4: ebffefe7     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x4064
   111e8: ebfff025     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x3f6c
   111ec: ebffefc1     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x40fc
   111f0: 00007600     	andeq	r7, r0, r0, lsl #12
   111f4: 0000028c     	andeq	r0, r0, r12, lsl #5
   111f8: 00000298     	muleq	r0, r8, r2
   111fc: 00000208     	andeq	r0, r0, r8, lsl #4
   11200: 00004ed4     	ldrdeq	r4, r5, [r0], -r4
   11204: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   11208: e1a05000     	mov	r5, r0
   1120c: e59f4170     	ldr	r4, [pc, #0x170]        @ 0x11384 <_ZN10CMediaMain8startHMIEv+0x970>
   11210: e24dde82     	sub	sp, sp, #2080
   11214: e59f216c     	ldr	r2, [pc, #0x16c]        @ 0x11388 <_ZN10CMediaMain8startHMIEv+0x974>
   11218: e24dd008     	sub	sp, sp, #8
   1121c: e08f4004     	add	r4, pc, r4
   11220: e59f3164     	ldr	r3, [pc, #0x164]        @ 0x1138c <_ZN10CMediaMain8startHMIEv+0x978>
   11224: e7946002     	ldr	r6, [r4, r2]
   11228: e5960000     	ldr	r0, [r6]
   1122c: e58d0824     	str	r0, [sp, #0x824]
   11230: e7940003     	ldr	r0, [r4, r3]
   11234: e5901008     	ldr	r1, [r0, #0x8]
   11238: e3510000     	cmp	r1, #0
   1123c: 0a000002     	beq	0x1124c <_ZN10CMediaMain8startHMIEv+0x838> @ imm = #0x8
   11240: e1d170d0     	ldrsb	r7, [r1]
   11244: e3570003     	cmp	r7, #3
   11248: ca000031     	bgt	0x11314 <_ZN10CMediaMain8startHMIEv+0x900> @ imm = #0xc4
   1124c: e3e00000     	mvn	r0, #0
   11250: ebffefe1     	bl	0xd1dc <_ZN6QEvent17registerEventTypeEi@plt> @ imm = #-0x407c
   11254: e58d0000     	str	r0, [sp]
   11258: e3a0000c     	mov	r0, #12
   1125c: ebffefcc     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x40d0
   11260: e59d1000     	ldr	r1, [sp]
   11264: e1a07000     	mov	r7, r0
   11268: ebffeff3     	bl	0xd23c <_ZN6QEventC1ENS_4TypeE@plt> @ imm = #-0x4034
   1126c: e595203c     	ldr	r2, [r5, #0x3c]
   11270: e285803c     	add	r8, r5, #60
   11274: e592e000     	ldr	lr, [r2]
   11278: e35e0001     	cmp	lr, #1
   1127c: 9a000002     	bls	0x1128c <_ZN10CMediaMain8startHMIEv+0x878> @ imm = #0x8
   11280: e1a00008     	mov	r0, r8
   11284: eb00043b     	bl	0x12378 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x494> @ imm = #0x10ec
   11288: e595203c     	ldr	r2, [r5, #0x3c]
   1128c: e592300c     	ldr	r3, [r2, #0xc]
   11290: e3530000     	cmp	r3, #0
   11294: 0a00002b     	beq	0x11348 <_ZN10CMediaMain8startHMIEv+0x934> @ imm = #0xac
   11298: e59d0000     	ldr	r0, [sp]
   1129c: e3a0e000     	mov	lr, #0
   112a0: e593100c     	ldr	r1, [r3, #0xc]
   112a4: e1510000     	cmp	r1, r0
   112a8: a1a0e003     	movge	lr, r3
   112ac: b5933008     	ldrlt	r3, [r3, #0x8]
   112b0: a5933004     	ldrge	r3, [r3, #0x4]
   112b4: e3530000     	cmp	r3, #0
   112b8: 1afffff8     	bne	0x112a0 <_ZN10CMediaMain8startHMIEv+0x88c> @ imm = #-0x20
   112bc: e35e0000     	cmp	lr, #0
   112c0: 0a000020     	beq	0x11348 <_ZN10CMediaMain8startHMIEv+0x934> @ imm = #0x80
   112c4: e59ec00c     	ldr	r12, [lr, #0xc]
   112c8: e15c0000     	cmp	r12, r0
   112cc: d28ee010     	addle	lr, lr, #16
   112d0: ca00001c     	bgt	0x11348 <_ZN10CMediaMain8startHMIEv+0x934> @ imm = #0x70
   112d4: e59fc0b4     	ldr	r12, [pc, #0xb4]        @ 0x11390 <_ZN10CMediaMain8startHMIEv+0x97c>
   112d8: e3a03000     	mov	r3, #0
   112dc: e1a00005     	mov	r0, r5
   112e0: e1a01007     	mov	r1, r7
   112e4: e1a02003     	mov	r2, r3
   112e8: e794400c     	ldr	r4, [r4, r12]
   112ec: e58e3004     	str	r3, [lr, #0x4]
   112f0: e58e4000     	str	r4, [lr]
   112f4: ebffef97     	bl	0xd158 <_ZN16QCoreApplication9postEventEP7QObjectP6QEventi@plt> @ imm = #-0x41a4
   112f8: e59d5824     	ldr	r5, [sp, #0x824]
   112fc: e5966000     	ldr	r6, [r6]
   11300: e1550006     	cmp	r5, r6
   11304: 1a00001d     	bne	0x11380 <_ZN10CMediaMain8startHMIEv+0x96c> @ imm = #0x74
   11308: e28dde82     	add	sp, sp, #2080
   1130c: e28dd008     	add	sp, sp, #8
   11310: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   11314: e28d800c     	add	r8, sp, #12
   11318: e3a02004     	mov	r2, #4
   1131c: e1a01008     	mov	r1, r8
   11320: ebffefe9     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x405c
   11324: e3500000     	cmp	r0, #0
   11328: daffffc7     	ble	0x1124c <_ZN10CMediaMain8startHMIEv+0x838> @ imm = #-0xe4
   1132c: e59fc060     	ldr	r12, [pc, #0x60]        @ 0x11394 <_ZN10CMediaMain8startHMIEv+0x980>
   11330: e1a00008     	mov	r0, r8
   11334: e08f100c     	add	r1, pc, r12
   11338: ebfff064     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x3e70
   1133c: e1a00008     	mov	r0, r8
   11340: ebffef69     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x425c
   11344: eaffffc0     	b	0x1124c <_ZN10CMediaMain8startHMIEv+0x838> @ imm = #-0x100
   11348: e28dee82     	add	lr, sp, #2080
   1134c: e1a00008     	mov	r0, r8
   11350: e28e2008     	add	r2, lr, #8
   11354: e3a08000     	mov	r8, #0
   11358: e58d8004     	str	r8, [sp, #0x4]
   1135c: e5228820     	str	r8, [r2, #-0x820]!
   11360: e2421008     	sub	r1, r2, #8
   11364: e2422004     	sub	r2, r2, #4
   11368: eb000440     	bl	0x12470 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x58c> @ imm = #0x1100
   1136c: e280e010     	add	lr, r0, #16
   11370: eaffffd7     	b	0x112d4 <_ZN10CMediaMain8startHMIEv+0x8c0> @ imm = #-0xa4
   11374: e1a00007     	mov	r0, r7
   11378: ebffef82     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x41f8
   1137c: ebffefc0     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x4100
   11380: ebffef5c     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x4290
   11384: 0000744c     	andeq	r7, r0, r12, asr #8
   11388: 0000028c     	andeq	r0, r0, r12, lsl #5
   1138c: 00000298     	muleq	r0, r8, r2
   11390: 000001a8     	andeq	r0, r0, r8, lsr #3
   11394: 00004d8c     	andeq	r4, r0, r12, lsl #27
   11398: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   1139c: e1a05000     	mov	r5, r0
   113a0: e59f4170     	ldr	r4, [pc, #0x170]        @ 0x11518 <_ZN10CMediaMain8startHMIEv+0xb04>
   113a4: e24dde82     	sub	sp, sp, #2080
   113a8: e59f216c     	ldr	r2, [pc, #0x16c]        @ 0x1151c <_ZN10CMediaMain8startHMIEv+0xb08>
   113ac: e24dd008     	sub	sp, sp, #8
   113b0: e08f4004     	add	r4, pc, r4
   113b4: e59f3164     	ldr	r3, [pc, #0x164]        @ 0x11520 <_ZN10CMediaMain8startHMIEv+0xb0c>
   113b8: e7946002     	ldr	r6, [r4, r2]
   113bc: e5960000     	ldr	r0, [r6]
   113c0: e58d0824     	str	r0, [sp, #0x824]
   113c4: e7940003     	ldr	r0, [r4, r3]
   113c8: e5901008     	ldr	r1, [r0, #0x8]
   113cc: e3510000     	cmp	r1, #0
   113d0: 0a000002     	beq	0x113e0 <_ZN10CMediaMain8startHMIEv+0x9cc> @ imm = #0x8
   113d4: e1d170d0     	ldrsb	r7, [r1]
   113d8: e3570003     	cmp	r7, #3
   113dc: ca000031     	bgt	0x114a8 <_ZN10CMediaMain8startHMIEv+0xa94> @ imm = #0xc4
   113e0: e3e00000     	mvn	r0, #0
   113e4: ebffef7c     	bl	0xd1dc <_ZN6QEvent17registerEventTypeEi@plt> @ imm = #-0x4210
   113e8: e58d0000     	str	r0, [sp]
   113ec: e3a0000c     	mov	r0, #12
   113f0: ebffef67     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x4264
   113f4: e59d1000     	ldr	r1, [sp]
   113f8: e1a07000     	mov	r7, r0
   113fc: ebffef8e     	bl	0xd23c <_ZN6QEventC1ENS_4TypeE@plt> @ imm = #-0x41c8
   11400: e595203c     	ldr	r2, [r5, #0x3c]
   11404: e285803c     	add	r8, r5, #60
   11408: e592e000     	ldr	lr, [r2]
   1140c: e35e0001     	cmp	lr, #1
   11410: 9a000002     	bls	0x11420 <_ZN10CMediaMain8startHMIEv+0xa0c> @ imm = #0x8
   11414: e1a00008     	mov	r0, r8
   11418: eb0003d6     	bl	0x12378 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x494> @ imm = #0xf58
   1141c: e595203c     	ldr	r2, [r5, #0x3c]
   11420: e592300c     	ldr	r3, [r2, #0xc]
   11424: e3530000     	cmp	r3, #0
   11428: 0a00002b     	beq	0x114dc <_ZN10CMediaMain8startHMIEv+0xac8> @ imm = #0xac
   1142c: e59d0000     	ldr	r0, [sp]
   11430: e3a0e000     	mov	lr, #0
   11434: e593100c     	ldr	r1, [r3, #0xc]
   11438: e1510000     	cmp	r1, r0
   1143c: a1a0e003     	movge	lr, r3
   11440: b5933008     	ldrlt	r3, [r3, #0x8]
   11444: a5933004     	ldrge	r3, [r3, #0x4]
   11448: e3530000     	cmp	r3, #0
   1144c: 1afffff8     	bne	0x11434 <_ZN10CMediaMain8startHMIEv+0xa20> @ imm = #-0x20
   11450: e35e0000     	cmp	lr, #0
   11454: 0a000020     	beq	0x114dc <_ZN10CMediaMain8startHMIEv+0xac8> @ imm = #0x80
   11458: e59ec00c     	ldr	r12, [lr, #0xc]
   1145c: e15c0000     	cmp	r12, r0
   11460: d28ee010     	addle	lr, lr, #16
   11464: ca00001c     	bgt	0x114dc <_ZN10CMediaMain8startHMIEv+0xac8> @ imm = #0x70
   11468: e59fc0b4     	ldr	r12, [pc, #0xb4]        @ 0x11524 <_ZN10CMediaMain8startHMIEv+0xb10>
   1146c: e3a03000     	mov	r3, #0
   11470: e1a00005     	mov	r0, r5
   11474: e1a01007     	mov	r1, r7
   11478: e1a02003     	mov	r2, r3
   1147c: e794400c     	ldr	r4, [r4, r12]
   11480: e58e3004     	str	r3, [lr, #0x4]
   11484: e58e4000     	str	r4, [lr]
   11488: ebffef32     	bl	0xd158 <_ZN16QCoreApplication9postEventEP7QObjectP6QEventi@plt> @ imm = #-0x4338
   1148c: e59d5824     	ldr	r5, [sp, #0x824]
   11490: e5966000     	ldr	r6, [r6]
   11494: e1550006     	cmp	r5, r6
   11498: 1a00001d     	bne	0x11514 <_ZN10CMediaMain8startHMIEv+0xb00> @ imm = #0x74
   1149c: e28dde82     	add	sp, sp, #2080
   114a0: e28dd008     	add	sp, sp, #8
   114a4: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   114a8: e28d800c     	add	r8, sp, #12
   114ac: e3a02004     	mov	r2, #4
   114b0: e1a01008     	mov	r1, r8
   114b4: ebffef84     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x41f0
   114b8: e3500000     	cmp	r0, #0
   114bc: daffffc7     	ble	0x113e0 <_ZN10CMediaMain8startHMIEv+0x9cc> @ imm = #-0xe4
   114c0: e59fc060     	ldr	r12, [pc, #0x60]        @ 0x11528 <_ZN10CMediaMain8startHMIEv+0xb14>
   114c4: e1a00008     	mov	r0, r8
   114c8: e08f100c     	add	r1, pc, r12
   114cc: ebffefff     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x4004
   114d0: e1a00008     	mov	r0, r8
   114d4: ebffef04     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x43f0
   114d8: eaffffc0     	b	0x113e0 <_ZN10CMediaMain8startHMIEv+0x9cc> @ imm = #-0x100
   114dc: e28dee82     	add	lr, sp, #2080
   114e0: e1a00008     	mov	r0, r8
   114e4: e28e2008     	add	r2, lr, #8
   114e8: e3a08000     	mov	r8, #0
   114ec: e58d8004     	str	r8, [sp, #0x4]
   114f0: e5228820     	str	r8, [r2, #-0x820]!
   114f4: e2421008     	sub	r1, r2, #8
   114f8: e2422004     	sub	r2, r2, #4
   114fc: eb0003db     	bl	0x12470 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x58c> @ imm = #0xf6c
   11500: e280e010     	add	lr, r0, #16
   11504: eaffffd7     	b	0x11468 <_ZN10CMediaMain8startHMIEv+0xa54> @ imm = #-0xa4
   11508: e1a00007     	mov	r0, r7
   1150c: ebffef1d     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x438c
   11510: ebffef5b     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x4294
   11514: ebffeef7     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x4424
   11518: 000072b8     	strheq	r7, [r0], -r8
   1151c: 0000028c     	andeq	r0, r0, r12, lsl #5
   11520: 00000298     	muleq	r0, r8, r2
   11524: 00000268     	andeq	r0, r0, r8, ror #4
   11528: 00004bf8     	strdeq	r4, r5, [r0], -r8

0001152c <_ZN10CMediaMain21startMediaApplicationEv>:
   1152c: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
   11530: e1a06000     	mov	r6, r0
   11534: e59f72a8     	ldr	r7, [pc, #0x2a8]        @ 0x117e4 <_ZN10CMediaMain21startMediaApplicationEv+0x2b8>
   11538: e24dde82     	sub	sp, sp, #2080
   1153c: e59f22a4     	ldr	r2, [pc, #0x2a4]        @ 0x117e8 <_ZN10CMediaMain21startMediaApplicationEv+0x2bc>
   11540: e24dd004     	sub	sp, sp, #4
   11544: e08f7007     	add	r7, pc, r7
   11548: e59f329c     	ldr	r3, [pc, #0x29c]        @ 0x117ec <_ZN10CMediaMain21startMediaApplicationEv+0x2c0>
   1154c: e7979002     	ldr	r9, [r7, r2]
   11550: e5990000     	ldr	r0, [r9]
   11554: e58d081c     	str	r0, [sp, #0x81c]
   11558: e7970003     	ldr	r0, [r7, r3]
   1155c: e5901008     	ldr	r1, [r0, #0x8]
   11560: e3510000     	cmp	r1, #0
   11564: 0a000002     	beq	0x11574 <_ZN10CMediaMain21startMediaApplicationEv+0x48> @ imm = #0x8
   11568: e1d150d0     	ldrsb	r5, [r1]
   1156c: e3550003     	cmp	r5, #3
   11570: ca00007c     	bgt	0x11768 <_ZN10CMediaMain21startMediaApplicationEv+0x23c> @ imm = #0x1f0
   11574: e3a0002c     	mov	r0, #44
   11578: ebffef05     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x43ec
   1157c: e1a05000     	mov	r5, r0
   11580: ebffef87     	bl	0xd3a4 <_ZN8MediaApp33MediaApplicationProductionBuilderC1Ev@plt> @ imm = #-0x41e4
   11584: e3550000     	cmp	r5, #0
   11588: 01a04005     	moveq	r4, r5
   1158c: 0a00000b     	beq	0x115c0 <_ZN10CMediaMain21startMediaApplicationEv+0x94> @ imm = #0x2c
   11590: e3a00010     	mov	r0, #16
   11594: ebffeefe     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x4408
   11598: e370000c     	cmn	r0, #12
   1159c: e1a04000     	mov	r4, r0
   115a0: 1580500c     	strne	r5, [r0, #0xc]
   115a4: 0a000081     	beq	0x117b0 <_ZN10CMediaMain21startMediaApplicationEv+0x284> @ imm = #0x204
   115a8: e59fc240     	ldr	r12, [pc, #0x240]       @ 0x117f0 <_ZN10CMediaMain21startMediaApplicationEv+0x2c4>
   115ac: e3a0e001     	mov	lr, #1
   115b0: e797200c     	ldr	r2, [r7, r12]
   115b4: e584e004     	str	lr, [r4, #0x4]
   115b8: e584e000     	str	lr, [r4]
   115bc: e5842008     	str	r2, [r4, #0x8]
   115c0: e3a00050     	mov	r0, #80
   115c4: ebffeef2     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x4438
   115c8: e1a01005     	mov	r1, r5
   115cc: e1a08000     	mov	r8, r0
   115d0: ebffef6d     	bl	0xd38c <_ZN8MediaApp16MediaApplicationC1ERKNS_32MediaApplicationBuilderInterfaceE@plt> @ imm = #-0x424c
   115d4: e3580000     	cmp	r8, #0
   115d8: 0a00006f     	beq	0x1179c <_ZN10CMediaMain21startMediaApplicationEv+0x270> @ imm = #0x1bc
   115dc: e3a00010     	mov	r0, #16
   115e0: ebffeeeb     	bl	0xd194 <_Znwj@plt>      @ imm = #-0x4454
   115e4: e370000c     	cmn	r0, #12
   115e8: e1a05000     	mov	r5, r0
   115ec: 1580800c     	strne	r8, [r0, #0xc]
   115f0: 0a00006b     	beq	0x117a4 <_ZN10CMediaMain21startMediaApplicationEv+0x278> @ imm = #0x1ac
   115f4: e59f01f8     	ldr	r0, [pc, #0x1f8]        @ 0x117f4 <_ZN10CMediaMain21startMediaApplicationEv+0x2c8>
   115f8: e3a03001     	mov	r3, #1
   115fc: e7977000     	ldr	r7, [r7, r0]
   11600: e5853004     	str	r3, [r5, #0x4]
   11604: e5853000     	str	r3, [r5]
   11608: e5857008     	str	r7, [r5, #0x8]
   1160c: e1a00005     	mov	r0, r5
   11610: e1a01008     	mov	r1, r8
   11614: e3a02001     	mov	r2, #1
   11618: ebffef31     	bl	0xd2e4 <_ZN15QtSharedPointer20ExternalRefCountData16setQObjectSharedEPK7QObjectb@plt> @ imm = #-0x433c
   1161c: e1a01005     	mov	r1, r5
   11620: e5965020     	ldr	r5, [r6, #0x20]
   11624: e586801c     	str	r8, [r6, #0x1c]
   11628: e3550000     	cmp	r5, #0
   1162c: e5861020     	str	r1, [r6, #0x20]
   11630: 0a000010     	beq	0x11678 <_ZN10CMediaMain21startMediaApplicationEv+0x14c> @ imm = #0x40
   11634: e2858004     	add	r8, r5, #4
   11638: e198cf9f     	ldrex	r12, [r8]
   1163c: e24cc001     	sub	r12, r12, #1
   11640: e1881f9c     	strex	r1, r12, [r8]
   11644: e3310000     	teq	r1, #0
   11648: 1afffffa     	bne	0x11638 <_ZN10CMediaMain21startMediaApplicationEv+0x10c> @ imm = #-0x18
   1164c: e35c0000     	cmp	r12, #0
   11650: 0a00003c     	beq	0x11748 <_ZN10CMediaMain21startMediaApplicationEv+0x21c> @ imm = #0xf0
   11654: e195ef9f     	ldrex	lr, [r5]
   11658: e24ee001     	sub	lr, lr, #1
   1165c: e1852f9e     	strex	r2, lr, [r5]
   11660: e3320000     	teq	r2, #0
   11664: 1afffffa     	bne	0x11654 <_ZN10CMediaMain21startMediaApplicationEv+0x128> @ imm = #-0x18
   11668: e35e0000     	cmp	lr, #0
   1166c: 1a000001     	bne	0x11678 <_ZN10CMediaMain21startMediaApplicationEv+0x14c> @ imm = #0x4
   11670: e1a00005     	mov	r0, r5
   11674: ebffeec3     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x44f4
   11678: e5960030     	ldr	r0, [r6, #0x30]
   1167c: e3100001     	tst	r0, #1
   11680: 0a00002d     	beq	0x1173c <_ZN10CMediaMain21startMediaApplicationEv+0x210> @ imm = #0xb4
   11684: e5963034     	ldr	r3, [r6, #0x34]
   11688: e3530000     	cmp	r3, #0
   1168c: 0a000023     	beq	0x11720 <_ZN10CMediaMain21startMediaApplicationEv+0x1f4> @ imm = #0x8c
   11690: e5960038     	ldr	r0, [r6, #0x38]
   11694: e3100001     	tst	r0, #1
   11698: 008600c0     	addeq	r0, r6, r0, asr #1
   1169c: 1a000022     	bne	0x1172c <_ZN10CMediaMain21startMediaApplicationEv+0x200> @ imm = #0x88
   116a0: e12fff33     	blx	r3
   116a4: e5961030     	ldr	r1, [r6, #0x30]
   116a8: e3110002     	tst	r1, #2
   116ac: 0a000001     	beq	0x116b8 <_ZN10CMediaMain21startMediaApplicationEv+0x18c> @ imm = #0x4
   116b0: e1a00006     	mov	r0, r6
   116b4: ebffff37     	bl	0x11398 <_ZN10CMediaMain8startHMIEv+0x984> @ imm = #-0x324
   116b8: e3540000     	cmp	r4, #0
   116bc: 0a000010     	beq	0x11704 <_ZN10CMediaMain21startMediaApplicationEv+0x1d8> @ imm = #0x40
   116c0: e2846004     	add	r6, r4, #4
   116c4: e1965f9f     	ldrex	r5, [r6]
   116c8: e2455001     	sub	r5, r5, #1
   116cc: e1861f95     	strex	r1, r5, [r6]
   116d0: e3310000     	teq	r1, #0
   116d4: 1afffffa     	bne	0x116c4 <_ZN10CMediaMain21startMediaApplicationEv+0x198> @ imm = #-0x18
   116d8: e3550000     	cmp	r5, #0
   116dc: 0a00001d     	beq	0x11758 <_ZN10CMediaMain21startMediaApplicationEv+0x22c> @ imm = #0x74
   116e0: e194cf9f     	ldrex	r12, [r4]
   116e4: e24cc001     	sub	r12, r12, #1
   116e8: e1842f9c     	strex	r2, r12, [r4]
   116ec: e3320000     	teq	r2, #0
   116f0: 1afffffa     	bne	0x116e0 <_ZN10CMediaMain21startMediaApplicationEv+0x1b4> @ imm = #-0x18
   116f4: e35c0000     	cmp	r12, #0
   116f8: 1a000001     	bne	0x11704 <_ZN10CMediaMain21startMediaApplicationEv+0x1d8> @ imm = #0x4
   116fc: e1a00004     	mov	r0, r4
   11700: ebffeea0     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x4580
   11704: e59d481c     	ldr	r4, [sp, #0x81c]
   11708: e5999000     	ldr	r9, [r9]
   1170c: e1540009     	cmp	r4, r9
   11710: 1a000029     	bne	0x117bc <_ZN10CMediaMain21startMediaApplicationEv+0x290> @ imm = #0xa4
   11714: e28dde82     	add	sp, sp, #2080
   11718: e28dd004     	add	sp, sp, #4
   1171c: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
   11720: e5960038     	ldr	r0, [r6, #0x38]
   11724: e3100001     	tst	r0, #1
   11728: 0affffdd     	beq	0x116a4 <_ZN10CMediaMain21startMediaApplicationEv+0x178> @ imm = #-0x8c
   1172c: e79670c0     	ldr	r7, [r6, r0, asr #1]
   11730: e08600c0     	add	r0, r6, r0, asr #1
   11734: e7973003     	ldr	r3, [r7, r3]
   11738: eaffffd8     	b	0x116a0 <_ZN10CMediaMain21startMediaApplicationEv+0x174> @ imm = #-0xa0
   1173c: e1a00006     	mov	r0, r6
   11740: ebfffeaf     	bl	0x11204 <_ZN10CMediaMain8startHMIEv+0x7f0> @ imm = #-0x544
   11744: eaffffce     	b	0x11684 <_ZN10CMediaMain21startMediaApplicationEv+0x158> @ imm = #-0xc8
   11748: e5952008     	ldr	r2, [r5, #0x8]
   1174c: e1a00005     	mov	r0, r5
   11750: e12fff32     	blx	r2
   11754: eaffffbe     	b	0x11654 <_ZN10CMediaMain21startMediaApplicationEv+0x128> @ imm = #-0x108
   11758: e5948008     	ldr	r8, [r4, #0x8]
   1175c: e1a00004     	mov	r0, r4
   11760: e12fff38     	blx	r8
   11764: eaffffdd     	b	0x116e0 <_ZN10CMediaMain21startMediaApplicationEv+0x1b4> @ imm = #-0x8c
   11768: e28d4004     	add	r4, sp, #4
   1176c: e3a02004     	mov	r2, #4
   11770: e1a01004     	mov	r1, r4
   11774: ebffeed4     	bl	0xd2cc <dlt_user_log_write_start@plt> @ imm = #-0x44b0
   11778: e3500000     	cmp	r0, #0
   1177c: daffff7c     	ble	0x11574 <_ZN10CMediaMain21startMediaApplicationEv+0x48> @ imm = #-0x210
   11780: e59f8070     	ldr	r8, [pc, #0x70]         @ 0x117f8 <_ZN10CMediaMain21startMediaApplicationEv+0x2cc>
   11784: e1a00004     	mov	r0, r4
   11788: e08f1008     	add	r1, pc, r8
   1178c: ebffef4f     	bl	0xd4d0 <dlt_user_log_write_string@plt> @ imm = #-0x42c4
   11790: e1a00004     	mov	r0, r4
   11794: ebffee54     	bl	0xd0ec <dlt_user_log_write_finish@plt> @ imm = #-0x46b0
   11798: eaffff75     	b	0x11574 <_ZN10CMediaMain21startMediaApplicationEv+0x48> @ imm = #-0x22c
   1179c: e1a01008     	mov	r1, r8
   117a0: eaffff9e     	b	0x11620 <_ZN10CMediaMain21startMediaApplicationEv+0xf4> @ imm = #-0x188
   117a4: e3500000     	cmp	r0, #0
   117a8: 0affff97     	beq	0x1160c <_ZN10CMediaMain21startMediaApplicationEv+0xe0> @ imm = #-0x1a4
   117ac: eaffff90     	b	0x115f4 <_ZN10CMediaMain21startMediaApplicationEv+0xc8> @ imm = #-0x1c0
   117b0: e3500000     	cmp	r0, #0
   117b4: 0affff81     	beq	0x115c0 <_ZN10CMediaMain21startMediaApplicationEv+0x94> @ imm = #-0x1fc
   117b8: eaffff7a     	b	0x115a8 <_ZN10CMediaMain21startMediaApplicationEv+0x7c> @ imm = #-0x218
   117bc: ebffee4d     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x46cc
   117c0: e1a00005     	mov	r0, r5
   117c4: ebffee6f     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x4644
   117c8: ebffeead     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x454c
   117cc: e1a00008     	mov	r0, r8
   117d0: ebffee6c     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x4650
   117d4: e1a00004     	mov	r0, r4
   117d8: eb00024b     	bl	0x1210c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x228> @ imm = #0x92c
   117dc: ebffeea8     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x4560
   117e0: eafffffb     	b	0x117d4 <_ZN10CMediaMain21startMediaApplicationEv+0x2a8> @ imm = #-0x14
   117e4: 00007124     	andeq	r7, r0, r4, lsr #2
   117e8: 0000028c     	andeq	r0, r0, r12, lsl #5
   117ec: 00000298     	muleq	r0, r8, r2
   117f0: 000001c0     	andeq	r0, r0, r0, asr #3
   117f4: 000002a8     	andeq	r0, r0, r8, lsr #5
   117f8: 0000495c     	andeq	r4, r0, r12, asr r9
   117fc: e59f224c     	ldr	r2, [pc, #0x24c]        @ 0x11a50 <_ZN10CMediaMain21startMediaApplicationEv+0x524>
   11800: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   11804: e1a06000     	mov	r6, r0
   11808: e59f0244     	ldr	r0, [pc, #0x244]        @ 0x11a54 <_ZN10CMediaMain21startMediaApplicationEv+0x528>
   1180c: e08f2002     	add	r2, pc, r2
   11810: e596303c     	ldr	r3, [r6, #0x3c]
   11814: e1a08001     	mov	r8, r1
   11818: e1d1c0b8     	ldrh	r12, [r1, #8]
   1181c: e24dd018     	sub	sp, sp, #24
   11820: e7925000     	ldr	r5, [r2, r0]
   11824: e286703c     	add	r7, r6, #60
   11828: e5931000     	ldr	r1, [r3]
   1182c: e58dc008     	str	r12, [sp, #0x8]
   11830: e5954000     	ldr	r4, [r5]
   11834: e3510001     	cmp	r1, #1
   11838: e58d4014     	str	r4, [sp, #0x14]
   1183c: 9a000002     	bls	0x1184c <_ZN10CMediaMain21startMediaApplicationEv+0x320> @ imm = #0x8
   11840: e1a00007     	mov	r0, r7
   11844: eb0002cb     	bl	0x12378 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x494> @ imm = #0xb2c
   11848: e596303c     	ldr	r3, [r6, #0x3c]
   1184c: e593300c     	ldr	r3, [r3, #0xc]
   11850: e3530000     	cmp	r3, #0
   11854: 0a000060     	beq	0x119dc <_ZN10CMediaMain21startMediaApplicationEv+0x4b0> @ imm = #0x180
   11858: e59dc008     	ldr	r12, [sp, #0x8]
   1185c: e3a04000     	mov	r4, #0
   11860: e593200c     	ldr	r2, [r3, #0xc]
   11864: e152000c     	cmp	r2, r12
   11868: a1a04003     	movge	r4, r3
   1186c: b5933008     	ldrlt	r3, [r3, #0x8]
   11870: a5933004     	ldrge	r3, [r3, #0x4]
   11874: e3530000     	cmp	r3, #0
   11878: 1afffff8     	bne	0x11860 <_ZN10CMediaMain21startMediaApplicationEv+0x334> @ imm = #-0x20
   1187c: e3540000     	cmp	r4, #0
   11880: 0a000055     	beq	0x119dc <_ZN10CMediaMain21startMediaApplicationEv+0x4b0> @ imm = #0x154
   11884: e594300c     	ldr	r3, [r4, #0xc]
   11888: e153000c     	cmp	r3, r12
   1188c: d2840010     	addle	r0, r4, #16
   11890: ca000051     	bgt	0x119dc <_ZN10CMediaMain21startMediaApplicationEv+0x4b0> @ imm = #0x144
   11894: e590c000     	ldr	r12, [r0]
   11898: e5900004     	ldr	r0, [r0, #0x4]
   1189c: e35c0000     	cmp	r12, #0
   118a0: 0a00004a     	beq	0x119d0 <_ZN10CMediaMain21startMediaApplicationEv+0x4a4> @ imm = #0x128
   118a4: e596003c     	ldr	r0, [r6, #0x3c]
   118a8: e1d880b8     	ldrh	r8, [r8, #8]
   118ac: e5904000     	ldr	r4, [r0]
   118b0: e3540001     	cmp	r4, #1
   118b4: 9a000002     	bls	0x118c4 <_ZN10CMediaMain21startMediaApplicationEv+0x398> @ imm = #0x8
   118b8: e1a00007     	mov	r0, r7
   118bc: eb0002ad     	bl	0x12378 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x494> @ imm = #0xab4
   118c0: e596003c     	ldr	r0, [r6, #0x3c]
   118c4: e590e00c     	ldr	lr, [r0, #0xc]
   118c8: e35e0000     	cmp	lr, #0
   118cc: 0a00000d     	beq	0x11908 <_ZN10CMediaMain21startMediaApplicationEv+0x3dc> @ imm = #0x34
   118d0: e1a0300e     	mov	r3, lr
   118d4: e3a01000     	mov	r1, #0
   118d8: e593200c     	ldr	r2, [r3, #0xc]
   118dc: e1520008     	cmp	r2, r8
   118e0: a1a01003     	movge	r1, r3
   118e4: b5933008     	ldrlt	r3, [r3, #0x8]
   118e8: a5933004     	ldrge	r3, [r3, #0x4]
   118ec: e3530000     	cmp	r3, #0
   118f0: 1afffff8     	bne	0x118d8 <_ZN10CMediaMain21startMediaApplicationEv+0x3ac> @ imm = #-0x20
   118f4: e3510000     	cmp	r1, #0
   118f8: 0a000002     	beq	0x11908 <_ZN10CMediaMain21startMediaApplicationEv+0x3dc> @ imm = #0x8
   118fc: e591c00c     	ldr	r12, [r1, #0xc]
   11900: e15c0008     	cmp	r12, r8
   11904: da000020     	ble	0x1198c <_ZN10CMediaMain21startMediaApplicationEv+0x460> @ imm = #0x80
   11908: e5903000     	ldr	r3, [r0]
   1190c: e3530001     	cmp	r3, #1
   11910: 91a0300e     	movls	r3, lr
   11914: 9a000003     	bls	0x11928 <_ZN10CMediaMain21startMediaApplicationEv+0x3fc> @ imm = #0xc
   11918: e1a00007     	mov	r0, r7
   1191c: eb000295     	bl	0x12378 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x494> @ imm = #0xa54
   11920: e596003c     	ldr	r0, [r6, #0x3c]
   11924: e590300c     	ldr	r3, [r0, #0xc]
   11928: e3530000     	cmp	r3, #0
   1192c: 0a000033     	beq	0x11a00 <_ZN10CMediaMain21startMediaApplicationEv+0x4d4> @ imm = #0xcc
   11930: e3a07000     	mov	r7, #0
   11934: ea000000     	b	0x1193c <_ZN10CMediaMain21startMediaApplicationEv+0x410> @ imm = #0x0
   11938: e1a03004     	mov	r3, r4
   1193c: e593400c     	ldr	r4, [r3, #0xc]
   11940: e1540008     	cmp	r4, r8
   11944: a5934004     	ldrge	r4, [r3, #0x4]
   11948: a1a07003     	movge	r7, r3
   1194c: b5934008     	ldrlt	r4, [r3, #0x8]
   11950: a3a01001     	movge	r1, #1
   11954: b3a01000     	movlt	r1, #0
   11958: e3540000     	cmp	r4, #0
   1195c: 1afffff5     	bne	0x11938 <_ZN10CMediaMain21startMediaApplicationEv+0x40c> @ imm = #-0x2c
   11960: e3570000     	cmp	r7, #0
   11964: 0a000027     	beq	0x11a08 <_ZN10CMediaMain21startMediaApplicationEv+0x4dc> @ imm = #0x9c
   11968: e597e00c     	ldr	lr, [r7, #0xc]
   1196c: e15e0008     	cmp	lr, r8
   11970: ca000024     	bgt	0x11a08 <_ZN10CMediaMain21startMediaApplicationEv+0x4dc> @ imm = #0x90
   11974: e1a03004     	mov	r3, r4
   11978: e1a02004     	mov	r2, r4
   1197c: e5874010     	str	r4, [r7, #0x10]
   11980: e5874014     	str	r4, [r7, #0x14]
   11984: e0860003     	add	r0, r6, r3
   11988: ea000008     	b	0x119b0 <_ZN10CMediaMain21startMediaApplicationEv+0x484> @ imm = #0x20
   1198c: e5910014     	ldr	r0, [r1, #0x14]
   11990: e5912010     	ldr	r2, [r1, #0x10]
   11994: e2001001     	and	r1, r0, #1
   11998: e1a030c0     	asr	r3, r0, #1
   1199c: e3510000     	cmp	r1, #0
   119a0: 0afffff7     	beq	0x11984 <_ZN10CMediaMain21startMediaApplicationEv+0x458> @ imm = #-0x24
   119a4: e796c003     	ldr	r12, [r6, r3]
   119a8: e0860003     	add	r0, r6, r3
   119ac: e79c2002     	ldr	r2, [r12, r2]
   119b0: e12fff32     	blx	r2
   119b4: e59d6014     	ldr	r6, [sp, #0x14]
   119b8: e3a00000     	mov	r0, #0
   119bc: e5955000     	ldr	r5, [r5]
   119c0: e1560005     	cmp	r6, r5
   119c4: 1a000020     	bne	0x11a4c <_ZN10CMediaMain21startMediaApplicationEv+0x520> @ imm = #0x80
   119c8: e28dd018     	add	sp, sp, #24
   119cc: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   119d0: e3100001     	tst	r0, #1
   119d4: 1affffb2     	bne	0x118a4 <_ZN10CMediaMain21startMediaApplicationEv+0x378> @ imm = #-0x138
   119d8: eafffff5     	b	0x119b4 <_ZN10CMediaMain21startMediaApplicationEv+0x488> @ imm = #-0x2c
   119dc: e1a00007     	mov	r0, r7
   119e0: e28d1008     	add	r1, sp, #8
   119e4: e28d200c     	add	r2, sp, #12
   119e8: e3a0e000     	mov	lr, #0
   119ec: e58de00c     	str	lr, [sp, #0xc]
   119f0: e58de010     	str	lr, [sp, #0x10]
   119f4: eb00029d     	bl	0x12470 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x58c> @ imm = #0xa74
   119f8: e2800010     	add	r0, r0, #16
   119fc: eaffffa4     	b	0x11894 <_ZN10CMediaMain21startMediaApplicationEv+0x368> @ imm = #-0x170
   11a00: e2803008     	add	r3, r0, #8
   11a04: e3a01001     	mov	r1, #1
   11a08: e3a02004     	mov	r2, #4
   11a0c: e58d1000     	str	r1, [sp]
   11a10: e3a01018     	mov	r1, #24
   11a14: ebffedfc     	bl	0xd20c <_ZN12QMapDataBase10createNodeEiiP12QMapNodeBaseb@plt> @ imm = #-0x4810
   11a18: e370000c     	cmn	r0, #12
   11a1c: 1580800c     	strne	r8, [r0, #0xc]
   11a20: e3700010     	cmn	r0, #16
   11a24: 13a02000     	movne	r2, #0
   11a28: 15802010     	strne	r2, [r0, #0x10]
   11a2c: 11a03002     	movne	r3, r2
   11a30: 15802014     	strne	r2, [r0, #0x14]
   11a34: 1affffd2     	bne	0x11984 <_ZN10CMediaMain21startMediaApplicationEv+0x458> @ imm = #-0xb8
   11a38: e5908014     	ldr	r8, [r0, #0x14]
   11a3c: e5902010     	ldr	r2, [r0, #0x10]
   11a40: e2081001     	and	r1, r8, #1
   11a44: e1a030c8     	asr	r3, r8, #1
   11a48: eaffffd3     	b	0x1199c <_ZN10CMediaMain21startMediaApplicationEv+0x470> @ imm = #-0xb4
   11a4c: ebffeda9     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x495c
   11a50: 00006e5c     	andeq	r6, r0, r12, asr lr
   11a54: 0000028c     	andeq	r0, r0, r12, lsl #5

00011a58 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI19GuiMediaApplicationNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE>:
   11a58: e59f304c     	ldr	r3, [pc, #0x4c]         @ 0x11aac <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI19GuiMediaApplicationNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x54>
   11a5c: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x11ab0 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI19GuiMediaApplicationNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x58>
   11a60: e08f3003     	add	r3, pc, r3
   11a64: e590000c     	ldr	r0, [r0, #0xc]
   11a68: e92d4010     	push	{r4, lr}
   11a6c: e24dd008     	sub	sp, sp, #8
   11a70: e7934002     	ldr	r4, [r3, r2]
   11a74: e3500000     	cmp	r0, #0
   11a78: e5941000     	ldr	r1, [r4]
   11a7c: e58d1004     	str	r1, [sp, #0x4]
   11a80: 0a000002     	beq	0x11a90 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI19GuiMediaApplicationNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x38> @ imm = #0x8
   11a84: e590c000     	ldr	r12, [r0]
   11a88: e59c3010     	ldr	r3, [r12, #0x10]
   11a8c: e12fff33     	blx	r3
   11a90: e59d0004     	ldr	r0, [sp, #0x4]
   11a94: e5942000     	ldr	r2, [r4]
   11a98: e1500002     	cmp	r0, r2
   11a9c: 1a000001     	bne	0x11aa8 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI19GuiMediaApplicationNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x50> @ imm = #0x4
   11aa0: e28dd008     	add	sp, sp, #8
   11aa4: e8bd8010     	pop	{r4, pc}
   11aa8: ebffed92     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x49b8
   11aac: 00006c08     	andeq	r6, r0, r8, lsl #24
   11ab0: 0000028c     	andeq	r0, r0, r12, lsl #5

00011ab4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp16MediaApplicationENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE>:
   11ab4: e59f304c     	ldr	r3, [pc, #0x4c]         @ 0x11b08 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp16MediaApplicationENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x54>
   11ab8: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x11b0c <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp16MediaApplicationENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x58>
   11abc: e08f3003     	add	r3, pc, r3
   11ac0: e590000c     	ldr	r0, [r0, #0xc]
   11ac4: e92d4010     	push	{r4, lr}
   11ac8: e24dd008     	sub	sp, sp, #8
   11acc: e7934002     	ldr	r4, [r3, r2]
   11ad0: e3500000     	cmp	r0, #0
   11ad4: e5941000     	ldr	r1, [r4]
   11ad8: e58d1004     	str	r1, [sp, #0x4]
   11adc: 0a000002     	beq	0x11aec <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp16MediaApplicationENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x38> @ imm = #0x8
   11ae0: e590c000     	ldr	r12, [r0]
   11ae4: e59c3010     	ldr	r3, [r12, #0x10]
   11ae8: e12fff33     	blx	r3
   11aec: e59d0004     	ldr	r0, [sp, #0x4]
   11af0: e5942000     	ldr	r2, [r4]
   11af4: e1500002     	cmp	r0, r2
   11af8: 1a000001     	bne	0x11b04 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp16MediaApplicationENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x50> @ imm = #0x4
   11afc: e28dd008     	add	sp, sp, #8
   11b00: e8bd8010     	pop	{r4, pc}
   11b04: ebffed7b     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x4a14
   11b08: 00006bac     	andeq	r6, r0, r12, lsr #23
   11b0c: 0000028c     	andeq	r0, r0, r12, lsl #5

00011b10 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI12MediaHMIMainNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE>:
   11b10: e59f304c     	ldr	r3, [pc, #0x4c]         @ 0x11b64 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI12MediaHMIMainNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x54>
   11b14: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x11b68 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI12MediaHMIMainNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x58>
   11b18: e08f3003     	add	r3, pc, r3
   11b1c: e590000c     	ldr	r0, [r0, #0xc]
   11b20: e92d4010     	push	{r4, lr}
   11b24: e24dd008     	sub	sp, sp, #8
   11b28: e7934002     	ldr	r4, [r3, r2]
   11b2c: e3500000     	cmp	r0, #0
   11b30: e5941000     	ldr	r1, [r4]
   11b34: e58d1004     	str	r1, [sp, #0x4]
   11b38: 0a000002     	beq	0x11b48 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI12MediaHMIMainNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x38> @ imm = #0x8
   11b3c: e590c000     	ldr	r12, [r0]
   11b40: e59c3010     	ldr	r3, [r12, #0x10]
   11b44: e12fff33     	blx	r3
   11b48: e59d0004     	ldr	r0, [sp, #0x4]
   11b4c: e5942000     	ldr	r2, [r4]
   11b50: e1500002     	cmp	r0, r2
   11b54: 1a000001     	bne	0x11b60 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI12MediaHMIMainNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x50> @ imm = #0x4
   11b58: e28dd008     	add	sp, sp, #8
   11b5c: e8bd8010     	pop	{r4, pc}
   11b60: ebffed64     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x4a70
   11b64: 00006b50     	andeq	r6, r0, r0, asr r11
   11b68: 0000028c     	andeq	r0, r0, r12, lsl #5
   11b6c: e59f304c     	ldr	r3, [pc, #0x4c]         @ 0x11bc0 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI12MediaHMIMainNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0xb0>
   11b70: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x11bc4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI12MediaHMIMainNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0xb4>
   11b74: e08f3003     	add	r3, pc, r3
   11b78: e590000c     	ldr	r0, [r0, #0xc]
   11b7c: e92d4010     	push	{r4, lr}
   11b80: e24dd008     	sub	sp, sp, #8
   11b84: e7934002     	ldr	r4, [r3, r2]
   11b88: e3500000     	cmp	r0, #0
   11b8c: e5941000     	ldr	r1, [r4]
   11b90: e58d1004     	str	r1, [sp, #0x4]
   11b94: 0a000002     	beq	0x11ba4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI12MediaHMIMainNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x94> @ imm = #0x8
   11b98: e590c000     	ldr	r12, [r0]
   11b9c: e59c3010     	ldr	r3, [r12, #0x10]
   11ba0: e12fff33     	blx	r3
   11ba4: e59d0004     	ldr	r0, [sp, #0x4]
   11ba8: e5942000     	ldr	r2, [r4]
   11bac: e1500002     	cmp	r0, r2
   11bb0: 1a000001     	bne	0x11bbc <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterI12MediaHMIMainNS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0xac> @ imm = #0x4
   11bb4: e28dd008     	add	sp, sp, #8
   11bb8: e8bd8010     	pop	{r4, pc}
   11bbc: ebffed4d     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x4acc
   11bc0: 00006af4     	strdeq	r6, r7, [r0], -r4
   11bc4: 0000028c     	andeq	r0, r0, r12, lsl #5

00011bc8 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE>:
   11bc8: e59f3250     	ldr	r3, [pc, #0x250]        @ 0x11e20 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x258>
   11bcc: e59f2250     	ldr	r2, [pc, #0x250]        @ 0x11e24 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x25c>
   11bd0: e08f3003     	add	r3, pc, r3
   11bd4: e92d4070     	push	{r4, r5, r6, lr}
   11bd8: e24dd008     	sub	sp, sp, #8
   11bdc: e7936002     	ldr	r6, [r3, r2]
   11be0: e590500c     	ldr	r5, [r0, #0xc]
   11be4: e5960000     	ldr	r0, [r6]
   11be8: e3550000     	cmp	r5, #0
   11bec: e58d0004     	str	r0, [sp, #0x4]
   11bf0: 0a000083     	beq	0x11e04 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x23c> @ imm = #0x20c
   11bf4: e59fc22c     	ldr	r12, [pc, #0x22c]       @ 0x11e28 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x260>
   11bf8: e5954028     	ldr	r4, [r5, #0x28]
   11bfc: e793e00c     	ldr	lr, [r3, r12]
   11c00: e3540000     	cmp	r4, #0
   11c04: e28e3008     	add	r3, lr, #8
   11c08: e5853000     	str	r3, [r5]
   11c0c: 0a000010     	beq	0x11c54 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x8c> @ imm = #0x40
   11c10: e2840004     	add	r0, r4, #4
   11c14: e1902f9f     	ldrex	r2, [r0]
   11c18: e2422001     	sub	r2, r2, #1
   11c1c: e1801f92     	strex	r1, r2, [r0]
   11c20: e3310000     	teq	r1, #0
   11c24: 1afffffa     	bne	0x11c14 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x4c> @ imm = #-0x18
   11c28: e3520000     	cmp	r2, #0
   11c2c: 0a000060     	beq	0x11db4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x1ec> @ imm = #0x180
   11c30: e194cf9f     	ldrex	r12, [r4]
   11c34: e24cc001     	sub	r12, r12, #1
   11c38: e1842f9c     	strex	r2, r12, [r4]
   11c3c: e3320000     	teq	r2, #0
   11c40: 1afffffa     	bne	0x11c30 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x68> @ imm = #-0x18
   11c44: e35c0000     	cmp	r12, #0
   11c48: 1a000001     	bne	0x11c54 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x8c> @ imm = #0x4
   11c4c: e1a00004     	mov	r0, r4
   11c50: ebffed4c     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x4ad0
   11c54: e5954020     	ldr	r4, [r5, #0x20]
   11c58: e3540000     	cmp	r4, #0
   11c5c: 0a000010     	beq	0x11ca4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0xdc> @ imm = #0x40
   11c60: e284e004     	add	lr, r4, #4
   11c64: e19e3f9f     	ldrex	r3, [lr]
   11c68: e2433001     	sub	r3, r3, #1
   11c6c: e18e1f93     	strex	r1, r3, [lr]
   11c70: e3310000     	teq	r1, #0
   11c74: 1afffffa     	bne	0x11c64 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x9c> @ imm = #-0x18
   11c78: e3530000     	cmp	r3, #0
   11c7c: 0a000054     	beq	0x11dd4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x20c> @ imm = #0x150
   11c80: e1940f9f     	ldrex	r0, [r4]
   11c84: e2400001     	sub	r0, r0, #1
   11c88: e1842f90     	strex	r2, r0, [r4]
   11c8c: e3320000     	teq	r2, #0
   11c90: 1afffffa     	bne	0x11c80 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0xb8> @ imm = #-0x18
   11c94: e3500000     	cmp	r0, #0
   11c98: 1a000001     	bne	0x11ca4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0xdc> @ imm = #0x4
   11c9c: e1a00004     	mov	r0, r4
   11ca0: ebffed38     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x4b20
   11ca4: e5954018     	ldr	r4, [r5, #0x18]
   11ca8: e3540000     	cmp	r4, #0
   11cac: 0a000010     	beq	0x11cf4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x12c> @ imm = #0x40
   11cb0: e284c004     	add	r12, r4, #4
   11cb4: e19cef9f     	ldrex	lr, [r12]
   11cb8: e24ee001     	sub	lr, lr, #1
   11cbc: e18c1f9e     	strex	r1, lr, [r12]
   11cc0: e3310000     	teq	r1, #0
   11cc4: 1afffffa     	bne	0x11cb4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0xec> @ imm = #-0x18
   11cc8: e35e0000     	cmp	lr, #0
   11ccc: 0a00003c     	beq	0x11dc4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x1fc> @ imm = #0xf0
   11cd0: e1943f9f     	ldrex	r3, [r4]
   11cd4: e2433001     	sub	r3, r3, #1
   11cd8: e1842f93     	strex	r2, r3, [r4]
   11cdc: e3320000     	teq	r2, #0
   11ce0: 1afffffa     	bne	0x11cd0 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x108> @ imm = #-0x18
   11ce4: e3530000     	cmp	r3, #0
   11ce8: 1a000001     	bne	0x11cf4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x12c> @ imm = #0x4
   11cec: e1a00004     	mov	r0, r4
   11cf0: ebffed24     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x4b70
   11cf4: e5954010     	ldr	r4, [r5, #0x10]
   11cf8: e3540000     	cmp	r4, #0
   11cfc: 0a000010     	beq	0x11d44 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x17c> @ imm = #0x40
   11d00: e2840004     	add	r0, r4, #4
   11d04: e1902f9f     	ldrex	r2, [r0]
   11d08: e2422001     	sub	r2, r2, #1
   11d0c: e1801f92     	strex	r1, r2, [r0]
   11d10: e3310000     	teq	r1, #0
   11d14: 1afffffa     	bne	0x11d04 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x13c> @ imm = #-0x18
   11d18: e3520000     	cmp	r2, #0
   11d1c: 0a000034     	beq	0x11df4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x22c> @ imm = #0xd0
   11d20: e194ef9f     	ldrex	lr, [r4]
   11d24: e24ee001     	sub	lr, lr, #1
   11d28: e1842f9e     	strex	r2, lr, [r4]
   11d2c: e3320000     	teq	r2, #0
   11d30: 1afffffa     	bne	0x11d20 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x158> @ imm = #-0x18
   11d34: e35e0000     	cmp	lr, #0
   11d38: 1a000001     	bne	0x11d44 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x17c> @ imm = #0x4
   11d3c: e1a00004     	mov	r0, r4
   11d40: ebffed10     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x4bc0
   11d44: e5954008     	ldr	r4, [r5, #0x8]
   11d48: e3540000     	cmp	r4, #0
   11d4c: 0a000010     	beq	0x11d94 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x1cc> @ imm = #0x40
   11d50: e2843004     	add	r3, r4, #4
   11d54: e1930f9f     	ldrex	r0, [r3]
   11d58: e2400001     	sub	r0, r0, #1
   11d5c: e1831f90     	strex	r1, r0, [r3]
   11d60: e3310000     	teq	r1, #0
   11d64: 1afffffa     	bne	0x11d54 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x18c> @ imm = #-0x18
   11d68: e3500000     	cmp	r0, #0
   11d6c: 0a00001c     	beq	0x11de4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x21c> @ imm = #0x70
   11d70: e194cf9f     	ldrex	r12, [r4]
   11d74: e24cc001     	sub	r12, r12, #1
   11d78: e1842f9c     	strex	r2, r12, [r4]
   11d7c: e3320000     	teq	r2, #0
   11d80: 1afffffa     	bne	0x11d70 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x1a8> @ imm = #-0x18
   11d84: e35c0000     	cmp	r12, #0
   11d88: 1a000001     	bne	0x11d94 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x1cc> @ imm = #0x4
   11d8c: e1a00004     	mov	r0, r4
   11d90: ebffecfc     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x4c10
   11d94: e59d2004     	ldr	r2, [sp, #0x4]
   11d98: e5966000     	ldr	r6, [r6]
   11d9c: e1520006     	cmp	r2, r6
   11da0: 1a00001d     	bne	0x11e1c <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x254> @ imm = #0x74
   11da4: e1a00005     	mov	r0, r5
   11da8: e28dd008     	add	sp, sp, #8
   11dac: e8bd4070     	pop	{r4, r5, r6, lr}
   11db0: eaffecf4     	b	0xd188 <_ZdlPv@plt>     @ imm = #-0x4c30
   11db4: e5941008     	ldr	r1, [r4, #0x8]
   11db8: e1a00004     	mov	r0, r4
   11dbc: e12fff31     	blx	r1
   11dc0: eaffff9a     	b	0x11c30 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x68> @ imm = #-0x198
   11dc4: e5941008     	ldr	r1, [r4, #0x8]
   11dc8: e1a00004     	mov	r0, r4
   11dcc: e12fff31     	blx	r1
   11dd0: eaffffbe     	b	0x11cd0 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x108> @ imm = #-0x108
   11dd4: e5942008     	ldr	r2, [r4, #0x8]
   11dd8: e1a00004     	mov	r0, r4
   11ddc: e12fff32     	blx	r2
   11de0: eaffffa6     	b	0x11c80 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0xb8> @ imm = #-0x168
   11de4: e5941008     	ldr	r1, [r4, #0x8]
   11de8: e1a00004     	mov	r0, r4
   11dec: e12fff31     	blx	r1
   11df0: eaffffde     	b	0x11d70 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x1a8> @ imm = #-0x88
   11df4: e594c008     	ldr	r12, [r4, #0x8]
   11df8: e1a00004     	mov	r0, r4
   11dfc: e12fff3c     	blx	r12
   11e00: eaffffc6     	b	0x11d20 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x158> @ imm = #-0xe8
   11e04: e59d1004     	ldr	r1, [sp, #0x4]
   11e08: e5964000     	ldr	r4, [r6]
   11e0c: e1510004     	cmp	r1, r4
   11e10: 1a000001     	bne	0x11e1c <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x254> @ imm = #0x4
   11e14: e28dd008     	add	sp, sp, #8
   11e18: e8bd8070     	pop	{r4, r5, r6, pc}
   11e1c: ebffecb5     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x4d2c
   11e20: 00006a98     	muleq	r0, r8, r10
   11e24: 0000028c     	andeq	r0, r0, r12, lsl #5
   11e28: 00000238     	andeq	r0, r0, r8, lsr r2
   11e2c: e59f30a8     	ldr	r3, [pc, #0xa8]         @ 0x11edc <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x314>
   11e30: e59f20a8     	ldr	r2, [pc, #0xa8]         @ 0x11ee0 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x318>
   11e34: e08f3003     	add	r3, pc, r3
   11e38: e92d40f0     	push	{r4, r5, r6, r7, lr}
   11e3c: e1a05000     	mov	r5, r0
   11e40: e5904000     	ldr	r4, [r0]
   11e44: e24dd00c     	sub	sp, sp, #12
   11e48: e7936002     	ldr	r6, [r3, r2]
   11e4c: e5940000     	ldr	r0, [r4]
   11e50: e5961000     	ldr	r1, [r6]
   11e54: e3500000     	cmp	r0, #0
   11e58: e58d1004     	str	r1, [sp, #0x4]
   11e5c: 1a000012     	bne	0x11eac <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x2e4> @ imm = #0x48
   11e60: e594700c     	ldr	r7, [r4, #0xc]
   11e64: e3570000     	cmp	r7, #0
   11e68: 0a000006     	beq	0x11e88 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x2c0> @ imm = #0x18
   11e6c: e5970004     	ldr	r0, [r7, #0x4]
   11e70: e2871008     	add	r1, r7, #8
   11e74: ebfff8cb     	bl	0x101a8 <_ZN10CMediaMain8startATPEv+0x944> @ imm = #-0x1cd4
   11e78: e1a00004     	mov	r0, r4
   11e7c: e1a01007     	mov	r1, r7
   11e80: e3a02004     	mov	r2, #4
   11e84: ebffed97     	bl	0xd4e8 <_ZN12QMapDataBase8freeTreeEP12QMapNodeBasei@plt> @ imm = #-0x49a4
   11e88: e1a00004     	mov	r0, r4
   11e8c: ebffed17     	bl	0xd2f0 <_ZN12QMapDataBase8freeDataEPS_@plt> @ imm = #-0x4ba4
   11e90: e59dc004     	ldr	r12, [sp, #0x4]
   11e94: e1a00005     	mov	r0, r5
   11e98: e5963000     	ldr	r3, [r6]
   11e9c: e15c0003     	cmp	r12, r3
   11ea0: 1a00000c     	bne	0x11ed8 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x310> @ imm = #0x30
   11ea4: e28dd00c     	add	sp, sp, #12
   11ea8: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
   11eac: e3700001     	cmn	r0, #1
   11eb0: 0afffff6     	beq	0x11e90 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x2c8> @ imm = #-0x28
   11eb4: e1947f9f     	ldrex	r7, [r4]
   11eb8: e2477001     	sub	r7, r7, #1
   11ebc: e1842f97     	strex	r2, r7, [r4]
   11ec0: e3320000     	teq	r2, #0
   11ec4: 1afffffa     	bne	0x11eb4 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x2ec> @ imm = #-0x18
   11ec8: e3570000     	cmp	r7, #0
   11ecc: 1affffef     	bne	0x11e90 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x2c8> @ imm = #-0x44
   11ed0: e5954000     	ldr	r4, [r5]
   11ed4: eaffffe1     	b	0x11e60 <_ZN15QtSharedPointer33ExternalRefCountWithCustomDeleterIN8MediaApp33MediaApplicationProductionBuilderENS_13NormalDeleterEE7deleterEPNS_20ExternalRefCountDataE+0x298> @ imm = #-0x7c
   11ed8: ebffec86     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x4de8
   11edc: 00006834     	andeq	r6, r0, r4, lsr r8
   11ee0: 0000028c     	andeq	r0, r0, r12, lsl #5

00011ee4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE>:
   11ee4: e59f30a8     	ldr	r3, [pc, #0xa8]         @ 0x11f94 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xb0>
   11ee8: e59f20a8     	ldr	r2, [pc, #0xa8]         @ 0x11f98 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xb4>
   11eec: e08f3003     	add	r3, pc, r3
   11ef0: e92d4030     	push	{r4, r5, lr}
   11ef4: e2504000     	subs	r4, r0, #0
   11ef8: e7935002     	ldr	r5, [r3, r2]
   11efc: e24dd00c     	sub	sp, sp, #12
   11f00: e5950000     	ldr	r0, [r5]
   11f04: e58d0004     	str	r0, [sp, #0x4]
   11f08: 0a000016     	beq	0x11f68 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x84> @ imm = #0x58
   11f0c: e284c004     	add	r12, r4, #4
   11f10: e19c3f9f     	ldrex	r3, [r12]
   11f14: e2433001     	sub	r3, r3, #1
   11f18: e18c1f93     	strex	r1, r3, [r12]
   11f1c: e3310000     	teq	r1, #0
   11f20: 1afffffa     	bne	0x11f10 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x2c> @ imm = #-0x18
   11f24: e3530000     	cmp	r3, #0
   11f28: 0a000014     	beq	0x11f80 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x9c> @ imm = #0x50
   11f2c: e1940f9f     	ldrex	r0, [r4]
   11f30: e2400001     	sub	r0, r0, #1
   11f34: e1842f90     	strex	r2, r0, [r4]
   11f38: e3320000     	teq	r2, #0
   11f3c: 1afffffa     	bne	0x11f2c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x48> @ imm = #-0x18
   11f40: e3500000     	cmp	r0, #0
   11f44: 1a000007     	bne	0x11f68 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x84> @ imm = #0x1c
   11f48: e59de004     	ldr	lr, [sp, #0x4]
   11f4c: e5952000     	ldr	r2, [r5]
   11f50: e15e0002     	cmp	lr, r2
   11f54: 1a00000d     	bne	0x11f90 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xac> @ imm = #0x34
   11f58: e1a00004     	mov	r0, r4
   11f5c: e28dd00c     	add	sp, sp, #12
   11f60: e8bd4030     	pop	{r4, r5, lr}
   11f64: eaffec87     	b	0xd188 <_ZdlPv@plt>     @ imm = #-0x4de4
   11f68: e59d4004     	ldr	r4, [sp, #0x4]
   11f6c: e5955000     	ldr	r5, [r5]
   11f70: e1540005     	cmp	r4, r5
   11f74: 1a000005     	bne	0x11f90 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xac> @ imm = #0x14
   11f78: e28dd00c     	add	sp, sp, #12
   11f7c: e8bd8030     	pop	{r4, r5, pc}
   11f80: e5941008     	ldr	r1, [r4, #0x8]
   11f84: e1a00004     	mov	r0, r4
   11f88: e12fff31     	blx	r1
   11f8c: eaffffe6     	b	0x11f2c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x48> @ imm = #-0x68
   11f90: ebffec58     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x4ea0
   11f94: 0000677c     	andeq	r6, r0, r12, ror r7
   11f98: 0000028c     	andeq	r0, r0, r12, lsl #5
   11f9c: e59f30a8     	ldr	r3, [pc, #0xa8]         @ 0x1204c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x168>
   11fa0: e59f20a8     	ldr	r2, [pc, #0xa8]         @ 0x12050 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x16c>
   11fa4: e08f3003     	add	r3, pc, r3
   11fa8: e92d4030     	push	{r4, r5, lr}
   11fac: e2504000     	subs	r4, r0, #0
   11fb0: e7935002     	ldr	r5, [r3, r2]
   11fb4: e24dd00c     	sub	sp, sp, #12
   11fb8: e5950000     	ldr	r0, [r5]
   11fbc: e58d0004     	str	r0, [sp, #0x4]
   11fc0: 0a000016     	beq	0x12020 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x13c> @ imm = #0x58
   11fc4: e284c004     	add	r12, r4, #4
   11fc8: e19c3f9f     	ldrex	r3, [r12]
   11fcc: e2433001     	sub	r3, r3, #1
   11fd0: e18c1f93     	strex	r1, r3, [r12]
   11fd4: e3310000     	teq	r1, #0
   11fd8: 1afffffa     	bne	0x11fc8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xe4> @ imm = #-0x18
   11fdc: e3530000     	cmp	r3, #0
   11fe0: 0a000014     	beq	0x12038 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x154> @ imm = #0x50
   11fe4: e1940f9f     	ldrex	r0, [r4]
   11fe8: e2400001     	sub	r0, r0, #1
   11fec: e1842f90     	strex	r2, r0, [r4]
   11ff0: e3320000     	teq	r2, #0
   11ff4: 1afffffa     	bne	0x11fe4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x100> @ imm = #-0x18
   11ff8: e3500000     	cmp	r0, #0
   11ffc: 1a000007     	bne	0x12020 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x13c> @ imm = #0x1c
   12000: e59de004     	ldr	lr, [sp, #0x4]
   12004: e5952000     	ldr	r2, [r5]
   12008: e15e0002     	cmp	lr, r2
   1200c: 1a00000d     	bne	0x12048 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x164> @ imm = #0x34
   12010: e1a00004     	mov	r0, r4
   12014: e28dd00c     	add	sp, sp, #12
   12018: e8bd4030     	pop	{r4, r5, lr}
   1201c: eaffec59     	b	0xd188 <_ZdlPv@plt>     @ imm = #-0x4e9c
   12020: e59d4004     	ldr	r4, [sp, #0x4]
   12024: e5955000     	ldr	r5, [r5]
   12028: e1540005     	cmp	r4, r5
   1202c: 1a000005     	bne	0x12048 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x164> @ imm = #0x14
   12030: e28dd00c     	add	sp, sp, #12
   12034: e8bd8030     	pop	{r4, r5, pc}
   12038: e5941008     	ldr	r1, [r4, #0x8]
   1203c: e1a00004     	mov	r0, r4
   12040: e12fff31     	blx	r1
   12044: eaffffe6     	b	0x11fe4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x100> @ imm = #-0x68
   12048: ebffec2a     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x4f58
   1204c: 000066c4     	andeq	r6, r0, r4, asr #13
   12050: 0000028c     	andeq	r0, r0, r12, lsl #5
   12054: e59f30a8     	ldr	r3, [pc, #0xa8]         @ 0x12104 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x220>
   12058: e59f20a8     	ldr	r2, [pc, #0xa8]         @ 0x12108 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x224>
   1205c: e08f3003     	add	r3, pc, r3
   12060: e92d4030     	push	{r4, r5, lr}
   12064: e2504000     	subs	r4, r0, #0
   12068: e7935002     	ldr	r5, [r3, r2]
   1206c: e24dd00c     	sub	sp, sp, #12
   12070: e5950000     	ldr	r0, [r5]
   12074: e58d0004     	str	r0, [sp, #0x4]
   12078: 0a000016     	beq	0x120d8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1f4> @ imm = #0x58
   1207c: e284c004     	add	r12, r4, #4
   12080: e19c3f9f     	ldrex	r3, [r12]
   12084: e2433001     	sub	r3, r3, #1
   12088: e18c1f93     	strex	r1, r3, [r12]
   1208c: e3310000     	teq	r1, #0
   12090: 1afffffa     	bne	0x12080 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x19c> @ imm = #-0x18
   12094: e3530000     	cmp	r3, #0
   12098: 0a000014     	beq	0x120f0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x20c> @ imm = #0x50
   1209c: e1940f9f     	ldrex	r0, [r4]
   120a0: e2400001     	sub	r0, r0, #1
   120a4: e1842f90     	strex	r2, r0, [r4]
   120a8: e3320000     	teq	r2, #0
   120ac: 1afffffa     	bne	0x1209c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1b8> @ imm = #-0x18
   120b0: e3500000     	cmp	r0, #0
   120b4: 1a000007     	bne	0x120d8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1f4> @ imm = #0x1c
   120b8: e59de004     	ldr	lr, [sp, #0x4]
   120bc: e5952000     	ldr	r2, [r5]
   120c0: e15e0002     	cmp	lr, r2
   120c4: 1a00000d     	bne	0x12100 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x21c> @ imm = #0x34
   120c8: e1a00004     	mov	r0, r4
   120cc: e28dd00c     	add	sp, sp, #12
   120d0: e8bd4030     	pop	{r4, r5, lr}
   120d4: eaffec2b     	b	0xd188 <_ZdlPv@plt>     @ imm = #-0x4f54
   120d8: e59d4004     	ldr	r4, [sp, #0x4]
   120dc: e5955000     	ldr	r5, [r5]
   120e0: e1540005     	cmp	r4, r5
   120e4: 1a000005     	bne	0x12100 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x21c> @ imm = #0x14
   120e8: e28dd00c     	add	sp, sp, #12
   120ec: e8bd8030     	pop	{r4, r5, pc}
   120f0: e5941008     	ldr	r1, [r4, #0x8]
   120f4: e1a00004     	mov	r0, r4
   120f8: e12fff31     	blx	r1
   120fc: eaffffe6     	b	0x1209c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1b8> @ imm = #-0x68
   12100: ebffebfc     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x5010
   12104: 0000660c     	andeq	r6, r0, r12, lsl #12
   12108: 0000028c     	andeq	r0, r0, r12, lsl #5
   1210c: e59f30a8     	ldr	r3, [pc, #0xa8]         @ 0x121bc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x2d8>
   12110: e59f20a8     	ldr	r2, [pc, #0xa8]         @ 0x121c0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x2dc>
   12114: e08f3003     	add	r3, pc, r3
   12118: e92d4030     	push	{r4, r5, lr}
   1211c: e2504000     	subs	r4, r0, #0
   12120: e7935002     	ldr	r5, [r3, r2]
   12124: e24dd00c     	sub	sp, sp, #12
   12128: e5950000     	ldr	r0, [r5]
   1212c: e58d0004     	str	r0, [sp, #0x4]
   12130: 0a000016     	beq	0x12190 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x2ac> @ imm = #0x58
   12134: e284c004     	add	r12, r4, #4
   12138: e19c3f9f     	ldrex	r3, [r12]
   1213c: e2433001     	sub	r3, r3, #1
   12140: e18c1f93     	strex	r1, r3, [r12]
   12144: e3310000     	teq	r1, #0
   12148: 1afffffa     	bne	0x12138 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x254> @ imm = #-0x18
   1214c: e3530000     	cmp	r3, #0
   12150: 0a000014     	beq	0x121a8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x2c4> @ imm = #0x50
   12154: e1940f9f     	ldrex	r0, [r4]
   12158: e2400001     	sub	r0, r0, #1
   1215c: e1842f90     	strex	r2, r0, [r4]
   12160: e3320000     	teq	r2, #0
   12164: 1afffffa     	bne	0x12154 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x270> @ imm = #-0x18
   12168: e3500000     	cmp	r0, #0
   1216c: 1a000007     	bne	0x12190 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x2ac> @ imm = #0x1c
   12170: e59de004     	ldr	lr, [sp, #0x4]
   12174: e5952000     	ldr	r2, [r5]
   12178: e15e0002     	cmp	lr, r2
   1217c: 1a00000d     	bne	0x121b8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x2d4> @ imm = #0x34
   12180: e1a00004     	mov	r0, r4
   12184: e28dd00c     	add	sp, sp, #12
   12188: e8bd4030     	pop	{r4, r5, lr}
   1218c: eaffebfd     	b	0xd188 <_ZdlPv@plt>     @ imm = #-0x500c
   12190: e59d4004     	ldr	r4, [sp, #0x4]
   12194: e5955000     	ldr	r5, [r5]
   12198: e1540005     	cmp	r4, r5
   1219c: 1a000005     	bne	0x121b8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x2d4> @ imm = #0x14
   121a0: e28dd00c     	add	sp, sp, #12
   121a4: e8bd8030     	pop	{r4, r5, pc}
   121a8: e5941008     	ldr	r1, [r4, #0x8]
   121ac: e1a00004     	mov	r0, r4
   121b0: e12fff31     	blx	r1
   121b4: eaffffe6     	b	0x12154 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x270> @ imm = #-0x68
   121b8: ebffebce     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x50c8
   121bc: 00006554     	andeq	r6, r0, r4, asr r5
   121c0: 0000028c     	andeq	r0, r0, r12, lsl #5
   121c4: e59f30a8     	ldr	r3, [pc, #0xa8]         @ 0x12274 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x390>
   121c8: e59f20a8     	ldr	r2, [pc, #0xa8]         @ 0x12278 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x394>
   121cc: e08f3003     	add	r3, pc, r3
   121d0: e92d4030     	push	{r4, r5, lr}
   121d4: e2504000     	subs	r4, r0, #0
   121d8: e7935002     	ldr	r5, [r3, r2]
   121dc: e24dd00c     	sub	sp, sp, #12
   121e0: e5950000     	ldr	r0, [r5]
   121e4: e58d0004     	str	r0, [sp, #0x4]
   121e8: 0a000016     	beq	0x12248 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x364> @ imm = #0x58
   121ec: e284c004     	add	r12, r4, #4
   121f0: e19c3f9f     	ldrex	r3, [r12]
   121f4: e2433001     	sub	r3, r3, #1
   121f8: e18c1f93     	strex	r1, r3, [r12]
   121fc: e3310000     	teq	r1, #0
   12200: 1afffffa     	bne	0x121f0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x30c> @ imm = #-0x18
   12204: e3530000     	cmp	r3, #0
   12208: 0a000014     	beq	0x12260 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x37c> @ imm = #0x50
   1220c: e1940f9f     	ldrex	r0, [r4]
   12210: e2400001     	sub	r0, r0, #1
   12214: e1842f90     	strex	r2, r0, [r4]
   12218: e3320000     	teq	r2, #0
   1221c: 1afffffa     	bne	0x1220c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x328> @ imm = #-0x18
   12220: e3500000     	cmp	r0, #0
   12224: 1a000007     	bne	0x12248 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x364> @ imm = #0x1c
   12228: e59de004     	ldr	lr, [sp, #0x4]
   1222c: e5952000     	ldr	r2, [r5]
   12230: e15e0002     	cmp	lr, r2
   12234: 1a00000d     	bne	0x12270 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x38c> @ imm = #0x34
   12238: e1a00004     	mov	r0, r4
   1223c: e28dd00c     	add	sp, sp, #12
   12240: e8bd4030     	pop	{r4, r5, lr}
   12244: eaffebcf     	b	0xd188 <_ZdlPv@plt>     @ imm = #-0x50c4
   12248: e59d4004     	ldr	r4, [sp, #0x4]
   1224c: e5955000     	ldr	r5, [r5]
   12250: e1540005     	cmp	r4, r5
   12254: 1a000005     	bne	0x12270 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x38c> @ imm = #0x14
   12258: e28dd00c     	add	sp, sp, #12
   1225c: e8bd8030     	pop	{r4, r5, pc}
   12260: e5941008     	ldr	r1, [r4, #0x8]
   12264: e1a00004     	mov	r0, r4
   12268: e12fff31     	blx	r1
   1226c: eaffffe6     	b	0x1220c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x328> @ imm = #-0x68
   12270: ebffeba0     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x5180
   12274: 0000649c     	muleq	r0, r12, r4
   12278: 0000028c     	andeq	r0, r0, r12, lsl #5
   1227c: e59fc0ec     	ldr	r12, [pc, #0xec]        @ 0x12370 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x48c>
   12280: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x12374 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x490>
   12284: e08fc00c     	add	r12, pc, r12
   12288: e92d40f0     	push	{r4, r5, r6, r7, lr}
   1228c: e24dd014     	sub	sp, sp, #20
   12290: e79c7002     	ldr	r7, [r12, r2]
   12294: e3a0e000     	mov	lr, #0
   12298: e58de000     	str	lr, [sp]
   1229c: e1a05000     	mov	r5, r0
   122a0: e1a0300e     	mov	r3, lr
   122a4: e1a00001     	mov	r0, r1
   122a8: e5974000     	ldr	r4, [r7]
   122ac: e3a02004     	mov	r2, #4
   122b0: e1a06001     	mov	r6, r1
   122b4: e3a01018     	mov	r1, #24
   122b8: e58d400c     	str	r4, [sp, #0xc]
   122bc: ebffebd2     	bl	0xd20c <_ZN12QMapDataBase10createNodeEiiP12QMapNodeBaseb@plt> @ imm = #-0x50b8
   122c0: e370000c     	cmn	r0, #12
   122c4: e1a04000     	mov	r4, r0
   122c8: 1595300c     	ldrne	r3, [r5, #0xc]
   122cc: 1580300c     	strne	r3, [r0, #0xc]
   122d0: e290c010     	adds	r12, r0, #16
   122d4: 12851010     	addne	r1, r5, #16
   122d8: 18910003     	ldmne	r1, {r0, r1}
   122dc: 188c0003     	stmne	r12, {r0, r1}
   122e0: e5950000     	ldr	r0, [r5]
   122e4: e5942000     	ldr	r2, [r4]
   122e8: e3100001     	tst	r0, #1
   122ec: e5950004     	ldr	r0, [r5, #0x4]
   122f0: 13822001     	orrne	r2, r2, #1
   122f4: 03c22001     	biceq	r2, r2, #1
   122f8: e3500000     	cmp	r0, #0
   122fc: e5842000     	str	r2, [r4]
   12300: 05840004     	streq	r0, [r4, #0x4]
   12304: 0a000006     	beq	0x12324 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x440> @ imm = #0x18
   12308: e1a01006     	mov	r1, r6
   1230c: ebffffda     	bl	0x1227c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x398> @ imm = #-0x98
   12310: e5903000     	ldr	r3, [r0]
   12314: e5840004     	str	r0, [r4, #0x4]
   12318: e203c003     	and	r12, r3, #3
   1231c: e184100c     	orr	r1, r4, r12
   12320: e5801000     	str	r1, [r0]
   12324: e5950008     	ldr	r0, [r5, #0x8]
   12328: e3500000     	cmp	r0, #0
   1232c: 05840008     	streq	r0, [r4, #0x8]
   12330: 0a000006     	beq	0x12350 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x46c> @ imm = #0x18
   12334: e1a01006     	mov	r1, r6
   12338: ebffffcf     	bl	0x1227c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x398> @ imm = #-0xc4
   1233c: e5906000     	ldr	r6, [r0]
   12340: e5840008     	str	r0, [r4, #0x8]
   12344: e2065003     	and	r5, r6, #3
   12348: e1842005     	orr	r2, r4, r5
   1234c: e5802000     	str	r2, [r0]
   12350: e59dc00c     	ldr	r12, [sp, #0xc]
   12354: e1a00004     	mov	r0, r4
   12358: e5977000     	ldr	r7, [r7]
   1235c: e15c0007     	cmp	r12, r7
   12360: 1a000001     	bne	0x1236c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x488> @ imm = #0x4
   12364: e28dd014     	add	sp, sp, #20
   12368: e8bd80f0     	pop	{r4, r5, r6, r7, pc}
   1236c: ebffeb61     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x527c
   12370: 000063e4     	andeq	r6, r0, r4, ror #7
   12374: 0000028c     	andeq	r0, r0, r12, lsl #5
   12378: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x12468 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x584>
   1237c: e59f20e8     	ldr	r2, [pc, #0xe8]         @ 0x1246c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x588>
   12380: e08f3003     	add	r3, pc, r3
   12384: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   12388: e1a06000     	mov	r6, r0
   1238c: e7937002     	ldr	r7, [r3, r2]
   12390: e24dd008     	sub	sp, sp, #8
   12394: e5970000     	ldr	r0, [r7]
   12398: e58d0004     	str	r0, [sp, #0x4]
   1239c: ebffec48     	bl	0xd4c4 <_ZN12QMapDataBase10createDataEv@plt> @ imm = #-0x4ee0
   123a0: e5964000     	ldr	r4, [r6]
   123a4: e1a05000     	mov	r5, r0
   123a8: e594000c     	ldr	r0, [r4, #0xc]
   123ac: e3500000     	cmp	r0, #0
   123b0: 0a000008     	beq	0x123d8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x4f4> @ imm = #0x20
   123b4: e1a01005     	mov	r1, r5
   123b8: e2858008     	add	r8, r5, #8
   123bc: ebffffae     	bl	0x1227c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x398> @ imm = #-0x148
   123c0: e5964000     	ldr	r4, [r6]
   123c4: e5901000     	ldr	r1, [r0]
   123c8: e585000c     	str	r0, [r5, #0xc]
   123cc: e201c003     	and	r12, r1, #3
   123d0: e18c3008     	orr	r3, r12, r8
   123d4: e5803000     	str	r3, [r0]
   123d8: e594e000     	ldr	lr, [r4]
   123dc: e35e0000     	cmp	lr, #0
   123e0: 1a000014     	bne	0x12438 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x554> @ imm = #0x50
   123e4: e594800c     	ldr	r8, [r4, #0xc]
   123e8: e3580000     	cmp	r8, #0
   123ec: 0a000006     	beq	0x1240c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x528> @ imm = #0x18
   123f0: e5980004     	ldr	r0, [r8, #0x4]
   123f4: e2881008     	add	r1, r8, #8
   123f8: ebfff76a     	bl	0x101a8 <_ZN10CMediaMain8startATPEv+0x944> @ imm = #-0x2258
   123fc: e1a00004     	mov	r0, r4
   12400: e1a01008     	mov	r1, r8
   12404: e3a02004     	mov	r2, #4
   12408: ebffec36     	bl	0xd4e8 <_ZN12QMapDataBase8freeTreeEP12QMapNodeBasei@plt> @ imm = #-0x4f28
   1240c: e1a00004     	mov	r0, r4
   12410: ebffebb6     	bl	0xd2f0 <_ZN12QMapDataBase8freeDataEPS_@plt> @ imm = #-0x5128
   12414: e5865000     	str	r5, [r6]
   12418: e59d6004     	ldr	r6, [sp, #0x4]
   1241c: e5972000     	ldr	r2, [r7]
   12420: e1560002     	cmp	r6, r2
   12424: 1a00000e     	bne	0x12464 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x580> @ imm = #0x38
   12428: e1a00005     	mov	r0, r5
   1242c: e28dd008     	add	sp, sp, #8
   12430: e8bd41f0     	pop	{r4, r5, r6, r7, r8, lr}
   12434: eaffec13     	b	0xd488 <_ZN12QMapDataBase18recalcMostLeftNodeEv@plt> @ imm = #-0x4fb4
   12438: e37e0001     	cmn	lr, #1
   1243c: 0afffff4     	beq	0x12414 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x530> @ imm = #-0x30
   12440: e1940f9f     	ldrex	r0, [r4]
   12444: e2400001     	sub	r0, r0, #1
   12448: e1842f90     	strex	r2, r0, [r4]
   1244c: e3320000     	teq	r2, #0
   12450: 1afffffa     	bne	0x12440 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x55c> @ imm = #-0x18
   12454: e3500000     	cmp	r0, #0
   12458: 1affffed     	bne	0x12414 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x530> @ imm = #-0x4c
   1245c: e5964000     	ldr	r4, [r6]
   12460: eaffffdf     	b	0x123e4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x500> @ imm = #-0x84
   12464: ebffeb23     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x5374
   12468: 000062e8     	andeq	r6, r0, r8, ror #5
   1246c: 0000028c     	andeq	r0, r0, r12, lsl #5
   12470: e59f30f8     	ldr	r3, [pc, #0xf8]         @ 0x12570 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x68c>
   12474: e59fc0f8     	ldr	r12, [pc, #0xf8]        @ 0x12574 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x690>
   12478: e08f3003     	add	r3, pc, r3
   1247c: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
   12480: e1a09001     	mov	r9, r1
   12484: e5901000     	ldr	r1, [r0]
   12488: e1a08002     	mov	r8, r2
   1248c: e793700c     	ldr	r7, [r3, r12]
   12490: e24dd014     	sub	sp, sp, #20
   12494: e1a04000     	mov	r4, r0
   12498: e5912000     	ldr	r2, [r1]
   1249c: e5976000     	ldr	r6, [r7]
   124a0: e3520001     	cmp	r2, #1
   124a4: e58d600c     	str	r6, [sp, #0xc]
   124a8: 9a000001     	bls	0x124b4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x5d0> @ imm = #0x4
   124ac: ebffffb1     	bl	0x12378 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x494> @ imm = #-0x13c
   124b0: e5941000     	ldr	r1, [r4]
   124b4: e591300c     	ldr	r3, [r1, #0xc]
   124b8: e3530000     	cmp	r3, #0
   124bc: 0a000015     	beq	0x12518 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x634> @ imm = #0x54
   124c0: e5990000     	ldr	r0, [r9]
   124c4: e3a06000     	mov	r6, #0
   124c8: ea000000     	b	0x124d0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x5ec> @ imm = #0x0
   124cc: e1a03004     	mov	r3, r4
   124d0: e593400c     	ldr	r4, [r3, #0xc]
   124d4: e1500004     	cmp	r0, r4
   124d8: d5934004     	ldrle	r4, [r3, #0x4]
   124dc: d1a06003     	movle	r6, r3
   124e0: c5934008     	ldrgt	r4, [r3, #0x8]
   124e4: d3a05001     	movle	r5, #1
   124e8: c3a05000     	movgt	r5, #0
   124ec: e3540000     	cmp	r4, #0
   124f0: 1afffff5     	bne	0x124cc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x5e8> @ imm = #-0x2c
   124f4: e3560000     	cmp	r6, #0
   124f8: 0a000008     	beq	0x12520 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x63c> @ imm = #0x20
   124fc: e596c00c     	ldr	r12, [r6, #0xc]
   12500: e150000c     	cmp	r0, r12
   12504: ba000005     	blt	0x12520 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x63c> @ imm = #0x14
   12508: e8980003     	ldm	r8, {r0, r1}
   1250c: e2863010     	add	r3, r6, #16
   12510: e8830003     	stm	r3, {r0, r1}
   12514: ea00000d     	b	0x12550 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x66c> @ imm = #0x34
   12518: e2813008     	add	r3, r1, #8
   1251c: e3a05001     	mov	r5, #1
   12520: e1a00001     	mov	r0, r1
   12524: e58d5000     	str	r5, [sp]
   12528: e3a01018     	mov	r1, #24
   1252c: e3a02004     	mov	r2, #4
   12530: ebffeb35     	bl	0xd20c <_ZN12QMapDataBase10createNodeEiiP12QMapNodeBaseb@plt> @ imm = #-0x532c
   12534: e370000c     	cmn	r0, #12
   12538: e1a06000     	mov	r6, r0
   1253c: 15995000     	ldrne	r5, [r9]
   12540: 1586500c     	strne	r5, [r6, #0xc]
   12544: e296e010     	adds	lr, r6, #16
   12548: 18980003     	ldmne	r8, {r0, r1}
   1254c: 188e0003     	stmne	lr, {r0, r1}
   12550: e59d900c     	ldr	r9, [sp, #0xc]
   12554: e1a00006     	mov	r0, r6
   12558: e5978000     	ldr	r8, [r7]
   1255c: e1590008     	cmp	r9, r8
   12560: 1a000001     	bne	0x1256c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x688> @ imm = #0x4
   12564: e28dd014     	add	sp, sp, #20
   12568: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
   1256c: ebffeae1     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x547c
   12570: 000061f0     	strdeq	r6, r7, [r0], -r0
   12574: 0000028c     	andeq	r0, r0, r12, lsl #5
   12578: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x125e8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x704>
   1257c: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x125ec <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x708>
   12580: e08f3003     	add	r3, pc, r3
   12584: e5900004     	ldr	r0, [r0, #0x4]
   12588: e52de004     	str	lr, [sp, #-0x4]!
   1258c: e24dd00c     	sub	sp, sp, #12
   12590: e7932002     	ldr	r2, [r3, r2]
   12594: e590c018     	ldr	r12, [r0, #0x18]
   12598: e5921000     	ldr	r1, [r2]
   1259c: e35c0000     	cmp	r12, #0
   125a0: e58d1004     	str	r1, [sp, #0x4]
   125a4: 0a000006     	beq	0x125c4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x6e0> @ imm = #0x18
   125a8: e59de004     	ldr	lr, [sp, #0x4]
   125ac: e5923000     	ldr	r3, [r2]
   125b0: e15e0003     	cmp	lr, r3
   125b4: 1a00000a     	bne	0x125e4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x700> @ imm = #0x28
   125b8: e28dd00c     	add	sp, sp, #12
   125bc: e49de004     	ldr	lr, [sp], #4
   125c0: eaffeb3e     	b	0xd2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x5308
   125c4: e59dc004     	ldr	r12, [sp, #0x4]
   125c8: e5922000     	ldr	r2, [r2]
   125cc: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x125f0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x70c>
   125d0: e15c0002     	cmp	r12, r2
   125d4: e7930000     	ldr	r0, [r3, r0]
   125d8: 1a000001     	bne	0x125e4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x700> @ imm = #0x4
   125dc: e28dd00c     	add	sp, sp, #12
   125e0: e49df004     	ldr	pc, [sp], #4
   125e4: ebffeac3     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x54f4
   125e8: 000060e8     	andeq	r6, r0, r8, ror #1
   125ec: 0000028c     	andeq	r0, r0, r12, lsl #5
   125f0: 00000234     	andeq	r0, r0, r4, lsr r2
   125f4: e59f3060     	ldr	r3, [pc, #0x60]         @ 0x1265c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x778>
   125f8: e3510000     	cmp	r1, #0
   125fc: e59f105c     	ldr	r1, [pc, #0x5c]         @ 0x12660 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x77c>
   12600: e08f3003     	add	r3, pc, r3
   12604: e52de004     	str	lr, [sp, #-0x4]!
   12608: e24dd00c     	sub	sp, sp, #12
   1260c: e793c001     	ldr	r12, [r3, r1]
   12610: e59c3000     	ldr	r3, [r12]
   12614: e58d3004     	str	r3, [sp, #0x4]
   12618: 1a000001     	bne	0x12624 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x740> @ imm = #0x4
   1261c: e3520000     	cmp	r2, #0
   12620: 0a000005     	beq	0x1263c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x758> @ imm = #0x14
   12624: e59d2004     	ldr	r2, [sp, #0x4]
   12628: e59c0000     	ldr	r0, [r12]
   1262c: e1520000     	cmp	r2, r0
   12630: 1a000008     	bne	0x12658 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x774> @ imm = #0x20
   12634: e28dd00c     	add	sp, sp, #12
   12638: e49df004     	ldr	pc, [sp], #4
   1263c: e59de004     	ldr	lr, [sp, #0x4]
   12640: e59c1000     	ldr	r1, [r12]
   12644: e15e0001     	cmp	lr, r1
   12648: 1a000002     	bne	0x12658 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x774> @ imm = #0x8
   1264c: e28dd00c     	add	sp, sp, #12
   12650: e49de004     	ldr	lr, [sp], #4
   12654: eafff190     	b	0xec9c <_ZN4QMapI7QStringjE13detach_helperEv+0x15c> @ imm = #-0x39c0
   12658: ebffeaa6     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x5568
   1265c: 00006068     	andeq	r6, r0, r8, rrx
   12660: 0000028c     	andeq	r0, r0, r12, lsl #5
   12664: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x126f8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x814>
   12668: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x126fc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x818>
   1266c: e08f3003     	add	r3, pc, r3
   12670: e92d4070     	push	{r4, r5, r6, lr}
   12674: e1a06000     	mov	r6, r0
   12678: e7934002     	ldr	r4, [r3, r2]
   1267c: e24dd008     	sub	sp, sp, #8
   12680: e2515000     	subs	r5, r1, #0
   12684: e5940000     	ldr	r0, [r4]
   12688: e58d0004     	str	r0, [sp, #0x4]
   1268c: 0a000016     	beq	0x126ec <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x808> @ imm = #0x58
   12690: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x12700 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x81c>
   12694: e1a00005     	mov	r0, r5
   12698: e08fc001     	add	r12, pc, r1
   1269c: e28c1e13     	add	r1, r12, #304
   126a0: ebffeb72     	bl	0xd470 <strcmp@plt>     @ imm = #-0x5238
   126a4: e3500000     	cmp	r0, #0
   126a8: 01a00006     	moveq	r0, r6
   126ac: 1a000005     	bne	0x126c8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x7e4> @ imm = #0x14
   126b0: e59d5004     	ldr	r5, [sp, #0x4]
   126b4: e5942000     	ldr	r2, [r4]
   126b8: e1550002     	cmp	r5, r2
   126bc: 1a00000c     	bne	0x126f4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x810> @ imm = #0x30
   126c0: e28dd008     	add	sp, sp, #8
   126c4: e8bd8070     	pop	{r4, r5, r6, pc}
   126c8: e59de004     	ldr	lr, [sp, #0x4]
   126cc: e5943000     	ldr	r3, [r4]
   126d0: e15e0003     	cmp	lr, r3
   126d4: 1a000006     	bne	0x126f4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x810> @ imm = #0x18
   126d8: e1a00006     	mov	r0, r6
   126dc: e1a01005     	mov	r1, r5
   126e0: e28dd008     	add	sp, sp, #8
   126e4: e8bd4070     	pop	{r4, r5, r6, lr}
   126e8: eaffea94     	b	0xd140 <_ZN15QGuiApplication11qt_metacastEPKc@plt> @ imm = #-0x55b0
   126ec: e1a00005     	mov	r0, r5
   126f0: eaffffee     	b	0x126b0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x7cc> @ imm = #-0x48
   126f4: ebffea7f     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x5604
   126f8: 00005ffc     	strdeq	r5, r6, [r0], -r12
   126fc: 0000028c     	andeq	r0, r0, r12, lsl #5
   12700: 00003a88     	andeq	r3, r0, r8, lsl #21
   12704: e59fc098     	ldr	r12, [pc, #0x98]        @ 0x127a4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x8c0>
   12708: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   1270c: e08fc00c     	add	r12, pc, r12
   12710: e59fe090     	ldr	lr, [pc, #0x90]         @ 0x127a8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x8c4>
   12714: e24dd008     	sub	sp, sp, #8
   12718: e1a08000     	mov	r8, r0
   1271c: e1a06001     	mov	r6, r1
   12720: e1a07003     	mov	r7, r3
   12724: e79c500e     	ldr	r5, [r12, lr]
   12728: e5954000     	ldr	r4, [r5]
   1272c: e58d4004     	str	r4, [sp, #0x4]
   12730: ebffeafd     	bl	0xd32c <_ZN15QGuiApplication11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x540c
   12734: e2504000     	subs	r4, r0, #0
   12738: ba000004     	blt	0x12750 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x86c> @ imm = #0x10
   1273c: e3560000     	cmp	r6, #0
   12740: 1a000009     	bne	0x1276c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x888> @ imm = #0x24
   12744: e3540000     	cmp	r4, #0
   12748: 0a00000e     	beq	0x12788 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x8a4> @ imm = #0x38
   1274c: e2444001     	sub	r4, r4, #1
   12750: e59d2004     	ldr	r2, [sp, #0x4]
   12754: e1a00004     	mov	r0, r4
   12758: e5953000     	ldr	r3, [r5]
   1275c: e1520003     	cmp	r2, r3
   12760: 1a00000e     	bne	0x127a0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x8bc> @ imm = #0x38
   12764: e28dd008     	add	sp, sp, #8
   12768: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   1276c: e356000c     	cmp	r6, #12
   12770: 1afffff6     	bne	0x12750 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x86c> @ imm = #-0x28
   12774: e3540000     	cmp	r4, #0
   12778: 05973000     	ldreq	r3, [r7]
   1277c: 03e02000     	mvneq	r2, #0
   12780: 05832000     	streq	r2, [r3]
   12784: eafffff0     	b	0x1274c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x868> @ imm = #-0x40
   12788: e1a00008     	mov	r0, r8
   1278c: e1a03007     	mov	r3, r7
   12790: e1a01004     	mov	r1, r4
   12794: e1a02004     	mov	r2, r4
   12798: ebffff95     	bl	0x125f4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x710> @ imm = #-0x1ac
   1279c: eaffffea     	b	0x1274c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x868> @ imm = #-0x58
   127a0: ebffea54     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x56b0
   127a4: 00005f5c     	andeq	r5, r0, r12, asr pc
   127a8: 0000028c     	andeq	r0, r0, r12, lsl #5
   127ac: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x12804 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x920>
   127b0: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x12808 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x924>
   127b4: e08f3003     	add	r3, pc, r3
   127b8: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x1280c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x928>
   127bc: e92d4030     	push	{r4, r5, lr}
   127c0: e24dd00c     	sub	sp, sp, #12
   127c4: e7934001     	ldr	r4, [r3, r1]
   127c8: e1a05000     	mov	r5, r0
   127cc: e594c000     	ldr	r12, [r4]
   127d0: e58dc004     	str	r12, [sp, #0x4]
   127d4: e793e002     	ldr	lr, [r3, r2]
   127d8: e28e3008     	add	r3, lr, #8
   127dc: e5803000     	str	r3, [r0]
   127e0: ebffead4     	bl	0xd338 <_ZN15QGuiApplicationD2Ev@plt> @ imm = #-0x54b0
   127e4: e1a00005     	mov	r0, r5
   127e8: e59d5004     	ldr	r5, [sp, #0x4]
   127ec: e5941000     	ldr	r1, [r4]
   127f0: e1550001     	cmp	r5, r1
   127f4: 1a000001     	bne	0x12800 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x91c> @ imm = #0x4
   127f8: e28dd00c     	add	sp, sp, #12
   127fc: e8bd8030     	pop	{r4, r5, pc}
   12800: ebffea3c     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x5710
   12804: 00005eb4     	strheq	r5, [r0], -r4
   12808: 0000028c     	andeq	r0, r0, r12, lsl #5
   1280c: 00000284     	andeq	r0, r0, r4, lsl #5
   12810: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x12870 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x98c>
   12814: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x12874 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x990>
   12818: e08f3003     	add	r3, pc, r3
   1281c: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x12878 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x994>
   12820: e92d4030     	push	{r4, r5, lr}
   12824: e24dd00c     	sub	sp, sp, #12
   12828: e7935001     	ldr	r5, [r3, r1]
   1282c: e1a04000     	mov	r4, r0
   12830: e595c000     	ldr	r12, [r5]
   12834: e58dc004     	str	r12, [sp, #0x4]
   12838: e793e002     	ldr	lr, [r3, r2]
   1283c: e28e3008     	add	r3, lr, #8
   12840: e5803000     	str	r3, [r0]
   12844: ebffeabb     	bl	0xd338 <_ZN15QGuiApplicationD2Ev@plt> @ imm = #-0x5514
   12848: e1a00004     	mov	r0, r4
   1284c: ebffea4d     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x56cc
   12850: e1a00004     	mov	r0, r4
   12854: e59d4004     	ldr	r4, [sp, #0x4]
   12858: e5951000     	ldr	r1, [r5]
   1285c: e1540001     	cmp	r4, r1
   12860: 1a000001     	bne	0x1286c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x988> @ imm = #0x4
   12864: e28dd00c     	add	sp, sp, #12
   12868: e8bd8030     	pop	{r4, r5, pc}
   1286c: ebffea21     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x577c
   12870: 00005e50     	andeq	r5, r0, r0, asr lr
   12874: 0000028c     	andeq	r0, r0, r12, lsl #5
   12878: 00000284     	andeq	r0, r0, r4, lsl #5
   1287c: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x128b8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x9d4>
   12880: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x128bc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x9d8>
   12884: e08f3003     	add	r3, pc, r3
   12888: e52de004     	str	lr, [sp, #-0x4]!
   1288c: e24dd00c     	sub	sp, sp, #12
   12890: e7930002     	ldr	r0, [r3, r2]
   12894: e5901000     	ldr	r1, [r0]
   12898: e58d1004     	str	r1, [sp, #0x4]
   1289c: e59dc004     	ldr	r12, [sp, #0x4]
   128a0: e5903000     	ldr	r3, [r0]
   128a4: e15c0003     	cmp	r12, r3
   128a8: 1a000001     	bne	0x128b4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x9d0> @ imm = #0x4
   128ac: e28dd00c     	add	sp, sp, #12
   128b0: e49df004     	ldr	pc, [sp], #4
   128b4: ebffea0f     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x57c4
   128b8: 00005de4     	andeq	r5, r0, r4, ror #27
   128bc: 0000028c     	andeq	r0, r0, r12, lsl #5
   128c0: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x12930 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xa4c>
   128c4: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x12934 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xa50>
   128c8: e08f3003     	add	r3, pc, r3
   128cc: e5900004     	ldr	r0, [r0, #0x4]
   128d0: e52de004     	str	lr, [sp, #-0x4]!
   128d4: e24dd00c     	sub	sp, sp, #12
   128d8: e7932002     	ldr	r2, [r3, r2]
   128dc: e590c018     	ldr	r12, [r0, #0x18]
   128e0: e5921000     	ldr	r1, [r2]
   128e4: e35c0000     	cmp	r12, #0
   128e8: e58d1004     	str	r1, [sp, #0x4]
   128ec: 0a000006     	beq	0x1290c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xa28> @ imm = #0x18
   128f0: e59de004     	ldr	lr, [sp, #0x4]
   128f4: e5923000     	ldr	r3, [r2]
   128f8: e15e0003     	cmp	lr, r3
   128fc: 1a00000a     	bne	0x1292c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xa48> @ imm = #0x28
   12900: e28dd00c     	add	sp, sp, #12
   12904: e49de004     	ldr	lr, [sp], #4
   12908: eaffea6c     	b	0xd2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x5650
   1290c: e59dc004     	ldr	r12, [sp, #0x4]
   12910: e5922000     	ldr	r2, [r2]
   12914: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x12938 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xa54>
   12918: e15c0002     	cmp	r12, r2
   1291c: e7930000     	ldr	r0, [r3, r0]
   12920: 1a000001     	bne	0x1292c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xa48> @ imm = #0x4
   12924: e28dd00c     	add	sp, sp, #12
   12928: e49df004     	ldr	pc, [sp], #4
   1292c: ebffe9f1     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x583c
   12930: 00005da0     	andeq	r5, r0, r0, lsr #27
   12934: 0000028c     	andeq	r0, r0, r12, lsl #5
   12938: 000001f4     	strdeq	r0, r1, [r0], -r4
   1293c: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x129d0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xaec>
   12940: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x129d4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xaf0>
   12944: e08f3003     	add	r3, pc, r3
   12948: e92d4070     	push	{r4, r5, r6, lr}
   1294c: e1a06000     	mov	r6, r0
   12950: e7934002     	ldr	r4, [r3, r2]
   12954: e24dd008     	sub	sp, sp, #8
   12958: e2515000     	subs	r5, r1, #0
   1295c: e5940000     	ldr	r0, [r4]
   12960: e58d0004     	str	r0, [sp, #0x4]
   12964: 0a000016     	beq	0x129c4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xae0> @ imm = #0x58
   12968: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x129d8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xaf4>
   1296c: e1a00005     	mov	r0, r5
   12970: e08fc001     	add	r12, pc, r1
   12974: e28c1010     	add	r1, r12, #16
   12978: ebffeabc     	bl	0xd470 <strcmp@plt>     @ imm = #-0x5510
   1297c: e3500000     	cmp	r0, #0
   12980: 01a00006     	moveq	r0, r6
   12984: 1a000005     	bne	0x129a0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xabc> @ imm = #0x14
   12988: e59d5004     	ldr	r5, [sp, #0x4]
   1298c: e5942000     	ldr	r2, [r4]
   12990: e1550002     	cmp	r5, r2
   12994: 1a00000c     	bne	0x129cc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xae8> @ imm = #0x30
   12998: e28dd008     	add	sp, sp, #8
   1299c: e8bd8070     	pop	{r4, r5, r6, pc}
   129a0: e59de004     	ldr	lr, [sp, #0x4]
   129a4: e5943000     	ldr	r3, [r4]
   129a8: e15e0003     	cmp	lr, r3
   129ac: 1a000006     	bne	0x129cc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xae8> @ imm = #0x18
   129b0: e1a00006     	mov	r0, r6
   129b4: e1a01005     	mov	r1, r5
   129b8: e28dd008     	add	sp, sp, #8
   129bc: e8bd4070     	pop	{r4, r5, r6, lr}
   129c0: eaffeaa4     	b	0xd458 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x5570
   129c4: e1a00005     	mov	r0, r5
   129c8: eaffffee     	b	0x12988 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xaa4> @ imm = #-0x48
   129cc: ebffe9c9     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x58dc
   129d0: 00005d24     	andeq	r5, r0, r4, lsr #26
   129d4: 0000028c     	andeq	r0, r0, r12, lsl #5
   129d8: 00003a9c     	muleq	r0, r12, r10
   129dc: e59fc038     	ldr	r12, [pc, #0x38]        @ 0x12a1c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xb38>
   129e0: e92d4010     	push	{r4, lr}
   129e4: e08fc00c     	add	r12, pc, r12
   129e8: e59f4030     	ldr	r4, [pc, #0x30]         @ 0x12a20 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xb3c>
   129ec: e24dd008     	sub	sp, sp, #8
   129f0: e79ce004     	ldr	lr, [r12, r4]
   129f4: e59ec000     	ldr	r12, [lr]
   129f8: e58dc004     	str	r12, [sp, #0x4]
   129fc: e59d4004     	ldr	r4, [sp, #0x4]
   12a00: e59ee000     	ldr	lr, [lr]
   12a04: e154000e     	cmp	r4, lr
   12a08: 1a000002     	bne	0x12a18 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xb34> @ imm = #0x8
   12a0c: e28dd008     	add	sp, sp, #8
   12a10: e8bd4010     	pop	{r4, lr}
   12a14: eaffeab6     	b	0xd4f4 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x5528
   12a18: ebffe9b6     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x5928
   12a1c: 00005c84     	andeq	r5, r0, r4, lsl #25
   12a20: 0000028c     	andeq	r0, r0, r12, lsl #5
   12a24: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x12a7c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xb98>
   12a28: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x12a80 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xb9c>
   12a2c: e08f3003     	add	r3, pc, r3
   12a30: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x12a84 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xba0>
   12a34: e92d4030     	push	{r4, r5, lr}
   12a38: e24dd00c     	sub	sp, sp, #12
   12a3c: e7934001     	ldr	r4, [r3, r1]
   12a40: e1a05000     	mov	r5, r0
   12a44: e594c000     	ldr	r12, [r4]
   12a48: e58dc004     	str	r12, [sp, #0x4]
   12a4c: e793e002     	ldr	lr, [r3, r2]
   12a50: e28e3008     	add	r3, lr, #8
   12a54: e5803000     	str	r3, [r0]
   12a58: ebffea6c     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x5650
   12a5c: e1a00005     	mov	r0, r5
   12a60: e59d5004     	ldr	r5, [sp, #0x4]
   12a64: e5941000     	ldr	r1, [r4]
   12a68: e1550001     	cmp	r5, r1
   12a6c: 1a000001     	bne	0x12a78 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xb94> @ imm = #0x4
   12a70: e28dd00c     	add	sp, sp, #12
   12a74: e8bd8030     	pop	{r4, r5, pc}
   12a78: ebffe99e     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x5988
   12a7c: 00005c3c     	andeq	r5, r0, r12, lsr r12
   12a80: 0000028c     	andeq	r0, r0, r12, lsl #5
   12a84: 000001c4     	andeq	r0, r0, r4, asr #3
   12a88: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x12ae8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc04>
   12a8c: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x12aec <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc08>
   12a90: e08f3003     	add	r3, pc, r3
   12a94: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x12af0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc0c>
   12a98: e92d4030     	push	{r4, r5, lr}
   12a9c: e24dd00c     	sub	sp, sp, #12
   12aa0: e7935001     	ldr	r5, [r3, r1]
   12aa4: e1a04000     	mov	r4, r0
   12aa8: e595c000     	ldr	r12, [r5]
   12aac: e58dc004     	str	r12, [sp, #0x4]
   12ab0: e793e002     	ldr	lr, [r3, r2]
   12ab4: e28e3008     	add	r3, lr, #8
   12ab8: e5803000     	str	r3, [r0]
   12abc: ebffea53     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x56b4
   12ac0: e1a00004     	mov	r0, r4
   12ac4: ebffe9af     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x5944
   12ac8: e1a00004     	mov	r0, r4
   12acc: e59d4004     	ldr	r4, [sp, #0x4]
   12ad0: e5951000     	ldr	r1, [r5]
   12ad4: e1540001     	cmp	r4, r1
   12ad8: 1a000001     	bne	0x12ae4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc00> @ imm = #0x4
   12adc: e28dd00c     	add	sp, sp, #12
   12ae0: e8bd8030     	pop	{r4, r5, pc}
   12ae4: ebffe983     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x59f4
   12ae8: 00005bd8     	ldrdeq	r5, r6, [r0], -r8
   12aec: 0000028c     	andeq	r0, r0, r12, lsl #5
   12af0: 000001c4     	andeq	r0, r0, r4, asr #3
   12af4: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x12b64 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc80>
   12af8: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x12b68 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc84>
   12afc: e08f3003     	add	r3, pc, r3
   12b00: e5900004     	ldr	r0, [r0, #0x4]
   12b04: e52de004     	str	lr, [sp, #-0x4]!
   12b08: e24dd00c     	sub	sp, sp, #12
   12b0c: e7932002     	ldr	r2, [r3, r2]
   12b10: e590c018     	ldr	r12, [r0, #0x18]
   12b14: e5921000     	ldr	r1, [r2]
   12b18: e35c0000     	cmp	r12, #0
   12b1c: e58d1004     	str	r1, [sp, #0x4]
   12b20: 0a000006     	beq	0x12b40 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc5c> @ imm = #0x18
   12b24: e59de004     	ldr	lr, [sp, #0x4]
   12b28: e5923000     	ldr	r3, [r2]
   12b2c: e15e0003     	cmp	lr, r3
   12b30: 1a00000a     	bne	0x12b60 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc7c> @ imm = #0x28
   12b34: e28dd00c     	add	sp, sp, #12
   12b38: e49de004     	ldr	lr, [sp], #4
   12b3c: eaffe9df     	b	0xd2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x5884
   12b40: e59dc004     	ldr	r12, [sp, #0x4]
   12b44: e5922000     	ldr	r2, [r2]
   12b48: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x12b6c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc88>
   12b4c: e15c0002     	cmp	r12, r2
   12b50: e7930000     	ldr	r0, [r3, r0]
   12b54: 1a000001     	bne	0x12b60 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc7c> @ imm = #0x4
   12b58: e28dd00c     	add	sp, sp, #12
   12b5c: e49df004     	ldr	pc, [sp], #4
   12b60: ebffe964     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x5a70
   12b64: 00005b6c     	andeq	r5, r0, r12, ror #22
   12b68: 0000028c     	andeq	r0, r0, r12, lsl #5
   12b6c: 00000294     	muleq	r0, r4, r2
   12b70: e92d43f0     	push	{r4, r5, r6, r7, r8, r9, lr}
   12b74: e1a06000     	mov	r6, r0
   12b78: e59f462c     	ldr	r4, [pc, #0x62c]        @ 0x131ac <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12c8>
   12b7c: e24dd01c     	sub	sp, sp, #28
   12b80: e59fc628     	ldr	r12, [pc, #0x628]       @ 0x131b0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12cc>
   12b84: e3510000     	cmp	r1, #0
   12b88: e08f4004     	add	r4, pc, r4
   12b8c: e794500c     	ldr	r5, [r4, r12]
   12b90: e5950000     	ldr	r0, [r5]
   12b94: e58d0014     	str	r0, [sp, #0x14]
   12b98: 1a000034     	bne	0x12c70 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd8c> @ imm = #0xd0
   12b9c: e352000e     	cmp	r2, #14
   12ba0: 908ff102     	addls	pc, pc, r2, lsl #2
   12ba4: ea00002b     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #0xac
   12ba8: ea000040     	b	0x12cb0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xdcc> @ imm = #0x100
   12bac: ea000049     	b	0x12cd8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xdf4> @ imm = #0x124
   12bb0: ea000043     	b	0x12cc4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xde0> @ imm = #0x10c
   12bb4: ea00005a     	b	0x12d24 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xe40> @ imm = #0x168
   12bb8: ea000009     	b	0x12be4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd00> @ imm = #0x24
   12bbc: ea000051     	b	0x12d08 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xe24> @ imm = #0x144
   12bc0: ea000049     	b	0x12cec <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xe08> @ imm = #0x124
   12bc4: ea000086     	b	0x12de4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xf00> @ imm = #0x218
   12bc8: ea00007a     	b	0x12db8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xed4> @ imm = #0x1e8
   12bcc: ea00006e     	b	0x12d8c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xea8> @ imm = #0x1b8
   12bd0: ea00006a     	b	0x12d80 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xe9c> @ imm = #0x1a8
   12bd4: ea000066     	b	0x12d74 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xe90> @ imm = #0x198
   12bd8: ea000062     	b	0x12d68 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xe84> @ imm = #0x188
   12bdc: ea00005c     	b	0x12d54 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xe70> @ imm = #0x170
   12be0: ea000056     	b	0x12d40 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xe5c> @ imm = #0x158
   12be4: e5960000     	ldr	r0, [r6]
   12be8: e3a0c000     	mov	r12, #0
   12bec: e59f15c0     	ldr	r1, [pc, #0x5c0]        @ 0x131b4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12d0>
   12bf0: e28d7008     	add	r7, sp, #8
   12bf4: e5939004     	ldr	r9, [r3, #0x4]
   12bf8: e5908040     	ldr	r8, [r0, #0x40]
   12bfc: e58dc008     	str	r12, [sp, #0x8]
   12c00: e1590007     	cmp	r9, r7
   12c04: e58dc00c     	str	r12, [sp, #0xc]
   12c08: e794e001     	ldr	lr, [r4, r1]
   12c0c: e58de010     	str	lr, [sp, #0x10]
   12c10: 0a000006     	beq	0x12c30 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd4c> @ imm = #0x18
   12c14: e5994000     	ldr	r4, [r9]
   12c18: e2891008     	add	r1, r9, #8
   12c1c: e5993004     	ldr	r3, [r9, #0x4]
   12c20: e28d0010     	add	r0, sp, #16
   12c24: e58d4008     	str	r4, [sp, #0x8]
   12c28: e58d300c     	str	r3, [sp, #0xc]
   12c2c: ebffe91c     	bl	0xd0a4 <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0x5b90
   12c30: e1a00006     	mov	r0, r6
   12c34: e1a01007     	mov	r1, r7
   12c38: e12fff38     	blx	r8
   12c3c: e59d0010     	ldr	r0, [sp, #0x10]
   12c40: e5906000     	ldr	r6, [r0]
   12c44: e3560000     	cmp	r6, #0
   12c48: 1a00010a     	bne	0x13078 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1194> @ imm = #0x428
   12c4c: e3a01001     	mov	r1, #1
   12c50: e3a02004     	mov	r2, #4
   12c54: ebffe96f     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x5a44
   12c58: e59d0014     	ldr	r0, [sp, #0x14]
   12c5c: e5955000     	ldr	r5, [r5]
   12c60: e1500005     	cmp	r0, r5
   12c64: 1a000144     	bne	0x1317c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1298> @ imm = #0x510
   12c68: e28dd01c     	add	sp, sp, #28
   12c6c: e8bd83f0     	pop	{r4, r5, r6, r7, r8, r9, pc}
   12c70: e351000c     	cmp	r1, #12
   12c74: 1afffff7     	bne	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x24
   12c78: e2422004     	sub	r2, r2, #4
   12c7c: e3520005     	cmp	r2, #5
   12c80: 908ff102     	addls	pc, pc, r2, lsl #2
   12c84: ea000005     	b	0x12ca0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xdbc> @ imm = #0x14
   12c88: ea000092     	b	0x12ed8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xff4> @ imm = #0x248
   12c8c: ea0000de     	b	0x1300c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1128> @ imm = #0x378
   12c90: ea00009d     	b	0x12f0c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1028> @ imm = #0x274
   12c94: ea0000c1     	b	0x12fa0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x10bc> @ imm = #0x304
   12c98: ea000069     	b	0x12e44 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xf60> @ imm = #0x1a4
   12c9c: ea00005b     	b	0x12e10 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xf2c> @ imm = #0x16c
   12ca0: e5938000     	ldr	r8, [r3]
   12ca4: e3e09000     	mvn	r9, #0
   12ca8: e5889000     	str	r9, [r8]
   12cac: eaffffe9     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x5c
   12cb0: e5963000     	ldr	r3, [r6]
   12cb4: e1a00006     	mov	r0, r6
   12cb8: e5936030     	ldr	r6, [r3, #0x30]
   12cbc: e12fff36     	blx	r6
   12cc0: eaffffe4     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x70
   12cc4: e5968000     	ldr	r8, [r6]
   12cc8: e1a00006     	mov	r0, r6
   12ccc: e5982038     	ldr	r2, [r8, #0x38]
   12cd0: e12fff32     	blx	r2
   12cd4: eaffffdf     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x84
   12cd8: e596e000     	ldr	lr, [r6]
   12cdc: e1a00006     	mov	r0, r6
   12ce0: e59e4034     	ldr	r4, [lr, #0x34]
   12ce4: e12fff34     	blx	r4
   12ce8: eaffffda     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x98
   12cec: e5931004     	ldr	r1, [r3, #0x4]
   12cf0: e1a00006     	mov	r0, r6
   12cf4: e5969000     	ldr	r9, [r6]
   12cf8: e5911000     	ldr	r1, [r1]
   12cfc: e5992054     	ldr	r2, [r9, #0x54]
   12d00: e12fff32     	blx	r2
   12d04: eaffffd3     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0xb4
   12d08: e593e004     	ldr	lr, [r3, #0x4]
   12d0c: e1a00006     	mov	r0, r6
   12d10: e5963000     	ldr	r3, [r6]
   12d14: e59e1000     	ldr	r1, [lr]
   12d18: e5934050     	ldr	r4, [r3, #0x50]
   12d1c: e12fff34     	blx	r4
   12d20: eaffffcc     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0xd0
   12d24: e593c004     	ldr	r12, [r3, #0x4]
   12d28: e1a00006     	mov	r0, r6
   12d2c: e5961000     	ldr	r1, [r6]
   12d30: e1cc20d0     	ldrd	r2, r3, [r12]
   12d34: e591903c     	ldr	r9, [r1, #0x3c]
   12d38: e12fff39     	blx	r9
   12d3c: eaffffc5     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0xec
   12d40: e5933004     	ldr	r3, [r3, #0x4]
   12d44: e1a00006     	mov	r0, r6
   12d48: e5931000     	ldr	r1, [r3]
   12d4c: ebfff701     	bl	0x10958 <_ZN10CMediaMain8startATPEv+0x10f4> @ imm = #-0x23fc
   12d50: eaffffc0     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x100
   12d54: e593e004     	ldr	lr, [r3, #0x4]
   12d58: e1a00006     	mov	r0, r6
   12d5c: e59e1000     	ldr	r1, [lr]
   12d60: ebfff6cd     	bl	0x1089c <_ZN10CMediaMain8startATPEv+0x1038> @ imm = #-0x24cc
   12d64: eaffffbb     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x114
   12d68: e1a00006     	mov	r0, r6
   12d6c: ebfff69f     	bl	0x107f0 <_ZN10CMediaMain8startATPEv+0xf8c> @ imm = #-0x2584
   12d70: eaffffb8     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x120
   12d74: e1a00006     	mov	r0, r6
   12d78: ebfff672     	bl	0x10748 <_ZN10CMediaMain8startATPEv+0xee4> @ imm = #-0x2638
   12d7c: eaffffb5     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x12c
   12d80: e1a00006     	mov	r0, r6
   12d84: ebfff645     	bl	0x106a0 <_ZN10CMediaMain8startATPEv+0xe3c> @ imm = #-0x26ec
   12d88: eaffffb2     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x138
   12d8c: e5932004     	ldr	r2, [r3, #0x4]
   12d90: e1a00006     	mov	r0, r6
   12d94: e5966000     	ldr	r6, [r6]
   12d98: e28d1008     	add	r1, sp, #8
   12d9c: e592c000     	ldr	r12, [r2]
   12da0: e5924004     	ldr	r4, [r2, #0x4]
   12da4: e5967044     	ldr	r7, [r6, #0x44]
   12da8: e58dc008     	str	r12, [sp, #0x8]
   12dac: e58d400c     	str	r4, [sp, #0xc]
   12db0: e12fff37     	blx	r7
   12db4: eaffffa7     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x164
   12db8: e5938004     	ldr	r8, [r3, #0x4]
   12dbc: e1a00006     	mov	r0, r6
   12dc0: e5969000     	ldr	r9, [r6]
   12dc4: e28d1008     	add	r1, sp, #8
   12dc8: e598e000     	ldr	lr, [r8]
   12dcc: e5982004     	ldr	r2, [r8, #0x4]
   12dd0: e599304c     	ldr	r3, [r9, #0x4c]
   12dd4: e58de008     	str	lr, [sp, #0x8]
   12dd8: e58d200c     	str	r2, [sp, #0xc]
   12ddc: e12fff33     	blx	r3
   12de0: eaffff9c     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x190
   12de4: e5934004     	ldr	r4, [r3, #0x4]
   12de8: e1a00006     	mov	r0, r6
   12dec: e5966000     	ldr	r6, [r6]
   12df0: e28d1008     	add	r1, sp, #8
   12df4: e594c000     	ldr	r12, [r4]
   12df8: e5947004     	ldr	r7, [r4, #0x4]
   12dfc: e5968048     	ldr	r8, [r6, #0x48]
   12e00: e58dc008     	str	r12, [sp, #0x8]
   12e04: e58d700c     	str	r7, [sp, #0xc]
   12e08: e12fff38     	blx	r8
   12e0c: eaffff91     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x1bc
   12e10: e5931004     	ldr	r1, [r3, #0x4]
   12e14: e5917000     	ldr	r7, [r1]
   12e18: e3570000     	cmp	r7, #0
   12e1c: 1affff9f     	bne	0x12ca0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xdbc> @ imm = #-0x184
   12e20: e59f8390     	ldr	r8, [pc, #0x390]        @ 0x131b8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12d4>
   12e24: e5939000     	ldr	r9, [r3]
   12e28: e7946008     	ldr	r6, [r4, r8]
   12e2c: e5968000     	ldr	r8, [r6]
   12e30: f57ff05f     	dmb	sy
   12e34: e3580000     	cmp	r8, #0
   12e38: 0a0000af     	beq	0x130fc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1218> @ imm = #0x2bc
   12e3c: e5898000     	str	r8, [r9]
   12e40: eaffff84     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x1f0
   12e44: e5930004     	ldr	r0, [r3, #0x4]
   12e48: e5907000     	ldr	r7, [r0]
   12e4c: e3570000     	cmp	r7, #0
   12e50: 1affff92     	bne	0x12ca0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xdbc> @ imm = #-0x1b8
   12e54: e59f835c     	ldr	r8, [pc, #0x35c]        @ 0x131b8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12d4>
   12e58: e5939000     	ldr	r9, [r3]
   12e5c: e7946008     	ldr	r6, [r4, r8]
   12e60: e5968000     	ldr	r8, [r6]
   12e64: f57ff05f     	dmb	sy
   12e68: e3580000     	cmp	r8, #0
   12e6c: 1afffff2     	bne	0x12e3c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xf58> @ imm = #-0x38
   12e70: e28d7008     	add	r7, sp, #8
   12e74: e59fe340     	ldr	lr, [pc, #0x340]        @ 0x131bc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12d8>
   12e78: e1a00007     	mov	r0, r7
   12e7c: e08f100e     	add	r1, pc, lr
   12e80: ebffe971     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x5a3c
   12e84: e59f1334     	ldr	r1, [pc, #0x334]        @ 0x131c0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12dc>
   12e88: e59f2334     	ldr	r2, [pc, #0x334]        @ 0x131c4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12e0>
   12e8c: e300c103     	movw	r12, #0x103
   12e90: e1a00007     	mov	r0, r7
   12e94: e3a03008     	mov	r3, #8
   12e98: e7941001     	ldr	r1, [r4, r1]
   12e9c: e7942002     	ldr	r2, [r4, r2]
   12ea0: e58d8004     	str	r8, [sp, #0x4]
   12ea4: e58dc000     	str	r12, [sp]
   12ea8: ebffe925     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x5b6c
   12eac: e1a08000     	mov	r8, r0
   12eb0: e59d0008     	ldr	r0, [sp, #0x8]
   12eb4: e5904000     	ldr	r4, [r0]
   12eb8: e3540000     	cmp	r4, #0
   12ebc: 1a000078     	bne	0x130a4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x11c0> @ imm = #0x1e0
   12ec0: e3a01001     	mov	r1, #1
   12ec4: e3a02004     	mov	r2, #4
   12ec8: ebffe8d2     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x5cb8
   12ecc: f57ff05f     	dmb	sy
   12ed0: e5868000     	str	r8, [r6]
   12ed4: eaffffd8     	b	0x12e3c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xf58> @ imm = #-0xa0
   12ed8: e5939004     	ldr	r9, [r3, #0x4]
   12edc: e5996000     	ldr	r6, [r9]
   12ee0: e3560000     	cmp	r6, #0
   12ee4: 1affff6d     	bne	0x12ca0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xdbc> @ imm = #-0x24c
   12ee8: e59f02d8     	ldr	r0, [pc, #0x2d8]        @ 0x131c8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12e4>
   12eec: e5939000     	ldr	r9, [r3]
   12ef0: e7948000     	ldr	r8, [r4, r0]
   12ef4: e5986000     	ldr	r6, [r8]
   12ef8: f57ff05f     	dmb	sy
   12efc: e3560000     	cmp	r6, #0
   12f00: 0a00008d     	beq	0x1313c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1258> @ imm = #0x234
   12f04: e5896000     	str	r6, [r9]
   12f08: eaffff52     	b	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x2b8
   12f0c: e5939004     	ldr	r9, [r3, #0x4]
   12f10: e5996000     	ldr	r6, [r9]
   12f14: e3560000     	cmp	r6, #0
   12f18: 1affff60     	bne	0x12ca0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xdbc> @ imm = #-0x280
   12f1c: e59f02a8     	ldr	r0, [pc, #0x2a8]        @ 0x131cc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12e8>
   12f20: e5939000     	ldr	r9, [r3]
   12f24: e7948000     	ldr	r8, [r4, r0]
   12f28: e5986000     	ldr	r6, [r8]
   12f2c: f57ff05f     	dmb	sy
   12f30: e3560000     	cmp	r6, #0
   12f34: 1afffff2     	bne	0x12f04 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1020> @ imm = #-0x38
   12f38: e59f3290     	ldr	r3, [pc, #0x290]        @ 0x131d0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12ec>
   12f3c: e28d7008     	add	r7, sp, #8
   12f40: e08f1003     	add	r1, pc, r3
   12f44: e1a00007     	mov	r0, r7
   12f48: ebffe93f     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x5b04
   12f4c: e59f1280     	ldr	r1, [pc, #0x280]        @ 0x131d4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12f0>
   12f50: e59f2280     	ldr	r2, [pc, #0x280]        @ 0x131d8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12f4>
   12f54: e300c113     	movw	r12, #0x113
   12f58: e1a00007     	mov	r0, r7
   12f5c: e3a03004     	mov	r3, #4
   12f60: e7941001     	ldr	r1, [r4, r1]
   12f64: e7942002     	ldr	r2, [r4, r2]
   12f68: e58d6004     	str	r6, [sp, #0x4]
   12f6c: e58dc000     	str	r12, [sp]
   12f70: ebffe8f3     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x5c34
   12f74: e1a06000     	mov	r6, r0
   12f78: e59d0008     	ldr	r0, [sp, #0x8]
   12f7c: e5904000     	ldr	r4, [r0]
   12f80: e3540000     	cmp	r4, #0
   12f84: 1a000051     	bne	0x130d0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x11ec> @ imm = #0x144
   12f88: e3a01001     	mov	r1, #1
   12f8c: e3a02004     	mov	r2, #4
   12f90: ebffe8a0     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x5d80
   12f94: f57ff05f     	dmb	sy
   12f98: e5886000     	str	r6, [r8]
   12f9c: eaffffd8     	b	0x12f04 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1020> @ imm = #-0xa0
   12fa0: e5939004     	ldr	r9, [r3, #0x4]
   12fa4: e5996000     	ldr	r6, [r9]
   12fa8: e3560000     	cmp	r6, #0
   12fac: 1affff3b     	bne	0x12ca0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xdbc> @ imm = #-0x314
   12fb0: e59f0200     	ldr	r0, [pc, #0x200]        @ 0x131b8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12d4>
   12fb4: e5939000     	ldr	r9, [r3]
   12fb8: e7946000     	ldr	r6, [r4, r0]
   12fbc: e5968000     	ldr	r8, [r6]
   12fc0: f57ff05f     	dmb	sy
   12fc4: e3580000     	cmp	r8, #0
   12fc8: 1affff9b     	bne	0x12e3c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xf58> @ imm = #-0x194
   12fcc: e59f3208     	ldr	r3, [pc, #0x208]        @ 0x131dc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12f8>
   12fd0: e28d7008     	add	r7, sp, #8
   12fd4: e08f1003     	add	r1, pc, r3
   12fd8: e1a00007     	mov	r0, r7
   12fdc: ebffe91a     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x5b98
   12fe0: e59f11d8     	ldr	r1, [pc, #0x1d8]        @ 0x131c0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12dc>
   12fe4: e59f21d8     	ldr	r2, [pc, #0x1d8]        @ 0x131c4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12e0>
   12fe8: e300c103     	movw	r12, #0x103
   12fec: e1a00007     	mov	r0, r7
   12ff0: e3a03008     	mov	r3, #8
   12ff4: e7941001     	ldr	r1, [r4, r1]
   12ff8: e7942002     	ldr	r2, [r4, r2]
   12ffc: e58d8004     	str	r8, [sp, #0x4]
   13000: e58dc000     	str	r12, [sp]
   13004: ebffe8ce     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x5cc8
   13008: eaffffa7     	b	0x12eac <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xfc8> @ imm = #-0x164
   1300c: e5936004     	ldr	r6, [r3, #0x4]
   13010: e5960000     	ldr	r0, [r6]
   13014: e3500000     	cmp	r0, #0
   13018: 1affff20     	bne	0x12ca0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xdbc> @ imm = #-0x380
   1301c: e59f71bc     	ldr	r7, [pc, #0x1bc]        @ 0x131e0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12fc>
   13020: e5939000     	ldr	r9, [r3]
   13024: e7948007     	ldr	r8, [r4, r7]
   13028: e5986000     	ldr	r6, [r8]
   1302c: f57ff05f     	dmb	sy
   13030: e3560000     	cmp	r6, #0
   13034: 1affffb2     	bne	0x12f04 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1020> @ imm = #-0x138
   13038: e28d7008     	add	r7, sp, #8
   1303c: e59fe1a0     	ldr	lr, [pc, #0x1a0]        @ 0x131e4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1300>
   13040: e1a00007     	mov	r0, r7
   13044: e08f100e     	add	r1, pc, lr
   13048: ebffe8ff     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x5c04
   1304c: e59f1194     	ldr	r1, [pc, #0x194]        @ 0x131e8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1304>
   13050: e59f2194     	ldr	r2, [pc, #0x194]        @ 0x131ec <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1308>
   13054: e300c113     	movw	r12, #0x113
   13058: e1a00007     	mov	r0, r7
   1305c: e3a03004     	mov	r3, #4
   13060: e7941001     	ldr	r1, [r4, r1]
   13064: e7942002     	ldr	r2, [r4, r2]
   13068: e58d6004     	str	r6, [sp, #0x4]
   1306c: e58dc000     	str	r12, [sp]
   13070: ebffe8b3     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x5d34
   13074: eaffffbe     	b	0x12f74 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1090> @ imm = #-0x108
   13078: e3760001     	cmn	r6, #1
   1307c: 0afffef5     	beq	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x42c
   13080: e1907f9f     	ldrex	r7, [r0]
   13084: e2477001     	sub	r7, r7, #1
   13088: e1802f97     	strex	r2, r7, [r0]
   1308c: e3320000     	teq	r2, #0
   13090: 1afffffa     	bne	0x13080 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x119c> @ imm = #-0x18
   13094: e3570000     	cmp	r7, #0
   13098: 1afffeee     	bne	0x12c58 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd74> @ imm = #-0x448
   1309c: e59d0010     	ldr	r0, [sp, #0x10]
   130a0: eafffee9     	b	0x12c4c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xd68> @ imm = #-0x45c
   130a4: e3740001     	cmn	r4, #1
   130a8: 0affff87     	beq	0x12ecc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xfe8> @ imm = #-0x1e4
   130ac: e190ef9f     	ldrex	lr, [r0]
   130b0: e24ee001     	sub	lr, lr, #1
   130b4: e1801f9e     	strex	r1, lr, [r0]
   130b8: e3310000     	teq	r1, #0
   130bc: 1afffffa     	bne	0x130ac <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x11c8> @ imm = #-0x18
   130c0: e35e0000     	cmp	lr, #0
   130c4: 1affff80     	bne	0x12ecc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xfe8> @ imm = #-0x200
   130c8: e59d0008     	ldr	r0, [sp, #0x8]
   130cc: eaffff7b     	b	0x12ec0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xfdc> @ imm = #-0x214
   130d0: e3740001     	cmn	r4, #1
   130d4: 0affffae     	beq	0x12f94 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x10b0> @ imm = #-0x148
   130d8: e1907f9f     	ldrex	r7, [r0]
   130dc: e2477001     	sub	r7, r7, #1
   130e0: e1801f97     	strex	r1, r7, [r0]
   130e4: e3310000     	teq	r1, #0
   130e8: 1afffffa     	bne	0x130d8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x11f4> @ imm = #-0x18
   130ec: e3570000     	cmp	r7, #0
   130f0: 1affffa7     	bne	0x12f94 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x10b0> @ imm = #-0x164
   130f4: e59d0008     	ldr	r0, [sp, #0x8]
   130f8: eaffffa2     	b	0x12f88 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x10a4> @ imm = #-0x178
   130fc: e28d7008     	add	r7, sp, #8
   13100: e59fe0e8     	ldr	lr, [pc, #0xe8]         @ 0x131f0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x130c>
   13104: e1a00007     	mov	r0, r7
   13108: e08f100e     	add	r1, pc, lr
   1310c: ebffe8ce     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x5cc8
   13110: e59f10a8     	ldr	r1, [pc, #0xa8]         @ 0x131c0 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12dc>
   13114: e59f20a8     	ldr	r2, [pc, #0xa8]         @ 0x131c4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x12e0>
   13118: e300c103     	movw	r12, #0x103
   1311c: e1a00007     	mov	r0, r7
   13120: e3a03008     	mov	r3, #8
   13124: e7941001     	ldr	r1, [r4, r1]
   13128: e7942002     	ldr	r2, [r4, r2]
   1312c: e58d8004     	str	r8, [sp, #0x4]
   13130: e58dc000     	str	r12, [sp]
   13134: ebffe882     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x5df8
   13138: eaffff5b     	b	0x12eac <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xfc8> @ imm = #-0x294
   1313c: e28d7008     	add	r7, sp, #8
   13140: e59fe0ac     	ldr	lr, [pc, #0xac]         @ 0x131f4 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1310>
   13144: e1a00007     	mov	r0, r7
   13148: e08f100e     	add	r1, pc, lr
   1314c: ebffe8be     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x5d08
   13150: e59f10a0     	ldr	r1, [pc, #0xa0]         @ 0x131f8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1314>
   13154: e59f20a0     	ldr	r2, [pc, #0xa0]         @ 0x131fc <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1318>
   13158: e300c103     	movw	r12, #0x103
   1315c: e1a00007     	mov	r0, r7
   13160: e3a0300c     	mov	r3, #12
   13164: e7941001     	ldr	r1, [r4, r1]
   13168: e7942002     	ldr	r2, [r4, r2]
   1316c: e58d6004     	str	r6, [sp, #0x4]
   13170: e58dc000     	str	r12, [sp]
   13174: ebffe872     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x5e38
   13178: eaffff7d     	b	0x12f74 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1090> @ imm = #-0x20c
   1317c: ebffe7dd     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x608c
   13180: e1a00007     	mov	r0, r7
   13184: eb000141     	bl	0x13690 <_ZN10QByteArrayD2Ev> @ imm = #0x504
   13188: ebffe83d     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x5f0c
   1318c: e2870008     	add	r0, r7, #8
   13190: eb00013e     	bl	0x13690 <_ZN10QByteArrayD2Ev> @ imm = #0x4f8
   13194: ebffe83a     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x5f18
   13198: eafffff8     	b	0x13180 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x129c> @ imm = #-0x20
   1319c: eafffff7     	b	0x13180 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x129c> @ imm = #-0x24
   131a0: eafffff6     	b	0x13180 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x129c> @ imm = #-0x28
   131a4: eafffff5     	b	0x13180 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x129c> @ imm = #-0x2c
   131a8: eafffff4     	b	0x13180 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x129c> @ imm = #-0x30
   131ac: 00005ae0     	andeq	r5, r0, r0, ror #21
   131b0: 0000028c     	andeq	r0, r0, r12, lsl #5
   131b4: 000001d4     	ldrdeq	r0, r1, [r0], -r4
   131b8: 000001f0     	strdeq	r0, r1, [r0], -r0
   131bc: 00003c8c     	andeq	r3, r0, r12, lsl #25
   131c0: 000001a0     	andeq	r0, r0, r0, lsr #3
   131c4: 000001d8     	ldrdeq	r0, r1, [r0], -r8
   131c8: 000002ac     	andeq	r0, r0, r12, lsr #5
   131cc: 00000288     	andeq	r0, r0, r8, lsl #5
   131d0: 00003b54     	andeq	r3, r0, r4, asr r11
   131d4: 000001b8     	strheq	r0, [r0], -r8
   131d8: 000001f8     	strdeq	r0, r1, [r0], -r8
   131dc: 00003b34     	andeq	r3, r0, r4, lsr r11
   131e0: 00000214     	andeq	r0, r0, r4, lsl r2
   131e4: 00003a90     	muleq	r0, r0, r10
   131e8: 000001dc     	ldrdeq	r0, r1, [r0], -r12
   131ec: 000001ac     	andeq	r0, r0, r12, lsr #3
   131f0: 00003a00     	andeq	r3, r0, r0, lsl #20
   131f4: 0000391c     	andeq	r3, r0, r12, lsl r9
   131f8: 00000230     	andeq	r0, r0, r0, lsr r2
   131fc: 00000270     	andeq	r0, r0, r0, ror r2
   13200: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x13294 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x13b0>
   13204: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x13298 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x13b4>
   13208: e08f3003     	add	r3, pc, r3
   1320c: e92d4070     	push	{r4, r5, r6, lr}
   13210: e1a06000     	mov	r6, r0
   13214: e7934002     	ldr	r4, [r3, r2]
   13218: e24dd008     	sub	sp, sp, #8
   1321c: e2515000     	subs	r5, r1, #0
   13220: e5940000     	ldr	r0, [r4]
   13224: e58d0004     	str	r0, [sp, #0x4]
   13228: 0a000016     	beq	0x13288 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x13a4> @ imm = #0x58
   1322c: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x1329c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x13b8>
   13230: e1a00005     	mov	r0, r5
   13234: e08fc001     	add	r12, pc, r1
   13238: e28c1e1b     	add	r1, r12, #432
   1323c: ebffe88b     	bl	0xd470 <strcmp@plt>     @ imm = #-0x5dd4
   13240: e3500000     	cmp	r0, #0
   13244: 01a00006     	moveq	r0, r6
   13248: 1a000005     	bne	0x13264 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1380> @ imm = #0x14
   1324c: e59d5004     	ldr	r5, [sp, #0x4]
   13250: e5942000     	ldr	r2, [r4]
   13254: e1550002     	cmp	r5, r2
   13258: 1a00000c     	bne	0x13290 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x13ac> @ imm = #0x30
   1325c: e28dd008     	add	sp, sp, #8
   13260: e8bd8070     	pop	{r4, r5, r6, pc}
   13264: e59de004     	ldr	lr, [sp, #0x4]
   13268: e5943000     	ldr	r3, [r4]
   1326c: e15e0003     	cmp	lr, r3
   13270: 1a000006     	bne	0x13290 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x13ac> @ imm = #0x18
   13274: e1a00006     	mov	r0, r6
   13278: e1a01005     	mov	r1, r5
   1327c: e28dd008     	add	sp, sp, #8
   13280: e8bd4070     	pop	{r4, r5, r6, lr}
   13284: eaffe7e6     	b	0xd224 <_ZN20ApplicationLifecycle11qt_metacastEPKc@plt> @ imm = #-0x6068
   13288: e1a00005     	mov	r0, r5
   1328c: eaffffee     	b	0x1324c <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1368> @ imm = #-0x48
   13290: ebffe798     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x61a0
   13294: 00005460     	andeq	r5, r0, r0, ror #8
   13298: 0000028c     	andeq	r0, r0, r12, lsl #5
   1329c: 00003250     	andeq	r3, r0, r0, asr r2
   132a0: e59fc08c     	ldr	r12, [pc, #0x8c]        @ 0x13334 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1450>
   132a4: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   132a8: e08fc00c     	add	r12, pc, r12
   132ac: e59fe084     	ldr	lr, [pc, #0x84]         @ 0x13338 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1454>
   132b0: e24dd008     	sub	sp, sp, #8
   132b4: e1a08000     	mov	r8, r0
   132b8: e1a06001     	mov	r6, r1
   132bc: e1a07003     	mov	r7, r3
   132c0: e79c500e     	ldr	r5, [r12, lr]
   132c4: e5954000     	ldr	r4, [r5]
   132c8: e58d4004     	str	r4, [sp, #0x4]
   132cc: ebffe795     	bl	0xd128 <_ZN20ApplicationLifecycle11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x61ac
   132d0: e2504000     	subs	r4, r0, #0
   132d4: ba000004     	blt	0x132ec <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1408> @ imm = #0x10
   132d8: e3560000     	cmp	r6, #0
   132dc: 1a000009     	bne	0x13308 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1424> @ imm = #0x24
   132e0: e354000e     	cmp	r4, #14
   132e4: da00000b     	ble	0x13318 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1434> @ imm = #0x2c
   132e8: e244400f     	sub	r4, r4, #15
   132ec: e59d2004     	ldr	r2, [sp, #0x4]
   132f0: e1a00004     	mov	r0, r4
   132f4: e5953000     	ldr	r3, [r5]
   132f8: e1520003     	cmp	r2, r3
   132fc: 1a00000b     	bne	0x13330 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x144c> @ imm = #0x2c
   13300: e28dd008     	add	sp, sp, #8
   13304: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   13308: e356000c     	cmp	r6, #12
   1330c: 1afffff6     	bne	0x132ec <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1408> @ imm = #-0x28
   13310: e354000e     	cmp	r4, #14
   13314: cafffff3     	bgt	0x132e8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1404> @ imm = #-0x34
   13318: e1a00008     	mov	r0, r8
   1331c: e1a01006     	mov	r1, r6
   13320: e1a03007     	mov	r3, r7
   13324: e1a02004     	mov	r2, r4
   13328: ebfffe10     	bl	0x12b70 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0xc8c> @ imm = #-0x7c0
   1332c: eaffffed     	b	0x132e8 <_ZN14QSharedPointerI16IHMIMediaControlE5derefEPN15QtSharedPointer20ExternalRefCountDataE+0x1404> @ imm = #-0x4c
   13330: ebffe770     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6240
   13334: 000053c0     	andeq	r5, r0, r0, asr #7
   13338: 0000028c     	andeq	r0, r0, r12, lsl #5

0001333c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv>:
   1333c: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x13378 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv+0x3c>
   13340: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x1337c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv+0x40>
   13344: e08f3003     	add	r3, pc, r3
   13348: e52de004     	str	lr, [sp, #-0x4]!
   1334c: e24dd00c     	sub	sp, sp, #12
   13350: e7930002     	ldr	r0, [r3, r2]
   13354: e5901000     	ldr	r1, [r0]
   13358: e58d1004     	str	r1, [sp, #0x4]
   1335c: e59dc004     	ldr	r12, [sp, #0x4]
   13360: e5903000     	ldr	r3, [r0]
   13364: e15c0003     	cmp	r12, r3
   13368: 1a000001     	bne	0x13374 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE8DestructEPv+0x38> @ imm = #0x4
   1336c: e28dd00c     	add	sp, sp, #12
   13370: e49df004     	ldr	pc, [sp], #4
   13374: ebffe75f     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6284
   13378: 00005324     	andeq	r5, r0, r4, lsr #6
   1337c: 0000028c     	andeq	r0, r0, r12, lsl #5

00013380 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv>:
   13380: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x133d0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x50>
   13384: e3510000     	cmp	r1, #0
   13388: e59f2044     	ldr	r2, [pc, #0x44]         @ 0x133d4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x54>
   1338c: e08f3003     	add	r3, pc, r3
   13390: e52de004     	str	lr, [sp, #-0x4]!
   13394: e24dd00c     	sub	sp, sp, #12
   13398: e793c002     	ldr	r12, [r3, r2]
   1339c: e59c3000     	ldr	r3, [r12]
   133a0: e58d3004     	str	r3, [sp, #0x4]
   133a4: 0a000002     	beq	0x133b4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x34> @ imm = #0x8
   133a8: e3500000     	cmp	r0, #0
   133ac: 15913000     	ldrne	r3, [r1]
   133b0: 15803000     	strne	r3, [r0]
   133b4: e59d1004     	ldr	r1, [sp, #0x4]
   133b8: e59c2000     	ldr	r2, [r12]
   133bc: e1510002     	cmp	r1, r2
   133c0: 1a000001     	bne	0x133cc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService32EApplicationControlServiceErrorsELb1EE9ConstructEPvPKv+0x4c> @ imm = #0x4
   133c4: e28dd00c     	add	sp, sp, #12
   133c8: e49df004     	ldr	pc, [sp], #4
   133cc: ebffe749     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x62dc
   133d0: 000052dc     	ldrdeq	r5, r6, [r0], -r12
   133d4: 0000028c     	andeq	r0, r0, r12, lsl #5

000133d8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE8DestructEPv>:
   133d8: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x13414 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE8DestructEPv+0x3c>
   133dc: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x13418 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE8DestructEPv+0x40>
   133e0: e08f3003     	add	r3, pc, r3
   133e4: e52de004     	str	lr, [sp, #-0x4]!
   133e8: e24dd00c     	sub	sp, sp, #12
   133ec: e7930002     	ldr	r0, [r3, r2]
   133f0: e5901000     	ldr	r1, [r0]
   133f4: e58d1004     	str	r1, [sp, #0x4]
   133f8: e59dc004     	ldr	r12, [sp, #0x4]
   133fc: e5903000     	ldr	r3, [r0]
   13400: e15c0003     	cmp	r12, r3
   13404: 1a000001     	bne	0x13410 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE8DestructEPv+0x38> @ imm = #0x4
   13408: e28dd00c     	add	sp, sp, #12
   1340c: e49df004     	ldr	pc, [sp], #4
   13410: ebffe738     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6320
   13414: 00005288     	andeq	r5, r0, r8, lsl #5
   13418: 0000028c     	andeq	r0, r0, r12, lsl #5

0001341c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv>:
   1341c: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x1346c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv+0x50>
   13420: e3510000     	cmp	r1, #0
   13424: e59f2044     	ldr	r2, [pc, #0x44]         @ 0x13470 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv+0x54>
   13428: e08f3003     	add	r3, pc, r3
   1342c: e52de004     	str	lr, [sp, #-0x4]!
   13430: e24dd00c     	sub	sp, sp, #12
   13434: e793c002     	ldr	r12, [r3, r2]
   13438: e59c3000     	ldr	r3, [r12]
   1343c: e58d3004     	str	r3, [sp, #0x4]
   13440: 0a000002     	beq	0x13450 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv+0x34> @ imm = #0x8
   13444: e3500000     	cmp	r0, #0
   13448: 15913000     	ldrne	r3, [r1]
   1344c: 15803000     	strne	r3, [r0]
   13450: e59d1004     	ldr	r1, [sp, #0x4]
   13454: e59c2000     	ldr	r2, [r12]
   13458: e1510002     	cmp	r1, r2
   1345c: 1a000001     	bne	0x13468 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection26EUserSwitchDetectionErrorsELb1EE9ConstructEPvPKv+0x4c> @ imm = #0x4
   13460: e28dd00c     	add	sp, sp, #12
   13464: e49df004     	ldr	pc, [sp], #4
   13468: ebffe722     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6378
   1346c: 00005240     	andeq	r5, r0, r0, asr #4
   13470: 0000028c     	andeq	r0, r0, r12, lsl #5

00013474 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE8DestructEPv>:
   13474: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x134b0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE8DestructEPv+0x3c>
   13478: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x134b4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE8DestructEPv+0x40>
   1347c: e08f3003     	add	r3, pc, r3
   13480: e52de004     	str	lr, [sp, #-0x4]!
   13484: e24dd00c     	sub	sp, sp, #12
   13488: e7930002     	ldr	r0, [r3, r2]
   1348c: e5901000     	ldr	r1, [r0]
   13490: e58d1004     	str	r1, [sp, #0x4]
   13494: e59dc004     	ldr	r12, [sp, #0x4]
   13498: e5903000     	ldr	r3, [r0]
   1349c: e15c0003     	cmp	r12, r3
   134a0: 1a000001     	bne	0x134ac <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE8DestructEPv+0x38> @ imm = #0x4
   134a4: e28dd00c     	add	sp, sp, #12
   134a8: e49df004     	ldr	pc, [sp], #4
   134ac: ebffe711     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x63bc
   134b0: 000051ec     	andeq	r5, r0, r12, ror #3
   134b4: 0000028c     	andeq	r0, r0, r12, lsl #5

000134b8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv>:
   134b8: e59f3064     	ldr	r3, [pc, #0x64]         @ 0x13524 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x6c>
   134bc: e3510000     	cmp	r1, #0
   134c0: e59f2060     	ldr	r2, [pc, #0x60]         @ 0x13528 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x70>
   134c4: e08f3003     	add	r3, pc, r3
   134c8: e52de004     	str	lr, [sp, #-0x4]!
   134cc: e24dd00c     	sub	sp, sp, #12
   134d0: e7933002     	ldr	r3, [r3, r2]
   134d4: e593c000     	ldr	r12, [r3]
   134d8: e58dc004     	str	r12, [sp, #0x4]
   134dc: 0a00000a     	beq	0x1350c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x54> @ imm = #0x28
   134e0: e3500000     	cmp	r0, #0
   134e4: 1591c000     	ldrne	r12, [r1]
   134e8: 15911004     	ldrne	r1, [r1, #0x4]
   134ec: 1580c000     	strne	r12, [r0]
   134f0: 15801004     	strne	r1, [r0, #0x4]
   134f4: e59d2004     	ldr	r2, [sp, #0x4]
   134f8: e5933000     	ldr	r3, [r3]
   134fc: e1520003     	cmp	r2, r3
   13500: 1a000006     	bne	0x13520 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x68> @ imm = #0x18
   13504: e28dd00c     	add	sp, sp, #12
   13508: e49df004     	ldr	pc, [sp], #4
   1350c: e3500000     	cmp	r0, #0
   13510: 15801004     	strne	r1, [r0, #0x4]
   13514: 13e0c000     	mvnne	r12, #0
   13518: 1580c000     	strne	r12, [r0]
   1351c: eafffff4     	b	0x134f4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN20NUserSwitchDetection10SHumanUserELb1EE9ConstructEPvPKv+0x3c> @ imm = #-0x30
   13520: ebffe6f4     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6430
   13524: 000051a4     	andeq	r5, r0, r4, lsr #3
   13528: 0000028c     	andeq	r0, r0, r12, lsl #5

0001352c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv>:
   1352c: e59f30a8     	ldr	r3, [pc, #0xa8]         @ 0x135dc <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xb0>
   13530: e2512000     	subs	r2, r1, #0
   13534: e59f10a4     	ldr	r1, [pc, #0xa4]         @ 0x135e0 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xb4>
   13538: e08f3003     	add	r3, pc, r3
   1353c: e92d4030     	push	{r4, r5, lr}
   13540: e1a04000     	mov	r4, r0
   13544: e7935001     	ldr	r5, [r3, r1]
   13548: e24dd00c     	sub	sp, sp, #12
   1354c: e5950000     	ldr	r0, [r5]
   13550: e58d0004     	str	r0, [sp, #0x4]
   13554: 0a000017     	beq	0x135b8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x8c> @ imm = #0x5c
   13558: e3540000     	cmp	r4, #0
   1355c: 0a00000e     	beq	0x1359c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #0x38
   13560: e59f007c     	ldr	r0, [pc, #0x7c]         @ 0x135e4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xb8>
   13564: e3a01000     	mov	r1, #0
   13568: e5841000     	str	r1, [r4]
   1356c: e1520004     	cmp	r2, r4
   13570: e5841004     	str	r1, [r4, #0x4]
   13574: e7933000     	ldr	r3, [r3, r0]
   13578: e5843008     	str	r3, [r4, #0x8]
   1357c: 0a000006     	beq	0x1359c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #0x18
   13580: e592e000     	ldr	lr, [r2]
   13584: e2821008     	add	r1, r2, #8
   13588: e5922004     	ldr	r2, [r2, #0x4]
   1358c: e2840008     	add	r0, r4, #8
   13590: e584e000     	str	lr, [r4]
   13594: e5842004     	str	r2, [r4, #0x4]
   13598: ebffe6c1     	bl	0xd0a4 <_ZN10QByteArrayaSERKS_@plt> @ imm = #-0x64fc
   1359c: e59d1004     	ldr	r1, [sp, #0x4]
   135a0: e1a00004     	mov	r0, r4
   135a4: e5954000     	ldr	r4, [r5]
   135a8: e1510004     	cmp	r1, r4
   135ac: 1a000009     	bne	0x135d8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xac> @ imm = #0x24
   135b0: e28dd00c     	add	sp, sp, #12
   135b4: e8bd8030     	pop	{r4, r5, pc}
   135b8: e3540000     	cmp	r4, #0
   135bc: 0afffff6     	beq	0x1359c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #-0x28
   135c0: e59fc01c     	ldr	r12, [pc, #0x1c]        @ 0x135e4 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0xb8>
   135c4: e5842000     	str	r2, [r4]
   135c8: e5842004     	str	r2, [r4, #0x4]
   135cc: e793300c     	ldr	r3, [r3, r12]
   135d0: e5843008     	str	r3, [r4, #0x8]
   135d4: eafffff0     	b	0x1359c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE9ConstructEPvPKv+0x70> @ imm = #-0x40
   135d8: ebffe6c6     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x64e8
   135dc: 00005130     	andeq	r5, r0, r0, lsr r1
   135e0: 0000028c     	andeq	r0, r0, r12, lsl #5
   135e4: 000001d4     	ldrdeq	r0, r1, [r0], -r4

000135e8 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv>:
   135e8: e59f2098     	ldr	r2, [pc, #0x98]         @ 0x13688 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0xa0>
   135ec: e59f1098     	ldr	r1, [pc, #0x98]         @ 0x1368c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0xa4>
   135f0: e08f2002     	add	r2, pc, r2
   135f4: e5903008     	ldr	r3, [r0, #0x8]
   135f8: e52de004     	str	lr, [sp, #-0x4]!
   135fc: e24dd00c     	sub	sp, sp, #12
   13600: e7922001     	ldr	r2, [r2, r1]
   13604: e5931000     	ldr	r1, [r3]
   13608: e592c000     	ldr	r12, [r2]
   1360c: e3510000     	cmp	r1, #0
   13610: e58dc004     	str	r12, [sp, #0x4]
   13614: 1a000009     	bne	0x13640 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x58> @ imm = #0x24
   13618: e59de004     	ldr	lr, [sp, #0x4]
   1361c: e592c000     	ldr	r12, [r2]
   13620: e15e000c     	cmp	lr, r12
   13624: 1a000014     	bne	0x1367c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x94> @ imm = #0x50
   13628: e1a00003     	mov	r0, r3
   1362c: e3a01001     	mov	r1, #1
   13630: e3a02004     	mov	r2, #4
   13634: e28dd00c     	add	sp, sp, #12
   13638: e49de004     	ldr	lr, [sp], #4
   1363c: eaffe6f5     	b	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x642c
   13640: e3710001     	cmn	r1, #1
   13644: 0a000006     	beq	0x13664 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x7c> @ imm = #0x18
   13648: e1931f9f     	ldrex	r1, [r3]
   1364c: e2411001     	sub	r1, r1, #1
   13650: e183cf91     	strex	r12, r1, [r3]
   13654: e33c0000     	teq	r12, #0
   13658: 1afffffa     	bne	0x13648 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x60> @ imm = #-0x18
   1365c: e3510000     	cmp	r1, #0
   13660: 0a000006     	beq	0x13680 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x98> @ imm = #0x18
   13664: e59d0004     	ldr	r0, [sp, #0x4]
   13668: e5922000     	ldr	r2, [r2]
   1366c: e1500002     	cmp	r0, r2
   13670: 1a000001     	bne	0x1367c <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x94> @ imm = #0x4
   13674: e28dd00c     	add	sp, sp, #12
   13678: e49df004     	ldr	pc, [sp], #4
   1367c: ebffe69d     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x658c
   13680: e5903008     	ldr	r3, [r0, #0x8]
   13684: eaffffe3     	b	0x13618 <_ZN17QtMetaTypePrivate23QMetaTypeFunctionHelperIN26NApplicationControlService19SApplicationContextELb1EE8DestructEPv+0x30> @ imm = #-0x74
   13688: 00005078     	andeq	r5, r0, r8, ror r0
   1368c: 0000028c     	andeq	r0, r0, r12, lsl #5

00013690 <_ZN10QByteArrayD2Ev>:
   13690: e59f2084     	ldr	r2, [pc, #0x84]         @ 0x1371c <_ZN10QByteArrayD2Ev+0x8c>
   13694: e59f1084     	ldr	r1, [pc, #0x84]         @ 0x13720 <_ZN10QByteArrayD2Ev+0x90>
   13698: e08f2002     	add	r2, pc, r2
   1369c: e92d4030     	push	{r4, r5, lr}
   136a0: e1a04000     	mov	r4, r0
   136a4: e5900000     	ldr	r0, [r0]
   136a8: e24dd00c     	sub	sp, sp, #12
   136ac: e7925001     	ldr	r5, [r2, r1]
   136b0: e5903000     	ldr	r3, [r0]
   136b4: e595c000     	ldr	r12, [r5]
   136b8: e3530000     	cmp	r3, #0
   136bc: e58dc004     	str	r12, [sp, #0x4]
   136c0: 1a000009     	bne	0x136ec <_ZN10QByteArrayD2Ev+0x5c> @ imm = #0x24
   136c4: e3a01001     	mov	r1, #1
   136c8: e3a02004     	mov	r2, #4
   136cc: ebffe6d1     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x64bc
   136d0: e59d1004     	ldr	r1, [sp, #0x4]
   136d4: e1a00004     	mov	r0, r4
   136d8: e5954000     	ldr	r4, [r5]
   136dc: e1510004     	cmp	r1, r4
   136e0: 1a00000c     	bne	0x13718 <_ZN10QByteArrayD2Ev+0x88> @ imm = #0x30
   136e4: e28dd00c     	add	sp, sp, #12
   136e8: e8bd8030     	pop	{r4, r5, pc}
   136ec: e3730001     	cmn	r3, #1
   136f0: 0afffff6     	beq	0x136d0 <_ZN10QByteArrayD2Ev+0x40> @ imm = #-0x28
   136f4: e1902f9f     	ldrex	r2, [r0]
   136f8: e2422001     	sub	r2, r2, #1
   136fc: e1801f92     	strex	r1, r2, [r0]
   13700: e3310000     	teq	r1, #0
   13704: 1afffffa     	bne	0x136f4 <_ZN10QByteArrayD2Ev+0x64> @ imm = #-0x18
   13708: e3520000     	cmp	r2, #0
   1370c: 1affffef     	bne	0x136d0 <_ZN10QByteArrayD2Ev+0x40> @ imm = #-0x44
   13710: e5940000     	ldr	r0, [r4]
   13714: eaffffea     	b	0x136c4 <_ZN10QByteArrayD2Ev+0x34> @ imm = #-0x58
   13718: ebffe676     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6628
   1371c: 00004fd0     	ldrdeq	r4, r5, [r0], -r0
   13720: 0000028c     	andeq	r0, r0, r12, lsl #5

00013724 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv>:
   13724: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   13728: e24dd010     	sub	sp, sp, #16
   1372c: e59f40ec     	ldr	r4, [pc, #0xec]         @ 0x13820 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xfc>
   13730: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x13824 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x100>
   13734: e08f4004     	add	r4, pc, r4
   13738: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x13828 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x104>
   1373c: e7945002     	ldr	r5, [r4, r2]
   13740: e5951000     	ldr	r1, [r5]
   13744: e58d100c     	str	r1, [sp, #0xc]
   13748: e7947003     	ldr	r7, [r4, r3]
   1374c: e5976000     	ldr	r6, [r7]
   13750: f57ff05f     	dmb	sy
   13754: e3560000     	cmp	r6, #0
   13758: 11a00006     	movne	r0, r6
   1375c: 0a000005     	beq	0x13778 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x54> @ imm = #0x14
   13760: e59d700c     	ldr	r7, [sp, #0xc]
   13764: e5953000     	ldr	r3, [r5]
   13768: e1570003     	cmp	r7, r3
   1376c: 1a000027     	bne	0x13810 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xec> @ imm = #0x9c
   13770: e28dd010     	add	sp, sp, #16
   13774: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   13778: e28d8008     	add	r8, sp, #8
   1377c: e59f00a8     	ldr	r0, [pc, #0xa8]         @ 0x1382c <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x108>
   13780: e08f1000     	add	r1, pc, r0
   13784: e1a00008     	mov	r0, r8
   13788: ebffe72f     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x6344
   1378c: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x13830 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x10c>
   13790: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x13834 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x110>
   13794: e300c103     	movw	r12, #0x103
   13798: e1a00008     	mov	r0, r8
   1379c: e3a0300c     	mov	r3, #12
   137a0: e7941001     	ldr	r1, [r4, r1]
   137a4: e7942002     	ldr	r2, [r4, r2]
   137a8: e58d6004     	str	r6, [sp, #0x4]
   137ac: e58dc000     	str	r12, [sp]
   137b0: ebffe6e3     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x6474
   137b4: e1a08000     	mov	r8, r0
   137b8: e59d0008     	ldr	r0, [sp, #0x8]
   137bc: e590e000     	ldr	lr, [r0]
   137c0: e35e0000     	cmp	lr, #0
   137c4: 0a00000d     	beq	0x13800 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xdc> @ imm = #0x34
   137c8: e37e0001     	cmn	lr, #1
   137cc: 0a000006     	beq	0x137ec <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xc8> @ imm = #0x18
   137d0: e1904f9f     	ldrex	r4, [r0]
   137d4: e2444001     	sub	r4, r4, #1
   137d8: e1801f94     	strex	r1, r4, [r0]
   137dc: e3310000     	teq	r1, #0
   137e0: 1afffffa     	bne	0x137d0 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xac> @ imm = #-0x18
   137e4: e3540000     	cmp	r4, #0
   137e8: 0a000003     	beq	0x137fc <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xd8> @ imm = #0xc
   137ec: f57ff05f     	dmb	sy
   137f0: e5878000     	str	r8, [r7]
   137f4: e1a00008     	mov	r0, r8
   137f8: eaffffd8     	b	0x13760 <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0x3c> @ imm = #-0xa0
   137fc: e59d0008     	ldr	r0, [sp, #0x8]
   13800: e3a01001     	mov	r1, #1
   13804: e3a02004     	mov	r2, #4
   13808: ebffe682     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x65f8
   1380c: eafffff6     	b	0x137ec <_ZN11QMetaTypeIdIN26NApplicationControlService19SApplicationContextEE14qt_metatype_idEv+0xc8> @ imm = #-0x28
   13810: ebffe638     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6720
   13814: e1a00008     	mov	r0, r8
   13818: ebffff9c     	bl	0x13690 <_ZN10QByteArrayD2Ev> @ imm = #-0x190
   1381c: ebffe698     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x65a0
   13820: 00004f34     	andeq	r4, r0, r4, lsr pc
   13824: 0000028c     	andeq	r0, r0, r12, lsl #5
   13828: 000002ac     	andeq	r0, r0, r12, lsr #5
   1382c: 000032e4     	andeq	r3, r0, r4, ror #5
   13830: 00000230     	andeq	r0, r0, r0, lsr r2
   13834: 00000270     	andeq	r0, r0, r0, ror r2

00013838 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv>:
   13838: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   1383c: e24dd010     	sub	sp, sp, #16
   13840: e59f40ec     	ldr	r4, [pc, #0xec]         @ 0x13934 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xfc>
   13844: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x13938 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x100>
   13848: e08f4004     	add	r4, pc, r4
   1384c: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x1393c <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x104>
   13850: e7945002     	ldr	r5, [r4, r2]
   13854: e5951000     	ldr	r1, [r5]
   13858: e58d100c     	str	r1, [sp, #0xc]
   1385c: e7947003     	ldr	r7, [r4, r3]
   13860: e5976000     	ldr	r6, [r7]
   13864: f57ff05f     	dmb	sy
   13868: e3560000     	cmp	r6, #0
   1386c: 11a00006     	movne	r0, r6
   13870: 0a000005     	beq	0x1388c <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x54> @ imm = #0x14
   13874: e59d700c     	ldr	r7, [sp, #0xc]
   13878: e5953000     	ldr	r3, [r5]
   1387c: e1570003     	cmp	r7, r3
   13880: 1a000027     	bne	0x13924 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xec> @ imm = #0x9c
   13884: e28dd010     	add	sp, sp, #16
   13888: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   1388c: e28d8008     	add	r8, sp, #8
   13890: e59f00a8     	ldr	r0, [pc, #0xa8]         @ 0x13940 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x108>
   13894: e08f1000     	add	r1, pc, r0
   13898: e1a00008     	mov	r0, r8
   1389c: ebffe6ea     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x6458
   138a0: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x13944 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x10c>
   138a4: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x13948 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x110>
   138a8: e300c113     	movw	r12, #0x113
   138ac: e1a00008     	mov	r0, r8
   138b0: e3a03004     	mov	r3, #4
   138b4: e7941001     	ldr	r1, [r4, r1]
   138b8: e7942002     	ldr	r2, [r4, r2]
   138bc: e58d6004     	str	r6, [sp, #0x4]
   138c0: e58dc000     	str	r12, [sp]
   138c4: ebffe69e     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x6588
   138c8: e1a08000     	mov	r8, r0
   138cc: e59d0008     	ldr	r0, [sp, #0x8]
   138d0: e590e000     	ldr	lr, [r0]
   138d4: e35e0000     	cmp	lr, #0
   138d8: 0a00000d     	beq	0x13914 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xdc> @ imm = #0x34
   138dc: e37e0001     	cmn	lr, #1
   138e0: 0a000006     	beq	0x13900 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xc8> @ imm = #0x18
   138e4: e1904f9f     	ldrex	r4, [r0]
   138e8: e2444001     	sub	r4, r4, #1
   138ec: e1801f94     	strex	r1, r4, [r0]
   138f0: e3310000     	teq	r1, #0
   138f4: 1afffffa     	bne	0x138e4 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xac> @ imm = #-0x18
   138f8: e3540000     	cmp	r4, #0
   138fc: 0a000003     	beq	0x13910 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xd8> @ imm = #0xc
   13900: f57ff05f     	dmb	sy
   13904: e5878000     	str	r8, [r7]
   13908: e1a00008     	mov	r0, r8
   1390c: eaffffd8     	b	0x13874 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0x3c> @ imm = #-0xa0
   13910: e59d0008     	ldr	r0, [sp, #0x8]
   13914: e3a01001     	mov	r1, #1
   13918: e3a02004     	mov	r2, #4
   1391c: ebffe63d     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x670c
   13920: eafffff6     	b	0x13900 <_ZN11QMetaTypeIdIN26NApplicationControlService32EApplicationControlServiceErrorsEE14qt_metatype_idEv+0xc8> @ imm = #-0x28
   13924: ebffe5f3     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6834
   13928: e1a00008     	mov	r0, r8
   1392c: ebffff57     	bl	0x13690 <_ZN10QByteArrayD2Ev> @ imm = #-0x2a4
   13930: ebffe653     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x66b4
   13934: 00004e20     	andeq	r4, r0, r0, lsr #28
   13938: 0000028c     	andeq	r0, r0, r12, lsl #5
   1393c: 00000288     	andeq	r0, r0, r8, lsl #5
   13940: 00003200     	andeq	r3, r0, r0, lsl #4
   13944: 000001b8     	strheq	r0, [r0], -r8
   13948: 000001f8     	strdeq	r0, r1, [r0], -r8

0001394c <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv>:
   1394c: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   13950: e24dd010     	sub	sp, sp, #16
   13954: e59f40ec     	ldr	r4, [pc, #0xec]         @ 0x13a48 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xfc>
   13958: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x13a4c <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x100>
   1395c: e08f4004     	add	r4, pc, r4
   13960: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x13a50 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x104>
   13964: e7945002     	ldr	r5, [r4, r2]
   13968: e5951000     	ldr	r1, [r5]
   1396c: e58d100c     	str	r1, [sp, #0xc]
   13970: e7947003     	ldr	r7, [r4, r3]
   13974: e5976000     	ldr	r6, [r7]
   13978: f57ff05f     	dmb	sy
   1397c: e3560000     	cmp	r6, #0
   13980: 11a00006     	movne	r0, r6
   13984: 0a000005     	beq	0x139a0 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x54> @ imm = #0x14
   13988: e59d700c     	ldr	r7, [sp, #0xc]
   1398c: e5953000     	ldr	r3, [r5]
   13990: e1570003     	cmp	r7, r3
   13994: 1a000027     	bne	0x13a38 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xec> @ imm = #0x9c
   13998: e28dd010     	add	sp, sp, #16
   1399c: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   139a0: e28d8008     	add	r8, sp, #8
   139a4: e59f00a8     	ldr	r0, [pc, #0xa8]         @ 0x13a54 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x108>
   139a8: e08f1000     	add	r1, pc, r0
   139ac: e1a00008     	mov	r0, r8
   139b0: ebffe6a5     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x656c
   139b4: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x13a58 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x10c>
   139b8: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x13a5c <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x110>
   139bc: e300c113     	movw	r12, #0x113
   139c0: e1a00008     	mov	r0, r8
   139c4: e3a03004     	mov	r3, #4
   139c8: e7941001     	ldr	r1, [r4, r1]
   139cc: e7942002     	ldr	r2, [r4, r2]
   139d0: e58d6004     	str	r6, [sp, #0x4]
   139d4: e58dc000     	str	r12, [sp]
   139d8: ebffe659     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x669c
   139dc: e1a08000     	mov	r8, r0
   139e0: e59d0008     	ldr	r0, [sp, #0x8]
   139e4: e590e000     	ldr	lr, [r0]
   139e8: e35e0000     	cmp	lr, #0
   139ec: 0a00000d     	beq	0x13a28 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xdc> @ imm = #0x34
   139f0: e37e0001     	cmn	lr, #1
   139f4: 0a000006     	beq	0x13a14 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xc8> @ imm = #0x18
   139f8: e1904f9f     	ldrex	r4, [r0]
   139fc: e2444001     	sub	r4, r4, #1
   13a00: e1801f94     	strex	r1, r4, [r0]
   13a04: e3310000     	teq	r1, #0
   13a08: 1afffffa     	bne	0x139f8 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xac> @ imm = #-0x18
   13a0c: e3540000     	cmp	r4, #0
   13a10: 0a000003     	beq	0x13a24 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xd8> @ imm = #0xc
   13a14: f57ff05f     	dmb	sy
   13a18: e5878000     	str	r8, [r7]
   13a1c: e1a00008     	mov	r0, r8
   13a20: eaffffd8     	b	0x13988 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0x3c> @ imm = #-0xa0
   13a24: e59d0008     	ldr	r0, [sp, #0x8]
   13a28: e3a01001     	mov	r1, #1
   13a2c: e3a02004     	mov	r2, #4
   13a30: ebffe5f8     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x6820
   13a34: eafffff6     	b	0x13a14 <_ZN11QMetaTypeIdIN20NUserSwitchDetection26EUserSwitchDetectionErrorsEE14qt_metatype_idEv+0xc8> @ imm = #-0x28
   13a38: ebffe5ae     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6948
   13a3c: e1a00008     	mov	r0, r8
   13a40: ebffff12     	bl	0x13690 <_ZN10QByteArrayD2Ev> @ imm = #-0x3b8
   13a44: ebffe60e     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x67c8
   13a48: 00004d0c     	andeq	r4, r0, r12, lsl #26
   13a4c: 0000028c     	andeq	r0, r0, r12, lsl #5
   13a50: 00000214     	andeq	r0, r0, r4, lsl r2
   13a54: 0000312c     	andeq	r3, r0, r12, lsr #2
   13a58: 000001dc     	ldrdeq	r0, r1, [r0], -r12
   13a5c: 000001ac     	andeq	r0, r0, r12, lsr #3

00013a60 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv>:
   13a60: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   13a64: e24dd010     	sub	sp, sp, #16
   13a68: e59f40ec     	ldr	r4, [pc, #0xec]         @ 0x13b5c <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xfc>
   13a6c: e59f20ec     	ldr	r2, [pc, #0xec]         @ 0x13b60 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x100>
   13a70: e08f4004     	add	r4, pc, r4
   13a74: e59f30e8     	ldr	r3, [pc, #0xe8]         @ 0x13b64 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x104>
   13a78: e7945002     	ldr	r5, [r4, r2]
   13a7c: e5951000     	ldr	r1, [r5]
   13a80: e58d100c     	str	r1, [sp, #0xc]
   13a84: e7947003     	ldr	r7, [r4, r3]
   13a88: e5976000     	ldr	r6, [r7]
   13a8c: f57ff05f     	dmb	sy
   13a90: e3560000     	cmp	r6, #0
   13a94: 11a00006     	movne	r0, r6
   13a98: 0a000005     	beq	0x13ab4 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x54> @ imm = #0x14
   13a9c: e59d700c     	ldr	r7, [sp, #0xc]
   13aa0: e5953000     	ldr	r3, [r5]
   13aa4: e1570003     	cmp	r7, r3
   13aa8: 1a000027     	bne	0x13b4c <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xec> @ imm = #0x9c
   13aac: e28dd010     	add	sp, sp, #16
   13ab0: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   13ab4: e28d8008     	add	r8, sp, #8
   13ab8: e59f00a8     	ldr	r0, [pc, #0xa8]         @ 0x13b68 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x108>
   13abc: e08f1000     	add	r1, pc, r0
   13ac0: e1a00008     	mov	r0, r8
   13ac4: ebffe660     	bl	0xd44c <_ZN11QMetaObject14normalizedTypeEPKc@plt> @ imm = #-0x6680
   13ac8: e59f109c     	ldr	r1, [pc, #0x9c]         @ 0x13b6c <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x10c>
   13acc: e59f209c     	ldr	r2, [pc, #0x9c]         @ 0x13b70 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x110>
   13ad0: e300c103     	movw	r12, #0x103
   13ad4: e1a00008     	mov	r0, r8
   13ad8: e3a03008     	mov	r3, #8
   13adc: e7941001     	ldr	r1, [r4, r1]
   13ae0: e7942002     	ldr	r2, [r4, r2]
   13ae4: e58d6004     	str	r6, [sp, #0x4]
   13ae8: e58dc000     	str	r12, [sp]
   13aec: ebffe614     	bl	0xd344 <_ZN9QMetaType22registerNormalizedTypeERK10QByteArrayPFvPvEPFS3_S3_PKvEi6QFlagsINS_8TypeFlagEEPK11QMetaObject@plt> @ imm = #-0x67b0
   13af0: e1a08000     	mov	r8, r0
   13af4: e59d0008     	ldr	r0, [sp, #0x8]
   13af8: e590e000     	ldr	lr, [r0]
   13afc: e35e0000     	cmp	lr, #0
   13b00: 0a00000d     	beq	0x13b3c <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xdc> @ imm = #0x34
   13b04: e37e0001     	cmn	lr, #1
   13b08: 0a000006     	beq	0x13b28 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xc8> @ imm = #0x18
   13b0c: e1904f9f     	ldrex	r4, [r0]
   13b10: e2444001     	sub	r4, r4, #1
   13b14: e1801f94     	strex	r1, r4, [r0]
   13b18: e3310000     	teq	r1, #0
   13b1c: 1afffffa     	bne	0x13b0c <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xac> @ imm = #-0x18
   13b20: e3540000     	cmp	r4, #0
   13b24: 0a000003     	beq	0x13b38 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xd8> @ imm = #0xc
   13b28: f57ff05f     	dmb	sy
   13b2c: e5878000     	str	r8, [r7]
   13b30: e1a00008     	mov	r0, r8
   13b34: eaffffd8     	b	0x13a9c <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0x3c> @ imm = #-0xa0
   13b38: e59d0008     	ldr	r0, [sp, #0x8]
   13b3c: e3a01001     	mov	r1, #1
   13b40: e3a02004     	mov	r2, #4
   13b44: ebffe5b3     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x6934
   13b48: eafffff6     	b	0x13b28 <_ZN11QMetaTypeIdIN20NUserSwitchDetection10SHumanUserEE14qt_metatype_idEv+0xc8> @ imm = #-0x28
   13b4c: ebffe569     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6a5c
   13b50: e1a00008     	mov	r0, r8
   13b54: ebfffecd     	bl	0x13690 <_ZN10QByteArrayD2Ev> @ imm = #-0x4cc
   13b58: ebffe5c9     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x68dc
   13b5c: 00004bf8     	strdeq	r4, r5, [r0], -r8
   13b60: 0000028c     	andeq	r0, r0, r12, lsl #5
   13b64: 000001f0     	strdeq	r0, r1, [r0], -r0
   13b68: 0000304c     	andeq	r3, r0, r12, asr #32
   13b6c: 000001a0     	andeq	r0, r0, r0, lsr #3
   13b70: 000001d8     	ldrdeq	r0, r1, [r0], -r8

00013b74 <_ZNK15IServiceManager10metaObjectEv>:
   13b74: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x13be4 <_ZNK15IServiceManager10metaObjectEv+0x70>
   13b78: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x13be8 <_ZNK15IServiceManager10metaObjectEv+0x74>
   13b7c: e08f3003     	add	r3, pc, r3
   13b80: e5900004     	ldr	r0, [r0, #0x4]
   13b84: e52de004     	str	lr, [sp, #-0x4]!
   13b88: e24dd00c     	sub	sp, sp, #12
   13b8c: e7932002     	ldr	r2, [r3, r2]
   13b90: e590c018     	ldr	r12, [r0, #0x18]
   13b94: e5921000     	ldr	r1, [r2]
   13b98: e35c0000     	cmp	r12, #0
   13b9c: e58d1004     	str	r1, [sp, #0x4]
   13ba0: 0a000006     	beq	0x13bc0 <_ZNK15IServiceManager10metaObjectEv+0x4c> @ imm = #0x18
   13ba4: e59de004     	ldr	lr, [sp, #0x4]
   13ba8: e5923000     	ldr	r3, [r2]
   13bac: e15e0003     	cmp	lr, r3
   13bb0: 1a00000a     	bne	0x13be0 <_ZNK15IServiceManager10metaObjectEv+0x6c> @ imm = #0x28
   13bb4: e28dd00c     	add	sp, sp, #12
   13bb8: e49de004     	ldr	lr, [sp], #4
   13bbc: eaffe5bf     	b	0xd2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x6904
   13bc0: e59dc004     	ldr	r12, [sp, #0x4]
   13bc4: e5922000     	ldr	r2, [r2]
   13bc8: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x13bec <_ZNK15IServiceManager10metaObjectEv+0x78>
   13bcc: e15c0002     	cmp	r12, r2
   13bd0: e7930000     	ldr	r0, [r3, r0]
   13bd4: 1a000001     	bne	0x13be0 <_ZNK15IServiceManager10metaObjectEv+0x6c> @ imm = #0x4
   13bd8: e28dd00c     	add	sp, sp, #12
   13bdc: e49df004     	ldr	pc, [sp], #4
   13be0: ebffe544     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6af0
   13be4: 00004aec     	andeq	r4, r0, r12, ror #21
   13be8: 0000028c     	andeq	r0, r0, r12, lsl #5
   13bec: 00000220     	andeq	r0, r0, r0, lsr #4

00013bf0 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE>:
   13bf0: e59fc060     	ldr	r12, [pc, #0x60]        @ 0x13c58 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE+0x68>
   13bf4: e92d4030     	push	{r4, r5, lr}
   13bf8: e08fc00c     	add	r12, pc, r12
   13bfc: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x13c5c <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE+0x6c>
   13c00: e24dd01c     	sub	sp, sp, #28
   13c04: e59f5054     	ldr	r5, [pc, #0x54]         @ 0x13c60 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE+0x70>
   13c08: e3a0e000     	mov	lr, #0
   13c0c: e58d2004     	str	r2, [sp, #0x4]
   13c10: e28d3008     	add	r3, sp, #8
   13c14: e79c4004     	ldr	r4, [r12, r4]
   13c18: e1a0200e     	mov	r2, lr
   13c1c: e58d100c     	str	r1, [sp, #0xc]
   13c20: e58de008     	str	lr, [sp, #0x8]
   13c24: e28de004     	add	lr, sp, #4
   13c28: e5941000     	ldr	r1, [r4]
   13c2c: e58de010     	str	lr, [sp, #0x10]
   13c30: e58d1014     	str	r1, [sp, #0x14]
   13c34: e79c1005     	ldr	r1, [r12, r5]
   13c38: ebffe585     	bl	0xd254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x69ec
   13c3c: e59d2014     	ldr	r2, [sp, #0x14]
   13c40: e5943000     	ldr	r3, [r4]
   13c44: e1520003     	cmp	r2, r3
   13c48: 1a000001     	bne	0x13c54 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE+0x64> @ imm = #0x4
   13c4c: e28dd01c     	add	sp, sp, #28
   13c50: e8bd8030     	pop	{r4, r5, pc}
   13c54: ebffe527     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6b64
   13c58: 00004a70     	andeq	r4, r0, r0, ror r10
   13c5c: 0000028c     	andeq	r0, r0, r12, lsl #5
   13c60: 00000220     	andeq	r0, r0, r0, lsr #4

00013c64 <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE>:
   13c64: e59fc060     	ldr	r12, [pc, #0x60]        @ 0x13ccc <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE+0x68>
   13c68: e92d4030     	push	{r4, r5, lr}
   13c6c: e08fc00c     	add	r12, pc, r12
   13c70: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x13cd0 <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE+0x6c>
   13c74: e24dd01c     	sub	sp, sp, #28
   13c78: e59fe054     	ldr	lr, [pc, #0x54]         @ 0x13cd4 <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE+0x70>
   13c7c: e3a05000     	mov	r5, #0
   13c80: e58d2004     	str	r2, [sp, #0x4]
   13c84: e28d3008     	add	r3, sp, #8
   13c88: e79c4004     	ldr	r4, [r12, r4]
   13c8c: e3a02001     	mov	r2, #1
   13c90: e58d100c     	str	r1, [sp, #0xc]
   13c94: e58d5008     	str	r5, [sp, #0x8]
   13c98: e28d5004     	add	r5, sp, #4
   13c9c: e5941000     	ldr	r1, [r4]
   13ca0: e58d5010     	str	r5, [sp, #0x10]
   13ca4: e58d1014     	str	r1, [sp, #0x14]
   13ca8: e79c100e     	ldr	r1, [r12, lr]
   13cac: ebffe568     	bl	0xd254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x6a60
   13cb0: e59d2014     	ldr	r2, [sp, #0x14]
   13cb4: e5943000     	ldr	r3, [r4]
   13cb8: e1520003     	cmp	r2, r3
   13cbc: 1a000001     	bne	0x13cc8 <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE+0x64> @ imm = #0x4
   13cc0: e28dd01c     	add	sp, sp, #28
   13cc4: e8bd8030     	pop	{r4, r5, pc}
   13cc8: ebffe50a     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6bd8
   13ccc: 000049fc     	strdeq	r4, r5, [r0], -r12
   13cd0: 0000028c     	andeq	r0, r0, r12, lsl #5
   13cd4: 00000220     	andeq	r0, r0, r0, lsr #4

00013cd8 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv>:
   13cd8: e59fc0f4     	ldr	r12, [pc, #0xf4]        @ 0x13dd4 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xfc>
   13cdc: e3510000     	cmp	r1, #0
   13ce0: e92d4030     	push	{r4, r5, lr}
   13ce4: e08fc00c     	add	r12, pc, r12
   13ce8: e59f40e8     	ldr	r4, [pc, #0xe8]         @ 0x13dd8 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x100>
   13cec: e24dd00c     	sub	sp, sp, #12
   13cf0: e79c4004     	ldr	r4, [r12, r4]
   13cf4: e5945000     	ldr	r5, [r4]
   13cf8: e58d5004     	str	r5, [sp, #0x4]
   13cfc: 1a00000c     	bne	0x13d34 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #0x30
   13d00: e3520000     	cmp	r2, #0
   13d04: 0a000022     	beq	0x13d94 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xbc> @ imm = #0x88
   13d08: e3520001     	cmp	r2, #1
   13d0c: 1a00000a     	bne	0x13d3c <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x64> @ imm = #0x28
   13d10: e59de004     	ldr	lr, [sp, #0x4]
   13d14: e5945000     	ldr	r5, [r4]
   13d18: e15e0005     	cmp	lr, r5
   13d1c: 1a00002b     	bne	0x13dd0 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8> @ imm = #0xac
   13d20: e9930006     	ldmib	r3, {r1, r2}
   13d24: e5922000     	ldr	r2, [r2]
   13d28: e28dd00c     	add	sp, sp, #12
   13d2c: e8bd4030     	pop	{r4, r5, lr}
   13d30: eaffffcb     	b	0x13c64 <_ZN15IServiceManager14serviceRemovedERK7QStringN8QService5ScopeE> @ imm = #-0xd4
   13d34: e351000a     	cmp	r1, #10
   13d38: 0a000005     	beq	0x13d54 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x7c> @ imm = #0x14
   13d3c: e59d0004     	ldr	r0, [sp, #0x4]
   13d40: e5944000     	ldr	r4, [r4]
   13d44: e1500004     	cmp	r0, r4
   13d48: 1a000020     	bne	0x13dd0 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8> @ imm = #0x80
   13d4c: e28dd00c     	add	sp, sp, #12
   13d50: e8bd8030     	pop	{r4, r5, pc}
   13d54: e5932004     	ldr	r2, [r3, #0x4]
   13d58: e59f107c     	ldr	r1, [pc, #0x7c]         @ 0x13ddc <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x104>
   13d5c: e5930000     	ldr	r0, [r3]
   13d60: e5923000     	ldr	r3, [r2]
   13d64: e79c5001     	ldr	r5, [r12, r1]
   13d68: e1530005     	cmp	r3, r5
   13d6c: 0a000011     	beq	0x13db8 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xe0> @ imm = #0x44
   13d70: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x13de0 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x108>
   13d74: e79cc001     	ldr	r12, [r12, r1]
   13d78: e153000c     	cmp	r3, r12
   13d7c: 1affffee     	bne	0x13d3c <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x64> @ imm = #-0x48
   13d80: e5922004     	ldr	r2, [r2, #0x4]
   13d84: e3520000     	cmp	r2, #0
   13d88: 03a02001     	moveq	r2, #1
   13d8c: 05802000     	streq	r2, [r0]
   13d90: eaffffe9     	b	0x13d3c <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x64> @ imm = #-0x5c
   13d94: e59d1004     	ldr	r1, [sp, #0x4]
   13d98: e594c000     	ldr	r12, [r4]
   13d9c: e151000c     	cmp	r1, r12
   13da0: 1a00000a     	bne	0x13dd0 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8> @ imm = #0x28
   13da4: e9930006     	ldmib	r3, {r1, r2}
   13da8: e5922000     	ldr	r2, [r2]
   13dac: e28dd00c     	add	sp, sp, #12
   13db0: e8bd4030     	pop	{r4, r5, lr}
   13db4: eaffff8d     	b	0x13bf0 <_ZN15IServiceManager12serviceAddedERK7QStringN8QService5ScopeE> @ imm = #-0x1cc
   13db8: e5923004     	ldr	r3, [r2, #0x4]
   13dbc: e3530000     	cmp	r3, #0
   13dc0: 1affffdd     	bne	0x13d3c <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x64> @ imm = #-0x8c
   13dc4: e5803000     	str	r3, [r0]
   13dc8: e5923000     	ldr	r3, [r2]
   13dcc: eaffffe7     	b	0x13d70 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x98> @ imm = #-0x64
   13dd0: ebffe4c8     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6ce0
   13dd4: 00004984     	andeq	r4, r0, r4, lsl #19
   13dd8: 0000028c     	andeq	r0, r0, r12, lsl #5
   13ddc: 00000290     	muleq	r0, r0, r2
   13de0: 0000020c     	andeq	r0, r0, r12, lsl #4

00013de4 <_ZN15IServiceManager11qt_metacastEPKc>:
   13de4: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x13e78 <_ZN15IServiceManager11qt_metacastEPKc+0x94>
   13de8: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x13e7c <_ZN15IServiceManager11qt_metacastEPKc+0x98>
   13dec: e08f3003     	add	r3, pc, r3
   13df0: e92d4070     	push	{r4, r5, r6, lr}
   13df4: e1a06000     	mov	r6, r0
   13df8: e7934002     	ldr	r4, [r3, r2]
   13dfc: e24dd008     	sub	sp, sp, #8
   13e00: e2515000     	subs	r5, r1, #0
   13e04: e5940000     	ldr	r0, [r4]
   13e08: e58d0004     	str	r0, [sp, #0x4]
   13e0c: 0a000016     	beq	0x13e6c <_ZN15IServiceManager11qt_metacastEPKc+0x88> @ imm = #0x58
   13e10: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x13e80 <_ZN15IServiceManager11qt_metacastEPKc+0x9c>
   13e14: e1a00005     	mov	r0, r5
   13e18: e08fc001     	add	r12, pc, r1
   13e1c: e28c1070     	add	r1, r12, #112
   13e20: ebffe592     	bl	0xd470 <strcmp@plt>     @ imm = #-0x69b8
   13e24: e3500000     	cmp	r0, #0
   13e28: 01a00006     	moveq	r0, r6
   13e2c: 1a000005     	bne	0x13e48 <_ZN15IServiceManager11qt_metacastEPKc+0x64> @ imm = #0x14
   13e30: e59d5004     	ldr	r5, [sp, #0x4]
   13e34: e5942000     	ldr	r2, [r4]
   13e38: e1550002     	cmp	r5, r2
   13e3c: 1a00000c     	bne	0x13e74 <_ZN15IServiceManager11qt_metacastEPKc+0x90> @ imm = #0x30
   13e40: e28dd008     	add	sp, sp, #8
   13e44: e8bd8070     	pop	{r4, r5, r6, pc}
   13e48: e59de004     	ldr	lr, [sp, #0x4]
   13e4c: e5943000     	ldr	r3, [r4]
   13e50: e15e0003     	cmp	lr, r3
   13e54: 1a000006     	bne	0x13e74 <_ZN15IServiceManager11qt_metacastEPKc+0x90> @ imm = #0x18
   13e58: e1a00006     	mov	r0, r6
   13e5c: e1a01005     	mov	r1, r5
   13e60: e28dd008     	add	sp, sp, #8
   13e64: e8bd4070     	pop	{r4, r5, r6, lr}
   13e68: eaffe57a     	b	0xd458 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x6a18
   13e6c: e1a00005     	mov	r0, r5
   13e70: eaffffee     	b	0x13e30 <_ZN15IServiceManager11qt_metacastEPKc+0x4c> @ imm = #-0x48
   13e74: ebffe49f     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6d84
   13e78: 0000487c     	andeq	r4, r0, r12, ror r8
   13e7c: 0000028c     	andeq	r0, r0, r12, lsl #5
   13e80: 00002d14     	andeq	r2, r0, r4, lsl sp

00013e84 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv>:
   13e84: e59fc098     	ldr	r12, [pc, #0x98]        @ 0x13f24 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0xa0>
   13e88: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   13e8c: e08fc00c     	add	r12, pc, r12
   13e90: e59fe090     	ldr	lr, [pc, #0x90]         @ 0x13f28 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0xa4>
   13e94: e24dd008     	sub	sp, sp, #8
   13e98: e1a08000     	mov	r8, r0
   13e9c: e1a06001     	mov	r6, r1
   13ea0: e1a07003     	mov	r7, r3
   13ea4: e79c500e     	ldr	r5, [r12, lr]
   13ea8: e5954000     	ldr	r4, [r5]
   13eac: e58d4004     	str	r4, [sp, #0x4]
   13eb0: ebffe58f     	bl	0xd4f4 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x69c4
   13eb4: e2504000     	subs	r4, r0, #0
   13eb8: ba000004     	blt	0x13ed0 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #0x10
   13ebc: e3560000     	cmp	r6, #0
   13ec0: 1a000009     	bne	0x13eec <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x68> @ imm = #0x24
   13ec4: e3540001     	cmp	r4, #1
   13ec8: da00000e     	ble	0x13f08 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x84> @ imm = #0x38
   13ecc: e2444002     	sub	r4, r4, #2
   13ed0: e59d2004     	ldr	r2, [sp, #0x4]
   13ed4: e1a00004     	mov	r0, r4
   13ed8: e5953000     	ldr	r3, [r5]
   13edc: e1520003     	cmp	r2, r3
   13ee0: 1a00000e     	bne	0x13f20 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x9c> @ imm = #0x38
   13ee4: e28dd008     	add	sp, sp, #8
   13ee8: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   13eec: e356000c     	cmp	r6, #12
   13ef0: 1afffff6     	bne	0x13ed0 <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #-0x28
   13ef4: e3540001     	cmp	r4, #1
   13ef8: d5973000     	ldrle	r3, [r7]
   13efc: d3e02000     	mvnle	r2, #0
   13f00: d5832000     	strle	r2, [r3]
   13f04: eafffff0     	b	0x13ecc <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x40
   13f08: e1a00008     	mov	r0, r8
   13f0c: e1a01006     	mov	r1, r6
   13f10: e1a03007     	mov	r3, r7
   13f14: e1a02004     	mov	r2, r4
   13f18: ebffff6e     	bl	0x13cd8 <_ZN15IServiceManager18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv> @ imm = #-0x248
   13f1c: eaffffea     	b	0x13ecc <_ZN15IServiceManager11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x58
   13f20: ebffe474     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6e30
   13f24: 000047dc     	ldrdeq	r4, r5, [r0], -r12
   13f28: 0000028c     	andeq	r0, r0, r12, lsl #5

00013f2c <_ZN15IServiceManagerD2Ev>:
   13f2c: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x13f84 <_ZN15IServiceManagerD2Ev+0x58>
   13f30: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x13f88 <_ZN15IServiceManagerD2Ev+0x5c>
   13f34: e08f3003     	add	r3, pc, r3
   13f38: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x13f8c <_ZN15IServiceManagerD2Ev+0x60>
   13f3c: e92d4030     	push	{r4, r5, lr}
   13f40: e24dd00c     	sub	sp, sp, #12
   13f44: e7934001     	ldr	r4, [r3, r1]
   13f48: e1a05000     	mov	r5, r0
   13f4c: e594c000     	ldr	r12, [r4]
   13f50: e58dc004     	str	r12, [sp, #0x4]
   13f54: e793e002     	ldr	lr, [r3, r2]
   13f58: e28e3008     	add	r3, lr, #8
   13f5c: e5803000     	str	r3, [r0]
   13f60: ebffe52a     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x6b58
   13f64: e1a00005     	mov	r0, r5
   13f68: e59d5004     	ldr	r5, [sp, #0x4]
   13f6c: e5941000     	ldr	r1, [r4]
   13f70: e1550001     	cmp	r5, r1
   13f74: 1a000001     	bne	0x13f80 <_ZN15IServiceManagerD2Ev+0x54> @ imm = #0x4
   13f78: e28dd00c     	add	sp, sp, #12
   13f7c: e8bd8030     	pop	{r4, r5, pc}
   13f80: ebffe45c     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6e90
   13f84: 00004734     	andeq	r4, r0, r4, lsr r7
   13f88: 0000028c     	andeq	r0, r0, r12, lsl #5
   13f8c: 00000250     	andeq	r0, r0, r0, asr r2

00013f90 <_ZN15IServiceManagerD0Ev>:
   13f90: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x13ff0 <_ZN15IServiceManagerD0Ev+0x60>
   13f94: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x13ff4 <_ZN15IServiceManagerD0Ev+0x64>
   13f98: e08f3003     	add	r3, pc, r3
   13f9c: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x13ff8 <_ZN15IServiceManagerD0Ev+0x68>
   13fa0: e92d4030     	push	{r4, r5, lr}
   13fa4: e24dd00c     	sub	sp, sp, #12
   13fa8: e7935001     	ldr	r5, [r3, r1]
   13fac: e1a04000     	mov	r4, r0
   13fb0: e595c000     	ldr	r12, [r5]
   13fb4: e58dc004     	str	r12, [sp, #0x4]
   13fb8: e793e002     	ldr	lr, [r3, r2]
   13fbc: e28e3008     	add	r3, lr, #8
   13fc0: e5803000     	str	r3, [r0]
   13fc4: ebffe511     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x6bbc
   13fc8: e1a00004     	mov	r0, r4
   13fcc: ebffe46d     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x6e4c
   13fd0: e1a00004     	mov	r0, r4
   13fd4: e59d4004     	ldr	r4, [sp, #0x4]
   13fd8: e5951000     	ldr	r1, [r5]
   13fdc: e1540001     	cmp	r4, r1
   13fe0: 1a000001     	bne	0x13fec <_ZN15IServiceManagerD0Ev+0x5c> @ imm = #0x4
   13fe4: e28dd00c     	add	sp, sp, #12
   13fe8: e8bd8030     	pop	{r4, r5, pc}
   13fec: ebffe441     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6efc
   13ff0: 000046d0     	ldrdeq	r4, r5, [r0], -r0
   13ff4: 0000028c     	andeq	r0, r0, r12, lsl #5
   13ff8: 00000250     	andeq	r0, r0, r0, asr r2

00013ffc <_ZNK13IServiceWatch10metaObjectEv>:
   13ffc: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x1406c <_ZNK13IServiceWatch10metaObjectEv+0x70>
   14000: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x14070 <_ZNK13IServiceWatch10metaObjectEv+0x74>
   14004: e08f3003     	add	r3, pc, r3
   14008: e5900004     	ldr	r0, [r0, #0x4]
   1400c: e52de004     	str	lr, [sp, #-0x4]!
   14010: e24dd00c     	sub	sp, sp, #12
   14014: e7932002     	ldr	r2, [r3, r2]
   14018: e590c018     	ldr	r12, [r0, #0x18]
   1401c: e5921000     	ldr	r1, [r2]
   14020: e35c0000     	cmp	r12, #0
   14024: e58d1004     	str	r1, [sp, #0x4]
   14028: 0a000006     	beq	0x14048 <_ZNK13IServiceWatch10metaObjectEv+0x4c> @ imm = #0x18
   1402c: e59de004     	ldr	lr, [sp, #0x4]
   14030: e5923000     	ldr	r3, [r2]
   14034: e15e0003     	cmp	lr, r3
   14038: 1a00000a     	bne	0x14068 <_ZNK13IServiceWatch10metaObjectEv+0x6c> @ imm = #0x28
   1403c: e28dd00c     	add	sp, sp, #12
   14040: e49de004     	ldr	lr, [sp], #4
   14044: eaffe49d     	b	0xd2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x6d8c
   14048: e59dc004     	ldr	r12, [sp, #0x4]
   1404c: e5922000     	ldr	r2, [r2]
   14050: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x14074 <_ZNK13IServiceWatch10metaObjectEv+0x78>
   14054: e15c0002     	cmp	r12, r2
   14058: e7930000     	ldr	r0, [r3, r0]
   1405c: 1a000001     	bne	0x14068 <_ZNK13IServiceWatch10metaObjectEv+0x6c> @ imm = #0x4
   14060: e28dd00c     	add	sp, sp, #12
   14064: e49df004     	ldr	pc, [sp], #4
   14068: ebffe422     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6f78
   1406c: 00004664     	andeq	r4, r0, r4, ror #12
   14070: 0000028c     	andeq	r0, r0, r12, lsl #5
   14074: 0000026c     	andeq	r0, r0, r12, ror #4

00014078 <_ZN13IServiceWatch14serviceStartedEv>:
   14078: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x140c8 <_ZN13IServiceWatch14serviceStartedEv+0x50>
   1407c: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x140cc <_ZN13IServiceWatch14serviceStartedEv+0x54>
   14080: e08f1001     	add	r1, pc, r1
   14084: e52de004     	str	lr, [sp, #-0x4]!
   14088: e24dd00c     	sub	sp, sp, #12
   1408c: e791c003     	ldr	r12, [r1, r3]
   14090: e59c2000     	ldr	r2, [r12]
   14094: e58d2004     	str	r2, [sp, #0x4]
   14098: e59de004     	ldr	lr, [sp, #0x4]
   1409c: e59c3000     	ldr	r3, [r12]
   140a0: e15e0003     	cmp	lr, r3
   140a4: 1a000006     	bne	0x140c4 <_ZN13IServiceWatch14serviceStartedEv+0x4c> @ imm = #0x18
   140a8: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x140d0 <_ZN13IServiceWatch14serviceStartedEv+0x58>
   140ac: e3a02000     	mov	r2, #0
   140b0: e1a03002     	mov	r3, r2
   140b4: e791100c     	ldr	r1, [r1, r12]
   140b8: e28dd00c     	add	sp, sp, #12
   140bc: e49de004     	ldr	lr, [sp], #4
   140c0: eaffe463     	b	0xd254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x6e74
   140c4: ebffe40b     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x6fd4
   140c8: 000045e8     	andeq	r4, r0, r8, ror #11
   140cc: 0000028c     	andeq	r0, r0, r12, lsl #5
   140d0: 0000026c     	andeq	r0, r0, r12, ror #4

000140d4 <_ZN13IServiceWatch14serviceStoppedEv>:
   140d4: e59f1048     	ldr	r1, [pc, #0x48]         @ 0x14124 <_ZN13IServiceWatch14serviceStoppedEv+0x50>
   140d8: e59f3048     	ldr	r3, [pc, #0x48]         @ 0x14128 <_ZN13IServiceWatch14serviceStoppedEv+0x54>
   140dc: e08f1001     	add	r1, pc, r1
   140e0: e52de004     	str	lr, [sp, #-0x4]!
   140e4: e24dd00c     	sub	sp, sp, #12
   140e8: e791c003     	ldr	r12, [r1, r3]
   140ec: e59c2000     	ldr	r2, [r12]
   140f0: e58d2004     	str	r2, [sp, #0x4]
   140f4: e59de004     	ldr	lr, [sp, #0x4]
   140f8: e59c3000     	ldr	r3, [r12]
   140fc: e15e0003     	cmp	lr, r3
   14100: 1a000006     	bne	0x14120 <_ZN13IServiceWatch14serviceStoppedEv+0x4c> @ imm = #0x18
   14104: e59fc020     	ldr	r12, [pc, #0x20]        @ 0x1412c <_ZN13IServiceWatch14serviceStoppedEv+0x58>
   14108: e3a02001     	mov	r2, #1
   1410c: e3a03000     	mov	r3, #0
   14110: e791100c     	ldr	r1, [r1, r12]
   14114: e28dd00c     	add	sp, sp, #12
   14118: e49de004     	ldr	lr, [sp], #4
   1411c: eaffe44c     	b	0xd254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x6ed0
   14120: ebffe3f4     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7030
   14124: 0000458c     	andeq	r4, r0, r12, lsl #11
   14128: 0000028c     	andeq	r0, r0, r12, lsl #5
   1412c: 0000026c     	andeq	r0, r0, r12, ror #4

00014130 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv>:
   14130: e59fc0e4     	ldr	r12, [pc, #0xe4]        @ 0x1421c <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xec>
   14134: e3510000     	cmp	r1, #0
   14138: e92d4030     	push	{r4, r5, lr}
   1413c: e08fc00c     	add	r12, pc, r12
   14140: e59f40d8     	ldr	r4, [pc, #0xd8]         @ 0x14220 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf0>
   14144: e24dd00c     	sub	sp, sp, #12
   14148: e79c4004     	ldr	r4, [r12, r4]
   1414c: e5945000     	ldr	r5, [r4]
   14150: e58d5004     	str	r5, [sp, #0x4]
   14154: 1a00000a     	bne	0x14184 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x54> @ imm = #0x28
   14158: e3520000     	cmp	r2, #0
   1415c: 0a000020     	beq	0x141e4 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb4> @ imm = #0x80
   14160: e3520001     	cmp	r2, #1
   14164: 1a000008     	bne	0x1418c <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #0x20
   14168: e59de004     	ldr	lr, [sp, #0x4]
   1416c: e5945000     	ldr	r5, [r4]
   14170: e15e0005     	cmp	lr, r5
   14174: 1a000027     	bne	0x14218 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xe8> @ imm = #0x9c
   14178: e28dd00c     	add	sp, sp, #12
   1417c: e8bd4030     	pop	{r4, r5, lr}
   14180: eaffffd3     	b	0x140d4 <_ZN13IServiceWatch14serviceStoppedEv> @ imm = #-0xb4
   14184: e351000a     	cmp	r1, #10
   14188: 0a000005     	beq	0x141a4 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x74> @ imm = #0x14
   1418c: e59d0004     	ldr	r0, [sp, #0x4]
   14190: e5944000     	ldr	r4, [r4]
   14194: e1500004     	cmp	r0, r4
   14198: 1a00001e     	bne	0x14218 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xe8> @ imm = #0x78
   1419c: e28dd00c     	add	sp, sp, #12
   141a0: e8bd8030     	pop	{r4, r5, pc}
   141a4: e5932004     	ldr	r2, [r3, #0x4]
   141a8: e59f1074     	ldr	r1, [pc, #0x74]         @ 0x14224 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf4>
   141ac: e5930000     	ldr	r0, [r3]
   141b0: e5923000     	ldr	r3, [r2]
   141b4: e79c5001     	ldr	r5, [r12, r1]
   141b8: e1530005     	cmp	r3, r5
   141bc: 0a00000f     	beq	0x14200 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xd0> @ imm = #0x3c
   141c0: e59f1060     	ldr	r1, [pc, #0x60]         @ 0x14228 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf8>
   141c4: e79cc001     	ldr	r12, [r12, r1]
   141c8: e153000c     	cmp	r3, r12
   141cc: 1affffee     	bne	0x1418c <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #-0x48
   141d0: e5922004     	ldr	r2, [r2, #0x4]
   141d4: e3520000     	cmp	r2, #0
   141d8: 03a02001     	moveq	r2, #1
   141dc: 05802000     	streq	r2, [r0]
   141e0: eaffffe9     	b	0x1418c <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #-0x5c
   141e4: e59d1004     	ldr	r1, [sp, #0x4]
   141e8: e5943000     	ldr	r3, [r4]
   141ec: e1510003     	cmp	r1, r3
   141f0: 1a000008     	bne	0x14218 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xe8> @ imm = #0x20
   141f4: e28dd00c     	add	sp, sp, #12
   141f8: e8bd4030     	pop	{r4, r5, lr}
   141fc: eaffff9d     	b	0x14078 <_ZN13IServiceWatch14serviceStartedEv> @ imm = #-0x18c
   14200: e5923004     	ldr	r3, [r2, #0x4]
   14204: e3530000     	cmp	r3, #0
   14208: 1affffdf     	bne	0x1418c <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #-0x84
   1420c: e5803000     	str	r3, [r0]
   14210: e5923000     	ldr	r3, [r2]
   14214: eaffffe9     	b	0x141c0 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x90> @ imm = #-0x5c
   14218: ebffe3b6     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7128
   1421c: 0000452c     	andeq	r4, r0, r12, lsr #10
   14220: 0000028c     	andeq	r0, r0, r12, lsl #5
   14224: 0000022c     	andeq	r0, r0, r12, lsr #4
   14228: 0000019c     	muleq	r0, r12, r1

0001422c <_ZN13IServiceWatch11qt_metacastEPKc>:
   1422c: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x142c0 <_ZN13IServiceWatch11qt_metacastEPKc+0x94>
   14230: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x142c4 <_ZN13IServiceWatch11qt_metacastEPKc+0x98>
   14234: e08f3003     	add	r3, pc, r3
   14238: e92d4070     	push	{r4, r5, r6, lr}
   1423c: e1a06000     	mov	r6, r0
   14240: e7934002     	ldr	r4, [r3, r2]
   14244: e24dd008     	sub	sp, sp, #8
   14248: e2515000     	subs	r5, r1, #0
   1424c: e5940000     	ldr	r0, [r4]
   14250: e58d0004     	str	r0, [sp, #0x4]
   14254: 0a000016     	beq	0x142b4 <_ZN13IServiceWatch11qt_metacastEPKc+0x88> @ imm = #0x58
   14258: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x142c8 <_ZN13IServiceWatch11qt_metacastEPKc+0x9c>
   1425c: e1a00005     	mov	r0, r5
   14260: e08fc001     	add	r12, pc, r1
   14264: e28c1040     	add	r1, r12, #64
   14268: ebffe480     	bl	0xd470 <strcmp@plt>     @ imm = #-0x6e00
   1426c: e3500000     	cmp	r0, #0
   14270: 01a00006     	moveq	r0, r6
   14274: 1a000005     	bne	0x14290 <_ZN13IServiceWatch11qt_metacastEPKc+0x64> @ imm = #0x14
   14278: e59d5004     	ldr	r5, [sp, #0x4]
   1427c: e5942000     	ldr	r2, [r4]
   14280: e1550002     	cmp	r5, r2
   14284: 1a00000c     	bne	0x142bc <_ZN13IServiceWatch11qt_metacastEPKc+0x90> @ imm = #0x30
   14288: e28dd008     	add	sp, sp, #8
   1428c: e8bd8070     	pop	{r4, r5, r6, pc}
   14290: e59de004     	ldr	lr, [sp, #0x4]
   14294: e5943000     	ldr	r3, [r4]
   14298: e15e0003     	cmp	lr, r3
   1429c: 1a000006     	bne	0x142bc <_ZN13IServiceWatch11qt_metacastEPKc+0x90> @ imm = #0x18
   142a0: e1a00006     	mov	r0, r6
   142a4: e1a01005     	mov	r1, r5
   142a8: e28dd008     	add	sp, sp, #8
   142ac: e8bd4070     	pop	{r4, r5, r6, lr}
   142b0: eaffe468     	b	0xd458 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x6e60
   142b4: e1a00005     	mov	r0, r5
   142b8: eaffffee     	b	0x14278 <_ZN13IServiceWatch11qt_metacastEPKc+0x4c> @ imm = #-0x48
   142bc: ebffe38d     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x71cc
   142c0: 00004434     	andeq	r4, r0, r4, lsr r4
   142c4: 0000028c     	andeq	r0, r0, r12, lsl #5
   142c8: 00002a2c     	andeq	r2, r0, r12, lsr #20

000142cc <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv>:
   142cc: e59fc098     	ldr	r12, [pc, #0x98]        @ 0x1436c <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0xa0>
   142d0: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   142d4: e08fc00c     	add	r12, pc, r12
   142d8: e59fe090     	ldr	lr, [pc, #0x90]         @ 0x14370 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0xa4>
   142dc: e24dd008     	sub	sp, sp, #8
   142e0: e1a08000     	mov	r8, r0
   142e4: e1a06001     	mov	r6, r1
   142e8: e1a07003     	mov	r7, r3
   142ec: e79c500e     	ldr	r5, [r12, lr]
   142f0: e5954000     	ldr	r4, [r5]
   142f4: e58d4004     	str	r4, [sp, #0x4]
   142f8: ebffe47d     	bl	0xd4f4 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x6e0c
   142fc: e2504000     	subs	r4, r0, #0
   14300: ba000004     	blt	0x14318 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #0x10
   14304: e3560000     	cmp	r6, #0
   14308: 1a000009     	bne	0x14334 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x68> @ imm = #0x24
   1430c: e3540001     	cmp	r4, #1
   14310: da00000e     	ble	0x14350 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x84> @ imm = #0x38
   14314: e2444002     	sub	r4, r4, #2
   14318: e59d2004     	ldr	r2, [sp, #0x4]
   1431c: e1a00004     	mov	r0, r4
   14320: e5953000     	ldr	r3, [r5]
   14324: e1520003     	cmp	r2, r3
   14328: 1a00000e     	bne	0x14368 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x9c> @ imm = #0x38
   1432c: e28dd008     	add	sp, sp, #8
   14330: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   14334: e356000c     	cmp	r6, #12
   14338: 1afffff6     	bne	0x14318 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #-0x28
   1433c: e3540001     	cmp	r4, #1
   14340: d5973000     	ldrle	r3, [r7]
   14344: d3e02000     	mvnle	r2, #0
   14348: d5832000     	strle	r2, [r3]
   1434c: eafffff0     	b	0x14314 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x40
   14350: e1a00008     	mov	r0, r8
   14354: e1a01006     	mov	r1, r6
   14358: e1a03007     	mov	r3, r7
   1435c: e1a02004     	mov	r2, r4
   14360: ebffff72     	bl	0x14130 <_ZN13IServiceWatch18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv> @ imm = #-0x238
   14364: eaffffea     	b	0x14314 <_ZN13IServiceWatch11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x58
   14368: ebffe362     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7278
   1436c: 00004394     	muleq	r0, r4, r3
   14370: 0000028c     	andeq	r0, r0, r12, lsl #5

00014374 <_ZN13IServiceWatchD2Ev>:
   14374: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x143cc <_ZN13IServiceWatchD2Ev+0x58>
   14378: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x143d0 <_ZN13IServiceWatchD2Ev+0x5c>
   1437c: e08f3003     	add	r3, pc, r3
   14380: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x143d4 <_ZN13IServiceWatchD2Ev+0x60>
   14384: e92d4030     	push	{r4, r5, lr}
   14388: e24dd00c     	sub	sp, sp, #12
   1438c: e7934001     	ldr	r4, [r3, r1]
   14390: e1a05000     	mov	r5, r0
   14394: e594c000     	ldr	r12, [r4]
   14398: e58dc004     	str	r12, [sp, #0x4]
   1439c: e793e002     	ldr	lr, [r3, r2]
   143a0: e28e3008     	add	r3, lr, #8
   143a4: e5803000     	str	r3, [r0]
   143a8: ebffe418     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x6fa0
   143ac: e1a00005     	mov	r0, r5
   143b0: e59d5004     	ldr	r5, [sp, #0x4]
   143b4: e5941000     	ldr	r1, [r4]
   143b8: e1550001     	cmp	r5, r1
   143bc: 1a000001     	bne	0x143c8 <_ZN13IServiceWatchD2Ev+0x54> @ imm = #0x4
   143c0: e28dd00c     	add	sp, sp, #12
   143c4: e8bd8030     	pop	{r4, r5, pc}
   143c8: ebffe34a     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x72d8
   143cc: 000042ec     	andeq	r4, r0, r12, ror #5
   143d0: 0000028c     	andeq	r0, r0, r12, lsl #5
   143d4: 0000029c     	muleq	r0, r12, r2

000143d8 <_ZN13IServiceWatchD0Ev>:
   143d8: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x14438 <_ZN13IServiceWatchD0Ev+0x60>
   143dc: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x1443c <_ZN13IServiceWatchD0Ev+0x64>
   143e0: e08f3003     	add	r3, pc, r3
   143e4: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x14440 <_ZN13IServiceWatchD0Ev+0x68>
   143e8: e92d4030     	push	{r4, r5, lr}
   143ec: e24dd00c     	sub	sp, sp, #12
   143f0: e7935001     	ldr	r5, [r3, r1]
   143f4: e1a04000     	mov	r4, r0
   143f8: e595c000     	ldr	r12, [r5]
   143fc: e58dc004     	str	r12, [sp, #0x4]
   14400: e793e002     	ldr	lr, [r3, r2]
   14404: e28e3008     	add	r3, lr, #8
   14408: e5803000     	str	r3, [r0]
   1440c: ebffe3ff     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x7004
   14410: e1a00004     	mov	r0, r4
   14414: ebffe35b     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x7294
   14418: e1a00004     	mov	r0, r4
   1441c: e59d4004     	ldr	r4, [sp, #0x4]
   14420: e5951000     	ldr	r1, [r5]
   14424: e1540001     	cmp	r4, r1
   14428: 1a000001     	bne	0x14434 <_ZN13IServiceWatchD0Ev+0x5c> @ imm = #0x4
   1442c: e28dd00c     	add	sp, sp, #12
   14430: e8bd8030     	pop	{r4, r5, pc}
   14434: ebffe32f     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7344
   14438: 00004288     	andeq	r4, r0, r8, lsl #5
   1443c: 0000028c     	andeq	r0, r0, r12, lsl #5
   14440: 0000029c     	muleq	r0, r12, r2

00014444 <_ZNK21IResourcesResetClient10metaObjectEv>:
   14444: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x144b4 <_ZNK21IResourcesResetClient10metaObjectEv+0x70>
   14448: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x144b8 <_ZNK21IResourcesResetClient10metaObjectEv+0x74>
   1444c: e08f3003     	add	r3, pc, r3
   14450: e5900004     	ldr	r0, [r0, #0x4]
   14454: e52de004     	str	lr, [sp, #-0x4]!
   14458: e24dd00c     	sub	sp, sp, #12
   1445c: e7932002     	ldr	r2, [r3, r2]
   14460: e590c018     	ldr	r12, [r0, #0x18]
   14464: e5921000     	ldr	r1, [r2]
   14468: e35c0000     	cmp	r12, #0
   1446c: e58d1004     	str	r1, [sp, #0x4]
   14470: 0a000006     	beq	0x14490 <_ZNK21IResourcesResetClient10metaObjectEv+0x4c> @ imm = #0x18
   14474: e59de004     	ldr	lr, [sp, #0x4]
   14478: e5923000     	ldr	r3, [r2]
   1447c: e15e0003     	cmp	lr, r3
   14480: 1a00000a     	bne	0x144b0 <_ZNK21IResourcesResetClient10metaObjectEv+0x6c> @ imm = #0x28
   14484: e28dd00c     	add	sp, sp, #12
   14488: e49de004     	ldr	lr, [sp], #4
   1448c: eaffe38b     	b	0xd2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x71d4
   14490: e59dc004     	ldr	r12, [sp, #0x4]
   14494: e5922000     	ldr	r2, [r2]
   14498: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x144bc <_ZNK21IResourcesResetClient10metaObjectEv+0x78>
   1449c: e15c0002     	cmp	r12, r2
   144a0: e7930000     	ldr	r0, [r3, r0]
   144a4: 1a000001     	bne	0x144b0 <_ZNK21IResourcesResetClient10metaObjectEv+0x6c> @ imm = #0x4
   144a8: e28dd00c     	add	sp, sp, #12
   144ac: e49df004     	ldr	pc, [sp], #4
   144b0: ebffe310     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x73c0
   144b4: 0000421c     	andeq	r4, r0, r12, lsl r2
   144b8: 0000028c     	andeq	r0, r0, r12, lsl #5
   144bc: 000001fc     	strdeq	r0, r1, [r0], -r12

000144c0 <_ZN21IResourcesResetClient14resetRequestedEN22NResourcesResetManager11EResetTypesE7QString>:
   144c0: e92d4030     	push	{r4, r5, lr}
   144c4: e24dd01c     	sub	sp, sp, #28
   144c8: e59f405c     	ldr	r4, [pc, #0x5c]         @ 0x1452c <_ZN21IResourcesResetClient14resetRequestedEN22NResourcesResetManager11EResetTypesE7QString+0x6c>
   144cc: e3a0c000     	mov	r12, #0
   144d0: e59fe058     	ldr	lr, [pc, #0x58]         @ 0x14530 <_ZN21IResourcesResetClient14resetRequestedEN22NResourcesResetManager11EResetTypesE7QString+0x70>
   144d4: e28d3008     	add	r3, sp, #8
   144d8: e08f4004     	add	r4, pc, r4
   144dc: e58d1004     	str	r1, [sp, #0x4]
   144e0: e59f504c     	ldr	r5, [pc, #0x4c]         @ 0x14534 <_ZN21IResourcesResetClient14resetRequestedEN22NResourcesResetManager11EResetTypesE7QString+0x74>
   144e4: e1a01004     	mov	r1, r4
   144e8: e794400e     	ldr	r4, [r4, lr]
   144ec: e58d2010     	str	r2, [sp, #0x10]
   144f0: e1a0200c     	mov	r2, r12
   144f4: e58dc008     	str	r12, [sp, #0x8]
   144f8: e28de004     	add	lr, sp, #4
   144fc: e594c000     	ldr	r12, [r4]
   14500: e58de00c     	str	lr, [sp, #0xc]
   14504: e58dc014     	str	r12, [sp, #0x14]
   14508: e7911005     	ldr	r1, [r1, r5]
   1450c: ebffe350     	bl	0xd254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x72c0
   14510: e59d2014     	ldr	r2, [sp, #0x14]
   14514: e5943000     	ldr	r3, [r4]
   14518: e1520003     	cmp	r2, r3
   1451c: 1a000001     	bne	0x14528 <_ZN21IResourcesResetClient14resetRequestedEN22NResourcesResetManager11EResetTypesE7QString+0x68> @ imm = #0x4
   14520: e28dd01c     	add	sp, sp, #28
   14524: e8bd8030     	pop	{r4, r5, pc}
   14528: ebffe2f2     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7438
   1452c: 00004190     	muleq	r0, r0, r1
   14530: 0000028c     	andeq	r0, r0, r12, lsl #5
   14534: 000001fc     	strdeq	r0, r1, [r0], -r12

00014538 <_ZN21IResourcesResetClient13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE>:
   14538: e92d4030     	push	{r4, r5, lr}
   1453c: e24dd01c     	sub	sp, sp, #28
   14540: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x145a0 <_ZN21IResourcesResetClient13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE+0x68>
   14544: e3a0c000     	mov	r12, #0
   14548: e59fe054     	ldr	lr, [pc, #0x54]         @ 0x145a4 <_ZN21IResourcesResetClient13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE+0x6c>
   1454c: e3a02001     	mov	r2, #1
   14550: e08f4004     	add	r4, pc, r4
   14554: e58d1004     	str	r1, [sp, #0x4]
   14558: e59f5048     	ldr	r5, [pc, #0x48]         @ 0x145a8 <_ZN21IResourcesResetClient13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE+0x70>
   1455c: e28d300c     	add	r3, sp, #12
   14560: e1a01004     	mov	r1, r4
   14564: e794400e     	ldr	r4, [r4, lr]
   14568: e58dc00c     	str	r12, [sp, #0xc]
   1456c: e28dc004     	add	r12, sp, #4
   14570: e58dc010     	str	r12, [sp, #0x10]
   14574: e594e000     	ldr	lr, [r4]
   14578: e58de014     	str	lr, [sp, #0x14]
   1457c: e7911005     	ldr	r1, [r1, r5]
   14580: ebffe333     	bl	0xd254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x7334
   14584: e59d2014     	ldr	r2, [sp, #0x14]
   14588: e5943000     	ldr	r3, [r4]
   1458c: e1520003     	cmp	r2, r3
   14590: 1a000001     	bne	0x1459c <_ZN21IResourcesResetClient13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE+0x64> @ imm = #0x4
   14594: e28dd01c     	add	sp, sp, #28
   14598: e8bd8030     	pop	{r4, r5, pc}
   1459c: ebffe2d5     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x74ac
   145a0: 00004118     	andeq	r4, r0, r8, lsl r1
   145a4: 0000028c     	andeq	r0, r0, r12, lsl #5
   145a8: 000001fc     	strdeq	r0, r1, [r0], -r12

000145ac <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv>:
   145ac: e59fc1b8     	ldr	r12, [pc, #0x1b8]       @ 0x1476c <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1c0>
   145b0: e3510000     	cmp	r1, #0
   145b4: e92d4070     	push	{r4, r5, r6, lr}
   145b8: e08fc00c     	add	r12, pc, r12
   145bc: e59f41ac     	ldr	r4, [pc, #0x1ac]        @ 0x14770 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1c4>
   145c0: e24dd008     	sub	sp, sp, #8
   145c4: e1a06000     	mov	r6, r0
   145c8: e79c4004     	ldr	r4, [r12, r4]
   145cc: e5945000     	ldr	r5, [r4]
   145d0: e58d5004     	str	r5, [sp, #0x4]
   145d4: 1a00000b     	bne	0x14608 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x5c> @ imm = #0x2c
   145d8: e3520001     	cmp	r2, #1
   145dc: 0a00001c     	beq	0x14654 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa8> @ imm = #0x70
   145e0: e3520002     	cmp	r2, #2
   145e4: 0a000037     	beq	0x146c8 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x11c> @ imm = #0xdc
   145e8: e3520000     	cmp	r2, #0
   145ec: 0a00001c     	beq	0x14664 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xb8> @ imm = #0x70
   145f0: e59d0004     	ldr	r0, [sp, #0x4]
   145f4: e5941000     	ldr	r1, [r4]
   145f8: e1500001     	cmp	r0, r1
   145fc: 1a000046     	bne	0x1471c <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x170> @ imm = #0x118
   14600: e28dd008     	add	sp, sp, #8
   14604: e8bd8070     	pop	{r4, r5, r6, pc}
   14608: e351000a     	cmp	r1, #10
   1460c: 1afffff7     	bne	0x145f0 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x44> @ imm = #-0x24
   14610: e5932004     	ldr	r2, [r3, #0x4]
   14614: e59f0158     	ldr	r0, [pc, #0x158]        @ 0x14774 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1c8>
   14618: e5936000     	ldr	r6, [r3]
   1461c: e5921000     	ldr	r1, [r2]
   14620: e79c5000     	ldr	r5, [r12, r0]
   14624: e1510005     	cmp	r1, r5
   14628: 0a000037     	beq	0x1470c <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x160> @ imm = #0xdc
   1462c: e59f3144     	ldr	r3, [pc, #0x144]        @ 0x14778 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1cc>
   14630: e5921000     	ldr	r1, [r2]
   14634: e79cc003     	ldr	r12, [r12, r3]
   14638: e151000c     	cmp	r1, r12
   1463c: 1affffeb     	bne	0x145f0 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x44> @ imm = #-0x54
   14640: e5922004     	ldr	r2, [r2, #0x4]
   14644: e3520000     	cmp	r2, #0
   14648: 03a02001     	moveq	r2, #1
   1464c: 05862000     	streq	r2, [r6]
   14650: eaffffe6     	b	0x145f0 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x44> @ imm = #-0x68
   14654: e5936004     	ldr	r6, [r3, #0x4]
   14658: e5961000     	ldr	r1, [r6]
   1465c: ebffffb5     	bl	0x14538 <_ZN21IResourcesResetClient13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE> @ imm = #-0x12c
   14660: eaffffe2     	b	0x145f0 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x44> @ imm = #-0x78
   14664: e593e008     	ldr	lr, [r3, #0x8]
   14668: e5935004     	ldr	r5, [r3, #0x4]
   1466c: e59e3000     	ldr	r3, [lr]
   14670: e5951000     	ldr	r1, [r5]
   14674: e5930000     	ldr	r0, [r3]
   14678: e58d3000     	str	r3, [sp]
   1467c: e280c001     	add	r12, r0, #1
   14680: e35c0001     	cmp	r12, #1
   14684: 9a000004     	bls	0x1469c <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf0> @ imm = #0x10
   14688: e1932f9f     	ldrex	r2, [r3]
   1468c: e2822001     	add	r2, r2, #1
   14690: e1830f92     	strex	r0, r2, [r3]
   14694: e3300000     	teq	r0, #0
   14698: 1afffffa     	bne	0x14688 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xdc> @ imm = #-0x18
   1469c: e1a00006     	mov	r0, r6
   146a0: e1a0200d     	mov	r2, sp
   146a4: ebffff85     	bl	0x144c0 <_ZN21IResourcesResetClient14resetRequestedEN22NResourcesResetManager11EResetTypesE7QString> @ imm = #-0x1ec
   146a8: e59d0000     	ldr	r0, [sp]
   146ac: e5906000     	ldr	r6, [r0]
   146b0: e3560000     	cmp	r6, #0
   146b4: 1a000009     	bne	0x146e0 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x134> @ imm = #0x24
   146b8: e3a01002     	mov	r1, #2
   146bc: e3a02004     	mov	r2, #4
   146c0: ebffe2d4     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x74b0
   146c4: eaffffc9     	b	0x145f0 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x44> @ imm = #-0xdc
   146c8: e593c004     	ldr	r12, [r3, #0x4]
   146cc: e5905000     	ldr	r5, [r0]
   146d0: e59c1000     	ldr	r1, [r12]
   146d4: e5953030     	ldr	r3, [r5, #0x30]
   146d8: e12fff33     	blx	r3
   146dc: eaffffc3     	b	0x145f0 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x44> @ imm = #-0xf4
   146e0: e3760001     	cmn	r6, #1
   146e4: 0affffc1     	beq	0x145f0 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x44> @ imm = #-0xfc
   146e8: e1901f9f     	ldrex	r1, [r0]
   146ec: e2411001     	sub	r1, r1, #1
   146f0: e1802f91     	strex	r2, r1, [r0]
   146f4: e3320000     	teq	r2, #0
   146f8: 1afffffa     	bne	0x146e8 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x13c> @ imm = #-0x18
   146fc: e3510000     	cmp	r1, #0
   14700: 1affffba     	bne	0x145f0 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x44> @ imm = #-0x118
   14704: e59d0000     	ldr	r0, [sp]
   14708: eaffffea     	b	0x146b8 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x10c> @ imm = #-0x58
   1470c: e5920004     	ldr	r0, [r2, #0x4]
   14710: e3500000     	cmp	r0, #0
   14714: 05860000     	streq	r0, [r6]
   14718: eaffffc3     	b	0x1462c <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x80> @ imm = #-0xf4
   1471c: ebffe275     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x762c
   14720: e59d4000     	ldr	r4, [sp]
   14724: e5942000     	ldr	r2, [r4]
   14728: e3520000     	cmp	r2, #0
   1472c: 1a000004     	bne	0x14744 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x198> @ imm = #0x10
   14730: e59d0000     	ldr	r0, [sp]
   14734: e3a01002     	mov	r1, #2
   14738: e3a02004     	mov	r2, #4
   1473c: ebffe2b5     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x752c
   14740: ebffe2cf     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x74c4
   14744: e3720001     	cmn	r2, #1
   14748: 0afffffc     	beq	0x14740 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x194> @ imm = #-0x10
   1474c: e194ef9f     	ldrex	lr, [r4]
   14750: e24ee001     	sub	lr, lr, #1
   14754: e1841f9e     	strex	r1, lr, [r4]
   14758: e3310000     	teq	r1, #0
   1475c: 1afffffa     	bne	0x1474c <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1a0> @ imm = #-0x18
   14760: e35e0000     	cmp	lr, #0
   14764: 1afffff5     	bne	0x14740 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x194> @ imm = #-0x2c
   14768: eafffff0     	b	0x14730 <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x184> @ imm = #-0x40
   1476c: 000040b0     	strheq	r4, [r0], -r0
   14770: 0000028c     	andeq	r0, r0, r12, lsl #5
   14774: 00000204     	andeq	r0, r0, r4, lsl #4
   14778: 000001b0     	strheq	r0, [r0], -r0

0001477c <_ZN21IResourcesResetClient11qt_metacastEPKc>:
   1477c: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x14810 <_ZN21IResourcesResetClient11qt_metacastEPKc+0x94>
   14780: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x14814 <_ZN21IResourcesResetClient11qt_metacastEPKc+0x98>
   14784: e08f3003     	add	r3, pc, r3
   14788: e92d4070     	push	{r4, r5, r6, lr}
   1478c: e1a06000     	mov	r6, r0
   14790: e7934002     	ldr	r4, [r3, r2]
   14794: e24dd008     	sub	sp, sp, #8
   14798: e2515000     	subs	r5, r1, #0
   1479c: e5940000     	ldr	r0, [r4]
   147a0: e58d0004     	str	r0, [sp, #0x4]
   147a4: 0a000016     	beq	0x14804 <_ZN21IResourcesResetClient11qt_metacastEPKc+0x88> @ imm = #0x58
   147a8: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x14818 <_ZN21IResourcesResetClient11qt_metacastEPKc+0x9c>
   147ac: e1a00005     	mov	r0, r5
   147b0: e08fc001     	add	r12, pc, r1
   147b4: e28c10c0     	add	r1, r12, #192
   147b8: ebffe32c     	bl	0xd470 <strcmp@plt>     @ imm = #-0x7350
   147bc: e3500000     	cmp	r0, #0
   147c0: 01a00006     	moveq	r0, r6
   147c4: 1a000005     	bne	0x147e0 <_ZN21IResourcesResetClient11qt_metacastEPKc+0x64> @ imm = #0x14
   147c8: e59d5004     	ldr	r5, [sp, #0x4]
   147cc: e5942000     	ldr	r2, [r4]
   147d0: e1550002     	cmp	r5, r2
   147d4: 1a00000c     	bne	0x1480c <_ZN21IResourcesResetClient11qt_metacastEPKc+0x90> @ imm = #0x30
   147d8: e28dd008     	add	sp, sp, #8
   147dc: e8bd8070     	pop	{r4, r5, r6, pc}
   147e0: e59de004     	ldr	lr, [sp, #0x4]
   147e4: e5943000     	ldr	r3, [r4]
   147e8: e15e0003     	cmp	lr, r3
   147ec: 1a000006     	bne	0x1480c <_ZN21IResourcesResetClient11qt_metacastEPKc+0x90> @ imm = #0x18
   147f0: e1a00006     	mov	r0, r6
   147f4: e1a01005     	mov	r1, r5
   147f8: e28dd008     	add	sp, sp, #8
   147fc: e8bd4070     	pop	{r4, r5, r6, lr}
   14800: eaffe314     	b	0xd458 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x73b0
   14804: e1a00005     	mov	r0, r5
   14808: eaffffee     	b	0x147c8 <_ZN21IResourcesResetClient11qt_metacastEPKc+0x4c> @ imm = #-0x48
   1480c: ebffe239     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x771c
   14810: 00003ee4     	andeq	r3, r0, r4, ror #29
   14814: 0000028c     	andeq	r0, r0, r12, lsl #5
   14818: 000025c8     	andeq	r2, r0, r8, asr #11

0001481c <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv>:
   1481c: e59fc098     	ldr	r12, [pc, #0x98]        @ 0x148bc <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv+0xa0>
   14820: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   14824: e08fc00c     	add	r12, pc, r12
   14828: e59fe090     	ldr	lr, [pc, #0x90]         @ 0x148c0 <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv+0xa4>
   1482c: e24dd008     	sub	sp, sp, #8
   14830: e1a08000     	mov	r8, r0
   14834: e1a06001     	mov	r6, r1
   14838: e1a07003     	mov	r7, r3
   1483c: e79c500e     	ldr	r5, [r12, lr]
   14840: e5954000     	ldr	r4, [r5]
   14844: e58d4004     	str	r4, [sp, #0x4]
   14848: ebffe329     	bl	0xd4f4 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x735c
   1484c: e2504000     	subs	r4, r0, #0
   14850: ba000004     	blt	0x14868 <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #0x10
   14854: e3560000     	cmp	r6, #0
   14858: 1a000009     	bne	0x14884 <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv+0x68> @ imm = #0x24
   1485c: e3540002     	cmp	r4, #2
   14860: da00000e     	ble	0x148a0 <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv+0x84> @ imm = #0x38
   14864: e2444003     	sub	r4, r4, #3
   14868: e59d2004     	ldr	r2, [sp, #0x4]
   1486c: e1a00004     	mov	r0, r4
   14870: e5953000     	ldr	r3, [r5]
   14874: e1520003     	cmp	r2, r3
   14878: 1a00000e     	bne	0x148b8 <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv+0x9c> @ imm = #0x38
   1487c: e28dd008     	add	sp, sp, #8
   14880: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   14884: e356000c     	cmp	r6, #12
   14888: 1afffff6     	bne	0x14868 <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #-0x28
   1488c: e3540002     	cmp	r4, #2
   14890: d5973000     	ldrle	r3, [r7]
   14894: d3e02000     	mvnle	r2, #0
   14898: d5832000     	strle	r2, [r3]
   1489c: eafffff0     	b	0x14864 <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x40
   148a0: e1a00008     	mov	r0, r8
   148a4: e1a01006     	mov	r1, r6
   148a8: e1a03007     	mov	r3, r7
   148ac: e1a02004     	mov	r2, r4
   148b0: ebffff3d     	bl	0x145ac <_ZN21IResourcesResetClient18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv> @ imm = #-0x30c
   148b4: eaffffea     	b	0x14864 <_ZN21IResourcesResetClient11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x58
   148b8: ebffe20e     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x77c8
   148bc: 00003e44     	andeq	r3, r0, r4, asr #28
   148c0: 0000028c     	andeq	r0, r0, r12, lsl #5

000148c4 <_ZN21IResourcesResetClientD2Ev>:
   148c4: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x1491c <_ZN21IResourcesResetClientD2Ev+0x58>
   148c8: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x14920 <_ZN21IResourcesResetClientD2Ev+0x5c>
   148cc: e08f3003     	add	r3, pc, r3
   148d0: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x14924 <_ZN21IResourcesResetClientD2Ev+0x60>
   148d4: e92d4030     	push	{r4, r5, lr}
   148d8: e24dd00c     	sub	sp, sp, #12
   148dc: e7934001     	ldr	r4, [r3, r1]
   148e0: e1a05000     	mov	r5, r0
   148e4: e594c000     	ldr	r12, [r4]
   148e8: e58dc004     	str	r12, [sp, #0x4]
   148ec: e793e002     	ldr	lr, [r3, r2]
   148f0: e28e3008     	add	r3, lr, #8
   148f4: e5803000     	str	r3, [r0]
   148f8: ebffe2c4     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x74f0
   148fc: e1a00005     	mov	r0, r5
   14900: e59d5004     	ldr	r5, [sp, #0x4]
   14904: e5941000     	ldr	r1, [r4]
   14908: e1550001     	cmp	r5, r1
   1490c: 1a000001     	bne	0x14918 <_ZN21IResourcesResetClientD2Ev+0x54> @ imm = #0x4
   14910: e28dd00c     	add	sp, sp, #12
   14914: e8bd8030     	pop	{r4, r5, pc}
   14918: ebffe1f6     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7828
   1491c: 00003d9c     	muleq	r0, r12, sp
   14920: 0000028c     	andeq	r0, r0, r12, lsl #5
   14924: 00000224     	andeq	r0, r0, r4, lsr #4

00014928 <_ZN21IResourcesResetClientD0Ev>:
   14928: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x14988 <_ZN21IResourcesResetClientD0Ev+0x60>
   1492c: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x1498c <_ZN21IResourcesResetClientD0Ev+0x64>
   14930: e08f3003     	add	r3, pc, r3
   14934: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x14990 <_ZN21IResourcesResetClientD0Ev+0x68>
   14938: e92d4030     	push	{r4, r5, lr}
   1493c: e24dd00c     	sub	sp, sp, #12
   14940: e7935001     	ldr	r5, [r3, r1]
   14944: e1a04000     	mov	r4, r0
   14948: e595c000     	ldr	r12, [r5]
   1494c: e58dc004     	str	r12, [sp, #0x4]
   14950: e793e002     	ldr	lr, [r3, r2]
   14954: e28e3008     	add	r3, lr, #8
   14958: e5803000     	str	r3, [r0]
   1495c: ebffe2ab     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x7554
   14960: e1a00004     	mov	r0, r4
   14964: ebffe207     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x77e4
   14968: e1a00004     	mov	r0, r4
   1496c: e59d4004     	ldr	r4, [sp, #0x4]
   14970: e5951000     	ldr	r1, [r5]
   14974: e1540001     	cmp	r4, r1
   14978: 1a000001     	bne	0x14984 <_ZN21IResourcesResetClientD0Ev+0x5c> @ imm = #0x4
   1497c: e28dd00c     	add	sp, sp, #12
   14980: e8bd8030     	pop	{r4, r5, pc}
   14984: ebffe1db     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7894
   14988: 00003d38     	andeq	r3, r0, r8, lsr sp
   1498c: 0000028c     	andeq	r0, r0, r12, lsl #5
   14990: 00000224     	andeq	r0, r0, r4, lsr #4

00014994 <_ZNK25IResourcesResetController10metaObjectEv>:
   14994: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x14a04 <_ZNK25IResourcesResetController10metaObjectEv+0x70>
   14998: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x14a08 <_ZNK25IResourcesResetController10metaObjectEv+0x74>
   1499c: e08f3003     	add	r3, pc, r3
   149a0: e5900004     	ldr	r0, [r0, #0x4]
   149a4: e52de004     	str	lr, [sp, #-0x4]!
   149a8: e24dd00c     	sub	sp, sp, #12
   149ac: e7932002     	ldr	r2, [r3, r2]
   149b0: e590c018     	ldr	r12, [r0, #0x18]
   149b4: e5921000     	ldr	r1, [r2]
   149b8: e35c0000     	cmp	r12, #0
   149bc: e58d1004     	str	r1, [sp, #0x4]
   149c0: 0a000006     	beq	0x149e0 <_ZNK25IResourcesResetController10metaObjectEv+0x4c> @ imm = #0x18
   149c4: e59de004     	ldr	lr, [sp, #0x4]
   149c8: e5923000     	ldr	r3, [r2]
   149cc: e15e0003     	cmp	lr, r3
   149d0: 1a00000a     	bne	0x14a00 <_ZNK25IResourcesResetController10metaObjectEv+0x6c> @ imm = #0x28
   149d4: e28dd00c     	add	sp, sp, #12
   149d8: e49de004     	ldr	lr, [sp], #4
   149dc: eaffe237     	b	0xd2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x7724
   149e0: e59dc004     	ldr	r12, [sp, #0x4]
   149e4: e5922000     	ldr	r2, [r2]
   149e8: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x14a0c <_ZNK25IResourcesResetController10metaObjectEv+0x78>
   149ec: e15c0002     	cmp	r12, r2
   149f0: e7930000     	ldr	r0, [r3, r0]
   149f4: 1a000001     	bne	0x14a00 <_ZNK25IResourcesResetController10metaObjectEv+0x6c> @ imm = #0x4
   149f8: e28dd00c     	add	sp, sp, #12
   149fc: e49df004     	ldr	pc, [sp], #4
   14a00: ebffe1bc     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7910
   14a04: 00003ccc     	andeq	r3, r0, r12, asr #25
   14a08: 0000028c     	andeq	r0, r0, r12, lsl #5
   14a0c: 00000244     	andeq	r0, r0, r4, asr #4

00014a10 <_ZN25IResourcesResetController11resetStatusEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE>:
   14a10: e92d4030     	push	{r4, r5, lr}
   14a14: e24dd01c     	sub	sp, sp, #28
   14a18: e59f4060     	ldr	r4, [pc, #0x60]         @ 0x14a80 <_ZN25IResourcesResetController11resetStatusEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE+0x70>
   14a1c: e3a0c000     	mov	r12, #0
   14a20: e59fe05c     	ldr	lr, [pc, #0x5c]         @ 0x14a84 <_ZN25IResourcesResetController11resetStatusEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE+0x74>
   14a24: e28d3008     	add	r3, sp, #8
   14a28: e08f5004     	add	r5, pc, r4
   14a2c: e58d1004     	str	r1, [sp, #0x4]
   14a30: e58d2000     	str	r2, [sp]
   14a34: e1a0200c     	mov	r2, r12
   14a38: e795400e     	ldr	r4, [r5, lr]
   14a3c: e1a01005     	mov	r1, r5
   14a40: e58dc008     	str	r12, [sp, #0x8]
   14a44: e28d5004     	add	r5, sp, #4
   14a48: e59fe038     	ldr	lr, [pc, #0x38]         @ 0x14a88 <_ZN25IResourcesResetController11resetStatusEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE+0x78>
   14a4c: e594c000     	ldr	r12, [r4]
   14a50: e58d500c     	str	r5, [sp, #0xc]
   14a54: e58dd010     	str	sp, [sp, #0x10]
   14a58: e58dc014     	str	r12, [sp, #0x14]
   14a5c: e791100e     	ldr	r1, [r1, lr]
   14a60: ebffe1fb     	bl	0xd254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x7814
   14a64: e59d2014     	ldr	r2, [sp, #0x14]
   14a68: e5943000     	ldr	r3, [r4]
   14a6c: e1520003     	cmp	r2, r3
   14a70: 1a000001     	bne	0x14a7c <_ZN25IResourcesResetController11resetStatusEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE+0x6c> @ imm = #0x4
   14a74: e28dd01c     	add	sp, sp, #28
   14a78: e8bd8030     	pop	{r4, r5, pc}
   14a7c: ebffe19d     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x798c
   14a80: 00003c40     	andeq	r3, r0, r0, asr #24
   14a84: 0000028c     	andeq	r0, r0, r12, lsl #5
   14a88: 00000244     	andeq	r0, r0, r4, asr #4

00014a8c <_ZN25IResourcesResetController13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE>:
   14a8c: e92d4030     	push	{r4, r5, lr}
   14a90: e24dd01c     	sub	sp, sp, #28
   14a94: e59f4058     	ldr	r4, [pc, #0x58]         @ 0x14af4 <_ZN25IResourcesResetController13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE+0x68>
   14a98: e3a0c000     	mov	r12, #0
   14a9c: e59fe054     	ldr	lr, [pc, #0x54]         @ 0x14af8 <_ZN25IResourcesResetController13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE+0x6c>
   14aa0: e3a02001     	mov	r2, #1
   14aa4: e08f4004     	add	r4, pc, r4
   14aa8: e58d1004     	str	r1, [sp, #0x4]
   14aac: e59f5048     	ldr	r5, [pc, #0x48]         @ 0x14afc <_ZN25IResourcesResetController13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE+0x70>
   14ab0: e28d300c     	add	r3, sp, #12
   14ab4: e1a01004     	mov	r1, r4
   14ab8: e794400e     	ldr	r4, [r4, lr]
   14abc: e58dc00c     	str	r12, [sp, #0xc]
   14ac0: e28dc004     	add	r12, sp, #4
   14ac4: e58dc010     	str	r12, [sp, #0x10]
   14ac8: e594e000     	ldr	lr, [r4]
   14acc: e58de014     	str	lr, [sp, #0x14]
   14ad0: e7911005     	ldr	r1, [r1, r5]
   14ad4: ebffe1de     	bl	0xd254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x7888
   14ad8: e59d2014     	ldr	r2, [sp, #0x14]
   14adc: e5943000     	ldr	r3, [r4]
   14ae0: e1520003     	cmp	r2, r3
   14ae4: 1a000001     	bne	0x14af0 <_ZN25IResourcesResetController13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE+0x64> @ imm = #0x4
   14ae8: e28dd01c     	add	sp, sp, #28
   14aec: e8bd8030     	pop	{r4, r5, pc}
   14af0: ebffe180     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7a00
   14af4: 00003bc4     	andeq	r3, r0, r4, asr #23
   14af8: 0000028c     	andeq	r0, r0, r12, lsl #5
   14afc: 00000244     	andeq	r0, r0, r4, asr #4

00014b00 <_ZN25IResourcesResetController16applicationResetEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE7QString>:
   14b00: e92d4030     	push	{r4, r5, lr}
   14b04: e24dd024     	sub	sp, sp, #36
   14b08: e59f4064     	ldr	r4, [pc, #0x64]         @ 0x14b74 <_ZN25IResourcesResetController16applicationResetEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE7QString+0x74>
   14b0c: e3a0c000     	mov	r12, #0
   14b10: e59fe060     	ldr	lr, [pc, #0x60]         @ 0x14b78 <_ZN25IResourcesResetController16applicationResetEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE7QString+0x78>
   14b14: e08f5004     	add	r5, pc, r4
   14b18: e58d1004     	str	r1, [sp, #0x4]
   14b1c: e58d2000     	str	r2, [sp]
   14b20: e3a02002     	mov	r2, #2
   14b24: e795400e     	ldr	r4, [r5, lr]
   14b28: e1a01005     	mov	r1, r5
   14b2c: e59fe048     	ldr	lr, [pc, #0x48]         @ 0x14b7c <_ZN25IResourcesResetController16applicationResetEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE7QString+0x7c>
   14b30: e58d3018     	str	r3, [sp, #0x18]
   14b34: e28d300c     	add	r3, sp, #12
   14b38: e5945000     	ldr	r5, [r4]
   14b3c: e58dc00c     	str	r12, [sp, #0xc]
   14b40: e28dc004     	add	r12, sp, #4
   14b44: e58dd014     	str	sp, [sp, #0x14]
   14b48: e58dc010     	str	r12, [sp, #0x10]
   14b4c: e58d501c     	str	r5, [sp, #0x1c]
   14b50: e791100e     	ldr	r1, [r1, lr]
   14b54: ebffe1be     	bl	0xd254 <_ZN11QMetaObject8activateEP7QObjectPKS_iPPv@plt> @ imm = #-0x7908
   14b58: e59d201c     	ldr	r2, [sp, #0x1c]
   14b5c: e5943000     	ldr	r3, [r4]
   14b60: e1520003     	cmp	r2, r3
   14b64: 1a000001     	bne	0x14b70 <_ZN25IResourcesResetController16applicationResetEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE7QString+0x70> @ imm = #0x4
   14b68: e28dd024     	add	sp, sp, #36
   14b6c: e8bd8030     	pop	{r4, r5, pc}
   14b70: ebffe160     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7a80
   14b74: 00003b54     	andeq	r3, r0, r4, asr r11
   14b78: 0000028c     	andeq	r0, r0, r12, lsl #5
   14b7c: 00000244     	andeq	r0, r0, r4, asr #4

00014b80 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv>:
   14b80: e59fc1f0     	ldr	r12, [pc, #0x1f0]       @ 0x14d78 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1f8>
   14b84: e3510000     	cmp	r1, #0
   14b88: e92d4030     	push	{r4, r5, lr}
   14b8c: e08fc00c     	add	r12, pc, r12
   14b90: e59f41e4     	ldr	r4, [pc, #0x1e4]        @ 0x14d7c <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1fc>
   14b94: e24dd00c     	sub	sp, sp, #12
   14b98: e79c4004     	ldr	r4, [r12, r4]
   14b9c: e5945000     	ldr	r5, [r4]
   14ba0: e58d5004     	str	r5, [sp, #0x4]
   14ba4: 1a000024     	bne	0x14c3c <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xbc> @ imm = #0x90
   14ba8: e3520003     	cmp	r2, #3
   14bac: 908ff102     	addls	pc, pc, r2, lsl #2
   14bb0: ea00001b     	b	0x14c24 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa4> @ imm = #0x6c
   14bb4: ea000037     	b	0x14c98 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x118> @ imm = #0xdc
   14bb8: ea00003b     	b	0x14cac <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x12c> @ imm = #0xec
   14bbc: ea00003e     	b	0x14cbc <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x13c> @ imm = #0xf8
   14bc0: eaffffff     	b	0x14bc4 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x44> @ imm = #-0x4
   14bc4: e9931002     	ldmib	r3, {r1, r12}
   14bc8: e590e000     	ldr	lr, [r0]
   14bcc: e59c5000     	ldr	r5, [r12]
   14bd0: e5911000     	ldr	r1, [r1]
   14bd4: e59e3030     	ldr	r3, [lr, #0x30]
   14bd8: e595c000     	ldr	r12, [r5]
   14bdc: e58d5000     	str	r5, [sp]
   14be0: e28c2001     	add	r2, r12, #1
   14be4: e3520001     	cmp	r2, #1
   14be8: 9a000004     	bls	0x14c00 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x80> @ imm = #0x10
   14bec: e1952f9f     	ldrex	r2, [r5]
   14bf0: e2822001     	add	r2, r2, #1
   14bf4: e185ef92     	strex	lr, r2, [r5]
   14bf8: e33e0000     	teq	lr, #0
   14bfc: 1afffffa     	bne	0x14bec <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x6c> @ imm = #-0x18
   14c00: e1a0200d     	mov	r2, sp
   14c04: e12fff33     	blx	r3
   14c08: e59d0000     	ldr	r0, [sp]
   14c0c: e5901000     	ldr	r1, [r0]
   14c10: e3510000     	cmp	r1, #0
   14c14: 1a00003c     	bne	0x14d0c <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x18c> @ imm = #0xf0
   14c18: e3a01002     	mov	r1, #2
   14c1c: e3a02004     	mov	r2, #4
   14c20: ebffe17c     	bl	0xd218 <_ZN10QArrayData10deallocateEPS_jj@plt> @ imm = #-0x7a10
   14c24: e59d0004     	ldr	r0, [sp, #0x4]
   14c28: e5944000     	ldr	r4, [r4]
   14c2c: e1500004     	cmp	r0, r4
   14c30: 1a00004b     	bne	0x14d64 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1e4> @ imm = #0x12c
   14c34: e28dd00c     	add	sp, sp, #12
   14c38: e8bd8030     	pop	{r4, r5, pc}
   14c3c: e351000a     	cmp	r1, #10
   14c40: 1afffff7     	bne	0x14c24 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa4> @ imm = #-0x24
   14c44: e5932004     	ldr	r2, [r3, #0x4]
   14c48: e59f0130     	ldr	r0, [pc, #0x130]        @ 0x14d80 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x200>
   14c4c: e5935000     	ldr	r5, [r3]
   14c50: e5921000     	ldr	r1, [r2]
   14c54: e79c0000     	ldr	r0, [r12, r0]
   14c58: e1510000     	cmp	r1, r0
   14c5c: 0a00003c     	beq	0x14d54 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1d4> @ imm = #0xf0
   14c60: e59f011c     	ldr	r0, [pc, #0x11c]        @ 0x14d84 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x204>
   14c64: e5923000     	ldr	r3, [r2]
   14c68: e79c1000     	ldr	r1, [r12, r0]
   14c6c: e1530001     	cmp	r3, r1
   14c70: 0a000030     	beq	0x14d38 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1b8> @ imm = #0xc0
   14c74: e59f110c     	ldr	r1, [pc, #0x10c]        @ 0x14d88 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x208>
   14c78: e79cc001     	ldr	r12, [r12, r1]
   14c7c: e153000c     	cmp	r3, r12
   14c80: 1affffe7     	bne	0x14c24 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa4> @ imm = #-0x64
   14c84: e5922004     	ldr	r2, [r2, #0x4]
   14c88: e3520000     	cmp	r2, #0
   14c8c: 03a02002     	moveq	r2, #2
   14c90: 05852000     	streq	r2, [r5]
   14c94: eaffffe2     	b	0x14c24 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa4> @ imm = #-0x78
   14c98: e993000c     	ldmib	r3, {r2, r3}
   14c9c: e5921000     	ldr	r1, [r2]
   14ca0: e5932000     	ldr	r2, [r3]
   14ca4: ebffff59     	bl	0x14a10 <_ZN25IResourcesResetController11resetStatusEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE> @ imm = #-0x29c
   14ca8: eaffffdd     	b	0x14c24 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa4> @ imm = #-0x8c
   14cac: e5932004     	ldr	r2, [r3, #0x4]
   14cb0: e5921000     	ldr	r1, [r2]
   14cb4: ebffff74     	bl	0x14a8c <_ZN25IResourcesResetController13errorDetectedEN22NResourcesResetManager19EResetManagerErrorsE> @ imm = #-0x230
   14cb8: eaffffd9     	b	0x14c24 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa4> @ imm = #-0x9c
   14cbc: e9931006     	ldmib	r3, {r1, r2, r12}
   14cc0: e59c5000     	ldr	r5, [r12]
   14cc4: e5911000     	ldr	r1, [r1]
   14cc8: e5922000     	ldr	r2, [r2]
   14ccc: e595e000     	ldr	lr, [r5]
   14cd0: e58d5000     	str	r5, [sp]
   14cd4: e28e3001     	add	r3, lr, #1
   14cd8: e3530001     	cmp	r3, #1
   14cdc: 9a000004     	bls	0x14cf4 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x174> @ imm = #0x10
   14ce0: e195cf9f     	ldrex	r12, [r5]
   14ce4: e28cc001     	add	r12, r12, #1
   14ce8: e185ef9c     	strex	lr, r12, [r5]
   14cec: e33e0000     	teq	lr, #0
   14cf0: 1afffffa     	bne	0x14ce0 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x160> @ imm = #-0x18
   14cf4: e1a0300d     	mov	r3, sp
   14cf8: ebffff80     	bl	0x14b00 <_ZN25IResourcesResetController16applicationResetEN22NResourcesResetManager11EResetTypesENS0_12EResetStatusE7QString> @ imm = #-0x200
   14cfc: e59d0000     	ldr	r0, [sp]
   14d00: e5901000     	ldr	r1, [r0]
   14d04: e3510000     	cmp	r1, #0
   14d08: 0affffc2     	beq	0x14c18 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x98> @ imm = #-0xf8
   14d0c: e3710001     	cmn	r1, #1
   14d10: 0affffc3     	beq	0x14c24 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa4> @ imm = #-0xf4
   14d14: e190cf9f     	ldrex	r12, [r0]
   14d18: e24cc001     	sub	r12, r12, #1
   14d1c: e1802f9c     	strex	r2, r12, [r0]
   14d20: e3320000     	teq	r2, #0
   14d24: 1afffffa     	bne	0x14d14 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x194> @ imm = #-0x18
   14d28: e35c0000     	cmp	r12, #0
   14d2c: 1affffbc     	bne	0x14c24 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa4> @ imm = #-0x110
   14d30: e59d0000     	ldr	r0, [sp]
   14d34: eaffffb7     	b	0x14c18 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x98> @ imm = #-0x124
   14d38: e5923004     	ldr	r3, [r2, #0x4]
   14d3c: e3530000     	cmp	r3, #0
   14d40: 1affffb7     	bne	0x14c24 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xa4> @ imm = #-0x124
   14d44: e3a00001     	mov	r0, #1
   14d48: e5850000     	str	r0, [r5]
   14d4c: e5923000     	ldr	r3, [r2]
   14d50: eaffffc7     	b	0x14c74 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xf4> @ imm = #-0xe4
   14d54: e5921004     	ldr	r1, [r2, #0x4]
   14d58: e3510000     	cmp	r1, #0
   14d5c: 05851000     	streq	r1, [r5]
   14d60: eaffffbe     	b	0x14c60 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0xe0> @ imm = #-0x108
   14d64: ebffe0e3     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7c74
   14d68: e1a0000d     	mov	r0, sp
   14d6c: ebffe6af     	bl	0xe830 <_ZN7QStringD2Ev> @ imm = #-0x6544
   14d70: ebffe143     	bl	0xd284 <__cxa_end_cleanup@plt> @ imm = #-0x7af4
   14d74: eafffffb     	b	0x14d68 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x1e8> @ imm = #-0x14
   14d78: 00003adc     	ldrdeq	r3, r4, [r0], -r12
   14d7c: 0000028c     	andeq	r0, r0, r12, lsl #5
   14d80: 000001e4     	andeq	r0, r0, r4, ror #3
   14d84: 0000021c     	andeq	r0, r0, r12, lsl r2
   14d88: 0000025c     	andeq	r0, r0, r12, asr r2

00014d8c <_ZN25IResourcesResetController11qt_metacastEPKc>:
   14d8c: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x14e20 <_ZN25IResourcesResetController11qt_metacastEPKc+0x94>
   14d90: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x14e24 <_ZN25IResourcesResetController11qt_metacastEPKc+0x98>
   14d94: e08f3003     	add	r3, pc, r3
   14d98: e92d4070     	push	{r4, r5, r6, lr}
   14d9c: e1a06000     	mov	r6, r0
   14da0: e7934002     	ldr	r4, [r3, r2]
   14da4: e24dd008     	sub	sp, sp, #8
   14da8: e2515000     	subs	r5, r1, #0
   14dac: e5940000     	ldr	r0, [r4]
   14db0: e58d0004     	str	r0, [sp, #0x4]
   14db4: 0a000016     	beq	0x14e14 <_ZN25IResourcesResetController11qt_metacastEPKc+0x88> @ imm = #0x58
   14db8: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x14e28 <_ZN25IResourcesResetController11qt_metacastEPKc+0x9c>
   14dbc: e1a00005     	mov	r0, r5
   14dc0: e08fc001     	add	r12, pc, r1
   14dc4: e28c10e0     	add	r1, r12, #224
   14dc8: ebffe1a8     	bl	0xd470 <strcmp@plt>     @ imm = #-0x7960
   14dcc: e3500000     	cmp	r0, #0
   14dd0: 01a00006     	moveq	r0, r6
   14dd4: 1a000005     	bne	0x14df0 <_ZN25IResourcesResetController11qt_metacastEPKc+0x64> @ imm = #0x14
   14dd8: e59d5004     	ldr	r5, [sp, #0x4]
   14ddc: e5942000     	ldr	r2, [r4]
   14de0: e1550002     	cmp	r5, r2
   14de4: 1a00000c     	bne	0x14e1c <_ZN25IResourcesResetController11qt_metacastEPKc+0x90> @ imm = #0x30
   14de8: e28dd008     	add	sp, sp, #8
   14dec: e8bd8070     	pop	{r4, r5, r6, pc}
   14df0: e59de004     	ldr	lr, [sp, #0x4]
   14df4: e5943000     	ldr	r3, [r4]
   14df8: e15e0003     	cmp	lr, r3
   14dfc: 1a000006     	bne	0x14e1c <_ZN25IResourcesResetController11qt_metacastEPKc+0x90> @ imm = #0x18
   14e00: e1a00006     	mov	r0, r6
   14e04: e1a01005     	mov	r1, r5
   14e08: e28dd008     	add	sp, sp, #8
   14e0c: e8bd4070     	pop	{r4, r5, r6, lr}
   14e10: eaffe190     	b	0xd458 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x79c0
   14e14: e1a00005     	mov	r0, r5
   14e18: eaffffee     	b	0x14dd8 <_ZN25IResourcesResetController11qt_metacastEPKc+0x4c> @ imm = #-0x48
   14e1c: ebffe0b5     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7d2c
   14e20: 000038d4     	ldrdeq	r3, r4, [r0], -r4
   14e24: 0000028c     	andeq	r0, r0, r12, lsl #5
   14e28: 00002218     	andeq	r2, r0, r8, lsl r2

00014e2c <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv>:
   14e2c: e59fc098     	ldr	r12, [pc, #0x98]        @ 0x14ecc <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv+0xa0>
   14e30: e92d41f0     	push	{r4, r5, r6, r7, r8, lr}
   14e34: e08fc00c     	add	r12, pc, r12
   14e38: e59fe090     	ldr	lr, [pc, #0x90]         @ 0x14ed0 <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv+0xa4>
   14e3c: e24dd008     	sub	sp, sp, #8
   14e40: e1a08000     	mov	r8, r0
   14e44: e1a06001     	mov	r6, r1
   14e48: e1a07003     	mov	r7, r3
   14e4c: e79c500e     	ldr	r5, [r12, lr]
   14e50: e5954000     	ldr	r4, [r5]
   14e54: e58d4004     	str	r4, [sp, #0x4]
   14e58: ebffe1a5     	bl	0xd4f4 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x796c
   14e5c: e2504000     	subs	r4, r0, #0
   14e60: ba000004     	blt	0x14e78 <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #0x10
   14e64: e3560000     	cmp	r6, #0
   14e68: 1a000009     	bne	0x14e94 <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv+0x68> @ imm = #0x24
   14e6c: e3540003     	cmp	r4, #3
   14e70: da00000e     	ble	0x14eb0 <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv+0x84> @ imm = #0x38
   14e74: e2444004     	sub	r4, r4, #4
   14e78: e59d2004     	ldr	r2, [sp, #0x4]
   14e7c: e1a00004     	mov	r0, r4
   14e80: e5953000     	ldr	r3, [r5]
   14e84: e1520003     	cmp	r2, r3
   14e88: 1a00000e     	bne	0x14ec8 <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv+0x9c> @ imm = #0x38
   14e8c: e28dd008     	add	sp, sp, #8
   14e90: e8bd81f0     	pop	{r4, r5, r6, r7, r8, pc}
   14e94: e356000c     	cmp	r6, #12
   14e98: 1afffff6     	bne	0x14e78 <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv+0x4c> @ imm = #-0x28
   14e9c: e3540003     	cmp	r4, #3
   14ea0: d5973000     	ldrle	r3, [r7]
   14ea4: d3e02000     	mvnle	r2, #0
   14ea8: d5832000     	strle	r2, [r3]
   14eac: eafffff0     	b	0x14e74 <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x40
   14eb0: e1a00008     	mov	r0, r8
   14eb4: e1a01006     	mov	r1, r6
   14eb8: e1a03007     	mov	r3, r7
   14ebc: e1a02004     	mov	r2, r4
   14ec0: ebffff2e     	bl	0x14b80 <_ZN25IResourcesResetController18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv> @ imm = #-0x348
   14ec4: eaffffea     	b	0x14e74 <_ZN25IResourcesResetController11qt_metacallEN11QMetaObject4CallEiPPv+0x48> @ imm = #-0x58
   14ec8: ebffe08a     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7dd8
   14ecc: 00003834     	andeq	r3, r0, r4, lsr r8
   14ed0: 0000028c     	andeq	r0, r0, r12, lsl #5

00014ed4 <_ZN25IResourcesResetControllerD2Ev>:
   14ed4: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x14f2c <_ZN25IResourcesResetControllerD2Ev+0x58>
   14ed8: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x14f30 <_ZN25IResourcesResetControllerD2Ev+0x5c>
   14edc: e08f3003     	add	r3, pc, r3
   14ee0: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x14f34 <_ZN25IResourcesResetControllerD2Ev+0x60>
   14ee4: e92d4030     	push	{r4, r5, lr}
   14ee8: e24dd00c     	sub	sp, sp, #12
   14eec: e7934001     	ldr	r4, [r3, r1]
   14ef0: e1a05000     	mov	r5, r0
   14ef4: e594c000     	ldr	r12, [r4]
   14ef8: e58dc004     	str	r12, [sp, #0x4]
   14efc: e793e002     	ldr	lr, [r3, r2]
   14f00: e28e3008     	add	r3, lr, #8
   14f04: e5803000     	str	r3, [r0]
   14f08: ebffe140     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x7b00
   14f0c: e1a00005     	mov	r0, r5
   14f10: e59d5004     	ldr	r5, [sp, #0x4]
   14f14: e5941000     	ldr	r1, [r4]
   14f18: e1550001     	cmp	r5, r1
   14f1c: 1a000001     	bne	0x14f28 <_ZN25IResourcesResetControllerD2Ev+0x54> @ imm = #0x4
   14f20: e28dd00c     	add	sp, sp, #12
   14f24: e8bd8030     	pop	{r4, r5, pc}
   14f28: ebffe072     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7e38
   14f2c: 0000378c     	andeq	r3, r0, r12, lsl #15
   14f30: 0000028c     	andeq	r0, r0, r12, lsl #5
   14f34: 00000254     	andeq	r0, r0, r4, asr r2

00014f38 <_ZN25IResourcesResetControllerD0Ev>:
   14f38: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x14f98 <_ZN25IResourcesResetControllerD0Ev+0x60>
   14f3c: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x14f9c <_ZN25IResourcesResetControllerD0Ev+0x64>
   14f40: e08f3003     	add	r3, pc, r3
   14f44: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x14fa0 <_ZN25IResourcesResetControllerD0Ev+0x68>
   14f48: e92d4030     	push	{r4, r5, lr}
   14f4c: e24dd00c     	sub	sp, sp, #12
   14f50: e7935001     	ldr	r5, [r3, r1]
   14f54: e1a04000     	mov	r4, r0
   14f58: e595c000     	ldr	r12, [r5]
   14f5c: e58dc004     	str	r12, [sp, #0x4]
   14f60: e793e002     	ldr	lr, [r3, r2]
   14f64: e28e3008     	add	r3, lr, #8
   14f68: e5803000     	str	r3, [r0]
   14f6c: ebffe127     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x7b64
   14f70: e1a00004     	mov	r0, r4
   14f74: ebffe083     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x7df4
   14f78: e1a00004     	mov	r0, r4
   14f7c: e59d4004     	ldr	r4, [sp, #0x4]
   14f80: e5951000     	ldr	r1, [r5]
   14f84: e1540001     	cmp	r4, r1
   14f88: 1a000001     	bne	0x14f94 <_ZN25IResourcesResetControllerD0Ev+0x5c> @ imm = #0x4
   14f8c: e28dd00c     	add	sp, sp, #12
   14f90: e8bd8030     	pop	{r4, r5, pc}
   14f94: ebffe057     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7ea4
   14f98: 00003728     	andeq	r3, r0, r8, lsr #14
   14f9c: 0000028c     	andeq	r0, r0, r12, lsl #5
   14fa0: 00000254     	andeq	r0, r0, r4, asr r2

00014fa4 <_ZN28NISystemConfigurationService27ISystemConfigurationService18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv>:
   14fa4: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x14fe0 <_ZN28NISystemConfigurationService27ISystemConfigurationService18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x3c>
   14fa8: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x14fe4 <_ZN28NISystemConfigurationService27ISystemConfigurationService18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x40>
   14fac: e08f3003     	add	r3, pc, r3
   14fb0: e52de004     	str	lr, [sp, #-0x4]!
   14fb4: e24dd00c     	sub	sp, sp, #12
   14fb8: e7930002     	ldr	r0, [r3, r2]
   14fbc: e5901000     	ldr	r1, [r0]
   14fc0: e58d1004     	str	r1, [sp, #0x4]
   14fc4: e59dc004     	ldr	r12, [sp, #0x4]
   14fc8: e5903000     	ldr	r3, [r0]
   14fcc: e15c0003     	cmp	r12, r3
   14fd0: 1a000001     	bne	0x14fdc <_ZN28NISystemConfigurationService27ISystemConfigurationService18qt_static_metacallEP7QObjectN11QMetaObject4CallEiPPv+0x38> @ imm = #0x4
   14fd4: e28dd00c     	add	sp, sp, #12
   14fd8: e49df004     	ldr	pc, [sp], #4
   14fdc: ebffe045     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7eec
   14fe0: 000036bc     	strheq	r3, [r0], -r12
   14fe4: 0000028c     	andeq	r0, r0, r12, lsl #5

00014fe8 <_ZNK28NISystemConfigurationService27ISystemConfigurationService10metaObjectEv>:
   14fe8: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x15058 <_ZNK28NISystemConfigurationService27ISystemConfigurationService10metaObjectEv+0x70>
   14fec: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x1505c <_ZNK28NISystemConfigurationService27ISystemConfigurationService10metaObjectEv+0x74>
   14ff0: e08f3003     	add	r3, pc, r3
   14ff4: e5900004     	ldr	r0, [r0, #0x4]
   14ff8: e52de004     	str	lr, [sp, #-0x4]!
   14ffc: e24dd00c     	sub	sp, sp, #12
   15000: e7932002     	ldr	r2, [r3, r2]
   15004: e590c018     	ldr	r12, [r0, #0x18]
   15008: e5921000     	ldr	r1, [r2]
   1500c: e35c0000     	cmp	r12, #0
   15010: e58d1004     	str	r1, [sp, #0x4]
   15014: 0a000006     	beq	0x15034 <_ZNK28NISystemConfigurationService27ISystemConfigurationService10metaObjectEv+0x4c> @ imm = #0x18
   15018: e59de004     	ldr	lr, [sp, #0x4]
   1501c: e5923000     	ldr	r3, [r2]
   15020: e15e0003     	cmp	lr, r3
   15024: 1a00000a     	bne	0x15054 <_ZNK28NISystemConfigurationService27ISystemConfigurationService10metaObjectEv+0x6c> @ imm = #0x28
   15028: e28dd00c     	add	sp, sp, #12
   1502c: e49de004     	ldr	lr, [sp], #4
   15030: eaffe0a2     	b	0xd2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x7d78
   15034: e59dc004     	ldr	r12, [sp, #0x4]
   15038: e5922000     	ldr	r2, [r2]
   1503c: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x15060 <_ZNK28NISystemConfigurationService27ISystemConfigurationService10metaObjectEv+0x78>
   15040: e15c0002     	cmp	r12, r2
   15044: e7930000     	ldr	r0, [r3, r0]
   15048: 1a000001     	bne	0x15054 <_ZNK28NISystemConfigurationService27ISystemConfigurationService10metaObjectEv+0x6c> @ imm = #0x4
   1504c: e28dd00c     	add	sp, sp, #12
   15050: e49df004     	ldr	pc, [sp], #4
   15054: ebffe027     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x7f64
   15058: 00003678     	andeq	r3, r0, r8, ror r6
   1505c: 0000028c     	andeq	r0, r0, r12, lsl #5
   15060: 000001c8     	andeq	r0, r0, r8, asr #3

00015064 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacastEPKc>:
   15064: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x150f8 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacastEPKc+0x94>
   15068: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x150fc <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacastEPKc+0x98>
   1506c: e08f3003     	add	r3, pc, r3
   15070: e92d4070     	push	{r4, r5, r6, lr}
   15074: e1a06000     	mov	r6, r0
   15078: e7934002     	ldr	r4, [r3, r2]
   1507c: e24dd008     	sub	sp, sp, #8
   15080: e2515000     	subs	r5, r1, #0
   15084: e5940000     	ldr	r0, [r4]
   15088: e58d0004     	str	r0, [sp, #0x4]
   1508c: 0a000016     	beq	0x150ec <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacastEPKc+0x88> @ imm = #0x58
   15090: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x15100 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacastEPKc+0x9c>
   15094: e1a00005     	mov	r0, r5
   15098: e08fc001     	add	r12, pc, r1
   1509c: e28c1010     	add	r1, r12, #16
   150a0: ebffe0f2     	bl	0xd470 <strcmp@plt>     @ imm = #-0x7c38
   150a4: e3500000     	cmp	r0, #0
   150a8: 01a00006     	moveq	r0, r6
   150ac: 1a000005     	bne	0x150c8 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacastEPKc+0x64> @ imm = #0x14
   150b0: e59d5004     	ldr	r5, [sp, #0x4]
   150b4: e5942000     	ldr	r2, [r4]
   150b8: e1550002     	cmp	r5, r2
   150bc: 1a00000c     	bne	0x150f4 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacastEPKc+0x90> @ imm = #0x30
   150c0: e28dd008     	add	sp, sp, #8
   150c4: e8bd8070     	pop	{r4, r5, r6, pc}
   150c8: e59de004     	ldr	lr, [sp, #0x4]
   150cc: e5943000     	ldr	r3, [r4]
   150d0: e15e0003     	cmp	lr, r3
   150d4: 1a000006     	bne	0x150f4 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacastEPKc+0x90> @ imm = #0x18
   150d8: e1a00006     	mov	r0, r6
   150dc: e1a01005     	mov	r1, r5
   150e0: e28dd008     	add	sp, sp, #8
   150e4: e8bd4070     	pop	{r4, r5, r6, lr}
   150e8: eaffe0da     	b	0xd458 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x7c98
   150ec: e1a00005     	mov	r0, r5
   150f0: eaffffee     	b	0x150b0 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacastEPKc+0x4c> @ imm = #-0x48
   150f4: ebffdfff     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x8004
   150f8: 000035fc     	strdeq	r3, r4, [r0], -r12
   150fc: 0000028c     	andeq	r0, r0, r12, lsl #5
   15100: 00002220     	andeq	r2, r0, r0, lsr #4

00015104 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacallEN11QMetaObject4CallEiPPv>:
   15104: e59fc038     	ldr	r12, [pc, #0x38]        @ 0x15144 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacallEN11QMetaObject4CallEiPPv+0x40>
   15108: e92d4010     	push	{r4, lr}
   1510c: e08fc00c     	add	r12, pc, r12
   15110: e59f4030     	ldr	r4, [pc, #0x30]         @ 0x15148 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacallEN11QMetaObject4CallEiPPv+0x44>
   15114: e24dd008     	sub	sp, sp, #8
   15118: e79ce004     	ldr	lr, [r12, r4]
   1511c: e59ec000     	ldr	r12, [lr]
   15120: e58dc004     	str	r12, [sp, #0x4]
   15124: e59d4004     	ldr	r4, [sp, #0x4]
   15128: e59ee000     	ldr	lr, [lr]
   1512c: e154000e     	cmp	r4, lr
   15130: 1a000002     	bne	0x15140 <_ZN28NISystemConfigurationService27ISystemConfigurationService11qt_metacallEN11QMetaObject4CallEiPPv+0x3c> @ imm = #0x8
   15134: e28dd008     	add	sp, sp, #8
   15138: e8bd4010     	pop	{r4, lr}
   1513c: eaffe0ec     	b	0xd4f4 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x7c50
   15140: ebffdfec     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x8050
   15144: 0000355c     	andeq	r3, r0, r12, asr r5
   15148: 0000028c     	andeq	r0, r0, r12, lsl #5

0001514c <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD2Ev>:
   1514c: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x151a4 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD2Ev+0x58>
   15150: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x151a8 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD2Ev+0x5c>
   15154: e08f3003     	add	r3, pc, r3
   15158: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x151ac <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD2Ev+0x60>
   1515c: e92d4030     	push	{r4, r5, lr}
   15160: e24dd00c     	sub	sp, sp, #12
   15164: e7934001     	ldr	r4, [r3, r1]
   15168: e1a05000     	mov	r5, r0
   1516c: e594c000     	ldr	r12, [r4]
   15170: e58dc004     	str	r12, [sp, #0x4]
   15174: e793e002     	ldr	lr, [r3, r2]
   15178: e28e3008     	add	r3, lr, #8
   1517c: e5803000     	str	r3, [r0]
   15180: ebffe0a2     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x7d78
   15184: e1a00005     	mov	r0, r5
   15188: e59d5004     	ldr	r5, [sp, #0x4]
   1518c: e5941000     	ldr	r1, [r4]
   15190: e1550001     	cmp	r5, r1
   15194: 1a000001     	bne	0x151a0 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD2Ev+0x54> @ imm = #0x4
   15198: e28dd00c     	add	sp, sp, #12
   1519c: e8bd8030     	pop	{r4, r5, pc}
   151a0: ebffdfd4     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x80b0
   151a4: 00003514     	andeq	r3, r0, r4, lsl r5
   151a8: 0000028c     	andeq	r0, r0, r12, lsl #5
   151ac: 000001b4     	strheq	r0, [r0], -r4

000151b0 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev>:
   151b0: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x15210 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x60>
   151b4: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x15214 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x64>
   151b8: e08f3003     	add	r3, pc, r3
   151bc: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x15218 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x68>
   151c0: e92d4030     	push	{r4, r5, lr}
   151c4: e24dd00c     	sub	sp, sp, #12
   151c8: e7935001     	ldr	r5, [r3, r1]
   151cc: e1a04000     	mov	r4, r0
   151d0: e595c000     	ldr	r12, [r5]
   151d4: e58dc004     	str	r12, [sp, #0x4]
   151d8: e793e002     	ldr	lr, [r3, r2]
   151dc: e28e3008     	add	r3, lr, #8
   151e0: e5803000     	str	r3, [r0]
   151e4: ebffe089     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x7ddc
   151e8: e1a00004     	mov	r0, r4
   151ec: ebffdfe5     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x806c
   151f0: e1a00004     	mov	r0, r4
   151f4: e59d4004     	ldr	r4, [sp, #0x4]
   151f8: e5951000     	ldr	r1, [r5]
   151fc: e1540001     	cmp	r4, r1
   15200: 1a000001     	bne	0x1520c <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x5c> @ imm = #0x4
   15204: e28dd00c     	add	sp, sp, #12
   15208: e8bd8030     	pop	{r4, r5, pc}
   1520c: ebffdfb9     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x811c
   15210: 000034b0     	strheq	r3, [r0], -r0
   15214: 0000028c     	andeq	r0, r0, r12, lsl #5
   15218: 000001b4     	strheq	r0, [r0], -r4
   1521c: e59f3034     	ldr	r3, [pc, #0x34]         @ 0x15258 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0xa8>
   15220: e59f2034     	ldr	r2, [pc, #0x34]         @ 0x1525c <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0xac>
   15224: e08f3003     	add	r3, pc, r3
   15228: e52de004     	str	lr, [sp, #-0x4]!
   1522c: e24dd00c     	sub	sp, sp, #12
   15230: e7930002     	ldr	r0, [r3, r2]
   15234: e5901000     	ldr	r1, [r0]
   15238: e58d1004     	str	r1, [sp, #0x4]
   1523c: e59dc004     	ldr	r12, [sp, #0x4]
   15240: e5903000     	ldr	r3, [r0]
   15244: e15c0003     	cmp	r12, r3
   15248: 1a000001     	bne	0x15254 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0xa4> @ imm = #0x4
   1524c: e28dd00c     	add	sp, sp, #12
   15250: e49df004     	ldr	pc, [sp], #4
   15254: ebffdfa7     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x8164
   15258: 00003444     	andeq	r3, r0, r4, asr #8
   1525c: 0000028c     	andeq	r0, r0, r12, lsl #5
   15260: e59f3068     	ldr	r3, [pc, #0x68]         @ 0x152d0 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x120>
   15264: e59f2068     	ldr	r2, [pc, #0x68]         @ 0x152d4 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x124>
   15268: e08f3003     	add	r3, pc, r3
   1526c: e5900004     	ldr	r0, [r0, #0x4]
   15270: e52de004     	str	lr, [sp, #-0x4]!
   15274: e24dd00c     	sub	sp, sp, #12
   15278: e7932002     	ldr	r2, [r3, r2]
   1527c: e590c018     	ldr	r12, [r0, #0x18]
   15280: e5921000     	ldr	r1, [r2]
   15284: e35c0000     	cmp	r12, #0
   15288: e58d1004     	str	r1, [sp, #0x4]
   1528c: 0a000006     	beq	0x152ac <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0xfc> @ imm = #0x18
   15290: e59de004     	ldr	lr, [sp, #0x4]
   15294: e5923000     	ldr	r3, [r2]
   15298: e15e0003     	cmp	lr, r3
   1529c: 1a00000a     	bne	0x152cc <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x11c> @ imm = #0x28
   152a0: e28dd00c     	add	sp, sp, #12
   152a4: e49de004     	ldr	lr, [sp], #4
   152a8: eaffe004     	b	0xd2c0 <_ZNK11QObjectData17dynamicMetaObjectEv@plt> @ imm = #-0x7ff0
   152ac: e59dc004     	ldr	r12, [sp, #0x4]
   152b0: e5922000     	ldr	r2, [r2]
   152b4: e59f001c     	ldr	r0, [pc, #0x1c]         @ 0x152d8 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x128>
   152b8: e15c0002     	cmp	r12, r2
   152bc: e7930000     	ldr	r0, [r3, r0]
   152c0: 1a000001     	bne	0x152cc <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x11c> @ imm = #0x4
   152c4: e28dd00c     	add	sp, sp, #12
   152c8: e49df004     	ldr	pc, [sp], #4
   152cc: ebffdf89     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x81dc
   152d0: 00003400     	andeq	r3, r0, r0, lsl #8
   152d4: 0000028c     	andeq	r0, r0, r12, lsl #5
   152d8: 000001e0     	andeq	r0, r0, r0, ror #3
   152dc: e59f308c     	ldr	r3, [pc, #0x8c]         @ 0x15370 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x1c0>
   152e0: e59f208c     	ldr	r2, [pc, #0x8c]         @ 0x15374 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x1c4>
   152e4: e08f3003     	add	r3, pc, r3
   152e8: e92d4070     	push	{r4, r5, r6, lr}
   152ec: e1a06000     	mov	r6, r0
   152f0: e7934002     	ldr	r4, [r3, r2]
   152f4: e24dd008     	sub	sp, sp, #8
   152f8: e2515000     	subs	r5, r1, #0
   152fc: e5940000     	ldr	r0, [r4]
   15300: e58d0004     	str	r0, [sp, #0x4]
   15304: 0a000016     	beq	0x15364 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x1b4> @ imm = #0x58
   15308: e59f1068     	ldr	r1, [pc, #0x68]         @ 0x15378 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x1c8>
   1530c: e1a00005     	mov	r0, r5
   15310: e08fc001     	add	r12, pc, r1
   15314: e28c1010     	add	r1, r12, #16
   15318: ebffe054     	bl	0xd470 <strcmp@plt>     @ imm = #-0x7eb0
   1531c: e3500000     	cmp	r0, #0
   15320: 01a00006     	moveq	r0, r6
   15324: 1a000005     	bne	0x15340 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x190> @ imm = #0x14
   15328: e59d5004     	ldr	r5, [sp, #0x4]
   1532c: e5942000     	ldr	r2, [r4]
   15330: e1550002     	cmp	r5, r2
   15334: 1a00000c     	bne	0x1536c <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x1bc> @ imm = #0x30
   15338: e28dd008     	add	sp, sp, #8
   1533c: e8bd8070     	pop	{r4, r5, r6, pc}
   15340: e59de004     	ldr	lr, [sp, #0x4]
   15344: e5943000     	ldr	r3, [r4]
   15348: e15e0003     	cmp	lr, r3
   1534c: 1a000006     	bne	0x1536c <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x1bc> @ imm = #0x18
   15350: e1a00006     	mov	r0, r6
   15354: e1a01005     	mov	r1, r5
   15358: e28dd008     	add	sp, sp, #8
   1535c: e8bd4070     	pop	{r4, r5, r6, lr}
   15360: eaffe03c     	b	0xd458 <_ZN7QObject11qt_metacastEPKc@plt> @ imm = #-0x7f10
   15364: e1a00005     	mov	r0, r5
   15368: eaffffee     	b	0x15328 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x178> @ imm = #-0x48
   1536c: ebffdf61     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x827c
   15370: 00003384     	andeq	r3, r0, r4, lsl #7
   15374: 0000028c     	andeq	r0, r0, r12, lsl #5
   15378: 00002070     	andeq	r2, r0, r0, ror r0
   1537c: e59fc038     	ldr	r12, [pc, #0x38]        @ 0x153bc <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x20c>
   15380: e92d4010     	push	{r4, lr}
   15384: e08fc00c     	add	r12, pc, r12
   15388: e59f4030     	ldr	r4, [pc, #0x30]         @ 0x153c0 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x210>
   1538c: e24dd008     	sub	sp, sp, #8
   15390: e79ce004     	ldr	lr, [r12, r4]
   15394: e59ec000     	ldr	r12, [lr]
   15398: e58dc004     	str	r12, [sp, #0x4]
   1539c: e59d4004     	ldr	r4, [sp, #0x4]
   153a0: e59ee000     	ldr	lr, [lr]
   153a4: e154000e     	cmp	r4, lr
   153a8: 1a000002     	bne	0x153b8 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x208> @ imm = #0x8
   153ac: e28dd008     	add	sp, sp, #8
   153b0: e8bd4010     	pop	{r4, lr}
   153b4: eaffe04e     	b	0xd4f4 <_ZN7QObject11qt_metacallEN11QMetaObject4CallEiPPv@plt> @ imm = #-0x7ec8
   153b8: ebffdf4e     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x82c8
   153bc: 000032e4     	andeq	r3, r0, r4, ror #5
   153c0: 0000028c     	andeq	r0, r0, r12, lsl #5
   153c4: e59f3050     	ldr	r3, [pc, #0x50]         @ 0x1541c <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x26c>
   153c8: e59f1050     	ldr	r1, [pc, #0x50]         @ 0x15420 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x270>
   153cc: e08f3003     	add	r3, pc, r3
   153d0: e59f204c     	ldr	r2, [pc, #0x4c]         @ 0x15424 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x274>
   153d4: e92d4030     	push	{r4, r5, lr}
   153d8: e24dd00c     	sub	sp, sp, #12
   153dc: e7934001     	ldr	r4, [r3, r1]
   153e0: e1a05000     	mov	r5, r0
   153e4: e594c000     	ldr	r12, [r4]
   153e8: e58dc004     	str	r12, [sp, #0x4]
   153ec: e793e002     	ldr	lr, [r3, r2]
   153f0: e28e3008     	add	r3, lr, #8
   153f4: e5803000     	str	r3, [r0]
   153f8: ebffe004     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x7ff0
   153fc: e1a00005     	mov	r0, r5
   15400: e59d5004     	ldr	r5, [sp, #0x4]
   15404: e5941000     	ldr	r1, [r4]
   15408: e1550001     	cmp	r5, r1
   1540c: 1a000001     	bne	0x15418 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x268> @ imm = #0x4
   15410: e28dd00c     	add	sp, sp, #12
   15414: e8bd8030     	pop	{r4, r5, pc}
   15418: ebffdf36     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x8328
   1541c: 0000329c     	muleq	r0, r12, r2
   15420: 0000028c     	andeq	r0, r0, r12, lsl #5
   15424: 000001d0     	ldrdeq	r0, r1, [r0], -r0
   15428: e59f3058     	ldr	r3, [pc, #0x58]         @ 0x15488 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x2d8>
   1542c: e59f1058     	ldr	r1, [pc, #0x58]         @ 0x1548c <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x2dc>
   15430: e08f3003     	add	r3, pc, r3
   15434: e59f2054     	ldr	r2, [pc, #0x54]         @ 0x15490 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x2e0>
   15438: e92d4030     	push	{r4, r5, lr}
   1543c: e24dd00c     	sub	sp, sp, #12
   15440: e7935001     	ldr	r5, [r3, r1]
   15444: e1a04000     	mov	r4, r0
   15448: e595c000     	ldr	r12, [r5]
   1544c: e58dc004     	str	r12, [sp, #0x4]
   15450: e793e002     	ldr	lr, [r3, r2]
   15454: e28e3008     	add	r3, lr, #8
   15458: e5803000     	str	r3, [r0]
   1545c: ebffdfeb     	bl	0xd410 <_ZN7QObjectD2Ev@plt> @ imm = #-0x8054
   15460: e1a00004     	mov	r0, r4
   15464: ebffdf47     	bl	0xd188 <_ZdlPv@plt>     @ imm = #-0x82e4
   15468: e1a00004     	mov	r0, r4
   1546c: e59d4004     	ldr	r4, [sp, #0x4]
   15470: e5951000     	ldr	r1, [r5]
   15474: e1540001     	cmp	r4, r1
   15478: 1a000001     	bne	0x15484 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x2d4> @ imm = #0x4
   1547c: e28dd00c     	add	sp, sp, #12
   15480: e8bd8030     	pop	{r4, r5, pc}
   15484: ebffdf1b     	bl	0xd0f8 <__stack_chk_fail@plt> @ imm = #-0x8394
   15488: 00003238     	andeq	r3, r0, r8, lsr r2
   1548c: 0000028c     	andeq	r0, r0, r12, lsl #5
   15490: 000001d0     	ldrdeq	r0, r1, [r0], -r0
   15494: e92d43f8     	push	{r3, r4, r5, r6, r7, r8, r9, lr}
   15498: e1a07000     	mov	r7, r0
   1549c: e59f604c     	ldr	r6, [pc, #0x4c]         @ 0x154f0 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x340>
   154a0: e1a08001     	mov	r8, r1
   154a4: e59f5048     	ldr	r5, [pc, #0x48]         @ 0x154f4 <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x344>
   154a8: e1a09002     	mov	r9, r2
   154ac: ebffdee2     	bl	0xd03c <_init>          @ imm = #-0x8478
   154b0: e08f0006     	add	r0, pc, r6
   154b4: e08f5005     	add	r5, pc, r5
   154b8: e0651000     	rsb	r1, r5, r0
   154bc: e1b06141     	asrs	r6, r1, #2
   154c0: 08bd83f8     	popeq	{r3, r4, r5, r6, r7, r8, r9, pc}
   154c4: e2455004     	sub	r5, r5, #4
   154c8: e3a04000     	mov	r4, #0
   154cc: e2844001     	add	r4, r4, #1
   154d0: e5b53004     	ldr	r3, [r5, #0x4]!
   154d4: e1a00007     	mov	r0, r7
   154d8: e1a01008     	mov	r1, r8
   154dc: e1a02009     	mov	r2, r9
   154e0: e12fff33     	blx	r3
   154e4: e1540006     	cmp	r4, r6
   154e8: 1afffff7     	bne	0x154cc <_ZN28NISystemConfigurationService27ISystemConfigurationServiceD0Ev+0x31c> @ imm = #-0x24
   154ec: e8bd83f8     	pop	{r3, r4, r5, r6, r7, r8, r9, pc}
   154f0: 00002b50     	andeq	r2, r0, r0, asr r11
   154f4: 00002b44     	andeq	r2, r0, r4, asr #22
   154f8: e12fff1e     	bx	lr

Disassembly of section .fini:

000154fc <_fini>:
   154fc: e92d4008     	push	{r3, lr}
   15500: e8bd8008     	pop	{r3, pc}
