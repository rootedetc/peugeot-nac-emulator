# CarPlay display profiles on the NAC Wave 4 1920x720 panel (T-CARPLAY-7)

**Date:** 2026-11-28 · **Status:** implemented, offline-tested, NOT booted in QEMU
(gate held by the data lane), no iPhone, no vehicle.
**Scope:** selectable CarPlay display profiles (declared pixel canvas + physical mm)
for the shipped `CarPlayApplication` on the 1920x720 NAC Wave 4 panel, via an
opt-in `LD_PRELOAD` shim. **No shipped firmware/QML/binary byte is modified.**
**Honesty:** `vehicle_tested=false`, `installable=false`. Claims are labelled
**Fact** (read from shipped bytes/decomp or executed in tests), **Inference**,
**Unproven**.

---

## 0. Bottom line

1. **Fact (tested offline):** the shipped `libCarPlayAL.so.1.0.0` exports
   `connsvc::carplay::al::CCarPlayConfigurationManager::setClientProperties(quint32,quint32,quint32,quint32)`
   as `STB_GLOBAL STT_FUNC` at vaddr `0x37d5e4fc` and has **no `DT_SYMBOLIC` /
   `DT_BIND_NOW` / `DF_NOW`**, so it is called through a lazy PLT
   (`configureDipo` @ `0x37d5111c` → `bl 0x37d3c888` → JMPREL #739) and an
   `LD_PRELOAD` definition **wins the global lookup** (verified by parsing
   `.dynsym`/`.dynamic` of the shipped file in `tests/test_carplay_profile.py`).
2. **Fact (static RE):** that call is the single funnel through which the phone
   learns the display geometry: `setClientProperties(w, h, physW, physH)` fills
   `CE_CONF_DisplayProps` = `{type=4, fps=30, heightPixels@+8, widthPixels@+0xc,
   heightPhysical(mm)@+0x10, widthPhysical(mm)@+0x14, uuid@+0x18}` and forwards it
   to CEDC/DIPO, which publishes it as `/info displays[0]` to the phone.
   So rewriting the 4 arguments at this one call site changes the whole declared
   display — pixels *and* physical mm (which drive UI scale).
3. **Implemented:** `emulator-rt/guest-src/nac_carplay_profile.c` (zig-built to
   `emulator-rt/guest/libNacCarPlayProfile.so`) interposes exactly that symbol,
   applies a profile from `NAC_CARPLAY_PROFILE` / `NAC_CARPLAY_W/H/PHYS_W/PHYS_H`,
   logs `NAC_CARPLAY_PROFILE_APPLIED …` with original values, then calls the real
   function via `dlsym(RTLD_NEXT)`. No-op (byte-identical stock) when no
   `NAC_CARPLAY_*` is set. Invalid input is logged (`NAC_CARPLAY_PROFILE_INVALID`)
   and ignored — fail-safe to stock.
4. **Controls:** `tools/carplay_profile.sh` (`list|validate|env|guest-command|
   real-unit-command|revert`), canonical table in `tools/carplay_profiles.py`,
   stock-lane wiring in `tools/stock_full_boot.py` (validated env →
   `nac-report.service.d/zz-nac-carplay.conf` + shim staged to `/tmp/nac` only
   when a profile is requested; default image unchanged) and
   `emulator-rt/guest/stock-overlay/report.sh` (prepends `LD_PRELOAD` +
   `NAC_CARPLAY_*` to the shipped-binary direct run only when set).
   `tools/prepare_rt.py` builds the shim (`build_carplay_profile()`).
5. **Tests:** `python3 tests/test_carplay_profile.py` — 33 offline tests, all
   passing 2026-11-28: profile resolution/limits/fail-safe, C-table↔Python-table
   sync, shipped-lib dynsym/interposability/sha256 pin, built-shim export, CLI,
   stock-lane marker wiring and image/drop-in validation.

## 1. Profile table

Panel (Fact, from the lane's own 1920x720 Xvfb/display config): **1920x720 px,
292x109 mm**.

| profile   | widthPixels | heightPixels | widthPhysical (mm) | heightPhysical (mm) | intent |
|-----------|------------:|-------------:|-------------------:|--------------------:|--------|
| `full`    | 1920 | 720 | 292 | 109 | true fullscreen canvas at the panel's real size (denser UI than stock window) |
| `compact` | 1200 | 720 | 292 | 109 | today's 1200x720 window declared over the full 292x109 mm → lower px/mm, smaller UI, more content |
| `hd`      | 1280 | 720 | 292 | 109 | classic HD canvas, full physical width |
| `dense`   | 1920 | 720 | 153 | 87 | full canvas at small physical size → high px/mm → forced dense scale (the shipped trick) |
| `stock`   | passthrough | passthrough | passthrough | passthrough | byte-identical shipped behaviour |

Explicit overrides win per field: `NAC_CARPLAY_W/H` (1..8192), `NAC_CARPLAY_PHYS_W/PHYS_H`
(1..2000 mm). Env: `NAC_CARPLAY_PROFILE=full|compact|hd|dense|stock`.

**Inferred stock declaration on this panel** (static RE of `configureDipo` +
`identifyDisplayType` + `setScreenType`): 1920 px wide → eEcranType 4 (5 if the
model string contains "DS"), and for types 4/5 `configureDipo` forces the declared
width to `0x4b0` = **1200x720** at **153x87 mm** (type 5: 183x109 mm). That is why
stock CarPlay is a small window on the 1920x720 panel.

## 2. Call path (all vaddrs in `libCarPlayAL.so.1.0.0`, sha256
`d413022b0a324ac14c890c90892cc3ba246786a1d2e7e36a366f03d4d7c18377`, 1,374,068 B)

- `CCarPlayManagerModel::setScreenSize(w,h)` @ `0x37d51668` → stores `w@+0xab4`, `h@+0xab8`; w>800 → `setIsHDScreenPresent(true)`
- `CCarPlayManagerModel::configureDipo()` @ `0x37d5111c` (exported, size 1356):
  `getScreenType(this+0xaac, &t, this+0xabc, this+0xac0)` fills physical-mm
  out-params; if `getEcranType()` ∈ {4,5} → `mov r0,#0x4b0` @ `0x37d514a0`,
  `str r0,[r4,#0xab4]` @ `0x37d514a4` (force width 1200)
- then `ldr r0,[r4,#0xab4]; ldr r1,[r4,#0xab8]; ldr r2,[r4,#0xabc]; ldr r3,[r4,#0xac0]`
  and `bl 0x37d3c888` (PLT stub @ `0x37d511dc`, JMPREL entry 739) →
  **`CCarPlayConfigurationManager::setClientProperties(w,h,physW,physH)` @ `0x37d5e4fc`** (size 4268)
- `setClientProperties` builds `CE_CONF_DisplayProps` (layout above), debug-logs
  `widthPixels/highPixels/widthPhysical/heightPhysical`, and forwards via
  `m_pIServiceConfiguration` vtable `+0x3c` → `setVideoConfiguration()`.
  Arg order = **(width, height, physW, physH)** → struct `+0xc/+0x08/+0x14/+0x10`.

The shim rewrites these four arguments; everything downstream is the shipped code.

## 3. Files

- `emulator-rt/guest-src/nac_carplay_profile.c` — the shim (profile table embedded;
  `tests/` locks it to the Python table). Constructor parses env once; interposed
  symbol defined via `__asm__` name; real function via `dlsym((void*)-1, …)`.
- `emulator-rt/guest-src/build_carplay_profile.sh` — zig build
  (`arm-linux.3.10.0-gnueabihf.2.18 -mcpu=cortex_a9 -nostdlib -fPIC`, linked with
  `zig ld.lld -m armelf_linux_eabi -shared --hash-style=both --allow-shlib-undefined`
  against the rootfs `libdl-2.18.so` + `libc.so.6`) → `emulator-rt/guest/libNacCarPlayProfile.so`
  (6588 B, ET_DYN EM_ARM; defines the mangled symbol GLOBAL FUNC, imports only
  `getenv/fprintf/stderr/dlsym` — verified by test).
- `tools/prepare_rt.py` — `build_carplay_profile()` in the build list.
- `tools/carplay_profiles.py` — canonical table, resolver, validation, and the
  exact command text (`list|validate-cmd|env|guest-command|real-unit-command|table|resolve|exports`).
- `tools/carplay_profile.sh` — thin CLI over the above (`list|validate|env|guest-command|real-unit-command|revert`).
- `tools/stock_full_boot.py` — `carplay_env_lines()` validates `NAC_CARPLAY_*` at
  image-build time (invalid → build refuses, fail-safe to stock) and emits
  `nac-full/run/systemd/system/nac-report.service.d/zz-nac-carplay.conf`
  + stages the shim into `nac-full/helpers/` **only when a profile is set**
  (default image byte-identical).
- `emulator-rt/guest/stock-overlay/report.sh` — CarPlay direct-run block prepends
  `LD_PRELOAD=/tmp/nac/libNacCarPlayProfile.so` + `NAC_CARPLAY_*` only when set,
  and prints `NAC_FULLOS_CARPLAY_PROFILE profile=… preload=…`.
- `tests/test_carplay_profile.py` — 33 offline tests (see §0.5).

**Fact (offline image matrix, `evidence/carplay-profile-2026-11-28/offline-image-matrix.txt`):**

| build | records | `zz-nac-carplay.conf` | shim in `nac-full/helpers` | shim in diag `/nac` |
|---|---|---|---|---|
| display=0, no profile | 208 | absent | absent | absent |
| display=0, `full` | 210 | present (`Environment=NAC_CARPLAY_PROFILE=full`) | present, sha256 `c907a56d…` = committed | absent |
| display=1, no profile | 767 | absent | absent | **present** (inert: no env → no preload) |
| display=1, `full` | 769 | present (+`NAC_FULLOS_CARPLAY_SETTLE`) | present, same sha | present |

`tools/prepare_rt.py` packs every `emulator-rt/guest/` file into the diagnostic
payload, so with `--with-display` the shim rides in `/nac` regardless; the
**drop-in is the real gate** (no `NAC_CARPLAY_*` env → `report.sh` never
preloads). Packed `report.sh` and helper `.so` are byte-identical to the repo
sources in every build.

## 4. How to run (emulator, dry-run — no iPhone needed to see the marker)

**Fact (2026-11-28, from committed run artifacts): the marker needs the display
lane.** `NAC_CARPLAY_PROFILE_APPLIED` is emitted from
`setClientProperties`, which the AL only reaches via
`CarPlayHMIUIFwkAdaptor::initialize` → `setScreenSize` → `configureDipo`, i.e.
after the HMI library has initialised against the UIFwk master. In the
no-display stock lane there is no `UIFwkMasterProcess`
(`evidence/m5-20261128-172802/procs.tsv`), the shipped `CarPlayApplication`
**SIGSEGVs** within seconds (`crashes.tsv`: pid 28405, `signal=11`,
`pc=0x37686820`) and its log holds only `Time has been changed`. So run with
`--with-display` — the configuration where `carplay-stock-mac1/mac2` reached
PASS in 76 s.

```sh
# build the guest runtime incl. the shim (once)
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py     # or full prepare_rt.py

# boot the stock full-OS lane with display, profile=full baked in (gate is
# acquired by the tool itself; one QEMU at a time)
NAC_CARPLAY_PROFILE=full NAC_FULLOS_CARPLAY_SETTLE=240 \
  python3 tools/stock_full_boot.py --with-display --timeout 2400 --frame-wait 120 \
  --evidence evidence/carplay-profile-2026-11-28/full-run1
```

The run's console then carries, in this order:

```
NAC_FULLOS_CARPLAY_PROFILE profile=full preload=/tmp/nac/libNacCarPlayProfile.so
NAC_FULLOS_CARPLAY_SETTLE waited=<n>s budget=240s
NAC_FULLOS_CARPLAY_DIRECT state=alive pid=<pid>          <- shipped app still up
NAC_FULLOS_CARPLAY_LOADED_COUNT n=1
NAC_FULLOS_CARPLAY_APPLIED_COUNT n=1
NAC_FULLOS_CARPLAY_INVALID_COUNT n=0
NAC_FULLOS_CARPLAY_ERROR_COUNT n=0
NAC_FULLOS_CARPLAY_GEOM width=1920 height=720 physW=292 physH=109
```

`report.sh` polls for the marker (default budget 150 s, `NAC_FULLOS_CARPLAY_SETTLE`
overrides it) instead of sampling at 8 s, because the AL gets there only after
the HMI adaptor is up. The stock lane (no `NAC_CARPLAY_*`) keeps its original
8 s window and prints no profile markers. `APPLIED_COUNT n=0` with
`DIRECT state=alive` means the shipped app ran but never reached
`setClientProperties` — a no-claim, not a pass.

Read the `orig_*` fields in the APPLIED line, not just the new ones: the
emulator's stock values are not necessarily the panel's. If the guest reports
hardware `"AIO"`, `configureDipo` skips the 1200-px cap and the *stock* width
may already be 1920 while the physical mm stay 153x87 — then the profile still
changes the declared display (292x109), which is the field that drives UI
scale. Never edit shipped bytes to make the numbers look better.

# or one-shot inside a booted stock guest (same path as report.sh):
tools/carplay_profile.sh guest-command full        # paste the printed command
# expect: NAC_CARPLAY_PROFILE_LOADED profile=full active=1 w=1920 h=720 physW=292 physH=109
#         NAC_CARPLAY_PROFILE_APPLIED profile=full width=1920 height=720 physW=292 physH=109 orig_width=1200 …
```

Revert (default): `tools/carplay_profile.sh revert` — kills a manual run,
restarts the shipped unit, prints a marker-count check. Nothing on disk was
changed, so there is nothing else to undo.

## 4a. Dry-run log: full-run1 = NO_CLAIM (2026-11-28)

First gated run (`evidence/carplay-profile-2026-11-28/full-run1`, display lane,
`NAC_RT_SMP=4`, image `99f7cae8…`): the shipped `CarPlayApplication` **started
and stayed alive** (`NAC_FULLOS_CARPLAY_DIRECT state=alive pid=13354`) with the
HMI dependency up (`org.ovip.uifwk owner=1`, `UIFwkMasterProcess pid=2324`), but
**no `NAC_CARPLAY_PROFILE_*` marker appeared** — `report.sh`'s guard was false,
so nothing was preloaded and `setClientProperties` was never observed.
`tools/carplay_profile_witness.py` says `NO_CLAIM`; the run itself was PARTIAL
for the known reason (`frames=0` in the software-compose path, no
DisplayManager/DisplayConfiguration name owner).

The console cannot say *which* half of the guard failed (the drop-in's
`Environment=` reaching the unit vs. the `.so` being visible at `/tmp/nac`), so
two changes followed: the guard inputs are now printed unconditionally
(`NAC_FULLOS_CARPLAY_GUARD env=[…] shim=…`), the shim is resolved from `/tmp/nac`
or `/nac`, and the profile env is **also** baked into our own
`nac-report.service` unit — still our overlay, never a shipped byte. Details and
the three possible next outcomes: `evidence/carplay-profile-2026-11-28/full-run1/NOTES.md`.

## 4b. Status: emulator proof blocked on B7 (stock-lane HMI), not on the shim

The board records **B7: the stock lane's HMI does not come up on this host**
(`ovip-sys-hmi-uifwkappprocess` fails, no HMI stream frames; layout2..5 show the
same failure at 19:58–20:27, i.e. before full-run1). full-run1 is consistent
with that and is a **no-claim for a lane-level reason**:

- `ovip-sys-hmi-uifwkappprocess.service` failed (`main process exited,
  status=1/FAILURE`), `com.ovip.uifwk.internalApplicationService owner=0`,
  `frames=0`. Without `HMIInternalApplication` the shipped
  `CarPlayHMIUIFwkAdaptor::initialize()` cannot complete, so
  `setClientProperties` — the single call this lane shapes — is unreachable no
  matter what the shim does.
- Crash entries in that run are `sem_cfg` and `sh` (signal 6), **not**
  `CarPlayApplication`.
- Correction to the first reading of the run: the shipped
  `CarPlayApplication` **did start and stay alive**
  (`NAC_FULLOS_CARPLAY_DIRECT state=alive pid=13354`). What never happened is
  the profile applying.

The guard being false in that boot is a separate, orthogonal observation: the
profile env / staged shim did not reach `report.sh`, independent of the HMI
failure. Both halves are now instrumented and double-covered
(`NAC_FULLOS_CARPLAY_GUARD`, shim from `/tmp/nac` or `/nac`, env baked into
`nac-report.service` as well as its drop-in).

**So: the 1920x720/292x109 claim remains unproven, blocked on B7.** The shim's
own evidence (symbol, PLT interposability, table sync, packed image, byte-identical
`c907a56d…`) is unaffected. Re-run the same command when B7 is fixed.

## 4c. Second proof path: the COMBINED lane (works while the stock lane is broken)

The stock systemd lane is blocked on B7 (§4b), but the combined lane
(`run-real.sh` / `tools/run_visible_emu.py`: real HMI + real app child) has a
working master. The profile can be proven there too, and this is now wired:

- `tools/qemu_rt3.py` forwards `NAC_CARPLAY_{PROFILE,W,H,PHYS_W,PHYS_H}` into
  the guest env after validating them with `carplay_profiles.resolve_profile`
  (a typo fails on the host, not silently in the guest).
- `emulator-rt/guest/rt-start.sh` preloads `/tmp/nac/libNacCarPlayProfile.so`
  in front of the stream bridge for the app child, **only** when one of those
  vars is set; with no `NAC_CARPLAY_*` the `LD_PRELOAD` is exactly the bridge as
  before (default lane byte-behaviour unchanged). It logs
  `NAC_RT_CARPLAY_PRELOAD=…` or `NAC_RT_CARPLAY_SHIM_MISSING`.
- `tools/carplay_combined_witness.py` boots that lane with
  `NAC_RT_APPS=/usr/share/ovip/CarPlayApplication/CarPlayApplication`,
  `NAC_CARPLAY_PROFILE=full`, reads the app's own log
  (`/tmp/nac-combined-app-1.log`) through the console mailbox and passes only
  on `NAC_CARPLAY_PROFILE_APPLIED` plus the applied geometry.

**What that proves (and what it does not):** it proves, in the guest, that the
SHIPPED CarPlay AL reached the interposed `setClientProperties` and then
carried the applied display numbers onward — i.e. the shim works and the
declared geometry is 1920x720 / 292x109 mm rather than stock. It does **not**
prove a phone session: no iPhone is attached, no CarPlay/AirPlay link is
established, and the `/info displays[0]` payload never reaches a device. The
real-unit command (§5) stays the end-to-end proof.

Run it (gate + `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py` first):

```sh
python3 tools/carplay_combined_witness.py    # evidence/carplay-combined/
```

### Run 1 result (2026-11-28, `evidence/carplay-combined/console-run1.log`)

26 probes over ~11 min, combined lane healthy (`HMI_READY=1 first_swap_wait=124s`,
`CAROUSEL_READY`):

- **Proven:** `NAC_RT_CARPLAY_PRELOAD=/tmp/nac/libNacCarPlayProfile.so:…bridge…`
  and **`CAPP_LOADED=1` in 26/26 probes** — the shim's constructor ran *inside*
  the shipped `CarPlayApplication` in the guest. Host → kernel cmdline →
  `rt-start.sh` → `LD_PRELOAD` → shipped binary is now an observed chain.
- **Not proven:** `CAPP_APPLIED=0` in 26/26 (`CAPP_ERROR=0`,
  `CAPP_INVALID=0`). `setClientProperties` was never reached, so there is **no
  geometry line and no claim** on 1920x720/292x109.
- The run ended on a guest-launcher exit before the 900 s budget and the
  witness's end-of-run log dump did not fire, so the app's own last lines were
  lost. Fixed (`44ae7d4`): each probe now also carries a 6-line
  `tail` of the app log and `CAPP_PROCS`, and `finish()` always runs.

Inference (not a claim): the same dependency B7 exposes — the AL reaches
`configureDipo` through `CarPlayHMIUIFwkAdaptor::initialize`/`onServiceStarted`,
so an app whose HMI client never completes registration shows `LOADED` without
`APPLIED`. The next run's log tail will name the stopping point.

Morning command (the one to run):

```sh
sh tools/qemu_gate.sh python3 -u tools/carplay_combined_witness.py
```

## 5. Real-unit command (try FIRST for fullscreen; bench/rooted unit only)

**Fact:** the unit runs `ovip-sys-conn-carplayapplication.service`
(`ExecStart=/usr/share/ovip/CarPlayApplication/CarPlayApplication -platform wayland`).
**Unproven on a real NAC** — `vehicle_tested=false`, `installable=false`.

```sh
# stage the shim once: scp emulator-rt/guest/libNacCarPlayProfile.so root@<unit>:/tmp/
systemctl stop ovip-sys-conn-carplayapplication.service
LD_PRELOAD=/tmp/libNacCarPlayProfile.so NAC_CARPLAY_PROFILE=full \
  /usr/share/ovip/CarPlayApplication/CarPlayApplication -platform wayland \
  2>&1 | tee /tmp/carplay-profile.log &
# plug the phone, then:
grep NAC_CARPLAY_PROFILE_APPLIED /tmp/carplay-profile.log
# revert:
systemctl start ovip-sys-conn-carplayapplication.service
```

Exact text also printed by `tools/carplay_profile.sh real-unit-command full`.

## 6. Proven vs inferred

- **Fact (in-guest, 2026-11-28):** the shim loads into the SHIPPED
  `CarPlayApplication` in the combined lane — `NAC_RT_CARPLAY_PRELOAD` set and
  `CAPP_LOADED=1` in 26/26 probes (`evidence/carplay-combined/console-run1.log`).
- **Fact:** symbol/vaddr/bind/type, absence of `DT_SYMBOLIC`/`BIND_NOW`, PLT call
  chain, `CE_CONF_DisplayProps` layout, shim build + exports (byte-identical on
  rebuild), 44/44 offline tests, env wiring code paths (`--check`, `build_image()`
  + cpio inspection: profile image packs the drop-in + shim, default image packs
  neither), and the display-lane requirement from committed artifacts (§4).
- **Inference:** stock declares 1200x720@153x87 mm (or 183x109 for "DS") on this
  panel — from `configureDipo`'s `0x4b0` force + `setScreenType` mm table; the
  phone-side effect of each profile (canvas size, UI scale) follows from the
  declared fields but has **not** been observed with a phone.
- **Unproven:** the profile actually applying in the guest. `full-run1`
  (stock lane, §4a) and `carplay-combined` run 1 (§4c) both reached the app
  without `NAC_CARPLAY_PROFILE_APPLIED`, so the applied geometry has **never**
  been captured; the 1920x720/292x109 declaration is unproven, and so is
  everything on a real vehicle. `vehicle_tested=false`, `installable=false`.

## 7. Fallback (documented, NOT used)

If LD_PRELOAD interposition were ever defeated (e.g. a future build adds
`DT_BIND_NOW`), the alternative would be an in-memory patch of the `mov r0,#0x4b0`
at `0x37d514a0` inside `configureDipo` — still no on-disk byte change, but it would
not cover the physical-mm args, so the shim is strictly better. A shipped-byte
patch would be unavoidable only if both failed; in that case stop and document
per the repo rules.
