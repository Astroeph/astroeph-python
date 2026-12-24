"""A sidereal (Lahiri) birth chart with sunrise and the next solar eclipse."""

from datetime import datetime
from zoneinfo import ZoneInfo

from astroeph import (
    Ayanamsha,
    Body,
    Engine,
    HouseSystem,
    Place,
    RiseSetKind,
    Time,
    body_name,
    house_of,
)

eph = Engine.load_built_in()
place = Place(latitude_deg=27.7172, longitude_deg=85.324, height_m=1400)
zone = ZoneInfo("Asia/Kathmandu")
birth = Time.from_datetime(datetime(1990, 7, 4, 18, 45, tzinfo=zone))
lahiri = Ayanamsha.LAHIRI

houses = eph.houses(place, birth, HouseSystem.PLACIDUS, sidereal=lahiri)
print(f"Ascendant {houses.ascendant_deg:.4f}")

bodies = [
    Body.SUN,
    Body.MOON,
    Body.MERCURY,
    Body.VENUS,
    Body.MARS,
    Body.JUPITER,
    Body.SATURN,
    Body.TRUE_NODE,
]
positions = eph.positions(bodies, birth, place=place, sidereal=lahiri)
for body, p in zip(bodies, positions):
    house = int(house_of(houses, p.longitude_deg))
    retrograde = "R" if p.is_retrograde else " "
    print(f"{body_name(body):10} {p.longitude_deg:.4f} {retrograde} house {house}")

rise = eph.next_rise_set(Body.SUN, place, birth, RiseSetKind.RISE)
if rise:
    print("Next sunrise", rise.time.to_datetime().astimezone(zone))

eclipse = eph.solar_eclipses(birth, birth.add_days(400))[0]
print("Next solar eclipse", eclipse.greatest.time.to_datetime())
