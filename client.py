"""
client.py
---------
TCP client that:
  1. Connects to the server.
  2. Sends a series of protobuf ChatMessage frames.
  3. Waits for the server's Ack after each message.

Usage:
    python client.py [--host HOST] [--port PORT] [--name NAME]

Interactive mode:
    Once connected, type messages at the prompt.
    Special commands:
        /ping   – send a PING message
        /quit   – send a LEAVE message and exit
"""

import argparse
import socket
import time

from framing import send_message, recv_message
from messages_pb2 import ChatMessage, Ack, MessageType


def now_ms() -> int:
    return int(time.time() * 1000)


def send_and_ack(sock: socket.socket, msg: ChatMessage) -> Ack:
    """Serialise, send, then receive and return the server Ack."""
    send_message(sock, msg.SerializeToString())
    raw = recv_message(sock)
    ack = Ack()
    ack.ParseFromString(raw)
    return ack


def run_client(host: str, port: int, name: str) -> None:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.connect((host, port))
        print(f"[client] Connected to {host}:{port} as {name!r}")

        # ── JOIN ─────────────────────────────────────────────────────────────
        join_msg = ChatMessage(
            sender    = name,
            content   = f"{name} has joined the chat",
            timestamp = now_ms(),
            type      = MessageType.JOIN,
        )
        ack = send_and_ack(sock, join_msg)
        print(f"[client] JOIN ack  → success={ack.success}  msg={ack.message!r}")

        # ── Interactive loop ─────────────────────────────────────────────────
        print("[client] Type a message, /ping, or /quit")
        while True:
            try:
                text = input(f"{name}> ").strip()
            except (EOFError, KeyboardInterrupt):
                text = "/quit"

            if not text:
                continue

            if text == "/ping":
                msg = ChatMessage(
                    sender    = name,
                    content   = "ping",
                    timestamp = now_ms(),
                    type      = MessageType.PING,
                )
            elif text == "/quit":
                msg = ChatMessage(
                    sender    = name,
                    content   = f"{name} has left the chat",
                    timestamp = now_ms(),
                    type      = MessageType.LEAVE,
                )
                ack = send_and_ack(sock, msg)
                print(f"[client] LEAVE ack → success={ack.success}  msg={ack.message!r}")
                print("[client] Disconnected.")
                break
            else:
                msg = ChatMessage(
                    sender    = name,
                    content   = text,
                    timestamp = now_ms(),
                    type      = MessageType.TEXT,
                )

            ack = send_and_ack(sock, msg)
            type_name = MessageType.name(msg.type)
            print(f"[client] {type_name} ack → success={ack.success}  msg={ack.message!r}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Protobuf TCP Client")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9000)
    parser.add_argument("--name", default="Alice")
    args = parser.parse_args()
    run_client(args.host, args.port, args.name)
