import asyncio

from bt.downloader import DownloadPlan, download_blocks
from bt.torrent import parse_torrent

SAMPLE = (
    b"d8:announce35:udp://tracker.example.com:80/announce"
    b"4:infod6:lengthi200e12:piece lengthi64e"
    b"6:pieces40:" + b"a" * 40 + b"4:name4:teste"
)


def test_concurrent_download():
    torrent = parse_torrent(SAMPLE)
    plan = DownloadPlan.from_torrent(torrent)

    pieces = asyncio.run(download_blocks(plan, concurrency=4))
    assert len(pieces) == 2
    assert sum(len(p) for p in pieces.values()) == 200
