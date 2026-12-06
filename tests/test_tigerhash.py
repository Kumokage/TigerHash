from array import array

import pytest

from tigerhash import tigerhash


@pytest.mark.parametrize(("message", "expected"), [
    (b"", "3293ac630c13f0245f92bbb1766e16167a4e58492dde73f3"),
    (b"abc", "2aab1484e8c158f2bfb8c5ff41b57a525129131c957b5f93"),
    (b"Tiger", "dd00230799f5009fec6debc838bb6a27df2b9d6f110c7937"),
    (b"helo world", "89389c501b83ecb23a8cc691dcb6b7e918fdc3fb896f1e64"),
])
def test_tiger192_vectors(message, expected):
    hasher = tigerhash(message)
    assert hasher.hexdigest() == expected
    assert type(hasher.digest()) is bytes
    assert hasher.digest() == bytes.fromhex(expected)


# libgcrypt TIGER vectors for bytes(range(length)), including padding boundaries.
@pytest.mark.parametrize(("length", "expected"), [
    (55, "2d48ee2bf85de234754becf3c6f5b0e62988b5bf24aea5bb"),
    (56, "0d17702ddca078ed1cc51b95df29ea1053ce97f69395c613"),
    (63, "d401f9b13d39c24477c0ae6971c705c63c067f29508c29c9"),
    (64, "212df89c57155270344accb19027b0b26b104fa0fbbe0fe4"),
    (65, "3bede767aa4a7507dbeff83d1bc33f67eba9c64945066227"),
    (128, "34fa7c74ee67c1f92c0be1cfd4b2f46a14ffb999604925f6"),
    (256, "a305e7263e62f0df66d65eaece8a02fce2e2238ff7c5c7a6"),
])
def test_block_boundaries(length, expected):
    message = bytes(range(length))
    for split in range(length + 1):
        hasher = tigerhash(message[:split])
        hasher.update(message[split:])
        assert hasher.hexdigest() == expected


def test_incremental_and_copy():
    message = bytes(range(256))
    hasher = tigerhash()
    for byte in message[:79]:
        hasher.update(bytes([byte]))
    prefix_digest = hasher.digest()
    clone = hasher.copy()
    clone.update(b"suffix")
    assert clone.digest() == tigerhash(message[:79] + b"suffix").digest()
    assert hasher.digest() == prefix_digest == tigerhash(message[:79]).digest()
    hasher.update(message[79:])
    assert hasher.hexdigest() == "a305e7263e62f0df66d65eaece8a02fce2e2238ff7c5c7a6"


def test_mutable_input_is_consumed_on_update():
    data = bytearray(b"abc")
    hasher = tigerhash(data)
    clone = hasher.copy()
    data[:] = b"def"
    hasher.update(memoryview(data)[1:])
    data[:] = b"xyz"
    assert clone.digest() == tigerhash(b"abc").digest()
    assert hasher.digest() == tigerhash(b"abcef").digest()


def test_typed_buffer_is_hashed_as_raw_bytes():
    values = array("I", [0, 0x1234, 0xffff])
    assert tigerhash(memoryview(values)).digest() == tigerhash(values.tobytes()).digest()


def test_invalid_update_preserves_state():
    hasher = tigerhash(b"abc")
    with pytest.raises(TypeError):
        hasher.update("text")
    with pytest.raises(BufferError):
        hasher.update(memoryview(b"abcdef")[::2])
    assert hasher.digest() == tigerhash(b"abc").digest()


def test_consts():
    hasher = tigerhash()
    assert hasher.name == "tigerhash"
    assert hasher.block_size == 64
    assert hasher.digest_size == len(hasher.digest()) == 24
