# SPDX-License-Identifier: GPL-3.0-or-later
"""Local relay packets. Darwin streams use the same u16 framing as SocketTransport."""
import socket


def local_socket():
    try:
        return socket.socket(socket.AF_UNIX, socket.SOCK_SEQPACKET)
    except (AttributeError, OSError):
        return socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)


def send_packet(sock, data, flags=0):
    if sock.type == socket.SOCK_STREAM:
        data = len(data).to_bytes(2, "big") + data
    if sock.send(data, flags) != len(data):
        # A partial record cannot be followed by the next record.
        raise ConnectionError("short local packet write")


class PacketReader:
    def __init__(self):
        self.buffer = bytearray()

    def read(self, sock):
        if sock.type != socket.SOCK_STREAM:
            return sock.recv(4096)
        while True:
            size = 2 if len(self.buffer) < 2 else 2 + int.from_bytes(self.buffer[:2], "big")
            if size > 4098 or size == 2 and len(self.buffer) == 2:
                raise ConnectionError("invalid local packet size")
            chunk = sock.recv(size - len(self.buffer))
            if not chunk:
                return b""
            self.buffer.extend(chunk)
            if size > 2 and len(self.buffer) == size:
                message = bytes(self.buffer[2:])
                self.buffer.clear()
                return message
