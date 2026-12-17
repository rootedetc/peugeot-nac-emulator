#!/usr/bin/env python3
"""W5 entire-OS lane: boot the stock rootfs with stock systemd as PID 1.

This is the Level-B lane from notes/END-TO-END-GOAL-2026-11-24.md. It does NOT
use rt-start.sh / hmi-start.sh as the boot owner: the real systemd 204 from the
Wave-4 rootfs starts everything from stock units, and W5 only installs a
RAM-only /run/systemd/system overlay (units, drop-ins, masks) before the
firmware initramfs hand-off.

Two commands:

    python3 tools/stock_full_boot.py --inventory
        Static only (no QEMU): parse the stock unit tree and write the unit
        matrix (evidence/m5-units.{json,tsv}). Safe while another lane holds the
        emulator lock.

    python3 tools/stock_full_boot.py [--with-display] [--timeout 1800]
        Build emulator-rt/images/rt-stock-full.cpio.gz and boot it once under
        tools/qemu_gate.sh. Captures console.log, the NAC_FULLOS_* marker set,
        the failed-unit table and the D-Bus name owners in evidence/m5-<stamp>/.

The lane never writes the firmware tree: the SD rootfs is opened with
snapshot=on and the image builder only reads firmware/*. The guest overlay is
RAM-only (initramfs /run tmpfs) and disappears with the QEMU snapshot.

Exit status:
    0  FULL-OS WITNESS PASS       systemd running, multi-user, bus, NSM, master
    1  FULL-OS WITNESS PARTIAL    report reached, one required marker missing
    2  FULL-OS WITNESS FAIL       no report (boot/kernel/QEMU failure)
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import re
import shutil
import signal
import socket
import stat
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FW = ROOT / 'firmware/w4-44.07.33.32'
FW_INITRD = FW / 'emulator/images/earlyaudio-dynamic-emmc.cpio'
# The stock lane's board-headless.dtb has the FEC node disabled; the NACF
# stream and the W2-W4 mocks need the diagnostic board-rt.dtb (FEC on).
FW_DTB = FW / 'emulator/images/board-rt.dtb'
DIAG_IMAGE = ROOT / 'emulator-rt/images/rt.cpio.gz'
IMAGE = ROOT / 'emulator-rt/images/rt-stock-full.cpio.gz'
OVERLAY = ROOT / 'emulator-rt/guest/stock-overlay'
STARTUP_ORDER = OVERLAY / 'scripts/startup-order.list'
# Scripts that are always packed into /nac-full/scripts (stage.sh copies the
# directory to /run/nac-full). startup-order.list is data, not a shell script,
# but report.sh reads it from that runtime path.
PACKED_SCRIPTS = ('prepare.sh', 'report.sh', 'xvfb.sh', 'net.sh',
                  'crash-extract.sh', 'hmi-assets.sh', 'broker.sh',
                  'startup-order.list')
ROOTFS = FW / 'unpacked/rootfs-nand/ubifs-root'
EVIDENCE = ROOT / 'evidence'
GATE = ROOT / 'tools/qemu_gate.sh'

sys.path.insert(0, str(ROOT / 'tools'))
import carplay_profiles  # noqa: E402  (T-CARPLAY-7: shared profile table)
import carplay_s1_witness  # noqa: E402  (W-CARPLAY-S1: CPS1 sweep source)

TRAILER = b'TRAILER!!!'
MAGIC = b'070701'

# Required for PASS. HMI liveness is reported separately (the default image has
# no software GL payload; --with-display adds the diagnostic Mesa/Xvfb tree).
REQUIRED_NAMES = ('org.freedesktop.DBus', 'org.genivi.NodeStateManager', 'org.ovip.uifwk')
HMI_PATTERNS = ('HMIInternalApplication', 'HMISystemApplication')
ANSI = re.compile(r'\x1b\[[0-9;?]*[ -/]*[@-~]')
MARKER = re.compile(r'^(NAC_FULLOS_[A-Z0-9_]+)(?:\s+(.*))?$')


# --------------------------------------------------------------------- cpio
def cpio_record(name: str, data: bytes = b'', mode: int = 0o644, *,
                ino: int = 0, uid: int = 0, gid: int = 0, nlink: int = 1,
                mtime: int = 0, devmajor: int = 0, devminor: int = 0,
                rdevmajor: int = 0, rdevminor: int = 0) -> bytes:
    """One newc cpio member (header + name + 4-byte-aligned body)."""
    raw_name = (name.encode('latin-1') if isinstance(name, str) else name) + b'\0'
    fields = (ino & 0xFFFFFFFF, mode, uid, gid, nlink, mtime, len(data),
              devmajor, devminor, rdevmajor, rdevminor, len(raw_name), 0)
    header = MAGIC + b''.join(b'%08X' % value for value in fields)
    body = header + raw_name
    body += b'\0' * ((-len(body)) % 4)
    body += data
    body += b'\0' * ((-len(body)) % 4)
    return body


def cpio_parse(data: bytes, start: int = 0):
    """Yield dict records of a newc archive from start to its trailer."""
    pos = start
    while pos + 110 <= len(data):
        if data[pos:pos + 6] != MAGIC:
            return
        fields = [int(data[pos + 6 + i * 8:pos + 6 + (i + 1) * 8], 16)
                  for i in range(13)]
        namesize, size = fields[11], fields[6]
        name = data[pos + 110:pos + 110 + namesize - 1].decode('latin-1')
        body = pos + 110 + namesize
        body += (-body) % 4
        end = body + size
        end += (-end) % 4
        yield {'name': name, 'mode': fields[1], 'uid': fields[2], 'gid': fields[3],
               'nlink': fields[4], 'mtime': fields[5], 'size': size,
               'body': data[body:body + size]}
        pos = end
        if name == TRAILER:
            return


class Builder:
    def __init__(self):
        self.ino = 5000
        self.parts: list[bytes] = []
        self._dirs: set[str] = set()

    def next(self):
        self.ino += 1
        return self.ino

    def add_dir(self, name: str, mode: int = 0o755):
        name = name.rstrip('/') + '/'
        if name in self._dirs:
            return
        self._dirs.add(name)
        self.parts.append(cpio_record(name, mode=stat.S_IFDIR | mode,
                                      nlink=2, ino=self.next()))

    def add_parents(self, name: str):
        """Emit directory entries for every missing parent of name.

        The kernel's initramfs extractor does not mkdir -p: a file whose parent
        directory has no entry in the archive is dropped while unpacking (with a
        warning the console does not show). Every build-time drop-in added with
        add_file() over an existing unit tree was lost this way, which is how the
        stock lane ran the stock ExecStart for an entire night."""
        parts = name.split('/')[:-1]
        acc = ''
        for part in parts:
            acc = f'{acc}/{part}' if acc else part
            self.add_dir(acc)

    def add_file(self, name: str, data: bytes, mode: int = 0o644):
        self.add_parents(name)
        self.parts.append(cpio_record(name, data, mode=stat.S_IFREG | mode,
                                      ino=self.next()))

    def add_symlink(self, name: str, target: str):
        self.add_parents(name)
        self.parts.append(cpio_record(name, target.encode('latin-1'),
                                      mode=stat.S_IFLNK | 0o777, ino=self.next()))

    def add_tree(self, src: Path, dest: str, *, skip=()):
        """Recursive dump, parent dirs before children, symlinks preserved."""
        def walk(path: Path, name: str):
            self.add_dir(name)
            for entry in sorted(path.iterdir(), key=lambda p: p.name):
                if entry.name in skip:
                    continue
                child = f'{name}/{entry.name}'
                info = entry.lstat()
                if stat.S_ISLNK(info.st_mode):
                    self.add_symlink(child, os.readlink(entry))
                elif stat.S_ISDIR(info.st_mode):
                    walk(entry, child)
                elif stat.S_ISREG(info.st_mode):
                    self.add_file(child, entry.read_bytes(), info.st_mode & 0o777)
                else:
                    print(f'  skip special file {child}', file=sys.stderr)
        walk(src, dest)

    def finish(self) -> bytes:
        self.parts.append(cpio_record(TRAILER, mode=0, ino=self.next()))
        return b''.join(self.parts)


def add_diag_nac(builder: Builder):
    """Re-emit /nac/* from the diagnostic initramfs (only with --with-display)."""
    if not DIAG_IMAGE.is_file():
        raise SystemExit(f'{DIAG_IMAGE} is missing; run tools/prepare_rt.py first')
    diag = gzip.decompress(DIAG_IMAGE.read_bytes())
    count = 0
    for rec in cpio_parse(diag):
        name = rec['name']
        if name != 'nac' and not name.startswith('nac/'):
            continue
        if name == TRAILER:
            continue
        builder.parts.append(cpio_record(
            name, rec['body'],
            mode=rec['mode'],  # already carries the newc type bits
            ino=builder.next(), uid=rec['uid'], gid=rec['gid'],
            nlink=rec['nlink'], mtime=0))
        count += 1
    print(f'  + {count} diagnostic /nac records (Mesa/Xvfb/HMI payload)')


def carplay_env_lines(env) -> list[str]:
    """T-CARPLAY-7: validate NAC_CARPLAY_* from the host env and return the
    Environment= assignments to drop into nac-report.service. Empty when no
    profile is requested (default = stock behaviour, nothing preloaded)."""
    resolved = carplay_profiles.resolve_profile(env)
    for err in resolved['errors']:
        print(f'carplay: {err}', file=sys.stderr)
    if resolved['errors']:
        raise SystemExit('refusing to build the image with an invalid '
                         'NAC_CARPLAY_* value (fail-safe to stock instead: '
                         'unset the variable)')
    return [f'{k}={v}' for k, v in resolved['env'].items()]


def carplay_settle_line(env) -> list[str]:
    """Bounded wait budget for the shim's APPLIED marker inside the guest.

    report.sh polls for the marker (the shipped AL only calls
    setClientProperties after the HMI adaptor initialises) and defaults to
    150 s; this lets a host run widen or shorten that window. Validated here
    so a typo fails the build instead of silently bounding the run.
    """
    settle = env.get('NAC_FULLOS_CARPLAY_SETTLE')
    if not settle:
        return []
    if not settle.isdigit() or not 1 <= int(settle) <= 900:
        raise SystemExit('NAC_FULLOS_CARPLAY_SETTLE must be an integer 1..900 '
                         f'(got {settle!r})')
    return [f'NAC_FULLOS_CARPLAY_SETTLE={int(settle)}']


def carplay_unit_text(text: str, lines: list[str]) -> str:
    """Insert Environment= assignments into OUR OWN nac-report.service unit.

    The drop-in `nac-report.service.d/zz-nac-carplay.conf` is the tidy way to
    carry the profile, but it was never proven inside this guest: the first
    dry-run (evidence/carplay-profile-2026-11-28/full-run1) reached the CarPlay
    block with the shim staged and no profile applied, i.e. the guard's env half
    was empty. The unit file itself unambiguously loads (it is what runs), so
    the profile is also baked in here — still our own overlay file, never a
    shipped byte."""
    block = ''.join(f'Environment={line}\n' for line in lines)
    marker = '[Service]\n'
    if marker not in text:
        raise SystemExit('nac-report.service has no [Service] section')
    return text.replace(marker, marker + block, 1)


def patched_xvfb() -> bytes:
    """Copy the payload Xvfb and point its compiled-in XKB bin dir at /tmp/xbi.

    Xvfb's XkbBinDirectory is /usr/bin (string at offset 1102612 in the Debian
    build). /usr is read-only in this lane and has no xkbcomp; a same-length
    replacement /tmp/xbi lets xvfb.sh supply xkbcomp from the payload without
    writing the stock rootfs.
    """
    source = ROOT / 'emulator-rt/guest/mesa/bin/Xvfb'
    data = bytearray(source.read_bytes())
    offset = data.find(b'/usr/bin\0')
    if offset < 0:
        raise SystemExit('Xvfb: /usr/bin XKB marker not found; refusing to patch')
    data[offset:offset + len(b'/usr/bin')] = b'/tmp/xbi'
    return bytes(data)


def mock_env_lines(env) -> list[str]:
    """Opt-in Environment= lines for nac-mock-vehicle.service.

    The mock is a long-lived service with a fixed Environment= list, so a
    NAC_MOCK_* variable in the host shell never reaches it. Forward ONLY the
    clock-payload and B3 push-vs-pull knobs, with a strict grammar, so a typo
    fails the build instead of silently running the default mock (no firmware
    byte changes: this is our own overlay unit).
    """
    lines = []
    on = env.get('NAC_MOCK_BSI_CLOCK')
    if on is not None:
        if on not in ('0', '1'):
            raise SystemExit(f'NAC_MOCK_BSI_CLOCK must be 0 or 1 (got {on!r})')
        lines.append(f'NAC_MOCK_BSI_CLOCK={on}')
    ids = env.get('NAC_MOCK_BSI_CLOCK_IDS')
    if ids is not None:
        if not re.fullmatch(r'[0-9]{1,4}(,[0-9]{1,4}){0,15}', ids):
            raise SystemExit('NAC_MOCK_BSI_CLOCK_IDS must be comma-separated '
                             f'ids (got {ids!r})')
        lines.append(f'NAC_MOCK_BSI_CLOCK_IDS={ids}')
    # B3 push-vs-pull probe. The knobs ride the unit's own Environment= line
    # (spelled out here or the service never sees them), and the helper reads
    # the NAC_RT_MOCK_VERBOSE name that its existing code expects but the unit
    # never carried. Same strict grammar as the clock knobs: a typo fails the
    # build instead of silently running the plain mock.
    flags = (('NAC_MOCK_VEHICLE_LOG_SENDS', 'NAC_MOCK_VEHICLE_LOG_SENDS'),
             ('NAC_MOCK_VEHICLE_GETS', 'NAC_MOCK_VEHICLE_GETS'),
             ('NAC_MOCK_VEHICLE_OBSERVE', 'NAC_MOCK_VEHICLE_OBSERVE'),
             ('NAC_RT_MOCK_VERBOSE', 'NAC_MOCK_VEHICLE_VERBOSE'))
    for key, name in flags:
        flag = env.get(key)
        if flag is None:
            continue
        if flag not in ('0', '1'):
            raise SystemExit(f'{key} must be 0 or 1 (got {flag!r})')
        lines.append(f'{name}={flag}')
    echo = env.get('NAC_MOCK_VEHICLE_ECHO')
    if echo is not None:
        # id=value or id=next, comma separated (the helper parses the same).
        if not re.fullmatch(r'[0-9]{1,4}=(next|[0-9]{1,3})(,[0-9]{1,4}=(next|[0-9]{1,3})){0,7}',
                            echo):
            raise SystemExit('NAC_MOCK_VEHICLE_ECHO must be id=value[,id=value] '
                             f'(got {echo!r})')
        lines.append(f'NAC_MOCK_VEHICLE_ECHO={echo}')
    every = env.get('NAC_MOCK_VEHICLE_ECHO_EVERY_MS')
    if every is not None:
        if not re.fullmatch(r'[0-9]{1,6}', every):
            raise SystemExit(f'NAC_MOCK_VEHICLE_ECHO_EVERY_MS must be an integer (got {every!r})')
        lines.append(f'NAC_MOCK_VEHICLE_ECHO_EVERY_MS={every}')
    # Steady-state sensor overrides (id=value or id=byte.byte.byte). The mock
    # helper already parses this; without forwarding the unit never sees it.
    # Used by the status-line lane to set the real CarInfo time-format sensor
    # (id 734=1 -> 12h) instead of editing the mock's 24h default.
    signals = env.get('NAC_MOCK_VEHICLE_SIGNALS')
    if signals is not None:
        if not re.fullmatch(
                r'[0-9]{1,4}=[0-9]{1,3}(\.[0-9]{1,3})*'
                r'(,[0-9]{1,4}=[0-9]{1,3}(\.[0-9]{1,3})*){0,15}',
                signals):
            raise SystemExit('NAC_MOCK_VEHICLE_SIGNALS must be '
                             'id=value[,id=value] (got '
                             f'{signals!r})')
        lines.append(f'NAC_MOCK_VEHICLE_SIGNALS={signals}')
    # B3 post-subscribe DateTimeStatus transitions (nac_mock_vehicle.c). Same
    # strict grammar: the mock service's Environment= list never sees a host
    # knob unless it is spelled out here.
    pulse_keys = ('NAC_MOCK_CLOCK_STATUS_PULSE_EVERY_MS',
                  'NAC_MOCK_CLOCK_STATUS_PULSE_MS',
                  'NAC_MOCK_CLOCK_STATUS_PULSE_MAX',
                  'NAC_MOCK_CLOCK_STATUS_PULSE_FIRST_MS',
                  'NAC_MOCK_CLOCK_STATUS_PULSE_ID')
    for key in pulse_keys:
        value = env.get(key)
        if value is None:
            continue
        if not re.fullmatch(r'[0-9]{1,9}', value):
            raise SystemExit(f'{key} must be a non-negative integer (got {value!r})')
        lines.append(f'{key}={value}')
    return lines


def mock_unit_text(text: str, lines: list[str]) -> str:
    """Insert Environment= lines into our own nac-mock-vehicle.service copy."""
    if not lines:
        return text
    marker = '[Service]\n'
    if marker not in text:
        raise SystemExit('nac-mock-vehicle.service has no [Service] section')
    block = ''.join(f'Environment={line}\n' for line in lines)
    return text.replace(marker, marker + block, 1)


def datetimedisp_marker(env):
    """Opt-in marker for the B3 DateTimeDisp PCL fixture unit.

    The unit is always part of the overlay tree but is condition-gated on
    /run/nac-full/with-datetimedisp; only a build with NAC_RT_DATETIME_DISP=1
    emits that marker (and the unit additionally needs the diagnostic
    /tmp/nac/datetimedisp-seed.sh payload).  Unset/0 keeps the default unit
    set inert, exactly like the other opt-in stock-lane fixtures.
    """
    flag = env.get('NAC_RT_DATETIME_DISP')
    if flag is None or flag == '':
        return None
    if flag not in ('0', '1'):
        raise SystemExit(f'NAC_RT_DATETIME_DISP must be 0 or 1 (got {flag!r})')
    return b'1\n' if flag == '1' else None


def cps1_sweep_armed(env: dict = None) -> bool:
    """The opt-in W-CARPLAY-S1 sweep switch (NAC_FULLOS_CPS1_SWEEP=1)."""
    env = os.environ if env is None else env
    return env.get('NAC_FULLOS_CPS1_SWEEP') == '1'


def add_cps1_sweep(builder: Builder, env: dict = None):
    """Pack the read-only CPS1 sweep into the RAM-only overlay (opt-in).

    The stock lane has no guest command channel (systemd owns the console;
    QEMU stdin is DEVNULL), so the sweep is delivered at build time like every
    other opt-in guest block in this lane: the sweep script from
    tools/carplay_s1_witness.py (SWEEP_SCRIPT, /proc + dbus-send + systemctl
    reads only) plus the /run/nac-full/with-cps1 marker that report.sh's gate
    checks. Nothing outside /tmp and /run tmpfs is written in the guest and
    the default image (knob unset) stays byte-identical.
    """
    if not cps1_sweep_armed(env):
        return
    builder.add_file('nac-full/scripts/cps1-sweep.sh',
                     carplay_s1_witness.SWEEP_SCRIPT.encode(), 0o755)
    builder.add_file('nac-full/scripts/with-cps1', b'1\n', 0o644)
    print('  + CPS1 CarPlay ownership sweep (opt-in, read-only)')


# The shipped CarPlay service unit (notes/re/carplay-emulator-plan-2026-12-10
# section 2). Absent from the stock lane's staged unit tree (the S1 sweep read
# CPS1_UNIT=unknown); the opt-in below restores it from our own overlay copy.
CARPLAY_UNIT = 'ovip-sys-conn-carplayapplication.service'
# Opt-in CarPlay S3 DIPO PCL fixture (notes/re/carplay-s3-next-2026-12-12.md):
# the shipped app gates HMIAdaptor::startDBusServer() on the PCL key
# ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000 in its own namespace
# (ovip-sys-conn-carplay, decomp/libCarPlayAL.c:42113); the fixture seeds 01
# through the real persistence client before the unit starts.
CARPLAY_DIPO_UNIT = 'nac-carplay-dipo.service'
CARPLAY_DIPO_MARKER = 'nac-full/scripts/with-carplay-dipo'
CARPLAY_DIPO_KEY = 'ERG_OVIP_DZR_BTEL_DIPO_ON_OFF_000'
CARPLAY_DIPO_APP = 'ovip-sys-conn-carplay'
CARPLAY_UNIT_TARGET_DROPIN = \
    'nac-full/run/systemd/system/nac-full-os.target.d/zz-carplay-unit.conf'


def carplay_unit_armed(env: dict = None) -> bool:
    """The opt-in stock CarPlay service-unit switch (NAC_FULLOS_CARPLAY_UNIT).

    Strictly 0/1: unset, empty and '0' mean off (byte-identical default
    image); '1' arms the unit; anything else is a build failure, not a
    silently ignored typo.
    """
    env = os.environ if env is None else env
    value = env.get('NAC_FULLOS_CARPLAY_UNIT')
    if value in (None, '', '0'):
        return False
    if value != '1':
        raise SystemExit(f'NAC_FULLOS_CARPLAY_UNIT must be 0 or 1 '
                         f'(got {value!r})')
    return True


def overlay_unit_excludes(env: dict = None) -> set:
    """Overlay-tree units left out of the packed image unless opted in.

    The opt-in units live in the overlay tree but must not change the default
    image: nac-app-watch.service (NAC_FULLOS_APP_WATCH) and the CarPlay
    service unit (NAC_FULLOS_CARPLAY_UNIT) are excluded from the tree walk
    unless their knob is set.
    """
    env = os.environ if env is None else env
    excludes = {'nac-app-watch.service'}
    if env.get('NAC_FULLOS_APP_WATCH') == '1':
        excludes.discard('nac-app-watch.service')
    if not carplay_unit_armed(env):
        excludes.add(CARPLAY_UNIT)
    return excludes


def add_carplay_unit(builder: Builder, env: dict = None):
    """Pack the CarPlay service unit into the RAM-only overlay (opt-in).

    W-CARPLAY-S1 (plan section 3.1 step S1): make systemd itself start the
    shipped CarPlayApplication service unit in the stock lane. The unit file
    lives in the overlay tree (carplay_unit_armed decides whether build_image
    excludes it); this function adds the nac-full-os.target drop-in that
    Wants= it, and guarantees the unmask: stage.sh applies mask.list AFTER
    the overlay copy, so a mask entry would silently win over the unit file
    — refuse the build instead of shipping a masked "included" unit. No
    shipped byte is touched; the knob off keeps the image byte-identical.
    """
    env = os.environ if env is None else env
    s3 = env.get('NAC_FULLOS_CARPLAY_S3') == '1'
    if not carplay_unit_armed(env):
        if s3:
            raise SystemExit('CarPlay S3 requires NAC_FULLOS_CARPLAY_UNIT=1')
        return
    if CARPLAY_UNIT in mask_list():
        raise SystemExit(f'{CARPLAY_UNIT} is in the mask list; a mask would '
                         'win over the packed unit file. Remove the mask '
                         'entry or do not set NAC_FULLOS_CARPLAY_UNIT=1.')
    unit = OVERLAY / 'run/systemd/system' / CARPLAY_UNIT
    if not unit.is_file():
        raise SystemExit(f'{unit} is missing (the opt-in CarPlay unit copy)')
    if s3:
        # Match the shipped unit's Qt search roots for ServiceManager::loadAdaptor.
        s3_conf = (
            b'[Service]\nEnvironment=QT_DEBUG_PLUGINS=1\n'
            b'Environment=QML2_IMPORT_PATH=/usr/lib/qt5/qml/Wave1\n'
            b'Environment=QT_PLUGIN_PATH=/usr/lib/ovip/AppFwk/Core:'
            b'/usr/lib/ovip/AppFwk/Domains:/usr/lib/ovip/UIFramework:'
            b'/usr/lib/ovip/AppFwk/Domains/HLS\n'
        )
        if env.get('NAC_FULLOS_CARPLAY_S3_TRACE') == '1':
            spy = ROOT / 'emulator-rt/guest/libNacCarPlayInitSpy.so'
            if not spy.is_file():
                raise SystemExit(
                    f'{spy} is missing; run '
                    'sh emulator-rt/guest-src/build_carplay_init_spy.sh')
            builder.add_file('nac-full/helpers/libNacCarPlayInitSpy.so',
                             spy.read_bytes(), 0o755)
            s3_conf += (b'Environment=LD_PRELOAD='
                        b'/run/nac-full/helpers/libNacCarPlayInitSpy.so\n')
        builder.add_file(
            f'nac-full/run/systemd/system/{CARPLAY_UNIT}.d/zz-s3.conf',
            s3_conf, 0o644)
        builder.add_file('nac-full/scripts/carplay-s3.sh',
                         (OVERLAY / 'carplay-s3.sh').read_bytes(), 0o755)
    builder.add_file(CARPLAY_UNIT_TARGET_DROPIN,
                     b'[Unit]\nWants=' + CARPLAY_UNIT.encode() + b'\n', 0o644)
    print(f'  + {CARPLAY_UNIT} (opt-in, RAM-only overlay, '
          'nac-full-os.target Wants=)')


def carplay_dipo_armed(env: dict = None) -> bool:
    """The opt-in CarPlay S3 DIPO seed switch (NAC_FULLOS_CARPLAY_DIPO).

    Strictly 0/1 like NAC_FULLOS_CARPLAY_UNIT: unset, empty and '0' mean off
    (byte-identical default image); '1' arms the fixture; anything else is a
    build failure, not a silently ignored typo.
    """
    env = os.environ if env is None else env
    value = env.get('NAC_FULLOS_CARPLAY_DIPO')
    if value in (None, '', '0'):
        return False
    if value != '1':
        raise SystemExit(f'NAC_FULLOS_CARPLAY_DIPO must be 0 or 1 '
                         f'(got {value!r})')
    return True


def add_carplay_dipo(builder: Builder, env: dict = None,
                     with_display: bool = False):
    """Pack the CarPlay DIPO seed marker into the RAM-only overlay (opt-in).

    Seed both the VARIANTS capability and the DIPO switch through PCL
    before CarPlay starts. Refresh the script and RCT from this checkout.
    The diagnostic initramfs supplies libNacPclSeed.so (--with-display).
    No shipped byte is touched; knob off keeps the image byte-identical.
    """
    if not carplay_dipo_armed(env):
        return
    if not carplay_unit_armed(env):
        raise SystemExit('CarPlay DIPO seed requires '
                         'NAC_FULLOS_CARPLAY_UNIT=1 (there is no '
                         'CarPlayApplication to seed for otherwise)')
    if not with_display:
        raise SystemExit('CarPlay DIPO seed requires --with-display '
                         '(the diagnostic /nac payload carries the seeder, '
                         'the RCT asset and the seed script)')
    for path in (ROOT / 'emulator-rt/guest/carplay-dipo-seed.sh',
                 ROOT / 'emulator-rt/guest/assets/'
                 'rct-factory-carplay-dipo.itz'):
        if not path.is_file():
            raise SystemExit(f'{path} is missing (the DIPO seed payload)')
        # Override stale copies from the cached diagnostic initramfs.
        name = path.relative_to(ROOT / 'emulator-rt/guest')
        builder.add_file(f'nac/{name}', path.read_bytes(),
                         0o755 if path.suffix == '.sh' else 0o644)
    builder.add_file(CARPLAY_DIPO_MARKER, b'1\n', 0o644)
    print(f'  + {CARPLAY_DIPO_UNIT} (opt-in, {CARPLAY_DIPO_KEY}=01 '
          'through the real PCL client, RAM-only overlay)')


def build_image(with_display: bool, stream_port: int = 5555) -> Path:
    """firmware initramfs + /nac (optional) + /nac-full/* + /init last."""
    if not FW_INITRD.is_file():
        raise SystemExit(f'{FW_INITRD} is missing')
    original = FW_INITRD.read_bytes()
    if b'TRAILER!!!' not in original:
        raise SystemExit('firmware initramfs has no TRAILER!!!')

    builder = Builder()
    builder.add_dir('nac-full')
    if with_display:
        add_diag_nac(builder)
        builder.add_file('nac-full/with-display', b'1\n', 0o644)
    datetimedisp = datetimedisp_marker(os.environ)
    if datetimedisp:
        # /nac-full/scripts is copied to /run/nac-full by stage.sh; the unit's
        # ConditionPathExists then enables the opt-in PCL seed.  The seed
        # script + RCT asset themselves come from the diagnostic /nac payload
        # (present only with --with-display), which the unit also checks.
        builder.add_file('nac-full/scripts/with-datetimedisp',
                         datetimedisp, 0o644)
        print('  + B3 DateTimeDisp PCL fixture marker')
    add_carplay_dipo(builder, os.environ, with_display=with_display)
    add_cps1_sweep(builder)

    # Guest scripts and unit tree. The opt-in app-watch diagnostic
    # (NAC_FULLOS_APP_WATCH=1) adds its unit + script; it is excluded from the
    # default image so the stock lane's observable unit set is unchanged. The
    # opt-in CarPlay service unit (NAC_FULLOS_CARPLAY_UNIT=1) is excluded the
    # same way: its file lives in the overlay tree but is packed only when the
    # knob is on.
    app_watch = os.environ.get('NAC_FULLOS_APP_WATCH') == '1'
    exclude = overlay_unit_excludes(os.environ)
    add_carplay_unit(builder)
    # The mock service carries its own fixed Environment= list, so host shell
    # values never reach it. Skip it in the tree walk and re-add it with the
    # opt-in clock-frame knobs (mock_env_lines) when they are requested.
    mock_lines = mock_env_lines(os.environ)
    if mock_lines:
        exclude.add('nac-mock-vehicle.service')
    builder.add_tree(OVERLAY / 'run', 'nac-full/run', skip=exclude)
    if mock_lines:
        mock_unit = OVERLAY / 'run/systemd/system/nac-mock-vehicle.service'
        builder.add_file(
            'nac-full/run/systemd/system/nac-mock-vehicle.service',
            mock_unit_text(mock_unit.read_text(), mock_lines).encode(), 0o644)
        print('mock env: ' + ', '.join(mock_lines))
    builder.add_tree(OVERLAY / 'scripts', 'nac-full/scripts')
    builder.add_tree(OVERLAY / 'helpers', 'nac-full/helpers')
    builder.add_file('nac-full/helpers/Xvfb', patched_xvfb(), 0o755)
    scripts = list(PACKED_SCRIPTS)
    if app_watch:
        scripts.append('app-watch.sh')
    for script in scripts:
        mode = 0o644 if script.endswith('.list') else 0o755
        # Startup data lives under stock-overlay/scripts/ (packed by add_tree
        # above); the executable helpers live at the overlay root. Resolve both
        # so startup-order.list is not read from a non-existent root path.
        source = OVERLAY / 'scripts' / script
        if not source.is_file():
            source = OVERLAY / script
        builder.add_file(f'nac-full/scripts/{script}',
                         source.read_bytes(), mode)
    builder.add_file('nac-full/stage.sh', (OVERLAY / 'stage.sh').read_bytes(), 0o755)
    builder.add_file('nac-full/README.md', (OVERLAY / 'README.md').read_bytes(), 0o644)
    carplay_harness = os.environ.get('NAC_FULLOS_CARPLAY_HARNESS') == '1'
    builder.add_file('nac-full/mask.list', mask_text(), 0o644)

    # Wireless-CarPlay protocol harness (opt-in, RAM-only). Adds the harness
    # guest script, a oneshot unit that runs it after the emulated network is
    # up, and the nac-full-os.target drop-in that wants it. Nothing is added to
    # the default image: without NAC_FULLOS_CARPLAY_HARNESS=1 the stock lane's
    # unit set and boot are byte-identical to before.
    if carplay_harness:
        harness = ROOT / 'tools/carplay-wireless-harness'
        for name in ('guest-setup.sh', 'carplay-wireless-harness.service', 'airplay.conf'):
            if not (harness / name).is_file():
                raise SystemExit(f'{harness / name} is missing')
        builder.add_file(
            'nac-full/scripts/carplay-wireless-harness.sh',
            (harness / 'guest-setup.sh').read_bytes().replace(b'\r\n', b'\n'), 0o755)
        builder.add_file('nac-full/airplay.conf',
                         (harness / 'airplay.conf').read_bytes(), 0o644)
        # AF_PACKET mDNS capture helper: the NAC rootfs has no tcpdump and no
        # python, so the guest-side wire evidence comes from this small ARM
        # binary (source: emulator-rt/guest-src/cwh_capture.c). Refusing here is
        # better than a silent "no capture" in the run.
        capture = ROOT / 'emulator-rt/guest/cwh_capture'
        if not capture.is_file():
            raise SystemExit(f'{capture} is missing; run '
                             'sh emulator-rt/guest-src/build_cwh_capture.sh')
        builder.add_file('nac-full/helpers/cwh_capture', capture.read_bytes(), 0o755)
        builder.add_file(
            'nac-full/run/systemd/system/carplay-wireless-harness.service',
            (harness / 'carplay-wireless-harness.service').read_bytes()
            .replace(b'\r\n', b'\n'), 0o644)
        builder.add_file(
            'nac-full/run/systemd/system/nac-full-os.target.d/zz-carplay-harness.conf',
            b'[Unit]\nWants=carplay-wireless-harness.service\n', 0o644)

    # The HMI ExecStart variant is selected at build time (same file name).
    variant = 'hmi-app-xvfb.conf' if with_display else 'hmi-app-offscreen.conf'
    variant_text = (OVERLAY / 'variants' / variant).read_text()
    if with_display:
        # Keep two concurrent lanes (or a viewer) off the same guest stream
        # port. The default is still 5555, the documented stable-lane value.
        variant_text = variant_text.replace('NAC_RT_STREAM=10.0.2.2:5555',
                                            f'NAC_RT_STREAM=10.0.2.2:{stream_port}')
    if with_display and os.environ.get('NAC_RT_STATUSBAR_SHARED_LAYOUT') == '1':
        variant_text += '\nEnvironment=NAC_RT_STATUSBAR_SHARED_LAYOUT=1\n'
    if with_display and os.environ.get('NAC_RT_SIDEBAR_FRAMES') == '1':
        variant_text += '\nEnvironment=NAC_RT_SIDEBAR_FRAMES=1\n'
    if with_display and os.environ.get('NAC_RT_ITEM_TREE') == '1':
        variant_text += '\nEnvironment=NAC_RT_ITEM_TREE=1\n'
    if with_display and os.environ.get('NAC_RT_TIMEGROUP_PROBE') == '1':
        variant_text += '\nEnvironment=NAC_RT_TIMEGROUP_PROBE=1\n'
    if with_display and os.environ.get('NAC_RT_TEMPGROUP_PROBE') == '1':
        variant_text += '\nEnvironment=NAC_RT_TEMPGROUP_PROBE=1\n'
    if with_display and os.environ.get('NAC_RT_ITEM_TEXT') == '1':
        variant_text += '\nEnvironment=NAC_RT_ITEM_TEXT=1\n'
    if with_display and os.environ.get('NAC_RT_MOCK_VERBOSE') == '1':
        # The vehicle mock reads this inside the guest (console channel), so it
        # has to be part of the HMI unit environment, not only the host shell.
        variant_text += '\nEnvironment=NAC_RT_MOCK_VERBOSE=1\n'
    if with_display and os.environ.get('NAC_RT_HMI_MAPS') == '1':
        # One maps table per HMI process start, on the serial channel: the only
        # way to tie a crash pc/lr (or a NAC_RT_GROUP pointer) to a module, since
        # the stock crash report has no maps member and ASLR moves the bases.
        variant_text += '\nEnvironment=NAC_HMI_MAPS=1\n'
    if with_display and os.environ.get('NAC_RT_GRAB_STATUSLINE') == '1':
        # The bridge reads this inside the HMI process.  The host env does not
        # cross into the guest, so bake it into the stock HMI unit variant
        # (same switch the diagnostic lane uses; the grab is a safe event-loop
        # read of the real stock status-bar widgets, never a drawn frame).
        variant_text += '\nEnvironment=NAC_RT_GRAB_STATUSLINE=1\n'
    if os.environ.get('NAC_FULLOS_QUIET') == '1':
        # The variant defaults NAC_RT_DBUS_TRACE=1, which floods the serial
        # console and slows TCG boots badly on loaded hosts. Later
        # Environment= lines win, so append the override.
        variant_text += '\nEnvironment=NAC_RT_DBUS_TRACE=0\n'
    builder.add_file(
        'nac-full/run/systemd/system/ovip-sys-hmi-uifwkappprocess.service.d/zz-nac-qemu.conf',
        variant_text.encode(), 0o644)
    if os.environ.get('NAC_RT_AFW_NATIVE') == '1':
        # Startup variant A baseline on the stock unit owner: the diagnostic
        # lane starts ApplicationFwkCore from hmi-start.sh with the fixed AFW
        # shim; the stock lane starts the same shipped binary from systemd.
        # This opt-in drop-in runs that same binary with the same preload and
        # NAC_AFW_INIT contract (default 8-extension list). Our own overlay
        # file only; no shipped byte is touched.
        builder.add_file(
            'nac-full/run/systemd/system/'
            'ovip-core-ssw-application-framework.service.d/zz-nac-afw-native.conf',
            b'[Service]\nEnvironment=NAC_AFW_INIT=1\n'
            b'Environment=LD_PRELOAD=/tmp/nac/libNacAfwInit.so\n', 0o644)
        print('  + AFW-native ApplicationFwkCore preload')

    # T-CARPLAY-7: CarPlay display profiles (opt-in). The NAC_CARPLAY_* vars
    # are forwarded into nac-report.service's environment so report.sh can
    # preload libNacCarPlayProfile.so into the SHIPPED CarPlayApplication it
    # observes. Validated here so a typo fails the build, not the guest.
    carplay = carplay_env_lines(os.environ)
    if carplay:
        # Only meaningful when a profile is requested, so it is not packed
        # into the stock image.
        carplay.extend(carplay_settle_line(os.environ))
        builder.add_file(
            'nac-full/run/systemd/system/nac-report.service.d/zz-nac-carplay.conf',
            ('[Service]\n' + ''.join(f'Environment={line}\n' for line in carplay)).encode(),
            0o644)
        # Stage the runtime shim into /tmp/nac (via nac-full/helpers, which
        # stage.sh copies in both display and no-display lanes). Only packed
        # when a profile is requested: the default image stays byte-identical.
        shim = ROOT / 'emulator-rt/guest/libNacCarPlayProfile.so'
        if not shim.is_file():
            raise SystemExit(f'{shim} is missing; run tools/prepare_rt.py first')
        builder.add_file('nac-full/helpers/libNacCarPlayProfile.so',
                         shim.read_bytes(), 0o755)
        # Second channel for the same env, in the unit file we own. The
        # drop-in alone did not reach report.sh in the first dry-run.
        unit = OVERLAY / 'run/systemd/system/nac-report.service'
        builder.add_file('nac-full/run/systemd/system/nac-report.service',
                         carplay_unit_text(unit.read_text(), carplay).encode(),
                         0o644)

    # /init must be the LAST record so it owns the kernel's first-process path.
    builder.add_file('init', (OVERLAY / 'init').read_bytes(), 0o755)
    overlay = builder.finish()

    padded = original + b'\0' * ((-len(original)) % 4)
    packed = gzip.compress(padded + overlay, mtime=0)
    staged = IMAGE.with_suffix('.building')
    IMAGE.parent.mkdir(parents=True, exist_ok=True)
    staged.write_bytes(packed)
    staged.replace(IMAGE)
    digest = hashlib.sha256(IMAGE.read_bytes()).hexdigest()[:16]
    print(f'image: {IMAGE} ({len(packed):,} bytes, sha256 {digest}…) '
          f'display={int(with_display)}')
    return IMAGE


# ----------------------------------------------------------------- inventory
def parse_unit_text(text: str) -> dict:
    """Small [Unit]/[Service]/[Install] reader for stock systemd 204 units."""
    section = None
    data: dict[str, list[str]] = {}
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith(('#', ';')):
            continue
        if line.startswith('[') and line.endswith(']'):
            section = line[1:-1]
            continue
        if '=' not in line:
            continue
        key, value = line.split('=', 1)
        data.setdefault(f'{section}.{key.strip()}', []).append(value.strip())
    return data


def parse_unit(path: Path) -> dict:
    return parse_unit_text(path.read_text(errors='replace'))


def _merge_unit_data(*parts: dict) -> dict:
    merged: dict[str, list[str]] = {}
    for data in parts:
        for key, values in data.items():
            merged.setdefault(key, []).extend(values)
    return merged


def _unit_file(name: str) -> Path | None:
    """The unit file W5 actually stages (overlay first, then stock)."""
    overlay = OVERLAY / 'run/systemd/system' / name
    if overlay.is_file():
        return overlay
    stock = ROOTFS / 'etc/systemd/system' / name
    return stock if stock.is_file() else None


def effective_unit_data(name: str, extra_text: str | None = None) -> dict:
    """Merge a unit with every .d/*.conf drop-in, as systemd does.

    Used by the offline ordering-contract check. Unit files are only read;
    the RAM-only staging order matches stage.sh (stock tree first, overlay
    drop-ins last). This check only asks whether an edge is expressed, so the
    merge order itself does not matter.
    """
    parts = []
    base = _unit_file(name)
    if base is not None:
        parts.append(parse_unit(base))
    for tree in (ROOTFS / 'etc/systemd/system', OVERLAY / 'run/systemd/system'):
        drop_dir = tree / f'{name}.d'
        if drop_dir.is_dir():
            for conf in sorted(drop_dir.glob('*.conf')):
                if not conf.is_file():
                    continue
                parts.append(parse_unit(conf))
    if extra_text:
        parts.append(parse_unit_text(extra_text))
    return _merge_unit_data(*parts)


def read_startup_order(path: Path = STARTUP_ORDER) -> list[tuple[str, str, str, str]]:
    """Parse startup-order.list into (earlier, later, lane, reason) edges."""
    entries: list[tuple[str, str, str, str]] = []
    for number, raw in enumerate(path.read_text().splitlines(), 1):
        line = raw.split('#', 1)[0].strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 3:
            raise SystemExit(f'{path.name}:{number}: expected "<earlier> <later> <lane> [reason]"')
        earlier, later, lane = parts[0], parts[1], parts[2]
        if lane not in ('both', 'display'):
            raise SystemExit(f'{path.name}:{number}: lane must be both|display, got {lane!r}')
        reason = ' '.join(parts[3:]) or 'startup-order'
        entries.append((earlier, later, lane, reason))
    if not entries:
        raise SystemExit(f'{path}: no ordering edges')
    return entries


def _dep_set(data: dict, key: str) -> set[str]:
    deps: set[str] = set()
    for value in data.get(key, []):
        deps.update(value.split())
    return deps


def startup_order_missing() -> list[dict]:
    """Edges from startup-order.list not expressed by the overlay.

    Both directions are checked because systemd accepts either
    ``After=<earlier>`` on the later unit or ``Before=<later>`` on the earlier
    unit. The HMI app unit is generated from variants/*.conf at build time, so
    both variants contribute their [Unit] dependencies here.
    """
    variants = '\n'.join(p.read_text() for p in sorted((OVERLAY / 'variants').glob('hmi-app-*.conf')))
    app_name = 'ovip-sys-hmi-uifwkappprocess.service'
    missing = []
    for earlier, later, lane, reason in read_startup_order():
        later_data = effective_unit_data(later)
        earlier_data = effective_unit_data(earlier)
        if later == app_name:
            later_data = _merge_unit_data(later_data, parse_unit_text(variants))
        after = _dep_set(later_data, 'Unit.After')
        before = _dep_set(earlier_data, 'Unit.Before')
        if earlier in after or later in before:
            continue
        missing.append({'earlier': earlier, 'later': later,
                        'lane': lane, 'reason': reason})
    return missing


def first(data: dict, key: str, default: str = '') -> str:
    values = data.get(key)
    return values[0] if values else default


def exec_path(data: dict) -> str:
    value = first(data, 'Service.ExecStart')
    if not value or value.startswith('-'):
        value = value[1:] if value.startswith('-') else value
    if not value:
        return ''
    token = value.split()[0]
    return token if token.startswith('/') else ''


def mask_text() -> bytes:
    """mask.list exactly as packed into the image.

    NAC_RT_DATETIME_DAEMON=0 adds the stock clock daemon to the mask set. In this
    lane its CarInfo SetTime round-trip feeds back into another client's clock
    write, so systemd logs "Time has been changed" thousands of times on the
    115200 console and starves the HMI start. The mock vehicle sets a valid clock
    once at boot, and CarInfo keeps serving it. hmi-start.sh reads the same knob
    for the diagnostic lane, which starts the daemon itself."""
    text = (OVERLAY / 'mask.list').read_text()
    if os.environ.get('NAC_RT_DATETIME_DAEMON') == '0':
        text = text.rstrip('\n') + (
            '\n\n# ---- clock feedback loop (NAC_RT_DATETIME_DAEMON=0) ---------------\n'
            '# CarInfo SetTime round-trips while another client writes the clock\n'
            '# back; each jump makes systemd log "Time has been changed" and the\n'
            '# flood starves the HMI start. Masked for the bounded B4 capture only.\n'
            'date-and-time.service\n')
    if os.environ.get('NAC_FULLOS_CARPLAY_HARNESS') == '1':
        # /lib/systemd/system resolves to /etc/systemd/system in the image.
        # Avoid replacing the only unit definition with a mask in that lane.
        text = ''.join(line for line in text.splitlines(keepends=True)
                       if line.split('#', 1)[0].strip() != 'mdnsd.service')
    return text.encode()


def mask_list() -> list[str]:
    names = []
    for line in (OVERLAY / 'mask.list').read_text().splitlines():
        name = line.split('#', 1)[0].strip()
        if name:
            names.append(name)
    return names


def pulled_by(target: str, units: dict[str, list[str]], masked: set[str]) -> set[str]:
    """Tiny Wants/Requires closure over the stock unit files.

    Masked units are treated as not loadable, exactly as systemd does: a masked
    unit is not started and its own Requires=/Wants= are not traversed.
    """
    seen: set[str] = set()

    def visit(name: str):
        if name in seen:
            return
        if name in masked and name != target:
            return
        seen.add(name)
        data = units.get(name, {})
        deps = data.get('Unit.Wants', []) + data.get('Unit.Requires', [])
        for dep in deps:
            for token in dep.split():
                if token in units:
                    visit(token)
    visit(target)
    # Also honour .wants/.requires symlink dirs in the stock tree.
    for wants in (ROOTFS / 'etc/systemd/system').glob('*.target.wants/*'):
        target_name = wants.parent.name[:-len('.wants')]
        if target_name in seen and wants.name in units:
            seen.add(wants.name)
    return seen


def inventory() -> dict:
    unit_dir = ROOTFS / 'etc/systemd/system'
    units: dict[str, dict] = {}
    for path in sorted(unit_dir.glob('*')):
        if not path.is_file() or path.suffix not in ('.service', '.target', '.timer',
                                                     '.socket', '.mount', '.path',
                                                     '.automount'):
            continue
        units[path.name] = parse_unit(path)

    # .wants/.requires edges are symlinks; fold their names into the dependent
    # target so the closure sees them even before systemd runs.
    for edge in unit_dir.glob('*.wants/*'):
        target = edge.parent.name[:-len('.wants')]
        if target in units and edge.name in units:
            units[target].setdefault('Unit.Wants', []).append(edge.name)
    for edge in unit_dir.glob('*.requires/*'):
        target = edge.parent.name[:-len('.requires')]
        if target in units and edge.name in units:
            units[target].setdefault('Unit.Requires', []).append(edge.name)

    multiuser = pulled_by('multi-user.target', units, set(mask_list()))
    w5_target = parse_unit(OVERLAY / 'run/systemd/system/nac-full-os.target')
    w5_lines = []
    for value in w5_target.get('Unit.Wants', []):
        w5_lines.extend(value.split())
    w5_started = set(w5_lines) | {'multi-user.target', 'nac-full-os.target'}

    masks = set(mask_list())
    hardware_tokens = {
        '/dev/galcore': 'Vivante GPU device (absent)',
        '/dev/fb0': 'framebuffer device (absent)',
        '/dev/persist': 'NAND persistence partition (absent)',
        '/dev/mmcblk': 'eMMC/SD block device (only the SD image exists)',
        '/dev/ubi': 'UBI NAND device (absent)',
        '/dev/gyro': 'IMU (absent)',
        'modprobe': 'kernel module (hardware)',
        'wayland-viv-compositor': 'Vivante wayland compositor (absent)',
        'winston': 'Vivante wayland compositor (absent)',
        'hciattach': 'Bluetooth HCI (absent)',
        'wpa_supplicant': 'Wi-Fi (absent)',
    }
    rows = []
    for name, data in sorted(units.items()):
        text = '\n'.join(v for values in data.values() for v in values)
        binary = exec_path(data)
        host_path = ROOTFS / binary.lstrip('/') if binary else None
        has_exec = bool(binary)
        present = (not has_exec) or os.path.lexists(host_path)
        if binary in ('/bin/sh', '/bin/false'):
            present = True
        reasons = [why for token, why in hardware_tokens.items() if token in text]
        if name in ('ovip-sys-hmi-uifwkmasterprocess.service',
                    'ovip-sys-hmi-uifwkappprocess.service',
                    'ovip-sys-hmi-systemapp.service'):
            reasons = []  # W5 overrides the platform; still stock binary
        rows.append({
            'unit': name,
            'description': first(data, 'Unit.Description'),
            'type': first(data, 'Service.Type', first(data, 'Unit.Type', '')),
            'exec': binary,
            'exec_present': present,
            'has_exec': has_exec,
            'masked': name in masks,
            'in_multi_user_closure': name in multiuser,
            'w5_started': name in w5_started,
            'hardware_reasons': reasons,
            'watchdog': first(data, 'Service.WatchdogSec'),
        })

    summary = {
        'units': len(rows),
        'in_multi_user_closure': sum(1 for r in rows if r['in_multi_user_closure']),
        'w5_started': sum(1 for r in rows if r['w5_started']),
        'masked': sum(1 for r in rows if r['masked']),
        'missing_exec': sorted(r['unit'] for r in rows
                               if r['has_exec'] and not r['exec_present']),
        'hardware_masked': sorted(r['unit'] for r in rows
                                  if r['masked'] and r['hardware_reasons']),
        'rows': rows,
    }
    return summary


def static_check() -> int:
    """Host-only validation of the W5 overlay and image (no QEMU)."""
    failures: list[str] = []
    warnings: list[str] = []
    unit_dir = OVERLAY / 'run/systemd/system'
    stock_dir = ROOTFS / 'etc/systemd/system'
    unit_names = {p.name for p in unit_dir.iterdir() if p.is_file()}
    stock_names = {p.name for p in stock_dir.iterdir()} if stock_dir.is_dir() else set()
    unit_ext = ('.service', '.target', '.timer', '.socket', '.mount', '.path', '.automount')

    def fail(message: str):
        failures.append(message)

    # 1. Unit files parse and have the section their type needs.
    for path in sorted(unit_dir.iterdir()):
        if path.is_dir() or not path.name.endswith(unit_ext):
            continue
        data = parse_unit(path)
        if path.suffix == '.service' and 'Service.ExecStart' not in data:
            fail(f'{path.name}: service has no ExecStart')
        if path.suffix == '.target' and 'Unit.Description' not in data:
            fail(f'{path.name}: target has no Description')
        for key in ('Unit.Wants', 'Unit.Requires', 'Unit.After', 'Unit.Before'):
            for value in data.get(key, []):
                for token in value.split():
                    if token.endswith(unit_ext) and token not in unit_names and token not in stock_names:
                        warnings.append(f'{path.name}: {key} references unknown unit {token}')

    # 2. Drop-ins belong to a known unit and are lexicographically after the
    #    stock drop-ins we intend to override.
    for path in sorted(unit_dir.rglob('*.conf')):
        unit = path.parent.name[:-len('.d')]
        if unit not in unit_names and unit not in stock_names:
            fail(f'{path.relative_to(unit_dir)}: drop-in for unknown unit {unit}')
        if path.name.startswith('50-') and (stock_dir / path.parent.name).is_dir():
            warnings.append(f'{path.relative_to(unit_dir)}: 50- sorts before stock drop-ins; use 90-')

    # 3. Wants/requires symlinks point at a real target unit.
    for link in sorted(unit_dir.rglob('*')):
        if not link.is_symlink():
            continue
        target = os.readlink(link)
        if '.wants/' in str(link) or '.requires/' in str(link):
            name = os.path.basename(target)
            if name not in unit_names and name not in stock_names:
                fail(f'{link.relative_to(unit_dir)}: wants/requires {name} is unknown')

    # 4. Masks name stock units (or stock templates).
    for name in mask_list():
        if name not in stock_names:
            fail(f'mask.list: {name} is not a stock unit')

    # 5. Initramfs scripts must not use the missing `[` applet or math.
    for name in ('init', 'stage.sh'):
        text = (OVERLAY / name).read_text()
        code = '\n'.join(line for line in text.splitlines()
                         if not line.lstrip().startswith('#'))
        for pattern, why in ((r'(?<!busybox )\[\s', '`[` is not an initramfs applet'),
                             (r'\$\(\(', 'initramfs ash is built without math')):
            if re.search(pattern, code):
                fail(f'{name}: {why}')

    # 6. Shell parse every guest script.
    shells = [sh for sh in ('/bin/sh', '/bin/dash', '/bin/bash') if Path(sh).exists()]
    for path in sorted(OVERLAY.rglob('*.sh')) + [OVERLAY / 'init']:
        for shell in shells:
            run = subprocess.run([shell, '-n', str(path)], capture_output=True, text=True)
            if run.returncode != 0:
                fail(f'{path.relative_to(OVERLAY)}: {shell} -n: {run.stderr.strip()[:160]}')
                break

    # 6b. Every startup-order edge must be expressed by the overlay unit files
    #     (After= on the later unit or Before= on the earlier one). This is the
    #     offline half of report.sh's NAC_FULLOS_ORDER probe.
    if not STARTUP_ORDER.is_file():
        fail(f'startup order contract missing: {STARTUP_ORDER.relative_to(ROOT)}')
    else:
        for missing in startup_order_missing():
            fail(f"startup order: {missing['earlier']} before {missing['later']} "
                 f"is not expressed ({missing['reason']})")

    # 7. The built image has the required layout (if it exists).
    if IMAGE.is_file():
        original = FW_INITRD.read_bytes()
        packed = gzip.decompress(IMAGE.read_bytes())
        if not packed.startswith(original):
            fail('rt-stock-full.cpio.gz does not start with the firmware initramfs')
        else:
            recs = list(cpio_parse(packed[len(original):]))
            names = [r['name'] for r in recs if r['name'] != 'TRAILER!!!']
            if not names or names[-1] != 'init':
                fail(f'rt-stock-full.cpio.gz: last member is {names[-1:]}, not init')
            for needed in ('nac-full/mask.list', 'nac-full/stage.sh',
                           'nac-full/scripts/prepare.sh', 'nac-full/scripts/report.sh',
                           'nac-full/scripts/net.sh',
                           'nac-full/scripts/hmi-assets.sh',
                           'nac-full/scripts/crash-extract.sh',
                           'nac-full/scripts/broker.sh',
                           'nac-full/scripts/startup-order.list',
                           'nac-full/run/systemd/system/nac-hmi-assets.service',
                           'nac-full/run/systemd/system/nac-broker.service',
                           'nac-full/scripts/mocks/20-vehicle-status.sh',
                           'nac-full/scripts/mocks/30-radio-audio.sh',
                           'nac-full/scripts/mocks/40-nav-internet.sh',
                           'nac-full/helpers/libNacMockVehicle.so',
                           'nac-full/helpers/libNacRadioMock.so',
                           'nac-full/helpers/libNacStreamBridge.so',
                           'nac-full/helpers/libNacHmiRegister.so',
                           'nac-full/helpers/libNacStrlenGuard.so',
                           'nac-full/helpers/libNacStatuslineShm.so',
                           'nac-full/helpers/libNacSignalSniff.so',
                           'nac-full/helpers/libNacStatuslineForce.so',
                           'nac-full/helpers/libNacDbusCall.so',
                           'nac-full/helpers/Xvfb',
                           'nac-full/helpers/services.d/libNacShmShow.so',
                           'nac-full/run/systemd/system/nac-full-os.target'):
                if needed not in names:
                    fail(f'rt-stock-full.cpio.gz: missing {needed}')
    else:
        warnings.append('rt-stock-full.cpio.gz not built; run without --skip-build')

    print('=== W5 static check')
    for warning in warnings:
        print(f'warn {warning}')
    for failure in failures:
        print(f'FAIL {failure}')
    if failures:
        print(f'W5 STATIC FAIL ({len(failures)} failures, {len(warnings)} warnings)')
        return 1
    print(f'W5 STATIC PASS ({len(warnings)} warnings)')
    return 0


def write_inventory(out_dir: Path) -> int:
    inv = inventory()
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / 'm5-units.json').write_text(json.dumps(inv, indent=2) + '\n')
    with (out_dir / 'm5-units.tsv').open('w') as fh:
        fh.write('unit\ttype\texec_present\tmasked\tmulti_user\tw5\twatchdog\thardware\n')
        for row in inv['rows']:
            fh.write('\t'.join([
                row['unit'], row['type'], str(int(row['exec_present'])),
                str(int(row['masked'])), str(int(row['in_multi_user_closure'])),
                str(int(row['w5_started'])), row['watchdog'],
                '; '.join(row['hardware_reasons']),
            ]) + '\n')
    print(f'INVENTORY units={inv["units"]} multi_user={inv["in_multi_user_closure"]} '
          f'w5={inv["w5_started"]} masked={inv["masked"]} '
          f'missing_exec={len(inv["missing_exec"])}')
    print(f'  wrote {out_dir / "m5-units.json"}')
    print(f'  wrote {out_dir / "m5-units.tsv"}')
    return 0


# ------------------------------------------------------------------- stream
class FrameListener:
    """Accept the guest's NACF stream and keep the first/last real WHD frame.

    The stock HMI is started by systemd with the real libNacStreamBridge.so
    preloaded (hmi-app-xvfb.conf). The bridge connects to 10.0.2.2:5555, which
    QEMU slirp maps to the host loopback, and sends
    "NACF" u32 seq u32 w u32 h u32 len + RGB24 top-down. This listener is the
    authoritative proof that a frame left the guest; the bridge's
    NAC_RT_STREAM_CONNECTED line is additionally pulled from the journal by
    nac-report.service.
    """

    HEADER = struct.Struct('<4sIIII')

    def __init__(self, port: int, out_dir: Path, max_frames: int = 80):
        self.port = port
        self.out_dir = out_dir
        self.max_frames = max_frames
        self.sock: socket.socket | None = None
        self.thread: threading.Thread | None = None
        self.stop = threading.Event()
        self.connected = False
        self.frames = 0
        self.bytes = 0
        self.first_seq = None
        self.last_seq = None
        self.first_path = None
        self.last_path = None
        self.first_nonblack_path = None
        self.png_path = None
        self.nonblack_frames = []
        self.sidebar_ink: dict[int, int] = {}
        # Per-band text-like ink (clock band 1600..1919, temperature band
        # 0..319, both y 0..89). The strict predicate matches the acceptance
        # readout; the capture loop waits for both bands before it stops, so a
        # late temperature label is not missed by an early clock-only frame.
        self.band_ink: dict[int, tuple[int, int]] = {}
        self.side_frames: dict[int, tuple[Path, Path | None]] = {}
        self.sidebar_saves = 0
        self.frame_pairs: dict[int, tuple[Path, Path]] = {}
        self.last_nonblack_path = None
        self.last_nonblack_png = None
        self.error = None
        self.log = out_dir / 'stream.log'

    def start(self):
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        # Loopback only: QEMU user-mode networking reaches 10.0.2.2 via the
        # host loopback, and the sandbox must never expose a broad listener.
        self.sock.bind(('127.0.0.1', self.port))
        self.sock.listen(4)
        self.sock.settimeout(0.5)
        self.thread = threading.Thread(target=self._run, name='nacf-listener', daemon=True)
        self.thread.start()
        with self.log.open('w') as fh:
            fh.write(f'listen 127.0.0.1:{self.port}\n')

    def _log(self, line: str):
        with self.log.open('a') as fh:
            fh.write(line + '\n')

    def _run(self):
        while not self.stop.is_set():
            try:
                conn, addr = self.sock.accept()
            except socket.timeout:
                continue
            except OSError as exc:
                self.error = str(exc)
                return
            self.connected = True
            self._log(f'connected peer={addr[0]}:{addr[1]}')
            conn.settimeout(1.0)
            buf = b''
            while not self.stop.is_set():
                try:
                    data = conn.recv(1 << 20)
                except socket.timeout:
                    continue
                except OSError:
                    break
                if not data:
                    break
                self.bytes += len(data)
                buf += data
                while True:
                    if len(buf) < 4:
                        break
                    if buf[:4] != b'NACF':
                        idx = buf.find(b'NACF')
                        buf = b'' if idx < 0 else buf[idx:]
                        if idx < 0:
                            break
                        continue
                    if len(buf) < self.HEADER.size:
                        break
                    magic, seq, width, height, length = self.HEADER.unpack(buf[:self.HEADER.size])
                    if length <= 0 or length > 32 * 1024 * 1024:
                        self._log(f'bad-length seq={seq} len={length}')
                        buf = buf[4:]
                        continue
                    if len(buf) < self.HEADER.size + length:
                        break
                    payload = buf[self.HEADER.size:self.HEADER.size + length]
                    buf = buf[self.HEADER.size + length:]
                    self._frame(seq, width, height, payload)
            conn.close()
            self._log('disconnected')

    def _frame(self, seq: int, width: int, height: int, payload: bytes):
        if width <= 0 or height <= 0 or len(payload) != width * height * 3:
            self._log(f'invalid-rgb24 seq={seq} dims={width}x{height} bytes={len(payload)}')
            return
        self.frames += 1
        if self.first_seq is None:
            self.first_seq = seq
        self.last_seq = seq
        nonzero = len(payload) - payload.count(0)
        dims = f'{width}x{height}'
        self._log(f'frame seq={seq} dims={dims} bytes={len(payload)} nonzero_bytes={nonzero}')
        if self.frames > self.max_frames:
            return
        if not (width == 1920 and height == 720) and self.sidebar_saves < 16:
            self.sidebar_saves += 1
            frame = self._save(seq, width, height, payload, f'side-{width}x{height}')
            png = self._to_png(frame)
            self.side_frames[seq] = (frame, png)
            self._log(f'side frame seq={seq} dims={width}x{height} frame={frame} png={png}')
            return
        whd = width == 1920 and height == 720
        if self.first_path is None:
            self.first_path = self._save(seq, width, height, payload, 'first')
        if whd:
            self.last_path = self._save(seq, width, height, payload, 'last-1920x720')
            if nonzero:
                self.sidebar_ink[seq] = self._sidebar_ink(width, height, payload)
                self.band_ink[seq] = self._band_ink(width, height, payload)
                frame = self._save(seq, width, height, payload, f'1920x720-seq{seq}')
                self.nonblack_frames.append(str(frame))
                self.last_nonblack_path = frame
                self.last_nonblack_png = self._to_png(frame)
                if self.last_nonblack_png is not None:
                    self.frame_pairs[seq] = (frame, self.last_nonblack_png)
                if self.first_nonblack_path is None:
                    self.first_nonblack_path = frame
                    self.png_path = self.last_nonblack_png
                self._log(f'selected seq={seq} dims={dims} nonzero_bytes={nonzero} '
                          f'frame={frame} png={self.last_nonblack_png}')

    @staticmethod
    def _sidebar_ink(width: int, height: int, payload: bytes, threshold: int = 40) -> int:
        """Non-dark pixels in the two status-line bands.

        The selector used to take the first non-black frame, which is how seq1
        (empty sidebars) hid a later frame that actually painted them."""
        ink = 0
        stride = width * 3
        for y in range(0, height, 4):
            row = payload[y * stride:(y + 1) * stride]
            for x in list(range(0, 320, 4)) + list(range(max(1600, 0), width, 4)):
                o = x * 3
                r, g, b = row[o], row[o + 1], row[o + 2]
                if r > threshold or g > threshold or b > threshold:
                    ink += 1
        return ink

    @staticmethod
    def _band_ink(width: int, height: int, payload: bytes) -> tuple[int, int]:
        """Visible text ink per status band: (temperature, clock).

        This is only the capture-loop stop hint. Acceptance measures the
        selected frame again with its own fail-closed predicate; a frame that
        merely has visible ink here cannot pass the pixel stage by itself.
        """
        clock = temp = 0
        stride = width * 3
        bands = ((0, min(320, width), 'temp'), (1600, width, 'clock'))
        for y in range(0, min(90, height)):
            row = payload[y * stride:(y + 1) * stride]
            for x0, x1, tag in bands:
                for x in range(x0, x1):
                    o = x * 3
                    r, g, b = row[o], row[o + 1], row[o + 2]
                    luma = (r * 299 + g * 587 + b * 114) // 1000
                    if luma >= 100 and min(r, g, b) >= 60:
                        if tag == 'clock':
                            clock += 1
                        else:
                            temp += 1
        return temp, clock

    def _save(self, seq: int, width: int, height: int, payload: bytes, label: str) -> Path:
        path = self.out_dir / f'frame-{label}-seq{seq}.ppm'
        path.write_bytes(b'P6\n%d %d\n255\n' % (width, height) + payload)
        return path

    def _to_png(self, ppm: Path) -> Path | None:
        data = ppm.read_bytes()
        # _save writes a fixed three-line header. RGB may start with
        # whitespace bytes, which must stay in the image.
        magic, size, maximum, rgb = data.split(b'\n', 3)
        width, height = map(int, size.split())
        if magic != b'P6' or maximum != b'255' or len(rgb) != width * height * 3:
            return None
        rows = bytearray()
        stride = width * 3
        for y in range(height):
            rows.append(0)
            rows += rgb[y * stride:(y + 1) * stride]

        def chunk(kind: bytes, body: bytes) -> bytes:
            return (struct.pack('>I', len(body)) + kind + body +
                    struct.pack('>I', zlib.crc32(kind + body) & 0xFFFFFFFF))

        png = (b'\x89PNG\r\n\x1a\n' +
               chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) +
               chunk(b'IDAT', zlib.compress(bytes(rows), 6)) +
               chunk(b'IEND', b''))
        path = ppm.with_suffix('.png')
        path.write_bytes(png)
        return path

    def stop_and_write(self) -> dict:
        self.stop.set()
        if self.sock is not None:
            try:
                self.sock.close()
            except OSError:
                pass
        if self.thread is not None:
            self.thread.join(timeout=3)
        stats = {
            'port': self.port,
            'connected': self.connected,
            'frames': self.frames,
            'bytes': self.bytes,
            'first_seq': self.first_seq,
            'last_seq': self.last_seq,
            'first_ppm': str(self.first_path) if self.first_path else None,
            'last_1920x720_ppm': str(self.last_path) if self.last_path else None,
            'nonblack_1920x720_ppm': str(self.first_nonblack_path) if self.first_nonblack_path else None,
            'nonblack_1920x720_png': str(self.png_path) if self.png_path else None,
            'nonblack_frames': self.nonblack_frames,
            'last_nonblack_1920x720_ppm': str(self.last_nonblack_path) if self.last_nonblack_path else None,
            'last_nonblack_1920x720_png': str(self.last_nonblack_png) if self.last_nonblack_png else None,
            'error': self.error,
        }
        (self.out_dir / 'stream.json').write_text(json.dumps(stats, indent=2) + '\n')
        return stats


# ---------------------------------------------------------------------- boot
class Serial:
    def __init__(self, path: Path, live=False):
        self.path = path
        self.live = live
        self.tail = b''
        self.lock = threading.Lock()
        self.fh = path.open('xb')

    def feed(self, data: bytes):
        with self.lock:
            self.fh.write(data)
            self.fh.flush()
            self.tail = (self.tail + data)[-2_000_000:]
            if self.live:
                text = ANSI.sub('', data.decode('utf-8', 'replace'))
                if text.strip():
                    sys.stdout.write(text)
                    sys.stdout.flush()

    def has(self, needle: bytes) -> bool:
        with self.lock:
            return needle in self.tail

    def text(self) -> str:
        return ANSI.sub('', self.path.read_text(errors='replace'))

    def close(self):
        self.fh.close()


def _reader(proc, serial: Serial):
    while True:
        try:
            data = os.read(proc.stdout.fileno(), 65536)
        except (OSError, ValueError):
            return
        if not data:
            return
        serial.feed(data)


def qemu_binary() -> str:
    for candidate in (os.environ.get('NAC_QEMU'), shutil.which('qemu-system-arm'),
                      '/opt/homebrew/bin/qemu-system-arm'):
        if candidate and Path(candidate).exists():
            return candidate
    raise SystemExit('qemu-system-arm not found (set NAC_QEMU)')


def ensure_gate():
    """Re-exec under tools/qemu_gate.sh so only one QEMU runs at a time."""
    if os.environ.get('NAC_QEMU_GATE_HELD') == '1':
        return
    # Also accept an outer `sh tools/qemu_gate.sh python3 tools/stock_full_boot.py`:
    # the gate shell is our parent and its pid is in the lock directory.
    # Multi-slot gates write $LOCK.slot<N>/pid, not $LOCK/pid, so check both -
    # otherwise a pinned slot (NAC_QEMU_SLOT_PREF) deadlocks on its own lock.
    lock = Path(os.environ.get('NAC_QEMU_GATE', '/tmp/nac-qemu-gate.lock'))
    pid_files = [lock / 'pid']
    try:
        slots = int(os.environ.get('NAC_QEMU_SLOTS', '1'))
    except ValueError:
        slots = 1
    pid_files += [Path(f'{lock}.slot{i}/pid') for i in range(1, max(slots, 1) + 1)]
    ppid = os.getppid()
    for pid_file in pid_files:
        try:
            if int(pid_file.read_text().strip()) == ppid:
                return
        except (OSError, ValueError):
            continue
    if not GATE.is_file():
        raise SystemExit(f'{GATE} is missing')
    env = dict(os.environ, NAC_QEMU_GATE_HELD='1')
    raise SystemExit(subprocess.call([ 'sh', str(GATE), sys.executable,
                                       str(Path(__file__).resolve())] + sys.argv[1:],
                                     env=env))


def parse_markers(text: str) -> dict:
    markers: dict[str, list[str]] = {}
    raw_lines = []
    for line in text.splitlines():
        line = line.strip()
        match = MARKER.match(line)
        if not match:
            continue
        key, rest = match.group(1), match.group(2) or ''
        markers.setdefault(key, []).append(rest)
        raw_lines.append(line)
    return {'lines': raw_lines, 'by_key': markers}


def fields(rest: str) -> dict:
    out = {}
    for token in rest.split():
        if '=' in token:
            key, value = token.split('=', 1)
            out[key] = value
    return out


def order_rows(markers: dict) -> list[tuple[str, str, str]]:
    """(earlier, later, present) rows from the guest's ordering probe."""
    rows: list[tuple[str, str, str]] = []
    for rest in markers.get('by_key', {}).get('NAC_FULLOS_ORDER', []):
        data = fields(rest)
        earlier = data.get('earlier', '')
        later = data.get('later', '')
        if earlier and later:
            rows.append((earlier, later, data.get('present', '?')))
    return rows


def order_missing(rows: list[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
    """Edges that are applicable but not present (``na`` = other lane)."""
    return [row for row in rows if row[2] not in ('1', 'na')]


ORDER_CYCLE_START = re.compile(r'Found ordering cycle on (\S+)')
ORDER_CYCLE_PATH = re.compile(r'Walked on cycle path to (\S+)')
ORDER_CYCLE_DELETE = re.compile(
    r'(?:Breaking ordering cycle by deleting job|Job) (\S+)')


def _unit_job_name(token: str) -> str:
    """``nac-prepare.service/start`` -> ``nac-prepare.service``."""
    return token.split('/', 1)[0]


def parse_ordering_cycles(text: str) -> list[dict]:
    """Systemd's own ordering-cycle diagnostics, as one record per cycle.

    systemd 204 prints the cycle path and then says which job it deleted to
    break it. A non-empty result means the transaction systemd actually loaded
    has an ordering defect; it is not a host-side guess.
    """
    cycles: list[dict] = []
    current: dict | None = None
    for line in text.splitlines():
        match = ORDER_CYCLE_START.search(line)
        if match:
            current = {'unit': _unit_job_name(match.group(1)),
                       'path': [_unit_job_name(match.group(1))],
                       'deleted': ''}
            cycles.append(current)
            continue
        match = ORDER_CYCLE_PATH.search(line)
        if match and current is not None:
            current['path'].append(_unit_job_name(match.group(1)))
            continue
        match = ORDER_CYCLE_DELETE.search(line)
        if match and current is not None and not current['deleted']:
            current['deleted'] = _unit_job_name(match.group(1))
    return cycles


def non_null_ptr(value: str | None) -> bool:
    """True only for a real pointer string from the bridge's %p.

    glibc prints NULL as ``(nil)``, but a zero-padded or hand-written ``0x0``
    must not count as attached either: the value is parsed, not prefix-matched.
    """
    if not value or not value.startswith('0x'):
        return False
    try:
        return int(value[2:], 16) != 0
    except ValueError:
        return False


STATUSBAR_EVIDENCE = re.compile(
    r'(?:NAC_RT_STATUSBAR_(?:ATTACH|REPARENT|SHARED_LAYOUT|FRAME)|'
    r'NAC_RT_STATUSLINE_FORCE|NAC_RT_GROUP(?:_DUMP)?|'
    r'NAC_FULLOS_HMI_ASSETS_GROUPS?|'
    r'NAC_MOCK_STATUSLINE_(?:CLOCK_SET|DATETIME_STATUS))(?=\s|=|$)')


def statusbar_capture(text: str, pairs: dict[int, tuple[Path, Path]],
                      ink: dict[int, int] | None = None) -> tuple[int | None, str]:
    attached = set()
    reparented = set()
    forced = False
    shared = None
    live_groups = set()
    candidates: list[int] = []
    missing = 'missing shared-layout marker'
    for line in text.splitlines():
        marker = STATUSBAR_EVIDENCE.search(line)
        if not marker:
            continue
        data = fields(line[marker.end():])
        side = data.get('side')
        key = marker.group()
        if key == 'NAC_RT_STATUSBAR_ATTACH':
            attached.add(side)
        elif key == 'NAC_RT_STATUSBAR_REPARENT':
            reparented.add(side)
        elif key == 'NAC_RT_STATUSLINE_FORCE':
            forced |= data.get('time') == data.get('temp') == '1'
        elif key == 'NAC_RT_STATUSBAR_SHARED_LAYOUT' and data.get('carousel_x') == '320':
            shared = data.get('window')
        elif key == 'NAC_RT_GROUP' and side in ('LW', 'RW'):
            depth = '2' if side == 'LW' else '1'
            if data.get('depth') == depth and data.get('index') == '0':
                if (shared and data.get('item_window') == data.get('loader_window') == shared
                        and non_null_ptr(data.get('group'))
                        and non_null_ptr(data.get('item'))
                        and data.get('parent') == data.get('loader')
                        and data.get('item_vis') == '1'):
                    live_groups.add(side)
                else:
                    live_groups.discard(side)
        elif key == 'NAC_RT_STATUSBAR_FRAME' and shared and data.get('window') == shared:
            if (not {'LW', 'RW'} <= attached or not {'LW', 'RW'} <= reparented
                    or not forced or live_groups != {'LW', 'RW'}):
                continue
            seq = data.get('seq', '')
            if data.get('size') == '1920x720' and seq.isdecimal() and int(seq) in pairs:
                candidates.append(int(seq))
    if candidates:
        # Prefer the frame with the most status-line ink: the sidebars attach
        # late, so the first eligible frame is usually the empty ones.
        best = max(candidates, key=lambda s: (ink or {}).get(s, 0))
        return best, 'visual review required'
    if shared:
        if not {'LW', 'RW'} <= attached:
            missing = 'missing sidebar attach marker'
        elif not {'LW', 'RW'} <= reparented or not forced:
            missing = 'missing reparent or status-line force marker'
        elif live_groups != {'LW', 'RW'}:
            missing = 'missing visible clock or temperature group on the shared window'
        else:
            missing = 'no matching non-black 1920x720 PPM and PNG from a shared-window swap'
    return None, missing


def verdict(markers: dict) -> tuple[str, list[str], list[str]]:
    key = markers['by_key']
    problems = []
    warnings = []

    if 'NAC_FULLOS_REPORT_DONE' not in key:
        return 'FAIL', ['NAC_FULLOS_REPORT_DONE missing (boot did not reach report)'], warnings
    states = [fields(x).get('state', '?') for x in key.get('NAC_FULLOS_SYSTEM', [])]
    multi = [fields(x).get('active', '?') for x in key.get('NAC_FULLOS_MULTIUSER', [])]
    if not any(s in ('running', 'degraded', 'starting', 'unknown') for s in states):
        problems.append(f'systemd is-system-running not usable: {states}')
    if 'active' not in multi:
        problems.append(f'multi-user.target not active: {multi}')
    names = {}
    for rest in key.get('NAC_FULLOS_NAME', []):
        data = fields(rest)
        if 'name' in data:
            names[data['name']] = data.get('owner', '0')
    for name in REQUIRED_NAMES:
        if names.get(name) != '1':
            problems.append(f'D-Bus name not owned: {name}')
    # The bus itself is proven by the daemon's own names; NAC_FULLOS_BUS_READY
    # is a prepare-time hint and is no longer a hard requirement (a TCG boot can
    # answer after the first probe). Require org.freedesktop.DBus instead.
    if names.get('org.freedesktop.DBus') != '1':
        problems.append('org.freedesktop.DBus not owned')
    procs = {}
    for rest in key.get('NAC_FULLOS_PROC', []):
        data = fields(rest)
        if 'pattern' in data:
            procs[data['pattern']] = data.get('pid', '0')
    if not any(procs.get(name, '0') not in ('0', '', '-') for name in HMI_PATTERNS):
        warnings.append('no live HMIInternalApplication/HMISystemApplication '
                        '(expected without --with-display; stock GL unavailable)')
    if procs.get('UIFwkMasterProcess', '0') in ('0', '', '-'):
        problems.append('UIFwkMasterProcess not running')
    return ('PASS' if not problems else 'PARTIAL'), problems, warnings


def port_is_free(port: int) -> bool:
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(('127.0.0.1', port))
        return True
    except OSError:
        return False
    finally:
        sock.close()


def wait_for_port_free(port: int, timeout: float = 120.0, interval: float = 2.0) -> None:
    """Block until 127.0.0.1:port can be bound, or timeout (best effort)."""
    deadline = time.monotonic() + timeout
    announced = False
    while time.monotonic() < deadline:
        if port_is_free(port):
            if announced:
                print(f'stream port {port} free again')
            return
        if not announced:
            print(f'stream port {port} still bound by another listener; waiting')
            announced = True
        time.sleep(interval)


def run_boot(args) -> int:
    if args.skip_build:
        if not IMAGE.is_file():
            raise SystemExit(f'{IMAGE} is missing; run without --skip-build')
        image = IMAGE
    else:
        image = build_image(args.with_display, args.stream_port)
    run_dir = Path(args.run_dir) if args.run_dir else Path(
        tempfile.mkdtemp(prefix='nac-fullos-', dir=os.environ.get('TMPDIR', '/tmp')))
    run_dir.mkdir(parents=True, exist_ok=True)
    if (run_dir / 'qmp.sock').exists():
        raise SystemExit(f'{run_dir}/qmp.sock exists; use a fresh --run-dir')
    stamp = time.strftime('%Y%m%d-%H%M%S')
    out_dir = Path(args.evidence) if args.evidence else EVIDENCE / f'm5-{stamp}'
    out_dir.mkdir(parents=True, exist_ok=True)

    sys.path.insert(0, str(ROOT / 'tools'))
    sys.dont_write_bytecode = True
    import qemu_rt3 as q  # noqa: E402  (import after sys.path setup)
    qemu = qemu_binary()
    cmd = q.qemu_argv(qemu, run_dir, image, FW_DTB)
    at = cmd.index('-append')
    extra = ' systemd.unit=nac-full-os.target systemd.log_level=info'
    extra += ' systemd.log_target=console systemd.show_status=1'
    statusbar_mode = (args.with_display and
                      os.environ.get('NAC_RT_STATUSBAR_SHARED_LAYOUT') == '1')
    # The b4 cmdline flag used to be implied by shared layout. A/B attribution
    # needs them independent: NAC_RT_STATUSBAR_B4=1|0 sets the flag explicitly,
    # and unset keeps the historical default (on whenever shared layout is on).
    b4_flag = os.environ.get('NAC_RT_STATUSBAR_B4')
    if b4_flag is None:
        b4_flag = '1' if statusbar_mode else '0'
    if b4_flag == '1':
        extra += ' nac.statusbar_b4=1'
        if statusbar_mode and os.environ.get('NAC_RT_STATUSBAR_COLUMNS') == '1':
            extra += ' nac.statusbar_columns=1'
    cmd[at + 1] += extra
    (out_dir / 'qemu-argv.txt').write_text(' '.join(cmd) + '\n')
    print(f'run dir: {run_dir}')
    print(f'evidence: {out_dir}')
    # In shared-layout mode the real status bars attach late (about 200 s
    # under TCG), the first carousel frame with the reparented QML follows, and
    # the status-line groups can bind their data tens of seconds later. Keep a
    # bounded window past the old 240 s cap (480 s) so a real post-attach frame
    # can be selected. The caller's --frame-wait still caps it.
    capture_timeout = min(args.timeout, args.frame_wait, 480) if statusbar_mode else args.timeout
    print(f'timeout: {capture_timeout}s (TCG)')

    console = Serial(out_dir / 'console.log', live=args.live)
    listener = None
    if args.with_display and not args.no_stream:
        # A previous lane's listener can outlive its QEMU by a few seconds and
        # keep 127.0.0.1:5555 bound; the gate does not cover that. Wait for the
        # port instead of losing the whole bounded run to a stale bind.
        wait_for_port_free(args.stream_port, timeout=120)
        listener = FrameListener(args.stream_port, out_dir)
        try:
            listener.start()
        except OSError as exc:
            raise SystemExit(f'cannot listen on 127.0.0.1:{args.stream_port}: {exc} '
                             '(still bound after waiting 120 s)')
        print(f'stream listener: 127.0.0.1:{args.stream_port} (guest 10.0.2.2)')
    err = (out_dir / 'qemu-stderr.log').open('xb')
    proc = subprocess.Popen(cmd, cwd=str(FW), stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=err,
                            start_new_session=True)
    thread = threading.Thread(target=_reader, args=(proc, console), daemon=True)
    thread.start()
    started = time.monotonic()
    deadline = started + capture_timeout
    stopped = 'statusbar-frame-timeout' if statusbar_mode else 'timeout'
    report_at = None
    try:
        while time.monotonic() < deadline:
            if statusbar_mode and listener is not None:
                with console.lock:
                    serial_tail = console.tail.decode('utf-8', 'replace')
                seq, _ = statusbar_capture(serial_tail, listener.frame_pairs, listener.sidebar_ink)
                if seq is not None and console.has(b'NAC_FULLOS_REPORT_DONE'):
                    temp_ink, clock_ink = listener.band_ink.get(seq, (0, 0))
                    # A clock-only early frame is not enough: the outside
                    # temperature label arrives later. Keep the bounded capture
                    # running until a shared-window frame carries visible ink in
                    # both bands, or the deadline decides the run.
                    if temp_ink >= 24 and clock_ink >= 24:
                        stopped = 'report-done+statusbar-frame'
                        break
            if (not args.hold) and console.has(b'NAC_FULLOS_REPORT_DONE') \
                    and not statusbar_mode:
                if report_at is None:
                    report_at = time.monotonic()
                    stopped = 'report-done'
                # The HMI's stock carousel opens on a 5 s timer after its first
                # render; keep QEMU alive briefly so the host listener can save
                # a real frame instead of the two startup black swaps.
                if listener is None or listener.first_nonblack_path:
                    stopped = 'report-done+frame' if listener is not None else 'report-done'
                    break
                if time.monotonic() - report_at >= args.frame_wait:
                    break
            elif console.has(b'NAC_FULLOS_RESCUE_SHELL'):
                stopped = 'rescue-shell'
                break
            elif console.has(b'Kernel panic'):
                stopped = 'kernel-panic'
                break
            elif proc.poll() is not None:
                stopped = f'qemu-exit-{proc.returncode}'
                break
            time.sleep(1)
    except KeyboardInterrupt:
        # --hold hosts stop the boot with SIGINT once their probe is done; the
        # finally below still terminates QEMU and the console artifacts are
        # written after it, exactly as for the other stop reasons.
        stopped = 'sigint'
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        thread.join(timeout=5)
        err.close()
        console.close()

    text = console.text()
    (out_dir / 'console.txt').write_text(text)
    markers = parse_markers(text)
    (out_dir / 'markers.json').write_text(json.dumps(markers, indent=2) + '\n')
    (out_dir / 'order.tsv').write_text(
        'earlier\tlater\tpresent\n' +
        ''.join(f'{earlier}\t{later}\t{present}\n'
                for earlier, later, present in order_rows(markers)))
    cycles = parse_ordering_cycles(text)
    (out_dir / 'ordering-cycles.tsv').write_text(
        'unit\tdeleted\tpath\n' +
        ''.join(f'{cycle["unit"]}\t{cycle["deleted"] or "?"}\t'
                f'{" -> ".join(cycle["path"])}\n' for cycle in cycles))
    result, problems, warnings = verdict(markers)
    order = order_rows(markers)
    order_bad = order_missing(order)
    order_na = [row for row in order if row[2] == 'na']
    order_checked = len(order) - len(order_na)
    order_contract = markers.get('by_key', {}).get('NAC_FULLOS_ORDER_CONTRACT', [])
    contract_missing = any('present=0' in line for line in order_contract)
    if contract_missing:
        warnings.append(
            'NAC_FULLOS_ORDER_CONTRACT present=0: startup-order.list did not '
            'reach /run/nac-full in the guest (order.tsv is empty)')
    if order and order_bad:
        warnings.append(
            f'{len(order_bad)}/{order_checked} startup ordering edge(s) absent '
            'from effective systemd After=/Before= (order.tsv)')
    if cycles:
        warnings.append(
            f'{len(cycles)} systemd ordering cycle(s) in the console; systemd '
            'deleted a job to break them (ordering-cycles.tsv)')
    mock_vehicle_ready = 'NAC_MOCK_VEHICLE_READY' in text
    hmi_stream_connected = 'NAC_RT_STREAM_CONNECTED' in text
    statbar_show = 'NAC_RT_STATUSBAR_SHOW_REQUEST' in text
    statbar_lw = 'NAC_RT_STATUSBAR_ATTACH side=LW' in text
    statbar_rw = 'NAC_RT_STATUSBAR_ATTACH side=RW' in text
    compose_frames = re.findall(r'NAC_RT_COMPOSE_FRAME n=(\d+) surfaces=(\d+)', text)
    software_compose = ('NAC_FULLOS_SOFTWARE_COMPOSITOR=1' in text or
                        'NAC_FULLOS_STAGE_COMPOSE=software' in text)
    # The HMI's own QSF lookups (libNacHmiRegister trace on stderr/tty). This
    # is the decisive client-side fact: QSF may load libHmiAfwkService.so into
    # the HMI process, so a missing /com object on the master is not a failed
    # lookup by itself.
    qsf_loads = []
    for iface, obj, err in re.findall(
            r'NAC_HMI_QSF pid=\d+ end iface=(\S+) object=(0x[0-9a-f]+|0) error=(\d+)',
            text):
        qsf_loads.append((iface, obj, err))
    qsf_loads = list(dict.fromkeys(qsf_loads))
    if args.with_display:
        if not mock_vehicle_ready:
            result = 'PARTIAL'
            problems.append('NAC_MOCK_VEHICLE_READY missing from the console')
        if not hmi_stream_connected:
            result = 'PARTIAL'
            problems.append('NAC_RT_STREAM_CONNECTED missing from the console')
    stream = listener.stop_and_write() if listener is not None else None
    if stream is not None:
        if not stream['connected']:
            result = 'PARTIAL'
            problems.append(f'NACF stream never connected on port {stream["port"]}')
        elif not stream['nonblack_1920x720_ppm']:
            result = 'PARTIAL'
            problems.append(
                f'NACF stream connected but no non-black 1920x720 frame '
                f'(frames={stream["frames"]})')
        if stream['nonblack_1920x720_ppm']:
            print(f'stream frame: {stream["nonblack_1920x720_ppm"]}'
                  + (f' -> {stream["nonblack_1920x720_png"]}' if stream['nonblack_1920x720_png'] else ''))
        else:
            print(f'stream: connected={stream["connected"]} frames={stream["frames"]} '
                  f'bytes={stream["bytes"]}')

    if statusbar_mode:
        pairs = listener.frame_pairs if listener is not None else {}
        ink = listener.sidebar_ink if listener is not None else {}
        seq, reason = statusbar_capture(text, pairs, ink)
        capture = {'g3': 'NO_CLAIM', 'reason': reason, 'seq': seq,
                   'stopped': stopped, 'capture_timeout_seconds': capture_timeout}
        if seq is None:
            result = 'PARTIAL'
            problems.append(f'B4 NO_CLAIM ({stopped}): {reason}')
        else:
            ppm, png = pairs[seq]
            capture.update(ppm=ppm.name, png=png.name)
        (out_dir / 'statusbar-capture.json').write_text(json.dumps(capture, indent=2) + '\n')
        evidence_lines = [line for line in text.splitlines() if STATUSBAR_EVIDENCE.search(line)]
        (out_dir / 'statusbar-markers.txt').write_text('\n'.join(evidence_lines) + '\n')
        print(f'B4 NO_CLAIM: {reason} (statusbar-capture.json)')

    rows = []
    for rest in markers['by_key'].get('NAC_FULLOS_UNIT', []):
        data = fields(rest)
        rows.append((data.get('unit', '?'), data.get('active', '?'), data.get('sub', '?')))
    with (out_dir / 'units.tsv').open('w') as fh:
        fh.write('unit\tactive\tsub\n')
        for row in rows:
            fh.write('\t'.join(row) + '\n')
    failed = [fields(x) for x in markers['by_key'].get('NAC_FULLOS_FAILED', [])]
    (out_dir / 'failed-units.txt').write_text(
        ''.join(f'{r.get("unit", "?")}\t{r.get("active", "?")}\t{r.get("sub", "?")}\n'
                for r in failed))
    names = [fields(x) for x in markers['by_key'].get('NAC_FULLOS_NAME', [])]
    (out_dir / 'names.tsv').write_text(
        ''.join(f'{r.get("name", "?")}\t{r.get("owner", "0")}\n' for r in names))
    procs = [fields(x) for x in markers['by_key'].get('NAC_FULLOS_PROC', [])]
    (out_dir / 'procs.tsv').write_text(
        ''.join(f'{r.get("pattern", "?")}\t{r.get("pid", "0")}\t{r.get("comm", "-")}\n'
                for r in procs))

    crashes = re.findall(
        r'Exception: Crash in ([^<]+)<(\d+)>.*?signal (\d+), pc ([0-9a-fx]+), lr ([0-9a-fx]+)',
        text)
    crashes = list(dict.fromkeys(crashes))
    (out_dir / 'crashes.tsv').write_text(
        ''.join(f'{name}\tpid={pid}\tsignal={sig}\tpc={pc}\tlr={lr}\n'
                for name, pid, sig, pc, lr in crashes))
    unit_state = {row[0]: (row[1], row[2]) for row in rows}
    if args.with_display:
        hmi_state = unit_state.get('ovip-sys-hmi-uifwkappprocess.service', ('?', '?'))
        surface_state = unit_state.get('ovip-sys-hmi-uifwksurfacemanager.service', ('?', '?'))
        display_mgr = next((r.get('owner') for r in names
                            if r.get('name') == 'com.contiautomotive.DisplayManager'), '0')
        if software_compose:
            # The bridge software compositor is the QEMU substitute for the
            # missing winston/wayland zone manager. The stock DisplayManager/
            # SurfaceManager units are condition-skipped; require the real
            # stock status bars instead of their bus names.
            if not statbar_lw or not statbar_rw:
                result = 'PARTIAL'
                problems.append('stock status bars not attached (LW/RW markers)')
            if not compose_frames:
                warnings.append('NAC_RT_COMPOSE_FRAME marker missing (frame still required)')
            warnings.append('software-compose path: stock wayland display units skipped; '
                            'DisplayManager/DisplayConfiguration names are not claimed')
            if hmi_state[0] != 'active':
                warnings.append(f'HMI unit is {hmi_state[0]}/{hmi_state[1]}; '
                                'process/frame are live (READY not observed)')
        else:
            if hmi_state[0] != 'active':
                result = 'PARTIAL'
                problems.append(f'HMIInternalApplication unit not READY: {hmi_state}')
            if surface_state[0] != 'active':
                result = 'PARTIAL'
                problems.append(f'SurfaceManager unit not active: {surface_state}')
            if display_mgr != '1':
                result = 'PARTIAL'
                problems.append('com.contiautomotive.DisplayManager not owned')
            for name, pid, sig, pc, lr in crashes:
                if name in ('SurfaceManager', 'DispMgrDaemon'):
                    problems.append(f'{name} crash pid={pid} signal={sig} pc={pc} lr={lr}')

    elapsed = int(time.monotonic() - started)
    report = [
        f'# W5 full-OS boot {stamp}',
        '',
        f'- result: **{result}**',
        f'- stopped: `{stopped}` after {elapsed}s',
        f'- image: `{IMAGE}` (display={int(args.with_display)})',
        f'- run dir: `{run_dir}`',
        f'- console: `{out_dir / "console.log"}`',
        '',
        '## Required markers',
        '',
        f'- report done: {("NAC_FULLOS_REPORT_DONE" in markers["by_key"])}',
        f'- failed units: {len(failed)}',
        f'- mock vehicle ready: {mock_vehicle_ready}',
        f'- HMI stream connected marker: {hmi_stream_connected}',
        f'- software compositor: {software_compose}',
        f'- statusbar show requested: {statbar_show}',
        f'- statusbar attach LW/RW: {statbar_lw}/{statbar_rw}',
        f'- compose frames: {len(compose_frames)}',
        f'- crashes: {len(crashes)}',
        f'- startup order edges: {order_checked - len(order_bad)}/{order_checked} present'
        f' ({len(order_na)} other-lane)',
        f'- startup order contract: ' + (
            'present' if order_contract and not contract_missing
            else ('missing' if contract_missing else 'not-reported')),
        f'- startup order missing: ' + (
            ', '.join(f'{a}->{b}' for a, b, _ in order_bad) or '(none)'),
        f'- systemd ordering cycles: {len(cycles)}'
        + (' (' + ', '.join(c['unit'] for c in cycles) + ')' if cycles else ''),
        f'- names: ' + ', '.join(f'{r.get("name")}={r.get("owner")}' for r in names),
        f'- HmiAfwk states: ' + ('; '.join(markers["by_key"].get(
            'NAC_FULLOS_HMIAFKW_STATE', ['-']))),
        f'- HmiAfwk missing logs: ' + ('; '.join(markers["by_key"].get(
            'NAC_FULLOS_HMIAFKW_MISSING', ['-']))),
        '',
        '## Failed units',
        '',
    ]
    report += [f'- `{r.get("unit", "?")}` active={r.get("active")} sub={r.get("sub")}'
               for r in failed] or ['- (none)']
    if stream is not None:
        report += [
            '',
            '## NACF stream',
            '',
            f'- connected: {stream["connected"]}',
            f'- frames: {stream["frames"]} ({stream["bytes"]} bytes)',
            f'- first seq: {stream["first_seq"]}, last seq: {stream["last_seq"]}',
            f'- first PPM: `{stream["first_ppm"]}`',
            f'- last 1920x720 PPM: `{stream["last_1920x720_ppm"]}`',
            f'- non-black 1920x720 PPM: `{stream["nonblack_1920x720_ppm"]}`',
            f'- non-black 1920x720 PNG: `{stream["nonblack_1920x720_png"]}`',
            f'- last non-black 1920x720 PPM: `{stream["last_nonblack_1920x720_ppm"]}`',
            f'- last non-black 1920x720 PNG: `{stream["last_nonblack_1920x720_png"]}`',
            f'- non-black frames: {len(stream["nonblack_frames"])}',
        ]
    if crashes:
        report += ['', '## Crashes', ''] + [
            f'- `{name}` pid={pid} signal={sig} pc={pc} lr={lr}'
            for name, pid, sig, pc, lr in crashes]
    if qsf_loads:
        report += ['', '## HmiAfwk QSF client lookup (HMI process)', ''] + [
            f'- `{iface}` object={obj} error={err}'
            for iface, obj, err in qsf_loads]
    qsf_lines = markers['by_key'].get('NAC_FULLOS_HMIAFKW_QSF', [])
    if qsf_lines:
        report += ['', '## HmiAfwk / QSF trace', ''] + [
            f'- `{line}`' for line in qsf_lines[-30:]]
    broker_lines = markers['by_key'].get('NAC_FULLOS_BROKER_LOG', [])
    if broker_lines:
        report += ['', '## Broker log', ''] + [
            f'- `{line}`' for line in broker_lines[-20:]]
    if warnings:
        report += ['', '## Warnings', ''] + [f'- {w}' for w in warnings]
    if problems:
        report += ['', '## Problems', ''] + [f'- {p}' for p in problems]
    (out_dir / 'summary.md').write_text('\n'.join(report) + '\n')

    print()
    print(f'FULL-OS WITNESS {result}')
    print(f'  stopped={stopped} elapsed={elapsed}s units={len(rows)} failed={len(failed)}')
    if order:
        print(f'  startup-order edges present={order_checked - len(order_bad)}/{order_checked}'
              + (f' missing={len(order_bad)}' if order_bad else '')
              + (f' other-lane={len(order_na)}' if order_na else ''))
        for earlier, later, _ in order_bad:
            print(f'  ORDER MISSING {earlier} -> {later}')
    if contract_missing:
        print('  startup-order contract MISSING in guest')
    if cycles:
        print(f'  systemd ordering cycles={len(cycles)}')
        for cycle in cycles:
            print(f'  ORDER CYCLE {cycle["unit"]} deleted={cycle["deleted"] or "?"} '
                  f'path={" -> ".join(cycle["path"])}')
    for row in rows:
        print(f'  unit {row[0]:52s} {row[1]:10s} {row[2]}')
    for name in names:
        print(f'  name {name.get("name", "?"):52s} owner={name.get("owner", "0")}')
    for iface, obj, err in qsf_loads:
        print(f'  qsf {iface:52s} object={obj} error={err}')
    for proc_row in procs:
        if proc_row.get('pid', '0') not in ('0', ''):
            print(f'  proc {proc_row.get("pattern", "?"):24s} pid={proc_row.get("pid")}')
    if stream is not None:
        print(f'  stream connected={stream["connected"]} frames={stream["frames"]} '
              f'png={stream["nonblack_1920x720_png"]}')
        print(f'  sidebars attach LW={statbar_lw} RW={statbar_rw} '
              f'compose_frames={len(compose_frames)} last_png={stream["last_nonblack_1920x720_png"]}')
    for problem in problems:
        print(f'  PROBLEM {problem}')
    for warning in warnings:
        print(f'  WARN {warning}')
    print(f'  evidence {out_dir}')
    return 0 if result == 'PASS' else (1 if result == 'PARTIAL' else 2)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--inventory', action='store_true',
                    help='static unit matrix only (no QEMU)')
    ap.add_argument('--check', action='store_true',
                    help='static validation of the overlay + built image (no QEMU)')
    ap.add_argument('--with-display', action='store_true',
                    help='pack the diagnostic /nac Mesa+Xvfb payload and run the '
                         'stock HMI with -platform minimalegl on Xvfb :0')
    ap.add_argument('--stream-port', type=int, default=5555,
                    help='host TCP port for the NACF stream (guest 10.0.2.2:PORT)')
    ap.add_argument('--no-stream', action='store_true',
                    help='do not start the host NACF listener (with --with-display)')
    ap.add_argument('--require-frame', action='store_true', default=True,
                    help='with --with-display: PASS requires a non-black '
                         '1920x720 frame (default on)')
    ap.add_argument('--frame-wait', type=int, default=120,
                    help='after NAC_FULLOS_REPORT_DONE, keep QEMU alive up to '
                         'this many seconds for the first non-black frame')
    ap.add_argument('--timeout', type=int, default=1800,
                    help='wall-clock seconds for one TCG boot (default 1800)')
    ap.add_argument('--run-dir', type=Path, help='QEMU run directory (fresh)')
    ap.add_argument('--evidence', type=Path, help='evidence directory')
    ap.add_argument('--live', action='store_true', help='echo the serial console')
    ap.add_argument('--hold', action='store_true',
                    help='keep QEMU alive after NAC_FULLOS_REPORT_DONE so a host '
                         'probe can run against the live guest; stop on panic, '
                         'rescue shell, QEMU exit or --timeout (SIGINT ends it '
                         'cleanly and still writes console.txt/markers.json)')
    ap.add_argument('--skip-build', action='store_true',
                    help='reuse rt-stock-full.cpio.gz if it exists')
    ap.add_argument('--no-gate', action='store_true',
                    help='do not re-exec under tools/qemu_gate.sh (only when the '
                         'caller already holds the gate)')
    args = ap.parse_args()

    if args.inventory:
        return write_inventory(EVIDENCE / 'm5-static')
    if args.check:
        return static_check()

    if (os.environ.get('NAC_RT_STATUSBAR_SHARED_LAYOUT') == '1'
            and (not args.with_display or args.no_stream or args.frame_wait <= 0 or args.timeout <= 0)):
        ap.error('shared status-bar layout requires display, stream and positive time bounds')
    for knob in ('NAC_RT_DATETIME_DAEMON', 'NAC_RT_HMI_MAPS', 'NAC_RT_STATUSBAR_B4',
                 'NAC_RT_SIDEBAR_FRAMES', 'NAC_RT_ITEM_TREE', 'NAC_RT_ITEM_TEXT',
                 'NAC_RT_TIMEGROUP_PROBE', 'NAC_RT_TEMPGROUP_PROBE',
                 'NAC_RT_DATETIME_DISP', 'NAC_RT_AFW_NATIVE',
                 'NAC_RT_GRAB_STATUSLINE', 'NAC_FULLOS_CPS1_SWEEP',
                 'NAC_FULLOS_CARPLAY_UNIT', 'NAC_FULLOS_CARPLAY_S3',
                 'NAC_FULLOS_CARPLAY_DIPO'):
        if os.environ.get(knob) not in (None, '', '0', '1'):
            ap.error(f'{knob} must be 0 or 1')

    if not args.no_gate:
        ensure_gate()
    if args.skip_build and not IMAGE.is_file():
        raise SystemExit(f'{IMAGE} is missing; run without --skip-build')
    return run_boot(args)


if __name__ == '__main__':
    raise SystemExit(main())
