#!/usr/bin/env python3
"""Minimal QMP client for the NAC QEMU lanes (unix socket, line JSON).

Only what the instant-boot lane needs:

* ``qmp_capabilities`` negotiation,
* ``human-monitor-command`` (e.g. ``savevm <tag>`` / ``info snapshots`` /
  ``quit``) with the exact monitor error text surfaced,
* native ``savevm`` / ``loadvm`` / ``query-snapshots`` as alternatives.

Asynchronous ``event`` messages that arrive between commands are skipped.
No QEMU is started by importing this module.
"""
from __future__ import annotations

import json
import socket
import time
from pathlib import Path


class QmpError(RuntimeError):
    """A QMP command returned {"error": ...}; ``desc`` is the exact text."""

    def __init__(self, error):
        self.error = error
        desc = error.get('desc') if isinstance(error, dict) else None
        super().__init__(f'QMP error: {desc or json.dumps(error)}')


class QmpClient:
    def __init__(self, path, timeout=60.0):
        self.path = Path(path)
        self.timeout = timeout
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(timeout)
        self.sock.connect(str(self.path))
        self.buf = b''
        self.greeting = self._read_message()
        if 'QMP' not in self.greeting:
            raise QmpError({'desc': f'unexpected QMP greeting: {self.greeting!r}'})
        self.command('qmp_capabilities')

    def _read_message(self):
        deadline = time.monotonic() + self.timeout
        while b'\n' not in self.buf:
            if time.monotonic() > deadline:
                raise TimeoutError(f'QMP {self.path}: no complete message within {self.timeout}s')
            chunk = self.sock.recv(65536)
            if not chunk:
                raise ConnectionError(f'QMP {self.path}: socket closed by QEMU')
            self.buf += chunk
        line, self.buf = self.buf.split(b'\n', 1)
        return json.loads(line.decode('utf-8', 'replace'))

    def command(self, execute, arguments=None):
        """Run one QMP command; return its "return" payload.

        Events are skipped. An {"error": ...} reply raises QmpError carrying
        the exact ``desc`` (e.g. a savevm failure names the blocking device).
        """
        request = {'execute': execute}
        if arguments is not None:
            request['arguments'] = arguments
        self.sock.sendall(json.dumps(request).encode() + b'\n')
        while True:
            message = self._read_message()
            if 'event' in message:
                continue
            if 'error' in message:
                raise QmpError(message['error'])
            return message.get('return')

    def human_monitor(self, command_line):
        """HMP via QMP; returns the monitor's output text exactly."""
        result = self.command('human-monitor-command', {'command-line': command_line})
        return result if isinstance(result, str) else json.dumps(result)

    def savevm(self, tag):
        return self.command('savevm', {'tag': tag})

    def loadvm(self, tag):
        return self.command('loadvm', {'tag': tag})

    def query_snapshots(self):
        return self.command('query-snapshots') or []

    def quit(self):
        try:
            self.command('quit')
        except (ConnectionError, OSError, TimeoutError):
            pass  # QEMU closes the socket as it exits; that is success

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()


def connect(path, timeout=60.0, retries=40, retry_delay=0.25):
    """Connect to a QMP socket that QEMU created with wait=off (may not exist yet)."""
    last = None
    for _ in range(retries):
        try:
            return QmpClient(path, timeout=timeout)
        except (FileNotFoundError, ConnectionRefusedError) as exc:
            last = exc
            time.sleep(retry_delay)
    raise ConnectionError(f'cannot connect to QMP socket {path}: {last}')
