#!/usr/bin/env python3
"""W1 app-runtime lab: one combined boot, scripted guest diagnostics.

Unlike the six-tile witness this boot does not click tiles. It launches the
chosen app through the same on-demand launcher the tile router uses, then runs
`nac-tile-apps.sh diag` and dumps the master/app logs while the process is
alive. Read-only apart from the launcher itself; RAM/disposable.

Usage:
    W1_TILE=settings W1_EVIDENCE=evidence/w1-lab1 \
        sh tools/qemu_gate.sh python3 tools/w1_app_lab.py

Env:
    W1_TILE          tile to start (default settings)
    W1_EVIDENCE      evidence directory (default evidence/w1-lab)
    W1_PRE_SH        optional guest shell snippet run before the app starts
    W1_DIAG_AT       seconds after launch for the diag dump (default 12)
    W1_BOOT_DUMP     seconds after carousel ready for the boot-state dump (2)
    W1_END_AT        seconds after launch to finish (default 60)

vehicle_tested=false, installable=false.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))

import qemu_slots  # noqa: E402
import run_visible_emu  # noqa: E402
from headless_witness import run_headless_viewer as HEADLESS_LOOP  # noqa: E402

# Ports: one source of truth (tools/qemu_slots.py) -- explicit W1_PORT /
# W1_PORTS win, then the slot the gate assigned or the lane pinned, then the
# historic 5555 base.
SLOT = qemu_slots.resolve_slot()
TILE = os.environ.get('W1_TILE', 'settings')
MODE = os.environ.get('W1_MODE', 'combined')
EV = Path(os.environ.get('W1_EVIDENCE', ROOT / 'evidence' / 'w1-lab'))
EV.mkdir(parents=True, exist_ok=True)
PRE_SH = os.environ.get('W1_PRE_SH', '')
DIAG_AT = float(os.environ.get('W1_DIAG_AT', '12'))
BOOT_DUMP = float(os.environ.get('W1_BOOT_DUMP', '2'))
END_AT = float(os.environ.get('W1_END_AT', '60'))
STATE: dict = {}
REAL_POPEN = run_visible_emu.subprocess.Popen


def console() -> str:
    d = STATE.get('run_dir')
    try:
        return (Path(d) / 'console.log').read_text(errors='replace') if d else ''
    except OSError:
        return ''


def send_cmd(text: str) -> None:
    d = STATE.get('run_dir')
    if not d:
        return
    stage = Path(d) / ('extra.cmd.w1.%d' % os.getpid())
    stage.write_text(text + '\n')
    os.replace(stage, Path(d) / 'extra.cmd')


def dump_console(tag: str) -> None:
    d = STATE.get('run_dir')
    if d:
        try:
            shutil.copy(Path(d) / 'console.log', EV / f'console-{tag}.log')
        except OSError:
            pass


def broker_probe_cmds():
    """Guest command for the V:s ClientId broker probe (one heredoc).

    ClientIdentification::ClientId marshals as a struct with one QString, so
    the QDBusVariant body is (s) — libNacDbusCall's V: spec — not a plain
    string (RE-HMIAFKW §6's v:s leaves the id empty). A single heredoc avoids
    the extra.cmd/console quoting problems of several printf lines.
    """
    script = """cat > /tmp/w1v.sh <<'EOF'
C=/tmp/nac/libNacDbusCall.so
B='org.ovip.uifwk|/Public/Broker|org.ovip.uifwk.clientbroker.'
A='V:HMIInternalApplication'
echo W1V_BEGIN
# The profile mock is started before the master by hmi-start's
# start_profile_mock() (NAC_RT_PROFILE_MOCK=1), independent of app_services.
i=0
while [ "$i" -lt 60 ]; do
  dbus-send --system --print-reply --reply-timeout=1000 --dest=org.freedesktop.DBus /org/freedesktop/DBus org.freedesktop.DBus.NameHasOwner string:org.ovip.uifwk 2>/dev/null | grep -q 'boolean true' && break
  i=$((i+1)); sleep 1
done
echo W1V_MASTER wait=$i
c(){ NAC_DBUS_CALL="$1" LD_PRELOAD=$C /bin/busybox true; echo W1V_CALL "$1"; }
c "${B}allocateBroker|$A"
c "${B}sltStartSession|$A|s:HmiSessionState|s:HmiSessionState|b:1"
c "${B}sltInitializationDone|$A"
c "${B}setHMIInternalAppId|$A"
c "${B}sltLUCEnable"
c "${B}sltAlive|$A|s:HmiSessionState"
c "${B}sltMainScreenActive|$A|s:HmiSessionState"
echo W1V_PROFILE_LOG
tail -20 /tmp/nac-profile-mock.log 2>&1
echo W1V_MASTER_LOG
tail -40 /tmp/nac-hmi-master.log 2>&1
dbus-send --system --print-reply --dest=org.ovip.uifwk / org.freedesktop.DBus.Introspectable.Introspect 2>&1 | grep -a 'node name'
dbus-send --system --print-reply --dest=org.ovip.uifwk /com/ovip/afw/HmiAfwk/InternalAppInterface org.freedesktop.DBus.Introspectable.Introspect 2>&1 | grep -aE 'interface name|method name' | head
echo W1V_END
EOF
sh /tmp/w1v.sh"""
    return [script]


def witness(server, binary, *, scale, snapshot_path, poll_child):
    del binary, scale, snapshot_path
    st = {'stage': 0, 't0': 0.0, 't_launch': 0.0, 'boot_dump': False, 'diag': False,
          'applog': False, 'finished': False}
    # The extra.cmd channel paces characters over the emulated UART; keep each
    # diagnostic command short (the shell mangles a multi-thousand-char line).
    BOOT_CMDS = [
        ('echo W1_BOOT_BEGIN; echo W1_PS; ps; '
         'echo W1_MASTER_LOG; tail -120 /tmp/nac-hmi-master.log 2>/dev/null; '
         'echo W1_HMI_LOG; tail -30 /tmp/nac-combined-hmi.log 2>/dev/null; echo W1_PART1_END'),
        ('echo W1_NSM_BEGIN; DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket '
         '/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 '
         '--dest=org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer '
         'org.genivi.NodeStateManager.Consumer.GetNodeState 2>&1; echo W1_PART2_END'),
        ('echo W1_SESSION_BEGIN; DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket '
         '/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 '
         '--dest=org.genivi.NodeStateManager /org/genivi/NodeStateManager/Consumer '
         'org.genivi.NodeStateManager.Consumer.GetSessionState string:HmiSessionState int32:1 2>&1; '
         'echo W1_PART3_END'),
        ('echo W1_NAMES_BEGIN; DBUS_SYSTEM_BUS_ADDRESS=unix:path=/run/dbus/system_bus_socket '
         '/usr/bin/dbus-send --system --print-reply --reply-timeout=2000 '
         '--dest=org.freedesktop.DBus /org/freedesktop/DBus '
         'org.freedesktop.DBus.ListNames 2>/dev/null; echo W1_NAMES_END'),
    ]
    st['boot_cmds'] = BOOT_CMDS
    names = ('media', 'nav', 'settings', 'phone', 'apps', 'drive')

    def finish(tag: str, ok: bool) -> int:
        dump_console(tag)
        try:
            f = server.latest_frame
            if f is not None:
                server.save_png(EV / f'{tag}.png')
        except Exception:  # noqa: BLE001
            pass
        (EV / 'summary.json').write_text(json.dumps({
            'tile': TILE, 'ok': ok, 'evidence': str(EV),
            'run_dir': str(STATE.get('run_dir', '')),
            'vehicle_tested': False, 'installable': False,
            'finished': time.strftime('%Y-%m-%dT%H:%M:%S'),
        }, indent=2) + '\n')
        print(f'W1 LAB DONE ok={ok} tag={tag}', flush=True)
        return 0 if ok else 1

    def step(now: float):
        con = console()
        if st['t0'] == 0.0:
            st['t0'] = now
        if MODE == 'app':
            # The app lane starts the shipped app itself (rt-start app branch);
            # we only watch for its launch and dump state/logs around the crash.
            if st['stage'] == 0:
                if 'NAC_RT_APP_LAUNCH' in con:
                    print('W1 app lane launched', flush=True)
                    if os.environ.get('W1_BROKER_PROBE') == '1':
                        st['stage'] = 6
                        st['probe_cmds'] = broker_probe_cmds()
                        st['probe_idx'] = -1
                        st['probe_sent'] = now
                    else:
                        st['stage'] = 4
                        st['t0'] = now
                        st['t_launch'] = now
                elif now - st['t0'] > 600:
                    print('W1 app lane timeout', flush=True)
                    return finish('app-timeout', False)
                return None
        if st['stage'] == 6:
            # V:s ClientId broker probe: write a short guest script with
            # several extra.cmd lines, run it, then inspect the object tree.
            cmds = st['probe_cmds']
            if st['probe_idx'] < len(cmds) - 1:
                if now - st['probe_sent'] >= 2:
                    st['probe_idx'] += 1
                    send_cmd(cmds[st['probe_idx']])
                    st['probe_sent'] = now
                return None
            if now - st['probe_sent'] > 45:
                print('W1 broker probe finished', flush=True)
                return finish('broker-probe', True)
            return None
        if st['stage'] == 0:
            if 'NAC_RT_COMBINED_CAROUSEL_READY' in con:
                print('W1 carousel ready', flush=True)
                if os.environ.get('W1_BROKER_PROBE') == '1':
                    try:
                        f = server.latest_frame
                        if f is not None:
                            server.save_png(EV / '00-carousel.png')
                    except Exception:  # noqa: BLE001
                        pass
                    st['stage'] = 6
                    st['probe_cmds'] = broker_probe_cmds()
                    st['probe_idx'] = -1
                    st['probe_sent'] = now
                    return None
                if os.environ.get('W1_NO_APP') == '1':
                    return finish('carousel', True)
                st['stage'] = 1
                st['t0'] = now
            elif 'NAC_RT_COMBINED_HMI_DIED' in con and not st.get('hmi_dump'):
                st['hmi_dump'] = now
                send_cmd('echo W1_HMI_LOG; tail -80 /tmp/nac-combined-hmi.log 2>/dev/null; '
                         'echo W1_HMI_END')
                print('W1 HMI died; dumping its log', flush=True)
            elif 'NAC_RT_COMBINED_CAROUSEL_TIMEOUT' in con and not st.get('hmi_dump'):
                st['hmi_dump'] = now
                send_cmd('echo W1_CAROUSEL_TIMEOUT_LOG; tail -100 /tmp/nac-combined-hmi.log '
                         '2>/dev/null; echo W1_CAROUSEL_TIMEOUT_END')
                print('W1 carousel timeout; dumping HMI log', flush=True)
            elif st.get('hmi_dump') and now - st['hmi_dump'] > 12:
                print('W1 HMI died/carousel timeout before carousel', flush=True)
                return finish('hmi-died', False)
            elif now - st['t0'] > 420:
                print('W1 no carousel after 420s', flush=True)
                return finish('carousel-timeout', False)
            return None
        if st['stage'] == 1:
            if not st['boot_dump'] and now - st['t0'] >= BOOT_DUMP:
                st['boot_dump'] = True
                st['boot_idx'] = 0
                send_cmd(st['boot_cmds'][0])
                st['boot_sent'] = now
            if st['boot_dump'] and st.get('boot_idx', 0) < len(st['boot_cmds']) - 1:
                if now - st['boot_sent'] >= 6:
                    st['boot_idx'] = st.get('boot_idx', 0) + 1
                    send_cmd(st['boot_cmds'][st['boot_idx']])
                    st['boot_sent'] = now
            if (st['boot_dump'] and st.get('boot_idx', 0) == len(st['boot_cmds']) - 1
                    and now - st['boot_sent'] >= 6):
                st['stage'] = 2
                st['t0'] = now
            return None
        if st['stage'] == 2:
            if PRE_SH:
                send_cmd(PRE_SH)
                st['stage'] = 3
                st['t0'] = now
                return None
            st['stage'] = 3
            st['t0'] = now
            return None
        if st['stage'] == 3:
            # Wait for the pre-command output to settle, then launch the app.
            send_cmd(f'sh /tmp/nac/nac-tile-apps.sh start {TILE} 2>&1 | '
                     f'/bin/busybox tee -a /tmp/nac-tile-apps.log')
            print(f'W1 launch {TILE}', flush=True)
            st['stage'] = 4
            st['t0'] = now
            st['t_launch'] = now
            return None
        if st['stage'] == 4:
            if not st['diag'] and now - st['t_launch'] >= DIAG_AT:
                st['diag'] = True
                send_cmd(f'echo W1_DIAG_BEGIN; sh /tmp/nac/nac-tile-apps.sh diag {TILE} '
                         f'2>&1 | head -300; echo W1_DIAG_END')
            if not st['applog'] and now - st['t_launch'] >= DIAG_AT + 6:
                st['applog'] = True
                send_cmd(f'echo W1_APPLOG_BEGIN; tail -300 /tmp/nac-tile-apps/{TILE}.log 2>/dev/null; '
                         f'echo W1_APPLOG_END; echo W1_AFTER_PS; ps; echo W1_AFTER_END')
            if now - st['t_launch'] >= END_AT:
                st['stage'] = 5
            return None
        if st['stage'] == 5:
            return finish('final', True)
        return None

    def observe():
        try:
            v = step(time.monotonic())
        except Exception as exc:  # noqa: BLE001 - never leave QEMU orphaned
            print(f'W1 lab exception: {exc!r}', flush=True)
            return finish('exception', False)
        return v if v is not None else poll_child()

    rc = HEADLESS_LOOP(server, None, scale=1, snapshot_path=None, poll_child=observe)
    return 0 if rc == 0 else (rc or 1)


def spy(cmd, *a, **k):
    try:
        STATE['run_dir'] = cmd[cmd.index('--run-dir') + 1]
    except (ValueError, TypeError):
        pass
    return REAL_POPEN(cmd, *a, **k)


def main() -> int:
    os.environ.update({
        'NAC_RT_W': '1920', 'NAC_RT_H': '720',
        'NAC_RT_COMPOSE': '1', 'NAC_RT_STATUSBAR_SHOW': '1',
        'NAC_RT_CAROUSEL_TEST': '1', 'NAC_RT_CAROUSEL_KEEP_OPEN': '1',
        'NAC_RT_SUPPRESS_ONOFF': '1', 'NAC_RT_PEUGEOT_WELCOME': '1',
        'NAC_RT_TRACE_HMI': '1', 'NAC_RT_SCREEN_DEBUG': '1',
        'NAC_RT_AEC_DEBUG': '1', 'NAC_RT_APPS': 'auto',
        'NAC_RT_SIDEBAR_SETTINGS_APP': '0',
        'NAC_RT_GROUP_PLUGINS': 'internal',
        'NAC_RT_HMI_TAIL': '0', 'NAC_RT_DLT': '0',
        'NAC_TILE_MAX_APPS': '2',
    })
    run_visible_emu.build_native_viewer = lambda *a, **k: 'witness-headless'
    run_visible_emu.run_native_viewer = witness
    run_visible_emu.subprocess.Popen = spy
    if MODE == 'app':
        app = {'settings': '/usr/bin/ovip/Settings/SettingsApp',
               'drive': '/usr/bin/ovip/Vehicle/DriveApplication/DriveApplication'}.get(TILE, TILE)
        os.environ['NAC_RT_APP'] = app
        os.environ.setdefault('NAC_RT_DBUS_TRACE', '1')
        # One app listener: explicit W1_PORT wins, else the slot's first app
        # stream (5556 historic). The old default 5655 was slot 2's HMI port,
        # so a slot-2 lane collided with this lab.
        app_port = (qemu_slots.explicit_port(os.environ.get('W1_PORT'))
                    or qemu_slots.port_for('media', SLOT))
        sys.argv = ['w1-app-lab', '--mode', 'app', '--skip-build',
                    '--console-commands', '--port', str(app_port),
                    '--scale', '1']
        return run_visible_emu.main()
    sys.argv = (['w1-app-lab', '--mode', 'combined', '--skip-build',
                 '--console-commands']
                + qemu_slots.lane_args(
                    SLOT,
                    explicit_ports=os.environ.get('W1_PORTS'),
                    explicit_names=os.environ.get('W1_PORT_NAMES'))
                + ['--scale', '1'])
    return run_visible_emu.main()


if __name__ == '__main__':
    raise SystemExit(main())
