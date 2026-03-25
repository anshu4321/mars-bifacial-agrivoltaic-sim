"""Dust soiling model for Mars solar panels.

Models dust accumulation and its effect on panel transmission based on:
- MER Spirit/Opportunity solar panel degradation data (Lorenz & Reiss 2015)
- InSight lander power data (Banfield et al. 2020)
- Tilt-dependent deposition rates
- Stochastic dust devil cleaning events
- Dust storm enhanced soiling

Key insight: On Mars, there is no rain. Dust accumulates continuously.
The only natural cleaning is from dust devils (stochastic, unreliable).
Panel tilt angle dramatically affects deposition rate — vertical panels
accumulate far less dust than horizontal ones.
"""

import numpy as np
from ..utils.constants import SOILING_RATE_PER_SOL


def tilt_deposition_factor(panel_tilt_deg: float) -> float:
    """Scale dust deposition rate by panel tilt angle.

    Gravitational settling dominates dust deposition on Mars. A horizontal
    panel (0 deg) receives maximum deposition. A vertical panel (90 deg)
    receives minimal deposition (only adhesion from wind-blown particles).

    Parameters
    ----------
    panel_tilt_deg : float
        Panel tilt from horizontal in degrees.

    Returns
    -------
    float
        Deposition factor (0-1). Multiply by base soiling rate.
        1.0 for horizontal, ~0.15 for vertical.
    """
    tilt_rad = np.radians(panel_tilt_deg)
    # Gravitational component: proportional to cos(tilt)
    grav_component = np.cos(tilt_rad)
    # Wind-driven adhesion component: always present, roughly constant
    wind_component = 0.15  # minimum deposition even for vertical panels
    return np.clip(grav_component + wind_component * (1 - grav_component), wind_component, 1.0)


def dust_storm_soiling_multiplier(tau: float) -> float:
    """Enhanced soiling rate during dust storms.

    Higher atmospheric dust loading means more particles available for
    deposition. Soiling rate increases roughly linearly with tau above
    the clear-sky baseline.

    Parameters
    ----------
    tau : float
        Current dust optical depth.

    Returns
    -------
    float
        Multiplier on base soiling rate (1.0 at clear sky).
    """
    from ..utils.constants import CLEAR_SKY_TAU
    if tau <= CLEAR_SKY_TAU:
        return 1.0
    # Soiling rate scales with dust loading
    return 1.0 + 2.0 * (tau - CLEAR_SKY_TAU)


def dust_devil_cleaning_probability(sol_in_year: float, latitude_deg: float) -> float:
    """Probability of a dust devil cleaning event on a given sol.

    Dust devils are most frequent during warm season (Ls ~180-270) and
    at lower latitudes. Based on MER Opportunity's observed cleaning events.

    Parameters
    ----------
    sol_in_year : float
        Sol number within Mars year.
    latitude_deg : float
        Site latitude in degrees.

    Returns
    -------
    float
        Probability of significant cleaning event on this sol (0-1).
    """
    from .mars_solar_position import solar_longitude
    Ls = solar_longitude(sol_in_year)

    # Peak dust devil season: Ls 180-300 (southern spring/summer)
    # At Arabia Terra (15 N), dust devils are common
    seasonal = 0.5 * (1 + np.cos(np.radians(Ls - 240)))  # peaks at Ls=240
    seasonal = np.clip(seasonal, 0.1, 1.0)

    # Base probability: ~2% per sol during peak season (from MER data)
    base_prob = 0.02 * seasonal

    # Latitude factor: more frequent near equator
    lat_factor = np.cos(np.radians(latitude_deg))

    return base_prob * lat_factor


def dust_devil_cleaning_fraction() -> float:
    """How much dust a cleaning event removes.

    Based on MER data: cleaning events typically restore 5-70% of lost power.

    Returns
    -------
    float
        Random fraction of dust removed (0-1).
    """
    # Log-normal distribution: most events clean a little, rare events clean a lot
    return np.clip(np.random.lognormal(mean=-1.0, sigma=0.8), 0.05, 0.90)


class SoilingTracker:
    """Track dust accumulation over time for a panel configuration.

    Maintains a soiling factor (1.0 = clean, 0.0 = fully obscured) and
    updates it sol by sol based on deposition, storms, and cleaning events.
    """

    def __init__(
        self,
        panel_tilt_deg: float = 90.0,
        base_soiling_rate: float = SOILING_RATE_PER_SOL,
        initial_soiling_factor: float = 1.0,
        enable_dust_devils: bool = True,
        random_seed: int = None,
    ):
        """
        Parameters
        ----------
        panel_tilt_deg : float
            Panel tilt from horizontal (degrees).
        base_soiling_rate : float
            Fractional power loss per sol for horizontal panel in clear sky.
        initial_soiling_factor : float
            Starting cleanliness (1.0 = perfectly clean).
        enable_dust_devils : bool
            Whether to include stochastic dust devil cleaning.
        random_seed : int
            Random seed for reproducibility.
        """
        self.panel_tilt_deg = panel_tilt_deg
        self.base_soiling_rate = base_soiling_rate
        self.soiling_factor = initial_soiling_factor
        self.enable_dust_devils = enable_dust_devils
        self.rng = np.random.RandomState(random_seed)

        # History
        self.history = []

    def step(
        self,
        sol_in_year: float,
        tau: float,
        latitude_deg: float,
    ) -> float:
        """Advance soiling by one sol.

        Parameters
        ----------
        sol_in_year : float
            Sol number in Mars year.
        tau : float
            Current dust optical depth.
        latitude_deg : float
            Site latitude.

        Returns
        -------
        float
            Updated soiling factor (0-1).
        """
        # Deposition rate = base * tilt_factor * storm_multiplier
        tilt_factor = tilt_deposition_factor(self.panel_tilt_deg)
        storm_mult = dust_storm_soiling_multiplier(tau)
        deposition = self.base_soiling_rate * tilt_factor * storm_mult

        # Apply deposition (exponential decay model)
        self.soiling_factor *= (1.0 - deposition)

        # Dust devil cleaning (stochastic)
        cleaned = False
        if self.enable_dust_devils:
            prob = dust_devil_cleaning_probability(sol_in_year, latitude_deg)
            if self.rng.random() < prob:
                clean_frac = np.clip(
                    self.rng.lognormal(mean=-1.0, sigma=0.8), 0.05, 0.90
                )
                dust_on_panel = 1.0 - self.soiling_factor
                self.soiling_factor += dust_on_panel * clean_frac
                cleaned = True

        # Clamp
        self.soiling_factor = np.clip(self.soiling_factor, 0.01, 1.0)

        self.history.append({
            "sol": sol_in_year,
            "soiling_factor": self.soiling_factor,
            "tau": tau,
            "deposition_rate": deposition,
            "cleaned": cleaned,
        })

        return self.soiling_factor

    def reset(self):
        """Reset to clean state."""
        self.soiling_factor = 1.0
        self.history = []


def generate_tau_profile(
    n_sols: int,
    base_tau: float = 0.4,
    storm_events: list = None,
    random_seed: int = 42,
) -> np.ndarray:
    """Generate a realistic optical depth profile over multiple sols.

    Includes background seasonal variation and optional storm events.

    Parameters
    ----------
    n_sols : int
        Number of sols to generate.
    base_tau : float
        Clear-sky baseline tau.
    storm_events : list of dict
        Each dict: {'start_sol': int, 'duration_sols': int, 'peak_tau': float}
        If None, generates random storms.
    random_seed : int
        Random seed.

    Returns
    -------
    np.ndarray
        Array of tau values, one per sol.
    """
    rng = np.random.RandomState(random_seed)
    tau = np.full(n_sols, base_tau)

    # Seasonal variation (tau higher near Ls 200-280)
    for i in range(n_sols):
        from .mars_solar_position import solar_longitude
        sol_in_year = i % 669
        Ls = solar_longitude(sol_in_year)
        # Seasonal dust enhancement
        seasonal = 0.3 * np.exp(-((Ls - 250) ** 2) / (2 * 40**2))
        tau[i] += seasonal

    # Add daily noise
    tau += rng.normal(0, 0.05, n_sols)

    # Add storm events
    if storm_events is None:
        # Default: one regional storm and one global storm per Mars year
        storm_events = []
        for year_start in range(0, n_sols, 669):
            # Regional storm
            storm_events.append({
                "start_sol": year_start + rng.randint(200, 350),
                "duration_sols": rng.randint(15, 40),
                "peak_tau": rng.uniform(1.5, 3.5),
            })
            # Global storm (50% chance per year)
            if rng.random() < 0.5:
                storm_events.append({
                    "start_sol": year_start + rng.randint(250, 400),
                    "duration_sols": rng.randint(40, 90),
                    "peak_tau": rng.uniform(4.0, 8.0),
                })

    for storm in storm_events:
        start = storm["start_sol"]
        dur = storm["duration_sols"]
        peak = storm["peak_tau"]
        if start >= n_sols:
            continue

        # Ramp up, peak, decay profile (asymmetric gaussian)
        for j in range(dur):
            idx = start + j
            if idx >= n_sols:
                break
            # Asymmetric: fast ramp up (30% of duration), slow decay
            ramp_frac = j / dur
            if ramp_frac < 0.3:
                storm_tau = peak * (ramp_frac / 0.3)
            else:
                storm_tau = peak * np.exp(-2.0 * (ramp_frac - 0.3))
            tau[idx] = max(tau[idx], storm_tau)

    tau = np.clip(tau, 0.1, 12.0)
    return tau
