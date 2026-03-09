"""
demo.py
-------
Self-contained demo: starts the server in a background thread, then runs
a scripted client that sends several message types and prints the results.

Run with:
    python demo.py
"""

import socket
import threading
import time

from framing import send_message, recv_message
from messages_pb2 import ChatMessage, Ack, MessageType
from server import handle_client


HOST = "127.0.0.1"
PORT = 9001


def start_demo_server():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind((HOST, PORT))
    srv.listen(1)
    srv.settimeout(5)
    print(f"[demo-server] Listening on {HOST}:{PORT}")

    try:
        conn, addr = srv.accept()
        handle_client(conn, addr)
    except socket.timeout:
        pass
    finally:
        srv.close()


def now_ms():
    return int(time.time() * 1000)


def run_demo_client():
    time.sleep(0.2)   # let server start

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((HOST, PORT))
        print(f"[demo-client] Connected to {HOST}:{PORT}\n")

        messages = [
            ChatMessage(sender="Bob", content="Bob joined",       timestamp=now_ms(), type=MessageType.JOIN),
            ChatMessage(sender="Bob", content="Hello, server!",   timestamp=now_ms(), type=MessageType.TEXT),
            ChatMessage(sender="Bob", content="ping",             timestamp=now_ms(), type=MessageType.PING),
            ChatMessage(sender="Bob", content="How are you?",     timestamp=now_ms(), type=MessageType.TEXT),
            ChatMessage(sender="Bob", content="Bob left",         timestamp=now_ms(), type=MessageType.LEAVE),
        ]

        for msg in messages:
            type_name = MessageType.name(msg.type)
            print(f"[demo-client] Sending {type_name}: {msg.content!r}")
            send_message(sock, msg.SerializeToString())

            raw = recv_message(sock)
            ack = Ack()
            ack.ParseFromString(raw)
            print(f"[demo-client]   Ack → success={ack.success}  msg={ack.message!r}\n")

            if msg.type == MessageType.LEAVE:
                break

    print("[demo-client] Done.")


if __name__ == "__main__":
    server_thread = threading.Thread(target=start_demo_server, daemon=True)
    server_thread.start()

    run_demo_client()

    server_thread.join(timeout=2)
    print("\nDemo complete!")
