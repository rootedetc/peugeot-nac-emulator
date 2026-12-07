    .text
    .arm
    .p2align 4
    .global nac_holder_trace_enter
    .hidden nac_holder_trace_enter
    .type   nac_holder_trace_enter, %function
nac_holder_trace_enter:
    push    {r4, r5, lr}
    sub     sp, sp, #12
    mov     r4, lr
    sub     r5, r4, #4              @ the site's own address
    ldr     r4, .Lgate_got          @ GOT slot -> g_tr_gate_va
    ldr     r4, [r4]
    cmp     r5, r4
    beq     .Lgate
    ldr     r4, .Lfd04_got
    ldr     r4, [r4]
    cmp     r5, r4
    beq     .Lfd04
    @ a site we did not install: refuse loudly
    mvn     r0, #0
    add     sp, sp, #12
    pop     {r4, r5, pc}

.Lgate:
    bl      nac_holder_trace_gate_body
    ldr     r5, .Lgate_got
    ldr     r5, [r5]
    add     lr, r5, #4              @ continue the shipped body at +4
    add     sp, sp, #12
    pop     {r4, r5, pc}

.Lfd04:
    bl      nac_holder_trace_fd04_body
    add     sp, sp, #12
    pop     {r4, r5, pc}

    .p2align 2
.Lgate_got:
    .word   g_tr_gate_va(GOT)
.Lfd04_got:
    .word   g_tr_fd04_va(GOT)
    .size   nac_holder_trace_enter, . - nac_holder_trace_enter
