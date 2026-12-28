#!/usr/bin/env python3
"""Native-stock-lane Phone/Telephony/BT and WiFi/Connectivity mock overlay.

This module is the dedicated helper for the opt-in connectivity overlay
(`NAC_STOCK_CONNECTIVITY_MOCKS=1` in run-native-qemu.sh). It packs a RAM-only
initramfs member carrying:

  * libNacPhoneMock.so  - data-only owner of the shipped phone-plugin D-Bus
    name `com.contiautomotive.PhonePlugin_BT` (contract pinned in
    notes/re/phone-telephony-contract-2026-12-07.md). The REAL shipped
    TelephonyService aggregates it and the REAL shipped PhoneApplication
    renders the paired/no-phone state.
  * libNacWifiMock.so   - typed owner of the shipped WiFi-manager D-Bus name
    `com.contiautomotive.WIFI.MgrService`
    (notes/re/wifi-mgrservice-contract-2026-12-07.md). The REAL shipped
    InternetApplication consumes it for WiFi state/presence.
  * units, wrappers and drop-ins under
    emulator-rt/guest/stock-overlay/connectivity/ that start the two mock
    providers before their real consumers, order the shipped TelephonyService,
    PhoneApplication and InternetApplication after them, and relax only TCG
    watchdogs/timeouts.
  * a hardware-only mask override (connman.service, wifi.service,
    csr_powerup.service and, when no virtual HCI responder is enabled,
    bluetooth.service): those stock units can never run without the CSR/unifi
    silicon; the connection stack itself is the shipped connmand started by
    the existing 40-nav-internet hook. No application unit is masked, so real
    app failures stay visible in NAC_FULLOS_FAILED_COUNT.
  * a read-only connectivity-probe.sh the stock report runs when present.

Nothing here edits shipped firmware/QML/binary bytes and no pixel is drawn.
The overlay is opt-in: without NAC_STOCK_CONNECTIVITY_MOCKS=1 run-native-qemu
does not invoke this module, so the default image/argv stay unchanged.
vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import gzip
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

import overlay_cache

ROOT = Path(__file__).resolve().parents[1]
OVERLAY = ROOT / "emulator-rt/guest/stock-overlay"
CONNECTIVITY = OVERLAY / "connectivity"
HELPERS = CONNECTIVITY / "scripts"
BASE_MASK = OVERLAY / "mask.list"
ZIG_REL = "tools/zig/zig"
LIBS = ("usr/lib/libdbus-1.so.3", "lib/libc.so.6")

# Hardware-only stock units that cannot start on the virtual board. They are
# masked only when the connectivity overlay is on (RAM-only; one of them,
# bluetooth.service, is kept when a virtual HCI peer is explicitly enabled).
HARDWARE_MASKS = (
    "connman.service",
    "wifi.service",
    "csr_powerup.service",
    "conn_recovery@.service",
)
BT_MASK = "bluetooth.service"

# Validated host knobs (strict; invalid values fail the build instead of
# silently altering the fixture).
PHONE_MODES = ("paired", "no-phone")


def _assets_root(env) -> Path:
    value = (env or os.environ).get("NAC_ASSETS")
    return Path(value).resolve() if value else ROOT


def _first_existing(*paths: Path) -> Path | None:
    for path in paths:
        if path.is_file():
            return path
    return None


def _resolve_zig(assets: Path, explicit: str | None = None) -> Path:
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    candidates += [ROOT / ZIG_REL, assets / ZIG_REL]
    zig = _first_existing(*candidates)
    if zig is None or not os.access(zig, os.X_OK):
        raise SystemExit(
            "native_connectivity_mocks: missing Zig toolchain "
            f"(tried {', '.join(str(c) for c in candidates)}); set NAC_ASSETS")
    return zig


def _guest_lib(assets: Path, rel: str) -> Path:
    base = f"firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root/{rel}"
    found = _first_existing(assets / base, ROOT / base)
    if found is None:
        raise SystemExit(
            f"native_connectivity_mocks: missing guest library {rel} "
            f"(looked in {assets} and {ROOT})")
    return found


def _int_env(env, name: str, default: int, lo: int, hi: int) -> int:
    raw = env.get(name)
    if raw in (None, ""):
        return default
    try:
        value = int(raw, 10)
    except ValueError:
        raise SystemExit(f"{name} must be an integer {lo}..{hi} (got {raw!r})")
    if not lo <= value <= hi:
        raise SystemExit(f"{name} must be an integer {lo}..{hi} (got {raw!r})")
    return value


def _clean_value(name: str, value: str) -> str:
    if "\n" in value or "\r" in value or "\0" in value:
        raise SystemExit(f"{name} must be a single line without control bytes")
    return value


def _env_bytes(pairs) -> bytes:
    return "".join(
        f"{key}={_clean_value(key, str(value))}\n"
        for key, value in pairs
    ).encode("utf-8")


def phone_env(env) -> bytes:
    """EnvironmentFile content for nac-mock-phone.service."""
    env = os.environ if env is None else env
    mode = env.get("NAC_STOCK_PHONE_MOCK_MODE", "paired")
    if mode not in PHONE_MODES:
        raise SystemExit(
            "NAC_STOCK_PHONE_MOCK_MODE must be paired or no-phone "
            f"(got {mode!r})")
    pairs = [
        ("NAC_PHONE_MOCK_SO", "/tmp/nac/libNacPhoneMock.so"),
        ("NAC_PHONE_MOCK_MODE", mode),
        ("NAC_PHONE_MOCK_WAIT", str(_int_env(
            env, "NAC_STOCK_PHONE_MOCK_WAIT", 60, 1, 600))),
        ("NAC_PHONE_MOCK_DEVICE_CONNECTION", str(_int_env(
            env, "NAC_STOCK_PHONE_MOCK_DEVICE_CONNECTION",
            3 if mode == "paired" else 0, 0, 255))),
    ]
    activation = env.get("NAC_STOCK_PHONE_MOCK_ACTIVATION")
    if activation not in (None, ""):
        pairs.append(("NAC_PHONE_MOCK_ACTIVATION",
                      str(_int_env(env, "NAC_STOCK_PHONE_MOCK_ACTIVATION",
                                   1 if mode == "paired" else 0, 0, 1))))
    for source, target in (
        ("NAC_STOCK_PHONE_MOCK_NAME", "NAC_PHONE_MOCK_NAME"),
        ("NAC_STOCK_PHONE_MOCK_MODEL", "NAC_PHONE_MOCK_MODEL"),
        ("NAC_STOCK_PHONE_MOCK_MANUFACTURER", "NAC_PHONE_MOCK_MANUFACTURER"),
        ("NAC_STOCK_PHONE_MOCK_SW_VERSION", "NAC_PHONE_MOCK_SW_VERSION"),
        ("NAC_STOCK_PHONE_MOCK_IMEI", "NAC_PHONE_MOCK_IMEI"),
        ("NAC_STOCK_PHONE_MOCK_OPERATOR", "NAC_PHONE_MOCK_OPERATOR"),
        ("NAC_STOCK_PHONE_MOCK_MAC", "NAC_PHONE_MOCK_MAC"),
        ("NAC_STOCK_PHONE_MOCK_PHONES", "NAC_PHONE_MOCK_PHONES"),
    ):
        value = env.get(source)
        if value not in (None, ""):
            pairs.append((target, value))
    return _env_bytes(pairs)


def wifi_env(env) -> bytes:
    """EnvironmentFile content for nac-mock-wifi.service."""
    env = os.environ if env is None else env
    reown = env.get("NAC_STOCK_WIFI_MOCK_REOWN", "1")
    if reown not in ("0", "1"):
        raise SystemExit("NAC_STOCK_WIFI_MOCK_REOWN must be 0 or 1 "
                         f"(got {reown!r})")
    app_name = env.get(
        "NAC_STOCK_WIFI_MOCK_REOWN_APP_NAME",
        "com.ovip.hmi.internet.InternetDataService")
    pairs = [
        ("NAC_WIFI_MOCK", "1"),
        ("NAC_WIFI_MOCK_SO", "/tmp/nac/libNacWifiMock.so"),
        ("NAC_WIFI_MOCK_WAIT", str(_int_env(
            env, "NAC_STOCK_WIFI_MOCK_WAIT", 600, 1, 1800))),
        ("NAC_WIFI_MOCK_REOWN", reown),
        ("NAC_WIFI_MOCK_REOWN_APP_NAME", app_name),
        ("NAC_WIFI_MOCK_REOWN_SETTLE", str(_int_env(
            env, "NAC_STOCK_WIFI_MOCK_REOWN_SETTLE", 3, 0, 60))),
    ]
    for source, target in (
        ("NAC_STOCK_WIFI_MOCK_ENABLE_CODE", "NAC_WIFI_MOCK_ENABLE_CODE"),
        ("NAC_STOCK_WIFI_MOCK_READY_CODE", "NAC_WIFI_MOCK_READY_CODE"),
        ("NAC_STOCK_WIFI_MOCK_DISABLE_CODE", "NAC_WIFI_MOCK_DISABLE_CODE"),
        ("NAC_STOCK_WIFI_MOCK_AP_CODE", "NAC_WIFI_MOCK_AP_CODE"),
        ("NAC_STOCK_WIFI_MOCK_AP_OFF_CODE", "NAC_WIFI_MOCK_AP_OFF_CODE"),
        ("NAC_STOCK_WIFI_MOCK_PUSH", "NAC_WIFI_MOCK_PUSH"),
    ):
        value = env.get(source)
        if value not in (None, ""):
            pairs.append((target, value))
    return _env_bytes(pairs)


def _cpio_member(data: bytes, wanted: str) -> bytes | None:
    """Return the body of `wanted` from concatenated newc cpio archives."""
    magic = b"070701"
    found = None
    pos = 0
    n = len(data)
    while pos + 110 <= n:
        if data[pos:pos + 6] != magic:
            nxt = data.find(magic, pos + 1)
            if nxt < 0:
                return found
            pos = nxt
            continue
        try:
            fields = [int(data[pos + 6 + i * 8:pos + 6 + (i + 1) * 8], 16)
                      for i in range(13)]
        except ValueError:
            return found
        namesize, size = fields[11], fields[6]
        name_start = pos + 110
        name_end = name_start + namesize
        if name_end > n:
            return found
        name = data[name_start:name_end - 1].decode("latin-1")
        body = name_end + (-name_end) % 4
        end = body + size
        end += (-end) % 4
        if end > n:
            return found
        if name == wanted:
            found = data[body:body + size]
        if name == "TRAILER!!!":
            nxt = data.find(magic, end)
            if nxt < 0:
                return found
            pos = nxt
            continue
        pos = end
    return found


def base_mask_text(initrds=None) -> str:
    """The latest preceding overlay's nac-full/mask.list, else this checkout's.

    `initrds` is the ordered list of archives concatenated before this overlay
    (the base stock initrd, then gal-shim/mesa overlays if present). The last
    archive carrying nac-full/mask.list wins, exactly as the kernel's cpio
    extraction would leave it; a gal-shim mask that unmasks wayland.service is
    therefore preserved. Each file may itself be a concatenated archive.
    """
    candidates = []
    if initrds is None:
        candidates = []
    elif isinstance(initrds, (str, os.PathLike)):
        candidates = [Path(initrds)]
    else:
        candidates = [Path(p) for p in initrds if p]
    found = None
    for initrd in candidates:
        try:
            packed = gzip.decompress(initrd.read_bytes())
        except (OSError, EOFError):
            continue
        body = _cpio_member(packed, "nac-full/mask.list")
        if body is not None:
            found = body.decode("utf-8", "replace")
    return found if found is not None else BASE_MASK.read_text()


def mask_text(base_initrd=None, env=None) -> str:
    """Base masks plus the hardware-only units that cannot exist here."""
    env = os.environ if env is None else env
    text = base_mask_text(base_initrd)
    existing = {
        line.split("#", 1)[0].strip()
        for line in text.splitlines()
        if line.split("#", 1)[0].strip()
    }
    units = list(HARDWARE_MASKS)
    # Keep the stock BT unit when a virtual HCI peer is explicitly enabled;
    # otherwise the real CSR stack has no UART chip and would fail-loop.
    if env.get("NAC_NATIVE_BT_HCI", "0") != "1":
        units.insert(0, BT_MASK)
    extra = [unit for unit in units if unit not in existing]
    if not extra:
        return text
    return (text.rstrip("\n") + "\n\n"
            "# ---- connectivity mocks: hardware-only stock units ------------\n"
            "# Missing CSR/unifi/BT silicon; the active connection stack is the\n"
            "# shipped connmand started by nac-mock-net (40-nav-internet.sh) and\n"
            "# the typed WIFI.MgrService / PhonePlugin_BT D-Bus providers.\n"
            + "".join(unit + "\n" for unit in extra))


def render_env(env=None) -> tuple[bytes, bytes]:
    env = os.environ if env is None else env
    return phone_env(env), wifi_env(env)


def overlay(phone_so: bytes, wifi_so: bytes, env=None, base_initrd=None,
            base_mask: str | None = None) -> bytes:
    """Build the RAM-only connectivity overlay cpio bytes (gzip not applied)."""
    sys.path.insert(0, str(ROOT / "tools"))
    import stock_full_boot as stock  # noqa: PLC0415

    env = os.environ if env is None else env
    builder = stock.Builder()
    builder.add_dir("nac-full")
    builder.add_dir("nac-full/helpers")
    builder.add_file("nac-full/helpers/libNacPhoneMock.so", phone_so, 0o755)
    builder.add_file("nac-full/helpers/libNacWifiMock.so", wifi_so, 0o755)

    # Scripts are copied to /run/nac-full by stage.sh (chmod 0755 for *.sh).
    for path in sorted(HELPERS.glob("*.sh")):
        builder.add_file(f"nac-full/scripts/{path.name}", path.read_bytes(), 0o755)
    builder.add_file("nac-full/scripts/with-connectivity-mocks", b"1\n", 0o644)

    # Unit/drop-in tree: stage.sh copies *.d/*.conf and top-level unit files.
    run_root = CONNECTIVITY / "run/systemd/system"
    for path in sorted(run_root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(run_root)
        builder.add_file(f"nac-full/run/systemd/system/{rel.as_posix()}",
                         path.read_bytes(), 0o644)

    # A wants link is loaded directly by the stock systemd 204 target.
    # Leave app scheduling to the launcher, after HMI and providers come up.
    builder.add_symlink(
        "nac-full/run/systemd/system/nac-full-os.target.wants/nac-connectivity-apps.service",
        "../nac-connectivity-apps.service",
    )

    phone_env_bytes, wifi_env_bytes = render_env(env)
    builder.add_file("nac-full/scripts/phone.env", phone_env_bytes, 0o644)
    builder.add_file("nac-full/scripts/wifi.env", wifi_env_bytes, 0o644)

    mask_source = mask_text(base_initrd=base_initrd, env=env) \
        if base_mask is None else base_mask
    builder.add_file("nac-full/mask.list", mask_source.encode("utf-8"), 0o644)
    return builder.finish()


def build_helpers(assets: Path, zig: Path, outdir: Path) -> tuple[Path, Path]:
    """Cross-build both guest mocks through the shared host build cache."""
    outdir.mkdir(parents=True, exist_ok=True)
    phone_out = outdir / "libNacPhoneMock.so"
    wifi_out = outdir / "libNacWifiMock.so"
    cache = ROOT / "tools/host_build_cache.py"
    libs = [_guest_lib(assets, rel) for rel in LIBS]

    def run(name: str, out: Path, builder_script: str, sources: list[Path],
            out_env: str, obj_env: str) -> None:
        cmd = [sys.executable, str(cache), "--name", name,
               "--out", str(out), "--out-env", out_env, "--out-env", obj_env,
               "--key-file", builder_script,
               "--tool", str(zig)]
        for src in sources:
            cmd += ["--key-file", str(src)]
        for lib in libs:
            cmd += ["--key-file-optional", str(lib)]
        cmd += ["--", "sh", builder_script]
        env = dict(os.environ, NAC_ASSETS=str(assets))
        proc = subprocess.run(cmd, env=env)
        if proc.returncode != 0 or not out.is_file():
            raise SystemExit(
                f"native_connectivity_mocks: build failed for {name} "
                f"(rc={proc.returncode})")
        out.chmod(0o755)

    run("phone-mock", phone_out,
        str(ROOT / "emulator-rt/guest-src/build_phone_mock.sh"),
        [ROOT / "emulator-rt/guest-src/nac_phone_mock.c"],
        "NAC_PHONE_MOCK_OUT", "NAC_PHONE_MOCK_OBJ")
    run("wifi-mock", wifi_out,
        str(ROOT / "emulator-rt/guest-src/build_wifi_mock.sh"),
        [ROOT / "emulator-rt/guest-src/nac_wifi_mock.c",
         ROOT / "emulator-rt/guest-src/wifi_mock_marshal.inc"],
        "NAC_WIFI_MOCK_OUT", "NAC_WIFI_MOCK_OBJ")
    return phone_out, wifi_out


def _cache_helper_artifacts(assets: Path, zig: Path):
    """Best-effort host-cache artifact paths for the two mock helpers.

    Used to avoid rebuilding (or even spawning) the per-helper cache helper
    when both artifacts are already cached; a miss returns None and the normal
    build_helpers path populates the cache.
    """
    try:
        import host_build_cache
    except ImportError:
        return None
    if not host_build_cache.cache_enabled():
        return None
    libs = [_guest_lib(assets, rel) for rel in LIBS]
    specs = (
        ("phone-mock",
         ROOT / "emulator-rt/guest-src/build_phone_mock.sh",
         [ROOT / "emulator-rt/guest-src/nac_phone_mock.c"]),
        ("wifi-mock",
         ROOT / "emulator-rt/guest-src/build_wifi_mock.sh",
         [ROOT / "emulator-rt/guest-src/nac_wifi_mock.c",
          ROOT / "emulator-rt/guest-src/wifi_mock_marshal.inc"]),
    )
    root = host_build_cache.cache_root()
    paths = []
    for name, builder_script, sources in specs:
        ns = argparse.Namespace(
            name=name, key_text=[], key_env=[], key_tree=[],
            tool=[str(zig)],
            key_file=[str(builder_script)] + [str(s) for s in sources],
            key_file_optional=[str(lib) for lib in libs])
        try:
            digest, _ = host_build_cache.compute_key(ns)
        except Exception:
            return None
        artifact = root / f"{name}-{digest[:32]}" / "artifact"
        if not artifact.is_file():
            return None
        paths.append(artifact)
    return paths


def cache_material(args, phone_so: bytes, wifi_so: bytes, env=None) -> list[str]:
    """Exact input material for the connectivity overlay cache key.

    Covers the packer code, the shared cpio builder, the whole connectivity
    overlay tree, the mask source and every ordered base-initrd archive whose
    mask.list can override it, the built helper bytes, and every env knob that
    changes phone.env/wifi.env or mask.list.  Any change misses the cache.
    """
    env = os.environ if env is None else env
    phone_env_bytes, wifi_env_bytes = render_env(env)
    material = [
        "packer=" + overlay_cache.fingerprint_file(Path(__file__)),
        "stock_full_boot=" + overlay_cache.fingerprint_file(
            ROOT / "tools/stock_full_boot.py"),
        "connectivity_tree=" + overlay_cache.tree_fingerprint(CONNECTIVITY),
        "base_mask=" + overlay_cache.fingerprint_file(BASE_MASK),
        "phone_so=" + overlay_cache.sha256_bytes(phone_so),
        "wifi_so=" + overlay_cache.sha256_bytes(wifi_so),
        "phone_env=" + overlay_cache.sha256_bytes(phone_env_bytes),
        "wifi_env=" + overlay_cache.sha256_bytes(wifi_env_bytes),
        "NAC_NATIVE_BT_HCI=" + str(env.get("NAC_NATIVE_BT_HCI", "0")),
        "codec=gzip-mtime0-default",
    ]
    for index, archive in enumerate(args.mask_initrds or []):
        # Paths differ per launcher slot; order + content define mask extraction.
        material.append(
            f"base_initrd[{index}]=" +
            overlay_cache.fingerprint_file(archive, required=False))
    return material


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--overlay-out", required=True, type=Path)
    parser.add_argument("--assets", type=Path)
    parser.add_argument("--zig")
    parser.add_argument("--phone-so", type=Path)
    parser.add_argument("--wifi-so", type=Path)
    parser.add_argument("--base-initrd", dest="mask_initrds", type=Path,
                        action="append", default=[],
                        help="archive whose nac-full/mask.list must be preserved "
                             "(repeat in concatenation order; last wins)")
    parser.add_argument("--no-build", action="store_true")
    args = parser.parse_args(argv)

    if args.phone_so and args.wifi_so:
        phone_so = args.phone_so.read_bytes()
        wifi_so = args.wifi_so.read_bytes()
    else:
        if args.no_build:
            parser.error("--no-build needs --phone-so and --wifi-so")
        assets = args.assets.resolve() if args.assets else _assets_root(os.environ)
        zig = _resolve_zig(assets, args.zig)
        cached_helpers = _cache_helper_artifacts(assets, zig)
        if cached_helpers:
            phone_so = cached_helpers[0].read_bytes()
            wifi_so = cached_helpers[1].read_bytes()
        else:
            with tempfile.TemporaryDirectory(prefix="nac-conn-build-") as tmp:
                phone_path, wifi_path = build_helpers(assets, zig, Path(tmp))
                phone_so = phone_path.read_bytes()
                wifi_so = wifi_path.read_bytes()

    material = cache_material(args, phone_so, wifi_so, env=os.environ)
    overlay_cache.cached_bytes(
        "connectivity-overlay", material, args.overlay_out,
        lambda: gzip.compress(
            overlay(phone_so, wifi_so, env=os.environ,
                    base_initrd=args.mask_initrds), mtime=0),
        mode=0o644)
    print(f"NAC_STOCK_CONNECTIVITY overlay={args.overlay_out} "
          f"phone_so={len(phone_so)} wifi_so={len(wifi_so)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
