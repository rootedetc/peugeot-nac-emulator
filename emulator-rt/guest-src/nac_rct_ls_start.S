@ nac_rct_ls_start.S - real ELF entry for a dynamically linked guest helper.
@
@ Why: `ld.lld --entry _start -o <exe> obj libc.so.6` produced entry 0x0
@ ("cannot find entry symbol _start") - such a binary faults before main()
@ (f3-run5: two "Segmentation fault" lines where the RCT listing should have
@ been). A shipped-library build has the same problem (.so files get an entry
@ from their own crt/libc); a standalone ARGV helper needs an actual start
@ routine. This is the glibc ARM sequence:
@     _start: pop {r0}; mov r1, sp; and r2, sp, #7; push {r2,r3}; ...
@             then call __libc_start_main(main, argc, argv, init, fini, ...)
@   init/fini are 0 here (the guest libc has no __libc_csu_* to point at, and
@   this helper needs no constructors).
@   r0 after pop = main, sp = &argv[0].
    .syntax unified
    .text
    .global _start
    .type _start, %function
_start:
    pop     {r0}            @ argc of the kernel's initial stack -> main
    mov     r1, sp          @ argv = &argv[0] (skip argc)
    and     r2, sp, #7      @ stack alignment guard (glibc ARM start.S)
    push    {r2, r3}
    mov     r3, #0
    push    {r3}            @ rtld_fini = NULL
    push    {r3}            @ stack_end = NULL
    mov     r3, #0          @ init = NULL (libc's own constructors still run)
    mov     r4, #0          @ fini = NULL
    bl      __libc_start_main
    pop     {r3}
    bl      abort
    .size _start, .-_start
    .section .note.GNU-stack,"",%progbits
