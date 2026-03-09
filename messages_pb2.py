"""
messages_pb2.py
---------------
Protobuf message classes generated from messages.proto.

Equivalent to running:
    protoc --python_out=. messages.proto

Schema (messages.proto):
    syntax = "proto3";
    package messaging;

    message ChatMessage {
        string      sender    = 1;
        string      content   = 2;
        int64       timestamp = 3;
        MessageType type      = 4;
    }

    enum MessageType {
        TEXT  = 0;
        JOIN  = 1;
        LEAVE = 2;
        PING  = 3;
    }

    message Ack {
        bool   success   = 1;
        string message   = 2;
        int64  timestamp = 3;
    }
"""

from google.protobuf import descriptor_pb2, descriptor_pool, message_factory

# Serialised FileDescriptorProto (produced by descriptor_pb2 at build time)
_DESCRIPTOR_BYTES = (
    b'\n\x0emessages.proto\x12\tmessaging'
    b'"g\n\x0bChatMessage'
    b'\x12\x0e\n\x06sender\x18\x01 \x01(\t'
    b'\x12\x0f\n\x07content\x18\x02 \x01(\t'
    b'\x12\x11\n\ttimestamp\x18\x03 \x01(\x03'
    b'\x12$\n\x04type\x18\x04 \x01(\x0e2\x16.messaging.MessageType'
    b'":\n\x03Ack'
    b'\x12\x0f\n\x07success\x18\x01 \x01(\x08'
    b'\x12\x0f\n\x07message\x18\x02 \x01(\t'
    b'\x12\x11\n\ttimestamp\x18\x03 \x01(\x03'
    b'*6\n\x0bMessageType'
    b'\x12\x08\n\x04TEXT\x10\x00'
    b'\x12\x08\n\x04JOIN\x10\x01'
    b'\x12\t\n\x05LEAVE\x10\x02'
    b'\x12\x08\n\x04PING\x10\x03'
    b'b\x06proto3'
)

_fdp = descriptor_pb2.FileDescriptorProto()
_fdp.ParseFromString(_DESCRIPTOR_BYTES)
descriptor_pool.Default().Add(_fdp)

_classes = message_factory.GetMessages([_fdp])

# Public message classes
ChatMessage = _classes["messaging.ChatMessage"]
Ack         = _classes["messaging.Ack"]


class MessageType:
    """Enum constants matching the proto MessageType enum."""
    TEXT  = 0
    JOIN  = 1
    LEAVE = 2
    PING  = 3

    _names = {0: "TEXT", 1: "JOIN", 2: "LEAVE", 3: "PING"}

    @classmethod
    def name(cls, value: int) -> str:
        return cls._names.get(value, f"UNKNOWN({value})")
