// SPDX-License-Identifier: GPL-3.0-or-later
//! Emulation architecture selection and the Fast-usermode prerequisite probe.
//!
//! Ported near-verbatim from `launcher-rs/src/architecture.rs` (spec §4.3,
//! §9.1 WP4).

use serde::{Deserialize, Serialize};
use std::{path::Path, process::Command};

#[derive(Debug, Default, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum EmulationArch {
    #[default]
    Native,
    FastUsermode,
}

impl EmulationArch {
    pub const LABELS: &'static [&'static str] =
        &["Native (Full Fidelity)", "Fast (Hybrid HVF/KVM)"];

    pub fn label(self) -> &'static str {
        match self {
            Self::Native => Self::LABELS[0],
            Self::FastUsermode => Self::LABELS[1],
        }
    }

    pub fn cli(self) -> &'static str {
        match self {
            Self::Native => "native",
            Self::FastUsermode => "fast-usermode",
        }
    }
}

#[derive(Debug, Deserialize)]
pub struct FastProbe {
    pub ready: bool,
    #[serde(default)]
    missing: Vec<String>,
}

impl FastProbe {
    pub fn run(root: &Path, firmware: &str, fast_usermode_dir: &str) -> Option<Self> {
        let script = "tools/fast_usermode.py";
        if !root.join(script).is_file() {
            return None;
        }
        let mut command = Command::new("python3");
        if !firmware.is_empty() {
            command.env("NAC_ASSETS", crate::runner::expand_config_path(firmware));
        }
        if !fast_usermode_dir.is_empty() {
            command.env(
                "NAC_FAST_USERMODE_DIR",
                crate::runner::expand_config_path(fast_usermode_dir),
            );
        }
        let output = command
            .current_dir(root)
            .args([script, "--probe", "--json"])
            .output()
            .ok()?;
        // A failed prerequisite check can still report useful JSON.
        let result: Self = serde_json::from_slice(&output.stdout).ok()?;
        (output.status.success() || !result.ready).then_some(result)
    }

    pub fn status(result: Option<&Self>) -> String {
        let reason = match result {
            Some(p) if p.ready => return "Fast is ready".into(),
            Some(p) if !p.missing.is_empty() => format!(
                "Fast is unbuilt or unavailable. Missing {}",
                p.missing.join(", ")
            ),
            Some(_) => "Fast is unbuilt or unavailable".into(),
            None => "Fast probe unavailable".into(),
        };
        format!("{reason} · Build with ./tools/build_fast_usermode.sh")
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn fast_status_labels() {
        let ready = serde_json::from_str(r#"{"ready":true,"accel":"hvf"}"#).unwrap();
        assert_eq!(FastProbe::status(Some(&ready)), "Fast is ready");
        let missing =
            serde_json::from_str(r#"{"ready":false,"missing":["kernel","qemu-arm"]}"#).unwrap();
        let label = FastProbe::status(Some(&missing));
        assert!(label.contains("unbuilt") && label.contains("kernel, qemu-arm"));
        assert!(label.contains("./tools/build_fast_usermode.sh"));
        let empty = tempfile::tempdir().unwrap();
        let fallback = FastProbe::status(FastProbe::run(empty.path(), "", "").as_ref());
        assert!(
            fallback.contains("probe unavailable")
                && fallback.contains("./tools/build_fast_usermode.sh")
        );
    }

    #[test]
    fn fast_probe_forwards_fast_usermode_dir_env_when_non_empty() {
        let root = tempfile::tempdir().unwrap();
        let tools = root.path().join("tools");
        std::fs::create_dir_all(&tools).unwrap();
        let capture = tools.join("env_capture.txt");
        // Tiny stub standing in for tools/fast_usermode.py: records the
        // NAC_FAST_USERMODE_DIR it receives, then reports ready JSON.
        std::fs::write(
            tools.join("fast_usermode.py"),
            format!(
                "import json, os\nwith open({:?}, 'w') as f:\n    f.write(os.environ.get('NAC_FAST_USERMODE_DIR', '<unset>'))\nprint(json.dumps({{'ready': True}}))\n",
                capture.to_string_lossy()
            ),
        )
        .unwrap();

        let probe = FastProbe::run(root.path(), "", "/opt/fast-usermode").expect("probe runs");
        assert!(probe.ready);
        assert_eq!(
            std::fs::read_to_string(&capture).unwrap(),
            "/opt/fast-usermode"
        );

        let probe = FastProbe::run(root.path(), "", "").expect("probe runs");
        assert!(probe.ready);
        assert_eq!(std::fs::read_to_string(&capture).unwrap(), "<unset>");
    }
}
