"""UDP tracker client (BEP 15 subset)."""

from __future__ import annotations

import os
import random
import socket
import struct
import urllib.parse
from dataclasses import dataclass


@dataclass
class Peer:
    host: str
    port: int


ACTION_CONNECT = 0
ACTION_ANNOUNCE = 1


def _parse_url(url: str) -> tuple[str, int]:
    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname or "localhost"
    port = parsed.port or 80
    return host, port


async def udp_announce(
    announce_url: str,
    info_hash: bytes,
    peer_id: bytes,
    port: int = 6881,
    downloaded: int = 0,
    left: int = 0,
    uploaded: int = 0,
    event: int = 0,
) -> list[Peer]:
    """Synchronous UDP tracker — wrapped by asyncio in downloader."""
    if not announce_url.startswith("udp://"):
        raise ValueError("only udp:// trackers supported in this demo")

    host, tracker_port = _parse_url(announce_url)
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.settimeout(5.0)

    try:
        conn_id = _connect(sock, host, tracker_port)
        return _announce(
            sock,
            host,
            tracker_port,
            conn_id,
            info_hash,
            peer_id,
            port,
            downloaded,
            left,
            uploaded,
            event,
        )
    finally:
        sock.close()


def _connect(sock: socket.socket, host: str, port: int) -> int:
    tx = os.urandom(2)
    packet = struct.pack(">QII", 0x41727101980, ACTION_CONNECT, int.from_bytes(tx, "big"))
    sock.sendto(packet, (host, port))
    data, _ = sock.recvfrom(2048)
    action, txid, conn_id = struct.unpack(">IIQ", data[:16])
    if action != ACTION_CONNECT:
        raise RuntimeError("tracker connect failed")
    return conn_id


def _announce(
    sock: socket.socket,
    host: str,
    port: int,
    conn_id: int,
    info_hash: bytes,
    peer_id: bytes,
    peer_port: int,
    downloaded: int,
    left: int,
    uploaded: int,
    event: int,
) -> list[Peer]:
    tx = os.urandom(2)
    txid = int.from_bytes(tx, "big")
    header = struct.pack(">QII", conn_id, ACTION_ANNOUNCE, txid)
    body = struct.pack(
        ">20s20sQQQIIIi",
        info_hash,
        peer_id,
        downloaded,
        left,
        uploaded,
        event,
        0,
        random.randint(0, 2**32 - 1),
        -1,
        peer_port,
    )
    sock.sendto(header + body, (host, port))
    data, _ = sock.recvfrom(65535)
    action, _txid, leechers, seeders = struct.unpack(">IIII", data[:12])
    if action != ACTION_ANNOUNCE:
        raise RuntimeError("tracker announce failed")

    peers_raw = data[20:] if len(data) > 20 else data[12:]
    peers: list[Peer] = []
    for i in range(0, len(peers_raw) - 5, 6):
        ip = ".".join(str(b) for b in peers_raw[i : i + 4])
        p = struct.unpack(">H", peers_raw[i + 4 : i + 6])[0]
        if p > 0:
            peers.append(Peer(ip, p))
    return peers
