# TigerHash

[![PyPI version](https://img.shields.io/pypi/v/tigerhash)](https://pypi.org/project/tigerhash/)
[![Supported Python versions](https://img.shields.io/pypi/pyversions/tigerhash)](https://pypi.org/project/tigerhash/#classifiers)
[![CI status](https://github.com/Kumokage/TigerHash/actions/workflows/test.yml/badge.svg?branch=master)](https://github.com/Kumokage/TigerHash/actions/workflows/test.yml?query=branch%3Amaster)
[![Total downloads](https://static.pepy.tech/badge/tigerhash)](https://pepy.tech/projects/tigerhash)
[![License](https://img.shields.io/github/license/Kumokage/TigerHash)](https://github.com/Kumokage/TigerHash/blob/master/LICENSE)

Implementation of tiger hash in C++ with Python API.
The basic API matches that of Python's standard [`hashlib`](https://docs.python.org/3/library/hashlib.html) module.

## Creators

The algorithm was created by [Ross Anderson and Eli Biham](https://www.cl.cam.ac.uk/~rja14/Papers/tiger.pdf).
It was designed to be a fast, secure hash function which was created for being faster then RIPE-MD, MD5, SHA, SHA1 and Snefru-8 on 64-bit processors.

## Installation

```
pip install tigerhash
```
