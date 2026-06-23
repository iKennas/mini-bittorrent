"""Bencode encode/decode for .torrent files."""

from __future__ import annotations

from typing import Any


class BencodeError(ValueError):
    pass


def decode(data: bytes, offset: int = 0) -> tuple[Any, int]:
    if offset >= len(data):
        raise BencodeError("unexpected end of data")

    ch = data[offset : offset + 1]
    if ch == b"i":
        return _decode_int(data, offset)
    if ch == b"l":
        return _decode_list(data, offset)
    if ch == b"d":
        return _decode_dict(data, offset)
    if ch[0:1].isdigit():
        return _decode_bytes(data, offset)
    raise BencodeError(f"invalid bencode at {offset}")


def _decode_int(data: bytes, offset: int) -> tuple[int, int]:
    end = data.index(b"e", offset)
    num = int(data[offset + 1 : end])
    return num, end + 1


def _decode_bytes(data: bytes, offset: int) -> tuple[bytes, int]:
    colon = data.index(b":", offset)
    length = int(data[offset:colon])
    start = colon + 1
    end = start + length
    return data[start:end], end


def _decode_list(data: bytes, offset: int) -> tuple[list, int]:
    items: list = []
    i = offset + 1
    while data[i : i + 1] != b"e":
        item, i = decode(data, i)
        items.append(item)
    return items, i + 1


def _decode_dict(data: bytes, offset: int) -> tuple[dict, int]:
    result: dict = {}
    i = offset + 1
    while data[i : i + 1] != b"e":
        key, i = decode(data, i)
        if not isinstance(key, bytes):
            raise BencodeError("dict keys must be bytes")
        val, i = decode(data, i)
        result[key] = val
    return result, i + 1


def encode(value: Any) -> bytes:
    if isinstance(value, int):
        return b"i" + str(value).encode() + b"e"
    if isinstance(value, bytes):
        return str(len(value)).encode() + b":" + value
    if isinstance(value, str):
        return encode(value.encode())
    if isinstance(value, list):
        return b"l" + b"".join(encode(v) for v in value) + b"e"
    if isinstance(value, dict):
        parts = []
        for k in sorted(value.keys()):
            if not isinstance(k, bytes):
                raise BencodeError("dict keys must be bytes")
            parts.append(encode(k))
            parts.append(encode(value[k]))
        return b"d" + b"".join(parts) + b"e"
    raise BencodeError(f"cannot encode {type(value)}")
