// SPDX-License-Identifier: GPL-3.0-or-later
//! Self-contained auto-update engine for the PSA NAC Emulator launcher.
//!
//! Uses only `serde_json` and standard system tools (`curl`, `shasum`/`sha256sum`,
//! `hdiutil`, `ditto`, `xattr`, `open`) with mandatory SHA-256 verification and
//! atomic rollback-safe installation.

use std::cmp::Ordering;
use std::collections::HashMap;
use std::fmt;
use std::fs;
use std::io;
use std::path::{Component, Path, PathBuf};
use std::process::Command;
#[cfg(any(target_os = "macos", target_os = "linux"))]
use std::process::Stdio;
use std::sync::atomic::{AtomicU64, Ordering as AtomicOrdering};
use std::time::{SystemTime, UNIX_EPOCH};

use serde_json::Value;

pub const GITHUB_LATEST_RELEASE_API: &str =
    "https://api.github.com/repos/rootedetc/psa-nac-emulation/releases/latest";
pub const CHECKSUMS_ASSET_NAME: &str = "SHA256SUMS.txt";
#[cfg(target_os = "macos")]
pub const MACOS_APP_BUNDLE_NAME: &str = "PSA NAC Emulator.app";

const GITHUB_RELEASE_TAG_BASE: &str = "https://github.com/rootedetc/psa-nac-emulation/releases/tag";
const USER_AGENT: &str = "psa-nac-emulator";
const CHECK_TIMEOUT_SECS: &str = "8";
const CHECKSUM_DOWNLOAD_TIMEOUT_SECS: &str = "30";
const ASSET_DOWNLOAD_TIMEOUT_SECS: &str = "600";

static UNIQUE_COUNTER: AtomicU64 = AtomicU64::new(0);

/// Parsed semantic version (`major.minor.patch` with optional pre-release).
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct SemVer {
    pub major: u64,
    pub minor: u64,
    pub patch: u64,
    pub pre_release: Option<String>,
}

impl SemVer {
    /// Parse a version string such as `"v0.2.0"`, `"0.2.0"`, or `"1.2.3-rc.1+build.4"`.
    pub fn parse(input: &str) -> Option<Self> {
        let trimmed = input.trim();
        let without_v = trimmed
            .strip_prefix('v')
            .or_else(|| trimmed.strip_prefix('V'))
            .unwrap_or(trimmed);

        let without_build = match without_v.split_once('+') {
            Some((core, build)) if !build.is_empty() && is_valid_metadata(build) => core,
            Some(_) => return None,
            None => without_v,
        };

        let (core, pre_release) = match without_build.split_once('-') {
            Some((core, pre)) => {
                if pre.is_empty() || !is_valid_prerelease(pre) {
                    return None;
                }
                (core, Some(pre.to_string()))
            }
            None => (without_build, None),
        };

        let mut parts = core.split('.');
        let major = parse_ascii_u64(parts.next()?)?;
        let minor = parse_ascii_u64(parts.next()?)?;
        let patch = parse_ascii_u64(parts.next()?)?;
        if parts.next().is_some() {
            return None;
        }

        Some(Self {
            major,
            minor,
            patch,
            pre_release,
        })
    }
}

impl Ord for SemVer {
    fn cmp(&self, other: &Self) -> Ordering {
        (self.major, self.minor, self.patch)
            .cmp(&(other.major, other.minor, other.patch))
            .then_with(|| match (&self.pre_release, &other.pre_release) {
                (None, None) => Ordering::Equal,
                // Stable release always sorts higher than a pre-release of the same core version.
                (None, Some(_)) => Ordering::Greater,
                (Some(_), None) => Ordering::Less,
                (Some(a), Some(b)) => compare_prerelease(a, b),
            })
    }
}

impl PartialOrd for SemVer {
    fn partial_cmp(&self, other: &Self) -> Option<Ordering> {
        Some(self.cmp(other))
    }
}

impl fmt::Display for SemVer {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}.{}.{}", self.major, self.minor, self.patch)?;
        if let Some(pre) = &self.pre_release {
            write!(f, "-{pre}")?;
        }
        Ok(())
    }
}

fn parse_ascii_u64(part: &str) -> Option<u64> {
    if part.is_empty() || !part.bytes().all(|b| b.is_ascii_digit()) {
        return None;
    }
    part.parse::<u64>().ok()
}

fn is_valid_metadata(meta: &str) -> bool {
    meta.split('.')
        .all(|id| !id.is_empty() && id.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-'))
}

fn is_valid_prerelease(pre: &str) -> bool {
    is_valid_metadata(pre)
}

fn compare_prerelease(a: &str, b: &str) -> Ordering {
    let mut a_ids = a.split('.');
    let mut b_ids = b.split('.');
    loop {
        match (a_ids.next(), b_ids.next()) {
            (Some(ai), Some(bi)) => {
                let ord = compare_prerelease_id(ai, bi);
                if ord != Ordering::Equal {
                    return ord;
                }
            }
            (None, None) => return Ordering::Equal,
            (None, Some(_)) => return Ordering::Less,
            (Some(_), None) => return Ordering::Greater,
        }
    }
}

fn compare_prerelease_id(a: &str, b: &str) -> Ordering {
    let a_num = a.bytes().all(|c| c.is_ascii_digit());
    let b_num = b.bytes().all(|c| c.is_ascii_digit());
    match (a_num, b_num) {
        (true, true) => {
            let a_trim = a.trim_start_matches('0');
            let b_trim = b.trim_start_matches('0');
            a_trim
                .len()
                .cmp(&b_trim.len())
                .then_with(|| a_trim.cmp(b_trim))
        }
        (true, false) => Ordering::Less,
        (false, true) => Ordering::Greater,
        (false, false) => a.cmp(b),
    }
}

/// Supported platform/architecture release targets.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PlatformTarget {
    MacOsArm64,
    LinuxX86_64,
    LinuxAarch64,
    Unsupported,
}

impl PlatformTarget {
    /// Detect the target for the currently running binary.
    pub fn current() -> Self {
        Self::from_os_arch(std::env::consts::OS, std::env::consts::ARCH)
    }

    /// Map Rust `std::env::consts::{OS, ARCH}` values to a release target.
    pub fn from_os_arch(os: &str, arch: &str) -> Self {
        match (os, arch) {
            ("macos", "aarch64") => Self::MacOsArm64,
            ("linux", "x86_64") => Self::LinuxX86_64,
            ("linux", "aarch64") => Self::LinuxAarch64,
            _ => Self::Unsupported,
        }
    }

    /// Expected GitHub release asset filename for this target.
    pub fn asset_name(self) -> Option<&'static str> {
        match self {
            Self::MacOsArm64 => Some("PSA-NAC-Emulator-macos-arm64.dmg"),
            Self::LinuxX86_64 => Some("PSA-NAC-Emulator-linux-x86_64.AppImage"),
            Self::LinuxAarch64 => Some("PSA-NAC-Emulator-linux-aarch64.AppImage"),
            Self::Unsupported => None,
        }
    }
}

/// Metadata for an available release update targeting this platform.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct ReleaseInfo {
    pub tag: String,
    pub version: SemVer,
    pub html_url: String,
    pub asset_name: String,
    pub asset_url: String,
    pub checksums_url: Option<String>,
}

/// Current state of the auto-updater state machine.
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

/// Parse GitHub's `/releases/latest` JSON response and compare against `current_version`.
///
/// Drafts and pre-releases are skipped and reported as [`UpdateState::UpToDate`].
pub fn parse_latest_release_json(
    json: &str,
    current_version: &str,
    target: PlatformTarget,
) -> UpdateState {
    let Some(current) = SemVer::parse(current_version) else {
        return UpdateState::Error(format!("Invalid current version: {current_version:?}"));
    };

    let value: Value = match serde_json::from_str(json) {
        Ok(v) => v,
        Err(err) => return UpdateState::Error(format!("Failed to parse release metadata: {err}")),
    };

    let Some(obj) = value.as_object() else {
        return UpdateState::Error("Release metadata must be a JSON object.".to_string());
    };

    if obj.get("draft").and_then(Value::as_bool).unwrap_or(false)
        || obj
            .get("prerelease")
            .and_then(Value::as_bool)
            .unwrap_or(false)
    {
        return UpdateState::UpToDate;
    }

    let Some(tag) = obj
        .get("tag_name")
        .and_then(Value::as_str)
        .map(str::trim)
        .filter(|s| !s.is_empty())
    else {
        return UpdateState::Error("Release metadata is missing tag_name.".to_string());
    };

    let Some(release_version) = SemVer::parse(tag) else {
        return UpdateState::Error(format!(
            "Release tag is not a valid semver version: {tag:?}"
        ));
    };

    if release_version <= current {
        return UpdateState::UpToDate;
    }

    let Some(expected_asset) = target.asset_name() else {
        return UpdateState::Error(
            "Automatic updates are not supported on this platform.".to_string(),
        );
    };

    let html_url = match obj
        .get("html_url")
        .and_then(Value::as_str)
        .map(str::trim)
        .filter(|s| !s.is_empty())
    {
        Some(url) => match validate_https_url(url) {
            Ok(valid) => valid.to_string(),
            Err(err) => return UpdateState::Error(format!("Invalid release html_url: {err}")),
        },
        None => format!("{GITHUB_RELEASE_TAG_BASE}/{tag}"),
    };

    let mut asset_url: Option<String> = None;
    let mut checksums_url: Option<String> = None;

    if let Some(assets) = obj.get("assets").and_then(Value::as_array) {
        for asset in assets {
            let Some(name) = asset.get("name").and_then(Value::as_str) else {
                continue;
            };
            let Some(raw_url) = asset
                .get("browser_download_url")
                .and_then(Value::as_str)
                .map(str::trim)
                .filter(|s| !s.is_empty())
            else {
                continue;
            };

            if name == expected_asset {
                match validate_https_url(raw_url) {
                    Ok(valid) => asset_url = Some(valid.to_string()),
                    Err(err) => {
                        return UpdateState::Error(format!(
                            "Invalid download URL for {expected_asset}: {err}"
                        ));
                    }
                }
            } else if name == CHECKSUMS_ASSET_NAME {
                match validate_https_url(raw_url) {
                    Ok(valid) => checksums_url = Some(valid.to_string()),
                    Err(err) => {
                        return UpdateState::Error(format!(
                            "Invalid download URL for {CHECKSUMS_ASSET_NAME}: {err}"
                        ));
                    }
                }
            }
        }
    }

    let Some(asset_url) = asset_url else {
        return UpdateState::Error(format!(
            "Release {tag} does not include asset {expected_asset}."
        ));
    };

    UpdateState::Available(ReleaseInfo {
        tag: tag.to_string(),
        version: release_version,
        html_url,
        asset_name: expected_asset.to_string(),
        asset_url,
        checksums_url,
    })
}

/// Parse the contents of a `SHA256SUMS.txt` file into a map of `filename -> lowercase hex digest`.
///
/// Supports standard `sha256sum` / `shasum -a 256` formats (`<hex>  <name>` and `<hex> *<name>`),
/// strips optional leading `./`, and ignores blank lines, comments, and malformed entries.
pub fn parse_sha256sums(contents: &str) -> HashMap<String, String> {
    let mut map = HashMap::new();
    for raw_line in contents.lines() {
        let line = raw_line.trim_start();
        if line.is_empty() || line.starts_with('#') {
            continue;
        }
        let Some(ws_idx) = line.find(|c: char| c.is_ascii_whitespace()) else {
            continue;
        };
        let digest = &line[..ws_idx];
        if !is_valid_sha256_hex(digest) {
            continue;
        }
        let rest = line[ws_idx..].trim_start_matches([' ', '\t']);
        let rest = rest.strip_prefix('*').unwrap_or(rest);
        let rest = rest.trim_end_matches(['\r', '\n']);
        let name = rest.strip_prefix("./").unwrap_or(rest);
        if name.is_empty() {
            continue;
        }
        map.insert(name.to_string(), digest.to_ascii_lowercase());
    }
    map
}

/// Verify that `path` matches `expected_hex` using system `shasum` or `sha256sum`.
pub fn verify_file_sha256(path: &Path, expected_hex: &str) -> Result<(), String> {
    let expected = expected_hex.trim();
    if !is_valid_sha256_hex(expected) {
        return Err("Expected SHA-256 digest is not a valid 64-character hex string.".to_string());
    }
    let expected_lower = expected.to_ascii_lowercase();
    let actual_lower = compute_file_sha256(path)?;

    if !constant_time_eq_bytes(actual_lower.as_bytes(), expected_lower.as_bytes()) {
        return Err(format!(
            "SHA-256 checksum mismatch for {}: expected {expected_lower}, got {actual_lower}",
            path.display()
        ));
    }
    Ok(())
}

/// Check GitHub for a newer stable release targeting the current platform.
pub fn check_for_update(current_version: &str) -> UpdateState {
    let target = PlatformTarget::current();
    if target == PlatformTarget::Unsupported {
        return UpdateState::Error(
            "Automatic updates are not supported on this platform.".to_string(),
        );
    }

    let output = match Command::new("curl")
        .args([
            "-fsSL",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--max-time",
            CHECK_TIMEOUT_SECS,
            "-H",
            "Accept: application/vnd.github+json",
            "-H",
            &format!("User-Agent: {USER_AGENT}"),
            "--",
            GITHUB_LATEST_RELEASE_API,
        ])
        .output()
    {
        Ok(out) => out,
        Err(err) if err.kind() == io::ErrorKind::NotFound => {
            return UpdateState::Error("curl is required to check for updates.".to_string());
        }
        Err(err) => {
            return UpdateState::Error(format!("Failed to run curl to check for updates: {err}"));
        }
    };

    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
        let detail = if stderr.is_empty() {
            format!("curl exited with status {}", output.status)
        } else {
            stderr
        };
        return UpdateState::Error(format!("Update check failed: {detail}"));
    }

    let body = match String::from_utf8(output.stdout) {
        Ok(text) => text,
        Err(err) => {
            return UpdateState::Error(format!("Release response was not valid UTF-8: {err}"));
        }
    };

    parse_latest_release_json(&body, current_version, target)
}

/// Download, strictly verify via SHA-256, and atomically install the given release.
///
/// Returns the path to the updated `.app` bundle (macOS) or `.AppImage` (Linux) so the
/// caller can pass it to [`relaunch_app`] and exit.
pub fn download_and_install_update(info: &ReleaseInfo) -> Result<PathBuf, String> {
    download_and_install_update_with_progress(info, |_| {})
}

/// Same as [`download_and_install_update`], reporting state transitions via `on_state`.
pub fn download_and_install_update_with_progress<F>(
    info: &ReleaseInfo,
    mut on_state: F,
) -> Result<PathBuf, String>
where
    F: FnMut(UpdateState),
{
    validate_asset_name(&info.asset_name)?;
    let asset_url = validate_https_url(&info.asset_url)?;
    let Some(checksums_url_raw) = info.checksums_url.as_deref() else {
        return Err(format!(
            "Refusing to install {}: release {} is missing {CHECKSUMS_ASSET_NAME}.",
            info.asset_name, info.tag
        ));
    };
    let checksums_url = validate_https_url(checksums_url_raw)?;

    // Fail fast before downloading large binaries if this build cannot be updated in place.
    let target = resolve_install_target()?;

    let temp_dir = TempDirGuard::new("psa-nac-update")?;
    let checksums_path = temp_dir.path().join(CHECKSUMS_ASSET_NAME);
    let asset_path = temp_dir.path().join(&info.asset_name);

    on_state(UpdateState::Downloading(info.asset_name.clone()));

    download_file_https(
        checksums_url,
        &checksums_path,
        CHECKSUM_DOWNLOAD_TIMEOUT_SECS,
    )?;
    let checksums_text = fs::read_to_string(&checksums_path)
        .map_err(|err| format!("Failed to read downloaded {CHECKSUMS_ASSET_NAME}: {err}"))?;
    let sums = parse_sha256sums(&checksums_text);
    let Some(expected_sha256) = sums.get(&info.asset_name) else {
        return Err(format!(
            "Refusing to install {}: no SHA-256 entry found in {CHECKSUMS_ASSET_NAME}.",
            info.asset_name
        ));
    };

    download_file_https(asset_url, &asset_path, ASSET_DOWNLOAD_TIMEOUT_SECS)?;
    verify_file_sha256(&asset_path, expected_sha256)?;

    on_state(UpdateState::Installing);

    let installed_path = install_verified_asset(&asset_path, &target, temp_dir.path())?;
    on_state(UpdateState::ReadyToRelaunch);
    Ok(installed_path)
}

/// Launch the updated application bundle (macOS) or AppImage (Linux).
pub fn relaunch_app(path: &Path) -> Result<(), String> {
    if !path.exists() {
        return Err(format!(
            "Updated application not found at {}",
            path.display()
        ));
    }

    #[cfg(target_os = "macos")]
    {
        let output = Command::new("open")
            .arg("-n")
            .arg(path)
            .output()
            .map_err(|err| format!("Failed to launch open -n {}: {err}", path.display()))?;
        if !output.status.success() {
            let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
            let detail = if stderr.is_empty() {
                format!("exit status {}", output.status)
            } else {
                stderr
            };
            return Err(format!("Failed to relaunch {}: {detail}", path.display()));
        }
        Ok(())
    }

    #[cfg(target_os = "linux")]
    {
        Command::new(path)
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .spawn()
            .map_err(|err| format!("Failed to relaunch {}: {err}", path.display()))?;
        Ok(())
    }

    #[cfg(not(any(target_os = "macos", target_os = "linux")))]
    {
        let _ = path;
        Err("Relaunching is not supported on this platform.".to_string())
    }
}

fn is_valid_sha256_hex(s: &str) -> bool {
    s.len() == 64 && s.bytes().all(|b| b.is_ascii_hexdigit())
}

fn constant_time_eq_bytes(a: &[u8], b: &[u8]) -> bool {
    if a.len() != b.len() {
        return false;
    }
    let mut diff = 0u8;
    for (x, y) in a.iter().zip(b.iter()) {
        diff |= x ^ y;
    }
    diff == 0
}

fn validate_https_url(url: &str) -> Result<&str, String> {
    let trimmed = url.trim();
    if trimmed.is_empty() {
        return Err("URL is empty.".to_string());
    }
    if !trimmed.starts_with("https://") {
        return Err(format!("URL must use https:// ({trimmed})"));
    }
    Ok(trimmed)
}

fn validate_asset_name(name: &str) -> Result<(), String> {
    if name.is_empty() {
        return Err("Asset name is empty.".to_string());
    }
    if name.contains('/') || name.contains('\\') {
        return Err(format!(
            "Asset name must not contain path separators: {name}"
        ));
    }
    let mut components = Path::new(name).components();
    match (components.next(), components.next()) {
        (Some(Component::Normal(_)), None) => Ok(()),
        _ => Err(format!("Invalid asset name: {name}")),
    }
}

fn unique_suffix() -> String {
    let pid = std::process::id();
    let nanos = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .map(|d| d.as_nanos())
        .unwrap_or(0);
    let seq = UNIQUE_COUNTER.fetch_add(1, AtomicOrdering::Relaxed);
    format!("{pid}-{nanos}-{seq}")
}

fn download_file_https(url: &str, dest: &Path, timeout_secs: &str) -> Result<(), String> {
    let output = Command::new("curl")
        .args([
            "-fsSL",
            "--proto",
            "=https",
            "--proto-redir",
            "=https",
            "--max-time",
            timeout_secs,
            "-H",
            &format!("User-Agent: {USER_AGENT}"),
            "-o",
        ])
        .arg(dest)
        .arg("--")
        .arg(url)
        .output()
        .map_err(|err| {
            if err.kind() == io::ErrorKind::NotFound {
                "curl is required to download updates.".to_string()
            } else {
                format!("Failed to run curl to download update: {err}")
            }
        })?;

    if !output.status.success() {
        let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
        let detail = if stderr.is_empty() {
            format!("curl exited with status {}", output.status)
        } else {
            stderr
        };
        return Err(format!("Download failed for {url}: {detail}"));
    }
    Ok(())
}

pub(crate) fn compute_file_sha256(path: &Path) -> Result<String, String> {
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
        let token = stdout
            .split_whitespace()
            .next()
            .map(|t| t.strip_prefix('\\').unwrap_or(t))
            .unwrap_or("");
        if !is_valid_sha256_hex(token) {
            return Err(format!(
                "Unexpected output from {bin} while hashing {}",
                path.display()
            ));
        }
        return Ok(token.to_ascii_lowercase());
    }

    Err(format!(
        "No SHA-256 verification tool available ({}).",
        last_err.unwrap_or_else(|| "tried shasum and sha256sum".to_string())
    ))
}

#[cfg(any(target_os = "macos", test))]
fn find_enclosing_app_bundle(exe_path: &Path) -> Option<PathBuf> {
    for ancestor in exe_path.ancestors() {
        let is_app = ancestor
            .extension()
            .and_then(|e| e.to_str())
            .is_some_and(|e| e.eq_ignore_ascii_case("app"));
        if !is_app {
            continue;
        }
        let Ok(rel) = exe_path.strip_prefix(ancestor) else {
            continue;
        };
        let mut comps = rel.components();
        let first = comps.next().and_then(|c| c.as_os_str().to_str());
        let second = comps.next().and_then(|c| c.as_os_str().to_str());
        if first == Some("Contents") && second == Some("MacOS") && comps.next().is_some() {
            return Some(ancestor.to_path_buf());
        }
    }
    None
}

#[cfg(any(target_os = "macos", target_os = "linux"))]
fn ensure_dir_writable(dir: &Path) -> Result<(), String> {
    let probe = dir.join(format!(".psa-nac-write-test-{}", unique_suffix()));
    match fs::OpenOptions::new()
        .write(true)
        .create_new(true)
        .open(&probe)
    {
        Ok(file) => {
            drop(file);
            let _ = fs::remove_file(&probe);
            Ok(())
        }
        Err(err) => Err(format!(
            "Directory {} is not writable: {err}",
            dir.display()
        )),
    }
}

#[derive(Debug)]
enum InstallTarget {
    #[cfg(target_os = "macos")]
    MacOsApp {
        app_bundle: PathBuf,
        exe_name: Option<std::ffi::OsString>,
    },
    #[cfg(target_os = "linux")]
    LinuxAppImage { appimage_path: PathBuf },
}

fn resolve_install_target() -> Result<InstallTarget, String> {
    #[cfg(target_os = "macos")]
    {
        let exe = std::env::current_exe()
            .map_err(|err| format!("Failed to locate current executable: {err}"))?;
        let Some(app_bundle) = find_enclosing_app_bundle(&exe) else {
            return Err(
                "In-place updates require running from a packaged .app bundle. Download the update manually from the release page."
                    .to_string(),
            );
        };
        let Some(parent) = app_bundle.parent() else {
            return Err(format!(
                "Cannot determine parent directory for {}",
                app_bundle.display()
            ));
        };
        ensure_dir_writable(parent).map_err(|err| {
            format!(
                "Cannot update in place ({err}). If running from a disk image, drag {MACOS_APP_BUNDLE_NAME} to /Applications first, or download the update manually."
            )
        })?;
        Ok(InstallTarget::MacOsApp {
            app_bundle,
            exe_name: exe.file_name().map(std::ffi::OsStr::to_os_string),
        })
    }

    #[cfg(target_os = "linux")]
    {
        let Some(appimage_os) = std::env::var_os("APPIMAGE").filter(|v| !v.is_empty()) else {
            return Err(
                "In-place updates require running from an AppImage ($APPIMAGE is not set). Download the update manually from the release page."
                    .to_string(),
            );
        };
        let appimage_path = PathBuf::from(appimage_os);
        let meta = fs::symlink_metadata(&appimage_path).map_err(|err| {
            format!(
                "Cannot access current AppImage at {}: {err}",
                appimage_path.display()
            )
        })?;
        if meta.is_dir() {
            return Err(format!(
                "APPIMAGE path {} is a directory, not a file.",
                appimage_path.display()
            ));
        }
        let Some(parent) = appimage_path.parent() else {
            return Err(format!(
                "Cannot determine parent directory for {}",
                appimage_path.display()
            ));
        };
        ensure_dir_writable(parent).map_err(|err| {
            format!(
                "Cannot update AppImage in place ({err}). Move it to a writable directory or download the update manually."
            )
        })?;
        Ok(InstallTarget::LinuxAppImage { appimage_path })
    }

    #[cfg(not(any(target_os = "macos", target_os = "linux")))]
    {
        Err("In-place updates are not supported on this platform.".to_string())
    }
}

fn install_verified_asset(
    asset_path: &Path,
    target: &InstallTarget,
    temp_dir: &Path,
) -> Result<PathBuf, String> {
    #[cfg(target_os = "macos")]
    {
        let InstallTarget::MacOsApp {
            app_bundle,
            exe_name,
        } = target;
        install_macos_dmg(asset_path, app_bundle, exe_name.as_deref(), temp_dir)
    }

    #[cfg(target_os = "linux")]
    {
        let _ = temp_dir;
        let InstallTarget::LinuxAppImage { appimage_path } = target;
        install_linux_appimage(asset_path, appimage_path)
    }

    #[cfg(not(any(target_os = "macos", target_os = "linux")))]
    {
        let _ = (asset_path, target, temp_dir);
        Err("In-place updates are not supported on this platform.".to_string())
    }
}

#[cfg(target_os = "macos")]
struct DmgMountGuard {
    mount_point: PathBuf,
    mounted: bool,
}

#[cfg(target_os = "macos")]
impl DmgMountGuard {
    fn attach(dmg_path: &Path, mount_point: &Path) -> Result<Self, String> {
        fs::create_dir(mount_point).map_err(|err| {
            format!(
                "Failed to create DMG mount point {}: {err}",
                mount_point.display()
            )
        })?;
        let output = Command::new("hdiutil")
            .args(["attach", "-nobrowse", "-readonly", "-mountpoint"])
            .arg(mount_point)
            .arg(dmg_path)
            .output()
            .map_err(|err| format!("Failed to run hdiutil attach: {err}"))?;

        if !output.status.success() {
            let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
            let detail = if stderr.is_empty() {
                format!("exit status {}", output.status)
            } else {
                stderr
            };
            return Err(format!("Failed to mount update disk image: {detail}"));
        }

        Ok(Self {
            mount_point: mount_point.to_path_buf(),
            mounted: true,
        })
    }

    fn detach(&mut self) {
        if !self.mounted {
            return;
        }
        let ok = Command::new("hdiutil")
            .arg("detach")
            .arg(&self.mount_point)
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .status()
            .is_ok_and(|s| s.success());
        if !ok {
            let _ = Command::new("hdiutil")
                .args(["detach", "-force"])
                .arg(&self.mount_point)
                .stdin(Stdio::null())
                .stdout(Stdio::null())
                .stderr(Stdio::null())
                .status();
        }
        self.mounted = false;
    }
}

#[cfg(target_os = "macos")]
impl Drop for DmgMountGuard {
    fn drop(&mut self) {
        self.detach();
    }
}

#[cfg(target_os = "macos")]
fn install_macos_dmg(
    dmg_path: &Path,
    target_app: &Path,
    exe_name: Option<&std::ffi::OsStr>,
    temp_dir: &Path,
) -> Result<PathBuf, String> {
    let parent = target_app.parent().ok_or_else(|| {
        format!(
            "Cannot determine parent directory of {}",
            target_app.display()
        )
    })?;

    let mount_point = temp_dir.join("dmg-mount");
    let mut mount_guard = DmgMountGuard::attach(dmg_path, &mount_point)?;

    let source_app = mount_point.join(MACOS_APP_BUNDLE_NAME);
    if !source_app.is_dir() {
        return Err(format!(
            "Mounted disk image does not contain {MACOS_APP_BUNDLE_NAME}."
        ));
    }
    validate_macos_bundle(&source_app, exe_name)?;

    let suffix = unique_suffix();
    let staging_app = parent.join(format!(".psa-nac-update-stage-{suffix}.app"));
    let backup_app = parent.join(format!(".psa-nac-update-backup-{suffix}.app"));

    let ditto_out = Command::new("ditto")
        .arg(&source_app)
        .arg(&staging_app)
        .output()
        .map_err(|err| format!("Failed to run ditto: {err}"))?;
    if !ditto_out.status.success() {
        let _ = fs::remove_dir_all(&staging_app);
        let stderr = String::from_utf8_lossy(&ditto_out.stderr)
            .trim()
            .to_string();
        let detail = if stderr.is_empty() {
            format!("exit status {}", ditto_out.status)
        } else {
            stderr
        };
        return Err(format!("Failed to copy new application bundle: {detail}"));
    }

    // Best-effort removal of quarantine attribute before swapping into place.
    let _ = Command::new("xattr")
        .args(["-dr", "com.apple.quarantine"])
        .arg(&staging_app)
        .stdin(Stdio::null())
        .stdout(Stdio::null())
        .stderr(Stdio::null())
        .status();

    if let Err(err) = validate_macos_bundle(&staging_app, exe_name) {
        let _ = fs::remove_dir_all(&staging_app);
        return Err(format!(
            "Staged application bundle failed validation: {err}"
        ));
    }

    // Atomic rollback-safe swap on the same filesystem.
    if let Err(err) = fs::rename(target_app, &backup_app) {
        let _ = fs::remove_dir_all(&staging_app);
        return Err(format!(
            "Failed to move current application aside for update: {err}"
        ));
    }

    if let Err(err) = fs::rename(&staging_app, target_app) {
        let rollback_res = fs::rename(&backup_app, target_app);
        let _ = fs::remove_dir_all(&staging_app);
        return match rollback_res {
            Ok(()) => Err(format!(
                "Failed to move updated application into place ({err}). Previous version was restored."
            )),
            Err(rb_err) => Err(format!(
                "Failed to move updated application into place ({err}), and rollback failed ({rb_err}). Backup remains at {}",
                backup_app.display()
            )),
        };
    }

    // Swap succeeded; remove backup and detach DMG.
    let _ = fs::remove_dir_all(&backup_app);
    mount_guard.detach();

    Ok(target_app.to_path_buf())
}

#[cfg(target_os = "macos")]
fn validate_macos_bundle(bundle: &Path, exe_name: Option<&std::ffi::OsStr>) -> Result<(), String> {
    let info_plist = bundle.join("Contents").join("Info.plist");
    if !info_plist.is_file() {
        return Err(format!("missing {}", info_plist.display()));
    }
    let macos_dir = bundle.join("Contents").join("MacOS");
    if !macos_dir.is_dir() {
        return Err(format!("missing {}", macos_dir.display()));
    }
    if let Some(name) = exe_name
        && macos_dir.join(name).is_file()
    {
        return Ok(());
    }
    let has_entry = fs::read_dir(&macos_dir)
        .map_err(|err| format!("failed to read {}: {err}", macos_dir.display()))?
        .next()
        .is_some();
    if !has_entry {
        return Err(format!("{} is empty", macos_dir.display()));
    }
    Ok(())
}

#[cfg(target_os = "linux")]
fn install_linux_appimage(downloaded: &Path, target_appimage: &Path) -> Result<PathBuf, String> {
    use std::os::unix::fs::PermissionsExt;

    let parent = target_appimage.parent().ok_or_else(|| {
        format!(
            "Cannot determine parent directory of {}",
            target_appimage.display()
        )
    })?;
    let staging_path = parent.join(format!(
        ".psa-nac-update-stage-{}.AppImage",
        unique_suffix()
    ));

    let copy_res = (|| -> Result<(), String> {
        let mut src = fs::File::open(downloaded)
            .map_err(|err| format!("Failed to open verified AppImage: {err}"))?;
        let mut dst = fs::OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(&staging_path)
            .map_err(|err| {
                format!(
                    "Failed to create staging AppImage {}: {err}",
                    staging_path.display()
                )
            })?;
        io::copy(&mut src, &mut dst)
            .map_err(|err| format!("Failed to write staging AppImage: {err}"))?;
        let mut perms = dst
            .metadata()
            .map_err(|err| format!("Failed to read staging AppImage permissions: {err}"))?
            .permissions();
        perms.set_mode(0o755);
        dst.set_permissions(perms)
            .map_err(|err| format!("Failed to mark staging AppImage executable: {err}"))?;
        dst.sync_all()
            .map_err(|err| format!("Failed to sync staging AppImage to disk: {err}"))?;
        Ok(())
    })();

    if let Err(err) = copy_res {
        let _ = fs::remove_file(&staging_path);
        return Err(err);
    }

    if let Err(err) = fs::rename(&staging_path, target_appimage) {
        let _ = fs::remove_file(&staging_path);
        return Err(format!(
            "Failed to replace AppImage at {}: {err}",
            target_appimage.display()
        ));
    }

    Ok(target_appimage.to_path_buf())
}

struct TempDirGuard {
    path: PathBuf,
}

impl TempDirGuard {
    fn new(prefix: &str) -> Result<Self, String> {
        let base = std::env::temp_dir();
        for _ in 0..8 {
            let candidate = base.join(format!("{prefix}-{}", unique_suffix()));
            let mut builder = fs::DirBuilder::new();
            #[cfg(unix)]
            {
                use std::os::unix::fs::DirBuilderExt;
                builder.mode(0o700);
            }
            match builder.create(&candidate) {
                Ok(()) => return Ok(Self { path: candidate }),
                Err(err) if err.kind() == io::ErrorKind::AlreadyExists => continue,
                Err(err) => {
                    return Err(format!(
                        "Failed to create temporary update directory {}: {err}",
                        candidate.display()
                    ));
                }
            }
        }
        Err("Failed to create a unique temporary update directory.".to_string())
    }

    fn path(&self) -> &Path {
        &self.path
    }
}

impl Drop for TempDirGuard {
    fn drop(&mut self) {
        let _ = fs::remove_dir_all(&self.path);
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sample_release_json(tag: &str, draft: bool, prerelease: bool, assets_json: &str) -> String {
        format!(
            r#"{{
                "tag_name": "{tag}",
                "html_url": "https://github.com/rootedetc/psa-nac-emulation/releases/tag/{tag}",
                "draft": {draft},
                "prerelease": {prerelease},
                "assets": {assets_json}
            }}"#
        )
    }

    const FULL_ASSETS: &str = r#"[
        {
            "name": "PSA-NAC-Emulator-macos-arm64.dmg",
            "browser_download_url": "https://github.com/rootedetc/psa-nac-emulation/releases/download/v0.2.0/PSA-NAC-Emulator-macos-arm64.dmg"
        },
        {
            "name": "PSA-NAC-Emulator-linux-x86_64.AppImage",
            "browser_download_url": "https://github.com/rootedetc/psa-nac-emulation/releases/download/v0.2.0/PSA-NAC-Emulator-linux-x86_64.AppImage"
        },
        {
            "name": "PSA-NAC-Emulator-linux-aarch64.AppImage",
            "browser_download_url": "https://github.com/rootedetc/psa-nac-emulation/releases/download/v0.2.0/PSA-NAC-Emulator-linux-aarch64.AppImage"
        },
        {
            "name": "SHA256SUMS.txt",
            "browser_download_url": "https://github.com/rootedetc/psa-nac-emulation/releases/download/v0.2.0/SHA256SUMS.txt"
        }
    ]"#;

    #[test]
    fn semver_parse_valid_and_invalid() {
        assert_eq!(
            SemVer::parse("v0.2.0"),
            Some(SemVer {
                major: 0,
                minor: 2,
                patch: 0,
                pre_release: None
            })
        );
        assert_eq!(SemVer::parse("V1.2.3"), SemVer::parse("1.2.3"));
        assert_eq!(SemVer::parse("  0.10.4  "), SemVer::parse("0.10.4"));
        assert_eq!(
            SemVer::parse("v1.2.3-rc.1+build.42"),
            Some(SemVer {
                major: 1,
                minor: 2,
                patch: 3,
                pre_release: Some("rc.1".to_string())
            })
        );

        assert_eq!(SemVer::parse(""), None);
        assert_eq!(SemVer::parse("v1.2"), None);
        assert_eq!(SemVer::parse("1.2.3.4"), None);
        assert_eq!(SemVer::parse("vv1.2.3"), None);
        assert_eq!(SemVer::parse("1.a.3"), None);
        assert_eq!(SemVer::parse("1.2.3-"), None);
        assert_eq!(SemVer::parse("1.2.3+"), None);
        assert_eq!(SemVer::parse("-1.2.3"), None);
        assert_eq!(SemVer::parse("1.2.3-alpha..1"), None);
    }

    #[test]
    fn semver_ordering() {
        let v = |s| SemVer::parse(s).unwrap();
        assert!(v("0.2.0") > v("0.1.9"));
        assert!(v("1.0.0") > v("0.99.99"));
        assert!(v("0.10.0") > v("0.2.0"));
        assert!(v("0.2.0") > v("0.2.0-rc.1"));
        assert!(v("0.2.0-rc.1") > v("0.2.0-beta.2"));
        assert!(v("0.2.0-alpha.10") > v("0.2.0-alpha.2"));
        assert!(v("0.2.0-1") < v("0.2.0-alpha"));
        assert!(v("0.2.0-alpha") < v("0.2.0-alpha.1"));
        assert_eq!(v("0.2.0+build.1"), v("0.2.0+build.2"));
        assert_eq!(v("v0.2.0"), v("0.2.0"));
        assert_eq!(v("0.2.0").to_string(), "0.2.0");
        assert_eq!(v("v0.2.0-rc.1").to_string(), "0.2.0-rc.1");
    }

    #[test]
    fn platform_target_mapping_and_assets() {
        assert_eq!(
            PlatformTarget::from_os_arch("macos", "aarch64"),
            PlatformTarget::MacOsArm64
        );
        assert_eq!(
            PlatformTarget::MacOsArm64.asset_name(),
            Some("PSA-NAC-Emulator-macos-arm64.dmg")
        );
        assert_eq!(
            PlatformTarget::from_os_arch("linux", "x86_64"),
            PlatformTarget::LinuxX86_64
        );
        assert_eq!(
            PlatformTarget::LinuxX86_64.asset_name(),
            Some("PSA-NAC-Emulator-linux-x86_64.AppImage")
        );
        assert_eq!(
            PlatformTarget::from_os_arch("linux", "aarch64"),
            PlatformTarget::LinuxAarch64
        );
        assert_eq!(
            PlatformTarget::LinuxAarch64.asset_name(),
            Some("PSA-NAC-Emulator-linux-aarch64.AppImage")
        );
        assert_eq!(
            PlatformTarget::from_os_arch("macos", "x86_64"),
            PlatformTarget::Unsupported
        );
        assert_eq!(
            PlatformTarget::from_os_arch("windows", "x86_64"),
            PlatformTarget::Unsupported
        );
        assert_eq!(PlatformTarget::Unsupported.asset_name(), None);
    }

    #[test]
    fn parse_release_newer_selects_platform_asset() {
        let json = sample_release_json("v0.2.0", false, false, FULL_ASSETS);

        let mac = parse_latest_release_json(&json, "v0.1.0", PlatformTarget::MacOsArm64);
        assert_eq!(
            mac,
            UpdateState::Available(ReleaseInfo {
                tag: "v0.2.0".to_string(),
                version: SemVer::parse("0.2.0").unwrap(),
                html_url: "https://github.com/rootedetc/psa-nac-emulation/releases/tag/v0.2.0"
                    .to_string(),
                asset_name: "PSA-NAC-Emulator-macos-arm64.dmg".to_string(),
                asset_url: "https://github.com/rootedetc/psa-nac-emulation/releases/download/v0.2.0/PSA-NAC-Emulator-macos-arm64.dmg"
                    .to_string(),
                checksums_url: Some(
                    "https://github.com/rootedetc/psa-nac-emulation/releases/download/v0.2.0/SHA256SUMS.txt"
                        .to_string()
                ),
            })
        );

        match parse_latest_release_json(&json, "0.1.0", PlatformTarget::LinuxX86_64) {
            UpdateState::Available(info) => {
                assert_eq!(info.asset_name, "PSA-NAC-Emulator-linux-x86_64.AppImage");
            }
            other => panic!("expected Available, got {other:?}"),
        }

        match parse_latest_release_json(&json, "0.1.0", PlatformTarget::LinuxAarch64) {
            UpdateState::Available(info) => {
                assert_eq!(info.asset_name, "PSA-NAC-Emulator-linux-aarch64.AppImage");
            }
            other => panic!("expected Available, got {other:?}"),
        }
    }

    #[test]
    fn parse_release_older_equal_draft_and_prerelease() {
        let equal = sample_release_json("v0.2.0", false, false, FULL_ASSETS);
        assert_eq!(
            parse_latest_release_json(&equal, "v0.2.0", PlatformTarget::MacOsArm64),
            UpdateState::UpToDate
        );

        let older = sample_release_json("v0.1.0", false, false, FULL_ASSETS);
        assert_eq!(
            parse_latest_release_json(&older, "v0.2.0", PlatformTarget::MacOsArm64),
            UpdateState::UpToDate
        );

        let draft = sample_release_json("v0.9.0", true, false, FULL_ASSETS);
        assert_eq!(
            parse_latest_release_json(&draft, "v0.1.0", PlatformTarget::MacOsArm64),
            UpdateState::UpToDate
        );

        let pre = sample_release_json("v0.9.0-beta.1", false, true, FULL_ASSETS);
        assert_eq!(
            parse_latest_release_json(&pre, "v0.1.0", PlatformTarget::MacOsArm64),
            UpdateState::UpToDate
        );
    }

    #[test]
    fn parse_release_missing_asset_and_checksums_and_errors() {
        let no_mac_asset = sample_release_json(
            "v0.2.0",
            false,
            false,
            r#"[{
                "name": "PSA-NAC-Emulator-linux-x86_64.AppImage",
                "browser_download_url": "https://github.com/rootedetc/psa-nac-emulation/releases/download/v0.2.0/PSA-NAC-Emulator-linux-x86_64.AppImage"
            }]"#,
        );
        assert!(matches!(
            parse_latest_release_json(&no_mac_asset, "v0.1.0", PlatformTarget::MacOsArm64),
            UpdateState::Error(msg) if msg.contains("PSA-NAC-Emulator-macos-arm64.dmg")
        ));

        match parse_latest_release_json(&no_mac_asset, "v0.1.0", PlatformTarget::LinuxX86_64) {
            UpdateState::Available(info) => assert_eq!(info.checksums_url, None),
            other => panic!("expected Available without checksums, got {other:?}"),
        }

        let insecure_url = sample_release_json(
            "v0.2.0",
            false,
            false,
            r#"[{
                "name": "PSA-NAC-Emulator-macos-arm64.dmg",
                "browser_download_url": "http://example.com/evil.dmg"
            }]"#,
        );
        assert!(matches!(
            parse_latest_release_json(&insecure_url, "v0.1.0", PlatformTarget::MacOsArm64),
            UpdateState::Error(msg) if msg.contains("https://")
        ));

        let full = sample_release_json("v0.2.0", false, false, FULL_ASSETS);
        assert!(matches!(
            parse_latest_release_json(&full, "v0.1.0", PlatformTarget::Unsupported),
            UpdateState::Error(_)
        ));
        assert!(matches!(
            parse_latest_release_json("not json", "v0.1.0", PlatformTarget::MacOsArm64),
            UpdateState::Error(_)
        ));
        assert!(matches!(
            parse_latest_release_json(&full, "invalid", PlatformTarget::MacOsArm64),
            UpdateState::Error(_)
        ));
    }

    #[test]
    fn parse_sha256sums_formats_and_filtering() {
        let h1 = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa";
        let h2 = "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB";
        let h3 = "cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc";
        let input = format!(
            "\n# Release checksums\n\
             {h1}  PSA-NAC-Emulator-macos-arm64.dmg\n\
             {h2} *./PSA-NAC-Emulator-linux-x86_64.AppImage\r\n\
             {h3} PSA-NAC-Emulator-linux-aarch64.AppImage\n\
             short  ignored.dmg\n\
             zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz  badhex.dmg\n\
             {h1}   \n"
        );
        let sums = parse_sha256sums(&input);
        assert_eq!(sums.len(), 3);
        assert_eq!(
            sums.get("PSA-NAC-Emulator-macos-arm64.dmg")
                .map(String::as_str),
            Some(h1)
        );
        assert_eq!(
            sums.get("PSA-NAC-Emulator-linux-x86_64.AppImage")
                .map(String::as_str),
            Some(h2.to_ascii_lowercase().as_str())
        );
        assert_eq!(
            sums.get("PSA-NAC-Emulator-linux-aarch64.AppImage")
                .map(String::as_str),
            Some(h3)
        );
    }

    #[test]
    fn verify_file_sha256_valid_and_mismatch() {
        let tmp = TempDirGuard::new("psa-nac-sha-test").unwrap();
        let file_path = tmp.path().join("empty.bin");
        fs::write(&file_path, b"").unwrap();
        let empty_sha = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";

        assert!(verify_file_sha256(&file_path, empty_sha).is_ok());
        assert!(verify_file_sha256(&file_path, &empty_sha.to_ascii_uppercase()).is_ok());
        assert!(verify_file_sha256(&file_path, &"0".repeat(64)).is_err());
        assert!(verify_file_sha256(&file_path, "not-a-digest").is_err());
    }

    #[test]
    fn download_and_install_fails_closed_without_checksums_or_safe_name() {
        let missing_sums = ReleaseInfo {
            tag: "v0.2.0".to_string(),
            version: SemVer::parse("0.2.0").unwrap(),
            html_url: "https://github.com/rootedetc/psa-nac-emulation/releases/tag/v0.2.0"
                .to_string(),
            asset_name: "PSA-NAC-Emulator-macos-arm64.dmg".to_string(),
            asset_url: "https://example.com/app.dmg".to_string(),
            checksums_url: None,
        };
        let err = download_and_install_update(&missing_sums).unwrap_err();
        assert!(err.contains("SHA256SUMS.txt"), "unexpected error: {err}");

        let traversal = ReleaseInfo {
            asset_name: "../evil.dmg".to_string(),
            checksums_url: Some("https://example.com/SHA256SUMS.txt".to_string()),
            ..missing_sums
        };
        assert!(download_and_install_update(&traversal).is_err());
    }

    #[test]
    fn enclosing_app_bundle_detection() {
        assert_eq!(
            find_enclosing_app_bundle(Path::new(
                "/Applications/PSA NAC Emulator.app/Contents/MacOS/psa-nac-launcher"
            )),
            Some(PathBuf::from("/Applications/PSA NAC Emulator.app"))
        );
        assert_eq!(
            find_enclosing_app_bundle(Path::new(
                "/Users/dev/repo/launcher-rs/target/release/psa-nac-launcher"
            )),
            None
        );
        assert_eq!(
            find_enclosing_app_bundle(Path::new(
                "/Users/dev/weird.app/repo/target/debug/psa-nac-launcher"
            )),
            None
        );
    }

    #[cfg(target_os = "linux")]
    #[test]
    fn linux_appimage_install_replaces_atomically_with_exec_mode() {
        use std::os::unix::fs::PermissionsExt;

        let tmp = TempDirGuard::new("psa-nac-appimage-test").unwrap();
        let downloaded = tmp.path().join("downloaded.AppImage");
        fs::write(&downloaded, b"new image").unwrap();
        let apps = tmp.path().join("apps");
        fs::create_dir_all(&apps).unwrap();
        let target = apps.join("PSA-NAC-Emulator-linux-x86_64.AppImage");
        fs::write(&target, b"old image").unwrap();

        let installed = install_linux_appimage(&downloaded, &target).unwrap();
        assert_eq!(installed, target);
        assert_eq!(fs::read(&target).unwrap(), b"new image");
        assert_eq!(
            fs::metadata(&target).unwrap().permissions().mode() & 0o777,
            0o755
        );
        assert!(
            fs::read_dir(&apps).unwrap().all(|entry| !entry
                .unwrap()
                .file_name()
                .to_string_lossy()
                .contains(".psa-nac-update-stage-")),
            "staging AppImage was left behind"
        );
    }

    #[cfg(target_os = "linux")]
    #[test]
    fn linux_relaunch_spawns_detached_appimage() {
        use std::os::unix::fs::PermissionsExt;

        let tmp = TempDirGuard::new("psa-nac-relaunch-test").unwrap();
        let marker = tmp.path().join("ran");
        let appimage = tmp.path().join("PSA-NAC-Emulator.AppImage");
        fs::write(
            &appimage,
            format!("#!/bin/sh\nprintf ok > '{}'\n", marker.display()),
        )
        .unwrap();
        let mut perms = fs::metadata(&appimage).unwrap().permissions();
        perms.set_mode(0o755);
        fs::set_permissions(&appimage, perms).unwrap();

        relaunch_app(&appimage).unwrap();
        let start = std::time::Instant::now();
        while !marker.exists() {
            assert!(
                start.elapsed() < std::time::Duration::from_secs(5),
                "relaunched AppImage did not run"
            );
            std::thread::sleep(std::time::Duration::from_millis(10));
        }
        assert_eq!(fs::read_to_string(&marker).unwrap(), "ok");
        assert!(relaunch_app(&tmp.path().join("missing.AppImage")).is_err());
    }

    #[test]
    fn url_and_asset_name_validation() {
        assert!(validate_https_url("https://github.com/a/b").is_ok());
        assert!(validate_https_url("http://github.com/a/b").is_err());
        assert!(validate_https_url("file:///etc/passwd").is_err());
        assert!(validate_https_url("").is_err());

        assert!(validate_asset_name("PSA-NAC-Emulator-macos-arm64.dmg").is_ok());
        assert!(validate_asset_name("../escape.dmg").is_err());
        assert!(validate_asset_name("sub/file.dmg").is_err());
        assert!(validate_asset_name("..").is_err());
        assert!(validate_asset_name(".").is_err());
        assert!(validate_asset_name("").is_err());
    }
}
