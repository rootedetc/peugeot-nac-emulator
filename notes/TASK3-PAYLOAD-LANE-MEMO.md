# task-3 (payload lane, EMU-ONLY) — implementation memo for the lead

Status: **runtime-verified (2026-11-22 23:5x, this Mac): `run-payload-test.sh`
→ `PAYLOAD WITNESS PASS (real)`, exit 0.** The AA candidate apply was verified
in-guest (bound candidate sha `416c2547…`, single-file bind `MOUNT=1`, marker,
candidate cfg bytes `82dd06f7…`), then reverted. Nothing here is a vehicle
result (`vehicle_tested=false`, `installable=false`). Full description:
`notes/PAYLOAD-MENU-EMU.md` §"Real AA candidate lane (EMU-ONLY)". This file is
an integration checklist, not the handoff.

Runtime evidence (confirming run after the script fix): `/tmp/w-payload5.log` +
console `/tmp/nac-visible-vb4gh2ie/console.log` — apply probe at `:558-574`
(`TARGET_SHA=416c2547…`, `CFG_SHA=82dd06f7…`, `MARKER=…aa-fullscreen-real.on`,
`MOUNT=1`, full candidate cfg), revert probe at `:586-591`
(`TARGET_SHA=729c8f66…` stock, `MOUNT=0`). An earlier run
(`/tmp/nac-visible-bbd2qds9`) passed on bridge evidence alone and exposed the
two bugs below. Two harness bugs were found and fixed during those runs:
`tools/qemu_rt3.py` accepted `--console-commands` but never passed it to the
guest command loop (so the in-guest probe silently never ran), and the payload
script's `mounted_on()` compared a chroot-relative path against the namespace
path in `/proc/mounts`, so `revert` skipped the umount and still reported
success. Both are fixed; the revert probe must show `TARGET_SHA=729c8f66…` and
`MOUNT=0` in the confirming run.

## Files changed / added

| Path | Why |
|---|---|
| `tools/stage_aa_candidate.py` (new) | Host staging of the revision-3 AA candidate: re-pins the plan + original files by sha256, refuses on mismatch, calls `patch_fullscreen_lab.prepare()` into a **fresh** `emulator-rt/build/aa-candidate/r3[-N]/`, re-verifies candidate hashes, writes `manifest.emu.json` (`emu_scope`, `no_vehicle_claim:true`, `vehicle_tested:false`, pins). Writes only under that one directory. `--check` / `--print-cfg`. |
| `tools/prepare_rt.py` | `copy_payload()` now calls `stage_aa_candidate()`: copies only the 4 verified products + the two manifests into `emulator-rt/guest/aa-candidate/<rev>/` → packed as `/nac/aa-candidate/<rev>/`, re-hashing each file (aborts the payload build on any mismatch, silently skips if nothing was staged — a fresh checkout still builds). `.prepare-rt` names the revision (the canonical `r3` link is never followed). `pack_initrd` unchanged. **Not run.** |
| `emulator-rt/guest/nac-payloads/scripts/aa-fullscreen-real.sh` (new) | EMU-ONLY candidate toggle: fail-closed preflight → tmpfs copy → single-file `mount --bind` over `libAAutoHMILib.so.1.0.0` → sha through the mount → plan cfg to `/home/root/cfg` (backup in `/run/nac-menu`) → `.on/.status/.log`. Revert unmounts, verifies `729c8f66…` restored, removes marker. Idempotent. |
| `emulator-rt/guest/nac-payloads/scripts/hmi-restart.sh` (new) | Only writes `/run/nac-menu/hmi-restart.request`; refuses unless `NAC_RT_PAYLOAD_RESTART=1` and while `reboot-test.on`/`telnet-root.on` exist. Never signals/spawns. |
| `emulator-rt/guest/rt-start.sh` | Records candidate pins at boot (`/run/nac-menu/defs/…`, `NAC_AA_CANDIDATE_STAGED`); one `launch_hmi()` for first start + relaunch; HMI pidfile `/tmp/nac-rt-hmi.pid`; **opt-in** single relaunch loop when `NAC_RT_PAYLOAD_RESTART=1` (`NAC_HMI_RESTART_REQUEST`, `NAC_RT_HMI_RELAUNCH`); fallbacks never taken in that lane. Flag off = previous behaviour (nav env untouched). |
| `emulator-rt/guest-src/nac_stream_bridge.c` | `NAC_PAYLOADS` 7→9 (`AA REAL CANDIDATE *EMU ONLY`, `HMI RESTART *EMU ONLY S3`), `label_scale` in `menu_geometry()` so 9 rows + 30-cell labels fit; nav slot logic untouched. |
| `tools/qemu_rt3.py` | Whitelist + validate `NAC_RT_PAYLOAD_RESTART` (0/1). Nothing else. |
| `tools/menu_geometry_check.py` (new) | Host proof of the 9-row geometry at WHD/SD/HD + SD 7-row regression. |
| `tools/payload_witness.py` + `run-payload-test.sh` (new) | Default lane witness (apply/revert `aa-fullscreen-real`, in-guest sha/cfg/marker checks, no-HMI-restart, frame-region checks). `--variant stock` for row 1. |
| `tools/restart_witness.py` + `run-restart-test.sh` (new) | Opt-in S3 witness (request → `NAC_RT_HMI_RELAUNCH` → 2nd `NAC_RT_STREAM_CONNECTED` → page/revert; nav check with `NAC_RT_NAVIGATE=1`). |
| `notes/PAYLOAD-MENU-EMU.md` | New section + geometry/rows/limitations updates. `HANDOFF.md` deliberately untouched. |

## Staging verification (ran here)

`/usr/bin/python3 tools/stage_aa_candidate.py` →
`STAGE AA CANDIDATE OK` in `emulator-rt/build/aa-candidate/r3`, verified against
the reviewed pins:

```
aauto_geometry_and_crop.offline.so         518940  416c25474ff3004dd3cbcf0487a44006c3a423c8dc4d2bb83e7142d7571ac42f
sidebars_with_native_focus.offline.so      421304  c206d418f8400df08b1781ece0f05619aa9f0421fd11d98e890b7467210e36cf
AAutoScreen.candidate.qml                    3237  c12b2629b19e9f50df04c3f19612fb86da61cf4d971b282775349d506e0f5584
cfg.candidate (1080p, heigthMargin=360)       119  82dd06f7794b6afaf178c6b6f9e00b4029eac9ac751c51709969bcd729702e7b
bundle_manifest.json                                b978e24f172dfcc34dd6b14c5a253110d90da0d46ab2bbeeb17faea0fe028b57
```

Originals re-pinned during the same run: `729c8f66…` (518940),
`aa2364a0…` (421304), `5eeabbf1…` (3237), plan `75c52d25…`.

## Static checks run

* `tools/menu_geometry_check.py` → `MENU GEOMETRY CHECK PASS` (9 rows fit WHD
  624<636, SD 416<424, HD 667<679; labels `<` pill; SD 7-row constants exact).
* bridge compiles + links with `tools/zig/zig` for arm 2.18, same flags as
  `prepare_rt.py` (plain and `-DNAC_RT_MINIMAL`), output in `/tmp`, only the two
  pre-existing warnings.
* `sh -n` clean: `rt-start.sh`, all 9 payload scripts, both new run scripts and
  the existing ones; `py_compile` clean for all touched/new Python tools.
* `qemu_rt3.py` rejects `NAC_RT_PAYLOAD_RESTART=2`, passes `1`.
* Guest scripts exercised on the host against a simulated root: apply → tmpfs
  copy → (simulated) bind → re-hash `416c…` → cfg, idempotent re-apply, revert →
  `729c…` restored; refusals for tampered candidate, changed target,
  `reboot-test.on`, missing bundle, and `hmi-restart` with the lane off.
* Extracted supervisor block driven with stubs: default lane keeps the exact
  old marker order; payload lane relaunches **once** only with a seeded request.

## Commands to run once the lock is free (in this order)

```sh
cd /Users/marko/Documents/peugeot
NAC_RT_MINIMAL=1 /usr/bin/python3 tools/prepare_rt.py     # packs /nac/aa-candidate too
./run-payload-test.sh                                     # expect "PAYLOAD WITNESS PASS"
./run-restart-test.sh                                     # expect "RESTART WITNESS PASS" (S3, opt-in)
./run-nav-test.sh
./run-menu-test.sh
./run-carousel-test.sh
./run-whd-test.sh
# SD regressions (800x480): the SD witnesses must still pass with 9 rows
NAC_RT_W=800 NAC_RT_H=480 ./run-menu-test.sh
NAC_RT_W=800 NAC_RT_H=480 ./run-nav-test.sh
NAC_RT_W=800 NAC_RT_H=480 ./run-carousel-test.sh
NAC_RT_W=800 NAC_RT_H=480 ./run-payload-test.sh
# recommended before / after every run
/usr/bin/python3 tools/stage_aa_candidate.py --check
```

## Risks / unknowns

1. **S3 lane unproven.** `NAC_RT_PAYLOAD_RESTART=1` (supervised relaunch +
   `hmi-restart` row) has never run. It is opt-in, `run-emu.sh` never sets it,
   and `hmi-restart` honestly fails closed (rc=1) when off. **If
   `./run-restart-test.sh` fails, descope S3** — the payload witness and the
   rest of the page are independent of it.
2. **Instant visibility of the bound library is not claimed.** The apply only
   bind-mounts the file; under QEMU nothing loads `libAAutoHMILib.so` without an
   AA session, and the HMI process only re-loads it on a restart — which is
   exactly what the opt-in S3 lane is for. `aa-fullscreen-real` alone shows a
   status/pill change in the page, nothing else.
3. **No AA frame in QEMU.** No phone/decoder/USB session: the candidate's real
   effect (geometry, crop, sidebars) is unobservable here, and none of the
   witnesses claim it.
4. **Nine rows squeezed the SD page** (pitch 44→38, label scale stays 2). WHD
   keeps full text scale. SD witnesses click row 1 (unchanged y=95) so they
   should still pass, but this is the most likely place for an SD regression.
5. `NAC_RT_PAYLOAD_RESTART` reaches `hmi-restart.sh` through the HMI env
   (`system()` inherits it). If the bridge is ever changed to sanitise the
   environment, the row will start refusing (safe direction).
6. HMI restart only happens after a *natural* exit plus a request; an HMI that
   hangs cannot be restarted by this lane.
7. `tools/prepare_rt.py` now writes `emulator-rt/guest/aa-candidate/` (3.6 MB
   unpacked) into the payload; `.cpio.gz` grows by ≈20 % (candidate is mostly
   unique bytes).

## Provenance of the AA candidate (recorded 2026-11-23)

The AA fullscreen candidate in this lane is the **rev-3 "Android Auto a schermo
intero" research candidate** from
`repos/peugeot-nac-android-auto-fullscreen/` (upstream
`https://github.com/Steprant/peugeot-nac-android-auto-fullscreen`). A compact,
portable copy of the same rev-3 bundle was also supplied out-of-band at
`~/Downloads/NAC_Fullscreen_Lab_44.07.33.32/` and was reviewed on 2026-11-23:

- Its three functional files are **byte-identical** to the local repo copies
  (`patch_fullscreen_plan.json` SHA-256 `75c52d25…fdb7`).
- Both patched targets are **byte-identical to our exact firmware**:
  `usr/lib/ovip/AAuto/libAAutoHMILib.so.1.0.0` 518 940 B `729c8f66…` and
  `usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0`
  421 304 B `aa2364a0…`.
- Applying the plan reproduces the exact candidate hashes we already stage,
  and byte-exact restoration is verified.

**So there was nothing new to incorporate for the AA goal.** The review did add
value by recording the exact stock function names behind the four patched ARM
regions and a citable provenance/source index. See
`notes/EXTERNAL-FULLSCREEN-LAB.md` (index),
`notes/EXTERNAL-LAB-ARM-VERIFY.md` (hashes + disassembly),
`notes/EXTERNAL-LAB-GITHUB.md` (upstream status + sources),
`notes/EXTERNAL-LAB-INTEGRATION.md` (what to take / not take).

Flags that must travel with this candidate: **`OFFLINE RESEARCH CANDIDATE`**,
`vehicle_tested=false`, `installable=false`, `installability_verified=false`,
`original_input_files_modified=false`, `runtime_original_cfg_acquired=false`,
`executed_with_phone=false`. It is **not** a flashable update and has never been
run on a car. Its real effect (AA geometry/crop/sidebars) is **unobservable in
QEMU without a real phone/decoder/USB session**.
