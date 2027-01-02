// SPDX-License-Identifier: GPL-3.0-or-later
//! Command builder, host/asset detection, and background process runner.
//!
//! Mirrors `launcher/runner.py` so the Rust launcher invokes the exact same
//! gated launch script and environment variables.
//!
//! Ported near-verbatim from `launcher-rs/src/runner.rs` (spec §5.1–5.3,
//! §9.1 WP4). Two cross-package dependencies are adapted because their owning
//! modules have not landed in `launcher-rune` yet (see docs/RUNE-PORT.md
//! "Stable API"):
//!
//! * `setup::validate_assets` (WP3) — [`detect_setup_status`] takes the
//!   validator as a parameter projecting to [`FirmwareValidation`], so this
//!   module never duplicates WP3's validation logic.
//! * `updater::compute_file_sha256` (WP3) — a local [`compute_file_sha256`]
//!   (ported from `launcher-rs/src/updater.rs`) is provided; WP3's updater
//!   should reuse it instead of growing a second copy.
//!
//! `vuc::Paths` (WP2) is used exactly as in the GPUI original.

use std::collections::HashMap;
use std::fs;
use std::io::{self, BufRead, BufReader, Write};
use std::path::{Path, PathBuf};
use std::process::{Child, Command};
use std::sync::{Arc, Mutex};
use std::thread;

use crate::architecture::EmulationArch;
use crate::config::{LauncherConfig, VALID_MEMORY_OPTIONS};

pub const FW_SUBDIR: &str = "firmware/w4-44.07.33.32";
pub const PATCH_STAMP_FILENAME: &str = ".nac-patches-sha256";
const MAX_LOG_LINES: usize = 500;

/// Health status of the installed native QEMU binary relative to current patches.
#[derive(Debug, Clone, PartialEq, Eq)]
pub enum QemuHealth {
    Current,
    MissingPatches(String),
    Outdated(String),
}

fn contains_bytes(haystack: &[u8], needle: &[u8]) -> bool {
    if needle.is_empty() {
        return true;
    }
    haystack.windows(needle.len()).any(|w| w == needle)
}

/// Extract the patch filenames listed in `tools/build_qemu_native.sh`.
///
/// Mirrors `tools/qemu_manifest.py` so the Rust launcher and the packager
/// reject the same inconsistent patch sets.
fn patch_names_in_build_script(script: &str) -> Vec<String> {
    const NEEDLE: &str = "\"$here/patches/";
    let mut names = Vec::new();
    let mut rest = script;
    while let Some(start) = rest.find(NEEDLE) {
        let after = &rest[start + NEEDLE.len()..];
        let Some(end) = after.find('"') else { break };
        let name = &after[..end];
        if name.ends_with(".patch") {
            names.push(name.to_string());
        }
        rest = &after[end + 1..];
    }
    names.sort();
    names
}

/// Build a sorted `<sha256>  <filename>\n` manifest for `tools/patches/*.patch`.
fn compute_patches_manifest(patch_dir: &Path) -> Option<String> {
    let entries = fs::read_dir(patch_dir).ok()?;
    let mut patches: Vec<PathBuf> = entries
        .filter_map(Result::ok)
        .map(|e| e.path())
        .filter(|p| p.is_file() && p.extension().and_then(|e| e.to_str()) == Some("patch"))
        .collect();
    if patches.is_empty() {
        return None;
    }
    patches.sort();
    let mut names = Vec::with_capacity(patches.len());
    for patch in &patches {
        names.push(patch.file_name()?.to_str()?.to_string());
    }
    let script = fs::read_to_string(patch_dir.parent()?.join("build_qemu_native.sh")).ok()?;
    if patch_names_in_build_script(&script) != names {
        return None;
    }
    let mut out = String::new();
    for patch in patches {
        let name = patch.file_name()?.to_str()?;
        let hash = compute_file_sha256(&patch).ok()?;
        out.push_str(&format!("{hash}  {name}\n"));
    }
    Some(out)
}

/// SHA-256 of a file, hex-encoded, via the system `shasum`/`sha256sum`.
///
/// Ported from `launcher-rs/src/updater.rs::compute_file_sha256` (which shells
/// out rather than linking a crypto crate). WP3's `updater.rs` port should
/// call this instead of duplicating it.
pub fn compute_file_sha256(path: &Path) -> Result<String, String> {
    #[cfg(target_os = "macos")]
    let candidates: &[(&str, &[&str])] = &[("shasum", &["-a", "256"]), ("sha256sum", &[])];
    #[cfg(not(target_os = "macos"))]
    let candidates: &[(&str, &[&str])] = &[("sha256sum", &[]), ("shasum", &["-a", "256"])];

    let mut last_err = None;
    for (bin, args) in candidates {
        let output = match Command::new(bin).args(*args).arg(path).output() {
            Ok(out) => out,
            Err(err) if err.kind() == io::ErrorKind::NotFound => {
                last_err = Some(format!("{bin} not found"));
                continue;
            }
            Err(err) => {
                return Err(format!("Failed to run {bin} on {}: {err}", path.display()));
            }
        };

        if !output.status.success() {
            let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
            return Err(format!(
                "{bin} failed on {}: {}",
                path.display(),
                if stderr.is_empty() {
                    format!("exit status {}", output.status)
                } else {
                    stderr
                }
            ));
        }

        let stdout = String::from_utf8_lossy(&output.stdout);
        let Some(hash) = stdout.split_whitespace().next() else {
            return Err(format!("{bin} produced no hash for {}", path.display()));
        };
        if hash.len() == 64 && hash.bytes().all(|b| b.is_ascii_hexdigit()) {
            return Ok(hash.to_ascii_lowercase());
        }
        return Err(format!("{bin} produced an invalid hash for {}", path.display()));
    }

    Err(last_err.unwrap_or_else(|| "no SHA-256 tool found".to_string()))
}

/// Inspect an installed `qemu-system-arm` binary for required NAC patches and staleness.
pub fn check_qemu_health(qemu_path: &Path, repo_root: &Path) -> QemuHealth {
    let Ok(bytes) = fs::read(qemu_path) else {
        return QemuHealth::MissingPatches("could not read QEMU binary".to_string());
    };
    let has_gal2d = contains_bytes(&bytes, b"nac-gal2d");
    let has_vuc = contains_bytes(&bytes, b"NAC_NATIVE_VUC_SYNC");
    if !has_gal2d || !has_vuc {
        let mut missing = Vec::new();
        if !has_gal2d {
            missing.push("nac-gal2d");
        }
        if !has_vuc {
            missing.push("VUC sync");
        }
        return QemuHealth::MissingPatches(format!("missing {}", missing.join(" and ")));
    }

    let patch_dir = repo_root.join("tools").join("patches");
    let Some(mut expected) = compute_patches_manifest(&patch_dir) else {
        return QemuHealth::Outdated("cannot verify the app’s patches".into());
    };
    let Ok(hash) = compute_file_sha256(qemu_path) else {
        return QemuHealth::Outdated("cannot verify this executable".into());
    };
    expected.push_str(&format!("{hash}  qemu-system-arm\n"));
    match fs::read_to_string(qemu_path.with_file_name(PATCH_STAMP_FILENAME)) {
        Ok(actual) if actual == expected => QemuHealth::Current,
        Ok(_) => QemuHealth::Outdated("executable or patch set differs from this app".into()),
        Err(_) => QemuHealth::Outdated("no verified build record".into()),
    }
}

/// High-level readiness state for the launcher's primary button.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ActionState {
    Ready,
    MissingQemu,
    MissingFirmware,
    SetupRequired,
}

/// Detected readiness state for QEMU and firmware assets.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SetupStatus {
    pub qemu_path: Option<PathBuf>,
    pub qemu_ready: bool,
    pub firmware_path: Option<PathBuf>,
    pub firmware_ready: bool,
    pub firmware_issues: Vec<String>,
    pub mode_label: String,
    pub action_state: ActionState,
    pub action_label: String,
}

/// Firmware-asset validation outcome as consumed by [`detect_setup_status`].
///
/// WP3's `setup::validate_assets` returns the full `ValidationReport`
/// (`{ assets, ready, issues, warnings }`); the launcher state machine only
/// projects `ready` + `issues`. `state.rs` wires the real validator in once
/// `src/setup.rs` lands — until then it uses [`validation_pending`].
#[derive(Debug, Clone, Default, PartialEq, Eq)]
pub struct FirmwareValidation {
    pub ready: bool,
    pub issues: Vec<String>,
}

/// Placeholder validator used until WP3's `setup` module lands in
/// `launcher-rune`: reports the assets as not ready with an explanatory
/// issue. `state.rs` replaces this wiring with a projection of
/// `crate::setup::validate_assets` when that module exists (see
/// docs/RUNE-PORT.md "Stable API").
pub fn validation_pending(_assets: &Path) -> FirmwareValidation {
    FirmwareValidation {
        ready: false,
        issues: vec![
            "Asset validation pending — the setup module (WP3) is not yet ported".to_string(),
        ],
    }
}

/// Expand a leading `~/` to the user's home directory.
pub fn expand_tilde(path: &str) -> PathBuf {
    if let Some(rest) = path.strip_prefix("~/") {
        if let Some(home) = dirs::home_dir() {
            return home.join(rest);
        }
    } else if path == "~" {
        if let Some(home) = dirs::home_dir() {
            return home;
        }
    }
    PathBuf::from(path)
}

/// Locate the repository root containing `run-native-qemu.sh`.
pub fn find_repo_root() -> PathBuf {
    if let Some(root) = std::env::var_os("NAC_REPO_ROOT").map(PathBuf::from) {
        if root.join("run-native-qemu.sh").is_file() {
            return root;
        }
    }
    if let Ok(cwd) = std::env::current_dir() {
        for ancestor in cwd.ancestors() {
            if ancestor.join("run-native-qemu.sh").is_file() {
                return ancestor.to_path_buf();
            }
        }
    }
    if let Ok(exe) = std::env::current_exe() {
        for ancestor in exe.ancestors() {
            if ancestor.join("run-native-qemu.sh").is_file() {
                return ancestor.to_path_buf();
            }
        }
    }
    let manifest_parent = PathBuf::from(env!("CARGO_MANIFEST_DIR"))
        .parent()
        .map(Path::to_path_buf);
    if let Some(root) = manifest_parent {
        if root.join("run-native-qemu.sh").is_file() {
            return root;
        }
    }
    std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."))
}

fn is_executable_file(path: &Path) -> bool {
    if !path.is_file() {
        return false;
    }
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::metadata(path)
            .map(|m| m.permissions().mode() & 0o111 != 0)
            .unwrap_or(false)
    }
    #[cfg(not(unix))]
    {
        true
    }
}

/// Collect current process environment into a HashMap.
pub fn current_env_map() -> HashMap<String, String> {
    std::env::vars().collect()
}

/// Expand a leading `~` before handing a configured path to a child process,
/// whose environment and argv are not subject to shell tilde expansion.
pub(crate) fn expand_config_path(path: &str) -> String {
    expand_tilde(path).to_string_lossy().into_owned()
}

/// Locate the native patched `qemu-system-arm` binary.
pub fn detect_qemu_binary(
    config_override: &str,
    env_map: &HashMap<String, String>,
    home: Option<&Path>,
) -> Option<PathBuf> {
    let mut candidates: Vec<PathBuf> = Vec::new();
    let trimmed = config_override.trim();
    if !trimmed.is_empty() {
        candidates.push(expand_tilde(trimmed));
    }
    if let Some(env_qemu) = env_map.get("NAC_QEMU") {
        let eq = env_qemu.trim();
        if !eq.is_empty() {
            candidates.push(expand_tilde(eq));
        }
    }
    if let Some(h) = home {
        candidates.push(h.join("nac-qemu-native").join("qemu-system-arm"));
    }
    if let Some(bundled) = env_map.get("NAC_QEMU_BIN") {
        let trimmed = bundled.trim();
        if !trimmed.is_empty() {
            candidates.push(expand_tilde(trimmed));
        }
    }
    if let Some(h) = home {
        candidates.push(h.join("nac-qemu-native-vuc").join("qemu-system-arm"));
    }

    candidates.into_iter().find(|p| is_executable_file(p))
}

/// Resolve the active firmware/assets directory if present.
pub fn detect_firmware_dir(
    config_dir: &str,
    env_map: &HashMap<String, String>,
    repo_root: &Path,
) -> Option<PathBuf> {
    let trimmed = config_dir.trim();
    if !trimmed.is_empty() {
        let cand = expand_tilde(trimmed);
        return cand.is_dir().then_some(cand);
    }
    if let Some(env_assets) = env_map.get("NAC_ASSETS") {
        let ea = env_assets.trim();
        if !ea.is_empty() {
            let cand = expand_tilde(ea);
            if cand.is_dir() {
                return Some(cand);
            }
        }
    }
    if repo_root.join(FW_SUBDIR).is_dir() {
        return Some(repo_root.to_path_buf());
    }
    None
}

/// Return the human-readable launch mode pill label.
pub fn compute_mode_label(config: &LauncherConfig) -> &'static str {
    if !config.snapshot_dir.trim().is_empty()
        && matches!(config.snapshot_mode.as_str(), "save" | "load")
    {
        return "Snapshot";
    }
    if config.light_mode {
        return "Light";
    }
    "Full OS"
}

/// Inspect QEMU binary and firmware directory to compute launcher state.
///
/// Unlike the GPUI original (which calls `setup::validate_assets` directly),
/// the firmware validator is passed in: WP3 owns `src/setup.rs` and it has not
/// landed in this crate yet. On the Fast arch validation is skipped exactly as
/// in the GPUI original — the FastProbe carries the real prerequisite state.
pub fn detect_setup_status(
    config: &LauncherConfig,
    env_map: &HashMap<String, String>,
    home: Option<&Path>,
    repo_root: &Path,
    validate: &dyn Fn(&Path) -> FirmwareValidation,
) -> SetupStatus {
    let qemu_path = detect_qemu_binary(&config.qemu_bin, env_map, home);
    let firmware_path = detect_firmware_dir(&config.firmware_dir, env_map, repo_root);
    let fast_usermode = config.arch == EmulationArch::FastUsermode;
    let validation = if fast_usermode {
        None
    } else {
        firmware_path.as_ref().map(|path| validate(path))
    };
    let qemu_ready = qemu_path.is_some();
    let firmware_ready = if fast_usermode {
        // Fast Usermode has a separate rootfs/HMI probe in architecture.rs.
        firmware_path.is_some()
    } else {
        validation.as_ref().is_some_and(|report| report.ready)
    };
    let firmware_issues = validation.map(|report| report.issues).unwrap_or_default();
    let mode_label = compute_mode_label(config).to_string();

    let (action_state, action_label) = match (qemu_ready, firmware_ready) {
        (true, true) => (ActionState::Ready, "Launch"),
        (false, false) => (ActionState::SetupRequired, "Set up assets"),
        (false, true) => (ActionState::MissingQemu, "Build QEMU"),
        (true, false) => (ActionState::MissingFirmware, "Set up assets"),
    };

    SetupStatus {
        qemu_path,
        qemu_ready,
        firmware_path,
        firmware_ready,
        firmware_issues,
        mode_label,
        action_state,
        action_label: action_label.to_string(),
    }
}

/// Return sorted `*.sh` hook filenames in the configured guest hook directory.
pub fn list_guest_hooks(hook_dir: &str) -> Vec<String> {
    let trimmed = hook_dir.trim();
    if trimmed.is_empty() {
        return Vec::new();
    }
    let path = expand_tilde(trimmed);
    let Ok(entries) = fs::read_dir(path) else {
        return Vec::new();
    };
    let mut hooks: Vec<String> = entries
        .filter_map(Result::ok)
        .filter_map(|entry| {
            let p = entry.path();
            if p.is_file() && p.extension().and_then(|e| e.to_str()) == Some("sh") {
                p.file_name().and_then(|n| n.to_str()).map(String::from)
            } else {
                None
            }
        })
        .collect();
    hooks.sort();
    hooks
}

/// Build the gated `run-native-qemu.sh` argv and environment dictionary.
pub fn build_launch_command(
    config: &LauncherConfig,
    base_env: Option<&HashMap<String, String>>,
) -> (Vec<String>, HashMap<String, String>) {
    let cfg = config.normalized();
    let mut argv = vec![
        "sh".to_string(),
        "tools/qemu_gate.sh".to_string(),
        "./run-native-qemu.sh".to_string(),
        "--arch".into(),
        cfg.arch.cli().into(),
    ];

    let native = cfg.arch == EmulationArch::Native;
    let using_snapshot = native
        && !cfg.snapshot_dir.is_empty()
        && matches!(cfg.snapshot_mode.as_str(), "save" | "load");

    if native {
        argv.push("--full".into());
    }
    if native && cfg.audio_live {
        argv.push("--audio-live".to_string());
    }
    if native && cfg.light_mode && !using_snapshot {
        argv.push("--light".to_string());
    }
    if cfg.headless {
        argv.push("--headless".to_string());
    } else if native && cfg.fit_to_screen {
        argv.push("--scale".to_string());
        argv.push("2".to_string());
    }

    if VALID_MEMORY_OPTIONS.contains(&cfg.memory.as_str()) {
        argv.push("--mem".to_string());
        argv.push(cfg.memory.clone());
    }

    if native && !cfg.usb_mp3_dir.is_empty() {
        argv.push("--usb-mp3".to_string());
        argv.push(expand_config_path(&cfg.usb_mp3_dir));
    }
    if native && !cfg.nav_map_img.is_empty() {
        argv.push("--nav-map".to_string());
        argv.push(expand_config_path(&cfg.nav_map_img));
    }
    if using_snapshot {
        let flag = if cfg.snapshot_mode == "save" {
            "--savevm"
        } else {
            "--loadvm"
        };
        argv.push(flag.to_string());
        argv.push(expand_config_path(&cfg.snapshot_dir));
    }
    if native && !cfg.guest_hook_dir.is_empty() {
        argv.push("--guest-hook".to_string());
        argv.push(expand_config_path(&cfg.guest_hook_dir));
    }

    let mut env = base_env.cloned().unwrap_or_else(current_env_map);
    env.insert("NAC_ARCH".into(), cfg.arch.cli().into());
    if !cfg.firmware_dir.is_empty() {
        env.insert(
            "NAC_ASSETS".to_string(),
            expand_config_path(&cfg.firmware_dir),
        );
    }
    if native && !cfg.qemu_bin.is_empty() {
        env.insert("NAC_QEMU".to_string(), expand_config_path(&cfg.qemu_bin));
    }
    if !cfg.mfi_cert_path.is_empty() {
        env.insert(
            "NAC_CARPLAY_MFI_CERT".to_string(),
            expand_config_path(&cfg.mfi_cert_path),
        );
    }
    if !cfg.mfi_key_path.is_empty() {
        env.insert(
            "NAC_CARPLAY_MFI_KEY".to_string(),
            expand_config_path(&cfg.mfi_key_path),
        );
    }
    if !cfg.fast_usermode_dir.is_empty() {
        env.insert(
            "NAC_FAST_USERMODE_DIR".to_string(),
            expand_config_path(&cfg.fast_usermode_dir),
        );
    }
    if native {
        if let Some(preset) = cfg.car_preset_spec() {
            env.insert("NAC_CAR_PRESET".to_string(), preset);
        }
        if cfg.engineering_mode {
            env.insert("NAC_ENGINEERING_MODE".to_string(), "1".to_string());
        }
    }
    env.insert(
        "NAC_VUC_STRICT".to_string(),
        if cfg.vuc_strict { "1" } else { "0" }.to_string(),
    );

    (argv, env)
}

/// Find a free loopback TCP port in the VNC range (5900-5999) for the
/// embedded VM window.
///
/// Each candidate is probed by binding a `TcpListener` on 127.0.0.1 and
/// dropping it immediately, so the returned port is free at probe time;
/// QEMU re-binds it when it starts the VNC server. Returns `None` when
/// every port in the range is taken.
pub fn pick_vnc_port() -> Option<u16> {
    for port in 5900..=5999u16 {
        if let Ok(listener) = std::net::TcpListener::bind(("127.0.0.1", port)) {
            drop(listener);
            return Some(port);
        }
    }
    None
}

/// Build the gated launch command for the unified embedded VM window.
///
/// Forces `--headless` so QEMU opens no separate Cocoa/SDL window, and sets
/// `NAC_NATIVE_VNC=127.0.0.1:<vnc_port>` so `run-native-qemu.sh` prepends
/// `-vnc 127.0.0.1:<vnc_port - 5900>`, serving RFB 3.8 frames and pointer
/// events on loopback for the embedded window to attach to.
///
/// `base_env` is the complete base environment, mirroring
/// [`build_launch_command`]'s `Some(base)` semantics; pass the pairs of
/// [`current_env_map`] to inherit the process environment. The returned
/// command runs from the repository root, since the gated argv uses
/// relative paths.
pub fn build_embedded_launch_command(
    config: &LauncherConfig,
    vnc_port: u16,
    base_env: &[(&str, &str)],
) -> Result<Command, String> {
    if !(5900..=65535).contains(&vnc_port) {
        return Err(format!(
            "VNC port {vnc_port} is outside the valid range 5900-65535"
        ));
    }
    let mut embedded = config.clone();
    embedded.headless = true;
    let base: HashMap<String, String> = base_env
        .iter()
        .map(|(key, value)| (key.to_string(), value.to_string()))
        .collect();
    let (argv, mut env) = build_launch_command(&embedded, Some(&base));
    let vnc_addr = format!("127.0.0.1:{vnc_port}");
    if embedded.arch == EmulationArch::FastUsermode {
        env.insert("NAC_FAST_VNC".to_string(), vnc_addr);
    } else {
        env.insert("NAC_NATIVE_VNC".to_string(), vnc_addr);
    }
    let Some((program, args)) = argv.split_first() else {
        return Err("empty launch argv".to_string());
    };
    let mut command = Command::new(program);
    command
        .args(args)
        .current_dir(find_repo_root())
        .env_clear()
        .envs(&env);
    Ok(command)
}

/// Return the command to build the patched native QEMU binary.
pub fn build_qemu_command() -> Vec<String> {
    vec!["sh".to_string(), "tools/build_qemu_native.sh".to_string()]
}

/// Shared snapshot of a background process's status and log buffer.
#[derive(Debug, Clone, Default)]
pub struct ProcessSnapshot {
    pub running: bool,
    pub exit_code: Option<i32>,
    pub logs: Vec<String>,
    pub log_error: Option<String>,
    pub vuc: crate::vuc::Paths,
}

/// Manages a single background child process (emulator or QEMU build) with log capture.
pub struct ManagedProcess {
    child: Option<Child>,
    log_path: Option<PathBuf>,
    state: Arc<Mutex<ProcessSnapshot>>,
}

pub fn log_directory() -> Option<PathBuf> {
    #[cfg(target_os = "macos")]
    return dirs::home_dir().map(|home| home.join("Library/Logs/PSA-NAC-Emulator"));
    #[cfg(not(target_os = "macos"))]
    dirs::state_dir().map(|state| state.join("psa-nac-emulator"))
}

// Replace the file so a stopped child's remaining output stays on its old inode.
fn replace_log(path: &Path) -> io::Result<fs::File> {
    let dir = path.parent().ok_or(io::ErrorKind::InvalidInput)?;
    fs::create_dir_all(dir)?;
    Ok(tempfile::NamedTempFile::new_in(dir)?.persist(path)?)
}

impl ManagedProcess {
    pub fn new(log_path: Option<PathBuf>) -> Self {
        Self {
            child: None,
            log_path,
            state: Arc::new(Mutex::new(ProcessSnapshot::default())),
        }
    }

    pub fn log_path(&self) -> Option<&Path> {
        self.log_path.as_deref().filter(|path| path.is_file())
    }

    pub fn vuc_paths(&self) -> crate::vuc::Paths {
        self.state.lock().map(|s| s.vuc.clone()).unwrap_or_default()
    }

    pub fn snapshot(&self) -> ProcessSnapshot {
        self.state.lock().map(|g| g.clone()).unwrap_or_default()
    }

    pub fn is_running(&mut self) -> bool {
        if let Some(child) = self.child.as_mut() {
            match child.try_wait() {
                Ok(Some(status)) => {
                    let code = status.code();
                    self.child = None;
                    if let Ok(mut st) = self.state.lock() {
                        st.running = false;
                        st.exit_code = code;
                    }
                    false
                }
                Ok(None) => true,
                Err(_) => {
                    self.child = None;
                    if let Ok(mut st) = self.state.lock() {
                        st.running = false;
                    }
                    false
                }
            }
        } else {
            false
        }
    }

    #[allow(unsafe_code)] // process-group + PDEATHSIG setup, mirroring launcher-rs
    pub fn spawn(
        &mut self,
        argv: &[String],
        env: &HashMap<String, String>,
        cwd: &Path,
    ) -> Result<(), String> {
        if self.is_running() {
            return Err("Process is already running".to_string());
        }
        let Some((program, args)) = argv.split_first() else {
            return Err("Empty command".to_string());
        };

        let mut cmd = Command::new(program);
        // Keep the gate, its keeper and the emulator in a private process group.
        #[cfg(unix)]
        {
            use std::os::unix::process::CommandExt;
            cmd.process_group(0);
            // On Linux, make the child group leader receive SIGTERM if the
            // launcher dies without unwinding (SIGKILL, crash), so the gate's
            // TERM trap still releases its lock and terminates QEMU.
            #[cfg(target_os = "linux")]
            // SAFETY: prctl(PR_SET_PDEATHSIG) is async-signal-safe and only
            // installs a parent-death signal in the forked child.
            unsafe {
                cmd.pre_exec(|| {
                    if libc::prctl(libc::PR_SET_PDEATHSIG, libc::SIGTERM) != 0 {
                        return Err(io::Error::last_os_error());
                    }
                    Ok(())
                });
            }
        }
        let (reader, writer) = io::pipe().map_err(|e| e.to_string())?;
        cmd.args(args)
            .current_dir(cwd)
            .env_clear()
            .envs(env)
            .stdout(writer.try_clone().map_err(|e| e.to_string())?)
            .stderr(writer);

        let child = cmd
            .spawn()
            .map_err(|e| format!("Failed to start {program}: {e}"))?;
        let mut snapshot = ProcessSnapshot {
            running: true,
            logs: vec![format!("$ {}", argv.join(" "))],
            ..Default::default()
        };
        let mut file = match self.log_path.as_deref().map(replace_log) {
            Some(Ok(file)) => Some(file),
            result => {
                snapshot.log_error = Some(match result {
                    Some(Err(e)) => format!("Cannot open log: {e}"),
                    _ => "Log directory unavailable".into(),
                });
                None
            }
        };
        self.state = Arc::new(Mutex::new(snapshot));
        let state = Arc::clone(&self.state);
        thread::spawn(move || {
            let mut reader = BufReader::new(reader);
            let mut bytes = Vec::new();
            loop {
                bytes.clear();
                match reader.read_until(b'\n', &mut bytes) {
                    Ok(0) => break,
                    Err(e) => {
                        push_log(&state, format!("Cannot read output: {e}"));
                        break;
                    }
                    Ok(_) => {}
                }
                if let Some(output) = &mut file {
                    if let Err(e) = output.write_all(&bytes) {
                        file = None;
                        if let Ok(mut st) = state.lock() {
                            st.log_error = Some(format!("Cannot write log: {e}"));
                        }
                    }
                }
                push_log(
                    &state,
                    String::from_utf8_lossy(&bytes)
                        .trim_end_matches(['\r', '\n'])
                        .to_owned(),
                );
            }
        });

        self.child = Some(child);
        Ok(())
    }

    #[allow(unsafe_code)] // process-group SIGTERM, mirroring launcher-rs
    pub fn stop(&mut self) {
        if let Some(mut child) = self.child.take() {
            // Signal before returning, even during native app teardown. Allow
            // the gate's TERM trap to release its lock. Never wait synchronously.
            #[cfg(unix)]
            // SAFETY: this unreaped child leads the group created in spawn.
            if unsafe { libc::killpg(child.id() as libc::pid_t, libc::SIGTERM) } != 0 {
                let _ = child.kill();
            }
            #[cfg(not(unix))]
            let _ = child.kill();
            thread::spawn(move || {
                let _ = child.wait();
            });
            if let Ok(mut st) = self.state.lock() {
                st.running = false;
                st.exit_code = None;
                st.logs.push("[stopped]".to_string());
            }
        }
    }
}

impl Drop for ManagedProcess {
    fn drop(&mut self) {
        self.stop();
    }
}

fn push_log(state: &Arc<Mutex<ProcessSnapshot>>, line: String) {
    if let Ok(mut st) = state.lock() {
        // Always observe every raw line for VUC path discovery, even spam.
        st.vuc.observe(&line);
        // Skip spam lines from the in-memory log cap so MAX_LOG_LINES always
        // holds meaningful lines and spam bursts never evict real boot lines.
        // Raw output is still written 100% to last-run.log on disk.
        if crate::ui_logic::is_workspace_log_spam(&line) {
            return;
        }
        if st.logs.len() >= MAX_LOG_LINES {
            let drain = st.logs.len() + 1 - MAX_LOG_LINES;
            st.logs.drain(0..drain);
        }
        st.logs.push(line);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    #[cfg(unix)]
    #[test]
    fn new_run_overwrites_combined_output_even_while_old_log_is_open() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("logs/last-run.log");
        let mut old = replace_log(&path).unwrap();
        old.write_all(b"previous run with a long tail").unwrap();
        let mut process = ManagedProcess::new(Some(path.clone()));
        process
            .spawn(
                &[
                    "/bin/sh".into(),
                    "-c".into(),
                    "echo out; echo err >&2".into(),
                ],
                &current_env_map(),
                dir.path(),
            )
            .unwrap();
        old.write_all(b"late output").unwrap();
        let start = std::time::Instant::now();
        while process.is_running() || process.snapshot().logs.len() < 3 {
            assert!(start.elapsed() < std::time::Duration::from_secs(5));
            thread::sleep(std::time::Duration::from_millis(10));
        }
        assert_eq!(fs::read(path).unwrap(), b"out\nerr\n");
    }

    #[test]
    fn vuc_paths_survive_log_rotation() {
        let state = Arc::new(Mutex::new(ProcessSnapshot::default()));
        push_log(&state, "NAC_VUC_INJECT path=/tmp/queue".into());
        push_log(&state, "NAC_VUC_TX path=/tmp/tx.hex".into());
        for _ in 0..MAX_LOG_LINES {
            push_log(&state, "boot".into());
        }
        let snapshot = state.lock().unwrap();
        assert_eq!(snapshot.logs[0], "boot");
        assert_eq!(snapshot.vuc.queue.as_deref(), Some(Path::new("/tmp/queue")));
        assert_eq!(snapshot.vuc.tx.as_deref(), Some(Path::new("/tmp/tx.hex")));
    }

    #[test]
    fn push_log_spam_burst_preserves_real_boot_lines() {
        let state = Arc::new(Mutex::new(ProcessSnapshot::default()));
        // Push real boot milestone lines first.
        let boot_lines = [
            "NAC_FULLOS_BROKER_DONE",
            "NAC_FULLOS_READY verdict=ok",
            "NAC_FULLOS_FAILED_COUNT n=0",
            "NAC_FULLOS_REPORT_DONE",
            "Boot completed successfully",
        ];
        for line in &boot_lines {
            push_log(&state, line.to_string());
        }
        // Now flood with 1,000 spam lines (SPI/VUC overflow spam).
        for i in 0..1000 {
            push_log(&state, format!("spi_slave: RX FIFO has overflowed (iteration {i})"));
        }
        // Also flood with VUC inject spam.
        for i in 0..1000 {
            push_log(&state, format!("NAC_VUC_INJECT path=/tmp/q frames={i}"));
        }
        let snapshot = state.lock().unwrap();
        // Every real boot line must still be present.
        for line in &boot_lines {
            assert!(
                snapshot.logs.iter().any(|l| l == line),
                "boot line missing after spam flood: {line}"
            );
        }
        // No spam lines should be in the in-memory log.
        assert!(
            !snapshot.logs.iter().any(|l| l.contains("RX FIFO has overflowed")),
            "spam line leaked into logs"
        );
        assert!(
            !snapshot.logs.iter().any(|l| l.contains("NAC_VUC_INJECT")),
            "spam line leaked into logs"
        );
        // The log should only contain the 5 real boot lines.
        assert_eq!(snapshot.logs.len(), boot_lines.len());
    }

    fn make_temp_dir(label: &str) -> PathBuf {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let dir = std::env::temp_dir().join(format!("psa_nac_runner_test_{}_{}", label, nanos));
        fs::create_dir_all(&dir).unwrap();
        dir
    }

    fn make_executable(path: &Path) {
        if let Some(parent) = path.parent() {
            fs::create_dir_all(parent).unwrap();
        }
        fs::write(path, "#!/bin/sh\nexit 0\n").unwrap();
        #[cfg(unix)]
        {
            use std::os::unix::fs::PermissionsExt;
            let mut perms = fs::metadata(path).unwrap().permissions();
            perms.set_mode(0o755);
            fs::set_permissions(path, perms).unwrap();
        }
    }

    fn make_valid_assets(root: &Path) {
        let firmware = root.join(FW_SUBDIR);
        for name in [
            "rootfs-sd.img",
            "zImage",
            "board-rt.dtb",
            "board-headless.dtb",
            "earlyaudio-dynamic-emmc.cpio",
        ] {
            let path = firmware.join("emulator/images").join(name);
            fs::create_dir_all(path.parent().unwrap()).unwrap();
            fs::write(path, b"fixture").unwrap();
        }
        for relative in [
            "unpacked/rootfs-nand/ubifs-root/bin/busybox",
            "unpacked/rootfs-nand/ubifs-root/lib/libc.so.6",
            "unpacked/rootfs-nand/ubifs-root/lib/libdl.so.2",
            "unpacked/rootfs-nand/ubifs-root/usr/lib/libdbus-1.so.3",
            "extract/SWL/001315031692686757/Firmware/AUTO/1010110/NAC_B2/OVIP/readwrite-data.tar.gz",
            "extract/SWL/001315031692686757/Firmware/AUTO/Universes/ui-app-data-resource.tar.gz",
            "extract/SWL/001315031692686757/Firmware/AUTO/Universes/ui-pixel-hd.tar.gz",
        ] {
            let path = firmware.join(relative);
            fs::create_dir_all(path.parent().unwrap()).unwrap();
            fs::write(path, b"fixture").unwrap();
        }
        let initrd = root.join("emulator-rt/images/rt-stock-full.cpio.gz");
        fs::create_dir_all(initrd.parent().unwrap()).unwrap();
        fs::write(initrd, b"fixture").unwrap();
    }

    /// Test-local stand-in for WP3's `setup::validate_assets`: mirrors its
    /// checks against the `make_valid_assets` fixture (firmware dir, 5 boot
    /// images, runtime initramfs, 4 rootfs files, 2 runtime archives, Pixel
    /// artwork). The state machine under test is `detect_setup_status`'s; the
    /// real validator lands with WP3.
    fn fixture_validate(assets: &Path) -> FirmwareValidation {
        let nonempty = |p: &Path| {
            fs::metadata(p)
                .map(|m| m.is_file() && m.len() > 0)
                .unwrap_or(false)
        };
        let firmware = assets.join(FW_SUBDIR);
        let mut issues = Vec::new();
        if !firmware.is_dir() {
            issues.push(format!("missing {}", firmware.display()));
        }
        for name in [
            "rootfs-sd.img",
            "zImage",
            "board-rt.dtb",
            "board-headless.dtb",
            "earlyaudio-dynamic-emmc.cpio",
        ] {
            let path = firmware.join("emulator/images").join(name);
            if !nonempty(&path) {
                issues.push(format!("missing or empty boot artifact: {}", path.display()));
            }
        }
        let initrd = assets.join("emulator-rt/images/rt-stock-full.cpio.gz");
        if !nonempty(&initrd) {
            issues.push(format!("missing runtime initramfs: {}", initrd.display()));
        }
        let rootfs = firmware.join("unpacked/rootfs-nand/ubifs-root");
        for relative in [
            "bin/busybox",
            "lib/libc.so.6",
            "lib/libdl.so.2",
            "usr/lib/libdbus-1.so.3",
        ] {
            let path = rootfs.join(relative);
            if !nonempty(&path) {
                issues.push(format!("missing unpacked rootfs file: {}", path.display()));
            }
        }
        let auto = firmware.join("extract/SWL/001315031692686757/Firmware/AUTO");
        for relative in [
            "1010110/NAC_B2/OVIP/readwrite-data.tar.gz",
            "Universes/ui-app-data-resource.tar.gz",
        ] {
            let path = auto.join(relative);
            if !nonempty(&path) {
                issues.push(format!("missing runtime data archive: {}", path.display()));
            }
        }
        if !nonempty(&auto.join("Universes/ui-pixel-hd.tar.gz")) {
            issues.push("missing Pixel artwork: provide ui-pixel-hd.tar.gz".to_string());
        }
        FirmwareValidation {
            ready: issues.is_empty(),
            issues,
        }
    }

    #[test]
    fn detect_qemu_priority_and_exec_check() {
        let home = make_temp_dir("qemu");
        let env = HashMap::new();
        assert!(detect_qemu_binary("", &env, Some(&home)).is_none());

        let vuc = home.join("nac-qemu-native-vuc").join("qemu-system-arm");
        make_executable(&vuc);
        assert_eq!(detect_qemu_binary("", &env, Some(&home)), Some(vuc.clone()));

        let native = home.join("nac-qemu-native").join("qemu-system-arm");
        make_executable(&native);
        assert_eq!(
            detect_qemu_binary("", &env, Some(&home)),
            Some(native.clone())
        );

        let override_bin = home.join("custom-qemu");
        make_executable(&override_bin);
        assert_eq!(
            detect_qemu_binary(override_bin.to_str().unwrap(), &env, Some(&home)),
            Some(override_bin)
        );
        let _ = fs::remove_dir_all(&home);
    }

    #[test]
    fn detect_firmware_and_setup_status_states() {
        let tmp = make_temp_dir("status");
        let empty_env = HashMap::new();
        let cfg = LauncherConfig::default();

        let st = detect_setup_status(&cfg, &empty_env, Some(&tmp), &tmp, &fixture_validate);
        assert_eq!(st.action_state, ActionState::SetupRequired);
        assert_eq!(st.action_label, "Set up assets");

        let qemu = tmp.join("nac-qemu-native").join("qemu-system-arm");
        make_executable(&qemu);
        let st = detect_setup_status(&cfg, &empty_env, Some(&tmp), &tmp, &fixture_validate);
        assert_eq!(st.action_state, ActionState::MissingFirmware);
        assert_eq!(st.action_label, "Set up assets");

        fs::create_dir_all(tmp.join(FW_SUBDIR)).unwrap();
        let st = detect_setup_status(&cfg, &empty_env, Some(&tmp), &tmp, &fixture_validate);
        assert_eq!(st.action_state, ActionState::MissingFirmware);
        assert!(!st.firmware_ready);
        assert!(!st.firmware_issues.is_empty());

        make_valid_assets(&tmp);
        let st = detect_setup_status(&cfg, &empty_env, Some(&tmp), &tmp, &fixture_validate);
        assert_eq!(st.action_state, ActionState::Ready);
        assert_eq!(st.action_label, "Launch");

        let cfg_no_qemu = LauncherConfig {
            qemu_bin: tmp.join("missing-bin").to_string_lossy().to_string(),
            ..Default::default()
        };
        // Explicit override doesn't exist, falls back to home candidate
        let st2 = detect_setup_status(&cfg_no_qemu, &empty_env, Some(&tmp), &tmp, &fixture_validate);
        assert_eq!(st2.action_state, ActionState::Ready);

        // With empty home and repo containing firmware => MissingQemu
        let empty_home = make_temp_dir("empty_home");
        let st3 = detect_setup_status(&cfg, &empty_env, Some(&empty_home), &tmp, &fixture_validate);
        assert_eq!(st3.action_state, ActionState::MissingQemu);
        assert_eq!(st3.action_label, "Build QEMU");

        let _ = fs::remove_dir_all(&tmp);
        let _ = fs::remove_dir_all(&empty_home);
    }

    #[test]
    fn fast_usermode_keeps_its_separate_rootfs_probe_contract() {
        let tmp = make_temp_dir("fast-status");
        let env = HashMap::new();
        make_executable(&tmp.join("nac-qemu-native").join("qemu-system-arm"));
        fs::create_dir_all(tmp.join(FW_SUBDIR)).unwrap();
        let cfg = LauncherConfig {
            arch: EmulationArch::FastUsermode,
            ..Default::default()
        };

        let status = detect_setup_status(&cfg, &env, Some(&tmp), &tmp, &fixture_validate);

        assert!(status.firmware_ready);
        assert!(status.firmware_issues.is_empty());
        assert_eq!(status.action_state, ActionState::Ready);
        let _ = fs::remove_dir_all(&tmp);
    }

    #[test]
    fn detect_firmware_uses_assets_env_and_rejects_missing_override() {
        let tmp = make_temp_dir("firmware-env");
        let env_assets = tmp.join("env-assets");
        fs::create_dir_all(&env_assets).unwrap();
        let repo = tmp.join("repo");
        fs::create_dir_all(&repo).unwrap();
        let mut env = HashMap::new();
        env.insert(
            "NAC_ASSETS".to_string(),
            env_assets.to_string_lossy().into_owned(),
        );
        assert_eq!(
            detect_firmware_dir("", &env, &repo),
            Some(env_assets.clone())
        );

        let missing_override = tmp.join("missing");
        assert_eq!(
            detect_firmware_dir(missing_override.to_str().unwrap(), &env, &repo),
            None
        );

        fs::create_dir_all(repo.join(FW_SUBDIR)).unwrap();
        assert_eq!(
            detect_firmware_dir("", &HashMap::new(), &repo),
            Some(repo.clone())
        );
        let _ = fs::remove_dir_all(&tmp);
    }

    #[cfg(not(target_os = "macos"))]
    #[test]
    fn linux_log_directory_uses_state_dir() {
        if let Some(dir) = log_directory() {
            assert!(dir.ends_with("psa-nac-emulator"));
        }
    }

    #[test]
    fn compute_mode_labels() {
        let mut cfg = LauncherConfig::default();
        assert_eq!(compute_mode_label(&cfg), "Full OS");
        cfg.light_mode = true;
        assert_eq!(compute_mode_label(&cfg), "Light");
        cfg.snapshot_dir = "/tmp/snap".into();
        cfg.snapshot_mode = "save".into();
        assert_eq!(compute_mode_label(&cfg), "Snapshot");
    }

    #[test]
    fn list_guest_hooks_sorted_shell_only() {
        let dir = make_temp_dir("hooks");
        fs::write(dir.join("20_mod.sh"), "#!/bin/sh\n").unwrap();
        fs::write(dir.join("10_init.sh"), "#!/bin/sh\n").unwrap();
        fs::write(dir.join("README.md"), "ignore").unwrap();
        fs::create_dir(dir.join("nested.sh")).unwrap();

        let hooks = list_guest_hooks(dir.to_str().unwrap());
        assert_eq!(hooks, vec!["10_init.sh", "20_mod.sh"]);
        let _ = fs::remove_dir_all(&dir);
    }

    #[test]
    fn architecture_overrides_inherited_environment() {
        for (arch, expected) in [
            (EmulationArch::Native, "native"),
            (EmulationArch::FastUsermode, "fast-usermode"),
        ] {
            let config = LauncherConfig {
                arch,
                ..Default::default()
            };
            let base = HashMap::from([("NAC_ARCH".into(), "stale".into())]);
            let (args, env) = build_launch_command(&config, Some(&base));
            assert_eq!(&args[3..5], ["--arch", expected]);
            assert_eq!(env["NAC_ARCH"], expected);
            if arch == EmulationArch::FastUsermode {
                assert_eq!(&args[5..], ["--mem", "2G"]);
            }
        }
    }

    #[test]
    fn build_launch_command_flags_and_env() {
        let cfg = LauncherConfig {
            arch: EmulationArch::Native,
            firmware_dir: "/assets".into(),
            usb_mp3_dir: "/mp3".into(),
            nav_map_img: "/map.img".into(),
            snapshot_dir: "/snap".into(),
            snapshot_mode: "load".into(),
            guest_hook_dir: "/hooks".into(),
            qemu_bin: "/custom/qemu-system-arm".into(),
            audio_live: true,
            light_mode: true, // suppressed when snapshot is active
            fit_to_screen: true,
            headless: false,
            memory: "4G".into(),
            mfi_cert_path: String::new(),
            mfi_key_path: String::new(),
            ..Default::default()
        };
        let base_env = HashMap::new();
        let (argv, env) = build_launch_command(&cfg, Some(&base_env));
        assert_eq!(
            argv,
            vec![
                "sh",
                "tools/qemu_gate.sh",
                "./run-native-qemu.sh",
                "--arch",
                "native",
                "--full",
                "--audio-live",
                "--scale",
                "2",
                "--mem",
                "4G",
                "--usb-mp3",
                "/mp3",
                "--nav-map",
                "/map.img",
                "--loadvm",
                "/snap",
                "--guest-hook",
                "/hooks",
            ]
        );
        assert_eq!(env.get("NAC_ASSETS").map(String::as_str), Some("/assets"));
        assert_eq!(
            env.get("NAC_QEMU").map(String::as_str),
            Some("/custom/qemu-system-arm")
        );
    }

    #[test]
    fn build_launch_command_light_and_headless() {
        let cfg = LauncherConfig {
            audio_live: false,
            light_mode: true,
            fit_to_screen: true,
            headless: true,
            memory: "1G".into(),
            ..Default::default()
        };
        let base_env = HashMap::new();
        let (argv, _) = build_launch_command(&cfg, Some(&base_env));
        assert_eq!(
            argv,
            vec![
                "sh",
                "tools/qemu_gate.sh",
                "./run-native-qemu.sh",
                "--arch",
                "native",
                "--full",
                "--light",
                "--headless",
                "--mem",
                "1G",
            ]
        );
    }

    #[test]
    fn pick_vnc_port_returns_free_loopback_port_in_vnc_range() {
        let port = pick_vnc_port().expect("some port in 5900-5999 is free");
        assert!((5900..=5999).contains(&port));
        // The probe drops its listener, so the port binds again immediately.
        let listener = std::net::TcpListener::bind(("127.0.0.1", port)).unwrap();
        drop(listener);
    }

    #[test]
    fn build_embedded_launch_command_forces_headless_and_sets_vnc_env() {
        let cfg = LauncherConfig {
            arch: EmulationArch::Native,
            headless: false,
            fit_to_screen: true,
            ..Default::default()
        };
        let command =
            build_embedded_launch_command(&cfg, 5901, &[("NAC_ARCH", "stale")]).unwrap();
        assert_eq!(command.get_program().to_str(), Some("sh"));
        let args: Vec<String> = command
            .get_args()
            .map(|a| a.to_string_lossy().into_owned())
            .collect();
        assert!(args.iter().any(|a| a == "--headless"));
        // Forced headless wins over fit_to_screen, so no --scale is passed.
        assert!(!args.iter().any(|a| a == "--scale"));
        let env: HashMap<String, String> = command
            .get_envs()
            .map(|(key, value)| {
                (
                    key.to_string_lossy().into_owned(),
                    value
                        .map(|v| v.to_string_lossy().into_owned())
                        .unwrap_or_default(),
                )
            })
            .collect();
        assert_eq!(
            env.get("NAC_NATIVE_VNC").map(String::as_str),
            Some("127.0.0.1:5901")
        );
        // build_launch_command's own overrides still win over the base env.
        assert_eq!(env.get("NAC_ARCH").map(String::as_str), Some("native"));
    }

    #[test]
    fn build_embedded_launch_command_fast_usermode_sets_fast_vnc_env() {
        let cfg = LauncherConfig {
            arch: EmulationArch::FastUsermode,
            headless: false,
            ..Default::default()
        };
        let command = build_embedded_launch_command(&cfg, 5903, &[]).unwrap();
        let args: Vec<String> = command
            .get_args()
            .map(|a| a.to_string_lossy().into_owned())
            .collect();
        assert!(args.iter().any(|a| a == "--headless"));
        assert!(args.windows(2).any(|w| w == ["--arch", "fast-usermode"]));
        let env: HashMap<String, String> = command
            .get_envs()
            .map(|(key, value)| {
                (
                    key.to_string_lossy().into_owned(),
                    value
                        .map(|v| v.to_string_lossy().into_owned())
                        .unwrap_or_default(),
                )
            })
            .collect();
        assert_eq!(
            env.get("NAC_FAST_VNC").map(String::as_str),
            Some("127.0.0.1:5903")
        );
        assert_eq!(
            env.get("NAC_ARCH").map(String::as_str),
            Some("fast-usermode")
        );
    }

    #[test]
    fn build_embedded_launch_command_rejects_ports_below_the_vnc_range() {
        let cfg = LauncherConfig::default();
        assert!(build_embedded_launch_command(&cfg, 5899, &[]).is_err());
        assert!(build_embedded_launch_command(&cfg, 5900, &[]).is_ok());
    }

    #[cfg(unix)]
    #[test]
    fn stop_returns_before_gate_cleanup_finishes() {
        use std::time::{Duration, Instant};
        let tmp = make_temp_dir("stop");
        let mut process = ManagedProcess::new(Some(tmp.join("test.log")));
        let script =
            "trap 'sleep 1; touch cleaned; exit 0' TERM; touch ready; while :; do sleep 1; done";
        process
            .spawn(
                &["/bin/sh".into(), "-c".into(), script.into()],
                &current_env_map(),
                &tmp,
            )
            .unwrap();
        let await_file = |name| {
            let start = Instant::now();
            while !tmp.join(name).exists() {
                assert!(start.elapsed() < Duration::from_secs(5), "missing {name}");
                thread::sleep(Duration::from_millis(10));
            }
        };
        await_file("ready");
        process.stop();
        assert!(!tmp.join("cleaned").exists());
        assert!(!process.is_running());
        await_file("cleaned");
        fs::remove_dir_all(tmp).unwrap();
    }

    #[test]
    fn build_qemu_command_matches_repo_script() {
        assert_eq!(
            build_qemu_command(),
            vec!["sh", "tools/build_qemu_native.sh"]
        );
    }

    #[test]
    fn check_qemu_health_detects_missing_markers_and_patch_mismatch() {
        let tmp = make_temp_dir("qemu-health");
        let patch_dir = tmp.join("tools").join("patches");
        fs::create_dir_all(&patch_dir).unwrap();
        let script = tmp.join("tools").join("build_qemu_native.sh");
        fs::write(
            &script,
            "for patch in \"$here/patches/01-test.patch\"; do :; done\n",
        )
        .unwrap();
        let patch = patch_dir.join("01-test.patch");
        fs::write(&patch, "diff --git a/x b/x\n").unwrap();

        let qemu = tmp.join("qemu-system-arm");
        fs::write(&qemu, b"plain qemu binary").unwrap();
        assert!(matches!(
            check_qemu_health(&qemu, &tmp),
            QemuHealth::MissingPatches(_)
        ));

        fs::write(&qemu, b"nac-gal2d NAC_NATIVE_VUC_SYNC").unwrap();
        assert!(matches!(
            check_qemu_health(&qemu, &tmp),
            QemuHealth::Outdated(_)
        ));
        let mut manifest = compute_patches_manifest(&patch_dir).unwrap();
        let hash = compute_file_sha256(&qemu).unwrap();
        manifest.push_str(&format!("{hash}  qemu-system-arm\n"));
        fs::write(tmp.join(PATCH_STAMP_FILENAME), &manifest).unwrap();
        assert_eq!(check_qemu_health(&qemu, &tmp), QemuHealth::Current);

        fs::write(&qemu, b"old nac-gal2d NAC_NATIVE_VUC_SYNC").unwrap();
        assert!(matches!(
            check_qemu_health(&qemu, &tmp),
            QemuHealth::Outdated(_)
        ));
        fs::write(&qemu, b"nac-gal2d NAC_NATIVE_VUC_SYNC").unwrap();
        fs::write(&patch, "diff --git a/x b/x\n+new line\n").unwrap();
        assert!(matches!(
            check_qemu_health(&qemu, &tmp),
            QemuHealth::Outdated(_)
        ));

        // A patch file that the native build script does not apply is a
        // mismatched bundle, exactly as tools/qemu_manifest.py reports.
        assert!(compute_patches_manifest(&patch_dir).is_some());
        fs::write(
            &script,
            "for patch in \"$here/patches/other.patch\"; do :; done\n",
        )
        .unwrap();
        assert!(compute_patches_manifest(&patch_dir).is_none());
        fs::write(
            &script,
            "for patch in \"$here/patches/01-test.patch\"; do :; done\n",
        )
        .unwrap();
        assert!(compute_patches_manifest(&patch_dir).is_some());

        fs::remove_dir_all(tmp).unwrap();
    }

    #[test]
    fn detect_qemu_honors_bundled_env_and_trims_it() {
        let home = make_temp_dir("qemu-bundled-home");
        let bundled = home.join("appimage").join("qemu-system-arm");
        make_executable(&bundled);
        let mut env = HashMap::new();
        env.insert(
            "NAC_QEMU_BIN".to_string(),
            format!("  {}  ", bundled.display()),
        );
        assert_eq!(detect_qemu_binary("", &env, Some(&home)), Some(bundled));
        let _ = fs::remove_dir_all(&home);
    }

    #[test]
    fn build_launch_command_expands_tilde_in_configured_paths() {
        let Some(home) = dirs::home_dir() else {
            return;
        };
        let cfg = LauncherConfig {
            firmware_dir: "~/fw".into(),
            usb_mp3_dir: "~/mp3".into(),
            nav_map_img: "~/map.img".into(),
            snapshot_dir: "~/snap".into(),
            snapshot_mode: "load".into(),
            guest_hook_dir: "~/hooks".into(),
            qemu_bin: "~/qemu-system-arm".into(),
            ..Default::default()
        };
        let (argv, env) = build_launch_command(&cfg, Some(&HashMap::new()));
        let home_str = home.to_string_lossy();
        assert_eq!(
            env.get("NAC_ASSETS").map(String::as_str),
            Some(home.join("fw").to_string_lossy().as_ref())
        );
        assert_eq!(
            env.get("NAC_QEMU").map(String::as_str),
            Some(home.join("qemu-system-arm").to_string_lossy().as_ref())
        );
        let expected = [
            home.join("mp3").to_string_lossy().into_owned(),
            home.join("map.img").to_string_lossy().into_owned(),
            home.join("snap").to_string_lossy().into_owned(),
            home.join("hooks").to_string_lossy().into_owned(),
        ];
        for path in expected {
            assert!(
                argv.contains(&path),
                "missing expanded path {path}: {argv:?}"
            );
            assert!(path.starts_with(home_str.as_ref()));
        }
        assert!(argv.iter().all(|arg| !arg.starts_with("~/")));
    }

    #[test]
    fn build_launch_command_mfi_env_set_when_configured_and_omitted_when_empty() {
        let empty = LauncherConfig::default();
        let (_, env_empty) = build_launch_command(&empty, Some(&HashMap::new()));
        assert!(!env_empty.contains_key("NAC_CARPLAY_MFI_CERT"));
        assert!(!env_empty.contains_key("NAC_CARPLAY_MFI_KEY"));

        let configured = LauncherConfig {
            mfi_cert_path: "  /opt/mfi/certificate.p7b  ".into(),
            mfi_key_path: "  /opt/mfi/identity.pk8  ".into(),
            ..Default::default()
        };
        let (_, env_set) = build_launch_command(&configured, Some(&HashMap::new()));
        assert_eq!(
            env_set.get("NAC_CARPLAY_MFI_CERT").map(String::as_str),
            Some("/opt/mfi/certificate.p7b")
        );
        assert_eq!(
            env_set.get("NAC_CARPLAY_MFI_KEY").map(String::as_str),
            Some("/opt/mfi/identity.pk8")
        );
    }

    #[test]
    fn build_launch_command_fast_usermode_dir_env_set_when_configured_and_omitted_when_empty() {
        let empty = LauncherConfig::default();
        let (_, env_empty) = build_launch_command(&empty, Some(&HashMap::new()));
        assert!(!env_empty.contains_key("NAC_FAST_USERMODE_DIR"));

        let configured = LauncherConfig {
            fast_usermode_dir: "  /opt/fast-usermode  ".into(),
            ..Default::default()
        };
        let (_, env_set) = build_launch_command(&configured, Some(&HashMap::new()));
        assert_eq!(
            env_set.get("NAC_FAST_USERMODE_DIR").map(String::as_str),
            Some("/opt/fast-usermode")
        );

        // build_embedded_launch_command routes through build_launch_command,
        // so it inherits the same env behavior.
        let command = build_embedded_launch_command(&empty, 5901, &[]).unwrap();
        let env_embedded_empty: HashMap<String, String> = command
            .get_envs()
            .map(|(key, value)| {
                (
                    key.to_string_lossy().into_owned(),
                    value
                        .map(|v| v.to_string_lossy().into_owned())
                        .unwrap_or_default(),
                )
            })
            .collect();
        assert!(!env_embedded_empty.contains_key("NAC_FAST_USERMODE_DIR"));

        let command = build_embedded_launch_command(&configured, 5901, &[]).unwrap();
        let env_embedded_set: HashMap<String, String> = command
            .get_envs()
            .map(|(key, value)| {
                (
                    key.to_string_lossy().into_owned(),
                    value
                        .map(|v| v.to_string_lossy().into_owned())
                        .unwrap_or_default(),
                )
            })
            .collect();
        assert_eq!(
            env_embedded_set
                .get("NAC_FAST_USERMODE_DIR")
                .map(String::as_str),
            Some("/opt/fast-usermode")
        );
    }

    #[test]
    fn build_launch_command_passes_preset_engineering_and_vuc_strict_env() {
        let defaults = LauncherConfig::default();
        let (_, env_default) = build_launch_command(&defaults, Some(&HashMap::new()));
        assert!(!env_default.contains_key("NAC_CAR_PRESET"));
        assert!(!env_default.contains_key("NAC_ENGINEERING_MODE"));
        assert_eq!(
            env_default.get("NAC_VUC_STRICT").map(String::as_str),
            Some("1")
        );

        let native_cfg = LauncherConfig {
            arch: EmulationArch::Native,
            car_brand: "ds".into(),
            car_powertrain: "phev-4wd".into(),
            engineering_mode: true,
            vuc_strict: false,
            ..Default::default()
        };
        let (_, env_native) = build_launch_command(&native_cfg, Some(&HashMap::new()));
        assert_eq!(
            env_native.get("NAC_CAR_PRESET").map(String::as_str),
            Some("ds/phev-4wd")
        );
        assert_eq!(
            env_native.get("NAC_ENGINEERING_MODE").map(String::as_str),
            Some("1")
        );
        assert_eq!(
            env_native.get("NAC_VUC_STRICT").map(String::as_str),
            Some("0")
        );

        // Non-native arch omits NAC_CAR_PRESET and NAC_ENGINEERING_MODE, still sets NAC_VUC_STRICT.
        let fast_cfg = LauncherConfig {
            arch: EmulationArch::FastUsermode,
            car_brand: "peugeot".into(),
            car_powertrain: "electric".into(),
            engineering_mode: true,
            vuc_strict: true,
            ..Default::default()
        };
        let (_, env_fast) = build_launch_command(&fast_cfg, Some(&HashMap::new()));
        assert!(!env_fast.contains_key("NAC_CAR_PRESET"));
        assert!(!env_fast.contains_key("NAC_ENGINEERING_MODE"));
        assert_eq!(
            env_fast.get("NAC_VUC_STRICT").map(String::as_str),
            Some("1")
        );
    }
}
