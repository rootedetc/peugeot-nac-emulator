#!/usr/bin/env python3
"""Media provider witness: does the stock Media chain populate from a provider?

What this proves (or disproves) in ONE gated boot:
  * whether /usr/bin/mms can start and own com.contiautomotive.Multimedia in
    QEMU (the clean path: no mock at all), or
  * whether the stand-in provider libNacMmsMock.so owns that name and the
    shipped MediaApp's IMediaServices chain then asks it for content.

The D-Bus calls the shipped framework makes are logged by the provider
(NAC_MMS_MOCK_CALL member=... sig=...) so the provider CONTRACT is measured,
not guessed. The Media tile's own stream (port 5556) is captured: those pixels
come only from the shipped MEDIA_0008 QML.

NO host drawing, no fixture pixels, no QML edits. vehicle_tested=false.

Usage (one QEMU, inside the gate):
  NAC_MMS_MODE=mock sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
      --out evidence/data-fleet-1 --secs 900
  NAC_MMS_MODE=real sh tools/qemu_gate.sh python3 -u tools/mms_provider_witness.py \
      --out evidence/data-fleet-mms --secs 900
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import run_visible_emu  # noqa: E402
from headless_witness import run_headless_viewer as HEADLESS_LOOP  # noqa: E402

STATE: dict = {}
REAL_POPEN = run_visible_emu.subprocess.Popen


def nonblack(frame):
    if frame is None:
        return 0
    p = frame.pixels
    return sum(1 for i in range(0, len(p), 3) if p[i:i + 3] != b'\x00\x00\x00')


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--secs', type=float, default=900,
                    help='total budget from viewer start')
    ap.add_argument('--app-wait', type=float, default=240,
                    help='seconds to wait for the media stream above threshold')
    ap.add_argument('--settle', type=float, default=10)
    ap.add_argument('--mode', choices=('mock', 'real'), default=None,
                    help='provider mode; defaults to $NAC_MMS_MODE (off=>mock)')
    ap.add_argument('--threshold', type=int, default=8000)
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    mode = a.mode or os.environ.get('NAC_MMS_MODE') or 'mock'
    os.environ['NAC_MMS_MODE'] = mode

    # Fleet slot (NAC_QEMU_SLOT=1..3): the gate assigns it; every 55xx port
    # shifts by 100*(slot-1). The guest HMI port, the guest app-stream offset
    # and this witness's listeners must all agree, so all three are derived
    # from this one value. Slot 1 = the historic, unshifted ladder.
    slot = int(os.environ.get('NAC_QEMU_SLOT') or 1)
    shift = 100 * (slot - 1)
    hmi_port = 5555 + shift
    if shift:
        os.environ['NAC_RT_PORT'] = str(hmi_port)
        os.environ['NAC_RT_HMI_PORT'] = str(hmi_port)
        os.environ['NAC_RT_APP_PORT_BASE'] = str(hmi_port + 1)
    print(f'MMS SLOT slot={slot} shift={shift} hmi={hmi_port}', flush=True)

    # Boot defaults the other app witnesses rely on (see six_tile_witness main).
    for key, value in {
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '0',
        'NAC_RT_DBUS_TRACE': '1', 'NAC_RT_APPS': 'auto',
        'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_GROUP_PLUGINS': 'internal', 'NAC_RT_HMI_TAIL': '0',
        'NAC_RT_DLT': '0', 'NAC_TILE_MAX_APPS': '2',
        'NAC_RT_SEED_RCT': '1', 'NAC_W1_ONCE': '1',
        'NAC_RT_TILE_LUC_SET_APP': '1',
        # Fleet brief: every lane except instant-boot sets this. With the
        # default, qemu_rt3 adds hostfwd tcp::<base+50> to every boot and two
        # lanes on one slot collide on that host port (cost data run4 a boot).
        # The park probe is an instant-boot concern only.
        'NAC_RT_STREAM_PARK': '0',
        # Three TCG guests share the host in a multi-slot window.
        'NAC_RT_SMP': '1',
    }.items():
        os.environ.setdefault(key, value)

    run_visible_emu.build_native_viewer = lambda *x, **k: 'witness-headless'
    st = {'t0': None, 'stage': 0, 'run_dir': None, 'pass': False,
          'finished': False, 'media_nb': 0, 'media_saved': False}

    def spy(cmd, *x, **k):
        try:
            st['run_dir'] = Path(cmd[cmd.index('--run-dir') + 1])
        except (ValueError, TypeError):
            pass
        return REAL_POPEN(cmd, *x, **k)
    run_visible_emu.subprocess.Popen = spy

    def console() -> str:
        rd = st['run_dir']
        if rd is None:
            return ''
        try:
            return (rd / 'console.log').read_text(errors='replace')
        except OSError:
            return ''

    def send_cmd(text: str):
        rd = st['run_dir']
        staged = rd / ('extra.cmd.new.%d' % os.getpid())
        staged.write_text(text + '\n')
        os.replace(staged, rd / 'extra.cmd')
        print('MMS CMD ->', text, flush=True)

    def dump(tag: str):
        con = console()
        (out / f'console-{tag}.log').write_text(con)
        lines = con.splitlines()
        (out / f'markers-{tag}.txt').write_text('\n'.join(lines) + '\n')
        # The provider contract: exactly the members the shipped chain called.
        prov = [l for l in lines if 'NAC_MMS_' in l]
        (out / f'provider-calls-{tag}.txt').write_text('\n'.join(prov) + '\n')
        # D-Bus calls the shipped app itself made (media chain).
        calls = [l for l in lines if 'NAC_DBUS_CALL' in l
                 or 'NAC_TILE_' in l]
        (out / f'app-dbus-{tag}.txt').write_text('\n'.join(calls) + '\n')

    def finish(tag: str, ok: bool) -> int:
        if st['finished']:
            return 0 if st['pass'] else 1
        st['finished'] = True
        st['pass'] = bool(ok)
        dump(tag)
        prov = (out / f'provider-calls-{tag}.txt')
        prov_lines = prov.read_text().splitlines() if prov.exists() else []
        members = sorted({l.split('member=')[1].split()[0]
                          for l in prov_lines if 'member=' in l})
        summary = {
            'mode': mode,
            'pass': ok,
            'media_pixels': st['media_nb'],
            'threshold': a.threshold,
            'stream_connected': 'NAC_RT_STREAM_CONNECTED' in console(),
            'provider_name_owned': 'NAC_MMS_MOCK_NAME_OWNED' in console()
                                   or 'NAC_MMS_PROVIDER_PREOWNED' in console(),
            'provider_busy': 'NAC_MMS_MOCK_NAME_BUSY' in console()
                             or 'NAC_MMS_PROVIDER_BUSY' in console(),
            'provider_ready': 'NAC_MMS_PROVIDER_READY' in console(),
            'provider_members': members,
            'provider_calls': len([l for l in prov_lines if 'member=' in l]),
            'app_launch': 'NAC_TILE_APP_LAUNCH tile=media' in console(),
            'app_show': 'NAC_TILE_APP_SHOW_SENT tile=media' in console(),
            'evidence': str(out),
            'vehicle_tested': False, 'installable': False,
            'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
        }
        (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        print('MMS SUMMARY ' + json.dumps(summary, sort_keys=True), flush=True)
        print(f'MMS DONE pass={ok}', flush=True)
        return 0 if ok else 1

    def save(server, tag: str):
        frames = getattr(server, 'stream_frames', {}) or {}
        frame = frames.get('media') or frames.get('app0') or frames.get('MediaApp')
        if frame is None:
            print(f'MMS {tag}: no media frame yet', flush=True)
            return None
        (out / f'{tag}.ppm').write_bytes(frame.ppm())
        server.save_png(out / f'{tag}.png')
        nb = nonblack(frame)
        print(f'MMS {tag} pixels={nb} '
              f'size={frame.width}x{frame.height}', flush=True)
        return frame

    def witness(server, binary, *, scale, snapshot_path, poll_child):
        del binary, scale, snapshot_path
        st['t0'] = time.monotonic()
        print(f'MMS VIEWER_START mode={mode}', flush=True)
        launched = False
        while True:
            el = time.monotonic() - st['t0']
            try:
                server.poll()
            except Exception as exc:  # noqa: BLE001
                print('MMS poll error', exc, flush=True)
            con = console()

            # Stage 1: carousel ready -> start the provider + open the tile.
            if not launched and 'NAC_RT_COMBINED_CAROUSEL_READY' in con:
                launched = True
                st['stage'] = 1
                save(server, '00-carousel')
                if mode == 'real':
                    send_cmd('mkdir -p /media/datastore_rw/jukebox /var/lib/mms; '
                             'echo NAC_MMS_REAL_PREP >/dev/console; '
                             'sh /tmp/nac/nac-tile-apps.sh start media 2>&1; '
                             'echo NAC_MMS_QUEUED tile=media # router')
                else:
                    send_cmd('sh /tmp/nac/nac-tile-apps.sh start media 2>&1; '
                             'echo NAC_MMS_QUEUED tile=media # router')
                print('MMS tile start queued', flush=True)

            # Stage 2: media stream above threshold -> capture + dump contract.
            if launched and st['stage'] >= 1:
                frames = getattr(server, 'stream_frames', {}) or {}
                frame = (frames.get('media') or frames.get('app0')
                         or frames.get('MediaApp'))
                nb = nonblack(frame)
                if nb:
                    st['media_nb'] = max(st['media_nb'], nb)
                if nb >= a.threshold and not st['media_saved']:
                    st['media_saved'] = True
                    st['stage'] = 2
                    save(server, '01-media-open')
                    time.sleep(a.settle)
                    send_cmd('tail -120 /tmp/nac-tile-apps/media.log; '
                             'echo NAC_MMS_APPLOG_END; '
                             'tail -60 /tmp/nac-mms-mock.log; '
                             'echo NAC_MMS_PROVLOG_END')
                    time.sleep(a.settle)
                    save(server, '02-media-open-final')
                    return finish('pass', True)
                # Probe once the app has had time to register/ask for data.
                if st['stage'] == 1 and el > a.app_wait and not st.get('probed'):
                    st['probed'] = True
                    send_cmd('echo NAC_MMS_DIAG; '
                             'dbus-send --system --print-reply --reply-timeout=2000 '
                             '--dest=org.freedesktop.DBus /org/freedesktop/DBus '
                             'org.freedesktop.DBus.NameHasOwner '
                             'string:com.contiautomotive.Multimedia; '
                             'tail -80 /tmp/nac-tile-apps/media.log; '
                             'echo NAC_MMS_DIAG_END')
                    time.sleep(a.settle)
                    save(server, '03-media-noshow')
                    return finish('no-show', False)

            if el > a.secs:
                save(server, 'zz-timeout')
                return finish('timeout', False)
            if poll_child() is not None:
                save(server, 'zz-child-exit')
                return finish('guest-exit', False)

    # The real entry: start the guest, then run our loop.
    # NAC_RT_APPS=auto is the tile-router lane: six app listeners must exist
    # before boot (ports 5556..5561) even though only the media app is started,
    # so the media app can connect later. See nac_multistream.combined_app_count.
    #
    # Multi-slot policy (fleet brief 2026-11-29): the gate exports
    # NAC_QEMU_SLOT=1..3 and every 55xx port shifts by 100*(slot-1). `slot` and
    # `shift` were derived once at the top of main(); deriving the base here
    # means a pinned slot actually works instead of colliding with the other
    # lanes' listeners.
    base = hmi_port
    # The guest launcher picks its app stream port from the same offset
    # (nac-tile-apps.sh start_one), so both ends agree without extra plumbing.
    os.environ.setdefault('NAC_TILE_PORT_OFFSET', str(shift))
    names = {'hmi': 0, 'media': 1, 'nav': 2, 'settings': 3,
             'phone': 4, 'apps': 5, 'drive': 6}
    names = {str(base + off): name for name, off in names.items()}
    ports = f'{base}-{base + 6}'
    print(f'MMS PORTS slot={slot} base={base} ports={ports}', flush=True)
    sys.argv = [sys.argv[0],
                '--mode', 'combined',
                '--ports', ports,
                '--stream-names', ','.join(f'{p}={n}' for p, n in names.items()),
                '--focus', 'hmi',
                '--console-commands',
                '--view-mode', 'replace',
                '--click-transform', 'none']
    if sys.platform == 'darwin':
        run_visible_emu.run_native_viewer = witness
    else:
        run_visible_emu.run_headless_viewer = witness
    return run_visible_emu.main()


if __name__ == '__main__':
    sys.exit(main())
