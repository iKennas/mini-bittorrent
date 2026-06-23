from bt.bencode import decode, encode


def test_roundtrip():
    data = {b"name": b"test", b"piece length": 262144, b"pieces": b"x" * 20}
    raw = encode(data)
    decoded, _ = decode(raw)
    assert decoded == data


def test_nested():
    raw = b"d4:infod6:lengthi100e4:name4:testee"
    obj, _ = decode(raw)
    assert obj[b"info"][b"length"] == 100
