"""The same checks as for the other packages; `reference.json` holds results
taken directly from the Rust library."""

import copy
import gc
import json
import math
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

import astroeph
from astroeph import (
    Ayanamsha,
    Body,
    Calendar,
    Correction,
    CustomAyanamsha,
    EclipseKind,
    Elements,
    Engine,
    ErrorCode,
    Frame,
    HouseSystem,
    MoonPhaseKind,
    Place,
    RiseSetKind,
    RiseSetOptions,
    Time,
    TimeScale,
    Twilight,
)

REFERENCE = json.loads(Path(__file__).with_name("reference.json").read_text())
KATHMANDU = Place(27.7172, 85.324, 1400)
LAHIRI = Ayanamsha.LAHIRI

# Degrees, AU or days: far below anything visible, above rounding.
CLOSE = 1e-9


def near(got, want, what, tolerance=CLOSE):
    full = 360 if abs(want) > 180 and abs(got - want) > 180 else 0
    d = abs(abs(got - want) - full)
    assert d <= tolerance * max(1, abs(want) / 1000), f"{what}: {got} is not {want}"


def raises(code):
    return pytest.raises(
        astroeph.AstroEphError, check=lambda error: error.code == code
    )


@pytest.fixture(scope="module")
def eph():
    return Engine.load_built_in()


@pytest.mark.parametrize("chart", REFERENCE["charts"], ids=lambda c: str(c["date"][0]))
def test_chart(eph, chart):
    date, zone = chart["date"], chart["zone"]
    t = Time.local(*date, utc_offset_hours=zone)
    assert [t.jd1, t.jd2] == chart["time"]
    back = t.to_local(zone)
    assert [back.year, back.month, back.day, back.hour, back.minute] == date[:5]
    near(back.second, date[5], "second", 2e-5)

    delta_t = eph.delta_t(t)
    near(delta_t.seconds, chart["deltaT"][0], "Delta T")
    near(delta_t.uncertainty_s, chart["deltaT"][1], "its uncertainty")

    place = Place(*chart["place"])
    bodies = chart["bodies"]
    views = [
        (chart["tropical"], {}),
        (chart["lahiriFromPlace"], {"place": place, "sidereal": LAHIRI}),
    ]
    for want, view in views:
        found = eph.positions(bodies, t, **view)
        for body, p, row in zip(bodies, found, want, strict=True):
            got = (
                p.longitude_deg,
                p.latitude_deg,
                p.distance_au,
                p.longitude_speed_deg_day,
                p.right_ascension_deg,
                p.declination_deg,
            )
            for k, (x, y) in enumerate(zip(got, row, strict=True)):
                # Speeds are differences over two minutes: less exact.
                near(x, y, f"{body}/{k}", 1e-7 if k == 3 else CLOSE)
            assert p.is_retrograde == (p.longitude_speed_deg_day < 0)
        assert eph.position(bodies[4], t, **view) == found[4]

    for code, *want in chart["lahiriHouses"]:
        h = eph.houses(place, t, HouseSystem(int(code)), sidereal=LAHIRI)
        got = (*h.cusps_deg, h.ascendant_deg, h.mc_deg, h.vertex_deg)
        for x, y in zip(got, want, strict=True):
            near(x, y, astroeph.house_system_name(int(code)), 1e-8)

    assert len(chart["ayanamshas"]) == len(Ayanamsha)
    for code, want in chart["ayanamshas"]:
        a = Ayanamsha(int(code))
        near(astroeph.ayanamsha(a, t).true_deg, want, astroeph.ayanamsha_name(a))

    rise = eph.next_rise_set(Body.SUN, place, t, RiseSetKind.RISE)
    near(rise.time.days_since(Time(*chart["sunrise"])), 0, "sunrise", 2e-8)
    mars = eph.observe(
        Body.MARS,
        t,
        from_=Body.SUN,
        correction=Correction.NONE,
        frame=Frame.ECLIPTIC_J2000,
    )
    for x, y in zip(mars.position_km, chart["marsFromSun"], strict=True):
        near(x, y, "Mars from the Sun", 1e-6)


def test_events(eph):
    a, b = Time.utc(2026), Time.utc(2028)
    found = {
        "moonPhases": [(e.at, e.phase) for e in eph.moon_phases(a, b)],
        "seasons": [(e.at, e.season) for e in eph.seasons(a, b)],
        "mercuryStations": [
            (e.at, e.longitude_deg, e.is_turning_retrograde)
            for e in eph.stations(Body.MERCURY, a, b, sidereal=LAHIRI)
        ],
        "marsIngresses": [
            (e.at, e.division, e.is_direct)
            for e in eph.ingresses(Body.MARS, a, b, sidereal=LAHIRI)
        ],
        "solarEclipses": [
            (e.greatest, e.gamma, e.magnitude, e.saros, e.central_line is not None)
            for e in eph.solar_eclipses(a, b)
        ],
        "solarEclipsesAtKathmandu": [
            (e.maximum, e.magnitude, e.sun_altitude_deg)
            for e in eph.solar_eclipses_at(KATHMANDU, a, b)
        ],
        "lunarEclipsesAtKathmandu": [
            (
                e.eclipse.greatest,
                e.eclipse.umbral_magnitude,
                e.moon_altitude_deg,
                e.is_visible,
            )
            for e in eph.lunar_eclipses_at(KATHMANDU, a, b)
        ],
    }
    assert found.keys() == REFERENCE["events"].keys()
    for name, rows in REFERENCE["events"].items():
        for (at, *values), (jd1, jd2, *want) in zip(found[name], rows, strict=True):
            # A millisecond; other values change by at most 1e-5 in that time.
            near(at.time.days_since(Time(jd1, jd2)), 0, name, 2e-8)
            for x, y in zip(values, want, strict=True):
                near(x, y, name, 1e-5)
    total = eph.solar_eclipses(a, b)[1]
    assert total.kind is EclipseKind.TOTAL
    assert eph.solar_eclipse_center(total.greatest.time).is_total
    assert eph.solar_eclipse_center(a) is None
    limits = eph.solar_eclipse_limits(total.greatest.time)
    assert isinstance(limits, astroeph.PathLimits) and limits.is_total
    assert limits.north.longitude_deg > limits.south.longitude_deg
    assert eph.solar_eclipse_limits(a) is None


def test_transits_and_constellations(eph):
    a, b = Time.utc(2032), Time.utc(2033)
    (mercury,) = eph.transits(Body.MERCURY, a, b)
    assert isinstance(mercury, astroeph.Transit) and mercury.interior is not None
    assert abs(mercury.separation_arcsec - 572.1) < 0.1
    (here,) = eph.transits_at(Body.MERCURY, KATHMANDU, a, b)
    assert isinstance(here, astroeph.LocalTransit) and here.is_visible
    assert here.sun_altitude_begin_deg > here.sun_altitude_end_deg
    assert eph.transits(Body.VENUS, a, b) == []
    with pytest.raises(astroeph.AstroEphError):
        eph.transits(Body.MARS, a, b)
    t = Time.utc(2026, 12, 10)
    assert eph.constellation(Body.SUN, t) == astroeph.Constellation("Ophiuchus", "Oph")
    assert len(eph.constellation(Body.MOON, t, place=KATHMANDU).abbreviation) == 3
    assert astroeph.find_constellation(213.915, 19.182).name == "Boötes"


def test_time():
    zone = timezone(timedelta(hours=5, minutes=45))
    now = datetime(2026, 12, 17, 14, 15, 15, 250125, tzinfo=zone)
    assert Time.from_datetime(now).to_datetime() == now
    old = datetime(1900, 1, 1, 6, tzinfo=timezone.utc)
    assert Time.from_datetime(old).to_datetime() == old
    with pytest.raises(ValueError):
        Time.from_datetime(datetime(2026, 1, 1))
    assert Time.utc(2026).add_days(1).to_utc().day == 2
    long_ago = Time.calendar(1500, 2, 29)
    assert long_ago == Time.calendar(
        1500, 2, 29, scale=TimeScale.UT1, calendar=Calendar.STANDARD
    )
    assert Time.julian_date(2451545) == Time.julian_date(2451545, scale=TimeScale.UT1)
    j2000 = Time.julian_date(2451545, scale=TimeScale.TT)
    near(j2000.to_julian_date(TimeScale.TT), 2451545, "J2000")
    assert j2000.to_julian_date() == j2000.to_julian_date(TimeScale.UT1) < 2451545
    assert abs(Time.now().days_since(Time.utc(2026))) < 36525
    with raises(ErrorCode.INVALID_DATE):
        Time.utc(2026, 2, 30)


def test_dates_read_back_in_their_calendar():
    # A birth long ago, when the Julian calendar was in use.
    t = Time.calendar(1452, 4, 15, 21, 40)
    d = t.to_calendar()
    assert (d.year, d.month, d.day, d.hour, d.minute) == (1452, 4, 15, 21, 40)
    assert t.to_calendar(calendar=Calendar.GREGORIAN).day == t.to_local(0).day == 24
    ides = Time.calendar(-43, 3, 15, scale=TimeScale.TT)
    d = ides.to_calendar(scale=TimeScale.TT)
    assert (d.year, d.month, d.day, d.hour, d.second) == (-43, 3, 15, 0, 0)
    with raises(ErrorCode.BAD_CODE):
        t.to_calendar(scale=9)


@pytest.mark.parametrize("wrong", [2**32 + 301, -(2**32) + 10, 1.5, "301", None])
def test_only_whole_numbers_of_the_library(eph, wrong):
    t = Time.utc(2026)
    for run in (
        lambda: eph.position(wrong, t),
        lambda: eph.positions([Body.SUN, wrong], t),
        lambda: eph.coverage(wrong),
        lambda: eph.altitude_azimuth(wrong, KATHMANDU, t),
        lambda: eph.stations(wrong, t, t),
        lambda: eph.houses(KATHMANDU, t, wrong),
        lambda: eph.next_rise_set(
            Body.SUN, KATHMANDU, t, RiseSetKind.RISE, options=RiseSetOptions(limb=wrong)
        ),
        lambda: astroeph.ayanamsha(wrong if wrong is not None else 1.5, t),
        lambda: astroeph.body_name(wrong),
        lambda: t.to_julian_date(wrong),
    ):
        with raises(ErrorCode.BAD_CODE):
            run()
    for date in ([wrong, 7, 4, 18, 45], [1990, 7, 4, wrong, 45], [1990, 7, 4, 18, wrong]):
        with raises(ErrorCode.INVALID_DATE):
            Time.local(*date, utc_offset_hours=0)


def test_the_usual_air(eph):
    usual = RiseSetOptions.twilight(Twilight.CIVIL)
    assert (usual.pressure_hpa, usual.temperature_c) == (1010, 10)
    none = RiseSetOptions(astroeph.Refraction.BENNETT, pressure_hpa=0, temperature_c=0)
    t = Time.utc(2026)
    times = [
        eph.next_rise_set(Body.SUN, KATHMANDU, t, RiseSetKind.RISE, options=o).time
        for o in (none, RiseSetOptions(astroeph.Refraction.BENNETT))
    ]
    assert times[0] == times[1]


def test_a_library_of_another_version_is_refused(monkeypatch):
    from astroeph import _library, _native

    path = Path(_library.library._name)
    assert _library.load(path)
    monkeypatch.setattr(_native, "INTERFACE", 1)
    with pytest.raises(ImportError, match="build it again"):
        _library.load(path)


def test_python_ends_while_a_thread_calculates():
    code = """
import threading
from astroeph import Body, Engine, Time
eph, t = Engine.load_built_in(), Time.utc(2026)
def work():
    while True:
        eph.stations(Body.MERCURY, t, t.add_days(3650))
for _ in range(4):
    threading.Thread(target=work, daemon=True).start()
threading.Event().wait(0.1)
"""
    source = Path(astroeph.__file__).parent.parent
    for _ in range(4):
        done = subprocess.run(
            [sys.executable, "-c", code], env={**os.environ, "PYTHONPATH": str(source)}
        )
        assert done.returncode == 0


def test_stars_and_own_ayanamshas(eph):
    t = Time.utc(2026)
    spica = astroeph.find_star("Chitra")
    assert spica.name == "Spica"
    assert astroeph.find_star("nothing") is None
    assert len(astroeph.named_stars()) == 1935
    unnamed = astroeph.find_star("61 Cyg")
    assert (unnamed.name, unnamed.bayer) == ("", "61 Cyg")
    p = eph.star_position(spica.star, t, sidereal=LAHIRI)
    near(p.longitude_deg, REFERENCE["spicaLahiri"], "Spica")

    def value(a):
        return astroeph.ayanamsha(a, t).true_deg

    own = {
        Ayanamsha.TRUE_CHITRA: CustomAyanamsha.star(spica.star, 180),
        Ayanamsha.SURYA_SIDDHANTA_CHITRA: CustomAyanamsha.polar_star(spica.star, 180),
        Ayanamsha.RAMAN: CustomAyanamsha.linear(
            zero_year=397, arcsec_per_year=50 + 1 / 3
        ),
    }
    for named, custom in own.items():
        near(value(custom), value(named), named.name, 1e-6)
    custom = CustomAyanamsha.from_value(epoch_jd=2451545, value_deg=20)
    at = Time.julian_date(2451545)
    near(astroeph.ayanamsha(custom, at).mean_deg, 20, "custom", 1e-6)

    assert eph.altitude_azimuth(spica.star, KATHMANDU, t).altitude_deg < 90
    assert len(eph.rise_set(spica.star, KATHMANDU, t, t.add_days(2))) > 6
    later = t.add_days(730)
    eph.occultations(spica.star, t, later)
    eph.occultations_at(Body.VENUS, KATHMANDU, t, later)
    assert eph.heliacal_events(Body.VENUS, KATHMANDU, t, later)


def test_small_body(eph):
    t = Time.utc(2026)
    o = eph.orbit(Body.CERES, t)
    elements = Elements(
        epoch_jd=t.to_julian_date(TimeScale.TDB),
        perihelion_distance_au=o.perihelion_distance_au,
        eccentricity=o.eccentricity,
        inclination_deg=o.inclination_deg,
        node_deg=o.node_deg,
        arg_perihelion_deg=o.arg_perihelion_deg,
        perihelion_time_jd=o.perihelion_time_jd_tdb,
    )
    ceres = eph.small_body(elements, t, t.add_days(100))
    later = t.add_days(60)
    a, b = eph.small_body_position(ceres, later), eph.position(Body.CERES, later)
    near(a.longitude_deg, b.longitude_deg, "Ceres", 1e-4)
    ceres.close()
    with raises(ErrorCode.NULL):
        eph.small_body_position(ceres, later)


def test_houses_and_sky(eph):
    t = Time.utc(2026, 6, 1, 12)
    placidus = HouseSystem.PLACIDUS
    h = eph.houses(KATHMANDU, t, placidus)
    near(astroeph.house_of(h, h.cusps_deg[6]), 7, "house 7")
    assert eph.house_speeds(KATHMANDU, t, placidus).ascendant_deg_day > 100
    assert 1 <= eph.house_position(Body.SUN, KATHMANDU, t, placidus) < 13
    assert 1 <= eph.gauquelin_sector(Body.SUN, KATHMANDU, t) < 37
    near(eph.sidereal_time(t, KATHMANDU.longitude_deg), h.armc_deg, "time", 1e-6)
    assert abs(eph.equation_of_time(t)) < 1000
    assert eph.appearance(Body.VENUS, t).magnitude < -3
    for twilight in Twilight:
        options = RiseSetOptions.twilight(twilight)
        dark = eph.next_rise_set(
            Body.SUN, KATHMANDU, t, RiseSetKind.SET, options=options
        )
        sun = eph.altitude_azimuth(Body.SUN, KATHMANDU, dark.time)
        near(sun.altitude_deg, -6 * (twilight + 1), twilight.name, 1e-3)
    with raises(ErrorCode.OUT_OF_RANGE):
        eph.houses(Place(89.9, 0), t, placidus)
    assert astroeph.body_from_name("true node") == Body.TRUE_NODE
    assert astroeph.body_name(Body.MEAN_NODE) == "Mean Node"
    assert astroeph.body_from_name("apollo") == 20001862
    assert astroeph.body_name(20001862) == "Apollo"
    assert astroeph.house_system_from_name("koch") is HouseSystem.KOCH
    assert astroeph.ayanamsha_from_name("lahiri") is LAHIRI
    assert astroeph.library_version().count(".") == 2

    end = t.add_days(31)
    assert len(eph.closest_and_farthest(Body.MOON, Body.EARTH, t, end)) == 2
    assert eph.node_crossings(Body.MOON, t, end)
    assert eph.latitude_extremes(Body.MOON, t, end)
    assert eph.aspects(Body.MOON, Body.SUN, 120, t, end)
    # The great conjunction of 2020 December 21.
    december = (Time.utc(2020, 12), Time.utc(2021))
    three = [Body.SUN, Body.JUPITER, Body.SATURN]
    [great] = eph.all_aspects(three, [0, 90, 180], *december)
    assert (great.first, great.second, great.angle_deg) == (Body.JUPITER, Body.SATURN, 0)
    assert great.first is Body.JUPITER and great.at.time.to_utc().day == 21
    assert eph.all_aspects([], [0], *december) == eph.all_aspects(three, [], *december) == []
    with raises(ErrorCode.OUT_OF_RANGE):
        eph.all_aspects(three, [181], *december)
    with raises(ErrorCode.BAD_CODE):
        eph.all_aspects([2**40], [0], *december)
    with pytest.raises(TypeError):
        eph.all_aspects(three, ["90"], *december)
    assert eph.longitude_crossings(Body.MOON, 100, t, end)
    again = eph.heliocentric_crossings(Body.EARTH, 10, t, t.add_days(365))[0]
    near(eph.heliocentric_longitude(Body.EARTH, again.time), 10, "Earth", 1e-6)
    new_moon = next(
        e for e in eph.moon_phases(t, end) if e.phase == MoonPhaseKind.NEW
    )
    evening = new_moon.at.time.add_days(1)
    assert eph.crescent(KATHMANDU, evening)
    assert eph.crescent_odeh(KATHMANDU, evening)
    assert eph.solar_eclipse_view(KATHMANDU, t).kind is EclipseKind.NONE
    assert eph.lunar_eclipse_view(t).kind is EclipseKind.NONE
    here = eph.observe(Body.MOON, t, from_=KATHMANDU).position_km
    assert 300_000 < math.hypot(*here) < 420_000


def test_data_and_errors(eph, tmp_path):
    start, end = eph.coverage(Body.MARS)
    assert start.to_local(0).year <= 1850 and end.to_local(0).year >= 2149
    assert eph.coverage(123456) is None
    t, before = Time.utc(2026), Time.local(1200, 1, 1, 0, 0, utc_offset_hours=0)
    with raises(ErrorCode.NO_COVERAGE):
        eph.position(Body.MARS, before)
    with raises(ErrorCode.BAD_CODE):
        eph.position(2000000099, before)
    with raises(ErrorCode.NOT_FINITE):
        eph.position(Body.MARS, Time(math.nan))
    with raises(ErrorCode.IO):
        Engine.load_file(tmp_path / "nothing.aeph")
    with raises(ErrorCode.INVALID_FILE):
        Engine.load_bytes(bytes(10))
    assert eph.positions([], t) == []

    with Engine.load_built_in() as fixed:
        fixed.set_fixed_delta_t(100)
        assert fixed.delta_t(t).seconds == 100
        fixed.set_fixed_delta_t(None)
        assert fixed.delta_t(t) == eph.delta_t(t)
        fixed.set_tidal_acceleration(-25.858)
        with pytest.raises(TypeError):
            copy.copy(fixed)
    fixed.close()
    with raises(ErrorCode.NULL):
        fixed.position(Body.MARS, t)
    for i in range(2000):
        engine = Engine.load_built_in()
        if i % 2:
            engine.close()
    del engine
    gc.collect()


@pytest.mark.skipif("AEPH_FILE" not in os.environ, reason="needs a data file")
def test_data_files():
    path = Path(os.environ["AEPH_FILE"])
    data = path.read_bytes()
    file, memory = Engine.load_file(path), Engine.load_bytes(data)
    assert file.coverage(Body.MARS) == memory.coverage(Body.MARS)
    file.add_bytes(data)
    file.add_file(path)


def test_prepare_beside_queries(eph):
    """One thread prepares while this one asks the same engine."""
    start, end = Time.utc(1961), Time.utc(2011)
    days = [start.add_days(450 * i) for i in range(40)]
    with ThreadPoolExecutor(1) as pool:
        work = pool.submit(eph.prepare, start, end)
        during = [eph.position(Body.MARS, t) for t in days]
        assert work.result() is None
    assert during == [eph.position(Body.MARS, t) for t in days]
    with raises(ErrorCode.OUT_OF_RANGE):
        eph.prepare(end, start)
    with raises(ErrorCode.OUT_OF_RANGE):
        eph.prepare(start, start.add_days(501 * 366))


def test_threads(eph):
    """One engine for all threads; errors stay in the thread they belong to."""

    def work(i):
        if i % 10 == 0:
            with raises(ErrorCode.NO_COVERAGE):
                eph.position(Body.MARS, Time(1000.5))
        return eph.position(Body.MOON, Time.utc(2000).add_days(i)).longitude_deg

    with ThreadPoolExecutor(8) as pool:
        together = list(pool.map(work, range(2000)))
    assert together == [work(i) for i in range(2000)]
