# AstroEph for Python

[Guide with examples](https://astroeph.com/docs/python) · [All docs](https://astroeph.com/docs) · [Accuracy](https://astroeph.com/accuracy) · [Hosted API](https://astroeph.com/api)

Positions of the Sun, Moon, planets and asteroids from NASA JPL data, houses,
ayanamshas, rising and setting, eclipses and more. Works offline: the data for
1850–2149 are built in.

Python 3.10 and later; no other packages needed. Type hints included.

```python
from astroeph import Ayanamsha, Body, Engine, HouseSystem, Place, Time

eph = Engine.load_built_in()
place = Place(latitude_deg=27.7172, longitude_deg=85.324)
t = Time.local(1990, 7, 4, 18, 45, utc_offset_hours=5.75)

moon = eph.position(Body.MOON, t, sidereal=Ayanamsha.LAHIRI)
print(moon.longitude_deg, moon.is_retrograde)

houses = eph.houses(place, t, HouseSystem.PLACIDUS)
print(houses.ascendant_deg, houses.cusps_deg)
```

A complete chart is in [`examples/birth_chart.py`](examples/birth_chart.py).

## Good to know

- Longitudes are tropical unless you give `sidereal`, and seen from the centre
  of the Earth unless you give `place`.
- For birth times use `Time.from_datetime` with a `ZoneInfo`, which knows
  daylight saving time, or `Time.local` with the clock's offset from UTC.
  `Time.utc` starts in 1961.
- Dates before 15 October 1582 are usually written in the Julian calendar: use
  `Time.calendar` and `to_calendar` for them. All other functions mean the
  Gregorian calendar, in every year.
- Searches that find nothing return `None` or an empty list. Everything else
  that goes wrong raises an `AstroEphError` with a `code` (`ErrorCode`).
- Several threads may use one `Engine` at the same time, and really run
  together, except while one of them adds data, changes Delta T or closes it.
- The first chart in a part of the data takes some milliseconds longer, because
  that part is unpacked then. `eph.prepare(start, end)` does it ahead of time:
  half a second for a century, also in a thread beside your other work.
- `all_aspects` finds the aspects between several bodies at once, much faster than
  `aspects` pair by pair.
- `Engine.load_file` opens a larger data file, or a NASA `.bsp` file.

## Build

Needs Rust, and the `astroeph` and `astroeph-c` repositories beside this one:

```sh
tools/build.sh           # the library for this computer
python -m pytest
pip wheel --no-deps .
```

`_native.py` and `types.py` are written by `tools/update-wrappers.sh` of
`astroeph-c`.

## Author and licence

Written by [Laxman Adhikari](https://github.com/prolaxu).

GNU AGPL v3, or a commercial licence for closed-source products:
[`COMMERCIAL.md`](COMMERCIAL.md). Keep [`NOTICE`](NOTICE) with your app.
