# Mars Bifacial Solar Panel + Agrivoltaic Simulation

**Eshaana Aurora's Planetary Energy Systems Research Project**

A computational study of bifacial solar panel configurations on the surface of Mars, optimized for dust storm resilience alongside an agrivoltaic (solar + crop farming) system in **Arabia Terra**.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)
![Status](https://img.shields.io/badge/Status-Active-orange)

---

## Live Blog

Read the full interactive write-up with visualizations:
**[deploy-two-beta.vercel.app](https://deploy-two-beta.vercel.app)**

Or open `blog.html` locally in any browser.

---

## What This Project Does

This simulator answers the question: **What is the optimal configuration for bifacial solar panels on Mars to survive dust storms while also growing food underneath?**

It models five interconnected physics domains across a full Mars year (669 sols):

| Domain | What's Simulated | Key Output |
|--------|-----------------|------------|
| **Mars Solar Position** | Orbital mechanics, solar zenith/azimuth for any sol & location | Sun position throughout the Martian day |
| **Surface Irradiance** | Direct & diffuse sunlight under varying dust optical depth (0.3 to 10+) | GHI, DNI, DHI in W/m² |
| **Bifacial PV Performance** | Front + rear irradiance, temperature correction, power output | Daily energy in Wh per panel |
| **Dust Soiling** | Tilt-dependent deposition, storm-enhanced soiling, dust devil cleaning | Panel cleanliness factor over time |
| **Agrivoltaic Light** | PAR reaching crops under panels, Daily Light Integral (DLI) | Crop viability assessment for 8 species |

---

## Key Findings

### 1. Vertical panels win over time
Near-vertical panels (70-90°) reduce dust deposition by **85%** compared to horizontal. They sacrifice 12% peak energy but stay **41% cleaner** over a Mars year. In multi-year missions, this compounds enormously.

### 2. Bifacial is a natural fit for Mars
Arabia Terra's albedo (0.25) and Mars's high diffuse light fraction during storms give bifacial panels a **40-48% rear-side energy gain** — far higher than the 5-15% typical on Earth.

### 3. Dust is the real enemy, not wind
A 100 km/h wind on Mars exerts force equivalent to a ~10 km/h breeze on Earth (atmosphere is 0.6% of Earth's density). Panels won't blow away — they'll slowly go blind under dust.

### 4. Cold Mars boosts solar cell efficiency
At -55°C average, silicon cells gain **~32% efficiency** vs. Earth standard conditions (25°C). Mars panels run cold and efficient.

### 5. Shade-tolerant crops work under panels
Lettuce, spinach, microgreens, and basil receive adequate light (DLI > 8-15 mol/m²/day) under the optimal panel configuration. But during major dust storms, **supplemental LED lighting is essential** for all crops.

### Optimal Configuration

| Parameter | Value |
|-----------|-------|
| Panel Tilt | **90° (vertical)** |
| Panel Azimuth | **90° (east-facing)** |
| Panel Height | **2.5 m above ground** |
| Ground Coverage Ratio | **0.15** |
| Annual Energy | **1,066 kWh per panel** |
| Mean Cleanliness | **92.5%** |
| Bifacial Gain | **48.2%** |
| Viable Crop Species | **8 of 8** |

---

## Project Structure

```
mars-bifacial-agrivoltaic-sim/
│
├── run_simulation.py              # Main entry point — runs full analysis
├── build_blog.py                  # Generates the interactive HTML blog
├── generate_blog_data.py          # Exports simulation data to JSON for charts
├── blog.html                      # Self-contained interactive blog (open in browser)
├── pyproject.toml                 # Project metadata and dependencies
│
├── mars_solar_sim/                # Core simulation package
│   ├── __init__.py
│   ├── simulation.py              # Mission simulator & parametric sweep engine
│   ├── visualization.py           # Matplotlib plotting functions
│   │
│   ├── models/                    # Physics modules
│   │   ├── mars_solar_position.py # Mars ephemeris (Allison & McEwen 2000)
│   │   ├── mars_irradiance.py     # Surface irradiance model (Vicente-Retortillo 2015)
│   │   ├── bifacial_pv.py         # Bifacial panel power model (view-factor approach)
│   │   ├── dust_soiling.py        # Soiling tracker with dust devil cleaning
│   │   └── agrivoltaic.py         # PAR, DLI, crop viability (8 species database)
│   │
│   ├── utils/
│   │   └── constants.py           # Mars physical/orbital constants, Arabia Terra params
│   │
│   └── results/                   # Generated outputs
│       ├── 01_irradiance_profiles.png
│       ├── 02_config_comparison.png
│       ├── 03_best_config_detail.png
│       ├── 04_parametric_sweep.png
│       └── parametric_sweep_results.csv
│
└── deploy/                        # Vercel deployment directory
    └── index.html
```

---

## Quick Start

### Prerequisites

- Python 3.10 or higher
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/anshu4321/mars-bifacial-agrivoltaic-sim.git
cd mars-bifacial-agrivoltaic-sim

# Install dependencies
pip install numpy scipy pandas matplotlib pvlib
```

### Run the Simulation

```bash
python run_simulation.py
```

This runs the complete analysis (~2 minutes) and produces:
- Console output with key metrics for all configurations
- 4 PNG plots in `mars_solar_sim/results/`
- A CSV file with the full parametric sweep data (72 configurations)

### View the Interactive Blog

```bash
# Just open in your browser
open blog.html          # macOS
xdg-open blog.html      # Linux
start blog.html         # Windows
```

### Rebuild the Blog (optional)

If you modify the simulation and want to regenerate the blog:

```bash
python run_simulation.py          # Re-run simulation
python generate_blog_data.py      # Export data for charts
python build_blog.py              # Rebuild blog.html
```

---

## Simulation Details

### Mars Solar Position (`mars_solar_position.py`)

Computes the Sun's position in the Martian sky at any time and location using:
- **Solar longitude (Ls)**: Mars seasonal coordinate (0-360°), with equation of center correction for the eccentric orbit
- **Solar declination**: Derived from Mars's 25.19° axial tilt and current Ls
- **Solar zenith & azimuth**: Standard spherical astronomy formulas adapted for Mars's 24h 39m sol

Based on Allison & McEwen (2000).

### Mars Irradiance (`mars_irradiance.py`)

Models how sunlight reaches the Martian surface through a dusty CO2 atmosphere:
- **Direct beam**: Beer-Lambert extinction through dust (optical depth τ)
- **Diffuse sky light**: Parameterized from Vicente-Retortillo et al. (2015) radiative transfer results
- **Multiple scattering**: Accounts for Mars dust's high single-scattering albedo (ω ≈ 0.92) and forward-scattering asymmetry (g ≈ 0.63)
- **Surface-atmosphere coupling**: Ground-reflected light re-scattered by the atmosphere back to the surface

Key behavior: at τ = 0.4 (clear), ~75% of light is direct beam. At τ = 6 (global storm), ~100% is diffuse.

### Bifacial PV Model (`bifacial_pv.py`)

Computes power from both sides of a bifacial panel:
- **Front side**: Direct beam (angle-of-incidence corrected) + isotropic sky diffuse + ground-reflected component, via sky/ground view factors
- **Rear side**: Ground-reflected irradiance (albedo × GHI × rear view factor) with height correction and self-shading between rows
- **Temperature correction**: Mars cell temperature model (radiation-dominated cooling in thin atmosphere), yielding ~32% efficiency gain at -55°C
- **Bifaciality factor**: 0.80 (rear side is 80% as efficient as front)

### Dust Soiling Model (`dust_soiling.py`)

Tracks panel degradation from dust accumulation:
- **Base soiling rate**: 0.2%/sol (from MER/InSight data) with exponential decay
- **Tilt dependence**: Horizontal panels get 100% deposition; vertical panels get only ~15% (gravity-driven settling)
- **Storm enhancement**: Soiling rate scales with dust loading above baseline
- **Dust devil cleaning**: Stochastic events (~2% daily probability in dust devil season) that remove 5-90% of accumulated dust (log-normal distribution)
- **Tau profile generator**: Produces realistic year-long optical depth series with seasonal variation, random regional storms, and rare global storms

### Agrivoltaic Model (`agrivoltaic.py`)

Assesses crop viability under panel arrays:
- **Ground PAR**: Geometric shadow model based on panel tilt, height, width, and ground coverage ratio
- **DLI calculation**: Integrates Photosynthetic Photon Flux Density over a full sol
- **Crop database**: 8 candidate Mars crops with min/optimal DLI thresholds, growth cycle durations, and shade tolerance ratings (from NASA Veggie/APH research)
- **Viability assessment**: Classifies each crop as optimal, suboptimal, or insufficient light

---

## Mars Constants (Arabia Terra)

| Parameter | Value | Source |
|-----------|-------|--------|
| Solar constant at Mars (mean) | 590 W/m² | Orbital mechanics |
| Arabia Terra latitude | 15°N | Selected site |
| Surface albedo | 0.25 | TES data (0.22-0.28) |
| Surface pressure | 720 Pa | MOLA elevation-corrected |
| Atmospheric density | 0.020 kg/m³ | CO2 at 720 Pa, ~218 K |
| Surface gravity | 3.72 m/s² | Known |
| Clear-sky optical depth | 0.4 | TES/MCS observations |
| Dust deposition rate | 0.2%/sol | MER panel data |
| Sol duration | 24h 39m 35s | Known |
| Mars year | 669 sols (687 Earth days) | Known |
| Axial tilt | 25.19° | Known |
| Orbital eccentricity | 0.0934 | Known |

---

## Generated Plots

### Irradiance Profiles
![Irradiance](mars_solar_sim/results/01_irradiance_profiles.png)
*Clear sky vs. regional dust storm vs. global dust storm. Note the shift from direct-dominated to fully diffuse light.*

### Configuration Comparison
![Comparison](mars_solar_sim/results/02_config_comparison.png)
*Five configurations compared over 669 sols: daily energy, panel cleanliness, crop DLI, and cumulative production.*

### Best Configuration Detail
![Best Config](mars_solar_sim/results/03_best_config_detail.png)
*Detailed view of the highest raw-energy configuration (15° latitude tilt).*

### Parametric Sweep
![Parametric](mars_solar_sim/results/04_parametric_sweep.png)
*Energy vs tilt, soiling vs tilt, crop light vs GCR, and bifacial gain vs tilt across 72 configurations.*

---

## References

1. Allison, M. & McEwen, M. (2000). "A post-Pathfinder evaluation of areocentric solar coordinates." *Planetary and Space Science*, 48, 215-235.
2. Vicente-Retortillo, Á. et al. (2015). "A model to calculate solar radiation fluxes on the Martian surface." *J. Space Weather and Space Climate*, 5, A33.
3. Lorenz, R.D. & Reiss, D. (2015). "Solar panel cleaning on Mars." *Icarus*, 259, 46-52.
4. Kinch, K.M. et al. (2015). "Dust deposition on the MER Pancam calibration targets." *JGR: Planets*, 120, 286-312.
5. Landis, G.A. et al. (2004). "Mars Solar Power." NASA TM-2004-213367.
6. Badescu, V. (2009). *Mars: Prospective Energy and Material Resources*. Springer.
7. Crisp, D. et al. (2004). "The performance of gallium arsenide/germanium solar cells at the Martian surface." *Acta Astronautica*, 54(2), 83-101.

---

## Extending This Project

Some directions for further work:

- **Plug in the Mars Climate Database (MCD)** for real gridded atmospheric data instead of parameterized models
- **Add bifacial_radiance (NREL)** for ray-traced irradiance modeling with exact panel geometry
- **CFD dust simulation** with OpenFOAM for realistic particle transport and deposition patterns
- **Structural analysis** with FreeCAD/CalculiX for panel mounting under wind loads and thermal cycling
- **Multi-year degradation** modeling to show the compounding advantage of vertical panels
- **Electrodynamic dust shield** simulation for active cleaning systems
- **Different Mars sites** — compare Arabia Terra with Jezero Crater, Elysium Planitia, etc.

---

## License

MIT License. Use freely for research, education, and further development.

---

*Ad astra per aspera* 🔴
