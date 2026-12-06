# cython: language_level=3
"""Tiger/192 hash with a hashlib-style interface."""

from cpython.buffer cimport Py_buffer, PyBUF_SIMPLE, PyObject_GetBuffer, PyBuffer_Release
from libc.stddef cimport size_t
from libcpp.string cimport string

__all__ = ["tigerhash"]


cdef extern from "cppcode/tigerhash.h" namespace "tiger":
    cdef cppclass Context:
        Context()
        void update(const unsigned char* data, size_t length)
        string digest() except +


cdef class tigerhash:
    """Compute Tiger/192 over bytes-like data."""

    cdef Context _context
    block_size = 64
    digest_size = 24
    name = "tigerhash"

    def __init__(self, data=b''):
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
        """Return the current digest as 24 bytes without finalizing the object."""
        return self._context.digest()

    def hexdigest(self):
        """Return the current digest as a lowercase hexadecimal string."""
        return self.digest().hex()

    def copy(self):
        """Return an independent copy of the running hash."""
        cdef tigerhash clone = tigerhash.__new__(tigerhash)
        clone._context = self._context
        return clone
