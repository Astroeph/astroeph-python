"""Moments."""

from __future__ import annotations

from ctypes import byref, c_double
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Any

from . import _native
from ._library import call, check, library, one

if TYPE_CHECKING:
    from .types import CivilTime

# TimeScale.UT1 and Calendar.STANDARD; types.py needs this file first.
_UT1 = 2
_STANDARD = 0


@dataclass(frozen=True, slots=True)
class Time:
    """A moment. It never changes; methods return new ones."""

    jd1: float
    """Julian date of a midnight, Terrestrial Time."""
    jd2: float = 0.0
    """Fraction of the day to add, Terrestrial Time."""

    @classmethod
    def _read(cls, n: Any) -> Time:
        return cls(n.jd1, n.jd2)

    def _native(self) -> Any:
        return _native.Time(self.jd1, self.jd2)

    @classmethod
    def utc(
        cls,
        year: int,
        month: int = 1,
        day: int = 1,
        hour: int = 0,
        minute: int = 0,
        second: float = 0.0,
    ) -> Time:
        """From a UTC date and time (Gregorian calendar, from 1961)."""
        f = library.aeph_time_from_utc
        return one(_native.Time, cls, f, year, month, day, hour, minute, second)

    @classmethod
    def local(
        cls,
        year: int,
        month: int,
        day: int,
        hour: int,
        minute: int,
        second: float = 0.0,
        *,
        utc_offset_hours: float,
    ) -> Time:
        """From a date (Gregorian calendar) and a local clock that is
        `utc_offset_hours` ahead of UTC: 5.75 for Nepal, -5 for New York in winter.
        Daylight saving time must be in the offset. Works for any year, so use it for
        birth times; but dates before 15 October 1582 are usually written in the
        Julian calendar: use `calendar` for them."""
        f = library.aeph_time_from_local
        date = (year, month, day, hour, minute, second)
        return one(_native.Time, cls, f, *date, utc_offset_hours)

    @classmethod
    def calendar(
        cls,
        year: int,
        month: int = 1,
        day: int = 1,
        hour: int = 0,
        minute: int = 0,
        second: float = 0.0,
        *,
        scale: int = _UT1,
        calendar: int = _STANDARD,
    ) -> Time:
        """From a date in another `TimeScale` or `Calendar`, e.g. long ago."""
        f = library.aeph_time_from_calendar
        date = (year, month, day, hour, minute, second)
        return one(_native.Time, cls, f, scale, *date, calendar)

    @classmethod
    def julian_date(cls, jd: float, fraction: float = 0.0, *, scale: int = _UT1) -> Time:
        """From a Julian date; `fraction` is added, for full precision."""
        return one(_native.Time, cls, library.aeph_time_from_jd, scale, jd, fraction)

    @classmethod
    def from_datetime(cls, date: datetime) -> Time:
        """From a Python datetime, which must have a time zone (e.g. ZoneInfo)."""
        if date.utcoffset() is None:
            raise ValueError("the datetime has no time zone")
        d = date.astimezone(timezone.utc)
        second = d.second + d.microsecond / 1e6
        return cls.local(
            d.year, d.month, d.day, d.hour, d.minute, second, utc_offset_hours=0.0
        )

    @classmethod
    def now(cls) -> Time:
        """Now, from the system clock."""
        return cls.from_datetime(datetime.now(timezone.utc))

    def to_utc(self) -> CivilTime:
        """The UTC date and time (Gregorian calendar, from 1961)."""
        from .types import CivilTime

        return one(_native.DateTime, CivilTime, library.aeph_time_to_utc, self._native())

    def to_local(self, utc_offset_hours: float) -> CivilTime:
        """The date (Gregorian calendar, in every year) and time on a clock
        `utc_offset_hours` ahead of UTC."""
        from .types import CivilTime

        f = library.aeph_time_to_local
        return one(_native.DateTime, CivilTime, f, self._native(), utc_offset_hours)

    def to_calendar(self, *, scale: int = _UT1, calendar: int = _STANDARD) -> CivilTime:
        """The date in another `TimeScale` or `Calendar`: the reverse of `calendar`."""
        from .types import CivilTime

        f = library.aeph_time_to_calendar
        return one(_native.DateTime, CivilTime, f, self._native(), scale, calendar)

    def to_datetime(self) -> datetime:
        """As a Python datetime in UTC, to the microsecond (years 1 to 9999)."""
        d = self.to_local(0.0)
        minute = datetime(d.year, d.month, d.day, d.hour, d.minute, tzinfo=timezone.utc)
        return minute + timedelta(microseconds=round(d.second * 1e6))

    def to_julian_date(self, scale: int = _UT1) -> float:
        """Julian date in a `TimeScale`."""
        a, b = c_double(), c_double()
        f = library.aeph_time_to_jd
        check(call(f, self._native(), scale, byref(a), byref(b)))
        return a.value + b.value

    def add_seconds(self, seconds: float) -> Time:
        f = library.aeph_time_add_seconds
        return one(_native.Time, Time, f, self._native(), seconds)

    def add_days(self, days: float) -> Time:
        return self.add_seconds(days * 86400.0)

    def days_since(self, other: Time) -> float:
        """Days from `other` to this moment."""
        return (self.jd1 - other.jd1) + (self.jd2 - other.jd2)
