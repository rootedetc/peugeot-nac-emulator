"""Pinned macOS QEMU HOME observer build and conservative offline readout."""
import hashlib
from pathlib import Path
import re
import subprocess
import sys

HEADER = Path('/opt/homebrew/opt/qemu/include/qemu-plugin.h')
SOURCE = Path(__file__).with_suffix('.c')
PINS = {
    'qemu': 'b26357050cc1934e221c417086518ce48971bce317e365cc61efa77e64aae78c',
    'header': '335d4e472067e914add598b60d1f7cf0dc029cd48f62f66656d6a88c54d8d9f9',
    'kernel': '6b20aa706a3d155c95b538c8e9d58c6b178ff6819c8b7db995c706612648c852',
    'usr/lib/ovip/AppFwk/Domains/libHmiCommon.so.1':
        '2bc00a67463cad20bdf6024cbd5638ed434c7a8a3d29a45d999b5d4a0639f8a8',
    'lib/libc.so.6': 'dfe6371966bc0cb94fdf1531943e423279235743aa670bba7fbfc41a661316cc',
    'lib/libpthread.so.0': '8060ea8b9872da8d16eb306d0e390811d75596dd1b8bc5ed6e364e1bb82dec32',
    'usr/lib/ovip/UIFramework/HMIMasterLib/libHMIMasterLib.so.1.0.0':
        '0af842e06f2786a920c6edd688b252c8bf7b32e5286521f37a0b0f53cbf979ec',
}


def build(qemu, firmware, output):
    root = firmware / 'unpacked/rootfs-nand/ubifs-root'
    paths = {'qemu': qemu, 'header': HEADER, 'kernel': firmware / 'emulator/images/zImage'}
    for name, expected in PINS.items():
        path = paths.get(name, root / name)
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise SystemExit(f'HOME trace unsupported build: {name}')
    flags = subprocess.check_output(['pkg-config', '--cflags', '--libs', 'glib-2.0'],
                                    text=True).split()
    subprocess.run(['cc', '-std=gnu11', '-O2', '-Wall', '-Wextra', '-Werror',
                    '-bundle', '-Wl,-undefined,dynamic_lookup', '-fvisibility=hidden',
                    '-I' + str(HEADER.parent), str(SOURCE), *flags, '-o', str(output)],
                   check=True)
    symbols = subprocess.check_output(['nm', '-gU', qemu], text=True)
    imports = subprocess.check_output(['nm', '-gu', output], text=True)
    required = set(re.findall(r'_qemu_plugin_\w+', imports))
    if not required or not required <= set(re.findall(r'_qemu_plugin_\w+', symbols)):
        raise SystemExit('HOME trace QEMU API mismatch')
    print('NAC_HOME_TRACE_BUILD pinned=1 api=7')


def parse_scan(line, seq, accepted):
    match = re.fullmatch(rf'scan seq={seq} rows=([0-9]{{1,3}})((?: [0-9]{{1,3}}){{12}})', line)
    if not match:
        return None
    count = int(match[1])
    values = list(map(int, match[2].split()))
    matches = sum(values)
    sent = values[5] + values[11]
    if count > 512 or matches > count or (sent and not accepted) or (
            accepted and count == matches and not sent):
        return None
    labels = ('faceplate', 'ssw', 'audio', 'display-context', 'steering-wheel-type', 'emitted')
    state = ('empty-list' if not count else 'no-matching-row' if not matches else
             'matched-emission' if sent else 'matched-predicate-veto')
    return {'rows': count, 'matches': matches, 'state': state,
            'outputs': {name: dict(zip(labels, values[i:i+6]))
                        for name, i in [('32/0/178', 0), ('2/0/9773', 6)]}}


def summarize(trace, console, observed):
    """Match only complete, consistent evidence. Never affect the P0 verdict."""
    def unknown(reason):
        return {'attributed': False, 'reason': reason}

    if not observed or not observed.get('snapshot_on') or not re.search(
            r'(?:^| )-plugin file=[^, ]+/home-trace\.so,out=', observed.get('argv') or ''):
        return unknown('plugin-or-snapshot-unobserved')
    if not trace.startswith('armed api=7\n'):
        return unknown('not-armed')
    if 'stop reason=' in trace:
        return unknown('trace-stopped')
    pids = set(re.findall(r'^NAC_FULLOS_PROC pattern=UIFwkMasterProcess pid=(\d+) '
                          r'comm=UIFwkMasterProc\s*$', console, re.M))
    fds = set(re.findall(r'^NAC_HOME_DLT input .* ECU1 UIMP FWKT .*'
                         r'CommandReader::ctor\(\) /dev/vuc_key descriptor: (\d+)\]', console, re.M))
    if len(pids) != 1 or len(fds) != 1:
        return unknown('missing-or-ambiguous-master-or-descriptor')
    pid, fd = pids.pop(), fds.pop()
    events = []
    for line in trace.splitlines()[1:]:
        match = re.fullmatch(r'home seq=([1-8]) pid=(\d+) tid=([1-9]\d*) fd=(\d+) count=5', line)
        if not match:
            continue
        seq, reader, tid, descriptor = match.groups()
        if reader != pid or descriptor != fd or int(pid) <= 0:
            return unknown('identity-mismatch')
        rows = [s for s in trace.splitlines() if s.split()[1:2] == ['seq=' + seq]]
        if rows[:2] != [f'begin seq={seq} fd={fd}', line]:
            return unknown('sequence-mismatch')
        if len(events) >= 2:
            return unknown('home-limit')
        scan = None
        disposition = 'undetermined'
        if len(rows) >= 4 and rows[2] == f'consumer seq={seq}' and rows[-1] == f'done seq={seq}':
            path = rows[3:-1]
            if path == [f'hotkey seq={seq} disabled=1', f'blocked seq={seq}']:
                disposition = 'hotkeys-disabled'
            elif path == [f'hotkey seq={seq} disabled=0', f'guard seq={seq} allowed=0',
                          f'guard_blocked seq={seq}']:
                disposition = 'event-guard-blocked'
            elif path[:2] == [f'hotkey seq={seq} disabled=0', f'guard seq={seq} allowed=1']:
                for value, label in enumerate(('filter-rejected', 'filter-emitted')):
                    if len(path) == 4 and path[3] == f'filter seq={seq} accepted={value}':
                        scan = parse_scan(path[2], seq, value)
                        if scan is not None:
                            disposition = label
        event = {'sequence': int(seq), 'disposition': disposition}
        if scan is not None:
            event['scan'] = scan
        events.append(event)
    if not events:
        return unknown('no-verified-home-return')
    return {'attributed': True, 'events': events}


if __name__ == '__main__':
    build(Path.home() / 'nac-qemu-native/qemu-system-arm', *(Path(arg) for arg in sys.argv[1:]))
