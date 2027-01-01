# Rune Port Spec — PSA NAC Emulator native launcher (GPUI → Rune)

**Status:** porting specification · **Base:** `dev` @ `9c662bae` (launcher v0.7.0)
**Target:** `launcher-rune/` (Rune UI, foundation already scaffolded by the
parallel foundation agent) · **Companion doc:** `docs/RUNE-PORT.md` (owned by
the foundation agent — do not edit)

This document is the complete inventory of the GPUI launcher's behavior that
the Rune port must reproduce. Every claim carries a `file:line` reference into
`launcher-rs/` so port agents never have to guess — and only need to open the
cited range when they want the exact code.

**Hard rules inherited from AGENTS.md / GOALS.md (apply to the port too):**
`vehicle_tested=false`, `installable=false`, `installability_verified=false`;
QEMU only through `tools/qemu_gate.sh` with `snapshot=on`; never write
firmware/NAND/eMMC/SWL; no edits to shipped firmware/QML/binary bytes; never
fake renders or evidence; `git pull --rebase`, small commits, never force-push.
The launcher itself never boots QEMU outside the gate — the port must keep
that property (see §5).

---

## 0. Source map — what lives where

| Module | Lines | Responsibility |
|---|---|---|
| `launcher-rs/src/main.rs` | 3670 | App shell: state struct, all views, actions, keybindings, render, `main()` |
| `launcher-rs/src/controls.rs` | 802 | Controls view (front panel / steering wheel / BSI-climate / CAN loop) — `impl NacLauncher` |
| `launcher-rs/src/runner.rs` | 1165 | Process management, launch-command builder, host/asset detection, QEMU health |
| `launcher-rs/src/setup.rs` | 2080 | Asset inspection/validation/preparation + `psa-nac-prepare-assets` CLI + online-pipeline invocation |
| `launcher-rs/src/updater.rs` | 1542 | GitHub release check, SHA-256-verified download/install, relaunch |
| `launcher-rs/src/config.rs` | 243 | `LauncherConfig` persistence (`~/.config/psa-nac-emulator/config.json`) |
| `launcher-rs/src/architecture.rs` | 93 | `EmulationArch` (Native/Fast) + `FastProbe` |
| `launcher-rs/src/ui_tokens.rs` | 338 | "Bezel" design tokens (palette, metrics, type) — std-only, unit-tested |
| `launcher-rs/src/ui_logic.rs` | 616 | Pure display logic (build progress parse, elapsed format, log severity, path shortening) — std-only, unit-tested |
| `launcher-rs/src/vuc.rs` | 859 | VUC RTP framing, inject queue, HOME counter, key/rotary codes |
| `launcher-rs/src/bsi.rs` | 1349 | BSI/CAN engine, TCP loop server, TX capture bridge |
| `launcher-rs/src/bin/psa-nac-prepare-assets.rs` | 7 | Helper binary: `std::process::exit(setup::cli_main())` |
| `launcher-rs/Cargo.toml` | 21 | Package `psa-nac-launcher` v0.7.0, edition 2024 |

Non-UI modules (`runner.rs`, `setup.rs`, `updater.rs`, `config.rs`,
`architecture.rs`, `ui_logic.rs`, `ui_tokens.rs`, `vuc.rs`, `bsi.rs`) are
framework-agnostic Rust and should be **ported near-verbatim** into
`launcher-rune` (adjusting only `gpui` types out of `main.rs`/`controls.rs`).
The UI layer (`main.rs` views + `controls.rs` view code) is what actually gets
rewritten in Rune.

---

## 1. VIEWS

`ActiveView` enum: `Main`, `Settings`, `Controls`, `Setup`
(`main.rs:104-110`). One window; the header, logs drawer and footer are shared
chrome rendered around the active view (`main.rs:3252-3556`, `impl Render`).

### 1.1 Shared chrome (all views)

- **Header** (inside `render`, `main.rs:3253-3330`): 44pt high (`HEADER_H`),
  bottom `RULE` border, `GUTTER` padding. On Main: 20pt app icon (from
  `packaging/assets/icon.png`, embedded via `include_bytes!` at
  `main.rs:232-235`) + title "PSA NAC Emulator" + right-side header buttons
  "Controls ⌘K" and "Settings ⌘,". On other views: "← Back" + `esc` kbd hint
  (click → `view = Main`) + view title ("Controls" / "Settings" / "Asset
  setup"). On Controls: a status dot + text from
  `controls_connection_status()` (§1.3).
- **Logs drawer** (`logs_panel`, `main.rs:1853-1968`): rendered only on Main
  and Settings (`render` at `main.rs:3540-3543`). Bar 34pt (`LOG_BAR_H`) with
  toggle label "› Logs" / "⌄ Logs · last-run.log|last-build.log" (file name
  follows `show_build`), `⌘L` kbd hint, and when open: "Open log" (opens log
  file with system viewer) and "Copy" (clipboard = joined log lines of the
  active process). Body 112pt (`LOG_BODY_H`), mono 11pt, `LOG_INK`, lines
  colored by `ui_logic::classify_log_line` (Error→`FAULT`, Warn→`AMBER`,
  Success→`GO`, Normal→`LOG_INK`); empty → "No output yet". Auto-scrolls to
  bottom when already at bottom. Which process feeds it: `show_build` ?
  `build_proc` : `emu_proc` (`main.rs:3322-3326`).
- **Footer** (`main.rs:3470-3556`): 28pt (`FOOTER_H`), top `RULE` border,
  message (flex-1, truncate, mono font on Settings/Controls), then
  `v{CARGO_PKG_VERSION}`, then links "GitHub" and "Issues".
  Footer message priority (first match wins, `main.rs:3380-3470`):
  1. `error_message` (any view)
  2. running → `Running · {Native ARM|Fast VM} · {MM:SS}` (elapsed from
     `launch_instant`; without it just `Running · {arch}`)
  3. building → `Building QEMU…`
  4. `setup_running` → `Preparing assets…`
  5. `setup_online_running` → `Downloading && preparing from official update…`
  6. Settings view → config path with `~` shortening
  7. Controls view → BSI endpoint `127.0.0.1:{port} · {status}` if the loop
     runs, else connection status text, else `Waiting for VM…`
  8. Setup view → report? (`Setup finished · assets ready` /
     `Setup finished with {n} issue(s)`) : inspection? (`Source inspected ·
     {extracted|prepared|unrecognized}`) : online running? (`Online pipeline
     running · see log above`) : online log non-empty? (`Online pipeline
     finished · see log above`) : `Choose a source and output, or use the
     online update pipeline`
  9. last exit code ≠ 0 → `{Emulator|QEMU build} exited with code {n}`
     (label follows `show_build`)
  10. !firmware_ready → first `firmware_issues` entry or `Assets not selected`
  11. Native && !qemu_ready → `QEMU required`
  12. update `Checking` → `Checking for updates…`; `UpToDate` → `Up to date`
  13. ready → `Ready · {~short firmware path} · {memory} memory · {n} hook(s)`
      ("1 hook" singular)
  14. else → `{memory} memory · {n} hooks`

### 1.2 Main view (`main_view`, `main.rs:997-1054`)

Scrollable column: **banner → readiness rail → display well → option rows →
lock note**. Option rows are dimmed to 50% opacity while running/building
(`locked`), and a hint line appears below them:
`ui_logic::options_lock_note` — "Options are locked while running." /
"Options are locked while building." (running wins).

**Banner** (`unified_banner`, `main.rs:1056-1172`) — exactly one banner,
priority order:
1. `error_message` → `FAULT` banner, message, "Dismiss" ghost button.
2. `UpdateState::Error(err)` → `FAULT` "Update failed" + detail + "Retry"
   (re-runs `start_update_check`).
3. Native && !running && !building && firmware_ready && `qemu_health` is
   `MissingPatches(reason)` / `Outdated(reason)` → `FAULT` banner
   "QEMU is missing patches ({reason})" / "Check QEMU before launch
   ({reason})" with detail and a "Rebuild QEMU" button
   (`start_qemu_build`). `Current` renders nothing.
4. Update state machine: `Available(info)` && !`update_dismissed` → `AMBER`
   "Version {tag} is available." + "Download & install" +
   "Later" (sets `update_dismissed` for the session); `Downloading(tag)` →
   `AMBER` "Downloading {tag}…"; `Installing` → `AMBER` "Installing update…";
   `ReadyToRelaunch` → `GO` "Update ready" + "Relaunch" (`relaunch_now`).

Banner visual (`banner()`, `main.rs:3020-3072`): tinted fill
(`banner_fill_rgba(color)`, alpha 0.07) + border (alpha 0.28), 8pt status dot,
semibold title, optional `INK2` detail line, action area; margins
`mx GUTTER, mt 12`.

**Readiness rail** (`readiness_rail`, `main.rs:1174-1325`): three steps
"Assets" → "Patched QEMU" (or "Fast prerequisites" on Fast) → "Launch",
joined by 1pt connectors (`RAIL_DONE_LINK` when the left step is Done, else
`RULE`). Step states (`Step` enum local to the fn): `Done` (✓, `GO`),
`Now` (number, `BACKLIGHT` ring), `Warn` (!, `AMBER`), `Run` (●, `GO`),
`Pending` (number, `RULE_HI` ring, `INK3` label), `Spin` (↻, `BACKLIGHT` —
probe in flight). 16pt circles, mono 9pt semibold glyphs, 7pt gaps.

- Step 1 "Assets": `firmware_ready` → Done; else `action_state ==
  SetupRequired` → Warn; else Now.
- Step 2 (Fast): label "Fast prerequisites"; !assets → Pending; `probing` →
  Spin with label "Checking Fast prerequisites…"; probe ready → Done; else
  Warn. (Native): label "Patched QEMU"; !assets → Pending; building → Now;
  !`qemu_ready` → Now; health bad (Outdated/MissingPatches) → Warn; else Done.
- Step 3 "Launch": running → Run; ready → Now; else Pending. `ready` = Fast:
  assets && !probing && probe.ready; Native: `action_state == Ready`.

**Display well** (`display_well`, `main.rs:1327-1657`): inset `GLASS` panel,
`RULE` border, 12pt radius, 18pt padding. Subtitle summary line:
`"{Fast VM|Native ARM} · {boot_mode} · {memory} memory · {no guest hooks|1
guest hook|N guest hooks}"` (`boot_mode` at `main.rs:2760-2770`: snapshot
"load"+dir → "Resume", "save"+dir → "Full OS", light_mode → "Light", else
"Full OS"). Variants, evaluated in this exact order:

1. **running** — title (GO dot) "Running", sub = summary, action row: red
   outlined "Stop emulator" (`button_stop`, calls `shutdown()`), "Open
   controls" (→ Controls view), spacer, mono elapsed timer
   (`ui_logic::format_elapsed(launch_instant.elapsed())`, "00:00" fallback).
2. **building** — title "Building patched QEMU", sub "Compiles the patched
   QEMU binary locally. First builds take several minutes; later builds are
   incremental.", determinate progress bar from
   `ui_logic::parse_build_progress(build log tail)` (last `[done/total]`
   ninja token), last log line (mono, truncated; "Preparing build…" when
   empty), "Cancel build" button (`shutdown()`).
3. **!firmware_ready** — two sub-variants:
   - Fast arch OR `action_state == MissingFirmware`: title "Set up your Wave
     4 assets", sub explains authorized-source copy + validation, actions:
     focused primary "Set up assets…" (`open_setup`), ghost "I already have a
     prepared folder" (`pick_path(Firmware)`), spacer, "Dump guide ↗" link
     (`DUMP_GUIDE_URL`).
   - else (`SetupRequired`): title (AMBER dot) "Assets need setup", sub =
     first firmware issue or "The selected asset folder is incomplete. Run
     guided setup to validate and finish it.", same two action buttons (no
     dump-guide link).
4. **Fast && (probing || !probe.ready)** — title dot BACKLIGHT-if-probing
   else AMBER; title "Checking Fast prerequisites…" / "Fast prerequisites";
   sub = probing text or `FastProbe::status(...)` (see §4.3); action: focused
   primary "Recheck" (`refresh_fast`).
5. **Fast || action_state == Ready** — two sub-variants:
   - last emu exit code ≠ 0: title (FAULT dot) "Emulator exited with code
     {n}", sub "The last run did not exit cleanly. Open the log for details,
     then launch again.", actions: focused primary "Launch again"
     (`start_emulator`) + ghost "Open log" (system-opens `last-run.log`).
   - ready well: title (BACKLIGHT dot) "Ready to launch", sub = summary,
     actions: focused primary containing "Launch" + mono "⌘↩" hint
     (`start_emulator`), spacer, and on Native only a ghost-sm "Rebuild QEMU".
     Below: **meta strip** (3 label/value pairs, top `RULE` border):
     ("Assets", Fast: "Checking…"/"Probe ready"/"Probe failed"/"Folder set";
     Native: "Validated"/"Needs setup"), ("Fast"|"QEMU", qemu meta:
     Fast → "Fast · ready"/"Fast · unavailable"; Native → "Patched ·
     current"/"Needs rebuild"/"Current"/"Not installed"), ("Last run",
     `format_exit_summary`: "No runs yet"/"Exited cleanly"/"Exited with code
     N").
6. **else (Native, assets ready, QEMU missing — `MissingQemu`)** — title
   "Build patched QEMU", sub "The patched QEMU binary is not installed yet.
   Build it locally with the NAC patches included in this app.", focused
   primary "Build QEMU" (`start_qemu_build`). (Guarded by
   `debug_assert_eq!(action_state, MissingQemu)`.)

**Option rows** (each: 104pt key column `KEY_W`, 10pt gap, 44pt min height
`ROW_H`, bottom `RULE` border; hints indent at `HINT_INDENT` = 114pt and only
render when not locked):

- **Assets** (`assets_row`, `main.rs:1659-1698`): mono path value (home
  shortened, >36 chars → "…" + last 35) or "Not selected"; "Clear" ghost-sm
  when set; "Prepare…" ghost-sm (→ `open_setup`, visible on both archs);
  "Choose…" sm (min width 76, `pick_path(Firmware)`). Hint
  (`FIRMWARE_HINT`, `main.rs:2757`): "Select a validated asset root, or choose
  Prepare… to import authorized extracted files into a new folder."
- **Architecture** (`architecture_row`, `main.rs:1700-1758`): segmented
  control with `EmulationArch::LABELS` = ["Native (Full Fidelity)", "Fast
  (Hybrid HVF/KVM)"] (`architecture.rs:15-16`); selecting Fast triggers
  `refresh_fast`. Three hint lines (Native snapshot resume / Fast HVF-KVM
  description / "macOS HVF uses software graphics over VNC. No OpenGL/virgl
  acceleration."), plus on Fast a status line (probing → "Checking Fast
  prerequisites…" in `INK3`; else `FastProbe::status` in `AMBER`).
- **Boot** (`boot_row`, `main.rs:1760-1787`, Native only): segments ["Full
  OS", "Light", "Resume"] selected by `boot_mode()`. Choosing "Resume" with
  no snapshot dir first opens the snapshot folder picker and aborts if still
  empty; sets `light_mode = (choice == "Light")` and `snapshot_mode =
  "load"|"off"`. Hint per mode (`mode_hint`, `main.rs:2772-2782`): Resume →
  "Resumes your saved HOME snapshot in about 2 seconds."; Light → "Boots
  faster by skipping the SWL installer and MirrorLink."; else "Boots the
  unmodified system with all 7 apps in about 5 minutes."
- **Hooks** (`hooks_row`, `main.rs:1789-1851`): value = "None · no guest
  scripts run after boot" (empty), "1 script · {name}" (mono name), "None"
  (dir set, no .sh), or "{n} scripts"; "Clear" ghost-sm when set; "Add…" /
  "Choose…" sm (`pick_path(GuestHooks)`). Hint (`HOOKS_HINT`,
  `main.rs:2758`): "Optional folder of *.sh scripts that run in RAM after
  boot." Hook list = sorted `*.sh` filenames (`runner::list_guest_hooks`,
  `runner.rs:336-358`).

Segmented control visual (`segments()`, `main.rs:2971-3018`): `GLASS` track,
`RULE` border, 2pt padding; segment min-width 62, height 24, 5pt radius;
selected = `RULE_HI` bg + `INK` medium; unselected `INK2`; locked → no click
listener. Click → change callback + `persist()` + notify.

**Path row** (`path_row`, `main.rs:931-972`): shared by Main/Settings/Setup.
Empty-text per field: Firmware "Not selected", NavMap "None · navigation
shows no map data", others "None". GuestHooks empty → button label "Add…"
else "Choose…".

### 1.3 Controls view (`controls_view`, `controls.rs:217-600`)

Scrollable panel, mouse-up anywhere releases a held key. Top hint text:
ready → "Press and hold a button just as you would in the car."; emu running
but not ready → "Controls connect automatically when the VM reports its VuC
paths."; else → "Launch the VM for panel controls or start the BSI loop below
for CAN over TCP."

Connection status (`controls_connection_status`, `controls.rs:144-155`):
`paths.queue.is_some()` → ("Connected", `GO`); else `paths.home.is_some()` →
("Connected · HOME only", `AMBER`); else ("Waiting for VM…", `INK3`).
`paths()` (`controls.rs:135-141`) = `emu_proc.vuc_paths()` when running else
default. VUC paths are parsed out of the emulator's log lines by
`vuc::Paths::observe` (`vuc.rs:204-218`): markers `NAC_VUC_HOME path=…`,
`NAC_VUC_INJECT path=…` (queue), `NAC_VUC_TX path=…` / `NAC_VUC_TX_CAPTURE
path=…` (tx capture); only absolute paths with a file name are accepted.

Groups (each `control_group()` = `mx GUTTER, py 12`, bottom `RULE` border,
with `group_header` label + optional `INK3` caption):

1. **Front panel** — caption = connection status (or last control error).
   Two strips of 5 keys: [HOME, Media, Climate, Options, Nav] and [Drive,
   Phone, Web, Config, Amplify]. HOME is click-to-send (`Paths::home`,
   `vuc.rs:220-253` — increments the HOME counter file under a `.lock`, or
   falls back to the FMUX frame) and works in home-only mode; all other keys
   are press-and-hold (`press`/`release`, §2) and disabled (45% opacity) when
   not ready. Then a strip [Vol key −, Vol key +, Vol press] (VolUp/VolDown
   send a single FMUX frame on click; Volume is press-and-hold) and a strip
   [Vol −, Vol +, Knob −, Knob +] (rotary turns, `Rotary::turn`,
   `vuc.rs:347-360`).
2. **Steering wheel** — caption "Hold for 0.8 s for a long press". Two
   strips of 5: [Voice, Source, List, Seek −, Seek +] and [Wheel, Wheel
   Phone, Mute, Vol −, Vol +]; all press-and-hold, disabled when not ready.
3. **BSI / Climate** — caption "CAN / BSI loop · 127.0.0.1:{port}" when the
   loop server runs, else "CAN / BSI loop stopped". Enabled when VUC ready
   OR loop server exists. Contents:
   - Ignition segmented row [Off, On, Run] bound to `Bsi.ignition`.
   - Climate toggles in a 4+3 grid: A/C, A/C MAX, Mono, Recirc, Demist, Rear
     defrost, S&S off — each flips a `Bsi` field via `change_bsi`.
   - Value steppers (3 + 2 layout): Temp L, Temp R (degrees mapping
     `controls.rs:127-134`: 0→"LO", 22→"HI", else lookup table 14…28 °C),
     Centre (0..7), Fan (0="AUTO", 1="OFF", else number, max 9), Outside
     (-40..85 °C). Each stepper = label + [−] value [+] buttons calling
     `change_bsi`.
4. **CAN / BSI Loop panel** (`can_panel`, `controls.rs:666-802`): header row
   with mono status `127.0.0.1:{port} · {status}` and a "Start BSI Loop" /
   "Stop BSI Loop" sm button (`toggle_loop`, `controls.rs:602-653` — binds
   `bsi::Server::bind(0)` (ephemeral port), `configure_vuc(paths)`, spawns a
   5ms poll task that re-configures VUC paths, polls the server into the
   engine, surfaces `CAN · {e}` / `VUC · {err}` feedback, and notifies the UI
   at most every 100ms while on the Controls view). When running: a focused
   text input (placeholder "id:hexdata", max 22 chars, hex/:/x only,
   backspace edits, escape clears, enter sends, cmd/ctrl-V pastes trimmed to
   22 chars) + "Send" button (`send_can` → `server.inject(input)`), and a
   64pt scrollable history of `engine.recent` lines (newest first). Feedback
   line in `AMBER` when set.

Key press semantics (`press`/`release`, `controls.rs:175-202`): mouse-down
sends `Phase::Down` and starts an 800ms timer; if it fires, sends
`Phase::Held` and marks `long`; mouse-up sends `Phase::Short` (or
`Phase::Release` if long). Dropping the task cancels the hold. `dispatch`
(`controls.rs:164-173`) sends via `Paths` and records "Control failed · {e}"
in `controls.error`. `change_bsi` (`controls.rs:204-215`) applies the change
to a copy of `engine.state`, sends all `state.packets()` (or succeeds locally
when the loop server exists), then commits with `engine.set_state`.
`Controls::reset_vm` (`controls.rs:20-27`) clears held/error and resets the
engine if no server — called on every successful launch (`main.rs:812`).

The wire formats live in `vuc.rs` (RTP frames `rtp_frame`/`record_frame`,
`Key` codes `vuc.rs:291-317`, `Phase` `vuc.rs:318-324`, FMUX `vuc.rs:325-346`,
inject queue `InjectQueue` `vuc.rs:142-195`) and `bsi.rs` (CAN frame
`frame_packet` `bsi.rs:19`, `BsiEngine` `bsi.rs:129`, `Server` `bsi.rs:791-870`).
These are protocol-critical and covered by shared fixtures (§8).

### 1.4 Settings view (`settings_view`, `main.rs:2513-2755`)

Scrollable, `px GUTTER`. On Fast arch a top hint: "Fast uses only Memory and
Headless here. Other settings apply to Native." Sections:

- **Media and maps**: path rows "USB MP3" (hint "Folder of MP3 files mounted
  as a virtual USB stick.") and "Nav map" (hint "Optional read-only TomTom
  map image (.img, .raw or .bin)."; picker is a *file* dialog filtered to
  img/raw/bin).
- **Snapshot and memory**: "Snapshot" path row (hint "Folder used to save or
  resume a ~2 s native HOME snapshot."); when snapshot dir set, a "Snapshot
  mode" segmented row [Off, Save, Load] mapping to stored lowercase
  "off"/"save"/"load" (hint "Off = normal boot · Save = capture snapshot ·
  Load = resume fast."); "Memory" segmented row over `VALID_MEMORY_OPTIONS`
  = ["1G","2G","4G"] (hint "Guest RAM allocated to the emulated head unit.").
- **Display and audio**: three toggle rows — "Live audio" ("Route guest audio
  to this Mac", `audio_live`), "Fit window" ("Scale the head-unit display to
  the screen", `fit_to_screen`), "Headless" ("No display window; drive via
  controls and logs", `headless`). Toggle visual: 30×18 track (`BACKLIGHT`
  when on, `RULE_HI` off), 14pt knob (`BACKLIGHT_INK` on, `0xaab2ba` off);
  click flips the config field + `persist()`.
- **Bottom row**: "Reset defaults" ghost-sm (`reset_defaults(config_path)`,
  clears error), spacer, hint "Saved automatically · applies on next launch",
  and a sm button labeled "Stop" while building else "Build QEMU" (dimmed and
  non-interactive while the emulator runs; click → `shutdown()` if building
  else `start_qemu_build`). Hint below: "Build QEMU compiles the patched QEMU
  11.1.4 binary locally."

### 1.5 Setup view (`setup_view`, `main.rs:2037-2511`)

Scrollable, `px GUTTER`. `busy = setup_running || setup_online_running`;
`can_prepare = setup_inspection.can_prepare()`.

- Heading "Guided asset setup" (20pt semibold) + intro body: "Prepare from an
  authorized extracted Wave 4 tree or a prepared asset folder below, or
  download and prepare directly from the official public update using the
  online pipeline."
- **Source / Output** guided rows (dimmed to 50% while busy): path rows with
  pickers "Select Authorized Extracted Wave 4 Source" / "Select New Emulator
  Assets Folder"; hints "Authorized source: firmware/w4-44.07.33.32 with
  extracted AUTO and unpacked rootfs, or a complete prepared asset root." /
  "Choose a separate empty folder. Preparation copies files and creates new
  emulator boot artifacts; it does not write to the source."
- **Source check well** (only when no report): kind dot + text from the
  cached `setup::inspect_source` result — Prepared → ("Prepared asset folder",
  can_prepare ? "ready to prepare" : "incomplete"); Extracted → ("Extracted
  Wave 4 tree", … : "missing inputs"); Unknown → (FAULT, "Unrecognized
  source", "not a Wave 4 tree"); dot `GO` when can_prepare else `FAULT`.
  Rows from `source_check_items` (`main.rs:1970-2035`): "Firmware root
  {relative}" (✓) or "Firmware root not found" (×); category ✓ lines
  "Extracted AUTO tree and unpacked rootfs" / "Authorized UI inputs (runtime
  data archives)" / "Boot inputs (kernel and bootloader NBX)" when the
  corresponding `missing` entries are absent; then every `missing` entry as a
  × row; then `notes.skip(2)` as ! rows (the first two notes are boilerplate
  safety copy). No inspection yet → "Choose a source folder to inspect it." /
  "Inspecting source…".
- **Online section** (only when no report): heading "Online: download from
  the official update"; hint copy (6.3 GB official Wave 4 44.07.33.32 tar
  from the public Stellantis CDN, SHA-256 verify, S/MIME SWL decrypt with the
  public community WAVE4 key, UBIFS unpack, requires python3/openssl/curl/
  ubi_reader, see docs/DUMP.md); while running: "Online pipeline running…" +
  indeterminate progress bar; log box showing the last 20 lines of
  `setup_online_log` (GRAPHITE bg, mono — note: hardcoded "Menlo" font here,
  `main.rs:2225` approx); primary button "Download && prepare from official
  update" (45% opacity while running or output empty) → `start_online_setup`.
- **Busy state**: title/hint pair — online: "Downloading && preparing from
  official update…" / "The 6.3 GB download, decryption, and UBIFS unpack can
  take 30-60 minutes. Progress appears in the online log above."; local:
  "Preparing assets…" / "Large rootfs and UI copies can take several
  minutes." — plus indeterminate progress bar (empty track + "Working…"
  caption; never a fake fill).
- **Error banner**: `FAULT` banner with "Dismiss" (negative margin cancels
  the body padding).
- **Report state** (when `setup_report` is set): banner — ready → `GO`
  "Assets ready" / "All boot artifacts, rootfs files and runtime archives
  validated."; not ready → `FAULT` "Prepared, but {n} file(s) is/are
  missing." / "Launch stays disabled until these are in place.". Prep report
  well titled "Prep report · {~short output path}": issues as × rows
  (shortened via `ui_logic::shorten_setup_issue` against
  `setup::rootfs_dir(output.join(FW_REL))`), "Generated {n} boot artifact(s):
  {list}" as ! row when `manufactured_files` non-empty, warnings as ! rows.
  When not ready: recovery copy "Re-extract the rootfs from your authorized
  source so these libraries are present, then run Prepare again into the same
  output." Always: hint "Source archives are staged first. A prepared
  source's emulator-rt is copied before public app fallback; any missing
  runtime pieces are reported before Launch." Actions: "Copy report" ghost
  (clipboard = `format_setup_report`, `main.rs:659-682`), "Open dump guide ↗"
  (opens `DUMP_GUIDE_URL`), then ready → focused primary "Use these assets"
  (`use_setup_assets`) else focused primary "Prepare again" (`start_setup`).
- **Pre-report action row** (no report, not busy): "Back" ghost (→ Main),
  spacer, first missing entry as truncated `FAULT` hint when !can_prepare,
  then can_prepare → focused primary "Prepare assets" (`start_setup`) else
  "Prepare assets" primary at 45% opacity (no listener).

### 1.6 View transitions

| From → To | Trigger |
|---|---|
| Main → Controls | header button, `⌘K`/`ctrl-K` (`act_open_controls`), "Open controls" in the running well |
| Main → Settings | header button, `⌘,`/``ctrl-,`` (`act_open_settings`) |
| Main → Setup | "Set up assets…" well primary, "Prepare…" in the Assets row (`open_setup`) |
| any non-Main → Main | "← Back" header, `esc` (`act_back`), Setup "Back" button, "Use these assets" (`use_setup_assets`) |
| Settings/Controls/Setup → each other | not directly; always via Main (header buttons only render on Main) |

`open_setup` (`main.rs:477-486`): if `setup_source` empty, seed it from
`config.firmware_dir`; clear `setup_report` and `error_message`; kick
`refresh_setup_inspection`.

---

## 2. ACTIONS — every UI callback and what it calls

All callbacks live on `NacLauncher` (main.rs) or the Controls impl
(controls.rs). "persist" = `persist()` (`main.rs:412-417`): normalize config
+ atomic save; failure sets `error_message`.

| # | UI trigger | Handler | Calls |
|---|---|---|---|
| 1 | "Launch" primary / "Launch again" / `⌘↩` when ready | `start_emulator` (`main.rs:755-800`) | Fast: probe ready → `launch_checked(None)` else `refresh_fast`. Native: `status().qemu_path` → async `check_qemu_health` → `Current` → `launch_checked(Some(path))`; `Outdated`/`MissingPatches` → native modal "Rebuild QEMU?" (rfd MessageDialog, OkCancelCustom "Rebuild QEMU"/"Cancel") → `start_qemu_build` |
| 2 | `launch_checked` (`main.rs:802-820`) | — | `runner::build_launch_command(config, None)`; if path: env `NAC_QEMU` + `NAC_VUC_QEMU` = path; `emu_proc.spawn(argv, env, repo_root)`; success → `controls.reset_vm()`, `show_build=false`, `launch_instant=now`, `was_running=true`, scroll logs to bottom, `ensure_polling` |
| 3 | "Stop emulator" / "Cancel build" / `⌘↩` while running / Settings "Stop" | `shutdown` (`main.rs:846-851`) | `polling=None`, `launch_instant=None`, `emu_proc.stop()`, `build_proc.stop()` (process-group SIGTERM, §5.3) |
| 4 | "Rebuild QEMU" (banner, ready well, Settings) / modal confirm | `start_qemu_build` (`main.rs:822-844`) | guards emu/build running; `runner::build_qemu_command()` = `sh tools/build_qemu_native.sh`; env = current env + `QEMU_DEST=~/nac-qemu-native`; `build_proc.spawn`; success → `show_build=true`, `was_building=true`, `ensure_polling` |
| 5 | "Set up assets…" / "Prepare…" | `open_setup` (`main.rs:477-486`) | see §1.6 |
| 6 | "Choose…"/"Add…" on any path row | `pick_path` (`main.rs:684-732`) | rfd dialog per `PathField` (titles/filters in §1.2/§1.4/§1.5); Firmware → `refresh_fast`; SetupSource → clear report + `refresh_setup_inspection`; all → clear error, `persist` |
| 7 | "Clear" on any path row | `clear_path` (`main.rs:734-753`) | clears field; Firmware → `refresh_fast`; SetupSource → clear report + inspection; `persist` |
| 8 | "Prepare assets" / "Prepare again" | `start_setup` (`main.rs:488-530`) | guards (setup/emu/build running); requires source+output else error "Choose both an authorized source folder and a new output folder."; async `setup::prepare_assets(source, output, Some(repo_root), false)`; Ok → `setup_output = report.output`, `setup_report = report`; Err → `error_message` |
| 9 | "Download && prepare from official update" | `start_online_setup` (`main.rs:532-641`) | guards; requires output; `setup::find_pipeline_script()` else actionable error naming the CLI fallback; base = script's grandparent or repo_root; `setup::online_pipeline_command(script, base, output, false)`; pushes `$ {program} {args}` line; streams subprocess stdout+stderr (merged pipe, `run_online_pipeline` `main.rs:181-220`) into `setup_online_log` via 150ms channel poll; exit 0 → "Pipeline complete. Validating output..." + `setup::validate_assets(output)` wrapped in a `PrepareReport{kind: Prepared, manufactured_files: []}`; exit ≠ 0 → error "Online pipeline exited with code {n}. See the log above." |
| 10 | "Use these assets" | `use_setup_assets` (`main.rs:643-657`) | requires `report.validation.ready`; `config.firmware_dir = report.output`; `persist`; view → Main; clear report; `refresh_fast` |
| 11 | "Copy report" | inline closure | clipboard = `format_setup_report()` (`main.rs:659-682`) |
| 12 | Update banner "Download & install" | `start_update_install` (`main.rs:367-396`) | `UpdateState::Downloading(tag)`; async `updater::download_and_install_update(info)`; Ok → `pending_relaunch = path`, `ReadyToRelaunch`; Err → `error_message` + `UpdateState::Error` |
| 13 | Update banner "Relaunch" | `relaunch_now` (`main.rs:398-410`) | `shutdown()`; `updater::relaunch_app(path)`; Ok → quit app; Err → error + `UpdateState::Error` |
| 14 | Update banner "Later" | inline | `update_dismissed = true` (session only) |
| 15 | Update error "Retry" | inline | `start_update_check` (`main.rs:351-365`: `Checking` + async `updater::check_for_update(CARGO_PKG_VERSION)`) |
| 16 | Banner "Dismiss" / setup error "Dismiss" | inline | `error_message = None` |
| 17 | Logs bar toggle / `⌘L` | inline / `act_toggle_logs` (`main.rs:893-902`) | toggles `logs_open` (only on Main/Settings views), scroll to bottom |
| 18 | Logs "Open log" | inline | `cx.open_with_system(log_path)` |
| 19 | Logs "Copy" | inline | clipboard = active process's joined log lines |
| 20 | "← Back" / `esc` / Setup "Back" | `act_back` (`main.rs:904-909`) | view → Main (no-op on Main) |
| 21 | Architecture segment change | inline in `architecture_row` | set `config.arch`; Fast → `refresh_fast`; then `persist` (segments helper persists after every change) |
| 22 | Boot mode segment change | inline in `boot_row` | Resume-without-dir → `pick_path(Snapshot)` and abort if still empty; set `light_mode`/`snapshot_mode`; `persist` |
| 23 | Snapshot mode / Memory segments (Settings) | inline | set `config.snapshot_mode` (lowercased) / `config.memory`; `persist` |
| 24 | Settings toggles (audio/fit/headless) | `toggle_row` closure | flip bool field; `persist` |
| 25 | "Reset defaults" | inline | `config = reset_defaults(config_path)`; clear error |
| 26 | Fast well "Recheck" / `⌘R` | `refresh_fast` / `act_recheck` (`main.rs:911-915`) | `refresh_fast` (`main.rs:278-304`: async `FastProbe::run(repo_root, firmware_dir)`, re-runs if firmware changed mid-flight) + `refresh_qemu_health` (`main.rs:329-349`: `detect_qemu_binary` then async `check_qemu_health`) |
| 27 | Controls keys (press/hold/click) | `press`/`release`/`dispatch` (controls.rs:164-202) | `vuc::Paths::event(key, phase)` / `Paths::home()` / `Paths::send(fmux)` / rotary frames — wire format in `vuc.rs` |
| 28 | BSI climate/ignition/stepper changes | `change_bsi` (controls.rs:204-215) | mutate `Bsi` copy → send `state.packets()` via VUC queue (or commit locally when loop server exists) → `engine.set_state` |
| 29 | "Start/Stop BSI Loop" | `toggle_loop` (controls.rs:602-653) | `bsi::Server::bind(0)` + 5ms poll task (§1.3) |
| 30 | CAN input "Send" / Enter | `send_can` (controls.rs:655-664) | `server.inject(input)`; clear input on success; feedback on error |
| 31 | Window close / app quit / SIGHUP-SIGINT-SIGTERM | `main()` (`main.rs:3558-3670`) | signal handler sets `SHUTDOWN_REQUESTED` (`main.rs:97-102`); 100ms poll task quits the app; `on_release`/`on_app_quit` → `shutdown()`; `Drop for ManagedProcess` also stops (`runner.rs:639-644`) |

---

## 3. KEYBINDINGS & FOCUS POLICY

Bindings (`main.rs:70-95`, registered globally with `None` context at
`main.rs:3588-3597`):

| Action | macOS | Linux | Handler |
|---|---|---|---|
| Quit | `cmd-q` | `ctrl-q` | `cx.quit()` (menu item "Quit PSA NAC Emulator" on macOS) |
| Launch/Stop | `cmd-enter` | `ctrl-enter` | `act_launch_stop` (`main.rs:859-881`) |
| Settings | `cmd-,` | `ctrl-,` | `act_open_settings` |
| Controls | `cmd-k` | `ctrl-k` | `act_open_controls` |
| Logs | `cmd-l` | `ctrl-l` | `act_toggle_logs` |
| Recheck | `cmd-r` | `ctrl-r` | `act_recheck` |
| Back | `escape` | `escape` | `act_back` |

`act_launch_stop` semantics: emulator running → `shutdown()`; building or
non-Main view → no-op (never cancels a build, never triggers setup); else
launch only when ready (Fast: firmware_ready && !probing && probe.ready;
Native: `action_state == Ready`).

**Focus policy** (`render`, `main.rs:3262-3275`): the well's primary action
carries `primary_focus` (`focused_primary`, `main.rs:974-995` — 2pt
`BACKLIGHT` focus ring offset by 2pt `GRAPHITE`). Default focus is armed when
`(Main || Setup) && !running && !building && !setup_running &&
!setup_online_running` — i.e. **the primary is focused only while idle, never
while running/building/preparing, so Enter can never trigger Stop or
Cancel**. `focus_armed` resets when idle ends. Per-control tab order beyond
the primary is a documented deferred limitation (S5 comment in
`setup_view`).

**CAN input focus yield** (`can_input_focused`, `main.rs:920-928`): on the
Controls view, when the focused element is not `primary_focus` (i.e. the CAN
text input holds focus), the global `LaunchStop` and `BackView` handlers call
`cx.propagate()` and do nothing — Escape clears the typed frame and Enter
sends it instead of triggering app actions. The Rune port must reproduce this
yield or an equivalent guard.

Quit mode is `QuitMode::Explicit` with `on_window_closed` → quit when the
last window closes (`main.rs:3600-3606`).

---

## 4. STATE & CONFIG

### 4.1 `NacLauncher` fields (`main.rs:122-179`)

UI/state: `icon`, `logs_open`, `show_build` (which process the logs drawer
shows), `log_scroll`, `config`, `config_path`, `repo_root`, `view`,
`error_message`, `polling` (250ms task handle), `update_state`,
`update_dismissed`, `pending_relaunch`, `fast_probe`, `probing`,
`qemu_health`, `checking_launch`, `was_building`, `was_running`,
`launch_instant`, `primary_focus`, `focus_armed`, `setup_source`,
`setup_output`, `setup_running`, `setup_report`, `setup_inspection`,
`setup_online_running`, `setup_online_log`.
Processes: `emu_proc: ManagedProcess` (log `last-run.log`), `build_proc:
ManagedProcess` (log `last-build.log`), `controls: controls::Controls`
(engine, server, polling task, CAN input focus handle, input string,
feedback, held key + timer, long flag, error).

Initialization (`new`, `main.rs:222-276`): load config from
`default_config_path()`; `repo_root = find_repo_root()`; `setup_source =
config.firmware_dir`; `setup_output = ~/PSA-NAC-Assets`; then
`refresh_qemu_health`, `refresh_fast`, `start_update_check` all fire once at
startup.

### 4.2 `LauncherConfig` (`config.rs:24-42`) and persistence

Path: `~/.config/psa-nac-emulator/config.json` (`default_config_path`,
`config.rs:17-22`; shared with the Python launcher `launcher/config.py`).
Fields (all `#[serde(default)]`): `arch` (kebab-case "native"/"fast-usermode"),
`firmware_dir`, `usb_mp3_dir`, `nav_map_img`, `snapshot_dir`,
`snapshot_mode`, `guest_hook_dir`, `qemu_bin` (strings), `audio_live`,
`light_mode`, `fit_to_screen`, `headless` (bools), `memory` (string).
Defaults (`config.rs:44-64`): arch Native, all paths "", snapshot_mode "off",
audio_live **true**, light_mode false, fit_to_screen **true**, headless
false, memory "2G". `normalized()` (`config.rs:66-95`) trims all strings and
clamps `memory` to ["1G","2G","4G"] else "2G" and `snapshot_mode` to
["off","save","load"] else "off". `load_config` returns defaults on
missing/invalid file; unknown fields ignored. `save_config` (`config.rs:113-
130`) is atomic: pretty JSON + trailing newline written to `config.json.tmp`
then renamed; parent dirs created. The Rune port **must keep this exact
schema and path** — the Python launcher and existing user configs depend on
it (pinned by `config.rs` tests `defaults_match_python_schema`,
`legacy_config_defaults_to_native`, `load_ignores_unknown_fields_and_normalizes`).

### 4.3 State enums and their sources

- `ActionState { Ready, MissingQemu, MissingFirmware, SetupRequired }`
  (`runner.rs:123-130`) — computed by `detect_setup_status` (`runner.rs:290-
  334`) from `(qemu_ready, firmware_ready)`: (T,T)→Ready/"Launch",
  (F,F)→SetupRequired/"Set up assets", (F,T)→MissingQemu/"Build QEMU",
  (T,F)→MissingFirmware/"Set up assets". On Fast arch, firmware validation is
  skipped (`firmware_ready` = path detection only; the FastProbe carries the
  real prerequisite state) — `runner.rs:303-312`.
- `SetupStatus` (`runner.rs:132-142`): `qemu_path`, `qemu_ready`,
  `firmware_path`, `firmware_ready`, `firmware_issues`, `mode_label`
  (`compute_mode_label` `runner.rs:277-287`: snapshot dir + save/load →
  "Snapshot"; light → "Light"; else "Full OS"), `action_state`,
  `action_label`. Recomputed on every render via `status()` (`main.rs:419-
  423`).
- `QemuHealth { Current, MissingPatches(String), Outdated(String) }`
  (`runner.rs:25-29`) — `check_qemu_health` (`runner.rs:89-120`): binary must
  contain byte markers `nac-gal2d` and `NAC_NATIVE_VUC_SYNC` (else
  MissingPatches listing which); then compares a manifest of
  `tools/patches/*.patch` SHA-256s (validated against the patch list in
  `tools/build_qemu_native.sh`, mirroring `tools/qemu_manifest.py`) plus the
  binary's own SHA-256 against the `.nac-patches-sha256` stamp next to the
  binary (else Outdated with reason).
- `FastProbe { ready, missing }` (`architecture.rs:33-37`) — runs
  `python3 tools/fast_usermode.py --probe --json` with cwd=repo_root and
  `NAC_ASSETS` set from the firmware dir (`architecture.rs:39-60`);
  `FastProbe::status` (`architecture.rs:63-76`) produces the hint strings
  ("Fast is ready" / "Fast is unbuilt or unavailable. Missing {list}" /
  "Fast probe unavailable", each non-ready variant appended with " · Build
  with ./tools/build_fast_usermode.sh").
- `UpdateState { Idle, Checking, Available(ReleaseInfo), UpToDate,
  Downloading(String), Installing, ReadyToRelaunch, Error(String) }`
  (`updater.rs:218-230`) — driven by `check_for_update` (`updater.rs:401-458`:
  curl `https://api.github.com/repos/rootedetc/psa-nac-emulation/releases/
  latest`, 8s timeout, drafts/prereleases/older → UpToDate) and
  `download_and_install_update` (`updater.rs:460-515`).
- `SourceKind { Prepared, Extracted, Unknown }`, `SourceInspection`,
  `ValidationReport`, `PrepareReport` (`setup.rs:48-85`) — see §5.4.
- `LogSeverity { Error, Warn, Success, Normal }` (`ui_logic.rs:120-130`).

### 4.4 Polling loops and intervals

| Loop | Interval | Location | Behavior |
|---|---|---|---|
| Process watch | 250 ms | `ensure_polling` `main.rs:425-475` | Runs only while emu or build is running. Detects emu exit (clears `launch_instant`; exit ≠ 0 → auto-opens logs drawer on the run log) and build exit (exit 0 → sets `config.qemu_bin = ~/nac-qemu-native/qemu-system-arm` + persist; then `refresh_qemu_health`). Stops when neither runs. Also drives log-drawer refresh via notify. |
| Log tailing | per line (reader thread) | `ManagedProcess::spawn` `runner.rs:520-614` | Merged stdout+stderr pipe read line-by-line into the shared `ProcessSnapshot.logs` (cap 500 lines, oldest drained, `MAX_LOG_LINES` `runner.rs:21`); each line also fed to `vuc::Paths::observe`; lines appended to the log file. |
| Online pipeline stream | 150 ms | `start_online_setup` `main.rs:532-641` | `try_recv` loop draining `OnlineSetupEvent::Line` into `setup_online_log`. |
| BSI loop | 5 ms poll, 100 ms redraw | `toggle_loop` `controls.rs:602-653` | Server poll + VUC re-configure; UI notify throttled to 100ms on Controls view. |
| Shutdown signal | 100 ms | `main()` `main.rs:3563-3575` | Polls `SHUTDOWN_REQUESTED` (set by SIGHUP/SIGINT/SIGTERM handler) → quit. |
| Update check | once at startup | `start_update_check` `main.rs:351-365` | No periodic re-check; Retry re-runs it. |
| Fast probe / QEMU health / setup inspection | on demand | `main.rs:278-349` | Startup, arch change, firmware change, Recheck, post-build, pre-launch, Setup open/source change. |

---

## 5. PROCESS INTERFACE (what the UI must call)

### 5.1 Launch command (`runner::build_launch_command`, `runner.rs:361-436`)

argv built from normalized config, in this exact order:
`sh tools/qemu_gate.sh ./run-native-qemu.sh --arch {native|fast-usermode}`
then, conditionally: `--full` (Native always); `--audio-live` (Native &&
audio_live); `--light` (Native && light_mode && not snapshotting);
`--headless` (headless) else `--scale 2` (Native && fit_to_screen);
`--mem {1G|2G|4G}` (only if valid); `--usb-mp3 {dir}` (Native && set);
`--nav-map {img}` (Native && set); `--savevm|--loadvm {dir}` (Native &&
snapshot_dir set && mode save/load); `--guest-hook {dir}` (Native && set).
All configured paths are tilde-expanded (`expand_config_path`) before being
handed to the child. Environment: inherits the current process env, then
overrides `NAC_ARCH={native|fast-usermode}`, `NAC_ASSETS={firmware_dir}`
(if set), `NAC_QEMU={qemu_bin}` (Native && set). `launch_checked`
additionally sets `NAC_QEMU` and `NAC_VUC_QEMU` to the health-checked binary
path. **The gate script is mandatory** — the launcher never invokes
`run-native-qemu.sh` directly (AGENTS.md rule; the argv shape is pinned by
runner tests `build_launch_command_flags_and_env`,
`build_launch_command_light_and_headless`, `architecture_overrides_inherited_environment`).

QEMU binary detection order (`detect_qemu_binary`, `runner.rs:218-249`):
config `qemu_bin` → env `NAC_QEMU` → `~/nac-qemu-native/qemu-system-arm` →
env `NAC_QEMU_BIN` (set by packaged wrappers) → `~/nac-qemu-native-vuc/
qemu-system-arm`; first existing **executable** file wins.

Firmware dir detection (`detect_firmware_dir`, `runner.rs:251-274`): config
`firmware_dir` (must be an existing dir) → env `NAC_ASSETS` →
`repo_root` if `repo_root/firmware/w4-44.07.33.32` exists (`FW_SUBDIR`,
`runner.rs:19`).

Repo root (`find_repo_root`, `runner.rs:158-185`): env `NAC_REPO_ROOT` (if it
contains `run-native-qemu.sh`) → cwd ancestors → exe ancestors →
`CARGO_MANIFEST_DIR` parent → cwd.

### 5.2 Build command

`build_qemu_command()` (`runner.rs:438-441`) = `["sh",
"tools/build_qemu_native.sh"]`, spawned with env = current env +
`QEMU_DEST=~/nac-qemu-native`, cwd = repo_root. On success (exit 0) the
polling loop points `config.qemu_bin` at the fresh binary and persists.

### 5.3 `ManagedProcess` semantics (`runner.rs:453-645`)

- `spawn(argv, env, cwd)`: refuses if already running; on Unix puts the child
  in a **private process group** (`process_group(0)`) and on Linux sets
  `PR_SET_PDEATHSIG SIGTERM` so the gate's TERM trap still releases its lock
  if the launcher is SIGKILLed; `env_clear()` + explicit env map; merged
  stdout/stderr pipe; first log line is `$ {argv joined}`; log file is
  **replaced** (temp file persisted over the target) so a stopped child's
  late output stays on the old inode (`replace_log`, `runner.rs:466-471`).
- Log files: macOS `~/Library/Logs/PSA-NAC-Emulator/last-run.log` /
  `last-build.log`; Linux `$XDG_STATE_HOME/psa-nac-emulator/` (`log_directory`,
  `runner.rs:459-464`).
- `stop()` (`runner.rs:616-637`): `killpg(child, SIGTERM)` (fallback
  `child.kill()`), never waits synchronously (a thread reaps), marks not
  running, exit_code None, appends `[stopped]` to logs. `Drop` calls `stop`.
- `is_running()` reaps via `try_wait` and records the exit code into the
  snapshot. `snapshot()` returns `ProcessSnapshot { running, exit_code, logs,
  log_error, vuc }` (`runner.rs:444-451`).
- Window close / quit / signals all funnel into `shutdown()` → `stop()` on
  both processes — this process-group kill on teardown is **safety-critical**
  (orphaned QEMU would hold the gate slot lock). The Rune port must reproduce
  process-group semantics, PDEATHSIG on Linux, and the signal→quit→stop chain.

### 5.4 Setup module interface (`setup.rs`)

- `inspect_source(source) -> SourceInspection` (`setup.rs:179-281`): locates
  the firmware root (`firmware/w4-44.07.33.32` under any ancestor up to 8
  levels, or a `w4-44.07.33.32` dir containing the AUTO tree); reports missing
  AUTO tree, unpacked rootfs, authorized UI inputs
  (`ARCHIVES[..2]` = readwrite-data.tar.gz, ui-app-data-resource.tar.gz),
  boot inputs (kernel NBX `1010102/NAC_EU/EMMC/kernel-emmc.nbx`, bootloader
  NBX `1010107/NAC/HW2021_HD/bl-ovip-hd-2021-601.nbx`, rootfs parts
  `1010103/NAC_EU/EMMC/rootfs-emmc.fsn` + contiguous numeric suffixes);
  kind = Prepared when all 5 `BOOT_IMAGES` exist, Extracted when AUTO or
  rootfs exists, else Unknown. `can_prepare()` = kind ≠ Unknown && missing
  empty. Constants at `setup.rs:16-46` (`FW_REL`, `AUTO_REL`, `IMAGES_REL`,
  `ROOTFS_REL`, `KERNEL_REL`, `BOOTLOADER_REL`, `ROOTFS_IMAGE_REL`,
  `BOOT_IMAGES`, `ARCHIVES`, `ROOTFS_FILES`).
- `validate_assets(assets) -> ValidationReport` (`setup.rs:283-345`): checks
  firmware dir, 5 boot images, runtime initramfs
  `emulator-rt/images/rt-stock-full.cpio.gz`, 4 rootfs files, 2 runtime
  archives, Pixel artwork (ui-pixel-hd.tar.gz or staged
  pixel-whd/pixel-ambiance fallback), Zig staged at `tools/zig/zig`
  (warning only). `ready` = no issues.
- `prepare_assets(source, output, runtime_source, force) ->
  Result<PrepareReport, String>` (`setup.rs:1113-1335`): refuses
  non-preparable sources, nested source/output (canonicalized, `..`
  rejected), symlink output, non-empty output without `--force`, and
  force-replace of folders not marked `.nac-prepare-assets.json`; copies
  rootfs + archives; for Prepared sources copies boot images, else
  **manufactures** them (`extract_boot_images`: zImage + earlyaudio cpio from
  the kernel NBX via LZOP decode, board-orig/headless/rt.dtb via FDT v17
  rewrite, rootfs-sd.img concatenated + rounded to power of two); stages
  runtime archives into `emulator-rt/guest/assets`; copies `emulator-rt` and
  `tools/zig` from the source's asset root then the runtime source (prepared
  source first, no overwrite, skips `.git`/`__pycache__`/`.DS_Store`/
  `build`/`.prepare.lock`/`._*`); writes `.nac-prepare-assets.json` manifest
  (`format: 1`, `firmware: 44.07.33.32_NAC-r0`, `decryption_performed: false`,
  `source_modified: false`); validates; cleans up partial output on error.
  **No decryption, no key handling, no download, no firmware writes** — this
  boundary is a project hard rule and must survive the port.
- CLI (`cli_main`/`cli_run`, `setup.rs:1337-1475`; binary
  `src/bin/psa-nac-prepare-assets.rs`): `probe --source PATH [--json]`,
  `prepare --source PATH --output PATH [--runtime-source PATH] [--force]
  [--json]`, `validate --assets PATH [--json]`, `online --output PATH
  [--base PATH] [--force] [--json]`, `online-status [--base PATH] [--json]`;
  exit codes 0 (ready/success), 1 (not ready / pipeline exit code), 2 (usage
  error). **The binary name and CLI are a packaging + pipeline contract**
  (§7, §8) — the Rune port must keep producing an identical
  `psa-nac-prepare-assets`.
- Online pipeline: `find_pipeline_script` (`setup.rs:1495-1550`) search order:
  env `NAC_PIPELINE_SCRIPT` → `NAC_REPO_ROOT` + detected repo root
  (`tools/prepare_from_update.py`) → exe/cwd ancestors (8 levels) → packaged
  layouts (`Resources/app`, `share/psa-nac-emulator` relative to the binary
  dir). `online_pipeline_command` (`setup.rs:1592-1615`): `python3` (overridable
  via `NAC_PYTHON`) + `script all --base {base} --output {output} [--force]`.
  The GUI runs it via `run_online_pipeline` (`main.rs:181-220`) with merged
  stdout/stderr so a full stderr pipe cannot deadlock the child.

### 5.5 Updater interface (`updater.rs`)

- Feed: `GITHUB_LATEST_RELEASE_API` =
  `https://api.github.com/repos/rootedetc/psa-nac-emulation/releases/latest`
  (`updater.rs:22-23`); release page base
  `https://github.com/rootedetc/psa-nac-emulation/releases/tag`
  (`updater.rs:28`). Check via curl (`-fsSL --proto =https --proto-redir
  =https --max-time 8`, GitHub Accept + User-Agent `psa-nac-emulator`).
- Platform asset names (`PlatformTarget::asset_name`, `updater.rs:195-205`):
  macos-arm64 → `PSA-NAC-Emulator-macos-arm64.dmg`; linux-x86_64 →
  `PSA-NAC-Emulator-linux-x86_64.AppImage`; linux-aarch64 →
  `PSA-NAC-Emulator-linux-aarch64.AppImage`. Checksums asset:
  `SHA256SUMS.txt` (`updater.rs:24`).
- `parse_latest_release_json` (`updater.rs:232-354`): skips drafts/
  prereleases, semver-compares tag vs `CARGO_PKG_VERSION`, requires the
  platform asset + HTTPS-validated URLs.
- `download_and_install_update` (`updater.rs:460-515`): refuses without
  `SHA256SUMS.txt`; downloads checksums (30s) then asset (600s) via curl;
  verifies SHA-256 (constant-time compare); installs atomically —
  macOS: mounts the DMG, replaces the enclosing `.app` bundle
  (`install_macos_dmg` `updater.rs:927`, requires running from a packaged
  bundle, `resolve_install_target` `updater.rs:759-826`); Linux: replaces the
  running AppImage at `$APPIMAGE` (`install_linux_appimage` `updater.rs:1044`).
  Returns the installed path for the two-step relaunch.
- `relaunch_app` (`updater.rs:517-560`): macOS `open -n {path}`; Linux spawns
  the AppImage detached with null stdio.
- Timeouts: check 8s, checksums 30s, asset 600s (`updater.rs:30-32`).

---

## 6. DESIGN TOKENS & PURE LOGIC (port near-verbatim)

### 6.1 Bezel tokens (`ui_tokens.rs`)

Palette (0xRRGGBB): `GRAPHITE 0x121519`, `BEZEL 0x181C21`, `GLASS 0x0C0F12`,
`RULE 0x262C33`, `RULE_HI 0x323A43`, `INK 0xE4E8EB`, `INK2 0x9AA3AC`, `INK3
0x7E8790`, `BACKLIGHT 0x8EC3E3`, `BACKLIGHT_INK 0x0B1620`, `GO 0x6CC59A`,
`AMBER 0xE2B15B`, `FAULT 0xE7767A`, `STOP_BORDER 0x5A3436`, `STOP_TEXT
0xF3A3A6`, `LOG_INK 0xaeb6bd`, `RAIL_DONE_LINK 0x3e6a55` (`ui_tokens.rs:32-77`).
Metrics: `GUTTER 20`, `ROW_H 44`, `KEY_W 104`, `KEY_GAP 10`, `HINT_INDENT
114`, `HEADER_H 44`, `FOOTER_H 28`, `R_WELL 12`, `R_BANNER 9`, `R_BTN 7`,
`R_THUMB 5`, `WINDOW_W 600`, `WINDOW_H 640`, `MIN_WINDOW_W 560`,
`MIN_WINDOW_H 480`, `LOG_BAR_H 34`, `LOG_BODY_H 112`, `WELL_PAD 18`,
`BUTTON_H 30`, `PRIMARY_H 34`, `SMALL_H 26`, `FOCUS_RING_W 2`,
`FOCUS_RING_OFFSET 2` (`ui_tokens.rs:85-135`). Type: `TEXT_TITLE 20`,
`TEXT_BODY 13`, `TEXT_ROW 12`, `TEXT_BUTTON 12.5`, `TEXT_HINT 11.5`,
`TEXT_FOOTER 11.5`, `TEXT_MONO 11`, `TEXT_LOG 11`; `FONT_UI ".SystemUIFont"`,
`FONT_MONO "SF Mono"` (`ui_tokens.rs:143-165`). Banner tints: fill alpha 0.07,
border alpha 0.28, composed as `0xRRGGBBAA` (`ui_tokens.rs:175-205`). The
unit tests pin exact values **and WCAG contrast ratios** (INK/GRAPHITE 14.9,
INK2 7.2, INK3 5.0/4.7/5.3 on GRAPHITE/BEZEL/GLASS, etc.) — port these tests.

Note: the Rune foundation's `launcher-rune/src/theme.rs` already ports the
palette but currently sets `WINDOW_H = 720.0` — the GPUI original is **640**
(`ui_tokens.rs:113`, used at `main.rs:3619-3621`). Resolve this deviation
(see §10).

Mono font selection (`main.rs:64-68`): macOS "SF Mono", elsewhere "DejaVu
Sans Mono". (The Setup online log box hardcodes "Menlo" — `main.rs:2225`
approx; decide whether to preserve or unify, §10.)

### 6.2 Pure UI logic (`ui_logic.rs`) — port with tests

- `parse_build_progress` (`ui_logic.rs:40-60`): last valid `[done/total]`
  token in the input; `total > 0 && done <= total`; u32-overflow tokens are
  skipped, not errors.
- `format_elapsed` (`ui_logic.rs:87-99`): `MM:SS` below 1h, `HH:MM:SS` at/above;
  sub-second truncated.
- `classify_log_line` (`ui_logic.rs:155-172`): case-insensitive substring,
  first match wins — error/fail/fatal → Error; warn → Warn; ok/ready/reached/
  restored/"exited cleanly" → Success; else Normal.
- `shorten_setup_issue` (`ui_logic.rs:186-215`): "missing unpacked rootfs
  file: {path}" under the rootfs dir → relative path; else trimmed original.
- `shorten_home_path` (`ui_logic.rs:228-247`): leading home → `~` / `~/…`
  (component-wise).
- `format_exit_summary` (`ui_logic.rs:254-262`): None → "No runs yet", 0 →
  "Exited cleanly", else "Exited with code {n}".
- `options_lock_note` (`ui_logic.rs:269-279`): running → "Options are locked
  while running.", building → "Options are locked while building."

### 6.3 Shared component inventory (main.rs, port as Rune widgets)

`kbd` (2785), `hint` (2793), `guided_row` (2801), `row` (2811), `path_value`
(2830 — mono, home-shortened, >36 chars → "…"+last 35), `clickable` (2857 —
no listener when locked), `button` (2871 — BEZEL bg, RULE_HI border, 30pt),
`button_sm` (2892 — 26pt), `button_ghost`/`button_ghost_sm` (2899/2907 —
transparent, INK2), `button_primary` (2933 — BACKLIGHT bg, BACKLIGHT_INK,
34pt, 13pt semibold), `button_stop` (2950 — transparent, STOP_BORDER border,
STOP_TEXT), `segments` (2971), `banner` (3020), `well_title` (3074),
`well_sub` (3098), `meta_strip` (3108), `progress_bar` (3141 — 4pt track;
`Some(f)` determinate BACKLIGHT fill; `None` indeterminate track + "Working…"
caption, never a fake fill), `dump_guide_link` (3168), `CheckGlyph`/`check_row`
(3181/3188 — ✓ GO / × FAULT / ! AMBER), `header_button` (3220), `footer_link`
(3243), `focused_primary` (974 — focus ring wrapper). Controls-view
components: `strip`, `key_button`, `held_style`, `on_style`, `disabled_style`,
`control_group`, `group_header`, `degrees` (`controls.rs:30-134`).

---

## 7. PACKAGING CONTRACT

The release pipeline (`packaging/macos/build_dmg.sh`,
`packaging/linux/build_appimage.sh`, `.github/workflows/release.yml`) expects:

1. **Binary names.** The GUI binary must be named **`psa-nac-launcher`** and
   the helper **`psa-nac-prepare-assets`**. Both packagers search, in order:
   `$LAUNCHER_BIN` / `$PREPARE_BIN` env → `$QEMU_DIR/psa-nac-launcher` /
   `psa-nac-prepare-assets` → `launcher-rs/target/release/…` (build_dmg.sh
   launcher block ~L118-127, prepare block ~L130-146; build_appimage.sh same
   structure ~L118-146). The prepare helper is **mandatory** — packaging
   fails without it. The Rune port must either keep the `launcher-rs` target
   path contract or update both scripts + `tests/
   test_native_platform_parity.py::test_packages_ship_asset_preparation_helper`
   (which pins the script text, §8) in the same commit.
2. **Wrapper env vars.** The generated macOS wrapper
   (`Contents/MacOS/psa-nac-emulator`) and Linux `AppRun` export:
   `NAC_REPO_ROOT={Resources/app | usr/share/psa-nac-emulator}`,
   `NAC_PREPARE_BIN={MacOS|usr/bin}/psa-nac-prepare-assets`,
   `NAC_QEMU_BIN={Resources/qemu|usr/bin}/qemu-system-arm` (AppRun also
   defaults `NAC_QEMU` to the bundled binary), `PYTHONPATH=$APP_DIR`, and
   `PATH` including the bundled dirs. Priority 1 in both wrappers is
   `exec "$NATIVE_LAUNCHER"` when `psa-nac-launcher` exists; the Python
   PySide6 launcher is only a fallback. The Rune binary must work correctly
   under these env vars (repo root resolution §5.1, pipeline script
   resolution §5.4).
3. **App layout.** macOS: `Contents/MacOS/{psa-nac-emulator wrapper,
   psa-nac-launcher, psa-nac-prepare-assets}`, `Contents/Resources/{app/…
   (run-native-qemu.sh, tools/, launcher/, cockpit/, emulator-rt/, LICENSE,
   requirements.txt), qemu/(qemu-system-arm, .nac-patches-sha256, licenses,
   share/), AppIcon.icns}`, `Info.plist` with `CFBundleExecutable =
   psa-nac-emulator`, bundle id `com.rootedetc.psa-nac-emulator`,
   `LSMinimumSystemVersion 13.0`. Linux AppImage: `AppRun`,
   `usr/bin/{psa-nac-launcher, psa-nac-prepare-assets, qemu-system-arm,
   psa-nac-emulator alias}`, `usr/share/psa-nac-emulator/…` (same repo
   tree), desktop entry `Exec=psa-nac-emulator` with both an AppDir-root
   `psa-nac-emulator → AppRun` symlink and a `usr/bin/psa-nac-emulator`
   wrapper (pinned by
   `test_linux_appimage_desktop_exec_targets_a_real_executable`).
4. **Patch manifest gate.** Both packagers run `tools/qemu_manifest.py` on
   source and bundled trees and fail on mismatch; the AppImage builder
   additionally refuses to bundle a QEMU whose `.nac-patches-sha256` doesn't
   match `qemu_manifest.py <binary>` output. The launcher's
   `check_qemu_health` (§4.3) consumes the same stamp — keep the format
   (`<sha256>  <filename>\n` lines, sorted, plus the binary line).
5. **Version source.** The updater compares release tags against
   `env!("CARGO_PKG_VERSION")` (`main.rs:353`, footer `v{}` in `render`).
   `launcher-rs/Cargo.toml` is `version = "0.7.0"`. The Rune crate's version
   **must track the release version** (the foundation currently says 0.1.0 —
   see §10) or the updater will misfire. (The DMG's `APP_VERSION` comes from
   `git describe --tags`, a separate mechanism.)
6. **Release workflow** (`.github/workflows/release.yml`): on `v*` tags,
   matrix macos-arm64 / linux-x86_64 / linux-aarch64; step "Build native GPUI
   launcher" runs `cargo build --release --manifest-path launcher-rs/
   Cargo.toml` and passes `LAUNCHER_BIN=launcher-rs/target/release/
   psa-nac-launcher` to the packagers; release assets are
   `PSA-NAC-Emulator-{platform}.{dmg,AppImage}` + `nac-qemu-{platform}.tar.gz`
   + `SHA256SUMS.txt` (checksummed with `sha256sum`, uploaded via
   softprops/action-gh-release). When the Rune port replaces the GPUI
   launcher, this workflow's build step and `LAUNCHER_BIN` path must be
   updated in the same change — otherwise releases silently ship the old
   binary or fail.
7. **Icon.** The GUI embeds `packaging/assets/icon.png` via
   `include_bytes!("../../packaging/assets/icon.png")` (`main.rs:232-235`);
   packagers also copy `packaging/assets/AppIcon.icns` / `icon.png`. Keep the
   asset path valid from the new crate location.

---

## 8. TEST INVENTORY

### 8.1 Rust tests inside `launcher-rs` (83 tests per STATUS-2026-12-20; run with `cargo test --manifest-path launcher-rs/Cargo.toml`)

| Module | Tests pin |
|---|---|
| `config.rs` | defaults match the Python schema; normalization clamps/trims; legacy config → arch native; save/load round trip (atomic, no `.tmp` left); missing/invalid → defaults; unknown fields ignored; default path suffix |
| `architecture.rs` | FastProbe status strings incl. build-script hint |
| `ui_tokens.rs` | exact palette/metric/type values; WCAG contrast ratios (14.9/7.2/5.0/4.7/5.3…); banner tint byte composition |
| `ui_logic.rs` | ninja progress parsing (last token wins, validation, overflow); elapsed formatting; log severity classification incl. substring-in-word cases; issue/path shortening; exit summary; lock note |
| `runner.rs` | log replacement while old fd open; VUC paths survive log rotation; QEMU detection priority + exec bit; `detect_setup_status` state machine (all four ActionStates); Fast arch skips validation; `NAC_ASSETS` env + repo fallback; mode labels; hooks listing (sorted, `.sh` only); launch argv/env shape incl. tilde expansion and `NAC_ARCH` override; stop returns before gate cleanup finishes; `build_qemu_command`; QEMU health markers + stamp match/mismatch + patch-list consistency; `NAC_QEMU_BIN` honored + trimmed; Linux log dir uses state dir |
| `setup.rs` | LZOP decode (compressed/plain/truncated); NBX bounds; validation rejects empty dir; probe rejects official tar path; separate-dir checks; prepared bundle skips optional archives; force refuses unmarked output; symlink output refused; failed prepare cleans output; **reference boot images byte-match** (`reference_boot_images_match_local_preparation` — zImage/rootfs/initramfs byte-identical, normalized DTS identical); online pipeline command shape (+force, `NAC_PYTHON`); CLI rejects unknown command; online requires output; online-status without base; pipeline script search order incl. packaged macOS/AppImage layouts |
| `updater.rs` | semver parse/ordering; platform→asset mapping; release JSON parsing (newer/older/draft/prerelease/missing asset/missing checksums/invalid URLs); SHA256SUMS parsing; verify match/mismatch; install fails closed without checksums or with unsafe names; app-bundle detection; AppImage atomic replace + exec mode; detached relaunch; URL/asset-name validation |
| `vuc.rs` / `bsi.rs` | RTP/CAN framing against the **shared fixture** `tests/fixtures/vuc_rtp_vectors.json` (also consumed by `tools/test_native_vuc_rtp.py::SharedVectorParity` — the Python and Rust implementations must stay byte-identical) |

**Porting rule:** every one of these tests has a behavior the Rune port must
keep. Port the test modules alongside the code (they are std-only except the
GPUI-free logic), and keep `tests/fixtures/vuc_rtp_vectors.json` passing from
the new crate.

### 8.2 Python tests referencing the launcher contract

- `tests/test_native_platform_parity.py` (245 lines) — mostly pins
  `run-native-qemu.sh` / `tools/build_qemu_native.sh` behavior (not the GUI),
  but two tests pin the **packaging scripts**:
  `test_packages_ship_asset_preparation_helper` (expects
  `NATIVE_PREPARE_SRC="$REPO_ROOT/launcher-rs/target/release/
  psa-nac-prepare-assets"`, the `cp` to `$APP_MACOS`/`$APP_BIN`, and the
  `NAC_PREPARE_BIN` wrapper exports) and
  `test_linux_appimage_desktop_exec_targets_a_real_executable`. **Update these
  in the same commit as any packaging change.**
- `tools/prepare_from_update.py` (`find_prepare_binary` ~L572-590,
  `step_prepare` ~L597-625) — locates `psa-nac-prepare-assets` via
  `NAC_PREPARE_BIN`, `launcher-rs/target/{release,debug}/`, or `PATH`, and
  invokes `prepare --source … --output … --json [--runtime-source …]
  [--force]`. The Rune port's helper must keep this CLI and be discoverable at
  one of those locations (or the search list must be extended).
- `tools/test_native_vuc_rtp.py` — `SharedVectorParity` (L252-282) checks the
  shared fixture against the Python framing; the Rust side checks the same
  fixture in `vuc.rs`/`bsi.rs` tests. Any protocol change must update both.
- No Python test drives the GPUI GUI itself; GUI parity is enforced by the
  Rust tests + this spec's parity criteria (§9.4).

### 8.3 CI gap to know about

`.github/workflows/release.yml` builds the launcher but **no CI step runs
`cargo test` for launcher-rs** (STATUS records the 83 tests as manually run).
The Rune port should add a test step (or extend `tools/check_host.sh`) so
parity regressions are caught automatically — flag to the foundation agent.

---

## 9. PORTING PLAN

### 9.1 Work packages and file ownership

The foundation agent owns `launcher-rune/Cargo.toml`, `src/main.rs`,
`src/state.rs`, `src/theme.rs`, `src/views/mod.rs` (shared shell). Port
agents own the files listed below; **no two packages may edit the same
file** — shared-state changes go through the foundation agent via a short
note in `docs/RUNE-PORT.md`.

| WP | Owner files | Scope |
|---|---|---|
| **WP0 Foundation** (exists) | `Cargo.toml`, `src/main.rs`, `src/state.rs`, `src/theme.rs`, `src/views/mod.rs` | Window (600×640, min 560×480), view switching, theme tokens (complete the token set: `KEY_W`, `KEY_GAP`, `HINT_INDENT`, `LOG_BAR_H`, `LOG_BODY_H`, `BUTTON_H`, `PRIMARY_H`, `SMALL_H`, `R_THUMB`, `FOCUS_RING_*`, `TEXT_BUTTON`, `TEXT_FOOTER`, `TEXT_LOG`, banner tint helpers), shared `AppState` skeleton, keybinding dispatch, shutdown/signal chain |
| **WP1 Main view** | `src/views/main.rs` (+ shared components module if foundation delegates it) | §1.1 chrome, §1.2 Main: banner priority, readiness rail, all display-well variants, four option rows, logs drawer, footer message logic; actions #1-7, #14-26 (launch/stop/build/paths/logs/update banners) |
| **WP2 Controls + Settings** | `src/views/controls.rs`, `src/views/settings.rs`, `src/vuc.rs`, `src/bsi.rs` (protocol ports) | §1.3 Controls (front panel, steering wheel, BSI/climate, CAN loop, press/hold semantics, focus yield) and §1.4 Settings; port `vuc.rs`/`bsi.rs` near-verbatim with their fixture tests; actions #27-30 |
| **WP3 Setup + Updater** | `src/views/setup.rs`, `src/setup.rs`, `src/updater.rs`, `src/bin/psa-nac-prepare-assets.rs` | §1.5 Setup view, §5.4 setup module + CLI binary (name and CLI identical), §5.5 updater; actions #8-13; online pipeline streaming |
| **WP4 Core + Packaging** | `src/runner.rs`, `src/config.rs`, `src/architecture.rs`, `src/ui_logic.rs`, `packaging/macos/build_dmg.sh`, `packaging/linux/build_appimage.sh`, `.github/workflows/release.yml`, `tests/test_native_platform_parity.py` | §5.1-5.3 process core (launch argv/env, ManagedProcess with process-group kill + PDEATHSIG, detection, QEMU health), §4.2 config persistence (schema-identical), §6 pure logic, §7 packaging contract updates, §8.2 test updates |

Suggested order: WP4 core first (everything depends on `runner`/`config`/
`setup` interfaces), then WP1, WP2, WP3 in parallel; WP0 exposes the shared
state API before all.

### 9.2 Shared-state requirements (WP0 contract with all WPs)

`AppState` must carry, at minimum, the equivalent of every `NacLauncher`
field (§4.1): config + config_path, repo_root, view, both `ManagedProcess`
equivalents (emu/build) with their log paths, logs drawer state
(`logs_open`, `show_build`), error message, update state machine
(`update_state`, `update_dismissed`, `pending_relaunch`), fast probe
(`fast_probe`, `probing`), qemu health, `checking_launch`,
`was_running`/`was_building`, `launch_instant`, focus state
(`primary_focus` equivalent + `focus_armed`), setup state (`setup_source`,
`setup_output`, `setup_running`, `setup_report`, `setup_inspection`,
`setup_online_running`, `setup_online_log`), and the Controls sub-state
(engine, server, CAN input, held key, feedback, error).

Required background machinery (intervals per §4.4): 250ms process-watch
loop (only while running/building), line-reader threads feeding a
500-line-capped log buffer + VUC path observer, 150ms online-pipeline
stream drain, 5ms/100ms BSI loop, 100ms shutdown-signal poll, one-shot
update check / fast probe / QEMU health / setup inspection tasks with
stale-result guards (apply only if the underlying input hasn't changed —
`main.rs:300-303`, `main.rs:326-331`).

The state API must let views render **purely from state** (no filesystem or
process calls in render) — the GPUI code deliberately caches
`setup_inspection` and `qemu_health` for this reason (`main.rs:306-349`).

### 9.3 Cross-package dependencies

- WP1/WP2/WP3 all call into WP4's `runner`/`config`/`setup`/`updater`
  ports — WP4 must publish stable function signatures mirroring
  `runner.rs`/`setup.rs`/`updater.rs` public items (§5) before others
  start.
- WP2's Controls view needs the VUC paths observed from the emu process log
  (WP4's `ManagedProcess` must feed `vuc::Paths::observe` per line,
  `runner.rs:599-607`).
- WP3's Setup view "Use these assets" mutates `config.firmware_dir` and
  triggers WP1's fast-probe refresh — the state API needs a
  `refresh_fast()` action visible to all views.
- Packaging (WP4) changes require the §8.2 Python test updates in the same
  commit.

### 9.4 Parity criteria — what "done" means per view

- **Main**: all display-well variants render correctly for both archs
  (running / building / missing-firmware / setup-required / fast-probe /
  exit-fault / ready / missing-qemu); banner priority order exact (§1.2);
  readiness rail step states exact; option rows lock + dim while
  running/building with the correct lock note; footer message priority exact
  (§1.1); `⌘↩` launches only when ready and stops only when running; logs
  drawer toggles only on Main/Settings, auto-opens on run failure, colors
  lines by severity, copies/opens the right file.
- **Controls**: connection status three-way exact; press-and-hold sends
  Down → (800ms) Held → Short/Release with the same wire bytes as the GPUI
  port (fixture-verified); HOME works in home-only mode; BSI climate state
  changes produce identical CAN frames; CAN loop start/stop, input
  validation (22 chars, hex/:/x), history, and the Escape/Enter focus yield
  all behave per §1.3/§3.
- **Settings**: every row/toggle/segment from §1.4 present with identical
  copy; all changes persist to the same config path in the same JSON schema
  (round-trip test against a GPUI-written config file); Reset defaults
  restores the exact defaults (§4.2).
- **Setup**: source inspection rows, online section, busy states, report
  state (banner copy incl. pluralization, shortened issue paths, generated
  artifacts row), and actions per §1.5; `prepare_assets` output must be
  byte-identical to the GPUI implementation for the reference fixture
  (setup.rs `reference_boot_images_match_local_preparation`); the
  `psa-nac-prepare-assets` CLI passes the same probe/prepare/validate/
  online/online-status probes as today.
- **Core/packaging**: launch argv/env identical for a matrix of configs
  (port the runner.rs argv tests verbatim); process-group kill on window
  close/SIGHUP verified (no orphaned QEMU, gate lock released); config
  round-trip compatible with the Python launcher; `sh
  packaging/macos/build_dmg.sh` and `sh packaging/linux/build_appimage.sh`
  (with `ALLOW_MISSING_QEMU=1` for dry runs) still produce working bundles
  with the Rune binary at the expected path; `python3 -m unittest
  tests.test_native_platform_parity` passes.
- **Global**: `cargo test` in `launcher-rune` passes with all ported test
  modules; the shared VUC fixture passes from both the Rust and Python
  sides; no QEMU is ever started outside `tools/qemu_gate.sh`; honesty
  invariants unchanged (`vehicle_tested=false`, `installable=false`).

---

## 10. AMBIGUITIES & RISKS (found during inventory)

1. **Window height deviation.** GPUI original: 600×640
   (`ui_tokens.rs:112-113`, used at `main.rs:3619-3621`). The Rune
   foundation's `theme.rs` sets `WINDOW_H = 720.0`. Spec says 640; the
   foundation agent should confirm or correct.
2. **Crate version.** Updater and footer use `CARGO_PKG_VERSION`
   (`main.rs:353`, footer in `render`); `launcher-rune/Cargo.toml`
   currently says `0.1.0` while releases are `v0.7.0`+ — the updater would
   compare against the wrong baseline. Decide the version source before WP3.
3. **"Installing" update state may be unreachable in the GUI path.**
   `main.rs:367-396` calls `download_and_install_update` (no progress
   callback), so `UpdateState::Installing` is set only inside
   `download_and_install_update_with_progress` (`updater.rs:465-515`), whose
   callback the GUI discards — the "Installing update…" banner
   (`unified_banner`) likely never renders today. Keep the state for API
   parity or wire the progress callback; decide in WP3.
4. **Native dialogs.** The GPUI launcher uses `rfd` for folder/file pickers
   and the "Rebuild QEMU?" modal (`main.rs:684-732`, `main.rs:783-796`).
   Rune has no equivalent pinned yet; WP1/WP4 must choose a native-dialog
   story (or an in-app picker) — this is the largest UI-framework gap.
5. **Focus model.** The focus policy (§3) relies on GPUI focus handles,
   `track_focus`, and bubble-phase `cx.propagate()`. Rune's focus/keyboard
   model must support: default-focus arming only while idle, the ring on the
   primary, and the CAN-input yield for Escape/Enter. Verify early in WP0.
6. **Mono font inconsistency.** App mono is "SF Mono" (macOS) / "DejaVu Sans
   Mono" (elsewhere) (`main.rs:64-68`), but the Setup online log box
   hardcodes "Menlo" (`main.rs:2225` approx). Preserve or unify — cosmetic,
   but note it so the port is deliberate.
7. **WP2 size.** `bsi.rs` (1349 lines) + `vuc.rs` (859 lines) + the Controls
   view (802 lines) make WP2 the largest package; the protocol modules are
   safety-relevant (CAN frames reach the guest). Consider splitting WP2 into
   "protocol port + tests" and "Controls view" if agent capacity allows.
8. **No CI test step for the launcher.** (§8.3) Parity currently depends on
   agents running `cargo test` manually; recommend adding it.
9. **Config sharing with the Python launcher.** The config file is shared
   with `launcher/config.py`; the Rune port must read GPUI-written configs
   (and vice versa during transition). Schema drift here breaks both apps.
10. **Packaging text-pinned tests.** `tests/test_native_platform_parity.py`
    pins packaging script *text* (not behavior); any packaging edit without
    its test update fails the suite.
11. **Signal handling.** The SIGHUP/SIGINT/SIGTERM → quit → process-group
    kill chain (§5.3) is what prevents orphaned QEMU processes holding gate
    slots. A Rune port that misses any link (signal handler, quit hook,
    Drop) regresses a hard AGENTS.md rule ("leave none running").

---

## 11. REPORT BACK (for the orchestrating thread)

- **Spec path:** `docs/RUNE-PORT-SPEC.md` (this file).
- **Sections:** 0 source map · 1 views (chrome, Main, Controls, Settings,
  Setup, transitions) · 2 actions (31 rows) · 3 keybindings & focus · 4
  state & config (fields, schema, enums, polling intervals) · 5 process
  interface (launch/build/ManagedProcess/setup/updater) · 6 design tokens &
  pure logic · 7 packaging contract · 8 test inventory · 9 porting plan
  (WP0-WP4, shared state, parity criteria) · 10 ambiguities & risks.
- **Ambiguities/risks:** see §10 (11 items; highest-impact: window-height
  deviation, crate version vs updater, native-dialog gap, focus-model
  equivalence, signal-chain completeness).
- **Commit SHA:** recorded in the session report (committed on `dev` after
  `git pull --rebase origin dev`).
