# CLOUD AI HANDOVER — 2026-11-27

> **Paste §0 into the cloud agent.** It should clone the repo and read
> `GOALS.md`, `notes/STATUS-2026-11-27.md` and `notes/INDEX.md` before acting.
> Everything after §0 is the detailed brief it can skim from the repo.

---

## §0 — Paste-ready prompt

```text
You are taking over a private, owner-authorized automotive preservation and
emulation project: a Peugeot/Citroën NAC Wave 4 infotainment head unit
(firmware 44.07.33.32_NAC-r0, Continental OVIP, ARM i.MX6, Qt 5.5, eglibc 2.18).
The owner owns the physical unit. The project runs the ORIGINAL firmware in QEMU
so the owner can study it, preserve it, test UI/payload compatibility and
prepare owner-authorized customizations without risking the car. It is not a
service that targets other people's devices or networks; do not attack,
scan, or interact with anything that is not the owner's local artifacts
(firmware, QEMU guest, the owner's own unit later, with owner supervision).

Repository: https://github.com/rootedetc/peugeot-nac-emulator (PRIVATE; clone
with gh auth or an SSH key for rootedetc). The firmware is NOT in git (13 GB);
fetch the ~259 MB boot bundle from the private `boot-assets` release:
  gh release download boot-assets -R rootedetc/peugeot-nac-emulator
  tools/fetch_boot_bundle.sh
  python3 tools/setup_remote.sh
  python3 tools/check_assets.py --staged
  NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py
Read first, in this order (do not skip):
  1. GOALS.md                                    (canonical goals + DoD + rules)
  2. notes/STATUS-2026-11-27.md                  (verified state, blockers, queue)
  3. notes/INDEX.md                              (which notes are current vs history)
  4. notes/CLOUD-AI-HANDOVER-2026-11-27.md       (this file — details, traps, commands)
  5. notes/UPSTREAM-WATCH-2026-11-27.md          (what already exists publicly)
  6. lane docs named in notes/INDEX.md before touching that lane.

Your mission for the next few days, in priority order:
  P0  Make the harness fast and reliable: benchmark and cut boot time
      (tools/bench_boot.py; target cold boot -> carousel <= 90 s on the owner
      Mac; keep the stock lane at 0 failed units).
  P1  Make the documented USB serial-overflow exploit REPRODUCIBLE IN THE
      EMULATOR: model the malicious USB device in QEMU (descriptors from
      repos/psa-nac-usbserial-overflow/lab/gen_blob.py) so the SHIPPED kernel's
      usb_serial_probe() overflow executes inside the guest and a guest-side
      code-execution/UMH marker proves control. Public reference:
      https://github.com/jcmfernandes/psa-nac-usbserial-overflow (QEMU vexpress
      lab). No vehicle step, no firmware/NAND writes.
  P2  Exercise the real update-package verifier in the emulator
      (swl-manager/libsecuUtils CMS path; see STATUS blockers B6 and
      notes/UPSTREAM-WATCH-2026-11-27.md for the public analysis + a benign
      invalid official package as oracle).
  P3  Real-UI breadth: status-line clock/temperature visible (known: group
      item attaches to the wrong QQuickWindow; centre clock is a separate
      800x55 screen), Apps tile scripted PASS (open works, HOME=false), Nav
      tile (NavigationApp needs org.genivi.navigationcore providers; GenKit
      persistence is uninitialised; NavKitApp crashes in libNavKit.NDS.so).
P4  CarPlay track (owner goal 7, only after P0-P3 or when blocked on them):
      write a feasibility note for newer/better CarPlay on this unit (wired and
      wireless, widescreen, newer-iPhone/protocol testing, efficiency), using
      the public CarPlay-project scan in notes/UPSTREAM-WATCH-2026-11-27.md and
      our own RE. Apple's stack is licensed/closed: do not attempt to replace it;
      identify what can be enabled/tested/measured on the unit and emulator.
Then continue the queue in notes/STATUS-2026-11-27.md.

Non-negotiable rules:
  - vehicle_tested=false, installable=false. Never claim on-car or flashable
    proof. QEMU runs snapshot=on; never write NAND/eMMC/SWL/firmware bytes.
  - Never fabricate evidence. Every claim needs evidence/<dir> (markers, logs,
    PNG/dump) or a committed note with the exact observation. Stalled/flaky runs
    are labelled as such and never counted as a pass.
  - No fake renders: all UI pixels must come from shipped binaries/QML. Mocks
    may only provide data/services at the interfaces the stock code uses; never
    draw or replace an app screen. Host stand-ins must be documented with a
    replacement plan.
  - One QEMU at a time through `sh tools/qemu_gate.sh`; never leave QEMU running
    when you stop; never use force-push.
  - Do not modify shipped firmware, QML or binary bytes. Emulator-side shims go
    in emulator-rt/guest-src/ and must be documented + opt-in when they change
    observable behaviour.

Working protocol:
  - Start with `git pull --rebase` and read the board. Claim a task by editing
    its row in notes/STATUS-2026-11-27.md with your name, then commit that edit
    immediately (small commit) so other agents do not duplicate it.
  - Work one lane at a time. Keep commits small and focused; put evidence under
    evidence/<short-label>/ with a NOTES.md; update the capability table in
    STATUS and GOALS metrics when a capability changes. Push to main often.
  - Use REA for targeted static questions (load skill `reverse-engineer-anything`
    and the `rea` MCP server in this environment). Prefer runtime evidence
    (D-Bus watcher, LD_PRELOAD spies, DLT/logs) when it is cheaper. Record
    artifact sha256 + function addresses in the note; timebox an unknown to
    ~90 minutes before switching method or recording the exact blocker.
  - Keep the repo ready for continuous work: no stale boards, no contradictory
    docs (GOALS.md / notes/STATUS-<date>.md / notes/INDEX.md are the single
    source), no uncommitted changes at the end of a session.

Deliver at the end of your work block:
  1. The P0-P3 tasks you completed, each with evidence paths and the exact
     commands used; or an honest blocked note with the exact reason.
  2. Updated notes/STATUS-2026-11-27.md (capability table + task queue) and
     GOALS.md metrics if changed; notes/re/ spec for any RE finding.
  3. A short delta handover note (notes/HANDOVER-DELTA-<date>.md) for the next
     agent: what changed, what is stale, what to do next, traps discovered.
```

---

## §1 — Current verified state (2026-11-27)

Read `notes/STATUS-2026-11-27.md` for the full table; summary:

- Real stock firmware boots in QEMU (`snapshot=on`), real WHD carousel, both
  sidebars, mouse-as-touch, tile clicks start the shipped app binaries.
  Media/Phone/Settings/Drive = PASS (evidence r24/r25/r32 and earlier runs);
  stock lane PASS with 0 failed units (`evidence/w6-stock-stable3`).
- **Apps/Internet tile opens the real app frame** (`evidence/w6-app-lucshow-6`,
  `SIX apps open pixels=4316`, connected stream, PNG). This was the big
  persistence breakthrough: the factory RCT data format was recovered from the
  public Tizen PCO source and the shipped binaries — SQLite
  `LocalDB(ResourceID TEXT PK, DataSize INTEGER, Data BLOB)`, row blob = 212-byte
  `PersistenceConfigurationKey_s`, per-app RCT at
  `/Data/mnt-{wt,rd,c}/<app>/shared_public/resource-table-cfg.itz`.
  `tools/make_rct_fixture.py` generates the missing data; `NAC_RT_SEED_RCT=1`
  seeds it. `CPersistence::CKey::save(LastAppId)` is TRUE now.
  The show itself is fully stock: tile router calls
  `ClientBroker::sltMainScreenActive(<unit>)` before the app registers (with
  `NAC_W1_ONCE=1` so the broker descriptor type is stable), the app's own
  `sltAlive` matches, and the master's `startLUCApp -> sgnShowMainScreen` shows
  it.
- **Not green yet:** Apps scripted PASS is `open=true, home=false` (HOME focus
  return); Nav aborts on missing `org.genivi.navigationcore.MapMatchedPosition`
  providers (GenKit persistence -32; NavKitApp NDS crash); status-line
  clock/temp data is live but the pixels are not (wrong QQuickWindow; centre
  clock separate screen); boot time has no budget met yet (cloud -smp 4 = 104 s
  carousel; Mac baseline unmeasured).
- LUC chain proven (systemd1 shim v2/v3, NSM FullyOperational,
  Begin/Register/Finish LUCRegistration, `StartUnit luc@…`); see
  `evidence/w6-luc-*`, `notes/RE-LUC-CHAIN-2026-11-26.md`.
- Exploit-in-emulation and update-verifier observation do not exist yet —
  that's P1/P2.

## §2 — Environment / commands

```sh
# firmware/assets (not in git)
gh release download boot-assets -R rootedetc/peugeot-nac-emulator
tools/fetch_boot_bundle.sh
python3 tools/setup_remote.sh
python3 tools/check_assets.py --staged
NAC_RT_ASSETS_STAGED=1 python3 tools/prepare_rt.py        # build guest payload
sh tools/check_host.sh                                    # host self-checks (must pass)

# interactive lane (macOS viewer; Linux uses --headless)
./run-real.sh --scale 2            # carousel + click-to-start apps
./run-real.sh --build              # after editing emulator-rt/

# gated headless witness: apps tile with the Apps-show data fixture
NAC_RT_SYSTEMD_SHIM=1 NAC_RT_SEED_LUC=1 NAC_RT_LUC_SESSION=1 \
NAC_RT_FAKE_UNITS=1 NAC_RT_SEED_HMI_LUC=1 NAC_RT_APP_SERVICES=1 \
NAC_RT_SEED_RCT=1 NAC_W1_BROKER_HOOK=1 NAC_W1_ONCE=1 \
NAC_RT_TILE_LUC_SET_APP=1 \
SIX_TILES=apps SIX_EVIDENCE=evidence/<new> SIX_APP_WAIT=240 SIX_DEADLINE=900 \
SIX_TILE_RETRIES=1 SIX_DIAG=1 \
sh tools/qemu_gate.sh python3 -u tools/six_tile_witness.py

# all six tiles (comma-separated; TILES = media,nav,settings,phone,apps,drive)
SIX_TILES=media,nav,settings,phone,apps,drive ... (same env, longer deadline)

# stock systemd lane acceptance (0 failed units, real frames)
NAC_FULLOS_QUIET=1 python3 tools/stock_full_boot.py --with-display \
  --timeout 1200 --frame-wait 240 --evidence evidence/<new>

# boot-time benchmark (writes evidence/boot-bench/<label>.json)
python3 tools/bench_boot.py --label smp4 --deadline 2400 --env NAC_RT_SMP=4
```

Notes:
- Cloud/sandbox hosts: the full LUC/statuslane lane historically needed
  `NAC_RT_SMP=4` (SMP=1 wedged the system bus under guest load). The owner Mac
  default is currently SMP=1 — benchmark both.
- QEMU 11.1.x is required; 11.2 changes sabrelite defaults, so always pass
  `-smp`/`-m` explicitly. There is no i.MX6Q GPU/display emulation.
- Guest log dump habit: `D=$(ls -dt /tmp/nac-visible-* | head -1)` then inspect
  `$D/console.log`; commands can be queued via extra.cmd on the console.

## §3 — REA usage policy and targets

Load the skill `reverse-engineer-anything` first; use the `rea` MCP server.
Get REA only from <https://github.com/morluto/rea> / npm `rea-agents` (MCP
Registry `io.github.morluto/rea` is the same server). If the client is not
`rea setup`-supported, register the stdio server manually:
`{"mcpServers":{"rea":{"command":"/abs/node","args":["/abs/node_modules/rea-agents/scripts/rea.mjs","mcp"]}}}`
with absolute paths (`npm root -g` for the module root). Install the skill with
`npx skills add morluto/rea --skill reverse-engineer-anything` or
`rea setup --skill-client shared --skill`, then restart the client. Native
decompilation needs Ghidra 12.x (+JDK) or Hopper/IDA/Kuna; verify with
`rea doctor --provider ghidra --json`. Node.js 22.x(>=22.23.4)/24.x(>=24.22.1)/26.12.1+.
The Mistral Vibe handover's §1a has the full procedure.
Pattern: one question → one artifact → a note with sha256 + addresses.

Targets by phase:

- P0 boot: `zImage`/`board-rt.dtb`/SD-init path only if the benchmark shows a
  real guest stall; otherwise stay at runtime tracing. QEMU model is external
  (do not patch QEMU unless necessary — record the exact need first).
- P1 USB exploit: the shipped kernel's `usb_serial_probe` and PL2303 driver in
  `zImage`; the malicious descriptor set from
  `repos/psa-nac-usbserial-overflow/lab/gen_blob.py`; the QEMU device-model
  side is new code in the emulator repo (not RE of the target). Use REA to
  confirm the vulnerable function/offset and the return-pivot blob layout
  (`call_usermodehelper` target `0x8003e7c0` assumed from the public write-up —
  verify locally).
- P1/P3 Apps HOME: `HMIMaster`, `ClientBroker`, `ScreenManagerServer`,
  `NACF`/sid `com.ovip...` focus/zone handling in
  `/usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0` and the
  HMI's QML input path; check what a real sidebar HOME click does to zones
  (`ZoneSpy`/`sltZonesChanged`) vs our host click.
- P2 verifier: `swl-manager`/`libsecuUtils.so` `CMS_verify` call sites
  (`0x3776f468` worker, `0x3776f874` verify — verify in our build), the
  `MediaVersion.ini`/`HashList.ini` parser, and the updater state machine.
- P3 status line: the WHD status-bar QML/window attach path (the group items
  must end up in the sidebar `QQuickWindow`); the 800x55 centre status bar
  screen (`ScreenUILogicZ5.qml`); `carinfo.DateTime` and Settings SHM
  temperature data providers.
- P3 Nav: `NavigationApp`, `libNavKit.NDS.so` init crash, GenKit config and
  persistence keys, and the `org.genivi.navigationcore.*` D-Bus provider
  interfaces (mock services at interface level, never fake map pixels).
- P6 payload lane: FOM popup path (`sltRequestShowFOMPopup`) and payload-menu
  integration; use the existing proofs, extend carefully.

REA tool examples: `open_binary(path)`, `analyze_function(symbol/address)`,
`decompile_all(output_directory=...)`, `search_strings/search_bytes`,
`xrefs(address)`, `trace_call_path(start, direction)`, `read_bytes`,
`inspect_native_instruction`, `list_procedures/search_procedures`. Also
`inspect_managed_*` is not needed here (native ELF only). Ghidra headless
helpers exist in `tools/` (`DecompileMatch.java`, `DecompileStringRefs.java`)
if REA is unavailable; keep dumps under `decomp/` and specs under `notes/re/`.

## §4 — Known traps / do-not-retry

- `grabWindow()`/`XGetImage()` for sidebars: dead end; use QML item trees.
- `systemd --user` segfaults under this kernel; use the shipped systemd1 shim.
- D-Bus object paths must be systemd-escaped (`focussed.target` →
  `.../unit/focussed_2etarget`); unescaped `.` killed shim v3.
- Host-sent fake `sgnShowMainScreen` is ignored by apps (sender filter); only
  the real master shows apps. Use the stock LUC path.
- W1 internal-app broker background re-registration resets the descriptor type
  and races the tile router: use `NAC_W1_ONCE=1`.
- `NAC_RT_NSM_DRIVE`-only driving / `luc-manager.sh` under `/bin/systemd` /
  NSM setters alone never produced a show.
- Never call arbitrary QML vtable slots for group dumps (slot 2 SIGSEGV); use
  the base-metaobject scan.
- `mmc0 CMD5 -110` is a kernel SDIO probe artefact (documented on real i.MX6),
  not by itself a QEMU bug; only investigate if the loop never ends.
- Witness boots occasionally stall after tile launch (guest idle/silent
  console): rerun on a settled host; record labelled no-claim; do not
  reinterpret as pass/fail.
- Two agents on one checkout cause collisions: coordinate via STATUS claims,
  one QEMU at a time, never force-push.

## §5 — Repository strategy

Monorepo now (`GOALS.md` §4), split before public release into:
`peugeot-nac-emulator` (runtime/device models/evidence), `nac-re` (format specs,
decomp, REA workflows), `nac-exploit-lab` (PoCs, gadget descriptors, benches),
`nac-payloads` (artifacts/manifests/installers), optional `nac-dossier`
(public-safe docs). Keep new artifacts in the directory that will become their
future repo; do not put exploit code under `emulator-rt/`, no firmware-derived
binaries in `payload-menu/`.

## §6 — Reference documents worth reading before the relevant task

- `notes/STATUS-2026-11-27.md` — blockers B1–B6 with concrete next steps.
- `notes/RE-LUC-CHAIN-2026-11-26.md` — master/NSC/NSM/LUC/persistence + RCT
  format.
- `notes/EXPLOIT-AND-PAYLOADS.md` — USB serial overflow, FOM popup, payload
  menu.
- `notes/BOOT-SPEED-2026-11-25.md` — benchmark plan/results.
- `notes/UPSTREAM-WATCH-2026-11-27.md` — public projects we should reuse/diff
  (jcmfernandes exploit lab, mxtpasontop emulator, Steprant verifier analysis).
- `repos/VENDORED.md` — licenses/commits of vendored third-party trees.
