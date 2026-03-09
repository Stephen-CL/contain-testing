# Protobuf over TCP — Python

A minimal, well-structured Python application that sends and receives
**Protocol Buffer messages over a raw TCP socket** using length-prefix framing.

---

## Project structure

```
protobuf_tcp_app/
├── messages.proto   # Schema source (reference only)
├── messages_pb2.py  # Generated protobuf classes (ChatMessage, Ack, MessageType)
├── framing.py       # Length-prefix TCP framing (send/recv helpers)
├── server.py        # Multi-threaded TCP server
├── client.py        # Interactive TCP client
├── demo.py          # Self-contained demo (server + scripted client)
└── README.md
```

---

## Proto schema

```protobuf
syntax = "proto3";
package messaging;

message ChatMessage {
    string      sender    = 1;
    string      content   = 2;
    int64       timestamp = 3;
    MessageType type      = 4;
}

enum MessageType { TEXT=0; JOIN=1; LEAVE=2; PING=3; }

message Ack {
    bool   success   = 1;
    string message   = 2;
    int64  timestamp = 3;
}
```

---

## Requirements

```
pip install protobuf
```

---

## Quick start

### Run the demo (no separate terminal needed)

```bash
python demo.py
```

### Run server and client manually

**Terminal 1 — server**
```bash
python server.py --host 127.0.0.1 --port 9000
```

**Terminal 2 — client**
```bash
python client.py --host 127.0.0.1 --port 9000 --name Alice
```

Client commands:
| Input    | Sends         |
|----------|---------------|
| any text | TEXT message  |
| `/ping`  | PING message  |
| `/quit`  | LEAVE + exits |

---

## Wire protocol

Every message is framed with a 4-byte big-endian length header:

```
+------------------+-------------------------------+
| 4 bytes (uint32) |  N bytes (serialised protobuf) |
| payload length   |  payload                       |
+------------------+-------------------------------+
```

This solves TCP's stream-boundary problem — the receiver reads the header
first, then reads exactly that many bytes for the payload.

---

## How it works

1. **`messages_pb2.py`** — Defines `ChatMessage`, `Ack`, and `MessageType`
   using `google.protobuf`'s `message_factory`.  Equivalent to running
   `protoc --python_out=. messages.proto`.

2. **`framing.py`** — `send_message(sock, bytes)` / `recv_message(sock) → bytes`
   wrap raw sockets with length-prefix framing.

3. **`server.py`** — Accepts connections, spawns a thread per client,
   deserialises each `ChatMessage`, logs it, and replies with an `Ack`.

4. **`client.py`** — Connects, sends a JOIN, enters an interactive loop,
   and sends a LEAVE on `/quit`.
