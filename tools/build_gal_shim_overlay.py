#!/usr/bin/env python3
"""Pack the opt-in gal-shim / galcore-stub RAM overlay cpio (offline, no QEMU).

Used by `run-native-qemu.sh --stock-os` when NAC_STOCK_GALCORE_STUB=1 (stub
only) or NAC_STOCK_GAL_SHIM=1 (full option-B lane: stub + software libGAL +
unmasked stock wayland.service). The produced cpio.gz is APPENDED after the
packed stock overlay image: Linux unpacks concatenated initramfs archives in
order and later members overwrite earlier ones by name, which is how the
existing fb0 lane replaces helpers. Members (all under /nac-full, RAM-only,
disappear with the QEMU snapshot):

  both modes:
    nac-full/scripts/with-galcore-stub            condition marker
    nac-full/scripts/galcore-stub.sh              mknod /dev/galcore c 1 3
    nac-full/run/systemd/system/nac-galcore-stub.service
    nac-full/run/systemd/system/nac-full-os.target.d/zz-galcore-stub.conf

  shim mode only:
    nac-full/scripts/with-gal-shim                condition marker
    nac-full/scripts/gal-bind.sh                  bind-mount /tmp/nac/libGAL.so
    nac-full/run/systemd/system/nac-gal-bind.service
    nac-full/run/systemd/system/nac-full-os.target.d/zz-gal-shim.conf
    nac-full/helpers/libGAL.so                    the built shim (stage.sh
                                                  copies helpers to /tmp/nac)
    nac-full/mask.list  — the packed mask.list with the wayland.service line
                          REMOVED (stage.sh applies masks AFTER the overlay
                          copy, so the only way to unmask is to replace the
                          packed mask.list)

  shim mode also REFRESHES the guest scripts from `stock-overlay/` so a
  source-only fix takes effect on a cached base image without a full
  `tools/prepare_rt.py` rebuild (see REFRESHED_SCRIPTS): stage.sh,
  scripts/prepare.sh, scripts/report.sh and the W2-W4 mock hooks under
  scripts/mocks/ (sourced by `nac-mock-*.service` as
  `. /run/nac-full/mocks/<name>.sh`, staged by stage.sh from
  /nac-full/scripts). A stale cached 40-nav-internet.sh is what kept the
  240 s `NAC_MOCK_NET_ENV_READY` Xvfb wait alive after its fix landed.

  NAC_STOCK_DISPMGR_TRACE=1 adds the passive dispmgr-watch observer;
  NAC_STOCK_REPORT_TRACE=1 adds the passive report-watch observer
  (report unit/timer/broker/HMI status — why the stock report has not
  started). Both observers are RAM-only, observation-only, and reversible
  by unsetting the flag (byte-identical default assembly).

The Mesa/wayland client drop-ins (zz-mesa-wayland.conf) are packed for the
STATIC MESA_WAYLAND_CLIENT_UNITS_DEFAULT (the six app units incl. settings,
media, drive, phone, internet, climate, plus the three uifwk processes) UNION
every stock unit discovery finds, so a shallow asset checkout without the
etc/systemd unit tree cannot silently ship five of the six apps without their
EGL/LD_LIBRARY_PATH/LD_PRELOAD environment.

The mask.list is extracted from the BASE image when the base carries it (the
authoritative packed copy, including the NAC_RT_DATETIME_DAEMON conditional);
otherwise it falls back to the stock-overlay source with an explicit
mask_src=overlay-source marker (a stale base — the lead should rebuild it).
The lookup walks EVERY archive of the concatenated initramfs: the packed stock
image is `<firmware initramfs><nac-full overlay>`, and a single-archive read
(stock_full_boot.cpio_parse) stops on the block padding between the two, so it
only ever sees the firmware half — that is why earlier runs recorded
mask_src=overlay-source even though the base carried the packed copy.

Usage:
  python3 tools/build_gal_shim_overlay.py --mode stub --base BASE --out OUT.cpio.gz
  python3 tools/build_gal_shim_overlay.py --mode shim --base BASE \
      --libgal LIBGAL.so --out OUT.cpio.gz [--print-listing]

Offline only: reads the base image, writes one cpio.gz. No QEMU, no firmware
bytes touched. vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from stock_full_boot import (Builder, cpio_parse, OVERLAY,  # noqa: E402
                             MAGIC, TRAILER)
import overlay_cache  # noqa: E402

SHIM_DIR = OVERLAY / 'gal-shim'
MASK_MEMBER = 'nac-full/mask.list'
WAYLAND_UNIT = 'wayland.service'

# Guest scripts the appended overlay REFRESHES from the worktree even when the
# base image is a cached build (run-native-qemu.sh boots the cached
# emulator-rt/images/rt-stock-full.cpio.gz, so a source-only fix otherwise only
# takes effect after a full tools/prepare_rt.py rebuild). Later initramfs
# members win by name, so packing these here is enough:
#   nac-full/stage.sh              initramfs stage (copies /nac-full/scripts to
#                                  /run/nac-full and the helpers to /tmp/nac)
#   nac-full/scripts/prepare.sh    environment/prepare stage
#   nac-full/scripts/report.sh     the W5 witness report (nac-report.service)
#   nac-full/scripts/wait-master-broker.sh
#                                  the uifwkappprocess ExecStartPre barrier
#                                  (stage.sh names it in the unit, so a cached
#                                  base image without it fails the app start)
# and the W2-W4 mock hooks, which nac-mock-*.service sources from the staged
# copy (`. /run/nac-full/mocks/40-nav-internet.sh`). A stale cached
# 40-nav-internet.sh is why the 240 s `NAC_MOCK_NET_ENV_READY` Xvfb wait kept
# appearing after its shim-aware fix (87599a35) had landed.
REFRESHED_SCRIPTS = (
    ('nac-full/stage.sh', 'stage.sh'),
    ('nac-full/scripts/broker.sh', 'broker.sh'),
    ('nac-full/scripts/prepare.sh', 'prepare.sh'),
    ('nac-full/scripts/report.sh', 'report.sh'),
    ('nac-full/scripts/stock-home.sh', 'stock-home.sh'),
    ('nac-full/scripts/wait-master-broker.sh', 'wait-master-broker.sh'),
)
# Same idea, but the source lives outside stock-overlay/. The wireless-CarPlay
# harness script is packed by stock_full_boot.py ONLY when the base image was
# built with NAC_FULLOS_CARPLAY_HARNESS=1, so a cached
# emulator-rt/images/rt-stock-full.cpio.gz kept running the OLD guest-setup.sh:
# the interactive skip of the diagnostic cwh_capture (468c9b9c) never reached
# the guest, which is why an interactive boot still ran it and crashed.
# The file is always present in the worktree; it only ever lands in a lane
# whose base image carries carplay-wireless-harness.service, because without
# that unit nothing runs it.
REFRESHED_ROOT_SCRIPTS = (
    ('nac-full/scripts/carplay-wireless-harness.sh',
     'tools/carplay-wireless-harness/guest-setup.sh'),
)
MOCK_DIR_MEMBER = 'nac-full/scripts/mocks'
MOCK_DIR_SOURCE = 'scripts/mocks'

# Target drop-ins (same pattern as stock_full_boot.CARPLAY_UNIT_TARGET_DROPIN):
# the pull-in that puts the units into the boot transaction. The stub drop-in
# wants only the stub; the shim drop-in additionally wants the unmasked stock
# wayland.service (ordering: both units carry Before=wayland.service).
STUB_DROPIN = (
    'nac-full/run/systemd/system/nac-full-os.target.d/zz-galcore-stub.conf',
    b'[Unit]\nWants=nac-galcore-stub.service\n',
)
SHIM_DROPIN = (
    'nac-full/run/systemd/system/nac-full-os.target.d/zz-gal-shim.conf',
    b'[Unit]\nWants=nac-galcore-stub.service nac-gal-bind.service '
    b'wayland.service\n',
)

# Opt-in loader-error diagnostic (NAC_STOCK_GAL_DIAG=1): the stock HMI dies
# with status=127 under the global libGAL bind (first unresolved lazy gco*
# call in its EGL/GLES stack -> glibc fatal exit 127), but its stderr goes to
# the journal, so the console never shows WHICH symbol. This drop-in is
# env/stdio ONLY (no ExecStart, no timeout, no shipped bytes): it mirrors the
# unit's stderr to the serial console — the fatal
# "symbol lookup error: <lib>: undefined symbol: <name>" line names the first
# loader error — and sends LD_DEBUG=bindings traces to per-pid FILES under
# /tmp/nac (not the console). Offline prediction:
# tools/check_gal_client_closure.py (297 gco* imports of the HMI's EGL/GLES
# closure are absent from the shim; first-call candidates gcoSURF_ResolveRect,
# gcoOS_GetDisplayByIndex, gcoOS_WaitSignal).
GAL_DIAG_HMI_BODY = (
    b'# NAC_STOCK_GAL_DIAG=1 (opt-in, RAM-only): mirror the HMI unit stderr\n'
    b'# to the serial console so the first loader error under the software\n'
    b'# libGAL bind is captured; LD_DEBUG traces go to /tmp/nac files.\n'
    b'# WAYLAND_DEBUG records the wl_registry globals (including wl_output)\n'
    b'# the client sees, and libNacCrash reports the fault address/stack.\n'
    b'# Env/stdio only: no ExecStart/timeout/shipped-byte changes.\n'
    b'[Service]\n'
    b'Environment=LD_DEBUG=bindings\n'
    b'Environment=LD_DEBUG_OUTPUT=/tmp/nac/gal-diag-ld\n'
    b'Environment=QT_DEBUG_PLUGINS=1\n'
    b'Environment=WAYLAND_DEBUG=1\n'
    b'Environment=LD_PRELOAD=/tmp/nac/libNacQScreenProbe.so:'
    b'/tmp/nac/libNacCrash.so:/tmp/nac/libNacWaylandEgl.so\n'
    b'StandardOutput=tty\n'
    b'StandardError=tty\n'
    b'TTYPath=/dev/console\n'
)
GAL_DIAG_UNITS = (
    'ovip-sys-hmi-uifwkappprocess.service',
    'ovip-sys-hmi-systemapp.service',
    'ovip-sys-hmi-uifwkmasterprocess.service',
)


def gal_diag_dropins():
    """Opt-in diagnostics for the HMI client units plus the compositor."""
    members = []
    for unit in GAL_DIAG_UNITS:
        members.append((
            f'nac-full/run/systemd/system/{unit}.d/zz-nac-gal-diag.conf',
            GAL_DIAG_HMI_BODY,
        ))
    members.append((
        'nac-full/run/systemd/system/wayland.service.d/zz-nac-gal-diag.conf',
        b'# NAC_STOCK_GAL_DIAG=1: mirror the compositor output to the console.\n'
        b'[Service]\n'
        b'StandardOutput=tty\n'
        b'StandardError=tty\n'
        b'TTYPath=/dev/console\n'
    ))
    return members


# Software EGL/GLES (Mesa 13.0.6 softpipe over wl_shm) drop-in for unmodified
# stock Qt5 Wayland/EGL HMI clients. Stock libEGL.so.1/libGAL.so fail on
# /dev/galcore (ENOTTY), causing clients to unregister their wl_surface in a
# tight loop without committing buffers to Winston. Mesa softpipe renders to
# wl_shm buffers which Winston's libwlxs-viv-output.so + nac_gal_soft2d.c blit
# to /dev/fb0. Env-only: no ExecStart, timeout, or shipped-byte changes.
SETTINGS_UNIT = 'ovip-sys-hmi-settings.service'
RADIO_APP_UNIT = 'ovip-sys-radio-app.service'
# The six stock HMI app units that the app queue / carousel starts and that
# every live run has seen SIGSEGV without the Mesa/EGL drop-in. They are a
# STATIC default on purpose: discovery below reads the shipped unit files, and
# the shallow decompressed rootfs an asset checkout ships may hold only the
# loader libs (no etc/systemd unit tree at all). Discovery alone silently
# dropped media/drive/phone/internet/climate in such a checkout, so those five
# started without EGL_PLATFORM/LIBGL_ALWAYS_SOFTWARE/GALLIUM_DRIVER,
# LD_LIBRARY_PATH=<mesa client> and the libNacWaylandEgl preload while the
# uifwk processes had them. The uifwk trio and the app units are split so the
# mandatory set is pinned by tests independently of what discovery finds.
HMI_APP_UNITS = (
    SETTINGS_UNIT,
    'ovip-sys-media-app.service',
    'ovip-sys-veh-drive-app.service',
    'ovip-sys-conn-phone-app.service',
    'ovip-sys-conn-internet-app.service',
    'ovip-sys-veh-climate.service',
)
UIFWK_UNITS = (
    'ovip-sys-hmi-uifwkappprocess.service',
    'ovip-sys-hmi-systemapp.service',
    'ovip-sys-hmi-uifwkmasterprocess.service',
)
MESA_WAYLAND_CLIENT_UNITS_DEFAULT = (*HMI_APP_UNITS, *UIFWK_UNITS)


def stock_rootfs_candidates() -> tuple[Path, ...]:
    """Rootfs locations to scan for stock units: sibling, this checkout, home.

    The sibling firmware tree cannot be `require`d (it may be absent, and an
    asset checkout the user passes with NAC_ASSETS need not be this worktree),
    but when it IS present it is the authoritative unpacked tree.
    """
    rel = 'firmware/w4-44.07.33.32/unpacked/rootfs-nand/ubifs-root'
    candidates = []
    try:
        import firmware_assets
    except ImportError:  # pragma: no cover - standalone copy
        firmware_assets = None
    if firmware_assets is not None:
        candidates.append(Path(firmware_assets.fw_root()) / rel)
    candidates.extend((ROOT / rel, Path.home() / 'Documents/peugeot' / rel))
    seen: list[Path] = []
    for candidate in candidates:
        if candidate not in seen:
            seen.append(candidate)
    return tuple(seen)


def discover_mesa_wayland_client_units() -> tuple[str, ...]:
    """Discover stock systemd units that launch Qt5/Wayland app processes.

    Unit drop-ins are used instead of a manager-wide DefaultEnvironment:
    system.conf.d is absent from the shipped v219 rootfs, while systemd v219
    is already proven to load per-unit *.d/*.conf files by the stock units.

    Discovery unions every readable stock unit tree (shallow asset checkouts
    can hold units under a different prefix than a full unpack) on top of the
    static MESA_WAYLAND_CLIENT_UNITS_DEFAULT, so it can only ever ADD units.
    """
    roots = []
    explicit = os.environ.get('NAC_GAL_ROOTFS')
    if explicit:
        roots.append(Path(explicit))
    else:
        roots.extend(stock_rootfs_candidates())
    found = set(MESA_WAYLAND_CLIENT_UNITS_DEFAULT)
    markers = (
        b'-platform wayland',
        b'QT_PLUGIN_PATH',
        b'QML2_IMPORT_PATH',
        b'libQt5Wayland',
    )
    for root in roots:
        for directory in (
            root / 'etc/systemd/system',
            root / 'lib/systemd/system',
            root / 'usr/lib/systemd/system',
        ):
            if not directory.is_dir():
                continue
            for path in directory.glob('*.service'):
                name = path.name
                if name == WAYLAND_UNIT:
                    continue
                try:
                    body = path.read_bytes()
                except OSError:
                    continue
                if any(marker in body for marker in markers):
                    found.add(name)
    return tuple(sorted(found))


MESA_WAYLAND_CLIENT_UNITS = discover_mesa_wayland_client_units()
MESA_WAYLAND_DROPIN_BODY = (
    b'[Service]\n'
    b'Environment=EGL_PLATFORM=wayland\n'
    b'Environment=LIBGL_ALWAYS_SOFTWARE=1\n'
    b'Environment=GALLIUM_DRIVER=softpipe\n'
    b'Environment=LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri\n'
    b'Environment=LD_LIBRARY_PATH=/tmp/nac-mesa-client\n'
    b'Environment=LD_PRELOAD=/tmp/nac/libNacWaylandEgl.so\n'
    b'Environment=QSG_RENDER_LOOP=basic\n'
    # Mesa 13 softpipe is single-threaded; llvmpipe honours LP_NUM_THREADS.
    # Pin 1 so a driver fallback cannot spawn one worker per guest vCPU in
    # every Qt client while TCG already multiplexes those vCPUs on the host.
    b'Environment=LP_NUM_THREADS=1\n'
)


def _build_guest_so(name: str, source: Path, zig: str) -> bytes:
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / name
        obj = Path(tmp) / (source.stem + '.o')
        subprocess.run([zig, 'cc', '-target', 'arm-linux.3.10.0-gnueabihf.2.18',
                        '-mcpu=cortex_a9', '-O2', '-fPIC', '-nostdlib',
                        '-fno-stack-protector', '-c', '-o', str(obj),
                        str(source)], check=True)
        # Avoid exporting Zig's compiler runtime into the preloaded process.
        subprocess.run([zig, 'ld.lld', '-m', 'armelf_linux_eabi', '-shared',
                        '--hash-style=both', '-soname', name,
                        '-o', str(out), str(obj)], check=True)
        return out.read_bytes()


def _zig_binary() -> str:
    candidates = (Path(os.environ.get('NAC_ASSETS', ROOT)), ROOT,
                  Path.home() / 'Documents/peugeot')
    return os.environ.get('NAC_GAL_ZIG') or next(
        (str(base / 'tools/zig/zig') for base in candidates
         if (base / 'tools/zig/zig').is_file()), 'zig')


def build_settings_path_guard() -> bytes:
    """Resolve dlsym and write from SettingsApp's existing libdl and libc."""
    return _build_guest_so('libNacSettingsPath.so',
                           SHIM_DIR / 'settings-path.c', _zig_binary())


def build_qscreen_probe() -> bytes:
    """Diagnostic preload: log QGuiApplication::screens() and QScreen ptrs."""
    return _build_guest_so(
        'libNacQScreenProbe.so',
        ROOT / 'emulator-rt/guest-src/nac_qscreen_probe.c', _zig_binary())


def iter_all_members(data: bytes):
    """Yield the records of EVERY archive in a concatenated newc initramfs.

    Linux unpacks concatenated initramfs archives in order, and the packed
    stock image is `<firmware initramfs><nac-full overlay>`. stock_full_boot's
    cpio_parse() stops on the first bytes that are not a newc header (the block
    padding between the archives), so a single-archive read only ever sees the
    firmware half and can never find an `nac-full/...` member (that is why
    earlier assembly summaries reported mask_src=overlay-source).
    """
    pos = 0
    while pos + 110 <= len(data):
        while pos < len(data) and data[pos:pos + 1] == b'\0':
            pos += 1
        if pos + 110 > len(data) or data[pos:pos + 6] != MAGIC:
            return
        for rec in cpio_parse(data, pos):
            yield rec
        pos = _archive_end(data, pos)


def _archive_end(data: bytes, start: int) -> int:
    """Offset just past the newc archive that starts at `start` (its trailer)."""
    pos = start
    while pos + 110 <= len(data):
        if data[pos:pos + 6] != MAGIC:
            return pos
        fields = [int(data[pos + 6 + i * 8:pos + 6 + (i + 1) * 8], 16)
                  for i in range(13)]
        namesize, size = fields[11], fields[6]
        name = data[pos + 110:pos + 110 + namesize - 1].decode('latin-1')
        body = pos + 110 + namesize
        body += (-body) % 4
        end = body + size
        end += (-end) % 4
        pos = end
        if name == TRAILER:
            return pos
    return pos


def extract_member(base: Path, name: str) -> bytes | None:
    """One member body from the (gzipped, concatenated) base initramfs."""
    data = gzip.decompress(base.read_bytes())
    for rec in iter_all_members(data):
        if rec['name'] == name:
            return rec['body']
    return None


def refreshed_script_members() -> list[tuple[str, bytes]]:
    """(member name, source bytes) for every guest script the overlay refreshes.

    stage.sh/prepare.sh/report.sh/stock-home.sh/wait-master-broker.sh plus every
    W2-W4 mock hook under `stock-overlay/scripts/mocks/` (a new mock hook is
    covered automatically). stage.sh names wait-master-broker.sh in the
    uifwkappprocess ExecStartPre, so a cached base image without the refreshed
    copy makes the unit fail with sh's exit 2 and the HMI never starts.
    A missing source is a hard error: packing a half-stale script silently is
    exactly the failure this list exists to prevent.
    """
    members = []
    for member, rel in REFRESHED_SCRIPTS:
        source = OVERLAY / rel
        if not source.is_file():
            raise SystemExit(f'refresh source missing: '
                             f'{source.relative_to(ROOT)}')
        members.append((member, source.read_bytes()))
    for member, rel in REFRESHED_ROOT_SCRIPTS:
        source = ROOT / rel
        if not source.is_file():
            raise SystemExit(f'refresh source missing: '
                             f'{source.relative_to(ROOT)}')
        members.append((member, source.read_bytes().replace(b'\r\n', b'\n')))
    mocks = sorted((OVERLAY / MOCK_DIR_SOURCE).glob('*.sh'))
    if not mocks:
        raise SystemExit('refresh source missing: '
                         f'{(OVERLAY / MOCK_DIR_SOURCE).relative_to(ROOT)}/*.sh')
    for source in mocks:
        members.append((f'{MOCK_DIR_MEMBER}/{source.name}', source.read_bytes()))
    return members


def filter_mask(text: str) -> tuple[str, list[str]]:
    """Drop exactly the wayland.service unit line; keep every other byte."""
    kept, removed = [], []
    for line in text.splitlines(keepends=True):
        if line.strip() == WAYLAND_UNIT:
            removed.append(line)
        else:
            kept.append(line)
    return ''.join(kept), removed


def load_mask_text(base: Path) -> tuple[str, str]:
    """Packed mask.list from the base image, else the overlay source copy."""
    packed = extract_member(base, MASK_MEMBER)
    if packed is not None:
        return packed.decode('utf-8', 'replace'), 'base'
    fallback = (OVERLAY / 'mask.list').read_text()
    return fallback, 'overlay-source'


def add_stock_ui_payload(builder: Builder, base: Path) -> None:
    """Supply the stock UI display payload when the cached initrd lacks it."""
    mesa_files = ('mesa/lib/libEGL.so.1', 'mesa/lib/libGLESv2.so.2',
                  'mesa/dri/swrast_dri.so')
    data_files = ('assets/readwrite-data.tar.gz',
                  'assets/ui-app-data-resource.tar.gz')
    required = {f'nac/{name}' for name in (*mesa_files, *data_files)}
    required.add('nac-full/with-display')
    packed = {entry['name'] for entry in iter_all_members(gzip.decompress(base.read_bytes()))
              if entry['body']}
    missing = required - packed
    guest = Path(os.environ.get('NAC_ASSETS') or ROOT) / 'emulator-rt/guest'
    # The generic data tars have no Pixel universe artwork. Bundled pixel-whd
    # also enables nac-hmi-assets.service via ConditionPathExists.
    artwork = [name for name in ('assets/pixel-ambiance', 'assets/pixel-whd')
               if (guest / name).is_dir()
               and not any(path.startswith(f'nac/{name}/') for path in packed)]
    # Keep the stock lane's DateTimeDisp fixture usable with a bare cache.
    # Only supply the script when its local seed library and RCT are available.
    clock_files = {'datetimedisp-seed.sh': 0o755,
                   'libNacPclSeed.so': 0o755,
                   'assets/rct-master-datetimedisp.itz': 0o644}
    clock_missing = [name for name in clock_files if f'nac/{name}' not in packed]
    if not all((guest / name).is_file() for name in clock_missing):
        clock_missing = []
    if not missing and not artwork and not clock_missing:
        print('NAC_STOCK_UI_PAYLOAD source=base')
        return

    needs_mesa = any(f'nac/{name}' in missing for name in mesa_files)
    host_files = mesa_files if needs_mesa else ()
    host_files += tuple(name for name in data_files if f'nac/{name}' in missing)
    absent = [str(guest / name) for name in host_files if not (guest / name).is_file()]
    if absent:
        print('NAC_STOCK_UI_PAYLOAD state=unavailable missing=' + ','.join(absent),
              file=sys.stderr)
        return

    if needs_mesa:
        builder.add_parents('nac/mesa/lib')
        for directory in ('lib', 'dri'):
            builder.add_tree(guest / 'mesa' / directory, f'nac/mesa/{directory}')
    for name in data_files:
        if f'nac/{name}' in missing:
            builder.add_file(f'nac/{name}', (guest / name).read_bytes())
    for name in artwork:
        builder.add_parents(f'nac/{name}')
        builder.add_tree(guest / name, f'nac/{name}')
    for name in clock_missing:
        builder.add_file(f'nac/{name}', (guest / name).read_bytes(), clock_files[name])
    if 'nac-full/with-display' in missing:
        builder.add_file('nac-full/with-display', b'1\n')
    print('NAC_STOCK_UI_PAYLOAD source=overlay')


GAL_ENV_KEYS = (
    'NAC_ASSETS', 'NAC_GAL_ROOTFS', 'NAC_GAL_ZIG',
    'NAC_NATIVE_VUC_SYNC', 'NAC_VUC_LATE_HOME',
    'NAC_VUC_HOME_TRIGGER_PATH',
    'NAC_STOCK_GAL_LAYER_ALPHA', 'NAC_WAYLAND_SERVER_TRACE',
    'NAC_STOCK_GAL2D_WITNESS', 'NAC_GAL2D_WITNESS', 'NAC_GAL2D_STATS',
    'NAC_GAL2D_BATCH', 'NAC_GAL2D_LAYER_TRACE',
    'NAC_STOCK_HMI_STAGGER_SECS', 'NAC_STOCK_HMI_QUEUE_SECS',
    'NAC_STOCK_HMI_PRESTART_SECS', 'NAC_STOCK_HMI_PROBE_TRIES',
    'NAC_STOCK_HMI_APPS', 'NAC_STOCK_SETTINGS_START',
    'NAC_STOCK_NSM_ADVANCE', 'NAC_STOCK_HOME_RETRY',
    'NAC_STOCK_HOME_CALL', 'NAC_STOCK_HOME_SKIP',
    'NAC_STOCK_GAL_FILTER_DAMAGE', 'NAC_STOCK_GAL_TRACE',
    'NAC_STOCK_HOME_BUS', 'NAC_STOCK_VUC_WATCH',
    'NAC_STOCK_HOME_TRACE', 'NAC_HOME_TRACE_CAROUSEL_ROUND_TRIPS',
    'NAC_STOCK_DISPMGR_TRACE', 'NAC_STOCK_REPORT_TRACE',
    'NAC_STOCK_RADIO_MOCK', 'NAC_WLEGL_TRACE',
)


def input_material(mode: str, base: Path, libgal: Path | None,
                   diag: bool, wayland_egl: Path | None,
                   gal2d_map: Path | None, stock_ui: bool,
                   env=None) -> list[str]:
    """Exact input material for the GAL overlay cache key.

    Every file the packer reads (code, stock-overlay tree, base archive,
    compiled helpers, stock UI asset trees) is content-hashed and every env
    knob the packer consults is recorded, so an input or knob change always
    produces a fresh archive with zero stale-cache risk.
    """
    env = os.environ if env is None else env
    material = [
        f'mode={mode}',
        f'diag={1 if diag else 0}',
        f'stock_ui={1 if stock_ui else 0}',
    ]
    if env.get('NAC_GLES_BRIDGE') == '1':
        if mode != 'shim' or not libgal or not wayland_egl:
            raise SystemExit('NAC_GLES_BRIDGE requires GAL and Wayland shims')
        material.append('gles=' + overlay_cache.fingerprint_file(
            Path(libgal).with_name('libNacGlesBridge.so')))
    for key in GAL_ENV_KEYS:
        if key == 'NAC_VUC_HOME_TRIGGER_PATH':
            # Only its presence is consulted (the path is per-launch/tmp);
            # hashing the random path itself would miss on every boot.
            material.append('env NAC_VUC_HOME_TRIGGER_PATH=' +
                            ('set' if env.get(key) else 'unset'))
        else:
            material.append(f'env {key}={env.get(key, "<unset>")}')
    for label, path in (
        ('build_gal_shim_overlay.py', Path(__file__)),
        ('stock_full_boot.py', ROOT / 'tools/stock_full_boot.py'),
        ('native_vuc_whd.py', ROOT / 'tools/native_vuc_whd.py'),
        ('firmware_assets.py', ROOT / 'tools/firmware_assets.py'),
    ):
        material.append(f'code {label}=' + overlay_cache.fingerprint_file(path))
    material.append('overlay_tree=' +
                    overlay_cache.tree_fingerprint(OVERLAY))
    material.append('carplay_harness=' +
                    overlay_cache.tree_fingerprint(
                        ROOT / 'tools/carplay-wireless-harness'))
    material.append('base=' + overlay_cache.fingerprint_file(base))
    for label, path in (('libgal', libgal), ('wayland_egl', wayland_egl),
                        ('gal2d_map', gal2d_map)):
        if path is None:
            material.append(f'{label}=none')
        else:
            material.append(f'{label}=' + overlay_cache.fingerprint_file(
                path, required=False))
    if libgal is not None:
        for name in ('libNacHomeCall.so', 'nac-home-bus', 'nac-vuc-watch'):
            helper = Path(libgal).with_name(name)
            material.append(f'helper {name}=' + overlay_cache.fingerprint_file(
                helper, required=False))
    for rel in ('emulator-rt/guest-src/nac_egl_swap_trace.c',
                'emulator-rt/guest-src/nac_qscreen_probe.c'):
        material.append(f'src {rel}=' + overlay_cache.fingerprint_file(
            ROOT / rel, required=False))
    if stock_ui:
        guest = Path(env.get('NAC_ASSETS') or ROOT) / 'emulator-rt/guest'
        for rel in ('mesa/lib', 'mesa/dri',
                    'assets/pixel-ambiance', 'assets/pixel-whd'):
            material.append(f'guest_tree {rel}=' +
                            overlay_cache.tree_fingerprint(guest / rel))
        for rel in ('assets/readwrite-data.tar.gz',
                    'assets/ui-app-data-resource.tar.gz',
                    'datetimedisp-seed.sh', 'libNacPclSeed.so',
                    'libNacAfwInit.so', 'libNacX11Grab.so', 'libEmpty.so',
                    'assets/rct-master-datetimedisp.itz'):
            material.append(f'guest_file {rel}=' +
                            overlay_cache.fingerprint_file(
                                guest / rel, required=False))
    if env.get('NAC_NATIVE_VUC_SYNC') == '1':
        vuc_root = Path(env.get('NAC_ASSETS', str(ROOT)))
        archive = vuc_root / (
            'firmware/w4-44.07.33.32/extract/SWL/'
            '001315031692686757/Firmware/AUTO/Universes/'
            'ui-pixel-hd.tar.gz')
        material.append('vuc_archive=' + overlay_cache.fingerprint_file(
            archive, required=False))
        bundled = Path(env.get('NAC_ASSETS') or ROOT) / 'emulator-rt/guest/assets'
        for rel in ('pixel-ambiance', 'pixel-whd'):
            material.append(f'vuc_bundled {rel}=' +
                            overlay_cache.tree_fingerprint(bundled / rel))
    material.append('mesa_units=' + ','.join(
        discover_mesa_wayland_client_units()))
    zig = _zig_binary()
    material.append('zig=' + (overlay_cache.tool_fingerprint(Path(zig))
                              if Path(zig).is_file()
                              else f'missing:{zig}'))
    material.append('codec=gzip-mtime0-default')
    return material


def build_overlay_cpio(mode: str, base: Path, libgal: Path | None,
                       out: Path, diag: bool = False,
                       wayland_egl: Path | None = None,
                       gal2d_map: Path | None = None,
                       stock_ui: bool = False) -> dict:
    out = Path(out)
    material = input_material(mode, base, libgal, diag, wayland_egl,
                              gal2d_map, stock_ui)
    cached = overlay_cache.fetch_existing(
        'gal-shim-overlay', material, {'artifact': {'dest': out}},
        quiet=False)
    if cached is not None:
        summary = dict(cached.get('extra') or {})
        summary['out'] = str(out)
        summary['bytes'] = cached['files']['artifact']['bytes']
        summary['cache'] = 'hit'
        summary['cache_key'] = cached['key']
        return summary
    builder = Builder()
    members: list[tuple[str, bytes, int]] = []

    marker = b'1\n'
    members.append(('nac-full/scripts/with-galcore-stub', marker, 0o644))
    members.append(('nac-full/scripts/galcore-stub.sh',
                    (SHIM_DIR / 'galcore-stub.sh').read_bytes(), 0o755))
    members.append(('nac-full/run/systemd/system/nac-galcore-stub.service',
                    (SHIM_DIR / 'nac-galcore-stub.service').read_bytes(), 0o644))
    members.append((STUB_DROPIN[0], STUB_DROPIN[1], 0o644))

    summary = {'mode': mode, 'mask_src': None, 'mask_removed': [],
               'members': [], 'libgal_sha256': None,
               'wayland_egl_sha256': None, 'gal2d_map_sha256': None,
               'refreshed': []}
    if mode == 'shim':
        if libgal is None or not libgal.is_file():
            raise SystemExit('shim mode requires --libgal pointing at the '
                             'built libGAL.so '
                             '(emulator-rt/guest-src/build_gal_soft2d.sh)')
        if stock_ui:
            add_stock_ui_payload(builder, base)
        # Override cached W5 staging (stage.sh/prepare.sh/report.sh) and the
        # cached W2-W4 mock hooks even on a previously built base, so a
        # source-only fix lands without a full prepare_rt.py rebuild. The mock
        # hooks are the ones nac-mock-*.service sources from the staged copy
        # (. /run/nac-full/mocks/40-nav-internet.sh).
        if os.environ.get('NAC_NATIVE_VUC_SYNC') == '1':
            from native_vuc_whd import carousel_members
            members.extend(carousel_members(os.environ.get('NAC_ASSETS', ROOT)))
            members.append(('nac-full/scripts/hmi-assets.sh',
                            (OVERLAY / 'hmi-assets.sh').read_bytes(), 0o755))
        for member, body in refreshed_script_members():
            members.append((member, body, 0o755))
            summary['refreshed'].append(member)
        members.append(('nac-full/run/systemd/system/nac-xvfb.service.d/zz-gal.conf',
                        b'[Unit]\nConditionPathExists=!/run/nac-full/with-gal-shim\n', 0o644))
        # Scope the 32-symbol software libGAL.so shim strictly to
        # wayland.service via LD_LIBRARY_PATH=/tmp/nac/gal-shim instead of
        # globally bind-mounting /usr/lib/libGAL.so (which breaks EGL/GLES
        # Wayland clients with status=127 due to 297 missing gco* symbols).
        wayland_dropin = (b'[Service]\n'
                          b'Environment=LD_LIBRARY_PATH=/tmp/nac/gal-shim\n')
        if os.environ.get('NAC_STOCK_GAL_LAYER_ALPHA') == '1':
            wayland_dropin += b'Environment=NAC_GAL_LAYER_ALPHA=1\n'
        # Protocol traffic can perturb timing. Keep it independent of the
        # GAL layer trace and confined to Winston, including software runs.
        console_trace = os.environ.get('NAC_WAYLAND_SERVER_TRACE') == '1'
        if console_trace:
            wayland_dropin += b'Environment=WAYLAND_DEBUG=server\n'
        if gal2d_map is not None:
            # Host-accelerated 2D blitter (tools/patches/qemu-11.1.4-nac-gal2d.patch,
            # MMIO 0x0204c000, MAGIC 0x4e414732). Its constructor maps that page
            # into THIS process and exports NAC_GAL2D_MMIO for the software
            # libGAL above, whose ABI forbids open/mmap/ioctl itself. Same
            # address space as libGAL (no exec hop, which would drop the
            # mapping); every failure path is silent, so an unpatched QEMU keeps
            # running the byte-identical software loop.
            if not gal2d_map.is_file():
                raise SystemExit(f'--gal2d-map missing: {gal2d_map}')
            body = gal2d_map.read_bytes()
            members.append(('nac-full/helpers/libNacGal2dMap.so', body, 0o755))
            summary['gal2d_map_sha256'] = hashlib.sha256(body).hexdigest()
            wayland_dropin += (b'Environment=LD_PRELOAD=/tmp/nac/libNacGal2dMap.so\n')
            # Host NAC_GAL2D_WITNESS=1 is the public witness flag; the older
            # NAC_STOCK_GAL2D_WITNESS name still opts in. Stats stay off
            # unless NAC_GAL2D_STATS=1, and either opt-in routes wayland
            # stderr to the console so the markers are capturable.
            witness = (os.environ.get('NAC_STOCK_GAL2D_WITNESS') == '1'
                       or os.environ.get('NAC_GAL2D_WITNESS') == '1')
            stats = os.environ.get('NAC_GAL2D_STATS') == '1'
            batch = os.environ.get('NAC_GAL2D_BATCH', '1') == '1'
            layer_trace = os.environ.get('NAC_GAL2D_LAYER_TRACE') == '1'
            if witness:
                wayland_dropin += b'Environment=NAC_GAL2D_WITNESS=1\n'
            if stats:
                wayland_dropin += b'Environment=NAC_GAL2D_STATS=1\n'
            if batch:
                wayland_dropin += b'Environment=NAC_GAL2D_BATCH=1\n'
            if layer_trace:
                wayland_dropin += b'Environment=NAC_GAL2D_LAYER_TRACE=1\n'
            if witness or stats or layer_trace:
                # Surface the otherwise-silent UIO/MAGIC probe on the console
                # so a missing window is attributable (open/mmap/magic).
                wayland_dropin += b'Environment=NAC_GAL2D_MAP_TRACE=1\n'
                console_trace = True
        if console_trace:
            wayland_dropin += b'StandardError=tty\nTTYPath=/dev/console\n'
        members.append((
            'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf',
            wayland_dropin, 0o644))
        # Pacing/readiness knobs for the stock app queue. broker.sh owns the
        # defaults (10 s readiness-bounded stagger, 45 s readiness deadline,
        # 30 s compositor barrier, 3 responsiveness probe attempts); an
        # explicit value is validated here and propagated so a slow host can
        # be tuned without rebuilding the guest script. Unset keeps the guest
        # default, so no value is duplicated.
        queue_knobs = {}
        for opt_var, low, high in (('NAC_STOCK_HMI_STAGGER_SECS', 0, 30),
                                   ('NAC_STOCK_HMI_QUEUE_SECS', 1, 300),
                                   ('NAC_STOCK_HMI_PRESTART_SECS', 0, 120),
                                   ('NAC_STOCK_HMI_PROBE_TRIES', 1, 6)):
            opt_val = os.environ.get(opt_var, '')
            if opt_val == '':
                continue
            if not opt_val.isdigit() or not low <= int(opt_val) <= high:
                raise SystemExit(
                    f'{opt_var} must be an integer {low}..{high} '
                    f'(got {opt_val!r})')
            queue_knobs[opt_var] = int(opt_val)
        # The oneshot deadline also covers ExecStartPost (stock-home.sh).
        # With the app queue or Settings prestart enabled, the compositor
        # barrier, readiness-bounded app starts (default 10 s upper bound per
        # gap) and the 45 s readiness poll follow the master/HMI waits and
        # status-line D-Bus probes. The 600 s budget stays a conservative upper
        # bound for a stalled TCG host and widens with the knobs above.
        hmi_apps = os.environ.get('NAC_STOCK_HMI_APPS', '0')
        settings_start = os.environ.get('NAC_STOCK_SETTINGS_START', '0')
        broker_timeout = (600 if hmi_apps in ('1', 'all') or
                          settings_start == '1' else 300)
        if hmi_apps in ('1', 'all'):
            needed = (300
                      + queue_knobs.get('NAC_STOCK_HMI_PRESTART_SECS', 30)
                      + 5 * queue_knobs.get('NAC_STOCK_HMI_STAGGER_SECS', 10)
                      + queue_knobs.get('NAC_STOCK_HMI_QUEUE_SECS', 45))
            broker_timeout = max(broker_timeout, needed)
        broker_dropin = (
            b'[Service]\n'
            b'Environment=NAC_FULLOS_BROKER_SECS=30\n'
            b'Environment=NAC_FULLOS_BROKER_MASTER_SECS=120\n'
            b'Environment=NAC_FULLOS_BROKER_HMI_SECS=120\n'
            + f'TimeoutStartSec={broker_timeout}s\n'.encode()
        )
        if os.environ.get('NAC_NATIVE_VUC_SYNC') == '1' and os.environ.get('NAC_VUC_LATE_HOME') == '1':
            if os.environ.get('NAC_STOCK_HOME_RETRY') == '1':
                raise SystemExit('NAC_VUC_LATE_HOME needs NAC_STOCK_HOME_RETRY=0')
            broker_dropin += b'Environment=NAC_VUC_LATE_HOME=1\n'
            # Complete key delivery before the report and the QMP baselines.
            members.append((
                'nac-full/run/systemd/system/nac-report.service.d/zz-vuc-home.conf',
                b'[Service]\nExecStartPre=-/usr/bin/timeout -t 125 -s KILL '
                b'/bin/sh /run/nac-full/stock-home.sh late\n', 0o644))
        elif (os.environ.get('NAC_NATIVE_VUC_SYNC') == '1' and
              os.environ.get('NAC_VUC_HOME_TRIGGER_PATH')):
            # Defer guest-side /dev/vuc_key writes and do not shadow ntw.ko's
            # real /dev/vuc_key char device with stage.sh's FIFO; hardware
            # ECSPI1 VUC delivers HOME on demand through ntw.ko.
            broker_dropin += b'Environment=NAC_VUC_LATE_HOME=1\n'
            members.append((
                'nac-full/run/systemd/system/nac-vuc-key.service.d/zz-ecspi-vuc.conf',
                b'[Unit]\nConditionPathExists=/dev/null/disabled-by-ecspi-vuc\n',
                0o644))
        for opt_var in ('NAC_STOCK_SETTINGS_START', 'NAC_STOCK_HMI_APPS',
                        'NAC_STOCK_NSM_ADVANCE', 'NAC_STOCK_HOME_RETRY',
                        'NAC_STOCK_HOME_CALL', 'NAC_STOCK_HOME_SKIP'):
            opt_val = os.environ.get(opt_var, '0')
            allowed = ('0', '1', 'all') if opt_var == 'NAC_STOCK_HMI_APPS' else ('0', '1')
            if opt_val not in allowed:
                raise SystemExit(f'{opt_var} must be {"/".join(allowed)} (got {opt_val!r})')
            if opt_val != '0':
                broker_dropin += f'Environment={opt_var}={opt_val}\n'.encode()
        for opt_var, opt_value in queue_knobs.items():
            broker_dropin += f'Environment={opt_var}={opt_value}\n'.encode()
        members.append((
            'nac-full/run/systemd/system/nac-broker.service.d/zz-gal-shim.conf',
            broker_dropin, 0o644))
        # NAC_GAL_FILTER_DAMAGE matrix (guest): unset/"1" = WINDOW (default
        # separate filter window), "strict" = window intersected with the
        # engine clip, "0" = legacy opt-out (damage ignored). Unset packs
        # no drop-in (the guest default is WINDOW); any set value,
        # including "0", is propagated explicitly so the opt-out survives.
        damage = os.environ.get('NAC_STOCK_GAL_FILTER_DAMAGE')
        if damage is not None and damage not in ('0', '1', 'strict'):
            raise SystemExit(
                f'NAC_STOCK_GAL_FILTER_DAMAGE must be 0, 1 or strict (got {damage!r})')
        if damage is not None:
            members.append((
                'nac-full/run/systemd/system/wayland.service.d/zz-gal-damage.conf',
                f'[Service]\nEnvironment=NAC_GAL_FILTER_DAMAGE={damage}\n'.encode(), 0o644))
        # glibc's "files" trace prints load bases even if Winston dies
        # before report.sh can sample maps. Keep serial traffic opt-in.
        if os.environ.get('NAC_STOCK_GAL_TRACE') == '1':
            members.append((
                'nac-full/run/systemd/system/wayland.service.d/zz-gal-trace.conf',
                b'[Service]\nEnvironment=LD_DEBUG=files\n'
                b'Environment=NAC_GAL_SOFT2D_TRACE=1\n'
                b'StandardError=tty\nTTYPath=/dev/console\n', 0o644))
        if os.environ.get('NAC_STOCK_HOME_CALL') == '1':
            helper = libgal.with_name('libNacHomeCall.so')
            body = helper.read_bytes() if helper.is_file() else b''
            digest = hashlib.sha256(body).hexdigest()
            # Exact ARM build of the reply-waiting, pipe-flushing constructor.
            if digest != '752ca7395ee0f9f9d7b62f7f341424989d8a31940f5f8a1025fc27498955b0a4':
                raise SystemExit('missing or unsupported libNacHomeCall.so')
            members.append(('nac-full/scripts/libNacHomeCall.so', body, 0o755))
            summary['home_call_sha256'] = digest
        if os.environ.get('NAC_STOCK_HOME_BUS') == '1':
            watch = libgal.with_name('nac-home-bus')
            if not watch.is_file():
                raise SystemExit('NAC_STOCK_HOME_BUS=1 requires nac-home-bus alongside libGAL')
            units = 'nac-full/run/systemd/system/'
            # Parallel to broker setup. Never make HOME wait for diagnostics.
            members.extend([
                ('nac-full/scripts/nac-home-bus', watch.read_bytes(), 0o755),
                (units + 'nac-full-os.target.d/zz-home-bus.conf',
                 b'[Unit]\nWants=nac-home-bus.service\n', 0o644),
                (units + 'nac-home-bus.service',
                 b'[Unit]\nDefaultDependencies=no\nAfter=dbus.service nac-prepare.service '
                 b'ovip-sys-hmi-uifwkmasterprocess.service\n'
                 b'[Service]\nType=simple\nStandardOutput=tty\nTTYPath=/dev/console\n'
                 b'Environment=DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket\n'
                 b'ExecStart=/usr/bin/timeout -t 185 -s KILL /run/nac-full/nac-home-bus\n',
                 0o644),
            ])
        if os.environ.get('NAC_STOCK_VUC_WATCH') == '1':
            # Keep the original shell's O_RDWR keeper across helper exit.
            # The child inherits fd 9, adding no FIFO open or read.
            watch = libgal.with_name('nac-vuc-watch')
            if not watch.is_file():
                raise SystemExit('NAC_STOCK_VUC_WATCH=1 requires nac-vuc-watch alongside libGAL')
            members.extend([
                ('nac-full/scripts/nac-vuc-watch', watch.read_bytes(), 0o755),
                ('nac-full/run/systemd/system/nac-vuc-key.service.d/zz-watch.conf',
                 b'[Service]\nStandardOutput=tty\nTTYPath=/dev/console\n'
                 b'ExecStart=\nExecStart=/bin/sh -c "exec 9<>/dev/vuc_key; '
                 b'/run/nac-full/nac-vuc-watch; while :; do /bin/sleep 3600; done"\n',
                 0o644),
            ])
        if os.environ.get('NAC_STOCK_HOME_RETRY') == '1':
            # Run alongside the report so waiting cannot defer its start.
            units = 'nac-full/run/systemd/system/'
            members.extend([
                (units + 'nac-full-os.target.d/zz-home-retry.conf',
                 b'[Unit]\nWants=nac-home-retry.service\n', 0o644),
                (units + 'nac-home-retry.service',
                 b'[Unit]\nDefaultDependencies=no\nAfter=nac-broker.service\n'
                 b'[Service]\nType=simple\nStandardOutput=tty\nTTYPath=/dev/console\n'
                 b'Environment=NAC_STOCK_HOME_RETRY=1\n'
                 b'ExecStart=/usr/bin/timeout -t 25 -s KILL /bin/sh /run/nac-full/stock-home.sh retry\n', 0o644),
            ])
        if os.environ.get('NAC_STOCK_HOME_TRACE') == '1':
            units = 'nac-full/run/systemd/system/'
            watch_command = b'ExecStart=/usr/bin/timeout -t 65 /bin/sh /run/nac-full/home-watch.sh\n'
            if os.environ.get('NAC_HOME_TRACE_CAROUSEL_ROUND_TRIPS') == '1':
                watch_command = (b'ExecStart=/usr/bin/timeout -t 600 /bin/sh '
                                 b'/run/nac-full/home-watch.sh carousel\n')
            members.extend([
                ('nac-full/scripts/home-watch.sh',
                 (SHIM_DIR / 'home-watch.sh').read_bytes(), 0o755),
                (units + 'nac-full-os.target.d/zz-home-watch.conf',
                 b'[Unit]\nWants=nac-home-watch.service\n', 0o644),
                (units + 'nac-home-watch.service',
                 b'[Unit]\nDefaultDependencies=no\nAfter=nac-report.service\n'
                 b'[Service]\nType=simple\nStandardOutput=tty\nTTYPath=/dev/console\n'
                 + watch_command, 0o644),
            ])
        if os.environ.get('NAC_STOCK_DISPMGR_TRACE') == '1':
            units = 'nac-full/run/systemd/system/'
            members.extend([
                ('nac-full/scripts/dispmgr-watch.sh',
                 (SHIM_DIR / 'dispmgr-watch.sh').read_bytes(), 0o755),
                (units + 'nac-full-os.target.d/zz-dispmgr-watch.conf',
                 b'[Unit]\nWants=nac-dispmgr-watch.service\n', 0o644),
                (units + 'nac-dispmgr-watch.service',
                 b'[Unit]\nDefaultDependencies=no\nAfter=nac-prepare.service\n'
                 b'[Service]\nType=simple\nStandardOutput=tty\nTTYPath=/dev/console\n'
                 b'ExecStart=/bin/sh /run/nac-full/dispmgr-watch.sh\n', 0o644),
            ])
        # Minimal reversible report-unit/timer observer: records WHY the
        # report has not started (ordering/broker/HMI status) while the
        # boot is still young. Opt-in, RAM-only, observation only.
        if os.environ.get('NAC_STOCK_REPORT_TRACE') == '1':
            units = 'nac-full/run/systemd/system/'
            members.extend([
                ('nac-full/scripts/report-watch.sh',
                 (SHIM_DIR / 'report-watch.sh').read_bytes(), 0o755),
                (units + 'nac-full-os.target.d/zz-report-watch.conf',
                 b'[Unit]\nWants=nac-report-watch.service\n', 0o644),
                (units + 'nac-report-watch.service',
                 b'[Unit]\nDefaultDependencies=no\nAfter=nac-prepare.service\n'
                 b'[Service]\nType=simple\nStandardOutput=tty\nTTYPath=/dev/console\n'
                 b'ExecStart=/bin/sh /run/nac-full/report-watch.sh\n', 0o644),
            ])
        lib_bytes = libgal.read_bytes()
        members.append(('nac-full/scripts/with-gal-shim', marker, 0o644))
        members.append(('nac-full/scripts/gal-bind.sh',
                        (SHIM_DIR / 'gal-bind.sh').read_bytes(), 0o755))
        members.append(('nac-full/run/systemd/system/nac-gal-bind.service',
                        (SHIM_DIR / 'nac-gal-bind.service').read_bytes(), 0o644))
        members.append((SHIM_DROPIN[0], SHIM_DROPIN[1], 0o644))
        members.append(('nac-full/helpers/libGAL.so', lib_bytes, 0o755))
        summary['libgal_sha256'] = hashlib.sha256(lib_bytes).hexdigest()
        if wayland_egl is not None:
            if not wayland_egl.is_file():
                raise SystemExit(f'--wayland-egl missing: {wayland_egl}')
            wlegl_bytes = wayland_egl.read_bytes()
            members.append(('nac-full/helpers/libNacWaylandEgl.so',
                            wlegl_bytes, 0o755))
            summary['wayland_egl_sha256'] = hashlib.sha256(
                wlegl_bytes).hexdigest()
        mesa_wayland_units = discover_mesa_wayland_client_units()
        # RadioApp is a shipped Wayland client, but it is not one of the six
        # carousel tiles. Pack its Mesa drop-in only on the opt-in radio-mock
        # lane so default non-mock boots stay byte-identical when discovery
        # cannot see the unit tree.
        radio_mock = os.environ.get('NAC_STOCK_RADIO_MOCK') == '1'
        if radio_mock and RADIO_APP_UNIT not in mesa_wayland_units:
            mesa_wayland_units = tuple(sorted((*mesa_wayland_units, RADIO_APP_UNIT)))
        members.append(('nac-full/helpers/libNacSettingsPath.so',
                        build_settings_path_guard(), 0o755))
        trace_swap = os.environ.get('NAC_WLEGL_TRACE') == '1'
        if trace_swap:
            name = 'libNacEglSwapTrace.so'
            probe = _build_guest_so(name, ROOT / 'emulator-rt/guest-src/nac_egl_swap_trace.c',
                                    _zig_binary())
            members.append(('nac-full/helpers/' + name, probe, 0o755))
        bridge = os.environ.get('NAC_GLES_BRIDGE') == '1'
        if bridge:
            name = 'libNacGlesBridge.so'
            members.append(('nac-full/helpers/' + name,
                            Path(libgal).with_name(name).read_bytes(), 0o755))
        for unit in mesa_wayland_units:
            body = MESA_WAYLAND_DROPIN_BODY
            if bridge:
                body = body.replace(b'LD_PRELOAD=', b'LD_PRELOAD=/tmp/nac/libNacGlesBridge.so:')
                body += b'Environment=NAC_GLES_BRIDGE=1\nEnvironment=NAC_GLES_PORT=49562\n'
            if trace_swap:
                body = body.replace(b'LD_PRELOAD=', b'LD_PRELOAD=/tmp/nac/libNacEglSwapTrace.so:')
                body += (b'Environment=NAC_WLEGL_TRACE=1\n'
                         b'Environment=EGL_LOG_LEVEL=debug\n'
                         b'StandardError=tty\nTTYPath=/dev/console\n')
            order_as_hmi_app = unit in HMI_APP_UNITS or (
                radio_mock and unit == RADIO_APP_UNIT)
            if order_as_hmi_app:
                # The early Settings start and stock D-Bus activation can
                # bypass the broker queue's compositor poll. Order the units
                # themselves, including activations started outside the queue.
                body = (b'[Unit]\n'
                        b'Wants=ovip-sys-hmi-uifwksurfacemanager.service\n'
                        b'After=wayland.service ovip-sys-hmi-uifwksurfacemanager.service\n'
                        + body)
            if unit == SETTINGS_UNIT:
                body = body.replace(b'libNacWaylandEgl.so\n',
                                    b'libNacWaylandEgl.so:/tmp/nac/libNacSettingsPath.so\n')
            members.append((
                f'nac-full/run/systemd/system/{unit}.d/zz-mesa-wayland.conf',
                body, 0o644))
        summary['mesa_wayland_client_units'] = list(mesa_wayland_units)
        mask_text, mask_src = load_mask_text(base)
        # Cached base archives can predate the emulator SWL mask.
        if 'swl-manager.service' not in mask_text.splitlines():
            mask_text += '\nswl-manager.service\n'
        filtered, removed = filter_mask(mask_text)
        if not removed:
            print(f'warning: packed mask.list has no {WAYLAND_UNIT} line; '
                  'the stock compositor unit is already unmasked', file=sys.stderr)
        members.append((MASK_MEMBER, filtered.encode(), 0o644))
        summary['mask_src'] = mask_src
        summary['mask_removed'] = [line.strip() for line in removed]
        if diag:
            members.append(('nac-full/helpers/libNacQScreenProbe.so',
                            build_qscreen_probe(), 0o755))
            for name, body in gal_diag_dropins():
                members.append((name, body, 0o644))
            summary['diag'] = 'gal-diag drop-ins packed (HMI/wayland stderr to console)'

    for name, data, mode_bits in members:
        builder.add_file(name, data, mode_bits)
        summary['members'].append(name)

    raw_payload = builder.finish()
    stored_summary = dict(summary)

    def write_archive(target):
        Path(target).write_bytes(gzip.compress(raw_payload, mtime=0))

    cache_result = overlay_cache.cached_files(
        'gal-shim-overlay', material,
        {'artifact': {'dest': out, 'producer': write_archive,
                      'mode': 0o644}},
        extra_fn=lambda: stored_summary)
    summary['out'] = str(out)
    summary['bytes'] = cache_result['files']['artifact']['bytes']
    summary['cache'] = cache_result.get('result')
    summary['cache_key'] = cache_result.get('key')
    return summary


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--mode', choices=('stub', 'shim'), required=True)
    ap.add_argument('--base', required=True, type=Path,
                    help='the packed stock overlay image (rt-stock-full.cpio.gz)')
    ap.add_argument('--libgal', type=Path,
                    help='built software libGAL.so (shim mode, required)')
    ap.add_argument('--wayland-egl', type=Path,
                    help='built libNacWaylandEgl.so (shim mode, optional)')
    ap.add_argument('--gal2d-map', type=Path,
                    help='built libNacGal2dMap.so, the nac-gal2d MMIO window '
                         'preload for wayland.service (shim mode, optional)')
    ap.add_argument('--out', required=True, type=Path,
                    help='output cpio.gz path')
    ap.add_argument('--diag', action='store_true',
                    help='pack the NAC_STOCK_GAL_DIAG HMI stderr->console '
                         'drop-in (shim mode only)')
    ap.add_argument('--stock-ui', action='store_true',
                    help='supply missing Mesa and shipped UI data for stock UI')
    ap.add_argument('--print-listing', action='store_true',
                    help='print the member list for --prepare-only runs')
    args = ap.parse_args(argv)

    if not args.base.is_file():
        raise SystemExit(f'base image missing: {args.base}')
    if args.diag and args.mode != 'shim':
        raise SystemExit('--diag requires --mode shim')

    summary = build_overlay_cpio(args.mode, args.base, args.libgal, args.out,
                                 diag=args.diag, wayland_egl=args.wayland_egl,
                                 gal2d_map=args.gal2d_map, stock_ui=args.stock_ui)
    line = (f'NAC_GAL_SHIM_CPIO mode={summary["mode"]} out={summary["out"]} '
            f'members={len(summary["members"])} '
            f'mask_src={summary["mask_src"]} '
            f'mask_removed={",".join(summary["mask_removed"]) or "none"} '
            f'bytes={summary["bytes"]}')
    if summary['libgal_sha256']:
        line += f' libgal_sha256={summary["libgal_sha256"]}'
    if summary['wayland_egl_sha256']:
        line += f' wayland_egl_sha256={summary["wayland_egl_sha256"]}'
    if summary['gal2d_map_sha256']:
        line += f' gal2d_map_sha256={summary["gal2d_map_sha256"]}'
    if summary.get('home_call_sha256'):
        line += f' home_call_sha256={summary["home_call_sha256"]}'
    if summary['refreshed']:
        line += f' refreshed={len(summary["refreshed"])}'
    print(line)
    if args.print_listing:
        for name in summary['members']:
            print(f'NAC_GAL_SHIM_MEMBER {name}')
        for name in summary['refreshed']:
            print(f'NAC_GAL_SHIM_REFRESHED {name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
