# HOME discriminator 1b — the labelled `CommandManager::commandReceived` path

**Lane:** `zeron/orch-home-cmdmgr-shim` (worktree
`b7cbce/orch-home-cmdmgr-shim`) · **date:** 2026-12-06 · **QEMU:** one gated
Apps boot, recorded in `evidence/home-cmdmgr-2026-12-06/`. Runtime run head
`715d8216`; driver commit `f79d2255`; evidence commit `b2e2eeee`.
**Honesty:** `vehicle_tested=false`, `installable=false`. No firmware/QML/shipped
byte is modified; QEMU runs with `snapshot=on`; the guest shim is an opt-in
`LD_PRELOAD` overlay.

## 0. Verdict

See `evidence/home-cmdmgr-2026-12-06/VERDICT.md` and the current board. This
note records the static rationale and the exact runtime contract; it does not
claim a HOME pass unless the counted carousel `requestShow` delta exists.

## 1. Why this discriminator

The vehicle HOME press is a **five-byte** `uifwk::command::InputCommand`
(`CommandReader` on `/dev/vuc_key` → `CommandManager::commandReceived`). The
stock D-Bus force-input surface only carries a 32-bit int, so the master builds
`{00,00,cmd,00}`; `triggerCommand` then calls
`SSWFilter::setSSWInput(cm+0x1c, byte1, byte2, byte3)` with zeros and the
registered carousel line cannot pass. The earlier VUC run proved the local
`/dev/vuc_key` write is the TX side (`distrib_down`/`rtp_write`) while
`CommandReader` reads RX (`distrib_up`/`rtp_read`), so nothing reached
`triggerCommand` (`notes/re/vuc-key-module-2026-12-06.md`).

Discriminator 1b therefore delivers the same five-byte frame through the
**same shipped method** `CommandReader` calls:
`CommandManager::commandReceived(InputCommand const&)` @ `0x37771d60`
(decomp `hmimaster-full.c:14329-14334`; a 64-byte wrapper that tail-calls
`triggerCommand`).

## 2. Frame

The carousel registers `SInputLine` words
`in=0f000000,00000000,24000000,05000000,00000000` →
`SOutputLine out=20000000,00000000,b2000000` (runtime `reg_input`, main
`nac_home_trace`). `getHnetFlux` reads `+0x8` and `getPressType` reads `+0xc`
(libHmiCommon), so the line carries flux `0x24`, press `5`.

`triggerCommand` loads the SSW filter from frame bytes 1–3 and dispatches byte 3.
The faithful HOME press frame is:

```
{ 0x0f, 0x01, 0x24, 0x05, 0x01 }
  b0 (only logged), steering type 1, hnet flux 0x24, pressType 5, pressed
```

This is the frame the accepted Apps/1a lane also used
(`evidence/app-internet2-2026-12-06/`), where all five shipped filters returned
1 for the carousel line. The earlier `{00,01,00,24,01}` spelling in
`notes/re/home-emit-2026-12-04.md` §3.4 assumed the wrong field order; the
runtime filter logs (filter `+4=1 +8=0x24 +c=5`, carousel line ret=1) determine
the frame used here.

## 3. Shim behaviour (opt-in `NAC_HOME_VUC=1`)

`emulator-rt/guest-src/nac_home_trace.c` (`libNacHomeTrace.so`, preloaded into
the master only under `NAC_HOME_TRACE=1`):

1. `HMIMaster::forceInputNotification(cmd)` is the leaf the stock
   `ClientBroker::sltForceInputNotification` calls.
2. For a HOME request (`0x24` press or `0x20` request) and `NAC_HOME_VUC=1`, the
   driver logs
   `NAC_HOME_VUC SHIM=1 trigger_cmd=… frame=0f01240501 method=commandReceived …`
   and calls the exported `CommandManager::commandReceived(cm, frame)` on
   `HMIMaster+0x2a4`, then logs `NAC_HOME_VUC DONE … returned=1`.
3. The 4-byte broker leaf is skipped for that request (it cannot express the
   frame). The broker slot still produces the D-Bus reply, so the witness sees
   `sent=1 reply=ok`.
4. Every shipped filter still runs; the shim emits no output line, calls no
   carousel/`requestShow`, and draws nothing. The counted
   `NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` delta remains
   the only HOME verdict.

Revert: unset `NAC_HOME_VUC` (back to the 4-byte stock path) or unset
`NAC_HOME_TRACE` (no preload at all). No guest file or firmware byte changes.

## 4. Host forwarding

`NAC_HOME_VUC` is added to the verbatim diagnostics list in
`tools/qemu_rt3.py` (it also matches the `NAC_HOME_` diagnostic prefix).
`tests/test_home_trace.py::CommandReceivedDriverTest` pins the env gate, the
exact frame bytes, the stock entry-point symbol, replacement of the 4-byte leaf
and the no-dispatch/no-render rule.

## 5. One-boot contract (recorded run)

`evidence/home-cmdmgr-2026-12-06/run-home-cmdmgr.sh`:

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 NAC_RT_MEM=1G NAC_RT_SMP=1
NAC_RT_STREAM_PARK=0 NAC_RT_AFW_NATIVE=1 NAC_RT_AEC_DEBUG=0
NAC_RT_CRASH_PRELOAD=1 NAC_RT_STATUSLINE_FORCE=0
NAC_HOME_TRACE=1 NAC_HOME_HKS=1 NAC_HOME_VUC=1 NAC_HOME_PROBE=0
SIX_TILES=apps SIX_HOME_TRACE=1 SIX_BOOT_RETRIES=0 SIX_TILE_RETRIES=0
SIX_EVIDENCE=evidence/home-cmdmgr-2026-12-06/run1
```

Pass requires the pre-command `SIX_HMI_BASE_COUNT` and a **strictly larger**
post-command `SIX_HMI_HOME_COUNT`; a host-focused viewer or a carousel PNG with
no counted delta is not a pass. A master that never owns / an HMI that dies
before the count is `no-claim` with the exact marker trail.

## 5a. Runtime result — NO-CLAIM (one gated Apps boot, 2026-12-06)

Verdict and full marker table:
`evidence/home-cmdmgr-2026-12-06/VERDICT.md`; raw console/runner/marker trail in
`evidence/home-cmdmgr-2026-12-06/run1/`.

The labelled path itself **worked** on the AFW-native baseline:

```
NAC_HOME_VUC SHIM=1 trigger_cmd=36 frame=0f01240501 method=commandReceived cm=0xe1bbbc real=1
NAC_HOME_TRACE trigger_command self=0xe1bbbc bytes=0f012405 hks=1 real=1
NAC_HOME_TRACE event_guard self=0xe1bbbc value=1 real=1
NAC_HOME_TRACE trigger_filters self=0xe1bbbc cmd=5 flag=1 real=1
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
NAC_HOME_VUC DONE SHIM=1 frame=0f01240501 returned=1
NAC_TILE_HOME_CMD sent=1 command=36 client=HMIInternalApplication reply=ok
NAC_DBUS_SIGNAL iface=org.ovip.uifwk.clientbroker member=sgnInputCmdReceived
```

Exactly one dispatch, no `NAC_HOME_PROBE` double-emit. The master chain and the
broker broadcast are proven. The HMI then exited `139`
(`NAC_RT_COMBINED_EXIT=139`) and the count stayed `1 -> 1`; the HMI-side
`hmi_sig_in`/`hmi_restart_timer`/`carousel_cmd` markers never fired, and the
stock backtracer frames are its own handler (not the fault site). The remaining
blocker is therefore on the HMI client side before its local
`uifwk::ICommandManager::sgnInputCmdReceived` (D-Bus receive/demarshal), or an
unrelated concurrent HMI crash in the same window; the missing marker does not
distinguish those. No HOME pass is claimed.

Harness observation: the witness's console snapshot lagged the serial output and
rejected the `SIX_HMI_BASE_COUNT`/`sent=1` lines inside its 15–20 s windows
(`home_cmd=False reply=no-output`, baseline 0), although the raw console has
both. That does not change the fail-closed no-claim; it must be fixed before a
future counted attempt so a real show is not lost to the window.


## 6. What is not claimed

* Not a stock vehicle ingress: the frame enters through the labelled shim call,
  not through `/dev/vuc_key` RX. The marker says `SHIM=1` on every use.
* Not proof that `/dev/vuc_key` is writable/readable in the emulator.
* Not an all-six HOME pass; this lane only exercises the Apps tile.
* No car was involved; nothing here is flashable.
