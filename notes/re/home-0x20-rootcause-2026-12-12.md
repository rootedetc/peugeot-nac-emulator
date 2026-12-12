# HOME `0x20` → `requestShow(HMI_2115)` returns `hw_delta=0` — root cause

**Lane:** `zeron/dec12-wave31-home-0x20` · **Date:** 2026-12-12 · **Scope:**
offline analysis of already-committed evidence and shipped-binary RE; no QEMU,
no `prepare_rt.py`, no STATUS edits.
**Honesty:** `vehicle_tested=false`, `installable=false`,
`installability_verified=false`. No firmware/QML/binary byte touched.

---

## 0. Answer in one paragraph

The HOME press never reaches the HMI. The counted witness dispatches the stock
ClientBroker call (`sltForceInputNotification`, reply=ok), but the shipped
master's `CommandManager::triggerKeyboardCommand` can only build the 4-byte
force-input frame `{00,00,00,0x24,00}` whose **byte[1] (steering-wheel type) is
always 0**. `CommandManager::triggerCommand` re-programs
`InputEvents::SSWFilter` from frame bytes[1..3] on every call
(`setSSWInput(0,0,0x24)`), and `SSWFilter::acceptInput` accepts only when that
word is **1 or 2**. Every registered input line — including the carousel's own
HOME line `in=0f,00,24,05,00 → out=20,00,b2` — is therefore vetoed at the SSW
filter, `triggerFilters` returns 0, `CommandManager::sgnInputCmdReceived` never
fires, `ClientBroker::sgnInputCmdReceived(v,v,v)` never reaches the bus, and
`CCarouselHandler::sltInputCommandReceived` never runs, so
`ScreenManager::requestShow(HMI_2115)` is never called and the counted
`NAC_HMI_TRACE requestShow name=MenuPopup_GeneralMenuLogic.qml` total stays
exactly at its baseline. `reply=ok` is only the D-Bus `NoReply` acknowledgement
of the broker adapter — delivery to the master, not dispatch. The veto lives in
the master (`UIFwkMasterProcess`), so it is **app-independent**: identical
`base=1 after=1` for media, phone, settings, drive and apps.

The drop is **not** a screen-state dedupe of `HMI_2115` and **not** a rename or
suppression of the show marker; it is the master-side input filter, and the
committed armed/unarmed discriminator runs prove it.

---

## 1. The observed signature (all five tiles)

Every wave-5 per-tile HOME verdict on this tree is the same row
(`evidence/wave5-*/home-verdicts.json`):

| tile | evidence | delta | via | reply | inject |
|---|---|---|---|---|---|
| media | `wave5-media-opentrigger-2026-12-09`, `wave5-exttemp-run9b/c`, `wave5-stockwriter-r2b` | 0 | clientbroker sltForceInputNotification | ok | 1 |
| phone | `wave5-phone-run15b`, `wave5-phone-run15c` | 0 | clientbroker sltForceInputNotification | ok | 1 |
| settings | `wave5-settings-b9b-2026-12-09` | 0 | clientbroker sltForceInputNotification | ok | 1 |
| drive | `wave5-drive-run3-2026-12-09`, `drive-obc-observer-2026-12-10-slot2` | 0 | clientbroker sltForceInputNotification | ok | 1 |
| apps | `wave5-internet-A`, `wave5-internet-Bc-2026-12-09` | 0 | clientbroker sltForceInputNotification | ok | 1 |

Each is exactly one dispatch (single `inject_count=1`), `fail_closed` carries
only `no new counted carousel requestShow after HOME (base=1 after=1)`, and the
frame/pixel rules were satisfied — the tile was really open. Nothing
tile-specific ever differs, because nothing tile-specific is ever reached.

---

## 2. The exact break, step by step

Static trace: `notes/re/home-emit-2026-12-04.md` §3 (instruction-level,
addresses pinned against 44.07.33.32). Committed runtime excerpts:

**Unarmed (the wave-5 lanes' configuration) —
`evidence/g2-2026-12-08-wave4/phone-slot2/console-final.log` 1041–1053
(identical in `media-slot4`, `settings-slot3`, `apps-2026-11-28/home-fleet-m25`,
`apps-2026-11-30/mac-home-probe5`):**

```
NAC_HOME_TRACE force_input       self=0x436238 cmd=36 real=1     <- broker call accepted
NAC_HOME_TRACE trigger_keyboard  self=0x4364dc cmd=36 real=1     <- triggerKeyboardCommand(0x24)
NAC_HOME_TRACE trigger_command   self=0x4364dc bytes=00000024 hks=1 real=1
                                 ^^^^ byte[1]=0  -> setSSWInput(0,0,0x24) rewrites the SSW filter
NAC_HOME_TRACE trigger_filters   self=0x4364dc cmd=36 flag=0 real=1
NAC_HOME_TRACE filter_ret        cmd=36 flag=0 ret=0             <- vetoed, emit unreachable
```

After `filter_ret ret=0` the chain is dead by construction:
`triggerFilters` sets its return word to 1 only on the fall-through *after*
`sgnInputCmdReceived@plt` (`home-emit-2026-12-04` §3.2), so `ret=0` proves no
emit. Consequences, in order: no `ClientBroker::sgnInputCmdReceived(v,v,v)` bus
signal, no `uifwk::CommandManagerImpl::sltInputCmdReceived` client demarshal
(0x376f5f5c), no `CCarouselHandler::sltInputCommandReceived` (0x3790ca04), and
therefore no `getHmiCommand()==0x20 → ScreenManager::requestShow(this+0xc)`.
The bridge hook logs `NAC_HMI_TRACE requestShow …` *before* calling the real
`ScreenManager::requestShow`
(`emulator-rt/guest-src/nac_hmi_trace.h`, both overloads), so a delta of 0 means
the call was never made — not that it was made and hidden.

Two earlier gates exist upstream and are already handled or excluded:

- **HK/event guard** — `CommandManager::checkEventGuard()` drops *every* input
  until `HMIMaster::sltSetFirstTimeRunupIsDone` (apps-m8). The current injector
  arms it first (`emulator-rt/guest/nac-home-cmd.sh`, `NAC_HOME_HK_ENABLE=1`
  default, commit `fd55f4b6`); the wave-4 logs above show `hks=1`, so this gate
  was open and is not the drop.
- **DisplayContext filter** — in the passing runs the carousel's first
  registered line passes all five filters including `displayctx ret=1`; a
  second, same-input registration (out `0x02`) is rejected by `displayctx` and
  is irrelevant to HOME (only the `0x20` output shows the carousel). The
  display-context gate is frame-independent, so it cannot explain the
  per-tile `delta=0` pattern — the SSW veto is hit first in every unarmed run.

**Armed discriminator (same command, same guest recipe) —
`evidence/g2-2026-12-09-wave5b/phone-slot8-rerun/` and `…/drive-slot7-rerun/`,
both `home_proof=counted-requestShow-1`, `delta=1`, PASS:**

```
NAC_HOME_TRACE force_input      self=0xb2b2a8 cmd=36 real=1
NAC_HOME_VUC SHIM=1 frame=0f01240501 method=commandReceived cm=0xb2b54c real=1
NAC_HOME_TRACE trigger_command  self=0xb2b54c bytes=0f012405 hks=1 real=1   <- byte[1]=1
NAC_HOME_SSW set=1,36,5 readback=00000001,00000024,00000005
NAC_HOME_FILTER name=ssw        ret=1 line=0000000f,00000000,00000024,00000005,…
NAC_HOME_TRACE filter_ret       cmd=5 flag=1 ret=1                          <- emitted
BASELINE show_count=1 -> VERIFY show_count=2                                 <- counted show
```

The frame `{0f,01,24,05,01}` is the vehicle's own 5-byte `/dev/vuc_key` HOME
press (faceplate 0x0f, SSW type 1, hnetFlux 0x24, pressType 5, pressed=1) — the
ingress `CommandReader::readCommand` reads in the car, whose byte[1]=1 is the
one thing the `int`-only broker path can never express. With that byte the
*shipped* filters pass with **no filter modification**: the SSW triple is
re-derived from the frame by stock `triggerCommand`, exactly as in the vehicle.

The same discriminator exists in the apps lane history: `apps-run1/2`
(2026-12-06/07, `evidence/home-139-2026-12-06/`, recipe
`run-home139.sh` with the SSW/VUC arm) counted `1→2`, while every later lane
that dropped the arm from its env counts `1→1`.

---

## 3. The two alternative hypotheses, ruled out

**"HMI_2115 already current/visible because tiles were launched out-of-band
via `nac-tile-apps.sh`" — no.** Two independent reasons:

1. In the unarmed runs the chain never reaches the client: `filter_ret ret=0`,
   no bus signal, no `sltInputCommandReceived`, so no `requestShow` call exists
   that any dedupe could swallow. The counted marker is emitted by the bridge
   hook *before* the real call, and `hmi_carousel_hidden` /
   `hmi_requested_id` bookkeeping is downstream of it.
2. The armed discriminator shows the opposite: with the tile app foregrounded
   by exactly the out-of-band `nac-tile-apps.sh` launcher, the master dispatches
   and the HMI performs a **new** `requestShow(HMI_2115)` (`show_count 1→2`).
   Out-of-band tile launch therefore does not put the carousel into a state
   that suppresses its own show request.

**"`requestShow` under a different screen name, or suppressed" — no.** The
counted marker is `ScreenID::getName()` output, `MenuPopup_GeneralMenuLogic.qml`
— the same string counted at boot (baseline=1 in every log), so the name is
stable. The only suppression in the bridge is the opt-in
`NAC_RT_SUPPRESS_ONOFF` gate for `ONOFF_0017_ModuleIsCharging`
(`nac_hmi_trace.h`), which is off in every witness lane and matches a different
name; no run shows a `requestShow suppressed` line for the carousel. The
`carousel_cmd cmd=-1 gate=1` lines in the wave5b logs are an HMI-side trace
decode artefact (the slot hook reads the command before/without the
demarshal); they never appear in unarmed runs and never gate the pass rule,
which is the counted `requestShow` only.

**So: `CommandManager` drops the command — but precisely, it is the
`InputEvents::SSWFilter` gate inside `triggerFilters` (state at
`CommandManager+0x1c`), starved by the force-input ingress, not the 0x20
command itself.** The drop is upstream of every client-side object, which is
why all five tiles fail identically and why `hw_reply=ok` coexists with
`hw_delta=0`.

---

## 4. Concrete, G8-compliant fix (emulator-side only)

Both mechanisms below already exist in the tree and are committed; the fix is
to make the six-tile/per-tile lanes *use* one of them for the HOME dispatch,
never to touch shipped bytes and never to defeat a filter.

1. **Stock ingress (preferred, no shim at all):** dispatch HOME as the vehicle
   frame. `NAC_HOME_CMD_MODE=vuc` in `emulator-rt/guest/nac-home-cmd.sh`
   writes `{0f,01,24,05,01}` to `/dev/vuc_key` (the node stock `oip/ntw.ko`
   creates; the lane must boot with the opt-in `NAC_RT_VUC_KEY=1` so
   `hmi-start` loads the module before the master and `CommandReader` holds
   the fd open). The injector already fails closed with
   `NAC_TILE_HOME_VUC_SKIP reason=no_master_fd` when the master holds no fd —
   a write with no reader is not delivery. This is the car's own path; every
   shipped filter still runs.
2. **Labelled master shim (proven equivalent):** `NAC_HOME_TRACE=1` +
   `NAC_HOME_VUC=1` load `emulator-rt/guest-src/nac_home_trace.c` into the
   master; `vuc_inject()` intercepts `HMIMaster::forceInputNotification(int)`
   and instead calls the *same* stock entry `CommandReader` calls —
   `CommandManager::commandReceived(InputCommand const&)` — with the faithful
   frame, logging `NAC_HOME_VUC SHIM=1` on every use
   (`nac_home_trace.c:289-322`). This is the exact configuration that produced
   the two wave5b PASS verdicts (with `NAC_RT_PROFILE_MOCK_DET=1` for the B8
   master-own gate).

Concretely, in `tools/six_tile_witness.py` (and the per-tile lane launchers):
set `NAC_HOME_CMD_MODE=vuc` (+ `NAC_RT_VUC_KEY=1`) or the trace+VUC arm for the
HOME stage, keep `NAC_HOME_HK_ENABLE=1`, and keep the pass rule unchanged —
a strictly larger counted `requestShow name=MenuPopup_GeneralMenuLogic.qml`
after exactly one dispatch. No new screen, no host-drawn pixel, no faked
marker: the HMI still has to perform its own show (G8 satisfied; the shim is
data/vehicle-model input, documented, opt-in, and labelled on the wire).

**Not the fix:** `NAC_HOME_SSW_AUTO` (re-derives the triple inside
`acceptInput`, i.e. it defeats the filter it claims to satisfy) stays a
diagnostic only, per `home-emit-2026-12-04` §5.4; the static `NAC_HOME_SSW`
pre-set alone is provably useless because `triggerCommand` rewrites the filter
from the frame before judging.

---

## 5. Remaining open checks

- A six-tile run in which **all five tiles** use the armed HOME dispatch
  (wave5b proved phone and drive; media/settings/apps are expected to
  follow mechanically — the veto is master-side — but are not yet proven).
- `NAC_RT_VUC_KEY=1` provisioning (`/dev/vuc_key` present and master-held) in
  the default lane, so arm 1 works without the shim.
- The B8 master-own dependency (`NAC_RT_PROFILE_MOCK_DET=1`): SSW-armed batches
  that stalled did so on `NAC_MASTER_WAIT owned=0`, unrelated to HOME.
- The `hmi_sig_in cmd=-1` decode anomaly in the HMI-side hook (cosmetic; the
  pass rule never reads it, but a correct decode would make `carousel_cmd
  cmd=32 gate=1` the missing positive client-side marker).
