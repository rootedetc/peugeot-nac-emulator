"""Pinned macOS QEMU HOME observer build and conservative offline readout.

The readout validates the opt-in W87 records (lifecycle and relocated AEC
observations) without inferring transitions from absence. Offline:
  python3 tools/native_home_trace.py --w87-readout <raw-home-trace-file>
"""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

HEADER = Path('/opt/homebrew/opt/qemu/include/qemu-plugin.h')
SOURCE = Path(__file__).with_suffix('.c')
# The trace declares how many instruction sites were instrumented, so a trace
# from an older observer cannot be read as "the guest never ran that stage".
SITES = 44
AEC_SITES = 27
CAROUSEL_EVENTS = (
    'registration', 'started', 'paused', 'user_on', 'visual_off', 'handler',
    'gate', 'return_path', 'pass_gate', 'show_call', 'runup',
)
AEC_EVENTS = (
    'register', 'dispatch', 'reply', 'forward', 'update', 'system', 'compare',
    'start', 'pause', 'started_call', 'paused_call', 'lifecycle_call', 'loaded',
    'metadata_call', 'error', 'constructor', 'entry', 'carousel_control',
    'plt_load', 'continuation', 'id_branch', 'id_error', 'id_valid', 'reply_pop',
    'cleanup', 'available', 'context',
)
AEC_EVENT_INDEX = {event: index for index, event in enumerate(AEC_EVENTS)}
STOP_REASONS = ('deadline', 'opcode', 'mapping', 'sp', 'limit', 'overlap',
                'read_abi', 'registers')
REG_EVENTS = ('request', 'ready', 'direct', 'deferred', 'replay', 'provider',
              'outbound', 'broker', 'master', 'appended', 'removed',
              'available', 'unavailable', 'home1', 'home2')
ARMED = re.compile(r'armed api=7(?: sites=(?P<sites>[0-9]+))?\n')
PINS = {
    'qemu': 'b26357050cc1934e221c417086518ce48971bce317e365cc61efa77e64aae78c',
    'header': '335d4e472067e914add598b60d1f7cf0dc029cd48f62f66656d6a88c54d8d9f9',
    'kernel': '6b20aa706a3d155c95b538c8e9d58c6b178ff6819c8b7db995c706612648c852',
    # W87 AEC page hashes pin the executable and both relocated libraries.
    'usr/bin/ovip/HMIInternalApplication/HMIInternalApplication':
        'd2d02748b5e54bd6adac6ce6fb5e27bd954f0958cb37cf6a6d9137232ef5d9df',
    'usr/lib/ovip/AppFwk/Core/libControlService.so':
        '269d21d02b4560aaeafbddb67cee5e2119f653c38618f165d21840ebff72671d',
    'usr/lib/ovip/AppFwk/Core/libBaseClasses.so':
        'dab54fea958d3856cea7b1965cdeee392ebeaff533b7aded17b4265141dd6570',
    'usr/lib/ovip/AppFwk/Domains/libHmiCommon.so.1':
        '2bc00a67463cad20bdf6024cbd5638ed434c7a8a3d29a45d999b5d4a0639f8a8',
    'usr/lib/ovip/HMIInternal/HMIInternalApplication/libHMIInternalApplication.so.1.0.0':
        'aa2364a06f826f4562da9aa063e6909fadd9ac30287f1a8337671b18101483b6',
    'usr/lib/ovip/UIFramework/HMIMasterClientLib/libHMIMasterClientLib.so.1.0.0':
        '61ae34c1db657799595cf057ce6b6d1bbbea3e6be1fc2b2382d2ae7dd807fd04',
    'usr/lib/ovip/AppFwk/Domains/libHmiAfwkService.so.1.0.0':
        'b3dd9081676e12ff9ce16e60e750a0c100db7199f56487a4748ac966e8ebc607',
    'lib/libc.so.6': 'dfe6371966bc0cb94fdf1531943e423279235743aa670bba7fbfc41a661316cc',
    'lib/libpthread.so.0': '8060ea8b9872da8d16eb306d0e390811d75596dd1b8bc5ed6e364e1bb82dec32',
    'usr/lib/ovip/UIFramework/ScreenManager/libHmiScreenManager.so.1.0.0':
        'c39051c79f12341fa387b40da2f516ffb798df21eea35303ee65bb6f5ca96d25',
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


def mapping_provenance(trace):
    """master_code logs each (site, code) once, before its first callback.

    ScreenManager shares the PCs but never dispatches a registration callback.
    Earlier provider-only prefixes need no broker mapping.
    """
    seen = set()
    entered = False
    for line in trace.splitlines():
        if line.startswith('mapping'):
            match = re.fullmatch(r'mapping site=(24|31) code=(master|screen)', line)
            if not match or match.groups() in seen:
                return False
            seen.add(match.groups())
        elif line.startswith('entry'):
            if ('31', 'master') not in seen or not re.fullmatch(r'entry broker=[1-4]', line):
                return False
            entered = True
        elif re.fullmatch(r'reg [0-9]+ [12] broker', line):
            if not entered or ('24', 'master') not in seen:
                return False
    return True


def registration_summary(trace, events):
    """Report only a prefix of the pinned numeric path, never a service cause.

    'outbound' is the provider's NoReply send; 'broker_slot_entry' only marks
    that the master's ClientBroker slot ran before the first HOME scan. Neither
    attributes a numeric row to a service reply or a dropped message.
    """
    unknown = {'coverage': 'incomplete'}
    if len(events) != 2 or any('scan' not in e for e in events):
        return unknown
    armed = ARMED.match(trace)
    if not armed or armed['sites'] not in ('34', str(SITES)) or not mapping_provenance(trace):
        return unknown
    entries = 0
    for line in trace.splitlines():
        if line.startswith('scan seq='):
            break
        match = re.fullmatch(r'entry broker=([1-4])', line)
        if match:
            if int(match[1]) != entries + 1:
                return unknown
            entries += 1
    paths = [[], []]
    snapshots = []
    serial = 0
    for line in trace.splitlines():
        if not line.startswith('reg'):
            continue
        serial += 1
        match = re.fullmatch(r'reg (\d{1,2}) ([012]) ([a-z0-9]+)', line)
        if not match or int(match[1]) != serial or serial > 64 or len(snapshots) == 2:
            return unknown
        row, event = int(match[2]), match[3]
        if row:
            paths[row-1].append(event)
        elif event in ('available', 'unavailable'):
            for path in paths:
                if path:
                    path.append(event)
        elif event == 'home' + str(len(snapshots)+1):
            index = len(snapshots)
            seq = events[index]['sequence']
            if not (trace.find(f'guard seq={seq} allowed=1\n') < trace.find(line+'\n')
                    < trace.find(f'scan seq={seq} rows=')):
                return unknown
            snapshot = {}
            for path, output in zip(paths, ('32/0/178', '2/0/9773')):
                if path[:2] == ['request', 'ready']:
                    expected = ['request', 'ready', 'direct']
                elif path[:2] == ['request', 'deferred']:
                    expected = ['request', 'deferred', 'available', 'replay']
                else:
                    return unknown
                expected += ['provider', 'outbound', 'broker', 'master',
                             'appended', 'removed']
                stages = [x for x in path if x != 'unavailable']
                if stages != expected[:len(stages)]:
                    return unknown
                retained = stages[-1] == 'appended'
                count = sum(events[index]['scan']['outputs'][output].values())
                if count != int(retained):
                    return unknown
                item = {'observed': path.copy(), 'retained': retained}
                if not retained and stages[-1] != 'removed':
                    item['first_unobserved'] = expected[len(stages)]
                snapshot[output] = item
            snapshots.append(snapshot)
        else:
            return unknown
    if len(snapshots) != 2:
        return unknown
    return {'coverage': 'numeric-path', 'at_home': snapshots,
            'broker_slot_entry': entries > 0}


def summarize(trace, console, observed):
    """Match only complete, consistent evidence. Never affect the P0 verdict."""
    def unknown(reason):
        return {'attributed': False, 'reason': reason}

    if not observed or not observed.get('snapshot_on') or not re.search(
            r'(?:^| )-plugin file=[^, ]+/home-trace\.so,out=', observed.get('argv') or ''):
        return unknown('plugin-or-snapshot-unobserved')
    if not ARMED.match(trace):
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
    # Slot-entry markers may fall inside a HOME window; they are not rows.
    lines = [s for s in trace.splitlines()
             if not re.fullmatch(r'entry broker=[1-4]|mapping site=(?:24|31) code=(?:master|screen)|gap-site site=[0-9]+', s)]
    for line in lines[1:]:
        match = re.fullmatch(r'home seq=([1-8]) pid=(\d+) tid=([1-9]\d*) fd=(\d+) count=5', line)
        if not match:
            continue
        seq, reader, tid, descriptor = match.groups()
        if reader != pid or descriptor != fd or int(pid) <= 0:
            return unknown('identity-mismatch')
        rows = [s for s in lines if s.split()[1:2] == ['seq=' + seq]]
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
    if not events or not mapping_provenance(trace):
        result = unknown('no-verified-home-return' if not events else 'mapping-provenance')
        result['registration'] = {'coverage': 'incomplete'}
        result['partial'] = {
            'events': events,
            'records': [line for line in lines[1:] if re.fullmatch(
                r'reg [0-9]{1,2} [012] [a-z0-9]+', line)][:64],
        }
        return result
    return {'attributed': True, 'events': events,
            'registration': registration_summary(trace, events)}


AEC_EVENT_LINE = re.compile(
    r'^aec_sites event=([a-z_]+) hmi=([01]) calls=([01]) homes=(0|[1-9][0-9]{0,9})'
    r'(.*)$')
AEC_REJECT_LINE = re.compile(
    r'^aec_reject site=([a-z_]+) count=([1-9][0-9]*) base=([0-9a-f]{8})$')
CAROUSEL_LINE = re.compile(
    r'^carousel event=([a-z_]+) homes=(0|[1-9][0-9]{0,9}) cpu=([0-3])$')
UINT32_MAX = 0xffffffff


def _aec_event_suffix(index, count, suffix):
    """Match only the ordered optional fields emitted for this observer site."""
    if count == 18:
        fields = ''
        if index <= 8 or index in (14, 15):
            fields += r' control_pages=[01]{3}'
        if index == 5:
            fields += r'(?: state=(0|[1-9][0-9]{0,9}))?'
        elif index == 6:
            fields += r'(?: prior=(0|[1-9][0-9]{0,9}) state=(0|[1-9][0-9]{0,9}))?'
        elif index == 12:
            fields += r'(?: loaded=[01])?'
        match = re.fullmatch(fields, suffix)
        return match is not None and all(
            value is None or int(value) <= UINT32_MAX for value in match.groups())

    candidate_sites = {1, 2, 3, 4, 18, 19, 20, 21, 22, 23, 24, 25, 26}
    fields = ''
    if index in candidate_sites:
        fields += r'(?: candidate=return_chain translated=[0-9a-f]{8})?'
    if index <= 8 or index in (14, 15):
        fields += r' control_pages=[01]{3}'
    if index <= 8 or index >= 18:
        fields += r' bias=[0-9a-f]{8} cpu=[0-3](?: got=[0-9a-f]{8})?(?: lr=[0-9a-f]{8})?'
        extra = {
            1: r'(?: self=[0-9a-f]{8} id=[0-9a-f]{16} ctx=[0-9a-f]{8})?',
            2: r'(?: self=[0-9a-f]{8} id=[0-9a-f]{16} ctx=[0-9a-f]{8})?',
            3: r'(?: saved=[0-9a-f]{8})?',
            18: r'(?: self=[0-9a-f]{8} id=[0-9a-f]{16} ctx=[0-9a-f]{8})?',
            20: r'(?: saved=[0-9a-f]{8})?',
            23: r'(?: resume=[0-9a-f]{8})?',
            26: r'(?: saved=[0-9a-f]{8})?',
        }.get(index, '')
        fields += rf'(?: sp=[0-9a-f]{{8}}{extra})?'
    if index == 5:
        fields += r' state=(0|[1-9][0-9]{0,9})'
    elif index == 6:
        fields += r' prior=(0|[1-9][0-9]{0,9}) state=(0|[1-9][0-9]{0,9})'
    elif index == 12:
        fields += r' loaded=[01]'
    match = re.fullmatch(fields, suffix)
    return match is not None and all(
        value is None or int(value) <= UINT32_MAX for value in match.groups())


def w87_readout(trace):
    """Validate a W87 trace without inferring missing events or image identity.

    Only a matching HMI page fingerprint attributes an event to the internal
    image; every other AEC observation remains explicitly unknown.
    """
    lines = trace.splitlines()
    armed_lines = [line for line in lines if line.startswith('armed')]
    if len(armed_lines) != 1:
        return {'valid': False, 'reason': 'not-armed'}
    armed = re.fullmatch(r'armed api=7 sites=(0|[1-9][0-9]*)', armed_lines[0])
    if not armed:
        return {'valid': False, 'reason': 'malformed-arm-record',
                'line': armed_lines[0]}
    site_count = int(armed[1])
    if site_count != SITES:
        return {'valid': False, 'reason': 'unexpected-site-count',
                'sites': site_count}

    stop = []
    for line in lines:
        match = re.fullmatch(r'stop reason=([a-z_]+)', line)
        if line.startswith('stop reason=') and (not match or match[1] not in STOP_REASONS):
            return {'valid': False, 'reason': 'malformed-stop-record', 'line': line}
        if match:
            stop.append(line)
    if stop:
        return {'valid': False, 'reason': 'trace-stopped', 'lines': stop[:8]}

    aec_arm_lines = [line for line in lines if line.startswith('aec_armed')]
    if len(aec_arm_lines) > 1:
        return {'valid': False, 'reason': 'malformed-aec-arm-record'}
    aec_armed = (re.fullmatch(r'aec_armed sites=(0|[1-9][0-9]*)', aec_arm_lines[0])
                 if aec_arm_lines else None)
    if aec_arm_lines and not aec_armed:
        return {'valid': False, 'reason': 'malformed-aec-arm-record',
                'line': aec_arm_lines[0]}
    if aec_armed:
        aec_count = int(aec_armed[1])
        if aec_count not in (18, AEC_SITES):
            return {'valid': False, 'reason': 'unexpected-aec-site-count',
                    'aec_sites': aec_count}
    elif any(line.startswith(('aec_sites', 'aec_reject')) for line in lines):
        return {'valid': False, 'reason': 'aec-lines-without-arm'}

    aec = []
    rejects = []
    carousel = []
    for line in lines:
        if line.startswith('aec_sites'):
            match = AEC_EVENT_LINE.fullmatch(line)
            if not match or match[1] not in AEC_EVENT_INDEX:
                return {'valid': False, 'reason': 'malformed-aec-record', 'line': line}
            if int(match[4]) > UINT32_MAX:
                return {'valid': False, 'reason': 'malformed-aec-record', 'line': line}
            index = AEC_EVENT_INDEX[match[1]]
            if aec_armed and index >= int(aec_armed[1]):
                return {'valid': False, 'reason': 'aec-event-outside-site-count',
                        'line': line, 'aec_sites': int(aec_armed[1])}
            if not _aec_event_suffix(index, int(aec_armed[1]), match[5]):
                return {'valid': False, 'reason': 'malformed-aec-record', 'line': line}
            item = {'event': match[1], 'hmi': int(match[2]),
                    'calls': int(match[3]), 'homes': int(match[4]),
                    'image': 'internal' if match[2] == '1' else 'unknown'}
            control_pages = re.search(r'(?:^| )control_pages=([01]{3})(?: |$)', match[5])
            if control_pages:
                item['control_pages'] = control_pages[1]
            aec.append(item)
        elif line.startswith('aec_reject'):
            match = AEC_REJECT_LINE.fullmatch(line)
            if not match or match[1] not in AEC_EVENT_INDEX:
                return {'valid': False, 'reason': 'malformed-aec-reject', 'line': line}
            index = AEC_EVENT_INDEX[match[1]]
            if aec_armed and (int(aec_armed[1]) == 18 or index >= int(aec_armed[1])):
                return {'valid': False, 'reason': 'aec-event-outside-site-count',
                        'line': line, 'aec_sites': int(aec_armed[1])}
            if int(match[2]) & (int(match[2]) - 1):
                return {'valid': False, 'reason': 'malformed-aec-reject', 'line': line}
            if int(match[2]) > UINT32_MAX:
                return {'valid': False, 'reason': 'malformed-aec-reject', 'line': line}
            rejects.append({'site': match[1], 'count': int(match[2]),
                            'base': match[3], 'image': 'unknown'})
        elif line.startswith('carousel'):
            match = CAROUSEL_LINE.fullmatch(line)
            if not match or match[1] not in CAROUSEL_EVENTS:
                return {'valid': False, 'reason': 'malformed-carousel-record', 'line': line}
            if int(match[2]) > UINT32_MAX:
                return {'valid': False, 'reason': 'malformed-carousel-record', 'line': line}
            carousel.append({'event': match[1], 'homes': int(match[2]),
                             'cpu': int(match[3])})

    if aec_armed and not aec and not rejects:
        return {'valid': False, 'reason': 'aec-armed-with-no-records'}

    return {
        'valid': True,
        'observer': {'api': 7, 'sites': site_count,
                     'aec_sites': int(aec_armed[1]) if aec_armed else None},
        'aec_observed': aec,
        'aec_rejected': rejects,
        'carousel_observed': carousel,
        'coverage': 'w87-readout',
        'inferences': [],
    }


if __name__ == '__main__':
    if len(sys.argv) == 3 and sys.argv[1] == '--w87-readout':
        result = w87_readout(Path(sys.argv[2]).read_text())
        print(json.dumps(result, sort_keys=True))
        raise SystemExit(0 if result['valid'] else 1)
    build(Path.home() / 'nac-qemu-native/qemu-system-arm',
          *(Path(arg) for arg in sys.argv[1:]))
