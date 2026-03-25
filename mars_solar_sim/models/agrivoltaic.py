"""Agrivoltaic light distribution model for Mars.

Computes Photosynthetically Active Radiation (PAR) available to crops
growing beneath bifacial solar panel arrays. Assesses crop viability
based on Daily Light Integral (DLI).

Key considerations for Mars agrivoltaics:
- Mars receives ~43% of Earth's solar irradiance
- Panels shade crops further; configuration must balance power vs. crop light
- Only shade-tolerant, low-DLI crops are viable without supplemental lighting
- During dust storms, natural PAR drops below crop survival thresholds
"""

import numpy as np
from ..utils.constants import PAR_FRACTION, UMOL_PER_W_PAR


# Crop database: minimum and optimal DLI (mol/m^2/day) for candidate Mars crops
MARS_CROPS = {
    "lettuce": {
        "name": "Lettuce (Lactuca sativa)",
        "min_dli": 8.0,
        "optimal_dli": 14.0,
        "max_dli": 22.0,
        "shade_tolerant": True,
        "growth_cycle_days": 45,
        "notes": "Most promising Mars crop. Fast-growing, low light requirement.",
    },
    "spinach": {
        "name": "Spinach (Spinacia oleracea)",
        "min_dli": 8.0,
        "optimal_dli": 15.0,
        "max_dli": 25.0,
        "shade_tolerant": True,
        "growth_cycle_days": 40,
        "notes": "Good shade tolerance. Nutrient-dense.",
    },
    "microgreens": {
        "name": "Microgreens (mixed)",
        "min_dli": 6.0,
        "optimal_dli": 12.0,
        "max_dli": 20.0,
        "shade_tolerant": True,
        "growth_cycle_days": 14,
        "notes": "Fastest harvest. Lowest light requirement.",
    },
    "radish": {
        "name": "Radish (Raphanus sativus)",
        "min_dli": 10.0,
        "optimal_dli": 16.0,
        "max_dli": 24.0,
        "shade_tolerant": True,
        "growth_cycle_days": 30,
        "notes": "Studied on ISS. Fast root development.",
    },
    "potato": {
        "name": "Potato (Solanum tuberosum)",
        "min_dli": 12.0,
        "optimal_dli": 20.0,
        "max_dli": 30.0,
        "shade_tolerant": False,
        "growth_cycle_days": 90,
        "notes": "Calorie-dense but needs more light. CIP Mars analog studies.",
    },
    "wheat": {
        "name": "Wheat (Triticum aestivum)",
        "min_dli": 15.0,
        "optimal_dli": 25.0,
        "max_dli": 40.0,
        "shade_tolerant": False,
        "growth_cycle_days": 120,
        "notes": "Primary calorie source candidate. High light demand.",
    },
    "tomato": {
        "name": "Tomato (Solanum lycopersicum)",
        "min_dli": 15.0,
        "optimal_dli": 22.0,
        "max_dli": 35.0,
        "shade_tolerant": False,
        "growth_cycle_days": 80,
        "notes": "Studied on ISS. Needs supplemental lighting on Mars.",
    },
    "basil": {
        "name": "Basil (Ocimum basilicum)",
        "min_dli": 10.0,
        "optimal_dli": 15.0,
        "max_dli": 25.0,
        "shade_tolerant": True,
        "growth_cycle_days": 30,
        "notes": "Grown on ISS Veggie experiment.",
    },
}


def ground_par_under_panels(
    ghi: float,
    panel_tilt_deg: float,
    panel_height_m: float,
    gcr: float,
    panel_width_m: float = 2.0,
) -> float:
    """Compute PAR reaching the ground between/under solar panels.

    Uses geometric shadow model: fraction of ground illuminated depends
    on panel spacing (GCR), tilt, and height.

    Parameters
    ----------
    ghi : float
        Global horizontal irradiance (W/m^2) — total solar on open ground.
    panel_tilt_deg : float
        Panel tilt from horizontal (degrees).
    panel_height_m : float
        Panel bottom edge height above ground (m).
    gcr : float
        Ground coverage ratio (0-1). Lower = more light to crops.
    panel_width_m : float
        Panel width (m).

    Returns
    -------
    float
        PAR at ground level under the array (W/m^2 of PAR).
    """
    tilt_rad = np.radians(panel_tilt_deg)

    # Shadow width on ground from a tilted panel
    shadow_width = panel_width_m * np.cos(tilt_rad)

    # Row spacing (from GCR definition)
    if gcr > 0:
        row_pitch = panel_width_m / gcr
    else:
        row_pitch = float("inf")

    # Fraction of ground in direct shadow (simplified, solar noon)
    shadow_fraction = min(shadow_width / row_pitch, 1.0) if row_pitch > 0 else 0.0

    # Illuminated ground receives full GHI
    # Shaded ground receives diffuse only (~40-80% of GHI depending on diffuse fraction)
    # Average: weighted by shadow fraction
    diffuse_transmission = 0.5  # diffuse light penetrates partially into shadow

    # Light reaching ground (average over array footprint)
    ground_irradiance = ghi * (
        (1 - shadow_fraction) * 1.0  # fully lit areas
        + shadow_fraction * diffuse_transmission  # shaded areas
    )

    # Height correction: taller panels spread shadows more, increasing uniformity
    # At very tall heights, the shadow is diffused and crops get more even light
    height_uniformity = 1.0 - 0.3 * np.exp(-panel_height_m / 2.0)
    ground_irradiance *= height_uniformity

    # Convert to PAR
    par = ground_irradiance * PAR_FRACTION

    return max(par, 0.0)


def par_to_ppfd(par_w_m2: float) -> float:
    """Convert PAR irradiance (W/m^2) to PPFD (umol/m^2/s).

    Parameters
    ----------
    par_w_m2 : float
        PAR irradiance in W/m^2.

    Returns
    -------
    float
        Photosynthetic Photon Flux Density in umol/m^2/s.
    """
    return par_w_m2 * UMOL_PER_W_PAR


def compute_daily_light_integral(
    ghi_profile: np.ndarray,
    time_hours: np.ndarray,
    panel_tilt_deg: float,
    panel_height_m: float,
    gcr: float,
) -> float:
    """Compute Daily Light Integral (DLI) for crops under panels over one sol.

    DLI = integral of PPFD over the day, in mol/m^2/day.

    Parameters
    ----------
    ghi_profile : np.ndarray
        GHI values over the sol (W/m^2).
    time_hours : np.ndarray
        Corresponding time points (hours).
    panel_tilt_deg : float
        Panel tilt (degrees).
    panel_height_m : float
        Panel height (m).
    gcr : float
        Ground coverage ratio.

    Returns
    -------
    float
        DLI in mol/m^2/day.
    """
    ppfd_values = np.zeros_like(ghi_profile)

    for i, ghi in enumerate(ghi_profile):
        par = ground_par_under_panels(ghi, panel_tilt_deg, panel_height_m, gcr)
        ppfd_values[i] = par_to_ppfd(par)

    # Integrate PPFD over time (trapezoidal rule)
    # Convert time from hours to seconds for integration
    time_seconds = time_hours * 3600.0
    dli_umol = np.trapz(ppfd_values, time_seconds)  # umol/m^2

    # Convert to mol/m^2/day
    dli_mol = dli_umol / 1e6

    return dli_mol


def assess_crop_viability(
    dli: float,
    crop_key: str = None,
) -> list:
    """Assess which crops are viable at a given DLI.

    Parameters
    ----------
    dli : float
        Daily Light Integral (mol/m^2/day).
    crop_key : str, optional
        If provided, assess only this crop. Otherwise assess all.

    Returns
    -------
    list of dict
        Each dict: {'crop': str, 'viable': bool, 'status': str, 'dli_ratio': float}
    """
    crops = {crop_key: MARS_CROPS[crop_key]} if crop_key else MARS_CROPS
    results = []

    for key, crop in crops.items():
        if dli >= crop["optimal_dli"]:
            status = "optimal"
            viable = True
        elif dli >= crop["min_dli"]:
            status = "viable_suboptimal"
            viable = True
        else:
            status = "insufficient_light"
            viable = False

        results.append({
            "crop": key,
            "name": crop["name"],
            "viable": viable,
            "status": status,
            "dli_available": round(dli, 2),
            "dli_min_required": crop["min_dli"],
            "dli_optimal": crop["optimal_dli"],
            "dli_ratio": round(dli / crop["optimal_dli"], 2),
            "shade_tolerant": crop["shade_tolerant"],
            "supplemental_light_needed": not viable,
        })

    return sorted(results, key=lambda x: x["dli_ratio"], reverse=True)
