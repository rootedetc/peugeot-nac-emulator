"""Offline stock overlay and loopback transport checks. No QEMU."""
import gzip
import os
from pathlib import Path
import socket
import struct
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch

from tools.gles_bridge import host_dispatch as host
from tools.gles_bridge.listener import Listener, Mirror

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import build_gal_shim_overlay as overlay
import stock_full_boot as boot
sys.path.pop(0)


class Wiring(unittest.TestCase):
    def test_listener_negotiates_render(self):
        with Listener(('127.0.0.1', 0), Mirror) as server:
            thread = threading.Thread(target=server.handle_request)
            thread.start()
            with socket.create_connection(server.server_address, timeout=2) as sock:
                mask = host.CORE | host.RENDER
                def call(serial, op, *args):
                    data = struct.pack(f'<{len(args)}I', *args)
                    sock.sendall(host.HEADER.pack(host.MAGIC, host.VERSION, op,
                                                  serial, len(data)) + data)
                    header = host.HEADER.unpack(host.read_exact(sock, 20))
                    self.assertEqual(header[:4], (host.MAGIC, host.VERSION,
                                                  op | host.REPLY, serial))
                    reply = host.read_exact(sock, header[4])
                    self.assertEqual(struct.unpack_from('<I', reply)[0], host.OK)
                    return reply[4:]

                self.assertEqual(call(1, host.Op.HELLO, mask), struct.pack('<I', mask))
                if os.getenv('NAC_TEST_GLES') == '1':
                    call(2, host.Op.CREATE_CONTEXT, 2, 0)
                    call(3, host.Op.MAKE_CURRENT, 1, 1, 1)
                    call(4, host.Op.CLEAR_RGBA8, 255, 0, 0, 255)
                    frame = call(5, host.Op.SWAP, 1, 1920, 720, 7680)
                    self.assertEqual(frame[:16], struct.pack('<4I', 0, 1920, 720, 7680))
                    self.assertTrue(frame[16:] == bytes((0, 0, 255, 255)) * (1920 * 720))
            thread.join(2)
            self.assertFalse(thread.is_alive())

    def test_ram_overlay_and_cache_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base, out = root / 'base.gz', root / 'out.gz'
            builder = boot.Builder()
            builder.add_file('nac-full/mask.list', b'wayland.service\n')
            base.write_bytes(gzip.compress(builder.finish()))
            gal = root / 'libGAL.so'
            gal.write_bytes(b'packing fixture')
            bridge = root / 'libNacGlesBridge.so'
            for flag, payload in [('0', None), ('1', b'a'), ('1', b'b'), ('0', None)]:
                if payload:
                    bridge.write_bytes(payload)
                with patch.dict(os.environ, NAC_GLES_BRIDGE=flag, NAC_WLEGL_TRACE='0'):
                    overlay.build_overlay_cpio('shim', base, gal, out, wayland_egl=gal)
                files = {r['name']: r['body'] for r in boot.cpio_parse(
                    gzip.decompress(out.read_bytes()))}
                self.assertEqual(files.get('nac-full/helpers/' + bridge.name), payload)
                units = [v for k, v in files.items() if k.endswith('/zz-mesa-wayland.conf')]
                self.assertTrue(units)
                for unit in units:
                    self.assertIn(b'GALLIUM_DRIVER=softpipe', unit)
                    self.assertEqual(b'NAC_GLES_BRIDGE=1' in unit, bool(payload))
                    self.assertEqual(b'NAC_GLES_PORT=49562' in unit, bool(payload))
                    self.assertEqual(b'libNacGlesBridge.so:/tmp/nac/libNacWaylandEgl.so'
                                     in unit, bool(payload))
