// SPDX-License-Identifier: GPL-3.0-or-later
//! Local validation for user-supplied CarPlay MFi certificate (`.p7b`) and
//! identity key (`.pk8`) files.
//!
//! Only file metadata and the leading 2-byte DER SEQUENCE tag (`0x30`) are
//! inspected. Private key contents are never read in full, logged, or
//! serialized.

use std::fs::{self, File};
use std::io::Read;

use crate::runner::expand_tilde;

const MAX_CERT_BYTES: u64 = 64 * 1024;
const MAX_KEY_BYTES: u64 = 16 * 1024;

#[derive(Debug, Clone, PartialEq, Eq, Default)]
pub enum MfiStatus {
    #[default]
    NotConfigured,
    Incomplete(&'static str),
    Invalid(String),
    Ready {
        cert_bytes: u64,
        key_bytes: u64,
    },
}

impl MfiStatus {
    pub fn summary(&self) -> String {
        match self {
            Self::NotConfigured => "Not configured".to_string(),
            Self::Incomplete(msg) => (*msg).to_string(),
            Self::Invalid(msg) => msg.clone(),
            Self::Ready {
                cert_bytes,
                key_bytes,
            } => format!(
                "Files selected · cert {} · key {}",
                format_size(*cert_bytes),
                format_size(*key_bytes)
            ),
        }
    }
}

fn format_size(bytes: u64) -> String {
    if bytes < 1024 {
        format!("{bytes} B")
    } else {
        format!("{:.1} KB", bytes as f64 / 1024.0)
    }
}

fn validate_der_file(raw_path: &str, label: &str, max_bytes: u64) -> Result<u64, String> {
    let path = expand_tilde(raw_path);
    let meta = fs::metadata(&path).map_err(|_| format!("{label} file not found"))?;
    if !meta.is_file() {
        return Err(format!("{label} path is not a file"));
    }
    let len = meta.len();
    if len == 0 {
        return Err(format!("{label} file is empty"));
    }
    if len > max_bytes {
        return Err(format!("{label} file is unexpectedly large"));
    }
    let mut file = File::open(&path).map_err(|_| format!("{label} file is unreadable"))?;
    let mut header = [0u8; 2];
    let n = file
        .read(&mut header)
        .map_err(|_| format!("{label} file is unreadable"))?;
    if n < 2 || header[0] != 0x30 {
        return Err(format!("{label} file is not valid DER"));
    }
    Ok(len)
}

/// Validate user-supplied MFi certificate and identity key paths.
pub fn validate_mfi_paths(cert_path: &str, key_path: &str) -> MfiStatus {
    let cert = cert_path.trim();
    let key = key_path.trim();
    match (cert.is_empty(), key.is_empty()) {
        (true, true) => MfiStatus::NotConfigured,
        (false, true) => MfiStatus::Incomplete("Missing identity key"),
        (true, false) => MfiStatus::Incomplete("Missing certificate"),
        (false, false) => {
            let cert_bytes = match validate_der_file(cert, "Certificate", MAX_CERT_BYTES) {
                Ok(n) => n,
                Err(msg) => return MfiStatus::Invalid(msg),
            };
            let key_bytes = match validate_der_file(key, "Identity key", MAX_KEY_BYTES) {
                Ok(n) => n,
                Err(msg) => return MfiStatus::Invalid(msg),
            };
            MfiStatus::Ready {
                cert_bytes,
                key_bytes,
            }
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;
    use std::time::{SystemTime, UNIX_EPOCH};

    fn make_temp_dir(label: &str) -> PathBuf {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .unwrap()
            .as_nanos();
        let dir = std::env::temp_dir().join(format!("psa_nac_mfi_test_{label}_{nanos}"));
        fs::create_dir_all(&dir).unwrap();
        dir
    }

    #[test]
    fn both_empty_is_not_configured() {
        assert_eq!(validate_mfi_paths("", "   "), MfiStatus::NotConfigured);
        assert_eq!(MfiStatus::NotConfigured.summary(), "Not configured");
    }

    #[test]
    fn only_one_set_is_incomplete() {
        assert_eq!(
            validate_mfi_paths("/tmp/cert.p7b", ""),
            MfiStatus::Incomplete("Missing identity key")
        );
        assert_eq!(
            validate_mfi_paths("", "/tmp/id.pk8"),
            MfiStatus::Incomplete("Missing certificate")
        );
    }

    #[test]
    fn missing_and_directory_paths_are_invalid() {
        let dir = make_temp_dir("missing");
        let missing = dir.join("nope.p7b");
        let key = dir.join("id.pk8");
        fs::write(&key, [0x30, 0x03, 0x02, 0x01, 0x00]).unwrap();

        let status = validate_mfi_paths(
            missing.to_str().unwrap(),
            key.to_str().unwrap(),
        );
        assert_eq!(
            status,
            MfiStatus::Invalid("Certificate file not found".into())
        );

        let dir_status = validate_mfi_paths(dir.to_str().unwrap(), key.to_str().unwrap());
        assert_eq!(
            dir_status,
            MfiStatus::Invalid("Certificate path is not a file".into())
        );
        let _ = fs::remove_dir_all(dir);
    }

    #[test]
    fn empty_and_non_der_files_are_invalid() {
        let dir = make_temp_dir("invalid");
        let cert = dir.join("cert.p7b");
        let key = dir.join("id.pk8");
        fs::write(&cert, b"").unwrap();
        fs::write(&key, [0x30, 0x03, 0x02, 0x01, 0x00]).unwrap();

        assert_eq!(
            validate_mfi_paths(cert.to_str().unwrap(), key.to_str().unwrap()),
            MfiStatus::Invalid("Certificate file is empty".into())
        );

        fs::write(&cert, b"-----BEGIN CERTIFICATE-----").unwrap();
        assert_eq!(
            validate_mfi_paths(cert.to_str().unwrap(), key.to_str().unwrap()),
            MfiStatus::Invalid("Certificate file is not valid DER".into())
        );

        fs::write(&cert, [0x30, 0x03, 0x02, 0x01, 0x00]).unwrap();
        fs::write(&key, b"not-der").unwrap();
        assert_eq!(
            validate_mfi_paths(cert.to_str().unwrap(), key.to_str().unwrap()),
            MfiStatus::Invalid("Identity key file is not valid DER".into())
        );
        let _ = fs::remove_dir_all(dir);
    }

    #[test]
    fn valid_synthetic_der_files_are_ready() {
        let dir = make_temp_dir("ready");
        let cert = dir.join("cert.p7b");
        let key = dir.join("id.pk8");
        let mut synthetic_cert = vec![0x30u8; 1229];
        synthetic_cert[1] = 0x82;
        let synthetic_key = vec![0x30u8; 121];
        fs::write(&cert, &synthetic_cert).unwrap();
        fs::write(&key, &synthetic_key).unwrap();

        let status = validate_mfi_paths(cert.to_str().unwrap(), key.to_str().unwrap());
        assert_eq!(
            status,
            MfiStatus::Ready {
                cert_bytes: 1229,
                key_bytes: 121,
            }
        );
        assert_eq!(status.summary(), "Files selected · cert 1.2 KB · key 121 B");
        let _ = fs::remove_dir_all(dir);
    }
}
