#!/usr/bin/env python3
"""Host-side carousel tile router for the combined NAC lane.

The stock HMI's carousel click only runs
`CCarouselHandler::applicationChanged(INFO_FMUX_X)`; in the car the master then
emits `sgnShowMainScreen` and winston raises the app's zone surface. This
emulator has neither winston nor a master that knows the real app processes, so
the host supplies that missing *routing*, never any pixels:

  * the NACI click still goes to the real HMI (real carousel reaction),
  * on release, if the HMI was focused and the click hit a tile, the host asks
    the guest `nac-tile-apps.sh` to start/show the corresponding SHIPPED app
    binary, and focuses that app's stream in the viewer.

Sidebar click while an app is focused = HOME (host harness, documented): the
click still reaches the HMI, and the viewer focus returns to the HMI stream.

Pure Python, no QEMU. Self-test: `python3 tools/nac_tile_router.py`.
"""
from __future__ import annotations

import os
from pathlib import Path

SD_W, SD_H = 800, 480
CONTENT_X0, WHD_W, WHD_H = 320, 1920, 720
CONTENT_W = WHD_W - 2 * CONTENT_X0  # 1280, never the 1920 frame width
LEFT_COL, RIGHT_COL = (0, 310), (490, 800)
ROWS = (0, 160, 320, 480)

SD_HOME = {
    'media': (155, 80), 'nav': (155, 240), 'settings': (155, 400),
    'phone': (645, 80), 'apps': (645, 240), 'drive': (645, 400),
}
# Must match emulator-rt/guest/nac-tile-apps.sh (HMI is 5555).
PORTS = {'media': 5556, 'nav': 5557, 'settings': 5558,
         'phone': 5559, 'apps': 5560, 'drive': 5561}
APPS = {'media': 'MediaApp', 'nav': 'NavigationApp', 'settings': 'SettingsApp',
        'phone': 'PhoneApplication', 'apps': 'InternetApplication',
        'drive': 'DriveApplication'}
# DS skin focus order (verified from MenuPopup_GeneralMenuLogic_DS.qml).
FOCUS_IDX = {'media': 4, 'phone': 0, 'nav': 3, 'apps': 2, 'settings': 1, 'drive': 5}


def sd_to_whd(sx: int, sy: int) -> tuple[int, int]:
    """Exact integer form of 320 + sx*1280/800, sy*720/480."""
    return (CONTENT_X0 + sx * CONTENT_W // SD_W, sy * WHD_H // SD_H)


def whd_center(tile: str) -> tuple[int, int]:
    return sd_to_whd(*SD_HOME[tile])


def tile_at_whd(x: int, y: int) -> str | None:
    """Exact integer hit test in WHD frame space (content columns only)."""
    cx, cy = x - CONTENT_X0, y
    if not (0 <= cx < CONTENT_W and 0 <= cy < WHD_H):
        return None
    if cx * SD_W < LEFT_COL[1] * CONTENT_W:
        col = 'L'
    elif cx * SD_W >= RIGHT_COL[0] * CONTENT_W:
        col = 'R'
    else:
        return None
    if cy * SD_H < ROWS[1] * WHD_H:
        row = 0
    elif cy * SD_H < ROWS[2] * WHD_H:
        row = 1
    else:
        row = 2
    return {('L', 0): 'media', ('R', 0): 'phone', ('L', 1): 'nav',
            ('L', 2): 'settings', ('R', 1): 'apps', ('R', 2): 'drive'}.get((col, row))


def _frame_dims(server) -> tuple[int, int]:
    frame = getattr(server, 'latest_frame', None)
    if frame is not None:
        return frame.width, frame.height
    return WHD_W, WHD_H


def _map_input(x, y, w, h, scale):
    try:
        from rt_viewer import map_input
        return map_input(x, y, w, h, scale)
    except Exception:  # noqa: BLE001 - self-test without the module path
        return (max(0, min(w - 1, int(x * scale))),
                max(0, min(h - 1, int(y * scale))))


def _zone_for_x(x: int) -> str:
    if x < CONTENT_X0:
        return 'left'
    if x >= WHD_W - CONTENT_X0:
        return 'right'
    return 'content'


class TileRouter:
    """Route host clicks to the real HMI and, on a tile, to the real app."""

    def __init__(self, server, run_dir, *, log=print, launch_gap_s=1.5):
        self.server = server
        self.run_dir = Path(run_dir)
        self.log = log
        self.launch_gap_s = launch_gap_s
        self._press = None
        self._last_launch: dict[str, float] = {}
        self._seq = 0
        self.extra_enabled = (self.run_dir / 'extra.cmd').parent.is_dir()

    # -- stream naming ------------------------------------------------------
    def stream_for(self, tile: str) -> str:
        names = list(getattr(self.server, 'streams', ()) or ())
        for candidate in (tile, APPS[tile], 'app%d' % (PORTS[tile] - 5556)):
            if candidate in names:
                return candidate
        return 'app%d' % (PORTS[tile] - 5556)

    # -- event handling -----------------------------------------------------
    def on_event(self, kind: int, x: int, y: int, scale: int = 1, *, accepted: bool = True) -> None:
        """Called AFTER the NACI record was queued by the viewer.

        A rejected NACI push means the guest never received the click; by
        default the event is dropped so a witness cannot count a host-only
        focus switch as a HOME return. Lab runs on slow hosts can opt in with
        NAC_TILE_HOST_HOME=1, which makes the rejection visible in the log.
        """
        if not accepted and os.environ.get('NAC_TILE_HOST_HOME') != '1':
            self._press = None
            return
        fw, fh = _frame_dims(self.server)
        fx, fy = _map_input(x, y, fw, fh, scale)
        if kind == 1:
            self._press = (fx, fy, getattr(self.server, 'focus', None))
            return
        if kind != 2:
            return
        if self._press is None:
            return
        press = self._press
        self._press = None
        px, py, focus_before = press
        focus_before = focus_before or 'hmi'
        if focus_before != 'hmi':
            # HOME: a sidebar click while an app is focused returns to the HMI.
            # This is a host-side focus switch, so it also applies when the
            # guest-side NACI push was rejected (idle HMI stream dropped by
            # the viewer); the log line records which path fired.
            if _zone_for_x(fx) != 'content':
                self.server.set_focus('hmi')
                self.log('NAC_TILE_HOME via=sidebar%s'
                         % ('' if accepted else ' host-only (guest push rejected)'))
            return
        if not accepted:
            return
        tile = tile_at_whd(px, py)
        if tile is None:
            return
        self.launch(tile)

    def command_for(self, tile: str) -> str:
        self._seq += 1
        # Run the launcher in the FOREGROUND with its output on the serial
        # console. The launcher backgrounds the app itself and returns, so this
        # does not block the shell; backgrounding the whole pipeline here sent
        # every marker (NAC_TILE_APP_LAUNCH/SHOWN/HOME_CMD) to the log file
        # instead of the console, which made witnesses wait for markers they
        # could never see and re-issue the launch into a single-slot mailbox.
        return ('sh /tmp/nac/nac-tile-apps.sh start %s 2>&1; '
                'echo NAC_TILE_ROUTER_QUEUED tile=%s seq=%d # router\n'
                % (tile, tile, self._seq))

    def reset(self) -> None:
        """Restore barrier: clear pending press, launch debounce and focus.

        Used by the instant-boot smoke test at the in-process loadvm boundary
        so no pre-restore gesture or focus switch can leak into the restored
        epoch (the guest must re-request everything through fresh input).
        """
        self._press = None
        self._last_launch.clear()
        self.server.set_focus('hmi')
        self.log('NAC_TILE_ROUTER reset (restore barrier)')

    def launch(self, tile: str, *, now: float | None = None) -> bool:
        import time
        now = time.monotonic() if now is None else now
        last = self._last_launch.get(tile)
        if last is not None and now - last < self.launch_gap_s:
            return False
        self._last_launch[tile] = now
        cmd = self.command_for(tile)
        try:
            target = self.run_dir / 'extra.cmd'
            staged = self.run_dir / ('extra.cmd.new.%d' % os.getpid())
            staged.write_text(cmd)
            os.replace(staged, target)
        except OSError as exc:  # noqa: BLE001
            self.log(f'NAC_TILE_ROUTER_WRITE_FAIL tile={tile} err={exc}')
            return False
        stream = self.stream_for(tile)
        self.server.set_focus(stream)
        # PORTS defines the legacy stream order. The viewer owns the actual
        # listeners, including shifted fleet slots and custom port mappings.
        port = getattr(self.server, 'stream_ports', {}).get(stream, 'unbound')
        self.log(f'NAC_TILE_ROUTER tile={tile} app={APPS[tile]} port={port} '
                 f'focus={stream}')
        return True


def run_self_test(verbose: bool = True) -> int:
    checks = 0

    def ok(cond, message):
        nonlocal checks
        if not cond:
            raise AssertionError('TILE ROUTER SELF-TEST FAIL: ' + message)
        checks += 1
        if verbose:
            print('PASS ' + message)

    ok(sd_to_whd(155, 80) == (568, 120), 'Media centre -> (568,120)')
    ok(sd_to_whd(645, 400) == (1352, 600), 'Drive centre -> (1352,600)')
    ok(CONTENT_W == 1280, 'content width is 1280, not the 1920 frame')
    for tile, (sx, sy) in SD_HOME.items():
        wx, wy = whd_center(tile)
        ok(tile_at_whd(wx, wy) == tile, f'{tile} centre hit')
        ok(tile_at_whd(wx - 20, wy) == tile, f'{tile} left inside')
        ok(tile_at_whd(wx + 20, wy) == tile, f'{tile} right inside')
        ok(CONTENT_X0 <= wx < CONTENT_X0 + CONTENT_W, f'{tile} inside content')
    ok(tile_at_whd(120, 360) is None, 'left sidebar is not a tile')
    ok(tile_at_whd(1800, 120) is None, 'right sidebar is not a tile')
    ok(tile_at_whd(960, 360) is None, 'centre dead column 816..1103')
    ok(tile_at_whd(815, 120) == 'media', 'left column right edge')
    ok(tile_at_whd(1104, 120) == 'phone', 'right column left edge')
    ok(sorted(PORTS.values()) == list(range(5556, 5562)), 'ports 5556..5561')
    ok(len({PORTS[t] - 5556 for t in SD_HOME}) == 6, 'unique appN names')
    ok(set(FOCUS_IDX) == set(SD_HOME) == set(APPS), 'maps aligned')
    ok(SD_HOME['media'] == (155, 80) and SD_HOME['drive'] == (645, 400),
       'witness points unchanged')

    class FakeServer:
        def __init__(self, focus='hmi'):
            self.streams = ['hmi', 'media', 'nav']
            self.focus = focus
            self.focus_calls = []
            self.queue_input = lambda *a, **k: True
            self.latest_frame = None

        def set_focus(self, name):
            self.focus = name
            self.focus_calls.append(name)
            return name

    import tempfile
    with tempfile.TemporaryDirectory() as td:
        srv = FakeServer()
        router = TileRouter(srv, td, log=lambda *a: None)
        router.on_event(1, 568, 120)
        router.on_event(2, 568, 120)
        ok('media' in srv.focus_calls, 'Media tile release focused the media stream')
        cmd = (Path(td) / 'extra.cmd').read_text()
        ok('nac-tile-apps.sh start media' in cmd, 'extra.cmd starts the real media app')
        ok('# router' in cmd, 'extra.cmd carries the router comment')
        srv2 = FakeServer(focus='media')
        router2 = TileRouter(srv2, td, log=lambda *a: None)
        router2.on_event(1, 100, 200)
        router2.on_event(2, 100, 200)
        ok(srv2.focus == 'hmi', 'sidebar click while app focused returns HOME')
        srv3 = FakeServer(focus='media')
        router3 = TileRouter(srv3, td, log=lambda *a: None)
        router3.on_event(1, 568, 120)
        router3.on_event(2, 568, 120)
        ok(srv3.focus == 'media', 'centre click inside an app does not steal focus')
        ok(router3.launch('media', now=100.0) and
           not router3.launch('media', now=100.2), 'duplicate launch is debounced')
    if verbose:
        print(f'TILE ROUTER SELF-TEST PASS: {checks} assertions')
    return checks


if __name__ == '__main__':
    run_self_test()
