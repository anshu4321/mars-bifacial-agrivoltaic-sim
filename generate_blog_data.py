#!/usr/bin/env python3
"""Generate JSON data for interactive blog charts."""
import json
import numpy as np
import sys
sys.path.insert(0, ".")

from mars_solar_sim.models.mars_irradiance import daily_irradiance_profile
from mars_solar_sim.models.mars_solar_position import solar_longitude, sun_mars_distance, extraterrestrial_irradiance
from mars_solar_sim.models.dust_soiling import generate_tau_profile, tilt_deposition_factor
from mars_solar_sim.simulation import simulate_mission
from mars_solar_sim.utils.constants import ARABIA_TERRA_LAT, SOL_HOURS

data = {}

# 1. Irradiance profiles for 3 conditions
for label, sol, tau in [("clear", 100, 0.4), ("regional", 250, 2.5), ("global", 280, 6.0)]:
    p = daily_irradiance_profile(ARABIA_TERRA_LAT, sol, tau, time_resolution_hours=0.5)
    data[f"irr_{label}"] = {
        "time": p["time_hours"].tolist(),
        "ghi": [round(x, 2) for x in p["ghi"]],
        "dni": [round(x, 2) for x in p["dni"]],
        "dhi": [round(x, 2) for x in p["dhi"]],
        "sza": [round(x, 2) for x in p["sza_deg"]],
        "Ls": round(p["Ls"], 1),
        "tau": tau,
    }

# 2. Tilt vs deposition factor
tilts = list(range(0, 91, 5))
dep_factors = [round(tilt_deposition_factor(t), 4) for t in tilts]
data["tilt_deposition"] = {"tilts": tilts, "factors": dep_factors}

# 3. Mars year tau profile
tau = generate_tau_profile(669, random_seed=42)
Ls_vals = [round(solar_longitude(s), 1) for s in range(669)]
data["tau_profile"] = {
    "sols": list(range(669)),
    "tau": [round(float(t), 3) for t in tau],
    "Ls": Ls_vals,
}

# 4. Mission results for 5 configs
configs = [
    ("Horizontal (0°)", 0, 180, 2.0, 0.25),
    ("Latitude Tilt (15°)", 15, 180, 2.0, 0.25),
    ("45° South", 45, 180, 2.0, 0.25),
    ("70° Near-Vertical", 70, 90, 2.0, 0.25),
    ("Vertical E-W (90°)", 90, 90, 2.0, 0.25),
]

tau_profile = generate_tau_profile(669, random_seed=42)
for label, tilt, az, h, gcr in configs:
    df = simulate_mission(
        n_sols=669, panel_tilt_deg=tilt, panel_azimuth_deg=az,
        panel_height_m=h, gcr=gcr, tau_profile=tau_profile, random_seed=42,
    )
    key = f"mission_{tilt}"
    data[key] = {
        "label": label,
        "sols": df["absolute_sol"].tolist(),
        "energy": [round(x, 1) for x in df["daily_energy_wh"]],
        "soiling": [round(x, 4) for x in df["soiling_factor"]],
        "bifacial": [round(x, 2) for x in df["bifacial_gain_pct"]],
        "dli": [round(x, 2) for x in df["crop_dli_mol"]],
        "tau": [round(x, 3) for x in df["tau"]],
        "cumulative_kwh": [round(x, 2) for x in (df["daily_energy_wh"].cumsum() / 1000)],
        "total_kwh": round(df["daily_energy_wh"].sum() / 1000, 1),
        "mean_soiling": round(df["soiling_factor"].mean(), 3),
        "mean_bf": round(df["bifacial_gain_pct"].mean(), 1),
        "mean_dli": round(df["crop_dli_mol"].mean(), 1),
    }

# 5. Solar distance over Mars year
distances = [round(sun_mars_distance(solar_longitude(s)), 4) for s in range(669)]
toa_irr = [round(extraterrestrial_irradiance(solar_longitude(s)), 1) for s in range(669)]
data["orbit"] = {"sols": list(range(669)), "distance_au": distances, "toa_irradiance": toa_irr, "Ls": Ls_vals}

# 6. Crop data
data["crops"] = {
    "names": ["Microgreens", "Lettuce", "Spinach", "Basil", "Radish", "Potato", "Tomato", "Wheat"],
    "min_dli": [6, 8, 8, 10, 10, 12, 15, 15],
    "optimal_dli": [12, 14, 15, 15, 16, 20, 22, 25],
    "shade_tolerant": [True, True, True, True, True, False, False, False],
}

with open("mars_solar_sim/results/blog_data.json", "w") as f:
    json.dump(data, f)

print("Generated blog_data.json")
print(f"Keys: {list(data.keys())}")
