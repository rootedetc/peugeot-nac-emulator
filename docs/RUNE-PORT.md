# Rune Port — PSA NAC Emulator Native Launcher

Foundation crate for the GPUI → Rune rewrite. The GPUI launcher in
`launcher-rs/` stays untouched as reference/fallback until the Rune port
reaches parity.

## Pinned Rune revision

```
fa5b145ac433f7a3b326f16fedc237e2bbf5a47f
```

Pinned because Rune is pre-release and `dev` moves quickly. This rev
(`fix(host): keep macOS window logical size across 1x/2x scale changes`)
builds and renders headlessly on macOS arm64. To bump: update the `rev` in
`launcher-rune/Cargo.toml`, run `cargo build`, re-render the PNGs, and update
this doc.

## Design reference

Four reference screenshots provided by the lead define the target UI language
(a deliberately SIMPLE app — light, quiet, one obvious action per screen):

| # | Path | What it shows |
|---|------|---------------|
| 1 | `/Users/marko/.t3/userdata/attachments/4731a3e8-0084-4e7d-bec5-2ad277306fe3-5efe1071-906e-4234-8418-1a374fc2429d.png` | Play Online server list, light theme: search field + Direct join button, table rows with title+subtitle+right meta, header with title + refresh + close |
| 2 | `/Users/marko/.t3/userdata/attachments/4731a3e8-0084-4e7d-bec5-2ad277306fe3-c8be8b69-bbba-412f-84e5-1c8ae661c06e.png` | Same list + green toast bottom-right ("FasterMP updated / Updated to build 219") |
| 3 | `/Users/marko/.t3/userdata/attachments/4731a3e8-0084-4e7d-bec5-2ad277306fe3-147913d3-fabc-4a67-8cc1-56397af81e7e.png` | Settings panel: General/Controls segmented tabs, checkbox rows with pink accent, Save section, Series S/X segmented control, pink "Set defaults" button, footer hint |
| 4 | `/Users/marko/.t3/userdata/attachments/4731a3e8-0084-4e7d-bec5-2ad277306fe3-ce316d45-2500-427e-bda4-6fbe1786a7bd.png` | App home: icon + bold title + version pill + gear, subtitle line, Online secondary button + big gradient purple-to-pink Play primary button, Mods section with Add mod button and empty state, footer link rows |

### Rules taken from the references

1. **Light theme first.** Near-white background, white surfaces, subtle gray
   fills, hairline dividers, soft shadows. The old dark Bezel palette is kept
   only as an optional variant (`theme::bezel`) — not the default.
2. **One accent color.** Pink/magenta (`#E91E63`) for checkboxes and the single
   accent action. A purple-to-pink gradient (`#9333EA` → `#EC4899`) is reserved
   for the one primary action per screen (e.g. Launch). Everything else is
   quiet and neutral.
3. **Generous whitespace, clear hierarchy.** 24 pt page gutter, 20 pt section
   gaps, one obvious primary action per screen, segmented-control tabs,
   checkbox rows, empty states that invite action, toast-style status
   notifications bottom-right.
4. **System UI font, sentence-case copy.** No decoration that does not serve
   the task.
5. **For this launcher:** Main reads like reference #4 (identity header, one
   big primary Launch button, quiet status rows below). Settings reads like
   reference #3 (segmented tabs, checkbox rows, one accent action).

## Light design tokens (exact hex values)

All colors are sRGB `0xRRGGBB`, entered via `Color::srgb(...)` (Rune `Color`
stores linear sRGB internally — never pass raw `byte/255.0`).

### Palette

| Token | Hex | Role |
|-------|-----|------|
| `BG` | `#FAFAFA` | Window background (near-white) |
| `SURFACE` | `#FFFFFF` | Cards, panels, raised surfaces |
| `SURFACE_SUBTLE` | `#F5F5F7` | Segmented-control track, version pills, inset fills |
| `BORDER` | `#E8E8EA` | Hairline dividers between rows/sections |
| `BORDER_STRONG` | `#D1D1D6` | Control borders (buttons, inputs, checkbox outlines) |
| `INK` | `#1D1D1F` | Primary text (near-black) |
| `INK2` | `#6E6E73` | Secondary text (medium gray) |
| `INK3` | `#8E8E93` | Hints, footer, tertiary text |
| `ACCENT` | `#E91E63` | Pink/magenta: checkboxes, accent action button |
| `ACCENT_HOVER` | `#D81B60` | Accent hover/pressed |
| `ACCENT_INK` | `#FFFFFF` | Text on accent |
| `GRADIENT_FROM` | `#9333EA` | Primary-action gradient start (purple) |
| `GRADIENT_TO` | `#EC4899` | Primary-action gradient end (pink) |
| `SUCCESS_BG` | `#D1E7DD` | Toast/success banner background (light green) |
| `SUCCESS_INK` | `#0F5132` | Toast/success banner text (dark green) |
| `WARNING_BG` | `#FFF3CD` | Warning banner background |
| `WARNING_INK` | `#664D03` | Warning banner text |
| `FAULT` | `#DC3545` | Error/fault text |
| shadow | `rgba(0,0,0,0.08)` | Soft drop shadow for cards and toasts |

### Layout metrics

| Token | Value | Role |
|-------|-------|------|
| `GUTTER` | 24.0 pt | Page gutter (generous whitespace) |
| `SECTION_GAP` | 20.0 pt | Gap between sections |
| `ROW_H` | 48.0 pt | Option row height |
| `R_CARD` | 12.0 pt | Card/panel corner radius |
| `R_BTN` | 8.0 pt | Button corner radius |
| `R_INPUT` | 8.0 pt | Input field corner radius |
| `R_CHECKBOX` | 6.0 pt | Checkbox corner radius |
| `R_TOAST` | 10.0 pt | Toast corner radius |
| `R_PILL` | 999.0 pt | Fully-rounded pill |
| `CARD_PAD` | 20.0 pt | Card inner padding |
| `WINDOW_W` × `WINDOW_H` | 600 × 720 pt | Default window size |
| `MIN_WINDOW_W` × `MIN_WINDOW_H` | 560 × 480 pt | Minimum window size |

### Type scale

| Token | Size | Weight | Role |
|-------|------|--------|------|
| `TEXT_TITLE` | 20.0 | 700 | Page/screen title |
| `TEXT_BODY` | 14.0 | 400 | Body copy |
| `TEXT_ROW` | 14.0 | 600 | Row titles, button labels |
| `TEXT_HINT` | 13.0 | 400 | Hints, subtitles |
| `TEXT_CAPTION` | 12.0 | 400–500 | Captions, footer, version pills |

Font: system UI font (Rune default `Inter` on native; matches the references'
SF Pro look closely enough at these sizes). Sentence-case copy throughout.

### Old token → Rune equivalent mapping (GPUI Bezel → Rune light)

| GPUI `ui_tokens.rs` | Rune `theme.rs` | Notes |
|---|---|---|
| `GRAPHITE` (window bg) | `BG` `#FAFAFA` | Dark → light course correction |
| `BEZEL` (raised controls) | `SURFACE` `#FFFFFF` | |
| `GLASS` (inset well) | `SURFACE_SUBTLE` `#F5F5F7` | |
| `RULE` (hairlines) | `BORDER` `#E8E8EA` | |
| `RULE_HI` (control borders) | `BORDER_STRONG` `#D1D1D6` | |
| `INK` | `INK` `#1D1D1F` | |
| `INK2` | `INK2` `#6E6E73` | |
| `INK3` | `INK3` `#8E8E93` | |
| `BACKLIGHT` (accent) | `ACCENT` `#E91E63` | Blue → pink accent |
| `BACKLIGHT_INK` | `ACCENT_INK` `#FFFFFF` | |
| `GO` | `SUCCESS_INK` `#0F5132` | |
| `AMBER` | `WARNING_INK` `#664D03` | |
| `FAULT` | `FAULT` `#DC3545` | |
| `R_WELL` 12 | `R_CARD` 12.0 | |
| `R_BTN` 7 | `R_BTN` 8.0 | |
| gutter 20 | `GUTTER` 24.0 | More whitespace per references |
| `TEXT_TITLE` 20 | `TEXT_TITLE` 20.0 | |
| `TEXT_BODY` 13 | `TEXT_BODY` 14.0 | Slightly larger per references |
| `TEXT_ROW` 12 | `TEXT_ROW` 14.0 | |
| `TEXT_HINT` 11.5 | `TEXT_HINT` 13.0 | |
| — (new) | `GRADIENT_FROM`/`GRADIENT_TO` | Purple→pink primary action |
| — (new) | `SUCCESS_BG` | Toast background (reference #2) |

The original dark Bezel values are preserved in `theme::bezel` for optional
use.

## Build / run / headless-render commands

```sh
cd launcher-rune

# Debug build + run
cargo build
cargo run

# Release build
cargo build --release

# Headless PNG render (one per view/scene)
cargo run -- --snap /tmp/rune-spike/main.png     --scene main     --size 600x720
cargo run -- --snap /tmp/rune-spike/controls.png --scene controls --size 600x720
cargo run -- --snap /tmp/rune-spike/settings.png --scene settings --size 600x720
cargo run -- --snap /tmp/rune-spike/setup.png    --scene setup    --size 600x720

# Element tree dump (debugging layout)
cargo run -- --tree /tmp/rune-spike/tree.json --scene main
```

**Headless-only flags (2027-01-01 note for reviewers):** `--snap`, `--scene`,
`--size`, `--tree` and the other tooling flags are consumed by the headless
runner only — passing them to a windowed run is a `StartError::Headless`, and
a debug build is required (release builds need the `tooling` feature). They
render the content view only: the native titlebar, traffic lights and window
frame are outside the headless frame. Windowed verification (titlebar safe
area, real traffic lights, resize behavior) therefore needs a real window:
launch the binary, enumerate windows with a PID-filtered CoreGraphics window
list (e.g. a small `swift` script over `CGWindowListCopyWindowInfo`, matching
`kCGWindowOwnerPID` — never grab the frontmost window, concurrent instances
overlap), and capture with `screencapture -l <windowid>`. Use unique
per-agent scratch dirs (isolated `HOME` + `NAC_REPO_ROOT`) so concurrent
sessions never mix configs. Also note that a long release build can link a
binary from sources read before a final edit lands — rebuild before
capturing, and check the binary mtime against the source mtimes.

Headless rendering uses the real renderer and layout engine on a deterministic
virtual clock — no display server needed. Debug builds always include the
headless CLI flags; release builds need `features = ["tooling"]`.

### Verified render output (2026-01-01, pre-integration)

All four PNGs read and confirmed (NOTE: these pre-date the integration pass
— they show the since-removed segmented switcher; see the integration pass
section for the current chrome):

All four PNGs read and confirmed:

- **main.png** — near-white bg, segmented-control switcher (Main active), gradient
  purple-to-pink icon + "PSA NAC Emulator" bold title + "v0.1.0-rune" pill,
  gray subtitle, "Prepare…" secondary + gradient "Launch" primary button,
  white status card with hairline dividers (Status/QEMU slot/Assets rows).
- **settings.png** — segmented switcher (Settings active), "Settings" title +
  General/Controls segmented tabs, white card with "Global settings" +
  "QEMU" sections, pink checkbox rows (checked/unchecked), hairline dividers,
  footer hint + pink "Set defaults" button, soft card shadow.
- **controls.png** — segmented switcher (Controls active), white placeholder
  card with soft shadow, bold "Controls" title, gray "port pending" + status.
- **setup.png** — segmented switcher (Setup active), same placeholder card
  pattern with "Setup" title.

## Module layout and file ownership

```
launcher-rune/
├── Cargo.toml          # Pinned rune rev, standalone crate (no root workspace)
├── .gitignore          # /target
└── src/
    ├── main.rs         # SHARED — foundation-owned. AppSpec, window config,
    │                   #   shared chrome (header/logs/footer, spec §1.1),
    │                   #   keybinding dispatch, scenes.
    ├── theme.rs        # SHARED — foundation-owned. Light design tokens +
    │                   #   optional dark Bezel variant (theme::bezel).
    ├── state.rs        # SHARED — foundation-owned. AppState skeleton,
    │                   #   View enum.
    └── views/
        ├── mod.rs      # Module declarations + ownership docs.
        ├── main.rs     # PORT AGENT A — main view (launch, status, readiness).
        │               #   Also exports `placeholder()` shared helper.
        ├── controls.rs # PORT AGENT B — controls view (QEMU slot, quick buttons).
        ├── settings.rs # PORT AGENT B — settings view (options, checkboxes).
        └── setup.rs    # PORT AGENT C — setup + updater view (Prepare…, updates).
```

**Ownership rules for parallel port agents:**

- `views/main.rs` → port agent A (main view port)
- `views/controls.rs` + `views/settings.rs` → port agent B (controls+settings port)
- `views/setup.rs` → port agent C (setup+updater port)
- `theme.rs`, `state.rs`, `main.rs`, `views/mod.rs` → **shared, foundation-owned.**
  Porters must not edit shared files without noting it in the commit message.

## Component kit evaluation

At the pinned rev, `rune-kit` / `rune-kit-core` provide a full component system
(`Button`, `Switch`, `Checkbox`, `SegmentedControl`, `Select`, `Dialog`,
`Toast`, etc.) with `Kit::from_palette(PaletteSeed { bg, fg, accent })` for
deriving semantic tokens from three seed colors.

**Decision: not adopted yet.** The foundation crate depends on `rune` only and
hand-rolls the few primitives needed (buttons, checkboxes, segmented controls)
directly with `el()`/`row()`/`col()`/`text()`. Rationale:

1. The reference design is intentionally simple — a handful of primitives
   covers the placeholder screens.
2. `Kit::from_palette` derives tokens in OKLab from three seeds; mapping our
   exact hex values (18 palette tokens) through it would lose precision.
   Hand-rolled `Color::srgb(...)` constants are exact.
3. Port agents can evaluate `rune-kit` when building real screens; adding the
   dependency later is a one-line `Cargo.toml` change.

## Packaging findings (`rune bundle` / `rune-cli`)

`rune bundle` (from `rune-cli`) builds deterministic, signed, installable
desktop packages:

| Platform | Outputs | Signing |
|----------|---------|---------|
| macOS | `.app`, `.app.zip`, `.dmg` | `codesign` (hardened runtime + timestamp), `xcrun notarytool` + `stapler`, `hdiutil` |
| Windows | portable dir, `.zip`, `.msix` | `makeappx`, `signtool` |
| Linux | FHS dir, `.tar.gz`, pure-Rust `.deb`, `.AppImage` | `appimagetool` |

- Emits `<stem>.bundle.json` SHA-256 + BLAKE3 receipts.
- Config via `[package.metadata.rune.bundle]` in `Cargo.toml` or `rune.toml`
  `[bundle]`.
- macOS DMG requires a signing identity for distribution; ad-hoc signing works
  for local testing.
- Linux AppImage cross-build from macOS is not supported by `rune bundle` —
  build on a Linux host or CI runner. (Not run; documented only.)
- Install CLI: `cargo install --git https://github.com/anomalyco/rune --rev
  fa5b145ac433f7a3b326f16fedc237e2bbf5a47f rune-cli`

## Known API gaps / risks at this rev

1. **Pre-release API drift.** `dev` is fast-forward-only but APIs change
   between revs. The pin protects us; bumping requires re-verification.
2. **`El` padding methods.** Use `.padding(all)`, `.px(h)`, `.py(v)`, `.pt()`,
   `.pb()`, `.pl()`, `.pr()` — there is no `.p()`. Margins: `.mt()`, `.mb()`,
   `.ml()`, `.mr()`.
3. **`Color` is linear sRGB.** Always use `Color::srgb(0xRRGGBB)` /
   `Color::srgba(0xRRGGBBAA)` — never construct `Color { r, g, b, a }` from
   raw sRGB bytes.
4. **Release builds need `features = ["tooling"]`** for headless `--snap`
   flags. Debug builds include them by default.
5. **`KeyEvent`** has fields `key: Key` and `mods: Mods` (not `name`). Match
   on `Key::Tab`, `Key::Enter`, etc.
6. **No root Cargo workspace.** `launcher-rune/` is standalone like
   `launcher-rs/`. Each crate manages its own `Cargo.lock` and `target/`.
7. **Linker warning on macOS:** `ld: __eh_frame section too large` — harmless,
   affects exception-handling performance only, not correctness.
8. **`rune-kit` not yet evaluated for production use** — see component kit
   evaluation above.

## Stable API — WP0/WP4 contract (published 2026-01-01, commit TBD)

The exact public signatures WP1/WP2/WP3 code against. Source of truth is the
code; this section mirrors it. Owned by the WP0/WP4 agent
(`launcher-rune/src/{main,state,runner,config,architecture,ui_logic}.rs`,
`launcher-rune/Cargo.toml`, this section).

### `runner` (spec §5.1–5.3)

```rust
pub const FW_SUBDIR: &str = "firmware/w4-44.07.33.32";
pub const PATCH_STAMP_FILENAME: &str = ".nac-patches-sha256";

pub enum QemuHealth { Current, MissingPatches(String), Outdated(String) }
pub enum ActionState { Ready, MissingQemu, MissingFirmware, SetupRequired }
pub struct SetupStatus {
    pub qemu_path: Option<PathBuf>, pub qemu_ready: bool,
    pub firmware_path: Option<PathBuf>, pub firmware_ready: bool,
    pub firmware_issues: Vec<String>, pub mode_label: String,
    pub action_state: ActionState, pub action_label: String,
}
/// Projection of WP3's `setup::validate_assets` consumed by the state machine.
pub struct FirmwareValidation { pub ready: bool, pub issues: Vec<String> }

pub fn check_qemu_health(qemu_path: &Path, repo_root: &Path) -> QemuHealth;
pub fn compute_file_sha256(path: &Path) -> Result<String, String>; // WP3 updater should reuse this
pub fn validation_pending(assets: &Path) -> FirmwareValidation;    // placeholder until WP3 lands
pub fn expand_tilde(path: &str) -> PathBuf;
pub fn find_repo_root() -> PathBuf;
pub fn current_env_map() -> HashMap<String, String>;
pub fn detect_qemu_binary(override_: &str, env: &HashMap<String,String>, home: Option<&Path>) -> Option<PathBuf>;
pub fn detect_firmware_dir(config_dir: &str, env: &HashMap<String,String>, repo_root: &Path) -> Option<PathBuf>;
pub fn compute_mode_label(config: &LauncherConfig) -> &'static str;
pub fn detect_setup_status(config: &LauncherConfig, env: &HashMap<String,String>,
                           home: Option<&Path>, repo_root: &Path,
                           validate: &dyn Fn(&Path) -> FirmwareValidation) -> SetupStatus;
pub fn list_guest_hooks(hook_dir: &str) -> Vec<String>;
pub fn build_launch_command(config: &LauncherConfig, base_env: Option<&HashMap<String,String>>)
    -> (Vec<String>, HashMap<String, String>);
pub fn build_qemu_command() -> Vec<String>;
pub fn log_directory() -> Option<PathBuf>;

pub struct ProcessSnapshot {
    pub running: bool, pub exit_code: Option<i32>,
    pub logs: Vec<String>, pub log_error: Option<String>,
    pub vuc: crate::vuc::Paths,
}
pub struct ManagedProcess { /* child, log_path, shared snapshot */ }
impl ManagedProcess {
    pub fn new(log_path: Option<PathBuf>) -> Self;
    pub fn log_path(&self) -> Option<&Path>;
    pub fn vuc_paths(&self) -> crate::vuc::Paths;
    pub fn snapshot(&self) -> ProcessSnapshot;
    pub fn is_running(&mut self) -> bool;
    pub fn spawn(&mut self, argv: &[String], env: &HashMap<String,String>, cwd: &Path) -> Result<(), String>;
    pub fn stop(&mut self);           // process-group SIGTERM; Drop calls stop()
}
```

Deviation from GPUI: `detect_setup_status` takes the firmware validator as a
parameter (WP3's `src/setup.rs` had not landed; avoids duplicating validation
logic). `compute_file_sha256` lives here (ported from `launcher-rs/updater.rs`)
until WP3 lands — WP3 should call this, not grow a second copy.

### `config` (spec §4.2 — schema-identical, same path)

```rust
pub const VALID_MEMORY_OPTIONS: &[&str] = &["1G", "2G", "4G"];
pub const VALID_SNAPSHOT_MODES: &[&str] = &["off", "save", "load"];
pub fn default_config_path() -> PathBuf;                    // ~/.config/psa-nac-emulator/config.json
pub struct LauncherConfig { /* 13 fields, serde(default), kebab-case arch */ }
impl LauncherConfig { pub fn normalized(&self) -> Self; }
pub fn load_config(path: Option<&Path>) -> LauncherConfig;
pub fn save_config(config: &LauncherConfig, path: Option<&Path>) -> io::Result<PathBuf>;
pub fn reset_defaults(path: Option<&Path>) -> LauncherConfig;
```

### `architecture` (spec §4.3)

```rust
pub enum EmulationArch { Native, FastUsermode }   // serde kebab-case
impl EmulationArch {
    pub const LABELS: &'static [&'static str];
    pub fn label(self) -> &'static str;
    pub fn cli(self) -> &'static str;             // "native" | "fast-usermode"
}
pub struct FastProbe { pub ready: bool, /* missing: Vec<String> (private) */ }
impl FastProbe {
    pub fn run(root: &Path, firmware: &str) -> Option<Self>;
    pub fn status(result: Option<&Self>) -> String;
}
```

### `ui_logic` (spec §6.2 — pure, std-only)

```rust
pub fn parse_build_progress(line: &str) -> Option<(u32, u32)>;
pub fn format_elapsed(duration: Duration) -> String;
pub enum LogSeverity { Error, Warn, Success, Normal }
pub fn classify_log_line(line: &str) -> LogSeverity;
pub fn shorten_setup_issue(issue: &str, rootfs_dir: Option<&Path>) -> String;
pub fn shorten_home_path(path: &str, home: Option<&Path>) -> String;
pub fn format_exit_summary(exit_code: Option<i32>) -> String;
pub fn options_lock_note(running: bool, building: bool) -> Option<&'static str>;
```

### `state::AppState` (spec §4.1, §9.2) — the shared state contract

Fields (all `pub` unless noted): `view: View`, `config: LauncherConfig`,
`config_path: PathBuf`, `repo_root: PathBuf`, `emu_proc`/`build_proc:
ManagedProcess`, `logs_open: bool`, `show_build: bool`,
`error_message: Option<String>`, `update_state: UpdateState`,
`update_dismissed: bool`, `pending_relaunch: Option<PathBuf>`,
`fast_probe: Option<FastProbe>`, `probing: bool`,
`qemu_health: Option<QemuHealth>`, `checking_launch: bool`, `was_running`,
`was_building: bool`, `launch_instant: Option<Instant>`,
`primary_focus_key: &'static str` ("primary"), `focus_armed: bool`,
`setup_source`/`setup_output: String`, `setup_running: bool`,
`setup_report: Option<PrepareReport>`,
`setup_inspection: Option<SourceInspection>`, `setup_online_running: bool`,
`setup_online_log: Vec<String>`, `controls: ControlsState`,
`validate_assets: fn(&Path) -> ValidationReport` (WP3 repoints this one field).
Foundation-view compat: `status: String`, `qemu_slot: u8`, `assets_root: String`.

```rust
pub enum View { Main, Controls, Settings, Setup }  // + ALL, name(), next()
pub struct ControlsState {           // mirrors launcher-rs controls.rs::Controls
    pub engine: bsi::BsiEngine, pub server: Option<bsi::Server>,
    pub input: String, pub feedback: Option<String>,
    pub held: Option<vuc::Key>, pub long: bool, pub error: Option<String>,
}
impl ControlsState { pub fn reset_vm(&mut self); }

// WP3-pending mirror types (do not duplicate — see state.rs module doc):
pub struct SemVer { pub major: u64, pub minor: u64, pub patch: u64, pub pre_release: Option<String> }
pub struct ReleaseInfo { pub tag: String, pub version: SemVer, pub html_url: String,
                         pub asset_name: String, pub asset_url: String, pub checksums_url: Option<String> }
pub enum UpdateState { Idle, Checking, Available(ReleaseInfo), UpToDate,
                       Downloading(String), Installing, ReadyToRelaunch, Error(String) }
pub enum SourceKind { Prepared, Extracted, Unknown }
pub struct SourceInspection { pub source: PathBuf, pub kind: SourceKind,
                              pub firmware_root: Option<PathBuf>,
                              pub missing: Vec<String>, pub notes: Vec<String> }
impl SourceInspection { pub fn can_prepare(&self) -> bool; }
pub struct ValidationReport { pub assets: PathBuf, pub ready: bool,
                              pub issues: Vec<String>, pub warnings: Vec<String> }
pub struct PrepareReport { pub output: PathBuf, pub kind: SourceKind,
                           pub validation: ValidationReport, pub manufactured_files: Vec<String> }
pub enum OnlineSetupEvent { Line(String), Finished(Result<i32, String>) }
pub fn run_online_pipeline(program: &Path, args: &[OsString],
                           events: &Sender<OnlineSetupEvent>) -> Result<i32, String>;

impl AppState {
    pub fn new() -> Self;                       // fires startup one-shots
    pub fn set_waker(&mut self, waker: Waker); // from AppSpec::setup; spawns signal watcher
    pub fn wake(&self);
    pub fn persist(&mut self);
    pub fn refresh_status(&mut self);          // recompute cached status off render path
    pub fn status(&self) -> &SetupStatus;      // views read this — no FS in render
    pub fn any_process_running(&self) -> bool;
    pub fn refresh_fast(&mut self);
    pub fn refresh_qemu_health(&mut self);
    pub fn refresh_setup_inspection(&mut self); // WP3 wires inspect_source here
    pub fn start_update_check(&mut self);       // WP3 work fn; GATED by SELF_UPDATE_ENABLED
    pub fn begin_setup_prepare(&mut self);      // #8 async via Latest slot, lands in poll
    pub fn begin_update_install(&mut self, info: ReleaseInfo); // #12 async; gated
    pub fn open_setup(&mut self);
    pub fn use_setup_assets(&mut self);
    pub fn begin_online_stream(&mut self, rx: Receiver<OnlineSetupEvent>);
    pub fn start_emulator(&mut self);
    pub fn launch_checked(&mut self, path: Option<PathBuf>);
    pub fn start_qemu_build(&mut self);
    pub fn shutdown(&mut self);                 // stops both process groups
    pub fn act_launch_stop(&mut self);
    pub fn act_open_settings(&mut self);
    pub fn act_open_controls(&mut self);
    pub fn act_toggle_logs(&mut self);
    pub fn act_back(&mut self);
    pub fn act_recheck(&mut self);
    pub fn can_input_focused(&self, tx: &Tx) -> bool;
    pub fn focus_should_be_armed(&self) -> bool;
}
pub fn poll(s: &mut AppState, t: f64, tx: &mut Tx) -> bool;   // AppSpec::poll
```

Background machinery (all driven from `poll`, spec §4.4): 250 ms process watch
armed only while running/building; 150 ms online-pipeline drain armed only
while the pipeline runs; 5 ms BSI loop poll armed only while the loop server
exists (cross-view since the integration pass); 100 ms shutdown-signal check
plus a watcher thread that wakes the UI only when SIGHUP/SIGINT/SIGTERM
actually arrived (no perpetual frame loop when idle — headless snaps stay
bounded); one-shot update-check / fast-probe / QEMU-health / pre-launch-health
/ setup-inspection / local-prepare / update-install tasks via
`rune::latest::Latest` slots with stale-result guards (firmware dir, QEMU
path, source path compared on landing). `SELF_UPDATE_ENABLED` (state.rs)
gates the update check + install path (see integration pass item 7).

### Shell wiring (`main.rs`)

- Modules: `architecture, bsi, config, runner, state, theme, ui_logic, vuc, views`.
- Crate lint is `#![deny(unsafe_code)]` (downgraded from the foundation's
  `forbid` — WP2 integration decision). Scoped `#[allow(unsafe_code)]` exists
  only on: `mod bsi` (clock-sync libc calls), `runner::ManagedProcess::spawn`
  / `::stop` (process group + PDEATHSIG + killpg), and
  `install_signal_handlers` (libc::signal). Everything else is unsafe-free.
- Window 600x720 (min 560x480), title "PSA NAC Emulator". The shell renders
  the shared chrome around the active view (spec §1.1): header (Main: icon
  tile + title + Controls/Settings buttons; other views: "← Back" + esc hint
  + view title; Controls also gets the connection status dot + text), logs
  drawer (Main and Settings only, `ScrollSpec { stick_bottom: true }`), and
  the footer with the full per-view message priority (spec §1.1 items 1-14).
  The foundation's segmented-control view switcher was REMOVED in the
  integration pass (it duplicated the header buttons and bypassed
  `open_setup`); all view switches route through `AppState` methods, and the
  headless scenes (`main|controls|settings|setup`) use the same methods
  (`act_back` / `act_open_controls` / `act_open_settings` / `open_setup`).
- Keybindings via `AppSpec::on_key`: Cmd/Ctrl-Q quit, K controls, `,` settings,
  L logs, R recheck, Cmd/Ctrl-Return launch/stop, Esc back. Launch/Stop and
  Back yield to the CAN input when it holds focus (`can_input_focused`).
- Shutdown chain: `App::on_close` + `App::on_quit` → `AppState::shutdown()`;
  signals → `SHUTDOWN_REQUESTED` → watcher wakes UI → `poll` → `Tx::quit()` →
  `on_quit`. `ManagedProcess::drop` is a further backstop.
- `Cargo.toml` deps: `rune` (pinned rev, `native-file-dialog` feature enabled
  since the integration pass — activates `Tx::open_folder`/`open_file`),
  `dirs`, `libc` (bsi clock sync + runner process groups + signals), `serde`+
  `serde_json` (config schema; also serves the vuc fixture tests — placed in
  `[dependencies]` because `config.rs` non-test code needs it), `tempfile`
  (atomic log replace). Crate version 0.8.0 (integration pass item 7).
  `.cargo/config.toml` sets `RUST_TEST_THREADS=1` (test isolation, item 8).

### Deviations from the GPUI original (deliberate, documented)

1. `detect_setup_status` takes a validator parameter (WP3 pending) — see above.
2. Readiness status is cached in state (`refresh_status`); views never touch
   the filesystem in render (spec §9.2) — GPUI recomputed `status()` in render.
3. Pre-launch QEMU health failure surfaces an actionable `error_message`
   instead of the rfd "Rebuild QEMU?" modal (no native-dialog story in Rune
   yet, spec §10.4); an unhealthy QEMU is never launched. WP1 replaces this
   with the chosen dialog flow.
4. Focus model: element keys + `Tx::focused()` replace GPUI focus handles;
   `primary_focus_key`/`focus_armed`/`focus_should_be_armed` carry the policy
   state; ring rendering is WP1's view work.
5. The 100 ms signal poll runs as a watcher thread + flag check in `poll`
   rather than a perpetual timer task, so idle apps schedule no frames.
6. `start_update_check` and `refresh_setup_inspection` carried honest
   "module pending (WP3)" placeholders until WP3 landed — no faked results.

### WP3 wiring (landed — Setup + Updater port)

WP3 (`src/setup.rs`, `src/updater.rs`, `src/bin/psa-nac-prepare-assets.rs`,
`src/views/setup.rs`) is in. Shared-file edits made, per the lead's approval:

- `state.rs` — only the three marked integration points: `validate_assets`
  repointed at `setup_validation_projection` (new private fn next to the
  kept `pending_validation` placeholder); `start_update_check` work fn is now
  `crate::updater::check_for_update(env!("CARGO_PKG_VERSION"))`;
  `refresh_setup_inspection` runs `crate::setup::inspect_source` on the
  `Latest` slot with an inline projection onto the currency `SourceInspection`.
- `main.rs` — only `mod setup; mod updater;`.
- `Cargo.toml` — only `crc32fast = "1.5"` + `lzokay-native = "0.2.1"`
  (same versions as launcher-rs; needed by setup.rs boot-image manufacturing).

Type-location decision (state.rs module doc): the currency types stay in
`state.rs`. `updater.rs` uses them directly (its `SemVer` parse/Ord/Display
impls live in updater.rs). `setup.rs` keeps its own launcher-rs report types
because the standalone helper binary compiles it via `#[path]`; `state.rs`
and `views/setup.rs` project its reports onto the currency types at the
boundary.

For WP1: the update-banner actions live at
`views::setup::start_update_install(s, info)` and
`views::setup::relaunch_now(s, tx)` — wire the Main-view banner buttons to
them. **Integration pass update:** both now delegate to
`AppState::begin_update_install` / `begin_setup_prepare` (async via `Latest`
slots, landing in `state::poll`), and the install path is gated off while
`SELF_UPDATE_ENABLED` is false — see the integration pass section below.

## Integration pass (shared-file fixes, 2026-01-01)

Consolidated from the WP1/WP2/WP3 porter reports; owned files were
`src/main.rs`, `src/state.rs`, `Cargo.toml`, this doc. Fixes that strictly
required touching porter-owned files made the minimal edit and are called
out per item.

1. **Shell chrome hoist + switcher removal.** The shell `main.rs` now renders
   the spec §1.1 shared chrome around every view (header with back
   navigation + view title + Controls/Settings buttons on Main + Controls
   status dot; logs drawer on Main/Settings; footer with the full per-view
   message priority incl. items 6-8). The segmented switcher is removed;
   all view switches route through `AppState` methods. *Required view edit:*
   `views/main.rs` lost its duplicated header/logs/footer (now dead code);
   its `view()` returns the body only. Verified by headless renders: one
   header, one footer, no switcher (baseline render showed both).
2. **Setup inspection kick.** Scenes and all UI entries route through
   `AppState::open_setup()`, which kicks `refresh_setup_inspection`. Verified
   by headless render with the real (non-empty) source config: the Source
   check well shows the landed inspection ("Prepared asset folder · ready to
   prepare" + check rows) and the footer shows "Source inspected · prepared"
   — previously stuck on "Inspecting source…".
3. **Native pickers.** `Cargo.toml` enables the rune `native-file-dialog`
   feature (verified present at the pinned rev; without it `Tx::open_folder`
   answers with an honest Err). No code change needed. Interactive picker
   clicks remain a manual verification (headless snaps cannot open dialogs).
   *Remaining gap:* the Settings view's "Choose…" buttons are still inert
   (WP2 deviation — wiring them needs the same picker plumbing WP1/WP3 use).
4. **BSI loop poll placement.** The poll body moved from the Controls view's
   frame sentinel into `AppState::poll_bsi_loop`, driven from `state::poll`
   every 5 ms while the loop server exists — cross-view, wire behavior
   identical. *Required view edits:* `views/controls.rs` lost the sentinel,
   `poll_bsi_loop`, and its frame-guard statics; `connection_status` and a
   new `bsi_endpoint` are now pub for the shell chrome.
5. **Async landing for blocking actions.** New `Latest` slots
   (`latest_setup_prepare`, `latest_update_install`) + `AppState::
   begin_setup_prepare` / `begin_update_install`; results land in
   `state::poll` (prepare report projected onto the currency types at the
   boundary, same pattern as the inspection projection). *Required view
   edit:* `views/setup.rs` `start_setup` / `start_update_install` now
   delegate to the state methods; their synchronous bodies and local
   report projections were removed. Online pipeline (#9) untouched.
6. **Logs drawer stick-to-bottom.** The shell logs drawer scrolls with
   `ScrollSpec { stick_bottom: true }` (WP1 note).
7. **Version/update honesty (decision).** Crate version bumped to **0.8.0**;
   `state::SELF_UPDATE_ENABLED = false` gates BOTH the update check
   (`start_update_check` stays `Idle`) and the install path
   (`begin_update_install` surfaces an honest error) until a Rune release
   artifact exists — the feed is the repo's GitHub releases (v0.7.0 GPUI
   artifacts), so comparing against it or installing from it would be
   dishonest/risky for the Rune build. Check + install code kept intact
   behind the gate. Footer pill now reads v0.8.0 (verified in renders).
8. **Test isolation.** Two layers: (a) `.cargo/config.toml` sets
   `RUST_TEST_THREADS=1` so plain `cargo test` runs single-threaded;
   (b) `state::test_io_lock()` — a poison-tolerant global mutex held by the
   flock-taking tests (vuc.rs inject-queue/HOME tests, views/controls.rs
   send tests) for direct test-binary invocations. Findings from
   investigation: the flock flake persisted even with flock tests
   serialized, because child-spawning tests (runner/updater/setup) fork
   while a queue-file lock is briefly held open (std fds are CLOEXEC so
   children do not inherit them across exec — verified empirically — but
   the fork window remains); and a second, distinct pre-existing flake
   exists: `setup.rs`'s `online_pipeline_command_honors_nac_python_override`
   sets the process-global `NAC_PYTHON` env var while
   `..._builds_expected_invocation` reads it. Single-threaded execution
   fixes both. Verified: 6 consecutive full `cargo test` runs green
   (previously ~2 failures in 11 runs).
9. **This deviations log.**

### Remaining known gaps (post-integration)

- Metric tokens still local in `views/main.rs` (and now the shell chrome in
  `main.rs`) pending the restyle pass; header icon is a flat neutral tile —
  PNG decode (codecs dependency) undecided.
- Running/building/exit-fault wells are code-parity-only (no live QEMU boot
  performed; `vehicle_tested=false`).
- Main view Architecture segmented row runs tight against the right gutter
  at the 560pt minimum width (pre-existing WP1 layout, confirmed identical
  on the pre-integration baseline render; restyle pass should make the
  segments shrinkable).
- Settings "Choose…" pickers inert (see item 3).
- Native picker clicks and the async prepare/install press flows are
  code-verified only; interactive verification is manual.
- Pre-existing dead-code warnings remain (theme bezel variant, foundation
  placeholder fields, `View::ALL/name/next` kept for contract stability).

## Honesty invariants

`vehicle_tested=false`, `installable=false`, `installability_verified=false`.
No QEMU was booted for this foundation work. No firmware/NAND/eMMC/SWL writes.
Headless PNG renders are real Rune renderer output, not mockups.
