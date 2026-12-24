# Written by tools/generate.py of astroeph-c: do not edit.

from __future__ import annotations

from dataclasses import dataclass
from enum import IntEnum
from typing import Any

from .time import Time


class ErrorCode(IntEnum):
    """Kinds of error, as in AstroEphError.code."""

    NOT_FINITE = 1
    """An argument was NaN or infinite."""
    INVALID_DATE = 2
    """The date or time of day does not exist."""
    UTC_RANGE = 3
    """UTC is only defined from 1961; before that use UT1."""
    INVALID_FILE = 4
    """The data file is damaged or of another kind."""
    UNSUPPORTED = 5
    """The NASA file uses a segment type that cannot be read."""
    NO_COVERAGE = 6
    """No loaded data covers this body at this time."""
    NO_CONVERGENCE = 7
    """The calculation did not converge (damaged data)."""
    IO = 8
    """The file could not be read."""
    OUT_OF_RANGE = 9
    """An argument is outside its valid range."""
    UNKNOWN_NAME = 10
    """No body, house system or ayanamsha has this name."""
    NOT_FOUND = 100
    """Nothing matches: no such event in the period, no such star."""
    NULL = 101
    """A required pointer was null."""
    UTF8 = 102
    """A text was not valid UTF-8."""
    BAD_CODE = 103
    """A number does not name a body, system, ayanamsha or option."""
    MEMORY = 104
    """Out of memory."""
    PANIC = 105
    """An error inside the library; please report it."""


class Body(IntEnum):
    """Any other NAIF ID in a loaded data file may be given as a number."""

    SUN = 10
    """The Sun."""
    MOON = 301
    """The Moon."""
    MERCURY = 199
    """Mercury."""
    VENUS = 299
    """Venus."""
    EARTH = 399
    """Earth."""
    MARS = 499
    """Mars."""
    JUPITER = 599
    """Jupiter: its centre. 5 is the barycenter of Jupiter and its moons."""
    SATURN = 699
    """Saturn: its centre. 6 is the barycenter of Saturn and its moons."""
    URANUS = 799
    """Uranus."""
    NEPTUNE = 899
    """Neptune."""
    PLUTO = 999
    """Pluto: its centre. 9 is the barycenter of Pluto and its moons."""
    EARTH_MOON_BARYCENTER = 3
    """Earth–Moon barycenter."""
    SOLAR_SYSTEM_BARYCENTER = 0
    """Solar System barycenter, the origin of the ephemeris."""
    CHIRON = 20002060
    """Chiron."""
    CERES = 20000001
    """Ceres."""
    PALLAS = 20000002
    """Pallas."""
    JUNO = 20000003
    """Juno."""
    VESTA = 20000004
    """Vesta."""
    PHOLUS = 20005145
    """Pholus."""
    ERIS = 20136199
    """Eris."""
    SEDNA = 20090377
    """Sedna."""
    HAUMEA = 20136108
    """Haumea."""
    MAKEMAKE = 20136472
    """Makemake."""
    QUAOAR = 20050000
    """Quaoar."""
    ORCUS = 20090482
    """Orcus."""
    NESSUS = 20007066
    """Nessus."""
    CHARIKLO = 20010199
    """Chariklo."""
    EROS = 20000433
    """Eros."""
    PSYCHE = 20000016
    """Psyche."""
    HYGIEA = 20000010
    """Hygiea."""
    ASTRAEA = 20000005
    """Astraea."""
    ASTEROID_LILITH = 20001181
    """The asteroid Lilith (1181); not the Moon's apogee of the same name."""
    TRUE_NODE = 2000000001
    """The Moon's true (osculating) ascending node: Rahu."""
    MEAN_NODE = 2000000002
    """The Moon's mean ascending node: mean Rahu."""
    LILITH = 2000000003
    """The Moon's mean apogee: Lilith, the Black Moon."""
    TRUE_LILITH = 2000000004
    """The Moon's osculating apogee ("true" Lilith), which swings up to 30° around the
    mean one."""
    INTERPOLATED_LILITH = 2000000005
    """The Moon's apogee interpolated between its actual passages, up to about 5° from
    the mean one ("interpolated" or "natural" Lilith). Needs data for about six and a
    half months on each side."""
    CUPIDO = 2000000006
    """Hypothetical: Cupido (Hamburg School)."""
    HADES = 2000000007
    """Hypothetical: Hades (Hamburg School)."""
    ZEUS = 2000000008
    """Hypothetical: Zeus (Hamburg School)."""
    KRONOS = 2000000009
    """Hypothetical: Kronos (Hamburg School)."""
    APOLLON = 2000000010
    """Hypothetical: Apollon (Hamburg School)."""
    ADMETOS = 2000000011
    """Hypothetical: Admetos (Hamburg School)."""
    VULKANUS = 2000000012
    """Hypothetical: Vulkanus (Hamburg School)."""
    POSEIDON = 2000000013
    """Hypothetical: Poseidon (Hamburg School)."""
    TRANSPLUTO = 2000000014
    """Hypothetical: Transpluto (Sevin 1946)."""


class HouseSystem(IntEnum):
    WHOLE_SIGN = 1
    """Whole-sign houses."""
    EQUAL = 2
    """Equal houses from the Ascendant."""
    EQUAL_MC = 3
    """Equal houses from the MC."""
    VEHLOW = 4
    """Equal houses with the Ascendant in the middle of house 1."""
    PORPHYRY = 5
    """Porphyry (trisected quadrants)."""
    SRIPATI = 6
    """Sripati (midpoints of Porphyry cusps)."""
    PLACIDUS = 7
    """Placidus (time-trisected semi-arcs of each degree)."""
    KOCH = 8
    """Koch (birthplace system)."""
    REGIOMONTANUS = 9
    """Regiomontanus (equator divided)."""
    CAMPANUS = 10
    """Campanus (prime vertical divided)."""
    ALCABITIUS = 11
    """Alcabitius (semi-arc of the Ascendant divided)."""
    MERIDIAN = 12
    """Meridian / axial (equator projected along hour circles)."""
    MORINUS = 13
    """Morinus (equator projected along ecliptic meridians)."""
    TOPOCENTRIC = 14
    """Topocentric (Polich–Page)."""
    EQUAL_ARIES = 15
    """Equal houses from 0° Aries (natural houses)."""
    CARTER = 16
    """Carter's poli-equatorial houses."""
    KRUSINSKI = 17
    """Krusinski–Pisa (circle through Ascendant and zenith)."""
    HORIZONTAL = 18
    """Horizontal / azimuthal (horizon divided by vertical circles)."""
    APC = 19
    """APC: Ascendant parallel circle (Knegt)."""
    PULLEN_SD = 20
    """Pullen sinusoidal delta."""
    PULLEN_SR = 21
    """Pullen sinusoidal ratio."""
    SUNSHINE = 22
    """Sunshine (Makransky)."""


class Ayanamsha(IntEnum):
    LAHIRI = 1
    """Lahiri."""
    FAGAN_BRADLEY = 2
    """Fagan-Bradley."""
    YUKTESHWAR = 3
    """Sri Yukteshwar."""
    RAMAN = 4
    """B. V. Raman."""
    KRISHNAMURTI = 5
    """Krishnamurti (KP)."""
    TRUE_CHITRA = 6
    """True Chitra."""
    TRUE_REVATI = 7
    """True Revati."""
    TRUE_PUSHYA = 8
    """True Pushya."""
    TRUE_MULA = 9
    """True Mula."""
    ALDEBARAN_15_TAU = 10
    """Aldebaran 15 Taurus."""
    GALACTIC_CENTER_0_SAG = 11
    """Galactic Centre 0 Sagittarius."""
    GALACTIC_CENTER_MID_MULA = 12
    """Galactic Centre mid-Mula (Wilhelm)."""
    GALACTIC_CENTER_0_CAP = 13
    """Galactic Centre 0 Capricorn (Cochrane)."""
    GALACTIC_EQUATOR_0_SAG = 14
    """Galactic equator node 0 Sagittarius."""
    BABYLONIAN_HUBER = 15
    """Babylonian (Huber)."""
    BABYLONIAN_BRITTON = 16
    """Babylonian (Britton)."""
    SURYA_SIDDHANTA_LIBRATION = 17
    """Surya Siddhanta (libration)."""
    J2000 = 18
    """J2000."""
    J1900 = 19
    """J1900."""
    B1950 = 20
    """B1950."""
    BABYLONIAN_KUGLER = 21
    """Babylonian (Kugler)."""
    LAHIRI_IAE = 22
    """Lahiri (Indian Astronomical Ephemeris)."""
    DE_LUCE = 23
    """DeLuce."""
    SURYA_SIDDHANTA_CHITRA = 24
    """Surya Siddhanta (Chitra)."""
    SURYA_SIDDHANTA_REVATI = 25
    """Surya Siddhanta (Revati)."""
    CHANDRA_HARI = 26
    """Chandra Hari (AD 238)."""
    TRUE_SHEORAN = 27
    """True Sheoran."""
    HIPPARCHUS = 28
    """Hipparchus (-127)."""
    ARYABHATA = 29
    """Aryabhata (499)."""
    BABYLONIAN_KUGLER_2 = 30
    """Babylonian (Kugler 2)."""
    BABYLONIAN_KUGLER_3 = 31
    """Babylonian (Kugler 3)."""
    DJWHAL_KHUL = 32
    """Djwhal Khul."""
    GALACTIC_CENTER_GIL_BRAND = 33
    """Galactic Centre (Gil Brand)."""
    GALACTIC_EQUATOR_FIORENZA = 34
    """Galactic equator (Fiorenza)."""
    LAHIRI_1940 = 35
    """Lahiri (1940, Panchanga Darpan)."""
    LAHIRI_VP285 = 36
    """Lahiri (VP285)."""
    KRISHNAMURTI_SENTHILATHIBAN = 37
    """KP (Senthilathiban)."""
    ARYABHATA_MEAN_SUN = 38
    """Aryabhata (499, mean Sun)."""
    SURYA_SIDDHANTA_MEAN_SUN = 39
    """Surya Siddhanta (mean Sun)."""
    GALACTIC_EQUATOR_MID_MULA = 40
    """Galactic equator mid-Mula."""
    GALACTIC_EQUATOR_MODERN_0_SAG = 41
    """Galactic equator 0 Sagittarius (2017 pole)."""
    ARYABHATA_522 = 42
    """Aryabhata (522, Saka 444)."""


class TimeScale(IntEnum):
    TT = 0
    """Terrestrial Time."""
    TDB = 1
    """Barycentric Dynamical Time (the JPL ephemeris time argument)."""
    UT1 = 2
    """Universal Time UT1 (Earth rotation)."""


class Calendar(IntEnum):
    STANDARD = 0
    """Julian calendar before 1582-10-15 and Gregorian from then on, as used in most
    historical astronomy. (Julian 1582-10-04 is followed by Gregorian 1582-10-15; the
    dates in between do not exist.)"""
    GREGORIAN = 1
    """Proleptic Gregorian calendar for all dates (ISO 8601 style)."""
    JULIAN = 2
    """Proleptic Julian calendar for all dates."""


class DeltaTSource(IntEnum):
    MEASURED = 0
    """Interpolated from IERS measurements (1962 to the end of the bundled table)."""
    HISTORICAL_MODEL = 1
    """Espenak–Meeus / Morrison–Stephenson model of historical observations."""
    PREDICTION = 2
    """Extrapolation beyond the last measurement."""
    USER = 3
    """A fixed value, from fixed."""


class Correction(IntEnum):
    NONE = 0
    """Geometric: both bodies at the same instant. Same as state."""
    LIGHT_TIME = 1
    """Astrometric: the target where it was when the light now arriving left it
    (light-time correction). Matches JPL/NAIF "LT"."""
    LIGHT_TIME_ABERRATION = 2
    """Apparent direction: light-time plus stellar aberration due to the observer's
    barycentric velocity (relativistic formula). Matches JPL/NAIF "LT+S" to within
    second-order aberration terms (< 1 mas). Gravitational light deflection is not
    applied."""
    APPARENT = 3
    """Apparent place: light-time, gravitational light deflection by the Sun, Jupiter
    and Saturn, then stellar aberration. This is what an (airless) telescope sees; JPL
    Horizons' "apparent" quantities use the same corrections."""


class Frame(IntEnum):
    ICRF = 0
    """ICRF axes (the frame of the JPL ephemerides; for geocentric vectors, the GCRS).
    """
    ECLIPTIC_J2000 = 1
    """J2000 mean ecliptic and equinox (IAU 2006 obliquity, with frame bias)."""
    MEAN_EQUATOR_OF_DATE = 2
    """Mean equator and mean equinox of date (IAU 2006 precession)."""
    TRUE_EQUATOR_OF_DATE = 3
    """True equator and true equinox of date (IAU 2006 precession, IAU 2000A_R06
    nutation): the frame of apparent right ascension and declination."""
    MEAN_ECLIPTIC_OF_DATE = 4
    """Ecliptic of date, mean equinox of date (precession only)."""
    TRUE_ECLIPTIC_OF_DATE = 5
    """Ecliptic of date, true equinox of date (precession and nutation in longitude):
    the frame of apparent ("tropical") ecliptic longitude."""


class RiseSetKind(IntEnum):
    RISE = 0
    """Rising (or start of morning twilight)."""
    SET = 1
    """Setting (or end of evening twilight)."""
    UPPER_TRANSIT = 2
    """Upper transit (culmination on the meridian)."""
    LOWER_TRANSIT = 3
    """Lower transit."""


class Limb(IntEnum):
    UPPER = 0
    """Top edge (the usual almanac sunrise and moonrise)."""
    CENTER = 1
    """Centre of the disc (used by some Hindu almanacs)."""
    LOWER = 2
    """Bottom edge."""


class Refraction(IntEnum):
    STANDARD = 0
    """The almanac convention: 34 arcminutes at the horizon."""
    NONE = 1
    """No refraction."""
    BENNETT = 2
    """Bennett's formula, from the pressure and temperature given."""


class Twilight(IntEnum):
    CIVIL = 0
    """Sun's centre 6° below the horizon."""
    NAUTICAL = 1
    """12° below."""
    ASTRONOMICAL = 2
    """18° below."""


class MoonPhaseKind(IntEnum):
    NEW = 0
    """Moon − Sun longitude = 0°."""
    FIRST_QUARTER = 1
    """90°."""
    FULL = 2
    """180°."""
    LAST_QUARTER = 3
    """270°."""


class SeasonKind(IntEnum):
    MARCH_EQUINOX = 0
    """0°: March equinox."""
    JUNE_SOLSTICE = 1
    """90°: June solstice."""
    SEPTEMBER_EQUINOX = 2
    """180°: September equinox."""
    DECEMBER_SOLSTICE = 3
    """270°: December solstice."""


class EclipseKind(IntEnum):
    NONE = 0
    """No eclipse at this moment."""
    PARTIAL = 1
    """Partial."""
    TOTAL = 2
    """Total."""
    ANNULAR = 3
    """Annular: a ring of Sun remains (solar only)."""
    HYBRID = 4
    """Total along part of the path, annular at the ends (solar only)."""
    PENUMBRAL = 5
    """Only the penumbra touches the Moon (lunar only)."""


class ShadowRule(IntEnum):
    DANJON = 0
    """Earth's radius enlarged by 1/85 (Danjon 1951)."""
    CHAUVENET = 1
    """Shadow radii enlarged by 1/50 (Chauvenet 1891)."""
    NONE = 2
    """No enlargement (geometric shadow)."""


class HeliacalKind(IntEnum):
    MORNING_FIRST = 0
    """First morning visibility (heliacal rising)."""
    MORNING_LAST = 1
    """Last morning visibility (Mercury, Venus); acronychal rising for outer planets
    and stars (an evening event)."""
    EVENING_FIRST = 2
    """First evening visibility (Mercury, Venus); cosmic setting for outer planets and
    stars (a morning event)."""
    EVENING_LAST = 3
    """Last evening visibility (heliacal setting)."""


class CrescentSession(IntEnum):
    EVENING = 0
    """After sunset."""
    MORNING = 1
    """Before sunrise."""


class StarCatalogue(IntEnum):
    FK5 = 0
    """Fifth Fundamental Catalogue (1988, 1991): about 0.2″ today."""
    BOSS_1910 = 1
    """L. Boss, Preliminary General Catalogue (1910), for stars the FK5 leaves out:
    about 1″ today (a few double stars up to 4″), growing by 1″ to 2″ per century. No
    parallax or radial velocity. Good for charts, not for occultations."""


def _body(code: int) -> Body | int:
    return Body(code) if code in Body._value2member_map_ else code


@dataclass(frozen=True, slots=True)
class CivilTime:
    """A date (Gregorian calendar, unless another one was asked for) and clock time."""

    second: float
    """Seconds, 0 to below 60 (up to 61 in a leap second)."""
    year: int
    """Year (0 = 1 BC)."""
    month: int
    """Month, 1-12."""
    day: int
    """Day, 1-31."""
    hour: int
    """Hour, 0-23."""
    minute: int
    """Minute, 0-59."""

    @classmethod
    def _read(cls, n: Any) -> CivilTime:
        return cls(
            n.second,
            n.year,
            n.month,
            n.day,
            n.hour,
            n.minute,
        )


@dataclass(frozen=True, slots=True)
class DeltaT:
    """Delta T = TT - UT1."""

    seconds: float
    """Delta T, seconds."""
    uncertainty_s: float
    """Its 1-sigma uncertainty, seconds."""
    source: DeltaTSource

    @classmethod
    def _read(cls, n: Any) -> DeltaT:
        return cls(
            n.seconds,
            n.uncertainty_s,
            DeltaTSource(n.source),
        )


@dataclass(frozen=True, slots=True)
class Star:
    """The catalogue position and motion of a star."""

    ra_deg: float
    """Right ascension at the epoch, degrees (ICRS)."""
    dec_deg: float
    """Declination at the epoch, degrees (ICRS)."""
    epoch_jd: float
    """Epoch, Julian date (TT): 2451545.0 for J2000."""
    pm_ra_mas_yr: float
    """Proper motion in right ascension times cos(declination), mas a year."""
    pm_dec_mas_yr: float
    """Proper motion in declination, mas a year."""
    parallax_mas: float
    """Parallax, mas (0: unknown)."""
    radial_velocity_km_s: float
    """Radial velocity, km/s (positive: going away)."""

    @classmethod
    def _read(cls, n: Any) -> Star:
        return cls(
            n.ra_deg,
            n.dec_deg,
            n.epoch_jd,
            n.pm_ra_mas_yr,
            n.pm_dec_mas_yr,
            n.parallax_mas,
            n.radial_velocity_km_s,
        )


@dataclass(frozen=True, slots=True)
class NamedStar:
    """A built-in star."""

    star: Star
    """Position and motion."""
    magnitude: float
    """V magnitude."""
    catalogue: StarCatalogue
    """Where the position comes from: StarCatalogue"""
    name: str
    """IAU name, zero-terminated; empty if none."""
    bayer: str
    """Bayer, Flamsteed or other designation ("alpha Vir", "61 Cyg", "HD 2696"),
    zero-terminated; empty if none."""

    @classmethod
    def _read(cls, n: Any) -> NamedStar:
        return cls(
            Star._read(n.star),
            n.magnitude,
            StarCatalogue(n.catalogue),
            bytes(n.name).split(b"\0")[0].decode(),
            bytes(n.bayer).split(b"\0")[0].decode(),
        )


@dataclass(frozen=True, slots=True)
class Constellation:
    """One of the 88 constellations."""

    name: str
    """Latin name, e.g. "Ophiuchus"; UTF-8, zero-terminated."""
    abbreviation: str
    """The IAU's abbreviation, e.g. "Oph"; zero-terminated."""

    @classmethod
    def _read(cls, n: Any) -> Constellation:
        return cls(
            bytes(n.name).split(b"\0")[0].decode(),
            bytes(n.abbreviation).split(b"\0")[0].decode(),
        )


@dataclass(frozen=True, slots=True)
class Position:
    """Where a body is in the zodiac and how it moves."""

    longitude_deg: float
    """Apparent ecliptic longitude, degrees, 0 to 360, in the zodiac asked for."""
    latitude_deg: float
    """Apparent ecliptic latitude, degrees, north positive."""
    distance_au: float
    """Distance, AU (0 for points without one, such as the nodes)."""
    longitude_speed_deg_day: float
    """Change of longitude, degrees a day (negative: retrograde)."""
    latitude_speed_deg_day: float
    """Change of latitude, degrees a day."""
    distance_speed_au_day: float
    """Change of distance, AU a day."""
    right_ascension_deg: float
    """Right ascension, degrees, 0 to 360 (equator of date, any zodiac)."""
    declination_deg: float
    """Declination, degrees, north positive."""
    right_ascension_speed_deg_day: float
    """Change of right ascension, degrees a day."""
    declination_speed_deg_day: float
    """Change of declination, degrees a day."""
    is_retrograde: bool
    """True if the longitude is decreasing, else False."""

    @classmethod
    def _read(cls, n: Any) -> Position:
        return cls(
            n.longitude_deg,
            n.latitude_deg,
            n.distance_au,
            n.longitude_speed_deg_day,
            n.latitude_speed_deg_day,
            n.distance_speed_au_day,
            n.right_ascension_deg,
            n.declination_deg,
            n.right_ascension_speed_deg_day,
            n.declination_speed_deg_day,
            n.is_retrograde != 0,
        )


@dataclass(frozen=True, slots=True)
class Houses:
    """House cusps and angles, in the zodiac asked for."""

    cusps_deg: tuple[float, ...]
    """Starts of houses 1-12, degrees (the first is house 1)."""
    ascendant_deg: float
    """Ascendant, degrees."""
    mc_deg: float
    """Midheaven, degrees."""
    armc_deg: float
    """Right ascension of the meridian (sidereal time), degrees."""
    vertex_deg: float
    """Vertex, degrees."""
    east_point_deg: float
    """East point (equatorial ascendant), degrees."""
    obliquity_deg: float
    """True obliquity of the ecliptic, degrees."""

    @classmethod
    def _read(cls, n: Any) -> Houses:
        return cls(
            tuple(n.cusps_deg),
            n.ascendant_deg,
            n.mc_deg,
            n.armc_deg,
            n.vertex_deg,
            n.east_point_deg,
            n.obliquity_deg,
        )


@dataclass(frozen=True, slots=True)
class HouseSpeeds:
    """How fast cusps and angles move, degrees a day."""

    cusps_deg_day: tuple[float, ...]
    """Houses 1-12 (0 for whole signs, which jump)."""
    ascendant_deg_day: float
    """Ascendant."""
    mc_deg_day: float
    """Midheaven."""
    armc_deg_day: float
    """Sidereal time."""
    vertex_deg_day: float
    """Vertex."""
    east_point_deg_day: float
    """East point."""

    @classmethod
    def _read(cls, n: Any) -> HouseSpeeds:
        return cls(
            tuple(n.cusps_deg_day),
            n.ascendant_deg_day,
            n.mc_deg_day,
            n.armc_deg_day,
            n.vertex_deg_day,
            n.east_point_deg_day,
        )


@dataclass(frozen=True, slots=True)
class AyanamshaValue:
    """An ayanamsha at a moment."""

    mean_deg: float
    """From the mean equinox of date, degrees."""
    true_deg: float
    """With nutation, degrees: the one subtracted from apparent longitudes."""

    @classmethod
    def _read(cls, n: Any) -> AyanamshaValue:
        return cls(
            n.mean_deg,
            n.true_deg,
        )


@dataclass(frozen=True, slots=True)
class State:
    """Position and velocity, with the same direction in angles."""

    position_km: tuple[float, ...]
    """Position x, y, z, km."""
    velocity_km_s: tuple[float, ...]
    """Velocity x, y, z, km/s."""
    longitude_deg: float
    """Longitude, or right ascension for equator axes, degrees, 0 to 360."""
    latitude_deg: float
    """Latitude, or declination for equator axes, degrees."""
    distance_au: float
    """Distance, AU."""

    @classmethod
    def _read(cls, n: Any) -> State:
        return cls(
            tuple(n.position_km),
            tuple(n.velocity_km_s),
            n.longitude_deg,
            n.latitude_deg,
            n.distance_au,
        )


@dataclass(frozen=True, slots=True)
class Horizontal:
    """Where a body is in the sky of a place."""

    altitude_deg: float
    """Altitude without refraction, degrees."""
    azimuth_deg: float
    """Azimuth from north through east, degrees, 0 to 360."""
    hour_angle_deg: float
    """Hour angle, degrees, -180 to 180 (negative: east of the meridian)."""
    distance_km: float
    """Distance from the place, km."""

    @classmethod
    def _read(cls, n: Any) -> Horizontal:
        return cls(
            n.altitude_deg,
            n.azimuth_deg,
            n.hour_angle_deg,
            n.distance_km,
        )


@dataclass(frozen=True, slots=True)
class Appearance:
    """How a planet or the Moon looks."""

    phase_angle_deg: float
    """Angle Sun-body-Earth, degrees."""
    illuminated_fraction: float
    """Lit fraction of the disc, 0 to 1."""
    elongation_deg: float
    """Angle from the Sun, degrees."""
    sun_distance_au: float
    """Distance from the Sun, AU."""
    earth_distance_au: float
    """Distance from the Earth, AU."""
    magnitude: float
    """V magnitude; NaN if unknown."""
    saturn_globe_magnitude: float
    """Saturn's magnitude without its rings; NaN for other bodies."""
    angular_diameter_arcsec: float
    """Apparent diameter, arcseconds."""

    @classmethod
    def _read(cls, n: Any) -> Appearance:
        return cls(
            n.phase_angle_deg,
            n.illuminated_fraction,
            n.elongation_deg,
            n.sun_distance_au,
            n.earth_distance_au,
            n.magnitude,
            n.saturn_globe_magnitude,
            n.angular_diameter_arcsec,
        )


@dataclass(frozen=True, slots=True)
class EventTime:
    """When something happens."""

    time: Time
    """The moment."""
    ut_uncertainty_s: float
    """1-sigma uncertainty on a civil clock, from Delta T, seconds."""

    @classmethod
    def _read(cls, n: Any) -> EventTime:
        return cls(
            Time._read(n.time),
            n.ut_uncertainty_s,
        )


@dataclass(frozen=True, slots=True)
class Ingress:
    """A body entering a sign or another equal division of the zodiac."""

    at: EventTime
    """When."""
    division: int
    """The division entered, from 0 (for signs: 0 = Aries, 11 = Pisces)."""
    is_direct: bool
    """True moving forward, False moving back (retrograde)."""

    @classmethod
    def _read(cls, n: Any) -> Ingress:
        return cls(
            EventTime._read(n.at),
            n.division,
            n.is_direct != 0,
        )


@dataclass(frozen=True, slots=True)
class Station:
    """A planet standing still before turning."""

    at: EventTime
    """When."""
    longitude_deg: float
    """Longitude then, degrees."""
    is_turning_retrograde: bool
    """True if it turns retrograde, False if it turns direct."""

    @classmethod
    def _read(cls, n: Any) -> Station:
        return cls(
            EventTime._read(n.at),
            n.longitude_deg,
            n.is_turning_retrograde != 0,
        )


@dataclass(frozen=True, slots=True)
class Aspect:
    """Two bodies at one of the angles asked for."""

    at: EventTime
    """When."""
    first: Body | int
    """The body that comes first in the list asked for."""
    second: Body | int
    """The other body."""
    angle_deg: float
    """The angle between their longitudes, as asked for, degrees (0-180)."""

    @classmethod
    def _read(cls, n: Any) -> Aspect:
        return cls(
            EventTime._read(n.at),
            _body(n.first),
            _body(n.second),
            n.angle_deg,
        )


@dataclass(frozen=True, slots=True)
class MoonPhase:
    """A phase of the Moon."""

    at: EventTime
    """When."""
    phase: MoonPhaseKind

    @classmethod
    def _read(cls, n: Any) -> MoonPhase:
        return cls(
            EventTime._read(n.at),
            MoonPhaseKind(n.phase),
        )


@dataclass(frozen=True, slots=True)
class Season:
    """An equinox or solstice."""

    at: EventTime
    """When."""
    season: SeasonKind

    @classmethod
    def _read(cls, n: Any) -> Season:
        return cls(
            EventTime._read(n.at),
            SeasonKind(n.season),
        )


@dataclass(frozen=True, slots=True)
class DistanceExtreme:
    """A closest or farthest point."""

    at: EventTime
    """When."""
    distance_km: float
    """Distance then, km."""
    is_farthest: bool
    """True for the farthest point (apogee, aphelion), False for the closest."""

    @classmethod
    def _read(cls, n: Any) -> DistanceExtreme:
        return cls(
            EventTime._read(n.at),
            n.distance_km,
            n.is_farthest != 0,
        )


@dataclass(frozen=True, slots=True)
class LatitudeEvent:
    """A crossing of the ecliptic, or a greatest latitude."""

    at: EventTime
    """When."""
    longitude_deg: float
    """Tropical longitude then, degrees."""
    latitude_deg: float
    """Latitude then, degrees."""
    is_north: bool
    """True going north, or at the northernmost point; else False."""

    @classmethod
    def _read(cls, n: Any) -> LatitudeEvent:
        return cls(
            EventTime._read(n.at),
            n.longitude_deg,
            n.latitude_deg,
            n.is_north != 0,
        )


@dataclass(frozen=True, slots=True)
class RiseSetEvent:
    """A rising, setting or transit."""

    time: Time
    """When."""
    horizontal: Horizontal
    """Where the body is then."""
    kind: RiseSetKind

    @classmethod
    def _read(cls, n: Any) -> RiseSetEvent:
        return cls(
            Time._read(n.time),
            Horizontal._read(n.horizontal),
            RiseSetKind(n.kind),
        )


@dataclass(frozen=True, slots=True)
class EclipsePhase:
    """Begin and end of a phase of an eclipse."""

    begin: EventTime
    """Begin."""
    end: EventTime
    """End."""

    @classmethod
    def _read(cls, n: Any) -> EclipsePhase:
        return cls(
            EventTime._read(n.begin),
            EventTime._read(n.end),
        )


@dataclass(frozen=True, slots=True)
class SolarEclipse:
    """A solar eclipse, for the whole Earth."""

    greatest: EventTime
    """Greatest eclipse."""
    partial: EclipsePhase
    """Begin and end anywhere on Earth."""
    central_line: EclipsePhase | None
    """Begin and end of the central line; None if there is none."""
    gamma: float
    """Distance of the shadow axis from the Earth's centre, Earth radii, positive
    north."""
    magnitude: float
    """Greatest magnitude."""
    kind: EclipseKind
    saros: int
    """Saros series."""
    is_central: bool
    """True if the shadow axis meets the Earth."""

    @classmethod
    def _read(cls, n: Any) -> SolarEclipse:
        return cls(
            EventTime._read(n.greatest),
            EclipsePhase._read(n.partial),
            EclipsePhase._read(n.central_line) if n.has_central_line else None,
            n.gamma,
            n.magnitude,
            EclipseKind(n.kind),
            n.saros,
            n.is_central != 0,
        )


@dataclass(frozen=True, slots=True)
class LocalSolarEclipse:
    """A solar eclipse seen from one place."""

    maximum: EventTime
    """Greatest eclipse here."""
    partial: EclipsePhase
    """First and last contact."""
    central: EclipsePhase | None
    """Begin and end of totality or the ring; None if there is none."""
    magnitude: float
    """Covered fraction of the Sun's diameter."""
    obscuration: float
    """Covered fraction of the Sun's disc."""
    sun_altitude_deg: float
    """Sun's altitude at maximum, degrees (negative: below the horizon)."""
    kind: EclipseKind
    """EclipseKind, as seen here."""
    saros: int
    """Saros series."""

    @classmethod
    def _read(cls, n: Any) -> LocalSolarEclipse:
        return cls(
            EventTime._read(n.maximum),
            EclipsePhase._read(n.partial),
            EclipsePhase._read(n.central) if n.has_central else None,
            n.magnitude,
            n.obscuration,
            n.sun_altitude_deg,
            EclipseKind(n.kind),
            n.saros,
        )


@dataclass(frozen=True, slots=True)
class SolarEclipseView:
    """What a solar eclipse looks like from a place at one moment."""

    magnitude: float
    """Covered fraction of the Sun's diameter."""
    obscuration: float
    """Covered fraction of the Sun's disc."""
    diameter_ratio: float
    """Moon's apparent diameter divided by the Sun's."""
    separation_deg: float
    """Distance between the centres, degrees."""
    sun_altitude_deg: float
    """Sun's altitude, degrees."""
    sun_azimuth_deg: float
    """Sun's azimuth, degrees."""
    kind: EclipseKind
    """EclipseKind (EclipseKind.NONE if the Moon is off the Sun)."""

    @classmethod
    def _read(cls, n: Any) -> SolarEclipseView:
        return cls(
            n.magnitude,
            n.obscuration,
            n.diameter_ratio,
            n.separation_deg,
            n.sun_altitude_deg,
            n.sun_azimuth_deg,
            EclipseKind(n.kind),
        )


@dataclass(frozen=True, slots=True)
class CentralPoint:
    """A point of the central line of a solar eclipse."""

    latitude_deg: float
    """Latitude, degrees."""
    longitude_deg: float
    """Longitude, degrees, east positive."""
    sun_altitude_deg: float
    """Sun's altitude there, degrees."""
    path_width_km: float
    """Width of the path there, km."""
    is_total: bool
    """True where total, False where annular."""

    @classmethod
    def _read(cls, n: Any) -> CentralPoint:
        return cls(
            n.latitude_deg,
            n.longitude_deg,
            n.sun_altitude_deg,
            n.path_width_km,
            n.is_total != 0,
        )


@dataclass(frozen=True, slots=True)
class PathLimit:
    """A point of the northern or southern limit of an eclipse's path."""

    latitude_deg: float
    """Latitude, degrees."""
    longitude_deg: float
    """Longitude, degrees, east positive."""
    sun_altitude_deg: float
    """Sun's altitude there, degrees."""

    @classmethod
    def _read(cls, n: Any) -> PathLimit:
        return cls(
            n.latitude_deg,
            n.longitude_deg,
            n.sun_altitude_deg,
        )


@dataclass(frozen=True, slots=True)
class PathLimits:
    """The edges of the path of a total or annular eclipse at a moment."""

    north: PathLimit | None
    """Northern limit, on the left of the shadow's motion; None if there is none."""
    south: PathLimit | None
    """Southern limit, on the right; None if there is none."""
    is_total: bool
    """True where total, False where annular."""

    @classmethod
    def _read(cls, n: Any) -> PathLimits:
        return cls(
            PathLimit._read(n.north) if n.has_north else None,
            PathLimit._read(n.south) if n.has_south else None,
            n.is_total != 0,
        )


@dataclass(frozen=True, slots=True)
class LunarEclipse:
    """A lunar eclipse."""

    greatest: EventTime
    """Greatest eclipse."""
    penumbral: EclipsePhase
    """Penumbral phase (P1, P4)."""
    partial: EclipsePhase | None
    """Partial phase (U1, U4); None if there is none."""
    total: EclipsePhase | None
    """Totality (U2, U3); None if there is none."""
    umbral_magnitude: float
    """Fraction of the Moon's diameter in the umbra (negative: outside)."""
    penumbral_magnitude: float
    """The same for the penumbra."""
    kind: EclipseKind
    saros: int
    """Saros series."""

    @classmethod
    def _read(cls, n: Any) -> LunarEclipse:
        return cls(
            EventTime._read(n.greatest),
            EclipsePhase._read(n.penumbral),
            EclipsePhase._read(n.partial) if n.has_partial else None,
            EclipsePhase._read(n.total) if n.has_total else None,
            n.umbral_magnitude,
            n.penumbral_magnitude,
            EclipseKind(n.kind),
            n.saros,
        )


@dataclass(frozen=True, slots=True)
class LocalLunarEclipse:
    """A lunar eclipse seen from one place."""

    eclipse: LunarEclipse
    """The eclipse; its times are the same everywhere."""
    moon_altitude_deg: float
    """Moon's altitude at greatest eclipse, degrees."""
    moonrise: Time | None
    """Moonrise during the eclipse; None if there is none."""
    moonset: Time | None
    """Moonset during the eclipse; None if there is none."""
    is_visible: bool
    """True if the Moon is up at some moment of the eclipse."""

    @classmethod
    def _read(cls, n: Any) -> LocalLunarEclipse:
        return cls(
            LunarEclipse._read(n.eclipse),
            n.moon_altitude_deg,
            Time._read(n.moonrise) if n.has_moonrise else None,
            Time._read(n.moonset) if n.has_moonset else None,
            n.is_visible != 0,
        )


@dataclass(frozen=True, slots=True)
class LunarEclipseView:
    """How deep the Moon is in the Earth's shadow at one moment."""

    umbral_magnitude: float
    """Fraction of the Moon's diameter in the umbra (negative: outside)."""
    penumbral_magnitude: float
    """The same for the penumbra."""
    separation_deg: float
    """Distance from the centre of the shadow, degrees."""
    kind: EclipseKind

    @classmethod
    def _read(cls, n: Any) -> LunarEclipseView:
        return cls(
            n.umbral_magnitude,
            n.penumbral_magnitude,
            n.separation_deg,
            EclipseKind(n.kind),
        )


@dataclass(frozen=True, slots=True)
class Occultation:
    """The Moon covering a planet or star, somewhere on Earth."""

    greatest: EventTime
    """The Moon closest to the target, from the Earth's centre."""
    gamma: float
    """Distance of the line from the Earth's centre, Earth radii: positive if it passes
    north, negative if south."""

    @classmethod
    def _read(cls, n: Any) -> Occultation:
        return cls(
            EventTime._read(n.greatest),
            n.gamma,
        )


@dataclass(frozen=True, slots=True)
class Transit:
    """Mercury or Venus in front of the Sun."""

    greatest: EventTime
    """The planet closest to the centre of the Sun."""
    exterior: EclipsePhase
    """From the first touch of the discs to the last (contacts I and IV)."""
    interior: EclipsePhase | None
    """While the whole planet is in front of the Sun (contacts II and III); None if
    there is none."""
    separation_arcsec: float
    """Least distance between the two centres, arcseconds."""
    separation_sun_radii: float
    """The same in units of the Sun's semi-diameter."""

    @classmethod
    def _read(cls, n: Any) -> Transit:
        return cls(
            EventTime._read(n.greatest),
            EclipsePhase._read(n.exterior),
            EclipsePhase._read(n.interior) if n.has_interior else None,
            n.separation_arcsec,
            n.separation_sun_radii,
        )


@dataclass(frozen=True, slots=True)
class LocalTransit:
    """Mercury or Venus in front of the Sun, seen from one place."""

    transit: Transit
    """Times and distance as seen from the place."""
    sun_altitude_begin_deg: float
    """Sun's altitude at the first touch, degrees."""
    sun_altitude_deg: float
    """Sun's altitude at the middle, degrees."""
    sun_altitude_end_deg: float
    """Sun's altitude at the last touch, degrees."""
    is_visible: bool
    """True if the Sun is up during some of it."""

    @classmethod
    def _read(cls, n: Any) -> LocalTransit:
        return cls(
            Transit._read(n.transit),
            n.sun_altitude_begin_deg,
            n.sun_altitude_deg,
            n.sun_altitude_end_deg,
            n.is_visible != 0,
        )


@dataclass(frozen=True, slots=True)
class LocalOccultation:
    """The Moon covering a planet or star, seen from one place."""

    maximum: EventTime
    """Middle of the event."""
    disappearance: EventTime | None
    """Target disappears; None if there is none."""
    reappearance: EventTime | None
    """Target reappears; None if there is none."""
    min_separation_moon_radii: float
    """Least distance from the Moon's centre, in Moon radii."""
    moon_altitude_deg: float
    """Moon's altitude at the middle, degrees."""
    sun_altitude_deg: float
    """Sun's altitude at the middle, degrees."""
    is_central: bool
    """True if the target is wholly covered."""

    @classmethod
    def _read(cls, n: Any) -> LocalOccultation:
        return cls(
            EventTime._read(n.maximum),
            EventTime._read(n.disappearance) if n.has_disappearance else None,
            EventTime._read(n.reappearance) if n.has_reappearance else None,
            n.min_separation_moon_radii,
            n.moon_altitude_deg,
            n.sun_altitude_deg,
            n.is_central != 0,
        )


@dataclass(frozen=True, slots=True)
class HeliacalEvent:
    """First or last visibility of a planet or star."""

    at: EventTime
    """The body's rising or setting on that day."""
    sun_altitude_deg: float
    """Sun's altitude then, degrees."""
    kind: HeliacalKind

    @classmethod
    def _read(cls, n: Any) -> HeliacalEvent:
        return cls(
            EventTime._read(n.at),
            n.sun_altitude_deg,
            HeliacalKind(n.kind),
        )


@dataclass(frozen=True, slots=True)
class Crescent:
    """Can the thin crescent Moon be seen? Yallop's method."""

    sun_event: Time
    """Sunset (evening) or sunrise (morning)."""
    moon_event: Time
    """Moonset (evening) or moonrise (morning)."""
    best_time: Time
    """Best time to look."""
    lag_minutes: float
    """Time between the two, minutes."""
    arcl_deg: float
    """Angle between Sun and Moon, degrees."""
    arcv_deg: float
    """Difference of altitude, degrees."""
    daz_deg: float
    """Difference of azimuth, degrees."""
    width_arcmin: float
    """Width of the crescent, arcminutes."""
    q: float
    """Yallop's q."""
    category: int
    """Yallop's category, 0 = A (easily visible) to 5 = F (not visible)."""

    @classmethod
    def _read(cls, n: Any) -> Crescent:
        return cls(
            Time._read(n.sun_event),
            Time._read(n.moon_event),
            Time._read(n.best_time),
            n.lag_minutes,
            n.arcl_deg,
            n.arcv_deg,
            n.daz_deg,
            n.width_arcmin,
            n.q,
            n.category,
        )


@dataclass(frozen=True, slots=True)
class CrescentOdeh:
    """Can the thin crescent Moon be seen? Odeh's method."""

    time: Time
    """Best time to look."""
    arcv_deg: float
    """Difference of altitude, degrees."""
    daz_deg: float
    """Difference of azimuth, degrees."""
    arcl_deg: float
    """Angle between Sun and Moon, degrees."""
    width_arcmin: float
    """Width of the crescent, arcminutes."""
    v: float
    """Odeh's V."""
    zone: int
    """Odeh's zone, 0 = A (visible to the naked eye) to 3 = D (not visible)."""

    @classmethod
    def _read(cls, n: Any) -> CrescentOdeh:
        return cls(
            Time._read(n.time),
            n.arcv_deg,
            n.daz_deg,
            n.arcl_deg,
            n.width_arcmin,
            n.v,
            n.zone,
        )


@dataclass(frozen=True, slots=True)
class Orbit:
    """Orbit of a body at a moment. Values without meaning for an open orbit are NaN."""

    semi_major_axis_au: float
    """Semi-major axis, AU."""
    eccentricity: float
    """Eccentricity."""
    inclination_deg: float
    """Inclination, degrees."""
    node_deg: float
    """Longitude of the ascending node, degrees."""
    arg_perihelion_deg: float
    """Argument of the perihelion, degrees."""
    perihelion_longitude_deg: float
    """Longitude of the perihelion, degrees."""
    mean_anomaly_deg: float
    """Mean anomaly, degrees."""
    true_anomaly_deg: float
    """True anomaly, degrees."""
    mean_longitude_deg: float
    """Mean longitude, degrees."""
    mean_motion_deg_day: float
    """Mean motion, degrees a day."""
    period_days: float
    """Period, days."""
    perihelion_distance_au: float
    """Closest distance, AU."""
    aphelion_distance_au: float
    """Farthest distance, AU."""
    perihelion_time_jd_tdb: float
    """Perihelion passage, Julian date (TDB)."""

    @classmethod
    def _read(cls, n: Any) -> Orbit:
        return cls(
            n.semi_major_axis_au,
            n.eccentricity,
            n.inclination_deg,
            n.node_deg,
            n.arg_perihelion_deg,
            n.perihelion_longitude_deg,
            n.mean_anomaly_deg,
            n.true_anomaly_deg,
            n.mean_longitude_deg,
            n.mean_motion_deg_day,
            n.period_days,
            n.perihelion_distance_au,
            n.aphelion_distance_au,
            n.perihelion_time_jd_tdb,
        )
