// SPDX-License-Identifier: GPL-3.0-or-later
//! LIVI v11.1 desktop sidecar. File authentication and projection stay in LIVI.
use crate::{
    mfi::{validate_mfi_paths, MfiStatus},
    runner::expand_tilde,
};
use cms::{
    cert::{
        x509::der::{Decode, Encode},
        CertificateChoices,
    },
    content_info::ContentInfo,
    signed_data::SignedData,
};
use p256::{
    pkcs8::{DecodePrivateKey, DecodePublicKey},
    PublicKey, SecretKey,
};
use std::{
    env, fs,
    os::unix::{
        fs::{symlink, PermissionsExt},
        process::CommandExt,
    },
    path::{Path, PathBuf},
    process::{Child, Command, Stdio},
};
use tempfile::TempDir;

fn discover() -> Result<PathBuf, &'static str> {
    let executable = |p: &PathBuf| {
        p.is_absolute()
            && p.metadata()
                .is_ok_and(|m| m.is_file() && m.permissions().mode() & 0o111 != 0)
    };
    if let Some(p) = env::var_os("NAC_LIVI_BIN") {
        return Some(PathBuf::from(p))
            .filter(executable)
            .ok_or("Set NAC_LIVI_BIN to an absolute executable path.");
    }
    let app = "Applications/LIVI.app/Contents/MacOS/LIVI";
    let path = env::var_os("PATH").unwrap_or_default();
    let bins = env::split_paths(&path).flat_map(|d| [d.join("livi"), d.join("LIVI")]);
    let apps = [
        Path::new("/").join(app),
        dirs::home_dir().unwrap_or_default().join(app),
    ];
    apps.into_iter().chain(bins).find(executable).ok_or(
        "Install LIVI from github.com/f-io/LIVI/releases into Applications or set NAC_LIVI_BIN to its executable.",
    )
}

// Keep settings and inherited credentials atomic. Never mix pairs.
fn identity_paths(cert: &str, key: &str, get: impl Fn(&str) -> String) -> (String, String) {
    if cert.trim().is_empty() && key.trim().is_empty() {
        (get("NAC_CARPLAY_MFI_CERT"), get("NAC_CARPLAY_MFI_KEY"))
    } else {
        (cert.into(), key.into())
    }
}

fn validate(cert: &Path, key: &Path) -> Result<(), &'static str> {
    let invalid = "Expected DER PKCS#7 SignedData with a matching P-256 certificate.";
    let info = ContentInfo::from_der(&fs::read(cert).map_err(|_| invalid)?).map_err(|_| invalid)?;
    if info.content_type.to_string() != "1.2.840.113549.1.7.2" {
        return Err(invalid);
    }
    let data = info
        .content
        .decode_as::<SignedData>()
        .map_err(|_| invalid)?;
    let bytes = p256::elliptic_curve::zeroize::Zeroizing::new(
        fs::read(key).map_err(|_| "Cannot read identity")?,
    );
    let public = SecretKey::from_pkcs8_der(&bytes)
        .map_err(|_| "Expected unencrypted DER PKCS#8 P-256 identity.")?
        .public_key();
    for c in data.certificates.ok_or(invalid)?.0.iter() {
        if let CertificateChoices::Certificate(c) = c {
            let der = c
                .tbs_certificate
                .subject_public_key_info
                .to_der()
                .map_err(|_| invalid)?;
            if PublicKey::from_public_key_der(&der).ok() == Some(public) {
                return Ok(());
            }
        }
    }
    Err(invalid)
}

fn profile(cmd: &mut Command, cert: &str, key: &str) -> Result<Option<TempDir>, String> {
    match validate_mfi_paths(cert, key) {
        MfiStatus::NotConfigured => return Ok(None),
        MfiStatus::Ready { .. } => (),
        e => return Err(e.summary()),
    }
    let file = |s: &str| {
        expand_tilde(s.trim())
            .canonicalize()
            .map_err(|_| "Cannot resolve MFi file")
    };
    let (cert, key) = (file(cert)?, file(key)?);
    validate(&cert, &key)?;
    let home = tempfile::Builder::new()
        .permissions(fs::Permissions::from_mode(0o700))
        .tempdir()
        .map_err(|_| "Cannot create private LIVI profile")?;
    let dir = home.path().join(if cfg!(target_os = "macos") {
        "Library/Application Support/LIVI/mfi"
    } else {
        ".config/LIVI/mfi"
    });
    fs::create_dir_all(&dir)
        .and_then(|_| symlink(cert, dir.join("certificate.p7b")))
        .and_then(|_| symlink(key, dir.join("identity.pk8")))
        .map_err(|_| "Cannot link MFi files into private LIVI profile")?;
    cmd.env("HOME", home.path())
        .env("XDG_CONFIG_HOME", home.path().join(".config"))
        .env("XDG_DATA_HOME", home.path().join(".local/share"));
    Ok(Some(home))
}

struct Session {
    child: Child,
    _home: Option<TempDir>,
}
impl Drop for Session {
    fn drop(&mut self) {
        // Only signal the process group created for this session.
        let _ = nix::sys::signal::killpg(
            nix::unistd::Pid::from_raw(self.child.id() as i32),
            nix::sys::signal::Signal::SIGTERM,
        );
        for _ in 0..20 {
            if matches!(self.child.try_wait(), Ok(Some(_))) {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(25));
        }
        let _ = nix::sys::signal::killpg(
            nix::unistd::Pid::from_raw(self.child.id() as i32),
            nix::sys::signal::Signal::SIGKILL,
        );
        let _ = self.child.wait();
    }
}
#[derive(Default)]
pub struct Receiver {
    session: Option<Session>,
    pub status: String,
}
impl Receiver {
    pub fn running(&self) -> bool {
        self.session.is_some()
    }
    pub fn toggle(&mut self, cert: &str, key: &str) {
        if self.session.take().is_some() {
            self.status = "LIVI stopped".into();
            return;
        }
        let (cert, key) = identity_paths(cert, key, |name| env::var(name).unwrap_or_default());
        if let Err(e) = discover()
            .map_err(String::from)
            .and_then(|bin| self.start(Command::new(bin), &cert, &key))
        {
            self.status = e
        }
    }
    fn start(&mut self, mut cmd: Command, cert: &str, key: &str) -> Result<(), String> {
        let home = profile(&mut cmd, cert, key)?;
        let child = cmd
            .process_group(0)
            .stdin(Stdio::null())
            .stdout(Stdio::null())
            .stderr(Stdio::null())
            .spawn()
            .map_err(|e| format!("Cannot launch LIVI: {e}"))?;
        self.status = format!(
            "LIVI running · {} · check connection in LIVI",
            if home.is_some() {
                "temporary MFi profile"
            } else {
                "default profile"
            }
        );
        self.session = Some(Session { child, _home: home });
        Ok(())
    }
    pub fn poll(&mut self) -> bool {
        let Some(s) = self.session.as_mut() else {
            return false;
        };
        match s.child.try_wait() {
            Ok(None) => return false,
            Ok(Some(code)) => {
                self.status = format!("LIVI exited ({code}). Check LIVI setup and permissions.")
            }
            Err(e) => self.status = format!("Cannot monitor LIVI: {e}"),
        }
        self.session = None;
        true
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn environment_pair_only_when_settings_empty() {
        let get = |name: &str| name.to_string();
        assert_eq!(
            identity_paths("", "", get),
            ("NAC_CARPLAY_MFI_CERT".into(), "NAC_CARPLAY_MFI_KEY".into())
        );
        assert_eq!(
            identity_paths("chosen", "", get),
            ("chosen".into(), String::new())
        );
    }
    fn synthetic(dir: &Path) {
        let run = |args: &[&str]| {
            assert!(Command::new("openssl")
                .current_dir(dir)
                .args(args)
                .stdout(Stdio::null())
                .stderr(Stdio::null())
                .status()
                .unwrap()
                .success())
        };
        run(&[
            "req",
            "-new",
            "-x509",
            "-newkey",
            "ec",
            "-pkeyopt",
            "ec_paramgen_curve:prime256v1",
            "-nodes",
            "-subj",
            "/CN=Local dummy test",
            "-keyout",
            "dummy.pem",
            "-out",
            "dummy.crt",
        ]);
        run(&[
            "crl2pkcs7",
            "-nocrl",
            "-certfile",
            "dummy.crt",
            "-outform",
            "DER",
            "-out",
            "cert",
        ]);
        run(&[
            "pkcs8",
            "-topk8",
            "-nocrypt",
            "-in",
            "dummy.pem",
            "-outform",
            "DER",
            "-out",
            "key",
        ]);
    }
    #[test]
    fn pair_and_signature() {
        use p256::ecdsa::{
            signature::{Signer, Verifier},
            Signature, SigningKey,
        };
        let d = tempfile::tempdir().unwrap();
        synthetic(d.path());
        let cert = d.path().join("cert");
        let key = d.path().join("key");
        validate(&cert, &key).unwrap();
        let k = SigningKey::from_pkcs8_der(&fs::read(&key).unwrap()).unwrap();
        let sig: Signature = k.sign(b"dummy");
        k.verifying_key().verify(b"dummy", &sig).unwrap();
        let other = tempfile::tempdir().unwrap();
        synthetic(other.path());
        assert!(validate(&cert, &other.path().join("key")).is_err());
        fs::write(&key, [0x30, 0]).unwrap();
        assert!(validate(&cert, &key).is_err());
        fs::write(&cert, [0x30, 0]).unwrap();
        assert!(validate(&cert, &key).is_err());
    }
    #[test]
    fn lifecycle() {
        let mut r = Receiver::default();
        assert!(r.start(Command::new("/no/such/livi"), "", "").is_err());
        assert!(r.start(Command::new("/bin/sleep"), "missing", "").is_err());
        let mut cmd = Command::new("/bin/sleep");
        cmd.arg("30");
        r.start(cmd, "", "").unwrap();
        assert!(!r.poll());
        r.toggle("", "");
        assert!(!r.running());
        r.start(Command::new("/usr/bin/false"), "", "").unwrap();
        for _ in 0..100 {
            if r.poll() {
                break;
            }
            std::thread::sleep(std::time::Duration::from_millis(10));
        }
        assert!(!r.running());
        assert!(r.status.contains("exited"));
    }
    #[test]
    #[ignore = "opens the installed LIVI desktop receiver"]
    fn desktop_smoke() {
        let d = tempfile::tempdir().unwrap();
        synthetic(d.path());
        let mut r = Receiver::default();
        r.toggle(
            d.path().join("cert").to_str().unwrap(),
            d.path().join("key").to_str().unwrap(),
        );
        assert!(r.running(), "{}", r.status);
        let root = r
            .session
            .as_ref()
            .unwrap()
            ._home
            .as_ref()
            .unwrap()
            .path()
            .to_owned();
        let config = root.join(if cfg!(target_os = "macos") {
            "Library/Application Support/LIVI/config.json"
        } else {
            ".config/LIVI/config.json"
        });
        use sha2::{Digest, Sha256};
        let digest = Sha256::new()
            .chain_update(fs::read(d.path().join("cert")).unwrap())
            .chain_update(fs::read(d.path().join("key")).unwrap())
            .finalize();
        let expected = format!("{digest:x}");
        for _ in 0..60 {
            std::thread::sleep(std::time::Duration::from_millis(200));
            assert!(!r.poll(), "{}", r.status);
            if let Ok(bytes) = fs::read(&config) {
                let v: serde_json::Value = serde_json::from_slice(&bytes).unwrap();
                if v["carPlayMfiFiles"].as_str() == Some(&expected[..16]) {
                    r.toggle("", "");
                    assert!(!root.exists());
                    return;
                }
            }
        }
        panic!("LIVI did not register the test identity");
    }
}
