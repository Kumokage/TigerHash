from array import array

import pytest

from tigerhash import DigestLength, tiger2hash, tigerhash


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


# Full libgcrypt digests; shorter variants take the first 16 or 20 bytes.
@pytest.mark.parametrize(("algorithm", "expected"), [
    (tigerhash, "2aab1484e8c158f2bfb8c5ff41b57a525129131c957b5f93"),
    (tiger2hash, "f68d7bc5af4b43a06e048d7829560d4a9415658bb0b1f3bf"),
])
@pytest.mark.parametrize(("length", "bits"), [
    (DigestLength.BITS_128, 128),
    (DigestLength.BITS_160, 160),
    (DigestLength.BITS_192, 192),
])
def test_digest_lengths(algorithm, expected, length, bits):
    for argument in (length, bits):
        hasher = algorithm(b"abc", length=argument)
        assert hasher.length is length
        assert hasher.digest_size == bits // 8
        assert type(hasher.digest()) is bytes
        assert hasher.digest() == bytes.fromhex(expected)[:bits // 8]
        assert hasher.hexdigest() == expected[:bits // 4]


@pytest.mark.parametrize(("algorithm", "expected"), [
    (tigerhash, "3293ac630c13f0245f92bbb1766e16167a4e58492dde73f3"),
    (tiger2hash, "4441be75f6018773c206c22745374b924aa8313fef919f41"),
])
def test_default_is_192_bits(algorithm, expected):
    hasher = algorithm()
    assert hasher.length is DigestLength.BITS_192
    assert hasher.hexdigest() == expected
    assert hasher.digest() == algorithm(length=192).digest()
    assert hasher.digest() == algorithm(length=DigestLength.BITS_192).digest()
    assert hasher.name == algorithm.__name__
    assert hasher.block_size == 64
    assert hasher.digest_size == len(hasher.digest()) == 24
    for attr in ("name", "length", "block_size", "digest_size"):
        with pytest.raises(AttributeError):
            setattr(hasher, attr, None)


# libgcrypt vectors for bytes(range(size)), including padding boundaries.
@pytest.mark.parametrize(("algorithm", "size", "expected"), [
    (tigerhash, 55, "2d48ee2bf85de234754becf3c6f5b0e62988b5bf24aea5bb"),
    (tigerhash, 56, "0d17702ddca078ed1cc51b95df29ea1053ce97f69395c613"),
    (tigerhash, 63, "d401f9b13d39c24477c0ae6971c705c63c067f29508c29c9"),
    (tigerhash, 64, "212df89c57155270344accb19027b0b26b104fa0fbbe0fe4"),
    (tigerhash, 65, "3bede767aa4a7507dbeff83d1bc33f67eba9c64945066227"),
    (tigerhash, 128, "34fa7c74ee67c1f92c0be1cfd4b2f46a14ffb999604925f6"),
    (tigerhash, 256, "a305e7263e62f0df66d65eaece8a02fce2e2238ff7c5c7a6"),
    (tiger2hash, 55, "ef719d2d5cee1b3e2f9f0dacf510955e04d2518570f040b9"),
    (tiger2hash, 56, "13456922151726148317d1b5edb2b962df0538b1ebfe4eeb"),
    (tiger2hash, 63, "1475c93be7d1ab73752aaa750520542082e1ca4cb5350092"),
    (tiger2hash, 64, "a49a150130a2d9fbaeedd3c0d2f1170dfe0f5fe842b52828"),
    (tiger2hash, 65, "faa63b98298ec10dfd5f873f62de6ed1f2316ed8ba419c2b"),
    (tiger2hash, 128, "8b5641298b698db1d451575ddb47d89fa0405aa301b0b50c"),
    (tiger2hash, 256, "afd87fead8f68583f0f93d5d3c6fa795d7233ff32209eb2d"),
])
@pytest.mark.parametrize("length", list(DigestLength))
def test_block_boundaries(algorithm, size, expected, length):
    message = bytes(range(size))
    for split in range(size + 1):
        hasher = algorithm(message[:split], length=length)
        hasher.update(message[split:])
        assert hasher.hexdigest() == expected[:length // 4]


@pytest.mark.parametrize("algorithm", [tigerhash, tiger2hash])
@pytest.mark.parametrize("length", list(DigestLength))
def test_incremental_and_copy(algorithm, length):
    message = bytes(range(256))
    hasher = algorithm(length=length)
    for byte in message[:79]:
        hasher.update(bytes([byte]))
    prefix_digest = hasher.digest()
    clone = hasher.copy()
    assert type(clone) is algorithm
    assert clone.length is length
    clone.update(b"suffix")
    assert clone.digest() == algorithm(message[:79] + b"suffix", length=length).digest()
    assert hasher.digest() == prefix_digest == algorithm(message[:79], length=length).digest()
    hasher.update(message[79:])
    assert hasher.digest() == algorithm(message, length=length).digest()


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


@pytest.mark.parametrize("algorithm", [tigerhash, tiger2hash])
def test_invalid_lengths(algorithm):
    with pytest.raises(TypeError):
        algorithm(b"abc", 128)
    for value in (True, False, None, "128", 128.0):
        with pytest.raises(TypeError):
            algorithm(length=value)
    for value in (-1, 0, 16, 24, 129, 256, 384):
        with pytest.raises(ValueError):
            algorithm(length=value)
