# W87 PLT and return witness, 2026-12-16

One A0 slot 5 snapshot in /tmp/w87-plt.TYHx3V with 459ed0db,
the wide run.sh and probe.py, and NAC_STOCK_AEC_TRACE=1.
[Ordered subset](plt-order.txt) from witness/home-trace.local.
Reject counts are cumulative powers of two per site across mappings,
including unrelated opcode matches. They cannot identify a caller.

Stock libControlService.so SHA-256
269d21d02b4560aaeafbddb67cee5e2119f653c38618f165d21840ebff72671d.
LLVM objdump -d and -R show +ad7c stores r9 at [sp], +ad80..88
pass this in r0 and the aligned unsigned long long in r2:r3.
r1 is an alignment gap. +6e80 saves nine words and allocates 2148
bytes, +6e9c saves r2:r3 and +6eb4 reads the indirect context from
[sp+0x888]. Saved LR is at +0x884. +6f4c takes the nonzero ID
branch to +70cc. Zero instead signals error 3 and rejoins at +6fac.
Both paths reach applicationIdAvailable and can forward the update.

Positive control with hmi=0, calls=0 and bias 73c18000. The +ad8c
BL enters +5b08. At +5b10 the R_ARM_JUMP_SLOT at +16400 still
points to PLT0 (+5800). At +6e80 the slot reads 73c1ee80.
SP 7ee1f368, self 0158c500, ID 0x1e and context 7ee1f374 match
across the transfer. LR 73c22d90 survives as saved LR through
+6fec. Update entry LR is +6ff0. The pop at +7044 resumes at
+ad90 with restored SP, then branches to +acb8. CPU migration
does not break this chain.

InternalApp PID 2558 received both HOME signals (50810 and 60044 ms).
After the matching metadata event, dispatch and PLT callbacks rejected
the earlier control's translated pages, as did context and forward.
Continuation rejected the second mapping's page. This is consistent
with translation reuse across mappings. Neither the actual destination
nor the return for InternalApp is established. No SystemState inference
or startup change is justified. Both HOME handlers took gate to return.
Pre-3 and post-3 show LOADING and Empty list. Six tiles remain absent.

Follow-up 0a3d83ef adds separately labeled return-chain candidates on
page rejection. Require matching ABI values, GOT, saved LR, restored SP
and executable fingerprints before attribution. Residual SP-4 after pop
alone is insufficient. Five firmware-backed host tests passed for each
revision. Only 459ed0db ran in the guest. The next check needs a fresh
gated snapshot with the candidate logic.

Launcher exit 0. P0 passed with sustained-causal tablet input.
External and witness rootfs SHA-256 before and after matched
6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d.
process-during.txt confirms snapshot=on. cleanup.txt confirms all four
PIDs gone, slot 5 free and no qemu-system-arm. vehicle_tested=false,
installable=false.
