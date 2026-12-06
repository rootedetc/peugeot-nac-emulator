# HOME discriminator 1b — labelled `CommandManager::commandReceived` — NO-CLAIM

**Lane:** `zeron/orch-home-cmdmgr-shim` (worktree `b7cbce/orch-home-cmdmgr-shim`),
base merge `715d8216` (merged HOME instrumentation), driver `f79d2255`, evidence
commit `b2e2eee`.
**Date:** 2026-12-06 · **One gated boot** on slot 3 (ports 5755+), released.
**Scope:** Apps tile only. The question is whether the vehicle-shaped five-byte
HOME frame delivered through the exact stock method `CommandReader` calls —
`CommandManager::commandReceived(InputCommand const&)` — produces a **counted**
carousel `requestShow` on the AFW-native startup baseline.

**Safety:** `vehicle_tested=false`, `installable=false`. QEMU `snapshot=on`;
rootfs sha256 identical before/after (`6c83c8b1…56387d`); no firmware/QML/shipped
byte was written. No QEMU or slot lock from this lane remained
(`qemu-after.txt` lists only an unrelated lane's guest; `gate-state-after.txt`
is empty).

## Verdict — NO-CLAIM

The labelled path **executed and dispatched exactly once**, but the HMI exited
139 before any counted carousel `requestShow`. The HOME proof therefore fails
closed: `SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1`.

### What was proven in this boot

| Fact | Marker (console-final.log line) |
|---|---|
| AFW-native startup, master owns `org.ovip.uifwk` on attempt 1 | `NAC_RT_AFW_NATIVE_ENABLED` (:458), `NAC_MASTER_WAIT owned=1 wait=13s attempt=1` (:727) |
| Real Apps open frame from the shipped app | `01-apps-open.png`, 1920×720, `pixels=2560`, bridge+GL swap+stream connected (`runner.log`) |
| The driver is the opt-in labelled stock-frame path | `NAC_HOME_VUC SHIM=1 trigger_cmd=36 frame=0f01240501 method=commandReceived cm=0xe1bbbc real=1` (:2149) |
| The exact stock entry point ran | `NAC_HOME_TRACE trigger_command self=0xe1bbbc bytes=0f012405 hks=1 real=1` (:2151), `event_guard value=1` (:2153) |
| All five shipped filters accepted the carousel line | `NAC_HOME_TRACE trigger_filters … cmd=5 flag=1` (:2155), `filter_ret cmd=5 flag=1 ret=1` (:2157) |
| The stock call returned in the master | `NAC_HOME_VUC DONE SHIM=1 frame=0f01240501 returned=1` (:2159) |
| The injector's D-Bus request was accepted | `NAC_TILE_HK_ENABLE … reply=ok` (:2141), `NAC_TILE_HOME_CMD sent=1 command=36 … reply=ok` (:2161) |
| One `sgnInputCmdReceived` reached the broker bus | `NAC_DBUS_SIGNAL … member=sgnInputCmdReceived` (:2202) |
| No counted carousel show | `SIX_HMI_BASE_COUNT=1` (:2133) → `SIX_HMI_HOME_COUNT=1` (:2249) |
| HMI exit | `NAC_RT_COMBINED_EXIT=139` (:2165) |

The `trigger_command`/`event_guard`/`filter_ret` lines at :2241–:2244 are the
master-log tail re-dump of the same single dispatch (the HMI evidence script
prints the master log); there is **one** `NAC_TILE_HOME_CMD sent=1` and **one**
`sgnInputCmdReceived` bus line in the run. This is a single-command /
single-dispatch observation with no `NAC_HOME_PROBE` double-emit (the earlier
exit-139 runs either used the probe or sent a second candidate), so it isolates
the single dispatch rather than repeating the two-emission confound in
`notes/re/home-exit139-context-2026-12-06.md`.

### What failed

- The HMI-side segment produced **no** `hmi_sig_in`,
  `hmi_restart_timer` or `carousel_cmd` marker (0 occurrences each), even though
  the merged HMI shim was preloaded (`NAC_HOME_TRACE_PRELOAD_HMI=…`,
  `NAC_RT_HMI_CRASH_PRELOAD=1` at :976–:977; the HMI process loaded the shim,
  `NAC_HOME_TRACE loaded=1 pid=1993`). The HMI therefore did not reach its local
  `uifwk::ICommandManager::sgnInputCmdReceived` before dying.
- The HMI log's last lines are the **stock backtracer's own frames**
  (`libHMIUtils.so.1[0x37552ecc]`, `[0x375530cc]`, libc signal restorer,
  `Segmentation fault`; `console-final-end.log:2566-2569`). Per
  `notes/re/home-exit139-context-2026-12-06.md` §2 these resolve inside
  `installBacktracer` and are **not** the fault site. No fault PC/LR was
  captured: the crash reporter logged `NAC_RT_CRASH_HANDLER_ARMED` only, so the
  stock handler won the SIGSEGV.
- The witness itself failed closed for a second, independent reason: its
  console snapshot lagged the serial output, so it did not accept the
  `SIX_HMI_BASE_COUNT` or the `sent=1` marker inside its 15–20 s windows
  (`runner.log`: `HOME command ok=False reply=no-output`,
  `home_show_baseline=0`). The raw console has both lines. This is a harness
  timing observation, not a HOME pass; the counted delta is absent either way.

### Why this is still a useful discriminator

The master/command half of HOME is now proven end-to-end on the AFW-native
baseline with a **single** vehicle-frame dispatch: the labelled
`commandReceived` call runs the shipped `triggerCommand`, the five shipped
filters accept the registered carousel line, and exactly one
`sgnInputCmdReceived` is broadcast. The remaining blocker is on the HMI client
side, **before** its local `uifwk::ICommandManager::sgnInputCmdReceived`:
D-Bus delivery / `ClientId::match` / `SOutputLine`+`SExtraParam` demarshal, or
an unrelated concurrent HMI crash in the same window — the missing HMI marker
does not by itself distinguish those.

### Next discriminating observation

1. Instrument the HMI-side receive path entry
   (`CommandManagerImpl::sltInputCmdReceived` @ `0x376f5f5c`, the `ClientId::match`
   branch and the `SOutputLine`/`SExtraParam` demarshal) with print-only hooks, so
   the crash segment is named rather than inferred from the stock backtracer.
2. Make the crash reporter actually win the HMI SIGSEGV (it only
   `ARMED` here); an `eglCreateWindowSurface` re-arm is present but the stock
   `installBacktracer` still won, so the re-arm point needs re-checking.
3. Fix the witness's console-snapshot lag (baseline/`sent=1` acceptance) before
   the next counted attempt, so a real show is not lost to the 15 s window.
   The fail-closed rule stays: only a strictly larger counted
   `requestShow name=MenuPopup_GeneralMenuLogic.qml` passes.

## Configuration (one gated boot)

| Item | Value |
|---|---|
| gate | `NAC_QEMU_SLOTS=10`, `NAC_QEMU_SLOT_PREF=3` → slot 3, released |
| guest | `NAC_RT_MEM=1G`, `NAC_RT_SMP=1`, `NAC_RT_STREAM_PARK=0` |
| startup | variant A: `NAC_RT_AFW_NATIVE=1`, `NAC_RT_AEC_DEBUG=0`, `libNacAfwInit.so` `d0245bdd…` |
| instrumentation | merged `libNacHomeTrace.so` `5525a012…` (master+HMI), `NAC_RT_CRASH_PRELOAD=1` |
| app data | `NAC_RT_APP_SERVICES=1`, `NAC_W1_BROKER_HOOK=1`, `NAC_RT_SEED_RCT=1`, `NAC_RT_SEED_RCT_FACTORY=1`, `NAC_RT_PCL_FIXTURE=1`, `NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app` |
| HOME | `NAC_HOME_TRACE=1`, `NAC_HOME_HKS=1`, `NAC_HOME_VUC=1`, `NAC_HOME_PROBE=0`, `NAC_HOME_CMD_RETRIES=1` |
| witness | `SIX_TILES=apps`, `SIX_HOME_TRACE=1`, `SIX_BOOT_RETRIES=0`, `SIX_TILE_RETRIES=0`, `SIX_APP_WAIT=300`, `SIX_HOME_WAIT=45`, `SIX_OPEN_SETTLE=25`, `SIX_PREFLIGHT_WAIT=300`, `SIX_DEADLINE=1500` |

Exact command: [`run-home-cmdmgr.sh`](run-home-cmdmgr.sh). Raw witness output:
[`run1/runner.log`](run1/runner.log); full console:
[`run1/console-final-end.log`](run1/console-final-end.log); marker trail:
[`run1/markers-home.txt`](run1/markers-home.txt); summary:
[`run1/summary.json`](run1/summary.json).

## Honesty

Not a stock vehicle ingress (the frame enters through the labelled shim call,
`SHIM=1` on every use), not proof `/dev/vuc_key` RX works in the emulator, not
an all-six HOME pass, and no car was involved. Nothing here is flashable.
