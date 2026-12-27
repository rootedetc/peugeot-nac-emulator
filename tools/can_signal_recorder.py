#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Adapted from DrumSlayers' tools/signal-recorder.py, GPL-3.0-or-later.
"""Read-only SensorFramework signal recorder via an existing D-Bus socket."""
import argparse
import datetime
import re

FIRST, LAST = 331, 926
SERVER = ('/com/contiautomotive/sensorserver', 'com.contiautomotive.sensor.ISensorServer')
_LINE = re.compile(r'^(\d{2}):(\d{2}):(\d{2})\.(\d{3})\t(\d+)\t([0-9a-fA-F]*)$')


def parse_line(line):
    match = _LINE.fullmatch(line.rstrip('\r\n'))
    if not match:
        raise ValueError('invalid signal log line')
    h, m, s, ms, number = map(int, match.group(1, 2, 3, 4, 5))
    if h > 23 or m > 59 or s > 59 or len(match[6]) % 2:
        raise ValueError('invalid signal log value')
    return ((h * 3600 + m * 60 + s) * 1000 + ms, number, bytes.fromhex(match[6]))


def format_line(timestamp, number, data):
    if not isinstance(timestamp, datetime.datetime) or not isinstance(number, int) or number < 0:
        raise ValueError('invalid timestamp or signal ID')
    if not isinstance(data, (bytes, bytearray)):
        raise ValueError('signal data must be bytes')
    return f'{timestamp:%H:%M:%S}.{timestamp.microsecond // 1000:03d}\t{number}\t{bytes(data).hex()}\n'


def record(sock, output, seconds=0):
    from gi.repository import Gio, GLib
    bus = Gio.DBusConnection.new_for_address_sync('unix:path=' + sock,
        Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT, None, None)
    loop = GLib.MainLoop()
    last = {}
    with open(output, 'a', encoding='ascii', buffering=1) as log:
        def changed(_bus, _sender, _path, _iface, _name, args):
            now = datetime.datetime.now()
            for number, _, data in args[0]:
                value = bytes(data)
                if last.get(number) != value:
                    last[number] = value
                    log.write(format_line(now, number, value))
        def registered(conn, result, number):
            try:
                conn.call_finish(result)
            except GLib.Error as exc:
                print(f'registration refused for {number}: {exc}')
        bus.signal_subscribe(None, SERVER[1], 'newSignalNotification', SERVER[0], None,
                             Gio.DBusSignalFlags.NO_MATCH_RULE, changed)
        bus.connect('closed', lambda *_: loop.quit())
        for number in range(FIRST, LAST + 1):
            bus.call(None, *SERVER, 'registerFor', GLib.Variant('(ai)', ([number],)), None,
                     0, 20000, None, registered, number)
        if seconds:
            GLib.timeout_add(max(1, int(seconds * 1000)), lambda: (loop.quit(), False)[1])
        try:
            loop.run()
        except KeyboardInterrupt:
            pass
        finally:
            bus.close_sync(None)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('socket', help='existing SensorFramework D-Bus Unix socket')
    p.add_argument('output')
    p.add_argument('--seconds', type=float, default=0)
    a = p.parse_args(argv)
    if a.seconds < 0:
        p.error('--seconds must be nonnegative')
    record(a.socket, a.output, a.seconds)


if __name__ == '__main__':
    main()
