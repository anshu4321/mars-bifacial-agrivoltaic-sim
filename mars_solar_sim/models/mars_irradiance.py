"""Mars surface irradiance model.

Computes direct and diffuse solar irradiance on the Martian surface as a
function of optical depth (tau), solar zenith angle, and surface albedo.

Based on:
- Vicente-Retortillo et al. (2015) "A model to calculate solar radiation
  fluxes on the Martian surface" — parameterization of radiative transfer
  for Mars CO2 atmosphere with dust.
- Appelbaum & Flood (1990) for cross-validation.
"""

import numpy as np
from .mars_solar_position import (
    solar_zenith_angle,
    solar_longitude,
    extraterrestrial_irradiance,
)
from ..utils.constants import ARABIA_TERRA_ALBEDO


def atmospheric_transmittance_direct(tau: float, sza: float) -> float:
    """Direct beam transmittance through Mars dusty atmosphere.

    Uses Beer-Lambert law with effective path length correction for
    the Mars CO2 atmosphere + suspended dust.

    Parameters
    ----------
    tau : float
        Dust optical depth at the surface (column-integrated).
    sza : float
        Solar zenith angle in radians.

    Returns
    -------
    float
        Direct beam transmittance (0-1).
    """
    cos_sza = np.cos(sza)
    if np.isscalar(cos_sza):
        if cos_sza <= 0.01:
            return 0.0
    else:
        cos_sza = np.where(cos_sza <= 0.01, 0.01, cos_sza)

    # Effective air mass for Mars (thinner atmosphere, but dust dominates)
    air_mass = 1.0 / cos_sza

    # Direct transmittance: Beer-Lambert with dust extinction
    # The factor 0.90 accounts for CO2 Rayleigh scattering (small on Mars)
    t_direct = 0.90 * np.exp(-tau * air_mass)
    return np.clip(t_direct, 0.0, 1.0)


def diffuse_fraction(tau: float, sza: float) -> float:
    """Fraction of surface irradiance that is diffuse.

    Parameterization from Vicente-Retortillo et al. (2015).
    As tau increases, diffuse fraction approaches 1.0.

    Parameters
    ----------
    tau : float
        Dust optical depth.
    sza : float
        Solar zenith angle in radians.

    Returns
    -------
    float
        Diffuse fraction (0-1).
    """
    cos_sza = np.cos(sza)
    if np.isscalar(cos_sza):
        if cos_sza <= 0.01:
            return 1.0
    else:
        cos_sza = np.where(cos_sza <= 0.01, 0.01, cos_sza)

    # Empirical fit: diffuse fraction increases with tau
    # At tau=0.3 (clear): ~25% diffuse
    # At tau=1.0 (hazy): ~65% diffuse
    # At tau=3+ (storm): ~95%+ diffuse
    fd = 1.0 - np.exp(-0.75 * tau / cos_sza)
    # Clamp and apply minimum diffuse (Mars atmosphere always has some scattering)
    fd = np.clip(fd, 0.10, 1.0)
    return fd


def surface_irradiance(
    tau: float,
    sza: float,
    Ls: float,
    albedo: float = ARABIA_TERRA_ALBEDO,
):
    """Compute global horizontal irradiance (GHI) on Mars surface.

    Splits into direct normal (DNI), diffuse horizontal (DHI), and GHI.

    Parameters
    ----------
    tau : float
        Dust optical depth.
    sza : float
        Solar zenith angle in radians.
    Ls : float
        Solar longitude in degrees (for distance correction).
    albedo : float
        Surface albedo.

    Returns
    -------
    dict
        Keys: 'ghi', 'dni', 'dhi', 'direct_horizontal', 'diffuse_fraction'
        All irradiance values in W/m^2.
    """
    cos_sza = np.cos(sza)

    # Sun below horizon
    if np.isscalar(cos_sza):
        if cos_sza <= 0.0:
            return {
                "ghi": 0.0, "dni": 0.0, "dhi": 0.0,
                "direct_horizontal": 0.0, "diffuse_fraction": 1.0,
            }

    # Top-of-atmosphere irradiance
    I_toa = extraterrestrial_irradiance(Ls)

    # Direct beam transmittance
    t_dir = atmospheric_transmittance_direct(tau, sza)

    # Direct normal irradiance (perpendicular to beam)
    dni = I_toa * t_dir

    # Direct on horizontal surface
    direct_h = dni * cos_sza

    # Total atmospheric transmittance (direct + forward-scattered)
    # Mars dust has strong forward scattering (single scattering albedo ~0.92)
    # Total transmittance is higher than direct alone
    omega = 0.92  # single scattering albedo of Mars dust
    g_asym = 0.63  # asymmetry parameter

    # Parameterized total transmittance (Vicente-Retortillo approach)
    # Accounts for multiple scattering in dusty atmosphere
    air_mass = 1.0 / np.where(cos_sza > 0.01, cos_sza, 0.01) if not np.isscalar(cos_sza) else (1.0 / max(cos_sza, 0.01))
    tau_eff = tau * (1.0 - omega * g_asym)  # effective extinction
    t_total = np.exp(-tau_eff * air_mass) + omega * (1 - np.exp(-tau * air_mass)) * 0.5

    # Global horizontal irradiance
    ghi = I_toa * t_total * cos_sza

    # Account for surface-atmosphere multiple reflections (backscattering)
    # Mars atmosphere reflects some ground-reflected light back down
    atm_backscatter = 0.1 * tau  # rough parameterization
    atm_backscatter = np.clip(atm_backscatter, 0.0, 0.3)
    ghi = ghi * (1 + albedo * atm_backscatter)

    # Enforce non-negative
    ghi = np.maximum(ghi, 0.0)
    direct_h = np.minimum(direct_h, ghi)

    # Diffuse = GHI - direct horizontal
    dhi = np.maximum(ghi - direct_h, 0.0)

    fd = diffuse_fraction(tau, sza)

    return {
        "ghi": ghi,
        "dni": dni,
        "dhi": dhi,
        "direct_horizontal": direct_h,
        "diffuse_fraction": fd,
    }


def daily_irradiance_profile(
    latitude_deg: float,
    sol: float,
    tau: float,
    time_resolution_hours: float = 0.5,
    albedo: float = ARABIA_TERRA_ALBEDO,
):
    """Compute irradiance over a full sol at a given location.

    Parameters
    ----------
    latitude_deg : float
        Site latitude in degrees.
    sol : float
        Sol number in Mars year.
    tau : float
        Dust optical depth.
    time_resolution_hours : float
        Time step in hours.
    albedo : float
        Surface albedo.

    Returns
    -------
    dict
        Keys: 'time_hours', 'ghi', 'dni', 'dhi', 'sza_deg'
        Arrays of values over the sol.
    """
    from ..utils.constants import SOL_HOURS

    Ls = solar_longitude(sol)
    times = np.arange(0, SOL_HOURS, time_resolution_hours)

    ghi_arr = np.zeros_like(times)
    dni_arr = np.zeros_like(times)
    dhi_arr = np.zeros_like(times)
    sza_arr = np.zeros_like(times)

    for i, t in enumerate(times):
        sza = solar_zenith_angle(latitude_deg, Ls, t)
        sza_arr[i] = np.degrees(sza)

        irr = surface_irradiance(tau, sza, Ls, albedo)
        ghi_arr[i] = irr["ghi"]
        dni_arr[i] = irr["dni"]
        dhi_arr[i] = irr["dhi"]

    return {
        "time_hours": times,
        "ghi": ghi_arr,
        "dni": dni_arr,
        "dhi": dhi_arr,
        "sza_deg": sza_arr,
        "Ls": Ls,
    }
