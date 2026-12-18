# TigerHash

[![PyPI version](https://img.shields.io/pypi/v/tigerhash)](https://pypi.org/project/tigerhash/)
[![Supported Python versions](https://img.shields.io/pypi/pyversions/tigerhash)](https://pypi.org/project/tigerhash/#classifiers)
[![CI status](https://github.com/Kumokage/TigerHash/actions/workflows/test.yml/badge.svg?branch=master)](https://github.com/Kumokage/TigerHash/actions/workflows/test.yml?query=branch%3Amaster)
[![Total downloads](https://static.pepy.tech/badge/tigerhash)](https://pepy.tech/projects/tigerhash)
[![License](https://img.shields.io/github/license/Kumokage/TigerHash)](https://github.com/Kumokage/TigerHash/blob/master/LICENSE)

Tiger and Tiger2 hash functions implemented in C++ with a Python API.
The basic API matches that of Python's standard [`hashlib`](https://docs.python.org/3/library/hashlib.html) module.

## Creators

The algorithm was created by [Ross Anderson and Eli Biham](https://www.cl.cam.ac.uk/~rja14/Papers/tiger.pdf).
It was designed to be a fast, secure hash function which was created for being faster then RIPE-MD, MD5, SHA, SHA1 and Snefru-8 on 64-bit processors.

## Installation

```
pip install tigerhash
```

## Usage

Both `tigerhash` and `tiger2hash` default to **192 bits**. Use the keyword-only
`length` argument to select 128, 160, or 192 bits as an integer or `DigestLength`.

```python
from tigerhash import DigestLength, tigerhash, tiger2hash

original = tigerhash(b"abc")  # Tiger/192
assert original.digest_size == 24
assert tiger2hash(b"abc").length is DigestLength.BITS_192

short = tigerhash(b"abc", length=128)
assert short.digest() == original.digest()[:16]

h = tiger2hash(length=DigestLength.BITS_160)
h.update(b"ab")
copy = h.copy()
copy.update(b"c")
assert copy.hexdigest() == tiger2hash(b"abc", length=160).hexdigest()
```

| `length` (bits) | Enum                    | `digest_size` (bytes) |
| --------------- | ----------------------- | --------------------- |
| 128             | `DigestLength.BITS_128` | 16                    |
| 160             | `DigestLength.BITS_160` | 20                    |
| 192 (default)   | `DigestLength.BITS_192` | 24                    |

Shorter digests use the first 16 or 20 bytes of the corresponding 192-bit
digest.
