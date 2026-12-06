#!/usr/bin/env python3
"""Build and run one NAC guest and its paired macOS Tk viewer.

Single-guest runs are unchanged (``--port`` / ``NAC_RT_PORT``). For a combined
multi-stream run pass ``--ports 5555,5556,5557`` (or ``--port-range
5555-5557`` / ``NAC_RT_STREAM_PORTS``): the viewer then binds one listener per
port, composites them into one 1920x720 WHD frame and routes WHD-space clicks
to the right stream. ``--mode combined`` with no explicit --ports auto-derives
the guest lane's fixed ports (5555 HMI + 5556... per NAC_RT_APPS), so
``NAC_RT_STREAM_PORTS`` is NOT required. See notes/VIEWER-MULTISTREAM.md and
notes/BOOT-LANE.md.
"""
import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile

from rt_viewer import ViewerServer, run_viewer
from headless_witness import run_headless_viewer
from rt_viewer_mac import build_native_viewer, run_native_viewer
from nac_multistream import (CLICK_TRANSFORMS, VIEW_MODES, combined_app_count,
                             combined_default_ports, env_ports,
                             expand_port_range, parse_name_map, parse_ports)

ROOT = Path(__file__).resolve().parents[1]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--mode', choices=('portal', 'probe', 'hmi', 'app', 'combined'),
                    default=os.environ.get('NAC_RT_MODE') or ('probe' if os.environ.get('NAC_RT_PROBE') == '1' else 'portal'))
    ap.add_argument('--port', type=int, default=0, help='loopback TCP port (0 selects a free port); single-port legacy alias')
    ap.add_argument('--ports', help='combined run: comma/range list of listener ports (e.g. 5555,5556,5557 or 5555-5557)')
    ap.add_argument('--port-range', help='combined run: inclusive range (e.g. 5555-5557) or a count N from 5555')
    ap.add_argument('--stream-names', help="port=name map (e.g. '5555=hmi,5556=media,5557=nav')")
    ap.add_argument('--view-mode', choices=VIEW_MODES, default=None, help='composite (default) or replace')
    ap.add_argument('--click-transform', choices=CLICK_TRANSFORMS, default=None, help='subtract320 (default) or none')
    ap.add_argument('--focus', help='initial focused stream name (combined runs)')
    ap.add_argument('--scale', type=int, default=2,
                    help='viewer subsampling factor (2 halves the window; this is the '
                         'default so the WHD 1920x720 stream fits on screen). Set 1 for '
                         'a pixel-exact SD 800x480 window.')
    ap.add_argument('--headless', action='store_true', help='poll streams without a display')
    ap.add_argument('--tk', action='store_true', help='use the legacy Tk frontend instead of native AppKit')
    ap.add_argument('--skip-build', action='store_true', default=os.environ.get('NAC_RT_SKIP_BUILD') == '1', help='reuse an already built initrd (env NAC_RT_SKIP_BUILD=1)')
    ap.add_argument('--console-commands', action='store_true', help='enable local extra.cmd guest diagnostics')
    ap.add_argument('--home-bar', action='store_true', default=os.environ.get('NAC_RT_HOME_BAR') == '1',
                    help='enable the host physical-button-bar control channel '
                         '(tools/home_bar.py); env NAC_RT_HOME_BAR=1')
    ap.add_argument('--tile-router', action='store_true',
                    help='combined lane: a centre-zone carousel click starts/shows the '
                         'real app for that tile via nac-tile-apps.sh and focuses its '
                         'stream; a sidebar click returns HOME. Requires --console-commands '
                         'and listeners for ports 5556..5561 (--ports 5555-5561).')
    ap.add_argument('--snapshot', type=Path, help='save the last displayed frame as PPM')
    ap.add_argument('--watch', action='store_true',
                    default=os.environ.get('NAC_RT_WATCH') == '1',
                    help='view-only live window: never send input, never exit on a '
                         'result (instant-boot --resume); Ctrl-C closes it. '
                         'env NAC_RT_WATCH=1')
    # Stock-systemd lane (run-emu-stock.sh): a separate boot, not the default.
    ap.add_argument('--run-dir', type=Path,
                    help='use this run directory instead of a fresh /tmp one '
                         '(it must not contain a qmp.sock yet)')
    ap.add_argument('--stock', choices=('--stock-initrd', '--shell-init'),
                    help='boot the stock-systemd lane image rt-stock.cpio.gz '
                         '(the guest must be built already: --skip-build)')
    args = ap.parse_args()
    if args.mode not in ('portal', 'probe', 'hmi', 'app', 'combined') or not 0 <= args.port <= 65535 or args.scale < 1:
        ap.error('invalid mode, port, or scale')
    if args.stock and not args.skip_build:
        ap.error('--stock reuses the rt-stock.cpio.gz built by prepare_rt.py; '
                 'pass --skip-build after building it')

    # Resolve the listener set before the (slow) native viewer build, so a bad
    # --ports typo fails immediately instead of after swiftc.
    try:
        ports = parse_ports(args.ports) if args.ports else None
        if ports is None and args.port_range:
            ports = expand_port_range(args.port_range)
        if ports is None:
            ports = env_ports()  # NAC_RT_STREAM_PORTS also enables a combined run
        if ports is None and args.mode == 'combined':
            # Guest combined lane (rt-start.sh): HMI -> NAC_RT_PORT/5555, one
            # app per NAC_RT_APPS entry at 5556, 5557, ... With no explicit
            # --ports we bind exactly that set, so no env var is required.
            ports = combined_default_ports(os.environ, hmi_override=args.port or None)
        names = parse_name_map(args.stream_names) if args.stream_names else None
    except (ValueError, TypeError) as exc:
        ap.error(str(exc))
    if args.mode == 'combined' and ports is not None:
        n_apps = combined_app_count(os.environ)
        if len(ports) - 1 != n_apps:
            print(f'note: NAC_RT_MODE=combined has {n_apps} app(s) but '
                  f'{len(ports) - 1} app listener(s); '
                  'NAC_RT_APPS count should equal len(NAC_RT_PORTS)-1',
                  file=sys.stderr, flush=True)

    def interrupt(_signal, _frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, interrupt)
    run_dir = args.run_dir or Path(tempfile.mkdtemp(prefix='nac-visible-', dir='/tmp'))
    if args.run_dir is not None:
        run_dir.mkdir(parents=True, exist_ok=True)
        if (run_dir / 'qmp.sock').exists():
            ap.error(f'{run_dir} already contains a qmp.sock; use a fresh run directory')
    try:
        if not args.skip_build:
            # Keep the legacy loader rules; no constructors needed in smoke mode.
            subprocess.run([sys.executable, str(ROOT / 'tools/prepare_rt.py')], cwd=ROOT,
                           env=dict(os.environ, NAC_RT_MINIMAL='1'), check=True)
        native = build_native_viewer(run_dir) if sys.platform == 'darwin' and not args.tk and not args.headless else None
        viewer_kwargs = dict(view_mode=args.view_mode, click_transform=args.click_transform)
        if ports is not None:
            server_cm = ViewerServer(ports=ports, names=names, **viewer_kwargs)
        else:
            server_cm = ViewerServer(port=args.port, names=names, **viewer_kwargs)
        with server_cm as server:
            if args.focus:
                server.set_focus(args.focus)
            if args.tile_router and not args.console_commands:
                ap.error('--tile-router needs --console-commands to deliver the guest launcher')
            if args.tile_router:
                from nac_tile_router import TileRouter
                router = TileRouter(server, run_dir)
                base_queue_input = server.queue_input

                def routed_queue_input(kind, x, y, scale=1):
                    ok = base_queue_input(kind, x, y, scale=scale)
                    router.on_event(kind, x, y, scale=scale, accepted=ok)
                    return ok

                server.queue_input = routed_queue_input
                print('NAC tile-router: centre tile clicks -> real app via '
                      'nac-tile-apps.sh; sidebar click -> HOME', flush=True)
            listening = ','.join(str(p) for p in server.stream_ports.values())
            env = dict(os.environ, NAC_RT_MODE=args.mode, NAC_RT_PORT=str(server.port),
                       NAC_RT_PORTS=listening, NAC_GUEST_ENTRY='rt-start.sh')
            bound = list(server.stream_ports.values())
            if args.mode == 'combined':
                # Mirror the guest combined-lane derivation from the ports we
                # actually bound (qemu_rt3.py must forward these names for the
                # non-default case; with 5555/5556/... NAC_RT_PORT alone is
                # enough). See notes/BOOT-LANE.md.
                env['NAC_RT_HMI_PORT'] = str(bound[0])
                if len(bound) > 1:
                    env['NAC_RT_APP_PORT_BASE'] = str(bound[1])
            if args.stream_names:
                env['NAC_RT_STREAM_NAMES'] = args.stream_names
            if args.view_mode:
                env['NAC_RT_VIEW_MODE'] = args.view_mode
            if args.click_transform:
                env['NAC_RT_CLICK_TRANSFORM'] = args.click_transform
            cmd = [sys.executable, '-u', str(ROOT / 'tools/qemu_rt3.py'), '--run-dir', str(run_dir)]
            if args.stock:
                # Stock lane: qemu_rt3 boots rt-stock.cpio.gz and starts the
                # sidecar, which streams to the port selected above. The mode
                # env (hmi) only matters to the diagnostic guest entry.
                cmd.append(args.stock)
            elif args.console_commands:
                cmd.append('--console-commands')
            label = 'stock-systemd' if args.stock else args.mode
            # Host-side physical-button bar (tools/home_bar.py) end of the
            # control channel. It only injects NACI clicks / sets stream focus
            # on the UI thread; nothing is drawn into the emulated frame.
            # Opt-in (--home-bar / NAC_RT_HOME_BAR=1) so the default lane and
            # every witness run stay byte-identical; while it is on, any number
            # of bar windows can attach later.
            host = None
            if args.home_bar:
                from home_bar import HomeBarHost
                host = HomeBarHost(run_dir, server, log=lambda m: print(m, flush=True))
                print(f'NAC home-bar: host control channel {run_dir / "home-bar"} '
                      f'(attach: python3 tools/home_bar.py --run-dir {run_dir})',
                      flush=True)
            print(f'NAC {label}: listening on 127.0.0.1:{listening} '
                  f'streams={server.streams}; logs in {run_dir}', flush=True)
            # Instant boot: WHO owns the slirp decides how the post-restore
            # serial-ACK probe reaches a parked guest bridge. Say it out loud on
            # every launch instead of leaving the transport implicit.
            hmi_port = server.stream_ports.get('hmi')
            # Probe port: the capture pins it (slot block + 50); otherwise the
            # bridge default applies. Never assume +100 (that is the NEXT
            # fleet slot's stream port).
            probe_port = os.environ.get('NAC_RT_STREAM_PARK_PORT') or None
            if not probe_port and hmi_port:
                probe_port = hmi_port + 50
            # qemu_rt3 only adds the probe hostfwd when the park lane is on
            # (NAC_RT_STREAM_PARK != 0). Every other lane must not be told a
            # forward exists: the 2026-12-06 boot pair's log claimed a
            # 5705 hostfwd while the argv carried none.
            park_on = (os.environ.get('NAC_RT_STREAM_PARK') or '1') != '0'
            if not park_on:
                print('NAC instant release: park disabled (NAC_RT_STREAM_PARK=0); '
                      'no probe hostfwd in the QEMU argv', flush=True)
            elif os.environ.get('NAC_QEMU_OWN_SLIRP') == '0':
                # Guest-booted viewer (./run-real.sh --resume): QEMU owns the
                # slirp here, so hostfwd is what makes the guest's probe
                # listener dialable at all.
                print(f'NAC instant release: slirp owned by QEMU; probe transport needs '
                      f"NAC_QEMU_EXTRA='-netdev,user,id=n0p,hostfwd=tcp::{probe_port}-:10.0.2.15:{probe_port}' "
                      f"(guest-booted viewer: QEMU owns slirp, forward into the guest's 10.0.2.15:{probe_port})",
                      flush=True)
            else:
                # Harness-owned viewer: QEMU needs no NIC at all, so the guest's
                # networking stack is the emulator's own socket-mode gateway and
                # the host listens directly on the probe port.
                print(f'NAC instant release: QEMU user nic + hostfwd; '
                      f'probe host 127.0.0.1:{probe_port} -> guest 10.0.2.15:{probe_port}',
                      flush=True)
            child = subprocess.Popen(cmd, cwd=ROOT, env=env, start_new_session=True)
            try:
                options = dict(scale=args.scale, snapshot_path=args.snapshot, poll_child=child.poll)
                if args.watch:
                    # Live window, no automation: input stays disabled for the
                    # whole session (no click, no HOME) and the viewer only
                    # returns on Ctrl-C. The witness functions ignore
                    # unexpected keyword options, so this reaches only the
                    # interactive viewers.
                    options['watch'] = True
                if host is not None:
                    options['on_tick'] = host.on_tick
                if args.headless:
                    result = run_headless_viewer(server, None, **options)
                elif native:
                    result = run_native_viewer(server, native, **options)
                else:
                    result = run_viewer(server, **options)
                if result is not None:
                    print(f'Guest launcher exited ({result}); logs in {run_dir}', file=sys.stderr)
                    # 0 is a legitimate clean exit (the automated witnesses use
                    # it to report PASS); do not turn it into a failure.
                    return result
                return 0
            finally:
                if host is not None:
                    host.close()
                if child.poll() is None:
                    child.terminate()
                    try:
                        child.wait(timeout=10)
                    except subprocess.TimeoutExpired:
                        child.kill()
                        child.wait()
    except subprocess.CalledProcessError as exc:
        return exc.returncode
    except (OSError, RuntimeError, ValueError) as exc:
        print(f'{exc}; logs in {run_dir}', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == '__main__':
    raise SystemExit(main())
