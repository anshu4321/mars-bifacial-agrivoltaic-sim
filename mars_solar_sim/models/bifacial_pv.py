"""Bifacial photovoltaic panel performance model for Mars.

Computes energy output for bifacial panels at arbitrary tilt, azimuth,
and height above the Martian surface. Accounts for:
- Front-side: direct beam + sky diffuse on tilted surface
- Rear-side: ground-reflected irradiance (albedo-dependent)
- Temperature correction (Mars cold = efficiency boost)
- Soiling losses (via external soiling model)

Based on view-factor approach for bifacial irradiance estimation.
"""

import numpy as np
from ..utils.constants import (
    PV_EFFICIENCY_STC,
    PV_TEMP_COEFF,
    PV_BIFACIALITY_FACTOR,
    PV_STC_TEMP_K,
    ARABIA_TERRA_ALBEDO,
)


def angle_of_incidence(
    panel_tilt_rad: float,
    panel_azimuth_rad: float,
    solar_zenith_rad: float,
    solar_azimuth_rad: float,
) -> float:
    """Angle of incidence of direct beam on tilted panel surface.

    Parameters
    ----------
    panel_tilt_rad : float
        Panel tilt from horizontal (0=flat, pi/2=vertical) in radians.
    panel_azimuth_rad : float
        Panel facing direction (0=N, pi/2=E, pi=S) in radians.
    solar_zenith_rad : float
        Solar zenith angle in radians.
    solar_azimuth_rad : float
        Solar azimuth angle in radians.

    Returns
    -------
    float
        Angle of incidence in radians (0 = sun perpendicular to panel).
    """
    cos_aoi = (
        np.sin(solar_zenith_rad) * np.sin(panel_tilt_rad)
        * np.cos(solar_azimuth_rad - panel_azimuth_rad)
        + np.cos(solar_zenith_rad) * np.cos(panel_tilt_rad)
    )
    cos_aoi = np.clip(cos_aoi, 0.0, 1.0)  # clamp: negative means sun behind panel
    return np.arccos(cos_aoi)


def front_side_irradiance(
    dni: float,
    dhi: float,
    panel_tilt_rad: float,
    panel_azimuth_rad: float,
    solar_zenith_rad: float,
    solar_azimuth_rad: float,
    ghi: float = 0.0,
    albedo: float = ARABIA_TERRA_ALBEDO,
) -> float:
    """Total irradiance on the front face of a tilted panel.

    Combines:
    1. Direct beam component
    2. Sky diffuse (isotropic model)
    3. Ground-reflected onto front face

    Parameters
    ----------
    dni, dhi, ghi : float
        Direct normal, diffuse horizontal, global horizontal irradiance (W/m^2).
    panel_tilt_rad : float
        Panel tilt from horizontal in radians.
    panel_azimuth_rad : float
        Panel azimuth in radians.
    solar_zenith_rad, solar_azimuth_rad : float
        Sun position in radians.
    albedo : float
        Ground surface albedo.

    Returns
    -------
    float
        Front-side plane-of-array irradiance (W/m^2).
    """
    tilt = panel_tilt_rad

    # 1. Direct beam on tilted surface
    aoi = angle_of_incidence(tilt, panel_azimuth_rad, solar_zenith_rad, solar_azimuth_rad)
    direct_poa = dni * np.cos(aoi)
    direct_poa = np.maximum(direct_poa, 0.0)

    # 2. Sky diffuse — isotropic sky model (good for Mars high-diffuse conditions)
    # View factor of sky from tilted surface
    vf_sky_front = (1 + np.cos(tilt)) / 2.0
    diffuse_poa = dhi * vf_sky_front

    # 3. Ground-reflected component on front face
    vf_ground_front = (1 - np.cos(tilt)) / 2.0
    ground_reflected_front = ghi * albedo * vf_ground_front

    return direct_poa + diffuse_poa + ground_reflected_front


def rear_side_irradiance(
    ghi: float,
    dhi: float,
    panel_tilt_rad: float,
    panel_height_m: float,
    panel_width_m: float = 2.0,
    albedo: float = ARABIA_TERRA_ALBEDO,
    gcr: float = 0.3,
) -> float:
    """Irradiance on the rear face of a bifacial panel.

    Simplified view-factor model for ground-reflected and sky diffuse
    reaching the back of the panel.

    Parameters
    ----------
    ghi : float
        Global horizontal irradiance (W/m^2).
    dhi : float
        Diffuse horizontal irradiance (W/m^2).
    panel_tilt_rad : float
        Panel tilt from horizontal in radians.
    panel_height_m : float
        Height of panel bottom edge above ground (m).
    panel_width_m : float
        Width of the panel (m).
    albedo : float
        Ground surface albedo.
    gcr : float
        Ground coverage ratio (panel area / ground area).

    Returns
    -------
    float
        Rear-side irradiance (W/m^2).
    """
    tilt = panel_tilt_rad

    # View factor of ground from rear surface
    # For elevated panels, the rear sees more ground as height increases
    # and as tilt increases from horizontal
    vf_ground_rear = (1 + np.cos(np.pi - tilt)) / 2.0

    # Height correction: elevated panels see more unshaded ground
    # Simple geometric model: fraction of ground visible increases with height
    h_ratio = panel_height_m / (panel_height_m + panel_width_m * np.sin(tilt))
    height_factor = 0.5 + 0.5 * h_ratio  # ranges from 0.5 (ground level) to ~1.0 (high)

    # Self-shading correction: at higher GCR, rear of panels are more shaded
    shading_factor = 1.0 - 0.5 * gcr

    # Ground-reflected irradiance reaching rear
    ground_to_rear = ghi * albedo * vf_ground_rear * height_factor * shading_factor

    # Sky diffuse reaching rear (through gaps between rows)
    vf_sky_rear = (1 - np.cos(np.pi - tilt)) / 2.0
    sky_to_rear = dhi * vf_sky_rear * (1 - gcr)

    return ground_to_rear + sky_to_rear


def cell_temperature_mars(
    irradiance_front: float,
    ambient_temp_k: float,
) -> float:
    """Estimate PV cell temperature on Mars.

    On Mars, convective cooling is minimal (thin atmosphere), so cell
    temperature is primarily driven by radiative balance.

    Parameters
    ----------
    irradiance_front : float
        Front-side irradiance (W/m^2).
    ambient_temp_k : float
        Ambient air temperature (K).

    Returns
    -------
    float
        Cell temperature in Kelvin.
    """
    # Simplified thermal model for Mars:
    # Delta_T = irradiance * thermal_resistance
    # On Earth: ~30 K rise at 1000 W/m^2 (NOCT conditions)
    # On Mars: less convection but lower irradiance
    # Radiation-dominated cooling, thermal_resistance ~ 0.04 K/(W/m^2)
    delta_t = irradiance_front * 0.04
    return ambient_temp_k + delta_t


def panel_power_output(
    irradiance_front: float,
    irradiance_rear: float,
    cell_temp_k: float,
    panel_area_m2: float = 2.0,
    efficiency_stc: float = PV_EFFICIENCY_STC,
    bifaciality: float = PV_BIFACIALITY_FACTOR,
    temp_coeff: float = PV_TEMP_COEFF,
    soiling_factor: float = 1.0,
) -> dict:
    """Compute electrical power output of a bifacial panel.

    Parameters
    ----------
    irradiance_front : float
        Front-side POA irradiance (W/m^2).
    irradiance_rear : float
        Rear-side irradiance (W/m^2).
    cell_temp_k : float
        Cell temperature (K).
    panel_area_m2 : float
        Panel area in m^2.
    efficiency_stc : float
        Efficiency at STC (25 C, 1000 W/m^2).
    bifaciality : float
        Bifaciality factor (rear/front efficiency ratio).
    temp_coeff : float
        Power temperature coefficient (fraction per K).
    soiling_factor : float
        Soiling transmission factor (0-1, 1=clean).

    Returns
    -------
    dict
        'power_w': total power in watts,
        'front_power_w': front contribution,
        'rear_power_w': rear contribution,
        'bifacial_gain_pct': percentage gain from rear side,
        'temp_correction': temperature correction factor.
    """
    # Temperature correction (cold Mars = efficiency boost)
    delta_t = cell_temp_k - PV_STC_TEMP_K
    temp_factor = 1.0 + temp_coeff * delta_t  # positive when cold

    # Front side power
    front_effective = irradiance_front * soiling_factor
    front_power = front_effective * panel_area_m2 * efficiency_stc * temp_factor

    # Rear side power (reduced by bifaciality factor, also soiled)
    rear_effective = irradiance_rear * soiling_factor
    rear_power = rear_effective * panel_area_m2 * efficiency_stc * bifaciality * temp_factor

    total_power = max(front_power + rear_power, 0.0)

    # Bifacial gain
    if front_power > 0:
        bf_gain = (rear_power / front_power) * 100
    else:
        bf_gain = 0.0

    return {
        "power_w": total_power,
        "front_power_w": max(front_power, 0.0),
        "rear_power_w": max(rear_power, 0.0),
        "bifacial_gain_pct": bf_gain,
        "temp_correction": temp_factor,
    }


def compute_panel_output_at_time(
    dni: float,
    dhi: float,
    ghi: float,
    solar_zenith_rad: float,
    solar_azimuth_rad: float,
    ambient_temp_k: float,
    panel_tilt_deg: float,
    panel_azimuth_deg: float,
    panel_height_m: float,
    gcr: float = 0.3,
    albedo: float = ARABIA_TERRA_ALBEDO,
    soiling_factor: float = 1.0,
    panel_area_m2: float = 2.0,
) -> dict:
    """High-level function: compute bifacial panel output for one timestep.

    Parameters
    ----------
    dni, dhi, ghi : float
        Irradiance components (W/m^2).
    solar_zenith_rad, solar_azimuth_rad : float
        Sun position (radians).
    ambient_temp_k : float
        Ambient temperature (K).
    panel_tilt_deg : float
        Panel tilt from horizontal (degrees).
    panel_azimuth_deg : float
        Panel facing direction (degrees, 0=N, 180=S).
    panel_height_m : float
        Panel bottom edge height above ground (m).
    gcr : float
        Ground coverage ratio.
    albedo : float
        Surface albedo.
    soiling_factor : float
        Clean panel = 1.0.
    panel_area_m2 : float
        Panel area.

    Returns
    -------
    dict
        Combined output including irradiance and power.
    """
    tilt_rad = np.radians(panel_tilt_deg)
    az_rad = np.radians(panel_azimuth_deg)

    irr_front = front_side_irradiance(
        dni, dhi, tilt_rad, az_rad,
        solar_zenith_rad, solar_azimuth_rad,
        ghi, albedo,
    )

    irr_rear = rear_side_irradiance(
        ghi, dhi, tilt_rad, panel_height_m,
        albedo=albedo, gcr=gcr,
    )

    cell_temp = cell_temperature_mars(irr_front, ambient_temp_k)

    power = panel_power_output(
        irr_front, irr_rear, cell_temp,
        panel_area_m2=panel_area_m2,
        soiling_factor=soiling_factor,
    )

    return {
        "irradiance_front_w_m2": irr_front,
        "irradiance_rear_w_m2": irr_rear,
        "cell_temp_k": cell_temp,
        **power,
    }
