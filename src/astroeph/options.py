"""What the caller passes to the engine."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, TypeAlias

from . import _native
from ._library import whole
from .types import Ayanamsha, Limb, Refraction, Star, Twilight


@dataclass(frozen=True, slots=True)
class Place:
    """A place on the Earth."""

    latitude_deg: float
    """Degrees, north positive."""
    longitude_deg: float
    """Degrees, east positive."""
    height_m: float = 0.0
    """Metres above sea level."""

    def _native(self) -> Any:
        return _native.Place(self.latitude_deg, self.longitude_deg, self.height_m)


@dataclass(frozen=True, slots=True)
class CustomAyanamsha:
    """An ayanamsha of your own; use one of the class methods."""

    _kind: int
    _epoch: float
    _value: float
    _star: Star | None = None

    @classmethod
    def from_value(cls, *, epoch_jd: float, value_deg: float) -> CustomAyanamsha:
        """A mean value at a Julian date (TT), moved by precession."""
        return cls(-1, epoch_jd, value_deg)

    @classmethod
    def linear(cls, *, zero_year: float, arcsec_per_year: float) -> CustomAyanamsha:
        """(year - zero_year) times a yearly rate."""
        return cls(-2, zero_year, arcsec_per_year)

    @classmethod
    def star(cls, star: Star, longitude_deg: float) -> CustomAyanamsha:
        """A star fixed at a sidereal longitude."""
        return cls(-3, 0.0, longitude_deg, star)

    @classmethod
    def polar_star(cls, star: Star, longitude_deg: float) -> CustomAyanamsha:
        """A star fixed at a polar longitude (dhruvaka)."""
        return cls(-4, 0.0, longitude_deg, star)


Sidereal: TypeAlias = Ayanamsha | CustomAyanamsha
"""What sidereal longitudes are measured with."""

Target: TypeAlias = int | Star
"""A body by number, or any star by its catalogue data."""


@dataclass(frozen=True, slots=True)
class RiseSetOptions:
    """How rising and setting are defined."""

    refraction: Refraction = Refraction.STANDARD
    limb: Limb = Limb.UPPER
    """Edge of the disc."""
    horizon_altitude_deg: float = 0.0
    """Apparent altitude of the horizon, degrees."""
    pressure_hpa: float = 1010.0
    """For Refraction.BENNETT."""
    temperature_c: float = 10.0
    """For Refraction.BENNETT."""

    @classmethod
    def twilight(cls, twilight: Twilight) -> RiseSetOptions:
        """The Sun's "rise" and "set" are the begin of morning twilight and the
        end of evening twilight."""
        return cls(Refraction.NONE, Limb.CENTER, -6.0 * (twilight + 1))

    def _native(self) -> Any:
        return _native.RiseSetOptions(
            refraction=whole(self.refraction),
            limb=whole(self.limb),
            horizon_altitude_deg=self.horizon_altitude_deg,
            pressure_hpa=self.pressure_hpa,
            temperature_c=self.temperature_c,
        )


@dataclass(frozen=True, slots=True, kw_only=True)
class Elements:
    """Orbit of an asteroid or comet (ecliptic and equinox of J2000)."""

    epoch_jd: float
    """Epoch, Julian date (TDB)."""
    perihelion_distance_au: float
    """Semi-major axis times (1 - eccentricity), AU."""
    eccentricity: float
    inclination_deg: float
    node_deg: float
    """Longitude of the ascending node, degrees."""
    arg_perihelion_deg: float
    """Argument of the perihelion, degrees."""
    perihelion_time_jd: float
    """Perihelion passage, Julian date (TDB)."""

    def _native(self) -> Any:
        return _native.Elements(
            epoch_jd=self.epoch_jd,
            q_au=self.perihelion_distance_au,
            eccentricity=self.eccentricity,
            i_deg=self.inclination_deg,
            node_deg=self.node_deg,
            peri_deg=self.arg_perihelion_deg,
            tp_jd=self.perihelion_time_jd,
        )


def place_native(place: Place | None) -> Any:
    return None if place is None else place._native()


def star_native(star: Star) -> Any:
    return _native.Star(
        ra_deg=star.ra_deg,
        dec_deg=star.dec_deg,
        epoch_jd=star.epoch_jd,
        pm_ra_mas_yr=star.pm_ra_mas_yr,
        pm_dec_mas_yr=star.pm_dec_mas_yr,
        parallax_mas=star.parallax_mas,
        radial_velocity_km_s=star.radial_velocity_km_s,
    )


def target(what: Target) -> tuple[int, Any]:
    return (0, star_native(what)) if isinstance(what, Star) else (what, None)


def zodiac(sidereal: Sidereal | None) -> Any:
    """None is the tropical zodiac."""
    if sidereal is None:
        return None
    if not isinstance(sidereal, CustomAyanamsha):
        return _native.Zodiac(kind=whole(sidereal))
    z = _native.Zodiac(
        kind=sidereal._kind, epoch=sidereal._epoch, value=sidereal._value
    )
    if sidereal._star is not None:
        z.star = star_native(sidereal._star)
    return z
