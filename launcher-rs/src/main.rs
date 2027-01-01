// SPDX-License-Identifier: GPL-3.0-or-later
//! Native GPUI desktop launcher for the PSA NAC Wave 4 Emulator.
//!
//! UI follows the "Bezel" design package (`DESIGN.md` / `IMPLEMENTATION.md`):
//! graphite chrome around one inset glass display well, flat option rows, a
//! readiness rail (Assets → Patched QEMU → Launch), a single prioritized
//! banner, and an instrument-backlight accent reserved for the next action
//! and the focus ring. Palette/metrics/type live in `ui_tokens.rs`; pure
//! display logic (build progress, elapsed timer, log severity, path
//! shortening, exit summaries, lock notes) lives in `ui_logic.rs`.

mod architecture;
mod bsi;
mod config;
mod controls;
mod runner;
mod setup;
mod ui_logic;
mod ui_tokens;
mod updater;
mod vuc;

use std::path::{Path, PathBuf};

use std::sync::atomic::{AtomicBool, Ordering};
use std::time::{Duration, Instant};

use gpui::{
    App, Bounds, Context, Div, FocusHandle, FontWeight, KeyBinding, SharedString, Stateful, Window,
    WindowBounds, WindowOptions, div, prelude::*, px, relative, rgb, rgba, size,
};
use gpui_platform::application;

use architecture::{EmulationArch, FastProbe};
use config::{LauncherConfig, VALID_MEMORY_OPTIONS, load_config, reset_defaults, save_config};
use runner::{
    ActionState, ManagedProcess, QemuHealth, SetupStatus, build_launch_command, build_qemu_command,
    check_qemu_health, current_env_map, detect_qemu_binary, detect_setup_status, find_repo_root,
    list_guest_hooks,
};
use ui_logic::LogSeverity;
use ui_tokens::*;
use updater::{
    ReleaseInfo, UpdateState, check_for_update, download_and_install_update, relaunch_app,
};

gpui::actions!(
    psa_nac_launcher,
    [
        Quit,
        LaunchStop,
        OpenSettings,
        OpenControls,
        ToggleLogs,
        BackView,
        Recheck
    ]
);

const APP_TITLE: &str = "PSA NAC Emulator";
const GITHUB_URL: &str = "https://github.com/rootedetc/psa-nac-emulation";
const ISSUES_URL: &str = "https://github.com/rootedetc/psa-nac-emulation/issues";
const DUMP_GUIDE_URL: &str =
    "https://github.com/rootedetc/psa-nac-emulation/blob/main/docs/DUMP.md";

/// Mono font family for paths, logs, counters and key hints. "SF Mono" ships
/// with macOS; elsewhere fall back to the first commonly available mono.
#[cfg(target_os = "macos")]
const MONO: &str = FONT_MONO;
#[cfg(not(target_os = "macos"))]
const MONO: &str = "DejaVu Sans Mono";

#[cfg(target_os = "macos")]
mod key {
    pub const QUIT: &str = "cmd-q";
    pub const LAUNCH_STOP: &str = "cmd-enter";
    pub const SETTINGS: &str = "cmd-,";
    pub const CONTROLS: &str = "cmd-k";
    pub const LOGS: &str = "cmd-l";
    pub const RECHECK: &str = "cmd-r";
    pub const BACK: &str = "escape";
}

#[cfg(not(target_os = "macos"))]
mod key {
    pub const QUIT: &str = "ctrl-q";
    pub const LAUNCH_STOP: &str = "ctrl-enter";
    pub const SETTINGS: &str = "ctrl-,";
    pub const CONTROLS: &str = "ctrl-k";
    pub const LOGS: &str = "ctrl-l";
    pub const RECHECK: &str = "ctrl-r";
    pub const BACK: &str = "escape";
}

#[cfg(unix)]
static SHUTDOWN_REQUESTED: AtomicBool = AtomicBool::new(false);

#[cfg(unix)]
extern "C" fn on_shutdown_signal(_: libc::c_int) {
    SHUTDOWN_REQUESTED.store(true, Ordering::SeqCst);
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum ActiveView {
    Main,
    Settings,
    Controls,
    Setup,
}

#[derive(Debug, Clone, Copy)]
enum PathField {
    Firmware,
    UsbMp3,
    NavMap,
    Snapshot,
    GuestHooks,
    SetupSource,
    SetupOutput,
}

struct NacLauncher {
    icon: std::sync::Arc<gpui::Image>,
    logs_open: bool,
    show_build: bool,
    log_scroll: gpui::ScrollHandle,
    config: LauncherConfig,
    config_path: PathBuf,
    repo_root: PathBuf,
    view: ActiveView,
    emu_proc: ManagedProcess,
    controls: controls::Controls,
    build_proc: ManagedProcess,
    error_message: Option<String>,
    polling: Option<gpui::Task<()>>,
    update_state: UpdateState,
    /// Per-session dismissal of the update-available banner ("Later").
    update_dismissed: bool,
    /// Installed update binary path, set when the download finishes; the
    /// ReadyToRelaunch banner's Relaunch action relaunches into it (S4:
    /// spec'd two-step download-then-relaunch instead of auto-relaunch).
    pending_relaunch: Option<PathBuf>,
    fast_probe: Option<FastProbe>,
    probing: bool,
    qemu_health: Option<QemuHealth>,
    checking_launch: bool,
    was_building: bool,
    was_running: bool,
    /// Set when the emulator launches; drives the running elapsed timer.
    launch_instant: Option<Instant>,
    /// Focus handle of the well's primary action (default focus when idle).
    primary_focus: FocusHandle,
    /// Whether the default focus for the current idle period was already set.
    focus_armed: bool,
    setup_source: String,
    setup_output: String,
    setup_running: bool,
    setup_report: Option<setup::PrepareReport>,
    /// Cached result of `setup::inspect_source` for the current source path.
    setup_inspection: Option<setup::SourceInspection>,
    /// True while the online official-update pipeline subprocess is running.
    setup_online_running: bool,
    /// Captured stdout/stderr lines from the online pipeline subprocess.
    setup_online_log: Vec<String>,
}

/// One event from the online pipeline subprocess: a merged stdout/stderr
/// line as it is read, or the final result once the process exits.
enum OnlineSetupEvent {
    Line(String),
    Finished(Result<i32, String>),
}

/// Run the online official-update pipeline subprocess to completion.
///
/// stdout and stderr are merged into a single pipe — the same pattern as
/// `runner::ManagedProcess` — so pipeline errors reach the UI log and a full
/// stderr pipe cannot deadlock the child. Each line is sent to `events` as
/// it is read; the return value is the exit code or an error message. The
/// caller sends it as `OnlineSetupEvent::Finished`.
fn run_online_pipeline(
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

impl NacLauncher {
    fn new(cx: &mut Context<Self>) -> Self {
        let config_path = config::default_config_path();
        let config = load_config(Some(&config_path));
        let repo_root = find_repo_root();
        let setup_source = config.firmware_dir.clone();
        let setup_output = dirs::home_dir()
            .map(|home| home.join("PSA-NAC-Assets").to_string_lossy().into_owned())
            .unwrap_or_default();
        let mut this = Self {
            icon: gpui::Image::from_bytes(
                gpui::ImageFormat::Png,
                include_bytes!("../../packaging/assets/icon.png").to_vec(),
            )
            .into(),
            logs_open: false,
            show_build: false,
            log_scroll: gpui::ScrollHandle::new(),
            config,
            config_path,
            repo_root,
            view: ActiveView::Main,
            emu_proc: ManagedProcess::new(
                runner::log_directory().map(|dir| dir.join("last-run.log")),
            ),
            controls: controls::Controls::default(),
            build_proc: ManagedProcess::new(
                runner::log_directory().map(|dir| dir.join("last-build.log")),
            ),
            error_message: None,
            polling: None,
            update_state: UpdateState::Idle,
            update_dismissed: false,
            pending_relaunch: None,
            fast_probe: None,
            probing: false,
            qemu_health: None,
            checking_launch: false,
            was_building: false,
            was_running: false,
            launch_instant: None,
            primary_focus: cx.focus_handle(),
            focus_armed: false,
            setup_source,
            setup_output,
            setup_running: false,
            setup_report: None,
            setup_inspection: None,
            setup_online_running: false,
            setup_online_log: Vec::new(),
        };
        this.refresh_qemu_health(cx);
        this.refresh_fast(cx);
        this.start_update_check(cx);
        this
    }

    fn refresh_fast(&mut self, cx: &mut Context<Self>) {
        if self.probing {
            return;
        }
        self.probing = true;
        let firmware = self.config.firmware_dir.clone();
        let selected = firmware.clone();
        let root = self.repo_root.clone();
        cx.spawn(async move |this, cx| {
            let probe = cx
                .background_executor()
                .spawn(async move { FastProbe::run(&root, &selected) })
                .await;
            let _ = this.update(cx, |launcher, cx| {
                launcher.fast_probe = probe;
                launcher.probing = false;
                if firmware != launcher.config.firmware_dir {
                    launcher.refresh_fast(cx);
                }
                cx.notify();
            });
        })
        .detach();
    }

    /// Re-inspect the setup source on a background thread and cache the
    /// result. Called when the Setup view opens and whenever the source
    /// path changes, so the render path never touches the filesystem.
    fn refresh_setup_inspection(&mut self, cx: &mut Context<Self>) {
        let source = runner::expand_tilde(self.setup_source.trim());
        if source.as_os_str().is_empty() {
            self.setup_inspection = None;
            return;
        }
        cx.spawn(async move |this, cx| {
            let inspection = cx
                .background_executor()
                .spawn(async move { setup::inspect_source(&source) })
                .await;
            let _ = this.update(cx, |launcher, cx| {
                // Apply only if the source path has not changed meanwhile.
                let current = runner::expand_tilde(launcher.setup_source.trim());
                if current == inspection.source {
                    launcher.setup_inspection = Some(inspection);
                }
                cx.notify();
            });
        })
        .detach();
    }

    fn refresh_qemu_health(&mut self, cx: &mut Context<Self>) {
        let env_map = current_env_map();
        let home = dirs::home_dir();
        let qemu_path = detect_qemu_binary(&self.config.qemu_bin, &env_map, home.as_deref());
        let Some(qemu_path) = qemu_path else {
            self.qemu_health = None;
            return;
        };
        let repo_root = self.repo_root.clone();
        cx.spawn(async move |this, cx| {
            let health = cx
                .background_executor()
                .spawn(async move { check_qemu_health(&qemu_path, &repo_root) })
                .await;
            let _ = this.update(cx, |launcher, cx| {
                launcher.qemu_health = Some(health);
                cx.notify();
            });
        })
        .detach();
    }

    fn start_update_check(&mut self, cx: &mut Context<Self>) {
        self.update_state = UpdateState::Checking;
        let current = env!("CARGO_PKG_VERSION").to_string();
        cx.spawn(async move |this, cx| {
            let state = cx
                .background_executor()
                .spawn(async move { check_for_update(&current) })
                .await;
            let _ = this.update(cx, |launcher, cx| {
                launcher.update_state = state;
                cx.notify();
            });
        })
        .detach();
    }

    fn start_update_install(&mut self, info: ReleaseInfo, cx: &mut Context<Self>) {
        self.update_state = UpdateState::Downloading(info.tag.clone());
        self.pending_relaunch = None;
        self.error_message = None;
        cx.notify();
        cx.spawn(async move |this, cx| {
            let result = cx
                .background_executor()
                .spawn(async move { download_and_install_update(&info) })
                .await;
            let _ = this.update(cx, |launcher, cx| match result {
                Ok(new_path) => {
                    // S4: spec'd two-step flow — the download+install completes
                    // into the ReadyToRelaunch banner, whose Relaunch action
                    // performs the relaunch (previously this auto-relaunched
                    // immediately, making the banner transient and unactionable).
                    launcher.pending_relaunch = Some(new_path);
                    launcher.update_state = UpdateState::ReadyToRelaunch;
                    cx.notify();
                }
                Err(err) => {
                    launcher.error_message = Some(err.clone());
                    launcher.update_state = UpdateState::Error(err);
                    cx.notify();
                }
            });
        })
        .detach();
    }

    /// Relaunch into the downloaded update (ReadyToRelaunch banner action).
    fn relaunch_now(&mut self, cx: &mut Context<Self>) {
        let Some(path) = self.pending_relaunch.take() else {
            return;
        };
        self.shutdown();
        if let Err(err) = relaunch_app(&path) {
            self.error_message = Some(format!("Relaunch failed: {err}"));
            self.update_state = UpdateState::Error(err);
            cx.notify();
        } else {
            cx.quit();
        }
    }

    fn persist(&mut self) {
        self.config = self.config.normalized();
        if let Err(err) = save_config(&self.config, Some(&self.config_path)) {
            self.error_message = Some(format!("Failed to save config: {err}"));
        }
    }

    fn status(&self) -> SetupStatus {
        let env_map = current_env_map();
        let home = dirs::home_dir();
        detect_setup_status(&self.config, &env_map, home.as_deref(), &self.repo_root)
    }

    fn ensure_polling(&mut self, cx: &mut Context<Self>) {
        if self.polling.is_some() {
            return;
        }
        self.polling = Some(cx.spawn(async move |this, cx| {
            loop {
                cx.background_executor()
                    .timer(Duration::from_millis(250))
                    .await;
                let keep_going = this
                    .update(cx, |launcher, cx| {
                        let emu_running = launcher.emu_proc.is_running();
                        let build_running = launcher.build_proc.is_running();
                        if launcher.was_running && !emu_running {
                            launcher.launch_instant = None;
                            let exit_code = launcher.emu_proc.snapshot().exit_code;
                            if exit_code.is_some_and(|code| code != 0) {
                                // Failure: surface the run log automatically.
                                launcher.logs_open = true;
                                launcher.show_build = false;
                            }
                        }
                        launcher.was_running = emu_running;
                        if launcher.was_building && !build_running {
                            if launcher.build_proc.snapshot().exit_code == Some(0) {
                                if let Some(home) = dirs::home_dir() {
                                    launcher.config.qemu_bin = home
                                        .join("nac-qemu-native/qemu-system-arm")
                                        .to_string_lossy()
                                        .into_owned();
                                    launcher.persist();
                                }
                            }
                            launcher.refresh_qemu_health(cx);
                        }
                        launcher.was_building = build_running;
                        cx.notify();
                        if !emu_running && !build_running {
                            launcher.polling = None;
                            false
                        } else {
                            true
                        }
                    })
                    .unwrap_or(false);
                if !keep_going {
                    break;
                }
            }
        }));
    }

    fn open_setup(&mut self, cx: &mut Context<Self>) {
        self.view = ActiveView::Setup;
        if self.setup_source.trim().is_empty() {
            self.setup_source = self.config.firmware_dir.clone();
        }
        self.setup_report = None;
        self.error_message = None;
        self.refresh_setup_inspection(cx);
        cx.notify();
    }

    fn start_setup(&mut self, cx: &mut Context<Self>) {
        if self.setup_running || self.emu_proc.is_running() || self.build_proc.is_running() {
            return;
        }
        if self.setup_source.trim().is_empty() || self.setup_output.trim().is_empty() {
            self.error_message =
                Some("Choose both an authorized source folder and a new output folder.".into());
            cx.notify();
            return;
        }
        let source = runner::expand_tilde(self.setup_source.trim());
        let output = runner::expand_tilde(self.setup_output.trim());
        let runtime = self.repo_root.clone();
        self.setup_running = true;
        self.setup_report = None;
        self.error_message = None;
        cx.notify();
        cx.spawn(async move |this, cx| {
            let result = cx
                .background_executor()
                .spawn(
                    async move { setup::prepare_assets(&source, &output, Some(&runtime), false) },
                )
                .await;
            let _ = this.update(cx, |launcher, cx| {
                launcher.setup_running = false;
                match result {
                    Ok(report) => {
                        launcher.setup_output = report.output.to_string_lossy().into_owned();
                        launcher.setup_report = Some(report);
                    }
                    Err(error) => launcher.error_message = Some(error),
                }
                cx.notify();
            });
        })
        .detach();
    }

    /// Start the online official-update pipeline as a subprocess.
    ///
    /// Delegates to `tools/prepare_from_update.py` via the shared
    /// `setup::online_pipeline_command` builder. Streams the subprocess
    /// output into `setup_online_log` so the Setup view can show progress.
    fn start_online_setup(&mut self, cx: &mut Context<Self>) {
        if self.setup_online_running
            || self.setup_running
            || self.emu_proc.is_running()
            || self.build_proc.is_running()
        {
            return;
        }
        if self.setup_output.trim().is_empty() {
            self.error_message = Some("Choose a new output folder for the assets.".into());
            cx.notify();
            return;
        }
        let Some(script) = setup::find_pipeline_script() else {
            self.error_message = Some(
                "tools/prepare_from_update.py was not found. Run the launcher from a source \
                 checkout, or use the CLI: python3 tools/prepare_from_update.py all \
                 --output ~/PSA-NAC-Assets"
                    .into(),
            );
            cx.notify();
            return;
        };
        let output = runner::expand_tilde(self.setup_output.trim());
        let base = script
            .parent()
            .and_then(|p| p.parent())
            .map(Path::to_path_buf)
            .unwrap_or_else(|| self.repo_root.clone());
        let (program, args) = setup::online_pipeline_command(&script, &base, &output, false);
        self.setup_online_running = true;
        self.setup_online_log.clear();
        self.setup_report = None;
        self.error_message = None;
        self.setup_online_log
            .push(format!("$ {} {}", program.display(), {
                args.iter()
                    .map(|a| a.to_string_lossy().into_owned())
                    .collect::<Vec<_>>()
                    .join(" ")
            }));
        cx.notify();
        cx.spawn(async move |this, cx| {
            let (event_tx, event_rx) = std::sync::mpsc::channel::<OnlineSetupEvent>();
            cx.background_executor()
                .spawn(async move {
                    let result = run_online_pipeline(&program, &args, &event_tx);
                    let _ = event_tx.send(OnlineSetupEvent::Finished(result));
                })
                .detach();
            // Stream log lines into the UI while the pipeline runs. The
            // background reader merges stdout and stderr into one pipe, so
            // this loop only ever waits on the channel, never on the child.
            loop {
                match event_rx.try_recv() {
                    Ok(OnlineSetupEvent::Line(line)) => {
                        let _ = this.update(cx, |launcher, cx| {
                            launcher.setup_online_log.push(line);
                            cx.notify();
                        });
                    }
                    Ok(OnlineSetupEvent::Finished(result)) => {
                        let _ = this.update(cx, |launcher, cx| {
                            launcher.setup_online_running = false;
                            match result {
                                Ok(code) => {
                                    if code == 0 {
                                        launcher.setup_online_log.push(
                                            "Pipeline complete. Validating output...".into(),
                                        );
                                        let output_path = output.clone();
                                        let report = setup::validate_assets(&output_path);
                                        launcher.setup_report = Some(setup::PrepareReport {
                                            output: output_path,
                                            kind: setup::SourceKind::Prepared,
                                            validation: report,
                                            manufactured_files: Vec::new(),
                                        });
                                    } else {
                                        launcher.error_message = Some(format!(
                                            "Online pipeline exited with code {code}. See the log above."
                                        ));
                                    }
                                }
                                Err(error) => launcher.error_message = Some(error),
                            }
                            cx.notify();
                        });
                        break;
                    }
                    Err(std::sync::mpsc::TryRecvError::Empty) => {
                        cx.background_executor()
                            .timer(Duration::from_millis(150))
                            .await;
                    }
                    Err(std::sync::mpsc::TryRecvError::Disconnected) => {
                        let _ = this.update(cx, |launcher, cx| {
                            launcher.setup_online_running = false;
                            cx.notify();
                        });
                        break;
                    }
                }
            }
        })
        .detach();
    }

    /// "Use these assets": adopt the prepared output as the firmware dir and
    /// return to Main. Preserves the pre-Bezel auto-navigation behaviour,
    /// now behind an explicit button in the setup report.
    fn use_setup_assets(&mut self, cx: &mut Context<Self>) {
        let Some(report) = &self.setup_report else {
            return;
        };
        if !report.validation.ready {
            return;
        }
        self.config.firmware_dir = report.output.to_string_lossy().into_owned();
        self.persist();
        self.view = ActiveView::Main;
        self.setup_report = None;
        self.refresh_fast(cx);
        cx.notify();
    }

    /// Format the setup report as plain text for the clipboard.
    fn format_setup_report(&self) -> String {
        let Some(report) = &self.setup_report else {
            return String::new();
        };
        let mut text = format!("Prepared {}\n", report.output.display());
        text.push_str(&format!("Source kind: {:?}\n", report.kind));
        text.push_str(&format!(
            "Ready: {}\n",
            if report.validation.ready { "yes" } else { "no" }
        ));
        for issue in &report.validation.issues {
            text.push_str(&format!("Issue: {issue}\n"));
        }
        for warning in &report.validation.warnings {
            text.push_str(&format!("Warning: {warning}\n"));
        }
        if !report.manufactured_files.is_empty() {
            text.push_str(&format!(
                "Generated: {}\n",
                report.manufactured_files.join(", ")
            ));
        }
        text
    }

    fn pick_path(&mut self, field: PathField, cx: &mut Context<Self>) {
        let picked = match field {
            PathField::NavMap => rfd::FileDialog::new()
                .set_title("Select Nav Map Image")
                .add_filter("Disk image", &["img", "raw", "bin"])
                .pick_file(),
            PathField::Firmware => rfd::FileDialog::new()
                .set_title("Select Firmware / Assets Folder")
                .pick_folder(),
            PathField::UsbMp3 => rfd::FileDialog::new()
                .set_title("Select USB MP3 Folder")
                .pick_folder(),
            PathField::Snapshot => rfd::FileDialog::new()
                .set_title("Select Snapshot Folder")
                .pick_folder(),
            PathField::GuestHooks => rfd::FileDialog::new()
                .set_title("Select Guest Hooks Folder")
                .pick_folder(),
            PathField::SetupSource => rfd::FileDialog::new()
                .set_title("Select Authorized Extracted Wave 4 Source")
                .pick_folder(),
            PathField::SetupOutput => rfd::FileDialog::new()
                .set_title("Select New Emulator Assets Folder")
                .pick_folder(),
        };

        if let Some(path) = picked {
            let value = path.to_string_lossy().to_string();
            match field {
                PathField::Firmware => {
                    self.config.firmware_dir = value;
                    self.refresh_fast(cx);
                }
                PathField::UsbMp3 => self.config.usb_mp3_dir = value,
                PathField::NavMap => self.config.nav_map_img = value,
                PathField::Snapshot => self.config.snapshot_dir = value,
                PathField::GuestHooks => self.config.guest_hook_dir = value,
                PathField::SetupSource => {
                    self.setup_source = value;
                    self.setup_report = None;
                    self.refresh_setup_inspection(cx);
                }
                PathField::SetupOutput => self.setup_output = value,
            }
            self.error_message = None;
            self.persist();
            cx.notify();
        }
    }

    fn clear_path(&mut self, field: PathField, cx: &mut Context<Self>) {
        match field {
            PathField::Firmware => {
                self.config.firmware_dir.clear();
                self.refresh_fast(cx);
            }
            PathField::UsbMp3 => self.config.usb_mp3_dir.clear(),
            PathField::NavMap => self.config.nav_map_img.clear(),
            PathField::Snapshot => self.config.snapshot_dir.clear(),
            PathField::GuestHooks => self.config.guest_hook_dir.clear(),
            PathField::SetupSource => {
                self.setup_source.clear();
                self.setup_report = None;
                self.setup_inspection = None;
            }
            PathField::SetupOutput => self.setup_output.clear(),
        }
        self.persist();
        cx.notify();
    }

    fn start_emulator(&mut self, cx: &mut Context<Self>) {
        self.error_message = None;
        if self.checking_launch {
            return;
        }
        if self.config.arch == EmulationArch::FastUsermode {
            if !self.probing && self.fast_probe.as_ref().is_some_and(|p| p.ready) {
                self.launch_checked(None, cx);
            } else {
                self.refresh_fast(cx);
            }
            return;
        }
        let Some(path) = self.status().qemu_path else {
            return;
        };
        self.checking_launch = true;
        let root = self.repo_root.clone();
        let selected = path.clone();
        cx.spawn(async move |this, cx| {
            let health = cx.background_executor().spawn(async move {
                check_qemu_health(&selected, &root)
            }).await;
            let _ = this.update(cx, |launcher, cx| {
                launcher.checking_launch = false;
                if launcher.config.arch != EmulationArch::Native || launcher.emu_proc.is_running() || launcher.build_proc.is_running() { return; }
                launcher.qemu_health = Some(health.clone());
                cx.notify();
                match health {
                    QemuHealth::Current => launcher.launch_checked(Some(path), cx),
                    QemuHealth::Outdated(reason) | QemuHealth::MissingPatches(reason) => {
                        use rfd::{MessageButtons, MessageDialog, MessageDialogResult, MessageLevel};
                        let answer = MessageDialog::new()
                            .set_level(MessageLevel::Warning)
                            .set_title("Rebuild QEMU?")
                            .set_description(format!("{}\n\nThis QEMU may be outdated or missing NAC patches ({reason}). Rebuild with the patches included in this app and use the new build from ~/nac-qemu-native?", path.display()))
                            .set_buttons(MessageButtons::OkCancelCustom("Rebuild QEMU".into(), "Cancel".into()))
                            .show();
                        if answer == MessageDialogResult::Ok || answer == MessageDialogResult::Custom("Rebuild QEMU".into()) {
                            launcher.start_qemu_build(cx);
                        }
                    }
                }
            });
        }).detach();
    }

    fn launch_checked(&mut self, path: Option<PathBuf>, cx: &mut Context<Self>) {
        let (argv, mut env) = build_launch_command(&self.config, None);
        if let Some(path) = path {
            for key in ["NAC_QEMU", "NAC_VUC_QEMU"] {
                env.insert(key.into(), path.to_string_lossy().into_owned());
            }
        }
        if let Err(err) = self.emu_proc.spawn(&argv, &env, &self.repo_root) {
            self.error_message = Some(err);
        } else {
            self.controls.reset_vm();
            self.show_build = false;
            self.launch_instant = Some(Instant::now());
            self.was_running = true;
            self.log_scroll.scroll_to_bottom();
            self.ensure_polling(cx);
        }
        cx.notify();
    }

    fn start_qemu_build(&mut self, cx: &mut Context<Self>) {
        self.error_message = None;
        if self.emu_proc.is_running() || self.build_proc.is_running() {
            return;
        }
        let argv = build_qemu_command();
        let mut env = current_env_map();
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
            self.log_scroll.scroll_to_bottom();
            self.ensure_polling(cx);
        }
        cx.notify();
    }

    fn shutdown(&mut self) {
        self.polling = None;
        self.launch_instant = None;
        self.emu_proc.stop();
        self.build_proc.stop();
    }

    // ------------------------------------------------------------------
    // Keyboard action handlers (cmd-enter, cmd-,, cmd-k, cmd-l, esc, cmd-r)
    // ------------------------------------------------------------------

    /// ⌘↩: stop only while the emulator is running; launch only when ready.
    /// Never cancels a build and never triggers setup from the keyboard.
    fn act_launch_stop(&mut self, cx: &mut Context<Self>) {
        if self.emu_proc.is_running() {
            self.shutdown();
            cx.notify();
            return;
        }
        if self.build_proc.is_running() || self.view != ActiveView::Main {
            return;
        }
        let status = self.status();
        let fast = self.config.arch == EmulationArch::FastUsermode;
        let ready = if fast {
            status.firmware_ready
                && !self.probing
                && self.fast_probe.as_ref().is_some_and(|p| p.ready)
        } else {
            status.action_state == ActionState::Ready
        };
        if ready {
            self.start_emulator(cx);
            cx.notify();
        }
    }

    fn act_open_settings(&mut self, cx: &mut Context<Self>) {
        self.view = ActiveView::Settings;
        cx.notify();
    }

    fn act_open_controls(&mut self, cx: &mut Context<Self>) {
        self.view = ActiveView::Controls;
        cx.notify();
    }

    fn act_toggle_logs(&mut self, cx: &mut Context<Self>) {
        // N10: only toggle where a logs panel actually renders (Main and
        // Settings), so ⌘L on Controls/Setup is not an invisible state change.
        if !matches!(self.view, ActiveView::Main | ActiveView::Settings) {
            return;
        }
        self.logs_open = !self.logs_open;
        self.log_scroll.scroll_to_bottom();
        cx.notify();
    }

    fn act_back(&mut self, cx: &mut Context<Self>) {
        if self.view != ActiveView::Main {
            self.view = ActiveView::Main;
            cx.notify();
        }
    }

    fn act_recheck(&mut self, cx: &mut Context<Self>) {
        self.refresh_fast(cx);
        self.refresh_qemu_health(cx);
        cx.notify();
    }

    /// True when the Controls CAN input holds keyboard focus. Global
    /// shortcuts must yield to it: Escape clears the typed frame and Enter
    /// sends it, so the key event has to keep propagating to the input.
    fn can_input_focused(&self, window: &Window, cx: &App) -> bool {
        self.view == ActiveView::Controls
            && window
                .focused(cx)
                .is_some_and(|handle| handle != self.primary_focus)
    }

    // ------------------------------------------------------------------
    // Shared row / path components
    // ------------------------------------------------------------------

    fn path_row(
        &self,
        field: PathField,
        label: &'static str,
        path: &str,
        locked: bool,
        cx: &mut Context<Self>,
    ) -> Div {
        let empty = path.trim().is_empty();
        let hooks = matches!(field, PathField::GuestHooks);
        let empty_text = match field {
            PathField::Firmware => "Not selected",
            // N5: mockup copy for the empty Nav map value.
            PathField::NavMap => "None · navigation shows no map data",
            _ => "None",
        };
        let mut row = row(label).child(path_value(path, empty_text));
        if !empty {
            row = row.child(clickable(
                button_ghost_sm(("clear", field as usize), "Clear"),
                locked,
                cx,
                move |this, cx| this.clear_path(field, cx),
            ));
        }
        row.child(clickable(
            button_sm(
                ("choose", field as usize),
                if hooks && empty {
                    "Add…"
                } else {
                    "Choose…"
                },
            )
            .min_w(px(76.)),
            locked,
            cx,
            move |this, cx| this.pick_path(field, cx),
        ))
    }

    /// The primary action of the display well, wrapped in the focus ring and
    /// registered as the default focus target while idle.
    fn focused_primary(
        &self,
        content: impl IntoElement,
        cx: &mut Context<Self>,
        on_click: impl Fn(&mut NacLauncher, &mut Context<NacLauncher>) + 'static,
    ) -> Stateful<Div> {
        div()
            .id("primary-action")
            .track_focus(&self.primary_focus)
            .border_2()
            .border_color(rgb(GRAPHITE))
            .focus(|style| style.border_color(rgb(BACKLIGHT)))
            .rounded(px(R_BTN + 2. * FOCUS_RING_OFFSET + FOCUS_RING_W))
            .p(px(FOCUS_RING_OFFSET))
            .cursor_pointer()
            .on_click(cx.listener(move |this, _, _, cx| on_click(this, cx)))
            .child(content)
    }

    // ------------------------------------------------------------------
    // Main view: banner → readiness rail → display well → option rows
    // ------------------------------------------------------------------

    fn main_view(
        &self,
        status: &SetupStatus,
        running: bool,
        building: bool,
        cx: &mut Context<Self>,
    ) -> impl IntoElement {
        let fast = self.config.arch == EmulationArch::FastUsermode;
        let locked = running || building;
        let mode = boot_mode(&self.config);

        let mut content = div()
            .id("main-content")
            .overflow_y_scroll()
            .flex()
            .flex_col()
            .flex_1()
            .min_h_0()
            .pb(px(12.));

        if let Some(banner) = self.unified_banner(status, running, building, cx) {
            content = content.child(banner);
        }
        content = content.child(self.readiness_rail(status, running, building));
        content = content.child(self.display_well(status, running, building, cx));

        let mut rows = div()
            .flex()
            .flex_col()
            .flex_shrink_0()
            .mx(px(GUTTER))
            .mt(px(16.))
            .border_t_1()
            .border_color(rgb(RULE));
        rows = rows.child(self.assets_row(status, locked, cx));
        rows = rows.child(self.architecture_row(fast, locked, cx));
        if !fast {
            rows = rows.child(self.boot_row(&mode, locked, cx));
        }
        rows = rows.child(self.hooks_row(locked, cx));
        content = content.child(rows.when(locked, |d| d.opacity(0.5)));

        if let Some(note) = ui_logic::options_lock_note(running, building) {
            content = content.child(
                div()
                    .mx(px(GUTTER))
                    .mt(px(8.))
                    .text_size(px(TEXT_HINT))
                    .line_height(px(16.))
                    .text_color(rgb(INK3))
                    .child(note),
            );
        }
        content
    }

    /// One banner at a time, priority: fault (error message, update error,
    /// QEMU health) > update (available / downloading / installing /
    /// ready-to-relaunch) > nothing.
    fn unified_banner(
        &self,
        status: &SetupStatus,
        running: bool,
        building: bool,
        cx: &mut Context<Self>,
    ) -> Option<Div> {
        if let Some(error) = &self.error_message {
            let message = error.clone();
            return Some(banner(
                FAULT,
                message,
                None,
                div().child(
                    button_ghost_sm("banner-dismiss", "Dismiss").on_click(cx.listener(
                        |this, _, _, cx| {
                            this.error_message = None;
                            cx.notify();
                        },
                    )),
                ),
            ));
        }
        if let UpdateState::Error(err) = &self.update_state {
            let err = err.clone();
            return Some(banner(
                FAULT,
                "Update failed",
                Some(err.into()),
                div().child(button_sm("banner-retry", "Retry").on_click(cx.listener(
                    |this, _, _, cx| {
                        this.start_update_check(cx);
                    },
                ))),
            ));
        }
        let fast = self.config.arch == EmulationArch::FastUsermode;
        if !fast && !running && !building && status.firmware_ready {
            if let Some(health) = &self.qemu_health {
                let (title, detail): (String, Option<SharedString>) = match health {
                    QemuHealth::MissingPatches(reason) => (
                        format!("QEMU is missing patches ({reason})"),
                        Some("Rebuild QEMU with the patches included in this app.".into()),
                    ),
                    QemuHealth::Outdated(reason) => (
                        format!("Check QEMU before launch ({reason})"),
                        Some("The installed QEMU may be outdated.".into()),
                    ),
                    QemuHealth::Current => (String::new(), None),
                };
                if !title.is_empty() {
                    return Some(banner(
                        FAULT,
                        title,
                        detail,
                        div().child(button_sm("banner-rebuild", "Rebuild QEMU").on_click(
                            cx.listener(|this, _, _, cx| {
                                this.start_qemu_build(cx);
                            }),
                        )),
                    ));
                }
            }
        }
        match &self.update_state {
            UpdateState::Available(info) if !self.update_dismissed => {
                let info = info.clone();
                Some(banner(
                    AMBER,
                    format!("Version {} is available.", info.tag),
                    Some("Downloads and installs in the background.".into()),
                    div()
                        .flex()
                        .items_center()
                        .gap(px(8.))
                        .child(button_sm("banner-download", "Download & install").on_click(
                            cx.listener(move |this, _, _, cx| {
                                this.start_update_install(info.clone(), cx);
                            }),
                        ))
                        .child(
                            button_ghost_sm("banner-later", "Later").on_click(cx.listener(
                                |this, _, _, cx| {
                                    this.update_dismissed = true;
                                    cx.notify();
                                },
                            )),
                        ),
                ))
            }
            UpdateState::Downloading(tag) => Some(banner(
                AMBER,
                format!("Downloading {tag}…"),
                Some("Installs automatically when the download finishes.".into()),
                div(),
            )),
            UpdateState::Installing => Some(banner(
                AMBER,
                "Installing update…",
                Some("The launcher will relaunch when installation finishes.".into()),
                div(),
            )),
            UpdateState::ReadyToRelaunch => Some(banner(
                GO,
                "Update ready",
                Some("Relaunch to run the new version.".into()),
                div().child(
                    button_sm("banner-relaunch", "Relaunch").on_click(cx.listener(
                        |this, _, _, cx| {
                            this.relaunch_now(cx);
                        },
                    )),
                ),
            )),
            _ => None,
        }
    }

    fn readiness_rail(&self, status: &SetupStatus, running: bool, building: bool) -> Div {
        #[derive(Clone, Copy, PartialEq, Eq)]
        enum Step {
            Done,
            Now,
            Warn,
            Run,
            Pending,
            /// Probing in flight: spinner glyph instead of a step number (N2).
            Spin,
        }
        let fast = self.config.arch == EmulationArch::FastUsermode;
        let assets_done = status.firmware_ready;

        let step1 = if assets_done {
            Step::Done
        } else if status.action_state == ActionState::SetupRequired {
            Step::Warn
        } else {
            Step::Now
        };

        let (step2_label, step2): (String, Step) = if fast {
            let probe_ready = self.fast_probe.as_ref().is_some_and(|p| p.ready);
            if !assets_done {
                ("Fast prerequisites".to_string(), Step::Pending)
            } else if self.probing {
                // N2: spinner glyph + "Checking…" label while the probe runs.
                ("Checking Fast prerequisites…".to_string(), Step::Spin)
            } else if probe_ready {
                ("Fast prerequisites".to_string(), Step::Done)
            } else {
                ("Fast prerequisites".to_string(), Step::Warn)
            }
        } else {
            let health_bad = matches!(
                self.qemu_health,
                Some(QemuHealth::Outdated(_)) | Some(QemuHealth::MissingPatches(_))
            );
            (
                "Patched QEMU".to_string(),
                if !assets_done {
                    Step::Pending
                } else if building {
                    Step::Now
                } else if !status.qemu_ready {
                    Step::Now
                } else if health_bad {
                    Step::Warn
                } else {
                    Step::Done
                },
            )
        };

        let ready = if fast {
            assets_done && !self.probing && self.fast_probe.as_ref().is_some_and(|p| p.ready)
        } else {
            status.action_state == ActionState::Ready
        };
        let step3 = if running {
            Step::Run
        } else if ready {
            Step::Now
        } else {
            Step::Pending
        };

        fn circle(step: Step, number: &str) -> Div {
            let (border, fill, ink, glyph) = match step {
                Step::Done => (GO, GO, GRAPHITE, "✓".to_string()),
                Step::Now => (BACKLIGHT, GRAPHITE, BACKLIGHT, number.to_string()),
                Step::Warn => (AMBER, GRAPHITE, AMBER, "!".to_string()),
                Step::Run => (GO, GRAPHITE, GO, "●".to_string()),
                Step::Pending => (RULE_HI, GRAPHITE, INK3, number.to_string()),
                Step::Spin => (BACKLIGHT, GRAPHITE, BACKLIGHT, "↻".to_string()),
            };
            div()
                .size(px(16.))
                .flex_shrink_0()
                .rounded_full()
                .border_1()
                .border_color(rgb(border))
                .bg(rgb(fill))
                .flex()
                .items_center()
                .justify_center()
                .child(
                    div()
                        .font_family(MONO)
                        .text_size(px(9.))
                        .font_weight(FontWeight::SEMIBOLD)
                        .text_color(rgb(ink))
                        .child(glyph),
                )
        }

        fn label(step: Step, text: impl Into<SharedString>) -> Div {
            let color = match step {
                Step::Done => INK2,
                Step::Now | Step::Warn | Step::Spin => INK,
                Step::Run => INK2,
                Step::Pending => INK3,
            };
            div()
                .text_size(px(TEXT_ROW))
                .text_color(rgb(color))
                .whitespace_nowrap()
                .child(text.into())
        }

        fn connector(done: bool) -> Div {
            div()
                .flex_1()
                .h(px(1.))
                .mx(px(10.))
                .bg(rgb(if done { RAIL_DONE_LINK } else { RULE }))
        }

        div()
            .flex()
            .items_center()
            .flex_shrink_0()
            .mx(px(GUTTER))
            .mt(px(12.))
            .child(
                div()
                    .flex()
                    .items_center()
                    .gap(px(7.))
                    .child(circle(step1, "1"))
                    .child(label(step1, "Assets")),
            )
            .child(connector(step1 == Step::Done))
            .child(
                div()
                    .flex()
                    .items_center()
                    .gap(px(7.))
                    .child(circle(step2, "2"))
                    .child(label(step2, step2_label)),
            )
            .child(connector(step2 == Step::Done))
            .child(
                div()
                    .flex()
                    .items_center()
                    .gap(px(7.))
                    .child(circle(step3, "3"))
                    .child(label(step3, "Launch")),
            )
    }

    fn display_well(
        &self,
        status: &SetupStatus,
        running: bool,
        building: bool,
        cx: &mut Context<Self>,
    ) -> Div {
        let fast = self.config.arch == EmulationArch::FastUsermode;
        let emu_snap = self.emu_proc.snapshot();
        let build_snap = self.build_proc.snapshot();
        let mode = boot_mode(&self.config);
        let hooks = list_guest_hooks(&self.config.guest_hook_dir);
        let hooks_summary = match hooks.len() {
            0 => "no guest hooks".to_string(),
            1 => "1 guest hook".to_string(),
            n => format!("{n} guest hooks"),
        };
        let arch_summary = if fast { "Fast VM" } else { "Native ARM" };
        let summary = format!(
            "{arch_summary} · {mode} · {} memory · {hooks_summary}",
            self.config.memory
        );

        let mut well = div()
            .flex()
            .flex_col()
            .flex_shrink_0()
            .mx(px(GUTTER))
            .mt(px(14.))
            .bg(rgb(GLASS))
            .border_1()
            .border_color(rgb(RULE))
            .rounded(px(R_WELL))
            .p(px(WELL_PAD));

        fn action_row(children: Div) -> Div {
            div()
                .flex()
                .items_center()
                .gap(px(10.))
                .mt(px(12.))
                .child(children)
        }

        if running {
            let elapsed = self
                .launch_instant
                .map(|instant| ui_logic::format_elapsed(instant.elapsed()))
                .unwrap_or_else(|| "00:00".to_string());
            well =
                well.child(well_title(Some(GO), "Running"))
                    .child(well_sub(summary))
                    .child(action_row(
                        div()
                            .flex()
                            .items_center()
                            .gap(px(10.))
                            .child(
                                button_stop("well-stop", "Stop emulator").on_click(cx.listener(
                                    |this, _, _, cx| {
                                        this.shutdown();
                                        cx.notify();
                                    },
                                )),
                            )
                            .child(button("well-open-controls", "Open controls").on_click(
                                cx.listener(|this, _, _, cx| {
                                    this.view = ActiveView::Controls;
                                    cx.notify();
                                }),
                            ))
                            .child(div().flex_1())
                            .child(
                                div()
                                    .font_family(MONO)
                                    .text_size(px(TEXT_MONO))
                                    .text_color(rgb(INK3))
                                    .child(elapsed),
                            ),
                    ));
        } else if building {
            let tail = build_snap.logs.join("\n");
            let progress = ui_logic::parse_build_progress(&tail);
            let last_line = build_snap.logs.last().cloned().unwrap_or_default();
            well = well
                .child(well_title(None, "Building patched QEMU"))
                .child(well_sub(
                    "Compiles the patched QEMU binary locally. First builds take several minutes; later builds are incremental.",
                ))
                .child(progress_bar(progress.map(|(done, total)| done as f32 / total as f32)))
                .child(
                    div()
                        .flex()
                        .items_center()
                        .gap(px(8.))
                        .mt(px(6.))
                        .text_size(px(TEXT_HINT))
                        .text_color(rgb(INK3))
                        .child(
                            div()
                                .font_family(MONO)
                                .text_size(px(TEXT_MONO))
                                .truncate()
                                .child(if last_line.is_empty() {
                                    "Preparing build…".to_string()
                                } else {
                                    last_line
                                }),
                        ),
                )
                .child(action_row(div().child(
                    button("well-cancel-build", "Cancel build").on_click(
                        cx.listener(|this, _, _, cx| {
                            this.shutdown();
                            cx.notify();
                        }),
                    ),
                )));
        } else if !status.firmware_ready {
            // B1: guided Setup entry on BOTH architectures. Previously the
            // Fast branches intercepted every Fast case before the
            // action_state match, so the MissingFirmware/SetupRequired wells
            // (with "Set up assets…") never rendered on Fast and guided Setup
            // was unreachable there. On Fast the QEMU half of `action_state`
            // is meaningless (Fast prerequisites come from FastProbe), so
            // Fast always gets the first-run well here.
            if fast || status.action_state == ActionState::MissingFirmware {
                well = well
                    .child(well_title(None, "Set up your Wave 4 assets"))
                    .child(well_sub(
                        "Setup copies files from an authorized, already extracted Wave 4 tree into a new folder, then validates boot artifacts, rootfs files and runtime archives. Your source is never modified or decrypted.",
                    ))
                    .child(action_row(
                        div()
                            .flex()
                            .items_center()
                            .gap(px(10.))
                            .child(self.focused_primary(
                                button_primary("well-primary", "Set up assets…"),
                                cx,
                                |this, cx| this.open_setup(cx),
                            ))
                            .child(
                                button_ghost("well-prepared", "I already have a prepared folder")
                                    .on_click(cx.listener(|this, _, _, cx| {
                                        this.pick_path(PathField::Firmware, cx)
                                    })),
                            )
                            .child(div().flex_1())
                            .child(dump_guide_link()),
                    ));
            } else {
                let issues = status.firmware_issues.first().cloned().unwrap_or_default();
                well = well
                    .child(well_title(Some(AMBER), "Assets need setup"))
                    .child(well_sub(if issues.is_empty() {
                        "The selected asset folder is incomplete. Run guided setup to validate and finish it.".to_string()
                    } else {
                        issues
                    }))
                    .child(action_row(
                        div()
                            .flex()
                            .items_center()
                            .gap(px(10.))
                            .child(self.focused_primary(
                                button_primary("well-primary", "Set up assets…"),
                                cx,
                                |this, cx| this.open_setup(cx),
                            ))
                            .child(
                                button_ghost("well-prepared", "I already have a prepared folder")
                                    .on_click(cx.listener(|this, _, _, cx| {
                                        this.pick_path(PathField::Firmware, cx)
                                    })),
                            ),
                    ));
            }
        } else if fast && (self.probing || !self.fast_probe.as_ref().is_some_and(|p| p.ready)) {
            let probing = self.probing;
            let detail = if probing {
                "Checking Fast prerequisites…".to_string()
            } else {
                FastProbe::status(self.fast_probe.as_ref())
            };
            well = well
                .child(well_title(
                    Some(if probing { BACKLIGHT } else { AMBER }),
                    if probing {
                        "Checking Fast prerequisites…"
                    } else {
                        "Fast prerequisites"
                    },
                ))
                .child(well_sub(detail))
                .child(action_row(div().child(self.focused_primary(
                    button_primary("well-primary", "Recheck"),
                    cx,
                    |this, cx| this.refresh_fast(cx),
                ))));
        } else if fast || status.action_state == ActionState::Ready {
            // S3: the exit != 0 fault well now renders for Fast runs too
            // (previously gated on !fast); the logs drawer still auto-opens
            // on failure via the polling loop.
            if emu_snap.exit_code.is_some_and(|code| code != 0) {
                let code = emu_snap.exit_code.unwrap_or(1);
                let log_path = self.emu_proc.log_path().map(Path::to_owned);
                let mut actions =
                    div()
                        .flex()
                        .items_center()
                        .gap(px(10.))
                        .child(self.focused_primary(
                            button_primary("well-primary", "Launch again"),
                            cx,
                            |this, cx| this.start_emulator(cx),
                        ));
                if let Some(path) = log_path {
                    actions = actions.child(button_ghost("well-open-log", "Open log").on_click(
                        move |_, _, cx| {
                            cx.open_with_system(&path);
                        },
                    ));
                }
                well = well
                    .child(well_title(Some(FAULT), format!("Emulator exited with code {code}")))
                    .child(well_sub(
                        "The last run did not exit cleanly. Open the log for details, then launch again.",
                    ))
                    .child(action_row(actions));
            } else {
                let qemu_meta = if fast {
                    if self.fast_probe.as_ref().is_some_and(|p| p.ready) {
                        "Fast · ready".to_string()
                    } else {
                        "Fast · unavailable".to_string()
                    }
                } else {
                    match &self.qemu_health {
                        Some(QemuHealth::Current) => "Patched · current".to_string(),
                        Some(QemuHealth::MissingPatches(_)) | Some(QemuHealth::Outdated(_)) => {
                            "Needs rebuild".to_string()
                        }
                        None => {
                            if status.qemu_ready {
                                "Current".to_string()
                            } else {
                                "Not installed".to_string()
                            }
                        }
                    }
                };
                let launch_content = primary_styles(div()).child("Launch").child(
                    div()
                        .font_family(MONO)
                        .text_size(px(TEXT_MONO))
                        .font_weight(FontWeight::MEDIUM)
                        .text_color(rgba(0x0B162099))
                        .child("⌘↩"),
                );
                well = well
                    .child(well_title(Some(BACKLIGHT), "Ready to launch"))
                    .child(well_sub(summary))
                    .child(action_row(
                        div()
                            .flex()
                            .items_center()
                            .gap(px(10.))
                            .child(self.focused_primary(launch_content, cx, |this, cx| {
                                this.start_emulator(cx)
                            }))
                            .child(div().flex_1())
                            // N6: QEMU health/rebuild is native-only, so
                            // no Rebuild QEMU ghost on the Fast ready well.
                            .when(!fast, |d| {
                                d.child(button_ghost_sm("well-rebuild", "Rebuild QEMU").on_click(
                                    cx.listener(|this, _, _, cx| this.start_qemu_build(cx)),
                                ))
                            }),
                    ))
                    .child(meta_strip([
                        (
                            "Assets",
                            // S1: on Fast, firmware_ready is mere path
                            // detection (detect_setup_status skips
                            // validation), so never claim "Validated" —
                            // derive the label from the FastProbe result.
                            if fast {
                                if self.probing {
                                    "Checking…".to_string()
                                } else if self.fast_probe.as_ref().is_some_and(|p| p.ready) {
                                    "Probe ready".to_string()
                                } else if self.fast_probe.is_some() {
                                    "Probe failed".to_string()
                                } else {
                                    // Path detected but the probe script
                                    // is unavailable.
                                    "Folder set".to_string()
                                }
                            } else if status.firmware_ready {
                                "Validated".to_string()
                            } else {
                                "Needs setup".to_string()
                            },
                        ),
                        (if fast { "Fast" } else { "QEMU" }, qemu_meta),
                        (
                            "Last run",
                            ui_logic::format_exit_summary(emu_snap.exit_code),
                        ),
                    ]));
            }
        } else {
            // Native only: reached when assets are ready but the patched QEMU
            // is missing (ActionState::MissingQemu). The MissingFirmware /
            // SetupRequired wells moved up into the !firmware_ready branch
            // (B1), which both architectures now share.
            debug_assert_eq!(status.action_state, ActionState::MissingQemu);
            well = well
                .child(well_title(None, "Build patched QEMU"))
                .child(well_sub(
                    "The patched QEMU binary is not installed yet. Build it locally with the NAC patches included in this app.",
                ))
                .child(action_row(div().child(self.focused_primary(
                    button_primary("well-primary", "Build QEMU"),
                    cx,
                    |this, cx| this.start_qemu_build(cx),
                ))));
        }
        well
    }

    fn assets_row(&self, status: &SetupStatus, locked: bool, cx: &mut Context<Self>) -> Div {
        let firmware = status
            .firmware_path
            .as_ref()
            .and_then(|p| p.to_str())
            .unwrap_or(&self.config.firmware_dir)
            .to_string();
        let mut row = row("Assets").child(path_value(&firmware, "Not selected"));
        if !firmware.trim().is_empty() {
            row = row.child(clickable(
                button_ghost_sm("assets-clear", "Clear"),
                locked,
                cx,
                move |this, cx| this.clear_path(PathField::Firmware, cx),
            ));
        }
        // B1: Prepare… stays visible on Fast too (mockup 01) — together with
        // the well's "Set up assets…" action it keeps guided Setup reachable
        // on both architectures.
        row = row.child(clickable(
            button_ghost_sm("assets-prepare", "Prepare…"),
            locked,
            cx,
            |this, cx| this.open_setup(cx),
        ));
        row = row.child(clickable(
            button_sm("assets-choose", "Choose…").min_w(px(76.)),
            locked,
            cx,
            |this, cx| this.pick_path(PathField::Firmware, cx),
        ));
        div()
            .flex_shrink_0()
            .border_b_1()
            .border_color(rgb(RULE))
            .child(row)
            .when(!locked, |d| {
                d.child(hint(FIRMWARE_HINT).ml(px(HINT_INDENT)).mb_2())
            })
    }

    fn architecture_row(&self, fast: bool, locked: bool, cx: &mut Context<Self>) -> Div {
        let segs = segments(
            "architecture",
            EmulationArch::LABELS,
            self.config.arch.label(),
            locked,
            cx,
            |this, choice, cx| {
                this.config.arch = if choice == EmulationArch::Native.label() {
                    EmulationArch::Native
                } else {
                    this.refresh_fast(cx);
                    EmulationArch::FastUsermode
                };
            },
        );
        let mut block = div()
            .flex_shrink_0()
            .border_b_1()
            .border_color(rgb(RULE))
            .child(row("Architecture").child(segs));
        if !locked {
            block = block
                .child(
                    hint("Native runs stock ARMv7 Linux 3.10 with warm snapshots (~2 s resume).")
                        .ml(px(HINT_INDENT)),
                )
                .child(
                    hint(
                        "Fast uses a hardware-assisted Linux 6.6 VM and static qemu-arm for speed.",
                    )
                    .ml(px(HINT_INDENT)),
                )
                .child(
                    hint(
                        "macOS HVF uses software graphics over VNC. No OpenGL/virgl acceleration.",
                    )
                    .ml(px(HINT_INDENT))
                    .mb_2(),
                );
            if fast {
                let status_text = if self.probing {
                    "Checking Fast prerequisites…".to_string()
                } else {
                    FastProbe::status(self.fast_probe.as_ref())
                };
                block = block.child(
                    div()
                        .ml(px(HINT_INDENT))
                        .mb_2()
                        .text_size(px(TEXT_HINT))
                        .line_height(px(16.))
                        .text_color(rgb(if self.probing { INK3 } else { AMBER }))
                        .child(status_text),
                );
            }
        }
        block
    }

    fn boot_row(&self, mode: &str, locked: bool, cx: &mut Context<Self>) -> Div {
        let segs = segments(
            "mode",
            &["Full OS", "Light", "Resume"],
            mode,
            locked,
            cx,
            |this, choice, cx| {
                if choice == "Resume" && this.config.snapshot_dir.is_empty() {
                    this.pick_path(PathField::Snapshot, cx);
                    if this.config.snapshot_dir.is_empty() {
                        return;
                    }
                }
                this.config.light_mode = choice == "Light";
                this.config.snapshot_mode = if choice == "Resume" { "load" } else { "off" }.into();
            },
        );
        let mut block = div()
            .flex_shrink_0()
            .border_b_1()
            .border_color(rgb(RULE))
            .child(row("Boot").child(segs));
        if !locked {
            block = block.child(hint(mode_hint(mode)).ml(px(HINT_INDENT)).mb_2());
        }
        block
    }

    fn hooks_row(&self, locked: bool, cx: &mut Context<Self>) -> Div {
        let dir = self.config.guest_hook_dir.clone();
        let empty = dir.trim().is_empty();
        let hooks = list_guest_hooks(&dir);
        let value = if empty {
            path_value(&dir, "None · no guest scripts run after boot")
        } else if hooks.len() == 1 {
            div()
                .flex_1()
                .min_w_0()
                .flex()
                .items_center()
                .gap(px(4.))
                .truncate()
                .text_size(px(TEXT_ROW))
                .text_color(rgb(INK2))
                .child("1 script ·")
                .child(
                    div()
                        .font_family(MONO)
                        .text_size(px(TEXT_MONO))
                        .truncate()
                        .child(hooks[0].clone()),
                )
        } else if hooks.is_empty() {
            path_value(&dir, "None")
        } else {
            div()
                .flex_1()
                .min_w_0()
                .truncate()
                .text_size(px(TEXT_ROW))
                .text_color(rgb(INK2))
                .child(format!("{} scripts", hooks.len()))
        };
        let mut row = row("Hooks").child(value);
        if !empty {
            row = row.child(clickable(
                button_ghost_sm("hooks-clear", "Clear"),
                locked,
                cx,
                move |this, cx| this.clear_path(PathField::GuestHooks, cx),
            ));
        }
        row = row.child(clickable(
            button_sm("hooks-choose", if empty { "Add…" } else { "Choose…" }).min_w(px(76.)),
            locked,
            cx,
            |this, cx| this.pick_path(PathField::GuestHooks, cx),
        ));
        div()
            .flex_shrink_0()
            .border_b_1()
            .border_color(rgb(RULE))
            .child(row)
            .when(!locked, |d| {
                d.child(hint(HOOKS_HINT).ml(px(HINT_INDENT)).mb_2())
            })
    }

    // ------------------------------------------------------------------
    // Logs drawer
    // ------------------------------------------------------------------

    fn logs_panel(
        &self,
        snap: runner::ProcessSnapshot,
        path: Option<&Path>,
        cx: &mut Context<Self>,
    ) -> Div {
        let file_name = if self.show_build {
            "last-build.log"
        } else {
            "last-run.log"
        };
        let toggle_label = if self.logs_open {
            format!("⌄ Logs · {file_name}")
        } else {
            "› Logs".to_string()
        };
        let mut bar = div()
            .flex()
            .items_center()
            .gap(px(8.))
            .h(px(LOG_BAR_H))
            .px(px(GUTTER))
            .text_size(px(TEXT_ROW))
            .text_color(rgb(INK2))
            .child(
                div()
                    .id("logs-toggle")
                    .flex()
                    .items_center()
                    .gap(px(6.))
                    .cursor_pointer()
                    .hover(|style| style.text_color(rgb(INK)))
                    .child(toggle_label)
                    .on_click(cx.listener(|this, _, _, cx| {
                        this.logs_open = !this.logs_open;
                        this.log_scroll.scroll_to_bottom();
                        cx.notify();
                    })),
            )
            .child(div().flex_1())
            .child(kbd("⌘L"));
        if self.logs_open {
            if let Some(error) = &snap.log_error {
                bar = bar.child(div().text_color(rgb(INK3)).truncate().child(error.clone()));
            } else if let Some(path) = path {
                let path = path.to_owned();
                bar = bar.child(button_ghost_sm("logs-open", "Open log").on_click(
                    move |_, _, cx| {
                        cx.open_with_system(&path);
                    },
                ));
            }
            if !snap.logs.is_empty() {
                bar = bar.child(button_ghost_sm("logs-copy", "Copy").on_click(cx.listener(
                    |this, _, _, cx| {
                        let process = if this.show_build {
                            &this.build_proc
                        } else {
                            &this.emu_proc
                        };
                        cx.write_to_clipboard(gpui::ClipboardItem::new_string(
                            process.snapshot().logs.join("\n"),
                        ));
                    },
                )));
            }
        }
        let panel = div()
            .flex_shrink_0()
            .border_t_1()
            .border_color(rgb(RULE))
            .child(bar);
        if !self.logs_open {
            return panel;
        }
        if self.log_scroll.offset().y + self.log_scroll.max_offset().y <= px(1.) {
            self.log_scroll.scroll_to_bottom();
        }
        panel.child(
            div()
                .id("log-output")
                .h(px(LOG_BODY_H))
                .flex()
                .flex_col()
                .items_start()
                .overflow_scroll()
                .track_scroll(&self.log_scroll)
                .bg(rgb(GLASS))
                .border_t_1()
                .border_color(rgb(RULE))
                .px(px(GUTTER))
                .py(px(8.))
                .font_family(MONO)
                .text_size(px(TEXT_LOG))
                .line_height(px(16.))
                .text_color(rgb(LOG_INK))
                .whitespace_nowrap()
                .when(snap.logs.is_empty(), |d| {
                    d.child(div().text_color(rgb(INK3)).child("No output yet"))
                })
                .children(snap.logs.into_iter().map(|line| {
                    let color = match ui_logic::classify_log_line(&line) {
                        LogSeverity::Error => FAULT,
                        LogSeverity::Warn => AMBER,
                        LogSeverity::Success => GO,
                        LogSeverity::Normal => LOG_INK,
                    };
                    div().flex_shrink_0().text_color(rgb(color)).child(line)
                })),
        )
    }

    // ------------------------------------------------------------------
    // Setup view
    // ------------------------------------------------------------------

    /// Derive the "Source check" well rows from the cached inspection.
    fn source_check_items(&self) -> Vec<(CheckGlyph, String)> {
        let Some(insp) = &self.setup_inspection else {
            return Vec::new();
        };
        let mut items = Vec::new();

        // Firmware root line.
        match &insp.firmware_root {
            Some(root) => {
                let display = root.strip_prefix(&insp.source).unwrap_or(root);
                items.push((
                    CheckGlyph::Ok,
                    format!("Firmware root {}", display.display()),
                ));
            }
            None => {
                items.push((CheckGlyph::Miss, "Firmware root not found".to_string()));
            }
        }

        // Category checks: show a ✓ when the category has no missing entries,
        // otherwise the individual missing entries below carry the × detail.
        let has_auto = insp.missing.iter().any(|m| m.contains("AUTO tree"));
        let has_rootfs = insp
            .missing
            .iter()
            .any(|m| m.contains("unpacked rootfs") || m.contains("rootfs parts"));
        let has_ui = insp
            .missing
            .iter()
            .any(|m| m.contains("authorized UI input"));
        let has_boot = insp.missing.iter().any(|m| m.contains("boot input"));

        if insp.firmware_root.is_some() {
            if !has_auto && !has_rootfs {
                items.push((
                    CheckGlyph::Ok,
                    "Extracted AUTO tree and unpacked rootfs".to_string(),
                ));
            }
            if !has_ui {
                items.push((
                    CheckGlyph::Ok,
                    "Authorized UI inputs (runtime data archives)".to_string(),
                ));
            }
            if !has_boot {
                items.push((
                    CheckGlyph::Ok,
                    "Boot inputs (kernel and bootloader NBX)".to_string(),
                ));
            }
        }

        // Individual missing entries as × FAULT lines.
        for missing in &insp.missing {
            items.push((CheckGlyph::Miss, missing.clone()));
        }

        // Notes as ! AMBER lines (skip the two boilerplate safety notes).
        for note in insp.notes.iter().skip(2) {
            items.push((CheckGlyph::Warn, note.clone()));
        }

        items
    }

    fn setup_view(&self, cx: &mut Context<Self>) -> impl IntoElement {
        let busy = self.setup_running || self.setup_online_running;
        let inspection = &self.setup_inspection;
        let can_prepare = inspection.as_ref().is_some_and(|i| i.can_prepare());
        let report = &self.setup_report;

        let mut content = div()
            .id("asset-setup")
            .overflow_y_scroll()
            .flex()
            .flex_col()
            .flex_1()
            .min_h_0()
            .px(px(GUTTER));

        // Heading + intro copy.
        content = content
            .child(
                div()
                    .pt(px(14.))
                    .pb(px(4.))
                    .text_size(px(TEXT_TITLE))
                    .line_height(px(26.))
                    .font_weight(FontWeight::SEMIBOLD)
                    .text_color(rgb(INK))
                    .child("Guided asset setup"),
            )
            .child(
                div()
                    .pb(px(10.))
                    .text_size(px(TEXT_BODY))
                    .line_height(px(18.))
                    .text_color(rgb(INK2))
                    .child("Prepare from an authorized extracted Wave 4 tree or a prepared asset folder below, or download and prepare directly from the official public update using the online pipeline."),
            );

        // Source / Output rows.
        let mut rows = div()
            .flex()
            .flex_col()
            .flex_shrink_0()
            .border_t_1()
            .border_color(rgb(RULE));
        rows = rows.child(
            div()
                .when(busy, |d| d.opacity(0.5))
                .child(guided_row(
                    self.path_row(PathField::SetupSource, "Source", &self.setup_source, busy, cx),
                    "Authorized source: firmware/w4-44.07.33.32 with extracted AUTO and unpacked rootfs, or a complete prepared asset root.",
                )),
        );
        rows = rows.child(
            div()
                .when(busy, |d| d.opacity(0.5))
                .child(guided_row(
                    self.path_row(PathField::SetupOutput, "Output", &self.setup_output, busy, cx),
                    "Choose a separate empty folder. Preparation copies files and creates new emulator boot artifacts; it does not write to the source.",
                )),
        );
        content = content.child(rows);

        // Source check well (only when not showing a report).
        if report.is_none() {
            content = content.child(
                div()
                    .mt(px(14.))
                    .text_size(px(TEXT_ROW))
                    .font_weight(FontWeight::SEMIBOLD)
                    .text_color(rgb(INK2))
                    .child("Source check"),
            );
            let mut well = div()
                .flex()
                .flex_col()
                .flex_shrink_0()
                .mt(px(6.))
                .bg(rgb(GLASS))
                .border_1()
                .border_color(rgb(RULE))
                .rounded(px(R_WELL))
                .px(px(14.))
                .py(px(12.));

            match inspection {
                Some(insp) => {
                    let (dot_color, kind_text, status_text) = match insp.kind {
                        setup::SourceKind::Prepared => (
                            if insp.can_prepare() { GO } else { FAULT },
                            "Prepared asset folder",
                            if insp.can_prepare() {
                                "ready to prepare"
                            } else {
                                "incomplete"
                            },
                        ),
                        setup::SourceKind::Extracted => (
                            if insp.can_prepare() { GO } else { FAULT },
                            "Extracted Wave 4 tree",
                            if insp.can_prepare() {
                                "ready to prepare"
                            } else {
                                "missing inputs"
                            },
                        ),
                        setup::SourceKind::Unknown => {
                            (FAULT, "Unrecognized source", "not a Wave 4 tree")
                        }
                    };
                    well = well.child(
                        div()
                            .flex()
                            .items_center()
                            .gap(px(8.))
                            .pb(px(6.))
                            .child(
                                div()
                                    .size(px(8.))
                                    .flex_shrink_0()
                                    .rounded_full()
                                    .bg(rgb(dot_color)),
                            )
                            .child(
                                div()
                                    .text_size(px(TEXT_BUTTON))
                                    .font_weight(FontWeight::SEMIBOLD)
                                    .text_color(rgb(INK))
                                    .child(format!("{kind_text} · {status_text}")),
                            ),
                    );
                    for (glyph, text) in self.source_check_items() {
                        well = well.child(check_row(glyph, text));
                    }
                }
                None => {
                    well = well.child(div().text_size(px(TEXT_ROW)).text_color(rgb(INK3)).child(
                        if self.setup_source.trim().is_empty() {
                            "Choose a source folder to inspect it."
                        } else {
                            "Inspecting source…"
                        },
                    ));
                }
            }
            content = content.child(well);
        }

        // Online official-update pipeline section (only when not showing a report).
        if report.is_none() {
            content = content.child(
                div()
                    .mt(px(14.))
                    .text_size(px(TEXT_ROW))
                    .font_weight(FontWeight::SEMIBOLD)
                    .text_color(rgb(INK2))
                    .child("Online: download from the official update"),
            );
            let mut online_well = div()
                .flex()
                .flex_col()
                .flex_shrink_0()
                .mt(px(6.))
                .bg(rgb(GLASS))
                .border_1()
                .border_color(rgb(RULE))
                .rounded(px(R_WELL))
                .px(px(14.))
                .py(px(12.));
            online_well = online_well.child(
                div()
                    .text_size(px(TEXT_HINT))
                    .line_height(px(16.))
                    .text_color(rgb(INK3))
                    .child("Downloads the official Wave 4 44.07.33.32 update tar (~6.3 GB) from the public Stellantis CDN, verifies its SHA-256, extracts it, decrypts the S/MIME SWL files with the public community WAVE4 key, unpacks the UBIFS rootfs, and prepares the assets into the Output folder above. Requires python3, openssl, curl, and ubi_reader (pip3 install ubi_reader). See docs/DUMP.md for the full guide."),
            );
            if self.setup_online_running {
                online_well = online_well
                    .child(
                        div()
                            .mt(px(8.))
                            .text_size(px(TEXT_BODY))
                            .text_color(rgb(INK))
                            .child("Online pipeline running…"),
                    )
                    .child(progress_bar(None));
            }
            if !self.setup_online_log.is_empty() {
                let log_text = self
                    .setup_online_log
                    .iter()
                    .rev()
                    .take(20)
                    .rev()
                    .cloned()
                    .collect::<Vec<_>>()
                    .join("\n");
                online_well = online_well.child(
                    div()
                        .mt(px(8.))
                        .p(px(8.))
                        .bg(rgb(GRAPHITE))
                        .rounded(px(6.))
                        .text_size(px(TEXT_HINT))
                        .text_color(rgb(INK3))
                        .font_family("Menlo")
                        .line_height(px(14.))
                        .child(log_text),
                );
            }
            online_well = online_well.child(
                div().mt(px(10.)).child(
                    button_primary(
                        "run-online-setup",
                        "Download && prepare from official update",
                    )
                    .opacity(
                        if self.setup_online_running || self.setup_output.trim().is_empty() {
                            0.45
                        } else {
                            1.0
                        },
                    )
                    .on_click(cx.listener(|this, _, _, cx| {
                        this.start_online_setup(cx);
                    })),
                ),
            );
            content = content.child(online_well);
        }

        // Preparing state.
        if busy {
            let (busy_title, busy_hint) = if self.setup_online_running {
                (
                    "Downloading && preparing from official update…",
                    "The 6.3 GB download, decryption, and UBIFS unpack can take 30-60 minutes. Progress appears in the online log above.",
                )
            } else {
                (
                    "Preparing assets…",
                    "Large rootfs and UI copies can take several minutes.",
                )
            };
            content = content
                .child(
                    div()
                        .mt(px(14.))
                        .text_size(px(TEXT_BODY))
                        .text_color(rgb(INK))
                        .child(busy_title),
                )
                .child(
                    div()
                        .mt(px(4.))
                        .text_size(px(TEXT_HINT))
                        .line_height(px(16.))
                        .text_color(rgb(INK3))
                        .child(busy_hint),
                )
                .child(progress_bar(None));
        }

        // Error banner.
        if let Some(error) = &self.error_message {
            // N3: cancel banner()'s own mx(GUTTER) like the report banner
            // below, so the error banner is not double-indented inside the
            // already-padded setup body.
            content = content.child(div().mt(px(12.)).mx(px(-(GUTTER))).child(banner(
                FAULT,
                error.clone(),
                None,
                div().child(button_ghost_sm("setup-error-dismiss", "Dismiss").on_click(
                    cx.listener(|this, _, _, cx| {
                        this.error_message = None;
                        cx.notify();
                    }),
                )),
            )));
        }

        // Report state.
        if let Some(report) = report {
            let ready = report.validation.ready;
            let issue_count = report.validation.issues.len();

            // Banner.
            let (banner_color, banner_title, banner_detail) = if ready {
                (
                    GO,
                    "Assets ready".to_string(),
                    Some("All boot artifacts, rootfs files and runtime archives validated.".into()),
                )
            } else {
                (
                    FAULT,
                    format!(
                        "Prepared, but {issue_count} file{} {} missing.",
                        if issue_count == 1 { "" } else { "s" },
                        if issue_count == 1 { "is" } else { "are" },
                    ),
                    Some("Launch stays disabled until these are in place.".into()),
                )
            };
            // banner() applies its own mx(20) margin; inside the setup body
            // (which already has px(GUTTER)) we wrap it to cancel that out.
            content = content.child(div().mx(px(-(GUTTER))).child(banner(
                banner_color,
                banner_title,
                banner_detail,
                div(),
            )));

            // Prep report well.
            // S9: build the rootfs dir from setup.rs's own constants instead
            // of a duplicated string literal, so the two cannot drift.
            let rootfs_dir = setup::rootfs_dir(&report.output.join(setup::FW_REL));
            let mut well = div()
                .flex()
                .flex_col()
                .flex_shrink_0()
                .mt(px(12.))
                .bg(rgb(GLASS))
                .border_1()
                .border_color(rgb(RULE))
                .rounded(px(R_WELL))
                .px(px(14.))
                .py(px(12.))
                .child(
                    div()
                        .pb(px(6.))
                        .text_size(px(TEXT_BUTTON))
                        .font_weight(FontWeight::SEMIBOLD)
                        .text_color(rgb(INK))
                        .child(format!(
                            "Prep report · {}",
                            ui_logic::shorten_home_path(
                                &report.output.to_string_lossy(),
                                dirs::home_dir().as_deref()
                            )
                        )),
                );

            for issue in &report.validation.issues {
                well = well.child(check_row(
                    CheckGlyph::Miss,
                    ui_logic::shorten_setup_issue(issue, Some(&rootfs_dir)),
                ));
            }
            if !report.manufactured_files.is_empty() {
                well = well.child(check_row(
                    CheckGlyph::Warn,
                    format!(
                        "Generated {} boot artifact{}: {}",
                        report.manufactured_files.len(),
                        if report.manufactured_files.len() == 1 {
                            ""
                        } else {
                            "s"
                        },
                        report.manufactured_files.join(", ")
                    ),
                ));
            }
            for warning in &report.validation.warnings {
                well = well.child(check_row(CheckGlyph::Warn, warning.clone()));
            }
            content = content.child(well);

            // Recovery / next-step copy.
            if !ready {
                content = content.child(
                    div()
                        .mt(px(12.))
                        .text_size(px(TEXT_BODY))
                        .line_height(px(18.))
                        .text_color(rgb(INK2))
                        .child("Re-extract the rootfs from your authorized source so these libraries are present, then run Prepare again into the same output."),
                );
            }
            content = content.child(
                div()
                    .mt(px(8.))
                    .text_size(px(TEXT_HINT))
                    .line_height(px(16.))
                    .text_color(rgb(INK3))
                    .child("Source archives are staged first. A prepared source's emulator-rt is copied before public app fallback; any missing runtime pieces are reported before Launch."),
            );

            // Actions row.
            let report_text = self.format_setup_report();
            let mut actions = div()
                .flex()
                .items_center()
                .justify_end()
                .gap(px(8.))
                .mt(px(16.))
                .pb(px(16.))
                .child(button_ghost("setup-copy-report", "Copy report").on_click(
                    move |_, _, cx: &mut gpui::App| {
                        cx.write_to_clipboard(gpui::ClipboardItem::new_string(report_text.clone()));
                    },
                ))
                .child(
                    button("setup-dump-guide", "Open dump guide ↗")
                        .on_click(|_, _, cx| cx.open_url(DUMP_GUIDE_URL)),
                );
            if ready {
                // S5: the setup primary carries the default focus ring, same
                // as the Main well primary (full per-control focus rings/tab
                // order remain a documented deferred limitation).
                actions = actions.child(self.focused_primary(
                    button_primary("setup-use-assets", "Use these assets"),
                    cx,
                    |this, cx| this.use_setup_assets(cx),
                ));
            } else {
                actions = actions.child(self.focused_primary(
                    button_primary("setup-prepare-again", "Prepare again"),
                    cx,
                    |this, cx| this.start_setup(cx),
                ));
            }
            content = content.child(actions);
        } else if !busy {
            // Pre-report action row: Back + Prepare assets.
            let missing_hint = inspection.as_ref().and_then(|insp| {
                if insp.can_prepare() {
                    None
                } else {
                    insp.missing.first().cloned()
                }
            });
            content = content.child(
                div()
                    .flex()
                    .items_center()
                    .justify_between()
                    .w_full()
                    .gap(px(8.))
                    .mt(px(16.))
                    .pb(px(16.))
                    .child(button_ghost("setup-back", "Back").on_click(cx.listener(
                        |this, _, _, cx| {
                            this.view = ActiveView::Main;
                            cx.notify();
                        },
                    )))
                    .child(div().flex_1())
                    .when_some(missing_hint, |d, hint_text| {
                        d.child(
                            div()
                                .text_size(px(TEXT_HINT))
                                .text_color(rgb(FAULT))
                                .truncate()
                                .child(hint_text),
                        )
                    })
                    .child(if can_prepare {
                        // S5: default-focused primary on Setup, mirroring Main.
                        self.focused_primary(
                            button_primary("run-setup", "Prepare assets"),
                            cx,
                            |this, cx| this.start_setup(cx),
                        )
                    } else {
                        button_primary("run-setup", "Prepare assets").opacity(0.45)
                    }),
            );
        }

        content
    }

    // ------------------------------------------------------------------
    // Settings view
    // ------------------------------------------------------------------

    fn settings_view(
        &self,
        running: bool,
        building: bool,
        cx: &mut Context<Self>,
    ) -> impl IntoElement {
        let cfg = &self.config;
        let fast = cfg.arch == EmulationArch::FastUsermode;

        fn section_header(label: &'static str) -> Div {
            div()
                .pt(px(14.))
                .pb(px(4.))
                .text_size(px(TEXT_ROW))
                .font_weight(FontWeight::SEMIBOLD)
                .text_color(rgb(INK2))
                .child(label)
        }

        /// One settings toggle row: key column label, consequence text,
        /// toggle switch on the right.
        fn toggle_row(
            id: &'static str,
            label: &'static str,
            consequence: &'static str,
            active: bool,
            cx: &mut Context<NacLauncher>,
            access: fn(&mut LauncherConfig) -> &mut bool,
        ) -> Stateful<Div> {
            div()
                .id(id)
                .flex()
                .items_center()
                .w_full()
                .gap(px(KEY_GAP))
                .min_h(px(ROW_H))
                .border_b_1()
                .border_color(rgb(RULE))
                .cursor_pointer()
                .child(
                    div()
                        .w(px(KEY_W))
                        .flex_shrink_0()
                        .text_size(px(TEXT_ROW))
                        .font_weight(FontWeight::MEDIUM)
                        .text_color(rgb(INK2))
                        .child(label),
                )
                .child(
                    div()
                        .flex_1()
                        .min_w_0()
                        .truncate()
                        .text_size(px(TEXT_ROW))
                        .text_color(rgb(INK3))
                        .child(consequence),
                )
                .child(
                    div()
                        .w(px(30.))
                        .h(px(18.))
                        .flex_shrink_0()
                        .rounded_full()
                        .p(px(2.))
                        .flex()
                        .bg(rgb(if active { BACKLIGHT } else { RULE_HI }))
                        .when(active, |d| d.justify_end())
                        .child(div().size(px(14.)).rounded_full().bg(rgb(if active {
                            BACKLIGHT_INK
                        } else {
                            0xaab2ba
                        }))),
                )
                .on_click(cx.listener(move |this, _, _, cx| {
                    let value = access(&mut this.config);
                    *value = !*value;
                    this.persist();
                    cx.notify();
                }))
        }

        let mut content = div()
            .id("settings")
            .size_full()
            .overflow_y_scroll()
            .flex()
            .flex_col()
            .px(px(GUTTER));

        // Fast-arch hint.
        if fast {
            content = content.child(
                hint("Fast uses only Memory and Headless here. Other settings apply to Native.")
                    .pt(px(10.)),
            );
        }

        // --- Media and maps ---
        content = content.child(section_header("Media and maps"));
        content = content.child(
            div()
                .flex_shrink_0()
                .border_t_1()
                .border_color(rgb(RULE))
                .child(guided_row(
                    self.path_row(PathField::UsbMp3, "USB MP3", &cfg.usb_mp3_dir, false, cx),
                    "Folder of MP3 files mounted as a virtual USB stick.",
                ))
                .child(guided_row(
                    self.path_row(PathField::NavMap, "Nav map", &cfg.nav_map_img, false, cx),
                    "Optional read-only TomTom map image (.img, .raw or .bin).",
                )),
        );

        // --- Snapshot and memory ---
        content = content.child(section_header("Snapshot and memory"));
        let mut snap_rows = div()
            .flex_shrink_0()
            .border_t_1()
            .border_color(rgb(RULE))
            .child(guided_row(
                self.path_row(
                    PathField::Snapshot,
                    "Snapshot",
                    &cfg.snapshot_dir,
                    false,
                    cx,
                ),
                "Folder used to save or resume a ~2 s native HOME snapshot.",
            ));
        if !cfg.snapshot_dir.is_empty() {
            snap_rows = snap_rows.child(guided_row(
                // N5: mockup 07 shows Off/Save/Load; the stored config values
                // stay lowercase ("off"/"save"/"load"), mapped at the edges.
                row("Snapshot mode").child(segments(
                    "snapshot",
                    &["Off", "Save", "Load"],
                    match cfg.snapshot_mode.as_str() {
                        "save" => "Save",
                        "load" => "Load",
                        _ => "Off",
                    },
                    false,
                    cx,
                    |this, value, _| this.config.snapshot_mode = value.to_lowercase(),
                )),
                "Off = normal boot · Save = capture snapshot · Load = resume fast.",
            ));
        }
        snap_rows = snap_rows.child(guided_row(
            row("Memory").child(segments(
                "memory",
                VALID_MEMORY_OPTIONS,
                &cfg.memory,
                false,
                cx,
                |this, value, _| this.config.memory = value.into(),
            )),
            "Guest RAM allocated to the emulated head unit.",
        ));
        content = content.child(snap_rows);

        // --- Display and audio ---
        content = content.child(section_header("Display and audio"));
        content = content.child(
            div()
                .flex_shrink_0()
                .border_t_1()
                .border_color(rgb(RULE))
                .child(toggle_row(
                    "toggle-audio",
                    "Live audio",
                    "Route guest audio to this Mac",
                    cfg.audio_live,
                    cx,
                    |c| &mut c.audio_live,
                ))
                .child(toggle_row(
                    "toggle-fit",
                    "Fit window",
                    "Scale the head-unit display to the screen",
                    cfg.fit_to_screen,
                    cx,
                    |c| &mut c.fit_to_screen,
                ))
                .child(toggle_row(
                    "toggle-headless",
                    "Headless",
                    "No display window; drive via controls and logs",
                    cfg.headless,
                    cx,
                    |c| &mut c.headless,
                )),
        );

        // --- Bottom action row ---
        content = content
            .child(
                div()
                    .flex()
                    .items_center()
                    .gap(px(12.))
                    .mt(px(16.))
                    .child(
                        button_ghost_sm("reset", "Reset defaults").on_click(cx.listener(
                            |this, _, _, cx| {
                                this.config = reset_defaults(Some(&this.config_path));
                                this.error_message = None;
                                cx.notify();
                            },
                        )),
                    )
                    .child(div().flex_1())
                    .child(
                        div()
                            .text_size(px(TEXT_HINT))
                            .text_color(rgb(INK3))
                            .child("Saved automatically · applies on next launch"),
                    )
                    .child(
                        button_sm("build", if building { "Stop" } else { "Build QEMU" })
                            .when(running, |b| b.opacity(0.5).cursor_default())
                            .when(!running, |b| {
                                b.on_click(cx.listener(|this, _, _, cx| {
                                    if this.build_proc.is_running() {
                                        this.shutdown();
                                        cx.notify();
                                    } else {
                                        this.start_qemu_build(cx);
                                    }
                                }))
                            }),
                    ),
            )
            .child(
                hint("Build QEMU compiles the patched QEMU 11.1.4 binary locally.")
                    .mt(px(6.))
                    .mb(px(16.)),
            );

        content
    }
}

const FIRMWARE_HINT: &str = "Select a validated asset root, or choose Prepare… to import authorized extracted files into a new folder.";
const HOOKS_HINT: &str = "Optional folder of *.sh scripts that run in RAM after boot.";

fn boot_mode(config: &LauncherConfig) -> String {
    match (
        config.snapshot_mode.as_str(),
        config.snapshot_dir.is_empty(),
    ) {
        ("load", false) => "Resume".to_string(),
        ("save", false) => "Full OS".to_string(),
        _ if config.light_mode => "Light".to_string(),
        _ => "Full OS".to_string(),
    }
}

fn mode_hint(mode: &str) -> &'static str {
    match mode {
        "Resume" => "Resumes your saved HOME snapshot in about 2 seconds.",
        "Light" => "Boots faster by skipping the SWL installer and MirrorLink.",
        _ => "Boots the unmodified system with all 7 apps in about 5 minutes.",
    }
}

// ---------------------------------------------------------------------------
// Shared components (Bezel design system)
// ---------------------------------------------------------------------------

/// Mono key hint, e.g. `⌘K` in the header or `⌘L` in the logs bar.
fn kbd(text: &'static str) -> Div {
    div()
        .font_family(MONO)
        .text_size(px(TEXT_MONO))
        .text_color(rgb(INK3))
        .child(text)
}

fn hint(text: impl Into<SharedString>) -> Div {
    div()
        .text_size(px(TEXT_HINT))
        .line_height(px(16.))
        .text_color(rgb(INK3))
        .child(text.into())
}

fn guided_row(controls: Div, help: &'static str) -> Div {
    div()
        .flex_shrink_0()
        .border_b_1()
        .border_color(rgb(RULE))
        .child(controls)
        .child(hint(help).ml(px(HINT_INDENT)).mb_2())
}

/// One option row: 104px key column, 10px gap, value column fills the rest.
fn row(label: &'static str) -> Div {
    div()
        .flex()
        .items_center()
        .w_full()
        .gap(px(KEY_GAP))
        .min_h(px(ROW_H))
        .child(
            div()
                .w(px(KEY_W))
                .flex_shrink_0()
                .text_size(px(TEXT_ROW))
                .font_weight(FontWeight::MEDIUM)
                .text_color(rgb(INK2))
                .child(label),
        )
}

/// Mono path value for a row; empty paths show a meaning statement in INK3.
fn path_value(path: &str, empty_text: &'static str) -> Div {
    let empty = path.trim().is_empty();
    let text = if empty {
        empty_text.to_string()
    } else {
        let shortened = ui_logic::shorten_home_path(path, dirs::home_dir().as_deref());
        let count = shortened.chars().count();
        if count > 36 {
            format!(
                "…{}",
                shortened.chars().skip(count - 35).collect::<String>()
            )
        } else {
            shortened
        }
    };
    div()
        .flex_1()
        .min_w_0()
        .truncate()
        .font_family(MONO)
        .text_size(px(TEXT_MONO))
        .text_color(rgb(if empty { INK3 } else { INK2 }))
        .child(text)
}

/// Attach a click listener unless the row is locked (running/building).
fn clickable(
    button: Stateful<Div>,
    locked: bool,
    cx: &mut Context<NacLauncher>,
    on_click: impl Fn(&mut NacLauncher, &mut Context<NacLauncher>) + 'static,
) -> Stateful<Div> {
    if locked {
        button
    } else {
        button.on_click(cx.listener(move |this, _, _, cx| on_click(this, cx)))
    }
}

/// Default button: BEZEL bg, RULE_HI border, INK label, 30h.
fn button(id: impl Into<gpui::ElementId>, label: impl Into<SharedString>) -> Stateful<Div> {
    div()
        .id(id)
        .flex()
        .items_center()
        .justify_center()
        .gap(px(6.))
        .h(px(BUTTON_H))
        .px(px(12.))
        .rounded(px(R_BTN))
        .bg(rgb(BEZEL))
        .border_1()
        .border_color(rgb(RULE_HI))
        .text_size(px(TEXT_BUTTON))
        .font_weight(FontWeight::MEDIUM)
        .text_color(rgb(INK))
        .cursor_pointer()
        .hover(|style| style.bg(rgb(RULE)))
        .child(label.into())
}

fn button_sm(id: impl Into<gpui::ElementId>, label: impl Into<SharedString>) -> Stateful<Div> {
    button(id, label)
        .h(px(SMALL_H))
        .px(px(10.))
        .text_size(px(TEXT_ROW))
}

fn button_ghost(id: impl Into<gpui::ElementId>, label: impl Into<SharedString>) -> Stateful<Div> {
    button(id, label)
        .bg(rgba(0))
        .border_color(rgba(0))
        .text_color(rgb(INK2))
        .hover(|style| style.text_color(rgb(INK)).bg(rgba(0)))
}

fn button_ghost_sm(
    id: impl Into<gpui::ElementId>,
    label: impl Into<SharedString>,
) -> Stateful<Div> {
    button_ghost(id, label)
        .h(px(SMALL_H))
        .px(px(10.))
        .text_size(px(TEXT_ROW))
}

/// Primary button visual styles on a plain (non-interactive) div; used to
/// compose the Launch button's label + key hint inside the focus ring.
fn primary_styles(d: Div) -> Div {
    d.flex()
        .items_center()
        .justify_center()
        .gap(px(6.))
        .h(px(PRIMARY_H))
        .px(px(18.))
        .rounded(px(R_BTN))
        .bg(rgb(BACKLIGHT))
        .text_size(px(13.))
        .font_weight(FontWeight::SEMIBOLD)
        .text_color(rgb(BACKLIGHT_INK))
}

fn button_primary(id: impl Into<gpui::ElementId>, label: impl Into<SharedString>) -> Stateful<Div> {
    div()
        .id(id)
        .flex()
        .items_center()
        .justify_center()
        .gap(px(6.))
        .h(px(PRIMARY_H))
        .px(px(18.))
        .rounded(px(R_BTN))
        .bg(rgb(BACKLIGHT))
        .text_size(px(13.))
        .font_weight(FontWeight::SEMIBOLD)
        .text_color(rgb(BACKLIGHT_INK))
        .child(label.into())
}

fn button_stop(id: impl Into<gpui::ElementId>, label: impl Into<SharedString>) -> Stateful<Div> {
    div()
        .id(id)
        .flex()
        .items_center()
        .justify_center()
        .gap(px(6.))
        .h(px(PRIMARY_H))
        .px(px(18.))
        .rounded(px(R_BTN))
        .bg(rgba(0))
        .border_1()
        .border_color(rgb(STOP_BORDER))
        .text_size(px(13.))
        .font_weight(FontWeight::SEMIBOLD)
        .text_color(rgb(STOP_TEXT))
        .cursor_pointer()
        .hover(|style| style.border_color(rgb(STOP_TEXT)))
        .child(label.into())
}

fn segments(
    id: &'static str,
    options: &'static [&'static str],
    selected: &str,
    locked: bool,
    cx: &mut Context<NacLauncher>,
    change: fn(&mut NacLauncher, &str, &mut Context<NacLauncher>),
) -> Div {
    div()
        .flex()
        .bg(rgb(GLASS))
        .border_1()
        .border_color(rgb(RULE))
        .rounded(px(R_BTN))
        .p(px(2.))
        .children(options.iter().enumerate().map(|(i, &label)| {
            let is_selected = label == selected;
            let segment = div()
                .id((id, i))
                .flex()
                .items_center()
                .justify_center()
                .min_w(px(62.))
                .h(px(24.))
                .px(px(11.))
                .rounded(px(R_THUMB))
                .text_size(px(TEXT_ROW))
                .text_color(rgb(if is_selected { INK } else { INK2 }))
                .when(is_selected, |d| {
                    d.bg(rgb(RULE_HI)).font_weight(FontWeight::MEDIUM)
                })
                .when(!locked, |d| {
                    d.cursor_pointer().hover(|style| style.text_color(rgb(INK)))
                })
                .child(label);
            if locked {
                segment
            } else {
                segment.on_click(cx.listener(move |this, _, _, cx| {
                    change(this, label, cx);
                    this.persist();
                    cx.notify();
                }))
            }
        }))
}

/// Single prioritized banner: tinted fill + border, status dot, title,
/// optional detail line and an action area.
fn banner(
    color: u32,
    title: impl Into<SharedString>,
    detail: Option<SharedString>,
    actions: Div,
) -> Div {
    div()
        .flex()
        .items_center()
        .gap(px(10.))
        .flex_shrink_0()
        .mx(px(GUTTER))
        .mt(px(12.))
        .px(px(12.))
        .py(px(10.))
        .rounded(px(R_BANNER))
        .bg(rgba(banner_fill_rgba(color)))
        .border_1()
        .border_color(rgba(banner_border_rgba(color)))
        .child(
            div()
                .size(px(8.))
                .flex_shrink_0()
                .rounded_full()
                .bg(rgb(color)),
        )
        .child(
            div()
                .flex_1()
                .min_w_0()
                .flex()
                .flex_col()
                .gap(px(2.))
                .child(
                    div()
                        .text_size(px(TEXT_BUTTON))
                        .font_weight(FontWeight::SEMIBOLD)
                        .text_color(rgb(INK))
                        .child(title.into()),
                )
                .when_some(detail, |d, detail| {
                    d.child(
                        div()
                            .text_size(px(TEXT_HINT))
                            .line_height(px(16.))
                            .text_color(rgb(INK2))
                            .child(detail),
                    )
                }),
        )
        .child(actions)
}

/// Display well title row: optional flat status dot + 20px semibold title.
fn well_title(dot: Option<u32>, title: impl Into<SharedString>) -> Div {
    div()
        .flex()
        .items_center()
        .gap(px(8.))
        .when_some(dot, |d, color| {
            d.child(
                div()
                    .size(px(8.))
                    .flex_shrink_0()
                    .rounded_full()
                    .bg(rgb(color)),
            )
        })
        .child(
            div()
                .text_size(px(TEXT_TITLE))
                .line_height(px(26.))
                .font_weight(FontWeight::SEMIBOLD)
                .text_color(rgb(INK))
                .child(title.into()),
        )
}

fn well_sub(text: impl Into<SharedString>) -> Div {
    div()
        .mt(px(4.))
        .text_size(px(TEXT_BODY))
        .line_height(px(18.))
        .text_color(rgb(INK2))
        .child(text.into())
}

/// Meta strip at the bottom of the display well: label/value pairs.
fn meta_strip(items: [(&'static str, String); 3]) -> Div {
    div()
        .flex()
        .gap(px(18.))
        .mt(px(14.))
        .pt(px(12.))
        .border_t_1()
        .border_color(rgb(RULE))
        .children(items.into_iter().map(|(label, value)| {
            div()
                .flex()
                .flex_col()
                .gap(px(2.))
                .child(
                    div()
                        .text_size(px(TEXT_HINT))
                        .text_color(rgb(INK3))
                        .child(label),
                )
                .child(
                    div()
                        .text_size(px(TEXT_ROW))
                        .font_weight(FontWeight::MEDIUM)
                        .text_color(rgb(INK))
                        .child(value),
                )
        }))
}

/// 4px progress bar. `Some(fraction)` renders a determinate fill (parsed from
/// the build log's `[n/N]`); `None` renders an empty track with a "Working…"
/// caption — an honest indeterminate state, never a fake fixed fill (S2: the
/// old code rendered a static 30% fill that read as determinate progress).
fn progress_bar(fraction: Option<f32>) -> Div {
    let track = div()
        .h(px(4.))
        .w_full()
        .rounded_full()
        .bg(rgb(RULE))
        .overflow_hidden()
        .mt(px(10.));
    match fraction {
        Some(f) => track.child(
            div()
                .h_full()
                .w(relative(f.clamp(0.0, 1.0)))
                .rounded_full()
                .bg(rgb(BACKLIGHT)),
        ),
        None => div().flex().flex_col().child(track).child(
            div()
                .mt(px(4.))
                .text_size(px(TEXT_HINT))
                .line_height(px(16.))
                .text_color(rgb(INK3))
                .child("Working…"),
        ),
    }
}

fn dump_guide_link() -> Stateful<Div> {
    div()
        .id("dump-guide-link")
        .cursor_pointer()
        .text_size(px(TEXT_ROW))
        .text_color(rgb(BACKLIGHT))
        .hover(|style| style.text_color(rgb(INK)))
        .child("Dump guide ↗")
        .on_click(|_, _, cx| cx.open_url(DUMP_GUIDE_URL))
}

/// Glyph kind for a check-list row: ✓ GO / × FAULT / ! AMBER.
#[derive(Clone, Copy, PartialEq, Eq)]
enum CheckGlyph {
    Ok,
    Miss,
    Warn,
}

/// One row in a check list: 14px glyph column + flexible text.
fn check_row(glyph: CheckGlyph, text: impl Into<SharedString>) -> Div {
    let (color, glyph_str) = match glyph {
        CheckGlyph::Ok => (GO, "✓"),
        CheckGlyph::Miss => (FAULT, "×"),
        CheckGlyph::Warn => (AMBER, "!"),
    };
    div()
        .flex()
        .gap(px(10.))
        .py(px(3.))
        .items_baseline()
        .child(
            div()
                .w(px(14.))
                .flex_shrink_0()
                .text_center()
                .font_weight(FontWeight::BOLD)
                .text_size(px(TEXT_BUTTON))
                .text_color(rgb(color))
                .child(glyph_str),
        )
        .child(
            div()
                .flex_1()
                .min_w_0()
                .text_size(px(TEXT_BUTTON))
                .line_height(px(16.))
                .text_color(rgb(INK2))
                .child(text.into()),
        )
}

fn header_button(
    id: &'static str,
    label: &'static str,
    key_hint: &'static str,
    on_click: impl Fn(&gpui::ClickEvent, &mut Window, &mut App) + 'static,
) -> Stateful<Div> {
    div()
        .id(id)
        .flex()
        .items_center()
        .gap(px(6.))
        .h(px(26.))
        .px(px(10.))
        .rounded(px(6.))
        .cursor_pointer()
        .text_size(px(TEXT_ROW))
        .text_color(rgb(INK2))
        .hover(|style| style.text_color(rgb(INK)).bg(rgb(BEZEL)))
        .child(label)
        .child(kbd(key_hint))
        .on_click(on_click)
}

fn footer_link(id: &'static str, label: &'static str, url: &'static str) -> Stateful<Div> {
    div()
        .id(id)
        .cursor_pointer()
        .hover(|style| style.text_color(rgb(INK)))
        .child(label)
        .on_click(move |_, _, cx| cx.open_url(url))
}

impl Render for NacLauncher {
    fn render(&mut self, window: &mut Window, cx: &mut Context<Self>) -> impl IntoElement {
        let settings = self.view == ActiveView::Settings;
        let controls = self.view == ActiveView::Controls;
        let setup = self.view == ActiveView::Setup;
        let main = self.view == ActiveView::Main;
        let running = self.emu_proc.is_running();
        let building = self.build_proc.is_running();
        let status = self.status();

        // Default focus policy: the primary action is focused on Main and
        // Setup when idle; no default focus while running, building or
        // preparing, so Enter can never trigger Stop or Cancel.
        let idle_primary = (main || setup)
            && !running
            && !building
            && !self.setup_running
            && !self.setup_online_running;
        if idle_primary && !self.focus_armed {
            self.primary_focus.focus(window, cx);
            self.focus_armed = true;
        } else if !idle_primary {
            self.focus_armed = false;
        }

        let body = if controls {
            self.controls_view(cx).into_any_element()
        } else if settings {
            self.settings_view(running, building, cx).into_any_element()
        } else if setup {
            self.setup_view(cx).into_any_element()
        } else {
            self.main_view(&status, running, building, cx)
                .into_any_element()
        };

        // Compute controls status before borrowing self for the process snapshot.
        let controls_status = if controls {
            Some(self.controls_connection_status())
        } else {
            None
        };
        let bsi_endpoint = if controls {
            self.bsi_server_endpoint()
        } else {
            None
        };

        let process = if self.show_build {
            &self.build_proc
        } else {
            &self.emu_proc
        };
        let snap = process.snapshot();

        let title = if controls {
            "Controls"
        } else if settings {
            "Settings"
        } else if setup {
            "Asset setup"
        } else {
            APP_TITLE
        };
        let header = div()
            .flex()
            .items_center()
            .gap(px(10.))
            .h(px(HEADER_H))
            .flex_shrink_0()
            .px(px(GUTTER))
            .border_b_1()
            .border_color(rgb(RULE))
            .when(main, |d| {
                d.child(gpui::img(self.icon.clone()).size(px(20.)).rounded(px(5.)))
            })
            .when(!main, |d| {
                d.child(
                    div()
                        .id("back")
                        .flex()
                        .items_center()
                        .gap(px(6.))
                        .cursor_pointer()
                        .text_size(px(TEXT_ROW))
                        .text_color(rgb(INK2))
                        .hover(|style| style.text_color(rgb(INK)))
                        .child("← Back")
                        .child(kbd("esc"))
                        .on_click(cx.listener(|this, _, _, cx| {
                            this.view = ActiveView::Main;
                            cx.notify();
                        })),
                )
            })
            .child(
                div()
                    .text_size(px(13.))
                    .font_weight(FontWeight::SEMIBOLD)
                    .text_color(rgb(INK))
                    .child(title),
            )
            .child(div().flex_1())
            .when(main, |d| {
                d.child(header_button(
                    "header-controls",
                    "Controls",
                    "⌘K",
                    cx.listener(|this, _, _, cx| {
                        this.view = ActiveView::Controls;
                        cx.notify();
                    }),
                ))
                .child(header_button(
                    "header-settings",
                    "Settings",
                    "⌘,",
                    cx.listener(|this, _, _, cx| {
                        this.view = ActiveView::Settings;
                        cx.notify();
                    }),
                ))
            })
            .when(controls, |d| {
                if let Some((status_text, status_color)) = controls_status {
                    d.child(
                        div()
                            .flex()
                            .items_center()
                            .gap(px(6.))
                            .text_size(px(TEXT_ROW))
                            .text_color(rgb(status_color))
                            .child(div().size(px(8.)).rounded_full().bg(rgb(status_color)))
                            .child(status_text),
                    )
                } else {
                    d
                }
            });

        let message = self.error_message.clone().unwrap_or_else(|| {
            if running {
                // N1: mockup 05 footer ("Running · Native · pid …"); no pid is
                // exposed by ProcessSnapshot, so show arch + elapsed instead.
                let arch = if self.config.arch == EmulationArch::FastUsermode {
                    "Fast VM"
                } else {
                    "Native ARM"
                };
                return match self.launch_instant {
                    Some(instant) => format!(
                        "Running · {arch} · {}",
                        ui_logic::format_elapsed(instant.elapsed())
                    ),
                    None => format!("Running · {arch}"),
                };
            }
            if building {
                return "Building QEMU…".into();
            }
            if self.setup_running {
                return "Preparing assets…".into();
            }
            if self.setup_online_running {
                return "Downloading && preparing from official update…".into();
            }
            if settings {
                return ui_logic::shorten_home_path(
                    &self.config_path.to_string_lossy(),
                    dirs::home_dir().as_deref(),
                );
            }
            if controls {
                // Show the BSI loop endpoint when running, else connection status.
                if let Some(endpoint) = bsi_endpoint {
                    return endpoint;
                }
                if let Some((status_text, _)) = controls_status {
                    return status_text.to_string();
                }
                return "Waiting for VM…".into();
            }
            if setup {
                // N5: align the setup footers with mockups 02/03.
                if let Some(report) = &self.setup_report {
                    let issues = report.validation.issues.len();
                    return if report.validation.ready {
                        "Setup finished · assets ready".into()
                    } else {
                        format!(
                            "Setup finished with {issues} issue{}",
                            if issues == 1 { "" } else { "s" }
                        )
                    };
                }
                if let Some(insp) = &self.setup_inspection {
                    let kind = match insp.kind {
                        setup::SourceKind::Extracted => "extracted",
                        setup::SourceKind::Prepared => "prepared",
                        setup::SourceKind::Unknown => "unrecognized",
                    };
                    return format!("Source inspected · {kind}");
                }
                if self.setup_online_running {
                    return "Online pipeline running · see log above".into();
                }
                if !self.setup_online_log.is_empty() {
                    return "Online pipeline finished · see log above".into();
                }
                return "Choose a source and output, or use the online update pipeline".into();
            }
            if let Some(code) = snap.exit_code.filter(|code| *code != 0) {
                return format!(
                    "{} exited with code {code}",
                    if self.show_build {
                        "QEMU build"
                    } else {
                        "Emulator"
                    }
                );
            }
            if !status.firmware_ready {
                return status
                    .firmware_issues
                    .first()
                    .cloned()
                    // N1: mockup 01 footer copy.
                    .unwrap_or_else(|| "Assets not selected".into());
            }
            if self.config.arch == EmulationArch::Native && !status.qemu_ready {
                return "QEMU required".into();
            }
            if matches!(self.update_state, UpdateState::Checking) {
                return "Checking for updates…".into();
            }
            if matches!(self.update_state, UpdateState::UpToDate) {
                // N1: spec maps Checking/UpToDate to footer text.
                return "Up to date".into();
            }
            // N1: "1 hook" grammar + mockup 04 ready footer
            // ("Ready · ~/PSA-NAC-Assets").
            let count = list_guest_hooks(&self.config.guest_hook_dir).len();
            let hooks = if count == 1 {
                "1 hook".to_string()
            } else {
                format!("{count} hooks")
            };
            let fast = self.config.arch == EmulationArch::FastUsermode;
            let ready = if fast {
                status.firmware_ready
                    && !self.probing
                    && self.fast_probe.as_ref().is_some_and(|p| p.ready)
            } else {
                status.action_state == ActionState::Ready
            };
            if ready {
                let path = status
                    .firmware_path
                    .as_ref()
                    .map(|p| p.to_string_lossy().into_owned())
                    .unwrap_or_else(|| self.config.firmware_dir.clone());
                let short = ui_logic::shorten_home_path(&path, dirs::home_dir().as_deref());
                return format!("Ready · {short} · {} memory · {hooks}", self.config.memory);
            }
            format!("{} memory · {hooks}", self.config.memory)
        });
        let footer = div()
            .flex()
            .items_center()
            .gap(px(14.))
            .h(px(FOOTER_H))
            .flex_shrink_0()
            .px(px(GUTTER))
            .border_t_1()
            .border_color(rgb(RULE))
            .text_size(px(TEXT_FOOTER))
            .text_color(rgb(INK3))
            .child(
                div()
                    .flex_1()
                    .min_w_0()
                    .truncate()
                    .when(settings || controls, |d| d.font_family(MONO))
                    .child(message),
            )
            .child(format!("v{}", env!("CARGO_PKG_VERSION")))
            .child(footer_link("footer-github", "GitHub", GITHUB_URL))
            .child(footer_link("footer-issues", "Issues", ISSUES_URL));

        div()
            .flex()
            .flex_col()
            .size_full()
            .bg(rgb(GRAPHITE))
            .text_size(px(TEXT_BODY))
            .text_color(rgb(INK))
            .font_family(FONT_UI)
            .child(header)
            .child(div().flex_1().min_h_0().overflow_hidden().child(body))
            .when(main || settings, |d| {
                d.child(self.logs_panel(snap, process.log_path(), cx))
            })
            .child(footer)
    }
}

fn main() {
    // Closing a terminal or logging out sends SIGHUP/SIGTERM. Convert them
    // into a normal GPUI quit so the window teardown stops the emulator's
    // process group instead of leaving an orphaned QEMU holding the gate lock.
    #[cfg(unix)]
    // SAFETY: the handler only stores to an AtomicBool, which is
    // async-signal-safe.
    unsafe {
        for signal in [libc::SIGHUP, libc::SIGINT, libc::SIGTERM] {
            libc::signal(
                signal,
                on_shutdown_signal as *const () as libc::sighandler_t,
            );
        }
    }
    application().run(|cx: &mut App| {
        #[cfg(unix)]
        cx.spawn(async move |cx| {
            loop {
                cx.background_executor()
                    .timer(Duration::from_millis(100))
                    .await;
                if SHUTDOWN_REQUESTED.load(Ordering::SeqCst) {
                    cx.update(|cx| cx.quit());
                    break;
                }
            }
        })
        .detach();
        cx.set_quit_mode(gpui::QuitMode::Explicit);
        cx.bind_keys([
            KeyBinding::new(key::QUIT, Quit, None),
            KeyBinding::new(key::LAUNCH_STOP, LaunchStop, None),
            KeyBinding::new(key::SETTINGS, OpenSettings, None),
            KeyBinding::new(key::CONTROLS, OpenControls, None),
            KeyBinding::new(key::LOGS, ToggleLogs, None),
            KeyBinding::new(key::BACK, BackView, None),
            KeyBinding::new(key::RECHECK, Recheck, None),
        ]);
        cx.on_action(|_: &Quit, cx| cx.quit());
        #[cfg(target_os = "macos")]
        cx.set_menus([gpui::Menu::new(APP_TITLE)
            .items([gpui::MenuItem::action("Quit PSA NAC Emulator", Quit)])]);
        cx.on_window_closed(|cx, _| {
            if cx.windows().is_empty() {
                cx.quit()
            }
        })
        .detach();
        let dimensions = size(px(WINDOW_W), px(WINDOW_H));
        let bounds = Bounds::centered(None, dimensions, cx);
        cx.open_window(
            WindowOptions {
                window_bounds: Some(WindowBounds::Windowed(bounds)),
                window_min_size: Some(size(px(MIN_WINDOW_W), px(MIN_WINDOW_H))),
                ..Default::default()
            },
            |_, cx| {
                let entity = cx.new(|cx: &mut Context<NacLauncher>| {
                    cx.on_release(|this, _| this.shutdown()).detach();
                    cx.on_app_quit(|this, _| {
                        this.shutdown();
                        std::future::ready(())
                    })
                    .detach();
                    NacLauncher::new(cx)
                });
                // Global action handlers for the keyboard shortcuts. They run
                // at the end of the bubble phase, so they fire regardless of
                // which element (if any) holds focus.
                let weak = entity.downgrade();
                cx.on_action(move |_: &LaunchStop, cx: &mut App| {
                    let _ = weak.update_in(cx, |this, window, cx| {
                        if this.can_input_focused(window, cx) {
                            cx.propagate();
                            return;
                        }
                        this.act_launch_stop(cx);
                    });
                });
                let weak = entity.downgrade();
                cx.on_action(move |_: &OpenSettings, cx: &mut App| {
                    let _ = weak.update(cx, |this, cx| this.act_open_settings(cx));
                });
                let weak = entity.downgrade();
                cx.on_action(move |_: &OpenControls, cx: &mut App| {
                    let _ = weak.update(cx, |this, cx| this.act_open_controls(cx));
                });
                let weak = entity.downgrade();
                cx.on_action(move |_: &ToggleLogs, cx: &mut App| {
                    let _ = weak.update(cx, |this, cx| this.act_toggle_logs(cx));
                });
                let weak = entity.downgrade();
                cx.on_action(move |_: &BackView, cx: &mut App| {
                    let _ = weak.update_in(cx, |this, window, cx| {
                        if this.can_input_focused(window, cx) {
                            cx.propagate();
                            return;
                        }
                        this.act_back(cx);
                    });
                });
                let weak = entity.downgrade();
                cx.on_action(move |_: &Recheck, cx: &mut App| {
                    let _ = weak.update(cx, |this, cx| this.act_recheck(cx));
                });
                entity
            },
        )
        .detach_and_log_err(cx);
        cx.activate(true);
    });
}
