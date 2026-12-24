"""Finds the compiled library and calls it."""

from __future__ import annotations

import sys
from collections.abc import Callable
from ctypes import CDLL, POINTER, ArgumentError, byref, c_char_p, c_double, c_int32
from ctypes import c_size_t, c_uint8, cast, create_string_buffer
from operator import index
from pathlib import Path
from threading import local
from typing import Any, TypeVar

from . import _native

T = TypeVar("T")

_FILES = {"win32": "astroeph.dll", "darwin": "libastroeph.dylib"}
_INVALID_DATE = 2
_NOT_FOUND = 100
_BAD_CODE = 103
_TEXT_SIZE = 512


class AstroEphError(Exception):
    """Every error of this package."""

    def __init__(self, code: int, message: str) -> None:
        super().__init__(code, message)
        self.code = code
        """One of ErrorCode."""
        self.message = message
        """What went wrong, in English."""

    def __str__(self) -> str:
        return self.message


def whole(value: Any, error: int = _BAD_CODE) -> int:
    """`value`, if it is a whole number that the library can take."""
    try:
        number = index(value)
    except TypeError:
        raise AstroEphError(error, f"{value!r} is not a whole number") from None
    if not -0x80000000 <= number <= 0x7FFFFFFF:
        raise AstroEphError(error, f"{value} is too large")
    return number


# ctypes turns every exception about an argument into its own ArgumentError;
# `call` takes the real one from here.
_refused = local()


class _Whole:
    """The type of an argument, as ctypes wants it."""

    error = _BAD_CODE

    @classmethod
    def from_param(cls, value: Any) -> c_int32:
        try:
            return c_int32(whole(value, cls.error))
        except AstroEphError as error:
            _refused.error = error
            raise


class _DatePart(_Whole):
    error = _INVALID_DATE


def load(path: Path) -> Any:
    """The compiled library, if it belongs to these Python files."""
    library = CDLL(str(path))
    try:
        interface = library.aeph_interface()
    except AttributeError:  # A build from before this function.
        interface = None
    if interface != _native.INTERFACE:
        raise ImportError(
            f"{path} does not belong to this version of the package (interface "
            f"{interface} instead of {_native.INTERFACE}): build it again with "
            "tools/build.sh, or install the package again"
        )
    _native.declare(library, _Whole, _DatePart)
    return library


library = load(Path(__file__).with_name(_FILES.get(sys.platform, "libastroeph.so")))


def call(function: Callable[..., int], *args: Any) -> int:
    """Calls a function that takes whole numbers."""
    try:
        return function(*args)
    except ArgumentError:
        error = _refused.__dict__.pop("error", None)
        if error is None:
            raise
    raise error


def check(status: int) -> None:
    """Raises unless `status` is 0."""
    if status != 0:
        buffer = create_string_buffer(_TEXT_SIZE)
        library.aeph_last_error(buffer, _TEXT_SIZE)
        raise AstroEphError(status, buffer.value.decode())


def found(status: int) -> bool:
    """As `check`, but False if nothing was found."""
    if status == _NOT_FOUND:
        return False
    check(status)
    return True


def one(native: Any, kind: type[T], function: Callable[..., int], *args: Any) -> T:
    """The structure a function writes."""
    out = native()
    check(call(function, *args, out))
    result: T = kind._read(out)  # type: ignore[attr-defined]
    return result


def maybe(native: Any, kind: type[T], function: Callable[..., int], *args: Any) -> T | None:
    """As `one`, or None if nothing was found."""
    out = native()
    if not found(call(function, *args, out)):
        return None
    result: T = kind._read(out)  # type: ignore[attr-defined]
    return result


def many(native: Any, kind: type[T], function: Callable[..., int], *args: Any) -> list[T]:
    """The list a function returns, read and released."""
    out, count = POINTER(native)(), c_size_t()
    check(call(function, *args, byref(out), byref(count)))
    try:
        return [kind._read(out[i]) for i in range(count.value)]  # type: ignore[attr-defined]
    finally:
        library.aeph_free(out)


def number(function: Callable[..., int], *args: Any) -> float:
    """The number a function writes."""
    out = c_double()
    check(call(function, *args, byref(out)))
    return out.value


def text(function: Callable[..., int], *args: Any) -> str:
    """The text a function writes."""
    buffer = create_string_buffer(_TEXT_SIZE)
    check(call(function, *args, buffer, _TEXT_SIZE))
    return buffer.value.decode()


def as_bytes(data: bytes) -> Any:
    """For passing bytes without copying them."""
    return cast(c_char_p(data), POINTER(c_uint8))
