// SPDX-License-Identifier: GPL-3.0-or-later
//! Guided, authorized-input asset preparation for the native launcher.
//!
//! This module deliberately has no decryption, key, download, or firmware-write
//! path. It accepts an already extracted Wave 4 tree (or an already prepared
//! asset tree), creates a separate emulator asset directory, and validates the
//! result before the launcher offers Launch.
//!
//! Ported near-verbatim from `launcher-rs/src/setup.rs` (spec §5.4, WP3). The
//! only adaptations for this crate (edition 2021, `#![deny(unsafe_code)]`):
//! the test-only `unsafe { std::env::set_var/remove_var }` wrappers were
//! dropped (safe in edition 2021). The module stays self-contained (std +
//! `crc32fast` + `lzokay-native` + `serde`) so the standalone
//! `psa-nac-prepare-assets` helper binary compiles it via `#[path]`, exactly
//! like the GPUI original. Its report types are this module's own; the shared
//! `state.rs` currency types are projected at the AppState boundary (see
//! docs/RUNE-PORT.md "Stable API" WP3 wiring note).

use crc32fast::hash as crc32;
use serde::Serialize;
use std::ffi::OsString;
use std::fs::{self, File};
use std::io::{self, Write};
use std::path::{Component, Path, PathBuf};

pub const FW_REL: &str = "firmware/w4-44.07.33.32";
const AUTO_REL: &str = "extract/SWL/001315031692686757/Firmware/AUTO";
const IMAGES_REL: &str = "emulator/images";
const ROOTFS_REL: &str = "unpacked/rootfs-nand/ubifs-root";
const KERNEL_REL: &str = "1010102/NAC_EU/EMMC/kernel-emmc.nbx";
const BOOTLOADER_REL: &str = "1010107/NAC/HW2021_HD/bl-ovip-hd-2021-601.nbx";
const ROOTFS_IMAGE_REL: &str = "1010103/NAC_EU/EMMC/rootfs-emmc.fsn";
const BOOT_IMAGES: [&str; 5] = [
    "rootfs-sd.img",
    "zImage",
    "board-rt.dtb",
    "board-headless.dtb",
    "earlyaudio-dynamic-emmc.cpio",
];
const ARCHIVES: [&str; 5] = [
    "1010110/NAC_B2/OVIP/readwrite-data.tar.gz",
    "Universes/ui-app-data-resource.tar.gz",
    "Universes/ui-gm-wvga.tar.gz",
    "Universes/ui-pixel-wvga.tar.gz",
    "Universes/ui-pixel-hd.tar.gz",
];
const ROOTFS_FILES: [&str; 4] = [
    "bin/busybox",
    "lib/libc.so.6",
    "lib/libdl.so.2",
    "usr/lib/libdbus-1.so.3",
];
const MAX_LZOP_BLOCK: usize = 64 * 1024 * 1024;
const MAX_LZOP_OUTPUT: usize = 256 * 1024 * 1024;

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "kebab-case")]
pub enum SourceKind {
    Prepared,
    Extracted,
    Unknown,
}

#[derive(Debug, Clone, Serialize)]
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

#[derive(Debug, Clone, Serialize)]
pub struct ValidationReport {
    pub assets: PathBuf,
    pub ready: bool,
    pub issues: Vec<String>,
    pub warnings: Vec<String>,
}

#[derive(Debug, Clone, Serialize)]
pub struct PrepareReport {
    pub output: PathBuf,
    pub kind: SourceKind,
    pub validation: ValidationReport,
    pub manufactured_files: Vec<String>,
}

fn nonempty_file(path: &Path) -> bool {
    fs::metadata(path)
        .map(|metadata| metadata.is_file() && metadata.len() > 0)
        .unwrap_or(false)
}

fn path_exists(path: &Path) -> bool {
    fs::symlink_metadata(path).is_ok()
}

fn locate_firmware(source: &Path) -> Option<PathBuf> {
    for ancestor in source.ancestors().take(8) {
        let nested = ancestor.join(FW_REL);
        if nested.is_dir() {
            return Some(nested);
        }
        if ancestor.file_name().and_then(|name| name.to_str()) == Some("w4-44.07.33.32")
            && ancestor.join(AUTO_REL).is_dir()
        {
            return Some(ancestor.to_path_buf());
        }
    }
    None
}

fn auto_dir(firmware: &Path) -> PathBuf {
    firmware.join(AUTO_REL)
}

fn image_dir(firmware: &Path) -> PathBuf {
    firmware.join(IMAGES_REL)
}

/// Rootfs directory inside a firmware tree (`firmware.join(ROOTFS_REL)`).
///
/// Public so the launcher's setup report can shorten validation issue paths
/// against the same location instead of duplicating the relative path
/// (the report builds it as `rootfs_dir(output.join(FW_REL))`).
pub fn rootfs_dir(firmware: &Path) -> PathBuf {
    firmware.join(ROOTFS_REL)
}

fn asset_root(firmware: &Path) -> Option<PathBuf> {
    let firmware_parent = firmware.parent()?;
    if firmware_parent.file_name()?.to_str()? != "firmware" {
        return None;
    }
    firmware_parent.parent().map(Path::to_path_buf)
}

fn rootfs_parts(auto: &Path) -> Result<Vec<PathBuf>, String> {
    let base = auto.join(ROOTFS_IMAGE_REL);
    if !nonempty_file(&base) {
        return Err(format!("missing {}", base.display()));
    }
    let parent = base
        .parent()
        .ok_or_else(|| "rootfs has no parent".to_string())?;
    let base_name = base
        .file_name()
        .and_then(|name| name.to_str())
        .ok_or_else(|| "rootfs filename is not UTF-8".to_string())?;
    let mut suffixes = Vec::new();
    for entry in fs::read_dir(parent).map_err(|error| error.to_string())? {
        let entry = entry.map_err(|error| error.to_string())?;
        let name = entry.file_name();
        let Some(name) = name.to_str() else { continue };
        let Some(suffix) = name.strip_prefix(base_name) else {
            continue;
        };
        if suffix.len() == 2 && suffix.bytes().all(|byte| byte.is_ascii_digit()) {
            let index = suffix
                .parse::<usize>()
                .map_err(|_| "bad rootfs part".to_string())?;
            if index > 0 {
                suffixes.push((index, entry.path()));
            }
        }
    }
    suffixes.sort_by_key(|(index, _)| *index);
    for (expected, (actual, path)) in suffixes.iter().enumerate().map(|(i, pair)| (i + 1, pair)) {
        if *actual != expected {
            return Err(format!(
                "non-contiguous rootfs parts near {}",
                path.display()
            ));
        }
    }
    let mut parts = vec![base];
    parts.extend(suffixes.into_iter().map(|(_, path)| path));
    Ok(parts)
}

/// Inspect a source without reading or changing any OEM payload bytes.
pub fn inspect_source(source: &Path) -> SourceInspection {
    let mut missing = Vec::new();
    let mut notes = vec![
        "Use only an authorized, already extracted Wave 4 tree or a prepared asset folder."
            .to_string(),
        "The official update tar and encrypted containers are not accepted; no decryption is performed."
            .to_string(),
    ];
    if !source.is_dir() {
        missing.push(format!("source directory not found: {}", source.display()));
        return SourceInspection {
            source: source.to_path_buf(),
            kind: SourceKind::Unknown,
            firmware_root: None,
            missing,
            notes,
        };
    }
    let Some(firmware) = locate_firmware(source) else {
        missing.push(format!(
            "expected {FW_REL} or an extracted {} tree below {}",
            AUTO_REL,
            source.display()
        ));
        return SourceInspection {
            source: source.to_path_buf(),
            kind: SourceKind::Unknown,
            firmware_root: None,
            missing,
            notes,
        };
    };
    let auto = auto_dir(&firmware);
    if !auto.is_dir() {
        missing.push(format!("missing extracted AUTO tree: {}", auto.display()));
    }
    let rootfs = rootfs_dir(&firmware);
    if !rootfs.is_dir() {
        missing.push(format!("missing unpacked rootfs: {}", rootfs.display()));
    }
    for relative in &ARCHIVES[..2] {
        let path = auto.join(relative);
        if !nonempty_file(&path) {
            missing.push(format!("missing authorized UI input: {}", path.display()));
        }
    }
    let pixel_archive = auto.join("Universes/ui-pixel-hd.tar.gz");
    let staged_artwork = asset_root(&firmware).map(|root| {
        [
            root.join("emulator-rt/guest/assets/pixel-whd/FOND_trame_whd.png"),
            root.join("emulator-rt/guest/assets/pixel-ambiance/FOND_Utilitaires.png"),
        ]
    });
    if !nonempty_file(&pixel_archive)
        && !staged_artwork
            .as_ref()
            .is_some_and(|paths| paths.iter().all(|path| nonempty_file(path)))
    {
        notes.push(
            "Pixel artwork is checked after runtime staging: provide ui-pixel-hd.tar.gz or the staged pixel-whd/pixel-ambiance fallback."
                .into(),
        );
    }
    let images = image_dir(&firmware);
    let prepared = BOOT_IMAGES
        .iter()
        .all(|name| nonempty_file(&images.join(name)));
    if prepared {
        notes.push("Prepared boot images found; they will be copied without modification.".into());
    } else {
        if BOOT_IMAGES
            .iter()
            .any(|name| path_exists(&images.join(name)))
        {
            notes
                .push("Prepared images are incomplete; raw authorized inputs are required.".into());
        }
        for relative in [KERNEL_REL, BOOTLOADER_REL] {
            let path = auto.join(relative);
            if !nonempty_file(&path) {
                missing.push(format!("missing boot input: {}", path.display()));
            }
        }
        if let Err(error) = rootfs_parts(&auto) {
            missing.push(error);
        }
    }
    let kind = if prepared {
        SourceKind::Prepared
    } else if auto.is_dir() || rootfs.is_dir() {
        SourceKind::Extracted
    } else {
        SourceKind::Unknown
    };
    SourceInspection {
        source: source.to_path_buf(),
        kind,
        firmware_root: Some(firmware),
        missing,
        notes,
    }
}

/// Validate the files needed by the native launcher, not merely a directory name.
pub fn validate_assets(assets: &Path) -> ValidationReport {
    let mut issues = Vec::new();
    let mut warnings = Vec::new();
    let firmware = assets.join(FW_REL);
    if !firmware.is_dir() {
        issues.push(format!("missing {}", firmware.display()));
    }
    let images = image_dir(&firmware);
    for name in BOOT_IMAGES {
        let path = images.join(name);
        if !nonempty_file(&path) {
            issues.push(format!(
                "missing or empty boot artifact: {}",
                path.display()
            ));
        }
    }
    let initrd = assets.join("emulator-rt/images/rt-stock-full.cpio.gz");
    if !nonempty_file(&initrd) {
        issues.push(format!(
            "missing runtime initramfs: {} (import a prepared emulator-rt or build it with the project tools)",
            initrd.display()
        ));
    }
    let rootfs = rootfs_dir(&firmware);
    for relative in ROOTFS_FILES {
        let path = rootfs.join(relative);
        if !nonempty_file(&path) {
            issues.push(format!("missing unpacked rootfs file: {}", path.display()));
        }
    }
    let auto = auto_dir(&firmware);
    for relative in &ARCHIVES[..2] {
        let path = auto.join(relative);
        if !nonempty_file(&path) {
            issues.push(format!("missing runtime data archive: {}", path.display()));
        }
    }
    let pixel_archive = auto.join("Universes/ui-pixel-hd.tar.gz");
    let staged_pixel = assets.join("emulator-rt/guest/assets/pixel-whd/FOND_trame_whd.png");
    let staged_ambiance =
        assets.join("emulator-rt/guest/assets/pixel-ambiance/FOND_Utilitaires.png");
    if !nonempty_file(&pixel_archive)
        && (!nonempty_file(&staged_pixel) || !nonempty_file(&staged_ambiance))
    {
        issues.push(
            "missing Pixel artwork: provide ui-pixel-hd.tar.gz or the staged pixel-whd/pixel-ambiance fallback"
                .to_string(),
        );
    }
    let zig = assets.join("tools/zig/zig");
    if !nonempty_file(&zig) {
        warnings.push(format!(
            "Launching QEMU requires Zig 0.14.1 at {} (unless NAC_ZIG is set to a Zig 0.14.1 \
             binary), but none was found there. Re-run Prepare with a source that stages \
             tools/zig, or set NAC_ZIG.",
            zig.display()
        ));
    }
    ValidationReport {
        assets: assets.to_path_buf(),
        ready: issues.is_empty(),
        issues,
        warnings,
    }
}

fn canonicalish(path: &Path) -> io::Result<PathBuf> {
    let absolute = if path.is_absolute() {
        path.to_path_buf()
    } else {
        std::env::current_dir()?.join(path)
    };
    let mut normalized = PathBuf::new();
    for component in absolute.components() {
        match component {
            Component::CurDir => {}
            Component::ParentDir => {
                return Err(io::Error::new(
                    io::ErrorKind::InvalidInput,
                    "paths containing '..' must be normalized before asset preparation",
                ));
            }
            Component::Prefix(_) | Component::RootDir | Component::Normal(_) => {
                normalized.push(component.as_os_str());
            }
        }
    }

    let mut ancestor = normalized.as_path();
    let mut suffix: Vec<OsString> = Vec::new();
    loop {
        match fs::symlink_metadata(ancestor) {
            Ok(_) => break,
            Err(error) if error.kind() == io::ErrorKind::NotFound => {
                let name = ancestor.file_name().ok_or_else(|| {
                    io::Error::new(
                        io::ErrorKind::NotFound,
                        format!("cannot resolve {}", path.display()),
                    )
                })?;
                suffix.push(name.to_os_string());
                ancestor = ancestor.parent().ok_or_else(|| {
                    io::Error::new(
                        io::ErrorKind::NotFound,
                        format!("cannot resolve {}", path.display()),
                    )
                })?;
            }
            Err(error) => return Err(error),
        }
    }
    let mut resolved = fs::canonicalize(ancestor)?;
    for name in suffix.iter().rev() {
        resolved.push(name);
    }
    Ok(resolved)
}

fn check_separate(
    output: &Path,
    source: &Path,
    runtime_source: Option<&Path>,
) -> Result<(), String> {
    let output = canonicalish(output).map_err(|error| format!("cannot resolve output: {error}"))?;
    let source = canonicalish(source).map_err(|error| format!("cannot resolve source: {error}"))?;
    if output == source || output.starts_with(&source) || source.starts_with(&output) {
        return Err("source and output must be separate, non-nested directories".into());
    }
    if let Some(runtime) = runtime_source {
        let runtime = canonicalish(runtime)
            .map_err(|error| format!("cannot resolve runtime source: {error}"))?;
        if output == runtime || output.starts_with(&runtime) || runtime.starts_with(&output) {
            return Err(
                "runtime source and output must be separate, non-nested directories".into(),
            );
        }
    }
    Ok(())
}

fn remove_file_or_symlink(path: &Path) -> io::Result<()> {
    let metadata = fs::symlink_metadata(path)?;
    if metadata.is_dir() && !metadata.file_type().is_symlink() {
        return Err(io::Error::new(
            io::ErrorKind::AlreadyExists,
            format!(
                "refusing to replace directory with a file: {}",
                path.display()
            ),
        ));
    }
    fs::remove_file(path)
}

fn copy_file(source: &Path, destination: &Path, overwrite: bool) -> io::Result<()> {
    if path_exists(destination) {
        if !overwrite {
            return Ok(());
        }
        remove_file_or_symlink(destination)?;
    }
    if let Some(parent) = destination.parent() {
        fs::create_dir_all(parent)?;
    }
    fs::copy(source, destination)?;
    Ok(())
}

fn skip_runtime_name(name: &str) -> bool {
    matches!(
        name,
        ".git" | "__pycache__" | ".DS_Store" | "build" | ".prepare.lock"
    ) || name.starts_with("._")
}

fn clear_directory_entries(path: &Path) -> io::Result<()> {
    for entry in fs::read_dir(path)? {
        let entry = entry?;
        if entry.file_type()?.is_dir() {
            fs::remove_dir_all(entry.path())?;
        } else {
            fs::remove_file(entry.path())?;
        }
    }
    Ok(())
}

fn copy_tree(source: &Path, destination: &Path, overwrite: bool, runtime: bool) -> io::Result<()> {
    if !source.exists() {
        return Ok(());
    }
    let metadata = fs::symlink_metadata(source)?;
    if !metadata.is_dir() {
        return copy_file(source, destination, overwrite);
    }
    if path_exists(destination) {
        let destination_metadata = fs::symlink_metadata(destination)?;
        if destination_metadata.file_type().is_symlink() || !destination_metadata.is_dir() {
            return Err(io::Error::new(
                io::ErrorKind::AlreadyExists,
                format!(
                    "refusing to replace a symlink or non-directory with a directory: {}",
                    destination.display()
                ),
            ));
        }
    }
    fs::create_dir_all(destination)?;
    for entry in fs::read_dir(source)? {
        let entry = entry?;
        let name = entry.file_name();
        let name_text = name.to_string_lossy();
        if runtime && skip_runtime_name(&name_text) {
            continue;
        }
        if name_text == ".DS_Store" || name_text.starts_with("._") {
            continue;
        }
        let source_path = entry.path();
        let destination_path = destination.join(&name);
        let metadata = fs::symlink_metadata(&source_path)?;
        if metadata.file_type().is_symlink() {
            if path_exists(&destination_path) {
                if !overwrite {
                    continue;
                }
                remove_file_or_symlink(&destination_path)?;
            }
            let target = fs::read_link(&source_path)?;
            #[cfg(unix)]
            std::os::unix::fs::symlink(target, &destination_path)?;
            #[cfg(not(unix))]
            {
                let _ = target;
                return Err(io::Error::new(
                    io::ErrorKind::Unsupported,
                    "symlinked rootfs inputs are supported only on macOS/Linux",
                ));
            }
        } else if metadata.is_dir() {
            copy_tree(&source_path, &destination_path, overwrite, runtime)?;
        } else if metadata.is_file() {
            copy_file(&source_path, &destination_path, overwrite)?;
        } else {
            return Err(io::Error::new(
                io::ErrorKind::InvalidData,
                format!("special file is not supported: {}", source_path.display()),
            ));
        }
    }
    Ok(())
}

#[derive(Debug)]
struct NbxEntry {
    name: String,
    offset: usize,
    size: usize,
}

fn nbx_entries(data: &[u8]) -> Result<Vec<NbxEntry>, String> {
    if data.len() < 0xc0 {
        return Err("truncated NBX header".into());
    }
    let mut entries = Vec::new();
    for at in [0x40usize, 0x80usize] {
        let load = u64::from_le_bytes(data[at..at + 8].try_into().unwrap());
        let end = u64::from_le_bytes(data[at + 8..at + 16].try_into().unwrap());
        let offset = u64::from_le_bytes(data[at + 16..at + 24].try_into().unwrap());
        if end <= load {
            return Err("invalid NBX entry addresses".into());
        }
        let size_u64 = end - load;
        let size = usize::try_from(size_u64).map_err(|_| "NBX entry is too large".to_string())?;
        let offset = usize::try_from(offset).map_err(|_| "NBX offset is too large".to_string())?;
        if size == 0 || offset.checked_add(size).is_none_or(|end| end > data.len()) {
            return Err("NBX entry lies outside the file".into());
        }
        let name_bytes = &data[at + 24..at + 56];
        let name_end = name_bytes
            .iter()
            .position(|byte| *byte == 0)
            .unwrap_or(name_bytes.len());
        let name = std::str::from_utf8(&name_bytes[..name_end])
            .map_err(|_| "NBX entry name is not ASCII".to_string())?
            .to_string();
        entries.push(NbxEntry { name, offset, size });
    }
    Ok(entries)
}

struct ByteCursor<'a> {
    data: &'a [u8],
    position: usize,
}

impl<'a> ByteCursor<'a> {
    fn new(data: &'a [u8]) -> Self {
        Self { data, position: 0 }
    }

    fn take(&mut self, count: usize) -> Result<&'a [u8], String> {
        let end = self
            .position
            .checked_add(count)
            .ok_or("LZOP offset overflow")?;
        if end > self.data.len() {
            return Err("truncated LZOP stream".into());
        }
        let result = &self.data[self.position..end];
        self.position = end;
        Ok(result)
    }

    fn number(&mut self, count: usize) -> Result<u64, String> {
        let bytes = self.take(count)?;
        Ok(bytes
            .iter()
            .fold(0u64, |value, byte| (value << 8) | u64::from(*byte)))
    }

    fn skip(&mut self, count: usize) -> Result<(), String> {
        self.take(count).map(|_| ())
    }
}

fn adler32(data: &[u8]) -> u32 {
    const MODULUS: u32 = 65_521;
    let mut a = 1u32;
    let mut b = 0u32;
    for byte in data {
        a = (a + u32::from(*byte)) % MODULUS;
        b = (b + a) % MODULUS;
    }
    (b << 16) | a
}

#[derive(Default)]
struct LzopChecksums {
    adler_data: Option<u32>,
    crc_data: Option<u32>,
    adler_packed: Option<u32>,
    crc_packed: Option<u32>,
}

fn decode_lzop(data: &[u8]) -> Result<Vec<u8>, String> {
    const MAGIC: &[u8; 9] = b"\x89LZO\x00\x0d\x0a\x1a\x0a";
    if !data.starts_with(MAGIC) {
        return Err("not an LZOP stream".into());
    }
    let mut cursor = ByteCursor::new(&data[9..]);
    let version = cursor.number(2)?;
    cursor.skip(4)?;
    let method = cursor.number(1)?;
    if !(1..=3).contains(&method) {
        return Err(format!("unsupported LZOP method {method}"));
    }
    if version >= 0x940 {
        cursor.skip(1)?;
    }
    let flags = cursor.number(4)? as u32;
    if flags & 0x800 != 0 {
        cursor.skip(4)?;
    }
    cursor.skip(8)?;
    if version >= 0x940 {
        cursor.skip(4)?;
    }
    let name_length = cursor.number(1)? as usize;
    cursor.skip(name_length)?;
    let header_end = cursor.position;
    let expected_header = cursor.number(4)? as u32;
    let header = &data[9..9 + header_end];
    let actual_header = if flags & 0x1000 != 0 {
        crc32(header)
    } else {
        adler32(header)
    };
    if actual_header != expected_header {
        return Err("LZOP header checksum mismatch".into());
    }
    if flags & 0x40 != 0 {
        let extra = cursor.number(4)? as usize;
        cursor.skip(extra)?;
        cursor.skip(4)?;
    }
    let mut output = Vec::new();
    loop {
        let size = cursor.number(4)? as usize;
        if size == 0 {
            break;
        }
        let packed = cursor.number(4)? as usize;
        if packed == 0 || packed > size || size > MAX_LZOP_BLOCK {
            return Err("invalid LZOP block size".into());
        }
        if output
            .len()
            .checked_add(size)
            .is_none_or(|total| total > MAX_LZOP_OUTPUT)
        {
            return Err("LZOP output exceeds the safety limit".into());
        }
        let mut sums = LzopChecksums::default();
        if flags & 0x1 != 0 {
            sums.adler_data = Some(cursor.number(4)? as u32);
        }
        if flags & 0x100 != 0 {
            sums.crc_data = Some(cursor.number(4)? as u32);
        }
        if packed < size {
            if flags & 0x2 != 0 {
                sums.adler_packed = Some(cursor.number(4)? as u32);
            }
            if flags & 0x200 != 0 {
                sums.crc_packed = Some(cursor.number(4)? as u32);
            }
        }
        let chunk = cursor.take(packed)?;
        let decoded = if packed < size {
            lzokay_native::decompress_all(chunk, Some(size))
                .map_err(|error| format!("LZO decompression failed: {error}"))?
        } else {
            chunk.to_vec()
        };
        if decoded.len() != size {
            return Err("LZOP output length mismatch".into());
        }
        for (expected, value, is_crc, label) in [
            (sums.adler_data, &decoded, false, "adler_data"),
            (sums.crc_data, &decoded, true, "crc_data"),
            (sums.adler_packed, &chunk.to_vec(), false, "adler_packed"),
            (sums.crc_packed, &chunk.to_vec(), true, "crc_packed"),
        ] {
            if let Some(expected) = expected {
                let actual = if is_crc { crc32(value) } else { adler32(value) };
                if actual != expected {
                    return Err(format!("LZOP {label} checksum mismatch"));
                }
            }
        }
        output.extend_from_slice(&decoded);
    }
    Ok(output)
}

fn write_output(path: &Path, data: &[u8]) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        fs::create_dir_all(parent).map_err(|error| error.to_string())?;
    }
    fs::write(path, data).map_err(|error| format!("cannot write {}: {error}", path.display()))
}

fn find_bytes(haystack: &[u8], needle: &[u8], mut start: usize) -> Option<usize> {
    if needle.is_empty() || start > haystack.len() {
        return None;
    }
    while start + needle.len() <= haystack.len() {
        if &haystack[start..start + needle.len()] == needle {
            return Some(start);
        }
        start += 1;
    }
    None
}

#[derive(Debug, Clone, Copy)]
enum BoardMode {
    Headless,
    Runtime,
}

fn push_u32(output: &mut Vec<u8>, value: u32) {
    output.extend_from_slice(&value.to_be_bytes());
}

fn push_padded(output: &mut Vec<u8>, value: &[u8]) {
    output.extend_from_slice(value);
    output.resize(output.len() + (4 - value.len() % 4) % 4, 0);
}

fn fdt_string(strings: &mut Vec<u8>, name: &str) -> u32 {
    let encoded = format!("{name}\0");
    if let Some(offset) = find_bytes(strings, encoded.as_bytes(), 0) {
        return offset as u32;
    }
    let offset = strings.len() as u32;
    strings.extend_from_slice(encoded.as_bytes());
    offset
}

fn emit_fdt_property(output: &mut Vec<u8>, strings: &mut Vec<u8>, name: &str, value: &[u8]) {
    let offset = fdt_string(strings, name);
    push_u32(output, 3);
    push_u32(output, value.len() as u32);
    push_u32(output, offset);
    push_padded(output, value);
}

fn transform_board_property(mode: BoardMode, path: &str, name: &str, value: &[u8]) -> Vec<u8> {
    if path.is_empty() && name == "compatible" {
        return b"fsl,imx6q\0".to_vec();
    }
    if path.contains("/usdhc@") && name == "status" {
        return if path.ends_with("usdhc@0219c000") {
            b"okay\0".to_vec()
        } else {
            b"disabled\0".to_vec()
        };
    }
    if path.contains("/usdhc@") && name == "bus-width" {
        return 4u32.to_be_bytes().to_vec();
    }
    let absent = [
        "/ipu@",
        "/gpu@",
        "/ldb@",
        "/pre@",
        "/prg@",
        "/fb@",
        "/lvds_display_driver",
        "/v4l2_",
        "/contiwdog",
        "/vlowhandler",
        "/busfreq",
    ]
    .iter()
    .any(|part| path.contains(part));
    if absent && name == "status" {
        return b"disabled\0".to_vec();
    }
    if absent && name == "compatible" {
        return b"nac-emulator,unimplemented\0".to_vec();
    }
    if matches!(mode, BoardMode::Runtime)
        && path == "/soc/aips-bus@02100000/ethernet@02188000"
        && name == "status"
    {
        return b"okay\0".to_vec();
    }
    value.to_vec()
}

fn board_additions(_mode: BoardMode) -> Vec<(String, Vec<(String, Vec<u8>)>)> {
    let additions = vec![
        (
            "/soc/busfreq".to_string(),
            vec![("status".to_string(), b"disabled\0".to_vec())],
        ),
        (
            "/soc/aips-bus@02100000/usdhc@0219c000".to_string(),
            vec![
                ("pinctrl-names".to_string(), b"default\0".to_vec()),
                ("pinctrl-0".to_string(), Vec::new()),
                ("non-removable".to_string(), Vec::new()),
            ],
        ),
    ];
    additions
}

/// Parse and rewrite the version-17 FDT used by the Wave 4 bootloader.
fn modify_fdt(blob: &[u8], mode: BoardMode) -> Result<Vec<u8>, String> {
    if blob.len() < 40 {
        return Err("truncated FDT header".into());
    }
    let mut header = [0u32; 10];
    for (index, slot) in header.iter_mut().enumerate() {
        *slot = u32::from_be_bytes(blob[index * 4..index * 4 + 4].try_into().unwrap());
    }
    if header[0] != 0xd00dfeed || header[5] != 17 {
        return Err("expected a version-17 FDT".into());
    }
    let total = header[1] as usize;
    let struct_start = header[2] as usize;
    let strings_start = header[3] as usize;
    let reserve_start = header[4] as usize;
    let strings_size = header[8] as usize;
    let struct_size = header[9] as usize;
    let struct_end = struct_start
        .checked_add(struct_size)
        .ok_or("FDT size overflow")?;
    let strings_end = strings_start
        .checked_add(strings_size)
        .ok_or("FDT size overflow")?;
    if total > blob.len()
        || total < 40
        || struct_start < 40
        || struct_end > total
        || strings_start < 40
        || strings_end > total
        || reserve_start >= total
    {
        return Err("FDT block lies outside its declared image".into());
    }
    let mut strings = blob[strings_start..strings_end].to_vec();
    let additions = board_additions(mode);
    let mut output = Vec::new();
    let mut stack: Vec<String> = Vec::new();
    let mut position = struct_start;
    let mut fec_phy_seen = false;
    let mut fec_phy_inserted = false;
    loop {
        if position + 4 > struct_end {
            return Err("truncated FDT structure".into());
        }
        let token = u32::from_be_bytes(blob[position..position + 4].try_into().unwrap());
        position += 4;
        match token {
            1 => {
                let relative_end = blob[position..struct_end]
                    .iter()
                    .position(|byte| *byte == 0)
                    .ok_or("unterminated FDT node name")?;
                let end = position + relative_end;
                let name = String::from_utf8_lossy(&blob[position..end]).into_owned();
                stack.push(name);
                push_u32(&mut output, 1);
                push_padded(&mut output, &blob[position..=end]);
                position = (end + 4) & !3;
            }
            2 => {
                if stack.is_empty() {
                    return Err("unbalanced FDT node".into());
                }
                let path = stack.join("/");
                for (addition_path, properties) in &additions {
                    if addition_path == &path {
                        for (name, value) in properties {
                            emit_fdt_property(&mut output, &mut strings, name, value);
                        }
                    }
                }
                stack.pop();
                push_u32(&mut output, 2);
            }
            3 => {
                if stack.is_empty() || position + 8 > struct_end {
                    return Err("invalid FDT property header".into());
                }
                let size =
                    u32::from_be_bytes(blob[position..position + 4].try_into().unwrap()) as usize;
                let name_offset =
                    u32::from_be_bytes(blob[position + 4..position + 8].try_into().unwrap())
                        as usize;
                position += 8;
                if position + size > struct_end || name_offset >= strings.len() {
                    return Err("FDT property lies outside its block".into());
                }
                let name_end = strings[name_offset..]
                    .iter()
                    .position(|byte| *byte == 0)
                    .map(|offset| name_offset + offset)
                    .ok_or("unterminated FDT property name")?;
                let name = String::from_utf8_lossy(&strings[name_offset..name_end]).into_owned();
                let value = &blob[position..position + size];
                let path = stack.join("/");
                let runtime_fec = matches!(mode, BoardMode::Runtime)
                    && path == "/soc/aips-bus@02100000/ethernet@02188000";
                if runtime_fec && name == "phy-mode" {
                    if fec_phy_inserted {
                        position = (position + size + 3) & !3;
                        continue;
                    }
                    fec_phy_seen = true;
                }
                if runtime_fec && name == "status" && !fec_phy_seen && !fec_phy_inserted {
                    emit_fdt_property(&mut output, &mut strings, "phy-mode", b"rgmii\0");
                    fec_phy_inserted = true;
                }
                let transformed = transform_board_property(mode, &path, &name, value);
                emit_fdt_property(&mut output, &mut strings, &name, &transformed);
                position = (position + size + 3) & !3;
            }
            4 => push_u32(&mut output, 4),
            9 => {
                if !stack.is_empty() {
                    return Err("unclosed FDT node".into());
                }
                push_u32(&mut output, 9);
                break;
            }
            _ => return Err(format!("unknown FDT token {token}")),
        }
    }
    let mut reserve_end = reserve_start;
    loop {
        if reserve_end + 16 > total {
            return Err("unterminated FDT reservation map".into());
        }
        if blob[reserve_end..reserve_end + 16] == [0u8; 16] {
            reserve_end += 16;
            break;
        }
        reserve_end += 16;
    }
    let reserve = &blob[reserve_start..reserve_end];
    let struct_offset = 40 + reserve.len();
    let strings_offset = struct_offset + output.len();
    let mut result = Vec::with_capacity(strings_offset + strings.len());
    for value in [
        header[0],
        (strings_offset + strings.len()) as u32,
        struct_offset as u32,
        strings_offset as u32,
        40,
        17,
        16,
        header[7],
        strings.len() as u32,
        output.len() as u32,
    ] {
        push_u32(&mut result, value);
    }
    result.extend_from_slice(reserve);
    result.extend_from_slice(&output);
    result.extend_from_slice(&strings);
    Ok(result)
}

fn find_boot_dtb(boot: &[u8]) -> Result<Vec<u8>, String> {
    let magic = 0xd00dfeedu32.to_be_bytes();
    let mut start = 0;
    let mut boards = Vec::new();
    while let Some(at) = find_bytes(boot, &magic, start) {
        start = at + 1;
        if at + 40 > boot.len() {
            continue;
        }
        let total = u32::from_be_bytes(boot[at + 4..at + 8].try_into().unwrap()) as usize;
        let version = u32::from_be_bytes(boot[at + 20..at + 24].try_into().unwrap());
        if total <= 40 || total > boot.len() - at || version != 17 {
            continue;
        }
        let board = &boot[at..at + total];
        // Parse the complete structure to reject incidental magic bytes.
        modify_fdt(board, BoardMode::Headless)?;
        boards.push(board.to_vec());
    }
    if boards.len() != 1 {
        return Err(format!(
            "expected one bootloader DTB, found {}",
            boards.len()
        ));
    }
    Ok(boards.remove(0))
}

fn extract_boot_images(auto: &Path, destination: &Path) -> Result<Vec<String>, String> {
    let mut manufactured = Vec::new();
    let kernel_path = auto.join(KERNEL_REL);
    let kernel_data =
        fs::read(&kernel_path).map_err(|error| format!("{}: {error}", kernel_path.display()))?;
    let entries = nbx_entries(&kernel_data)?;
    let kernel = entries
        .iter()
        .find(|entry| entry.name == "kernel (compressed)")
        .ok_or("kernel NBX has no kernel (compressed) entry")?;
    let payload = &kernel_data[kernel.offset..kernel.offset + kernel.size];
    if payload.len() < 0x30 || payload[0x24..0x28] != [0x18, 0x28, 0x6f, 0x01] {
        return Err("NBX kernel is not an ARM zImage".into());
    }
    let start = u32::from_le_bytes(payload[0x28..0x2c].try_into().unwrap()) as usize;
    let end = u32::from_le_bytes(payload[0x2c..0x30].try_into().unwrap()) as usize;
    if end < start || end - start != payload.len() {
        return Err("zImage length mismatch".into());
    }
    let zimage = destination.join("zImage");
    write_output(&zimage, payload)?;
    manufactured.push("zImage".into());

    let early = entries
        .iter()
        .find(|entry| entry.name == "earlyaudio-dynamic-emmc")
        .ok_or("kernel NBX has no earlyaudio-dynamic-emmc entry")?;
    let early_data = &kernel_data[early.offset..early.offset + early.size];
    let early_cpio = decode_lzop(early_data)?;
    if !early_cpio.windows(6).any(|window| window == b"070701") {
        return Err("earlyaudio payload is not a newc initramfs".into());
    }
    write_output(
        &destination.join("earlyaudio-dynamic-emmc.cpio"),
        &early_cpio,
    )?;
    manufactured.push("earlyaudio-dynamic-emmc.cpio".into());

    let boot_path = auto.join(BOOTLOADER_REL);
    let boot = fs::read(&boot_path).map_err(|error| format!("{}: {error}", boot_path.display()))?;
    let board = find_boot_dtb(&boot)?;
    write_output(&destination.join("board-orig.dtb"), &board)?;
    write_output(
        &destination.join("board-headless.dtb"),
        &modify_fdt(&board, BoardMode::Headless)?,
    )?;
    write_output(
        &destination.join("board-rt.dtb"),
        &modify_fdt(&board, BoardMode::Runtime)?,
    )?;
    manufactured.extend([
        "board-orig.dtb".into(),
        "board-headless.dtb".into(),
        "board-rt.dtb".into(),
    ]);

    let parts = rootfs_parts(auto)?;
    let card = destination.join("rootfs-sd.img");
    if let Some(parent) = card.parent() {
        fs::create_dir_all(parent).map_err(|error| error.to_string())?;
    }
    let mut output = File::create(&card).map_err(|error| error.to_string())?;
    let mut total = 0u64;
    for part in parts {
        let mut input =
            File::open(&part).map_err(|error| format!("{}: {error}", part.display()))?;
        total = total
            .checked_add(io::copy(&mut input, &mut output).map_err(|error| error.to_string())?)
            .ok_or("rootfs size overflow")?;
    }
    if total == 0 {
        return Err("rootfs input is empty".into());
    }
    let rounded = total
        .checked_next_power_of_two()
        .ok_or("rootfs is too large")?;
    output.set_len(rounded).map_err(|error| error.to_string())?;
    output.flush().map_err(|error| error.to_string())?;
    manufactured.push("rootfs-sd.img".into());
    Ok(manufactured)
}

/// Prepare a separate asset directory from an authorized source tree.
pub fn prepare_assets(
    source: &Path,
    output: &Path,
    runtime_source: Option<&Path>,
    force: bool,
) -> Result<PrepareReport, String> {
    let inspection = inspect_source(source);
    if !inspection.can_prepare() {
        return Err(format!(
            "source is not ready:\n{}",
            inspection
                .missing
                .iter()
                .map(|item| format!("  - {item}"))
                .collect::<Vec<_>>()
                .join("\n")
        ));
    }
    let firmware = inspection.firmware_root.ok_or("missing firmware root")?;
    check_separate(output, source, runtime_source)?;
    if let Some(root) = asset_root(&firmware) {
        check_separate(output, &root, None)?;
    }
    if fs::symlink_metadata(output)
        .map(|metadata| metadata.file_type().is_symlink())
        .unwrap_or(false)
    {
        return Err(format!(
            "output must not be a symbolic link: {}",
            output.display()
        ));
    }
    let output_existed = output.exists();
    if output_existed && !output.is_dir() {
        return Err(format!("output is not a directory: {}", output.display()));
    }
    let nonempty = output.is_dir()
        && fs::read_dir(output)
            .map_err(|error| error.to_string())?
            .next()
            .is_some();
    if nonempty && !force {
        return Err(format!(
            "output folder is not empty: {}. Choose a new empty folder; the CLI --force option can replace a folder marked .nac-prepare-assets.json.",
            output.display()
        ));
    }
    if nonempty && force && !output.join(".nac-prepare-assets.json").is_file() {
        return Err("refusing to replace an unmarked folder; choose an empty output folder".into());
    }
    let auto = auto_dir(&firmware);
    let destination_firmware = output.join(FW_REL);
    let destination_images = image_dir(&destination_firmware);
    let created_output = !output_existed;
    let clean_on_error = created_output || !nonempty || force;
    let result = (|| {
        if nonempty && force {
            clear_directory_entries(output)
                .map_err(|error| format!("cannot clear previous generated output: {error}"))?;
        }
        fs::create_dir_all(&destination_images).map_err(|error| error.to_string())?;
        copy_tree(
            &rootfs_dir(&firmware),
            &rootfs_dir(&destination_firmware),
            true,
            false,
        )
        .map_err(|error| format!("cannot copy unpacked rootfs: {error}"))?;
        for relative in ARCHIVES {
            let source_path = auto.join(relative);
            if nonempty_file(&source_path) {
                copy_file(
                    &source_path,
                    &auto_dir(&destination_firmware).join(relative),
                    true,
                )
                .map_err(|error| format!("cannot stage {relative}: {error}"))?;
            }
        }
        let manufactured = if inspection.kind == SourceKind::Prepared {
            for name in BOOT_IMAGES {
                copy_file(
                    &image_dir(&firmware).join(name),
                    &destination_images.join(name),
                    true,
                )
                .map_err(|error| format!("cannot copy {name}: {error}"))?;
            }
            Vec::new()
        } else {
            extract_boot_images(&auto, &destination_images)?
        };

        for relative in &ARCHIVES[..2] {
            let name = Path::new(relative)
                .file_name()
                .ok_or("runtime archive has no filename")?;
            copy_file(
                &auto.join(relative),
                &output.join("emulator-rt/guest/assets").join(name),
                false,
            )
            .map_err(|error| format!("cannot stage runtime archive {relative}: {error}"))?;
        }

        // Runtime copies fill missing files without overwriting the source
        // archives. A prepared source runtime precedes the app fallback.
        let mut runtime_roots = Vec::new();
        if let Some(root) = asset_root(&firmware) {
            if root.join("emulator-rt").is_dir() {
                runtime_roots.push(root);
            }
        }
        if let Some(runtime) = runtime_source {
            if runtime != source
                && !runtime_roots.iter().any(|root| root.as_path() == runtime)
                && runtime.join("emulator-rt").is_dir()
            {
                runtime_roots.push(runtime.to_path_buf());
            }
        }
        for root in &runtime_roots {
            copy_tree(
                &root.join("emulator-rt"),
                &output.join("emulator-rt"),
                false,
                true,
            )
            .map_err(|error| format!("cannot stage emulator runtime: {error}"))?;
            copy_tree(
                &root.join("tools/zig"),
                &output.join("tools/zig"),
                false,
                true,
            )
            .map_err(|error| format!("cannot stage Zig: {error}"))?;
        }
        let manifest = serde_json::json!({
            "format": 1,
            "firmware": "44.07.33.32_NAC-r0",
            "source_kind": inspection.kind,
            "decryption_performed": false,
            "source_modified": false,
            "manufactured_files": manufactured,
        });
        write_output(
            &output.join(".nac-prepare-assets.json"),
            format!(
                "{}\n",
                serde_json::to_string_pretty(&manifest).map_err(|error| error.to_string())?
            )
            .as_bytes(),
        )?;
        Ok(manufactured)
    })();
    match result {
        Ok(manufactured) => {
            let validation = validate_assets(output);
            Ok(PrepareReport {
                output: output.to_path_buf(),
                kind: inspection.kind,
                validation,
                manufactured_files: manufactured,
            })
        }
        Err(error) => {
            if created_output {
                let _ = fs::remove_dir_all(output);
            } else if clean_on_error {
                // This attempt started with an empty or cleared generated
                // folder. Leave the folder itself but remove its partial copy.
                let _ = clear_directory_entries(output);
            }
            Err(error)
        }
    }
}

#[allow(dead_code)] // Used by the standalone helper binary, not the GUI binary.
fn print_inspection(inspection: &SourceInspection, json: bool) -> Result<(String, i32), String> {
    if json {
        return Ok((
            serde_json::to_string_pretty(inspection).map_err(|error| error.to_string())?,
            if inspection.can_prepare() { 0 } else { 1 },
        ));
    }
    let mut text = format!(
        "Source: {}\nKind: {:?}\n",
        inspection.source.display(),
        inspection.kind
    );
    for note in &inspection.notes {
        text.push_str(&format!("Note: {note}\n"));
    }
    for missing in &inspection.missing {
        text.push_str(&format!("Missing: {missing}\n"));
    }
    Ok((text, if inspection.can_prepare() { 0 } else { 1 }))
}

#[allow(dead_code)] // Used by the standalone helper binary, not the GUI binary.
fn print_validation(validation: &ValidationReport, json: bool) -> Result<(String, i32), String> {
    if json {
        return Ok((
            serde_json::to_string_pretty(validation).map_err(|error| error.to_string())?,
            if validation.ready { 0 } else { 1 },
        ));
    }
    let mut text = format!(
        "Assets: {}\nReady: {}\n",
        validation.assets.display(),
        validation.ready
    );
    for issue in &validation.issues {
        text.push_str(&format!("Issue: {issue}\n"));
    }
    for warning in &validation.warnings {
        text.push_str(&format!("Warning: {warning}\n"));
    }
    Ok((text, if validation.ready { 0 } else { 1 }))
}

/// Small CLI used by the packaged helper binary and by headless setup scripts.
#[allow(dead_code)] // Used by the standalone helper binary, not the GUI binary.
pub fn cli_main() -> i32 {
    match cli_run(&std::env::args().skip(1).collect::<Vec<_>>()) {
        Ok((text, code)) => {
            print!("{text}");
            code
        }
        Err(error) => {
            eprintln!("psa-nac-prepare-assets: {error}");
            2
        }
    }
}

#[allow(dead_code)] // Used by the standalone helper binary, not the GUI binary.
fn cli_run(args: &[String]) -> Result<(String, i32), String> {
    let Some(command) = args.first().map(String::as_str) else {
        return Ok((usage(), 0));
    };
    if matches!(command, "-h" | "--help" | "help") {
        return Ok((usage(), 0));
    }
    let mut source = None;
    let mut output = None;
    let mut runtime_source = None;
    let mut base = None;
    let mut json = false;
    let mut force = false;
    let mut index = 1;
    while index < args.len() {
        match args[index].as_str() {
            "--source" => {
                index += 1;
                source = Some(PathBuf::from(
                    args.get(index).ok_or("--source needs a path")?,
                ));
            }
            "--output" | "--assets" => {
                index += 1;
                output = Some(PathBuf::from(
                    args.get(index).ok_or("--output needs a path")?,
                ));
            }
            "--runtime-source" => {
                index += 1;
                runtime_source = Some(PathBuf::from(
                    args.get(index).ok_or("--runtime-source needs a path")?,
                ));
            }
            "--base" => {
                index += 1;
                base = Some(PathBuf::from(args.get(index).ok_or("--base needs a path")?));
            }
            "--json" => json = true,
            "--force" => force = true,
            option => return Err(format!("unknown option {option}")),
        }
        index += 1;
    }
    match command {
        "probe" => {
            let source = source.ok_or("probe requires --source PATH")?;
            print_inspection(&inspect_source(&source), json)
        }
        "validate" => {
            let assets = output.or(source).ok_or("validate requires --assets PATH")?;
            print_validation(&validate_assets(&assets), json)
        }
        "prepare" => {
            let source = source.ok_or("prepare requires --source PATH")?;
            let output = output.ok_or("prepare requires --output PATH")?;
            let report = prepare_assets(&source, &output, runtime_source.as_deref(), force)?;
            if json {
                let code = if report.validation.ready { 0 } else { 1 };
                Ok((
                    serde_json::to_string_pretty(&report).map_err(|error| error.to_string())?,
                    code,
                ))
            } else {
                let (text, _) = print_validation(&report.validation, false)?;
                Ok((
                    format!("Prepared {}\n{text}", report.output.display()),
                    if report.validation.ready { 0 } else { 1 },
                ))
            }
        }
        "online" => {
            let output = output.ok_or("online requires --output PATH")?;
            let script = find_pipeline_script()
                .ok_or("tools/prepare_from_update.py not found; run from a source checkout")?;
            python_preflight()?;
            let base = base.unwrap_or_else(default_pipeline_base);
            let (program, cmd_args) = online_pipeline_command(&script, &base, &output, force);
            let status = std::process::Command::new(&program)
                .args(&cmd_args)
                .status()
                .map_err(|error| format!("cannot run {}: {error}", program.display()))?;
            let code = status.code().unwrap_or(1);
            Ok((format!("online pipeline exited with code {code}\n"), code))
        }
        "online-status" => {
            let script = find_pipeline_script()
                .ok_or("tools/prepare_from_update.py not found; run from a source checkout")?;
            let python = python_preflight()?;
            let base = base.unwrap_or_else(default_pipeline_base);
            let mut cmd_args: Vec<OsString> = vec![
                script.as_os_str().to_os_string(),
                OsString::from("status"),
                OsString::from("--base"),
                base.as_os_str().to_os_string(),
            ];
            if json {
                cmd_args.push(OsString::from("--json"));
            }
            let output = std::process::Command::new(&python)
                .args(&cmd_args)
                .output()
                .map_err(|error| format!("cannot run python3: {error}"))?;
            let text = String::from_utf8_lossy(&output.stdout).into_owned();
            let code = output.status.code().unwrap_or(1);
            Ok((text, code))
        }
        _ => Err(format!(
            "unknown command {command}; expected probe, prepare, validate, online, or online-status"
        )),
    }
}

#[allow(dead_code)] // Used by the standalone helper binary, not the GUI binary.
fn usage() -> String {
    "Usage:\n  psa-nac-prepare-assets probe --source PATH [--json]\n  psa-nac-prepare-assets prepare --source PATH --output PATH [--runtime-source PATH] [--force] [--json]\n  psa-nac-prepare-assets validate --assets PATH [--json]\n  psa-nac-prepare-assets online --output PATH [--base PATH] [--force] [--json]\n  psa-nac-prepare-assets online-status [--base PATH] [--json]\n\nprobe/prepare/validate accept authorized, already extracted inputs; no decryption is performed there.\nonline/online-status delegate to tools/prepare_from_update.py for the full public\nofficial-update pipeline (download, extract, decrypt, unpack, prepare).\n".to_string()
}

/// Locate the repository root that contains `tools/prepare_from_update.py`.
///
/// Search order:
/// 1. `NAC_PIPELINE_SCRIPT` — explicit script path override.
/// 2. `NAC_REPO_ROOT` (exported by the packaged DMG/AppImage wrappers) and the
///    detected repository root — `<root>/tools/prepare_from_update.py`.
/// 3. Ancestors of the current executable's directory and the working
///    directory.
/// 4. Packaged-app layouts relative to those directories:
///    `Contents/MacOS` -> `Contents/Resources/app` (macOS) and
///    `usr/bin` -> `usr/share/psa-nac-emulator` (Linux AppImage).
///
/// Returns None when the pipeline script cannot be found; callers should
/// present an actionable error in that case.
pub fn find_pipeline_script() -> Option<PathBuf> {
    let override_script = std::env::var_os("NAC_PIPELINE_SCRIPT").map(PathBuf::from);
    let mut repo_roots: Vec<PathBuf> = Vec::new();
    if let Some(root) = std::env::var_os("NAC_REPO_ROOT").map(PathBuf::from) {
        repo_roots.push(root);
    }
    repo_roots.push(detect_repo_root());
    let mut search_roots: Vec<PathBuf> = Vec::new();
    if let Ok(exe) = std::env::current_exe() {
        if let Some(dir) = exe.parent() {
            search_roots.push(dir.to_path_buf());
        }
    }
    if let Ok(cwd) = std::env::current_dir() {
        search_roots.push(cwd);
    }
    find_pipeline_script_in(override_script.as_deref(), &repo_roots, &search_roots)
}

/// Best-effort repository root for source checkouts.
///
/// Mirrors `runner::find_repo_root`, which cannot be called from here because
/// the standalone `psa-nac-prepare-assets` binary compiles this module
/// without the `runner` module. Packaged wrappers set `NAC_REPO_ROOT`, which
/// `find_pipeline_script` honors directly.
fn detect_repo_root() -> PathBuf {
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
    if let Some(root) = PathBuf::from(env!("CARGO_MANIFEST_DIR")).parent() {
        if root.join("run-native-qemu.sh").is_file() {
            return root.to_path_buf();
        }
    }
    std::env::current_dir().unwrap_or_else(|_| PathBuf::from("."))
}

/// Pure lookup over explicit candidates, so tests can exercise the search
/// order with temporary directories instead of mutating the process
/// environment. See `find_pipeline_script` for the search order.
fn find_pipeline_script_in(
    override_script: Option<&Path>,
    repo_roots: &[PathBuf],
    search_roots: &[PathBuf],
) -> Option<PathBuf> {
    const SCRIPT_REL: &str = "tools/prepare_from_update.py";
    if let Some(script) = override_script {
        if script.is_file() {
            return Some(script.to_path_buf());
        }
    }
    for root in repo_roots {
        let candidate = root.join(SCRIPT_REL);
        if candidate.is_file() {
            return Some(candidate);
        }
    }
    for root in search_roots {
        for ancestor in root.ancestors().take(8) {
            let candidate = ancestor.join(SCRIPT_REL);
            if candidate.is_file() {
                return Some(candidate);
            }
        }
        // Packaged layouts keep the binary in a different directory than the
        // payload (macOS: Contents/MacOS vs Contents/Resources/app; Linux
        // AppImage: usr/bin vs usr/share/psa-nac-emulator). The wrappers
        // export NAC_REPO_ROOT for these, but check the relative locations
        // too so the lookup still works when the env var is missing.
        if let Some(dir) = root.parent() {
            for payload in ["Resources/app", "share/psa-nac-emulator"] {
                let candidate = dir.join(payload).join(SCRIPT_REL);
                if candidate.is_file() {
                    return Some(candidate);
                }
            }
        }
    }
    None
}

/// Per-user writable default base directory for the online pipeline.
///
/// The pipeline script's own directory is read-only inside packaged apps
/// (AppImage mount, `.app` bundle), so when `--base` is omitted the CLI and
/// the GUI default here instead of deriving the base from the script
/// location. macOS: `$HOME/Library/Application Support/psa-nac-emulator/pipeline`;
/// Linux: `${XDG_DATA_HOME:-$HOME/.local/share}/psa-nac-emulator/pipeline`.
pub fn default_pipeline_base() -> PathBuf {
    #[cfg(target_os = "macos")]
    {
        if let Some(home) = std::env::var_os("HOME").map(PathBuf::from) {
            return home.join("Library/Application Support/psa-nac-emulator/pipeline");
        }
    }
    #[cfg(not(target_os = "macos"))]
    {
        if let Some(data) = std::env::var_os("XDG_DATA_HOME")
            .map(PathBuf::from)
            .filter(|path| !path.as_os_str().is_empty())
        {
            return data.join("psa-nac-emulator/pipeline");
        }
        if let Some(home) = std::env::var_os("HOME").map(PathBuf::from) {
            return home.join(".local/share/psa-nac-emulator/pipeline");
        }
    }
    PathBuf::from("psa-nac-emulator-pipeline")
}

/// Preflight check for the online pipeline's Python interpreter.
///
/// `tools/prepare_from_update.py` needs Python >= 3.10 (for `ubi_reader`).
/// Returns the interpreter path when `python3` (or `NAC_PYTHON`) resolves,
/// or an actionable error when it is missing.
pub fn python_preflight() -> Result<PathBuf, String> {
    let python = std::env::var_os("NAC_PYTHON").unwrap_or_else(|| OsString::from("python3"));
    let program = PathBuf::from(&python);
    let found = if program.components().count() > 1 {
        program.is_file()
    } else {
        std::env::var_os("PATH").is_some_and(|paths| {
            std::env::split_paths(&paths).any(|dir| dir.join(&program).is_file())
        })
    };
    if found {
        Ok(program)
    } else {
        Err(format!(
            "python3 ('{}') was not found; the online pipeline requires Python >= 3.10 \
             (ubi_reader needs it). Install Python 3 (macOS: 'brew install python3'; \
             Debian/Ubuntu: 'sudo apt install python3') or set NAC_PYTHON to the interpreter \
             path, then retry.",
            program.display()
        ))
    }
}

/// Build the command that runs the online official-update pipeline.
///
/// The heavy lifting (download, S/MIME decrypt, UBIFS unpack) lives in
/// `tools/prepare_from_update.py`; this helper only constructs the invocation
/// so the GUI and the CLI share one code path.
pub fn online_pipeline_command(
    script: &Path,
    base: &Path,
    output: &Path,
    force: bool,
) -> (PathBuf, Vec<OsString>) {
    let python = std::env::var_os("NAC_PYTHON").unwrap_or_else(|| OsString::from("python3"));
    let mut args: Vec<OsString> = vec![
        script.as_os_str().to_os_string(),
        OsString::from("all"),
        OsString::from("--base"),
        base.as_os_str().to_os_string(),
        OsString::from("--output"),
        output.as_os_str().to_os_string(),
    ];
    if force {
        args.push(OsString::from("--force"));
    }
    (PathBuf::from(python), args)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::io::{Cursor, Read};

    fn put_u16(output: &mut Vec<u8>, value: u16) {
        output.extend_from_slice(&value.to_be_bytes());
    }

    fn put_u32(output: &mut Vec<u8>, value: u32) {
        output.extend_from_slice(&value.to_be_bytes());
    }

    fn lzop_fixture(raw: &[u8]) -> Vec<u8> {
        let compressed = lzokay_native::compress(raw).unwrap();
        let mut header = Vec::new();
        put_u16(&mut header, 0x1030);
        put_u16(&mut header, 0x2080);
        put_u16(&mut header, 0x0940);
        header.push(1);
        header.push(0);
        put_u32(&mut header, 0);
        put_u32(&mut header, 0);
        put_u32(&mut header, 0);
        put_u32(&mut header, 0);
        header.push(0);
        let checksum = adler32(&header);
        put_u32(&mut header, checksum);
        let mut result = b"\x89LZO\x00\x0d\x0a\x1a\x0a".to_vec();
        result.extend_from_slice(&header);
        put_u32(&mut result, raw.len() as u32);
        put_u32(&mut result, compressed.len() as u32);
        result.extend_from_slice(&compressed);
        put_u32(&mut result, 0);
        result
    }

    #[test]
    fn lzop_decodes_compressed_and_uncompressed_blocks() {
        let raw = b"authorized fixture data authorized fixture data authorized fixture data";
        let encoded = lzop_fixture(raw);
        assert_eq!(decode_lzop(&encoded).unwrap(), raw);
        let mut plain = b"\x89LZO\x00\x0d\x0a\x1a\x0a".to_vec();
        let mut header = Vec::new();
        put_u16(&mut header, 0x1030);
        put_u16(&mut header, 0x2080);
        put_u16(&mut header, 0x0940);
        header.extend_from_slice(&[1, 0]);
        put_u32(&mut header, 0);
        put_u32(&mut header, 0);
        put_u32(&mut header, 0);
        put_u32(&mut header, 0);
        header.push(0);
        let checksum = adler32(&header);
        put_u32(&mut header, checksum);
        plain.extend_from_slice(&header);
        put_u32(&mut plain, raw.len() as u32);
        put_u32(&mut plain, raw.len() as u32);
        plain.extend_from_slice(raw);
        put_u32(&mut plain, 0);
        assert_eq!(decode_lzop(&plain).unwrap(), raw);
    }

    #[test]
    fn lzop_rejects_truncation() {
        let encoded = lzop_fixture(b"some fixture bytes");
        assert!(decode_lzop(&encoded[..encoded.len() - 3]).is_err());
    }

    #[test]
    fn nbx_rejects_out_of_bounds_entries() {
        let mut data = vec![0u8; 0xc0];
        data[0x40..0x48].copy_from_slice(&0u64.to_le_bytes());
        data[0x48..0x50].copy_from_slice(&100u64.to_le_bytes());
        data[0x50..0x58].copy_from_slice(&0x1000u64.to_le_bytes());
        assert!(nbx_entries(&data).is_err());
    }

    #[test]
    fn validation_rejects_a_directory_with_no_assets() {
        let temp = tempfile::tempdir().unwrap();
        let report = validate_assets(temp.path());
        assert!(!report.ready);
        assert!(
            report
                .issues
                .iter()
                .any(|issue| issue.contains("rootfs-sd.img"))
        );
    }

    #[test]
    fn source_probe_rejects_an_official_tar_path() {
        let temp = tempfile::tempdir().unwrap();
        let archive = temp
            .path()
            .join("PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar");
        fs::write(&archive, b"not an extracted tree").unwrap();
        let report = inspect_source(&archive);
        assert_eq!(report.kind, SourceKind::Unknown);
        assert!(!report.can_prepare());
    }

    #[test]
    fn lzo_crate_fixture_is_readable_through_cursor() {
        // Keep this smoke test close to the parser: the crate accepts a raw
        // stream, while decode_lzop supplies the firmware's outer framing.
        let raw = b"raw lzo smoke test";
        let compressed = lzokay_native::compress(raw).unwrap();
        let decoded =
            lzokay_native::decompress(&mut Cursor::new(compressed), Some(raw.len())).unwrap();
        assert_eq!(decoded, raw);
    }

    fn put_fixture(path: &Path) {
        fs::create_dir_all(path.parent().unwrap()).unwrap();
        fs::write(path, b"fixture").unwrap();
    }

    fn make_minimal_prepared_source(root: &Path) {
        let firmware = root.join(FW_REL);
        for name in BOOT_IMAGES {
            put_fixture(&image_dir(&firmware).join(name));
        }
        for relative in ROOTFS_FILES {
            put_fixture(&rootfs_dir(&firmware).join(relative));
        }
        for relative in &ARCHIVES[..2] {
            put_fixture(&auto_dir(&firmware).join(relative));
        }
        put_fixture(&root.join("emulator-rt/images/rt-stock-full.cpio.gz"));
        put_fixture(&root.join("emulator-rt/guest/assets/pixel-whd/FOND_trame_whd.png"));
        put_fixture(&root.join("emulator-rt/guest/assets/pixel-ambiance/FOND_Utilitaires.png"));
        put_fixture(&root.join("tools/zig/zig"));
    }

    #[test]
    fn separate_check_handles_missing_parents_and_rejects_parent_components() {
        let temp = tempfile::tempdir().unwrap();
        let source = temp.path().join("source");
        fs::create_dir(&source).unwrap();
        assert!(check_separate(&temp.path().join("new/nested/output"), &source, None).is_ok());
        #[cfg(unix)]
        {
            let link = temp.path().join("source-link");
            std::os::unix::fs::symlink(&source, &link).unwrap();
            assert!(check_separate(&link.join("new-output"), &source, None).is_err());
        }
        let error = check_separate(&source.join("missing/../output"), &source, None).unwrap_err();
        assert!(error.contains("normalized"), "{error}");
    }

    #[test]
    fn prepared_minimal_bundle_skips_optional_universe_archives() {
        let temp = tempfile::tempdir().unwrap();
        let source = temp.path().join("source");
        make_minimal_prepared_source(&source);
        let output = temp.path().join("new/nested/assets");

        let report = prepare_assets(&source, &output, None, false).unwrap();

        assert!(report.validation.ready, "{:?}", report.validation.issues);
        assert!(report.manufactured_files.is_empty());
        let destination_auto = auto_dir(&output.join(FW_REL));
        for relative in &ARCHIVES[2..] {
            assert!(!destination_auto.join(relative).exists());
        }
        for relative in &ARCHIVES[..2] {
            let name = Path::new(relative).file_name().unwrap();
            assert!(output.join("emulator-rt/guest/assets").join(name).is_file());
        }

        let stale = output.join("stale-file");
        put_fixture(&stale);
        let replaced = prepare_assets(&source, &output, None, true).unwrap();
        assert!(
            replaced.validation.ready,
            "{:?}",
            replaced.validation.issues
        );
        assert!(!stale.exists());
    }

    #[test]
    fn force_refuses_an_unmarked_output() {
        let temp = tempfile::tempdir().unwrap();
        let source = temp.path().join("source");
        make_minimal_prepared_source(&source);
        let output = temp.path().join("output");
        let existing = output.join("keep-me");
        put_fixture(&existing);

        let error = prepare_assets(&source, &output, None, true).unwrap_err();

        assert!(error.contains("unmarked"), "{error}");
        assert!(existing.is_file());
    }

    #[cfg(unix)]
    #[test]
    fn prepare_rejects_a_symlink_output() {
        let temp = tempfile::tempdir().unwrap();
        let source = temp.path().join("source");
        make_minimal_prepared_source(&source);
        let target = temp.path().join("target");
        fs::create_dir(&target).unwrap();
        let output = temp.path().join("output-link");
        std::os::unix::fs::symlink(&target, &output).unwrap();

        let error = prepare_assets(&source, &output, None, false).unwrap_err();

        assert!(error.contains("symbolic link"), "{error}");
        assert_eq!(fs::read_dir(target).unwrap().count(), 0);
    }

    #[cfg(unix)]
    #[test]
    fn failed_prepare_cleans_a_preexisting_empty_output() {
        let temp = tempfile::tempdir().unwrap();
        let source = temp.path().join("source");
        make_minimal_prepared_source(&source);
        let fifo = rootfs_dir(&source.join(FW_REL)).join("unsupported-fifo");
        let status = std::process::Command::new("mkfifo")
            .arg(&fifo)
            .status()
            .unwrap();
        assert!(status.success());
        let output = temp.path().join("output");
        fs::create_dir(&output).unwrap();

        let error = prepare_assets(&source, &output, None, false).unwrap_err();

        assert!(error.contains("special file"), "{error}");
        assert!(output.is_dir());
        assert_eq!(fs::read_dir(output).unwrap().count(), 0);
    }

    fn files_equal(left: &Path, right: &Path) -> bool {
        if fs::metadata(left).unwrap().len() != fs::metadata(right).unwrap().len() {
            return false;
        }
        let mut left_file = File::open(left).unwrap();
        let mut right_file = File::open(right).unwrap();
        let mut left_buf = [0u8; 65_536];
        let mut right_buf = [0u8; 65_536];
        loop {
            let left_read = left_file.read(&mut left_buf).unwrap();
            let right_read = right_file.read(&mut right_buf).unwrap();
            if left_read != right_read {
                return false;
            }
            if left_read == 0 {
                return true;
            }
            if left_buf[..left_read] != right_buf[..right_read] {
                return false;
            }
        }
    }

    fn normalized_dts(path: &Path) -> String {
        let output = std::process::Command::new("dtc")
            .args(["-qqq", "-I", "dtb", "-O", "dts", "-o", "-"])
            .arg(path)
            .output()
            .unwrap();
        assert!(output.status.success(), "dtc failed for {}", path.display());
        String::from_utf8(output.stdout).unwrap()
    }

    #[test]
    #[ignore = "requires a local authorized Wave 4 reference tree and dtc"]
    fn reference_boot_images_match_local_preparation() {
        let auto = std::env::var_os("NAC_TEST_AUTOROOT")
            .map(PathBuf::from)
            .unwrap();
        let expected = std::env::var_os("NAC_TEST_IMAGEDIR")
            .map(PathBuf::from)
            .unwrap();
        let temp = tempfile::tempdir().unwrap();
        extract_boot_images(&auto, temp.path()).unwrap();
        let mut differences = Vec::new();
        for name in BOOT_IMAGES {
            if name == "board-rt.dtb" {
                if normalized_dts(&temp.path().join(name)) != normalized_dts(&expected.join(name)) {
                    differences.push(name);
                }
            } else if !files_equal(&temp.path().join(name), &expected.join(name)) {
                differences.push(name);
            }
        }
        if !files_equal(
            &temp.path().join("board-orig.dtb"),
            &expected.join("board-orig.dtb"),
        ) {
            differences.push("board-orig.dtb");
        }
        if !differences.is_empty() {
            let retained = temp.keep();
            panic!(
                "different files: {differences:?}; generated files retained at {}",
                retained.display()
            );
        }
    }

    #[test]
    fn online_pipeline_command_builds_expected_invocation() {
        let script = Path::new("/repo/tools/prepare_from_update.py");
        let base = Path::new("/repo");
        let output = Path::new("/tmp/assets");
        let (program, args) = online_pipeline_command(script, base, output, false);
        assert_eq!(program, PathBuf::from("python3"));
        let args: Vec<String> = args
            .iter()
            .map(|a| a.to_string_lossy().into_owned())
            .collect();
        assert_eq!(
            args,
            vec![
                "/repo/tools/prepare_from_update.py",
                "all",
                "--base",
                "/repo",
                "--output",
                "/tmp/assets",
            ]
        );
    }

    #[test]
    fn online_pipeline_command_appends_force() {
        let script = Path::new("/repo/tools/prepare_from_update.py");
        let (_, args) =
            online_pipeline_command(script, Path::new("/repo"), Path::new("/out"), true);
        assert!(args.iter().any(|a| a == "--force"));
    }

    #[test]
    fn online_pipeline_command_honors_nac_python_override() {
        // Edition 2021: set_var/remove_var are safe (the GPUI original is
        // edition 2024, where they are unsafe); single-threaded test.
        std::env::set_var("NAC_PYTHON", "/custom/python");
        let (program, _) =
            online_pipeline_command(Path::new("/s"), Path::new("/b"), Path::new("/o"), false);
        std::env::remove_var("NAC_PYTHON");
        assert_eq!(program, PathBuf::from("/custom/python"));
    }

    #[test]
    fn cli_rejects_unknown_command() {
        let args = vec!["bogus".to_string()];
        let result = cli_run(&args);
        assert!(result.is_err());
        assert!(result.unwrap_err().contains("unknown command"));
    }

    #[test]
    fn cli_online_requires_output() {
        let args = vec!["online".to_string()];
        let result = cli_run(&args);
        assert!(result.is_err());
        assert!(result.unwrap_err().contains("--output"));
    }

    #[test]
    fn cli_online_status_works_without_base() {
        // online-status should not require --base; it derives it from the
        // script location. In the test sandbox the script may not exist, so
        // we only assert the error mentions the script when absent.
        let args = vec!["online-status".to_string()];
        let result = cli_run(&args);
        // Either it succeeds (script found) or fails with a clear message.
        match result {
            Ok((_text, _code)) => {} // script found, command ran
            Err(error) => {
                assert!(
                    error.contains("prepare_from_update.py") || error.contains("python3"),
                    "unexpected error: {error}"
                );
            }
        }
    }

    fn touch_pipeline_script(root: &Path) -> PathBuf {
        let script = root.join("tools/prepare_from_update.py");
        fs::create_dir_all(script.parent().unwrap()).unwrap();
        fs::write(&script, b"# pipeline\n").unwrap();
        script
    }

    #[test]
    fn find_pipeline_script_prefers_explicit_override() {
        let temp = tempfile::tempdir().unwrap();
        let override_script = touch_pipeline_script(&temp.path().join("override"));
        let repo = temp.path().join("repo");
        touch_pipeline_script(&repo);
        let found = find_pipeline_script_in(Some(&override_script), &[repo], &[]);
        assert_eq!(found.as_deref(), Some(override_script.as_path()));
    }

    #[test]
    fn find_pipeline_script_falls_back_when_override_missing() {
        let temp = tempfile::tempdir().unwrap();
        let repo = temp.path().join("repo");
        let expected = touch_pipeline_script(&repo);
        let missing = temp.path().join("does-not-exist.py");
        let found = find_pipeline_script_in(Some(&missing), &[repo], &[]);
        assert_eq!(found.as_deref(), Some(expected.as_path()));
    }

    #[test]
    fn find_pipeline_script_uses_repo_root() {
        let temp = tempfile::tempdir().unwrap();
        let repo = temp.path().join("checkout");
        let expected = touch_pipeline_script(&repo);
        let elsewhere = temp.path().join("elsewhere");
        fs::create_dir_all(&elsewhere).unwrap();
        let found = find_pipeline_script_in(None, &[repo], &[elsewhere]);
        assert_eq!(found.as_deref(), Some(expected.as_path()));
    }

    #[test]
    fn find_pipeline_script_searches_search_root_ancestors() {
        let temp = tempfile::tempdir().unwrap();
        let repo = temp.path().join("checkout");
        let expected = touch_pipeline_script(&repo);
        let deep = repo.join("launcher-rs/target/debug");
        fs::create_dir_all(&deep).unwrap();
        let found = find_pipeline_script_in(None, &[], &[deep]);
        assert_eq!(found.as_deref(), Some(expected.as_path()));
    }

    #[test]
    fn find_pipeline_script_finds_packaged_macos_layout() {
        // Packaged DMG: binary in Contents/MacOS, payload (the wrapper's
        // NAC_REPO_ROOT) in Contents/Resources/app.
        let temp = tempfile::tempdir().unwrap();
        let app = temp.path().join("PSA NAC Emulator.app");
        let exe_dir = app.join("Contents/MacOS");
        fs::create_dir_all(&exe_dir).unwrap();
        let expected = touch_pipeline_script(&app.join("Contents/Resources/app"));
        let found = find_pipeline_script_in(None, &[], &[exe_dir]);
        assert_eq!(found.as_deref(), Some(expected.as_path()));
    }

    #[test]
    fn find_pipeline_script_finds_packaged_appimage_layout() {
        // Packaged AppImage: binary in usr/bin, payload in
        // usr/share/psa-nac-emulator.
        let temp = tempfile::tempdir().unwrap();
        let usr = temp.path().join("usr");
        let exe_dir = usr.join("bin");
        fs::create_dir_all(&exe_dir).unwrap();
        let expected = touch_pipeline_script(&usr.join("share/psa-nac-emulator"));
        let found = find_pipeline_script_in(None, &[], &[exe_dir]);
        assert_eq!(found.as_deref(), Some(expected.as_path()));
    }

    #[test]
    fn find_pipeline_script_returns_none_when_missing() {
        let temp = tempfile::tempdir().unwrap();
        let repo = temp.path().join("repo");
        let search = temp.path().join("search");
        fs::create_dir_all(&repo).unwrap();
        fs::create_dir_all(&search).unwrap();
        assert_eq!(find_pipeline_script_in(None, &[repo], &[search]), None);
    }
}
