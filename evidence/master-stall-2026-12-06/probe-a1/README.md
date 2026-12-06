# Master-stall probe — 2026-12-06 run (slot 1, B8 attribution attempt)

One bounded gated boot, owner-approval DECISION 2 (board §7.4). Command:

```
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=1 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_MASTER_MAPS_DUMP=1 sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative A --evidence evidence/master-stall-2026-12-06/probe-a1 --timeout 1200
```

`host_class=owner-mac qemu=11.1.4 slot=1`. W8 ran its boot pair on slot 2 at the
same time (accepted by its quiet-window rule). QEMU `snapshot=on`, read-only
observers, `vehicle_tested=false`, `installable=false`.

## Result

**B8 reproduced.** Both guard attempts never owned `org.ovip.uifwk`:

```
NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=834 lived=0 comm=?
NAC_MASTER_WAIT owned=0 wait=60s attempt=2 pid=1328 lived=0 comm=?
```

Attempt 2 is the clean observation: the early-dump subshell reported
`NAC_MASTER_DUMP_EARLY gone pid=1328 n=1` **before** it sent any signal, and the
maps sampler reported `NAC_MASTER_MAPS_GONE pid=1328 after=3s`. So the master
died without any observer signal; the non-ownership is not caused by the probe.

**The dump captured nothing, and the reason is a real bug** (fixed after this
run): `libNacMasterStallDump.so` installed its SIGUSR1 handler with `signal()`,
which is a one-argument handler. The third argument is therefore not a
`ucontext_t`; after the offsets were corrected to `+0x54/0x58/0x5c` the reader
dereferenced the bogus pointer and the master died inside the observer:

```
NAC_MASTER_DUMP_EARLY signalled=1 pid=834 n=1
NAC_MASTER_DUMP_EARLY gone pid=834 n=2
NAC_RT_CRASH sig=11 pc=76f50628 lr=76f50628 sp=7ec8b5f8 fault=0000025c
             pc in /tmp/nac/libNacMasterStallDump.so (base 0x76f40000)
```

`0x76f50628 - 0x76f40000 = 0x10628` (the word load) and `0x25c - 0x5c = 0x200`
(the bogus context pointer). With `signal()` the "context" was whatever r1/r2
held; the earlier 2026-12-04 values were readable garbage for the same reason.
Fix in the parent commit: install with `sigaction(..., SA_SIGINFO)`.

## Crash signature (kept no-claim for process attribution)

Every attempt's reporter printed the same fault (no pid/comm in this reporter
build):

```
NAC_RT_CRASH sig=11 pc=34f49eac lr=35074e18 sp=74935aa8 fault=000001ce
             pc in /lib/ld-linux-armhf.so.3 (base 0x34f40000)
NAC_RT_CRASH_LR in /lib/libc.so.6 (base 0x34f70000)
```

Static rebase (firmware pins in `../master-stall-2026-12-04/README.md`):

- `ld-2.18.so+0x9eac`, instruction `ldr r12, [r4]`, with `r4 = 0x1ce` — i.e. a
  list/table walk dereferencing a 0x1ce pointer (the fault address). The
  surrounding code is a byte-wise hash loop seeded `0x1505` (`h*33 + c`), which
  is the loader's name-hash path.
- caller `libc-2.18.so+0x104e18`, the return address after a `blx` through a
  GLRO hook inside the `_dl_find_dso_for_object` → `blx` dynamic-linker entry
  (dynsym in this libc is sparse: the enclosing named symbol is only
  `__libc_dlclose` at `0x35074cf4`, so the exact libc function is **no-claim**).

**Attribution no-claim:** the reporter line names no pid/comm, and
`NAC_MASTER_WATCH died at=0s name=ApplicationFwkCore pid=628` shows another
HMI process died at the same moment. The identical `sp=74935aa8` on repeated
lines suggests one process image, but that is inference. Next run must carry a
pid/comm-tagged fault (alt F `nac_master_fault.c`, or the newer
`libNacCrash.so`) before saying which process hit `ld.so+0x9eac`.

## Maps sampler

Worked as designed at 1/3/6 s for pid 834: master `0x00008000-0x00055000`,
`ld-2.18.so` `0x34f40000+`, `libHMIUtils.so.1.0.0` `0x37540000+`, later
`libQt5Core` `0x35c00000+`. Gap found: the grep omitted `libc.so.6` (it matched
`libc-` only), and the probe did not copy maps into `probe.json`; both fixed in
the parent commit (`libc[-.]`, `"maps"` field).

## Next discriminating observation

Re-run the same command with the fixed observer. Success = an `MS_DUMP_ONE`
whose `pc` falls inside a mapped `r-xp` range from the same process's maps, plus
at least one `MS_DUMP_THREAD` row naming a real `wchan`. If the master is
already dead at 1 s, use alt F so the fault observer (pid-tagged) captures the
`sig=11` context instead. Either way B8 stays "reproduced, not eliminated".
