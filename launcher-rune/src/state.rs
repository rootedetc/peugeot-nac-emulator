// SPDX-License-Identifier: GPL-3.0-or-later
//! Application state for the Rune launcher port — the shared WP0/WP4 contract.
//!
//! Carries the equivalent of every `NacLauncher` field (spec §4.1, §9.2) plus
//! the background machinery (spec §4.4): the 250 ms process-watch loop, the
//! 150 ms online-pipeline stream drain, the 100 ms shutdown-signal poll, and
//! the one-shot update-check / fast-probe / QEMU-health / setup-inspection
//! tasks with stale-result guards. Views render purely from this state — no
//! filesystem or process calls in render.
//!
//! ## WP3 contract (read before porting `setup.rs` / `updater.rs`)
//!
//! The GPUI originals of four types live in modules WP3 owns and that have not
//! landed in this crate yet. They are mirrored here as the shared currency
//! types, marked below. When WP3 lands `src/setup.rs` / `src/updater.rs`:
//!
//! * repoint `AppState::validate_assets` at a projection of
//!   `crate::setup::validate_assets` (one field, one place);
//! * replace the placeholder work fn in `start_update_check` with
//!   `crate::updater::check_for_update`;
//! * either move the mirrored types into the WP3 modules and re-export them
//!   here, or keep them here and have the WP3 modules use them — pick one and
//!   note it in docs/RUNE-PORT.md. Do not grow a second copy.
//!
//! See docs/RUNE-PORT.md "Stable API" for the full signature list.

use std::collections::HashMap;
use std::net::SocketAddr;
use std::path::{Path, PathBuf};
use std::sync::atomic::Ordering;
use std::sync::mpsc::Receiver;
use std::time::{Duration, Instant};

use rune::latest::Latest;
use rune::{Tx, Waker};

use crate::architecture::{EmulationArch, FastProbe};
use crate::config::{self, LauncherConfig};
use crate::runner::{
    self, ActionState, FirmwareValidation, ManagedProcess, QemuHealth, SetupStatus,
};
use crate::{bsi, theme, vuc};

/// Poll intervals (spec §4.4).
pub const WATCH_INTERVAL: Duration = Duration::from_millis(250);
pub const ONLINE_DRAIN_INTERVAL: Duration = Duration::from_millis(150);
pub const SIGNAL_POLL_INTERVAL: Duration = Duration::from_millis(100);
/// BSI loop poll interval (spec §4.4: 5 ms poll). Driven from [`poll`] so
/// the loop runs cross-view — moved out of the Controls view's poll
/// sentinel (WP2 deviation 1, resolved in the integration pass).
pub const BSI_POLL_INTERVAL: Duration = Duration::from_millis(5);

/// Self-update gate: enabled now that Rune release artifacts ship on GitHub
/// Releases (v0.8.0+). Checks `rootedetc/psa-nac-emulation` releases/latest,
/// verifies SHA256SUMS.txt, and installs/relaunches atomically.
pub const SELF_UPDATE_ENABLED: bool = true;

// ---------------------------------------------------------------------------
// View
// ---------------------------------------------------------------------------

/// Which view is currently shown (spec §1, `ActiveView` in the GPUI original).
#[derive(Clone, Copy, Debug, Default, PartialEq, Eq)]
pub enum View {
    #[default]
    Main,
    Controls,
    Settings,
    Setup,
    /// Unified embedded VM workspace (Task D): live VNC display + BSI
    /// telemetry + quick controls in a 1280×780 window.
    Workspace,
}

impl View {
    // `ALL` / `name` / `next` remain part of the published state contract
    // (docs/RUNE-PORT.md Stable API) for future chrome (e.g. the restyle
    // pass); the integration pass removed the segmented switcher that used
    // them, so they are currently allow(dead_code).
    #[allow(dead_code)]
    pub const ALL: [View; 5] = [
        View::Main,
        View::Controls,
        View::Settings,
        View::Setup,
        View::Workspace,
    ];

    #[allow(dead_code)]
    pub fn name(self) -> &'static str {
        match self {
            View::Main => "Main",
            View::Controls => "Controls",
            View::Settings => "Settings",
            View::Setup => "Setup",
            View::Workspace => "Workspace",
        }
    }

    #[allow(dead_code)]
    pub fn next(self) -> View {
        match self {
            View::Main => View::Controls,
            View::Controls => View::Settings,
            View::Settings => View::Setup,
            View::Setup => View::Workspace,
            View::Workspace => View::Main,
        }
    }
}

// ---------------------------------------------------------------------------
// WP3-pending mirror types (see the module doc — do not duplicate these)
// ---------------------------------------------------------------------------

/// Mirror of `launcher-rs/src/updater.rs::SemVer` (WP3 pending).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SemVer {
    pub major: u64,
    pub minor: u64,
    pub patch: u64,
    pub pre_release: Option<String>,
}

/// Mirror of `launcher-rs/src/updater.rs::ReleaseInfo` (WP3 pending).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ReleaseInfo {
    pub tag: String,
    pub version: SemVer,
    pub html_url: String,
    pub asset_name: String,
    pub asset_url: String,
    pub checksums_url: Option<String>,
}

/// Mirror of `launcher-rs/src/updater.rs::UpdateState` (WP3 pending).
/// The auto-updater state machine (spec §4.3).
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum UpdateState {
    Idle,
    Checking,
    Available(ReleaseInfo),
    UpToDate,
    Downloading(String),
    Installing,
    ReadyToRelaunch,
    Error(String),
}

/// Mirror of `launcher-rs/src/setup.rs::SourceKind` (WP3 pending).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SourceKind {
    Prepared,
    Extracted,
    Unknown,
}

/// Mirror of `launcher-rs/src/setup.rs::SourceInspection` (WP3 pending).
#[derive(Debug, Clone)]
pub struct SourceInspection {
    pub source: PathBuf,
    pub kind: SourceKind,
    pub firmware_root: Option<PathBuf>,
    pub missing: Vec<String>,
    pub notes: Vec<String>,
}

impl SourceInspection {
    pub fn can_prepare(&self) -> bool {
        self.kind != SourceKind::Unknown && self.missing.is_empty()
    }
}

/// Mirror of `launcher-rs/src/setup.rs::ValidationReport` (WP3 pending).
#[derive(Debug, Clone)]
pub struct ValidationReport {
    pub assets: PathBuf,
    pub ready: bool,
    pub issues: Vec<String>,
    pub warnings: Vec<String>,
}

/// Mirror of `launcher-rs/src/setup.rs::PrepareReport` (WP3 pending).
#[derive(Debug, Clone)]
pub struct PrepareReport {
    pub output: PathBuf,
    pub kind: SourceKind,
    pub validation: ValidationReport,
    pub manufactured_files: Vec<String>,
}

/// Placeholder asset validator used until WP3's `setup` module lands: reports
/// the assets as not ready with an explanatory issue. Superseded by
/// [`setup_validation_projection`] once WP3 landed (kept for reference; see
/// docs/RUNE-PORT.md "Stable API" WP3 wiring note).
#[allow(dead_code)]
pub fn pending_validation(assets: &Path) -> ValidationReport {
    let pending = runner::validation_pending(assets);
    ValidationReport {
        assets: assets.to_path_buf(),
        ready: pending.ready,
        issues: pending.issues,
        warnings: Vec::new(),
    }
}

/// WP3 wiring (marked integration point, see the module doc): projection of
/// `crate::setup::validate_assets` onto the shared currency type, repointed
/// into [`AppState::validate_assets`]. `setup.rs` keeps its own report types
/// (it also compiles standalone into the `psa-nac-prepare-assets` helper
/// binary via `#[path]`), so the projection copies the fields across.
fn setup_validation_projection(assets: &Path) -> ValidationReport {
    let report = crate::setup::validate_assets(assets);
    ValidationReport {
        assets: report.assets,
        ready: report.ready,
        issues: report.issues,
        warnings: report.warnings,
    }
}

/// Projection of `crate::setup::PrepareReport` onto the shared currency
/// type — same boundary pattern as [`setup_validation_projection`]
/// (`setup.rs` keeps its own types so the helper binary compiles it
/// standalone). Used where a prepare result lands in [`poll`].
fn project_prepare_report(report: crate::setup::PrepareReport) -> PrepareReport {
    PrepareReport {
        output: report.output,
        kind: match report.kind {
            crate::setup::SourceKind::Prepared => SourceKind::Prepared,
            crate::setup::SourceKind::Extracted => SourceKind::Extracted,
            crate::setup::SourceKind::Unknown => SourceKind::Unknown,
        },
        validation: ValidationReport {
            assets: report.validation.assets,
            ready: report.validation.ready,
            issues: report.validation.issues,
            warnings: report.validation.warnings,
        },
        manufactured_files: report.manufactured_files,
    }
}

// ---------------------------------------------------------------------------
// Controls sub-state (spec §4.1; the Controls *view* is WP2's)
// ---------------------------------------------------------------------------

/// Controls sub-state, mirroring `launcher-rs/src/controls.rs::Controls`.
/// The GPUI `polling` task and focus `sender` handle become Rune-side
/// machinery: the BSI loop is driven from [`poll`] and focus is tracked via
/// [`AppState::can_input_focused`].
#[derive(Default)]
pub struct ControlsState {
    pub engine: bsi::BsiEngine,
    pub server: Option<bsi::Server>,
    /// CAN frame input line ("id:hexdata").
    pub input: String,
    pub feedback: Option<String>,
    /// Currently held key (press-and-hold), if any.
    pub held: Option<vuc::Key>,
    /// Whether the held key passed the 800 ms long-press threshold.
    pub long: bool,
    pub error: Option<String>,
}

impl ControlsState {
    /// Mirror of `Controls::reset_vm` — called on every successful launch.
    pub fn reset_vm(&mut self) {
        self.held = None;
        self.error = None;
        if self.server.is_none() {
            self.engine = bsi::BsiEngine::default();
        }
    }
}

// ---------------------------------------------------------------------------
// Online pipeline stream (spec §2 action #9, §4.4)
// ---------------------------------------------------------------------------

/// One event from the online pipeline subprocess: a merged stdout/stderr line
/// as it is read, or the final result once the process exits.
pub enum OnlineSetupEvent {
    Line(String),
    Finished(Result<i32, String>),
}

/// Run the online official-update pipeline subprocess to completion on the
/// calling thread, streaming merged stdout/stderr lines to `events`.
///
/// Ported from `launcher-rs/src/main.rs::run_online_pipeline`. WP3's
/// `start_online_setup` action spawns this on a background thread and hands
/// the receiving end to [`AppState::begin_online_stream`].
pub fn run_online_pipeline(
    program: &Path,
    args: &[std::ffi::OsString],
    events: &std::sync::mpsc::Sender<OnlineSetupEvent>,
) -> Result<i32, String> {
    use std::io::BufRead;
    let (reader, writer) =
        std::io::pipe().map_err(|e| format!("cannot create output pipe: {e}"))?;
    let mut child = std::process::Command::new(program)
        .args(args)
        .stdin(std::process::Stdio::null())
        .stdout(
            writer
                .try_clone()
                .map_err(|e| format!("cannot clone output pipe: {e}"))?,
        )
        .stderr(writer)
        .spawn()
        .map_err(|e| format!("cannot start pipeline: {e}"))?;
    let mut reader = std::io::BufReader::new(reader);
    let mut bytes = Vec::new();
    loop {
        bytes.clear();
        match reader.read_until(b'\n', &mut bytes) {
            Ok(0) => break,
            Ok(_) => {
                let line = String::from_utf8_lossy(&bytes)
                    .trim_end_matches(['\r', '\n'])
                    .to_owned();
                // Keep draining even if the UI is gone: a full pipe would
                // otherwise block the child forever.
                let _ = events.send(OnlineSetupEvent::Line(line));
            }
            Err(_) => break,
        }
    }
    let status = child.wait().map_err(|e| format!("wait failed: {e}"))?;
    Ok(status.code().unwrap_or(1))
}

// ---------------------------------------------------------------------------
// AppState
// ---------------------------------------------------------------------------

/// Root application state — the shared contract all view porters code against.
///
/// Field order mirrors `NacLauncher` (launcher-rs/src/main.rs:122-179). The
/// trailing block holds the background machinery; views must not read it
/// directly except through the documented accessors.
pub struct AppState {
    /// Placeholder status line still read by the foundation views
    /// (`views/**`); updated from real process state in [`poll`]. Porters
    /// replace these reads with the real fields below.
    pub status: String,
    /// Placeholder: QEMU slot assignment (foundation views only).
    pub qemu_slot: u8,
    /// Placeholder: prepared assets root (foundation views only).
    pub assets_root: String,

    pub view: View,
    pub config: LauncherConfig,
    pub config_path: PathBuf,
    pub repo_root: PathBuf,

    /// Emulator process (log `last-run.log`).
    pub emu_proc: ManagedProcess,
    /// QEMU build process (log `last-build.log`).
    pub build_proc: ManagedProcess,

    /// Logs drawer open state.
    pub logs_open: bool,
    /// Which process the logs drawer shows: true = build, false = emu.
    pub show_build: bool,

    pub error_message: Option<String>,

    pub update_state: UpdateState,
    /// Per-session dismissal of the update-available banner ("Later").
    pub update_dismissed: bool,
    /// Installed update binary path, set when the download finishes.
    pub pending_relaunch: Option<PathBuf>,

    pub fast_probe: Option<FastProbe>,
    pub probing: bool,

    pub qemu_health: Option<QemuHealth>,
    pub checking_launch: bool,

    pub was_running: bool,
    pub was_building: bool,
    /// Set when the emulator launches; drives the running elapsed timer.
    pub launch_instant: Option<Instant>,

    /// Key of the well's primary action (Rune focus model: element keys
    /// replace GPUI focus handles). Default focus target while idle.
    pub primary_focus_key: &'static str,
    /// Whether the default focus for the current idle period was already set.
    pub focus_armed: bool,

    pub setup_source: String,
    pub setup_output: String,
    pub setup_running: bool,
    pub setup_report: Option<PrepareReport>,
    /// Cached `setup::inspect_source` result for the current source path.
    pub setup_inspection: Option<SourceInspection>,
    /// Alternate setup instructions are disclosed on demand.
    pub online_expanded: bool,
    /// True while the online official-update pipeline subprocess is running.
    pub setup_online_running: bool,
    /// Captured stdout/stderr lines from the online pipeline subprocess.
    pub setup_online_log: Vec<String>,

    /// Controls sub-state (engine, BSI loop server, CAN input, held key).
    pub controls: ControlsState,

    /// Live VNC frame handle for the embedded VM workspace (Task D). The
    /// VNC client clones this handle; frames flow without replacing it.
    pub vm_screen: rune::Pixels,
    /// VNC client connected to the embedded QEMU display (Task D).
    pub vnc: Option<crate::vnc::VncClient>,
    /// Workspace logs drawer open state (Task D). Defaults to open so the
    /// live emulator log is visible the moment the workspace appears.
    pub workspace_logs_open: bool,
    /// Pending window resize, applied in [`poll`] via `Tx::resize_window`
    /// (Task D: 1280×780 on workspace entry, theme size on exit).
    pub pending_window_size: Option<(f32, f32)>,
    /// Last automatically applied window size, so auto-sizing only fires
    /// when the view/state target actually changes (never fights user drag).
    last_auto_size: Option<(f32, f32)>,

    /// Cached readiness status — recomputed off the render path (see
    /// [`AppState::refresh_status`]); views read it via [`AppState::status`].
    setup_status: SetupStatus,
    /// Cached validation status for user-supplied CarPlay MFi files.
    pub mfi_status: crate::mfi::MfiStatus,
    pub receiver: crate::receiver::Receiver,
    /// Firmware-asset validator. WP3 wired this to
    /// [`setup_validation_projection`] (a projection of
    /// `crate::setup::validate_assets`) — see docs/RUNE-PORT.md "Stable API".
    pub validate_assets: fn(&Path) -> ValidationReport,

    // --- background machinery ---
    waker: Option<Waker>,
    latest_update: Latest<UpdateState>,
    latest_fast_probe: Latest<Option<FastProbe>>,
    /// Firmware dir the in-flight fast probe was started with (stale guard).
    fast_probe_firmware: String,
    /// Fast-usermode dir the in-flight fast probe was started with (stale guard).
    fast_probe_dir: String,
    latest_qemu_health: Latest<QemuHealth>,
    /// QEMU path the in-flight health check was started with (stale guard).
    qemu_health_path: Option<PathBuf>,
    latest_launch_health: Latest<QemuHealth>,
    /// QEMU path the in-flight pre-launch health check targets.
    launch_health_path: Option<PathBuf>,
    latest_setup_inspection: Latest<Option<SourceInspection>>,
    /// Action #8 local prepare, run on a worker; lands in [`poll`].
    latest_setup_prepare: Latest<Result<crate::setup::PrepareReport, String>>,
    /// Action #12 update install, run on a worker; lands in [`poll`].
    /// Gated by [`SELF_UPDATE_ENABLED`].
    latest_update_install: Latest<Result<PathBuf, String>>,
    online_rx: Option<Receiver<OnlineSetupEvent>>,
    /// Next 250 ms process-watch tick; `Some` only while running/building.
    watch_due: Option<Instant>,
    online_due: Instant,
}

impl AppState {
    /// Mirror of `NacLauncher::new` (launcher-rs/src/main.rs:222-276): load
    /// config, resolve the repo root, seed setup paths, create both managed
    /// processes with their log paths, then fire the one-shot startup tasks
    /// (QEMU health, fast probe, update check).
    pub fn new() -> Self {
        let config_path = config::default_config_path();
        let config = config::load_config(Some(&config_path));
        let mut this = Self::initial(
            config,
            config_path,
            runner::find_repo_root(),
            runner::log_directory(),
        );
        this.refresh_status();
        this.refresh_qemu_health();
        this.refresh_fast();
        this.start_update_check();
        this
    }

    // Construct the view model before scheduling filesystem and process probes.
    fn initial(
        config: LauncherConfig,
        config_path: PathBuf,
        repo_root: PathBuf,
        log_dir: Option<PathBuf>,
    ) -> Self {
        let setup_source = config.firmware_dir.clone();
        let vuc_strict = config.vuc_strict;
        let setup_output = dirs::home_dir()
            .map(|home| home.join("PSA-NAC-Assets").to_string_lossy().into_owned())
            .unwrap_or_default();
        AppState {
            status: "stopped".into(),
            qemu_slot: 0,
            assets_root: String::new(),
            view: View::Main,
            config,
            config_path,
            repo_root,
            emu_proc: ManagedProcess::new(log_dir.as_ref().map(|dir| dir.join("last-run.log"))),
            build_proc: ManagedProcess::new(log_dir.as_ref().map(|dir| dir.join("last-build.log"))),
            logs_open: false,
            show_build: false,
            error_message: None,
            update_state: UpdateState::Idle,
            update_dismissed: false,
            pending_relaunch: None,
            fast_probe: None,
            probing: false,
            qemu_health: None,
            checking_launch: false,
            was_running: false,
            was_building: false,
            launch_instant: None,
            primary_focus_key: "primary",
            focus_armed: false,
            setup_source,
            setup_output,
            setup_running: false,
            setup_report: None,
            setup_inspection: None,
            online_expanded: false,
            setup_online_running: false,
            setup_online_log: Vec::new(),
            controls: {
                let mut c = ControlsState::default();
                c.engine.vuc_strict = vuc_strict;
                c
            },
            vm_screen: rune::Pixels::new(),
            vnc: None,
            workspace_logs_open: true,
            pending_window_size: None,
            last_auto_size: None,
            setup_status: SetupStatus {
                qemu_path: None,
                qemu_ready: false,
                firmware_path: None,
                firmware_ready: false,
                firmware_issues: Vec::new(),
                mode_label: String::new(),
                action_state: ActionState::SetupRequired,
                action_label: String::new(),
            },
            mfi_status: crate::mfi::MfiStatus::NotConfigured,
            receiver: Default::default(),
            validate_assets: setup_validation_projection,
            waker: None,
            latest_update: Latest::default(),
            latest_fast_probe: Latest::default(),
            fast_probe_firmware: String::new(),
            fast_probe_dir: String::new(),
            latest_qemu_health: Latest::default(),
            qemu_health_path: None,
            latest_launch_health: Latest::default(),
            launch_health_path: None,
            latest_setup_inspection: Latest::default(),
            latest_setup_prepare: Latest::default(),
            latest_update_install: Latest::default(),
            online_rx: None,
            watch_due: None,
            online_due: Instant::now(),
        }
    }

    /// Attach the UI waker (from `AppSpec::setup`) to every one-shot task
    /// slot and spawn the 100 ms shutdown-signal watcher thread. The watcher
    /// only wakes the UI when SIGHUP/SIGINT/SIGTERM actually arrived, so an
    /// idle app keeps no perpetual frame loop (spec §4.4, §5.3).
    pub fn set_waker(&mut self, waker: Waker) {
        self.latest_update.set_waker(waker.clone());
        self.latest_fast_probe.set_waker(waker.clone());
        self.latest_qemu_health.set_waker(waker.clone());
        self.latest_launch_health.set_waker(waker.clone());
        self.latest_setup_inspection.set_waker(waker.clone());
        self.latest_setup_prepare.set_waker(waker.clone());
        self.latest_update_install.set_waker(waker.clone());
        self.waker = Some(waker.clone());
        std::thread::spawn(move || loop {
            std::thread::sleep(SIGNAL_POLL_INTERVAL);
            if crate::SHUTDOWN_REQUESTED.load(Ordering::SeqCst) {
                waker();
                break;
            }
        });
    }

    /// Wake the UI from a background thread (online pipeline, one-shot tasks
    /// that do not use a `Latest` slot).
    pub fn wake(&self) {
        if let Some(waker) = &self.waker {
            waker();
        }
    }

    // ------------------------------------------------------------------
    // Config persistence (spec §2 "persist", §4.2)
    // ------------------------------------------------------------------

    /// Normalize config + atomic save; failure sets `error_message`.
    pub fn persist(&mut self) {
        self.config = self.config.normalized();
        if let Err(err) = config::save_config(&self.config, Some(&self.config_path)) {
            self.error_message = Some(format!("Failed to save config: {err}"));
        }
        self.refresh_status();
    }

    // ------------------------------------------------------------------
    // Readiness status (cached; render never touches the filesystem)
    // ------------------------------------------------------------------

    /// Recompute the cached readiness status off the render path. Called at
    /// startup, after `persist`, on process-watch ticks, and when one-shot
    /// task results land.
    pub fn refresh_status(&mut self) {
        let env_map = runner::current_env_map();
        let home = dirs::home_dir();
        let validate = self.validate_assets;
        let project = move |path: &Path| {
            let report = validate(path);
            FirmwareValidation {
                ready: report.ready,
                issues: report.issues,
            }
        };
        self.setup_status = runner::detect_setup_status(
            &self.config,
            &env_map,
            home.as_deref(),
            &self.repo_root,
            &project,
        );
        self.assets_root = self
            .setup_status
            .firmware_path
            .as_ref()
            .map(|p| p.to_string_lossy().into_owned())
            .unwrap_or_default();
        self.mfi_status = crate::mfi::validate_mfi_paths(
            &self.config.mfi_cert_path,
            &self.config.mfi_key_path,
        );
    }

    /// The cached readiness status. Views render from this — no filesystem
    /// or process calls in render (spec §9.2).
    pub fn status(&self) -> &SetupStatus {
        &self.setup_status
    }

    /// True while the emulator or the QEMU build is running (snapshot-based;
    /// does not reap — safe from render).
    pub fn any_process_running(&self) -> bool {
        self.emu_proc.snapshot().running || self.build_proc.snapshot().running
    }

    // ------------------------------------------------------------------
    // Embedded VM workspace / VNC (Task D)
    // ------------------------------------------------------------------

    /// True when the embedded VNC client is connected and receiving frames.
    pub fn vnc_connected(&self) -> bool {
        self.vnc.as_ref().is_some_and(|c| c.is_connected())
    }

    /// Current VNC framebuffer size `(width, height)`. Returns the connected
    /// client's frame size when both dimensions are non-zero, else the
    /// native NAC panel size `(1920, 720)`.
    pub fn vnc_frame_size(&self) -> (u16, u16) {
        if let Some(c) = &self.vnc {
            let (w, h) = c.frame_size();
            if w > 0 && h > 0 {
                return (w, h);
            }
        }
        (1920, 720)
    }

    /// Forward a pointer event to the VNC server. `down` maps to button
    /// bit 0 (left); the release is always sent even if a degenerate
    /// coordinate mapping was skipped by the caller.
    pub fn vnc_pointer(&mut self, x: u16, y: u16, down: bool) {
        if let Some(c) = &self.vnc {
            c.send_pointer(x, y, if down { 1 } else { 0 });
        }
    }

    // ------------------------------------------------------------------
    // One-shot background tasks with stale-result guards (spec §9.2)
    // ------------------------------------------------------------------

    /// Mirror of `refresh_fast` (main.rs:278-304). The result is applied only
    /// if neither the firmware dir nor the fast-usermode dir changed
    /// mid-flight; otherwise the probe re-runs (stale-result guard,
    /// main.rs:300-303).
    pub fn refresh_fast(&mut self) {
        if self.probing {
            return;
        }
        self.probing = true;
        let firmware = self.config.firmware_dir.clone();
        self.fast_probe_firmware = firmware.clone();
        let fast_dir = self.config.fast_usermode_dir.clone();
        self.fast_probe_dir = fast_dir.clone();
        let root = self.repo_root.clone();
        self.latest_fast_probe.request(
            (root, firmware, fast_dir),
            move |(root, firmware, fast_dir)| FastProbe::run(&root, &firmware, &fast_dir),
        );
    }

    /// Mirror of `refresh_qemu_health` (main.rs:329-349). When no QEMU binary
    /// is detected the health clears synchronously; otherwise the check runs
    /// on a worker and lands through the `Latest` slot.
    pub fn refresh_qemu_health(&mut self) {
        let env_map = runner::current_env_map();
        let home = dirs::home_dir();
        let qemu_path = runner::detect_qemu_binary(&self.config.qemu_bin, &env_map, home.as_deref());
        let Some(qemu_path) = qemu_path else {
            self.qemu_health = None;
            self.qemu_health_path = None;
            return;
        };
        self.qemu_health_path = Some(qemu_path.clone());
        let repo_root = self.repo_root.clone();
        self.latest_qemu_health
            .request(qemu_path, move |path| runner::check_qemu_health(&path, &repo_root));
    }

    /// Mirror of `refresh_setup_inspection` (main.rs:306-328): re-inspect the
    /// setup source on a worker and cache the result so render never touches
    /// the filesystem. The result is applied only if the source path has not
    /// changed meanwhile (stale-result guard, main.rs:326-331).
    ///
    /// WP3 wiring (marked integration point): the work fn runs
    /// `crate::setup::inspect_source` and projects its report onto the shared
    /// `SourceInspection` currency type (`setup.rs` keeps its own types so the
    /// helper binary compiles it standalone).
    pub fn refresh_setup_inspection(&mut self) {
        let source = runner::expand_tilde(self.setup_source.trim());
        if source.as_os_str().is_empty() {
            self.setup_inspection = None;
            return;
        }
        self.latest_setup_inspection.request(source, |source| {
            let inspection = crate::setup::inspect_source(&source);
            Some(SourceInspection {
                source: inspection.source,
                kind: match inspection.kind {
                    crate::setup::SourceKind::Prepared => SourceKind::Prepared,
                    crate::setup::SourceKind::Extracted => SourceKind::Extracted,
                    crate::setup::SourceKind::Unknown => SourceKind::Unknown,
                },
                firmware_root: inspection.firmware_root,
                missing: inspection.missing,
                notes: inspection.notes,
            })
        });
    }

    /// Mirror of `start_update_check` (main.rs:351-365).
    ///
    /// WP3 wiring (marked integration point): the work fn is
    /// `crate::updater::check_for_update` against this crate's
    /// `CARGO_PKG_VERSION` (which runs the curl check on a worker thread).
    ///
    /// Integration gate: disabled while [`SELF_UPDATE_ENABLED`] is false —
    /// the state stays `Idle` rather than claiming "Up to date" against a
    /// release feed this build is not distributed through.
    pub fn start_update_check(&mut self) {
        if !SELF_UPDATE_ENABLED {
            self.update_state = UpdateState::Idle;
            return;
        }
        self.update_state = UpdateState::Checking;
        let current = env!("CARGO_PKG_VERSION").to_string();
        self.latest_update
            .request(current, |current| crate::updater::check_for_update(&current));
    }

    /// Action #8 "Prepare assets" / "Prepare again" — async mirror of GPUI
    /// `start_setup` (main.rs:488-530). The minutes-long prepare runs on a
    /// worker through the `Latest` slot and lands in [`poll`], so press
    /// handlers never block the UI (integration fix; was synchronous in
    /// views/setup.rs). Guards and copy are identical to the GPUI original.
    pub fn begin_setup_prepare(&mut self) {
        if self.setup_running || self.any_process_running() {
            return;
        }
        if self.setup_source.trim().is_empty() || self.setup_output.trim().is_empty() {
            self.error_message =
                Some("Choose both an authorized source folder and a new output folder.".into());
            return;
        }
        let source = runner::expand_tilde(self.setup_source.trim());
        let output = runner::expand_tilde(self.setup_output.trim());
        let runtime = self.repo_root.clone();
        self.setup_running = true;
        self.setup_report = None;
        self.error_message = None;
        self.latest_setup_prepare
            .request((source, output, runtime), move |(source, output, runtime)| {
                crate::setup::prepare_assets(&source, &output, Some(&runtime), false)
            });
    }

    /// Action #12 update banner "Download & install" — async mirror of GPUI
    /// `start_update_install` (main.rs:367-396): the download+install runs on
    /// a worker and lands in [`poll`] (integration fix; was synchronous).
    ///
    /// Integration gate: while [`SELF_UPDATE_ENABLED`] is false the press
    /// surfaces an honest error instead of installing a GPUI release
    /// artifact over this Rune build.
    pub fn begin_update_install(&mut self, info: ReleaseInfo) {
        if !SELF_UPDATE_ENABLED {
            self.error_message = Some(
                "Self-update is disabled in this build (no Rune release artifact exists \
                 yet). Releases are linked from the footer."
                    .into(),
            );
            return;
        }
        self.update_state = UpdateState::Downloading(info.tag.clone());
        self.pending_relaunch = None;
        self.error_message = None;
        self.latest_update_install
            .request(info, move |info| crate::updater::download_and_install_update(&info));
    }

    // ------------------------------------------------------------------
    // Setup view state (spec §1.5, §1.6)
    // ------------------------------------------------------------------

    /// Mirror of `open_setup` (main.rs:477-486).
    pub fn open_setup(&mut self) {
        self.logs_open = false;
        self.view = View::Setup;
        self.online_expanded = true;
        if self.setup_source.trim().is_empty() {
            self.setup_source = self.config.firmware_dir.clone();
        }
        self.setup_report = None;
        self.error_message = None;
        self.refresh_setup_inspection();
    }

    /// Mirror of `use_setup_assets` (main.rs:643-657): adopt the prepared
    /// output as the firmware dir and return to Main.
    pub fn use_setup_assets(&mut self) {
        let Some(report) = &self.setup_report else {
            return;
        };
        if !report.validation.ready {
            return;
        }
        self.config.firmware_dir = report.output.to_string_lossy().into_owned();
        self.persist();
        self.view = View::Main;
        self.setup_report = None;
        self.refresh_fast();
    }

    /// Hand the receiving end of an online-pipeline event stream to the
    /// state; [`poll`] drains it every 150 ms while `setup_online_running`.
    /// WP3's `start_online_setup` spawns [`run_online_pipeline`] on a worker
    /// thread and calls this with the channel's receiving end.
    pub fn begin_online_stream(&mut self, rx: Receiver<OnlineSetupEvent>) {
        self.online_rx = Some(rx);
        self.setup_online_running = true;
        self.online_due = Instant::now();
    }

    /// Drain pending online-pipeline events (called from [`poll`] on the
    /// 150 ms tick). Mirror of the GPUI `start_online_setup` stream loop.
    fn drain_online_events(&mut self) {
        let Some(rx) = self.online_rx.take() else {
            self.setup_online_running = false;
            return;
        };
        loop {
            match rx.try_recv() {
                Ok(OnlineSetupEvent::Line(line)) => self.setup_online_log.push(line),
                Ok(OnlineSetupEvent::Finished(result)) => {
                    self.setup_online_running = false;
                    match result {
                        Ok(0) => {
                            self.setup_online_log
                                .push("Pipeline complete. Validating output...".into());
                            let output = runner::expand_tilde(self.setup_output.trim());
                            let report = (self.validate_assets)(&output);
                            self.setup_report = Some(PrepareReport {
                                output,
                                kind: SourceKind::Prepared,
                                validation: report,
                                manufactured_files: Vec::new(),
                            });
                        }
                        Ok(code) => {
                            self.error_message = Some(format!(
                                "Online pipeline exited with code {code}. See the log above."
                            ));
                        }
                        Err(error) => self.error_message = Some(error),
                    }
                    self.refresh_status();
                    return;
                }
                Err(std::sync::mpsc::TryRecvError::Empty) => {
                    self.online_rx = Some(rx);
                    return;
                }
                Err(std::sync::mpsc::TryRecvError::Disconnected) => {
                    self.setup_online_running = false;
                    return;
                }
            }
        }
    }

    // ------------------------------------------------------------------
    // Launch / build / shutdown (spec §2 actions #1-4, §5.1-5.3)
    // ------------------------------------------------------------------

    /// Mirror of `start_emulator` (main.rs:755-800). Fast path is complete.
    /// Native path runs the pre-launch health check on a worker; on `Current`
    /// it launches. On `Outdated`/`MissingPatches` the GPUI original shows an
    /// rfd modal offering "Rebuild QEMU" — Rune has no native-dialog story yet
    /// (spec §10.4), so the state instead surfaces an actionable error and
    /// never launches an unhealthy QEMU. WP1 replaces this with the chosen
    /// dialog flow.
    pub fn start_emulator(&mut self) {
        self.error_message = None;
        if self.checking_launch {
            return;
        }
        if self.config.arch == EmulationArch::FastUsermode {
            if !self.probing && self.fast_probe.as_ref().is_some_and(|p| p.ready) {
                self.launch_checked(None);
            } else {
                self.refresh_fast();
            }
            return;
        }
        let Some(path) = self.status().qemu_path.clone() else {
            return;
        };
        self.checking_launch = true;
        self.launch_health_path = Some(path.clone());
        let root = self.repo_root.clone();
        self.latest_launch_health.request(path, move |path| {
            runner::check_qemu_health(&path, &root)
        });
    }

    /// Apply a landed pre-launch health check (called from [`poll`]).
    fn apply_launch_health(&mut self, health: QemuHealth) {
        self.checking_launch = false;
        let Some(path) = self.launch_health_path.take() else {
            return;
        };
        if self.config.arch != EmulationArch::Native
            || self.emu_proc.snapshot().running
            || self.build_proc.snapshot().running
        {
            return;
        }
        self.qemu_health = Some(health.clone());
        match health {
            QemuHealth::Current => self.launch_checked(Some(path)),
            QemuHealth::Outdated(reason) | QemuHealth::MissingPatches(reason) => {
                self.error_message = Some(format!(
                    "Check QEMU before launch ({reason}). Rebuild the patched QEMU \
                     (tools/build_qemu_native.sh) and launch again."
                ));
            }
        }
    }

    /// Mirror of `launch_checked` (main.rs:802-820). Task D: for both Native
    /// and FastUsermode arches, try the embedded VNC workspace path first —
    /// pick a free loopback port, build the headless + VNC launch command,
    /// spawn it, connect the VNC client, and switch to the Workspace view at
    /// 1280×780. Falls back to the normal (windowed) launch when no port is
    /// free or the embedded command cannot be built.
    pub fn launch_checked(&mut self, path: Option<PathBuf>) {
        if let Some(port) = runner::pick_vnc_port() {
            let env_map = runner::current_env_map();
            let env_pairs: Vec<(&str, &str)> = env_map
                .iter()
                .map(|(k, v)| (k.as_str(), v.as_str()))
                .collect();
            if let Ok(cmd) =
                runner::build_embedded_launch_command(&self.config, port, &env_pairs)
            {
                // Extract argv/env/cwd from the built Command so it can
                // go through ManagedProcess::spawn (which owns the
                // process-group + log-drain machinery).
                let mut argv: Vec<String> = Vec::new();
                argv.push(cmd.get_program().to_string_lossy().into_owned());
                argv.extend(
                    cmd.get_args()
                        .map(|a| a.to_string_lossy().into_owned()),
                );
                let mut env: HashMap<String, String> = cmd
                    .get_envs()
                    .filter_map(|(k, v)| {
                        v.map(|v| {
                            (
                                k.to_string_lossy().into_owned(),
                                v.to_string_lossy().into_owned(),
                            )
                        })
                    })
                    .collect();
                let cwd = cmd
                    .get_current_dir()
                    .map(|p| p.to_path_buf())
                    .unwrap_or_else(|| self.repo_root.clone());
                if let Some(path) = &path {
                    for key in ["NAC_QEMU", "NAC_VUC_QEMU"] {
                        env.insert(key.into(), path.to_string_lossy().into_owned());
                    }
                }
                if let Err(err) = self.emu_proc.spawn(&argv, &env, &cwd) {
                    self.error_message = Some(err);
                } else {
                    if let Some(waker) = self.waker.clone() {
                        self.vnc = Some(crate::vnc::VncClient::connect(
                            SocketAddr::from(([127, 0, 0, 1], port)),
                            self.vm_screen.clone(),
                            waker,
                        ));
                    }
                    self.controls.reset_vm();
                    self.controls.engine.vuc_strict = self.config.vuc_strict;
                    self.show_build = false;
                    self.workspace_logs_open = true;
                    self.launch_instant = Some(Instant::now());
                    self.was_running = true;
                    self.watch_due = Some(Instant::now());
                    self.view = View::Workspace;
                    self.pending_window_size = Some((1280.0, 780.0));
                }
                self.refresh_status();
                return;
            }
        }

        let (argv, mut env) = runner::build_launch_command(&self.config, None);
        if let Some(path) = path {
            for key in ["NAC_QEMU", "NAC_VUC_QEMU"] {
                env.insert(key.into(), path.to_string_lossy().into_owned());
            }
        }
        if let Err(err) = self.emu_proc.spawn(&argv, &env, &self.repo_root) {
            self.error_message = Some(err);
        } else {
            self.controls.reset_vm();
            self.controls.engine.vuc_strict = self.config.vuc_strict;
            self.show_build = false;
            self.launch_instant = Some(Instant::now());
            self.was_running = true;
            self.watch_due = Some(Instant::now());
        }
        self.refresh_status();
    }

    /// Mirror of `start_qemu_build` (main.rs:822-844).
    pub fn start_qemu_build(&mut self) {
        self.error_message = None;
        if self.emu_proc.snapshot().running || self.build_proc.snapshot().running {
            return;
        }
        let argv = runner::build_qemu_command();
        let mut env = runner::current_env_map();
        if let Some(home) = dirs::home_dir() {
            env.insert(
                "QEMU_DEST".into(),
                home.join("nac-qemu-native").to_string_lossy().into_owned(),
            );
        }
        if let Err(err) = self.build_proc.spawn(&argv, &env, &self.repo_root) {
            self.error_message = Some(err);
        } else {
            self.show_build = true;
            self.was_building = true;
            self.watch_due = Some(Instant::now());
        }
        self.refresh_status();
    }

    /// Mirror of `shutdown` (main.rs:846-851): stop both process groups.
    /// Wired to window close, app quit, and the signal chain in `main.rs` —
    /// safety-critical: an orphaned QEMU would hold the gate slot lock.
    /// Task D: also stops the VNC client and, when leaving the Workspace
    /// view, restores the main window size.
    pub fn shutdown(&mut self) {
        self.watch_due = None;
        self.launch_instant = None;
        if let Some(mut c) = self.vnc.take() {
            c.stop();
        }
        if self.view == View::Workspace {
            self.view = View::Main;
            self.pending_window_size = Some((theme::WINDOW_W, theme::WINDOW_H));
        }
        self.emu_proc.stop();
        self.build_proc.stop();
    }

    // ------------------------------------------------------------------
    // Keyboard action handlers (spec §3)
    // ------------------------------------------------------------------

    /// ⌘↩: stop only while the emulator is running; launch only when ready.
    /// Never cancels a build and never triggers setup from the keyboard.
    pub fn act_launch_stop(&mut self) {
        if self.emu_proc.snapshot().running {
            self.shutdown();
            return;
        }
        if self.build_proc.snapshot().running || self.view != View::Main {
            return;
        }
        let status = self.status().clone();
        let fast = self.config.arch == EmulationArch::FastUsermode;
        let ready = if fast {
            status.firmware_ready
                && !self.probing
                && self.fast_probe.as_ref().is_some_and(|p| p.ready)
        } else {
            status.action_state == ActionState::Ready
        };
        if ready {
            self.start_emulator();
        }
    }

    pub fn act_open_settings(&mut self) {
        self.logs_open = false;
        self.view = View::Settings;
    }

    pub fn act_open_controls(&mut self) {
        self.logs_open = false;
        self.view = View::Controls;
    }

    /// ⌘L toggles the logs drawer only where it renders (Main and Settings),
    /// so the shortcut is never an invisible state change (spec §2 #17).
    pub fn act_toggle_logs(&mut self) {
        if !matches!(self.view, View::Main | View::Settings) {
            return;
        }
        self.logs_open = !self.logs_open;
    }

    pub fn act_back(&mut self) {
        self.logs_open = false;
        if self.view == View::Workspace {
            // Task D: back from Workspace is only safe when the emulator is
            // not running — otherwise stay put (Stop is the way out).
            if !self.emu_proc.snapshot().running {
                self.view = View::Main;
                self.pending_window_size = Some((theme::WINDOW_W, theme::WINDOW_H));
            }
            return;
        }
        if self.view != View::Main {
            self.view = View::Main;
        }
    }

    pub fn act_recheck(&mut self) {
        self.refresh_fast();
        self.refresh_qemu_health();
    }

    /// Only the CAN editor owns Escape and Enter. Other keys are focusable too.
    pub fn can_input_focused(&self, tx: &Tx) -> bool {
        self.view == View::Controls && tx.focused().is_some_and(|key| key == "can-input")
    }

    /// Focus policy (spec §3): the primary action carries default focus only
    /// while idle — never while running/building/preparing, so Enter can
    /// never trigger Stop or Cancel.
    pub fn focus_should_be_armed(&self) -> bool {
        matches!(self.view, View::Main | View::Setup)
            && !self.any_process_running()
            && !self.setup_running
            && !self.setup_online_running
    }

    /// Exact target window size for the current view and state, measured via
    /// Rune's headless `Runtime` (`scroll_max_f64("workspace") == Some((0, 0))`)
    /// plus ~12pt breathing room. Main-view heights are measured with the
    /// 48pt `titlebar_strip` rendered — the same strip the macOS host renders
    /// (host `titlebar_inset` > 0 in windowed mode, full-size content view) —
    /// so the measured minimum fitting height is the window height itself and
    /// no separate titlebar inset is added. Each Main target also sits inside
    /// the layout regime it was measured in: the view renders compact below
    /// 660pt and reveals the file-row hints from 710pt, which changes the
    /// content height at both boundaries. Tool views keep the macOS
    /// `header-top` inset (+26pt).
    pub fn target_window_size(&self) -> (f32, f32) {
        const MAC_TOOL_INSET: f32 = if cfg!(target_os = "macos") { 26.0 } else { 0.0 };

        if self.view == View::Workspace {
            return (1280.0, 780.0);
        }
        if self.logs_open {
            return (theme::WINDOW_W, 680.0);
        }
        let h = match self.view {
            View::Workspace => 780.0,
            View::Main => {
                let fast = self.config.arch == EmulationArch::FastUsermode;
                let running = self.emu_proc.snapshot().running;
                let building = self.build_proc.snapshot().running;
                let emu_failed = self
                    .emu_proc
                    .snapshot()
                    .exit_code
                    .is_some_and(|code| code != 0);
                let health_bad = !fast
                    && matches!(
                        self.qemu_health,
                        Some(QemuHealth::Outdated(_) | QemuHealth::MissingPatches(_))
                    );
                // views::main::unified_banner renders a banner for
                // error_message, or for bad QEMU health while idle on a ready
                // native setup. Banner space is sized at the measured 81.25pt
                // QEMU-health banner, which also covers the 63.25pt
                // error-message banner; banner states use the roomy regime
                // (file-row hints visible), matching the full-files-section
                // design. Longer free-form error text can still scroll.
                let banner = self.error_message.is_some()
                    || (health_bad && !running && !building && self.setup_status.firmware_ready);
                // Branch order mirrors views::main::session's hero priority.
                // Every value = exact measured minimum fitting height + 12pt.
                if running {
                    if banner { 766.75 } else { 685.5 } // measured 754.75 / 673.5
                } else if building {
                    if banner { 822.5 } else { 741.25 } // measured 810.5 / 729.25
                } else if !self.setup_status.firmware_ready {
                    // Compact is forced (!firmware_ready), so content height is
                    // regime-independent. Empty hides the Assets row; the
                    // warning state (folder configured but invalid) shows it.
                    let empty =
                        crate::views::main::assets_unconfigured(self, &self.setup_status);
                    match (empty, banner) {
                        (true, false) => 624.5,   // measured 612.5
                        (true, true) => 705.75,   // measured 693.75
                        (false, false) => 661.5,  // measured 649.5
                        (false, true) => 742.75,  // measured 730.75
                    }
                } else if fast
                    && (self.probing || !self.fast_probe.as_ref().is_some_and(|p| p.ready))
                {
                    // Fast prerequisite hero; compact is forced (fast without
                    // a ready probe), so content height is regime-independent.
                    if banner { 686.5 } else { 605.25 } // measured 674.5 / 593.25
                } else if fast || self.setup_status.action_state == ActionState::Ready {
                    if emu_failed {
                        // "Emulator exited with code N" hero. Without a banner
                        // the compact regime cannot hold 12pt of slack without
                        // crossing 660pt, so this uses the 660–710pt regime.
                        if banner { 818.75 } else { 673.5 } // measured 806.75 / 661.5
                    } else if banner {
                        771.5 // measured 759.5 (roomy regime, hints visible)
                    } else {
                        614.25 // measured 602.25 (compact regime)
                    }
                } else {
                    // Native MissingQemu: "Build patched QEMU" hero.
                    if banner { 836.75 } else { 691.5 } // measured 824.75 / 679.5
                }
            }
            View::Setup => {
                let base = if self.setup_report.is_some() {
                    542.0 // measured 527 + 15px breathing room
                } else if !self.online_expanded {
                    496.0 // measured 482 + 14px breathing room
                } else if !self.setup_online_log.is_empty() {
                    572.0 // progress bar + 5-line 112px log box (+ button if stopped)
                } else if self.setup_online_running {
                    540.0 // progress bar + active card
                } else {
                    382.0 // measured 367 + 15px breathing room
                };
                base + MAC_TOOL_INSET + if self.error_message.is_some() { 54.0 } else { 0.0 }
            }
            View::Controls => {
                let base = if self.controls.server.is_some() {
                    736.0 // measured 722 + 14px breathing room
                } else {
                    702.0 // measured 688 + 14px breathing room
                };
                base + MAC_TOOL_INSET
            }
            View::Settings => {
                let base = if !self.config.snapshot_dir.trim().is_empty() {
                    1228.375 // measured 1212.375 + 16px breathing room
                } else {
                    1168.5 // measured 1153.5 + 15px breathing room
                };
                base + MAC_TOOL_INSET
            }
        };
        (theme::WINDOW_W, h)
    }

    // ------------------------------------------------------------------
    // BSI loop poll (spec §4.4, 5 ms — runs cross-view while the loop runs)
    // ------------------------------------------------------------------

    /// Ensure the BSI/VUC loop server is running (idempotent; ignores bind
    /// errors so auto-start never blocks or breaks a launch).
    ///
    /// No longer auto-called on Native launch (v0.8.3 regression: the
    /// auto-started loop flooded ECSPI1/VUC before guest RTP sync). Kept for
    /// any caller that wants it manually; the UI uses its own toggle path.
    #[allow(dead_code)]
    pub fn ensure_bsi_loop_started(&mut self) {
        if self.controls.server.is_some() {
            return;
        }
        let snap = self.emu_proc.snapshot();
        let paths = if snap.running {
            snap.vuc
        } else {
            vuc::Paths::default()
        };
        if let Ok(mut server) = bsi::Server::bind(0) {
            server.configure_vuc(&paths);
            self.controls.server = Some(server);
        }
    }

    /// One BSI loop poll tick — the GPUI polling-task body
    /// (controls.rs:624-646), driven from [`poll`] instead of the Controls
    /// view's frame sentinel (WP2 deviation 1, resolved in the integration
    /// pass) so the loop keeps running when another view is active. Wire
    /// behavior is identical: re-configure VUC paths from the emulator's
    /// observed paths, poll the server into the engine, surface
    /// `CAN · {e}` / `VUC · {err}` feedback.
    fn poll_bsi_loop(&mut self) -> bool {
        let snap = self.emu_proc.snapshot();
        let paths = if snap.running {
            snap.vuc
        } else {
            vuc::Paths::default()
        };
        let c = &mut self.controls;
        let Some(server) = &mut c.server else {
            return false;
        };
        server.configure_vuc(&paths);
        if let Err(e) = server.poll(&mut c.engine) {
            let msg = format!("CAN · {e}");
            if c.feedback.as_deref() != Some(msg.as_str()) {
                c.feedback = Some(msg);
            }
        }
        if let Some(err) = server.vuc_error() {
            let msg = format!("VUC · {err}");
            if c.feedback.as_deref() != Some(msg.as_str()) {
                c.feedback = Some(msg);
            }
        }
        // A running loop always counts as live state: engine.recent may have
        // grown (CAN history renders in the Controls view).
        true
    }

    // ------------------------------------------------------------------
    // Process watch (spec §4.4, 250 ms — only while running/building)
    // ------------------------------------------------------------------

    /// One 250 ms process-watch tick. Mirror of the GPUI `ensure_polling`
    /// loop body (main.rs:425-475): detect emu/build exits, auto-open the logs
    /// drawer on a failed run, point `config.qemu_bin` at a fresh build and
    /// re-check QEMU health after a successful build.
    fn watch_processes(&mut self) {
        let emu_running = self.emu_proc.is_running();
        let build_running = self.build_proc.is_running();
        if self.was_running && !emu_running {
            self.launch_instant = None;
            // Task D: the emulator exited — stop the VNC client and leave
            // the Workspace view, restoring the main window size.
            if let Some(mut c) = self.vnc.take() {
                c.stop();
            }
            if self.view == View::Workspace {
                self.view = View::Main;
                self.pending_window_size = Some((theme::WINDOW_W, theme::WINDOW_H));
            }
            let exit_code = self.emu_proc.snapshot().exit_code;
            if exit_code.is_some_and(|code| code != 0) {
                // Failure: surface the run log automatically.
                self.logs_open = true;
                self.show_build = false;
            }
        }
        self.was_running = emu_running;
        if self.was_building && !build_running {
            if self.build_proc.snapshot().exit_code == Some(0) {
                if let Some(home) = dirs::home_dir() {
                    self.config.qemu_bin = home
                        .join("nac-qemu-native/qemu-system-arm")
                        .to_string_lossy()
                        .into_owned();
                    self.persist();
                }
            }
            self.refresh_qemu_health();
        }
        self.was_building = build_running;
        // Keep the foundation placeholder views showing real state.
        self.status = if emu_running {
            "running".into()
        } else if build_running {
            "building qemu…".into()
        } else {
            "stopped".into()
        };
        self.refresh_status();
    }
}

/// Per-frame poll (AppSpec::poll). Drives all background machinery off the
/// render path (spec §4.4, §9.2):
///
/// * 100 ms shutdown-signal check (SIGHUP/SIGINT/SIGTERM → quit; the
///   `on_quit` hook in `main.rs` then stops both process groups);
/// * landing of the one-shot tasks (update check, fast probe, QEMU health,
///   pre-launch health, setup inspection, local prepare, update install)
///   with stale-result guards;
/// * the 250 ms process watch, armed only while running/building;
/// * the 150 ms online-pipeline stream drain, armed only while the pipeline
///   runs;
/// * the 5 ms BSI loop poll, armed only while the loop server exists
///   (cross-view since the integration pass).
///
/// Returns true when state changed. Frames are kept coming only while there
/// is live work (`Tx::wake_after`), so an idle app — and a headless snapshot
/// run — schedules no perpetual frame loop.
pub fn poll(s: &mut AppState, _t: f64, tx: &mut Tx) -> bool {
    let mut changed = s.receiver.poll();
    if s.receiver.running() {
        tx.wake_after(Duration::from_millis(500));
    }
    let now = Instant::now();

    // 100 ms shutdown-signal poll. The watcher thread (set_waker) wakes the
    // UI when the flag is set; the flag check here is cheap on every frame.
    if crate::SHUTDOWN_REQUESTED.load(Ordering::SeqCst) {
        tx.quit();
        return true;
    }

    // One-shot task landings, with stale-result guards.
    if let Some(state) = s.latest_update.take() {
        s.update_state = state;
        changed = true;
    }
    if let Some(probe) = s.latest_fast_probe.take() {
        s.probing = false;
        if s.fast_probe_firmware == s.config.firmware_dir
            && s.fast_probe_dir == s.config.fast_usermode_dir
        {
            s.fast_probe = probe;
        } else {
            // Firmware or fast-usermode dir changed mid-flight: re-run rather
            // than apply stale.
            s.refresh_fast();
        }
        s.refresh_status();
        changed = true;
    }
    if let Some(health) = s.latest_qemu_health.take() {
        // Stale guard: apply only if the detected QEMU path is unchanged
        // since the check started; otherwise re-run against the new path.
        let env_map = runner::current_env_map();
        let home = dirs::home_dir();
        let now_path =
            runner::detect_qemu_binary(&s.config.qemu_bin, &env_map, home.as_deref());
        if now_path.is_some() && now_path == s.qemu_health_path {
            s.qemu_health = Some(health);
        } else {
            s.refresh_qemu_health();
        }
        changed = true;
    }
    if let Some(health) = s.latest_launch_health.take() {
        s.apply_launch_health(health);
        changed = true;
    }
    if let Some(inspection) = s.latest_setup_inspection.take() {
        // Stale guard: apply only if the source path has not changed.
        if let Some(inspection) = inspection {
            let current = runner::expand_tilde(s.setup_source.trim());
            if current == inspection.source {
                s.setup_inspection = Some(inspection);
            }
        }
        changed = true;
    }
    // Action #8 local prepare landing (async since the integration pass).
    if let Some(result) = s.latest_setup_prepare.take() {
        s.setup_running = false;
        match result {
            Ok(report) => {
                s.setup_output = report.output.to_string_lossy().into_owned();
                s.setup_report = Some(project_prepare_report(report));
            }
            Err(error) => s.error_message = Some(error),
        }
        s.refresh_status();
        changed = true;
    }
    // Action #12 update install landing (async; gated by SELF_UPDATE_ENABLED).
    if let Some(result) = s.latest_update_install.take() {
        match result {
            Ok(path) => {
                s.pending_relaunch = Some(path);
                s.update_state = UpdateState::ReadyToRelaunch;
            }
            Err(error) => {
                s.error_message = Some(error.clone());
                s.update_state = UpdateState::Error(error);
            }
        }
        changed = true;
    }

    // 250 ms process watch — only while running/building.
    let emu_running = s.emu_proc.snapshot().running;
    let build_running = s.build_proc.snapshot().running;
    if emu_running || build_running {
        if s.watch_due.is_none_or(|due| now >= due) {
            s.watch_due = Some(now + WATCH_INTERVAL);
            s.watch_processes();
            changed = true;
        }
        tx.wake_after(WATCH_INTERVAL);
    } else if s.watch_due.is_some() {
        // Processes just exited between ticks: run one final watch step so
        // exit codes and post-build health are always collected.
        s.watch_due = None;
        s.watch_processes();
        changed = true;
    }

    // 150 ms online-pipeline stream drain — only while the pipeline runs.
    if s.setup_online_running {
        if now >= s.online_due {
            s.online_due = now + ONLINE_DRAIN_INTERVAL;
            s.drain_online_events();
            changed = true;
        }
        if s.setup_online_running {
            tx.wake_after(ONLINE_DRAIN_INTERVAL);
        }
    }

    // BSI loop poll — cross-view while the loop server exists (spec §4.4
    // 5 ms; moved out of the Controls view sentinel in the integration pass).
    if s.controls.server.is_some() {
        if s.poll_bsi_loop() {
            changed = true;
        }
        tx.wake_after(BSI_POLL_INTERVAL);
    }

    // Automatic window sizing: fit each view/state cleanly with zero page
    // scrolling and no dead space, firing only when the target size changes
    // so manual user resizing is never fought.
    let target = s
        .pending_window_size
        .take()
        .unwrap_or_else(|| s.target_window_size());
    if s.last_auto_size != Some(target) {
        s.last_auto_size = Some(target);
        tx.resize_window(target);
        tx.center_window();
        changed = true;
    }

    changed
}

// ---------------------------------------------------------------------------
// Test isolation (integration fix, documented in docs/RUNE-PORT.md)
// ---------------------------------------------------------------------------

/// Global mutex serializing every test that takes a queue-file `flock`
/// (vuc.rs inject-queue/HOME-counter tests, views/controls.rs send tests).
///
/// Two layers of test isolation (integration fix, docs/RUNE-PORT.md):
/// `.cargo/config.toml` sets RUST_TEST_THREADS=1 so plain `cargo test` runs
/// single-threaded — this covers the flock fork-window hazard (child-
/// spawning tests in runner.rs/updater.rs/setup.rs) AND the NAC_PYTHON
/// env-var race between setup.rs tests, neither of which a flock-only mutex
/// can fix. This mutex additionally serializes the lock-taking tests when
/// the test binary is invoked directly (bypassing cargo). Poison-tolerant:
/// one panicking test must not cascade into the others.
#[cfg(test)]
pub(crate) fn test_io_lock() -> std::sync::MutexGuard<'static, ()> {
    static LOCK: std::sync::Mutex<()> = std::sync::Mutex::new(());
    LOCK.lock().unwrap_or_else(|poisoned| poisoned.into_inner())
}
#[cfg(all(test, debug_assertions))]
mod workspace_tests {
    use super::*;
    use rune::{App, AppSpec, Env, Runtime};

    // No disk discovery, startup tasks or process callbacks in these UI tests.
    fn workspace(size: (f32, f32)) -> Runtime<AppState> {
        workspace_with(size, |s| {
            s.setup_status.action_state = ActionState::Ready;
            s.setup_status.firmware_ready = true;
            s.setup_status.qemu_ready = true;
            s.config.firmware_dir = "~/PSA-NAC-Assets".into();
            s.qemu_health = Some(QemuHealth::Current);
        })
    }

    fn workspace_with(size: (f32, f32), configure: impl Fn(&mut AppState)) -> Runtime<AppState> {
        let spec = AppSpec::new(
            "Launcher",
            size,
            || {
                AppState::initial(
                    LauncherConfig::default(),
                    PathBuf::new(),
                    PathBuf::new(),
                    None,
                )
            },
            crate::view,
        );
        let mut rt = App::new(spec).headless_runtime(size, Env::new(false, 2.0));
        rt.update(|s, _| configure(s));
        rt.frame(0.);
        rt
    }

    /// Ready native state shared by the Main-view sizing tests.
    fn ready_state(s: &mut AppState) {
        s.setup_status.action_state = ActionState::Ready;
        s.setup_status.firmware_ready = true;
        s.setup_status.qemu_ready = true;
        s.config.firmware_dir = "~/PSA-NAC-Assets".into();
        s.qemu_health = Some(QemuHealth::Current);
    }

    /// Simulate a finished emulator run that exited with code 1: spawns a real
    /// short-lived child so `ManagedProcess` reaps a genuine exit code.
    fn failed_run(s: &mut AppState) {
        let argv = vec![
            "/bin/sh".to_string(),
            "-c".to_string(),
            "exit 1".to_string(),
        ];
        s.emu_proc
            .spawn(&argv, &HashMap::new(), std::env::temp_dir().as_path())
            .expect("spawn failing run");
        for _ in 0..400 {
            if !s.emu_proc.is_running() {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(5));
        }
        assert_eq!(s.emu_proc.snapshot().exit_code, Some(1));
    }

    /// Simulate a running emulator (real child, SIGTERM'd on drop).
    fn running_run(s: &mut AppState) {
        let argv = vec![
            "/bin/sh".to_string(),
            "-c".to_string(),
            "sleep 30".to_string(),
        ];
        s.emu_proc
            .spawn(&argv, &HashMap::new(), std::env::temp_dir().as_path())
            .expect("spawn running emu");
        assert!(s.emu_proc.snapshot().running);
    }

    /// Simulate a running QEMU build (real child, SIGTERM'd on drop).
    fn running_build(s: &mut AppState) {
        let argv = vec![
            "/bin/sh".to_string(),
            "-c".to_string(),
            "sleep 30".to_string(),
        ];
        s.build_proc
            .spawn(&argv, &HashMap::new(), std::env::temp_dir().as_path())
            .expect("spawn running build");
        s.show_build = true;
        assert!(s.build_proc.snapshot().running);
    }

    /// The footer status line's text, keyed "footer-message" in the shell.
    fn footer_text(rt: &Runtime<AppState>) -> String {
        rt.elements()
            .into_iter()
            .find(|e| e.key.as_deref() == Some("footer-message"))
            .and_then(|e| e.text)
            .unwrap_or_default()
    }

    fn assert_fits(rt: &Runtime<AppState>) {
        assert_eq!(rt.scroll_max_f64("workspace"), Some((0., 0.)));
        assert!(rt.duplicate_keys().is_empty());
    }

    #[test]
    fn default_window_fits_warning_and_tools() {
        let mut rt = workspace((theme::WINDOW_W, theme::WINDOW_H));
        assert_fits(&rt);
        rt.update(|s, _| {
            s.qemu_health = Some(QemuHealth::Outdated(
                "executable or patch set differs from this app".into(),
            ));
        });
        rt.frame(0.);
        assert!(rt.find("banner-rebuild").is_some());
        assert!(rt.find("hooks-choose").is_some());
        // The banner state's measured minimum (759.5pt) sits above the default
        // 756pt window; the app auto-sizes to the state target on the next
        // poll, so verify the target size fits rather than holding the fixed
        // default height for a state the app immediately resizes away from.
        let target = rt.state.target_window_size();
        let sized = workspace_with(target, |s| {
            ready_state(s);
            s.qemu_health = Some(QemuHealth::Outdated(
                "executable or patch set differs from this app".into(),
            ));
        });
        assert_fits(&sized);
        rt.click("logs-toggle");
        assert!(rt.state.logs_open);
        rt.click("logs-toggle");
        rt.click("header-controls");
        assert_eq!(rt.state.view, View::Controls);
        assert_fits(&rt);
        rt.click("header-back");
        rt.click("header-settings");
        assert_eq!(rt.state.view, View::Settings);
        rt.update(|s, _| s.config.snapshot_dir = "~/Snapshots".into());
        rt.frame(0.);
        let settings_sized = workspace_with(rt.state.target_window_size(), |s| {
            ready_state(s);
            s.view = View::Settings;
            s.config.snapshot_dir = "~/Snapshots".into();
        });
        assert_fits(&settings_sized);
        for key in ["map-choose", "usb-choose", "snapshot-choose"] {
            rt.click(key);
            let (_, opts) = rt.file_dialog().expect("native picker request");
            assert_eq!(!opts.filters.is_empty(), key == "map-choose");
            rt.resolve_file_dialog(None).unwrap();
            rt.frame(0.);
        }
        rt.update(|s, _| s.view = View::Setup);
        rt.frame(0.);
        assert_fits(&rt);
        rt.click("online-disclosure");
        assert!(rt.state.online_expanded);
        assert_fits(&rt);
    }

    #[test]
    fn every_view_fits_its_target_window_size_without_scrolling() {
        fn verify_state(label: &str, configure: impl Fn(&mut AppState)) {
            let mut probe = AppState::initial(
                LauncherConfig::default(),
                PathBuf::new(),
                PathBuf::new(),
                None,
            );
            configure(&mut probe);
            let target = probe.target_window_size();
            let rt = workspace_with(target, configure);
            assert_eq!(
                rt.scroll_max_f64("workspace"),
                Some((0.0, 0.0)),
                "{label} overflowed its target size {target:?}"
            );
            assert!(
                rt.duplicate_keys().is_empty(),
                "{label} had duplicate keys"
            );
            assert!(
                rt.find("Page up").is_none() && rt.find("Page down").is_none(),
                "{label} must never render Page up / Page down footer buttons"
            );
        }

        verify_state("Main unconfigured", |s| {
            s.setup_status.action_state = ActionState::SetupRequired;
        });
        verify_state("Main ready", |s| {
            ready_state(s);
        });
        verify_state("Main ready + Outdated", |s| {
            ready_state(s);
            s.qemu_health = Some(QemuHealth::Outdated(
                "executable or patch set differs from this app".into(),
            ));
        });
        verify_state("Main warning (folder invalid)", |s| {
            s.config.firmware_dir = "/nonexistent/assets".into();
            s.setup_status.action_state = ActionState::MissingFirmware;
            s.setup_status.firmware_issues =
                vec!["missing or empty boot artifact: zImage".to_string()];
            s.setup_status.qemu_ready = true;
            s.qemu_health = Some(QemuHealth::Current);
        });
        verify_state("Main ready + error exit", |s| {
            ready_state(s);
            failed_run(s);
        });
        verify_state("Main ready + Outdated + error exit", |s| {
            ready_state(s);
            s.qemu_health = Some(QemuHealth::Outdated(
                "executable or patch set differs from this app".into(),
            ));
            failed_run(s);
        });
        verify_state("Main ready + error message banner", |s| {
            ready_state(s);
            s.error_message = Some("Folder picker failed: denied".into());
        });
        verify_state("Main missing QEMU", |s| {
            s.setup_status.action_state = ActionState::MissingQemu;
            s.setup_status.firmware_ready = true;
            s.config.firmware_dir = "~/PSA-NAC-Assets".into();
        });
        verify_state("Main running", |s| {
            ready_state(s);
            running_run(s);
        });
        verify_state("Main building", |s| {
            ready_state(s);
            running_build(s);
        });
        verify_state("Setup online expanded", |s| {
            s.view = View::Setup;
            s.online_expanded = true;
        });
        verify_state("Setup local expanded", |s| {
            s.view = View::Setup;
            s.online_expanded = false;
        });
        verify_state("Setup with prep report", |s| {
            s.view = View::Setup;
            s.online_expanded = false;
            s.setup_report = Some(PrepareReport {
                output: PathBuf::from("~/PSA-NAC-Assets"),
                kind: SourceKind::Prepared,
                validation: ValidationReport {
                    assets: PathBuf::from("~/PSA-NAC-Assets"),
                    ready: true,
                    issues: Vec::new(),
                    warnings: Vec::new(),
                },
                manufactured_files: vec!["zImage".into(), "rootfs.img".into()],
            });
        });
        verify_state("Controls stopped", |s| {
            s.view = View::Controls;
        });
        verify_state("Controls running BSI", |s| {
            s.view = View::Controls;
            if let Ok(srv) = bsi::Server::bind(0) {
                s.controls.server = Some(srv);
            }
        });
        verify_state("Settings default", |s| {
            s.view = View::Settings;
        });
        verify_state("Settings with snapshot_dir", |s| {
            s.view = View::Settings;
            s.config.snapshot_dir = "~/Snapshots".into();
        });

        // Logs open uses fixed 680px height; Workspace uses 1280x780.
        let mut s = AppState::initial(
            LauncherConfig::default(),
            PathBuf::new(),
            PathBuf::new(),
            None,
        );
        s.logs_open = true;
        assert_eq!(s.target_window_size(), (theme::WINDOW_W, 680.0));
        s.logs_open = false;
        s.view = View::Workspace;
        assert_eq!(s.target_window_size(), (1280.0, 780.0));
    }

    /// Locks the exact headless-measured Main-view minima behind
    /// `target_window_size`: every target is the measured minimum fitting
    /// window height (660pt wide, 48pt titlebar strip rendered — the same
    /// strip the macOS host renders) plus 12pt of breathing room. Measured
    /// with `Runtime::elements` rects: content height vs the "workspace"
    /// scroll viewport at each layout regime (compact <660pt, hints ≥710pt).
    #[test]
    fn main_view_targets_are_measured_minima_plus_twelve() {
        fn target(configure: impl Fn(&mut AppState)) -> f32 {
            let mut probe = AppState::initial(
                LauncherConfig::default(),
                PathBuf::new(),
                PathBuf::new(),
                None,
            );
            configure(&mut probe);
            probe.target_window_size().1
        }
        // (label, measured minimum, expected target = minimum + 12)
        let cases: Vec<(&str, f32, f32, Box<dyn Fn(&mut AppState)>)> = vec![
            ("empty setup", 612.5, 624.5, Box::new(|s| {
                s.setup_status.action_state = ActionState::SetupRequired;
            })),
            ("warning (folder invalid)", 649.5, 661.5, Box::new(|s| {
                s.config.firmware_dir = "/nonexistent/assets".into();
                s.setup_status.action_state = ActionState::MissingFirmware;
                s.setup_status.firmware_issues =
                    vec!["missing or empty boot artifact: zImage".to_string()];
                s.setup_status.qemu_ready = true;
                s.qemu_health = Some(QemuHealth::Current);
            })),
            ("ready + Current", 602.25, 614.25, Box::new(ready_state)),
            ("ready + Outdated banner", 759.5, 771.5, Box::new(|s| {
                ready_state(s);
                s.qemu_health = Some(QemuHealth::Outdated(
                    "executable or patch set differs from this app".into(),
                ));
            })),
            ("ready + MissingPatches banner", 759.5, 771.5, Box::new(|s| {
                ready_state(s);
                s.qemu_health = Some(QemuHealth::MissingPatches(
                    "executable or patch set differs from this app".into(),
                ));
            })),
            ("error exit + Current", 661.5, 673.5, Box::new(|s| {
                ready_state(s);
                failed_run(s);
            })),
            ("error exit + Outdated banner", 806.75, 818.75, Box::new(|s| {
                ready_state(s);
                s.qemu_health = Some(QemuHealth::Outdated(
                    "executable or patch set differs from this app".into(),
                ));
                failed_run(s);
            })),
            ("missing QEMU", 679.5, 691.5, Box::new(|s| {
                s.setup_status.action_state = ActionState::MissingQemu;
                s.setup_status.firmware_ready = true;
                s.config.firmware_dir = "~/PSA-NAC-Assets".into();
            })),
            ("running", 673.5, 685.5, Box::new(|s| {
                ready_state(s);
                running_run(s);
            })),
            ("building", 729.25, 741.25, Box::new(|s| {
                ready_state(s);
                running_build(s);
            })),
            ("fast probing", 593.25, 605.25, Box::new(|s| {
                ready_state(s);
                s.config.arch = EmulationArch::FastUsermode;
                s.probing = true;
            })),
        ];
        for (label, measured, expected, configure) in cases {
            assert_eq!(
                expected,
                measured + 12.0,
                "{label}: target must be measured minimum + 12pt"
            );
            assert_eq!(target(configure), expected, "{label}");
        }
    }

    #[test]
    fn footer_never_shows_page_buttons_even_when_compact() {
        let rt = workspace((560., 480.));
        assert!(rt.find("Page up").is_none());
        assert!(rt.find("Page down").is_none());
    }

    /// Empty state (no asset folder configured or detected): the hero states
    /// the situation and carries every action once; the Assets row is hidden
    /// and the footer shows the session summary instead of repeating
    /// "Assets not selected".
    #[test]
    fn empty_state_states_assets_once() {
        let rt = workspace_with((600., 720.), |s| {
            // AppState::initial defaults: no firmware dir, no detected path,
            // firmware_ready=false, action_state=SetupRequired.
            s.setup_status.action_state = ActionState::SetupRequired;
        });
        // Hero carries the statement and both matching buttons.
        assert!(rt.find("primary").is_some(), "hero Set up automatically action");
        assert!(rt.find("well-prepared").is_some(), "hero Choose folder action");
        assert!(rt.find("dump-guide-link").is_none(), "hero dump guide link removed");
        // The Assets row is hidden: no repeated Choose…/Prepare…/Clear.
        assert!(rt.find("assets-choose").is_none(), "assets row hidden");
        assert!(rt.find("assets-prepare").is_none(), "no row Prepare…");
        assert!(rt.find("assets-clear").is_none(), "no row Clear");
        // The independent Hooks row stays.
        assert!(rt.find("hooks-choose").is_some(), "hooks row kept");
        // Footer no longer shows the redundant session summary.
        let footer = footer_text(&rt);
        assert!(!footer.contains("Native ARM"), "got {footer:?}");
        assert!(!footer.contains("Assets not selected"), "got {footer:?}");
        assert_fits(&rt);
    }

    /// Empty state at the minimum window size: same single-statement
    /// hierarchy, hero action and Hooks row still reachable.
    #[test]
    fn empty_state_narrow_keeps_single_hierarchy() {
        let rt = workspace_with((560., 480.), |s| {
            s.setup_status.action_state = ActionState::SetupRequired;
        });
        assert!(rt.find("primary").is_some());
        assert!(rt.find("assets-choose").is_none(), "assets row hidden");
        assert!(rt.find("hooks-choose").is_some());
        assert!(rt.duplicate_keys().is_empty());
        let footer = footer_text(&rt);
        assert!(!footer.contains("Native ARM"), "got {footer:?}");
    }

    /// Warning state (a folder is configured but invalid): the hero states
    /// the problem and the guided action once; the Assets row keeps only the
    /// direct file actions (path, Clear, Choose…) with no duplicate Prepare…
    /// or picker, and the footer shows the session summary, not the issue.
    #[test]
    fn warning_state_states_assets_once() {
        let rt = workspace_with((600., 720.), |s| {
            s.config.firmware_dir = "/nonexistent/assets".into();
            s.setup_status.action_state = ActionState::MissingFirmware;
            s.setup_status.firmware_ready = false;
            s.setup_status.firmware_issues =
                vec!["missing or empty boot artifact: zImage".to_string()];
            s.setup_status.qemu_ready = true;
            s.qemu_health = Some(QemuHealth::Current);
        });
        // Hero: problem statement + the one guided action.
        assert!(rt.find("primary").is_some(), "hero Set up assets… action");
        assert!(
            rt.find("well-prepared").is_none(),
            "no duplicate folder picker in the hero"
        );
        let hero_states_problem = rt.elements().iter().any(|e| {
            e.text.as_deref() == Some("Assets need setup")
        });
        assert!(hero_states_problem, "hero states the problem once");
        // Row: direct file actions only.
        assert!(rt.find("assets-choose").is_some(), "row Choose… kept");
        assert!(rt.find("assets-clear").is_some(), "row Clear kept");
        assert!(
            rt.find("assets-prepare").is_none(),
            "no duplicate Prepare… in the row"
        );
        // Footer no longer repeats the redundant session summary.
        let footer = footer_text(&rt);
        assert!(!footer.contains("zImage"), "issue not repeated: {footer:?}");
        assert!(!footer.contains("Native ARM"), "redundant summary removed: {footer:?}");
        assert_fits(&rt);
    }

    /// Ready state: the hero offers no setup action, so the Assets row keeps
    /// its Prepare… (the only Setup entry from Main) alongside Choose…/Clear.
    #[test]
    fn ready_state_keeps_row_prepare() {
        let rt = workspace((600., 720.));
        assert!(rt.find("assets-prepare").is_some(), "row Prepare… in ready state");
        assert!(rt.find("assets-choose").is_some());
        assert!(rt.find("primary").is_some(), "hero Launch action");
        // Footer stays clean (no redundant memory/hooks summary).
        let footer = footer_text(&rt);
        assert!(!footer.contains("no guest hooks"), "got {footer:?}");
        assert!(!footer.contains("0 hooks"), "got {footer:?}");
    }
}
