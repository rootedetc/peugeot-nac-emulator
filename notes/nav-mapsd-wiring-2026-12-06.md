# W16 — nav map SD wiring (OD1 resolved by the owner) · 2026-12-06

**Worker:** W16, branch `zeron/orch-nav-mapsd`, worktree
`b7cbce/orch-nav-mapsd` (based on `zeron/orch-nav-fdt` @ `796fdf1` + merge of
`origin/main`), model `vibe-native-1/deepseek-v4-1-flash-1017#high`.
**Scope:** inspect the delivered map tar offline, wire it as the read-only
"map SD" asset, run the Nav tile (W3 run2 recipe + map SD) through the gate,
record the D7 verdict. Honesty invariants: `vehicle_tested=false`,
`installable=false`; the tar and everything derived from it stay **out of
version control** (repo strategy §4: no firmware-derived binaries in the
monorepo).

## 1. Source asset (external, never committed)

| Field | Value |
|---|---|
| Path | `/Users/marko/Downloads/PSA_map-eur_21.0.0-r0-NAC_EUR_WAVE4.tar` |
| Size | 19,021,742,080 bytes |
| SHA-256 | `27e14a904c13a1fa698007629150e70d53e84f401af3fb5ef81b8fc5fb8e6580` (re-verified 2026-12-06) |
| Kind | official PSA **SWL map update package** for `NAC_EUR_WAVE4` |

## 2. INSPECT (offline, no QEMU) — format verdict

`tar -tf` (29 top-level entries) + targeted extraction of the metadata members:

```
UpdateInfo.xml                       UpdateType=map-eur, UpdateVersion=21.0.0-r0,
                                     UpdateProvider=TOMTOM, EcuType=NAC_EUR_WAVE4,
                                     UpdateID=002315011786985407, UpdateSize=19021695466
SWL/002315011786985407/MediaHeader/MediaVersion.ini   S/MIME-signed MediaVersion=002315011786985407,
                                     HashListChecksum=9920ab71… (PSA OVIP code-signing G1 cert chain)
SWL/…/HashList.ini                   per-file sha256 for every payload member
SWL/…/Data/packages/map-eur_21.0.0-r0_armv7a.ipk   Debian ipk (ar: control.tar.gz+data.tar.gz, 872 B, metadata only)
SWL/…/Data/packages/Packages.gz      opkg index (map-eur 21.0.0-r0 armv7a)
SWL/…/Data/data.list                 opkg record (License: Continental-Proprietary)
SWL/…/Data/DataList.ini              OrderingScript: PROCESS_PACKAGES_LIST …/Data/; map-eur block runs
                                     LOAD_ECU_BLOCK com.tomtom.swl.IMapModuleLoader /com/tomtom/swl 3
                                     …/Data/data-pkg/NAV/MAP/  (i.e. the shipped TomTom map-module
                                     loader consumes the .ttpkg directory on the unit)
SWL/…/Data/data-pkg/NAV/MAP/*.ttpkg  10 TomTom containers:
  CG-TT-PSA.P6CNS.U-MAP.EUR.NDS-21.0.0_{0,1}.ttpkg            (core map)
  CG-TT-PSA.P6CNS.U-mMAPPUR.PIN.NAV.EUR.MIX.NDS-21.0.1_{0..7}.ttpkg (POI/safety)
```

Each `.ttpkg` = a 131-byte `_unprot_` / `version=CS-V1.0` TLV prefix
(`package=<uuid>_1_arm`, `<uuid>_1_arm_data/`) followed by a **ustar tar**
(GNU LongLink entries) whose plain members are NDS building blocks, interleaved
with **protected/encrypted regions** (high-entropy, no recognizable container
magic — not unpackable offline; only the shipped `IMapModuleLoader` + the
unit's key material can process them). Offline unpack of all 10 containers
yields **63 plain members, 5.4 GB** (the remaining ~13.6 GB of the tar is the
protected regions):

- product DBs: `…/DATA/00000028/00011846/00000407/PRODUCT.NDS` (28,672 B,
  `ZV-zlib` ZipVFS — the same container family W10 pinned for the engine's
  database layer), POI `…/DATA/00000028/00026918/00075636/PRODUCT.NUC`
- building blocks: `UR_3/DTM.NDS` (1.35 GB), `UR_116|UR_139/O3D.NDS`,
  `UR_138/SHARED.NDS`, `UR_*/BB_0000x.NDS`, `PR_*.SXZ`, `00000001.NUS`
- file magic of the `.NDS` blocks: `ZV-zstd\0…` / `ZV-zlib\0…` (ZipVFS SQLite)

### Cross-check against the NDS RE notes — does the tar match the expected SD layout?

- **W10 (`notes/re/nds-crash-2026-12-06.md`, `zeron/orch-re-nav-nds` @ `fc96d89`,
  unmerged at the time of writing):** the rc=139 anchor in `libNavKit.NDS.so`
  (sha256 `ff996fbe…`) composes **`<map_base>/ROOT.NDS`** (literal VA
  `0x39f53e20`), `map_base=/media/nav/map` (`map_base_path` in
  `etc/navkit/deauville-genkit-config.xml`), `map_fetch=/media/nav/mapupdates`;
  the DB layer is SQLite 3.23.0 + **ZipVFS** (`ZV-<codec>` 16-byte header +
  compressed pages); a placeholder cannot boot-to-map-screen; the staged
  firmware tree ships only the 16 KB `PSA.NKS` placeholder.
- **GLM (`notes/re/glm-re-2026-11-28.md`):** engine opens `PRODUCT.NDS`
  read-only → `productDbTable` → `<map_base>/<uri>/ROOT.NDS` → `metadata` /
  `compatibilityMatrixTable` gates; the FDT working folder is
  `/media/datastore_rw/nav/navengine` (separate from the map tree).

**Verdict: the tar is an update-style package, NOT an installed SD layout.** It
matches neither `/media/datastore_rw/nav/navengine` (FDT tree — already
fixture-staged, outcome C) nor the installed `/media/nav/map` tree directly: it
contains **no `ROOT.NDS` at all** (all 63 plain members scanned; the name does
not occur in the plain payload) and its map content is packaged as `.ttpkg`
containers that the shipped `com.tomtom.swl.IMapModuleLoader` unpacks on the
unit at update time. It therefore **must be unpacked to the SD layout first** —
which W16 does offline for the plain (unprotected) part: the 63 members are
staged as `map/` with `PRODUCT.NDS` additionally copied to the map base
`map/PRODUCT.NDS` (28,672 B, `ZV-zlib`). The protected regions (likely
carrying the licensed remainder incl. the assembled `ROOT.NDS`) cannot be
unpacked offline — that is the next discriminating observation if the engine
still reports a missing file.

## 3. HANDLING RULES (applied)

- The tar is never written; it stays at its Downloads path. sha256 re-verified
  before and after every run (`sd-base-sha256-{before,after}.txt` in the run
  evidence also covers the base image, the overlay and the tar).
- Nothing map-derived is committed: the unpacked tree, manifests and images
  live outside the repo at `/Users/marko/nac-external-assets/nav-map-eur-21.0.0-r0/`
  (recorded as an EXTERNAL asset entry in `ASSETS.md` + STATUS §7.6 OD1).
- Transport = ext4 base image `nav-map-sd.img` (label `NAC_OWNER_NAV`,
  `mke2fs -t ext4 -O ^64bit,^metadata_csum,^orphan_file -d sd-root …`,
  sha256 `c32b07d0c11967dd7b3388dedd0f61a33517d77a8efacfa8dbfe20092b6264b9`)
  + a **qcow2 overlay** `nav-map-sd-overlay.qcow2` (`qemu-img create -f qcow2
  -b nav-map-sd.img -F raw …`) — the instant-boot rule: QEMU opens the backing
  file read-only, and the overlay is attached with `snapshot=on`, so neither
  base nor overlay is ever written. Base sha256 is recorded before/after each
  run as evidence.
- QEMU only through `sh tools/qemu_gate.sh` (`NAC_QEMU_SLOTS=3`); the map drive
  is added by an `NAC_QEMU` wrapper (`nac-qemu-navmap-wrapper.sh`):
  `-drive file=nav-map-sd-overlay.qcow2,if=none,id=navmap,format=qcow2,snapshot=on
  -device usb-storage,drive=navmap,bus=usb-bus.2` (usb-bus.3 is the tablet's;
  `NAC_QEMU_EXTRA` cannot carry `-drive`, hence the wrapper). The rootfs SD
  keeps its own `snapshot=on`.
- Guest side (no guest file changes, so no `prepare_rt` rebuild):
  `NAC_RT_OWNER_MAP=1` hook in `tools/six_tile_witness.py` (CEO commit
  `796fdf1`, extended on this branch) sends one short serial line at tile-stage
  t0+10: modprobe `sd_mod usb-storage ext4`, `blkid -L NAC_OWNER_NAV`,
  `mount -t ext4 -o ro,noload` at `/mnt/owner-nav`, then the baked
  `/tmp/nac/nac-owner-map.sh` helper with a **sentinel manifest**
  (`owner-map-sentinel.sha256` = sha256 of `SD-README.txt` + `map/PRODUCT.NDS`;
  the full 66-file manifest stays host-side in `manifest-full.sha256`, sha256
  `8f0944f8…`). W16 addition: a second short line at t0+18 performs a
  **labelled** fallback (`NAC_NAV_MAP_SD_BIND ro=1`) — sentinel-verified
  read-only bind of `/mnt/owner-nav/map` onto `/media/nav/map` — for the case
  where the helper refuses with `missing_container` because the update tar
  carries no assembled `ROOT.NDS`. The helper's own
  `NAC_OWNER_MAP_READY`/`NAC_OWNER_MAP_REFUSED` markers stay in the console.

## 4. RUN (gate-only) — W3 run2 recipe + map SD

```sh
sh /Users/marko/nac-external-assets/nav-map-eur-21.0.0-r0/run-nav-mapsd.sh orch-nav-mapsd-run1
# which is, in the W16 worktree:
#   NAC_QEMU=$EXT/nac-qemu-navmap-wrapper.sh NAC_QEMU_SLOTS=3 \
#   NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_TCG_THREAD=multi \
#   SIX_TILES=nav SIX_BOOT_RETRIES=2 SIX_DIAG=1 SIX_SETTLE=30 \
#   SIX_DEADLINE=2400 SIX_APP_WAIT=600 SIX_STALL=600 \
#   SIX_EVIDENCE=$PWD/evidence/nav-2026-12-06/orch-nav-mapsd-run1 \
#   NAC_RT_NAV_FDT=1 NAC_RT_NAVCORE_MOCK=1 NAC_RT_NAVCORE_MOCK_TRACE=1 \
#   NAC_RT_NAV_STACK_ALL=1 NAC_RT_NAV_WAIT_SECS=60 NAC_RT_OWNER_MAP=1 \
#   sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py
```

(`SIX_SETTLE=30` so the map-SD staging lines at t0+10/t0+18 land before the
carousel click at t0+30 → before `start nav`.) Slot: granted by the gate
(first free slot; label every run `host_class=owner-mac qemu=11.1.4 slot=<n>`).
Evidence dir: `evidence/nav-2026-12-06/orch-nav-mapsd-run1/` (PNG + logs +
markers + `sd-base-sha256-{before,after}.txt` only — never map bytes).

## 5. Run verdict (D7) — 2026-12-06, host_class=owner-mac qemu=11.1.4

**Verdict: NO — we do not get past FDT outcome C to a real map/guidance screen.
With the map SD wired and staged read-only at `/media/nav/map` before the nav
stack starts, the Nav tile still exits `rc=139` in the shipped
`libNavKit.NDS.so` at the same anchor `0x38f8b2cc` (pixels=0, no frame).**

| Run (evidence dir) | What it proved | Result |
|---|---|---|
| `orch-nav-mapsd-run1` | baseline: `NAC_RT_NAV_STACK_ALL=1` + FDT outcome C (0/0/0/1), map SD attached but transport fault (usb-bus.2 = dtb-disabled controller, device never enumerated → `SIX_OWNER_MOUNT_FAIL`, nothing staged) | `rc=139` at `0x38f8b2cc`, pixels=0 — no-claim transport leg |
| `orch-nav-mapsd-run2-slot0-misconfig`, `orch-nav-mapsd-run2-sdcard-noenum` | wrapper attempts that put the map card in the rootfs SD slot / on the shared sd-bus (second card never enumerates: the dtb enables one usdhc) | NO-CLAIM harness faults, kept as evidence |
| `orch-nav-mapsd-run3` | both boot retries hit B8 (master never owned, `SIX PREFLIGHT DEADLINE … no OWNED`) | no-claim (B8 lottery), but the usb-storage card **did** enumerate (`usb 2-1: QEMU USB HARDDRIVE`) — transport proven |
| `orch-nav-mapsd-run4` | usb-storage on **usb-bus.1** (02184200, status okay): `SIX_OWNER_DISK /dev/sda`, `SIX_OWNER_MOUNTED`; staging line still fired after `start nav` (stage-2 t0 reset) → helper refused `nav_already_running` | `rc=139` at `0x38f8b2cc`; hook moved to preflight end (commit `6553d02`) |
| `orch-nav-mapsd-run5` | **map SD staged in time**: staging at preflight end → `SIX_OWNER_DISK /dev/sda`, `SIX_OWNER_MOUNTED`, helper refused `missing_container` (no `ROOT.NDS` in the plain payload, as §2 verdict predicted), labelled fallback `NAC_NAV_MAP_SD_BIND ro=1` bound the unpacked dataset onto `/media/nav/map` **before** `NAC_TILE_NAV_STACK launch=NavKitApp`; FDT outcome C 0/0/0/1; navcore mock names owned/called, `ServiceUnknown`=0 | **`NAC_TILE_APP_EXIT tile=nav rc=139 secs=107`, `CRASH DETECTED with signal 11`, bt#2.. = `libNavKit.NDS.so [0x38f8b2cc]`, pixels=0, `open=false`** — navkit.log shows FDT parsed (`OVIP_DEVICE_INFORMATION`) and **no NDS/map file diagnostic at all** before the crash |

Base sha256 identical before/after every run (`c32b07d0…` for
`nav-map-sd.img`, `f02c6557…` overlay, `27e14a90…` tar) — the asset was never
written (`sd-base-sha256-{before,after}.txt` in each evidence dir).

### Reading of the verdict (observations vs inference)

- **Observed:** with the real unpacked map payload (PRODUCT.NDS at the map
  base + all plain building blocks) present read-only at `/media/nav/map`, the
  crash anchor, timing (~107 s) and backtrace are byte-for-byte the same shape
  as without any map. The engine emitted no `Failed to open ROOT.NDS …` /
  `Failed to open read-only PRODUCT.NDS` diagnostic before dying — it never
  reached the dataset-open path.
- **Inference (consistent with W10 `notes/re/nds-crash-2026-12-06.md` and GLM
  `notes/re/glm-re-2026-11-28.md`, not runtime-proven):** `0x38f8b2cc` is the
  null `IActiveUserProfileManager` dependency in `NLocations::CLocationStorage`
  construction (the service is never registered into its `NKEServiceHolder`),
  so the crash gate is the profile service, not the dataset — supplying a map
  alone would not have fixed it, exactly as W10 predicted.
- **Next discriminating observations (in order):**
  1. Register/stub `IActiveUserProfileManager` before the `ILocationStorage`
     service resolves (the T-NAV-4 profile-provider lane; `/run/navkit` still
     never appears in these runs) → prediction: the crash moves past
     `0x38f8b2cc` and the first NDS diagnostic names the exact missing file —
     expected `/media/nav/map/ROOT.NDS` ENOENT (`Failed to open ROOT.NDS …`),
     because the update tar's plain payload carries no assembled `ROOT.NDS`.
  2. To obtain `ROOT.NDS` itself, the protected `.ttpkg` regions (~13.6 GB of
     the 19 GB tar) must be unpacked — only the shipped
     `com.tomtom.swl.IMapModuleLoader` with the unit's key material does that
     on a real head unit, or an owner dump of the installed `/media/nav/map`
     partition (`/dev/mmcblk1p4`/`p8`) remains the alternative OD1 source.
- **No-claim:** crash attribution beyond the anchor (backtrace corrupt), any
  map-frame pixels, and whether the engine would accept the plain building
  blocks once past the profile gate.

## 6. Coordination

W3 (`zeron/orch-nav-fdt`) released its nav slot after run1-attempt2 (outcome C,
§7.5); W16 is the only worker holding a nav runtime slot for this run. The
branch is based on `origin/zeron/orch-nav-fdt` @ `796fdf1` so W3's run2 recipe
(`NAC_RT_NAV_STACK_ALL=1`) is present unchanged; W16 adds only the host-side
witness hook + docs + evidence. Merge to main only if docs-only and verified —
this branch carries a `tools/six_tile_witness.py` change, so merge authority
stays with the lead.
