"""Main simulation engine for Mars bifacial solar + agrivoltaic system.

Integrates all physics models to simulate panel performance over time
and optimize configuration for dust storm resilience in Arabia Terra.
"""

import numpy as np
import pandas as pd
from .utils.constants import (
    ARABIA_TERRA_LAT,
    ARABIA_TERRA_ALBEDO,
    TEMP_MEAN_K,
    TEMP_MIN_K,
    TEMP_MAX_K,
    SOL_HOURS,
    CLEAR_SKY_TAU,
)
from .models.mars_solar_position import (
    solar_longitude,
    solar_zenith_angle,
    solar_azimuth,
    sunrise_sunset_hour,
    extraterrestrial_irradiance,
)
from .models.mars_irradiance import surface_irradiance, daily_irradiance_profile
from .models.bifacial_pv import compute_panel_output_at_time
from .models.dust_soiling import SoilingTracker, generate_tau_profile
from .models.agrivoltaic import (
    compute_daily_light_integral,
    assess_crop_viability,
    ground_par_under_panels,
)


def ambient_temperature_model(time_of_sol: float) -> float:
    """Simple diurnal temperature model for Arabia Terra.

    Parameters
    ----------
    time_of_sol : float
        Local solar time (hours).

    Returns
    -------
    float
        Ambient temperature in Kelvin.
    """
    solar_noon = SOL_HOURS / 2.0
    # Sinusoidal model: peak ~2 hours after solar noon, minimum before sunrise
    phase = 2 * np.pi * (time_of_sol - (solar_noon + 2.0)) / SOL_HOURS
    temp = TEMP_MEAN_K + 0.5 * (TEMP_MAX_K - TEMP_MIN_K) * np.cos(phase)
    return temp


def simulate_single_sol(
    sol: float,
    tau: float,
    panel_tilt_deg: float,
    panel_azimuth_deg: float,
    panel_height_m: float,
    gcr: float,
    soiling_factor: float = 1.0,
    latitude_deg: float = ARABIA_TERRA_LAT,
    albedo: float = ARABIA_TERRA_ALBEDO,
    time_step_hours: float = 0.5,
) -> dict:
    """Simulate one complete sol of panel + agrivoltaic performance.

    Parameters
    ----------
    sol : float
        Sol number in Mars year.
    tau : float
        Dust optical depth for this sol.
    panel_tilt_deg : float
        Panel tilt from horizontal (degrees).
    panel_azimuth_deg : float
        Panel facing direction (degrees, 0=N, 180=S).
    panel_height_m : float
        Panel bottom edge height (m).
    gcr : float
        Ground coverage ratio.
    soiling_factor : float
        Current panel cleanliness (0-1).
    latitude_deg : float
        Site latitude.
    albedo : float
        Surface albedo.
    time_step_hours : float
        Time resolution.

    Returns
    -------
    dict
        Aggregated results for the sol.
    """
    Ls = solar_longitude(sol)
    times = np.arange(0, SOL_HOURS, time_step_hours)

    total_energy_wh = 0.0
    total_front_energy_wh = 0.0
    total_rear_energy_wh = 0.0
    peak_power = 0.0
    ghi_values = []
    par_values = []

    for t in times:
        sza = solar_zenith_angle(latitude_deg, Ls, t)
        if sza >= np.pi / 2:
            ghi_values.append(0.0)
            par_values.append(0.0)
            continue

        saz = solar_azimuth(latitude_deg, Ls, t)
        irr = surface_irradiance(tau, sza, Ls, albedo)
        temp_k = ambient_temperature_model(t)

        result = compute_panel_output_at_time(
            dni=irr["dni"],
            dhi=irr["dhi"],
            ghi=irr["ghi"],
            solar_zenith_rad=sza,
            solar_azimuth_rad=saz,
            ambient_temp_k=temp_k,
            panel_tilt_deg=panel_tilt_deg,
            panel_azimuth_deg=panel_azimuth_deg,
            panel_height_m=panel_height_m,
            gcr=gcr,
            albedo=albedo,
            soiling_factor=soiling_factor,
        )

        power = result["power_w"]
        total_energy_wh += power * time_step_hours
        total_front_energy_wh += result["front_power_w"] * time_step_hours
        total_rear_energy_wh += result["rear_power_w"] * time_step_hours
        peak_power = max(peak_power, power)

        ghi_values.append(irr["ghi"])
        par_values.append(
            ground_par_under_panels(irr["ghi"], panel_tilt_deg, panel_height_m, gcr)
        )

    # Compute DLI for crops
    ghi_arr = np.array(ghi_values)
    dli = compute_daily_light_integral(
        ghi_arr, times[:len(ghi_arr)], panel_tilt_deg, panel_height_m, gcr
    )

    bifacial_gain = (
        (total_rear_energy_wh / total_front_energy_wh * 100)
        if total_front_energy_wh > 0 else 0.0
    )

    return {
        "sol": sol,
        "Ls": Ls,
        "tau": tau,
        "soiling_factor": soiling_factor,
        "daily_energy_wh": total_energy_wh,
        "front_energy_wh": total_front_energy_wh,
        "rear_energy_wh": total_rear_energy_wh,
        "peak_power_w": peak_power,
        "bifacial_gain_pct": bifacial_gain,
        "crop_dli_mol": dli,
    }


def simulate_mission(
    n_sols: int = 669,
    panel_tilt_deg: float = 80.0,
    panel_azimuth_deg: float = 90.0,
    panel_height_m: float = 2.0,
    gcr: float = 0.25,
    latitude_deg: float = ARABIA_TERRA_LAT,
    albedo: float = ARABIA_TERRA_ALBEDO,
    tau_profile: np.ndarray = None,
    random_seed: int = 42,
    time_step_hours: float = 1.0,
) -> pd.DataFrame:
    """Simulate panel performance over a full Mars year (or longer).

    Parameters
    ----------
    n_sols : int
        Number of sols to simulate.
    panel_tilt_deg : float
        Panel tilt from horizontal (degrees).
    panel_azimuth_deg : float
        Panel facing direction (degrees).
    panel_height_m : float
        Panel bottom edge height (m).
    gcr : float
        Ground coverage ratio.
    latitude_deg : float
        Site latitude.
    albedo : float
        Surface albedo.
    tau_profile : np.ndarray, optional
        Pre-generated tau profile. If None, auto-generated.
    random_seed : int
        Random seed for dust events.
    time_step_hours : float
        Intra-sol time resolution.

    Returns
    -------
    pd.DataFrame
        Sol-by-sol results.
    """
    if tau_profile is None:
        tau_profile = generate_tau_profile(n_sols, random_seed=random_seed)

    soiling = SoilingTracker(
        panel_tilt_deg=panel_tilt_deg,
        random_seed=random_seed,
    )

    results = []
    for sol in range(n_sols):
        tau = tau_profile[sol]
        sol_in_year = sol % 669

        # Update soiling
        sf = soiling.step(sol_in_year, tau, latitude_deg)

        # Simulate the sol
        sol_result = simulate_single_sol(
            sol=sol_in_year,
            tau=tau,
            panel_tilt_deg=panel_tilt_deg,
            panel_azimuth_deg=panel_azimuth_deg,
            panel_height_m=panel_height_m,
            gcr=gcr,
            soiling_factor=sf,
            latitude_deg=latitude_deg,
            albedo=albedo,
            time_step_hours=time_step_hours,
        )
        sol_result["absolute_sol"] = sol
        results.append(sol_result)

    return pd.DataFrame(results)


def parametric_sweep(
    tilts: list = None,
    azimuths: list = None,
    heights: list = None,
    gcrs: list = None,
    n_sols: int = 669,
    random_seed: int = 42,
) -> pd.DataFrame:
    """Sweep panel configurations to find optimal design.

    Parameters
    ----------
    tilts : list of float
        Panel tilt angles to test (degrees).
    azimuths : list of float
        Panel azimuth angles to test (degrees).
    heights : list of float
        Panel heights to test (m).
    gcrs : list of float
        Ground coverage ratios to test.
    n_sols : int
        Sols to simulate per configuration.
    random_seed : int
        Random seed (same tau profile for fair comparison).

    Returns
    -------
    pd.DataFrame
        Summary results for each configuration.
    """
    if tilts is None:
        tilts = [0, 15, 30, 45, 60, 75, 90]
    if azimuths is None:
        azimuths = [0, 90, 180, 270]  # N, E, S, W
    if heights is None:
        heights = [1.0, 2.0, 3.0]
    if gcrs is None:
        gcrs = [0.15, 0.25, 0.35, 0.50]

    # Generate single tau profile for all configs
    tau_profile = generate_tau_profile(n_sols, random_seed=random_seed)

    results = []
    total_configs = len(tilts) * len(azimuths) * len(heights) * len(gcrs)
    config_num = 0

    for tilt in tilts:
        for azimuth in azimuths:
            for height in heights:
                for gcr in gcrs:
                    config_num += 1
                    if config_num % 20 == 0:
                        print(f"  Config {config_num}/{total_configs}...")

                    df = simulate_mission(
                        n_sols=n_sols,
                        panel_tilt_deg=tilt,
                        panel_azimuth_deg=azimuth,
                        panel_height_m=height,
                        gcr=gcr,
                        tau_profile=tau_profile,
                        random_seed=random_seed,
                        time_step_hours=1.0,
                    )

                    # Assess crop viability at mean DLI
                    mean_dli = df["crop_dli_mol"].mean()
                    crops = assess_crop_viability(mean_dli)
                    viable_crops = [c["crop"] for c in crops if c["viable"]]

                    # Energy during storm sols (tau > 2)
                    storm_mask = df["tau"] > 2.0
                    storm_energy = df.loc[storm_mask, "daily_energy_wh"].mean() if storm_mask.any() else 0

                    results.append({
                        "tilt_deg": tilt,
                        "azimuth_deg": azimuth,
                        "height_m": height,
                        "gcr": gcr,
                        "total_energy_kwh": df["daily_energy_wh"].sum() / 1000,
                        "mean_daily_energy_wh": df["daily_energy_wh"].mean(),
                        "min_daily_energy_wh": df["daily_energy_wh"].min(),
                        "mean_bifacial_gain_pct": df["bifacial_gain_pct"].mean(),
                        "mean_soiling_factor": df["soiling_factor"].mean(),
                        "final_soiling_factor": df["soiling_factor"].iloc[-1],
                        "mean_crop_dli": mean_dli,
                        "min_crop_dli": df["crop_dli_mol"].min(),
                        "viable_crops": ", ".join(viable_crops),
                        "n_viable_crops": len(viable_crops),
                        "storm_daily_energy_wh": storm_energy,
                    })

    return pd.DataFrame(results)
