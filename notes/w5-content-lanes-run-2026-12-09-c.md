# Wave-5 content lanes — run C (slot 6) verdicts

**Agent:** content lane C · **Worktree:** `/private/tmp/nac-w5/cl-c` ·
**Branch:** `zeron/w5-cl-c` · **Base:** `origin/main` @ `93723b83` ·
**Date:** 2026-12-09 · **QEMU slot:** 6 (`NAC_QEMU_SLOTS=10`, one QEMU at a time).
**Image:** `NAC_RT_MINIMAL=1 python3 tools/prepare_rt.py`, `rt.cpio.gz`
sha256 `81273f7611e244d5262ae9129f08c28eee03594a1975dfb3564bbb9ec328af9c`
(49,787,666 bytes), reused for all three lanes of this run.

Lane order: L5 → L1 → L6.
`vehicle_tested=false`, `installable=false`, `installability_verified=false`.

---

## L5 — Settings B9: NO-CLAIM

**Command (self-gated; not wrapped in another gate):**

```sh
NAC_PROFILE_DET=1 NAC_HOME_SSW=1,0x24,5 NAC_HOME_SSW_AUTO=0 NAC_HOME_VUC=1 \
NAC_HOME_FILTER_LOG=1 NAC_HOME_EMIT=0 \
NAC_QEMU_SLOTS=10 NAC_QEMU_SLOT_PREF=6 NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 \
NAC_RT_MEM=1G NAC_RT_APP_SERVICES=1 NAC_RT_SEED_RCT=1 \
NAC_RT_SEED_RCT_FACTORY=1 NAC_RT_PCL_FIXTURE=1 NAC_RT_PCL_PROFILE_NAMES=1 \
python3 -u tools/screen_tour_witness.py --run --screen SETTINGS_0014SkinLogic.qml \
  --evidence /tmp/w5/set-b9-6
```

Checker: `python3 tools/settings_b9_witness.py --evidence /tmp/w5/set-b9-6
--out /tmp/w5/set-b9-6/b9.json` → exit 1.

**What held (positive facts, not the claim):**

- B8 did not stall: `SIX PREFLIGHT master_owned=yes after 9s`, and the det arm
  is live: `SIX_PROFILE_STUB_COUNT register=0 det_register=4 skipped=0
  promote=0 notify_op1=0 notify_op2=0 det_notify_op1=4 det_notify_op2=4` +
  `NAC_PROFILE_MOCK_REGISTER det=1 n=1..4 client=1 seat=0 order=before_notify`
  with `NAC_PROFILE_MOCK_NOTIFY op=1 det=1 … since_register=15`.
- Settings app opened a real frame: `SIX settings open pixels=33786`
  (frame sha256 `75b882e4…5f2c9`, 1920×720).
- The PCL fixture half under the shipped unit name worked:
  `NAC_PCL_SEED_INIT app=ovip-sys-hmi-settings rc=0`,
  `NAC_PCL_SEED_WRITE app=ovip-sys-hmi-settings key=ERG_OVIP_PROFILE_NAME_1 len=4 rc=4 ok`,
  `NAC_PCL_SEED_READ key=ERG_OVIP_PROFILE_NAME_1 len=4 hex=44656d6f`,
  `… _2 len=9 hex=50726f66696c652032`, `… _3 len=9 hex=50726f66696c652033`,
  `NAC_PCL_SEED_DONE app=ovip-sys-hmi-settings ok=3 fail=0`.

**What failed (first rules):**

- Tour route never reached its first step: the Settings primary panel shows
  `NAC_HMI_TRACE requestShow name=SETTINGS_0003SkinLogic.qml` repeatedly, and
  `SETTINGS_0006SkinLogic.qml` never appears after the tour click;
  `tour-run.json` → `status: no_claim`,
  `reason: "not attempted: timeout or app lost focus"`. The manifest's
  `SETTINGS_0006` entry is a second tile click (same `xy [568,600]` as the
  `SETTINGS_0003` tile route), so the route waits for a screen the click cannot
  raise.
- HOME fail-closed: `SIX settings HOME command ok=False reply=sent=None
  command=None reply=None`, then
  `no new counted carousel requestShow after HOME (base=1 after=1)`;
  `SIX_HOME_WITNESS_SUMMARY … "verdict": "no-claim"`.
- The shipped app never proved the second B9 leg: no
  `pclInitLibrary => Application: ovip-sys-hmi-settings` line,
  no `NAC_PCL_FIXTURE_RCT_UNIT unit=ovip-sys-hmi-settings`, and
  `NAC_PCL_FIXTURE_RCT_UNVERIFIED` is present.
- Checker verdict: `SIX_SETTINGS_B9 {"status": "NO_CLAIM", "reasons":
  ["staged rct unverified: 'NAC_PCL_FIXTURE_RCT_UNVERIFIED' present",
  "no-sqlite3 fallback refused: shipped PCL identity line missing
  ('pclInitLibrary => Application: ovip-sys-hmi-settings')",
  "staged rct declares 3 rows: missing 'NAC_PCL_FIXTURE_RCT_UNIT
  unit=ovip-sys-hmi-settings'",
  "profile-name row has no text ink (ink=0, text_px=0)"]}`.
  Frame proof: `01-settings-open.png`, summary frame proof, name-row region
  `[1260,380,1590,460]` ink=0 text_px=0.

**Next discriminator:** repair the `SETTINGS_0014` route in
`tools/screen_tour_manifest.json` so `SETTINGS_0006` is entered from the real
primary panel (`SETTINGS_0003`) with a reviewed in-panel click, not a duplicate
tile click; then rerun the same card. The B9 second leg additionally needs the
shipped Settings process to print its own PCL identity and declare
`ovip-sys-hmi-settings` in the RCT.

**Evidence:** `evidence/wave5-settings-b9-2026-12-09/` (`console-final-end.log`,
`summary.json`, `route.json`, `tour-run.json`, `b9.json`, `00-carousel.png`,
`01-settings-open.png`, `01-settings-home.png`).

---

## L1 — SWL retry4c (package on the USB second medium): NO-CLAIM

**Accept markers reached:** the transport and the media read, **not** the
verifier. Guest console (final run, `/tmp/w5/swl4c-6`, evidence
`evidence/wave5-swl-retry4c-2026-12-09/console.log`):

```
NAC_SWL_SESSION_READY rc=0 slot=6
NAC_SWL_SESSION_BEGIN stage=probe delivered=/tmp/nac media=/media/swl-pkg/001315031692686757
NAC_SWL_ENTRY_IMAGE_DEV source=hint dev=/dev/sda
[  497.426302] EXT4-fs (sda): mounted filesystem without journal. Opts: noload
NAC_SWL_ENTRY_IMAGE label=NAC_SWL_PKG dev=/dev/sda mount=/media/swl-pkg ro=1
NAC_SWL_ENTRY_MEDIA file=/media/swl-pkg/001315031692686757/MediaHeader/MediaVersion.ini bytes=4524 sha256=ad322b19b5ab5f479e6db3f41c41f29c2007f0cccfb5fae8d0013e808f0e1317
NAC_SWL_ENTRY_LAUNCH helper=/tmp/nac/nac-swl-validate-probe
Segmentation fault
NAC_SWL_ENTRY_END helper_rc=139 mount_ro=1
```

QEMU-side proof of the medium (same console): `usb-storage 1-1:1.0: USB Mass
Storage device detected`, `scsi0 : usb-storage`, `sd 0:0:0:0: [sda] 18241536
512-byte logical blocks: (9.33 GB/8.69 GiB)`, `[sda] Write Protect is on`,
`sda: unknown partition table`, `[sda] Attached SCSI disk`.

Readout (`python3 tools/swl_validate_readout.py /tmp/w5/swl4c-6/console.log`):

```
SWL_READOUT ladder=none
SWL_VERDICT class=no-run id=no-helper-markers
ACCEPT none class=no-run first-marker=absent
```

**Verdict: no-claim.** The package medium works end to end (USB mass storage →
`/dev/sda` → read-only ext4 mount → MediaVersion.ini read with the expected
4524 bytes / `ad322b19…` sha256); the helper then **segfaults (rc=139) before
printing any `NAC_SWL_HELPER_*` marker**, so no verifier call site
(`CMS_verify` flags etc.) was observed and the §6.3 ladder is empty.

**Harness fixes this lane needed** (committed `0d2d31d6` + the marker-echo fix;
all in the lane's own tooling, no shipped byte):
`tools/swl_validate_run2.sh` (inverted preflight mtime check, dtb path,
transport-image top dir, 3.10-compatible ext4 features),
`tools/swl_validate_session2.py` (compiled prompt regex, live `os.read`
console pump, console feeder during the entry/mailbox handshake, real liveness
echo command, mailbox stamp wait that could never succeed, 180 s delivery
budget, marker prefix built in a shell variable so the echoed command text
cannot be read as a guest marker), `emulator-rt/guest/swl-probe.sh` (device
hint re-checked inside the retry loop - the SCSI scan is async; block-device
dump on failure) and `tests/test_swl_session_extra_cmd.py` (models the real
mailbox: the text is executed by `/bin/sh -c`).

**Inert knob:** `NAC_PROFILE_DET` is forwarded by `qemu_rt3` but this lane's
`build_lane_assignments()` keeps only `NAC_RT_*`/`NAC_TILE_*`/`NAC_MOCK_*`
names, so the guest ran `NAC_RT_PROFILE_MOCK_DET det=0 stock=1` despite
`NAC_PROFILE_DET=1` on the host. It is inert in the SWL lane.

**Environment:** `rt.cpio.gz` sha256 `06da1165…76fd5` (rebuilt once after the
probe change), `swl-pkg.ext4` sha256 `b1ab374d…db2496` (9,339,666,432 bytes;
built from `extract/SWL` so the image root is `001315031692686757/`). The card's
one-liner needed `--media-dev /dev/sda` (no udev inside the chroot; the hint is
the documented path) and the transport-image feature fixes above.

**Next discriminator:** the helper's fault PC. Run the helper under the crash
preload (`NAC_RT_CRASH_PRELOAD=1` does not reach this helper; preload it
explicitly) or gdb inside the guest, and check its `dlopen` dependencies for
`libswlprodext.so` before calling `SwlProdValidateMedia` again. A mount or
readout failure after that is a harness finding, not a package verdict; not a
P2(a) pass under any outcome (no PSA anchor, broken official signature).

---

## L6 — Nav run5-wd (watchdog names the death): NO-CLAIM

**Command:** the card's one-liner on slot 6 with `NAC_PROFILE_DET=1` and the
SSW chain prepended, `NAC_QEMU=$HOME/nac-owner-map-w4/qemu-owner-map.sh`,
`NAC_RT_OWNER_MAP=1`, `NAC_RT_NAV_HOLDER_BIND=1 NAC_RT_NAV_HOLDER_TRACE=pers
NAC_RT_NAV_HOLDER_WD=4000 NAC_RT_NAV_REFLECTION_SUFFIX=1
NAC_RT_CRASH_PRELOAD=1 SIX_TILES=nav SIX_BOOT_RETRIES=1 SIX_DIAG=1
SIX_DEADLINE=2400 SIX_EVIDENCE=/tmp/w5/nav-r5wd-6`.

**Markers that DID appear** (console `evidence/wave5-nav-run5wd-2026-12-09/console.log`):

```
SIX PREFLIGHT master_owned=yes after 9s
SIX nav owner-map ready=True refused=False
NAC_TILE_NAV_STACK launch=NavKitApp reflect=uds:///run/navkit;3000
NAC_NAV_HOLDER BIND via=shipped_setter holder=0x3ab47344 fake=0x76f239c0 after=0x76f239c0 getter=0x76f239c0 ok=1
NAC_TILE_NAV_STACK ready=MapMatchedPosition
SIX_LOG_nav / SIX_NAV_HOLDER_END / SIX_NAV_FDT_END     (the run4 dump gap is closed)
```

**Markers that did NOT appear:** `NAC_NAV_WD ARMED` (count 0 in both
consoles), `NAC_NAV_WD HUNG`, `NAC_NAV_WD ALARM/TGKILL`, `NAC_NAV_PCL`, any
`CRASH DETECTED … bt#` or `NAC_RT_CRASH sig=… pc=…` for the nav app. The only
named death is the exit code:

```
NAC_TILE_APP_EXIT tile=nav rc=139 secs=124
NAC_TILE_APP_EXIT tile=nav rc=139 secs=65
SIX nav APP DIED pixels=0
SIX_NAV_ACCEPTANCE {"result": "no_claim", "reason": "provider never started in this boot", ...}
SIX_NAV_HOLDER_OBS {"manager_real": false, "verdict": "no_claim: no gate markers and no 0x3823a168 count in this console", ...}
SIX_HOME_WITNESS_SUMMARY {"pass": false, "separate": ["nav"], ...}
SIX DONE pass=False
```

**Inert / refused knobs:**
* `NAC_RT_NAV_HOLDER_WD` is forwarded to the guest and exported by
  `nac-tile-diag-env.sh`, but **no code reads it**: `nac_nav_holder_bind.c` on
  this branch has no SIGALRM/tgkill watchdog (the watchdog exists only as the
  §7 plan in `notes/re/nav-prebus-death-2026-12-07.md`). It can never arm, so
  the card's WD markers are unreachable as written.
* `NAC_RT_NAV_HOLDER_TRACE=pers` *is* read but refused at runtime:
  `NAC_NAV_HOLDER TRACE_WARN site=gate reason=tas_range action=refused` /
  `NAC_NAV_HOLDER TRACE pers=refused fd04=off reason=tas_range`.
* `NAC_RT_OWNER_MAP` and `NAC_QEMU` are host-only by design (owner map ready).

**Harness exception:** `SIX witness exception: KeyError('hw_token')` in the
HOME path after the tile died (home_witness helpers not staged for a
`separate:nav` run) - witness-side, not an app fact.

**Next discriminator:** the card's §7 fallback - `NAC_RT_NAV_HOLDER_TRACE=0`
plus `NAC_RT_DBUS_WATCH=1 NAC_RT_DLT=1`, stock lane, no preload at all - to
decide whether the rc=139 is ours or stock; and, separately, implement the
watchdog in the preload (it is not in the tree) before re-running the WD card.
