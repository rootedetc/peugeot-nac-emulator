# Master-stall probe — startup portfolio variant C (stock AFW path)

One gated boot on the owner Mac, lane `zeron/orch-spec-startup-c`, commit
`4716761`. Alternative `E` (stock guard markers; no master observers) with the
rebuilt `RTLD_NEXT=-1` AFW shim.

**Honesty:** `vehicle_tested=false`, `installable=false`. QEMU `snapshot=on`
(`tools/qemu_rt3.py` `-drive … snapshot=on`); no firmware/NAND/eMMC/SWL write;
no shipped byte edited. This is one observation, not a reliability result.

## Exact command

```
NAC_QEMU_SLOTS=10 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=1 NAC_RT_AFW_NATIVE=0 NAC_RT_CRASH_PRELOAD=1 \
NAC_MASTER_OWN_WAIT_SECS=180 NAC_MASTER_SVC_WAIT_SECS=0 \
NAC_RT_HMI_TAIL=0 \
sh tools/qemu_gate.sh python3 tools/master_stall_probe.py \
  --alternative E \
  --evidence evidence/master-stall-2026-12-06/probe-spec-c1 \
  --timeout 1200
```

Gate slot 3, stream port 5755 (slots 1/2 were held by the sibling startup-b and
home-a lanes at launch). Host: owner Mac, Darwin 27.0.0 arm64, 24 GiB / 10
cores. QEMU 11.1.4.

## Preflight

See [`preflight.txt`](preflight.txt).

| artifact | sha256 |
|---|---|
| `emulator-rt/guest/libNacAfwInit.so` (rebuilt) | `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea` |
| `emulator-rt/guest/libNacCrash.so` | `f849a8320862973e56f0d8a771305bb2d2c6e271cb1fd5f798eb51df235ac6e5` |
| `emulator-rt/images/rt.cpio.gz` | `db05ab86190755c27e7b714659e33abd8c2441bf48763a93e39d4f7c70c5523f` |
| `firmware/…/rootfs-sd.img` (read-only) | `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d` |

The rebuilt shim is not the old `-2` artifact (`535bdc57…a76319`). The host
tests (`tests/test_afw_init.py`, 17 tests) and a byte check of the built shim
(`mvn r0,#0` = `-1` before the four `dlsym` PLT calls) pass; see the lane report
`notes/re/b8-startup-variant-c-2026-12-06.md`.

## Result — `NAC_MASTER_WAIT` (guest-console.log:467)

```
NAC_MASTER_WAIT owned=0 wait=60s attempt=1 pid=833 lived=0 comm=UIFwkMasterProc
```

- `owned=0`: `org.ovip.uifwk` was **not** owned within the attempt-1 window.
- The probe stops at the first verdict, so attempt 2 is partial context only.
- `lived=0` is a **guard false negative, not a death proof**:
  `hmi-start.sh:498` compares `/proc/<pid>/comm` to the 16-character string
  `UIFwkMasterProce`; Linux truncates `comm` to 15 characters, and the observed
  value is exactly `UIFwkMasterProc`. The liveness watcher sampled the same pid
  alive immediately after the verdict, before the deliberate retry kill:

```
NAC_MASTER_WATCH alive at=0s name=UIFwkMasterProcess pid=833     (line 470)
```

So in this boot the master was **alive but not owning** at the 60 s verdict.

`probe.json` lists the verdict twice because the probe concatenates the private
run-dir console and the evidence copy in `_finish`; the console of record has a
single attempt-1 `NAC_MASTER_WAIT` line.

## Result — AFW (stock path, rebuilt shim)

```
NAC_RT_APP_SERVICES_SKIPPED mode=hmi                             (line 427)
NAC_RT_AFW_NATIVE_DISABLED (stock AFW startup; forged reply primary)  (line 428)
NAC_RT_AFW_INIT_ENV=0                                            (line 429)
NAC_RT_AFW_INIT_PRELOADED                                        (line 430)
NAC_AFW_INIT_CTOR_BEGIN / NAC_AFW_INIT_DISABLED trigger=constructor /
NAC_AFW_INIT_CTOR_END                                            (lines 440-442)
NAC_RT_BRIDGE_LOADED                                             (line 443)
```

The AFW is the real `ApplicationFwkCore` with the shim's four pass-through
interposers loaded and the native 8-extension constructor disabled. The loader
fault is **gone** (`34f49eac` occurrences: **0**). A different AFW fault appears:

```
NAC_DBUS_CALL svc=org.freedesktop.DBus … method=RequestName      (line 464)
NAC_RT_CRASH sig=11 pc=3637d858 lr=36376c50 sp=7ee10748 fault=0000000b
             pc_sym=_ZNK12QDBusMessage7serviceEv+0x8 in /usr/lib/libQt5DBus.so.5
NAC_RT_CRASH_LR sym=_ZN22QDBusConnectionPrivate18sendWithReplyAsyncE…+0x94 in /usr/lib/libQt5DBus.so.5
                                                                  (lines 465-466)
NAC_MASTER_WATCH died at=0s name=ApplicationFwkCore pid=627      (line 473)
```

The same `3637d858` fault repeats for the attempt-2 window (lines 477-478). The
crash line is captured inside the AFW framework log channel
(`/tmp/nac-hmi-framework.log`); it carries no pid, so the process-level
attribution is the framework channel plus `NAC_MASTER_WATCH died …
ApplicationFwkCore pid=627`, not a pid-tagged fault report.

The AFW was already gone at the master start: `NAC_MASTER_CENSUS attempt=1 …
appfwk=` (line 437) has no AFW pid. The AFW death is therefore before the
master's 60 s non-ownership window. In `hmi` mode the AFW normally owns the AFW
extensions (including `com.ovip.afw.ProfileManagement`), and the guard's mock
wait runs only in `app|combined` (`NAC_MASTER_MOCK_WAIT done=1 mode=hmi`).
Missing ProfileManagement ownership is a *plausible* master dependency, but this
boot did not probe that name: inference, not observation.

## Instrument scope — what did *not* run

- **`NAC_RT_CRASH_PRELOAD=1` did not reach the guest.** `tools/qemu_rt3.py`
  forwards only the `NAC_RT_*` names in its explicit suffix list (around lines
  1291-1330); `CRASH_PRELOAD` is not in it. Independently, the `hmi` mode does
  not consume the knob (`rt-start.sh` uses it only in the `app`/`combined`
  lanes). The AFW crash above therefore comes from the bridge's crash reporter
  in the framework channel, not from `libNacCrash.so`. The crash-preload half of
  the requested variant is **NO-CLAIM_INSTRUMENT**.
- **`NAC_MASTER_OWN_WAIT_SECS=180` and `NAC_MASTER_SVC_WAIT_SECS=0` did not
  reach the guest** for the same reason (no `NAC_MASTER_*` names in the suffix
  list). The run used the guard default `60 s`; the verdict is a valid 60 s
  result, not a 180 s one.
- `NAC_RT_AEC_DEBUG=1` was forwarded and is **inert in `hmi` mode** by design:
  the AEC debug service is armed only in the `app`/`combined` branches
  (`hmi-start.sh` lines 788-796, 884-887), and the stock AFW path shows
  `NAC_RT_APP_SERVICES_SKIPPED mode=hmi`. This run is the real-AFW stock lane
  with `NAC_RT_AFW_NATIVE=0`, matching the script's own marker text. If the
  portfolio intended `AEC_DEBUG=1` to *replace* the AFW with the debug service,
  that requires `NAC_RT_MODE=app|combined`; this boot did not test that lane.
- Alternative `E` was used instead of `A` because `main` does not contain the
  `zeron/orch-b8-stall` `01bdd2e` dump-observer fix; the old observer
  self-crashed the master at `pc=76f50628` in the variant-A probe-a1 run. No
  master dump is claimed here; there is no `MS_DUMP_*` evidence in this run.

## Contrast with variant A (probe-a1, 2026-12-06)

Variant A evidence: `origin/zeron/orch-b8-stall`
`evidence/master-stall-2026-12-06/probe-a1/` (old pre-fix shim, alternative A,
same stock AFW path):

| observation | variant A (old `-2` shim) | variant C (this run, `-1` shim) |
|---|---|---|
| AFW loader fault `pc=34f49eac` / `fault=000001ce` | present (3 lines in its guest console) | **absent (0)** |
| AFW fault actually seen | `34f49eac` (`ld-2.18.so`) | `3637d858` (`libQt5DBus.so.5`, `QDBusMessage::service()+0x8`, fault `0xb`), 2 reports |
| `NAC_MASTER_WAIT` | `owned=0 wait=60s attempt=1 pid=834 lived=0 comm=?`; attempt 2 also `owned=0` | `owned=0 wait=60s attempt=1 pid=833 lived=0 comm=UIFwkMasterProc`; attempt 2 partial |
| master liveness | attempt 1 killed by the observer self-crash `76f50628`; attempt 2 `DUMP_EARLY gone` / `MAPS_GONE` | alive at the verdict (`NAC_MASTER_WATCH alive at=0s … pid=833`), then deliberately killed for the retry |
| observer self-crash | `pc=76f50628` in `libNacMasterStallDump.so` | none (alternative E, no dump observer) |

**Reading.** The rebuilt `RTLD_NEXT=-1` shim removed the AFW loader fault in
this boot, but master ownership is still `0` at 60 s. B8 is therefore **not
explained by `34f49eac` alone**; the remaining AFW fault is a separate QtDBus
null-deref and is not proven causal for the master's non-ownership. The two
runs differ in observer set (A had timing+dump; C had the stock guard only), so
this is a contrast of observations, not a controlled A/B of one variable.

## Verdict

- **Run validity: PASS** — one gated boot, real guest entry, `NAC_MASTER_WAIT`
  and the AFW framework-channel crash captured, no QEMU or gate lock left.
- **Startup ownership: NO-CLAIM** — `owned=0`; the variant does not restore
  `org.ovip.uifwk` ownership.
- **AFW loader fault: observed gone in this boot** (single observation; the
  fix's general sufficiency is not claimed).
- **Remaining AFW `3637d858` fault: observation only** — cause and relation to
  master ownership unproven.
- **Crash preload: NO-CLAIM_INSTRUMENT** — host env was not forwarded and is
  inert in `hmi` mode.

## Cleanup

```
pgrep -fl '[q]emu-system-arm'          -> empty
ls -d /tmp/nac-qemu-gate.lock*         -> empty
```

Both other lanes' slots were also released by the time the run ended. No
firmware image or shipped byte was modified; only the emulator-side rebuilt
shim and this evidence are part of the change.
