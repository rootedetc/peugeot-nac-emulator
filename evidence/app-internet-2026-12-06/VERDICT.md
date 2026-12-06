# Apps/Internet end-to-end acceptance — 2026-12-06

**Lane:** `zeron/orch-app-internet` (worktree `b7cbce/orch-app-internet`)
**Scope:** the Apps tile (`InternetApplication`) only: real app-stream frame,
realistic data through stock interfaces, and a counted stock HOME return.
**Safety:** `vehicle_tested=false`, `installable=false`. QEMU boots with
`snapshot=on`; no firmware/QML/shipped binary byte is written. The rootfs
SHA-256 is unchanged before/after every run (`6c83c8b1…56387d`). No QEMU from
this lane and no gate slot is left running.

## Verdict

**NO-CLAIM.** No run reached all three acceptance parts. The strongest result
is a real 1920×720 app stream from the shipped `InternetApplication` at 1 GiB,
but its content area is black, the app never owns
`com.ovip.hmi.internet.InternetDataService`, and a faithfully written five-byte
`/dev/vuc_key` frame is not consumed by the master (`requestShow` count stays
1 → 1). The 512 MiB lane never reaches the carousel at all.

## Runs

| Run | Configuration | Result |
|---|---|---|
| `run1-port-collision` | 512 MiB, slot 10 | **Tooling no-claim.** The gate assigned slot 10 but `qemu_slots` still mapped slots 4–10 to legacy slot 1, so the viewer tried to bind 5555 while the settings lane held it (`[Errno 48] Address already in use`). No guest result. Fixed by extending the shared map to 10 slots (commit `dfe16d9`). |
| `run2` | 512 MiB, SMP=1, variant A, slot 10 | **NO-CLAIM (memory).** Guest entry OK; master owned `org.ovip.uifwk` on attempt 1 (18 s); PCL fixture wrote/read all 9 Internet factory keys; `ntw.ko` loaded and `/dev/vuc_key` is a char device. The HMI produced **0 EGL swaps in 240 s** (`NAC_RT_COMBINED_HMI_READY=0`), so the carousel never became ready. The kernel later OOM-killed `HMIInternalAppl` (`NAC_RT_COMBINED_EXIT=137`); the OOM report shows only **269,104 kB managed** of 524,288 kB, 154,832 kB shmem and 98,740 kB unevictable. No tile click, no HOME. |
| `run3` | 1 GiB, SMP=1, variant A, slot 10 | **NO-CLAIM (content + HOME).** Carousel ready at 99.7 s; master owned on attempt 1. Apps routed, `InternetApplication` launched on 6460, GL swaps and `NAC_RT_STREAM_CONNECTED` present; frame 1920×720, `pixels=2560`, `stream=apps`, sha256 `77c2ece…348361`. Visual review: the centre is black; only the HMI sidebars/background are non-black. Machine count: centre non-black **2,560 of 921,600 pixels (0.28%)**. `NAC_TILE_APP_TIMEOUT tile=apps bus=com.ovip.hmi.internet.InternetDataService` — the app never owns its data service. HOME: `NAC_TILE_HOME_VUC_PRE master_pid=1195 vuc_key_fds=1 node=/dev/vuc_key kind=char`; `write_rc=0`; no `NAC_HOME_TRACE trigger_command/trigger_filters/filter_ret`; `SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1`. |
| `run4` | 1 GiB, SMP=1, variant A, slot 10, HOME frame to `/dev/vuc_sim` | **NO-CLAIM (HOME).** `node=/dev/vuc_sim kind=char`, `vuc_key_fds=1`, `write_rc=0`; no `trigger_command/filter_ret` and `SIX_HMI_BASE_COUNT=1` → `SIX_HMI_HOME_COUNT=1`. The write-only VUC simulator does not reach the master's `CommandReader` either. The app frame is still the same black 2560-px centre. |
| `run5` | 1 GiB, SMP=1, variant A, slot 10, stock D-Bus `0x20` HOME, no HOME trace | **NO-CLAIM (app).** Carousel at 97.7 s, master owned; app launched and `sltAlive` seen, but **no GL swap and no app frame** (`pixels=0`, `open=false`), so the HOME command stage was never reached. The no-trace run is not comparable to `run3`/`run4`; it also shows the app-open path is timing-sensitive. Stock `0x20` HOME therefore remains untested in this series. |

## What the 1 GiB run did prove

- Variant A (rebuilt `libNacAfwInit.so` sha256
  `d0245bddc87e2c4b0e0962131dfaf65f4b2832e43e8fcb1de5a43a1b8b8d9aea`,
  `NAC_RT_AFW_NATIVE=1`, `NAC_RT_AEC_DEBUG=0`) still owns `org.ovip.uifwk` on
  attempt 1 and reaches the shipped carousel.
- The shipped Internet factory values enter through the real PCL API, not a
  screen fixture: `NAC_PCL_SEED_DONE app=ovip-sys-conn-internet-app ok=9 fail=0`,
  with readback `hex=01` (and `0b01` for the two-byte key). Values are the
  factory document's: wifi present/client/AP, MirrorLink, Internet browser,
  web portal, internet configuration, trip computer.
- The shipped `oip/ntw.ko` loads (`rc=0`); `/dev/vuc_key`, `vuc_key2/3` and
  `vuc_sim` are char devices, and the master holds one `vuc_key` fd.
- The app path itself is live: router marker, `NAC_TILE_APP_LAUNCH`, real GL
  swaps, stream connect and a frame with the `apps` provenance hash. What is
  missing is the app's own initialization/content, not the tile route.

## Why it is not a pass

1. **Realistic content is absent.** `pixels=2560` is the sidebars plus a black
   app surface, not the Internet primary panel. The app never owns
   `com.ovip.hmi.internet.InternetDataService`; the launcher's 240 s wait times
   out. The measured difference from the known-working app lane is the
   real-AFW startup (`NAC_RT_AEC_DEBUG=0`); that lane uses the forged reply.
   This run does not distinguish an AFW-registration stall from another
   app-init stall, so the next content run should change only that variable.
   The PCL values are written but the app does not render feature-gated
   content.
2. **HOME is not delivered.** A successful `write(2)` to `/dev/vuc_key` proves
   only that the write returned 0. The master's command shim logs no
   `trigger_command`, so the five-byte frame has no reader/dispatch; the counted
   carousel `requestShow` does not move. `/dev/vuc_key` is the read side of the
   vehicle key device; the write is not looped back to `CommandReader`.
3. **512 MiB is not a usable full-lane budget.** The guest exposes only
   ~269 MB managed RAM (CMA/unevictable/shmem reserve the rest), and the HMI
   never reaches its first swap. This is a measured memory limit, not a boot
   race.

## Next discriminators (ordered, one variable each)

1. **HOME ingress:** both `/dev/vuc_key` (`run3`) and `/dev/vuc_sim`
   (`run4`) accept the five-byte write but do not reach the master's
   `CommandReader` (no `trigger_command`, count 1 → 1). The next discriminator
   is the labelled `CommandManager::commandReceived(const InputCommand&)` @
   `0x37771d60` call with `{00,01,00,24,01}` from the opt-in shim. This is the
   exact method `CommandReader` calls; log it as `NAC_HOME_VUC SHIM=1` and keep
   the counted carousel show as the only verdict. `run5` tried the stock D-Bus
   `sltForceInputNotification` (0x20) control with the HOME trace off, but the
   app produced no frame, so it did not reach a HOME verdict; repeat that
   control only after the app-open path is stable.
2. **App content:** run the same 1 GiB fixture lane with
   `NAC_RT_AEC_DEBUG=1` (the known forged-reply app lane) or fix the real AFW
   `onRegisterApplication` reply. The acceptance test is: app owns
   `com.ovip.hmi.internet.InternetDataService`, the PCL features render in
   `INTERNET_0006SkinLogic`, and the centre is not black. The parameterised
   runner makes that one variable:

   ```
   APP_INTERNET_EV=$PWD/evidence/app-internet-2026-12-06/run6 \
   APP_INTERNET_MEM=1G APP_INTERNET_DEADLINE=900 \
   APP_INTERNET_AEC_DEBUG=1 \
   sh evidence/app-internet-2026-12-06/run-app-internet.sh
   ```
3. **512 MiB:** only retry after reducing the guest's reserved/unevictable
   memory or raising the guest RAM; a 512 MiB guest with 269 MB managed cannot
   hold this combined lane.

## Evidence index

| File | Contents |
|---|---|
| `run-app-internet.sh` | parameterised gated runner (defaults: 512 MiB, 1800 s) |
| `run1-port-collision/` | gate/port collision transcript |
| `run2/` | 512 MiB console, OOM, rootfs/SHA, qemu/gate state |
| `run3/` | 1 GiB carousel + Apps frame, PCL/VUC markers, HOME count 1→1 |
| `run4/` | `/dev/vuc_sim` discriminator (see its console/summary) |
| `run5/` | stock D-Bus 0x20 control (no HOME trace, 1 GiB) |

Raw `.ppm` dumps were removed to keep the commit small; the PNGs and the
raw-RGB `sha256` in each `summary.json` are retained. The rootfs hash is
identical before/after every run, no QEMU from this lane and no slot lock
remained.

`vehicle_tested=false`; `installable=false`.
