"""Parse .torrent metainfo files."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass

from .bencode import decode


@dataclass
class TorrentInfo:
    name: str
    piece_length: int
    pieces: bytes
    length: int | None
    files: list[tuple[int, str]] | None
    info_hash: bytes


@dataclass
class Torrent:
    announce: str
    info: TorrentInfo


def _b2s(b: bytes) -> str:
    return b.decode("utf-8", errors="replace")


def parse_torrent(data: bytes) -> Torrent:
    root, _ = decode(data)
    if not isinstance(root, dict):
        raise ValueError("torrent root must be a dict")

    announce = _b2s(root[b"announce"])
    info = root[b"info"]
    if not isinstance(info, dict):
        raise ValueError("info must be a dict")

    from .bencode import encode

    info_encoded = encode(info)
    info_hash = hashlib.sha1(info_encoded).digest()

    name = _b2s(info[b"name"])
    piece_length = int(info[b"piece length"])
    pieces = info[b"pieces"]

    length = None
    files = None
    if b"length" in info:
        length = int(info[b"length"])
    elif b"files" in info:
        files = []
        for f in info[b"files"]:
            path = "/".join(_b2s(p) for p in f[b"path"])
            files.append((int(f[b"length"]), path))

    return Torrent(
        announce=announce,
        info=TorrentInfo(
            name=name,
            piece_length=piece_length,
            pieces=pieces,
            length=length,
            files=files,
            info_hash=info_hash,
        ),
    )


def piece_count(info: TorrentInfo) -> int:
    return len(info.pieces) // 20


def block_size() -> int:
    return 16 * 1024


def piece_blocks(piece_length: int) -> int:
    bs = block_size()
    return (piece_length + bs - 1) // bs
