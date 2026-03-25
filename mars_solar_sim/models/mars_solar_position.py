"""Mars solar position calculations.

Computes solar longitude (Ls), solar zenith angle, and solar azimuth
for any location on Mars at any sol and time of sol.

Based on:
- Allison & McEwen (2000) "A post-Pathfinder evaluation of areocentric
  solar coordinates with improved timing recipes for Mars seasonal/diurnal
  climate studies"
- Appelbaum & Flood (1990) "Solar radiation on Mars" NASA TM-102299
"""

import numpy as np
from ..utils.constants import (
    MARS_ECCENTRICITY,
    MARS_OBLIQUITY_RAD,
    MARS_PERIHELION_LS,
    SOLS_PER_MARS_YEAR,
    SOL_HOURS,
)


def solar_longitude(sol: float) -> float:
    """Compute areocentric solar longitude Ls (degrees) from sol number.

    Sol 0 corresponds to Ls = 0 (northern vernal equinox).
    Uses the algorithm from Allison & McEwen (2000).

    Parameters
    ----------
    sol : float
        Sol number within the Mars year (0 to ~668.6).

    Returns
    -------
    float
        Solar longitude Ls in degrees (0-360).
    """
    e = MARS_ECCENTRICITY
    # Mean anomaly (degrees)
    M_deg = 360.0 * (sol / SOLS_PER_MARS_YEAR)
    M = np.radians(M_deg)

    # Equation of center (series expansion for eccentric orbit)
    # True anomaly offset from mean anomaly
    eoc = (
        (2 * e - 0.25 * e**3) * np.sin(M)
        + 1.25 * e**2 * np.sin(2 * M)
        + (13.0 / 12.0) * e**3 * np.sin(3 * M)
    )
    eoc_deg = np.degrees(eoc)

    # Ls relative to perihelion
    # At sol=0, Ls=0. Perihelion occurs at Ls=251.
    # Ls = M + equation_of_center + offset
    # The offset aligns sol 0 with Ls 0
    ls_perihelion = MARS_PERIHELION_LS
    alpha_fms = 0.0  # Ls at sol 0 by definition

    Ls = M_deg + eoc_deg + alpha_fms
    Ls = Ls % 360.0
    return Ls


def sun_mars_distance(Ls: float) -> float:
    """Compute Sun-Mars distance in AU given solar longitude.

    Parameters
    ----------
    Ls : float
        Solar longitude in degrees.

    Returns
    -------
    float
        Distance in AU.
    """
    e = MARS_ECCENTRICITY
    a = 1.52368  # semi-major axis AU

    # True anomaly from Ls
    # Perihelion at Ls = 251 deg
    nu = np.radians(Ls - MARS_PERIHELION_LS)

    r = a * (1 - e**2) / (1 + e * np.cos(nu))
    return r


def solar_declination(Ls: float) -> float:
    """Compute solar declination on Mars (radians).

    Parameters
    ----------
    Ls : float
        Solar longitude in degrees.

    Returns
    -------
    float
        Declination in radians.
    """
    return np.arcsin(np.sin(MARS_OBLIQUITY_RAD) * np.sin(np.radians(Ls)))


def hour_angle(time_of_sol: float) -> float:
    """Compute hour angle from local time of sol.

    Parameters
    ----------
    time_of_sol : float
        Local solar time in hours (0-24.66). Solar noon = SOL_HOURS/2.

    Returns
    -------
    float
        Hour angle in radians. Negative before noon, positive after.
    """
    solar_noon = SOL_HOURS / 2.0
    return np.radians(360.0 / SOL_HOURS * (time_of_sol - solar_noon))


def solar_zenith_angle(latitude_deg: float, Ls: float, time_of_sol: float) -> float:
    """Compute solar zenith angle at a Mars surface location.

    Parameters
    ----------
    latitude_deg : float
        Latitude in degrees (positive = north).
    Ls : float
        Solar longitude in degrees.
    time_of_sol : float
        Local solar time in hours.

    Returns
    -------
    float
        Solar zenith angle in radians. Values > pi/2 mean sun is below horizon.
    """
    lat = np.radians(latitude_deg)
    dec = solar_declination(Ls)
    ha = hour_angle(time_of_sol)

    cos_sza = (
        np.sin(lat) * np.sin(dec)
        + np.cos(lat) * np.cos(dec) * np.cos(ha)
    )
    cos_sza = np.clip(cos_sza, -1.0, 1.0)
    return np.arccos(cos_sza)


def solar_azimuth(latitude_deg: float, Ls: float, time_of_sol: float) -> float:
    """Compute solar azimuth angle (radians from north, clockwise).

    Parameters
    ----------
    latitude_deg : float
        Latitude in degrees.
    Ls : float
        Solar longitude in degrees.
    time_of_sol : float
        Local solar time in hours.

    Returns
    -------
    float
        Azimuth in radians (0=N, pi/2=E, pi=S, 3pi/2=W).
    """
    lat = np.radians(latitude_deg)
    dec = solar_declination(Ls)
    ha = hour_angle(time_of_sol)
    sza = solar_zenith_angle(latitude_deg, Ls, time_of_sol)

    sin_sza = np.sin(sza)
    if isinstance(sin_sza, np.ndarray):
        sin_sza = np.where(sin_sza < 1e-10, 1e-10, sin_sza)
    elif sin_sza < 1e-10:
        return 0.0

    cos_az = (np.sin(dec) - np.cos(sza) * np.sin(lat)) / (sin_sza * np.cos(lat))
    cos_az = np.clip(cos_az, -1.0, 1.0)
    azimuth = np.arccos(cos_az)

    # Correct for afternoon (hour angle > 0 => azimuth > pi)
    if np.isscalar(ha):
        if ha > 0:
            azimuth = 2 * np.pi - azimuth
    else:
        azimuth = np.where(ha > 0, 2 * np.pi - azimuth, azimuth)

    return azimuth


def sunrise_sunset_hour(latitude_deg: float, Ls: float):
    """Compute sunrise and sunset local solar time.

    Parameters
    ----------
    latitude_deg : float
        Latitude in degrees.
    Ls : float
        Solar longitude in degrees.

    Returns
    -------
    tuple[float, float]
        (sunrise_hour, sunset_hour) in local solar time hours.
        Returns (None, None) for polar night.
    """
    lat = np.radians(latitude_deg)
    dec = solar_declination(Ls)

    cos_ha_sunset = -np.tan(lat) * np.tan(dec)

    if cos_ha_sunset < -1.0:
        # Midnight sun
        return 0.0, SOL_HOURS
    elif cos_ha_sunset > 1.0:
        # Polar night
        return None, None

    ha_sunset = np.arccos(cos_ha_sunset)
    half_day_hours = np.degrees(ha_sunset) / (360.0 / SOL_HOURS)

    solar_noon = SOL_HOURS / 2.0
    return solar_noon - half_day_hours, solar_noon + half_day_hours


def extraterrestrial_irradiance(Ls: float) -> float:
    """Top-of-atmosphere irradiance at Mars for a given Ls.

    Parameters
    ----------
    Ls : float
        Solar longitude in degrees.

    Returns
    -------
    float
        Irradiance in W/m^2.
    """
    from ..utils.constants import SOLAR_CONSTANT_1AU
    r = sun_mars_distance(Ls)
    return SOLAR_CONSTANT_1AU / (r ** 2)
