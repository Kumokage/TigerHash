# cython: language_level=3
"""Tiger and Tiger2 hashes with a hashlib-style interface."""

from enum import IntEnum

from cpython.buffer cimport Py_buffer, PyBUF_SIMPLE, PyObject_GetBuffer, PyBuffer_Release
from libc.stddef cimport size_t
from libcpp.string cimport string

__all__ = ["tigerhash", "tiger2hash", "DigestLength"]


class DigestLength(IntEnum):
    """Supported digest lengths in bits."""
    BITS_128 = 128
    BITS_160 = 160
    BITS_192 = 192


cdef extern from "cppcode/tigerhash.h" namespace "tiger":
    cdef enum class Variant:
        Tiger
        Tiger2

    cdef cppclass Context:
        Context()
        void update(const unsigned char* data, size_t length)
        string digest(Variant variant) except +


cdef class _TigerBase:
    cdef Context _context
    cdef Variant _variant
    cdef readonly object length
    cdef readonly size_t digest_size
    block_size = 64

    def __init__(self, data=b'', *, length=DigestLength.BITS_192):
        if not isinstance(length, int) or isinstance(length, bool):
            raise TypeError("length must be an integer or DigestLength")
        self.length = length if isinstance(length, DigestLength) else DigestLength(length)
        self.digest_size = self.length.value // 8
        self._context = Context()
        self.update(data)

    def update(self, data):
        """Append a contiguous bytes-like object to the message."""
        cdef Py_buffer view
        PyObject_GetBuffer(data, &view, PyBUF_SIMPLE)
        try:
            self._context.update(<const unsigned char*>view.buf, view.len)
        finally:
            PyBuffer_Release(&view)

    def digest(self):
        """Return the requested prefix of the digest without finalizing the object."""
        cdef bytes result = self._context.digest(self._variant)
        return result[:self.digest_size]

    def hexdigest(self):
        """Return the current digest as a lowercase hexadecimal string."""
        return self.digest().hex()

    def copy(self):
        """Return an independent copy of the running hash."""
        cdef _TigerBase clone = type(self).__new__(type(self))
        clone._context = self._context
        clone.length = self.length
        clone.digest_size = self.digest_size
        return clone


cdef class tigerhash(_TigerBase):
    """Compute Tiger over bytes-like data (default: 192 bits)."""
    name = "tigerhash"

    def __cinit__(self):
        self._variant = Variant.Tiger


cdef class tiger2hash(_TigerBase):
    """Compute Tiger2 over bytes-like data (default: 192 bits)."""
    name = "tiger2hash"

    def __cinit__(self):
        self._variant = Variant.Tiger2
