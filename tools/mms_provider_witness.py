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
`--playback-state` additionally asks the provider for the opt-in
GetPlaybackStatus fixture; it is recorded separately from the provider pass
and is not a UI claim.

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
from qemu_slots import (env_for_slot, lane_args, port_for,  # noqa: E402
                        resolve_slot)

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
    ap.add_argument('--playback-state', default=None,
                    choices=('off', 'error', 'playing', 'paused', 'stopped',
                             'fastforward', 'rewind', 'still', 'trackend'),
                    help='opt-in MMS playback fixture; default off (or '
                         '$NAC_TILE_MMS_PLAYBACK) keeps the measurement-only '
                         'provider behaviour')
    a = ap.parse_args()

    # The evidence directory lives in a one-element list so the boot-retry loop
    # at the end of main() can point the ALREADY-DEFINED closures (dump/finish/
    # save) at a fresh directory for attempt 2/3. Rebinding a plain local would
    # not be visible inside those closures.
    out_box = [Path(a.out)]
    out_box[0].mkdir(parents=True, exist_ok=True)
    mode = a.mode or os.environ.get('NAC_TILE_MMS_MODE') \
        or os.environ.get('NAC_MMS_MODE') or 'mock'
    # Reference datum for the source probe: the launcher this BUILD TREE holds.
    # The guest prints md5 for /nac/nac-tile-apps.sh (the copy the payload
    # packed, which /tmp/nac is staged from) and for /tmp/nac-tile-apps.sh (this
    # working-tree file, shipped in by build_tree_ref_cmds). Comparing here makes
    # "the payload carries the hook" a computed fact rather than an eyeball
    # comparison of two hex strings.
    import hashlib
    launcher = ROOT / 'emulator-rt/guest/nac-tile-apps.sh'
    build_md5 = hashlib.md5(launcher.read_bytes()).hexdigest() if launcher.is_file() else None
    print(f'MMS LAUNCHER_REF build_md5={build_md5} file={launcher}', flush=True)
    # NAC_TILE_* so the gate's typed `export` preamble carries it into the
    # initramfs shell (see DIAG_ENV_PREFIXES in tools/qemu_rt3.py); hmi-start.sh
    # then persists it into /tmp/nac-tile-diag.env for the launcher.
    os.environ['NAC_TILE_MMS_MODE'] = mode
    os.environ['NAC_MMS_MODE'] = mode
    playback_state = a.playback_state or os.environ.get(
        'NAC_TILE_MMS_PLAYBACK', 'off')
    # NAC_TILE_* so the diag-env preamble carries it; hmi-start.sh persists it
    # and the launcher maps it to the provider's NAC_MMS_MOCK_PLAYBACK.
    os.environ['NAC_TILE_MMS_PLAYBACK'] = playback_state

    # Fleet slot (NAC_QEMU_SLOT=1..3): the gate assigns it; every 55xx port
    # shifts by 100*(slot-1). tools/qemu_slots.py is the fleet's single source
    # of truth for that mapping, so this lane takes its env and its listener
    # args from there instead of keeping a second copy. Slot 0/unset keeps the
    # historic 5555 ladder byte-for-byte.
    slot = resolve_slot()
    slot_env = env_for_slot(slot)
    for key, value in slot_env.items():
        # An explicit env value from the operator still wins.
        os.environ.setdefault(key, value)
    hmi_port = port_for('hmi', slot)
    print(f'MMS SLOT slot={slot} hmi={hmi_port} '
          f'park={os.environ.get("NAC_RT_STREAM_PARK")}', flush=True)

    # Boot defaults the other app witnesses rely on (see six_tile_witness main).
    for key, value in {
        # This lane never restores a snapshot, so it does not need the instant
        # park probe. Leaving it on makes qemu_rt3 add `hostfwd tcp::<base+50>`
        # to EVERY boot; two lanes then collide on that one host port (it cost
        # data-fleet-4 its boot: 5605 held by a slot-2 lane). Fleet brief
        # 2026-11-29: every lane except fleet-instant sets this to 0.
        'NAC_RT_STREAM_PARK': '0',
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

    def build_tree_ref_cmds():
        """Commands that put THIS build tree's launcher inside the guest.

        The source probe can only compare files it can see, and /nac is the
        payload - so a reference copy of `emulator-rt/guest/nac-tile-apps.sh` is
        written to /tmp (tmpfs: no rootfs write). Base64 keeps it newline-safe;
        each line is emitted well under the guest's ~1015-byte input limit
        (checked: longest is 734 bytes).

        Cost matters: the launcher is ~49 KiB, i.e. ~94 deliveries before the
        probe can run, all of it in front of the tile start on the same UART.
        So the reference is OPTIONAL. Without it the probe's own
        NAC_TILE_SRCPROBE_HOOKS line still answers the actual question ("does
        the body the guest runs contain the hook?"), and the payload's md5 is
        already verified offline by decoding emulator-rt/images/rt.cpio.gz
        (packed md5 == emulator-rt/guest/nac-tile-apps.sh md5, checked in
        tools/check_payload_launcher.py). Set NAC_MMS_SHIP_REF=1 to pay the
        ~94 deliveries for the in-guest self-check as well."""
        if os.environ.get('NAC_MMS_SHIP_REF', '0') != '1':
            return []
        text = launcher.read_bytes()
        import base64
        blob = base64.b64encode(text).decode()
        # NOTE: named `lines`, not `out` - `out` is the evidence directory in
        # main(), and shadowing it here would silently break every later write
        # if this ever moved into main's scope.
        lines = ['rm -f /tmp/nac-tile-apps.sh.b64']
        for i in range(0, len(blob), 700):
            lines.append(f'echo {blob[i:i + 700]} >> /tmp/nac-tile-apps.sh.b64')
        lines.append('base64 -d /tmp/nac-tile-apps.sh.b64 > /tmp/nac-tile-apps.sh; '
                     'echo NAC_TILE_SRCPROBE_REF_WRITTEN '
                     'bytes=$(/bin/busybox wc -c < /tmp/nac-tile-apps.sh)')
        return lines

    def dump(tag: str):
        con = console()
        (out_box[0] / f'console-{tag}.log').write_text(con)
        lines = con.splitlines()
        (out_box[0] / f'markers-{tag}.txt').write_text('\n'.join(lines) + '\n')
        # The provider contract: exactly the members the shipped chain called.
        prov = [l for l in lines if 'NAC_MMS_' in l]
        (out_box[0] / f'provider-calls-{tag}.txt').write_text('\n'.join(prov) + '\n')
        # D-Bus calls the shipped app itself made (media chain).
        calls = [l for l in lines if 'NAC_DBUS_CALL' in l
                 or 'NAC_TILE_' in l]
        (out_box[0] / f'app-dbus-{tag}.txt').write_text('\n'.join(calls) + '\n')
        # WHERE-IS-THE-LAUNCHER: every copy the guest shell could see, hashed.
        src = [l for l in lines if 'NAC_TILE_SRCPROBE' in l]
        (out_box[0] / f'srcprobe-{tag}.txt').write_text('\n'.join(src) + '\n')
        return src

    def srcprobe_verdict(src_lines):
        """(payload_md5, matches_build) from the probe's own markers.

        'matches_build' is only True when the payload's packed launcher and the
        host build-tree reference both hashed to the witness's build_md5 - i.e.
        the running body provably carries the Media provider hook."""
        def md5_of(path):
            for line in src_lines:
                if ' path=' + path + ' ' in line and ' md5=' in line:
                    return line.split('md5=')[-1].strip()
            return None
        shipped = md5_of('/nac/nac-tile-apps.sh')
        build = md5_of('/tmp/nac-tile-apps.sh')
        ok = bool(build_md5) and shipped == build_md5 and build == build_md5
        return shipped, ok

    def finish(tag: str, ok: bool) -> int:
        if st['finished']:
            return 0 if st['pass'] else 1
        st['finished'] = True
        src_lines = dump(tag)
        con = console()
        shipped_md5, payload_has_hook = srcprobe_verdict(src_lines)
        prov = (out_box[0] / f'provider-calls-{tag}.txt')
        prov_lines = prov.read_text().splitlines() if prov.exists() else []
        members = sorted({l.split('member=')[1].split()[0]
                          for l in prov_lines if 'member=' in l})
        n_calls = len([l for l in prov_lines if 'member=' in l])
        # Playback fixture is a separate, opt-in observation. It is recorded
        # but never folded into the provider pass: a source row can be served
        # without the app ever asking for playback state.
        play_calls = [l for l in prov_lines
                      if 'NAC_MMS_MOCK_CALL' in l
                      and 'member=GetPlaybackStatus' in l]
        play_replies = [l for l in prov_lines
                        if 'NAC_MMS_MOCK_REPLY' in l
                        and 'member=GetPlaybackStatus' in l]
        play_fixture = [l for l in prov_lines
                        if 'NAC_MMS_MOCK_PLAYBACK_FIXTURE' in l]
        owned = ('NAC_MMS_MOCK_NAME_OWNED' in con
                 or 'NAC_MMS_PROVIDER_PREOWNED' in con)
        ready = 'NAC_MMS_PROVIDER_READY' in con
        busy = ('NAC_MMS_MOCK_NAME_BUSY' in con
                or 'NAC_MMS_PROVIDER_BUSY' in con)
        # NAC_MMS_PROVIDER_READY is only printed after the launcher grepped
        # NAC_MMS_MOCK_NAME_OWNED out of /tmp/nac-mms-mock.log, so READY is
        # itself proof that the provider owned the name - the marker never has
        # to reach the console (data-2026-12-01/f3-media-run8 owned
        # com.contiautomotive.Multimedia with secs=0 and this witness still
        # reported provider_name_owned=false). Treat READY as ownership, and
        # keep the direct markers for the pre-owned/busy cases.
        owned = owned or ready
        launched = 'NAC_TILE_APP_LAUNCH tile=media' in con
        # FAIL-CLOSED verdict. A frame alone proves the shipped app rendered its
        # shell (data-fleet-2 "passed" on the CAROUSEL at 10712 px while the
        # provider was never started). Populated content is only claimed when a
        # provider actually owned the name AND the shipped chain called it.
        if not launched:
            reason = 'media_app_never_launched'
        elif busy:
            reason = 'provider_name_busy_real_mms_owns_it'
        elif not (owned and ready):
            reason = 'provider_never_started'
        elif n_calls == 0:
            reason = 'provider_started_but_never_called'
        elif not st['media_saved']:
            reason = 'provider_called_but_no_frame'
        else:
            reason = 'provider_served_the_app'
        ok = ok and reason == 'provider_served_the_app'
        summary = {
            'mode': mode,
            'pass': ok,
            'reason': reason,
            'media_pixels': st['media_nb'],
            'threshold': a.threshold,
            'stream_connected': 'NAC_RT_STREAM_CONNECTED' in con,
            'provider_name_owned': owned,
            'provider_busy': busy,
            'provider_ready': ready,
            'provider_members': members,
            'provider_calls': n_calls,
            'playback_state_env': playback_state,
            'playback_fixture': bool(play_fixture),
            'playback_calls': len(play_calls),
            'playback_replies': len(play_replies),
            # True only when the provider logged the fixture AND the shipped
            # chain called GetPlaybackStatus AND the provider answered with the
            # pinned struct. A frame is still required for any UI claim, so
            # this flag is an interface observation, not a UI pass.
            'playback_observed': bool(play_fixture and play_calls
                                      and play_replies),
            'app_launch': launched,
            'build_md5': build_md5,
            'shipped_launcher_md5': shipped_md5,
            'payload_carries_hook': payload_has_hook,
            'app_show': 'NAC_TILE_APP_SHOW_SENT tile=media' in con,
            'evidence': str(out_box[0]),
            'vehicle_tested': False, 'installable': False,
            'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
        }
        (out_box[0] / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n')
        print('MMS SUMMARY ' + json.dumps(summary, sort_keys=True), flush=True)
        print(f'MMS DONE pass={ok} reason={reason}', flush=True)
        return 0 if ok else 1

    def save(server, tag: str):
        frames = getattr(server, 'stream_frames', {}) or {}
        frame = frames.get('media') or frames.get('app0') or frames.get('MediaApp')
        if frame is None:
            print(f'MMS {tag}: no media frame yet', flush=True)
            return None
        (out_box[0] / f'{tag}.ppm').write_bytes(frame.ppm())
        server.save_png(out_box[0] / f'{tag}.png')
        nb = nonblack(frame)
        print(f'MMS {tag} pixels={nb} '
              f'size={frame.width}x{frame.height}', flush=True)
        return frame

    def witness(server, binary, *, scale, snapshot_path, poll_child):
        del binary, scale, snapshot_path
        st['t0'] = time.monotonic()
        print(f'MMS VIEWER_START mode={mode} playback={playback_state}',
              flush=True)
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
                # WHERE-IS-THE-LAUNCHER probe. data-fleet-3..5 never showed a
                # single NAC_MMS_PROVIDER_* line although source reading (and an
                # offline call) says it is the hook's first action. That is
                # either a stale launcher body in the payload or a delivery
                # failure; no env change separates those. The probe hashes the
                # copies the shell can see and says whether each body carries
                # the hook. The optional build-tree reference adds an in-guest
                # self-check (NAC_MMS_SHIP_REF=1, ~94 UART deliveries).
                for line in build_tree_ref_cmds():
                    send_cmd(line)
                st['ref_shipped'] = True
                st['ref_needed'] = os.environ.get('NAC_MMS_SHIP_REF', '0') == '1'
                if mode == 'real':
                    send_cmd('mkdir -p /media/datastore_rw/jukebox /var/lib/mms; '
                             'echo NAC_MMS_REAL_PREP >/dev/console; '
                             'sh /tmp/nac/nac-tile-apps.sh start media 2>&1; '
                             'echo NAC_MMS_QUEUED tile=media # router')
                else:
                    send_cmd('sh /tmp/nac/nac-tile-apps.sh start media 2>&1; '
                             'echo NAC_MMS_QUEUED tile=media # router')
                print('MMS tile start queued', flush=True)

            # Stage 1b: run the probe (a separate step, so it can never cost the
            # tile). With the reference shipped it waits for the file; without
            # it (default) the probe still reports the hook's presence in the
            # body the guest actually executes.
            if st.get('ref_shipped') and not st.get('probed_src') and (
                    not st.get('ref_needed')
                    or 'NAC_TILE_SRCPROBE_REF_WRITTEN' in con):
                st['probed_src'] = True
                send_cmd('NAC_TILE_SRCPROBE=1 '
                         'NAC_TILE_SRCPROBE_REF=/tmp/nac-tile-apps.sh '
                         'sh /tmp/nac/nac-tile-srcprobe.sh 2>&1; '
                         'echo NAC_TILE_SRCPROBE_DONE')
                print('MMS source probe queued', flush=True)

            # Stage 2: media stream above threshold -> capture + dump contract.
            if launched and st['stage'] >= 1:
                frames = getattr(server, 'stream_frames', {}) or {}
                frame = (frames.get('media') or frames.get('app0')
                         or frames.get('MediaApp'))
                nb = nonblack(frame)
                if nb:
                    st['media_nb'] = max(st['media_nb'], nb)
                # The 5556 stream only carries the MediaApp's own QML once the
                # app has connected to it (NAC_RT_STREAM_CONNECTED in its log /
                # the console). Before that the port can still hold a stale or
                # HMI-derived frame - which is exactly how data-fleet-2 counted
                # the CAROUSEL as a media screen. Require the connection.
                connected = ('NAC_RT_STREAM_CONNECTED' in con)
                if connected:
                    st['connected'] = True
                if st.get('connected') and nb >= a.threshold and not st['media_saved']:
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
                    # finish() re-derives the verdict from the markers, so an
                    # unconditional True here cannot turn a carousel into a pass.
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
    # Ports come from the fleet-wide shared map (tools/qemu_slots.py): explicit,
    # then NAC_QEMU_SLOT (gate), then NAC_QEMU_SLOT_PREF, then legacy 5555.
    # NAC_RT_APPS=auto needs all seven listeners up before boot even though only
    # the media app is started, so the app can connect to its port later.
    #
    # do NOT re-import qemu_slots here: in Python a function-local import binds
    # the name for the WHOLE of main(), so the `slot = resolve_slot()` at the
    # top of main raised UnboundLocalError and the witness died right after the
    # gate handed it a slot, before QEMU. (That is why data-fleet-4/5 produced
    # no console at all.) The module-level import at the top of this file is
    # the single source; reuse it.
    slot = resolve_slot()
    for key, value in env_for_slot(slot).items():
        os.environ.setdefault(key, value)
    lane = lane_args(slot)
    print(f'MMS PORTS slot={slot} ' + ' '.join(lane), flush=True)
    sys.argv = [sys.argv[0],
                '--mode', 'combined',
                *lane,
                '--focus', 'hmi',
                '--console-commands',
                '--view-mode', 'replace',
                '--click-transform', 'none']
    if sys.platform == 'darwin':
        run_visible_emu.run_native_viewer = witness
    else:
        run_visible_emu.run_headless_viewer = witness

    # ---- boot retry (opt-out: SIX_BOOT_RETRIES=0) -------------------------
    # The B8 master stall hits roughly every second boot on the owner Mac: the
    # boot proceeds but org.ovip.uifwk is never owned, so the carousel never
    # reaches NAC_RT_COMBINED_CAROUSEL_READY and this witness produces no
    # result at all (it stops at media_app_never_launched with media_pixels=0,
    # which is indistinguishable from a real "app did not show"). A stalled
    # boot therefore wastes a gate slot without telling us anything.
    #
    # A retry is honest only if it is LABELLED: the first attempt keeps its own
    # evidence directory and its no-claim, and the retry gets a new directory
    # named <out>-attemptN. Retries never re-run an attempt that produced a
    # real verdict (a provider that owned the name, or a launched app), because
    # those are results, not stalls.
    retries = int(os.environ.get('SIX_BOOT_RETRIES', '3'))
    rc = run_visible_emu.main()
    attempt = 1
    while attempt <= retries:
        summary = out_box[0] / 'summary.json'
        stalled = False
        try:
            s = json.loads(summary.read_text())
            stalled = (not s.get('app_launch')) and (not s.get('provider_name_owned'))
        except (OSError, ValueError):
            stalled = False
        if not stalled:
            break
        attempt += 1
        nxt = out_box[0].parent / f'{out_box[0].name}-attempt{attempt}'
        nxt.mkdir(parents=True, exist_ok=True)
        print(f'MMS BOOT_RETRY reason=no_carousel attempt={attempt} '
              f'first={out_box[0]} next={nxt}', flush=True)
        out_box[0] = nxt
        st['finished'] = False
        st['stage'] = 0
        st['media_saved'] = False
        rc = run_visible_emu.main()
    return rc


if __name__ == '__main__':
    sys.exit(main())
