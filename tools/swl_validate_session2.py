#!/usr/bin/env python3
"""swl_validate_session2.py - SWL verifier probe, retry4: extra.cmd delivery.

ONE gated QEMU session. It boots the WITNESS lane (the qemu_rt3 diagnostic lane
with `rdinit=/bin/sh`, the entry every six_tile_witness run proves) and delivers
the SWL probe through the `extra.cmd` mailbox AFTER the boot, instead of typing
it into the 3-second initramfs window that retry3 could not hit:

    /bin/sh /tmp/nac/swl-probe.sh   (emulator-rt/guest/swl-probe.sh in /nac)

swl-probe.sh mounts the SWL transport image READ-ONLY and runs the opt-in
helper (emulator-rt/guest/nac-swl-validate-probe) once.

WHY THIS VARIANT (driver-A retry4, 2026-12-07)
  retry3 (tools/swl_validate_session.py) booted the STOCK firmware initramfs and
  typed the probe line inside `Unpacking initramfs` -> `Switching root`
  (3.05 s of guest time). It exited rc=5 `entry_line_not_accepted` with ZERO
  `NAC_SWL_` markers: the guest never echoed the whole line. The board's next
  discriminator was therefore a different CHANNEL, not another timed line:

    * boot the lane that is already proven (`rdinit=/bin/sh` -> initramfs shell
      -> the qemu_rt3.send_guest_entry handshake -> rt-start.sh);
    * once the guest is up, publish ONE command through the `extra.cmd`
      mailbox. qemu_rt3._watch_extra delivers it as
      `chroot /mnt/root /bin/sh -c '<text>'`, i.e. against the REAL firmware
      rootfs where the shipped libraries live, not the initramfs.

  The FLEET-BRIEF trap ("the guest shell stops consuming extra.cmd after the
  tile start") is a TILE-start trap; this lane starts no tile and its command
  text is a single ~450-byte line (the mailbox truncates long one-liners).

DELIVERY CONTRACT -- three guest statements, only the last one is a pass:

  1. `NAC_SWL_SESSION_READY rc=0 slot=<n>` -- the shell itself printed it. The
     console echoes input only after a newline and a static console never
     prints this line, so it is the mailbox liveness proof.
  2. `NAC_SWL_SESSION_BEGIN stage=probe delivered=<dir> media=<m>` -- the
     guest's own statement that it FOUND swl-probe.sh and is running it.
  3. `NAC_SWL_ENTRY_END helper_rc=<n> mount_ro=<0|1>` -- swl-probe.sh finished;
     tools/swl_validate_readout.py then classifies the §6.3 ladder.

  The probe text starts with `test -f .../swl-probe.sh && ... && exec`, and the
  guest probe script refuses a second run (`NAC_SWL_ENTRY_REDELIVER`), so a
  mailbox re-delivery after the probe started printing cannot call the stock
  verifier twice. Every harness failure is named on the console
  (`NAC_SWL_SESSION_FAIL reason=...`) and exits rc=5. No END marker is a
  no-claim, never a verdict.

HARD RULES
  * Never started directly: it runs *inside* the gate
    (`sh tools/qemu_gate.sh python3 -u tools/swl_validate_session2.py`), which
    is what enforces the slot and the port window.
  * It writes nothing outside --run-dir. The package image is attached with
    QEMU user-mode `readonly=on` and mounted `-o ro,noload` by the guest.
  * The QEMU argv is qemu_rt3's diagnostic lane argv (`qemu_argv` + the same
    `rdinit=/bin/sh` qemu_rt3.boot() appends), so the SD image keeps
    `snapshot=on` from the one source that defines it.
  * vehicle_tested=false / installable=false stand for every outcome.

QEMU / STREAM NOTE (read before the slot)
  The fleet grant is `NAC_RT_SMP=1`, and `qemu_rt3.qemu_argv` always adds
  `-nic user,model=imx.enet`, whose hostfwd (the stream park port) needs at
  least two guest CPUs. On this host `-smp 1` is therefore expected to abort
  QEMU BEFORE anything runs. The slot-9 command in the plan note above is kept
  byte-identical to the fleet grant and is UNVERIFIED here (offline package);
  `NAC_RT_SMP=2` (or `NAC_RT_STREAM_PARK` left at its default) is the standing
  fallback if QEMU refuses to start — never a verdict either way.

USAGE (inside the gate only)
  python3 tools/swl_validate_session2.py --run-dir <dir> [--deadline 1500]
                                         [--media PATH --pkg-image IMG]
Exit: 0 end marker seen · 3 bad input/preflight · 5 delivery/console failure.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

# Re-used machinery, imported by name: the entry handshake, the chunked writer
# and the console reader are the SAME objects the witness lane runs, so an
# offline test that shrinks their constants exercises this file's logic too.
from qemu_rt3 import (DIAG_ENV_PREFIXES, ENTRY_LINE_LIMIT, FW,  # noqa: E402
                      IMG, RT, SHELL_PROMPT, _guest_command, _watch_extra,
                      diag_export_lines, guest_entry_command, qemu_argv,
                      send_guest_entry)
from swl_validate_session import (Console, SOCKET_LIMIT, _wait_any,  # noqa: E402
                                  _wait_pattern)
import qemu_slots  # noqa: E402

# The pass marker: swl-probe.sh's own last line (grammar unchanged since run1).
END_RE = re.compile(rb"^NAC_SWL_(?:ENTRY|HELPER_BUILD)_END .*$", re.M)
# A probe failure line means the verifier was never reached. The session stops
# waiting on it; the readout classifies the record as a harness failure.
PROBE_FAIL_RE = re.compile(rb"^NAC_SWL_(?:ENTRY_FAIL|PROBE_DISABLED) .*$", re.M)
# Everything this file adds. The guest prints them; none of them is a verdict.
SESSION_READY_RE = re.compile(rb"^NAC_SWL_SESSION_READY rc=0 .*$", re.M)
SESSION_BEGIN_RE = re.compile(rb"^NAC_SWL_SESSION_BEGIN .*$", re.M)
SESSION_FAIL_RE = re.compile(rb"^NAC_SWL_SESSION_FAIL .*$", re.M)

# Candidate payload dirs inside the chroot. enter-guest.sh mounts the payload
# at /tmp/nac; swl-probe.sh also accepts /nac (and both are tried by the probe
# itself when no dir is given).
PROBE_DIRS = ("/tmp/nac", "/nac")
DEFAULT_MEDIA = "/media/swl-pkg/001315031692686757"
DEFAULT_PKG_IMAGE = ROOT / "emulator-rt/images/swl-pkg.ext4"

# qemu_rt3.SHELL_PROMPT is a bytes REGEX; Console.search treats plain bytes as
# a literal substring, so passing it raw can never match (2026-12-09 run C:
# the prompt was in console.log while the wait timed out). Compile it once.
SHELL_PROMPT_RE = re.compile(SHELL_PROMPT)

# The transport image is attached to QEMU user-mode as one read-only drive.
QEMU_PKG_DRIVE = "file={img},if=none,id=swlpkg,format=raw,readonly=on"
QEMU_PKG_DEVICE = ("-device", "virtio-blk-device,drive=swlpkg")

# Poller bookkeeping: qemu_rt3._watch_extra polls once per second, so a write
# is "consumed" (queued for the paced sender) a moment after it lands.
DEADLINE_POST = 30.0
# Guest-side answer budgets. Neither is evidence: both end in rc=5.
LIVENESS_TIMEOUT = 60.0      # SESSION_READY after the mailbox is proved alive
DELIVERED_TIMEOUT = 180.0     # SESSION_BEGIN after the probe command is posted
                             # (the paced writer's echo checks are starved by
                             # HMI boot output; 90 s cut a delivery mid-line)

# The diagnostic-lane switches this lane pins. Everything else stays at the
# fleet default: the HMI stack still runs inside the guest, and nothing here
# starts a TILE (the extra.cmd trap is a tile-start trap).
LANE_ENV = {
    "NAC_GUEST_ENTRY": "rt-start.sh",
    # app/HMI logging can flood the emulated UART and starve extra.cmd input
    "NAC_RT_HMI_TAIL": "0",
    # the helper's dlsOpenDLT() attempt needs a daemon to talk to
    "NAC_RT_DLT": "1",
}


# --------------------------------------------------------------------------
# The guest command (pure text: unit-tested, no QEMU)
# --------------------------------------------------------------------------
def probe_command(media=DEFAULT_MEDIA, calls="1", dlt_probe="1",
                  dirs=PROBE_DIRS, media_dev="", helper_preload="",
                  helper_ld_debug=""):
    """The exact text published to extra.cmd (one line, no newline).

    The mailbox wraps it as `chroot /mnt/root /bin/sh -c <shlex.quote(text)>`,
    so only SINGLE quotes would be re-quoted; the text below uses double
    quotes and braces for the shell's own grouping.

      set -- <dirs>; d=""; for c in "$@"; do [ -f "$c/swl-probe.sh" ] &&
        { d="$c"; break; }; done;
      if [ -z "$d" ]; then echo "NAC_SWL_SESSION_FAIL reason=probe_not_found ...";
      else echo "NAC_SWL_SESSION_BEGIN stage=probe delivered=$d media=<m>";
           NAC_SWL_VALIDATE_PROBE=1 NAC_SWL_MEDIA_PATH=<m> NAC_SWL_CALLS=<n>
           NAC_SWL_DLT_PROBE=<p> NAC_SWL_MEDIA_DEVICE=<dev>
           exec /bin/sh "$d/swl-probe.sh"; fi

    `NAC_SWL_MEDIA_DEVICE` is an optional device HINT for swl-probe.sh: inside
    the chroot udev is not running, so its LABEL scan can find nothing. The
    hint only saves the scan -- the mount must still come back `ro` from
    /proc/mounts or the probe fails closed.

    `helper_preload`/`helper_ld_debug` are retry4d-only, opt-in and empty by
    default: swl-probe.sh applies them to the HELPER process only (LD_PRELOAD
    for the crash reporter, LD_DEBUG for the loader/dependency trace). When
    both are empty the generated text is byte-identical to retry4c's.
    """
    extra = ""
    if helper_preload:
        extra += "NAC_SWL_HELPER_PRELOAD=%s " % helper_preload
    if helper_ld_debug:
        extra += "NAC_SWL_HELPER_LD_DEBUG=%s " % helper_ld_debug
    return (
        'M=NAC_SWL_SESSION; set -- {dirs}; d=""; for c in "$@"; do '
        '[ -f "$c/swl-probe.sh" ] && {{ d="$c"; break; }}; done; '
        'if [ -z "$d" ]; then echo '
        '"${{M}}_FAIL reason=probe_not_found dirs=$*"; '
        'else echo "${{M}}_BEGIN stage=probe delivered=$d media={media}"; '
        'NAC_SWL_VALIDATE_PROBE=1 NAC_SWL_MEDIA_PATH={media} '
        'NAC_SWL_CALLS={calls} NAC_SWL_DLT_PROBE={dlt} '
        'NAC_SWL_MEDIA_DEVICE={dev} {extra}'
        'exec /bin/sh "$d/swl-probe.sh"; fi'
    ).format(dirs=" ".join(dirs), media=media, calls=calls, dlt=dlt_probe,
             dev=media_dev, extra=extra)


def delivery_text(text):
    """What qemu_rt3._watch_extra actually types for one mailbox command."""
    return _guest_command(text, True)


def liveness_command(slot=0):
    """The mailbox liveness probe: the shell's own echo, nothing else.

    Short on purpose and side-effect free: it proves the guest reads the
    mailbox without touching the package or the probe script. It must be a
    real command: the mailbox delivers it to `/bin/sh -c`, so bare marker text
    was executed as a program name (`NAC_SWL_SESSION_READY: not found`) and the
    awaited line-start marker never appeared (2026-12-09 run C).
    """
    return "echo NAC_SWL_SESSION_READY rc=0 slot=%s" % slot


# --------------------------------------------------------------------------
# Host env / argv (pure: unit-tested, no QEMU)
# --------------------------------------------------------------------------
def lane_env(environ=None):
    """Host env for ONE lane, with the slot's stream ports derived correctly.

    qemu_slots.env_for_slot(slot) names only the HMI port; the combined lane
    (rt-start.sh) also reads `NAC_RT_PORTS` and `NAC_RT_MODE`. Without them a
    slot-9 gate assignment would still bind slot 1's 5555/5556. Every value
    stays inside the gate's own slot block; slot 0 keeps the legacy ports.
    """
    env = dict(os.environ if environ is None else environ)
    slot = qemu_slots.resolve_slot(env)
    if slot:
        env.update(qemu_slots.env_for_slot(slot))
        env.setdefault("NAC_RT_MODE", "combined")
        hmi = qemu_slots.port_for("hmi", slot)
        env.setdefault("NAC_RT_PORT", str(hmi))
        # rt-start's combined lane: one listener per NAC_RT_PORTS entry. The
        # apps list default is one app, so two ports cover it.
        env["NAC_RT_PORTS"] = ",".join(str(p) for p in (hmi, hmi + 1))
        # The launcher's base is the HMI port (media = base+1 .. climate =
        # base+7, matching rt-start.sh's default); hmi+1 shifted every tile.
        env["NAC_TILE_PORT_BASE"] = str(hmi)
    return env


# Bare (non-NAC_RT_) names the guest reads directly. The keep= prefixes below
# only forward NAC_RT_/NAC_TILE_/NAC_MOCK_, so an accepted bare knob used to be
# silently dropped (B15, 2026-12-09: the L1 SWL run booted the guest with
# `NAC_RT_PROFILE_MOCK_DET det=0 stock=1` although the host set
# NAC_PROFILE_DET=1). All are opt-in and default-off: a lane that does not set
# them gets exactly the same entry line as before.
BARE_GUEST_ENV = (
    # B8 deterministic profile stub: hmi-start.sh compares the bare name and
    # the stub getenv()s it (the same names qemu_rt3 forwards verbatim).
    "NAC_PROFILE_DET", "NAC_PROFILE_MOCK_OP1_TICKS",
    "NAC_PROFILE_MOCK_OP2_TICKS",
    # HOME input-line registration and the faithful vehicle frame.
    "NAC_HOME_SSW", "NAC_HOME_SSW_AUTO", "NAC_HOME_VUC",
    "NAC_HOME_FILTER_LOG", "NAC_HOME_EMIT",
)
# Accepted by the HOME witness on the HOST only (six_tile_witness.py reads it;
# notes/home-witness-2026-12-08.md §6: "a host/witness setting"). No guest
# reader exists, but a lane filter must never silently drop an accepted knob
# (the B15 bug class), so it is kept too -- it rides the NAC_HOME_ export
# preamble, not the 1015-byte entry line.
BARE_HOST_ENV = ("NAC_HOME_CMD_RETRIES",)


def build_lane_assignments(environ=None, slot=0):
    """The env the diagnostic guest entry passes to rt-start.sh."""
    out = dict(os.environ if environ is None else environ)
    out.update(LANE_ENV)
    if slot:
        out.update(qemu_slots.env_for_slot(slot))
    keep = ("NAC_RT_", "NAC_TILE_", "NAC_MOCK_")
    keep_bare = BARE_GUEST_ENV + BARE_HOST_ENV
    # Host-only knobs consumed by qemu_rt3.qemu_argv(): never type them into
    # the guest entry line (they would be inert there and eat the serial budget).
    host_only = {"NAC_RT_EXTRA_SD", "NAC_RT_EXTRA_SD_BUS"}
    return {k: v for k, v in out.items()
            if (k.startswith(keep) or k == "NAC_GUEST_ENTRY" or k in keep_bare)
            and k not in host_only}


def entry_is_sane(assignments):
    """(ok, detail): the entry line and every export fit the serial budget."""
    preamble, inline = {}, {}
    for key, value in assignments.items():
        (preamble if key.startswith(DIAG_ENV_PREFIXES) else inline)[key] = value
    try:
        line = guest_entry_command(inline)
    except SystemExit as exc:
        return False, "entry_line_too_long: %s" % exc
    for payload in diag_export_lines(preamble) + [line]:
        if len(payload) > ENTRY_LINE_LIMIT:
            return False, "line_too_long bytes=%d limit=%d" % (
                len(payload), ENTRY_LINE_LIMIT)
    return True, "entry_bytes=%d export_lines=%d" % (
        len(line), len(diag_export_lines(preamble)))


def append_rdinit(argv):
    """The diagnostic lane's ONE argv difference from qemu_argv().

    qemu_rt3.boot() does `cmd[cmd.index('-append') + 1] += ' rdinit=/bin/sh'`
    for the diagnostic lane (qemu_rt3.py:999); this file boots that same lane,
    so it applies the same string to the same item.
    """
    i = argv.index("-append")
    argv[i + 1] += " rdinit=/bin/sh"
    return argv


def boot_argv(qemu, run_dir, pkg_image, transport="virtio"):
    """The witness lane's argv + the package transport.

    virtio (default, retry4): one read-only virtio-blk drive appended here.
    usb (retry4c): qemu_rt3.qemu_argv attaches NAC_RT_EXTRA_SD as a read-only
    USB mass-storage drive, so nothing is appended here -- but the knob must
    name the same image this session preflighted, or the probe and the guest
    medium would disagree.
    """
    argv = append_rdinit(qemu_argv(qemu, run_dir, RT / "rt.cpio.gz",
                                   IMG / "board-rt.dtb", serial="stdio"))
    if transport == "usb":
        extra = os.environ.get("NAC_RT_EXTRA_SD")
        if not extra or Path(extra).resolve() != Path(pkg_image).resolve():
            raise SystemExit(
                "--pkg-transport usb needs NAC_RT_EXTRA_SD=<same file as "
                "--pkg-image> (qemu_rt3 attaches that knob)")
        return argv
    return argv + ["-drive", QEMU_PKG_DRIVE.format(img=Path(pkg_image))] + \
        list(QEMU_PKG_DEVICE)


def preflight_pkg(pkg_image):
    """(ok, reason, detail): the package image exists and is a non-empty file.

    Offline check only (no loop device, no mount): the guest's own
    `NAC_SWL_ENTRY_IMAGE`/`NAC_SWL_ENTRY_FAIL` lines are the runtime proof.
    """
    img = Path(pkg_image)
    if not img.is_file():
        return False, "pkg_image_missing path=%s" % img, ""
    size = img.stat().st_size
    if size <= 0:
        return False, "pkg_image_empty path=%s" % img, ""
    return True, "ok", "pkg_image=%s bytes=%d" % (img, size)


def check_run_dir(run_dir):
    """(ok, reason): fresh dir, unix-socket path under the 104-byte limit."""
    for name in ("console.log", "qmp.sock", "qemu-stderr.log", "extra.cmd"):
        if (run_dir / name).exists():
            return False, "run_dir_not_fresh path=%s" % (run_dir / name)
    n = len(str(run_dir / "qmp.sock"))
    if n > SOCKET_LIMIT:
        return False, "unix_socket_path_too_long len=%d limit=%d" % (n, SOCKET_LIMIT)
    return True, "ok"


def post_extra(run_dir, text):
    """Publish ONE command to the extra.cmd mailbox (atomic rename).

    qemu_rt3._watch_extra compares st_mtime_ns and queues every observed
    change, so the write must be one rename: a half-written file would be
    delivered as a truncated command. Returns the new stamp.
    """
    target = Path(run_dir) / "extra.cmd"
    staged = Path(run_dir) / ("extra.cmd.new.%d" % os.getpid())
    staged.write_text(text + "\n")
    os.replace(staged, target)
    return target.stat().st_mtime_ns


def mailbox_stamp(run_dir):
    """The mailbox's current mtime stamp, or None when there is no file."""
    try:
        return (Path(run_dir) / "extra.cmd").stat().st_mtime_ns
    except FileNotFoundError:
        return None


# --------------------------------------------------------------------------
# The delivery state machine (pure logic; the offline tests drive this)
# --------------------------------------------------------------------------
class ProbeDelivery:
    """Wait for the guest's own statements, in order, and name every failure.

    States: ready -> delivered -> end. `steps` maps a step name to a result:
    "ok", "fail" or "timeout". A caller loop supplies the sleeps and the
    process check, so the same object runs under live QEMU and under the
    simulated guest of tests/test_swl_session_extra_cmd.py.
    """

    def __init__(self, console, mark_ready, mark_probe):
        self.console = console
        self.mark_ready = mark_ready
        self.mark_probe = mark_probe
        self.steps = {}

    def _since(self, mark):
        return self.console.since(mark)

    def ready(self):
        if SESSION_READY_RE.search(self._since(self.mark_ready)):
            self.steps["ready"] = "ok"
            return "ok"
        self.steps["ready"] = "timeout"      # never a FAIL line: it is ours
        return "timeout"

    def begin(self):
        if SESSION_BEGIN_RE.search(self._since(self.mark_probe)):
            self.steps["begin"] = "ok"
            return "ok"
        if SESSION_FAIL_RE.search(self._since(self.mark_probe)):
            self.steps["begin"] = "fail"
            return "fail"
        self.steps["begin"] = "timeout"
        return "timeout"

    def end(self):
        # Order matters: a probe that fails prints its FAIL line AND its END
        # line, so the FAIL verdict is decided first. The session's rc is 0
        # only when the guest's own END is present AND no FAIL preceded it.
        if PROBE_FAIL_RE.search(self._since(self.mark_probe)):
            self.steps["end"] = "fail"
            return "fail"
        if END_RE.search(self._since(self.mark_probe)):
            self.steps["end"] = "ok"
            return "ok"
        self.steps["end"] = "timeout"
        return "timeout"

    def verdict(self):
        """(rc, reason): the session's exit code and its console reason."""
        st = self.steps
        if st.get("ready") != "ok":
            return 5, "mailbox_no_answer"
        if st.get("begin") == "fail":
            return 5, "probe_not_started"
        if st.get("begin") != "ok":
            return 5, "probe_delivery_timeout"
        if st.get("end") == "ok":
            return 0, "end_marker"
        if st.get("end") == "fail":
            return 5, "probe_failure"
        return 5, "no_end_marker"


# --------------------------------------------------------------------------
# The gated session
# --------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run-dir", type=Path, help="run directory (default: fresh /tmp)")
    ap.add_argument("--deadline", type=int,
                    default=int(os.environ.get("NAC_SWL_DEADLINE", "1500")))
    ap.add_argument("--entry-timeout", type=int, default=180,
                    help="seconds to wait for the initramfs prompt before failing")
    ap.add_argument("--media", default=os.environ.get("NAC_SWL_MEDIA_PATH"))
    ap.add_argument("--media-dev", default=os.environ.get("NAC_SWL_MEDIA_DEVICE"))
    ap.add_argument("--calls", default=os.environ.get("NAC_SWL_CALLS"))
    ap.add_argument("--dlt-probe", default=os.environ.get("NAC_SWL_DLT_PROBE"))
    ap.add_argument("--pkg-image", default=os.environ.get("NAC_SWL_PKG_IMAGE"))
    ap.add_argument("--pkg-transport", choices=("virtio", "usb"),
                    default=os.environ.get("NAC_SWL_PKG_TRANSPORT", "virtio"),
                    help="virtio: drive appended by this session (retry4); "
                         "usb: qemu_rt3 attaches NAC_RT_EXTRA_SD")
    ap.add_argument("--helper-preload",
                    default=os.environ.get("NAC_SWL_HELPER_PRELOAD"),
                    help="retry4d: LD_PRELOAD for the helper process only "
                         "(e.g. /tmp/nac/libNacCrash.so); default off")
    ap.add_argument("--helper-ld-debug",
                    default=os.environ.get("NAC_SWL_HELPER_LD_DEBUG"),
                    help="retry4d: LD_DEBUG for the helper process only "
                         "(e.g. libs); default off")
    args = ap.parse_args(argv)

    media = args.media or DEFAULT_MEDIA
    pkg_image = Path(args.pkg_image) if args.pkg_image else DEFAULT_PKG_IMAGE
    ok, why, pkg_detail = preflight_pkg(pkg_image)
    if not ok:
        print("SWL_SESSION_FAIL reason=%s (no QEMU started)" % why, flush=True)
        return 3

    run_dir = args.run_dir or Path(tempfile.mkdtemp(prefix="nac-swl2-", dir="/tmp"))
    run_dir.mkdir(parents=True, exist_ok=True)
    ok, reason = check_run_dir(run_dir)
    if not ok:
        print("SWL_SESSION_FAIL reason=%s" % reason, flush=True)
        return 3
    console_path = run_dir / "console.log"

    env = lane_env()
    slot = qemu_slots.resolve_slot(env)
    assignments = build_lane_assignments(env, slot)
    sane, sane_detail = entry_is_sane(assignments)
    if not sane:
        print("SWL_SESSION_FAIL reason=boot_entry_budget detail=%r (no QEMU started)"
              % sane_detail, flush=True)
        return 3

    code = probe_command(media, args.calls or "1",
                         args.dlt_probe if args.dlt_probe is not None else "1",
                         media_dev=args.media_dev or "",
                         helper_preload=args.helper_preload or "",
                         helper_ld_debug=args.helper_ld_debug or "")
    if "\n" in code:
        print("SWL_SESSION_FAIL reason=probe_command_multiline", flush=True)
        return 3

    qemu = (env.get("NAC_QEMU") or shutil.which("qemu-system-arm")
            or "/opt/homebrew/bin/qemu-system-arm")
    qargv = boot_argv(qemu, run_dir, pkg_image, args.pkg_transport)

    print("SWL_SESSION_BEGIN run_dir=%s deadline=%d mode=extra_cmd slot=%s "
          "transport=%s %s probe_bytes=%d guest_bytes=%d"
          % (run_dir, args.deadline, slot, args.pkg_transport, sane_detail,
             len(code), len(delivery_text(code))), flush=True)
    print("SWL_SESSION_PKG %s" % pkg_detail, flush=True)
    print("SWL_SESSION_ARGV " + " ".join(qargv), flush=True)
    print("SWL_SESSION_PROBE_TEXT " + delivery_text(code), flush=True)

    errlog = run_dir / "qemu-stderr.log"
    t0 = time.monotonic()
    proc = subprocess.Popen(qargv, cwd=FW,
                            env=dict(env, TMPDIR=str(run_dir)),
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=errlog.open("wb"), start_new_session=True)
    streamed = {"bytes": 0}
    console = Console()

    def pump():
        # os.read() returns as soon as ANY bytes are available; a buffered
        # proc.stdout.read(n) blocks until n bytes or EOF, so the console file
        # stayed empty for the whole run and every console wait timed out
        # (2026-12-09 run C, both attempts: 0 bytes live, 25372 at termination).
        fd = proc.stdout.fileno()
        with console_path.open("wb") as out:
            while True:
                chunk = os.read(fd, 65536)
                if not chunk:
                    return
                out.write(chunk)
                out.flush()
                streamed["bytes"] += len(chunk)
                sys.stdout.buffer.write(chunk)
                sys.stdout.buffer.flush()

    threading.Thread(target=pump, name="swl2-console-pump", daemon=True).start()

    # The mailbox poller starts only AFTER the entry handshake: qemu_rt3's own
    # handshake types into the same serial line, and two paced writers would
    # interleave bytes.
    mailbox = {"thread": None, "stamp": None}

    def mailbox_post(text):
        """Post one command and return True once it is written.

        The poller (qemu_rt3._watch_extra) watches the file's mtime by
        itself; there is no host-side consumption signal to compare against.
        The previous wait compared against a stamp that was never updated, so
        it always timed out after 30 s even though the guest received and ran
        the command (2026-12-09 run C: the probe markers were in the console
        while the session said mailbox_write_not_consumed). The guest markers
        (SESSION_READY / SESSION_BEGIN / END) are the consumption proof.
        """
        if mailbox["thread"] is None:
            mailbox["thread"] = threading.Thread(
                target=_watch_extra, args=(proc, run_dir, True, .015),
                name="swl2-extra-sender", daemon=True)
            mailbox["thread"].start()
        mailbox["stamp"] = post_extra(run_dir, text)
        return True

    def await_step(fn, timeout):
        """Poll a ProbeDelivery step until it decides or the timeout ends."""
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            result = fn()
            if result != "timeout":
                return result
            if proc.poll() is not None:
                return fn()          # final read of whatever arrived
            time.sleep(0.25)
        return fn()

    rc, how = 5, "unknown"
    stop_feed = None
    try:
        # 1. The initramfs shell prompt -- the witness lane's own boot mark.
        if not _wait_pattern(console, console_path, SHELL_PROMPT_RE, 0,
                             args.entry_timeout, proc):
            print("SWL_SESSION_FAIL reason=no_initramfs_prompt (nothing typed)",
                  flush=True)
            return 5
        print("SWL_SESSION_BOOT_MARK seen=1 after_s=%d"
              % int(time.monotonic() - t0), flush=True)

        # send_guest_entry()/ProbeDelivery poll serial_log.since(mark), but the
        # session file is only fed by whoever calls Console.read_new(). In
        # qemu_rt3.boot() a reader thread does that; here nothing did, so the
        # handshake could never see the shell's answer (2026-12-09 run C:
        # three "serial input not responding" attempts while the prompts
        # arrived). One feeder owns read_new() from the boot mark on.
        stop_feed = threading.Event()

        def feed_console():
            while not stop_feed.is_set():
                console.read_new(console_path)
                time.sleep(0.02)

        threading.Thread(target=feed_console, name="swl2-console-feed",
                         daemon=True).start()

        # 2. The witness entry: the qemu_rt3 handshake itself, confirmed by a
        #    guest-side marker (NAC_ROOTFS_OK / NAC_RT_NET_READY / ...).
        if not send_guest_entry(proc, assignments, console, sys.stdout):
            print("SWL_SESSION_FAIL reason=guest_entry_not_confirmed "
                  "(rt-start.sh never reported a marker)", flush=True)
            return 5

        # 3. Mailbox liveness: the shell must print SESSION_READY itself.
        delivery = ProbeDelivery(console, console.received, None)
        mailbox_post(liveness_command(slot))
        await_step(delivery.ready, LIVENESS_TIMEOUT)
        if delivery.steps.get("ready") != "ok":
            print("SWL_SESSION_FAIL reason=mailbox_no_answer (extra.cmd was "
                  "written; the guest never printed SESSION_READY)", flush=True)
            return 5
        print("SWL_SESSION_MAILBOX alive=1 after_s=%d"
              % int(time.monotonic() - t0), flush=True)

        # 4. The probe. The judged window starts at the post, so an END line
        #    from any earlier console text can never count.
        delivery.mark_probe = console.received
        if not mailbox_post(code):
            print("SWL_SESSION_FAIL reason=mailbox_write_not_consumed (the "
                  "probe command never reached the poller's queue)", flush=True)
            return 5
        begin = await_step(delivery.begin, DELIVERED_TIMEOUT)
        if begin != "ok":
            rc, how = delivery.verdict()
            print("SWL_SESSION_FAIL reason=%s (the mailbox-delivered command "
                  "never printed SESSION_BEGIN)" % how, flush=True)
            return 5
        print("SWL_SESSION_PROBE_DELIVERED after_s=%d"
              % int(time.monotonic() - t0), flush=True)

        # 5. Guest proof: swl-probe.sh's own END marker, or its FAIL line.
        remaining = max(1.0, t0 + args.deadline - time.monotonic())
        await_step(delivery.end, remaining)
        rc, how = delivery.verdict()
    except (BrokenPipeError, OSError) as exc:
        rc, how = 5, "serial_pipe_down:%s" % exc
    finally:
        if stop_feed is not None:
            stop_feed.set()
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        try:
            proc.stdin.close()
        except OSError:
            pass
        print("SWL_SESSION_END rc=%d reason=%s console_bytes=%d elapsed_s=%d"
              % (rc, how, streamed["bytes"], int(time.monotonic() - t0)),
              flush=True)
    return rc


if __name__ == "__main__":
    sys.exit(main())
