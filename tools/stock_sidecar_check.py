#!/usr/bin/env python3
"""Host-only smoke tests for the stock-systemd lane's scripts (no QEMU, no guest).

The stock lane's scripts run inside a stock systemd guest, but their CONTROL FLOW
and their markers do not need one: they only shell out to `systemctl`,
`dbus-send`, `mount`, `dmesg` and friends. This harness puts those on PATH as
recording stubs, points the scripts at a scratch state directory, and checks the
markers and exit codes each branch produces. That catches the mistakes a static
`syntax` check cannot (a stage that never prints its marker, a failed step that
is silently swallowed, the summary count drifting from the per-stage lines).

Run: /usr/bin/python3 tools/stock_sidecar_check.py            (all modes)
     /usr/bin/python3 tools/stock_sidecar_check.py --verbose  (show guest output)

Exit 0 prints "STOCK SIDECAR CHECK PASS". Everything is written under a
temporary directory; nothing outside it is touched.
"""
import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
GUEST = ROOT / 'emulator-rt/guest'

# Stubs for every host binary the scripts call. Each one records its argv and
# answers from environment variables, so a test can choose the branch.
STUBS = {
    'systemctl': r'''#!/bin/sh
printf '%s\n' "systemctl $*" >>"$STUB_LOG"
case "$1" in
    is-system-running) printf '%s\n' "${STUB_SYSTEMD_STATE:-running}"; exit 0 ;;
    is-active) printf '%s\n' "${STUB_ACTIVE:-failed}"; exit 0 ;;
    stop) exit "${STUB_STOP_RC:-0}" ;;
    *) exit 0 ;;
esac
''',
    'dbus-send': r'''#!/bin/sh
printf '%s\n' "dbus-send $*" >>"$STUB_LOG"
if [ "${STUB_BUS_NAME:-1}" = 1 ]; then printf 'boolean true\n'; fi
exit 0
''',
    'mount': r'''#!/bin/sh
printf '%s\n' "mount $*" >>"$STUB_LOG"
case "$1" in
    -t) # mount -t tmpfs ... : simulate success (the tmpfs is the scratch dir)
        exit 0 ;;
    --bind) exit 0 ;;
    *)  # `mount` with no args lists mounts: pretend our dir is not mounted yet
        printf 'devtmpfs /dev devtmpfs rw 0 0\n' ;;
esac
exit 0
''',
    'dmesg': r'''#!/bin/sh
if [ "${STUB_HANDOFF:-1}" = 1 ]; then
    # Everything the sidecar greps for, in one kernel-log-shaped line.
    printf '[    3.3] [init] Switching root (init:/sbin/init)\n'
fi
exit 0
''',
    'ulimit': r'''#!/bin/sh
exit 0
''',
    'journalctl': r'''#!/bin/sh
exit 0
''',
}


class Sandbox:
    def __init__(self, tmp):
        self.tmp = Path(tmp)
        self.bin = self.tmp / 'bin'
        self.state = self.tmp / 'state'
        self.root = self.tmp / 'rootfs'          # fake /
        self.guest = self.root / 'nac-stack'     # fake $NAC
        self.bin.mkdir(parents=True, exist_ok=True)
        self.state.mkdir(exist_ok=True)
        self.guest.mkdir(parents=True, exist_ok=True)
        shutil.copy(GUEST / 'stock-sidecar.conf', self.guest / 'stock-sidecar.conf')
        for name, body in STUBS.items():
            path = self.bin / name
            path.write_text(body)
            path.chmod(0o755)
        for name in ('stock-sidecar.sh', 'systemd-catchup.sh', 'stub-nsm-lifecycle.sh'):
            shutil.copy(GUEST / name, self.guest / name)
        # stubs that must be reachable at the absolute paths the scripts use
        self.abs_bin = self.root / 'usr/bin'
        for name in ('systemctl', 'journalctl', 'dbus-send', 'dbus-daemon'):
            target = self.abs_bin / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(STUBS.get(name, '#!/bin/sh\nexit 0\n'))
            target.chmod(0o755)
        # Minimal stand-ins for the payload scripts the stack stage sources.
        # hmi-start.sh (real one, from repos/psa_NAC-emulator via prepare_rt) also
        # provides start_native(); the stand-in must too, since the sidecar's
        # display stage calls it.
        (self.guest / 'hmi-start.sh').write_text(
            'echo FAKE_HMI_START\n'
            'start_native() { "$@" >"$NAC_STOCK_STATE_DIR/$1.mock" 2>&1 </dev/null & }\n'
            'mkdir -p "$NAC_STUB_RUN/dbus"\n'
            ': >"$NAC_STUB_RUN/system_bus_socket"\n'
            'exit 0\n')
        (self.guest / 'software-display.sh').write_text(
            'start_software_display() { mkdir -p "$NAC_STUB_TMP/.X11-unix"; '
            ': >"$NAC_STUB_TMP/.X11-unix/X0"; return 0; }\n')
        (self.guest / 'libNacStreamBridge.so').write_bytes(b'')
        # A fake stock HMI binary that writes what libNacStreamBridge.so logs
        # when the host viewer accepted the socket.
        hmi = self.root / 'usr/bin/ovip/HMIInternalApplication'
        hmi.mkdir(parents=True, exist_ok=True)
        hmi_bin = hmi / 'HMIInternalApplication'
        # A stand-in for the stock HMI: it logs what libNacStreamBridge.so logs
        # once the host viewer accepted the socket, then stays up.
        hmi_bin.write_text('#!/bin/sh\necho "NAC_RT_STREAM_CONNECTED=10.0.2.2:5555"\n'
                           'while :; do sleep 30; done\n')
        hmi_bin.chmod(0o755)
        for service, name in (('DisplayConfigurationService', None),
                              ('DispMgrDaemon', None),
                              ('ovip/UIFramework/ZoneManagement/SurfaceManager', None)):
            binary = self.root / 'usr/bin' / service
            binary.parent.mkdir(parents=True, exist_ok=True)
            binary.write_text('#!/bin/sh\nsleep 30\n')
            binary.chmod(0o755)
        self.stub_log = self.tmp / 'stub.log'
        self.env = {
            'PATH': f'{self.bin}:/usr/bin:/bin',
            'STUB_PATH': f'{self.bin}:{self.abs_bin}',
            'STUB_LOG': str(self.stub_log),
            'NAC_STOCK_STATE_DIR': str(self.state),
            'NAC_STOCK_CONF': str(self.guest / 'stock-sidecar.conf'),
            'NAC_STUB_RUN': str(self.tmp / 'run'),
            'NAC_STUB_TMP': str(self.tmp / 'tmp'),
            'NAC_STOCK_RESUME': '0',
            'NAC_STOCK_HMI_WAIT': '2',
            'NAC_STOCK_CATCHUP_SECONDS': '120',
            # The stubs are /bin/sh scripts on a slow filesystem: one poll is
            # enough for a deterministic answer. STUB_SYSTEMD_STATE decides it.
            'STUB_SYSTEMD_STATE': 'running',
            # The guest scripts call systemctl by absolute path (as in the guest).
            # In the sandbox that path is the recording stub, so tests can see
            # what was called and how often.
            'NAC_STOCK_SYSTEMCTL': str(self.bin / 'systemctl'),
            'HOME': str(self.tmp),
        }
        (self.tmp / 'run').mkdir(exist_ok=True)
        (self.tmp / 'tmp').mkdir(exist_ok=True)

    def run(self, script, args=(), **extra):
        """Run one guest script under the sandbox (a fake $NAC, stubbed tools)."""
        source = (self.guest / script).read_text()
        # Point the script at the sandbox: its two hard-coded roots only.
        patched = source.replace('/nac/hmi-start.sh', f'{self.guest}/hmi-start.sh') \
                        .replace('/tmp/nac/hmi-start.sh', f'{self.guest}/hmi-start.sh')
        patched = patched.replace('NAC=/nac', f'NAC={self.guest}') \
                         .replace('conf=/nac-stock/stock-sidecar.conf',
                                  f'conf={self.guest}/stock-sidecar.conf') \
                         .replace('sleep 2', 'true')   # bounded loops: no real waiting
        patched = patched.replace('/tmp/nac-stock', str(self.state)) if script != 'stock-sidecar.sh' \
            else patched
        if script == 'stock-sidecar.sh':
            # The sidecar's module-level NAc discovery: keep the sandbox root.
            patched = patched.replace("if [ ! -r /nac/hmi-start.sh ] && [ -r /tmp/nac/hmi-start.sh ]; then\n"
                                      "    NAC=/tmp/nac\nelse\n    NAC=/nac\nfi",
                                      f'NAC={self.guest}')
            patched = patched.replace('conf=/nac-stock/stock-sidecar.conf',
                                      f'conf={self.guest}/stock-sidecar.conf')
            patched = patched.replace('[ -r "$conf" ] || conf=$NAC/stock-sidecar.conf',
                                      '[ -r "$conf" ] || conf=$NAC/stock-sidecar.conf')
            patched = patched.replace('state_dir=${NAC_STOCK_STATE_DIR:-/tmp/nac-stock}',
                                      'state_dir=${NAC_STOCK_STATE_DIR}')
            patched = patched.replace('/run/systemd/system', f'{self.tmp}/run/systemd/system')
            patched = patched.replace('[ -e /run/prohibit_service_start ]',
                                      f'[ -e {self.tmp}/run/prohibit_service_start ]')
            patched = patched.replace('/run/system_bus_socket', f'{self.tmp}/run/system_bus_socket')
            patched = patched.replace('/run/dbus/system_bus_socket',
                                      f'{self.tmp}/run/dbus/system_bus_socket')
            patched = patched.replace('/tmp/.X11-unix/X0', f'{self.tmp}/tmp/.X11-unix/X0')
            patched = patched.replace('/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication',
                                      f'{self.root}/usr/bin/ovip/HMIInternalApplication/HMIInternalApplication')
            # no real sleeping: every bounded wait is expressed in attempts
            patched = patched.replace('sleep 1', 'true').replace('sleep 2', 'true')
        env = dict(os.environ)
        env.update(self.env)
        if self.stub_log.exists():
            self.stub_log.unlink()
        env.update({k: str(v) for k, v in extra.items()})
        # Absolute tool paths (systemctl, dbus-send, journalctl, dbus-daemon) become
        # the stubs. LAST, so the earlier '/usr/bin/ovip/...' rewrites cannot
        # create a '/tmp/.../usr/bin/systemctl' path. Inserting a `true && `
        # guard keeps the control flow identical (an `if` needs a command).
        # (self.tmp, not self.abs_bin: the rootfs tree deliberately contains an
        # ovip/ subtree and other binaries, so the stubs live beside it)
        for name in ('systemctl', 'journalctl', 'dbus-send', 'dbus-daemon'):
            patched = patched.replace(f'/usr/bin/{name}', f'{self.tmp}/usr/bin/{name}')
        # (created here, on the host, rather than by a shell line: the guest
        # scripts must not gain a host path they do not have in the guest)
        stub_dir = self.tmp / 'usr/bin'
        stub_dir.mkdir(parents=True, exist_ok=True)
        for name in ('systemctl', 'journalctl', 'dbus-send', 'dbus-daemon'):
            target = stub_dir / name
            if target.is_symlink() or target.exists():
                target.unlink()
            os.symlink(self.bin / name, target)
        patched = adapt(patched)
        global PATCHED_SOURCE
        PATCHED_SOURCE = patched
        proc = subprocess.run([shutil.which('sh', path='/bin:/usr/bin'), '-c', patched + '\nexit $?', 'sh', *args],
                              capture_output=True, text=True, env=env, cwd=str(self.tmp),
                              timeout=120)
        return proc


results = []

# The sidecar ends in a resident `wait` and polls with real sleeps. For the
# harness those two lines are replaced: `true` keeps the control flow identical
# (an `if [ -n ... ]` body still runs) and sh."true" is the busybox hand-off poll.
def adapt(text):
    return (text
            .replace('\nwait\n', '\ntrue\n')
            # The sidecar sets PATH=/bin:/sbin:/usr/bin:/usr/sbin after `set -u`;
            # the sandboxed copy must keep the stubs first on PATH.
            .replace('set -u\nexport PATH=/bin:/sbin:/usr/bin:/usr/sbin',
                     'set -u\nexport PATH=\"${STUB_PATH}:$PATH\"'))


def record(name, ok, detail=''):
    results.append((name, ok, detail))
    print(f'{"ok  " if ok else "FAIL"} {name}' + (f' -- {detail}' if detail and not ok else ''))
    if not ok and os.environ.get('NAC_SIDECAR_SHOW_PATCHED') == '1':
        print(PATCHED_SOURCE or '(no patched source captured)')


def check_catchup(tmp, verbose):
    box = Sandbox(tmp)

    def catchup(*args, **kwargs):
        proc = box.run('systemd-catchup.sh', list(args), **kwargs)
        if verbose:
            print(proc.stdout)
        return proc.stdout

    proc = box.run('systemd-catchup.sh', ['4'])
    out = proc.stdout
    if verbose:
        print(out)
    record('catchup: exit 0 whatever systemd says', proc.returncode == 0)
    for marker in ('NAC_STOCK_CATCHUP_BEGIN', 'NAC_STOCK_CATCHUP_STATE state=running',
                   'NAC_STOCK_CATCHUP_DONE', 'NAC_STOCK_SYSTEMD_RUNNING'):
        record(f'catchup: emits {marker.split()[0]}', marker in out,
               [line for line in out.splitlines() if 'CATCHUP' in line][:6])
    record('catchup: one NAC_STOCK_UNIT line per watched unit',
           len(re.findall(r'^NAC_STOCK_UNIT unit=\S+ active=\S+', out, re.M)) >= 7,
           str(out.count('NAC_STOCK_UNIT')))
    record('catchup: reports /dev/galcore as present=0',
           'NAC_STOCK_PATH path=/dev/galcore present=0' in out)
    # degraded + a broken systemctl must still be bounded and non-fatal
    out = catchup('2', STUB_SYSTEMD_STATE='degraded')
    record('catchup: degraded boot reported',
           'NAC_STOCK_CATCHUP_STATE state=degraded' in out and 'NAC_STOCK_SYSTEMD_DEGRADED' in out,
           [line for line in out.splitlines() if 'CATCHUP' in line][:6])
    record('catchup: degraded still exits 0',
           box.run('systemd-catchup.sh', ['2'], STUB_SYSTEMD_STATE='degraded').returncode == 0)
    proc = box.run('systemd-catchup.sh', ['2'], NAC_STOCK_SYSTEMCTL='/nonexistent')
    record('catchup: missing systemctl is reported, not fatal',
           'NAC_STOCK_CATCHUP_NOSYSTEMCTL' in proc.stdout and proc.returncode == 0,
           proc.stdout[-300:])


def check_stub(tmp, verbose):
    box = Sandbox(tmp)
    log = box.state / 'nsm.log'
    log.write_text('NSM: Registered new lifecycle consumer.\n')
    proc = box.run('stub-nsm-lifecycle.sh', ['watch'], NAC_STOCK_NSM_LOG_DIR=str(box.state))
    if verbose:
        print(proc.stdout)
    record('stub: exits 0', proc.returncode == 0, proc.stderr[:200])
    record('stub: reports its baseline', 'NAC_STOCK_NSM_STUB_ENTER registration_lines=1' in proc.stdout)
    log_text = (box.tmp / 'stub.log').read_text() if (box.tmp / 'stub.log').exists() else ''
    record('stub: no bus traffic (never answers the LUC)', 'dbus-send' not in log_text)
    proc = box.run('stub-nsm-lifecycle.sh', ['bogus'])
    record('stub: rejects an unknown action', proc.returncode == 2)



def run_sidecar(box, verbose, **extra):
    """The sidecar ends in `wait`; run it with a bounded timeout and keep output."""
    proc = box.run('stock-sidecar.sh', (), **extra)
    if verbose:
        print(proc.stdout)
    return proc


def check_sidecar(tmp, verbose):
    box = Sandbox(tmp)
    proc = run_sidecar(box, verbose, NAC_STOCK_HMI_WAIT='2')
    # The adapted copy ends in `true` instead of the resident `wait`, so this
    # returns normally with the whole marker stream on stdout.
    out = proc.stdout
    for stage in ('initrd', 'galcore', 'catchup', 'stack', 'display', 'hmi'):
        record(f'sidecar: stage {stage} reported',
               f'NAC_STOCK_SIDECAR_STAGE stage={stage} status=done' in out,
               [l for l in out.splitlines() if 'SIDECAR_STAGE' in l][:8])
    record('sidecar: begins with NAC_STOCK_SIDECAR_BEGIN', 'NAC_STOCK_SIDECAR_BEGIN' in out)
    record('sidecar: initramfs hand-off found', 'NAC_STOCK_INITRD_HANDOFF found=1' in out)
    # Default policy is observe: the begin line records it and the stock units
    # are only reported (NAC_STOCK_GALCORE_OBSERVE), never stopped.
    begin = [line for line in out.splitlines() if line.startswith('NAC_STOCK_SIDECAR_BEGIN')]
    record('sidecar: galcore policy defaults to observe',
           bool(begin) and 'galcore=observe' in begin[0] and 'NAC_STOCK_GALCORE_OBSERVE' in out,
           begin[0] if begin else 'no begin line')
    record('sidecar: no policy marker when observing', 'NAC_RT_GALCORE_POLICY=skip' not in out)
    # A name owner is what the master waits for: with one present the stage
    # succeeds, without one it must fail and be counted (never faked).
    record('sidecar: DisplayManager stage succeeds when the name has an owner',
           'NAC_STOCK_DISPLAY display_manager ready=1' in out)
    box3 = Sandbox(Path(tempfile.mkdtemp(dir=tmp)))
    quiet = run_sidecar(box3, verbose, STUB_BUS_NAME='0', NAC_STOCK_HMI_WAIT='1')
    record('sidecar: never fakes DisplayManager when the name is absent',
           'NAC_STOCK_DISPLAY display_manager ready=0' in quiet.stdout and
           'NAC_STOCK_FAIL stage=display' in quiet.stdout)
    # browser-less sandbox: display (no NameHasOwner owner) + hmi_stream (no
    # bridge) fail. Counted exactly, not "at least one".
    record('sidecar: failed counts exactly the failed stages',
           re.search(r'NAC_STOCK_SUMMARY failed=1 ', out) is not None,
           [l for l in out.splitlines() if 'SUMMARY' in l])
    record('sidecar: summary carries the pixel honesty fields',
           'stock_graphics=impossible sidecar_pixels=1' in out)
    record('sidecar: NAC_STOCK_SIDECAR_READY after the summary',
           out.rfind('NAC_STOCK_SIDECAR_READY') > out.rfind('NAC_STOCK_SUMMARY'))
    record('sidecar: HMI stack went through the payload scripts', 'FAKE_HMI_START' in out)
    record('sidecar: private bus marker present', 'NAC_STOCK_BUS_CATCHUP' in out or
           'stage=bus status=up' in out)

    # skip policy: drop-ins + deterministic marker; display name present
    box2 = Sandbox(Path(tempfile.mkdtemp(dir=tmp)))
    proc = run_sidecar(box2, verbose, NAC_RT_GALCORE_POLICY='skip', STUB_BUS_NAME='1')
    out = proc.stdout
    record('sidecar skip: NAC_RT_GALCORE_POLICY=skip marker',
           re.search(r'^NAC_RT_GALCORE_POLICY=skip$', out, re.M) is not None)
    record('sidecar skip: Restart=no drop-ins for the galcore pollers',
           'NAC_STOCK_GALCORE_DROPIN unit=wayland.service' in out and
           'NAC_STOCK_GALCORE_DROPIN unit=ovip-core-ssw-window-manager.service' in out)
    stops = re.search(r'NAC_STOCK_GALCORE_STOP unit=wayland\.service rc=(\d+)', out)
    record('sidecar skip: stops those units', stops is not None and stops.group(1) == '0',
           'no NAC_STOCK_GALCORE_STOP marker' if stops is None else stops.group(0))
    record('sidecar skip: successful display stage', 'NAC_STOCK_SIDECAR_STAGE stage=display status=done' in out)
    # A concrete claim of "no faked bus names" is the dbus-send traffic: only
    # NameHasOwner queries, nothing that registers/replaces a name.
    calls = ((box2.tmp / 'stub.log').read_text()
             if (box2.tmp / 'stub.log').exists() else '')
    record('sidecar: no D-Bus name is created (only NameHasOwner queries)',
           'org.freedesktop.DBus.NameHasOwner' in calls and
           not re.search(r'RequestName|UpdateActivationEnvironment', calls))


def check_prepare_pack(tmp, verbose):
    """pack_stock_initrd() must not touch firmware and must stay deterministic."""
    import hashlib
    sys.path.insert(0, str(ROOT / 'tools'))
    sys.dont_write_bytecode = True
    import prepare_rt
    source = prepare_rt.FW / 'emulator/images/earlyaudio-dynamic-emmc.cpio'
    before = hashlib.sha256(source.read_bytes()).hexdigest()
    images = Path(tempfile.mkdtemp(dir=tmp))
    real_img = prepare_rt.IMG
    prepare_rt.IMG = images
    try:
        prepare_rt.pack_stock_initrd()
        first = (images / 'rt-stock.cpio.gz').read_bytes()
        prepare_rt.pack_stock_initrd()
        second = (images / 'rt-stock.cpio.gz').read_bytes()
    finally:
        prepare_rt.IMG = real_img
    record('pack: firmware initramfs untouched',
           hashlib.sha256(source.read_bytes()).hexdigest() == before)
    record('pack: image is deterministic', first == second)
    record('pack: sha256 sidecar file written',
           (images / 'rt-stock.cpio.sha256').read_text().startswith(before))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--verbose', action='store_true', help='show the scripts\' console output')
    args = ap.parse_args()
    tmp = Path(tempfile.mkdtemp(prefix='nac-sidecar-check-'))
    try:
        for name, fn in (('prepare', check_prepare_pack), ('catchup', check_catchup),
                         ('stub', check_stub), ('sidecar', check_sidecar)):
            work = tmp / name
            work.mkdir()
            try:
                fn(work, args.verbose)
            except Exception as exc:                       # noqa: BLE001 - report, keep going
                record(f'{name}: harness ran', False, f'{type(exc).__name__}: {exc}')
    finally:
        if args.verbose:
            print(f'(sandbox kept: {tmp})')
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    failed = [name for name, ok, _ in results if not ok]
    print()
    if failed:
        print(f'STOCK SIDECAR CHECK FAIL ({len(failed)}/{len(results)}): ' + ', '.join(failed))
        return 1
    print(f'STOCK SIDECAR CHECK PASS ({len(results)} checks)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
