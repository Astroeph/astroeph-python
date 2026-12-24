"""Things that need no data."""

from __future__ import annotations

from collections.abc import Callable
from ctypes import byref, c_int32

from . import _native
from ._library import check, library, maybe, number, one, text
from .options import Sidereal, zodiac
from .time import Time
from .types import (
    Ayanamsha,
    AyanamshaValue,
    Constellation,
    Houses,
    HouseSystem,
    NamedStar,
)


def ayanamsha(sidereal: Sidereal, time: Time) -> AyanamshaValue:
    """An ayanamsha at a moment."""
    f = library.aeph_get_ayanamsha
    native = zodiac(sidereal)
    return one(_native.AyanamshaValue, AyanamshaValue, f, native, time._native())


def house_of(houses: Houses, longitude_deg: float) -> float:
    """The house a longitude is in: 4.5 is the middle of house 4."""
    n = _native.Houses()
    n.cusps_deg[:] = houses.cusps_deg
    n.ascendant_deg = houses.ascendant_deg
    n.mc_deg = houses.mc_deg
    n.armc_deg = houses.armc_deg
    n.vertex_deg = houses.vertex_deg
    n.east_point_deg = houses.east_point_deg
    n.obliquity_deg = houses.obliquity_deg
    return number(library.aeph_house_of, n, longitude_deg)


def find_star(name: str) -> NamedStar | None:
    """A built-in star by name, "alpha Vir", "61 Cyg" or "HD 116658"; None if unknown."""
    return maybe(_native.NamedStar, NamedStar, library.aeph_find_star, name.encode())


def find_constellation(right_ascension_deg: float, declination_deg: float) -> Constellation:
    """The constellation at a right ascension and declination of J2000 (ICRS)."""
    f = library.aeph_find_constellation
    return one(
        _native.Constellation, Constellation, f, right_ascension_deg, declination_deg
    )


def named_stars() -> list[NamedStar]:
    """All built-in stars."""
    f = library.aeph_star_at
    count = library.aeph_star_count()
    return [one(_native.NamedStar, NamedStar, f, i) for i in range(count)]


def body_name(body: int) -> str:
    """English name."""
    return text(library.aeph_body_name, body)


def house_system_name(system: int) -> str:
    """English name."""
    return text(library.aeph_house_system_name, system)


def ayanamsha_name(ayanamsha: int) -> str:
    """English name."""
    return text(library.aeph_ayanamsha_name, ayanamsha)


def _code(function: Callable[..., int], name: str) -> int:
    out = c_int32()
    check(function(name.encode(), byref(out)))
    return out.value


def body_from_name(name: str) -> int:
    """The number of the body with this English name."""
    return _code(library.aeph_body_from_name, name)


def house_system_from_name(name: str) -> HouseSystem:
    """The house system with this English name."""
    return HouseSystem(_code(library.aeph_house_system_from_name, name))


def ayanamsha_from_name(name: str) -> Ayanamsha:
    """The ayanamsha with this English name."""
    return Ayanamsha(_code(library.aeph_ayanamsha_from_name, name))


def library_version() -> str:
    """Version of the calculation library."""
    return text(library.aeph_version)
