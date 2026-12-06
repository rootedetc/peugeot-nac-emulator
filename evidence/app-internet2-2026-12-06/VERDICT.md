# Apps/Internet end-to-end acceptance — 2026-12-06, run1

**Lane:** `zeron/orch-app-internet2` (worktree `b7cbce/orch-app-internet2`)
**Run head:** `6ea8788` (startup variant A, corrected CallerReference shim is the
next commit; see §“Tooling finding”)
**Scope:** Apps tile = shipped `InternetApplication` only: real open frame,
realistic connectivity content through stock interfaces, counted stock HOME.
**Safety:** `vehicle_tested=false`, `installable=false`. QEMU booted with
`snapshot=on`; no firmware/QML/shipped bytes were written. Rootfs sha256 is
identical before/after (`6c83c8b1…56387d`). Slot 10 was released; no QEMU or
gate lock from this lane remained. `qemu-after.txt` shows one unrelated phone
lane QEMU from another worktree, not this run.

## Verdict

**NO-CLAIM.** One gated run, one boot. It produced a real 1920×720 app-stream
frame from the shipped `InternetApplication`, the factory PCL data path
(9/9) and a fully passing stock HOME filter chain — but the app never received
its AFW registration reply, its content stayed black, and the HMI exited 139
after the HOME filters before a counted carousel `requestShow`.

The run also isolated the exact remaining blocker mechanically:
`QMetaType::type("CallerReference")` is unknown in `ApplicationFwkCore`, so
QtDBus refuses to relay `CApplicationControlService::registerApplication`.
The shim’s first attempt to re-register it failed on a wrong imported overload
(`NAC_AFW_INIT_CALLERREF missing norm=1 reg=0`); the corrected exported symbol
is committed and rebuilds cleanly, but was not exercised in this single run.

## Configuration (one gated boot)

| Item | Value |
|---|---|
| gate | `NAC_QEMU_SLOTS=10`, `NAC_QEMU_SLOT_PREF=10` (acquired slot 10) |
| guest | `NAC_RT_MEM=1G`, `NAC_RT_SMP=1`, `NAC_RT_STREAM_PARK=0` |
| startup | variant A: `NAC_RT_AFW_NATIVE=1`, `NAC_RT_AEC_DEBUG=0`, rebuilt `libNacAfwInit.so` |
| app data | `NAC_RT_APP_SERVICES=1`, `NAC_W1_BROKER_HOOK=1`, `NAC_RT_SEED_RCT=1`, `NAC_RT_SEED_RCT_FACTORY=1`, `NAC_RT_PCL_FIXTURE=1`, `NAC_RT_PCL_FIXTURE_APPS=ovip-sys-conn-internet-app` |
| HOME | `NAC_HOME_TRACE=1`, `NAC_HOME_HKS=1`, `NAC_HOME_VUC=1`, `NAC_HOME_SSW=1,0x24,5`, `NAC_HOME_FILTER_LOG=1`, `NAC_HOME_CMD_RETRIES=1` |
| witness | `SIX_TILES=apps`, `SIX_HOME_TRACE=1`, `SIX_OPEN_SETTLE=25`, `SIX_BOOT_RETRIES=0`, `SIX_TILE_RETRIES=0`, `SIX_APP_WAIT=300`, `SIX_DEADLINE=1500` |

Exact command: [`run-app-internet2.sh`](run-app-internet2.sh). Raw witness
output: [`run1/runner.log`](run1/runner.log); console:
[`run1/console-final.log`](run1/console-final.log).

## Results

| Leg | Result | Evidence |
|---|---|---|
| Boot / master | **PASS** | carousel at 105.8 s; `SIX PREFLIGHT master_owned=yes after 9s`; `NAC_MASTER_WAIT owned=1 wait=8s attempt=1`; no failed units in the lane |
| Real app open frame | **PASS (empty surface)** | `01-apps-settled.png`: 1920×720, stream `apps`, sequence 17, sha256 `77c2ece…348361`, bridge+GL-swap+stream markers; **centre 320..1600 non-black = 2,560 of 921,600 (0.28 %)**, sidebars account for the rest |
| Realistic connectivity content | **NO-CLAIM** | PCL fixture wrote/read all 9 shipped factory values (`NAC_PCL_SEED_DONE … ok=9 fail=0`) and the WiFi mock was ready, but `NAC_TILE_APP_TIMEOUT tile=apps bus=com.ovip.hmi.internet.InternetDataService`; the app never owned its data service and never rendered `INTERNET_0006` |
| Counted stock HOME | **NO-CLAIM** | stock `sltForceInputNotification(0x24)` replied `ok`; the faithful vehicle frame `0f01240501` reached `CommandManager::commandReceived`; all five shipped filters returned 1 (`filter_ret cmd=5 flag=1 ret=1`); the HMI then exited 139 before `requestShow`; `SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1` |

### Why the content is not a pass

`ApplicationFwkCore` itself says it:

```
QDBusAbstractAdaptor: Cannot relay signal
CApplicationControlService::registerApplication(
  NApplicationControlService::SApplicationMetadata,CallerReference):
Type not registered with QtDBus in parameter list: CallerReference
```

The app sends `onRegisterApplication` twice and parks; it never reaches
`onRegistrationDone`, so it creates no HMI objects, owns no
`InternetDataService`, and its first/only frame is the empty app surface
(the same raw-RGB hash as the prior lane’s 2,560-px centre).

### Why HOME is not a pass

The stock path is now fully instrumented and reaches the last filter:

```
NAC_HOME_TRACE broker_entry … cmd=36 real=1
NAC_HOME_TRACE force_input … cmd=36 real=1
NAC_HOME_VUC SHIM=1 frame=0f01240501 method=commandReceived cm=… real=1
NAC_HOME_TRACE trigger_command … bytes=0f012405 hks=1 real=1
NAC_HOME_FILTER name=faceplate ret=1
NAC_HOME_FILTER name=ssw ret=1
NAC_HOME_FILTER name=audio ret=1
NAC_HOME_FILTER name=displayctx ret=1
NAC_HOME_FILTER name=steering ret=1
NAC_HOME_TRACE filter_ret cmd=5 flag=1 ret=1
NAC_RT_COMBINED_EXIT=139
```

No new `MenuPopup_GeneralMenuLogic.qml` requestShow. This is the known HMI
post-emit fault, now isolated after a completely passing shipped filter
chain, not a broker/SSW problem.

## Tooling finding and next single observation

The run’s `libNacAfwInit.so` looked up the wrong `registerNormalizedType`
overload. The shipped `libQt5Core.so.5.5.0` exports:

```
35ea41f4 registerNormalizedType(QByteArray const&, void(*)(void*),
             void*(*)(void*, void const*), int, QFlags, QMetaObject const*)
```

The shim asked for the similarly named `PFS3_PKvE` overload (one-argument
constructor), which is not exported here, so `dlsym` returned NULL:

```
NAC_AFW_INIT_CALLERREF missing norm=1 reg=0 destruct=1 construct=1 meta=1
```

The corrected symbol (`PFS3_S3_PKvE`) is committed; `libNacAfwInit.so` is
rebuilt (`sha256 f4035ed3…`) and the payload is repacked
(`rt.cpio.gz` sha256 `f25d61a8…`). The next single observation is the same
command with that payload (a fresh checkout must first run
`NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`; the built payload is
gitignored):

```sh
APP_INTERNET2_EV=$PWD/evidence/app-internet2-2026-12-06/run2 \
sh evidence/app-internet2-2026-12-06/run-app-internet2.sh
```

Acceptance for the corrected content observation: the console must show
`NAC_AFW_INIT_CALLERREF register=<id> before=-1 after=<id>` and **no**
`Cannot relay … CallerReference`; then the app must own
`com.ovip.hmi.internet.InternetDataService`, and the settled frame’s centre
must be clearly above the 2,560-px empty-surface baseline. HOME still needs a
separate post-emit HMI crash fix; the filter chain itself is proven.

## Evidence index

| File | Contents |
|---|---|
| `run1/00-carousel.png` | shipped carousel before the tile click |
| `run1/01-apps-open.png` | first real `apps` stream frame (empty surface) |
| `run1/01-apps-settled.png` | 25 s settled frame, same stream; centre 2,560 px |
| `run1/01-apps-home.png` | frame after the HOME command; no carousel delta |
| `run1/summary.json` | witness verdict + frame hashes + errors |
| `run1/console-final.log`, `console-final-end.log` | full guest console, AFW relay error, HOME filter ladder |
| `run1/runner.log` | preflight, boot time, tile/HOME summary |
| `run1/host-check.log` | focused offline checks (88 tests + tile router) |
| `run1/rootfs-sha256-{before,after}.txt` | identical `6c83c8b1…56387d` |
| `run1/qemu-{before,after}.txt`, `gate-state-{before,after}.txt` | no QEMU/lock from this lane |

`vehicle_tested=false`; `installable=false`; no vehicle, flash or board claim.
