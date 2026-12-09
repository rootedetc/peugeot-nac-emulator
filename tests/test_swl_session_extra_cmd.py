"""Offline tests for the SWL retry4 mailbox delivery session
(tools/swl_validate_session2.py). No QEMU, no guest.

Why this file exists: driver-A retry3 (initramfs window) ended rc=5
`entry_line_not_accepted` with zero `NAC_SWL_` markers. Retry4 boots the
witness lane and posts the probe through the `extra.cmd` mailbox instead, so
what must be pinned is the DELIVERY contract:

  * the text that reaches the guest is one shell-safe line (the mailbox wraps
    it in `chroot /mnt/root /bin/sh -c <quote>` and truncates long lines);
  * a guest timeline where the mailbox is consumed prints READY -> BEGIN ->
    END and the session accepts it;
  * every timeline where it is NOT consumed (tile-like starvation, a probe
    that never starts, a probe that fails, a truncated mailbox) is rc=5 with
    a named reason and NO claimed ACCEPT row;
  * the QEMU argv keeps the witness lane (rdinit=/bin/sh, snapshot=on) and the
    package drive is read-only;
  * the slot's stream ports never fall back to slot 1's 5555/5556.

The simulated guest is a small state machine; it proves the HOST side only.
"""
import os
import shlex
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import swl_validate_session2 as S  # noqa: E402
import swl_validate_readout as R  # noqa: E402
import swl_validate_session as S1  # noqa: E402

MEDIA = '/media/swl-pkg/001315031692686757'
END = b'\r\nNAC_SWL_ENTRY_END helper_rc=0 mount_ro=1\r\n'


class SimGuest:
    """A line-oriented guest shell behind a lossy mailbox.

    `consume`   -- whether the shell polls extra.cmd at all (False models the
                   FLEET-BRIEF tile-start trap);
    `deliveries`-- how many mailbox posts reach the shell before it stops
                   reading (1 models a truncated/short mailbox: the liveness
                   probe arrives, the probe command does not);
    `probe`     -- 'ok' | 'silent' | 'fail' | 'notfound' for the probe command;
    `stale_end` -- put an END line on the console BEFORE anything is typed, to
                   prove it can never be counted.
    """

    def __init__(self, consume=True, deliveries=99, probe='ok',
                 stale_end=False):
        self.console = S.Console()
        self.consume = consume
        self.deliveries = deliveries
        self.probe = probe
        self.posts = []            # raw command texts the shell got
        self.redelivered = 0
        self.probing = False
        self.stopped = False
        if stale_end:
            self.console.feed(END)

    # -- process-ish surface -------------------------------------------------
    def poll(self):
        return None

    # -- the mailbox ---------------------------------------------------------
    def post(self, text):
        self.posts.append(text)
        if not self.consume or len(self.posts) > self.deliveries:
            return                  # the shell never reads this one
        if 'NAC_SWL_SESSION_READY' in text:
            # The real mailbox delivers the text to `/bin/sh -c`, so the
            # marker must come from the command's own echo (2026-12-09: bare
            # marker text was executed as a program name and never printed).
            self.console.feed(b'\r\nNAC_SWL_SESSION_READY rc=0 slot=9\r\n')
            return
        if 'swl-probe.sh' in text:
            if self.probing:
                self.redelivered += 1
                return
            self.probing = True
            if self.probe == 'notfound':
                self.console.feed(b'\r\nNAC_SWL_SESSION_FAIL reason='
                                  b'probe_not_found dirs=/tmp/nac /nac\r\n')
                return
            self.console.feed(b'\r\nNAC_SWL_SESSION_BEGIN stage=probe '
                              b'delivered=/tmp/nac media=' + MEDIA.encode() + b'\r\n')
            # swl-probe.sh re-delivery guard would answer this, not the shell.
            if self.probe == 'ok':
                # A realistic run: swl-probe.sh prints every ENTRY_* line, the
                # stock block lands only through the (UNVERIFIED) DLT path, and
                # the stdout pole 'MediaHeader processing status' follows the
                # helper's held stdout. Both stdout rows are what the readout
                # can always see in this lane.
                self.console.feed(b'NAC_SWL_ENTRY_BEGIN probe=1 media=' +
                                  MEDIA.encode() + b'\r\n')
                self.console.feed(b'NAC_SWL_ENTRY_IMAGE label=NAC_SWL_PKG '
                                  b'dev=/dev/vda mount=/media/swl-pkg ro=1\r\n')
                self.console.feed(b'NAC_SWL_ENTRY_LAUNCH helper=/tmp/nac/'
                                  b'nac-swl-validate-probe\r\n')
                self.console.feed(b'NAC_SWL_HELPER_CALL index=1 rc=0\r\n')
                self.console.feed(b'pExt: MediaHeader verification status = 0\r\n')
                self.console.feed(END)
                self.console.feed(b'pExt: MediaHeader processing status = 0\r\n')
            elif self.probe == 'fail':
                self.console.feed(b'NAC_SWL_ENTRY_FAIL reason='
                                  b'transport_not_read_only mount=/media/swl-pkg\r\n')
                self.console.feed(b'NAC_SWL_ENTRY_END helper_rc=none mount_ro=0\r\n')
            # 'silent': the probe started and never finished
        else:                       # any other command the lane posts
            self.console.feed(b'\r\n')


def run_session(guest, timeout=0.3):
    """Drive the delivery state machine against `guest`, exactly like main().

    main() fixes `mark_ready` BEFORE posting the liveness command (so an old
    READY line can never count) and `mark_probe` before the probe post.
    """
    mark_ready = guest.console.received
    guest.post(S.liveness_command(9))
    d = S.ProbeDelivery(guest.console, mark_ready, None)
    _await(d.ready, guest, timeout)
    if d.steps.get('ready') != 'ok':
        return d.verdict()
    d.mark_probe = guest.console.received
    guest.post(S.probe_command())
    _await(d.begin, guest, timeout)
    if d.steps.get('begin') == 'ok':
        _await(d.end, guest, timeout)
    return d.verdict()


def _await(step, guest, timeout):
    """Poll one step until it decides or the (short) offline timeout passes."""
    import time
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if step() != 'timeout':
            return
        time.sleep(0.01)
    step()


class HappyTimeline(unittest.TestCase):
    def test_mailbox_delivers_ready_begin_end_and_the_readout_names_row_12(self):
        guest = SimGuest()
        (rc, how) = run_session(guest)
        self.assertEqual((rc, how), (0, 'end_marker'))
        self.assertEqual(len(guest.posts), 2, 'two posts: liveness, probe')
        self.assertTrue(guest.probing)
        # The readout classifies the SAME console: a ladder row, never a pass.
        res = R._classify_text(guest.console.tail.decode())
        self.assertIn('ACCEPT row=12', R.accept_line(res))
        self.assertFalse(res['vehicle_tested'])
        self.assertFalse(res['installable'])

    def test_redelivery_of_the_probe_text_does_not_start_a_second_probe(self):
        guest = SimGuest()
        guest.post(S.probe_command())
        guest.probe = 'silent'          # first probe still running
        guest.console.feed(b'\r\n')     # a second delivery would print again
        before = guest.console.tail.count(b'NAC_SWL_SESSION_BEGIN')
        guest.post(S.probe_command())
        self.assertEqual(guest.redelivered, 1)
        self.assertEqual(guest.console.tail.count(b'NAC_SWL_SESSION_BEGIN'), before)


class StarvedMailbox(unittest.TestCase):
    """The FLEET-BRIEF trap: the guest stops consuming extra.cmd."""

    def test_no_consumption_is_mailbox_no_answer_rc5(self):
        guest = SimGuest(consume=False)
        self.assertEqual(run_session(guest), (5, 'mailbox_no_answer'))
        self.assertFalse(guest.probing, 'the probe must never have started')

    def test_truncated_mailbox_answers_liveness_but_never_the_probe(self):
        guest = SimGuest(deliveries=1)
        self.assertEqual(run_session(guest), (5, 'probe_delivery_timeout'))
        self.assertEqual(len(guest.posts), 2)
        self.assertFalse(guest.probing)

    def test_probe_not_found_is_a_named_failure_not_an_end(self):
        guest = SimGuest(probe='notfound')
        self.assertEqual(run_session(guest), (5, 'probe_not_started'))
        self.assertIsNone(S.END_RE.search(guest.console.tail))


class ProbeOutcomes(unittest.TestCase):
    def test_probe_silent_is_no_end_marker(self):
        guest = SimGuest(probe='silent')
        self.assertEqual(run_session(guest), (5, 'no_end_marker'))

    def test_probe_failure_line_is_probe_failure(self):
        guest = SimGuest(probe='fail')
        self.assertEqual(run_session(guest), (5, 'probe_failure'))
        # swl-probe.sh still prints its own END (with helper_rc=none); the
        # session must NOT read that END as a pass when a FAIL preceded it,
        # which is exactly how execution reaches them.
        self.assertIsNotNone(S.END_RE.search(guest.console.tail))
        self.assertIn(b'helper_rc=none', S.END_RE.search(guest.console.tail).group(0))
        self.assertIsNotNone(S.PROBE_FAIL_RE.search(guest.console.tail))

    def test_a_stale_end_line_before_the_probe_never_counts(self):
        guest = SimGuest(stale_end=True, probe='silent')
        self.assertEqual(run_session(guest), (5, 'no_end_marker'),
                         'an END printed before the probe was posted is stale')
        self.assertIsNotNone(S.END_RE.search(guest.console.tail),
                             'the stale line really is on the console')


class RunScript2FailClosedTest(unittest.TestCase):
    """tools/swl_validate_run2.sh refuses before QEMU unless a GO exists."""

    SCRIPT = ROOT / 'tools/swl_validate_run2.sh'

    def test_script_parses(self):
        r = subprocess.run(['sh', '-n', str(self.SCRIPT)], capture_output=True,
                           text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_run_without_grant_exits_4(self):
        r = subprocess.run(['sh', str(self.SCRIPT), 'run'], capture_output=True,
                           text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)
        self.assertIn('no GO granted', r.stdout)

    def test_rungate_without_slot_env_exits_4(self):
        env = {k: v for k, v in os.environ.items() if not k.startswith('NAC_QEMU')}
        r = subprocess.run(['sh', str(self.SCRIPT), 'rungate'], capture_output=True,
                           text=True, cwd=ROOT, env=env)
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)

    def test_rungate_accepts_a_slot_with_stream_park_off(self):
        env = dict(os.environ, NAC_QEMU_SLOTS='10', NAC_QEMU_SLOT_PREF='9',
                   NAC_RT_STREAM_PARK='0')
        r = subprocess.run(['sh', str(self.SCRIPT), 'rungate'], capture_output=True,
                           text=True, cwd=ROOT, env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('SWL_RUNGATE ok slot=9', r.stdout)

    def test_rungate_rejects_stream_park(self):
        env = dict(os.environ, NAC_QEMU_SLOTS='10', NAC_QEMU_SLOT_PREF='9',
                   NAC_RT_STREAM_PARK='1')
        r = subprocess.run(['sh', str(self.SCRIPT), 'rungate'], capture_output=True,
                           text=True, cwd=ROOT, env=env)
        self.assertEqual(r.returncode, 2)
        self.assertIn('NAC_RT_STREAM_PARK=0', r.stdout)

    def test_unknown_command_exits_2(self):
        r = subprocess.run(['sh', str(self.SCRIPT), 'nope'], capture_output=True,
                           text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 2)

    def test_dry_run_prints_the_retry4_one_liner(self):
        r = subprocess.run(['sh', str(self.SCRIPT), 'dry-run'], capture_output=True,
                           text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('rm -rf /tmp/nac-swl-9e', r.stdout)
        self.assertIn('NAC_RT_STREAM_PARK=0 NAC_RT_SMP=1 NAC_RT_MEM=512M '
                      'NAC_RT_DLT=1 sh tools/qemu_gate.sh python3 -u '
                      'tools/swl_validate_session2.py --run-dir /tmp/nac-swl-9e',
                      r.stdout)

    def test_script_never_launches_qemu_outside_the_gate(self):
        import re as _re
        src = self.SCRIPT.read_text()
        self.assertIn('sh tools/qemu_gate.sh python3 -u', src)
        self.assertIsNone(_re.search(r'^\s*(qemu-system-arm|.*/qemu-system-)\b', src,
                                     _re.M))
        self.assertIsNone(_re.search(r'^\s*NAC_RT_DISK_OVERLAY=', src, _re.M))

    def test_session_never_starts_qemu_by_itself(self):
        import re as _re
        src = (ROOT / 'tools/swl_validate_session2.py').read_text()
        self.assertIsNone(_re.search(r'subprocess\.Popen\(\s*\[\s*(qemu|.*qemu-system)',
                                     src))

    def test_preflight_is_host_only_and_names_what_is_missing(self):
        # It must complete (with rc 3 in a bare worktree) and never start QEMU.
        r = subprocess.run(['sh', str(self.SCRIPT), 'preflight'], capture_output=True,
                           text=True, cwd=ROOT)
        self.assertIn(r.returncode, (0, 3), r.stdout + r.stderr)
        self.assertIn('SWL_PREFLIGHT', r.stdout)
        self.assertIn('vehicle_tested=false installable=false', r.stdout)


class CommandText(unittest.TestCase):
    def test_probe_command_is_one_line_no_single_quotes(self):
        code = S.probe_command()
        self.assertNotIn('\n', code)
        self.assertNotIn("'", code,
                         'the mailbox re-quotes on single quotes; keep them out')

    def test_delivery_text_is_the_chroot_wrapping(self):
        code = S.probe_command()
        self.assertEqual(S.delivery_text(code),
                         'chroot /mnt/root /bin/sh -c ' + shlex.quote(code))

    def test_probe_command_is_shell_valid_and_runs_script_once(self):
        text = S.probe_command(dirs=('/nope', '/nope2'))
        r = subprocess.run(['/bin/sh', '-n', '-c', S.delivery_text(text)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        # It must echo SESSION_BEGIN before the exec, and exec exactly once.
        # The marker prefix is built in a shell variable on purpose: the
        # mailbox echoes the whole command text, and a literal marker there
        # can land at a line start (kernel output interleaving) and be read as
        # the guest's own line (2026-12-09 run C).
        self.assertEqual(text.count('exec /bin/sh'), 1)
        self.assertIn('${M}_BEGIN', text)
        self.assertLess(text.index('${M}_BEGIN'),
                        text.index('exec /bin/sh'))

    def test_probe_command_carries_every_switch(self):
        code = S.probe_command(media='/m', calls='2', dlt_probe='0',
                               media_dev='/dev/vda',
                               helper_preload='/tmp/nac/libNacCrash.so',
                               helper_ld_debug='libs')
        for needle in ('NAC_SWL_VALIDATE_PROBE=1', 'NAC_SWL_MEDIA_PATH=/m',
                       'NAC_SWL_CALLS=2', 'NAC_SWL_DLT_PROBE=0',
                       'NAC_SWL_MEDIA_DEVICE=/dev/vda',
                       'NAC_SWL_HELPER_PRELOAD=/tmp/nac/libNacCrash.so',
                       'NAC_SWL_HELPER_LD_DEBUG=libs', '/m'):
            self.assertIn(needle, code)

    def test_helper_preload_is_opt_in_and_absent_by_default(self):
        # retry4d: the crash-preload/LD_DEBUG knobs reach the helper only when
        # the lane sets them; the default text is retry4c's.
        code = S.probe_command()
        self.assertNotIn('NAC_SWL_HELPER_PRELOAD', code)
        self.assertNotIn('NAC_SWL_HELPER_LD_DEBUG', code)
        text = S.probe_command(helper_preload='/tmp/nac/libNacCrash.so')
        self.assertIn('NAC_SWL_HELPER_PRELOAD=/tmp/nac/libNacCrash.so', text)
        self.assertNotIn('NAC_SWL_HELPER_LD_DEBUG', text)

    def test_guest_bytes_fit_the_qemu_rt3_entry_budget(self):
        # The mailbox is a serial line too; the qemu_rt3 shell cap is 1015.
        self.assertLessEqual(len(S.delivery_text(S.probe_command())), 1015)

    def test_liveness_command_is_short_and_side_effect_free(self):
        line = S.liveness_command(9)
        # A real command: the mailbox runs it through `/bin/sh -c`, so bare
        # marker text can never print the marker (2026-12-09 run C).
        self.assertTrue(line.startswith('echo NAC_SWL_SESSION_READY'))
        self.assertLess(len(line), 80)
        self.assertNotIn('/', line)


class HostWiring(unittest.TestCase):
    """The lane the evidence comes from must be the lane this file boots."""

    def test_boot_argv_is_the_witness_lane(self):
        argv = S.boot_argv('qemu-system-arm', Path('/tmp/x'), '/tmp/pkg.img')
        append = argv[argv.index('-append') + 1]
        self.assertIn('rdinit=/bin/sh', append,
                      'the retry4 lane is the proven rdinit=/bin/sh lane')
        drive = [a for a in argv if a.startswith('file=') and 'id=nacroot' in a]
        self.assertEqual(len(drive), 1)
        self.assertIn('snapshot=on', drive[0], 'the SD image stays snapshot=on')

    def test_package_drive_is_read_only(self):
        argv = S.boot_argv('qemu-system-arm', Path('/tmp/x'), '/tmp/pkg.img')
        drive = [a for a in argv if 'id=swlpkg' in a]
        self.assertEqual(len(drive), 1)
        self.assertIn('readonly=on', drive[0])
        self.assertNotIn('snapshot=on', drive[0])
        self.assertIn('virtio-blk-device,drive=swlpkg', argv)

    def test_usb_transport_reuses_the_extra_sd_knob_and_adds_no_virtio(self):
        img = Path(tempfile.mkdtemp(prefix='nac-swl-usb-')) / 'pkg.img'
        img.write_bytes(b'\0' * 512)
        with mock.patch.dict(os.environ, {'NAC_RT_EXTRA_SD': str(img)}):
            argv = S.boot_argv('qemu-system-arm', Path('/tmp/x'),
                               str(img), 'usb')
        self.assertNotIn('id=swlpkg', ' '.join(argv))
        self.assertNotIn('virtio-blk-device', argv)
        # qemu_argv is the one that attaches NAC_RT_EXTRA_SD (tested in
        # tests/test_qemu_rt3_extra_sd.py); here the session must not add a
        # second copy of the medium.
        self.assertEqual(' '.join(argv).count('id=nacextra'), 1)

    def test_usb_transport_refuses_a_mismatched_or_missing_knob(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop('NAC_RT_EXTRA_SD', None)
            with self.assertRaises(SystemExit):
                S.boot_argv('qemu-system-arm', Path('/tmp/x'), '/tmp/pkg.img', 'usb')
        with mock.patch.dict(os.environ, {'NAC_RT_EXTRA_SD': '/tmp/other.img'}):
            with self.assertRaises(SystemExit):
                S.boot_argv('qemu-system-arm', Path('/tmp/x'), '/tmp/pkg.img', 'usb')

    def test_slot_ports_never_fall_back_to_slot_one(self):
        env = S.lane_env({'NAC_QEMU_SLOT': '9'})
        self.assertEqual(env['NAC_RT_MODE'], 'combined')
        self.assertNotIn('5555', env['NAC_RT_PORTS'])
        self.assertEqual(env['NAC_RT_PORTS'], '6355,6356')
        # The tile launcher's base is the HMI port (media = base+1 .. climate
        # = base+7), matching rt-start.sh and tools/uicontrols_ports.py.
        self.assertEqual(env['NAC_TILE_PORT_BASE'], '6355')
        self.assertEqual(env['NAC_RT_STREAM'], '10.0.2.2:6355')

    def test_slot_zero_keeps_the_legacy_ports(self):
        env = S.lane_env({})
        self.assertNotIn('NAC_RT_PORTS', env)
        self.assertNotIn('NAC_RT_MODE', env)

    def test_entry_fits_the_serial_budget(self):
        ok, detail = S.entry_is_sane(S.build_lane_assignments(
            {'NAC_QEMU_SLOT': '9'}, 9))
        self.assertTrue(ok, detail)

    def test_lane_env_pins_the_no_tile_switches(self):
        self.assertEqual(S.LANE_ENV['NAC_RT_HMI_TAIL'], '0')
        self.assertEqual(S.LANE_ENV['NAC_RT_DLT'], '1')
        self.assertNotIn('NAC_RT_APPS', S.LANE_ENV,
                         'do not change the app lane; this lane starts no tile')

    def test_run_dir_is_short_and_fresh_checked(self):
        with tempfile.TemporaryDirectory() as tmp:
            ok, _ = S.check_run_dir(Path(tmp))
            self.assertTrue(ok)
            (Path(tmp) / 'extra.cmd').write_text('x\n')
            ok, why = S.check_run_dir(Path(tmp))
            self.assertFalse(ok)
            self.assertIn('run_dir_not_fresh', why)

    def test_missing_package_image_fails_before_qemu(self):
        ok, why, _ = S.preflight_pkg('/nonexistent/swl-pkg.ext4')
        self.assertFalse(ok)
        self.assertIn('pkg_image_missing', why)

    def test_post_extra_replaces_the_mailbox_atomically(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = S.post_extra(tmp, 'echo one')
            b = S.post_extra(tmp, 'echo two')
            self.assertNotEqual(a, b)
            self.assertEqual((Path(tmp) / 'extra.cmd').read_text(), 'echo two\n')

    def test_session_reuses_the_proven_entry_and_console(self):
        src = (ROOT / 'tools/swl_validate_session2.py').read_text()
        self.assertIn('from qemu_rt3 import', src)
        self.assertIn('send_guest_entry', src)
        self.assertIn('rdinit=/bin/sh', src)
        self.assertIn('_watch_extra', src)
        # It must never invent its own QEMU argv or its own entry writer.
        self.assertNotIn('subprocess.Popen([qemu', src)

    def test_shell_probe_gains_a_redelivery_guard_and_device_hint(self):
        src = (ROOT / 'emulator-rt/guest/swl-probe.sh').read_text()
        self.assertIn('NAC_SWL_ENTRY_REDELIVER', src)
        self.assertIn('NAC_SWL_MEDIA_DEVICE', src)
        # retry4d: opt-in helper-only preload / loader trace, fail-closed when
        # a requested preload path does not exist.
        self.assertIn('NAC_SWL_HELPER_PRELOAD', src)
        self.assertIn('NAC_SWL_HELPER_LD_DEBUG', src)
        self.assertIn('helper_preload_missing', src)
        self.assertIn('NAC_SWL_ENTRY_MEDIA file=', src)
        self.assertIn('sha256sum', src)
        # The read-only invariants of run1 are still there.
        self.assertIn('-t ext4 -o ro', src)
        self.assertIn('transport_not_read_only', src)
        self.assertNotIn('mount -o rw', src)

    def test_helper_carries_a_dynamic_interpreter(self):
        # retry4d: the helper was linked without --dynamic-linker, so the
        # kernel started it at _start without ld.so, the GOT/PLT stayed
        # unrelocated and the first call segfaulted (rc=139, zero helper
        # markers, no preload ctor, no LD_DEBUG). A packed helper must name
        # the guest ld.so or nothing else in it can ever run.
        import struct
        raw = (ROOT / 'emulator-rt/guest/nac-swl-validate-probe').read_bytes()
        e = struct.unpack_from('<HHIIIIIHHHHHH', raw, 16)
        phoff, phentsize, phnum = e[4], e[8], e[9]
        interp = None
        for i in range(phnum):
            p_type, p_off, _va, _pa, p_filesz = struct.unpack_from(
                '<IIIII', raw, phoff + i * phentsize)
            if p_type == 3:  # PT_INTERP
                interp = raw[p_off:p_off + p_filesz].rstrip(b'\0')
        self.assertEqual(interp, b'/lib/ld-linux-armhf.so.3')

    def test_helper_marker_sets_are_still_readout_known(self):
        # swl-probe.sh markers are the ENTRY family; the readout must not
        # mistake the retry4 session lines for ladder rows.
        for marker in ('NAC_SWL_SESSION_READY rc=0', 'NAC_SWL_SESSION_BEGIN',
                       'NAC_SWL_ENTRY_REDELIVER'):
            self.assertIsNone(R._classify_text(marker)['first_marker'])


if __name__ == '__main__':
    unittest.main()
