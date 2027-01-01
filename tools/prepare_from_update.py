#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Prepare emulator assets from the official public NAC Wave 4 update package.

Pipeline (each step idempotent, re-running skips completed work):

  fetch    Download + SHA-256 verify the official 44.07.33.32 update tar.
  extract  Extract the tar into firmware/w4-44.07.33.32/extract/.
  decrypt  Decrypt the S/MIME-enveloped SWL files with the public community
           WAVE4 key and merge multi-part (.fsn01, .tar.gz01, ...) payloads.
  unpack   Extract the UBIFS NAND rootfs with the pure-Python ubi_reader
           (no Linux mount / nandsim required on macOS).
  prepare  Feed the resulting tree into psa-nac-prepare-assets to create the
           boot artifacts (zImage, board DTBs, earlyaudio initramfs,
           rootfs-sd.img) and stage runtime/UI assets into a separate output.
  all      Run fetch -> extract -> decrypt -> unpack -> prepare -> validate.

Sources (all public):
  * Update tar: official Stellantis CDN (URL, SHA-256, and size pinned as
    constants below; also mirrored in tools/fetch_firmware.sh).
  * WAVE4 decryption key: public community reverse-engineering repository
    (ludwig-v/psa-nac-firmware-reverse-engineering, Firmware_Keys/WAVE4/).
    The key is fetched at runtime or supplied with --key; it is never
    committed to this repository.
  * Decrypt/merge method: Scripts/decrypt_SWL.sh from the same public repo
    (vendored under repos/ when present; re-implemented here so the tool
    works from a fresh clone).
  * UBIFS extraction: ubi_reader (vendored under repos/ubi_reader when
    present, or pip install ubi_reader).

Safety: this tool only reads the downloaded tar and writes into the local
gitignored firmware/ directory and a user-selected output directory. It never
writes to NAND/eMMC/SWL devices, never modifies the source tar, and never
commits firmware, keys, or proprietary files to git.

Usage:
  python3 tools/prepare_from_update.py status
  python3 tools/prepare_from_update.py all --output ~/PSA-NAC-Assets
  python3 tools/prepare_from_update.py fetch
  python3 tools/prepare_from_update.py extract
  python3 tools/prepare_from_update.py decrypt --fetch-key
  python3 tools/prepare_from_update.py decrypt --key /path/to/44.07.33-32-r0.key
  python3 tools/prepare_from_update.py unpack
  python3 tools/prepare_from_update.py prepare --output ~/PSA-NAC-Assets
"""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request

# --- Public source pins (URL/SHA-256/size below; see also tools/fetch_firmware.sh) ---
UPDATE_URL = (
    "https://ds4emloty3shq.cloudfront.net/CONTINENTAL/NAC_EU/"
    "ovip-int-firmware-version/"
    "PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar"
)
UPDATE_SHA256 = "5bb9de22b431c0cc1f2a74020ae3251d47ec30cc394baa2ff8cb19877c6e3d3c"
UPDATE_SIZE = 6312212480
UPDATE_ID = "001315031692686757"
FIRMWARE_VERSION = "44.07.33.32"
TAR_NAME = "PSA_ovip-int-firmware-version_44-07-33-32_NAC-r0_NAC_EUR_WAVE4.tar"

# Public community WAVE4 key (ludwig-v/psa-nac-firmware-reverse-engineering).
# Fetched at runtime only; never committed to this repository.
KEY_URL = (
    "https://raw.githubusercontent.com/ludwig-v/"
    "psa-nac-firmware-reverse-engineering/main/"
    "Firmware_Keys/WAVE4/44.07.33-32-r0.key"
)
KEY_SHA256 = "3f2d12337b328c371a91a0a50581e863c736e375bcc27c6ea82c801a4082a65b"

# UBIFS geometry for the Wave 4 NAND rootfs: LEB size 253952, min I/O 4096.
UBIFS_LEB_SIZE = 253952
UBIFS_MIN_IO_SIZE = 4096

FW_REL = Path("firmware/w4-44.07.33.32")
AUTO_REL = Path(f"extract/SWL/{UPDATE_ID}/Firmware/AUTO")
ROOTFS_REL = Path("unpacked/rootfs-nand/ubifs-root")
IMAGES_REL = Path("emulator/images")
NAND_ROOTFS_REL = Path("1010103/NAC_EU/NAND/rootfs.fsn")
EMMC_ROOTFS_REL = Path("1010103/NAC_EU/EMMC/rootfs-emmc.fsn")

# Files inside the AUTO tree that are S/MIME enveloped in the official tar.
# The community decrypt_SWL.sh scans every file; we scan the same way but
# only decrypt files that actually carry the S/MIME header.
SMIME_MAGIC = b"MIME-Version:"
SMIME_FILENAME_MARKER = b"smime.p7m"

REPO_ROOT = Path(__file__).resolve().parents[1]

# Zig 0.14.1 toolchain (pinned; see tools/check_assets.py ZIG_VERSION).
# SHA-256 values verified against https://ziglang.org/download/index.json.
ZIG_VERSION = "0.14.1"
ZIG_DOWNLOADS = {
    ("macos", "arm64"): {
        "url": f"https://ziglang.org/download/{ZIG_VERSION}/zig-aarch64-macos-{ZIG_VERSION}.tar.xz",
        "sha256": "39f3dc5e79c22088ce878edc821dedb4ca5a1cd9f5ef915e9b3cc3053e8faefa",
    },
    ("macos", "x86_64"): {
        "url": f"https://ziglang.org/download/{ZIG_VERSION}/zig-x86_64-macos-{ZIG_VERSION}.tar.xz",
        "sha256": "b0f8bdfb9035783db58dd6c19d7dea89892acc3814421853e5752fe4573e5f43",
    },
    ("linux", "x86_64"): {
        "url": f"https://ziglang.org/download/{ZIG_VERSION}/zig-x86_64-linux-{ZIG_VERSION}.tar.xz",
        "sha256": "24aeeec8af16c381934a6cd7d95c807a8cb2cf7df9fa40d359aa884195c4716c",
    },
    ("linux", "aarch64"): {
        "url": f"https://ziglang.org/download/{ZIG_VERSION}/zig-aarch64-linux-{ZIG_VERSION}.tar.xz",
        "sha256": "f7a654acc967864f7a050ddacfaa778c7504a0eca8d2b678839c21eea47c992b",
    },
}


class StepError(RuntimeError):
    """A pipeline step failed with an actionable message."""


def log(message: str, *, verbose: bool = False, quiet: bool = False) -> None:
    if quiet:
        return
    if verbose or not quiet:
        print(message, flush=True)


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while True:
            block = stream.read(chunk)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def find_repo_root() -> Path:
    """Locate the repository root from the tool location or cwd."""
    return REPO_ROOT


def default_pipeline_base() -> Path:
    """Return a per-user writable data directory for pipeline state.

    The repo/app-bundle directory is read-only on AppImage and inside .app,
    so the default --base must be a per-user writable location instead.
    """
    system = platform.system()
    if system == "Darwin":
        base = Path.home() / "Library/Application Support/psa-nac-emulator/pipeline"
    else:
        xdg = os.environ.get("XDG_DATA_HOME", "").strip()
        data_home = Path(xdg).expanduser() if xdg else Path.home() / ".local/share"
        base = data_home / "psa-nac-emulator/pipeline"
    try:
        base.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        raise StepError(
            f"cannot create pipeline data directory {base}: {exc}\n"
            "Pass --base /writable/path to choose a different location."
        ) from exc
    return base


def firmware_dir(base: Path) -> Path:
    return base / FW_REL


def auto_dir(base: Path) -> Path:
    return firmware_dir(base) / AUTO_REL


def tar_path(base: Path) -> Path:
    return firmware_dir(base) / TAR_NAME


def rootfs_dir(base: Path) -> Path:
    return firmware_dir(base) / ROOTFS_REL


def marker_path(base: Path, step: str) -> Path:
    return firmware_dir(base) / ".prepare-from-update" / f"{step}.done"


def step_done(base: Path, step: str) -> bool:
    return marker_path(base, step).is_file()


def mark_done(base: Path, step: str, detail: str = "") -> None:
    marker = marker_path(base, step)
    marker.parent.mkdir(parents=True, exist_ok=True)
    marker.write_text(f"{detail}\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# Step: fetch
# ---------------------------------------------------------------------------

def step_fetch(base: Path, *, force: bool = False, verbose: bool = False) -> Path:
    """Download and verify the official update tar (resumable)."""
    dest = tar_path(base)
    if dest.is_file() and not force:
        size = dest.stat().st_size
        if size == UPDATE_SIZE:
            digest = sha256_file(dest)
            if digest == UPDATE_SHA256:
                log(f"fetch: already downloaded and verified: {dest}")
                mark_done(base, "fetch", digest)
                return dest
            log(f"fetch: existing file has wrong SHA-256 ({digest}); re-downloading")
        else:
            log(f"fetch: existing file is partial ({size} bytes); resuming")

    dest.parent.mkdir(parents=True, exist_ok=True)
    curl = shutil.which("curl")
    if curl is None:
        raise StepError("curl is required to download the update tar")

    import time

    log(f"fetch: downloading {UPDATE_URL}")
    log(f"fetch:   -> {dest} ({UPDATE_SIZE:,} bytes, resumable)")
    start_bytes = dest.stat().st_size if dest.is_file() else 0
    start_time = time.monotonic()
    last_log = 0.0
    proc = subprocess.Popen(
        [
            curl, "-sS", "-L", "-C", "-", "--retry", "3", "--retry-delay", "5",
            "--fail", UPDATE_URL, "-o", str(dest),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    while proc.poll() is None:
        now = time.monotonic()
        if now - last_log >= 1.0:
            last_log = now
            cur = dest.stat().st_size if dest.is_file() else 0
            pct = min(100.0, (cur / UPDATE_SIZE) * 100.0) if UPDATE_SIZE else 0.0
            elapsed = max(0.001, now - start_time)
            rate_bps = max(0.0, (cur - start_bytes) / elapsed)
            rate_mb = rate_bps / (1024 * 1024)
            rem = max(0, UPDATE_SIZE - cur)
            if rate_bps > 1024:
                eta_s = int(rem / rate_bps)
                eta_str = f"{eta_s // 60}m {eta_s % 60:02d}s" if eta_s >= 60 else f"{eta_s}s"
            else:
                eta_str = "calculating…"
            log(
                f"fetch: progress {pct:.1f}% | "
                f"{cur / 1e9:.2f} / {UPDATE_SIZE / 1e9:.2f} GB | "
                f"{rate_mb:.1f} MB/s | ETA {eta_str}"
            )
        time.sleep(0.25)
    stderr = proc.stderr.read() if proc.stderr else ""
    if proc.returncode != 0:
        raise StepError(
            f"download failed (curl exit {proc.returncode}):\n{stderr.strip()}"
        )
    log(f"fetch: progress 100.0% | {UPDATE_SIZE / 1e9:.2f} / {UPDATE_SIZE / 1e9:.2f} GB")

    size = dest.stat().st_size
    if size != UPDATE_SIZE:
        raise StepError(
            f"size mismatch: got {size:,} bytes, expected {UPDATE_SIZE:,}. "
            "Re-run to resume; if it persists the CDN file may have changed."
        )
    digest = sha256_file(dest)
    if digest != UPDATE_SHA256:
        raise StepError(
            f"SHA-256 mismatch: got {digest}, expected {UPDATE_SHA256}. "
            "Delete the file and re-run; if it persists the CDN file changed."
        )
    log(f"fetch: SHA-256 OK ({digest})")
    mark_done(base, "fetch", digest)
    return dest


# ---------------------------------------------------------------------------
# Step: extract
# ---------------------------------------------------------------------------

def _tarfile_supports_filter() -> bool:
    """Return True when tarfile.TarFile.extractall supports the filter kwarg.

    The filter parameter was added in Python 3.12 (PEP 706); macOS CLT ships
    Python 3.9.6 which lacks it.
    """
    try:
        params = inspect.signature(tarfile.TarFile.extractall).parameters
        return "filter" in params
    except (ValueError, TypeError):
        return False


def _safe_extract_tar(archive: tarfile.TarFile, dest: Path) -> None:
    """Extract a tar archive, using filter='data' when available.

    On Python < 3.12 (no filter kwarg), validate member paths manually:
    reject absolute paths and '..' traversal, then extract without filter.
    """
    if _tarfile_supports_filter():
        archive.extractall(dest, filter="data")
        return
    dest_resolved = dest.resolve()
    for member in archive.getmembers():
        name = member.name
        if name.startswith("/") or name.startswith("\\"):
            raise StepError(f"tar member has absolute path: {name!r}")
        target = (dest_resolved / name).resolve()
        if not str(target).startswith(str(dest_resolved) + os.sep) and target != dest_resolved:
            raise StepError(f"tar member escapes destination: {name!r}")
    archive.extractall(dest)


def step_extract(base: Path, *, force: bool = False, verbose: bool = False) -> Path:
    """Extract the update tar into firmware/w4-44.07.33.32/extract/."""
    tar = tar_path(base)
    if not tar.is_file():
        raise StepError(f"update tar not found: {tar}; run the fetch step first")

    extract_root = firmware_dir(base) / "extract"
    auto = auto_dir(base)
    if auto.is_dir() and not force:
        log(f"extract: already extracted: {auto}")
        mark_done(base, "extract", str(auto))
        return auto

    if force and extract_root.exists():
        log(f"extract: removing previous extraction at {extract_root}")
        shutil.rmtree(extract_root)

    extract_root.mkdir(parents=True, exist_ok=True)
    log(f"extract: unpacking {tar.name} -> {extract_root}")
    log("extract: this reads the 6.3 GB tar; it takes a few minutes")
    try:
        with tarfile.open(tar) as archive:
            _safe_extract_tar(archive, extract_root)
    except tarfile.TarError as exc:
        raise StepError(f"tar extraction failed: {exc}") from exc
    except OSError as exc:
        raise StepError(f"tar extraction failed: {exc}") from exc

    if not auto.is_dir():
        raise StepError(
            f"extraction completed but {auto} is missing; "
            f"the tar layout may have changed (expected SWL/{UPDATE_ID}/Firmware/AUTO)"
        )
    log(f"extract: done -> {auto}")
    mark_done(base, "extract", str(auto))
    return auto


# ---------------------------------------------------------------------------
# Step: decrypt
# ---------------------------------------------------------------------------

def is_smime_enveloped(path: Path) -> bool:
    """Return True when the file carries an S/MIME envelope header."""
    try:
        with path.open("rb") as stream:
            head = stream.read(256)
    except OSError:
        return False
    return SMIME_MAGIC in head and SMIME_FILENAME_MARKER in head


def find_split_parts(path: Path) -> list[Path]:
    """Return [base, base01, base02, ...] when split parts exist."""
    parent = path.parent
    name = path.name
    parts: list[tuple[int, Path]] = []
    if not parent.is_dir():
        return [path]
    for entry in parent.iterdir():
        entry_name = entry.name
        if not entry_name.startswith(name):
            continue
        suffix = entry_name[len(name):]
        if len(suffix) == 2 and suffix.isdigit() and int(suffix) > 0:
            parts.append((int(suffix), entry))
    parts.sort(key=lambda item: item[0])
    # Verify contiguity: 01, 02, 03, ...
    for expected, (actual, _) in enumerate(parts, start=1):
        if actual != expected:
            raise StepError(
                f"non-contiguous split parts near {path}: "
                f"expected part {expected:02d}, found {actual:02d}"
            )
    return [path] + [p for _, p in parts]


def fetch_key(destination: Path, *, url: str = KEY_URL) -> Path:
    """Download the public community WAVE4 key at runtime (never committed)."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    log(f"decrypt: fetching public WAVE4 key from {url}")
    try:
        with urllib.request.urlopen(url, timeout=30) as response:
            data = response.read()
    except OSError as exc:
        raise StepError(
            f"could not download the public WAVE4 key from {url}: {exc}\n"
            "Check your network connection, or supply the key manually with "
            "--key /path/to/44.07.33-32-r0.key (it is published in the public "
            "repository ludwig-v/psa-nac-firmware-reverse-engineering under "
            "Firmware_Keys/WAVE4/)."
        ) from exc
    digest = hashlib.sha256(data).hexdigest()
    if digest != KEY_SHA256:
        raise StepError(
            f"downloaded key SHA-256 mismatch: got {digest}, expected {KEY_SHA256}. "
            "The upstream key file may have changed; supply it manually with --key."
        )
    if b"PRIVATE KEY" not in data:
        raise StepError("downloaded key does not look like a PEM private key")
    destination.write_bytes(data)
    os.chmod(destination, 0o600)
    log(f"decrypt: key saved to {destination} (sha256 {digest})")
    return destination


def _openssl_supports_provider(openssl: str) -> bool:
    """Return True when the openssl binary supports the -provider flag.

    LibreSSL (macOS default) does not support -provider; OpenSSL 3.x does.
    """
    try:
        result = subprocess.run(
            [openssl, "version"], capture_output=True, text=True, timeout=10,
        )
        version_out = (result.stdout + result.stderr).lower()
        if "libressl" in version_out:
            return False
        # OpenSSL 3.0+ supports -provider; 1.x does not.
        if "openssl" in version_out:
            for token in version_out.split():
                if token.startswith("3.") or token.startswith("4."):
                    return True
        return False
    except (OSError, subprocess.TimeoutExpired):
        return False


def decrypt_file(openssl: str, source: Path, key: Path, dest: Path) -> None:
    """Decrypt one S/MIME-enveloped file with openssl smime -decrypt."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    temp = dest.with_name(dest.name + ".partial")
    base_cmd = [
        openssl, "smime", "-decrypt",
        "-in", str(source),
        "-inkey", str(key),
        "-out", str(temp),
    ]
    try:
        result = subprocess.run(base_cmd, capture_output=True, text=True)
        if result.returncode != 0 and _openssl_supports_provider(openssl):
            # OpenSSL 3/4 moved RC2 (used by some S/MIME envelopes) into the
            # legacy provider. Retry once with both legacy and default loaded.
            retry_cmd = base_cmd + ["-provider", "legacy", "-provider", "default"]
            result = subprocess.run(retry_cmd, capture_output=True, text=True)
        if result.returncode != 0:
            stderr = result.stderr.strip()
            # Distinguish cipher/provider errors from key errors.
            cipher_hint = ""
            lower = stderr.lower()
            if any(t in lower for t in ("cipher", "provider", "rc2", "unsupported", "legacy")):
                cipher_hint = (
                    "\nThis looks like a cipher/provider error, not a key problem. "
                    "On OpenSSL 3.x, try: openssl smime -decrypt -provider legacy "
                    "-provider default ..."
                )
            raise StepError(
                f"openssl failed to decrypt {source.name}:\n{stderr}{cipher_hint}\n"
                "If the error mentions 'decrypt error' or 'bad decrypt', the key "
                "may be wrong for this firmware version."
            )
        temp.replace(dest)
    finally:
        temp.unlink(missing_ok=True)


def step_decrypt(
    base: Path,
    *,
    key: Path | None = None,
    fetch_key_flag: bool = False,
    key_url: str = KEY_URL,
    force: bool = False,
    verbose: bool = False,
) -> Path:
    """Decrypt S/MIME SWL files in the extracted AUTO tree and merge parts."""
    auto = auto_dir(base)
    if not auto.is_dir():
        raise StepError(f"extracted AUTO tree not found: {auto}; run extract first")

    openssl = shutil.which("openssl")
    if openssl is None:
        raise StepError(
            "openssl is required for decryption. Install it with "
            "'brew install openssl' (macOS) or 'apt install openssl' (Linux)."
        )

    # Resolve the key.
    key_path: Path
    if key is not None:
        key_path = Path(key).expanduser()
        if not key_path.is_file():
            raise StepError(f"key file not found: {key_path}")
        log(f"decrypt: using local key {key_path}")
    elif fetch_key_flag:
        key_path = firmware_dir(base) / ".prepare-from-update" / "wave4.key"
        if not key_path.is_file() or force:
            fetch_key(key_path, url=key_url)
        else:
            log(f"decrypt: using previously fetched key {key_path}")
    else:
        # Default: look in well-known local spots, then fall back to fetch.
        candidates = [
            firmware_dir(base) / ".prepare-from-update" / "wave4.key",
            REPO_ROOT / "repos/psa-nac-firmware-reverse-engineering"
            / "Firmware_Keys/WAVE4/44.07.33-32-r0.key",
        ]
        key_path = next((c for c in candidates if c.is_file()), candidates[0])
        if not key_path.is_file():
            log("decrypt: no local key found; fetching the public community key")
            fetch_key(key_path, url=key_url)
        else:
            log(f"decrypt: using key {key_path}")

    if step_done(base, "decrypt") and not force:
        log("decrypt: already done (marker present); use --force to redo")
        return auto

    log(f"decrypt: scanning {auto} for S/MIME-enveloped files")
    decrypted = 0
    skipped = 0
    merged = 0
    errors: list[str] = []

    all_files = sorted(p for p in auto.rglob("*") if p.is_file())
    log(f"decrypt: {len(all_files)} files to check")

    for path in all_files:
        # Skip files we already produced.
        if path.suffix == ".partial" or path.name.endswith(".done"):
            continue
        rel = path.relative_to(auto)
        try:
            if is_smime_enveloped(path):
                if verbose:
                    log(f"decrypt:   decrypting {rel}")
                decrypt_file(openssl, path, key_path, path)
                decrypted += 1
            else:
                skipped += 1
        except StepError as exc:
            errors.append(str(exc))
            if len(errors) >= 5:
                break

    if errors:
        raise StepError(
            "decryption failed for some files:\n  " + "\n  ".join(errors[:5])
        )

    # Merge split parts (.fsn01 + .fsn02 + ... -> .fsn) after decryption.
    log("decrypt: merging split parts")
    for path in sorted(p for p in auto.rglob("*") if p.is_file()):
        name = path.name
        # Find base files that have split parts.
        parent = path.parent
        for entry in parent.iterdir():
            entry_name = entry.name
            if entry_name == name:
                continue
            # Check if entry is a base file and name is one of its parts.
            if name.startswith(entry_name):
                suffix = name[len(entry_name):]
                if len(suffix) == 2 and suffix.isdigit() and suffix != "00":
                    base_file = entry
                    parts = find_split_parts(base_file)
                    if len(parts) > 1:
                        log(f"decrypt:   merging {len(parts)} parts into {base_file.name}")
                        merged_target = base_file.with_name(base_file.name + ".merged")
                        try:
                            with merged_target.open("wb") as out:
                                for part in parts:
                                    with part.open("rb") as stream:
                                        shutil.copyfileobj(stream, out)
                            merged_target.replace(base_file)
                            for part in parts[1:]:
                                part.unlink()
                            merged += 1
                        finally:
                            merged_target.unlink(missing_ok=True)
                    break

    log(f"decrypt: done ({decrypted} decrypted, {skipped} already plain, {merged} merged)")
    mark_done(base, "decrypt", f"decrypted={decrypted} merged={merged}")
    return auto


# ---------------------------------------------------------------------------
# Step: unpack (UBIFS -> directory tree, pure Python, no mount required)
# ---------------------------------------------------------------------------

def _ubi_reader_install_hint() -> str:
    """Return an actionable installation hint for ubi_reader."""
    hints = []
    if sys.version_info >= (3, 11):
        hints.append(
            "  python3 -m venv .venv && . .venv/bin/activate && pip install ubi_reader"
        )
    else:
        hints.append(
            "  pip3 install --user ubi_reader"
        )
    hints.append(
        "  # or clone https://github.com/onekey-sec/ubi_reader into repos/ubi_reader"
    )
    if sys.version_info >= (3, 11):
        hints.append(
            "Note: macOS/Linux may enforce PEP-668 (externally-managed-environment); "
            "a venv is the recommended fix."
        )
    return "\n".join(hints)


def find_ubi_reader() -> tuple[list[str], dict[str, str]] | None:
    """Locate the ubi_reader extraction entry point.

    Returns (command_prefix, extra_env), or None when ubi_reader is unavailable.
    """
    # 1. Vendored copy (repos/ubi_reader, gitignored but present locally).
    vendored = REPO_ROOT / "repos/ubi_reader"
    script = vendored / "ubireader/scripts/ubireader_extract_files.py"
    if script.is_file():
        env = dict(os.environ)
        existing = env.get("PYTHONPATH", "")
        env["PYTHONPATH"] = (
            str(vendored) + os.pathsep + existing if existing else str(vendored)
        )
        return [sys.executable, str(script)], env
    # 2. Pip-installed module.
    try:
        import ubireader  # noqa: F401
        return [sys.executable, "-m", "ubireader.scripts.ubireader_extract_files"], dict(os.environ)
    except ImportError:
        pass
    # 3. Console script on PATH.
    which = shutil.which("ubireader_extract_files")
    if which:
        return [which], dict(os.environ)
    return None


def step_unpack(base: Path, *, force: bool = False, verbose: bool = False) -> Path:
    """Extract the UBIFS NAND rootfs into unpacked/rootfs-nand/ubifs-root/."""
    auto = auto_dir(base)
    nand_rootfs = auto / NAND_ROOTFS_REL
    if not nand_rootfs.is_file():
        raise StepError(
            f"NAND rootfs not found: {nand_rootfs}; run decrypt first "
            "(the file is S/MIME-enveloped in the official tar)"
        )

    output = rootfs_dir(base)
    if output.is_dir() and not force:
        # Quick sanity: the expected key files exist.
        if (output / "bin/busybox").is_file():
            log(f"unpack: already extracted: {output}")
            mark_done(base, "unpack", str(output))
            return output
        log(f"unpack: {output} exists but looks incomplete; re-extracting")

    reader_result = find_ubi_reader()
    if reader_result is None:
        python_tag = f"Python {sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        raise StepError(
            f"ubi_reader is required to unpack the UBIFS rootfs on macOS "
            f"(no kernel mount needed), but it is not installed for {python_tag}.\n"
            f"Install it with:\n{_ubi_reader_install_hint()}"
        )
    reader, reader_env = reader_result

    if force and output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True, exist_ok=True)

    log(f"unpack: extracting UBIFS {nand_rootfs.name} -> {output}")
    log(f"unpack: LEB size {UBIFS_LEB_SIZE}, min I/O {UBIFS_MIN_IO_SIZE}")
    log("unpack: this reads ~381 MB and writes ~620 MB; it takes a few minutes")

    command = reader + [
        "-e", str(UBIFS_LEB_SIZE),
        "-o", str(output),
        str(nand_rootfs),
    ]
    if verbose:
        command.insert(-1, "-l")
    result = subprocess.run(command, capture_output=True, text=True, env=reader_env)
    if result.returncode != 0:
        # Clean up partial output on failure.
        if output.exists():
            shutil.rmtree(output, ignore_errors=True)
        raise StepError(
            f"ubi_reader extraction failed (exit {result.returncode}):\n"
            f"{result.stderr.strip()[:2000]}"
        )

    if not (output / "bin/busybox").is_file():
        shutil.rmtree(output, ignore_errors=True)
        raise StepError(
            f"extraction completed but {output}/bin/busybox is missing; "
            "the UBIFS image may be corrupt or the geometry wrong"
        )
    log(f"unpack: done -> {output}")
    mark_done(base, "unpack", str(output))
    return output


# ---------------------------------------------------------------------------
# Step: prepare (feed into psa-nac-prepare-assets)
# ---------------------------------------------------------------------------

def _zig_target_key() -> tuple[str, str] | None:
    """Return (os, arch) key for ZIG_DOWNLOADS, or None if unsupported."""
    system = platform.system().lower()
    machine = platform.machine().lower()
    if system == "darwin":
        os_name = "macos"
    elif system == "linux":
        os_name = "linux"
    else:
        return None
    if machine in ("arm64", "aarch64"):
        arch = "arm64" if os_name == "macos" else "aarch64"
    elif machine in ("x86_64", "amd64"):
        arch = "x86_64"
    else:
        return None
    return (os_name, arch)


def _install_zig_tree(src_dir: Path, dst_dir: Path) -> Path:
    """Copy a complete Zig installation directory (zig + lib/ + metadata) into dst_dir."""
    dst_dir.parent.mkdir(parents=True, exist_ok=True)
    staging = dst_dir.parent / f".{dst_dir.name}.tmp-{os.getpid()}"
    if staging.exists():
        shutil.rmtree(staging)
    try:
        shutil.copytree(src_dir, staging, symlinks=True)
        os.chmod(staging / "zig", 0o755)
        if dst_dir.exists():
            shutil.rmtree(dst_dir)
        staging.rename(dst_dir)
    except Exception:
        if staging.exists():
            shutil.rmtree(staging, ignore_errors=True)
        raise
    return dst_dir / "zig"


def ensure_zig(base: Path, output: Path, *, verbose: bool = False) -> Path:
    """Ensure Zig 0.14.1 is available at <output>/tools/zig/zig (with sibling lib/).

    Resolution order:
      1. NAC_ZIG environment variable
      2. <output>/tools/zig/zig + <output>/tools/zig/lib (already provisioned)
      3. <base>/tools/zig/ (repo toolchain, full tree)
      4. Download from ziglang.org (verified SHA-256, full tree)
    """
    # 1. NAC_ZIG override
    env_zig = os.environ.get("NAC_ZIG", "").strip()
    if env_zig:
        candidate = Path(env_zig).expanduser()
        if candidate.is_file():
            log(f"prepare: using NAC_ZIG={candidate}")
            return candidate

    target_dir = output / "tools/zig"
    target = target_dir / "zig"
    # 2. Already in output (must include sibling lib/ directory)
    if target.is_file() and (target_dir / "lib").is_dir():
        log(f"prepare: zig already provisioned at {target}")
        return target

    # 3. Repo toolchain (must include sibling lib/ directory)
    repo_zig_dir = base / "tools/zig"
    repo_zig = repo_zig_dir / "zig"
    if (
        repo_zig.is_file()
        and (repo_zig_dir / "lib").is_dir()
        and repo_zig_dir.resolve() != target_dir.resolve()
    ):
        _install_zig_tree(repo_zig_dir, target_dir)
        log(f"prepare: copied zig tree from {repo_zig_dir} -> {target_dir}")
        return target

    # 4. Download
    key = _zig_target_key()
    if key is None or key not in ZIG_DOWNLOADS:
        raise StepError(
            f"no prebuilt Zig {ZIG_VERSION} for {platform.system()}/{platform.machine()}. "
            f"Install it manually at {target} or set NAC_ZIG."
        )
    info = ZIG_DOWNLOADS[key]
    url = info["url"]
    expected_sha = info["sha256"]

    log(f"prepare: downloading Zig {ZIG_VERSION} from {url}")
    target_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        tarball = Path(tmpdir) / "zig.tar.xz"
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                tarball.write_bytes(response.read())
        except OSError as exc:
            raise StepError(
                f"failed to download Zig {ZIG_VERSION} from {url}: {exc}\n"
                f"Install it manually at {target} or set NAC_ZIG."
            ) from exc
        digest = sha256_file(tarball)
        if digest != expected_sha:
            raise StepError(
                f"Zig tarball SHA-256 mismatch: got {digest}, expected {expected_sha}. "
                "The download may be corrupt; re-run or install manually."
            )
        try:
            with tarfile.open(tarball) as archive:
                _safe_extract_tar(archive, Path(tmpdir))
        except (tarfile.TarError, OSError) as exc:
            raise StepError(f"failed to extract Zig tarball: {exc}") from exc
        # The tarball extracts to zig-<target>-<version>/ containing zig and lib/
        extracted_dir = None
        for entry in Path(tmpdir).iterdir():
            if entry.is_dir() and entry.name.startswith("zig-"):
                if (entry / "zig").is_file() and (entry / "lib").is_dir():
                    extracted_dir = entry
                    break
        if extracted_dir is None:
            raise StepError(
                f"Zig tarball did not contain an expected zig installation (zig + lib/); "
                f"looked in {tmpdir}"
            )
        _install_zig_tree(extracted_dir, target_dir)
    log(f"prepare: zig {ZIG_VERSION} installed at {target}")
    return target


def ensure_rt_stock_full(base: Path, output: Path, *, verbose: bool = False) -> Path:
    """Ensure <output>/emulator-rt/images/rt-stock-full.cpio.gz exists.

    If missing, try the repo copy, then try building via tools/stock_full_boot.py.
    """
    target = output / "emulator-rt/images/rt-stock-full.cpio.gz"
    if target.is_file():
        return target

    # Repo already has it built.
    repo_image = REPO_ROOT / "emulator-rt/images/rt-stock-full.cpio.gz"
    if repo_image.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(repo_image, target)
        log(f"prepare: copied rt-stock-full.cpio.gz from repo -> {target}")
        return target

    # Try to build it. Inputs: firmware initramfs + stock overlay.
    fw_initrd = firmware_dir(base) / "emulator/images/earlyaudio-dynamic-emmc.cpio"
    overlay = REPO_ROOT / "emulator-rt/guest/stock-overlay"
    missing = []
    if not fw_initrd.is_file():
        missing.append(f"  firmware initramfs: {fw_initrd} (run prepare first)")
    if not overlay.is_dir():
        missing.append(f"  stock overlay: {overlay}")
    if missing:
        raise StepError(
            f"rt-stock-full.cpio.gz is missing at {target} and cannot be built:\n"
            + "\n".join(missing)
        )

    log("prepare: building rt-stock-full.cpio.gz via tools/stock_full_boot.py")
    builder = REPO_ROOT / "tools/stock_full_boot.py"
    result = subprocess.run(
        [sys.executable, str(builder)],
        capture_output=True,
        text=True,
        cwd=str(REPO_ROOT),
    )
    if result.returncode != 0:
        raise StepError(
            f"stock_full_boot.py failed to build rt-stock-full.cpio.gz "
            f"(exit {result.returncode}):\n{result.stderr.strip()[:2000]}"
        )
    if not repo_image.is_file():
        raise StepError(
            f"stock_full_boot.py ran but {repo_image} was not produced"
        )
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(repo_image, target)
    log(f"prepare: built rt-stock-full.cpio.gz -> {target}")
    return target


def find_prepare_binary() -> Path | None:
    """Locate the psa-nac-prepare-assets helper binary."""
    override = os.environ.get("NAC_PREPARE_BIN", "").strip()
    candidates: list[Path] = []
    if override:
        candidates.append(Path(override).expanduser())
    candidates.extend([
        REPO_ROOT / "launcher-rune/target/release/psa-nac-prepare-assets",
        REPO_ROOT / "launcher-rune/target/debug/psa-nac-prepare-assets",
        REPO_ROOT / "launcher-rs/target/release/psa-nac-prepare-assets",
        REPO_ROOT / "launcher-rs/target/debug/psa-nac-prepare-assets",
    ])
    which = shutil.which("psa-nac-prepare-assets")
    if which:
        candidates.append(Path(which))
    for candidate in candidates:
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    return None


def step_prepare(
    base: Path,
    output: Path,
    *,
    runtime_source: Path | None = None,
    force: bool = False,
    verbose: bool = False,
) -> Path:
    """Run psa-nac-prepare-assets on the decrypted/unpacked tree."""
    output = Path(output).expanduser()

    binary = find_prepare_binary()
    if binary is None:
        raise StepError(
            "the psa-nac-prepare-assets helper is missing. Build it with:\n"
            "  cargo build --release --manifest-path launcher-rune/Cargo.toml \\\n"
            "    --bin psa-nac-prepare-assets\n"
            "(or set NAC_PREPARE_BIN to an existing binary)"
        )

    source = base
    command = [
        str(binary), "prepare",
        "--source", str(source),
        "--output", str(output),
        "--json",
    ]
    if runtime_source is not None:
        command.extend(["--runtime-source", str(runtime_source)])
    if force:
        command.append("--force")

    log(f"prepare: running {binary.name} prepare")
    log(f"prepare:   source: {source}")
    log(f"prepare:   output: {output}")
    result = subprocess.run(command, capture_output=True, text=True, cwd=str(REPO_ROOT))
    if result.stdout.strip():
        try:
            report = json.loads(result.stdout)
            validation = report.get("validation", {})
            ready = validation.get("ready", False)
            issues = validation.get("issues", [])
            warnings = validation.get("warnings", [])
            log(f"prepare: ready={ready}")
            for issue in issues:
                log(f"prepare:   issue: {issue}")
            for warning in warnings:
                log(f"prepare:   warning: {warning}")
        except (json.JSONDecodeError, TypeError):
            log(f"prepare: {result.stdout.strip()[:500]}")
    if result.returncode != 0:
        raise StepError(
            f"prepare failed (exit {result.returncode}):\n{result.stderr.strip()}"
        )
    # Provision toolchain and runtime image after helper populates the empty output folder.
    ensure_zig(base, output, verbose=verbose)
    ensure_rt_stock_full(base, output, verbose=verbose)
    mark_done(base, "prepare", str(output))
    return output


# ---------------------------------------------------------------------------
# Step: status
# ---------------------------------------------------------------------------

def step_status(base: Path) -> dict:
    """Report which pipeline steps are complete."""
    fw = firmware_dir(base)
    auto = auto_dir(base)
    rootfs = rootfs_dir(base)
    tar = tar_path(base)
    status = {
        "firmware_dir": str(fw),
        "steps": {
            "fetch": {
                "done": tar.is_file() and tar.stat().st_size == UPDATE_SIZE,
                "path": str(tar),
            },
            "extract": {
                "done": auto.is_dir(),
                "path": str(auto),
            },
            "decrypt": {
                "done": step_done(base, "decrypt"),
                "marker": str(marker_path(base, "decrypt")),
            },
            "unpack": {
                "done": rootfs.is_dir() and (rootfs / "bin/busybox").is_file(),
                "path": str(rootfs),
            },
            "prepare": {
                "done": step_done(base, "prepare"),
                "marker": str(marker_path(base, "prepare")),
            },
        },
    }
    # Also check whether the AUTO tree still has encrypted files.
    if auto.is_dir():
        encrypted = sum(
            1 for p in auto.rglob("*") if p.is_file() and is_smime_enveloped(p)
        )
        status["steps"]["decrypt"]["remaining_encrypted_files"] = encrypted
    return status


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

STEPS = ("fetch", "extract", "decrypt", "unpack", "prepare")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "command",
        choices=["status", "fetch", "extract", "decrypt", "unpack", "prepare", "all"],
        help="pipeline step to run (or 'all' for the full pipeline)",
    )
    parser.add_argument(
        "--base",
        type=Path,
        default=None,
        help="repository/asset root containing firmware/ "
             "(default: per-user data dir, see default_pipeline_base())",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="output asset root for the prepare step (default: ~/PSA-NAC-Assets)",
    )
    parser.add_argument(
        "--key",
        type=Path,
        default=None,
        help="path to the WAVE4 private key (PEM). If omitted, the public "
        "community key is fetched at runtime.",
    )
    parser.add_argument(
        "--fetch-key",
        action="store_true",
        help="explicitly download the public community WAVE4 key at runtime",
    )
    parser.add_argument(
        "--key-url",
        default=KEY_URL,
        help="override the URL used with --fetch-key",
    )
    parser.add_argument(
        "--runtime-source",
        type=Path,
        default=None,
        help="extra emulator-rt source for the prepare step",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="redo steps even when their markers exist",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="emit JSON status/report output",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="verbose logging",
    )
    args = parser.parse_args(argv)

    if args.base is not None:
        base = Path(args.base).expanduser().resolve()
    else:
        base = default_pipeline_base()
    verbose = args.verbose

    try:
        if args.command == "status":
            status = step_status(base)
            if args.json:
                print(json.dumps(status, indent=2))
            else:
                print(f"Firmware dir: {status['firmware_dir']}")
                for name, info in status["steps"].items():
                    mark = "OK" if info["done"] else "--"
                    extra = ""
                    if name == "decrypt" and "remaining_encrypted_files" in info:
                        extra = f" ({info['remaining_encrypted_files']} still encrypted)"
                    print(f"  [{mark}] {name}: {info.get('path', info.get('marker', ''))}{extra}")
            return 0

        if args.command == "fetch":
            step_fetch(base, force=args.force, verbose=verbose)
        elif args.command == "extract":
            step_extract(base, force=args.force, verbose=verbose)
        elif args.command == "decrypt":
            step_decrypt(
                base,
                key=args.key,
                fetch_key_flag=args.fetch_key,
                key_url=args.key_url,
                force=args.force,
                verbose=verbose,
            )
        elif args.command == "unpack":
            step_unpack(base, force=args.force, verbose=verbose)
        elif args.command == "prepare":
            output = args.output or (Path.home() / "PSA-NAC-Assets")
            step_prepare(
                base,
                output,
                runtime_source=args.runtime_source,
                force=args.force,
                verbose=verbose,
            )
        elif args.command == "all":
            output = args.output or (Path.home() / "PSA-NAC-Assets")
            log("=== PSA NAC Wave 4 online-to-ready pipeline ===")
            log(f"base:   {base}")
            log(f"output: {output}")
            log("")
            step_fetch(base, force=args.force, verbose=verbose)
            step_extract(base, force=args.force, verbose=verbose)
            step_decrypt(
                base,
                key=args.key,
                fetch_key_flag=args.fetch_key,
                key_url=args.key_url,
                force=args.force,
                verbose=verbose,
            )
            step_unpack(base, force=args.force, verbose=verbose)
            step_prepare(
                base,
                output,
                runtime_source=args.runtime_source or REPO_ROOT,
                force=args.force,
                verbose=verbose,
            )
            log("")
            log("=== pipeline complete ===")
            log(f"Assets ready at: {output}")
            log("Next: open the launcher, select this asset root, and Launch.")
        return 0
    except StepError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("interrupted", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
