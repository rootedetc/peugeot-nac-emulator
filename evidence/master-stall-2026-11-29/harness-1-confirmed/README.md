# harness-1 — the console handshake is STABLE (alternative E, no observers)

2026-11-29, slot 3, port 5755, `NAC_RT_SMP=1`, `--alternative E --harness-only`.

**Proved:** the guest entry handshake confirmed on attempt 1/3 after 548 bytes
(`qemu_rt3`: `guest entry: attempt 1/3: guest confirmed the entry
(NAC_ROOTFS_OK) after 548 bytes`), the guest's own console shows `NAC_ROOTFS_OK`
and `NAC_HMI_START_BEGIN`, 462 lines / 29 KB of guest console captured. No
`[Errno 32] Broken pipe`. So probe-a5's broken pipe was an incidental serial
failure, not a systematic harness break.

**Corrected in `probe.json`:** the probe first reported `harness_confirmed=false`
because it searched only the guest/evidence consoles, while qemu_rt3's verdict
line lives in `lane-stdout.log`. Both consoles contain `NAC_ROOTFS_OK`; the
`correction` field says so. The probe now reads `lane-stdout.log` too (commit
with this file).

**Observed on this boot (not a probe-A verdict — no observers were loaded):**

- the boot ran past the harness-only stop (my stop condition could not fire
  while it searched the wrong file), which is why the guard reached its verdicts;
- `NAC_MASTER_WAIT owned=0 wait=60s attempt=1` → `NAC_MASTER_RETRY` →
  `NAC_MASTER_START attempt=2`;
- **`NAC_RT_CRASH sig=11 pc=34f49eac lr=35074e18 fault=000000ce pc in
  /lib/ld-linux-armhf.so.3 (base 0x34f40000)`, LR in libc** — a SIGSEGV inside
  the dynamic loader, recorded by the lane's own crash reporter at ~60 s.

That crash is the first concrete lead of this task: a signal 11 in
`ld-linux-armhf.so.3` while the master's round was in flight is a plausible
mechanism for "RequestName sent, never answered, process silently stops
observing". It is recorded as an observation, **not** attributed to the master
(the reporter does not name the pid), and it is exactly what the probe-A dump
inside the master will disambiguate.

`vehicle_tested=false`, `installable=false`.
