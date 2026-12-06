import sys

from Cython.Build import cythonize
from setuptools import Extension, setup

extension = Extension(
    "tigerhash",
    ["tigerhash/tigerhash.pyx"],
    language="c++",
    depends=["tigerhash/cppcode/tigerhash.h", "tigerhash/cppcode/sboxes.h"],
    extra_compile_args=["/std:c++17"] if sys.platform == "win32" else ["-std=c++17"],
)
setup(ext_modules=cythonize([extension]))
