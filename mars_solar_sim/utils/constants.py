"""Physical and orbital constants for Mars simulation."""

import numpy as np

# --- Orbital Parameters ---
MARS_SEMI_MAJOR_AXIS_AU = 1.52368  # AU
MARS_ECCENTRICITY = 0.09341
MARS_OBLIQUITY_DEG = 25.19  # axial tilt in degrees
MARS_OBLIQUITY_RAD = np.radians(MARS_OBLIQUITY_DEG)
MARS_PERIHELION_LS = 251.0  # Ls at perihelion (degrees)

# --- Time ---
SOL_SECONDS = 88775.244  # seconds per sol (24h 39m 35.244s)
SOL_HOURS = SOL_SECONDS / 3600.0  # ~24.6598 hours
SOLS_PER_MARS_YEAR = 668.6  # sols per Mars year
EARTH_DAYS_PER_MARS_YEAR = 686.97

# --- Solar ---
SOLAR_CONSTANT_1AU = 1361.0  # W/m^2 at 1 AU
SOLAR_CONSTANT_MARS_MEAN = SOLAR_CONSTANT_1AU / (MARS_SEMI_MAJOR_AXIS_AU ** 2)  # ~586 W/m^2

# --- Atmosphere ---
SURFACE_PRESSURE_PA = 636.0  # mean surface pressure (Pa)
SURFACE_DENSITY_KG_M3 = 0.020  # kg/m^3 (CO2 dominated)
GRAVITY_M_S2 = 3.72076  # m/s^2

# --- Arabia Terra Site ---
ARABIA_TERRA_LAT = 15.0  # degrees N (representative location)
ARABIA_TERRA_LON = 30.0  # degrees E
ARABIA_TERRA_ELEVATION_M = -2000  # below Mars datum (higher pressure region)
ARABIA_TERRA_ALBEDO = 0.25  # surface albedo (TES data: 0.22-0.28)
ARABIA_TERRA_PRESSURE_PA = 720.0  # higher than mean due to low elevation

# --- Dust ---
CLEAR_SKY_TAU = 0.4  # typical optical depth, clear conditions
REGIONAL_STORM_TAU = 2.5  # regional dust storm
GLOBAL_STORM_TAU = 6.0  # global dust storm (planet-encircling)
DUST_PARTICLE_RADIUS_UM = 1.5  # median effective radius of airborne dust
SOILING_RATE_PER_SOL = 0.002  # fractional power loss per sol (0.2%/sol, from MER data)
DUST_DENSITY_KG_M3 = 3000.0  # basaltic dust particle density

# --- Temperature ---
TEMP_MIN_K = 180.0  # nighttime low (~-93 C)
TEMP_MAX_K = 273.0  # daytime high (~0 C)
TEMP_MEAN_K = 218.0  # mean surface temperature (~-55 C)

# --- PV Module Defaults ---
PV_EFFICIENCY_STC = 0.22  # 22% at STC (25 C, 1000 W/m^2)
PV_TEMP_COEFF = -0.004  # power temperature coefficient (%/K, typical silicon)
PV_BIFACIALITY_FACTOR = 0.80  # rear-side efficiency / front-side efficiency
PV_STC_TEMP_K = 298.15  # 25 C in Kelvin
PV_NOCT_K = 318.15  # 45 C Nominal Operating Cell Temperature

# --- Agrivoltaic ---
PAR_FRACTION = 0.45  # fraction of total solar that is PAR (400-700nm)
UMOL_PER_W_PAR = 4.57  # umol photons per W of PAR (approximate for solar spectrum)
