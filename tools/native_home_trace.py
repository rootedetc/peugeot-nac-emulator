"""Pinned native QEMU HOME observer build and conservative offline readout.

The readout validates the opt-in W87 records (lifecycle and relocated AEC
observations) without inferring transitions from absence. Offline:
  python3 tools/native_home_trace.py --w87-readout <raw-home-trace-file>
"""
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

SOURCE = Path(__file__).with_suffix('.c')
# The trace declares how many instruction sites were instrumented, so a trace
# from an older observer cannot be read as "the guest never ran that stage".
LEGACY_SITES = 34
SITES = 44
SITE_POLICIES = {
    LEGACY_SITES: {'name': 'legacy-home-registration', 'carousel_events': frozenset()},
    SITES: {'name': 'carousel-lifecycle', 'carousel_events': frozenset(
        ('registration', 'started', 'paused', 'user_on', 'visual_off', 'handler',
         'gate', 'return_path', 'pass_gate', 'show_call', 'runup'))},
}
AEC_SITES = 28
PREVIOUS_AEC_SITES = 27
EXTENDED_AEC_SITES = 64
EXTENDED_AEC_EVENTS = (
    'backend_session', 'policy_session', 'policy_change', 'manager_change',
    'manager_available', 'service_available', 'service_get', 'manager_get',
    'startup_change', 'registration_pack', 'registration_send',
    'manager_ready', 'lc_nsm', 'lc_register', 'lc_registered', 'lc_get',
    'lc_received', 'lc_changed', 'lc_convert', 'lc_signal', 'lc_client',
    'lc_service', 'sem_update', 'session_write', 'product_pack', 'nsm_set',
    'nsm_result', 'rtp_open', 'rtp_read', 'rtp_return', 'onuser_event',
    'onuser_entry', 'onuser_dispatch', 'session_init', 'rtp_write',
    'rtp_written',
)
EXTENDED_AEC_EVENT_SET = frozenset(EXTENDED_AEC_EVENTS)
CAROUSEL_EVENTS = (
    'registration', 'started', 'paused', 'user_on', 'visual_off', 'handler',
    'gate', 'return_path', 'pass_gate', 'show_call', 'runup',
)
AEC_EVENTS = (
    'register', 'dispatch', 'reply', 'forward', 'update', 'system', 'compare',
    'start', 'pause', 'started_call', 'paused_call', 'lifecycle_call', 'loaded',
    'metadata_call', 'error', 'constructor', 'entry', 'carousel_control',
    'plt_load', 'continuation', 'id_branch', 'id_error', 'id_valid', 'reply_pop',
    'cleanup', 'available', 'context', 'system_key',
)
AEC_EVENT_INDEX = {event: index for index, event in enumerate(AEC_EVENTS)}
STOP_REASONS = ('deadline', 'opcode', 'mapping', 'sp', 'limit', 'overlap',
                'read_abi', 'registers')
MARKER_TOKENS = ('armed', 'stop', 'aec_armed', 'aec_sites', 'aec_reject',
                 'carousel', 'opcode_reject')
REG_EVENTS = ('request', 'ready', 'direct', 'deferred', 'replay', 'provider',
              'outbound', 'broker', 'master', 'appended', 'removed',
              'available', 'unavailable', 'home1', 'home2')
ARMED = re.compile(r'armed api=7(?: sites=(?P<sites>[0-9]+))?\n')
# The plugin ABI is host-independent, but the observer module must match the
# exact QEMU binary and qemu-plugin.h it is loaded into. Both hosts build the
# same v11.1.4 source, so the header digest is shared while the binaries differ.
QEMU_PINS = {
    # The current unified Cocoa build carries all nine tools/patches in
    # tools/build_qemu_native.sh order (VUC sync with NAC_VUC_HOME_TRIGGER and
    # RTP sequence stamping, I2C clean NACK, secure-CP15 migration, snapshot
    # seed, GPT 3 MHz, LCDIF (+vsync), HS usb-audio, and nac-gal2d with the
    # hardened RAM-only mapping from 2913f1d1). Re-pinned from the installed
    # Dec-25 macOS build; the earlier 02c462bf... was the seven-patch Cocoa
    # binary.
    'darwin': 'c2caf83783dc4c417555da71ad93e241b3908050b126360148562a28d4587f9f',
    # The current unified build carries all nine tools/patches in
    # tools/build_qemu_native.sh order (VUC sync with NAC_VUC_HOME_TRIGGER and
    # RTP sequence stamping, I2C clean NACK, secure-CP15 migration, snapshot
    # seed, GPT 3 MHz, LCDIF (+vsync), HS usb-audio, and nac-gal2d with the
    # hardened RAM-only mapping from 2913f1d1). Re-pinned from the installed
    # Dec-21 x86_64 build (its nac_gal2d_map calls memory_region_from_host and
    # rejects ROM/bounce mappings, confirming it includes the 2913f1d1 patch
    # revision); the earlier d504a78b... was the pre-hardening nine-patch build.
    # Linux aarch64 has no installed pin yet: qemu_pin() returns None there so
    # the plugin still builds against a matching qemu-plugin.h and API symbols.
    'linux': '21ed7c969dbb45098730368a0f82a142dd2f72ab05443614bf8dfcee4b184877',
}
HEADER_PIN = '335d4e472067e914add598b60d1f7cf0dc029cd48f62f66656d6a88c54d8d9f9'


def _qemu_src_header():
    return (Path(os.environ.get('QEMU_SRC', '/tmp/nac-native-11.1.4')) /
            'include/plugins/qemu-plugin.h')


HEADERS = {
    # Search order is the same on both hosts: the header installed beside the
    # native binary, then the v11.1.4 source tree, then an OS fallback that
    # still has to match HEADER_PIN. Homebrew qemu is 11.2.0 and will drift
    # past v11.1.4, so it is last on Darwin. Distro qemu headers are last on
    # Linux for the same reason.
    'darwin': (Path.home() / 'nac-qemu-native/include/qemu-plugin.h',
               _qemu_src_header(),
               Path('/opt/homebrew/opt/qemu/include/qemu-plugin.h'),
               Path('/usr/local/opt/qemu/include/qemu-plugin.h')),
    'linux': (Path.home() / 'nac-qemu-native/include/qemu-plugin.h',
              _qemu_src_header(),
              Path('/usr/include/qemu-plugin.h'),
              Path('/usr/include/qemu/qemu-plugin.h')),
}


def host_machine():
    try:
        return os.uname().machine
    except AttributeError:
        return ''


def qemu_pin_key():
    """Host key for QEMU_PINS. Linux x86_64 keeps the historic 'linux' pin."""
    if sys.platform == 'darwin':
        return 'darwin'
    if sys.platform == 'linux':
        machine = host_machine().lower()
        if machine in ('x86_64', 'amd64'):
            return 'linux'
        if machine in ('aarch64', 'arm64'):
            return 'linux-aarch64'
        return 'linux'
    return sys.platform


def qemu_pin():
    return QEMU_PINS.get(qemu_pin_key())


PINS = {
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


def header_candidates():
    return HEADERS.get(sys.platform, ())


def _pinned_header():
    """First header on this host whose bytes match the pinned digest."""
    candidates = header_candidates()
    for path in candidates:
        if path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest() == HEADER_PIN:
            return path
    # Keep HEADER a Path for callers/tests; build() rejects an unmatched digest.
    return candidates[0] if candidates else Path('/nonexistent/qemu-plugin.h')


HEADER = _pinned_header()


def _glib_flags():
    try:
        return subprocess.check_output(
            ['pkg-config', '--cflags', '--libs', 'glib-2.0'],
            text=True, stderr=subprocess.PIPE).split()
    except FileNotFoundError:
        raise SystemExit(
            'HOME trace needs pkg-config and GLib development files '
            '(macOS: brew install pkg-config glib; '
            'Debian/Ubuntu: apt install pkg-config libglib2.0-dev)')
    except subprocess.CalledProcessError as error:
        detail = (error.stderr or error.stdout or '').strip()
        raise SystemExit(
            'HOME trace needs GLib development files (pkg-config glib-2.0 failed)'
            + (': ' + detail if detail else '')
            + '. macOS: brew install glib; Debian/Ubuntu: apt install libglib2.0-dev')


def build(qemu, firmware, output):
    root = firmware / 'unpacked/rootfs-nand/ubifs-root'
    if sys.platform not in HEADERS:
        raise SystemExit(f'HOME trace unsupported platform: {sys.platform}')
    expected_qemu = qemu_pin()
    pins = {'header': HEADER_PIN, **PINS}
    if expected_qemu:
        pins = {'qemu': expected_qemu, **pins}
    paths = {'qemu': qemu, 'header': HEADER, 'kernel': firmware / 'emulator/images/zImage'}
    for name, expected in pins.items():
        path = paths.get(name, root / name)
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            if name == 'header':
                searched = ', '.join(str(p) for p in header_candidates())
                raise SystemExit(
                    'HOME trace unsupported build: header '
                    f'(searched {searched}; need qemu-plugin.h from the '
                    'v11.1.4 native build)')
            if name == 'qemu':
                raise SystemExit(
                    'HOME trace unsupported build: qemu '
                    f'(host={sys.platform}/{host_machine()} pin={qemu_pin_key()} '
                    f'path={path})')
            raise SystemExit(f'HOME trace unsupported build: {name}')
    if not qemu.is_file():
        raise SystemExit(f'HOME trace unsupported build: qemu (missing {qemu})')
    flags = _glib_flags()
    if sys.platform == 'darwin':
        link = ['-bundle', '-Wl,-undefined,dynamic_lookup']
        qemu_nm = ['nm', '-gU', qemu]
        module_nm = ['nm', '-gu', output]
    else:
        link = ['-shared', '-fPIC']
        qemu_nm = ['nm', '-D', '--defined-only', qemu]
        module_nm = ['nm', '-u', output]
    try:
        subprocess.run(['cc', '-std=gnu11', '-O2', '-Wall', '-Wextra', '-Werror',
                        *link, '-fvisibility=hidden',
                        '-I' + str(HEADER.parent), str(SOURCE), *flags, '-o', str(output)],
                       check=True)
    except FileNotFoundError:
        raise SystemExit(
            'HOME trace needs a C compiler (cc). '
            'macOS: xcode-select --install; Debian/Ubuntu: apt install build-essential')
    except subprocess.CalledProcessError as error:
        raise SystemExit(f'HOME trace compile failed (cc exit {error.returncode})')

    def plugin_symbols(command):
        # macOS nm prefixes C symbols with '_'; the plugin API is the same.
        names = re.findall(r'_?qemu_plugin_\w+',
                           subprocess.check_output(command, text=True))
        return {re.sub(r'^_', '', name) for name in names}

    required = plugin_symbols(module_nm)
    if not required or not required <= plugin_symbols(qemu_nm):
        raise SystemExit('HOME trace QEMU API mismatch')
    pinned = 1 if expected_qemu else 0
    print(f'NAC_HOME_TRACE_BUILD pinned={pinned} api=7 host={sys.platform}/{host_machine()}')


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
    if (not armed or armed['sites'] is None or
            _bounded_uint(armed['sites'], SITES) not in SITE_POLICIES or
            not mapping_provenance(trace)):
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
    if any(_marker_kind(line) == 'stop' for line in trace.splitlines()):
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
    r'^aec_sites event=([a-z_]+) hmi=([01]) calls=([01]) homes=([0-9]+)'
    r'(?: image=(internal|unknown))?(.*)$')
AEC_REJECT_LINE = re.compile(
    r'^aec_reject site=([a-z_]+) count=([0-9]+) base=([0-9a-f]{8})$')
AEC_REJECT_PRODUCER_LINE = re.compile(
    r'^aec_reject site=([a-z_]+) count=([0-9]+) pc=([0-9a-f]{8}) '
    r'translated_match=([01])$')
CAROUSEL_LINE = re.compile(
    r'^carousel event=([a-z_]+) homes=([0-9]+) cpu=([0-3])$')
UINT32_MAX = 0xffffffff
MAX_HOMES = 2
MAX_REJECT_COUNT = 1 << 31


def _bounded_uint(value, maximum):
    """Parse canonical decimal only after checking its length and upper bound."""
    if not re.fullmatch(r'(?:0|[1-9][0-9]*)', value):
        return None
    limit = str(maximum)
    if len(value) > len(limit) or (len(value) == len(limit) and value > limit):
        return None
    return int(value)


def _one_edit_away(left, right):
    if abs(len(left) - len(right)) > 1:
        return False
    if len(left) == len(right):
        differences = [i for i, (a, b) in enumerate(zip(left, right)) if a != b]
        return (len(differences) <= 1 or
                (len(differences) == 2 and differences[1] == differences[0] + 1 and
                 left[differences[0]] == right[differences[1]] and
                 left[differences[1]] == right[differences[0]]))
    shorter, longer = (left, right) if len(left) < len(right) else (right, left)
    i = j = skipped = 0
    while i < len(shorter) and j < len(longer):
        if shorter[i] == longer[j]:
            i += 1
            j += 1
        else:
            skipped += 1
            j += 1
            if skipped > 1:
                return False
    return True


def _marker_kind(line):
    """Recognize producer marker tokens and obvious malformed spellings."""
    token = line.split(None, 1)[0].lower() if line.split(None, 1) else ''
    for marker in MARKER_TOKENS:
        if token == marker or token.startswith(marker) or _one_edit_away(token, marker):
            return marker
    return None


def _stop_reason(line):
    if _marker_kind(line) != 'stop':
        return None, False
    match = re.fullmatch(r'stop reason=([a-z_]+)', line)
    if not match or match[1] not in STOP_REASONS:
        return None, True
    return match[1], False


def _aec_event_suffix(index, count, suffix):
    """Match only the ordered optional fields emitted for this observer site."""
    # g_get_monotonic_time() is host uptime in microseconds and can exceed
    # 32 bits after ~71 minutes; the producer prints it before candidate and
    # page fields. Older captures have no us field and remain valid.
    fields = r'(?: us=(0|[1-9][0-9]{0,18}))?'
    UINT64_MAX = (1 << 64) - 1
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
            value is None or _bounded_uint(value, UINT32_MAX) is not None
            for value in match.groups())

    candidate_sites = {1, 2, 3, 4, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27}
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
    if index in (2, 3, 4):
        fields += r'(?: context0=(0|[1-9][0-9]{0,9}))?'
    if index == 5:
        fields += r' state=(0|[1-9][0-9]{0,9})'
    elif index == 6:
        fields += r' prior=(0|[1-9][0-9]{0,9}) state=(0|[1-9][0-9]{0,9})'
    elif index == 12:
        fields += r' loaded=[01]'
    elif index == 27:
        fields += r'(?: key_equal=[01])?'
    match = re.fullmatch(fields, suffix)
    return (match is not None and
            (match[1] is None or
             _bounded_uint(match[1], UINT64_MAX) is not None) and
            all(value is None or
                _bounded_uint(value, UINT32_MAX) is not None
                for value in match.groups()[1:]))


def w87_readout(trace):
    """Validate a W87 trace without inferring missing events or image identity.

    Only a matching HMI page fingerprint attributes an event to the internal
    image; every other AEC observation remains explicitly unknown.
    """
    lines = trace.splitlines()
    marker_lines = [(line, _marker_kind(line)) for line in lines]
    armed_lines = [line for line, kind in marker_lines if kind == 'armed']
    if len(armed_lines) != 1:
        return {'valid': False, 'reason': 'not-armed'}
    armed = re.fullmatch(r'armed api=7 sites=([0-9]+)', armed_lines[0])
    if not armed:
        return {'valid': False, 'reason': 'malformed-arm-record',
                'line': armed_lines[0]}
    site_count = _bounded_uint(armed[1], SITES)
    if site_count not in SITE_POLICIES:
        return {'valid': False, 'reason': 'unexpected-site-count',
                'sites': armed[1]}

    stop = []
    for line, kind in marker_lines:
        if kind != 'stop':
            continue
        reason, malformed = _stop_reason(line)
        if malformed:
            return {'valid': False, 'reason': 'malformed-stop-record', 'line': line}
        if reason:
            stop.append(line)
    if stop:
        return {'valid': False, 'reason': 'trace-stopped', 'lines': stop[:8]}

    aec_arm_lines = [line for line, kind in marker_lines if kind == 'aec_armed']
    if len(aec_arm_lines) > 1:
        return {'valid': False, 'reason': 'malformed-aec-arm-record'}
    aec_armed = (re.fullmatch(r'aec_armed sites=([0-9]+)', aec_arm_lines[0])
                 if aec_arm_lines else None)
    if aec_arm_lines and not aec_armed:
        return {'valid': False, 'reason': 'malformed-aec-arm-record',
                'line': aec_arm_lines[0]}
    aec_count = (_bounded_uint(aec_armed[1], EXTENDED_AEC_SITES)
                 if aec_armed else None)
    if aec_armed:
        if aec_count is None:
            return {'valid': False, 'reason': 'unexpected-aec-site-count',
                    'aec_sites': aec_armed[1]}
        if aec_count not in (18, PREVIOUS_AEC_SITES, AEC_SITES, EXTENDED_AEC_SITES):
            return {'valid': False, 'reason': 'unexpected-aec-site-count',
                    'aec_sites': aec_count}
    elif any(kind in ('aec_sites', 'aec_reject')
             for _, kind in marker_lines):
        return {'valid': False, 'reason': 'aec-lines-without-arm'}

    aec = []
    rejects = []
    opcode_rejects = []
    carousel = []
    for line, kind in marker_lines:
        if kind == 'aec_sites':
            match = AEC_EVENT_LINE.fullmatch(line)
            if not match or match[1] not in AEC_EVENT_INDEX:
                return {'valid': False, 'reason': 'malformed-aec-record', 'line': line}
            homes = _bounded_uint(match[4], MAX_HOMES)
            if homes is None:
                return {'valid': False, 'reason': 'malformed-aec-record', 'line': line}
            index = AEC_EVENT_INDEX[match[1]]
            image = match[5]
            suffix = match[6]
            if ((aec_count in (AEC_SITES, EXTENDED_AEC_SITES) and image is None) or
                    (aec_count == 18 and image is not None) or
                    (image == 'internal' and (match[2] != '1' or match[3] != '1'))):
                return {'valid': False, 'reason': 'malformed-aec-record', 'line': line}
            if aec_count is not None and index >= aec_count:
                return {'valid': False, 'reason': 'aec-event-outside-site-count',
                        'line': line, 'aec_sites': aec_count}
            if not _aec_event_suffix(index, aec_count, suffix):
                return {'valid': False, 'reason': 'malformed-aec-record', 'line': line}
            item = {'event': match[1], 'hmi': int(match[2]),
                    'calls': int(match[3]), 'homes': homes,
                    'image': image if image is not None else
                    ('internal' if match[2] == '1' else 'unknown')}
            key_equal = re.search(r'(?:^| )key_equal=([01])(?: |$)', suffix)
            if key_equal:
                item['key_equal'] = int(key_equal[1])
            control_pages = re.search(r'(?:^| )control_pages=([01]{3})(?: |$)', suffix)
            if control_pages:
                item['control_pages'] = control_pages[1]
            aec.append(item)
        elif kind == 'aec_reject':
            match = AEC_REJECT_LINE.fullmatch(line)
            extended = False
            if not match:
                match = AEC_REJECT_PRODUCER_LINE.fullmatch(line)
                extended = True
            if not match or (extended and match[1] not in EXTENDED_AEC_EVENT_SET) or (
                    not extended and match[1] not in AEC_EVENT_INDEX):
                return {'valid': False, 'reason': 'malformed-aec-reject', 'line': line}
            count = _bounded_uint(match[2], MAX_REJECT_COUNT)
            if count is None or count == 0:
                return {'valid': False, 'reason': 'malformed-aec-reject', 'line': line}
            if extended:
                if aec_count != EXTENDED_AEC_SITES:
                    return {'valid': False, 'reason': 'aec-event-outside-site-count',
                            'line': line, 'aec_sites': aec_count}
            else:
                index = AEC_EVENT_INDEX[match[1]]
                if aec_count == 18 or (aec_count is not None and index >= aec_count):
                    return {'valid': False, 'reason': 'aec-event-outside-site-count',
                            'line': line, 'aec_sites': aec_count}
            if count & (count - 1):
                return {'valid': False, 'reason': 'malformed-aec-reject', 'line': line}
            rejects.append({'site': match[1], 'count': count,
                            'base': match[3], 'image': 'unknown'})
        elif kind == 'opcode_reject':
            match = re.fullmatch(r'opcode_reject site=([0-9]+) count=([0-9]+)', line)
            site = _bounded_uint(match[1], SITES - 1) if match else None
            count = _bounded_uint(match[2], MAX_REJECT_COUNT) if match else None
            if site is None or count is None or count == 0 or count & (count - 1):
                return {'valid': False, 'reason': 'malformed-opcode-reject',
                        'line': line}
            opcode_rejects.append({'site': site, 'count': count})
        elif kind == 'carousel':
            match = CAROUSEL_LINE.fullmatch(line)
            if not match or match[1] not in CAROUSEL_EVENTS:
                return {'valid': False, 'reason': 'malformed-carousel-record', 'line': line}
            homes = _bounded_uint(match[2], MAX_HOMES)
            if homes is None:
                return {'valid': False, 'reason': 'malformed-carousel-record', 'line': line}
            if match[1] not in SITE_POLICIES[site_count]['carousel_events']:
                return {'valid': False, 'reason': 'carousel-event-outside-site-coverage',
                        'line': line, 'sites': site_count}
            carousel.append({'event': match[1], 'homes': homes,
                             'cpu': int(match[3])})

    if aec_armed and not aec and not rejects:
        return {'valid': False, 'reason': 'aec-armed-with-no-records'}

    return {
        'valid': True,
        'observer': {'api': 7, 'sites': site_count,
                     'site_policy': SITE_POLICIES[site_count]['name'],
                     'aec_sites': aec_count},
        'aec_observed': aec,
        'aec_rejected': rejects,
        'opcode_rejected': opcode_rejects,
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
