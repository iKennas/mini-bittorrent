# mini-bittorrent

An educational BitTorrent client in Python with `asyncio`. Parses `.torrent` files (bencode), talks to **UDP trackers**, and coordinates **concurrent block downloads**.

Wire-protocol peer I/O is stubbed — this project focuses on metainfo parsing, tracker announce, and async piece/block scheduling. Good enough to demonstrate the architecture without seeding a full swarm.

## Features

- **Bencode** encode/decode
- **Torrent parsing** — single-file and multi-file metainfo
- **UDP tracker** connect + announce (BEP 15 subset)
- **Async downloader** with configurable concurrency per block

## Install

```bash
pip install -e ".[dev]"
pytest
```

## Usage

```python
import asyncio
from bt import parse_torrent, DownloadPlan, download_blocks, udp_announce

data = open("file.torrent", "rb").read()
torrent = parse_torrent(data)

peers = udp_announce(torrent.announce, torrent.info.info_hash, b"-MN0001-" + b"x" * 12)
plan = DownloadPlan.from_torrent(torrent)
pieces = asyncio.run(download_blocks(plan, concurrency=8))
```

## Layout

```
src/bt/
  bencode.py     metainfo encoding
  torrent.py     .torrent parser
  tracker.py     UDP tracker client
  downloader.py  async block scheduler
tests/
```

## License

MIT — see [LICENSE](LICENSE).
