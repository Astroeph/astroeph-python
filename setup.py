"""The package holds a compiled library for one system, but works with every
Python 3: this gives the wheel the right name, and makes sure that the library
is in it."""

import os
import platform
import sys
from pathlib import Path

from setuptools import Distribution, setup
from setuptools.command.bdist_wheel import bdist_wheel
from setuptools.command.build_py import build_py

LIBRARIES = {"win32": "astroeph.dll", "darwin": "libastroeph.dylib"}
LIBRARY = LIBRARIES.get(sys.platform, "libastroeph.so")


class Compiled(Distribution):
    def has_ext_modules(self):
        return True


class BuildPython(build_py):
    def run(self):
        folder = Path(__file__).resolve().parent / "src" / "astroeph"
        found = [f.name for f in folder.iterdir() if f.suffix in (".so", ".dylib", ".dll")]
        if found != [LIBRARY]:
            raise SystemExit(
                f"src/astroeph must contain {LIBRARY} and no other library, but has "
                f"{', '.join(found) or 'none'}. Build it with tools/build.sh (needs Rust and "
                "the astroeph and astroeph-c repositories), or install a wheel."
            )
        super().run()


def wheel_platform(system):
    """For which systems the library was compiled; `system` is what this Python
    was compiled for, which on a Mac may be both kinds of processor."""
    # Set when building for release, e.g. manylinux_2_28_x86_64.
    if "WHEEL_PLATFORM" in os.environ:
        return os.environ["WHEEL_PLATFORM"]
    if sys.platform == "darwin":
        # The oldest systems that tools/build.sh compiles for.
        arm = platform.machine() == "arm64"
        system = "macosx_11_0_arm64" if arm else "macosx_10_12_x86_64"
    return system


class Wheel(bdist_wheel):
    def get_tag(self):
        return "py3", "none", wheel_platform(super().get_tag()[2])


setup(distclass=Compiled, cmdclass={"build_py": BuildPython, "bdist_wheel": Wheel})
