# B8 startup portfolio variant C — stock AFW path, rebuilt shim, one boot

**Lane:** `zeron/orch-spec-startup-c` · **commit:** `4716761` · **date:** 2026-12-06
· **mode:** one gated runtime boot (slot 3, port 5755) + offline shim checks.
**Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/QML binary
byte edited; QEMU `snapshot=on`. One observation, not a reliability result.

## What was asked and what ran

Requested variant: `NAC_RT_AFW_NATIVE=0`, `NAC_RT_AEC_DEBUG=1`, crash preload;
capture `NAC_MASTER_WAIT owned` and any AFW crash; contrast with variant A.

Ran (full command and raw markers in
[`evidence/master-stall-2026-12-06/probe-spec-c1/README.md`](../../evidence/master-stall-2026-12-06/probe-spec-c1/README.md)):

```
NAC_QEMU_SLOTS=10 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=1 NAC_RT_AFW_NATIVE=0 NAC_RT_CRASH_PRELOAD=1 \
NAC_MASTER_OWN_WAIT_SECS=180 NAC_MASTER_SVC_WAIT_SECS=0 NAC_RT_HMI_TAIL=0 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E --evidence evidence/master-stall-2026-12-06/probe-spec-c1 \
  --timeout 1200
```

The guest marker `NAC_RT_AFW_NATIVE_DISABLED (stock AFW startup; forged reply
primary)` + `NAC_RT_AFW_INIT_ENV=0` confirms the real stock `ApplicationFwkCore`
started with the shim's interposers loaded and the native constructor disabled.
`NAC_RT_AEC_DEBUG=1` is inert in `hmi` mode (the AEC debug service is armed only
in `app`/`combined`), so this is the real-AFW stock lane. If the portfolio
meant `AEC_DEBUG=1` to replace the AFW with the debug service, that would need
`NAC_RT_MODE=app|combined`; this boot did not test that lane.

Before the boot the runtime was rebuilt (`NAC_RT_MINIMAL=1 python3
tools/prepare_rt.py`). The rebuilt shim is
`sha256 d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`
(not the old `-2` artifact `535bdc57…a76319`). `tests/test_afw_init.py` (17
tests) passes and the built shim encodes `-1` (`mvn r0,#0`) before the four
`dlsym` PLT calls. `emulator-rt/build/bridge.o` was reverted (the minimal build
object is not the tracked full-build object).

## Result

**Master:** `NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=833 lived=0
comm=UIFwkMasterProc`. `org.ovip.uifwk` was not owned. The master was **alive**
at the verdict — `NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=833`
— before the guard's deliberate attempt-2 kill. The `lived=0` is a guard false
negative: `hmi-start.sh` compares `comm` to the 16-character
`UIFwkMasterProce`, but Linux truncates `comm` to 15 characters; the observed
`UIFwkMasterProc` can never match.

**AFW:** the `34f49eac` loader fault is **gone** (0 occurrences) with the fixed
shim. The AFW still dies from a different fault, twice:

```
NAC_RT_CRASH sig=11 pc=3637d858 lr=36376c50 sp=7ee10748 fault=0000000b
             pc_sym=_ZNK12QDBusMessage7serviceEv+0x8 in /usr/lib/libQt5DBus.so.5
NAC_RT_CRASH_LR sym=_ZN22QDBusConnectionPrivate18sendWithReplyAsyncE…+0x94
NAC_MASTER_WATCH died at=0s name=ApplicationFwkCore pid=627
```

The line is the AFW framework channel (`/tmp/nac-hmi-framework.log`), so it is
AFW process-level; it carries no pid tag.

The AFW was already gone at the master start: `NAC_MASTER_CENSUS attempt=1 …
appfwk=` (line 437) has no AFW pid. The AFW death is therefore *before* the
master's 60 s non-ownership window, not a consequence of it. In `hmi` mode the
AFW is the normal owner of the AFW extensions (including
`com.ovip.afw.ProfileManagement`), and the guard's mock wait is `app|combined`
only (`NAC_MASTER_MOCK_WAIT done=1 mode=hmi`). A missing ProfileManagement owner
is a plausible dependency of the master's `libUserSwitchDetection` init, but
this boot did **not** probe that name; it is an inference, not an observation.

## Contrast with variant A

Variant A = `zeron/orch-b8-stall` `evidence/master-stall-2026-12-06/probe-a1/`
(old `-2` shim, alternative A, same stock AFW path):

| | variant A | variant C (this run) |
|---|---|---|
| AFW `34f49eac` | present (3) | **absent (0)** |
| AFW fault seen | `ld-2.18.so` loader | `libQt5DBus` `QDBusMessage::service()+0x8` (2) |
| `NAC_MASTER_WAIT` | `owned=0` attempt 1 and 2 | `owned=0` attempt 1 (60 s) |
| master liveness | observer self-crash `76f50628`; attempt 2 gone | alive at verdict, then retry-killed |
| observer self-crash | yes | none (alternative E) |

**Reading:** the rebuilt `RTLD_NEXT=-1` shim removed the AFW loader fault in this
boot but did **not** restore master ownership. B8 is not explained by
`34f49eac` alone. The remaining QtDBus null-deref is an observation, not a
proven cause of the master's non-ownership. The runs differ in observer set
(A: timing+dump; C: stock guard only), so this is a contrast, not a controlled
one-variable A/B.

## Instrument limits (must travel with the result)

- `NAC_RT_CRASH_PRELOAD=1` did not reach the guest: `tools/qemu_rt3.py` forwards
  only its explicit `NAC_RT_*` suffix list, which omits `CRASH_PRELOAD`; `hmi`
  mode also never consumes it. The requested crash-preload half is
  **NO-CLAIM_INSTRUMENT**. The AFW crash above came from the bridge reporter.
- `NAC_MASTER_OWN_WAIT_SECS=180` / `NAC_MASTER_SVC_WAIT_SECS=0` were not
  forwarded either (no `NAC_MASTER_*` suffix); the run used the default 60 s.
- Alternative `E` was chosen because `main` lacks the `01bdd2e` dump-observer
  fix; the old observer self-crashes the master, so no master dump is claimed.

## Verdict

| item | verdict |
|---|---|
| gated boot + requested markers captured + clean teardown | **PASS** (one observation) |
| `org.ovip.uifwk` ownership for this variant | **NO-CLAIM / not achieved** (`owned=0`) |
| `34f49eac` AFW loader fault | observed **gone** with the rebuilt `-1` shim (single boot) |
| remaining `3637d858` AFW fault and B8 causality | **no-claim**; next observation needs the fixed dump observer and a pid-tagged channel |
| crash preload | **NO-CLAIM_INSTRUMENT** (not forwarded; inert in `hmi`) |

No claim about boot reliability, B8 root cause, the AFW fix's sufficiency, or
any on-vehicle/installable behaviour. Next discriminating step: land the
`01bdd2e` observer set + `NAC_MASTER_FAULT` forwarding on the run branch, add
`CRASH_PRELOAD`/`MASTER_OWN_WAIT_SECS` to the `qemu_rt3` suffix list, then one
gated boot with a pid-tagged AFW and master fault channel.
`vehicle_tested=false`, `installable=false`.
