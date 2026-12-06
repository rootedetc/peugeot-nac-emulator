# Nav holder-runtime run 4 — discriminator PASS: null holder confirmed, `0x38f8b2cc` gone (nav no-claim)

`vehicle_tested=false`, `installable=false`. No shipped byte was modified.
QEMU `snapshot=on`; owner map image attached `readonly=on`. Branch
`zeron/orch-nav-holder-runtime`, worktree `b7cbce/orch-nav-holder-runtime`.

## Purpose

The decisive observation of the merged REA verdict
(`notes/re/nds-rc139-profile-dependency-2026-12-06.md`): resolve the live
`libNavKit.NDS.so` load base and `IActiveUserProfileManager` holder at runtime,
bind a labelled fixture through the shipped setter, and check whether the
`0x38f8b2cc` SIGSEGV disappears.

## Command

```
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=3 \
NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh \
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_AEC_DEBUG=0 NAC_RT_AFW_NATIVE=1 NAC_MASTER_OWN_WAIT_SECS=180 \
NAC_RT_NAV_HOLDER_BIND=1 \
SIX_TILES=nav SIX_BOOT_RETRIES=1 SIX_DIAG=1 SIX_DEADLINE=2400 \
SIX_EVIDENCE=$PWD/evidence/nav-2026-12-06/nav-holder-run4 \
NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAVCORE_MOCK_TRACE=1 \
NAC_RT_OWNER_MAP=1 NAC_RT_NAV_STACK_ALL=1 NAC_RT_NAV_WAIT_SECS=60 \
NAC_RT_NAV_OPEN_SPY=1 NAC_RT_NAV_SPY_REGISTRY=1 \
sh tools/qemu_gate.sh python3 tools/six_tile_witness.py
```

## Observed — live base and holder resolved, fixture bound

```
NAC_TILE_NAV_HOLDER_BIND preload=/tmp/nac/libNacNavHolderBind.so mode=bind
NAC_NAV_HOLDER LOAD comm=NavKitApp mode=bind module=libNavKit.NDS.so
NAC_NAV_HOLDER MAP start=0x37970000 end=0x3a401000 off=0x0 perms=r-xp
NAC_NAV_HOLDER MAP start=0x3a401000 end=0x3a408000 off=0x2a91000 perms=---p
NAC_NAV_HOLDER MAP start=0x3a408000 end=0x3ab48000 off=0x2a90000 perms=rw-p
NAC_NAV_HOLDER BASE bias=0x0 image=0x37970000 holder=0x3ab47344 \
    getter=0x37c74a48 setter=0x37c74a50 map_lines=116 map_bytes=0x205d
NAC_NAV_HOLDER MANAGER before=0x0 state=null
NAC_NAV_HOLDER BIND via=shipped_setter holder=0x3ab47344 fake=0x1b9a4a8 \
    after=0x1b9a4a8 ok=1
NAC_NAV_HOLDER WATCH manager=0x1b9a4a8 state=fake
NAC_NAV_HOLDER SKIP comm=GenKit reason=comm_not_listed list=NavKitApp
```

This confirms, at runtime, every address the REA note derived statically:
the module is prelinked at its link base (`bias=0`), the holder getter returns
`0x3ab47344`, the shipped getter/setter are `0x37c74a48`/`0x37c74a50`, and
the holder word was **null** before the bind. The shipped setter accepted the
labelled fixture (`after == fake`, `ok=1`) and the watcher kept reporting
`state=fake`.

## Result — the anchor is gone

```
SIX_NAV_CRASH_38F8B2CC=0
```

`0x38f8b2cc` occurs **zero** times in `console-final.log`,
`console-final-end.log` and the final `navkit.log`. The fault did not
disappear by truncation: every NavKitApp instance in this run logged its own
new backtrace, and none contains the old anchor.

The crash moved **forward** to a different site, stable across instances:

```
CRASH DETECTED with signal 11
  bt#0 NavKitApp() [0x6cfe0]
  bt#1 libc.so.6(__default_sa_restorer_v2+0) [0x34f9fdb0]
  bt#2 libpthread.so.0(pthread_mutex_lock+0x8) [0x350e931c]
  bt#3..bt#39 libNavKit.NDS.so() [0x3823a168]
```

`0x3823a168` is the instruction after `bl pthread_mutex_lock` in a
libNavKit function that locks `this+0x38`; the crash is the lock on an invalid
object. **Inference (not proven):** this is fixture-induced — the labelled
fixture returns 0 from every virtual method, so a downstream profile-object
use receives null and locks through it. The backtrace unwind is corrupt, so
the caller and the exact slot are not observed. The only change in this run
was the holder bind, and the old anchor is gone.

## What is proven and what is not

- **Proven:** the live base/holder resolution works at bias 0; the holder was
  null at process start; the shipped setter binds; `0x38f8b2cc` disappears in
  every NavKitApp instance. The REA verdict's causal chain is correct.
- **Not proven:** that the real profile/key contract can be satisfied in this
  lane; `0x3823a168` is a new, likely fixture-induced fault, not a solved
  profile.
- **No navigation claim:** `SIX_NAV_ACCEPTANCE` is `no_claim` (provider never
  started), NavigationApp still died before bus ownership, pixels 0, no
  map/guidance frame. The owner map was staged read-only and is unrelated to
  this result.

## Next discriminating observation

Stop binding a null-returning fixture into the real holder if the next step is
a navigation screen: give the fixture the real profile-manager data path, or
(better, stock-faithful) provide a deterministic `IConfidentialValueStore`
that returns/persists the 16-byte `DeviceSpecificAESKey`, so the shipped
`CActiveUserProfileManager` registers itself and `0x3823a168` is not reached
with a synthetic object. Do not spend another run on `ROOT.NDS` layout before
that.

## Safety / integrity

| item | value |
|---|---|
| owner map READY | `target=/media/nav/map ro=1 manifest_sha256=e15a08496603ad93e70f3839fbb9978bb5a5f7a855710a790684024d137fca8c` |
| owner map image sha256 | `0de6edd2c3ed95b17b5d8c15d0d75d834abf70690b17fbfc8c8b9ef9a88460ca` (`readonly=on`) |
| SD rootfs image sha256 | `6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d` (`snapshot=on`) |
| runtime cpio sha256 | `d747ff83520c273ec2de43cde65008ac6829c42c34e046ca026a3cc3f604ebba` |
| holder preload sha256 | `20270f5d0fd3c8c3ff3d095bccea18e6b8ae384981c489de097f5b75f578d958` |
| QEMU left | none (gate slot released) |

Evidence: `console-final.log`, `console-final-end.log`, `summary.json`,
`00-carousel.png/ppm`, `01-nav-died.png/ppm`, `01-nav-home.png/ppm`.

## Verdict

**Discriminator PASS.** The null `IActiveUserProfileManager` holder is the
killer at `0x38f8b2cc`; binding it moves the fault forward and removes the
anchor. **Navigation: no-claim** — the fixture is a diagnostic, not a profile
implementation, and no map/guidance screen was produced.
