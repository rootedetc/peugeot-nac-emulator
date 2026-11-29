# probe-a6 — NO-CLAIM for the master; the crash question is ANSWERED (harness limits)

2026-11-29, slot 3, port 5755, `NAC_RT_SMP=1`, `--alternative A`.

## Proven (markers from `guest-console.log`)

- entry handshake: `guest confirmed the entry (NAC_ROOTFS_OK) after 548 bytes`
- guard ran to verdict: `NAC_MASTER_START attempt=1` … `NAC_MASTER_WAIT owned=0
  wait=60s attempt=1` → `NAC_MASTER_RETRY reason=not_owned attempt=2` →
  `NAC_MASTER_START attempt=2`
- `NAC_RT_CRASH sig=11 pc=34f49eac lr=35074e18 sp=748f2aa8 fault=000001ce
  pc in /lib/ld-linux-armhf.so.3 (base 0x34f40000)` / `NAC_RT_CRASH_LR in
  /lib/libc.so.6`, immediately after `NAC_RT_BRIDGE_LOADED` and ~60 s after the
  master start.

## No-claim (stated plainly, as asked)

- **Which pid does the crash reporter name?** None. `NAC_RT_CRASH` carries no
  pid field, so the report cannot be attributed to the master. It is consistent
  with "some process died at process exit (loader/libc teardown)", which is what
  a killed attempt-1 master would look like, but that is an inference, not a
  measurement.
- **Master pc/wchan from the SIGUSR1 dump:** none captured. `MS_DUMP*` = 0,
  `NAC_MASTER_CALL_MS` = 0, `NAC_MASTER_TIMING_READY`/`NAC_MASTER_DUMP_READY` = 0.
  The observers never loaded into the master.
- **Was the master ifself the ld.so crash?** Unknown — cannot be answered with
  this evidence (see above).

## Why the observers produced nothing (harness, found this run)

1. `NAC_RT_HMI_TAIL=0` (set by this lane to protect the UART) means the guard's
   master log is NOT streamed to the console; the observers' markers go to the
   master's stderr, i.e. into `/tmp/nac-hmi-master.log`, which never leaves the
   guest.
2. The `NAC_MASTER_PRELOAD` hand-off / `NAC_MASTER_DUMP_ON_STALL` are not in
   `tools/qemu_rt3.py`'s forwarded-env whitelist and are not written into
   `/tmp/nac-tile-diag.env`, so the guest-side `hmi-start.sh` never saw them.

Both are fixable host-side (whitelist the two env keys, and flush the probe's
markers to `/dev/console`). Neither was changed this evening: the owner is
asleep and no further slot may be spent.

`vehicle_tested=false`, `installable=false`.
