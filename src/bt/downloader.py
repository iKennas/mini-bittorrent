"""Async block download coordinator."""

from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass, field

from .torrent import Torrent, block_size, piece_blocks


@dataclass
class BlockTask:
    piece_index: int
    block_index: int
    offset: int
    length: int


@dataclass
class DownloadPlan:
    torrent: Torrent
    tasks: list[BlockTask] = field(default_factory=list)

    @classmethod
    def from_torrent(cls, torrent: Torrent) -> DownloadPlan:
        info = torrent.info
        plan = cls(torrent=torrent)
        plen = info.piece_length
        total_pieces = len(info.pieces) // 20
        for pi in range(total_pieces):
            if info.length is not None and pi == total_pieces - 1:
                last_len = info.length - plen * (total_pieces - 1)
                blocks = piece_blocks(last_len)
            else:
                blocks = piece_blocks(plen)
            for bi in range(blocks):
                offset = bi * block_size()
                length = min(block_size(), plen - offset)
                plan.tasks.append(BlockTask(pi, bi, offset, length))
        return plan


async def fetch_block(task: BlockTask, delay: float = 0.01) -> bytes:
    """Simulate peer download — real client would speak BitTorrent wire protocol."""
    await asyncio.sleep(delay)
    return os.urandom(task.length)


async def download_blocks(
    plan: DownloadPlan,
    concurrency: int = 8,
    on_block=None,
) -> dict[int, bytearray]:
    """Download all blocks concurrently with a semaphore limit."""
    pieces: dict[int, bytearray] = {}
    sem = asyncio.Semaphore(concurrency)
    completed = 0
    lock = asyncio.Lock()

    async def worker(task: BlockTask) -> None:
        nonlocal completed
        async with sem:
            data = await fetch_block(task)
        async with lock:
            buf = pieces.setdefault(task.piece_index, bytearray())
            end = task.offset + len(data)
            if len(buf) < end:
                buf.extend(b"\x00" * (end - len(buf)))
            buf[task.offset : task.offset + len(data)] = data
            completed += 1
            if on_block:
                on_block(task, completed, len(plan.tasks))

    await asyncio.gather(*(worker(t) for t in plan.tasks))
    return pieces
