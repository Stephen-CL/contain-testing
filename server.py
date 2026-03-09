"""
server.py
---------
TCP server that:
  1. Listens for incoming connections.
  2. Reads length-prefixed protobuf ChatMessage frames.
  3. Prints each message.
  4. Replies with a protobuf Ack.

Usage:
    python server.py [--host HOST] [--port PORT]
"""

import argparse
import socket
import threading
import time

from framing import send_message, recv_message
from messages_pb2 import ChatMessage, Ack, MessageType


def handle_client(conn: socket.socket, addr: tuple) -> None:
    """Handle one connected client in its own thread."""
    print(f"[server] Client connected: {addr}")
    try:
        while True:
            try:
                raw = recv_message(conn)
            except ConnectionError:
                print(f"[server] Client {addr} disconnected.")
                break

            # Deserialise the ChatMessage
            msg = ChatMessage()
            msg.ParseFromString(raw)

            type_name = MessageType.name(msg.type)
            ts = msg.timestamp
            print(
                f"[server] [{type_name}] {msg.sender!r}: {msg.content!r}  "
                f"(ts={ts})"
            )

            # Build and send Ack
            ack = Ack(
                success   = True,
                message   = f"Received '{msg.content[:40]}'",
                timestamp = int(time.time() * 1000),
            )
            send_message(conn, ack.SerializeToString())

            # Server-side exit signal (for demo purposes)
            if msg.type == MessageType.LEAVE:
                print(f"[server] {msg.sender!r} left.  Closing connection.")
                break

    finally:
        conn.close()


def run_server(host: str = "127.0.0.1", port: int = 9000) -> None:
    server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_sock.bind((host, port))
    server_sock.listen(5)
    print(f"[server] Listening on {host}:{port}  (Ctrl-C to stop)")

    try:
        while True:
            conn, addr = server_sock.accept()
            t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            t.start()
    except KeyboardInterrupt:
        print("\n[server] Shutting down.")
    finally:
        server_sock.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Protobuf TCP Server")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9000)
    args = parser.parse_args()
    run_server(args.host, args.port)
