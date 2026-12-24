# Written by tools/generate.py of astroeph-c: do not edit.

from ctypes import (
    POINTER,
    Structure,
    c_char_p,
    c_double,
    c_int32,
    c_size_t,
    c_uint8,
    c_void_p,
)

# The number that aeph_interface() of the matching compiled library returns.
INTERFACE = 1838789185


class Time(Structure):
    _fields_ = [
        ("jd1", c_double),
        ("jd2", c_double),
    ]


class DateTime(Structure):
    _fields_ = [
        ("second", c_double),
        ("year", c_int32),
        ("month", c_int32),
        ("day", c_int32),
        ("hour", c_int32),
        ("minute", c_int32),
        ("reserved", c_int32),
    ]


class DeltaT(Structure):
    _fields_ = [
        ("seconds", c_double),
        ("uncertainty_s", c_double),
        ("source", c_int32),
        ("reserved", c_int32),
    ]


class Place(Structure):
    _fields_ = [
        ("latitude_deg", c_double),
        ("longitude_deg", c_double),
        ("height_m", c_double),
    ]


class Star(Structure):
    _fields_ = [
        ("ra_deg", c_double),
        ("dec_deg", c_double),
        ("epoch_jd", c_double),
        ("pm_ra_mas_yr", c_double),
        ("pm_dec_mas_yr", c_double),
        ("parallax_mas", c_double),
        ("radial_velocity_km_s", c_double),
    ]


class NamedStar(Structure):
    _fields_ = [
        ("star", Star),
        ("magnitude", c_double),
        ("catalogue", c_int32),
        ("reserved", c_int32),
        ("name", c_uint8 * 32),
        ("bayer", c_uint8 * 16),
    ]


class Constellation(Structure):
    _fields_ = [
        ("name", c_uint8 * 24),
        ("abbreviation", c_uint8 * 8),
    ]


class Zodiac(Structure):
    _fields_ = [
        ("kind", c_int32),
        ("reserved", c_int32),
        ("epoch", c_double),
        ("value", c_double),
        ("star", Star),
    ]


class Position(Structure):
    _fields_ = [
        ("longitude_deg", c_double),
        ("latitude_deg", c_double),
        ("distance_au", c_double),
        ("longitude_speed_deg_day", c_double),
        ("latitude_speed_deg_day", c_double),
        ("distance_speed_au_day", c_double),
        ("right_ascension_deg", c_double),
        ("declination_deg", c_double),
        ("right_ascension_speed_deg_day", c_double),
        ("declination_speed_deg_day", c_double),
        ("is_retrograde", c_int32),
        ("reserved", c_int32),
    ]


class Houses(Structure):
    _fields_ = [
        ("cusps_deg", c_double * 12),
        ("ascendant_deg", c_double),
        ("mc_deg", c_double),
        ("armc_deg", c_double),
        ("vertex_deg", c_double),
        ("east_point_deg", c_double),
        ("obliquity_deg", c_double),
    ]


class HouseSpeeds(Structure):
    _fields_ = [
        ("cusps_deg_day", c_double * 12),
        ("ascendant_deg_day", c_double),
        ("mc_deg_day", c_double),
        ("armc_deg_day", c_double),
        ("vertex_deg_day", c_double),
        ("east_point_deg_day", c_double),
    ]


class AyanamshaValue(Structure):
    _fields_ = [
        ("mean_deg", c_double),
        ("true_deg", c_double),
    ]


class State(Structure):
    _fields_ = [
        ("position_km", c_double * 3),
        ("velocity_km_s", c_double * 3),
        ("longitude_deg", c_double),
        ("latitude_deg", c_double),
        ("distance_au", c_double),
    ]


class Horizontal(Structure):
    _fields_ = [
        ("altitude_deg", c_double),
        ("azimuth_deg", c_double),
        ("hour_angle_deg", c_double),
        ("distance_km", c_double),
    ]


class Appearance(Structure):
    _fields_ = [
        ("phase_angle_deg", c_double),
        ("illuminated_fraction", c_double),
        ("elongation_deg", c_double),
        ("sun_distance_au", c_double),
        ("earth_distance_au", c_double),
        ("magnitude", c_double),
        ("saturn_globe_magnitude", c_double),
        ("angular_diameter_arcsec", c_double),
    ]


class EventTime(Structure):
    _fields_ = [
        ("time", Time),
        ("ut_uncertainty_s", c_double),
    ]


class Ingress(Structure):
    _fields_ = [
        ("at", EventTime),
        ("division", c_int32),
        ("is_direct", c_int32),
    ]


class Station(Structure):
    _fields_ = [
        ("at", EventTime),
        ("longitude_deg", c_double),
        ("is_turning_retrograde", c_int32),
        ("reserved", c_int32),
    ]


class Aspect(Structure):
    _fields_ = [
        ("at", EventTime),
        ("first", c_int32),
        ("second", c_int32),
        ("angle_deg", c_double),
    ]


class MoonPhase(Structure):
    _fields_ = [
        ("at", EventTime),
        ("phase", c_int32),
        ("reserved", c_int32),
    ]


class Season(Structure):
    _fields_ = [
        ("at", EventTime),
        ("season", c_int32),
        ("reserved", c_int32),
    ]


class DistanceExtreme(Structure):
    _fields_ = [
        ("at", EventTime),
        ("distance_km", c_double),
        ("is_farthest", c_int32),
        ("reserved", c_int32),
    ]


class LatitudeEvent(Structure):
    _fields_ = [
        ("at", EventTime),
        ("longitude_deg", c_double),
        ("latitude_deg", c_double),
        ("is_north", c_int32),
        ("reserved", c_int32),
    ]


class RiseSetOptions(Structure):
    _fields_ = [
        ("refraction", c_int32),
        ("limb", c_int32),
        ("horizon_altitude_deg", c_double),
        ("pressure_hpa", c_double),
        ("temperature_c", c_double),
    ]


class RiseSetEvent(Structure):
    _fields_ = [
        ("time", Time),
        ("horizontal", Horizontal),
        ("kind", c_int32),
        ("reserved", c_int32),
    ]


class EclipsePhase(Structure):
    _fields_ = [
        ("begin", EventTime),
        ("end", EventTime),
    ]


class SolarEclipse(Structure):
    _fields_ = [
        ("greatest", EventTime),
        ("partial", EclipsePhase),
        ("central_line", EclipsePhase),
        ("gamma", c_double),
        ("magnitude", c_double),
        ("kind", c_int32),
        ("saros", c_int32),
        ("is_central", c_int32),
        ("has_central_line", c_int32),
    ]


class LocalSolarEclipse(Structure):
    _fields_ = [
        ("maximum", EventTime),
        ("partial", EclipsePhase),
        ("central", EclipsePhase),
        ("magnitude", c_double),
        ("obscuration", c_double),
        ("sun_altitude_deg", c_double),
        ("kind", c_int32),
        ("saros", c_int32),
        ("has_central", c_int32),
        ("reserved", c_int32),
    ]


class SolarEclipseView(Structure):
    _fields_ = [
        ("magnitude", c_double),
        ("obscuration", c_double),
        ("diameter_ratio", c_double),
        ("separation_deg", c_double),
        ("sun_altitude_deg", c_double),
        ("sun_azimuth_deg", c_double),
        ("kind", c_int32),
        ("reserved", c_int32),
    ]


class CentralPoint(Structure):
    _fields_ = [
        ("latitude_deg", c_double),
        ("longitude_deg", c_double),
        ("sun_altitude_deg", c_double),
        ("path_width_km", c_double),
        ("is_total", c_int32),
        ("reserved", c_int32),
    ]


class PathLimit(Structure):
    _fields_ = [
        ("latitude_deg", c_double),
        ("longitude_deg", c_double),
        ("sun_altitude_deg", c_double),
    ]


class PathLimits(Structure):
    _fields_ = [
        ("north", PathLimit),
        ("south", PathLimit),
        ("has_north", c_int32),
        ("has_south", c_int32),
        ("is_total", c_int32),
        ("reserved", c_int32),
    ]


class LunarEclipse(Structure):
    _fields_ = [
        ("greatest", EventTime),
        ("penumbral", EclipsePhase),
        ("partial", EclipsePhase),
        ("total", EclipsePhase),
        ("umbral_magnitude", c_double),
        ("penumbral_magnitude", c_double),
        ("kind", c_int32),
        ("saros", c_int32),
        ("has_partial", c_int32),
        ("has_total", c_int32),
    ]


class LocalLunarEclipse(Structure):
    _fields_ = [
        ("eclipse", LunarEclipse),
        ("moon_altitude_deg", c_double),
        ("moonrise", Time),
        ("moonset", Time),
        ("is_visible", c_int32),
        ("has_moonrise", c_int32),
        ("has_moonset", c_int32),
        ("reserved", c_int32),
    ]


class LunarEclipseView(Structure):
    _fields_ = [
        ("umbral_magnitude", c_double),
        ("penumbral_magnitude", c_double),
        ("separation_deg", c_double),
        ("kind", c_int32),
        ("reserved", c_int32),
    ]


class Occultation(Structure):
    _fields_ = [
        ("greatest", EventTime),
        ("gamma", c_double),
    ]


class Transit(Structure):
    _fields_ = [
        ("greatest", EventTime),
        ("exterior", EclipsePhase),
        ("interior", EclipsePhase),
        ("separation_arcsec", c_double),
        ("separation_sun_radii", c_double),
        ("has_interior", c_int32),
        ("reserved", c_int32),
    ]


class LocalTransit(Structure):
    _fields_ = [
        ("transit", Transit),
        ("sun_altitude_begin_deg", c_double),
        ("sun_altitude_deg", c_double),
        ("sun_altitude_end_deg", c_double),
        ("is_visible", c_int32),
        ("reserved", c_int32),
    ]


class LocalOccultation(Structure):
    _fields_ = [
        ("maximum", EventTime),
        ("disappearance", EventTime),
        ("reappearance", EventTime),
        ("min_separation_moon_radii", c_double),
        ("moon_altitude_deg", c_double),
        ("sun_altitude_deg", c_double),
        ("is_central", c_int32),
        ("has_disappearance", c_int32),
        ("has_reappearance", c_int32),
        ("reserved", c_int32),
    ]


class HeliacalEvent(Structure):
    _fields_ = [
        ("at", EventTime),
        ("sun_altitude_deg", c_double),
        ("kind", c_int32),
        ("reserved", c_int32),
    ]


class Crescent(Structure):
    _fields_ = [
        ("sun_event", Time),
        ("moon_event", Time),
        ("best_time", Time),
        ("lag_minutes", c_double),
        ("arcl_deg", c_double),
        ("arcv_deg", c_double),
        ("daz_deg", c_double),
        ("width_arcmin", c_double),
        ("q", c_double),
        ("category", c_int32),
        ("reserved", c_int32),
    ]


class CrescentOdeh(Structure):
    _fields_ = [
        ("time", Time),
        ("arcv_deg", c_double),
        ("daz_deg", c_double),
        ("arcl_deg", c_double),
        ("width_arcmin", c_double),
        ("v", c_double),
        ("zone", c_int32),
        ("reserved", c_int32),
    ]


class Orbit(Structure):
    _fields_ = [
        ("semi_major_axis_au", c_double),
        ("eccentricity", c_double),
        ("inclination_deg", c_double),
        ("node_deg", c_double),
        ("arg_perihelion_deg", c_double),
        ("perihelion_longitude_deg", c_double),
        ("mean_anomaly_deg", c_double),
        ("true_anomaly_deg", c_double),
        ("mean_longitude_deg", c_double),
        ("mean_motion_deg_day", c_double),
        ("period_days", c_double),
        ("perihelion_distance_au", c_double),
        ("aphelion_distance_au", c_double),
        ("perihelion_time_jd_tdb", c_double),
    ]


class Elements(Structure):
    _fields_ = [
        ("epoch_jd", c_double),
        ("q_au", c_double),
        ("eccentricity", c_double),
        ("i_deg", c_double),
        ("node_deg", c_double),
        ("peri_deg", c_double),
        ("tp_jd", c_double),
    ]


def declare(library, code, date_part):
    """Tells ctypes what every function takes and returns. `code` and `date_part`
    are for whole numbers: c_int32 would cut large ones."""
    library.aeph_alloc.restype = c_void_p
    library.aeph_alloc.argtypes = [c_size_t]
    library.aeph_free.restype = None
    library.aeph_free.argtypes = [c_void_p]
    library.aeph_last_error.restype = c_int32
    library.aeph_last_error.argtypes = [c_void_p, c_size_t]
    library.aeph_version.restype = c_int32
    library.aeph_version.argtypes = [c_void_p, c_size_t]
    library.aeph_interface.restype = c_int32
    library.aeph_interface.argtypes = []
    library.aeph_load_built_in.restype = c_int32
    library.aeph_load_built_in.argtypes = [POINTER(c_void_p)]
    library.aeph_load_file.restype = c_int32
    library.aeph_load_file.argtypes = [c_char_p, POINTER(c_void_p)]
    library.aeph_load_bytes.restype = c_int32
    library.aeph_load_bytes.argtypes = [POINTER(c_uint8), c_size_t, POINTER(c_void_p)]
    library.aeph_add_file.restype = c_int32
    library.aeph_add_file.argtypes = [c_void_p, c_char_p]
    library.aeph_add_bytes.restype = c_int32
    library.aeph_add_bytes.argtypes = [c_void_p, POINTER(c_uint8), c_size_t]
    library.aeph_close.restype = None
    library.aeph_close.argtypes = [c_void_p]
    library.aeph_set_fixed_delta_t.restype = c_int32
    library.aeph_set_fixed_delta_t.argtypes = [c_void_p, c_double]
    library.aeph_set_tidal_acceleration.restype = c_int32
    library.aeph_set_tidal_acceleration.argtypes = [c_void_p, c_double]
    library.aeph_reset_delta_t.restype = c_int32
    library.aeph_reset_delta_t.argtypes = [c_void_p]
    library.aeph_get_delta_t.restype = c_int32
    library.aeph_get_delta_t.argtypes = [c_void_p, POINTER(Time), POINTER(DeltaT)]
    library.aeph_prepare.restype = c_int32
    library.aeph_prepare.argtypes = [c_void_p, POINTER(Time), POINTER(Time)]
    library.aeph_coverage.restype = c_int32
    library.aeph_coverage.argtypes = [c_void_p, code, POINTER(Time), POINTER(Time)]
    library.aeph_time_from_utc.restype = c_int32
    library.aeph_time_from_utc.argtypes = [
        date_part,
        date_part,
        date_part,
        date_part,
        date_part,
        c_double,
        POINTER(Time),
    ]
    library.aeph_time_from_local.restype = c_int32
    library.aeph_time_from_local.argtypes = [
        date_part,
        date_part,
        date_part,
        date_part,
        date_part,
        c_double,
        c_double,
        POINTER(Time),
    ]
    library.aeph_time_from_calendar.restype = c_int32
    library.aeph_time_from_calendar.argtypes = [
        code,
        date_part,
        date_part,
        date_part,
        date_part,
        date_part,
        c_double,
        code,
        POINTER(Time),
    ]
    library.aeph_time_from_jd.restype = c_int32
    library.aeph_time_from_jd.argtypes = [code, c_double, c_double, POINTER(Time)]
    library.aeph_time_add_seconds.restype = c_int32
    library.aeph_time_add_seconds.argtypes = [POINTER(Time), c_double, POINTER(Time)]
    library.aeph_time_to_utc.restype = c_int32
    library.aeph_time_to_utc.argtypes = [POINTER(Time), POINTER(DateTime)]
    library.aeph_time_to_local.restype = c_int32
    library.aeph_time_to_local.argtypes = [POINTER(Time), c_double, POINTER(DateTime)]
    library.aeph_time_to_calendar.restype = c_int32
    library.aeph_time_to_calendar.argtypes = [
        POINTER(Time),
        code,
        code,
        POINTER(DateTime),
    ]
    library.aeph_time_to_jd.restype = c_int32
    library.aeph_time_to_jd.argtypes = [
        POINTER(Time),
        code,
        POINTER(c_double),
        POINTER(c_double),
    ]
    library.aeph_date_to_jd.restype = c_int32
    library.aeph_date_to_jd.argtypes = [
        date_part,
        date_part,
        date_part,
        code,
        POINTER(c_double),
    ]
    library.aeph_jd_to_date.restype = c_int32
    library.aeph_jd_to_date.argtypes = [c_double, c_double, code, POINTER(DateTime)]
    library.aeph_positions.restype = c_int32
    library.aeph_positions.argtypes = [
        c_void_p,
        POINTER(c_int32),
        c_size_t,
        POINTER(Time),
        POINTER(Place),
        POINTER(Zodiac),
        POINTER(Position),
    ]
    library.aeph_get_position.restype = c_int32
    library.aeph_get_position.argtypes = [
        c_void_p,
        code,
        POINTER(Time),
        POINTER(Place),
        POINTER(Zodiac),
        POINTER(Position),
    ]
    library.aeph_observe.restype = c_int32
    library.aeph_observe.argtypes = [
        c_void_p,
        code,
        code,
        POINTER(Time),
        code,
        code,
        POINTER(State),
    ]
    library.aeph_observe_at.restype = c_int32
    library.aeph_observe_at.argtypes = [
        c_void_p,
        code,
        POINTER(Place),
        POINTER(Time),
        code,
        code,
        POINTER(State),
    ]
    library.aeph_heliocentric_longitude.restype = c_int32
    library.aeph_heliocentric_longitude.argtypes = [
        c_void_p,
        code,
        POINTER(Time),
        POINTER(Zodiac),
        POINTER(c_double),
    ]
    library.aeph_get_appearance.restype = c_int32
    library.aeph_get_appearance.argtypes = [
        c_void_p,
        code,
        POINTER(Time),
        POINTER(Appearance),
    ]
    library.aeph_get_orbit.restype = c_int32
    library.aeph_get_orbit.argtypes = [
        c_void_p,
        code,
        POINTER(Time),
        code,
        POINTER(Orbit),
    ]
    library.aeph_get_houses.restype = c_int32
    library.aeph_get_houses.argtypes = [
        c_void_p,
        POINTER(Place),
        POINTER(Time),
        code,
        POINTER(Zodiac),
        POINTER(Houses),
    ]
    library.aeph_get_house_speeds.restype = c_int32
    library.aeph_get_house_speeds.argtypes = [
        c_void_p,
        POINTER(Place),
        POINTER(Time),
        code,
        POINTER(Zodiac),
        POINTER(HouseSpeeds),
    ]
    library.aeph_house_of.restype = c_int32
    library.aeph_house_of.argtypes = [POINTER(Houses), c_double, POINTER(c_double)]
    library.aeph_house_position.restype = c_int32
    library.aeph_house_position.argtypes = [
        c_void_p,
        code,
        POINTER(Place),
        POINTER(Time),
        code,
        POINTER(c_double),
    ]
    library.aeph_gauquelin_sector.restype = c_int32
    library.aeph_gauquelin_sector.argtypes = [
        c_void_p,
        code,
        POINTER(Place),
        POINTER(Time),
        POINTER(c_double),
    ]
    library.aeph_get_ayanamsha.restype = c_int32
    library.aeph_get_ayanamsha.argtypes = [
        POINTER(Zodiac),
        POINTER(Time),
        POINTER(AyanamshaValue),
    ]
    library.aeph_sidereal_time.restype = c_int32
    library.aeph_sidereal_time.argtypes = [
        c_void_p,
        POINTER(Time),
        c_double,
        POINTER(c_double),
    ]
    library.aeph_equation_of_time.restype = c_int32
    library.aeph_equation_of_time.argtypes = [
        c_void_p,
        POINTER(Time),
        POINTER(c_double),
    ]
    library.aeph_star_count.restype = c_int32
    library.aeph_star_count.argtypes = []
    library.aeph_star_at.restype = c_int32
    library.aeph_star_at.argtypes = [code, POINTER(NamedStar)]
    library.aeph_find_star.restype = c_int32
    library.aeph_find_star.argtypes = [c_char_p, POINTER(NamedStar)]
    library.aeph_get_constellation.restype = c_int32
    library.aeph_get_constellation.argtypes = [
        c_void_p,
        code,
        POINTER(Time),
        POINTER(Place),
        POINTER(Constellation),
    ]
    library.aeph_find_constellation.restype = c_int32
    library.aeph_find_constellation.argtypes = [
        c_double,
        c_double,
        POINTER(Constellation),
    ]
    library.aeph_star_position.restype = c_int32
    library.aeph_star_position.argtypes = [
        c_void_p,
        POINTER(Star),
        POINTER(Time),
        POINTER(Place),
        POINTER(Zodiac),
        POINTER(Position),
    ]
    library.aeph_small_body_open.restype = c_int32
    library.aeph_small_body_open.argtypes = [
        c_void_p,
        POINTER(Elements),
        POINTER(Time),
        POINTER(Time),
        POINTER(c_void_p),
    ]
    library.aeph_small_body_close.restype = None
    library.aeph_small_body_close.argtypes = [c_void_p]
    library.aeph_small_body_position.restype = c_int32
    library.aeph_small_body_position.argtypes = [
        c_void_p,
        c_void_p,
        POINTER(Time),
        POINTER(Place),
        POINTER(Zodiac),
        POINTER(Position),
    ]
    library.aeph_body_name.restype = c_int32
    library.aeph_body_name.argtypes = [code, c_void_p, c_size_t]
    library.aeph_body_from_name.restype = c_int32
    library.aeph_body_from_name.argtypes = [c_char_p, POINTER(c_int32)]
    library.aeph_house_system_name.restype = c_int32
    library.aeph_house_system_name.argtypes = [code, c_void_p, c_size_t]
    library.aeph_house_system_from_name.restype = c_int32
    library.aeph_house_system_from_name.argtypes = [c_char_p, POINTER(c_int32)]
    library.aeph_ayanamsha_name.restype = c_int32
    library.aeph_ayanamsha_name.argtypes = [code, c_void_p, c_size_t]
    library.aeph_ayanamsha_from_name.restype = c_int32
    library.aeph_ayanamsha_from_name.argtypes = [c_char_p, POINTER(c_int32)]
    library.aeph_ingresses.restype = c_int32
    library.aeph_ingresses.argtypes = [
        c_void_p,
        code,
        c_double,
        POINTER(Time),
        POINTER(Time),
        POINTER(Zodiac),
        POINTER(POINTER(Ingress)),
        POINTER(c_size_t),
    ]
    library.aeph_longitude_crossings.restype = c_int32
    library.aeph_longitude_crossings.argtypes = [
        c_void_p,
        code,
        c_double,
        POINTER(Time),
        POINTER(Time),
        POINTER(Zodiac),
        POINTER(POINTER(EventTime)),
        POINTER(c_size_t),
    ]
    library.aeph_heliocentric_crossings.restype = c_int32
    library.aeph_heliocentric_crossings.argtypes = [
        c_void_p,
        code,
        c_double,
        POINTER(Time),
        POINTER(Time),
        POINTER(Zodiac),
        POINTER(POINTER(EventTime)),
        POINTER(c_size_t),
    ]
    library.aeph_aspects.restype = c_int32
    library.aeph_aspects.argtypes = [
        c_void_p,
        code,
        code,
        c_double,
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(EventTime)),
        POINTER(c_size_t),
    ]
    library.aeph_all_aspects.restype = c_int32
    library.aeph_all_aspects.argtypes = [
        c_void_p,
        POINTER(c_int32),
        c_size_t,
        POINTER(c_double),
        c_size_t,
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(Aspect)),
        POINTER(c_size_t),
    ]
    library.aeph_moon_phases.restype = c_int32
    library.aeph_moon_phases.argtypes = [
        c_void_p,
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(MoonPhase)),
        POINTER(c_size_t),
    ]
    library.aeph_seasons.restype = c_int32
    library.aeph_seasons.argtypes = [
        c_void_p,
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(Season)),
        POINTER(c_size_t),
    ]
    library.aeph_stations.restype = c_int32
    library.aeph_stations.argtypes = [
        c_void_p,
        code,
        POINTER(Time),
        POINTER(Time),
        POINTER(Zodiac),
        POINTER(POINTER(Station)),
        POINTER(c_size_t),
    ]
    library.aeph_closest_and_farthest.restype = c_int32
    library.aeph_closest_and_farthest.argtypes = [
        c_void_p,
        code,
        code,
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(DistanceExtreme)),
        POINTER(c_size_t),
    ]
    library.aeph_node_crossings.restype = c_int32
    library.aeph_node_crossings.argtypes = [
        c_void_p,
        code,
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(LatitudeEvent)),
        POINTER(c_size_t),
    ]
    library.aeph_latitude_extremes.restype = c_int32
    library.aeph_latitude_extremes.argtypes = [
        c_void_p,
        code,
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(LatitudeEvent)),
        POINTER(c_size_t),
    ]
    library.aeph_twilight_options.restype = c_int32
    library.aeph_twilight_options.argtypes = [code, POINTER(RiseSetOptions)]
    library.aeph_next_rise_set.restype = c_int32
    library.aeph_next_rise_set.argtypes = [
        c_void_p,
        code,
        POINTER(Place),
        POINTER(Time),
        code,
        POINTER(RiseSetOptions),
        POINTER(RiseSetEvent),
    ]
    library.aeph_rise_set.restype = c_int32
    library.aeph_rise_set.argtypes = [
        c_void_p,
        code,
        POINTER(Star),
        POINTER(Place),
        POINTER(Time),
        POINTER(Time),
        POINTER(RiseSetOptions),
        POINTER(POINTER(RiseSetEvent)),
        POINTER(c_size_t),
    ]
    library.aeph_altitude_azimuth.restype = c_int32
    library.aeph_altitude_azimuth.argtypes = [
        c_void_p,
        code,
        POINTER(Star),
        POINTER(Place),
        POINTER(Time),
        POINTER(Horizontal),
    ]
    library.aeph_solar_eclipses.restype = c_int32
    library.aeph_solar_eclipses.argtypes = [
        c_void_p,
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(SolarEclipse)),
        POINTER(c_size_t),
    ]
    library.aeph_solar_eclipses_at.restype = c_int32
    library.aeph_solar_eclipses_at.argtypes = [
        c_void_p,
        POINTER(Place),
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(LocalSolarEclipse)),
        POINTER(c_size_t),
    ]
    library.aeph_get_solar_eclipse_view.restype = c_int32
    library.aeph_get_solar_eclipse_view.argtypes = [
        c_void_p,
        POINTER(Place),
        POINTER(Time),
        POINTER(SolarEclipseView),
    ]
    library.aeph_solar_eclipse_center.restype = c_int32
    library.aeph_solar_eclipse_center.argtypes = [
        c_void_p,
        POINTER(Time),
        POINTER(CentralPoint),
    ]
    library.aeph_solar_eclipse_limits.restype = c_int32
    library.aeph_solar_eclipse_limits.argtypes = [
        c_void_p,
        POINTER(Time),
        POINTER(PathLimits),
    ]
    library.aeph_lunar_eclipses.restype = c_int32
    library.aeph_lunar_eclipses.argtypes = [
        c_void_p,
        POINTER(Time),
        POINTER(Time),
        code,
        POINTER(POINTER(LunarEclipse)),
        POINTER(c_size_t),
    ]
    library.aeph_lunar_eclipses_at.restype = c_int32
    library.aeph_lunar_eclipses_at.argtypes = [
        c_void_p,
        POINTER(Place),
        POINTER(Time),
        POINTER(Time),
        code,
        POINTER(POINTER(LocalLunarEclipse)),
        POINTER(c_size_t),
    ]
    library.aeph_get_lunar_eclipse_view.restype = c_int32
    library.aeph_get_lunar_eclipse_view.argtypes = [
        c_void_p,
        POINTER(Time),
        code,
        POINTER(LunarEclipseView),
    ]
    library.aeph_occultations.restype = c_int32
    library.aeph_occultations.argtypes = [
        c_void_p,
        code,
        POINTER(Star),
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(Occultation)),
        POINTER(c_size_t),
    ]
    library.aeph_occultations_at.restype = c_int32
    library.aeph_occultations_at.argtypes = [
        c_void_p,
        code,
        POINTER(Star),
        POINTER(Place),
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(LocalOccultation)),
        POINTER(c_size_t),
    ]
    library.aeph_transits.restype = c_int32
    library.aeph_transits.argtypes = [
        c_void_p,
        code,
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(Transit)),
        POINTER(c_size_t),
    ]
    library.aeph_transits_at.restype = c_int32
    library.aeph_transits_at.argtypes = [
        c_void_p,
        code,
        POINTER(Place),
        POINTER(Time),
        POINTER(Time),
        POINTER(POINTER(LocalTransit)),
        POINTER(c_size_t),
    ]
    library.aeph_heliacal_events.restype = c_int32
    library.aeph_heliacal_events.argtypes = [
        c_void_p,
        code,
        POINTER(Star),
        POINTER(Place),
        POINTER(Time),
        POINTER(Time),
        c_double,
        POINTER(POINTER(HeliacalEvent)),
        POINTER(c_size_t),
    ]
    library.aeph_get_crescent.restype = c_int32
    library.aeph_get_crescent.argtypes = [
        c_void_p,
        POINTER(Place),
        POINTER(Time),
        code,
        POINTER(Crescent),
    ]
    library.aeph_get_crescent_odeh.restype = c_int32
    library.aeph_get_crescent_odeh.argtypes = [
        c_void_p,
        POINTER(Place),
        POINTER(Time),
        code,
        POINTER(CrescentOdeh),
    ]
