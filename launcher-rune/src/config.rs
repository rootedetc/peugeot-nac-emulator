// SPDX-License-Identifier: GPL-3.0-or-later
//! Persistent configuration for the PSA NAC Emulator launcher.
//!
//! Matches `~/.config/psa-nac-emulator/config.json` produced by `launcher/config.py`.
//!
//! Ported near-verbatim from `launcher-rs/src/config.rs` (spec §4.2, §9.1 WP4).
//! The schema and path are a hard contract shared with the Python launcher and
//! the GPUI reference — do not drift.

use crate::architecture::EmulationArch;
use serde::{Deserialize, Serialize};
use std::fs;
use std::io;
use std::path::{Path, PathBuf};

pub const VALID_MEMORY_OPTIONS: &[&str] = &["1G", "2G", "4G"];
pub const VALID_SNAPSHOT_MODES: &[&str] = &["off", "save", "load"];
pub const VALID_CAR_BRANDS: &[&str] = &[
    "", "peugeot", "citroen", "ds", "toyota", "opel", "vauxhall", "holden", "fiat",
];
pub const VALID_CAR_POWERTRAINS: &[&str] = &[
    "",
    "petrol",
    "lpg",
    "cng",
    "diesel",
    "phev",
    "phev-4wd",
    "flex",
    "diesel-hybrid",
    "electric",
    "hydrogen",
];

fn is_false(value: &bool) -> bool {
    !*value
}

fn is_true(value: &bool) -> bool {
    *value
}

fn default_true() -> bool {
    true
}

/// Return the default user config file path (`~/.config/psa-nac-emulator/config.json`).
pub fn default_config_path() -> PathBuf {
    dirs::home_dir()
        .unwrap_or_else(|| PathBuf::from("."))
        .join(".config")
        .join("psa-nac-emulator")
        .join("config.json")
}

/// Serializable launcher settings matching `launcher/config.py`.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(default)]
pub struct LauncherConfig {
    #[serde(default)]
    pub arch: EmulationArch,
    pub firmware_dir: String,
    pub usb_mp3_dir: String,
    pub nav_map_img: String,
    pub snapshot_dir: String,
    pub snapshot_mode: String,
    pub guest_hook_dir: String,
    pub qemu_bin: String,
    pub audio_live: bool,
    pub light_mode: bool,
    pub fit_to_screen: bool,
    pub headless: bool,
    pub memory: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub mfi_cert_path: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub mfi_key_path: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub car_brand: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub car_powertrain: String,
    #[serde(default, skip_serializing_if = "String::is_empty")]
    pub fast_usermode_dir: String,
    #[serde(default, skip_serializing_if = "is_false")]
    pub engineering_mode: bool,
    #[serde(default = "default_true", skip_serializing_if = "is_true")]
    pub vuc_strict: bool,
}

impl Default for LauncherConfig {
    fn default() -> Self {
        Self {
            arch: EmulationArch::Native,
            firmware_dir: String::new(),
            usb_mp3_dir: String::new(),
            nav_map_img: String::new(),
            snapshot_dir: String::new(),
            snapshot_mode: "off".to_string(),
            guest_hook_dir: String::new(),
            qemu_bin: String::new(),
            audio_live: true,
            light_mode: false,
            fit_to_screen: true,
            headless: false,
            memory: "2G".to_string(),
            mfi_cert_path: String::new(),
            mfi_key_path: String::new(),
            car_brand: String::new(),
            car_powertrain: String::new(),
            fast_usermode_dir: String::new(),
            engineering_mode: false,
            vuc_strict: true,
        }
    }
}

impl LauncherConfig {
    /// Return a `brand[/powertrain]` spec for `NAC_CAR_PRESET`, or `None` for dump default.
    pub fn car_preset_spec(&self) -> Option<String> {
        let b = self.car_brand.trim();
        let p = self.car_powertrain.trim();
        match (b.is_empty(), p.is_empty()) {
            (true, true) => None,
            (false, true) => Some(b.to_string()),
            (true, false) => Some(p.to_string()),
            (false, false) => Some(format!("{b}/{p}")),
        }
    }

    /// Return a copy with validated/normalized values.
    pub fn normalized(&self) -> Self {
        let memory = if VALID_MEMORY_OPTIONS.contains(&self.memory.as_str()) {
            self.memory.clone()
        } else {
            "2G".to_string()
        };
        let snapshot_mode = if VALID_SNAPSHOT_MODES.contains(&self.snapshot_mode.as_str()) {
            self.snapshot_mode.clone()
        } else {
            "off".to_string()
        };
        let brand = self.car_brand.trim().to_ascii_lowercase();
        let car_brand = if VALID_CAR_BRANDS.contains(&brand.as_str()) {
            brand
        } else {
            String::new()
        };
        let powertrain = self.car_powertrain.trim().to_ascii_lowercase();
        let car_powertrain = if VALID_CAR_POWERTRAINS.contains(&powertrain.as_str()) {
            powertrain
        } else {
            String::new()
        };
        Self {
            arch: self.arch,
            firmware_dir: self.firmware_dir.trim().to_string(),
            usb_mp3_dir: self.usb_mp3_dir.trim().to_string(),
            nav_map_img: self.nav_map_img.trim().to_string(),
            snapshot_dir: self.snapshot_dir.trim().to_string(),
            snapshot_mode,
            guest_hook_dir: self.guest_hook_dir.trim().to_string(),
            qemu_bin: self.qemu_bin.trim().to_string(),
            audio_live: self.audio_live,
            light_mode: self.light_mode,
            fit_to_screen: self.fit_to_screen,
            headless: self.headless,
            memory,
            mfi_cert_path: self.mfi_cert_path.trim().to_string(),
            mfi_key_path: self.mfi_key_path.trim().to_string(),
            car_brand,
            car_powertrain,
            fast_usermode_dir: self.fast_usermode_dir.trim().to_string(),
            engineering_mode: self.engineering_mode,
            vuc_strict: self.vuc_strict,
        }
    }
}

/// Load launcher config from disk, returning defaults if absent or invalid.
pub fn load_config(path: Option<&Path>) -> LauncherConfig {
    let cfg_path = path
        .map(Path::to_path_buf)
        .unwrap_or_else(default_config_path);
    let Ok(raw) = fs::read_to_string(&cfg_path) else {
        return LauncherConfig::default();
    };
    let Ok(parsed) = serde_json::from_str::<LauncherConfig>(&raw) else {
        return LauncherConfig::default();
    };
    parsed.normalized()
}

/// Persist launcher config atomically to disk.
pub fn save_config(config: &LauncherConfig, path: Option<&Path>) -> io::Result<PathBuf> {
    let cfg_path = path
        .map(Path::to_path_buf)
        .unwrap_or_else(default_config_path);
    if let Some(parent) = cfg_path.parent() {
        fs::create_dir_all(parent)?;
    }
    let tmp_path = cfg_path.with_extension("json.tmp");
    let mut payload = serde_json::to_string_pretty(&config.normalized())
        .map_err(|e| io::Error::new(io::ErrorKind::InvalidData, e))?;
    payload.push('\n');
    fs::write(&tmp_path, payload)?;
    fs::rename(&tmp_path, &cfg_path)?;
    Ok(cfg_path)
}

/// Reset settings to defaults and save if a path is provided.
pub fn reset_defaults(path: Option<&Path>) -> LauncherConfig {
    let cfg = LauncherConfig::default();
    if let Some(p) = path {
        let _ = save_config(&cfg, Some(p));
    }
    cfg
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::time::{SystemTime, UNIX_EPOCH};

    fn temp_config_path(label: &str) -> PathBuf {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        std::env::temp_dir()
            .join(format!("psa_nac_launcher_cfg_test_{}_{}", label, nanos))
            .join("config.json")
    }

    #[test]
    fn defaults_match_python_schema() {
        let cfg = LauncherConfig::default();
        assert_eq!(cfg.firmware_dir, "");
        assert_eq!(cfg.snapshot_mode, "off");
        assert!(cfg.audio_live);
        assert!(!cfg.light_mode);
        assert!(cfg.fit_to_screen);
        assert!(!cfg.headless);
        assert_eq!(cfg.memory, "2G");
    }

    #[test]
    fn normalized_clamps_invalid_values_and_trims() {
        let cfg = LauncherConfig {
            firmware_dir: "  /tmp/fw  ".into(),
            memory: "16G".into(),
            snapshot_mode: "bogus".into(),
            ..Default::default()
        }
        .normalized();
        assert_eq!(cfg.firmware_dir, "/tmp/fw");
        assert_eq!(cfg.memory, "2G");
        assert_eq!(cfg.snapshot_mode, "off");
    }

    #[test]
    fn legacy_config_defaults_to_native() {
        let legacy: LauncherConfig = serde_json::from_str(r#"{"memory":"4G"}"#).unwrap();
        assert_eq!(legacy.arch, EmulationArch::Native);
        assert_eq!(legacy.memory, "4G");
        assert_eq!(serde_json::to_value(legacy).unwrap()["arch"], "native");
    }

    #[test]
    fn round_trip_save_and_load() {
        let path = temp_config_path("roundtrip");
        let cfg = LauncherConfig {
            arch: EmulationArch::FastUsermode,
            firmware_dir: "/opt/nac".into(),
            usb_mp3_dir: "/opt/mp3".into(),
            nav_map_img: "/opt/map.img".into(),
            snapshot_dir: "/opt/snap".into(),
            snapshot_mode: "load".into(),
            guest_hook_dir: "/opt/hooks".into(),
            qemu_bin: "/opt/qemu-system-arm".into(),
            audio_live: false,
            light_mode: true,
            fit_to_screen: false,
            headless: true,
            memory: "4G".into(),
            mfi_cert_path: String::new(),
            mfi_key_path: String::new(),
            car_brand: String::new(),
            car_powertrain: String::new(),
            fast_usermode_dir: String::new(),
            engineering_mode: false,
            vuc_strict: true,
        };
        save_config(&cfg, Some(&path)).expect("save_config failed");
        let loaded = load_config(Some(&path));
        assert_eq!(loaded, cfg);
        assert!(!path.with_extension("json.tmp").exists());
        let _ = fs::remove_dir_all(path.parent().unwrap());
    }

    /// Round-trip against a config file written by the GPUI launcher
    /// (launcher-rs): the Rune port must read GPUI-written configs byte-for-byte
    /// compatibly (spec §9.4 Settings parity, §10.9).
    #[test]
    fn round_trip_against_gpui_written_config() {
        let path = temp_config_path("gpui-roundtrip");
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        // Exact bytes `launcher-rs` `save_config` produces for this config
        // (pretty JSON + trailing newline, kebab-case arch).
        let gpui_bytes = r#"{
  "arch": "fast-usermode",
  "firmware_dir": "/opt/nac",
  "usb_mp3_dir": "",
  "nav_map_img": "",
  "snapshot_dir": "",
  "snapshot_mode": "off",
  "guest_hook_dir": "",
  "qemu_bin": "",
  "audio_live": true,
  "light_mode": false,
  "fit_to_screen": true,
  "headless": false,
  "memory": "2G"
}
"#;
        fs::write(&path, gpui_bytes).unwrap();
        let loaded = load_config(Some(&path));
        assert_eq!(loaded.arch, EmulationArch::FastUsermode);
        assert_eq!(loaded.firmware_dir, "/opt/nac");
        assert_eq!(loaded.memory, "2G");
        // Re-saving produces the identical file (schema-identical JSON).
        save_config(&loaded, Some(&path)).expect("save_config failed");
        assert_eq!(fs::read_to_string(&path).unwrap(), gpui_bytes);
        let _ = fs::remove_dir_all(path.parent().unwrap());
    }

    #[test]
    fn load_missing_or_invalid_returns_defaults() {
        let missing = temp_config_path("missing");
        assert_eq!(load_config(Some(&missing)), LauncherConfig::default());

        let invalid = temp_config_path("invalid");
        fs::create_dir_all(invalid.parent().unwrap()).unwrap();
        fs::write(&invalid, "{not valid json").unwrap();
        assert_eq!(load_config(Some(&invalid)), LauncherConfig::default());
        let _ = fs::remove_dir_all(invalid.parent().unwrap());
    }

    #[test]
    fn load_ignores_unknown_fields_and_normalizes() {
        let path = temp_config_path("unknown");
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(
            &path,
            r#"{"memory":"99G","snapshot_mode":"bad","extra_key":123,"audio_live":false}"#,
        )
        .unwrap();
        let loaded = load_config(Some(&path));
        assert_eq!(loaded.memory, "2G");
        assert_eq!(loaded.snapshot_mode, "off");
        assert!(!loaded.audio_live);
        assert!(loaded.fit_to_screen);
        let _ = fs::remove_dir_all(path.parent().unwrap());
    }

    #[test]
    fn default_path_ends_with_expected_suffix() {
        let p = default_config_path();
        assert!(p.ends_with(".config/psa-nac-emulator/config.json"));
    }

    #[test]
    fn mfi_paths_omitted_when_empty_and_round_trip_when_set() {
        let path = temp_config_path("mfi");
        let empty = LauncherConfig::default();
        save_config(&empty, Some(&path)).unwrap();
        let raw_empty = fs::read_to_string(&path).unwrap();
        assert!(!raw_empty.contains("mfi_cert_path"));
        assert!(!raw_empty.contains("mfi_key_path"));

        let with_mfi = LauncherConfig {
            mfi_cert_path: "  /Users/test/certificate.p7b  ".into(),
            mfi_key_path: "  /Users/test/identity.pk8  ".into(),
            ..Default::default()
        };
        save_config(&with_mfi, Some(&path)).unwrap();
        let loaded = load_config(Some(&path));
        assert_eq!(loaded.mfi_cert_path, "/Users/test/certificate.p7b");
        assert_eq!(loaded.mfi_key_path, "/Users/test/identity.pk8");
        let _ = fs::remove_dir_all(path.parent().unwrap());
    }

    #[test]
    fn fast_usermode_dir_omitted_when_empty_trimmed_and_round_tripped_when_set() {
        let path = temp_config_path("fast-usermode-dir");
        let empty = LauncherConfig::default();
        assert_eq!(empty.fast_usermode_dir, "");
        save_config(&empty, Some(&path)).unwrap();
        let raw_empty = fs::read_to_string(&path).unwrap();
        assert!(!raw_empty.contains("fast_usermode_dir"));

        let with_dir = LauncherConfig {
            fast_usermode_dir: "  /opt/fast-usermode  ".into(),
            ..Default::default()
        };
        save_config(&with_dir, Some(&path)).unwrap();
        let raw_set = fs::read_to_string(&path).unwrap();
        assert!(raw_set.contains("\"fast_usermode_dir\": \"/opt/fast-usermode\""));
        let loaded = load_config(Some(&path));
        assert_eq!(loaded.fast_usermode_dir, "/opt/fast-usermode");
        let _ = fs::remove_dir_all(path.parent().unwrap());
    }

    #[test]
    fn vehicle_preset_and_vuc_strict_round_trip_and_normalize() {
        let path = temp_config_path("preset");
        let defaults = LauncherConfig::default();
        assert_eq!(defaults.car_preset_spec(), None);
        assert!(defaults.vuc_strict);
        assert!(!defaults.engineering_mode);
        save_config(&defaults, Some(&path)).unwrap();
        let raw_default = fs::read_to_string(&path).unwrap();
        assert!(!raw_default.contains("car_brand"));
        assert!(!raw_default.contains("vuc_strict"));
        assert!(!raw_default.contains("engineering_mode"));

        let cfg = LauncherConfig {
            car_brand: " DS ".into(),
            car_powertrain: "PHEV-4WD".into(),
            engineering_mode: true,
            vuc_strict: false,
            ..Default::default()
        }
        .normalized();
        assert_eq!(cfg.car_brand, "ds");
        assert_eq!(cfg.car_powertrain, "phev-4wd");
        assert_eq!(cfg.car_preset_spec().as_deref(), Some("ds/phev-4wd"));
        save_config(&cfg, Some(&path)).unwrap();
        let loaded = load_config(Some(&path));
        assert_eq!(loaded.car_brand, "ds");
        assert_eq!(loaded.car_powertrain, "phev-4wd");
        assert!(loaded.engineering_mode);
        assert!(!loaded.vuc_strict);

        let clamped = LauncherConfig {
            car_brand: "bogus".into(),
            car_powertrain: "nuclear".into(),
            ..Default::default()
        }
        .normalized();
        assert_eq!(clamped.car_brand, "");
        assert_eq!(clamped.car_powertrain, "");
        assert_eq!(clamped.car_preset_spec(), None);
        let _ = fs::remove_dir_all(path.parent().unwrap());
    }
}
