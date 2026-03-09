"""
framing.py
----------
Length-prefix framing for sending/receiving raw protobuf bytes over TCP.

Wire format:
    [ 4 bytes big-endian uint32: payload length ][ payload bytes ]

This prevents TCP stream boundary issues (the "sticky bytes" problem).
"""

import socket
import struct

_HEADER_FMT  = ">I"   # big-endian unsigned 32-bit int
_HEADER_SIZE = struct.calcsize(_HEADER_FMT)  # 4 bytes


def send_message(sock: socket.socket, data: bytes) -> None:
    """
    Send framed bytes over *sock*.

    Prepends a 4-byte big-endian length header so the receiver knows
    exactly how many bytes to read.
    """
    header = struct.pack(_HEADER_FMT, len(data))
    sock.sendall(header + data)


def recv_message(sock: socket.socket) -> bytes:
    """
    Receive one framed message from *sock*.

    Blocks until the full message arrives.
    Returns the raw payload bytes (without the header).
    Raises ConnectionError if the socket is closed mid-read.
    """
    header = _recv_exact(sock, _HEADER_SIZE)
    (length,) = struct.unpack(_HEADER_FMT, header)
    return _recv_exact(sock, length)


def _recv_exact(sock: socket.socket, n: int) -> bytes:
    """Read exactly *n* bytes, raising ConnectionError on EOF."""
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("Socket closed before full message was received.")
        buf.extend(chunk)
    return bytes(buf)
