#!/usr/bin/env python3
"""Cross-platform (Windows/Linux/macOS) equivalent of
http-sys-websocket-command-server.ps1.

Serves the NAC WebSocket command application, dispatches queued commands and
saves reports, with the same files, limits and validation rules as the
PowerShell version. Standard library only (Python 3.8+).

Backends (--backend, default 'auto'):
  httpsys  Windows only, and the default there. Registers the URL prefix with
           the kernel HTTP driver (http.sys) through httpapi.dll, exactly like
           the PowerShell/HttpListener version, so it can share port 80 with
           IIS or other http.sys users. Without administrator rights the
           prefix needs a URL reservation (once, elevated):
               powershell -File http-sys-websocket-command-server.ps1 -Action Reserve
           or: netsh http add urlacl url=http://+:80/a/ user=%USERDOMAIN%\\%USERNAME%
  socket   Plain TCP listener, the default on Linux/macOS. Port 80 needs root
           or CAP_NET_BIND_SERVICE there, e.g.
               sudo setcap 'cap_net_bind_service=+ep' "$(readlink -f "$(command -v python3)")"
           On Windows it only works when nothing (such as IIS/http.sys)
           already holds the port.

--prefix uses http.sys syntax. With the socket backend a host of '+' or '*'
means all interfaces; any other host is used as the bind address.

On Windows run it with 'python' or 'py'; 'python3' is often only the
Microsoft Store placeholder.
"""

import argparse
import base64
import datetime
import hashlib
import json
import os
import re
import socket
import struct
import sys
import tempfile
import threading
import time
import uuid
from urllib.parse import parse_qs, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))

ACTIONS = ('capabilities', 'bridges', 'device-info', 'export-js', 'inspect-bridge', 'page-context')
BRIDGES = ('Device', 'System', 'HMI', 'Car', 'AIRQ', 'Navi', 'Navigation', 'Connectivity',
           'Radio', 'Media', 'MediaAudio', 'Phone', 'Privacy', 'Testing')
REPORT_KINDS = ('bridge-inspection', 'device-info', 'bridge-snapshot', 'javascript-files')
EXPORT_NAMES = ('factory-index.html', 'factory-scripts.min.js', 'navigation-wrappers.txt')
ID_RE = re.compile(r'[a-f0-9]{32}')
WS_GUID = '258EAFA5-E914-47DA-95CA-C5AB0DC85B11'
TRANSFER_TIMEOUT = 5.0
HEADER_TIMEOUT = 10.0
MAX_TRANSFER = 4194304      # 4 MiB
MAX_REPORT = 131072         # 128 KiB
MAX_PAYLOAD = 65536         # 64 KiB
MAX_COMMAND_FILE = 4096
MAX_HEADER = 16384
TOKEN_MARKER = '__NAC_COMMAND_TOKEN__'

PAGE = '''<!doctype html><meta charset="utf-8"><title>NAC application test</title>
<p>Connecting to the application...</p><script>
var socket = new WebSocket('ws://' + location.host + location.pathname);
socket.onmessage = function (e) { eval(e.data); };
socket.onerror = function () { document.body.textContent = 'WebSocket failed'; };
</script>'''


def log(message):
    print(message, flush=True)


def warn(message):
    print('WARNING: ' + message, file=sys.stderr, flush=True)


def now_ms():
    return int(time.time() * 1000)


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def iso_utc(moment):
    # Matches .NET DateTime.UtcNow.ToString('o'): 7 fractional digits and 'Z'.
    return moment.strftime('%Y-%m-%dT%H:%M:%S.%f') + '0Z'


def write_text(path, text):
    with open(path, 'w', encoding='utf-8', newline='') as handle:
        handle.write(text)


def format_peer(host, port):
    return ('[%s]:%d' if ':' in host else '%s:%d') % (host, port)


class ProtocolError(Exception):
    pass


class TransferTimeout(Exception):
    pass


# --------------------------------------------------------------------------
# Queue lock (one server process per command queue)
# --------------------------------------------------------------------------

def queue_lock_path(queue_directory, lock_directory):
    canonical = os.path.abspath(queue_directory).rstrip('\\/').upper()
    digest = hashlib.sha256(canonical.encode('utf-8')).hexdigest()
    return os.path.join(os.path.abspath(lock_directory), 'queue-%s.lock' % digest)


def open_queue_lock(queue_directory, lock_directory):
    path = queue_lock_path(queue_directory, lock_directory)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    handle = open(path, 'a+b')
    try:
        if os.name == 'nt':
            import msvcrt
            handle.seek(0)
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        handle.close()
        raise SystemExit('Another server already holds the queue lock: ' + path)
    return path, handle


# --------------------------------------------------------------------------
# Minimal RFC 6455 server-side WebSocket over a byte stream
# (stream: recv(n) -> bytes, b'' at EOF; sendall(bytes))
# --------------------------------------------------------------------------

class WebSocket:
    def __init__(self, stream):
        self.stream = stream
        self.buffer = bytearray()

    def _read_exact(self, count):
        while len(self.buffer) < count:
            chunk = self.stream.recv(max(count - len(self.buffer), 65536))
            if not chunk:
                raise ProtocolError('Connection closed by the client.')
            self.buffer += chunk
        data = bytes(self.buffer[:count])
        del self.buffer[:count]
        return data

    def _send_frame(self, opcode, payload):
        length = len(payload)
        if length < 126:
            header = struct.pack('!BB', 0x80 | opcode, length)
        elif length < 65536:
            header = struct.pack('!BBH', 0x80 | opcode, 126, length)
        else:
            header = struct.pack('!BBQ', 0x80 | opcode, 127, length)
        self.stream.sendall(header + payload)

    def _read_frame(self, limit):
        first, second = self._read_exact(2)
        fin = bool(first & 0x80)
        opcode = first & 0x0F
        if first & 0x70:
            raise ProtocolError('Reserved WebSocket bits set.')
        if not second & 0x80:
            raise ProtocolError('Client frame is not masked.')
        length = second & 0x7F
        if length == 126:
            length = struct.unpack('!H', self._read_exact(2))[0]
        elif length == 127:
            length = struct.unpack('!Q', self._read_exact(8))[0]
        if opcode >= 8 and (length > 125 or not fin):
            raise ProtocolError('Invalid control frame.')
        if length > limit:
            raise ProtocolError('Transfer exceeds the 4 MiB limit.')
        mask = self._read_exact(4)
        data = self._read_exact(length)
        if length:
            key = (mask * (length // 4 + 1))[:length]
            data = (int.from_bytes(data, 'big') ^ int.from_bytes(key, 'big')).to_bytes(length, 'big')
        return fin, opcode, data

    def receive_text(self, limit):
        """Return one complete text message as bytes (not yet decoded)."""
        message = bytearray()
        started = False
        while True:
            # Control frames (<=125 bytes) are always allowed; data frames
            # must fit in the remaining message budget.
            fin, opcode, data = self._read_frame(max(limit - len(message), 125))
            if opcode == 0x9:
                self._send_frame(0xA, data)
                continue
            if opcode == 0xA:
                continue
            if opcode == 0x8:
                raise ProtocolError('Expected a text report.')
            if len(message) + len(data) > limit:
                raise ProtocolError('Transfer exceeds the 4 MiB limit.')
            if not started:
                if opcode != 0x1:
                    raise ProtocolError('Expected a text report.')
                started = True
            elif opcode != 0x0:
                raise ProtocolError('Unexpected WebSocket frame.')
            message += data
            if fin:
                return bytes(message)

    def send_text(self, payload):
        self._send_frame(0x1, payload)

    def close(self, code, reason):
        self._send_frame(0x8, struct.pack('!H', code) + reason.encode('utf-8'))
        # Wait for the client's close frame, like WebSocket.CloseAsync.
        while True:
            _, opcode, _ = self._read_frame(125)
            if opcode == 0x8:
                return


def is_websocket_request(method, headers):
    connection = [part.strip().lower() for part in headers.get('connection', '').split(',')]
    return (method == 'GET' and 'upgrade' in connection and
            headers.get('upgrade', '').strip().lower() == 'websocket' and
            'sec-websocket-key' in headers)


# --------------------------------------------------------------------------
# Application logic (backend independent)
# --------------------------------------------------------------------------

class CommandServer:
    def __init__(self, args):
        self.app_script = os.path.abspath(args.app_script)
        self.command_directory = os.path.abspath(args.command_directory)
        self.report_directory = os.path.abspath(args.report_directory)
        self.token = uuid.uuid4().hex + uuid.uuid4().hex
        self.server_started = now_ms()
        os.makedirs(self.command_directory, exist_ok=True)

    # ---- command queue ---------------------------------------------------

    def get_command(self):
        entries = []
        for name in os.listdir(self.command_directory):
            if name.endswith('.pending.json'):
                full = os.path.join(self.command_directory, name)
                try:
                    entries.append((os.stat(full).st_mtime_ns, name, full))
                except OSError:
                    pass
        for _, name, full in sorted(entries):
            try:
                if os.path.getsize(full) > MAX_COMMAND_FILE:
                    raise ValueError('Command exceeds 4096 bytes.')
                with open(full, 'r', encoding='utf-8-sig') as handle:
                    request = json.load(handle)
                ident = name[:-len('.pending.json')]
                if (not isinstance(request, dict) or not ID_RE.fullmatch(ident) or
                        request.get('id') != ident or request.get('type') != 'command' or
                        request.get('action') not in ACTIONS):
                    raise ValueError('Invalid command identity or action.')
                if request['action'] == 'inspect-bridge' and request.get('bridge') not in BRIDGES:
                    raise ValueError('Invalid bridge.')
                created, expires, current = request.get('createdAt'), request.get('expiresAt'), now_ms()
                if (not is_number(created) or not is_number(expires) or
                        created < self.server_started or created > current + 5000 or
                        expires <= current or expires - created > 120000):
                    raise ValueError('Expired command or command from a previous server session.')
                os.rename(full, os.path.join(self.command_directory, ident + '.dispatched.json'))
                log('COMMAND DISPATCH id=%s action=%s' % (ident, request['action']))
                return json.dumps(request, separators=(',', ':'), ensure_ascii=False)
            except Exception as error:  # noqa: BLE001 - mirrors the PowerShell catch-all
                if os.path.exists(full):
                    try:
                        os.rename(full, full[:-len('.pending.json')] + '.rejected.json')
                    except OSError:
                        pass
                warn('Command rejected: %s' % error)
        return '{"type":"idle"}'

    # ---- reports ---------------------------------------------------------

    def receive_report(self, websocket, peer):
        raw = websocket.receive_text(MAX_TRANSFER)
        try:
            report = json.loads(raw.decode('utf-8', errors='strict'))
        except (UnicodeDecodeError, ValueError):
            raise ProtocolError('Report is not valid UTF-8 JSON.')
        if (not isinstance(report, dict) or report.get('kind') not in REPORT_KINDS or
                not isinstance(report.get('text'), str)):
            raise ProtocolError('Invalid report kind or text.')
        kind = report['kind']
        export_directory = None
        request_id = report.get('requestId')
        result_path = None
        if request_id is not None:
            if not isinstance(request_id, str) or not ID_RE.fullmatch(request_id):
                raise ProtocolError('Invalid request ID.')
            dispatch_path = os.path.join(self.command_directory, request_id + '.dispatched.json')
            result_path = os.path.join(self.command_directory, request_id + '.result.json')
            if not os.path.exists(dispatch_path) or os.path.exists(result_path):
                raise ProtocolError('Unknown or already completed request.')
            with open(dispatch_path, 'r', encoding='utf-8-sig') as handle:
                dispatch = json.load(handle)
            expected = {'bridges': 'bridge-snapshot', 'device-info': 'device-info',
                        'export-js': 'javascript-files'}.get(dispatch.get('action'), 'bridge-inspection')
            if report.get('action') != dispatch.get('action') or kind != expected:
                raise ProtocolError('Response does not match dispatched action.')

        os.makedirs(self.report_directory, exist_ok=True)
        moment = datetime.datetime.now(datetime.timezone.utc)
        name = moment.strftime('%Y%m%dT%H%M%S') + '%03d' % (moment.microsecond // 1000) + \
            '-' + uuid.uuid4().hex[:8]

        if kind == 'javascript-files':
            files = report.get('files')
            if files is None:
                files = []
            elif not isinstance(files, list):
                files = [files]
            seen = set()
            for item in files:
                if (not isinstance(item, dict) or item.get('name') not in EXPORT_NAMES or
                        not isinstance(item.get('text'), str) or item['name'] in seen):
                    raise ProtocolError('Invalid or duplicate JavaScript export filename.')
                seen.add(item['name'])
            export_directory = os.path.join(self.report_directory, name + '-sources')
            os.makedirs(export_directory, exist_ok=True)
            for item in files:
                write_text(os.path.join(export_directory, item['name']), item['text'])
            log('SOURCES SAVED directory=' + export_directory)
        elif len(raw) > MAX_REPORT:
            raise ProtocolError('Report exceeds the 128 KiB limit.')

        received_at = iso_utc(moment)
        saved = {'requestId': request_id, 'action': report.get('action'), 'receivedAt': received_at,
                 'peer': peer, 'kind': kind, 'text': report['text']}
        readable = 'Received: %s\r\nPeer: %s\r\nKind: %s\r\n\r\n%s' % (received_at, peer, kind, report['text'])
        json_path = os.path.join(self.report_directory, name + '.json')
        text_path = os.path.join(self.report_directory, name + '.txt')
        write_text(json_path, json.dumps(saved, indent=4, ensure_ascii=False))
        write_text(text_path, readable)
        write_text(os.path.join(self.report_directory, 'latest.txt'), readable)
        log('REPORT SAVED kind=%s file=%s' % (kind, text_path))
        if request_id is not None:
            result = {'requestId': request_id, 'action': report.get('action'), 'status': 'saved',
                      'report': json_path, 'text': text_path, 'receivedAt': received_at,
                      'sources': export_directory}
            temporary = os.path.join(self.command_directory, request_id + '.result.tmp')
            write_text(temporary, json.dumps(result, indent=4, ensure_ascii=False))
            if os.path.exists(result_path):
                raise ProtocolError('Unknown or already completed request.')
            os.rename(temporary, result_path)
        return json.dumps({'ok': True, 'file': name + '.txt'}, separators=(',', ':'))

    # ---- one HTTP request ------------------------------------------------

    def handle_request(self, request):
        url = urlsplit(request.target)
        query = {key: ','.join(values) for key, values in
                 parse_qs(url.query, keep_blank_values=True).items()}
        is_command = query.get('command') == '1'
        is_report = query.get('report') == '1'
        if (is_command or is_report) and query.get('token') != self.token:
            request.respond(403, 'Forbidden', {}, b'')
            return
        is_websocket = is_websocket_request(request.method, request.headers)
        log('REQUEST peer=%s websocket=%s' % (request.peer, is_websocket))
        if not is_websocket:
            request.respond(200, 'OK', {'Content-Type': 'text/html; charset=utf-8'}, PAGE.encode('utf-8'))
            return
        stream = None
        request.start_deadline(TRANSFER_TIMEOUT)
        try:
            if request.headers.get('sec-websocket-version', '').strip() != '13':
                raise ProtocolError('Unsupported WebSocket version.')
            accept = base64.b64encode(hashlib.sha1(
                (request.headers['sec-websocket-key'].strip() + WS_GUID).encode('ascii')).digest())
            stream = request.upgrade({'Sec-WebSocket-Accept': accept.decode('ascii')})
            websocket = WebSocket(stream)
            if is_command:
                source = self.get_command()
            elif is_report:
                source = self.receive_report(websocket, request.peer)
            else:
                with open(self.app_script, 'r', encoding='utf-8-sig') as handle:
                    source = handle.read()
                if TOKEN_MARKER not in source:
                    raise ProtocolError('App token marker missing.')
                source = source.replace(TOKEN_MARKER, self.token)
            payload = source.encode('utf-8')
            if len(payload) > MAX_PAYLOAD:
                raise ProtocolError('Application exceeds the 64 KiB test payload limit.')
            websocket.send_text(payload)
            if not is_report and not is_command:
                log('APPLICATION SENT bytes=%d' % len(payload))
            websocket.close(1000, 'Transfer complete')
        except (TransferTimeout, socket.timeout):
            warn('Application transfer failed: The operation was canceled.')
        except (ProtocolError, OSError, ValueError) as error:
            warn('Application transfer failed: %s' % error)
        finally:
            request.finish(stream is not None)


# --------------------------------------------------------------------------
# Socket backend (Linux/macOS, or Windows when the port is free)
# --------------------------------------------------------------------------

class SocketStream:
    def __init__(self, connection, initial, deadline):
        self.connection = connection
        self.initial = initial
        self.deadline = deadline

    def _arm(self):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise TransferTimeout()
        self.connection.settimeout(remaining)

    def recv(self, count):
        if self.initial:
            data, self.initial = self.initial[:count], self.initial[count:]
            return data
        self._arm()
        return self.connection.recv(count)

    def sendall(self, data):
        self._arm()
        self.connection.sendall(data)


class SocketRequest:
    def __init__(self, connection, method, target, headers, peer, leftover):
        self.connection = connection
        self.method = method
        self.target = target
        self.headers = headers
        self.peer = peer
        self.leftover = leftover
        self.deadline = time.monotonic() + TRANSFER_TIMEOUT

    def _write_head(self, status, reason, headers):
        lines = ['HTTP/1.1 %d %s' % (status, reason)]
        lines += ['%s: %s' % item for item in headers.items()]
        self.connection.sendall(('\r\n'.join(lines) + '\r\n\r\n').encode('latin-1'))

    def respond(self, status, reason, headers, body):
        headers = dict(headers)
        headers['Content-Length'] = str(len(body))
        headers['Connection'] = 'close'
        self._write_head(status, reason, headers)
        if body:
            self.connection.sendall(body)

    def start_deadline(self, seconds):
        self.deadline = time.monotonic() + seconds

    def upgrade(self, extra_headers):
        stream = SocketStream(self.connection, self.leftover, self.deadline)
        stream._arm()
        headers = {'Upgrade': 'websocket', 'Connection': 'Upgrade'}
        headers.update(extra_headers)
        self._write_head(101, 'Switching Protocols', headers)
        return stream

    def finish(self, upgraded):
        pass    # the connection is closed by the accept loop


class SocketBackend:
    def __init__(self, prefix):
        url = urlsplit(prefix)
        wildcard = prefix[len('http://'):].startswith(('+', '*'))
        self.host = None if wildcard else url.hostname
        self.port = url.port or 80
        self.path = url.path.rstrip('/')

    def _listen(self):
        try:
            if self.host is None:
                if socket.has_dualstack_ipv6():
                    return socket.create_server(('::', self.port), family=socket.AF_INET6,
                                                dualstack_ipv6=True)
                return socket.create_server(('0.0.0.0', self.port))
            return socket.create_server((self.host, self.port))
        except OSError as error:
            hint = ''
            if os.name == 'nt':
                hint = (' On Windows the port is usually held by http.sys (IIS or another '
                        'HttpListener); use --backend httpsys.')
            elif self.port < 1024:
                hint = ' Ports below 1024 need root or CAP_NET_BIND_SERVICE (see --help).'
            raise SystemExit('Cannot listen on port %d: %s.%s' % (self.port, error, hint))

    def serve(self, handler, ready):
        listener = self._listen()
        ready()
        listener.settimeout(0.5)    # keeps Ctrl+C responsive on Windows
        with listener:
            while True:
                try:
                    connection, address = listener.accept()
                except socket.timeout:
                    continue
                try:
                    self._serve_connection(connection, address, handler)
                except Exception as error:  # noqa: BLE001
                    warn('Request failed: %s' % error)
                finally:
                    connection.close()

    def _serve_connection(self, connection, address, handler):
        connection.settimeout(HEADER_TIMEOUT)
        data = b''
        while b'\r\n\r\n' not in data:
            if len(data) > MAX_HEADER:
                return
            chunk = connection.recv(4096)
            if not chunk:
                return
            data += chunk
        head, leftover = data.split(b'\r\n\r\n', 1)
        lines = head.decode('latin-1').split('\r\n')
        parts = lines[0].split(' ')
        if len(parts) != 3:
            connection.sendall(b'HTTP/1.1 400 Bad Request\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
            return
        method, target, _ = parts
        headers = {}
        for line in lines[1:]:
            if ':' in line:
                key, value = line.split(':', 1)
                key = key.strip().lower()
                headers[key] = (headers[key] + ',' if key in headers else '') + value.strip()
        path = urlsplit(target).path
        if not (path == self.path or path.startswith(self.path + '/')):
            connection.sendall(b'HTTP/1.1 404 Not Found\r\nContent-Length: 0\r\nConnection: close\r\n\r\n')
            return
        handler(SocketRequest(connection, method, target, headers,
                              format_peer(address[0], address[1]), leftover))


# --------------------------------------------------------------------------
# http.sys backend (Windows): same kernel listener as HttpListener
# --------------------------------------------------------------------------

HTTP_REQUEST_HEADER_NAMES = (
    'Cache-Control', 'Connection', 'Date', 'Keep-Alive', 'Pragma', 'Trailer', 'Transfer-Encoding',
    'Upgrade', 'Via', 'Warning', 'Allow', 'Content-Length', 'Content-Type', 'Content-Encoding',
    'Content-Language', 'Content-Location', 'Content-MD5', 'Content-Range', 'Expires',
    'Last-Modified', 'Accept', 'Accept-Charset', 'Accept-Encoding', 'Accept-Language',
    'Authorization', 'Cookie', 'Expect', 'From', 'Host', 'If-Match', 'If-Modified-Since',
    'If-None-Match', 'If-Range', 'If-Unmodified-Since', 'Max-Forwards', 'Proxy-Authorization',
    'Referer', 'Range', 'TE', 'Translate', 'User-Agent')
HTTP_RESPONSE_KNOWN = {'connection': 1, 'upgrade': 7, 'content-length': 11, 'content-type': 12}
HTTP_VERB_NAMES = {3: 'OPTIONS', 4: 'GET', 5: 'HEAD', 6: 'POST', 7: 'PUT', 8: 'DELETE'}
HTTP_SEND_RESPONSE_FLAG_DISCONNECT = 0x01
HTTP_SEND_RESPONSE_FLAG_MORE_DATA = 0x02
HTTP_SEND_RESPONSE_FLAG_OPAQUE = 0x40
ERROR_ACCESS_DENIED = 5
ERROR_HANDLE_EOF = 38
ERROR_ALREADY_EXISTS = 183
ERROR_MORE_DATA = 234
ERROR_OPERATION_ABORTED = 995

_HTTPAPI = None


def load_httpapi():
    """Define the httpapi.dll structures and prototypes on first use."""
    global _HTTPAPI
    if _HTTPAPI is not None:
        return _HTTPAPI
    import ctypes
    from ctypes import POINTER, Structure, Union, c_int, c_ulonglong, c_ushort, c_void_p, c_wchar_p
    from ctypes.wintypes import HANDLE, ULONG

    class HTTPAPI_VERSION(Structure):
        _fields_ = [('Major', c_ushort), ('Minor', c_ushort)]

    class HTTP_VERSION(Structure):
        _fields_ = [('MajorVersion', c_ushort), ('MinorVersion', c_ushort)]

    class HTTP_KNOWN_HEADER(Structure):
        _fields_ = [('RawValueLength', c_ushort), ('pRawValue', c_void_p)]

    class HTTP_UNKNOWN_HEADER(Structure):
        _fields_ = [('NameLength', c_ushort), ('RawValueLength', c_ushort),
                    ('pName', c_void_p), ('pRawValue', c_void_p)]

    class HTTP_COOKED_URL(Structure):
        _fields_ = [('FullUrlLength', c_ushort), ('HostLength', c_ushort),
                    ('AbsPathLength', c_ushort), ('QueryStringLength', c_ushort),
                    ('pFullUrl', c_void_p), ('pHost', c_void_p),
                    ('pAbsPath', c_void_p), ('pQueryString', c_void_p)]

    class HTTP_TRANSPORT_ADDRESS(Structure):
        _fields_ = [('pRemoteAddress', c_void_p), ('pLocalAddress', c_void_p)]

    class HTTP_REQUEST_HEADERS(Structure):
        _fields_ = [('UnknownHeaderCount', c_ushort), ('pUnknownHeaders', POINTER(HTTP_UNKNOWN_HEADER)),
                    ('TrailerCount', c_ushort), ('pTrailers', c_void_p),
                    ('KnownHeaders', HTTP_KNOWN_HEADER * 41)]

    class HTTP_REQUEST(Structure):   # HTTP_REQUEST_V1 prefix of V2
        _fields_ = [('Flags', ULONG), ('ConnectionId', c_ulonglong), ('RequestId', c_ulonglong),
                    ('UrlContext', c_ulonglong), ('Version', HTTP_VERSION), ('Verb', c_int),
                    ('UnknownVerbLength', c_ushort), ('RawUrlLength', c_ushort),
                    ('pUnknownVerb', c_void_p), ('pRawUrl', c_void_p),
                    ('CookedUrl', HTTP_COOKED_URL), ('Address', HTTP_TRANSPORT_ADDRESS),
                    ('Headers', HTTP_REQUEST_HEADERS), ('BytesReceived', c_ulonglong),
                    ('EntityChunkCount', c_ushort), ('pEntityChunks', c_void_p),
                    ('RawConnectionId', c_ulonglong), ('pSslInfo', c_void_p)]

    class HTTP_RESPONSE_HEADERS(Structure):
        _fields_ = [('UnknownHeaderCount', c_ushort), ('pUnknownHeaders', POINTER(HTTP_UNKNOWN_HEADER)),
                    ('TrailerCount', c_ushort), ('pTrailers', c_void_p),
                    ('KnownHeaders', HTTP_KNOWN_HEADER * 30)]

    class HTTP_FROM_MEMORY(Structure):
        _fields_ = [('pBuffer', c_void_p), ('BufferLength', ULONG)]

    class HTTP_DATA_CHUNK_UNION(Union):
        _fields_ = [('FromMemory', HTTP_FROM_MEMORY), ('_size', c_ulonglong * 3)]

    class HTTP_DATA_CHUNK(Structure):
        _fields_ = [('DataChunkType', c_int), ('u', HTTP_DATA_CHUNK_UNION)]

    class HTTP_RESPONSE(Structure):  # HTTP_RESPONSE_V2
        _fields_ = [('Flags', ULONG), ('Version', HTTP_VERSION), ('StatusCode', c_ushort),
                    ('ReasonLength', c_ushort), ('pReason', c_void_p),
                    ('Headers', HTTP_RESPONSE_HEADERS), ('EntityChunkCount', c_ushort),
                    ('pEntityChunks', POINTER(HTTP_DATA_CHUNK)),
                    ('ResponseInfoCount', c_ushort), ('pResponseInfo', c_void_p)]

    class HTTP_BINDING_INFO(Structure):
        _fields_ = [('Flags', ULONG), ('RequestQueueHandle', HANDLE)]

    dll = ctypes.WinDLL('httpapi.dll')
    PULONG = POINTER(ULONG)
    prototypes = {
        'HttpInitialize': [HTTPAPI_VERSION, ULONG, c_void_p],
        'HttpTerminate': [ULONG, c_void_p],
        'HttpCreateServerSession': [HTTPAPI_VERSION, POINTER(c_ulonglong), ULONG],
        'HttpCloseServerSession': [c_ulonglong],
        'HttpCreateUrlGroup': [c_ulonglong, POINTER(c_ulonglong), ULONG],
        'HttpCloseUrlGroup': [c_ulonglong],
        'HttpCreateRequestQueue': [HTTPAPI_VERSION, c_wchar_p, c_void_p, ULONG, POINTER(HANDLE)],
        'HttpCloseRequestQueue': [HANDLE],
        'HttpShutdownRequestQueue': [HANDLE],
        'HttpSetUrlGroupProperty': [c_ulonglong, c_int, c_void_p, ULONG],
        'HttpAddUrlToUrlGroup': [c_ulonglong, c_wchar_p, c_ulonglong, ULONG],
        'HttpReceiveHttpRequest': [HANDLE, c_ulonglong, ULONG, c_void_p, ULONG, PULONG, c_void_p],
        'HttpSendHttpResponse': [HANDLE, c_ulonglong, ULONG, POINTER(HTTP_RESPONSE), c_void_p,
                                 PULONG, c_void_p, ULONG, c_void_p, c_void_p],
        'HttpSendResponseEntityBody': [HANDLE, c_ulonglong, ULONG, c_ushort, c_void_p,
                                       PULONG, c_void_p, ULONG, c_void_p, c_void_p],
        'HttpReceiveRequestEntityBody': [HANDLE, c_ulonglong, ULONG, c_void_p, ULONG, PULONG, c_void_p],
        'HttpCancelHttpRequest': [HANDLE, c_ulonglong, c_void_p],
    }
    for name, argtypes in prototypes.items():
        function = getattr(dll, name)
        function.argtypes = argtypes
        function.restype = ULONG

    class Namespace:
        pass
    api = Namespace()
    api.ctypes = ctypes
    api.dll = dll
    for name, value in list(locals().items()):
        if name.startswith('HTTP') or name in ('HANDLE', 'ULONG'):
            setattr(api, name, value)
    _HTTPAPI = api
    return api


class HttpSysStream:
    def __init__(self, request):
        self.request = request

    def recv(self, count):
        api, request = self.request.api, self.request
        buffer = api.ctypes.create_string_buffer(count)
        received = api.ULONG(0)
        rc = api.dll.HttpReceiveRequestEntityBody(request.queue, request.request_id, 0, buffer, count,
                                                  api.ctypes.byref(received), None)
        if rc == ERROR_HANDLE_EOF:
            return b''
        request.check(rc, 'HttpReceiveRequestEntityBody')
        return buffer.raw[:received.value]

    def sendall(self, data):
        api, request = self.request.api, self.request
        buffer = api.ctypes.create_string_buffer(data, len(data))
        chunk = api.HTTP_DATA_CHUNK()
        chunk.DataChunkType = 0     # HttpDataChunkFromMemory
        chunk.u.FromMemory.pBuffer = api.ctypes.cast(buffer, api.ctypes.c_void_p)
        chunk.u.FromMemory.BufferLength = len(data)
        sent = api.ULONG(0)
        rc = api.dll.HttpSendResponseEntityBody(request.queue, request.request_id,
                                                HTTP_SEND_RESPONSE_FLAG_MORE_DATA, 1,
                                                api.ctypes.byref(chunk), api.ctypes.byref(sent),
                                                None, 0, None, None)
        request.check(rc, 'HttpSendResponseEntityBody')


class HttpSysRequest:
    def __init__(self, api, queue, raw):
        ctypes = api.ctypes
        self.api = api
        self.queue = queue
        self.request_id = raw.RequestId
        self.method = HTTP_VERB_NAMES.get(raw.Verb, 'OTHER')
        self.target = ctypes.string_at(raw.pRawUrl, raw.RawUrlLength).decode('latin-1')
        headers = {}
        for index, header in enumerate(raw.Headers.KnownHeaders):
            if header.pRawValue:
                headers[HTTP_REQUEST_HEADER_NAMES[index].lower()] = \
                    ctypes.string_at(header.pRawValue, header.RawValueLength).decode('latin-1')
        for index in range(raw.Headers.UnknownHeaderCount):
            header = raw.Headers.pUnknownHeaders[index]
            name = ctypes.string_at(header.pName, header.NameLength).decode('latin-1').lower()
            value = ctypes.string_at(header.pRawValue, header.RawValueLength).decode('latin-1')
            headers[name] = (headers[name] + ',' if name in headers else '') + value
        self.headers = headers
        self.peer = self._peer(raw.Address.pRemoteAddress)
        self.timer = None
        self.timed_out = False

    def _peer(self, address):
        ctypes = self.api.ctypes
        if not address:
            return '?'
        family = ctypes.c_ushort.from_address(address).value
        port = struct.unpack('!H', ctypes.string_at(address + 2, 2))[0]
        if family == socket.AF_INET:
            return format_peer(socket.inet_ntop(socket.AF_INET, ctypes.string_at(address + 4, 4)), port)
        if family == socket.AF_INET6:
            return format_peer(socket.inet_ntop(socket.AF_INET6, ctypes.string_at(address + 8, 16)), port)
        return '?'

    def check(self, rc, what):
        if rc == 0:
            return
        if rc == ERROR_OPERATION_ABORTED and self.timed_out:
            raise TransferTimeout()
        raise OSError(rc, '%s failed: %s' % (what, self.api.ctypes.FormatError(rc).strip()))

    def _send_response(self, status, reason, headers, body, flags):
        api = self.api
        ctypes = api.ctypes
        keep = []

        def raw_pointer(data):
            buffer = ctypes.create_string_buffer(data, len(data))
            keep.append(buffer)
            return ctypes.cast(buffer, ctypes.c_void_p)

        response = api.HTTP_RESPONSE()
        response.Version.MajorVersion, response.Version.MinorVersion = 1, 1
        response.StatusCode = status
        reason_bytes = reason.encode('ascii')
        response.pReason = raw_pointer(reason_bytes)
        response.ReasonLength = len(reason_bytes)
        unknown = []
        for name, value in headers.items():
            value_bytes = value.encode('latin-1')
            index = HTTP_RESPONSE_KNOWN.get(name.lower())
            if status == 101 and name.lower() == 'connection':
                # http.sys drops a Connection value given in the known-header
                # slot, and browsers reject a 101 without 'Connection: Upgrade'.
                # Passed as an unknown header it is sent unchanged.
                index = None
            if index is not None:
                response.Headers.KnownHeaders[index].pRawValue = raw_pointer(value_bytes)
                response.Headers.KnownHeaders[index].RawValueLength = len(value_bytes)
            else:
                unknown.append((name.encode('latin-1'), value_bytes))
        if unknown:
            array = (api.HTTP_UNKNOWN_HEADER * len(unknown))()
            for slot, (name_bytes, value_bytes) in zip(array, unknown):
                slot.pName, slot.NameLength = raw_pointer(name_bytes), len(name_bytes)
                slot.pRawValue, slot.RawValueLength = raw_pointer(value_bytes), len(value_bytes)
            keep.append(array)
            response.Headers.UnknownHeaderCount = len(unknown)
            response.Headers.pUnknownHeaders = array
        if body:
            chunk = api.HTTP_DATA_CHUNK()
            chunk.DataChunkType = 0
            chunk.u.FromMemory.pBuffer = raw_pointer(body)
            chunk.u.FromMemory.BufferLength = len(body)
            keep.append(chunk)
            response.EntityChunkCount = 1
            response.pEntityChunks = ctypes.pointer(chunk)
        sent = api.ULONG(0)
        rc = api.dll.HttpSendHttpResponse(self.queue, self.request_id, flags, ctypes.byref(response),
                                          None, ctypes.byref(sent), None, 0, None, None)
        self.check(rc, 'HttpSendHttpResponse')

    def respond(self, status, reason, headers, body):
        headers = dict(headers)
        headers['Content-Length'] = str(len(body))
        self._send_response(status, reason, headers, body, 0)

    def start_deadline(self, seconds):
        self.timer = threading.Timer(seconds, self._expire)
        self.timer.daemon = True
        self.timer.start()

    def _expire(self):
        self.timed_out = True
        self.api.dll.HttpCancelHttpRequest(self.queue, self.request_id, None)

    def upgrade(self, extra_headers):
        headers = {'Upgrade': 'websocket', 'Connection': 'Upgrade'}
        headers.update(extra_headers)
        self._send_response(101, 'Switching Protocols', headers, b'',
                            HTTP_SEND_RESPONSE_FLAG_OPAQUE | HTTP_SEND_RESPONSE_FLAG_MORE_DATA)
        return HttpSysStream(self)

    def finish(self, upgraded):
        if self.timer is not None:
            self.timer.cancel()
        rc = 1
        if upgraded and not self.timed_out:
            sent = self.api.ULONG(0)
            rc = self.api.dll.HttpSendResponseEntityBody(self.queue, self.request_id,
                                                         HTTP_SEND_RESPONSE_FLAG_DISCONNECT, 0, None,
                                                         self.api.ctypes.byref(sent), None, 0, None, None)
        if rc != 0:
            self.api.dll.HttpCancelHttpRequest(self.queue, self.request_id, None)


class HttpSysBackend:
    def __init__(self, prefix):
        if os.name != 'nt':
            raise SystemExit('The httpsys backend is only available on Windows.')
        self.prefix = prefix
        self.api = load_httpapi()
        self.stopping = False

    def serve(self, handler, ready):
        api = self.api
        ctypes = api.ctypes
        version = api.HTTPAPI_VERSION(2, 0)
        rc = api.dll.HttpInitialize(version, 1, None)   # HTTP_INITIALIZE_SERVER
        if rc:
            raise SystemExit('HttpInitialize failed: %s' % ctypes.FormatError(rc))
        session, group, queue = ctypes.c_ulonglong(0), ctypes.c_ulonglong(0), api.HANDLE()
        try:
            for rc, what in (
                    (api.dll.HttpCreateServerSession(version, ctypes.byref(session), 0), 'HttpCreateServerSession'),
                    (api.dll.HttpCreateUrlGroup(session, ctypes.byref(group), 0), 'HttpCreateUrlGroup'),
                    (api.dll.HttpCreateRequestQueue(version, None, None, 0, ctypes.byref(queue)), 'HttpCreateRequestQueue')):
                if rc:
                    raise SystemExit('%s failed: %s' % (what, ctypes.FormatError(rc)))
            binding = api.HTTP_BINDING_INFO(1, queue)
            rc = api.dll.HttpSetUrlGroupProperty(group, 7, ctypes.byref(binding), ctypes.sizeof(binding))
            if rc:
                raise SystemExit('Binding the request queue failed: %s' % ctypes.FormatError(rc))
            rc = api.dll.HttpAddUrlToUrlGroup(group, self.prefix, 0, 0)
            if rc == ERROR_ACCESS_DENIED:
                raise SystemExit(
                    'Access denied registering %s. Reserve it once from an elevated PowerShell:\n'
                    '    .\\http-sys-websocket-command-server.ps1 -Action Reserve -Prefix %s\n'
                    'or run this server elevated.' % (self.prefix, self.prefix))
            if rc == ERROR_ALREADY_EXISTS:
                raise SystemExit('%s is already registered by another process '
                                 '(is the PowerShell server still running?).' % self.prefix)
            if rc:
                raise SystemExit('HttpAddUrlToUrlGroup(%s) failed: %s' % (self.prefix, ctypes.FormatError(rc)))
            ready()
            # The blocking receive loop runs in a worker thread so Ctrl+C
            # still reaches the main thread.
            worker = threading.Thread(target=self._loop, args=(queue, handler), daemon=True)
            worker.start()
            try:
                while worker.is_alive():
                    worker.join(0.5)
            finally:
                self.stopping = True
                api.dll.HttpShutdownRequestQueue(queue)
                worker.join(2)
        finally:
            if queue.value:
                api.dll.HttpCloseRequestQueue(queue)
            if group.value:
                api.dll.HttpCloseUrlGroup(group)
            if session.value:
                api.dll.HttpCloseServerSession(session)
            api.dll.HttpTerminate(1, None)

    def _loop(self, queue, handler):
        api = self.api
        ctypes = api.ctypes
        while not self.stopping:
            size = 16384
            buffer = ctypes.create_string_buffer(size)
            request_id = 0
            while True:
                received = api.ULONG(0)
                rc = api.dll.HttpReceiveHttpRequest(queue, request_id, 0, buffer, size,
                                                    ctypes.byref(received), None)
                if rc != ERROR_MORE_DATA:
                    break
                request_id = ctypes.cast(buffer, ctypes.POINTER(api.HTTP_REQUEST)).contents.RequestId
                size = received.value
                buffer = ctypes.create_string_buffer(size)
            if self.stopping:
                return
            if rc:
                warn('HttpReceiveHttpRequest failed: %s' % ctypes.FormatError(rc).strip())
                time.sleep(0.1)
                continue
            raw = ctypes.cast(buffer, ctypes.POINTER(api.HTTP_REQUEST)).contents
            try:
                request = HttpSysRequest(api, queue, raw)
            except Exception as error:  # noqa: BLE001
                warn('Request parsing failed: %s' % error)
                api.dll.HttpCancelHttpRequest(queue, raw.RequestId, None)
                continue
            try:
                handler(request)
            except Exception as error:  # noqa: BLE001
                warn('Request failed: %s' % error)
                api.dll.HttpCancelHttpRequest(queue, request.request_id, None)


# --------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--prefix', default='http://+:80/a/',
                        help="Listen prefix, http.sys style (default: %(default)s)")
    parser.add_argument('--backend', choices=('auto', 'httpsys', 'socket'), default='auto',
                        help="'auto' = httpsys on Windows, socket elsewhere")
    parser.add_argument('--app-script', default=os.path.join(HERE, 'websocket-command-app.js'))
    parser.add_argument('--command-directory',
                        default=os.path.join(HERE, '..', 'browser-evidence', 'command-queue'))
    parser.add_argument('--lock-directory',
                        default=os.path.join(tempfile.gettempdir(), 'NacBrowserCommandLocks'))
    parser.add_argument('--report-directory',
                        default=os.path.join(HERE, '..', 'browser-evidence', 'live-reports'))
    args = parser.parse_args()

    if not args.prefix.startswith('http://') or not args.prefix.endswith('/'):
        raise SystemExit('Prefix must be an HTTP URL ending in a slash.')
    if not os.path.isfile(args.app_script):
        raise SystemExit('Application script does not exist: ' + args.app_script)
    backend_name = args.backend
    if backend_name == 'auto':
        backend_name = 'httpsys' if os.name == 'nt' else 'socket'
    backend = HttpSysBackend(args.prefix) if backend_name == 'httpsys' else SocketBackend(args.prefix)

    server = CommandServer(args)
    lock_path, lock_handle = open_queue_lock(server.command_directory, args.lock_directory)
    try:
        log('QUEUE LOCK ' + lock_path)
        backend.serve(server.handle_request, lambda: log(
            'LISTENING %s (WebSocket application, %s backend; Ctrl+C to stop)' % (args.prefix, backend_name)))
    except KeyboardInterrupt:
        pass
    finally:
        lock_handle.close()


if __name__ == '__main__':
    main()
