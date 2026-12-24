"""The engine: loaded data, and everything calculated from it."""

from __future__ import annotations

import os
import weakref
from collections.abc import Callable, Sequence
from ctypes import byref, c_double, c_int32, c_void_p
from types import TracebackType
from typing import NoReturn

from . import _native
from ._library import AstroEphError, as_bytes, call, check, found, library, many, maybe
from ._library import number, one, whole
from .options import (
    Elements,
    Place,
    RiseSetOptions,
    Sidereal,
    Target,
    place_native,
    star_native,
    target,
    zodiac,
)
from .time import Time
from .types import (
    ErrorCode,
    Appearance,
    Aspect,
    Body,
    CentralPoint,
    Constellation,
    Correction,
    Crescent,
    CrescentOdeh,
    CrescentSession,
    DeltaT,
    DistanceExtreme,
    EventTime,
    Frame,
    HeliacalEvent,
    Horizontal,
    Houses,
    HouseSpeeds,
    HouseSystem,
    Ingress,
    LatitudeEvent,
    LocalLunarEclipse,
    LocalOccultation,
    LocalSolarEclipse,
    LocalTransit,
    LunarEclipse,
    LunarEclipseView,
    MoonPhase,
    Occultation,
    Orbit,
    PathLimits,
    Position,
    RiseSetEvent,
    RiseSetKind,
    Season,
    ShadowRule,
    SolarEclipse,
    SolarEclipseView,
    Star,
    State,
    Station,
    Transit,
)


class _Owner:
    """Holds something the library has allocated."""

    _pointer: c_void_p | None
    _finalizer: weakref.finalize

    def __init__(self, pointer: c_void_p, close: Callable[[c_void_p], None]) -> None:
        self._pointer = pointer
        self._finalizer = weakref.finalize(self, close, pointer)
        # When Python ends, a daemon thread may still be calculating with it;
        # the system takes the memory back anyway.
        self._finalizer.atexit = False

    @property
    def _handle(self) -> c_void_p:
        if self._pointer is None:
            name = type(self).__name__
            raise AstroEphError(ErrorCode.NULL, f"this {name} is closed")
        return self._pointer

    def close(self) -> None:
        """Frees the memory now instead of when the object is collected. No other
        thread may be using it."""
        self._pointer = None
        self._finalizer()

    def __reduce__(self) -> NoReturn:
        raise TypeError(f"a {type(self).__name__} cannot be copied or pickled")


class SmallBody(_Owner):
    """An asteroid or comet followed along its orbit; from `Engine.small_body`."""

    def __init__(self, pointer: c_void_p) -> None:
        super().__init__(pointer, library.aeph_small_body_close)


class Engine(_Owner):
    """Loaded ephemeris data and everything calculated from it.

    Keep one and use it for everything. Several threads may use it at the same
    time, except while one of them adds data, changes Delta T or closes it.
    """

    def __init__(self, pointer: c_void_p) -> None:
        """Not for direct use: see `load_built_in` and the others."""
        super().__init__(pointer, library.aeph_close)

    def __enter__(self) -> Engine:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> None:
        self.close()

    # ---- Data

    @classmethod
    def load_built_in(cls) -> Engine:
        """The data inside this package."""
        out = c_void_p()
        check(library.aeph_load_built_in(byref(out)))
        return cls(out)

    @classmethod
    def load_file(cls, path: str | os.PathLike[str]) -> Engine:
        """A data file on disk: .aeph, or a NASA .bsp file."""
        out = c_void_p()
        check(library.aeph_load_file(os.fspath(path).encode(), byref(out)))
        return cls(out)

    @classmethod
    def load_bytes(cls, data: bytes) -> Engine:
        """A data file already in memory."""
        out = c_void_p()
        check(library.aeph_load_bytes(as_bytes(data), len(data), byref(out)))
        return cls(out)

    def add_file(self, path: str | os.PathLike[str]) -> None:
        """Adds another data file; where files overlap, the later one is used."""
        check(library.aeph_add_file(self._handle, os.fspath(path).encode()))

    def add_bytes(self, data: bytes) -> None:
        """As `add_file`, from memory."""
        check(library.aeph_add_bytes(self._handle, as_bytes(data), len(data)))

    def prepare(self, start: Time, end: Time) -> None:
        """Unpacks the data for the Sun, the Moon and the planets from `start` to `end`
        (up to 500 years) ahead of time. Without it the first query there takes some
        milliseconds longer. It returns when it is done: about half a second for a
        century. Other threads can use the engine meanwhile, so it can run beside them:

            threading.Thread(target=eph.prepare, args=(start, end)).start()

        All engines of the process with the built-in data share what is unpacked; an
        engine with a data file keeps its own.
        """
        check(library.aeph_prepare(self._handle, start._native(), end._native()))

    def coverage(self, body: int) -> tuple[Time, Time] | None:
        """First and last moment for which the data give a body and everything it is given
        relative to; None if there is none. Seen from the Earth it needs data from
        minutes to hours earlier, as light takes time."""
        start, end = _native.Time(), _native.Time()
        if not found(call(library.aeph_coverage, self._handle, body, start, end)):
            return None
        return Time._read(start), Time._read(end)

    def delta_t(self, time: Time) -> DeltaT:
        """Delta T (TT - UT1) and its uncertainty."""
        f = library.aeph_get_delta_t
        return one(_native.DeltaT, DeltaT, f, self._handle, time._native())

    def set_fixed_delta_t(self, seconds: float | None) -> None:
        """Uses the same Delta T at every time; None: the built-in one."""
        if seconds is None:
            check(library.aeph_reset_delta_t(self._handle))
        else:
            check(library.aeph_set_fixed_delta_t(self._handle, seconds))

    def set_tidal_acceleration(self, arcsec_per_century2: float) -> None:
        """Adjusts historical Delta T to another tidal acceleration of the Moon."""
        check(library.aeph_set_tidal_acceleration(self._handle, arcsec_per_century2))

    # ---- Positions

    def position(
        self,
        body: int,
        time: Time,
        *,
        place: Place | None = None,
        sidereal: Sidereal | None = None,
    ) -> Position:
        """Where a body is in the zodiac and how it moves, seen from the Earth's centre or
        from a place."""
        return one(
            _native.Position,
            Position,
            library.aeph_get_position,
            self._handle,
            body,
            time._native(),
            place_native(place),
            zodiac(sidereal),
        )

    def positions(
        self,
        bodies: Sequence[int],
        time: Time,
        *,
        place: Place | None = None,
        sidereal: Sidereal | None = None,
    ) -> list[Position]:
        """Several bodies at once, e.g. a whole chart: faster than one by one."""
        count = len(bodies)
        out = (_native.Position * count)()
        check(
            library.aeph_positions(
                self._handle,
                (c_int32 * count)(*map(whole, bodies)),
                count,
                time._native(),
                place_native(place),
                zodiac(sidereal),
                out,
            )
        )
        return [Position._read(n) for n in out]

    def observe(
        self,
        body: int,
        time: Time,
        *,
        from_: int | Place = Body.EARTH,
        correction: Correction = Correction.APPARENT,
        frame: Frame = Frame.TRUE_ECLIPTIC_OF_DATE,
    ) -> State:
        """Position and velocity in space, seen from another body or from a place."""
        at, t = self._handle, time._native()
        if isinstance(from_, Place):
            f, origin = library.aeph_observe_at, from_._native()
        else:
            f, origin = library.aeph_observe, from_
        return one(_native.State, State, f, at, body, origin, t, correction, frame)

    def heliocentric_longitude(
        self,
        body: int,
        time: Time,
        *,
        sidereal: Sidereal | None = None,
    ) -> float:
        """Longitude seen from the Sun, degrees."""
        return number(
            library.aeph_heliocentric_longitude,
            self._handle,
            body,
            time._native(),
            zodiac(sidereal),
        )

    def appearance(self, body: int, time: Time) -> Appearance:
        """Phase, brightness and size of the Moon or a planet."""
        return one(
            _native.Appearance,
            Appearance,
            library.aeph_get_appearance,
            self._handle,
            body,
            time._native(),
        )

    def constellation(
        self, body: int, time: Time, *, place: Place | None = None
    ) -> Constellation:
        """The constellation a body is in; a place matters only for the Moon."""
        return one(
            _native.Constellation,
            Constellation,
            library.aeph_get_constellation,
            self._handle,
            body,
            time._native(),
            place and place._native(),
        )

    def orbit(
        self,
        body: int,
        time: Time,
        *,
        frame: Frame = Frame.ECLIPTIC_J2000,
    ) -> Orbit:
        """The orbit of a body at this moment."""
        return one(
            _native.Orbit,
            Orbit,
            library.aeph_get_orbit,
            self._handle,
            body,
            time._native(),
            frame,
        )

    def altitude_azimuth(self, what: Target, place: Place, time: Time) -> Horizontal:
        """Altitude and azimuth of a body or star."""
        return one(
            _native.Horizontal,
            Horizontal,
            library.aeph_altitude_azimuth,
            self._handle,
            *target(what),
            place._native(),
            time._native(),
        )

    def star_position(
        self,
        star: Star,
        time: Time,
        *,
        place: Place | None = None,
        sidereal: Sidereal | None = None,
    ) -> Position:
        """Apparent place of a star."""
        return one(
            _native.Position,
            Position,
            library.aeph_star_position,
            self._handle,
            star_native(star),
            time._native(),
            place_native(place),
            zodiac(sidereal),
        )

    def small_body(self, elements: Elements, start: Time, end: Time) -> SmallBody:
        """Follows an asteroid or comet from its published orbit, for use between
        `start` and `end`."""
        out = c_void_p()
        check(
            library.aeph_small_body_open(
                self._handle,
                elements._native(),
                start._native(),
                end._native(),
                byref(out),
            )
        )
        return SmallBody(out)

    def small_body_position(
        self,
        body: SmallBody,
        time: Time,
        *,
        place: Place | None = None,
        sidereal: Sidereal | None = None,
    ) -> Position:
        """Apparent position of an asteroid or comet."""
        return one(
            _native.Position,
            Position,
            library.aeph_small_body_position,
            self._handle,
            body._handle,
            time._native(),
            place_native(place),
            zodiac(sidereal),
        )

    # ---- Houses and local time

    def houses(
        self,
        place: Place,
        time: Time,
        system: HouseSystem,
        *,
        sidereal: Sidereal | None = None,
    ) -> Houses:
        """House cusps and angles. Some systems do not exist near the poles."""
        return one(
            _native.Houses,
            Houses,
            library.aeph_get_houses,
            self._handle,
            place._native(),
            time._native(),
            system,
            zodiac(sidereal),
        )

    def house_speeds(
        self,
        place: Place,
        time: Time,
        system: HouseSystem,
        *,
        sidereal: Sidereal | None = None,
    ) -> HouseSpeeds:
        """How fast the cusps and angles move."""
        return one(
            _native.HouseSpeeds,
            HouseSpeeds,
            library.aeph_get_house_speeds,
            self._handle,
            place._native(),
            time._native(),
            system,
            zodiac(sidereal),
        )

    def house_position(
        self,
        body: int,
        place: Place,
        time: Time,
        system: HouseSystem,
    ) -> float:
        """House of a body from its true place in the sky: 4.5 is the middle of house 4."""
        return number(
            library.aeph_house_position,
            self._handle,
            body,
            place._native(),
            time._native(),
            system,
        )

    def gauquelin_sector(self, body: int, place: Place, time: Time) -> float:
        """Gauquelin sector of a body, from 1 to below 37."""
        return number(
            library.aeph_gauquelin_sector,
            self._handle,
            body,
            place._native(),
            time._native(),
        )

    def sidereal_time(self, time: Time, longitude_deg: float) -> float:
        """Local apparent sidereal time, degrees."""
        return number(
            library.aeph_sidereal_time,
            self._handle,
            time._native(),
            longitude_deg,
        )

    def equation_of_time(self, time: Time) -> float:
        """Sundial time minus mean solar time, seconds."""
        return number(library.aeph_equation_of_time, self._handle, time._native())

    # ---- Events

    def ingresses(
        self,
        body: int,
        start: Time,
        end: Time,
        *,
        division_deg: float = 30.0,
        sidereal: Sidereal | None = None,
    ) -> list[Ingress]:
        """Times when a body enters a new sign (or another equal division)."""
        return many(
            _native.Ingress,
            Ingress,
            library.aeph_ingresses,
            self._handle,
            body,
            division_deg,
            start._native(),
            end._native(),
            zodiac(sidereal),
        )

    def longitude_crossings(
        self,
        body: int,
        longitude_deg: float,
        start: Time,
        end: Time,
        *,
        sidereal: Sidereal | None = None,
    ) -> list[EventTime]:
        """Times when a body is at a longitude, e.g. returns to its birth place."""
        return many(
            _native.EventTime,
            EventTime,
            library.aeph_longitude_crossings,
            self._handle,
            body,
            longitude_deg,
            start._native(),
            end._native(),
            zodiac(sidereal),
        )

    def heliocentric_crossings(
        self,
        body: int,
        longitude_deg: float,
        start: Time,
        end: Time,
        *,
        sidereal: Sidereal | None = None,
    ) -> list[EventTime]:
        """The same for longitudes seen from the Sun."""
        return many(
            _native.EventTime,
            EventTime,
            library.aeph_heliocentric_crossings,
            self._handle,
            body,
            longitude_deg,
            start._native(),
            end._native(),
            zodiac(sidereal),
        )

    def aspects(
        self,
        first: int,
        second: int,
        angle_deg: float,
        start: Time,
        end: Time,
    ) -> list[EventTime]:
        """Times when `first` is exactly this angle ahead of `second`. For an aspect on
        either side, also search 360 minus the angle; for several bodies or angles
        `all_aspects` is much faster."""
        return many(
            _native.EventTime,
            EventTime,
            library.aeph_aspects,
            self._handle,
            first,
            second,
            angle_deg,
            start._native(),
            end._native(),
        )

    def all_aspects(
        self,
        bodies: Sequence[int],
        angles_deg: Sequence[float],
        start: Time,
        end: Time,
    ) -> list[Aspect]:
        """Every aspect between any two of `bodies`, in time order: when their longitudes
        are one of these angles (0 to 180) apart, whichever is ahead."""
        return many(
            _native.Aspect,
            Aspect,
            library.aeph_all_aspects,
            self._handle,
            (c_int32 * len(bodies))(*map(whole, bodies)),
            len(bodies),
            (c_double * len(angles_deg))(*angles_deg),
            len(angles_deg),
            start._native(),
            end._native(),
        )

    def moon_phases(self, start: Time, end: Time) -> list[MoonPhase]:
        """New, quarter and full Moons."""
        return many(
            _native.MoonPhase,
            MoonPhase,
            library.aeph_moon_phases,
            self._handle,
            start._native(),
            end._native(),
        )

    def seasons(self, start: Time, end: Time) -> list[Season]:
        """Equinoxes and solstices."""
        return many(
            _native.Season,
            Season,
            library.aeph_seasons,
            self._handle,
            start._native(),
            end._native(),
        )

    def stations(
        self,
        body: int,
        start: Time,
        end: Time,
        *,
        sidereal: Sidereal | None = None,
    ) -> list[Station]:
        """Times when a planet turns retrograde or direct."""
        return many(
            _native.Station,
            Station,
            library.aeph_stations,
            self._handle,
            body,
            start._native(),
            end._native(),
            zodiac(sidereal),
        )

    def closest_and_farthest(
        self,
        body: int,
        center: int,
        start: Time,
        end: Time,
    ) -> list[DistanceExtreme]:
        """Closest and farthest points, e.g. the Moon from the Earth."""
        return many(
            _native.DistanceExtreme,
            DistanceExtreme,
            library.aeph_closest_and_farthest,
            self._handle,
            body,
            center,
            start._native(),
            end._native(),
        )

    def node_crossings(self, body: int, start: Time, end: Time) -> list[LatitudeEvent]:
        """Times when a body crosses the ecliptic."""
        return many(
            _native.LatitudeEvent,
            LatitudeEvent,
            library.aeph_node_crossings,
            self._handle,
            body,
            start._native(),
            end._native(),
        )

    def latitude_extremes(
        self,
        body: int,
        start: Time,
        end: Time,
    ) -> list[LatitudeEvent]:
        """Greatest northern and southern latitudes of a body."""
        return many(
            _native.LatitudeEvent,
            LatitudeEvent,
            library.aeph_latitude_extremes,
            self._handle,
            body,
            start._native(),
            end._native(),
        )

    # ---- Rising and setting

    def next_rise_set(
        self,
        body: int,
        place: Place,
        after: Time,
        kind: RiseSetKind,
        *,
        options: RiseSetOptions = RiseSetOptions(),
    ) -> RiseSetEvent | None:
        """The next rising, setting or transit; None if there is none."""
        return maybe(
            _native.RiseSetEvent,
            RiseSetEvent,
            library.aeph_next_rise_set,
            self._handle,
            body,
            place._native(),
            after._native(),
            kind,
            options._native(),
        )

    def rise_set(
        self,
        what: Target,
        place: Place,
        start: Time,
        end: Time,
        *,
        options: RiseSetOptions = RiseSetOptions(),
    ) -> list[RiseSetEvent]:
        """All risings, settings and transits of a body or star in a period."""
        return many(
            _native.RiseSetEvent,
            RiseSetEvent,
            library.aeph_rise_set,
            self._handle,
            *target(what),
            place._native(),
            start._native(),
            end._native(),
            options._native(),
        )

    # ---- Eclipses, occultations and transits

    def solar_eclipses(self, start: Time, end: Time) -> list[SolarEclipse]:
        """Solar eclipses anywhere on Earth."""
        return many(
            _native.SolarEclipse,
            SolarEclipse,
            library.aeph_solar_eclipses,
            self._handle,
            start._native(),
            end._native(),
        )

    def solar_eclipses_at(
        self,
        place: Place,
        start: Time,
        end: Time,
    ) -> list[LocalSolarEclipse]:
        """Solar eclipses with their maximum at the place between `start` and `end`; the
        Sun may be below the horizon."""
        return many(
            _native.LocalSolarEclipse,
            LocalSolarEclipse,
            library.aeph_solar_eclipses_at,
            self._handle,
            place._native(),
            start._native(),
            end._native(),
        )

    def solar_eclipse_view(self, place: Place, time: Time) -> SolarEclipseView:
        """How much of the Sun is covered at a place and moment."""
        return one(
            _native.SolarEclipseView,
            SolarEclipseView,
            library.aeph_get_solar_eclipse_view,
            self._handle,
            place._native(),
            time._native(),
        )

    def solar_eclipse_center(self, time: Time) -> CentralPoint | None:
        """Where the middle of the Moon's shadow is; None if it misses the Earth."""
        return maybe(
            _native.CentralPoint,
            CentralPoint,
            library.aeph_solar_eclipse_center,
            self._handle,
            time._native(),
        )

    def solar_eclipse_limits(self, time: Time) -> PathLimits | None:
        """The edges of the path of totality (or of the annular eclipse); None outside."""
        return maybe(
            _native.PathLimits,
            PathLimits,
            library.aeph_solar_eclipse_limits,
            self._handle,
            time._native(),
        )

    def lunar_eclipses(
        self,
        start: Time,
        end: Time,
        *,
        shadow: ShadowRule = ShadowRule.DANJON,
    ) -> list[LunarEclipse]:
        """Lunar eclipses."""
        return many(
            _native.LunarEclipse,
            LunarEclipse,
            library.aeph_lunar_eclipses,
            self._handle,
            start._native(),
            end._native(),
            shadow,
        )

    def lunar_eclipses_at(
        self,
        place: Place,
        start: Time,
        end: Time,
        *,
        shadow: ShadowRule = ShadowRule.DANJON,
    ) -> list[LocalLunarEclipse]:
        """Lunar eclipses with what a place sees; check its visibility."""
        return many(
            _native.LocalLunarEclipse,
            LocalLunarEclipse,
            library.aeph_lunar_eclipses_at,
            self._handle,
            place._native(),
            start._native(),
            end._native(),
            shadow,
        )

    def lunar_eclipse_view(
        self,
        time: Time,
        *,
        shadow: ShadowRule = ShadowRule.DANJON,
    ) -> LunarEclipseView:
        """How deep the Moon is in the Earth's shadow at a moment."""
        return one(
            _native.LunarEclipseView,
            LunarEclipseView,
            library.aeph_get_lunar_eclipse_view,
            self._handle,
            time._native(),
            shadow,
        )

    def occultations(self, what: Target, start: Time, end: Time) -> list[Occultation]:
        """Times when the Moon covers a planet or star somewhere on Earth."""
        return many(
            _native.Occultation,
            Occultation,
            library.aeph_occultations,
            self._handle,
            *target(what),
            start._native(),
            end._native(),
        )

    def occultations_at(
        self,
        what: Target,
        place: Place,
        start: Time,
        end: Time,
    ) -> list[LocalOccultation]:
        """Times when the Moon covers a planet or star at a place."""
        return many(
            _native.LocalOccultation,
            LocalOccultation,
            library.aeph_occultations_at,
            self._handle,
            *target(what),
            place._native(),
            start._native(),
            end._native(),
        )

    def transits(self, planet: int, start: Time, end: Time) -> list[Transit]:
        """Transits of Mercury or Venus across the Sun, seen from the Earth's centre."""
        return many(
            _native.Transit,
            Transit,
            library.aeph_transits,
            self._handle,
            planet,
            start._native(),
            end._native(),
        )

    def transits_at(
        self, planet: int, place: Place, start: Time, end: Time
    ) -> list[LocalTransit]:
        """Transits of Mercury or Venus across the Sun, seen from a place."""
        return many(
            _native.LocalTransit,
            LocalTransit,
            library.aeph_transits_at,
            self._handle,
            planet,
            place._native(),
            start._native(),
            end._native(),
        )

    # ---- First and last visibility

    def heliacal_events(
        self,
        what: Target,
        place: Place,
        start: Time,
        end: Time,
        *,
        arcus_visionis_deg: float = 0.0,
    ) -> list[HeliacalEvent]:
        """First and last visibility of a planet or star. The arcus visionis is how far
        below the horizon the Sun must be; Mercury to Saturn have a default."""
        return many(
            _native.HeliacalEvent,
            HeliacalEvent,
            library.aeph_heliacal_events,
            self._handle,
            *target(what),
            place._native(),
            start._native(),
            end._native(),
            arcus_visionis_deg,
        )

    def crescent(
        self,
        place: Place,
        start: Time,
        *,
        session: CrescentSession = CrescentSession.EVENING,
    ) -> Crescent | None:
        """Can the thin Moon be seen at the next sunset? Yallop's method."""
        return maybe(
            _native.Crescent,
            Crescent,
            library.aeph_get_crescent,
            self._handle,
            place._native(),
            start._native(),
            session,
        )

    def crescent_odeh(
        self,
        place: Place,
        start: Time,
        *,
        session: CrescentSession = CrescentSession.EVENING,
    ) -> CrescentOdeh | None:
        """The same by Odeh's method."""
        return maybe(
            _native.CrescentOdeh,
            CrescentOdeh,
            library.aeph_get_crescent_odeh,
            self._handle,
            place._native(),
            start._native(),
            session,
        )
