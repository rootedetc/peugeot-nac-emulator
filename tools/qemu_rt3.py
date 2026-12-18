#!/usr/bin/env python3
"""Boot the NAC QEMU guest. Use run-visible-emu.sh to start a paired viewer.

Two lanes, one at a time (the workspace lock is exclusive):

* default: the diagnostic initramfs plus the /nac payload, an interactive
  /bin/sh that runs the guest entry (rt-start.sh / diagnose.sh). Used by
  run-emu.sh, run-carousel.sh, the witnesses and run-visible-emu.sh. Its QEMU
  argv is unchanged by the stock-systemd lane.
* --stock-init: the REAL firmware initramfs and stock /sbin/init, i.e. systemd
  204 as PID 1, serial logging only (see notes/REALTIME-EMU.md, "Stock-systemd
  lane"). --stock-initrd/--shell-init instead boot the stock-lane image
  rt-stock.cpio.gz, which is the firmware initramfs plus /nac-stock/* (an /init
  that execs the firmware /sbin/init, the sidecar, the systemd catch-up and the
  opt-in NSM stub).
* --diagnostics (stock modes only) enables an extra.cmd loop WITHOUT chroot, so
  a command file can be dropped while the stock init runs.
* --stock-sidecar (default ON for --stock-initrd/--shell-init) starts
  /nac-stock/stock-sidecar.sh on the guest console after the initramfs hand-off;
  --no-stock-sidecar disables it.
* --serial-fifo keeps a run's console observable after a session whose serial
  data was lost (see --serial-fifo-dir), so a second session can re-attach and
  read the markers instead of booting again.

No QEMU is started by importing this module; only main() boots.
"""
import argparse
import fcntl
import json
import os
import queue
from pathlib import Path
import re
import shlex
import shutil
import stat
import signal
import subprocess
import sys
import tempfile
import threading
import time

from vehicle_profile import VehicleProfileError, resolve as resolve_vehicle_profile
import firmware_assets

ROOT = Path(__file__).resolve().parents[1]
# The firmware tree is gitignored; a secondary worktree without its own
# copy points NAC_ASSETS at the checkout that has one (see
# tools/firmware_assets.py). Every emulator asset below (kernel, dtbs,
# initramfs, rootfs-sd.img) comes from that one tree, and
# tools/check_rootfs_image.py resolves the same way, so the guard always
# pins the image a boot would actually use.
FW = firmware_assets.fw_root() / 'firmware/w4-44.07.33.32/emulator'
IMG = FW / 'images'
RT = ROOT / 'emulator-rt/images'

# T-CARPLAY-7: the guest-side CarPlay display-profile contract (canonical table
# and limits live in tools/carplay_profiles.py). Forwarded into the guest env
# only when set, after validation here.
CARPLAY_ENV_KEYS = ('NAC_CARPLAY_PROFILE', 'NAC_CARPLAY_W', 'NAC_CARPLAY_H',
                    'NAC_CARPLAY_PHYS_W', 'NAC_CARPLAY_PHYS_H')

# Guest console prompt of the diagnostic initramfs shell. Stock lanes never
# reach it (systemd owns the console), so it is only waited for there.
SHELL_PROMPT = rb'(?:^|\n)/ # '
# The stock initramfs init writes this right before its switch_root + exec.
STOCK_HANDOFF = re.compile(rb'Switching root \(init:/sbin/init\)')
# Stock-lane sidecar contract (emulator-rt/guest/stock-sidecar.sh).
STOCK_READY = re.compile(rb'^NAC_STOCK_SIDECAR_READY\r?$', re.M)
STOCK_SUMMARY = re.compile(rb'^(NAC_STOCK_SUMMARY .*?)\r?$', re.M)
STOCK_FAIL = re.compile(rb'^(NAC_STOCK_FAIL .*?)\r?$', re.M)
STOCK_ALL_MARKERS = (STOCK_HANDOFF, STOCK_READY, STOCK_SUMMARY, STOCK_FAIL)

SIDECAR_MARKERS = (
    'NAC_STOCK_INITRD_HANDOFF',
    'NAC_STOCK_GALCORE_POLICY',
    'NAC_RT_GALCORE_POLICY=skip',
    'NAC_STOCK_SIDECAR_STAGE',
    'NAC_STOCK_DISPLAY ',
    'NAC_STOCK_SIDECAR_READY',
    'NAC_STOCK_SUMMARY',
)
# Order-insensitive check over a re-attached serial log. The sidecar prints the
# on-disk markers below itself; only the summary and internal stages count.
SIDECAR_STAGES = ('initrd', 'galcore', 'catchup', 'stack', 'display', 'hmi')


def send(proc, command, delay=None):
    send_bytes(proc, (command + '\n').encode('ascii'), delay)


# Seconds per byte on the emulated 115200 UART. The guest tty drops characters
# when a line is delivered as one long burst (see ENTRY_* below).
ENTRY_PACE = 0.03


def send_bytes(proc, data, delay=None):
    """Write raw bytes to the guest console, paced one byte at a time.

    The emulated UART/guest tty loses characters on bursts; keep the per-byte
    pacing (tests set ENTRY_PACE = 0).
    """
    delay = ENTRY_PACE if delay is None else delay
    for byte in data:
        proc.stdin.write(bytes((byte,)))
        proc.stdin.flush()
        time.sleep(delay)


KERNEL_ARGS = ('console=ttymxc0,115200 ignore_loglevel clk_ignore_unused nowatchdog '
               'root=/dev/mmcblk3 rootwait')


def kernel_args():
    """KERNEL_ARGS, optionally without ignore_loglevel.

    NAC_RT_QUIET_KERNEL=1 drops ignore_loglevel so TCG rcu-stall task dumps stop
    flooding the 115200 serial line (they overflow the tty input buffer and
    extra.cmd deliveries get dropped). Userspace NAC_* markers are direct
    /dev/console writes and are unaffected by the kernel loglevel.
    """
    args = KERNEL_ARGS
    if os.environ.get('NAC_ARM_USER_DEBUG') == '1':
        args += ' user_debug=31'
    if os.environ.get('NAC_RT_QUIET_KERNEL') == '1':
        return args.replace(' ignore_loglevel', '')
    return args
ROOTFS_SD = IMG / 'rootfs-sd.img'
USBTABLET = ['-device', 'usb-tablet,bus=usb-bus.3']

# Host-side instant-boot knobs (never forwarded into the guest env):
#   NAC_RT_DISK_OVERLAY=<qcow2>  boot the SD slot from a persistent qcow2
#                                overlay whose backing file is the read-only
#                                firmware rootfs-sd.img (base never written;
#                                guest writes land in the overlay only).
#   NAC_RT_LOADVM=<tag>          start QEMU with -loadvm <tag> (internal
#                                snapshot of that overlay).
SNAPSHOT_TAG = re.compile(r'[A-Za-z0-9_.-]{1,64}')


def disk_overlay():
    """Validated NAC_RT_DISK_OVERLAY path, or None.

    The overlay must live inside the repo (never under firmware/), must be a
    .qcow2 file, and must already exist (tools/instant_boot.py creates it with
    qemu-img; an interactive `run-real.sh --resume` never creates one silently).
    """
    raw = os.environ.get('NAC_RT_DISK_OVERLAY')
    if not raw:
        return None
    path = Path(raw)
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    if path.suffix != '.qcow2':
        raise SystemExit(f'NAC_RT_DISK_OVERLAY must end in .qcow2, got {raw!r}')
    if FW in path.parents or path == FW:
        raise SystemExit(f'NAC_RT_DISK_OVERLAY must not live under firmware/: {path}')
    if ROOT not in path.parents:
        raise SystemExit(f'NAC_RT_DISK_OVERLAY must live inside the repo {ROOT}: {path}')
    if not path.is_file():
        raise SystemExit(f'NAC_RT_DISK_OVERLAY {path} does not exist; create it with '
                         f'"qemu-img create -f qcow2 -b {ROOTFS_SD} -F raw {path}" '
                         f'(or run: python3 tools/instant_boot.py --mode create)')
    return path


def loadvm_tag():
    """Validated NAC_RT_LOADVM snapshot tag, or None."""
    tag = os.environ.get('NAC_RT_LOADVM')
    if not tag:
        return None
    if not SNAPSHOT_TAG.fullmatch(tag):
        raise SystemExit(f'NAC_RT_LOADVM must match {SNAPSHOT_TAG.pattern}, got {tag!r}')
    return tag


# Host-side extra-medium knob (never forwarded into the guest env):
#   NAC_RT_EXTRA_SD=<img>   attach one more READ-ONLY block medium for a lane
#                           that has to transport a data image (the SWL update
#                           package) into the guest.
# Why USB mass storage and not a second sd-card: the i.MX6 sandbox does expose
# four usdhc controllers, but every one of their child buses is literally named
# "sd-bus" and QEMU's `-device ...,bus=sd-bus` resolves the FIRST match (the
# controller that already carries the rootfs card, usdhc4).  A second sd-card
# would therefore land on the same controller, not a second one, and the guest
# would still see one mmc device.  usb-storage is the second-block-device
# transport this tree already proves (nav owner-map lane: "USB Mass Storage
# device detected", scsi0 : usb-storage) and it is the real NAC update medium
# (USB stick).  The guest sees it as /dev/sdX and mounts it read-only.
EXTRA_SD_BUS = re.compile(r'[A-Za-z0-9_.-]{1,64}')


def extra_sd():
    """Validated NAC_RT_EXTRA_SD path, or None (fail-closed when set)."""
    raw = os.environ.get('NAC_RT_EXTRA_SD')
    if not raw:
        return None
    path = Path(raw).expanduser()
    if not path.is_absolute():
        path = ROOT / path
    path = path.resolve()
    if FW in path.parents or path == FW:
        raise SystemExit(f'NAC_RT_EXTRA_SD must not be a firmware image: {path}')
    if not path.is_file():
        raise SystemExit(f'NAC_RT_EXTRA_SD does not exist (or is not a file): {path}')
    if path.stat().st_size <= 0:
        raise SystemExit(f'NAC_RT_EXTRA_SD is empty: {path}')
    if ROOTFS_SD.exists() and path.samefile(ROOTFS_SD):
        raise SystemExit(f'NAC_RT_EXTRA_SD must not be the SD rootfs image: {path}')
    return path


def extra_sd_bus():
    """The QEMU bus the extra medium attaches to (default usb-bus.0)."""
    bus = os.environ.get('NAC_RT_EXTRA_SD_BUS') or 'usb-bus.0'
    if not EXTRA_SD_BUS.fullmatch(bus):
        raise SystemExit(f'NAC_RT_EXTRA_SD_BUS is not a plain bus name: {bus!r}')
    return bus


# Probe-port offset INSIDE the lane's own 100-port slot block.
# The fleet slot policy (notes/FLEET-BRIEF-2026-11-29.md) puts slot N on
# 55xx + 100*(N-1), so a "+100" probe offset would land exactly on the next
# slot's stream base (slot 1 probe 5655 == slot 2 hmi 5655). +50 stays inside
# the block: slot 1 -> 5605, slot 2 -> 5705, slot 3 -> 5805.
PARK_PROBE_OFFSET = 50
# The guest's own address under QEMU's user-mode network: rt-start.sh runs
# `ifconfig eth0 10.0.2.15 netmask 255.255.255.0 up`, and 10.0.2.2 is slirp's
# HOST alias (a listener bound in the guest is reachable as 10.0.2.15, never as
# 10.0.2.2). hostfwd must name this address.
GUEST_SLIRP_ADDR = '10.0.2.15'


def park_probe_port_default():
    """Probe port the bridge uses when the capture did not pin one."""
    explicit = os.environ.get('NAC_RT_STREAM_PARK_PORT')
    if explicit and re.fullmatch(r'[0-9]{1,5}', explicit) and 0 < int(explicit) <= 65535:
        return int(explicit)
    port = os.environ.get('NAC_RT_PORT') or os.environ.get('NAC_RT_HMI_PORT') or '5555'
    if not re.fullmatch(r'[0-9]{1,5}', port) or not 0 < int(port) <= 65535:
        port = '5555'
    # PARK_PROBE_OFFSET (50) is deliberately below a lane's own 100-wide block:
    # slot N streams occupy 5555+100(N-1)..+6, so +50 stays inside slot N's own
    # hundred and can never reach slot N+1's base (5555+100 = 5655). The old
    # +100 default put slot 1's probe exactly on slot 2's base and QEMU died in
    # NIC setup ("Could not set up host forwarding rule", home-fleet m25).
    return int(port) + PARK_PROBE_OFFSET


def qemu_extra_args():
    """NAC_QEMU_EXTRA -> validated extra QEMU argv for ONE granted run.

    Format: comma-separated items, each starting with '-'. Rationale: an
    exact-argv knob for two releases needs to reach QEMU's own command line
    (e.g. a different -netdev), and a shell string cannot be re-split safely.
    Anything outside this grammar is refused (fail before any QEMU exists).
    """
    raw = os.environ.get('NAC_QEMU_EXTRA')
    if not raw:
        return []
    items = [item.strip() for item in raw.split(',') if item.strip()]
    if not items:
        return []
    if not items[0].startswith('-'):
        raise SystemExit(f'NAC_QEMU_EXTRA must start with a QEMU option, got {items[0]!r}')
    safe = re.compile(r'[A-Za-z0-9_.:@=*+-]+\Z')
    for item in items:
        if not safe.match(item):
            raise SystemExit(f'NAC_QEMU_EXTRA item {item!r} contains unsafe characters')
    if '-loadvm' in items or '-kernel' in items or '-initrd' in items or '-drive' in items:
        raise SystemExit('NAC_QEMU_EXTRA may not override -loadvm/-kernel/-initrd/-drive')
    return items


def add_park_probe_hostfwd(argv):
    """Forward the guest bridge's probe port through this boot's user nic.

    The probe listener is bound INSIDE the guest on the stream address
    (0.0.0.0, i.e. reachable as the guest's own 10.0.2.15), so QEMU's
    hostfwd is the only way the host can dial it. Applies to the host-side
    gateway that owns slirp (diagnostic boots and, since 2026-11-29, the
    interactive guest-booted viewer); a -loadvm boot restores into the
    vehicle's own socket-mode networking and gets no forward (the harness owns
    that transport instead). Host port == guest port so one number names the
    transport on both sides.
    """
    nic_i = argv.index('-nic') + 1 if '-nic' in argv else -1
    if nic_i < 0 or not argv[nic_i].startswith('user'):
        return argv
    if (os.environ.get('NAC_RT_STREAM_PARK') or '1') == '0':
        return argv
    if 'hostfwd=' in argv[nic_i]:
        return argv
    p = park_probe_port_default()
    # Fail BEFORE spawning QEMU when the probe port is already taken. QEMU binds
    # the hostfwd on the WILDCARD address, so a 127.0.0.1-only probe misses a
    # listener another lane already has on *:p (home-fleet m28, 2026-11-29: the
    # check passed, QEMU then died with "Could not set up host forwarding rule
    # 'tcp::5605-:10.0.2.15:5605'"). Probe the same address QEMU uses.
    # Skipped when NAC_QEMU_ARGV_DRY=1 (tests and dry runs build argv without
    # ever launching, so they must not depend on the host's live port state).
    import socket as _socket
    for addr in (() if os.environ.get('NAC_QEMU_ARGV_DRY') == '1'
                 else ('0.0.0.0', '127.0.0.1')):
        probe = _socket.socket(_socket.AF_INET, _socket.SOCK_STREAM)
        try:
            # no SO_REUSEADDR: we are asking whether the port is FREE, and
            # SO_REUSEADDR would make the bind succeed against TIME_WAIT and
            # (on some systems) overlapping wildcard binds.
            probe.bind((addr, p))
        except OSError:
            raise SystemExit(
                f'park probe port {p} is already taken on {addr} by another '
                f'process (another lane?). Set NAC_RT_STREAM_PARK_PORT to a '
                f'free port; this run declared NAC_QEMU_SLOT='
                f'{os.environ.get("NAC_QEMU_SLOT", "?")}.')
        finally:
            probe.close()
    # The forward must target the GUEST's own slirp address (rt-start.sh puts
    # eth0 on 10.0.2.15), not 10.0.2.2 -- that is slirp's host alias, so
    # forwarding to it just loops back to the host.
    # It is needed MOST on a -loadvm boot: the restored bridge parks with its
    # probe listener inside the guest, and the park exists precisely because a
    # restored socket cannot be trusted. resume-1 (2026-11-29) had no forward
    # at all and the probe was refused on 5805.
    out = list(argv)
    out[nic_i] = argv[nic_i] + f',hostfwd=tcp::{p}-:{GUEST_SLIRP_ADDR}:{p}'
    return out


def qemu_argv(qemu, run_dir, initrd, dtb, nic=None, tablet=True, serial='stdio',
              rootfs_sd=None):
    """The one QEMU argument list; the diagnostic lane passes only the first five.

    Defaults reproduce the diagnostic lane exactly (user-mode NIC, USB tablet on
    usb-bus.3, stdio serial, the SD rootfs opened snapshot=on). The stock lane
    passes the same values: its sidecar streams frames over slirp, so it needs
    the NIC, and it keeps the tablet reserved so a viewer can inject input.
    """
    nic = 'user,model=imx.enet' if nic is None else nic
    sd = ROOTFS_SD if rootfs_sd is None else rootfs_sd
    # Host -> guest forwarding for the parked-capture release (instant boot).
    # A guest-booted viewer owns the slirp, so the bridge's probe listener
    # (bound in the guest) is only dialable from the host through hostfwd.
    # Added by add_park_probe_hostfwd() AFTER -loadvm is known, so a loadvm
    # boot never gets a host/target-mismatched forward.
    # Boot-bench knobs (issue #1): board-rt.dtb declares cpu@0..3 (i.MX6 Quad),
    # so -smp up to 4 is legitimate; defaults reproduce the lane exactly.
    smp = os.environ.get('NAC_RT_SMP') or '1'
    tcg_thread = os.environ.get('NAC_RT_TCG_THREAD') or 'multi'
    # Per-guest RAM budget. Default 1G: on the owner Mac (24 GiB, 10 cores)
    # the measured host cost of one idle-but-booting TCG guest is roughly
    # 1.2-1.6 GiB RSS, so 10 guests fit in a ~20 GiB budget with margin;
    # NAC_RT_MEM can lower a single lane (e.g. 512M) for denser ramps.
    mem = os.environ.get('NAC_RT_MEM') or '1G'
    tb_size = os.environ.get('NAC_RT_TB_SIZE')
    if not re.fullmatch(r'[1-9][0-9]?', smp):
        raise SystemExit(f'NAC_RT_SMP must be 1..99, got {smp!r}')
    if tcg_thread not in ('multi', 'single'):
        raise SystemExit(f'NAC_RT_TCG_THREAD must be multi|single, got {tcg_thread!r}')
    if not re.fullmatch(r'[0-9]+[MG]', mem):
        raise SystemExit(f'NAC_RT_MEM must look like 1G/2048M, got {mem!r}')
    # TCG translation-block cache in MiB (QEMU -accel tcg,...,tb-size=N). The
    # default is QEMU's own; only an explicit, bounded value is forwarded.
    accel = f'tcg,thread={tcg_thread}'
    if tb_size:
        if not re.fullmatch(r'[1-9][0-9]{0,3}', tb_size) or not 1 <= int(tb_size) <= 4096:
            raise SystemExit(f'NAC_RT_TB_SIZE must be 1..4096 (MiB), got {tb_size!r}')
        accel += f',tb-size={tb_size}'
    argv = [qemu, '-M', 'sabrelite', '-accel', accel,
            '-smp', smp, '-m', mem,
            '-device', 'loader,addr=0x02098000,data=0x349,data-len=4',
            '-display', 'none', '-monitor', 'none', '-nic', nic,
            '-qmp', f'unix:{run_dir / "qmp.sock"},server=on,wait=off', '-serial', serial,
            '-kernel', str(IMG / 'zImage'), '-dtb', str(dtb), '-initrd', str(initrd),
            '-append', kernel_args()]
    if sd is not False:
        overlay = disk_overlay()
        if overlay is not None:
            # Instant-boot path: the SD slot is a persistent qcow2 overlay
            # backed by the read-only firmware image (backing files are opened
            # read-only by QEMU), so savevm/loadvm have a writable image to
            # keep their internal snapshot in and the base is never written.
            argv += ['-drive', f'file={overlay},if=none,id=nacroot,format=qcow2',
                     '-device', 'sd-card,drive=nacroot,bus=sd-bus']
        else:
            # The firmware SD image is only ever opened read-only + snapshot=on.
            argv += ['-drive', f'file={sd},if=none,id=nacroot,format=raw,snapshot=on',
                     '-device', 'sd-card,drive=nacroot,bus=sd-bus']
    if tablet and os.environ.get('NAC_RT_NO_TABLET') == '1':
        # Boot-bench knob (issue #1 row 4): headless witnesses never inject
        # input, so the usb-tablet device can be dropped to measure its cost.
        tablet = False
    if tablet:
        argv += USBTABLET
    extra = extra_sd()
    if extra is not None:
        # Read-only by construction: QEMU refuses writes and the guest mounts
        # it ro.  Never `snapshot=on` here: the image is an input, not a disk.
        argv += ['-drive', f'file={extra},if=none,id=nacextra,format=raw,readonly=on',
                 '-device', f'usb-storage,drive=nacextra,bus={extra_sd_bus()}']
    loadvm = loadvm_tag()
    if loadvm is not None:
        # Resume from an internal snapshot taken by a previous run of this
        # same overlay (see tools/instant_boot.py --mode create).
        argv += ['-loadvm', loadvm]
    return add_park_probe_hostfwd(argv) + qemu_extra_args()


def stock_argv(qemu, run_dir, image, init='init'):
    """Stock mode, thinned variant (no rootfs-sd at all).

    Not the default: kept for comparisons. Firmware images are read-only inputs
    (the initrd is read, the rootfs image is not opened so nothing can be
    written). Kept because the previous stock runs used them.
    """
    # 'none' is not a valid -nic value; that variant was never valid QEMU.
    return qemu_argv(qemu, run_dir, image, IMG / 'board-headless.dtb', rootfs_sd=False)


class SerialLog:
    """Captures the console while it is connected and remembers the tail.

    Used to wait for markers (initramfs prompt, the stock hand-off line) and to
    produce a log of the boot even when the serial pipe drops. A second session
    can call attach() on the saved tail (--serial-fifo) and re-read the markers
    of the boot it produced.
    """

    TAIL = 1 << 18

    def __init__(self, log=None, initial=b''):
        self.log = log
        self.tail = initial[-self.TAIL:]
        self.received = len(self.tail)
        self.pipe_down = False
        self.lock = threading.Lock()

    def feed(self, data):
        with self.lock:
            if self.log is not None:
                self.log.write(data)
                self.log.flush()
            self.tail = (self.tail + data)[-self.TAIL:]
            self.received += len(data)

    def attach(self, data):
        """Continue from a saved console log (re-attach after a lost session)."""
        with self.lock:
            self.tail = (self.tail + data)[-self.TAIL:]
            self.received += len(data)

    def since(self, mark):
        """Bytes received since a prior `received` value (marker handshakes)."""
        with self.lock:
            head = self.received - len(self.tail)
            return self.tail[max(0, mark - head):]

    def contains(self, pattern):
        with self.lock:
            return re.search(pattern, self.tail) is not None

    def matches(self, pattern):
        with self.lock:
            return [m.group(0) for m in re.finditer(pattern, self.tail)]

    def wait(self, pattern, deadline, proc=None):
        while time.monotonic() < deadline:
            if self.contains(pattern):
                return True
            if proc is not None and proc.poll() is not None:
                return self.contains(pattern)
            time.sleep(0.25)
        return False

    def tail_text(self):
        with self.lock:
            return self.tail


def make_fifo(path):
    """Create a named pipe for --serial-fifo (idempotent, never clobbers)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if not stat.S_ISFIFO(path.stat().st_mode):
            raise RuntimeError(f'{path} exists and is not a FIFO')
        return path
    try:
        os.mkfifo(path, 0o600)
    except FileExistsError:
        pass
    return path


def add_serial_fifo(argv, fifo):
    """Add a second serial sink. QEMU drains a named pipe for every output
    chardev, so the console keeps working for stdio AND the FIFO log."""
    fifo = make_fifo(fifo)
    at = argv.index('-serial')
    return argv[:at + 1] + ['pipe:path=' + str(fifo)] + argv[at + 1:]


def _copy_serial(proc, console, serial_log, first_marker, stop):
    end = b''
    while True:
        try:
            data = os.read(proc.stdout.fileno(), 65536)
        except (OSError, ValueError):
            data = b''
        if not data:
            # EOF: QEMU closed the console or was stopped by us.
            serial_log.pipe_down = True
            stop.set()
            return
        serial_log.feed(data)
        if first_marker is not None and not stop.is_set():
            end = (end + data)[-256:]
            if re.search(first_marker, end):
                stop.set()


# One-character console probe: reads a file whose presence is the command's own
# effect ("PRESENT" = touch ran). Short on purpose (the UART entry line budget)
# so it can be combined with the command on one line.
CONSOLE_PROBE_DRY = 'test -e /tmp/nac-console-probe && echo PRESENT'
CONSOLE_PROBE_ARM = 'touch /tmp/nac-console-probe'


def _guest_command(command, chroot):
    """Wrap a local command file line for the guest shell."""
    if chroot:
        return 'chroot /mnt/root /bin/sh -c ' + shlex.quote(command)
    # Stock lanes: no chroot exists (nothing mounted /mnt/root); the stock
    # systemd rootfs IS the live filesystem at this point.
    return 'exec /bin/sh -c ' + shlex.quote(command)


class ConsoleAck:
    """Console-input acknowledgement from console growth (instant boot resume).

    A restored guest ("-loadvm") has NO initramfs shell prompt and the entry
    handshake never runs, so nothing proves the guest reads the console. Two
    states, both mechanical:

    * ``dry`` -- only a read-only probe is ever typed. Before it, the console
      reads exactly 0 bytes (observe it, do not assume: call ``arm()`` and wait
      for the 0-byte record). It proves delivery only if the output survives.
    * ``arm`` -- the probe is combined with one console-safe command whose effect
      is a file: `touch /tmp/nac-console-probe && test -e ... && echo PRESENT`.
      "PRESENT" on the console then acknowledges the probe byte (and thereby the
      whole input path) without relying on the kernel's input echo.

    A process's OWN output is the only proof it consumed input, so each dry
    probe is counted; the window closes on the first PRESENT line that follows
    its probe, and a zero-byte console (no output at all under a deadline) makes
    delivery UNKNOWN, never "delivered".
    """

    def __init__(self, run_dir, serial_log, out=None):
        self.run_dir = Path(run_dir)
        self.serial_log = serial_log
        self.out = out or sys.stdout
        self.t_probe = None
        self.t_present = None
        self.probes = 0
        self.state = "idle"
        self.console_bytes_at_probe = 0
        self.probe_line = None

    def at_zero(self):
        return self.serial_log is not None and self.serial_log.received == 0

    def probe(self, proc, arm=False, why="", delay=None):
        """Type one probe (dry, or armed = dry + one file-touch). Non-blocking."""
        if self.serial_log is None:
            self.state = "unavailable (no serial log)"
            return False
        if not self.at_zero():
            # A non-empty restored console would mean the guest DID write after
            # the load, so a dry probe is no longer the only option; the caller
            # decides what to do with a non-pristine console.
            self.state = "console-not-pristine"
            return False
        self.t_probe = time.monotonic()
        self.t_present = None
        self.probes += 1
        self.console_bytes_at_probe = self.serial_log.received
        line = (CONSOLE_PROBE_ARM + '; ' + CONSOLE_PROBE_DRY) if arm else CONSOLE_PROBE_DRY
        self.probe_line = line
        self.state = "armed" if arm else "dry"
        print(f'console-ack probe #{self.probes} armed={int(arm)} why={why or "-"} '
              f'console_bytes={self.console_bytes_at_probe}',
              file=self.out, flush=True)
        # Paced like every other console line (the UART drops bursts); this runs
        # once, and its evidence is the console, never the host's clock.
        send(proc, line, delay)
        return True

    def poll(self):
        """Advance once: 'present' / None (still pending)."""
        if self.t_probe is None or self.state not in ("dry", "armed"):
            return None
        if self.serial_log is not None and self.serial_log.contains(rb'PRESENT'):
            self.t_present = time.monotonic()
            self.state = "present"
            print(f'console-ack PRESENT after {self.t_present - self.t_probe:.2f}s '
                  f'(the guest console acknowledged the probe byte)',
                  file=self.out, flush=True)
            return "present"
        return None

    def timeout(self):
        if self.t_probe is not None and self.state in ("dry", "armed"):
            self.state = "silent"
            return "silent"
        return None

    def evidence(self):
        return {
            "probes": self.probes,
            "state": self.state,
            "armed": self.state in ("armed", "present"),
            "probe_line": self.probe_line,
            "console_bytes_at_probe": self.console_bytes_at_probe,
            "console_bytes_now": (self.serial_log.received
                                  if self.serial_log is not None else None),
            "present_after_s": (round(self.t_present - self.t_probe, 3)
                                if self.t_present and self.t_probe else None),
        }


def _watch_extra(proc, run_dir, chroot, delay):
    """Poll run_dir/extra.cmd and deliver every change to the guest shell.

    A command takes several seconds to enter the emulated UART. Reading and
    sending on the same thread used to drop a command that was overwritten
    while an older one was still being paced out. A small FIFO keeps every
    observed command, in order, without coalescing them.
    """
    extra = run_dir / 'extra.cmd'
    pending = queue.Queue()
    stop = object()

    def sender():
        while True:
            command = pending.get()
            if command is stop or proc.poll() is not None:
                return
            try:
                send(proc, _guest_command(command, chroot), delay)
            except (BrokenPipeError, OSError):
                return

    threading.Thread(target=sender, name='guest-extra-sender', daemon=True).start()
    stamp = None
    print(f'Optional guest command file: {extra}', flush=True)
    first = True
    while proc.poll() is None:
        # First poll is fast: a restore-time release command (stream unpark) or
        # an early witness command must not wait a full second.
        time.sleep(0.05 if first else 1)
        first = False
        try:
            observed = extra.stat().st_mtime_ns
        except FileNotFoundError:
            continue
        if observed != stamp:
            try:
                command = extra.read_text().strip()
            except OSError:
                continue
            if not command:
                # A writer may be mid-truncate; keep the old stamp and retry.
                continue
            stamp = observed
            pending.put(command)
    pending.put(stop)


def _shutdown(proc, reader):
    """Terminate one QEMU owned by this call (and only then)."""
    if proc.poll() is None:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
    if reader is not None:
        reader.join()
    if proc.stdin is not None:
        proc.stdin.close()
    if proc.stdout is not None:
        proc.stdout.close()


# The initramfs shell reads the entry line from the serial console; its input
# buffer is ~1024 bytes. A longer line is echoed up to the cap and then
# silently loses its tail, which reads as "serial echo stalled" and costs a
# whole boot (climate run6). Fail before QEMU starts instead.
ENTRY_LINE_LIMIT = 1015

# Tile/HOME diagnostic switches are typed as a short `export ...` preamble
# before the entry line instead of riding on it. The initramfs shell input
# buffer is ~1024 bytes per line; keeping these out leaves room for the entry
# itself (apps-m15/m21 lost boots at 1016-1019 bytes).
DIAG_ENV_PREFIXES = (
    # Combined WHD layout flags must fit alongside the slot ports and epoch.
    'NAC_RT_STATUSBAR_', 'NAC_RT_TRACE_HMI',
    'NAC_TILE_', 'NAC_RT_TILE_', 'NAC_HOME_', 'NAC_RT_RUNUP_',
    # Media provider fixture identity (device id / rows) is diagnostics data;
    # route it through the short export preamble so the entry line stays under
    # the serial buffer limit.
    'NAC_MMS_MOCK_',
    # HOME exit-139: keep the HMI crash-preload switch off the entry line too;
    # run4 already carries several NAC_RT_* keys and the serial cap is 1015.
    'NAC_RT_CRASH_PRELOAD',
    'NAC_RT_DBUS_WATCH', 'NAC_RT_DLT', 'NAC_RT_LUC_PROBE',
    # 2026-11-29 B5: the nav FDT fixture keys rode the entry line and pushed it
    # past the 1015-byte serial cap (23:17 run aborted pre-QEMU, 1036 bytes).
    'NAC_RT_NAV_FDT', 'NAC_RT_NAV_FDT_DIR', 'NAC_RT_NAV_FDT_SRC',
    # 2026-12-06 B5 follow-up: the nav open-spy switches are diagnostics too;
    # keeping them off the entry line protects the same 1015-byte budget.
    'NAC_RT_NAV_OPEN_SPY', 'NAC_RT_NAV_SPY_',
    # TH-NH-1: the holder resolver switch is a diagnostic key too; keep it
    # off the 1015-byte entry line.
    'NAC_RT_NAV_HOLDER_',
    # D6 phone lane (2026-12-07): the provider/sweep fixture values are
    # diagnostics data like the Media provider identity above. Prefixing the
    # whole NAC_PHONE_MOCK_ family keeps them off the serial line; the two
    # NAC_TILE_PHONE_* ones are already covered by 'NAC_TILE_'.
    'NAC_PHONE_MOCK_',
    # Drive run3 (2026-12-09): the mock-vehicle signal fixture is diagnostics
    # data and its NAC_MOCK_VEHICLE_SIGNALS value alone is ~140 bytes; the
    # drive card entry line was 1244 bytes against the 1015-byte serial cap.
    # The preamble is exported before the entry line, so the mocks still see
    # the same values.
    'NAC_MOCK_VEHICLE_',
)


def split_diag_env(assignments):
    """(preamble, inline): diagnostics typed as exports vs on the entry line."""
    preamble, inline = {}, {}
    for key, value in assignments.items():
        (preamble if key.startswith(DIAG_ENV_PREFIXES) else inline)[key] = value
    return preamble, inline


def diag_export_lines(preamble, limit=900):
    """`export K=V ...` lines, each short enough for the shell input buffer."""
    lines, current = [], 'export'
    for key, value in preamble.items():
        item = f' {key}={shlex.quote(value)}'
        if len(current) + len(item) + 1 > limit and current != 'export':
            lines.append(current)
            current = 'export'
        current += item
    if current != 'export':
        lines.append(current)
    return lines


def guest_entry_command(assignments):
    """The exact line the diagnostic lane types into the initramfs shell."""
    command = ('export PATH=/bin:/sbin:/usr/bin:/usr/sbin; ' +
               '[ -c /dev/null ] || /bin/mount -t devtmpfs devtmpfs /dev; ' +
               ' '.join(f'{k}={shlex.quote(v)}'
                        for k, v in assignments.items()) +
               ' /bin/sh /nac/enter-guest.sh &')
    if len(command) > ENTRY_LINE_LIMIT:
        raise SystemExit(
            f'guest entry line is {len(command)} bytes; the serial shell '
            f'accepts about {ENTRY_LINE_LIMIT}. Trim NAC_RT_*/NAC_MOCK_* env '
            '(the longest entries are listed first):\n  ' +
            '\n  '.join(f'{k}={v}' for k, v in sorted(
                assignments.items(),
                key=lambda kv: -(len(kv[0]) + len(kv[1])))[:8]))
    return command


# ---------------------------------------------------------- guest entry -----
# The diagnostic initramfs shell occasionally stops consuming serial input in
# the middle of the entry line (2026-11-28 smoke-1: console frozen at
# "/ # export P", the ~1 kB line never completed, the guest sat idle forever).
# The line is therefore typed in short echo-paced chunks: after every chunk the
# console must grow, the terminating newline must return a shell prompt, and the
# line is retried (up to ENTRY_ATTEMPTS) when the guest shows it did not land.
# Only a guest-side marker counts as success: NAC_ROOTFS_OK (enter-guest.sh
# mounted the SD rootfs) or the first rt-start marker.
ENTRY_ATTEMPTS = 3
ENTRY_CHUNK = 16
ENTRY_ECHO_TIMEOUT = 10.0        # per chunk: console must echo it
ENTRY_PROMPT_TIMEOUT = 25.0      # shell prompt after a newline / after the line
ENTRY_MARKER_TIMEOUT = 180.0     # rootfs probe + chroot under TCG
ENTRY_CANCEL_TIMEOUT = 5.0       # ^C + newline back to a clean prompt
ENTRY_MARKERS = tuple(re.compile(p) for p in (
    rb'NAC_ROOTFS_OK', rb'NAC_RT_NET_READY', rb'NAC_HMI_START_BEGIN'))


def _entry_prompt(serial_log, mark):
    return re.search(SHELL_PROMPT, serial_log.since(mark)) is not None


def _entry_wait_prompt(serial_log, mark, timeout, proc):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if _entry_prompt(serial_log, mark):
            return True
        if proc.poll() is not None:
            return False
        time.sleep(0.02)
    return _entry_prompt(serial_log, mark)


def _entry_wait_growth(serial_log, mark, wake, timeout, proc):
    """Wait until the console received `wake` new bytes after `mark` (echo)."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if serial_log.received - mark >= wake:
            return True
        if proc.poll() is not None:
            return False
        time.sleep(0.02)
    return serial_log.received - mark >= wake


def _entry_marker(serial_log, mark):
    for pattern in ENTRY_MARKERS:
        match = pattern.search(serial_log.since(mark))
        if match:
            return match.group(0).decode('ascii', 'replace')
    return None


def _entry_cancel(proc, serial_log):
    """Interrupt and clear a partially typed line, back to a clean prompt."""
    try:
        send_bytes(proc, b'\x03')
        time.sleep(0.2)
        send_bytes(proc, b'\n')
    except (BrokenPipeError, OSError):
        return
    _entry_wait_prompt(serial_log, serial_log.received, ENTRY_CANCEL_TIMEOUT, proc)


def send_guest_entry(proc, assignments, serial_log=None, out=None):
    """Type the diagnostic guest entry and prove the guest ran it.

    Returns True when a guest-side entry marker was seen, False when every
    attempt failed. The caller must treat False as a failed boot: the guest is
    sitting at an initramfs shell (no silent continuation).
    """
    if proc.stdin is None:
        return True
    # Only the acknowledged combined entry gets faster UART pacing.
    pace = ENTRY_PACE
    if (assignments.get('NAC_RT_MODE') == 'combined' and
            assignments.get('NAC_RT_FAST_BOOT') == '1'):
        pace = min(pace, 0.005)
    preamble, inline = split_diag_env(assignments)
    command = guest_entry_command(inline)
    payload = command.encode('ascii')
    if serial_log is None:  # legacy callers: one paced line, no handshake
        send_bytes(proc, payload + b'\n')
        return True
    log = out or sys.stdout

    def say(message):
        print(f'guest entry: {message}', file=log, flush=True)

    total = len(payload)
    for attempt in range(1, ENTRY_ATTEMPTS + 1):
        # 1. Pre-flight: a bare newline must earn a prompt, i.e. the serial
        #    input path is alive before the long line is committed.
        mark = serial_log.received
        send_bytes(proc, b'\n')
        if not _entry_wait_prompt(serial_log, mark, ENTRY_PROMPT_TIMEOUT, proc):
            say(f'attempt {attempt}/{ENTRY_ATTEMPTS}: no shell prompt after a '
                f'probe newline (serial input not responding)')
            _entry_cancel(proc, serial_log)
            continue

        # 2. Type the diag exports first (short lines, same echo pacing), so
        #    the entry line carries only what rt-start/hmi-start need inline.
        #
        # Echo check (2026-12-01, data-2026-12-01/f3-media-run3): "console grew"
        # is NOT proof the export arrived. Kernel USB/CI enumeration lines land
        # in the same window, so a growth check is satisfied while the shell has
        # swallowed the head of the line. Observed: the preamble
        #   `export NAC_TILE_MMS_MODE=mock NAC_RT_DLT=0 NAC_RT_TILE_LUC_SET_APP=1`
        # reached the guest as the bare tail `xport NAC_RT_DLT=0 ...`, the export
        # never ran, and Media's provider hook later read mode=off even though
        # the host passed mock. The lane still reported "guest confirmed the
        # entry", because the *entry* line had landed.
        #
        # So each preamble line is now verified against the guest itself: the
        # sent text is echoed by the shell, and the check requires the shell to
        # have executed it. Verification is structural, not textual, because the
        # echo can be interleaved arbitrarily by kernel output.
        export_failed = False
        for line in diag_export_lines(preamble):
            exp_payload = line.encode('ascii')
            exp_mark = serial_log.received
            exp_sent = 0
            for start in range(0, len(exp_payload), ENTRY_CHUNK):
                chunk = exp_payload[start:start + ENTRY_CHUNK]
                send_bytes(proc, chunk, pace)
                exp_sent = start + len(chunk)
                if not _entry_wait_growth(serial_log, exp_mark, 1,
                                          ENTRY_ECHO_TIMEOUT, proc):
                    export_failed = True
                    break
                exp_mark = serial_log.received
            if export_failed:
                say(f'attempt {attempt}/{ENTRY_ATTEMPTS}: diag export echo '
                    f'stalled after {exp_sent}/{len(exp_payload)} bytes')
                break
            exp_mark = serial_log.received
            send_bytes(proc, b'\n')
            if not _entry_wait_prompt(serial_log, exp_mark,
                                      ENTRY_PROMPT_TIMEOUT, proc):
                export_failed = True
                say(f'attempt {attempt}/{ENTRY_ATTEMPTS}: diag export line '
                    f'not accepted')
                break
            # Confirm in the guest that the export really took effect.
            #
            # EVERY name on the line is checked, not just the last one. Checking
            # only the last was a real false pass (run5: the console showed only
            # NAC_DIAG_EXPORT_OK_NAC_RT_TILE_LUC_SET_APP=1 - the line's LAST
            # name - while NAC_TILE_MMS_MODE, its FIRST name, had been swallowed,
            # so the provider still read mode=off). A swallowed head always
            # loses the earliest names, so the first name is the one that must
            # be proven.
            names = re.findall(r'([A-Z][A-Z0-9_]*)=', line)
            values = dict(re.findall(r'([A-Z][A-Z0-9_]*)=([^ "\']*)', line))
            for name in names:
                want = values.get(name, '').encode()
                probe = 'echo NAC_DIAG_EXPORT_OK_' + name + '="${' + name + '}"'
                # Mark BEFORE sending: the prompt this probe produces must be
                # searched after the token, never from a mark taken later.
                token_mark = serial_log.received
                send_bytes(proc, probe.encode('ascii') + b'\n', pace)
                deadline = time.monotonic() + ENTRY_PROMPT_TIMEOUT
                # The value matters: an empty value is exactly what a swallowed
                # export produces. The shell does NOT keep our quotes: busybox
                # ash prints `TOKEN=<value>` (measured, run4/run5 consoles), so
                # match the bare value or a quoted one.
                if want:
                    pattern = re.compile(rb'NAC_DIAG_EXPORT_OK_' +
                                         name.encode() + rb'="?' +
                                         re.escape(want) + rb'"?\s')
                else:
                    pattern = re.compile(rb'NAC_DIAG_EXPORT_OK_' +
                                         name.encode() + rb'=[^\s]+')
                ok_token = False
                while time.monotonic() < deadline:
                    # Search only what arrived AFTER this probe was sent: the
                    # whole tail would match a token from an earlier attempt and
                    # "confirm" an export that never executed.
                    if pattern.search(serial_log.since(token_mark)):
                        ok_token = True
                        break
                    if proc.poll() is not None:
                        ok_token = bool(pattern.search(serial_log.since(token_mark)))
                        break
                    time.sleep(0.05)
                if not ok_token:
                    say(f'attempt {attempt}/{ENTRY_ATTEMPTS}: diag export '
                        f'{name} did not take effect in the guest '
                        f'(expected {name}={want.decode(errors="replace")!r}; '
                        f'preamble line was not executed)')
                    export_failed = True
                    break
                # Drain the prompt the probe echoed (bounded, not fatal: the
                # token above already proved this name).
                _entry_wait_prompt(serial_log, token_mark,
                                   ENTRY_PROMPT_TIMEOUT, proc)
            if export_failed:
                break
        if export_failed:
            _entry_cancel(proc, serial_log)
            continue

        # 3. Type the entry line in echo-paced chunks; advance only when the
        #    console shows the previous chunk arrived.
        mark = serial_log.received
        sent = 0
        stalled = False
        for start in range(0, total, ENTRY_CHUNK):
            chunk = payload[start:start + ENTRY_CHUNK]
            send_bytes(proc, chunk, pace)
            sent = start + len(chunk)
            if not _entry_wait_growth(serial_log, mark, 1, ENTRY_ECHO_TIMEOUT, proc):
                stalled = True
                break
            mark = serial_log.received
        if stalled:
            say(f'attempt {attempt}/{ENTRY_ATTEMPTS}: serial echo stalled after '
                f'{sent}/{total} bytes; discarding the partial line')
            _entry_cancel(proc, serial_log)
            continue

        # 3. Terminate the line. A new prompt proves a complete line was
        #    accepted by the shell (the entry itself runs in the background).
        mark = serial_log.received
        send_bytes(proc, b'\n')
        if not _entry_wait_prompt(serial_log, mark, ENTRY_PROMPT_TIMEOUT, proc):
            say(f'attempt {attempt}/{ENTRY_ATTEMPTS}: entry newline not accepted '
                f'(console still at the partial line); retrying')
            _entry_cancel(proc, serial_log)
            continue

        # 4. Wait for guest proof. A completed line means enter-guest.sh is
        #    running (SD probe can take a while); never type it twice.
        marker = _entry_marker(serial_log, mark)
        if marker is None:
            deadline = time.monotonic() + ENTRY_MARKER_TIMEOUT
            while time.monotonic() < deadline:
                marker = _entry_marker(serial_log, mark)
                if marker is not None or proc.poll() is not None:
                    break
                time.sleep(0.1)
        if marker is not None:
            say(f'attempt {attempt}/{ENTRY_ATTEMPTS}: guest confirmed the entry '
                f'({marker}) after {total} bytes')
            return True
        say(f'attempt {attempt}/{ENTRY_ATTEMPTS}: line accepted but no guest entry '
            f'marker within {ENTRY_MARKER_TIMEOUT:.0f}s; not retyping it')
        return False
    say(f'guest entry did not reach the guest after {ENTRY_ATTEMPTS} attempts')
    return False


def boot(qemu, run_dir, assignments, diagnostics, stock_init=False, *,
         stock_image=None, serial_fifo=None, sidecar=False, chroot_cmd=True,
         sidecar_timeout=1800, shell_init=False, stdout=None, stderr=None):
    """Boot one guest; returns QEMU's exit status.

    stock_image set:  the stock lane on emulator-rt/images/rt-stock.cpio.gz.
    stock_init True:  the thin stock boot used before this lane (firmware
                      initramfs, no SD image, serial logging only).
    otherwise:        the diagnostic lane, argv and guest entry unchanged.

    stdout/stderr default to the process' own; a test may pass StringIO to
    inspect the messages without booting anything.
    """
    out = stdout or sys.stdout
    qmp = run_dir / 'qmp.sock'
    console = run_dir / 'console.log'
    errors = run_dir / 'qemu-stderr.log'
    if qmp.exists():
        raise RuntimeError(f'{qmp} already exists; use a fresh run directory')
    if stock_image is not None:
        stock_image = Path(stock_image)
        if not stock_image.is_file():
            raise RuntimeError(f'{stock_image} is missing; build it first with '
                               f'"python3 tools/prepare_rt.py" (pack_stock_initrd)')
        # Same device model as the diagnostic lane: slirp NIC for the sidecar's
        # frame/input stream, USB tablet reserved, SD rootfs snapshot=on.
        cmd = qemu_argv(qemu, run_dir, stock_image, IMG / 'board-headless.dtb')
        mode = 'stock-lane'
        wait_marker = STOCK_HANDOFF
    elif stock_init:
        cmd = stock_argv(qemu, run_dir, IMG / 'earlyaudio-dynamic-emmc.cpio')
        mode = 'thin-stock'
        wait_marker = STOCK_HANDOFF
    else:
        cmd = qemu_argv(qemu, run_dir, RT / 'rt.cpio.gz', IMG / 'board-rt.dtb')
        # Diagnostic lane only: the initramfs must drop to our busybox shell so
        # enter-guest.sh can mount/chroot the SD rootfs. Stock lanes keep the
        # firmware initramfs default (/sbin/init -> systemd).
        cmd[cmd.index('-append') + 1] += ' rdinit=/bin/sh'
        mode = 'diagnostic'
        wait_marker = SHELL_PROMPT
    if serial_fifo:
        # Keep the console readable after this session: QEMU writes the same
        # bytes to the FIFO as to stdio (both consumers must keep reading).
        cmd = add_serial_fifo(cmd, serial_fifo)
    env = dict(os.environ, TMPDIR=str(run_dir))
    # Console opens are exclusive: never clobber a previous run's evidence.
    log_fd = console.open('xb')
    err = errors.open('xb')
    serial_log = SerialLog(log_fd)
    stop = threading.Event()
    proc = None
    reader = None
    try:
        # Diagnostic lane needs a writable stdin: send_guest_entry() types the
        # guest entry there. Stock lanes have no shell, so they use DEVNULL.
        proc = subprocess.Popen(cmd, cwd=FW, env=env,
                                stdin=subprocess.PIPE if mode == 'diagnostic' else subprocess.DEVNULL,
                                stdout=subprocess.PIPE, stderr=err,
                                start_new_session=True)
        reader = threading.Thread(target=_copy_serial,
                                  args=(proc, console, serial_log, wait_marker, stop),
                                  daemon=True)
        reader.start()
        print(f'QEMU pid {proc.pid}; {mode} lane', file=out, flush=True)
        print(f'Console: {console}\nQMP: {qmp}', file=out, flush=True)
        if mode == 'diagnostic' and loadvm_tag():
            # -loadvm resumes the guest deep inside rt-start.sh: the initramfs
            # shell prompt never appears on the fresh console and the guest
            # entry must NOT be sent again (the lane is already running), so
            # only the extra.cmd diagnostics loop stays.
            print(f'loadvm {loadvm_tag()!r}: resumed guest, not re-sending the guest entry',
                  file=out, flush=True)
            # Console path to a parked capture: BEFORE cutting this off, record
            # whether the restored console is pristine (0 bytes). If it is, one
            # read-only dry probe goes out first -- a console that was silent
            # when a read-only line arrived and answers afterwards proves the
            # input path, whereas the old write-ahead `rm -f` could remove the
            # park WITHOUT ever reading (resume-1: the command was typed and the
            # parked bridge stayed parked). Only when that silent-in, silent-out
            # window is over is the real mailbox command armed.
            ack = ConsoleAck(run_dir, serial_log, out)
            dry_limit = float(os.environ.get('NAC_CONSOLE_PROBE_DRY_S', '20'))
            # Wait (bounded) for the console to READ as 0 bytes before probing:
            # "pristine" must be observed, not assumed to have been reached yet.
            pristine_deadline = time.monotonic() + 2.0
            while not ack.at_zero() and time.monotonic() < pristine_deadline:
                if proc.poll() is not None:
                    break
                time.sleep(0.05)
            ack.probe(proc, arm=False, why='restored console pristine')
            while ack.poll() is None and time.monotonic() - ack.t_probe < dry_limit:
                if proc.poll() is not None:
                    break
                time.sleep(0.1)
            if ack.state == 'dry':
                ack.timeout()
            print(f'console-ack dry window state={ack.state} '
                  f'console_bytes={serial_log.received}', file=out, flush=True)
            (run_dir / 'console-ack.json').write_text(
                json.dumps(ack.evidence(), indent=2) + '\n')
            if ack.state != 'present':
                ack.probe(proc, arm=True, why='dry probe unanswered; arm the file probe')
            if diagnostics:
                # The armed probe doubles as one console-safe command whose
                # effect (the marker file) is checked by the bridge's own
                # NAC_RT_STREAM_UNPARKED marker inside the guest HMI log.
                stage = run_dir / 'extra.cmd'
                try:
                    if not stage.exists() or not stage.read_text().strip():
                        stage.write_text('rm -f /tmp/nac/stream-park; ' + CONSOLE_PROBE_ARM + '\n')
                        print('capture barrier: staged the console release + arm probe',
                              file=out, flush=True)
                except OSError:
                    pass
                _watch_extra(proc, run_dir, True, .015)
            return proc.wait()
        if mode == 'diagnostic':
            print('waiting for initramfs shell', file=out, flush=True)
            deadline = time.monotonic() + 480
            while not stop.wait(.5):
                if proc.poll() is not None:
                    raise RuntimeError(f'QEMU exited ({proc.returncode}); see {errors}')
                if time.monotonic() > deadline:
                    raise RuntimeError(f'initramfs shell timed out; see {console}')
            if not send_guest_entry(proc, assignments, serial_log, out):
                raise RuntimeError(
                    'guest entry did not reach the initramfs shell (serial input '
                    f'stalled or the shell rejected the line); see {console}')
            print('Guest entry launched', file=out, flush=True)
            if diagnostics:
                _watch_extra(proc, run_dir, True, .015)
            return proc.wait()
        # Stock lanes: systemd owns the console; markers only.
        handoff = serial_log.wait(wait_marker, time.monotonic() + 900, proc)
        print(f'stock hand-off line {"seen" if handoff else "NOT seen"}',
              file=out, flush=True)
        if diagnostics:
            # extra.cmd without chroot: a stock guest has no /mnt/root.
            threading.Thread(target=_watch_extra,
                             args=(proc, run_dir, False, .015),
                             daemon=True).start()
        return _wait_stock(proc, serial_log,
                           expect_sidecar=bool(stock_image is not None and sidecar),
                           timeout=sidecar_timeout, out=out, shell_init=shell_init)
    finally:
        if proc is not None:
            # stdin may be a closed pipe in a stock lane; guard the close.
            try:
                _shutdown(proc, reader)
            except OSError:
                pass
        elif reader is not None:
            reader.join()
        log_fd.close()
        err.close()
        print_stock_summary(console, out)


def _run_sidecar(serial_log, timeout, out):
    """Watch one stock-lane boot's markers while QEMU runs (no QMP needed)."""
    deadline = time.monotonic() + timeout
    ready = False
    while time.monotonic() < deadline:
        if serial_log.contains(STOCK_READY):
            ready = True
            break
        time.sleep(1)
    for line in serial_log.matches(STOCK_SUMMARY)[-1:]:
        print(line.decode('utf-8', 'replace'), file=out, flush=True)
    if not ready:
        print(f'sidecar did not report NAC_STOCK_SIDECAR_READY within {timeout}s',
              file=out, flush=True)
    return ready


def _wait_stock(proc, serial_log, expect_sidecar, timeout, out, shell_init):
    """Keep QEMU alive (it is the lane) while the stock markers are printed."""
    if shell_init and not expect_sidecar:
        # S0: the init shim starts the sidecar before it execs the firmware
        # initramfs init / systemd; its nearest console marker is the
        # initramfs-init hand-off line.
        serial_log.wait(STOCK_HANDOFF, time.monotonic() + timeout, proc)
    if expect_sidecar:
        if not _run_sidecar(serial_log, timeout, out):
            print('the guest keeps running; re-read this boot later with: '
                  'python3 tools/qemu_rt3.py --reattach --run-dir <dir>',
                  file=out, flush=True)
    return proc.wait()


def print_stock_summary(console, out=None):
    """Print the sidecar summary a finished/stopped stock boot left on disk."""
    out = out or sys.stdout
    console = Path(console)
    if not console.is_file():
        return None
    summary = STOCK_SUMMARY.findall(console.read_bytes())
    if not summary:
        return None
    line = summary[-1].decode('utf-8', 'replace')
    print('sidecar summary: ' + line, file=out, flush=True)
    return line


# ------------------------------------------------------------------ re-attach
def reattach(console, follow_seconds=0, out=None):
    """Read a stock lane's markers out of a saved console log. No QEMU started.

    A session whose serial data was lost leaves its console log behind; this
    re-reads the boot's markers (initramfs hand-off, sidecar stages, summary)
    instead of booting again. With follow_seconds > 0 a growing log (a boot
    still running behind a --serial-fifo) is followed for that long first.
    """
    out = out or sys.stdout
    console = Path(console)
    if not console.is_file():
        raise RuntimeError(f'{console} is missing; nothing to re-attach')
    deadline = time.monotonic() + follow_seconds
    seen = console.stat().st_size
    while time.monotonic() < deadline:
        time.sleep(2)
        size = console.stat().st_size
        if size == seen:
            break
        seen = size
        data = console.read_bytes()
        if STOCK_SUMMARY.search(data) or STOCK_READY.search(data):
            break
    return read_stock_markers(console, 're-attached console.log', out)


def read_stock_markers(console, label, out=None):
    """Order-insensitive contract check over a serial log on disk."""
    out = out or sys.stdout
    console = Path(console)
    data = console.read_bytes() if console.is_file() else b''
    if not data:
        print(f'STOCK WITNESS FAIL ({label}): {console} is empty', file=out)
        return 1
    stages = set()
    for line in data.split(b'\n'):
        text = line.strip().decode('utf-8', 'replace')
        if text.startswith('NAC_STOCK_SIDECAR_STAGE '):
            for field in text.split():
                if field.startswith('stage=') and field not in ('stage=',):
                    stages.add(field[len('stage='):])
    summary = STOCK_SUMMARY.findall(data)
    ready = STOCK_READY.search(data) is not None
    handoff = STOCK_HANDOFF.search(data) is not None
    failures = [m.decode('utf-8', 'replace') for m in STOCK_FAIL.findall(data)]
    missing = [name for name in SIDECAR_STAGES if name not in stages]
    ok = bool(ready and summary and handoff)
    print(('STOCK WITNESS PASS' if ok else 'STOCK WITNESS FAIL') +
          f' ({label}): handoff={bool(handoff)} sidecar_ready={ready} '
          f'summary={bool(summary)} stages={len(stages)}/{len(SIDECAR_STAGES)}',
          file=out)
    if missing:
        print(f'  missing sidecar stages: {missing}', file=out)
    for line in failures:
        print(f'  {line}', file=out)
    summary_text = summary[-1].decode('utf-8', 'replace') if summary else None
    if summary_text:
        print(f'  {summary_text}', file=out)
    return 0 if ok else 1


# ------------------------------------------------------------------ cli
def mode_label(args):
    if args.shell_init:
        return 'stock-lane (S0 shell init)'
    if args.stock_initrd:
        return 'stock-lane'
    if args.stock_init:
        return 'thin stock'
    return 'diagnostic'


def _stock_image_for(args):
    if args.shell_init:
        return RT / 'rt-stock.cpio.gz'
    if args.stock_initrd:
        return RT / 'rt-stock.cpio.gz'
    if args.stock_init:
        return None
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--run-dir', type=Path, help='private run directory (defaults to a fresh /tmp directory)')
    ap.add_argument('--console-commands', action='store_true', help='enable local extra.cmd guest diagnostics')
    ap.add_argument('--stock-init', action='store_true',
                    help='thin stock boot: firmware initramfs, no SD image, no sidecar (historical)')
    ap.add_argument('--stock-initrd', action='store_true',
                    help='stock-systemd lane: boot emulator-rt/images/rt-stock.cpio.gz')
    ap.add_argument('--shell-init', action='store_true',
                    help="stock lane with the S0 init shim (/nac-stock/init.sh) as /init")
    ap.add_argument('--diagnostics', action='store_true',
                    help='stock modes: extra.cmd loop WITHOUT chroot (diagnostic lane uses '
                         '--console-commands)')
    ap.add_argument('--no-stock-sidecar', action='store_true',
                    help="don't start /nac-stock/stock-sidecar.sh (plain stock systemd boot)")
    ap.add_argument('--sidecar-timeout', type=int, default=1800,
                    help='seconds to wait for NAC_STOCK_SIDECAR_READY (default 1800)')
    ap.add_argument('--serial-fifo', type=Path,
                    help='also write the console to this FIFO, so a later session can '
                         're-attach and read the boot markers (--reattach)')
    ap.add_argument('--reattach', action='store_true',
                    help='do NOT start QEMU: read the stock markers out of --run-dir/'
                         'console.log (a boot that already ran)')
    ap.add_argument('--reattach-timeout', type=int, default=300,
                    help='seconds a re-attached session keeps following a growing log')
    # Track the flags the caller actually passed, so validation can tell an
    # explicit CLI flag from an argparse/env default.
    explicit = {a for a in ('--diagnostics', '--console-commands', '--no-stock-sidecar',
                            '--sidecar-timeout', '--stock-init', '--stock-initrd',
                            '--shell-init', '--reattach', '--serial-fifo')
                if a in sys.argv}
    args = ap.parse_args()
    if args.reattach and not args.run_dir:
        ap.error('--reattach needs --run-dir')
    stock_modes = sum(bool(x) for x in (args.stock_init, args.stock_initrd, args.shell_init))
    if stock_modes > 1:
        ap.error('--stock-init, --stock-initrd and --shell-init are exclusive')
    stock_mode = stock_modes > 0
    if stock_mode and '--console-commands' in explicit:
        ap.error('--console-commands is only supported by the RT initramfs; '
                 'use --diagnostics for a stock boot')
    if not stock_mode and (explicit & {'--diagnostics', '--no-stock-sidecar',
                                       '--sidecar-timeout', '--shell-init'}):
        ap.error('--diagnostics/--no-stock-sidecar/--sidecar-timeout need a '
                 'stock mode (--stock-init, --stock-initrd or --shell-init)')
    if args.reattach:
        return reattach(args.run_dir / 'console.log', args.reattach_timeout)
    qemu = os.environ.get('NAC_QEMU') or shutil.which('qemu-system-arm') or '/opt/homebrew/bin/qemu-system-arm'
    run_dir = args.run_dir or Path(tempfile.mkdtemp(prefix='nac-rt-', dir='/tmp'))
    assignments = {'NAC_GUEST_ENTRY': os.environ.get('NAC_GUEST_ENTRY', 'rt-start.sh')}
    if not re.fullmatch(r'[A-Za-z0-9_.-]+\.sh', assignments['NAC_GUEST_ENTRY']):
        ap.error('NAC_GUEST_ENTRY must be a .sh basename')
    if os.environ.get('NAC_RT_MODE') not in (None, 'portal', 'probe', 'hmi', 'app', 'combined'):
        ap.error('NAC_RT_MODE must be portal, probe, hmi, app, or combined')
    for name in ('W', 'H', 'PORT', 'PROBE', 'SWAPS', 'LOGGER', 'MODE', 'TRACE_HMI', 'WELCOME_TEST', 'PEUGEOT_WELCOME', 'CAROUSEL_TEST', 'CAROUSEL_KEEP_OPEN', 'SUPPRESS_ONOFF', 'PAYLOAD_MENU', 'BRIDGE',
                 'NAVIGATE', 'NAV_TICK_MS', 'NAV_TTL_MS', 'PAYLOAD_RESTART', 'WHDSHELL',
                 'STATUSBAR_SHOW', 'STATUSBAR_REPARENT', 'STATUSBAR_SHARED_LAYOUT', 'SIDEBAR_FRAMES', 'ITEM_TREE', 'ITEM_TEXT', 'TIMEGROUP_PROBE', 'TEMPGROUP_PROBE', 'COMPOSE', 'WM_PLACE', 'APP', 'APPS', 'DBUS_TRACE',
                 'DATETIME_DISP', 'STATUSLINE_FORCE', 'CRASH_PRELOAD', 'MASTER_WAIT_ATTEMPTS', 'MASTER_WAIT_TIMEOUT_MS',
                 'AEC_DEBUG', 'AFW_NATIVE',
                 'SMP', 'TCG_THREAD', 'MEM',
                 'HMI_PORT', 'APP_PORT_BASE', 'REGREPLY', 'REGREPLY_EARLY',
                 'REGREPLY_SECS', 'SCREEN', 'SCREEN_DEBUG',
                 'SIDEBAR_SETTINGS_APP', 'GROUP_PLUGINS', 'COMBINED_HMI_WAIT',
                 'COMBINED_CAROUSEL_WAIT', 'HMI_TAIL', 'DLT',
                 'RADIO_AUDIO', 'RADIO_PORT', 'AUDIO_PORT',
                 'MOCK_VERBOSE', 'MOCK_NAV_NET', 'MOCK_NAV_STACK', 'MOCK_NAV_AUTOSTART',
                 'MOCK_NET_AUTOSTART', 'MOCK_NAV_NET_AUTOSHOW',
                 'SERVICES_D', 'APP_SERVICES', 'NSM_DRIVE', 'SENSORFW', 'PERSIST', 'PROFILE', 'PROFILE_MOCK', 'CEA',
                 'X11_GRAB', 'X11_STREAM', 'X11_GRAB_DELAY', 'LUC_DRIVE', 'LUC_PROBE', 'LUC_PROBE_SILENT', 'LUC_ONLY', 'LUC_SKIP_NSC', 'QPA_PLATFORM', 'NSC_DELAY', 'SYSTEMD_SHIM',
                 'SEED_LUC', 'SEED_LUC_UNIT', 'LUC_SESSION', 'LUC_SESSION_DELAY', 'APP_DIAG', 'APP_DIAG_DELAY', 'STAT_SPY', 'STAT_SPY_ALL',
                 'SEED_RCT', 'SEED_RCT_UNITS', 'SEED_RCT_NAV', 'SEED_RCT_FACTORY', 'PCL_FIXTURE', 'PCL_FIXTURE_APPS', 'PCL_PRIVACY_BYTE', 'PCL_PROFILE_NAMES',
                 # 2026-12-10 ICE-mode (opt-in): the Drive telecoding fixture
                 # switch and its operator-supplied payload bytes. Without the
                 # forward the seeder never runs and the knob is inert.
                 'DRIVE_OBC', 'PCL_ICE', 'PCL_ICE_HY_PRESENT_BYTE', 'PCL_ICE_TYPE_ENERGIE_BYTE',
                 # 2026-12-18 W89 OBC-mode (opt-in): the Drive OBC telecoding
                 # fixture switch (rct-factory-drive.itz + pcl-drive.txt,
                 # tools/pcl_fixture_spec.py DRIVE_OBC_KEYS). Without the
                 # forward the seeder never runs and the knob is inert.
                 'PCL_OBC',
                 # 2026-12-18 W90: opt-in WiFi HardwareCapValue=1 fixture
                 # (rct-factory-internet-wifi-hwcap.itz + VARIANTS byte 2 bit 0).
                 'PCL_WIFI_HWCAP',
                 # 2026-12-11 mms-closure (Wave 12): opt-in launch of the
                 # SHIPPED mms.service ExecStart (/usr/bin/mms) from
                 # services.d/18-mms-service.sh. The shipped unit is not in
                 # the multi-user closure (notes/re/
                 # media-mms-launch-2026-12-10.md), so without this forward
                 # the knob never reaches the guest and the boot stays in the
                 # proven provider_never_started state.
                 'MMS_SERVICE',
                 # 2026-12-11 mms-jukebox (Wave 22): opt-in read-only
                 # Manager.ListDevices probe after the ownership verdict
                 # (services.d/18-mms-service.sh). Without this forward the
                 # device probe never runs and ListDevices stays
                 # unobserved (Wave 16 Slot 8 returned empty).
                 'MMS_JUKEBOX_REG',
                 # 2026-12-11 mms-create (Wave 28): opt-in read-write
                 # Manager.CreateCustomDevice call (int32:2050 string:jukebox;
                 # signature (is) confirmed by the Wave 27 Slot 8 Introspect
                 # capture) followed by a read-only ListDevices, after the
                 # ownership verdict (services.d/18-mms-service.sh). Without
                 # this forward the create probe never runs and the knob is
                 # inert; the read-only MMS_JUKEBOX_REG probe is unaffected.
                 'MMS_CREATE_JUKEBOX',
                 # 2026-12-11 hit-probe (Wave 12 Settings lane): the bridge's
                 # opt-in passive hit observer (NAC_RT_HIT_PROBE=1) logs what
                 # the shipped QQuick scene graph has under a delivered
                 # release event. SettingsApp is an on-demand tile app, so
                 # without this forward the knob never reaches its
                 # environment: NAC_RT_NACI_RX/NAC_RT_INJECT land for
                 # (112, 670) but no NAC_RT_HIT line is ever logged.
                 'SETTINGS_TOUR', 'HIT_PROBE',
                 # Wave 3F (2026-12-18) media browsing rows: the bridge's
                 # opt-in stock focus/activate channel for the MediaApp tile
                 # (NAC_RT_MEDIA_TOUR=1, NAC_RT_APP_UNIT=media). Without this
                 # forward the knob never reaches the app environment and the
                 # delivered NACI clicks stay on the inert raw-mouse path.
                 'MEDIA_TOUR',
                 'TILE_LUC_SET_APP', 'DBUS_WATCH', 'DBUS_WATCH_SECS', 'FAKE_UNITS', 'SEED_HMI_LUC', 'SEED_HMI_LUC_UNIT', 'GROUP_DUMP', 'NAV_WAIT_SECS',
                 # 2026-12-07 REGRESSION FIX: restored (dropped by 485db123);
                 # these become NAC_RT_EXT_TEMP_AVAIL / NAC_RT_EXT_TEMP_WAIT.
                 'EXT_TEMP_AVAIL', 'EXT_TEMP_WAIT',
                 # B5 2026-12-06: opt-in pre-launch wait for the whole name
                 # set NavigationApp calls after MapMatchedPosition
                 # (mapviewer.Session, mapdataaccess.MapDataAccessControl).
                 'NAV_STACK_ALL',
                 'NAVCORE_MOCK', 'NAVCORE_MOCK_TRACE', 'NAVCORE_LAT', 'NAVCORE_LON',
                 # T-NAV-4: guest provider for the nav engine's
                 # ActiveUserProfileManager dependency.  Without the forward the
                 # hook never sees the switch and silently stays off.
                 'PROFILE_PROVIDER', 'PROFILE_PROVIDER_TRACE',
                 # T-NAV-4 second front: stage the factory data tree NavKitApp
                 # reads when no device is attached (emulator-fdt.txt).
                 'NAV_FDT', 'NAV_FDT_DIR', 'NAV_FDT_SRC',
                 'NAV_OPEN_SPY', 'NAV_SPY_REGISTRY',
                 # TH-NH-1: runtime libNavKit base/holder resolver + labelled
                 # holder fixture (merged REA verdict). Forwards the opt-in.
                 'NAV_HOLDER_BIND',
                 # nav run4 REGRESSION (found in run5 prep, 5c7e-fleet-
                 # nav-prebus): the trace switch was written to the guest diag
                 # file and exported by the launcher, but qemu_rt3 never
                 # forwarded it - run4 asked for NAC_RT_NAV_HOLDER_TRACE=pers
                 # and the preload still logged `TRACE pers=off fd04=off
                 # reason=switch_off` (the switch never arrived).
                 'NAV_HOLDER_TRACE',
                 # nav run5 (notes/re/nav-prebus-death-2026-12-07.md §7):
                 # the hang watchdog period and the stock reflection-port
                 # suffix.  Both are NAC_RT_NAV_* diagnostics, so they ride
                 # the short export preamble, never the 1015-byte entry line.
                 'NAV_HOLDER_WD', 'NAV_REFLECTION_SUFFIX',
                 'NAV_CANARY',
                 'PROFILE_PROVIDER_SOCK',
                 'TILE_MAX_APPS', 'TILE_WAIT_SECS', 'TILE_FAIL_FAST_SECS', 'TILE_CLIMATE_PORT',
                 'TILE_PORT_BASE',
                 'CLUSTER_W', 'CLUSTER_H', 'FAST_BOOT', 'DISPCFG', 'DISPMGR_WAIT', 'DISPMGR_EARLY',
                 'MASTER_EARLY', 'VERBOSE', 'VEHICLE', 'NO_EV', 'VEHICLE_KIND',
                 'MASTER_FAULT', 'MASTER_OWN_WAIT_SECS', 'MASTER_DUMP_EARLY_SECS',
                 # 2026-12-07 lead: B8 root-cause shims (fleet-b8-rootcause).
                 'MASTER_GATE', 'PROFILE_PROVIDER_MULTI',
                 'MASTER_DUMP_MAX', 'MASTER_DUMP_READY_WAIT_SECS', 'MASTER_MAPS_DUMP',
                 'MASTER_LIVENESS_SECS', 'MASTER_SVC_WAIT_SECS',
                 # Stock vehicle input node (opt-in): hmi-start loads oip/ntw.ko
                 # before the master so CommandReader can open /dev/vuc_key.
                 'VUC_KEY',
                 'VEHICLE_SOURCE', 'EV_ENABLED',
                 # instant-boot capture barrier: without this the guest never
                 # sees the knob and rt-start defaults it to 0, so the bridge
                 # cannot latch (smoke-8, 2026-11-29: the touch command was
                 # typed, the bridge never parked)
                 # post-restore release of a parked capture (no guest input):
                 # probe port on the host stream range, and the bridge's own
                 # release timer in seconds (0 = never, -1 = capture default)
                 'STREAM_PARK', 'STREAM_PARK_PORT', 'STREAM_PARK_AUTO_S'):
        key = 'NAC_RT_' + name
        if os.environ.get(key):
            assignments[key] = os.environ[key]
    # W2's documented mock knobs are deliberately not NAC_RT_-prefixed in the
    # hooks; forward them verbatim so a diagnostic run can disable the broker
    # round without editing the hook (NAC_MOCK_BROKER=0, rounds=0..5).
    for name in ('NAC_MOCK_BROKER', 'NAC_MOCK_BROKER_ROUNDS',
                 'NAC_STATUSLINE_FORCE_SECS', 'NAC_MOCK_VEHICLE_CLOCK',
                 'NAC_MOCK_VEHICLE_CLOCK_KICKS',
                 'NAC_MOCK_VEHICLE_POWERTRAIN', 'NAC_MOCK_VEHICLE_SIGNALS',
                 'NAC_MOCK_VEHICLE_VERBOSE', 'NAC_MOCK_VEHICLE_DEFAULT',
                 'NAC_MOCK_VEHICLE_TAGIDS',
                 # B3 push-vs-pull probe: send log, opt-in changed-value echo
                 # and the getSignals (pull) log. Mock-side diagnostics only;
                 # none of them changes what a consumer is given.
                 'NAC_MOCK_VEHICLE_LOG_SENDS', 'NAC_MOCK_VEHICLE_ECHO',
                 # 2026-12-07 lead: hmi-start.sh reads the BARE name, so the
                 # NAC_RT_-prefixed forward never reached it (inert >60s guard).
                 'NAC_MASTER_OWN_WAIT_SECS', 'NAC_MASTER_PRELOAD',
                 'NAC_MASTER_MOCK_WAIT_SECS', 'NAC_MASTER_LIVENESS_WATCH',
                 'NAC_MOCK_VEHICLE_ECHO_EVERY_MS', 'NAC_MOCK_VEHICLE_GETS',
                 # 2026-12-07 ext-temp run7 (zeron/fleet-exttemp-run7): the
                 # sensor-rename / peer-relisten knobs must reach the guest or
                 # the run measures nothing (must show ..._ARMED on console).
                 'NAC_MOCK_VEHICLE_SENSOR_RENAME',
                 'NAC_MOCK_VEHICLE_PEER_RELISTEN',
                 # 2026-12-10 drive observer: read-only peer-channel id
                 # observation in the mock; log-only, must reach the guest or
                 # the observer readout reports unobserved.
                 'NAC_MOCK_VEHICLE_OBSERVE',
                 # 2026-12-07 REGRESSION FIX (dropped by the 485db123 union
                 # merge): NAC_MOCK_EXT_TEMP_RAW is verbatim; the two
                 # NAC_RT_-prefixed knobs live in the prefixed list below.
                 'NAC_MOCK_EXT_TEMP_RAW',
                 'NAC_TILE_MASTER_LUC', 'NAC_W1_BROKER_HOOK', 'NAC_W1_ONCE',
                 # B21 (2026-12-09 climate-a2): NAC_W1_BROKER_SECS is pinned by
                 # the g2 lane env (g2_combined.LANE_ENV) and read BARE by
                 # 15-app-services.sh:37; only HOOK/ONCE were forwarded, so a
                 # lane's bound was silently replaced by the guest default.
                 'NAC_W1_BROKER_SECS',
                 'NAC_HOME_TRACE',
                 # Media content provider switch (nac-tile-apps.sh
                 # start_media_provider, persisted by hmi-start.sh into
                 # /tmp/nac-tile-diag.env). It was read in the guest but NEVER
                 # forwarded here, so every Media provider attempt measured
                 # mode=off/unset no matter what the host passed (data-fleet-2..7,
                 # 2026-12-01). It is a NAC_TILE_* name, not NAC_RT_*, so it
                 # needs an explicit entry in this verbatim list.
                 'NAC_TILE_MMS_MODE',

                 # Tile port window (B21, 2026-12-09 climate-a2). The host
                 # witnesses set the BARE NAC_TILE_PORT_BASE /
                 # NAC_TILE_CLIMATE_PORT, and nac-tile-apps.sh:91/99 reads
                 # exactly those names. Only the NAC_RT_-prefixed
                 # 'TILE_PORT_BASE' / 'TILE_CLIMATE_PORT' were listed, which
                 # emit NAC_RT_TILE_* -- names nothing in the guest reads. The
                 # climate bridge therefore dialled its slot-1 default 5562
                 # while the host listened on slot 6's 6062 (ECONNREFUSED, no
                 # climate stream frame).
                 'NAC_TILE_PORT_BASE', 'NAC_TILE_CLIMATE_PORT',
                 # The launcher's other bare bounds, same trap: the g2 lane
                 # pins NAC_TILE_MAX_APPS; the climate witness pins the two
                 # waits (the fast-fail default 3 s is shorter than this app's
                 # TCG exec).
                 'NAC_TILE_MAX_APPS', 'NAC_TILE_FAIL_FAST_SECS',
                 'NAC_TILE_CLIMATE_WAIT_SECS',

                 # Phone tile (D6) provider knobs, same trap as NAC_TILE_MMS_MODE
                 # above and measured again in phone run13 (2026-12-07): the
                 # lane passed NAC_TILE_PHONE_MODE=paired / _KEY_PROBE=1 and the
                 # mock fixture values, the guest console showed NONE of them,
                 # the launcher therefore read mode=off, no stand-in armed, and
                 # the run ended NO_DATA with zero NAC_TILE_PHONE_* /
                 # NAC_PHONE_* markers. DIAG_ENV_PREFIXES only classifies names
                 # already listed here (they ride the short export preamble and
                 # stay off the 1015-byte entry line); it never adds names.
                 'NAC_TILE_PHONE_MODE', 'NAC_TILE_PHONE_KEY_PROBE',
                 'NAC_TILE_PHONE_KEYS',
                 'NAC_PHONE_MOCK_DEVICE_CONNECTION', 'NAC_PHONE_MOCK_TYPE_SWEEP',
                 # The stand-in's own knobs the launcher reads; forwarding them
                 # keeps a diagnostic run from having to patch start_phone_provider.
                 'NAC_PHONE_MOCK_ACTIVATION', 'NAC_PHONE_MOCK_PHONES',
                 # Stack/readiness knobs (hfc + TelephonyService + bounded wait).
                 'NAC_TILE_PHONE_STACK', 'NAC_TILE_PHONE_READY_SECS',

                 # Media CAS data half: the fixture path/rows and the read-only
                 # open observer are guest-side switches. Without these entries
                 # the host passed them but the guest's extra.cmd shell never
                 # saw them (run1 measured fixture_ready=false / stat-spy off).
                 'NAC_TILE_MEDIA_CAS', 'NAC_TILE_MEDIA_CAS_SRC',
                 'NAC_TILE_MEDIA_CAS_DIR', 'NAC_TILE_MEDIA_CAS_DEVICE',
                 'NAC_TILE_STAT_SPY',
                 # Provider fixture identity: the CAS DB filename is the
                 # device id, so the mock's SDevice id must reach the guest too.
                 'NAC_MMS_MOCK_DEVICE', 'NAC_MMS_MOCK_TRACKS',
                 'NAC_MMS_MOCK_ALBUM', 'NAC_MMS_MOCK_ARTIST',
                 # Run media2-run1 measured value=0 in the guest: the
                 # NAC_MMS_MOCK_ prefix in DIAG_ENV_PREFIXES only classifies a
                 # name already in this list, it does not add new names.
                 'NAC_MMS_MOCK_ACTIVE_DEVICE',

                 # G6 WIFI.MgrService mock (emulator-rt/guest/services.d/
                 # 41-wifi-mock.sh + libNacWifiMock.so). Off unless
                 # NAC_WIFI_MOCK=1; the *_CODE knobs let one run falsify the
                 # WIFI_DBUS_T_* enum order instead of trusting it.
                 'NAC_WIFI_MOCK', 'NAC_WIFI_MOCK_VERBOSE', 'NAC_WIFI_MOCK_PUSH',
                 'NAC_WIFI_MOCK_WAIT',
                 'NAC_WIFI_MOCK_ENABLE_CODE', 'NAC_WIFI_MOCK_READY_CODE',
                 'NAC_WIFI_MOCK_DISABLE_CODE', 'NAC_WIFI_MOCK_AP_CODE',
                 'NAC_WIFI_MOCK_AP_OFF_CODE',
                 # W89 re-own discriminator (41-wifi-mock.sh): creates the
                 # NameOwnerChanged transition the shipped Qt 5.5
                 # QDBusServiceWatcher needs; a knob not forwarded here is
                 # measured "off" in the guest.
                 'NAC_WIFI_MOCK_REOWN', 'NAC_WIFI_MOCK_REOWN_WAIT',
                 'NAC_WIFI_MOCK_REOWN_POLL', 'NAC_WIFI_MOCK_REOWN_SETTLE',
                 'NAC_WIFI_MOCK_REOWN_APP_NAME',

                 'NAC_MMS_MOCK_TRACKS', 'NAC_MMS_MOCK_ALBUM', 'NAC_MMS_MOCK_ARTIST',
                 'NAC_TILE_MEDIA_SOURCES', 'NAC_TILE_MEDIA_SOURCES_X',
                 'NAC_TILE_MEDIA_SOURCES_Y', 'NAC_TILE_MEDIA_SELECT',
                 'NAC_TILE_MEDIA_SELECT_X', 'NAC_TILE_MEDIA_SELECT_Y',
                 'NAC_TILE_MEDIA_MOMENT_WAIT',
                 # Media stock-writer indexer switches
                 # (notes/re/media-stockwriter-2026-12-07.md): the launcher
                 # stages the jukebox tree and starts the SHIPPED indexer. Same
                 # rule as above - a knob read in the guest but not forwarded
                 # here is measured "off".
                 'NAC_TILE_MMS_INDEX', 'NAC_TILE_MMS_INDEX_UUID',
                 'NAC_TILE_MMS_INDEX_ARGS', 'NAC_TILE_MMS_INDEX_WAIT',
                 'NAC_TILE_MEDIA_JBX_SRC', 'NAC_TILE_MEDIA_JBX_ROOT',
                 # Guest->host DB transport (export only the named SQLite DB
                 # over the console, framed+checksummed): the switch and its
                 # bounds must reach the launcher or the run measures "off".
                 'NAC_TILE_MEDIA_DB_EXPORT', 'NAC_TILE_MEDIA_DB_EXPORT_MAX',
                 'NAC_TILE_MEDIA_DB_EXPORT_COPIES', 'NAC_TILE_MEDIA_DB_CHUNK',
                 # Stock-writer r2: the payload root and the mms config are
                 # resolved INSIDE the guest chroot now (r1 read /nac, which
                 # the chroot cannot see). Both are overridable so a test or a
                 # moved payload never needs a hook edit.
                 'NAC_TILE_PAYLOAD_ROOT', 'NAC_TILE_MMS_CONF',
                 'NAC_MMS_MOCK_WITH_INDEX',
                 'NAC_RT_RUNUP_HOLD', 'NAC_RT_RUNUP_HOLD_SECS',
                 'NAC_HOME_HKS', 'NAC_HOME_PROBE', 'NAC_HOME_SSW',
                 'NAC_HOME_EMIT', 'NAC_HOME_SSW_AUTO', 'NAC_HOME_VUC',
                 'NAC_HOME_FILTER_LOG',
                 'NAC_HOME_CMD_MODE', 'NAC_HOME_VUC_NODE',
                 'NAC_HOME_VUC_REQUIRE_FD', 'NAC_HOME_VUC_FALLBACK',
                 # 2026-12-08 B8 deterministic single-client ProfileManagement
                 # stub (notes/b8-det-2026-12-08.md). hmi-start.sh compares the
                 # BARE `${NAC_PROFILE_DET:-0}` and the stub getenv()s the same
                 # bare name, so the NAC_RT_-prefixed list cannot carry them:
                 # a 'PROFILE_DET' entry there emits NAC_RT_PROFILE_DET, which
                 # nothing in the guest reads, and the treatment arm silently
                 # measures the control (the run7/8 inert-knob class of bug).
                 # Same rule as NAC_MASTER_OWN_WAIT_SECS above.
                 'NAC_PROFILE_DET', 'NAC_PROFILE_MOCK_OP1_TICKS',
                 'NAC_PROFILE_MOCK_OP2_TICKS',
                 # B20: the app-log export override is read inside the guest by
                 # nac-evidence.sh app_log_paths (an empty value means "no
                 # tile", recorded as absent - never another tile's log).
                 'SIX_APP_LOG_TILE'):
        if os.environ.get(name) is not None:
            assignments[name] = os.environ[name]
    # T-CARPLAY-7: the CarPlay display-profile env, read inside the guest by
    # libNacCarPlayProfile.so (app lane, via rt-start.sh) and by report.sh
    # (stock lane). Validated with the same resolver the image builder uses, so
    # a typo fails here instead of silently describing the wrong display.
    carplay_vars = {k: os.environ[k] for k in CARPLAY_ENV_KEYS if os.environ.get(k)}
    if carplay_vars:
        sys.path.insert(0, str(ROOT / 'tools'))
        import carplay_profiles  # noqa: PLC0415 - host-side validator only
        resolved = carplay_profiles.resolve_profile(carplay_vars)
        if resolved['errors']:
            ap.error('invalid CarPlay profile env: ' + '; '.join(resolved['errors']))
        assignments.update(carplay_vars)
    # Host wall-clock epoch for the guest (the sabrelite RTC boots at 1970). The
    # bridge sets the guest clock once at the first frame so the WHD shell clock
    # and the guest logs carry real dates. Not a host env passthrough: always
    # computed here.
    assignments['NAC_RT_EPOCH'] = str(int(time.time()))
    if assignments.get('NAC_RT_SCREEN') not in (None, 'primary', 'cluster', 'all'):
        ap.error('NAC_RT_SCREEN must be primary, cluster, or all')
    for name, limit in (('W', 4096), ('H', 2160), ('PORT', 65535), ('SWAPS', 10000),
                        ('CLUSTER_W', 4096), ('CLUSTER_H', 2160)):
        value = assignments.get('NAC_RT_' + name)
        if value is not None and (not re.fullmatch(r'[0-9]{1,5}', value) or not 1 <= int(value) <= limit):
            ap.error(f'NAC_RT_{name} must be between 1 and {limit}')
    # Native tile navigation: opt-in switch plus its two pacing values. The
    # pacing values are bounded exactly like the bridge's own env parser
    # (10..1000 ms tick, 100..5000 ms request TTL) so a typo fails here rather
    # than in the guest.
    toggle = assignments.get('NAC_RT_NAVIGATE')
    if toggle is not None and toggle not in ('0', '1'):
        ap.error('NAC_RT_NAVIGATE must be 0 or 1')
    for name, low, high in (('NAV_TICK_MS', 10, 1000), ('NAV_TTL_MS', 100, 15000)):
        value = assignments.get('NAC_RT_' + name)
        if value is not None and (not re.fullmatch(r'[0-9]{1,5}', value) or not low <= int(value) <= high):
            ap.error(f'NAC_RT_{name} must be between {low} and {high}')
    bridge = os.environ.get('NAC_RT_BRIDGE')
    if bridge is not None and bridge not in ('default', 'diag'):
        ap.error('NAC_RT_BRIDGE must be default or diag')
    # Host-side instant-boot knobs: validate here so a typo fails before the
    # workspace lock is taken (qemu_argv validates again when building argv).
    try:
        disk_overlay()
        loadvm_tag()
    except SystemExit as exc:
        ap.error(str(exc))
    menu = assignments.get('NAC_RT_PAYLOAD_MENU')
    if menu is not None and menu not in ('0', '1', '2'):
        ap.error('NAC_RT_PAYLOAD_MENU must be 0, 1, or 2')
    # WHD shell: composite the car's 1920x720 geometry + bridge sidebars.
    shell = assignments.get('NAC_RT_WHDSHELL')
    if shell is not None and shell not in ('0', '1'):
        ap.error('NAC_RT_WHDSHELL must be 0 or 1')
    app_path = assignments.get('NAC_RT_APP')
    if app_path is not None and not re.fullmatch(r'/[A-Za-z0-9_./-]{1,120}', app_path):
        ap.error('NAC_RT_APP must be an absolute path with safe characters')
    for name in ('STATUSBAR_SHOW', 'STATUSBAR_REPARENT', 'STATUSBAR_SHARED_LAYOUT',
                 'SIDEBAR_FRAMES', 'ITEM_TREE', 'ITEM_TEXT', 'TIMEGROUP_PROBE',
                 'TEMPGROUP_PROBE',
                 'COMPOSE', 'WM_PLACE', 'DBUS_TRACE', 'SIDEBAR_SETTINGS_APP',
                 'HMI_TAIL', 'DLT', 'STATUSLINE_FORCE', 'DISPMGR_EARLY', 'MASTER_EARLY',
                 'DATETIME_DAEMON',
                 # 2026-12-12 visual parity: hmi-start.sh gates the
                 # DateTimeDisp PCL fixture (clock + temperature key seed,
                 # datetimedisp-seed.sh) on NAC_RT_DATETIME_DISP=1; without
                 # the forward the status line stays dark.
                 'DATETIME_DISP', 'STREAM_PARK',
                 'VERBOSE', 'EV_ENABLED', 'DRIVE_OBC',
                 # 2026-12-11 mms-closure: the hook compares exactly '1', so a
                 # typo (e.g. 'true') fails here, not silently in the guest.
                 'MMS_SERVICE',
                 # 2026-12-11 mms-jukebox: the hook compares exactly '1' for
                 # the opt-in ListDevices probe too.
                 'MMS_JUKEBOX_REG',
                 # 2026-12-11 mms-create: the hook compares exactly '1' for
                 # the opt-in CreateCustomDevice probe too.
                 'MMS_CREATE_JUKEBOX',
                 # 2026-12-11 hit-probe: nac_hit_probe_enabled() likewise
                 # accepts only exactly "1".
                 'SETTINGS_TOUR', 'HIT_PROBE'):
        value = assignments.get('NAC_RT_' + name)
        if value is not None and value not in ('0', '1'):
            ap.error(f'NAC_RT_{name} must be 0 or 1')
    # Parked-capture release path (instant boot): the probe port must be a real
    # unprivileged TCP port; the timer is whole seconds (0 disables, -1 = the
    # bridge's capture default). Validated here so a typo fails before boot.
    park_port = assignments.get('NAC_RT_STREAM_PARK_PORT')
    if park_port is not None and (not re.fullmatch(r'[0-9]{1,5}', park_port)
                                  or not 0 <= int(park_port) <= 65535):
        ap.error('NAC_RT_STREAM_PARK_PORT must be 0..65535')
    park_auto = assignments.get('NAC_RT_STREAM_PARK_AUTO_S')
    if park_auto is not None and (not re.fullmatch(r'-?[0-9]{1,4}', park_auto)
                                  or not -1 <= int(park_auto) <= 3600):
        ap.error('NAC_RT_STREAM_PARK_AUTO_S must be -1..3600')
    # Vehicle profile: fail here, not silently in the guest, when the knobs
    # contradict each other (NAC_RT_NO_EV=1 with an EV NAC_RT_VEHICLE).
    try:
        resolve_vehicle_profile(assignments.get('NAC_RT_VEHICLE'),
                                assignments.get('NAC_RT_NO_EV'))
    except VehicleProfileError as exc:
        ap.error(str(exc))
    kind = assignments.get('NAC_RT_VEHICLE_KIND')
    if kind is not None and kind not in ('auto', 'ice', 'bev', 'phev', 'hev'):
        ap.error('NAC_RT_VEHICLE_KIND must be auto, ice, bev, phev or hev')
    for name, low, high in (('MASTER_WAIT_ATTEMPTS', 1, 10000),
                            ('MASTER_WAIT_TIMEOUT_MS', 100, 60000)):
        value = assignments.get('NAC_RT_' + name)
        if value is not None and (not re.fullmatch(r'[0-9]{1,6}', value) or not low <= int(value) <= high):
            ap.error(f'NAC_RT_{name} must be between {low} and {high}')
    groups = assignments.get('NAC_RT_GROUP_PLUGINS')
    if groups is not None and groups not in ('internal', 'all'):
        ap.error('NAC_RT_GROUP_PLUGINS must be internal or all')
    # Payload-lane HMI supervision: opt-in, default off. rt-start.sh only starts
    # its restart loop (and only then passes the variable into the HMI env) when
    # this is exactly 1, so a typo fails here rather than silently enabling a
    # restart lane in the guest.
    restart = assignments.get('NAC_RT_PAYLOAD_RESTART')
    if restart is not None and restart not in ('0', '1'):
        ap.error('NAC_RT_PAYLOAD_RESTART must be 0 or 1')
    # Stock lane: the only knobs, all opt-in / default off. GALCORE_POLICY
    # defaults to observe (skip is the fast-fail policy the lane documents), and
    # the two subsystem switches are only meaningful with the sidecar.
    galcore = os.environ.get('NAC_RT_GALCORE_POLICY')
    if galcore is not None and galcore not in ('observe', 'skip'):
        ap.error('NAC_RT_GALCORE_POLICY must be observe or skip')
    for name in ('SIDECAR_STOP_SYSTEMD', 'SIDECAR_STACK_MASTER', 'SIDECAR_STUB_NSM'):
        value = os.environ.get(name)
        if value is not None and value not in ('0', '1'):
            ap.error(f'{name} must be 0 or 1')
    if not stock_mode and any(os.environ.get(name) for name in
                              ('SIDECAR_STOP_SYSTEMD', 'SIDECAR_STACK_MASTER',
                               'SIDECAR_STUB_NSM', 'NAC_RT_GALCORE_POLICY')):
        ap.error('SIDECAR_*/NAC_RT_GALCORE_POLICY only apply to the stock lane')
    if stock_mode:
        # The diagnostic switches describe rt-start.sh, which a stock boot never
        # runs: make that explicit rather than silently ignoring them.
        for name in ('NAC_RT_MODE', 'NAC_RT_TRACE_HMI', 'NAC_RT_PAYLOAD_MENU',
                     'NAC_RT_NAVIGATE', 'NAC_RT_PAYLOAD_RESTART', 'NAC_RT_CAROUSEL_TEST'):
            if os.environ.get(name):
                print(f'note: {name} is not used by the {mode_label(args)} boot '
                      '(rt-start.sh does not run; use the sidecar env instead)',
                      flush=True)

    def interrupt(signum, _frame):
        raise SystemExit(128 + signum)

    signal.signal(signal.SIGTERM, interrupt)
    stock_image = _stock_image_for(args)
    sidecar = stock_image is not None and not args.no_stock_sidecar
    try:
        # Fail on an over-long guest entry line BEFORE QEMU starts: the
        # serial shell silently drops the tail and the boot is wasted.
        _pre, _inline = split_diag_env(assignments)
        guest_entry_command(_inline)
        for _line in diag_export_lines(_pre):
            if len(_line) > ENTRY_LINE_LIMIT:
                raise SystemExit(f'diag export line too long: {len(_line)} bytes')
        # Do not concurrently run two ARM/TCG sessions for this project.
        # emulator-rt/images/ is gitignored and only exists in a workspace that
        # ran prepare_rt.py; a fresh agent worktree cannot open a lock there and
        # used to fail before booting anything. A missing image is a missing
        # build - say so (and name the build command) instead of an OSError.
        try:
            images_dir = RT
            images_dir.mkdir(parents=False, exist_ok=True)
        except FileNotFoundError:
            raise RuntimeError(
                f'{images_dir} is missing: this workspace has no guest runtime; '
                f'build it with "python3 tools/prepare_rt.py" (the firmware '
                f'images themselves are read-only)') from None
        with (RT / '.qemu-rt.lock').open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                raise RuntimeError('another qemu_rt3 session owns this workspace; close it first')
            # --console-commands is the diagnostic-lane name for the same
            # extra.cmd loop (the lane wraps commands with chroot /mnt/root);
            # --diagnostics is the stock-lane name (no chroot). Both used to be
            # read from args.diagnostics only, which silently disabled the
            # diagnostic lane's guest verification commands (all automated
            # witnesses pass --console-commands).
            return boot(qemu, run_dir, assignments,
                        args.console_commands or args.diagnostics,
                        stock_init=args.stock_init and stock_image is None,
                        stock_image=stock_image,
                        serial_fifo=args.serial_fifo,
                        sidecar=sidecar,
                        chroot_cmd=False if args.shell_init else True,
                        sidecar_timeout=args.sidecar_timeout,
                        shell_init=args.shell_init)
    except (RuntimeError, OSError) as exc:
        ap.exit(1, f'{exc}\n')
    except KeyboardInterrupt:
        return 130


if __name__ == '__main__':
    raise SystemExit(main())
