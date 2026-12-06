# W18 — nav strace prep: the NDS data-open question made a syscall observation

**Date:** 2026-12-06 · **Worker:** W18 (offline; **no QEMU, no gate lock, no gated
command, no build**) · **Branch:** `zeron/orch-nav-strace` · **Worktree:**
`b7cbce/orch-nav-strace`
**Scope:** B5 / board §7.11b follow-up, D7. Turn "rc=139 persists with the real
dataset staged" into three answerable observations, and stage the provider leg.
**References:** board §7.11b, `notes/re/nds-crash-2026-12-06.md` (W10),
`notes/nav-emulator-fdt-2026-11-29.md`, `notes/W4-NAV-INTERNET.md`,
`notes/re/nds-map-2026-11-28.md`.

**Honesty invariants unchanged:** `vehicle_tested=false`, `installable=false`.
Nothing here is a runtime claim: this pass produced no QEMU run, so every
statement below is either a read-only measurement of shipped bytes / host files
(§2) or an authored script/plan (§3–§5). No firmware, NAND, eMMC or SWL byte was
written; the SD image was opened read-only (`rb`) by a purpose-built ext4 reader.

---

## 1. What this pass delivers

| File | What it is |
|---|---|
| `tools/nav_strace_run.sh` | Gated runner. `ready` / `preflight` never touch QEMU; `run` refuses to start without an explicit orchestrator grant (`--go <slot>` or `--wait-go` on a mailbox line `GO slot=<n>`). Enforces in-lane `SIX_EVIDENCE`, hashes the SD rootfs and the owner map image before/after, fails closed on a leftover QEMU or slot lock, then emits the readout. |
| `tools/nav_strace_readout.py` | Fail-closed classifier for the three questions. Every answer is a closed value (`yes:opened`, `no:ENOENT`, `observed`, `absent`) or `inconclusive:<why>`; a missing marker is never read as a negative. |
| `tools/nav_rootfs_probe.py` | Read-only ext4 lookup inside the boot SD image (no mount, no e2fsprogs, no root). Used to answer "is strace in the guest?" offline — see §2.1. |
| `emulator-rt/guest-src/nac_nav_open_spy.c` + `build_nav_open_spy.sh` | Opt-in `LD_PRELOAD` `open/open64/openat/openat64/fopen/__open_2/__openat_2` + `read/pread64` + `__xstat` spy for NavKitApp/GenKit. Observes and forwards; never draws, never edits a shipped byte. Logs `NAV_SPY_*` markers (§3.3). |
| `emulator-rt/guest/nac-tile-apps.sh` (edit) | When `NAC_RT_NAV_OPEN_SPY=1` and the `.so` exists, adds it to the existing `LD_PRELOAD` word for **NavKitApp and GenKit** (all four launcher branches) and passes `NAC_NAV_OPEN_SPY=1 NAC_NAV_SPY_LOG=… [NAC_NAV_SPY_REGISTRY=1]`. Off ⇒ behaviour unchanged. |
| `emulator-rt/guest/hmi-start.sh` (edit) | Persists `NAC_RT_NAV_OPEN_SPY` / `NAC_RT_NAV_SPY_REGISTRY` in `/tmp/nac-tile-diag.env` (the initramfs shell does not inherit the boot env; same pattern as the stat-spy knobs). |
| `tools/qemu_rt3.py` (edit) | Adds `NAC_RT_NAV_OPEN_SPY` / `NAC_RT_NAV_SPY_` to `DIAG_ENV_PREFIXES`, so the two switches ride the short `export` preamble instead of the 1015-byte entry line (the trap that aborted the 2026-11-29 nav run pre-QEMU). |
| `emulator-rt/guest/nac-evidence.sh` (edit) | `nav` mode prints the spy log (`SIX_NAV_SPY` … `SIX_NAV_SPY_END`, bounded `head -160`), so the markers reach the console evidence even when `tail -60 navkit.log` truncates. |
| `tools/prepare_rt.py` (edit) | `build_nav_open_spy()` in `run_all()` so the `.so` is built into the guest runtime with every other helper. |
| `tests/test_nav_strace_prep.py` | 30 offline tests: readout classifier on synthetic logs, spy/wiring structural contract (markers emitted, registry window pinned, data-only token check, launcher gating), runner fail-closed behaviour (no grant ⇒ exit 4, bad slot ⇒ exit 2, no `qemu-system-arm` invocation outside the gate). |

Not built in this pass (per the fleet rule "build host side only with a slot
GO"): `libNacNavOpenSpy.so` and `rt.cpio.gz`. The C source passed a
**syntax-only** check (`clang -fsyntax-only -target armv7-linux-gnueabihf
-std=gnu99 -Wall -Wextra`), which produces no artifact. The real compile/link is
step 1 of the granted run (§3.2).

---

## 2. Offline findings that shaped the run

### 2.1 `strace` is **not** in the SD rootfs — the preload spy is the operative leg

`tools/nav_rootfs_probe.py` reads the ext4 image directly (superblock → group
descriptors → inode table → extents → directory blocks), read-only:

```
NAV_ROOTFS_IMAGE path=…/firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img
                 sha256=6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d
                 bytes=1073741824
NAV_ROOTFS_MISSING path=/usr/bin/strace
NAV_ROOTFS_MISSING path=/bin/strace
NAV_ROOTFS_MISSING path=/usr/sbin/strace
NAV_ROOTFS_MISSING path=/usr/bin/ltrace
```

The image hash equals the pinned pristine bundle copy in
`tools/check_rootfs_image.py` (`6c83c8b1…56387d`) — the probe is looking at the
real boot image, not a stray file. `NAV_ROOTFS_LS dir=/usr/bin entries=435`
contains no `strace`; `/bin/busybox` (inode 8234, 708 536 B) has **no** `strace`
applet (`b"strace" not in` its bytes); there is also **no `dbus-monitor`** in
`/usr/bin` (only `dbus-daemon`, `dbus-launch`, `dbus-run-session`, `dbus-send`,
`dlt-dbus`).

Consequences, both recorded in the deliverables:

* The runner's `preflight` runs this probe and prints
  `NAV_PREFLIGHT ok key=strace value=absent` / `NAV_PREFLIGHT mode=spy
  reason=strace_absent`. It never claims a strace run.
* D-Bus **signatures** cannot be harvested with `dbus-monitor` either; the
  provider mock must log the inbound signature itself (`dbus_message_get_signature`)
  — see §5.2.

### 2.2 All three unowned names are GenKit-owned on the car (shipped unit files)

| Shipped file (W4 44.07.33.32 rootfs) | sha256 | Fact |
|---|---|---|
| `usr/share/dbus-1/system-services/org.genivi.mapviewer.Session.service` | `93f83e18e13f0b20dc5edfadf006413c4b1e902f62411c359594d3c31a1aeb88` | `SystemdService=genkit.service` |
| `usr/share/dbus-1/system-services/com.tomtom.mapdataaccess.MapDataAccessControl.service` | `fc0b5deafe8c67ecae333bd1a5a4723c9d5adc4c77296d56f82a5c2079dff25a` | `SystemdService=genkit.service` |
| `usr/share/dbus-1/system-services/com.tomtom.safetylocationinfo.SafetyLocationInfoControl.service` | `008d734f43380e87da8299589fac53c797a7cd93cea4e9ae2991e6c5c9f9cd96` | `SystemdService=genkit.service` |
| `usr/share/ovip/AppFwk/Nav/MapViewerService.xml` | `fead43089fbbe9498da6abad932eb8a51dbba0468fee1d84a77f0f9447ef7a40` | busname `org.genivi.mapviewer.Session`, interface `com.genivi.afw.MapViewer.Session` v1.0, plugin `libMapViewerPlugin.so` |
| `usr/share/ovip/AppFwk/Nav/MapDataAccessService.xml` | `47f9e2486e475822d3c0c76c0b349d0c10be5ef078bc11450bf0b4499d967499` | busname `com.tomtom.mapdataaccess.MapDataAccessControl`, interface `com.genivi.afw.MapDataAccess.MapDataAccessControl` v1.1, plugin `libMapDataAccessPlugin.so` |

`etc/dbus-1/system.d.closed/genkit-dbus.conf` allows GenKit to own all three
(plus `com.tomtom.mapviewer.{Debug,Performance,MapViewerControl}`,
`org.genivi.mapviewer.{Configuration,MapViewerControl}`) and allows the nav app
to send to them. So a data-only mock that owns the three names is **standing in
for GenKit**, exactly like the proven `org.genivi.navigationcore.*` mock stands
in for GenKit — not a new architecture.

### 2.3 The registry slot the crash dereferences is a typed NRemoting holder table

`libNavKit.NDS.so` (`ff996fbe…`) carries 120
`N9NRemoting20IServiceRegistration13ServiceHolderI<Type>E` RTTI names. The
`ILocationStorage` family is complete:

```
N9NRemoting20IServiceRegistration13ServiceHolderIN10NLocations16ILocationStorageEEE
N9NRemoting20IServiceRegistration13ServiceHolderIN10NLocations16CLocationStorageEEE
N9NRemoting20IServiceRegistration19LegacyServiceHolderIN10NLocations16CLocationStorageEEE
N9NRemoting20IServiceRegistration19LegacyServiceHolderIN10NLocations16ILocationStorageEEE
N9NRemoting20IServiceRegistration18AliasServiceHolderIN10NLocations16CLocationStorageENS2_16ILocationStorageEEE
N9NRemoting20IServiceRegistration21ConcreteServiceHolderIN10NLocations16ILocationStorageENS2_16CLocationStorageEEE
```

Interpretation (W10 §2.3, unchanged): the ctor at `0x38f8b22c` stores the
dependency at `this+0x40` and dereferences it at `0x38f8b2cc`; the dependency
came from a registry getter, so "null dependency" means **the holder exists but
no instance is bound on that path yet** — which is what Q2 must show, not
assume.

### 2.4 The exact call chain, and the storage word the spy dumps

Disassembled read-only from the pinned library (`objdump -d` + a segment-aware
reader; `vaddr = 0x37970000 + file_offset`):

```
0x38f8b330  push {r4,lr}; mov r4,r0
0x38f8b338  bl 0x3823b4d4            ; global runtime getter
0x38f8b33c  bl 0x37c7cab4            ; Meyers-singleton getter  -> &storage
0x38f8b340  ldr r3,[r0]              ; *(storage)
0x38f8b344  ldr r1,[r3]              ; slot 0
0x38f8b348  blx r1                   ; -> the dependency (null in the crash)
0x38f8b34c  mov r1,r0 ; mov r0,r4
0x38f8b354  bl 0x38f8b22c            ; NLocations::CLocationStorage ctor
```

`0x37c7cab4` computes its GOT base as `0x37c7cad8 + 0x2eca81c = 0x3ab472f4`,
guards on `[base+0x4c]`, stores `0x3a427cd0` at `[base+0x50]` and returns
`base+0x50`. Therefore **storage VA `0x3ab47344`** (offset `0x31d7344` from the
module base) holds `0x3a427cd0`; the words at `0x3a427cd0` in the file are:

```
0x3a427cd0: 37c739dc  00000000  3a427cec  3a427d24  00000018  00000000  3a427ba0 ...
```

`0x37c739dc` is a this-adjusting thunk (`ldr r3,[r0]; ldr r1,[r3,#-0x14];
add r0,r0,r1; b 0x37c7394c`).

**Which word is the bound instance is not settled statically** — the region at
`0x3a427cc8…` does not match a plain Itanium vtable header (no typeinfo at
`vptr-4`), so two readings survive: (a) `0x3ab47344` *is* the static object and
`0x3a427cd0` its vptr/entry table, or (b) `0x3a427cd0` is the object and
`0x37c739dc` its first function pointer. That ambiguity is exactly why the spy
dumps a **four-word window at up to four tracked opens** instead of asserting an
answer: if a word in the window is `0` at every phase, nothing was bound on that
path; if a word changes, the change names the moment of binding. The note does
not promote either reading to a fact.

### 2.5 Side finding: `libNacCrash.so` prints **r2** as `fp=` (static ABI only)

`emulator-rt/guest-src/nac_crash.c:117-121` maps the ucontext as
`pc=u[23]` (offset 92), `lr=u[22]` (88), `sp=u[21]` (84), `fault=u[25]` (100) —
consistent with `sigcontext.arm_r0` at offset 32 — and then reads
`fp = u[10]`, **offset 40**, i.e. `arm_r2`. ARM `sigcontext` has no `arm_fp`
field (`arm_r0..arm_r15, cpsr, fault_address`), so the field printed as `fp` is
`arm_r2` and the frame-pointer walk starts from it (guarded: `fp > sp && fp <
sp+0x800000`, so it normally prints nothing).

* Observed: the offsets in that file and the ARM `sigcontext` layout.
* Inference (not proven): this would make `NAC_RT_CRASH ... fp=` and
  `NAC_RT_CRASH_STACK` unreliable whenever the guard happens to pass.
* Not mine to fix: `nac_crash.c` is shared with W1/W9. Queued suggestion — add
  `NAC_RT_CRASH_REGS r0=… r1=… r5=…` using `u[8]`/`u[9]`/`u[13]` in the **W9
  B8 lane**, which is where crash attribution lives. My run does not need it
  (the spy answers the dataset question; W10 §4 already states the dataset
  verdict independently).

---

## 3. The run: what it asks, what it must print, and how it is gated

### 3.1 Where it must run

The runner needs both the owner-map staging hook (`NAC_RT_OWNER_MAP=1` in
`tools/six_tile_witness.py`, commit `796fdf1` + `13cfbe2` on
`zeron/orch-nav-fdt`) and this branch's spy wiring, plus the `firmware/`
symlink and `tools/zig/` toolchain that this clean worktree does not carry.
So the run happens **in the nav lane worktree** after merging/cherry-picking
this branch:

```
# in b7cbce/orch-nav-fdt (or the lane that owns the next nav slot)
git merge --no-ff zeron/orch-nav-strace      # or: git cherry-pick <this commit>
sh tools/nav_strace_run.sh ready             # fail-closed preflight, no QEMU
```

`preflight` fails (exit 3) if any of these is missing, before anything can
start: gate script, witness, owner-map hook, spy hook, spy `.so`, owner wrapper
+ image (+ `readonly=on` in the wrapper), pinned SD rootfs, and a cwd that is
not the lead checkout (`/Users/marko/Documents/peugeot`, §7.3 hygiene rule).

### 3.2 The exact gated command (needs `GO slot=<n>`)

```
# one-time, inside the granted window, ≤2 guests, no other build:
sh emulator-rt/guest-src/build_nav_open_spy.sh
NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py          # bakes the .so into rt.cpio.gz
sh tools/nav_strace_run.sh build --go <n>              # or: the two lines above

sh tools/nav_strace_run.sh run --go <slot>             # after the GO message
# equivalent manual form, if the orchestrator prefers to type it:
SIX_TILES=nav SIX_EVIDENCE=$PWD/evidence/nav-2026-12-06/nav-strace-<tag> \
SIX_DEADLINE=2400 SIX_DIAG=1 \
NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh \
NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<slot> \
NAC_RT_NAV_FDT=1 NAC_RT_NAV_STACK_ALL=1 NAC_RT_NAVCORE_MOCK=1 \
NAC_RT_NAV_OPEN_SPY=1 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_OWNER_MAP=1 \
NAC_RT_DBUS_TRACE=1 \
  sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

`NAC_RT_SMP=1`, `NAC_RT_STREAM_PARK=0`, `NAC_QEMU_SLOTS=3` and the slot-pinned
port base are the fleet rules; `NAC_RT_NAV_OPEN_SPY=1` is the only addition to
W16's run2 environment and is default-off everywhere else.

### 3.3 The three questions and the markers that answer them

| Question | Marker(s) | Answers |
|---|---|---|
| **Q1** did `openat("/media/nav/map/ROOT.NDS")` happen, and with what result | `NAV_SPY_ROOT path=/media/nav/map/ROOT.NDS result=…`, plus `NAV_SPY_OPEN kind=… flags=… rc=… errno=… errno_name=…` and `NAV_SPY_READ fd=… bytes=… total=…` | `no:ENOENT` ⇒ pure dataset/staging gap; `yes:error(errno=…)` ⇒ permissions/IO; `yes:opened` + `read_bytes_total=0` ⇒ open succeeded, pager never ran; `yes:opened` + reads > 0 ⇒ SQLite/ZipVFS consumed the file and the failure is **schema/NDS-internal** (W10 §4 case) |
| **Q2** who populates the NRemoting registry slot 0 for `ILocationStorage` | `NAV_SPY_REG phase=open#N base=… storage=… obj=… w0..w3=…` | `observed` with two phases: a word that is `0` in every phase ⇒ nothing bound before the crash; a word that changes ⇒ the phase (and therefore the open that triggered it) is where binding happened. Offsets pinned to `ff996fbe…`; unreadable window ⇒ `state=unavailable reason=…` (honest, not a guess) |
| **Q3** is `/run/navkit` created, and by whom | `NO_NAVKIT_SOCKET` (absent) vs `ss -lx`/`ls -l /run/navkit` output in `SIX_NAV_SOCK`; `NAC_TILE_NAV_STACK launch=…` ordering; `NAC_FDT_FIXTURE_STAGED` | `absent` (never created, current state) or `socket_seen` + the `ls -l` owner column; "by whom" stays **open** unless `ls -l`/`/proc/<pid>/fd` links name a process — the readout says so instead of guessing |

Supporting facts the readout also extracts: `NAC_OWNER_MAP_READY target=/media/nav/map ro=1
manifest_sha256=…` (or `NAC_OWNER_MAP_REFUSED reason=…`), the `SIX_NAV_FDT`
block (expect `0/0/0/1` = outcome C), six `NAC_NAVCORE_NAME_OWNED … rc=1`,
`NAC_DBUS_CALL svc=<name> … method=…` for the three unowned names,
`ServiceUnknown` count, `NAC_TILE_APP_EXIT tile=nav rc=… secs=…`,
`NAC_RT_CRASH …` lines and `SIX nav open pixels=…`.

**Staging refusals are never read as dataset answers.** §7.17 run5 on
`zeron/orch-nav-mapsd` ended `NAC_OWNER_MAP_REFUSED reason=missing_container`
(the overlay presented the tree without the `ROOT.NDS`/`PRODUCT.NDS` names the
helper requires), so the engine saw no dataset and an `ENOENT` there says nothing
about NDS. The readout carries `staging_refused=<reason|no>` on Q1 and, when a
refusal is present and the open did not succeed, prefixes the detail with
"staging was refused … this run does NOT discriminate the dataset question".
Fix staging first; only then does Q1's answer mean what it says.

The readout is fail-closed: `VERDICT COMPLETE` only when Q1–Q3 all have a
non-inconclusive answer; otherwise the JSON lists `open_questions_remaining`
with the exact missing observation. Exit 7 from the runner means "run finished,
questions still open" — the run is then labelled **no-claim** in the board style,
with the exact marker that was missing.

### 3.4 Integrity the runner records (and fails on)

`run.json` plus console-visible lines: `rootfs_before/after` (fails the run if
`rootfs-sd.img` changed), `owner_image_before/after` (same for the map ext4),
`qemu_left` (must be 0), `slot_lock` (`released`), `gate_run_rc`,
`readout_rc`, the full env, and `vehicle_tested=false, installable=false`. The
spy writes only `/tmp/nav-open-spy.log` inside the guest (tmpfs); the map image
is opened by QEMU `readonly=on`; rootfs stays `snapshot=on`.

---

## 4. What the provider leg must NOT do

Two failure modes this lane has already paid for, restated as constraints:

1. **No invented map data (D8).** The mapdata/mapviewer/safetylocation mock may
   answer with *structure* (handles, enums, empty lists, "no data" status) but
   must never synthesise roads, tiles, labels, POIs or speed limits. A map
   screen with fabricated geometry is worse than no screen.
2. **No provider may draw.** The mock owns D-Bus names and returns data; pixels
   come only from the shipped `NavigationApp`/`MapViewer` stack. The contract
   test reuses the navcore mock's forbidden-token check (`rgb`, `pixel`,
   `eglSwapBuffers`, `QImage`, `draw_line`, `fill_rect`).

Also: the mock is **not** a fix for rc=139. W10 §4 proved the crash is inside
`libNavKit.NDS.so` and the dataset verdict stands; the provider leg is what the
app needs *after* the engine survives (D7's map screen). It is planned now so a
surviving engine finds its map services, and so the unowned-name calls stop
being noise in every run.

---

## 5. Plan: data-only `mapdata` / `mapviewer` / `safetylocationinfo` provider

Same pattern as the proven `org.genivi.navigationcore.*` mock
(`emulator-rt/guest-src/nac_navcore_mock.c` + `services.d/41-navcore-mock.sh` +
`tools/navcore_mock_spec.py` + `tests/test_navcore_mock_spec.py`):

1. **Contract table** `tools/nav_mapdata_mock_spec.py` — names, object paths,
   members, in/out signatures, source artifact sha256 pins, the data-only
   forbidden tokens.
2. **Provider** `emulator-rt/guest-src/nac_nav_mapdata_mock.c` — one process,
   preloaded into `/bin/busybox true`, owns the names, logs every inbound call
   with `dbus_message_get_signature` and the argument types it actually
   received, answers from a small data table.
3. **Hook** `emulator-rt/guest/services.d/42-nav-mapdata-mock.sh`, gated on
   `NAC_RT_NAV_MAPDATA_MOCK=1`, same "wait for `org.ovip.uifwk`" shape as
   `41-navcore-mock.sh`.
4. **Test** `tests/test_nav_mapdata_mock_spec.py`, structural, mirroring the
   navcore spec test.
5. **Run markers**: `NAC_MAPDATA_NAME_OWNED`, `NAC_MAPDATA_CALL
   iface=… member=… sig=…`, `NAC_MAPDATA_REPLY member=…`.

### 5.1 Known contract surface (static, pinned)

| Name (bus name == interface) | Object path evidence | Members seen in shipped strings |
|---|---|---|
| `org.genivi.mapviewer.Session` | app side carries the literal `/org/genivi/mapviewer`; the **run's** `NAC_DBUS_CALL path=` line is authoritative (the app builds the path) | `CreateSession`, `GetAllSessions`, `DestroySession`; QML type `mapviewer::session::SSessionsListElement`, signal `sgnSessionDeleted(uint)` |
| `com.tomtom.mapdataaccess.MapDataAccessControl` | `/com/tomtom/mapdataaccess` prefix in `libMapDataAccessPlugin.so` | `GetMapData`, `GetMapAttributes`, `GetPresence`, `GetVersion`; `CWatcherFor_GetMapData` is declared over `QDBusPendingReply<QList<QMap<ushort,QDBusVariant>>, QList<ushort>>` and has signal `sgnGetMapDataFinished` |
| `com.tomtom.safetylocationinfo.SafetyLocationInfoControl` | `/com/tomtom/safetylocationinfo` prefix in `libConnectedPlugin.so` | `GetSafetyLocationInfo`, `GetSupportedSafetyLocationInfoDataKeys`; `CWatcherFor_GetSafetyLocationInfo` |

Pins: `libMapViewerPlugin.so.1.0.0` `e8c738f20307fd80b16b82aa55e9a9b580334d2fb671ad3cd8c9379c67275f3e`,
`libMapDataAccessPlugin.so.1.0.0` `3180c5d424e12302e4ccb1fb3551b5bf6baef88d7a31150ba15ef7d819513ccb`,
`libConnectedPlugin.so.1.0.0` `c81872c132b91868c0a7d40d62705e3f33d2d8dabaf63152d3f1b5f80f9a6188`,
`GenKit` `3d58c6ad71ca6bb899f3a4fd7c09f7900e4fdf9513eaf8ba3bf96ae8923e3790`.

### 5.2 Two-phase build (signatures observed, never invented)

* **Phase A (answers, no data):** own the three names, answer every member with
  the *shipped* out-signature where known (`CreateSession → u` handle,
  `GetAllSessions → a(...)` possibly empty, `GetMapData → aa{us}au` per the
  watcher's pending-reply type, `GetSafetyLocationInfo →` same shape as its
  watcher) and log the inbound signature of everything else. Empty lists and
  `NoData` statuses are data, not fake data.
* **Phase B (typed data, only what a call actually asks for):** extend one
  member at a time from the logged signature and from the app's own reaction
  (`NAC_MAPDATA_CALL` → next diagnostic). No geometry, no tiles, no labels.

The run that decides Phase A ordering is the same strace run: its
`NAC_DBUS_CALL` lines show which of the three names is called first, with which
path, and whether the app blocks/aborts on the `ServiceUnknown` reply. That is
also why `NAC_RT_DBUS_TRACE=1` is in §3.2's env: it adds the `path=` value the
mock must export.

### 5.3 Risks / open decisions

* **Handle plumbing.** `CreateSession` returns a session handle the app reuses
  in later calls; a mock that returns a fresh handle per call or ignores it will
  produce a different failure than the car. Phase A must log the handle each
  call carries (first `u` argument) so the sequence is visible.
* **Readiness ordering.** On the car GenKit owns these names *late* (it is the
  same process that never gets there in the emulator). The mock must start
  before `NavKitApp` (`start_nav_stack`), not after, or the app's first call
  races it — the navcore hook's master-wait pattern is the template.
* **Do not pre-own names GenKit might still reach.** Like
  `com.vehicle.airq` in the climate lane, a mock that owns a name a real daemon
  later claims will make the real daemon fail. Keep the hook opt-in
  (`NAC_RT_NAV_MAPDATA_MOCK=1`) and off in stock lanes.

---

## 6. No-claim list and the exact next discriminating observation

1. **Nav frame / D7 map screen — no-claim** (unchanged). Nothing in this pass
   touches pixels; the last runtime fact is W16's run2 (`rc=139 secs=101`,
   `pixels=0`, `open=false`).
2. **Q1/Q2/Q3 runtime answers — no-claim.** No QEMU in this pass. Next
   observation = the granted run in §3.2; the readout prints `VERDICT COMPLETE`
   or names the missing marker.
3. **Registry semantics — open question by design.** The static window
   (`0x3ab47344` → `0x3a427cd0` → `0x37c739dc`, words listed in §2.4) supports
   two readings; the dump resolves it by comparison across phases. Do not quote
   either reading as fact before the run.
4. **Provider contract signatures — no-claim beyond what is quoted.** The
   table above quotes shipped strings/watcher types only; per-member in/out
   signatures will be *observed* (mock log) before Phase B.
5. **Spy compile — no-claim.** Syntax-checked only; first real compile/link is
   step 1 of the granted window (`build_nav_open_spy.sh`). If the link fails,
   the run is a `no-claim` with `NAV_PREFLIGHT fail key=spy_built`.
6. **`nac_crash.c` fp offset — static-only observation** (§2.5), with the fix
   queued to the W9 B8 lane, not applied here.

**Does this lane need a runtime slot?** Not to finish this deliverable (it is
complete offline). It needs, when the orchestrator chooses to answer the three
questions: one slot, ≤2 guests for the one-time build + one gated nav run
(~15–20 min at the W16 timings), then the slot released with no QEMU/lock left.

---

## 7. Reproduction (host-only; no QEMU, no writes)

```sh
# 1. strace probe inside the pinned SD image
python3 tools/nav_rootfs_probe.py --path /usr/bin/strace
python3 tools/nav_rootfs_probe.py --no-hash --ls /usr/bin | grep -i strace || echo none

# 2. the crash call chain and the registry window (pinned library)
FW=/Users/marko/Documents/peugeot/firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root
/usr/bin/objdump -d --start-address=0x38f8b330 --stop-address=0x38f8b360 \
    "$FW/usr/lib/navkit/libNavKit.NDS.so"
/usr/bin/objdump -d --start-address=0x37c7cab4 --stop-address=0x37c7cb18 \
    "$FW/usr/lib/navkit/libNavKit.NDS.so"
LC_ALL=C strings -a "$FW/usr/lib/navkit/libNavKit.NDS.so" \
  | grep -E "IServiceRegistration.*ILocationStorage" | sort -u

# 3. offline checks for this pass
python3 -m unittest tests.test_nav_strace_prep -v          # 30 tests
python3 tools/nav_strace_readout.py --self-test
clang -fsyntax-only -target armv7-linux-gnueabihf -std=gnu99 \
    -Wall -Wextra -fno-builtin emulator-rt/guest-src/nac_nav_open_spy.c
sh -n tools/nav_strace_run.sh emulator-rt/guest/nac-tile-apps.sh \
      emulator-rt/guest/nac-evidence.sh emulator-rt/guest/hmi-start.sh
```

---

## 8. Integration pass 2026-12-06 — merged with the map-staging lane

**Branch:** `zeron/orch-nav-fidelity-terra` · **Merge:** `zeron/orch-nav-strace`
@`2c35175` into `zeron/orch-nav-fdt` tip `80d87cd` · **Runtime:** none in this
pass (offline tests + preflight only); `vehicle_tested=false`,
`installable=false`.

### 8.1 Merge resolution

Only one content conflict: `emulator-rt/guest/nac-evidence.sh`. The FDT lane
added the whole-log A/B/C counts (`SIX_NAV_FDT`), the strace lane replaced the
same lines with the spy dump (`SIX_NAV_SPY`). Resolution keeps **both** blocks:
the counts and the syscall answer are independent observations and the readout
uses the FDT block as supporting evidence. `nac-tile-apps.sh`, `hmi-start.sh`,
`qemu_rt3.py` and `prepare_rt.py` auto-merged; both lanes' switches coexist
(`NAC_RT_NAV_FDT`, `NAC_RT_NAV_STACK_ALL`, `NAC_RT_NAV_OPEN_SPY`,
`NAC_RT_NAV_SPY_REGISTRY`).

The merge also brings the upstream `main` commits that the strace branch was
based on (docs/evidence only; this worker authored no `GOALS.md`,
`notes/STATUS-*.md` or `notes/INDEX.md` change).

### 8.2 Concrete integration fixes (all default-off or opt-in)

| Fix | Why it was needed |
|---|---|
| **Fail closed on refused/timed-out owner-map staging** (`tools/six_tile_witness.py`) | The fdt hook printed `ready=False refused=True` but still clicked nav, so a refused mount produced an `ENOENT` that could be misread. Now `NAC_RT_OWNER_MAP=1` without a fresh `NAC_OWNER_MAP_READY` records the refusal and calls `finish('owner-map-refused', False)` **before the click**; `summary.json` gains `owner_map{ready,refused,manifest_sha256}` and `no_claim=true`. |
| **Lane-scoped QEMU integrity** (`tools/nav_strace_run.sh`) | `pgrep -f qemu-system-` counts the other two fleet lanes' guests and would fail a good run. Post-run `qemu_left` now counts only QEMUs whose argv carries `$ROOT/`; the global count is still recorded as `qemu_left_global` for the report. |
| **`NAC_RT_NAV_STACK_ALL` reaches the tile shell** (`hmi-start.sh`, `nac-tile-apps.sh`) | Evidence check of `orch-nav-fdt-run2-mapw4-attempt2`: the env var is in the entry line but **0** `NAC_TILE_NAV_EXTRA` markers were printed, i.e. the pre-launch full-name wait never ran. The switch is now persisted in `/tmp/nac-tile-diag.env` and exported by the tile script; the witness also treats the EXTRA wait as stack-pending so it does not re-issue a second launch during the wait. |
| **Preflight checks the merged chain** (`tools/nav_strace_run.sh`) | Now fails closed if any of these disappear: spy diagnostics in `hmi-start.sh`, `NAC_RT_NAV_STACK_ALL` persistence, both evidence blocks, the readout, `nac-owner-map.sh`, `snapshot=on` in `qemu_rt3.py`, and the owner wrapper attaching exactly the image that is hashed (`file=` must equal `$OWNER_IMG`). |
| **Run env recorded honestly** | `run.json` now records the effective `NAV_STACK_ALL` / `NAV_WAIT_SECS` / `SPY_REGISTRY` / `SIX_BOOT_RETRIES` values (caller overrides are no longer misreported as 1). `SIX_BOOT_RETRIES=2` and `NAC_RT_NAVCORE_MOCK_TRACE=1` are added to the lane env. |

The read-only owner-map path is unchanged: the helper still bind-mounts
`$share/map` and remounts it `ro`, and `qemu_rt3.py` still opens the firmware SD
with `snapshot=on`. The wrapper's map image is attached `readonly=on`.

### 8.3 Offline verification (no QEMU, no build)

```
python3 -m unittest tests.test_nav_strace_prep -v        # 36 tests OK
sh tools/check_host.sh                                  # final: 799 tests, 1 error
```

The initial run also failed the brittle assertion
`tag in ('stalled', 'no-master')` in `tests/test_tile_apps_luc_gate.py`; it is
updated for the new `owner-map-refused` no-claim tag. The remaining error is
environmental and unrelated:
`test_instant_boot.TestFleetSlots` needs `emulator-rt/images/rt.cpio.gz`, which
this clean worktree does not have (that image is produced by the forbidden
`prepare_rt` build). No nav test fails.

`sh tools/nav_strace_run.sh preflight` passes every check except
`spy_built` (the `.so` is the first artefact of the granted build step), and
reports the expected pins:

```
NAV_PREFLIGHT ok key=spy_diag_env value=persisted
NAV_PREFLIGHT ok key=nav_stack_all_env value=persisted
NAV_PREFLIGHT ok key=spy_evidence value=present
NAV_PREFLIGHT ok key=nav_fdt_evidence value=present
NAV_PREFLIGHT ok key=rootfs_snapshot value=declared
NAV_PREFLIGHT ok key=owner_image_readonly value=declared
NAV_PREFLIGHT ok key=owner_wrapper_image value=/Users/marko/nac-owner-map-w4/nac-owner-map-w4.ext4
NAV_PREFLIGHT ok key=rootfs_sha256 value=6c83c8b1ca8dcdb9a591ede1ee366a7ec4cfc0cd19dd6d9cd2c62288ad56387d
NAV_PREFLIGHT ok key=strace value=absent   (mode=spy)
NAV_PREFLIGHT fail key=spy_built value=missing
```

`nav_strace_readout.py` was also run against the two committed fdt consoles:
both classify `q3=absent`, `q1/q2=inconclusive:spy_not_loaded`, verdict
`INCOMPLETE` (exit 1) — i.e. the old runs cannot and do not answer the syscall
questions. Attempt 1 additionally surfaces
`NAC_OWNER_MAP_REFUSED reason=nav_already_running` in supporting facts.

### 8.4 Exact gated command (one build + one QEMU; needs `GO slot=<n>`)

```
# inside the granted window, same worktree; no other build, <=2 guests
cd /Users/marko/.local/share/opencode/worktree/b7cbce/orch-nav-fidelity-terra
sh tools/nav_strace_run.sh build --go <n>   # build_nav_open_spy.sh + prepare_rt.py
sh tools/nav_strace_run.sh run --go <n>
# manual equivalent of the first line:
#   NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py
```

`run` performs the preflight, hashes the SD rootfs and owner image before/after,
sets `SIX_BOOT_RETRIES=2`, and forces
`NAC_RT_OWNER_MAP=1 NAC_RT_NAV_OPEN_SPY=1 NAC_RT_NAV_SPY_REGISTRY=1
NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAV_STACK_ALL=1
NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_QEMU_SLOTS=3 NAC_QEMU_SLOT_PREF=<n>`.
The manual equivalent is embedded in the runner; do not retype a shorter one
without `NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh` — that wrapper is
what attaches the map transport **read-only**.

Required assets (all verified by preflight except the built `.so`):

* `firmware/w4-44.07.33.32/emulator/images/rootfs-sd.img` — pinned
  `6c83c8b1…56387d` (opened `snapshot=on`; hash must not change).
* `~/nac-owner-map-w4/nac-owner-map-w4.ext4` + `qemu-owner-map.sh`
  (`readonly=on`, image sha `0de6edd2…a88460ca`), and
  `~/nac-owner-map-w4/share/owner-map-sentinel.sha256` inside it.
* `tools/zig/zig` and `firmware/.../unpacked/rootfs-nand/ubifs-root/lib`
  (for the guest-ABI link of `libNacNavOpenSpy.so`).
* built `emulator-rt/guest/libNacNavOpenSpy.so` + `emulator-rt/images/rt.cpio.gz`
  (first gated step; the preflight fails closed until both exist).
* no `GO` = no run: `run` exits 4 without a grant; the mailbox form is
  `sh tools/nav_strace_run.sh run --wait-go` with `~/.nac-go/nav-strace.txt`
  holding `GO slot=<n>`.

### 8.5 Next observable pass / no-claim

* **Pass for Q1** (the dataset question): `READOUT.txt` has
  `q1_root_nds_open: yes:opened` (ideally with `read_bytes_total > 0`), after a
  `NAC_OWNER_MAP_READY … ro=1` line, and no `NAC_OWNER_MAP_REFUSED`.
* **Pass for Q2**: at least one `NAV_SPY_REG phase=open#N …` snapshot; zero vs
  changing words decides whether `ILocationStorage` was bound.
* **Pass for Q3**: `socket_seen` + `ls -l` owner, or `absent` with
  `NO_NAVKIT_SOCKET`.
* **No-claim** (the expected outcome for the current 139): any of
  `q1/q2 = inconclusive:*`, a staging refusal (now no click at all), a boot that
  stalls before the master owns `org.ovip.uifwk` (labelled retry), or no
  `NAC_TILE_APP_LAUNCH tile=nav`. A `VERDICT COMPLETE` with `q1` still not
  `yes:opened` is **not** a map-screen claim.
* **Map screen / D7 remains no-claim.** Nothing in this pass changes the
  committed fact: the real dataset staged read-only still ends `rc=139` at
  `libNavKit.NDS.so+0x38f8b2cc`, `pixels=0`, and
  `mapdata`/`mapviewer`/`safetylocationinfo` stay unowned. The run answers
  *where* the open fails; it does not manufacture map data or draw a screen.
