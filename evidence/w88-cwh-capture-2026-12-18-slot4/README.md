# w88-cwh-capture-2026-12-18-slot4 — cwh_capture signal-11 fix, runtime-verified

**When:** 2026-12-18 ~00:33–00:41 local · **slot:** 4 (only slot used) ·
**commit:** `12f4d0d7` · **command:**

```sh
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=4 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_ASSETS=/Users/marko/Documents/peugeot NAC_FULLOS_CARPLAY_HARNESS=1 \
NAC_FULLOS_QUIET=1 NAC_RT_QUIET_KERNEL=1 \
sh tools/qemu_gate.sh python3 -u tools/stock_full_boot.py \
  --evidence evidence/w88-cwh-capture-2026-12-18-slot4 --timeout 900
```

**Verdict: the cwh_capture signal-11 crash is FIXED and runtime-verified.**

Console evidence (`console.log`, verbatim):

```
CWH CAPTURE af_packet=1 bin=/tmp/nac/cwh_capture secs=15 out=/run/carplay-wireless/mdns.cap
CWH CAPTURE_RESULT_BEGIN
CWH_S1
CWH_S2
COUNT sent=0 rcvd=0 syn=0 other=0 secs=15.1 iface=eth0 group=224.0.0.251
CAPTURE_EXIT pid=1303 rc=0
CWH CAPTURE_STATUS state=complete rc=0
CWH CAPTURE_RESULT_END
```

- `CWH_S1` / `CWH_S2` are raw-syscall markers written by the new `_start`
  (entry reached / main returned) — they prove the process now runs through
  `main` to completion instead of faulting at entry.
- `COUNT … secs=15.1` — the AF_PACKET capture ran its full window and printed
  its summary line; `CAPTURE_EXIT rc=0` and `CAPTURE_STATUS state=complete
  rc=0` — clean exit, no signal.
- Honest negative: `sent=0 rcvd=0` — no mDNS/AirPlay frames appeared on the
  wire during the window even though `mdnsd` was active
  (`CWH PREREQUISITES mdnsd=active … airplay_conf_bind=0`). The wireless
  harness itself did not reach READY in this lane; that is a separate,
  pre-existing harness-lane result, not a capture-helper failure.

## Background (why two fix attempts)

1. Original binary was linked `-e main` (no `_start`): ld.so entered `main`
   with the kernel argument stack unread → wild `strcmp` → SIGSEGV.
   Proven offline: old `e_entry` equalled `main`'s symbol value; no `_start`
   symbol; no `__libc_start_main` reference.
2. First fix (`e68c160c`) routed entry through `__libc_start_main`
   (nac_ptrace.c idiom). Offline-verified, but the gated run still showed
   `CAPTURE_EXIT rc=139` with the rebuilt binary verified packed
   (sha `2abb0810…` inside `rt-stock-full.cpio.gz`) — the crash moved into
   the libc-init path at entry in this guest.
3. Final fix (`12f4d0d7`, this run): self-contained `_start` — raw-syscall
   markers, argc/argv from the kernel stack, `main` called directly via a
   PC-relative `blx` (no PLT, no dynamic relocation), explicit `fflush(NULL)`,
   raw `exit_group`. No libc-initialization dependency remains.

## Boot integrity

- `qemu-argv.txt`: `snapshot=on` on the rootfs drive, `-smp 1`.
- Rootfs SHA-256 before/after: `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d`
  (matches the pinned pristine image; independent post-run `shasum` identical).
- Boot summary: `result: PASS`, `report-done` after 72 s, 1 failed unit
  (`bluetooth.service`, pre-existing in this lane).
- Cleanup: slot-4 gate lock released, no QEMU left from this run
  (verified `pgrep -x qemu-system-arm` after exit; remaining QEMUs belong to
  other agents' slots).

## Separate observation (not fixed here, shipped binary)

`crashes.tsv` records a SIGSEGV in the **shipped** CarPlayApplication in this
display=0 harness lane: `pid=3892 signal=11 pc=37686820 lr=019d2a30` at guest
time ~124 s (kernel: `Exception: Occurred for PID 3892 (…CarPlayApplication…)`).
In the display=1 S3 lane (evidence/w88-carplay-s3-2026-12-18-slot4) the same
shipped app stays alive but idle and never registers
`com.ovip.carplay.CarPlayQtService`. No shipped byte was modified; this is
recorded as evidence for the S3 ownership investigation.

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
