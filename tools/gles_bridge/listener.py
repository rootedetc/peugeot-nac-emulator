"""Loopback-only NGLS shader mirror for the stock slirp guest."""
import os
from pathlib import Path
import socketserver
import sys
import threading

from .host_dispatch import ProtocolError, Session
from .offscreen import Offscreen


class Mirror(socketserver.BaseRequestHandler):
    native = None

    def backend(self):
        backend = Offscreen(1920, 720, os.getenv('NAC_GLES_LIBDIR'))
        backend.native = self.native
        print(f"NGLS renderer={backend.renderer} native={bool(self.native)}", flush=True)
        return backend

    def handle(self):
        self.request.settimeout(30)
        session = Session(offscreen_factory=self.backend)
        try:
            session.serve(self.request)
        except (OSError, ProtocolError):
            pass


class Listener(socketserver.ThreadingTCPServer):
    daemon_threads = True
    allow_reuse_address = True
    slots = threading.BoundedSemaphore(8)

    def process_request(self, request, address):
        if not self.slots.acquire(False):
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, address):
        try:
            super().process_request_thread(request, address)
        finally:
            self.slots.release()


if __name__ == '__main__':
    if os.getenv('NAC_GLES_NATIVE') == '1':
        from .native import build
        directory = os.getenv('NAC_GLES_LIBDIR')
        try:
            with Offscreen(1, 1, directory):
                Mirror.native = build(directory)
        except (OSError, ValueError, RuntimeError):
            pass
        print(f"NGLS native={bool(Mirror.native)}", flush=True)
    with Listener(('127.0.0.1', 49562), Mirror) as server:
        Path(sys.argv[1]).touch()
        server.serve_forever()
