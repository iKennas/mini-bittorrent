from bt.bencode import encode
from bt.torrent import parse_torrent, piece_count


SAMPLE = (
    b"d8:announce35:udp://tracker.example.com:80/announce"
    b"4:infod6:lengthi128e12:piece lengthi64e"
    b"6:pieces20:" + b"a" * 20 + b"4:name8:sample.tre"
)


def test_parse_torrent():
    t = parse_torrent(SAMPLE)
    assert t.announce.startswith("udp://")
    assert t.info.name == "sample.t"
    assert t.info.length == 128
    assert len(t.info.info_hash) == 20


def test_piece_count():
    t = parse_torrent(SAMPLE)
    assert piece_count(t.info) == 1
