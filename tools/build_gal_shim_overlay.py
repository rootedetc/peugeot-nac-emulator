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

  NAC_STOCK_DISPMGR_TRACE=1 adds the passive dispmgr-watch observer;
  NAC_STOCK_REPORT_TRACE=1 adds the passive report-watch observer
  (report unit/timer/broker/HMI status — why the stock report has not
  started). Both observers are RAM-only, observation-only, and reversible
  by unsetting the flag (byte-identical default assembly).

The mask.list is extracted from the BASE image when the base carries it (the
authoritative packed copy, including the NAC_RT_DATETIME_DAEMON conditional);
otherwise it falls back to the stock-overlay source with an explicit
mask_src=overlay-source marker (a stale base — the lead should rebuild it).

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
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

from stock_full_boot import Builder, cpio_parse, OVERLAY  # noqa: E402

SHIM_DIR = OVERLAY / 'gal-shim'
MASK_MEMBER = 'nac-full/mask.list'
WAYLAND_UNIT = 'wayland.service'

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
GAL_DIAG_DROPIN = (
    'nac-full/run/systemd/system/'
    'ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-gal-diag.conf',
    b'# NAC_STOCK_GAL_DIAG=1 (opt-in, RAM-only): mirror the HMI unit stderr\n'
    b'# to the serial console so the first loader error under the software\n'
    b'# libGAL bind is captured; LD_DEBUG traces go to /tmp/nac files.\n'
    b'# Env/stdio only: no ExecStart/timeout/shipped-byte changes.\n'
    b'[Service]\n'
    b'Environment=LD_DEBUG=bindings\n'
    b'Environment=LD_DEBUG_OUTPUT=/tmp/nac/gal-diag-ld\n'
    b'Environment=QT_DEBUG_PLUGINS=1\n'
    b'StandardOutput=tty\n'
    b'StandardError=tty\n'
    b'TTYPath=/dev/console\n',
)


# Software EGL/GLES (Mesa 13.0.6 softpipe over wl_shm) drop-in for unmodified
# stock Qt5 Wayland/EGL HMI clients. Stock libEGL.so.1/libGAL.so fail on
# /dev/galcore (ENOTTY), causing clients to unregister their wl_surface in a
# tight loop without committing buffers to Winston. Mesa softpipe renders to
# wl_shm buffers which Winston's libwlxs-viv-output.so + nac_gal_soft2d.c blit
# to /dev/fb0. Env-only: no ExecStart, timeout, or shipped-byte changes.
MESA_WAYLAND_CLIENT_UNITS = (
    'ovip-sys-hmi-uifwkappprocess.service',
    'ovip-sys-hmi-systemapp.service',
    'ovip-sys-hmi-uifwkmasterprocess.service',
)
MESA_WAYLAND_DROPIN_BODY = (
    b'[Service]\n'
    b'Environment=EGL_PLATFORM=wayland\n'
    b'Environment=LIBGL_ALWAYS_SOFTWARE=1\n'
    b'Environment=GALLIUM_DRIVER=softpipe\n'
    b'Environment=LIBGL_DRIVERS_PATH=/tmp/nac/mesa/dri\n'
    b'Environment=LD_LIBRARY_PATH=/tmp/nac-mesa-client\n'
    b'Environment=LD_PRELOAD=/tmp/nac/libNacWaylandEgl.so\n'
    b'Environment=QSG_RENDER_LOOP=basic\n'
)


def extract_member(base: Path, name: str) -> bytes | None:
    """One member body from the (gzipped, concatenated) base initramfs."""
    data = gzip.decompress(base.read_bytes())
    for rec in cpio_parse(data):
        if rec['name'] == name:
            return rec['body']
    return None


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


def build_overlay_cpio(mode: str, base: Path, libgal: Path | None,
                       out: Path, diag: bool = False,
                       wayland_egl: Path | None = None) -> dict:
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
               'wayland_egl_sha256': None}
    if mode == 'shim':
        if libgal is None or not libgal.is_file():
            raise SystemExit('shim mode requires --libgal pointing at the '
                             'built libGAL.so '
                             '(emulator-rt/guest-src/build_gal_soft2d.sh)')
        # Override cached W5 staging even on a previously built display base.
        for script in ('stage.sh', 'prepare.sh', 'report.sh'):
            prefix = 'nac-full/' if script == 'stage.sh' else 'nac-full/scripts/'
            members.append((prefix + script, (OVERLAY / script).read_bytes(), 0o755))
        members.append(('nac-full/run/systemd/system/nac-xvfb.service.d/zz-gal.conf',
                        b'[Unit]\nConditionPathExists=!/run/nac-full/with-gal-shim\n', 0o644))
        # Scope the 32-symbol software libGAL.so shim strictly to
        # wayland.service via LD_LIBRARY_PATH=/tmp/nac/gal-shim instead of
        # globally bind-mounting /usr/lib/libGAL.so (which breaks EGL/GLES
        # Wayland clients with status=127 due to 297 missing gco* symbols).
        members.append((
            'nac-full/run/systemd/system/wayland.service.d/zz-gal-shim.conf',
            b'[Service]\nEnvironment=LD_LIBRARY_PATH=/tmp/nac/gal-shim\n', 0o644))
        # Bound nac-broker.service waits in shim mode so a slow/failed HMI
        # unit cannot hold nac-report.service (After=nac-broker.service) past
        # the 180s witness deadline (report_timeout).
        members.append((
            'nac-full/run/systemd/system/nac-broker.service.d/zz-gal-shim.conf',
            b'[Service]\n'
            b'Environment=NAC_FULLOS_BROKER_SECS=30\n'
            b'Environment=NAC_FULLOS_BROKER_MASTER_SECS=45\n'
            b'Environment=NAC_FULLOS_BROKER_HMI_SECS=45\n'
            b'TimeoutStartSec=120s\n', 0o644))
        # glibc's "files" trace prints load bases even if Winston dies
        # before report.sh can sample maps. Keep serial traffic opt-in.
        if os.environ.get('NAC_STOCK_GAL_TRACE') == '1':
            members.append((
                'nac-full/run/systemd/system/wayland.service.d/zz-gal-trace.conf',
                b'[Service]\nEnvironment=LD_DEBUG=files\n'
                b'Environment=NAC_GAL_SOFT2D_TRACE=1\n'
                b'StandardError=tty\nTTYPath=/dev/console\n', 0o644))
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
        for unit in MESA_WAYLAND_CLIENT_UNITS:
            members.append((
                f'nac-full/run/systemd/system/{unit}.d/zz-mesa-wayland.conf',
                MESA_WAYLAND_DROPIN_BODY, 0o644))
        mask_text, mask_src = load_mask_text(base)
        filtered, removed = filter_mask(mask_text)
        if not removed:
            print(f'warning: packed mask.list has no {WAYLAND_UNIT} line; '
                  'the stock compositor unit is already unmasked', file=sys.stderr)
        members.append((MASK_MEMBER, filtered.encode(), 0o644))
        summary['mask_src'] = mask_src
        summary['mask_removed'] = [line.strip() for line in removed]
        if diag:
            members.append((GAL_DIAG_DROPIN[0], GAL_DIAG_DROPIN[1], 0o644))
            summary['diag'] = 'gal-diag drop-in packed (HMI stderr to console)'

    for name, data, mode_bits in members:
        builder.add_file(name, data, mode_bits)
        summary['members'].append(name)

    payload = gzip.compress(builder.finish(), mtime=0)
    out.parent.mkdir(parents=True, exist_ok=True)
    staged = out.with_suffix(out.suffix + '.building')
    staged.write_bytes(payload)
    staged.replace(out)
    summary['out'] = str(out)
    summary['bytes'] = len(payload)
    return summary


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--mode', choices=('stub', 'shim'), required=True)
    ap.add_argument('--base', required=True, type=Path,
                    help='the packed stock overlay image (rt-stock-full.cpio.gz)')
    ap.add_argument('--libgal', type=Path,
                    help='built software libGAL.so (shim mode, required)')
    ap.add_argument('--wayland-egl', type=Path,
                    help='built libNacWaylandEgl.so (shim mode, optional)')
    ap.add_argument('--out', required=True, type=Path,
                    help='output cpio.gz path')
    ap.add_argument('--diag', action='store_true',
                    help='pack the NAC_STOCK_GAL_DIAG HMI stderr->console '
                         'drop-in (shim mode only)')
    ap.add_argument('--print-listing', action='store_true',
                    help='print the member list for --prepare-only runs')
    args = ap.parse_args()

    if not args.base.is_file():
        raise SystemExit(f'base image missing: {args.base}')
    if args.diag and args.mode != 'shim':
        raise SystemExit('--diag requires --mode shim')

    summary = build_overlay_cpio(args.mode, args.base, args.libgal, args.out,
                                 diag=args.diag, wayland_egl=args.wayland_egl)
    line = (f'NAC_GAL_SHIM_CPIO mode={summary["mode"]} out={summary["out"]} '
            f'members={len(summary["members"])} '
            f'mask_src={summary["mask_src"]} '
            f'mask_removed={",".join(summary["mask_removed"]) or "none"} '
            f'bytes={summary["bytes"]}')
    if summary['libgal_sha256']:
        line += f' libgal_sha256={summary["libgal_sha256"]}'
    if summary['wayland_egl_sha256']:
        line += f' wayland_egl_sha256={summary["wayland_egl_sha256"]}'
    print(line)
    if args.print_listing:
        for name in summary['members']:
            print(f'NAC_GAL_SHIM_MEMBER {name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
