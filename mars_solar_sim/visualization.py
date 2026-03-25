"""Visualization for Mars bifacial solar + agrivoltaic simulation results."""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import pandas as pd


def plot_single_sol(sol_profile: dict, title: str = "Single Sol Profile"):
    """Plot irradiance and power for one sol.

    Parameters
    ----------
    sol_profile : dict
        Output from daily_irradiance_profile.
    title : str
        Plot title.
    """
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 8), sharex=True)

    t = sol_profile["time_hours"]

    ax1.plot(t, sol_profile["ghi"], "r-", linewidth=2, label="GHI (Global)")
    ax1.plot(t, sol_profile["dni"], "orange", linewidth=1.5, label="DNI (Direct Normal)")
    ax1.plot(t, sol_profile["dhi"], "b--", linewidth=1.5, label="DHI (Diffuse)")
    ax1.set_ylabel("Irradiance (W/m²)")
    ax1.set_title(f"{title} — Ls = {sol_profile['Ls']:.1f}°")
    ax1.legend(loc="upper right")
    ax1.grid(True, alpha=0.3)

    ax2.plot(t, sol_profile["sza_deg"], "k-", linewidth=2)
    ax2.axhline(y=90, color="gray", linestyle="--", alpha=0.5, label="Horizon")
    ax2.set_ylabel("Solar Zenith Angle (°)")
    ax2.set_xlabel("Local Solar Time (hours)")
    ax2.set_ylim(0, 180)
    ax2.invert_yaxis()
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    plt.tight_layout()
    return fig


def plot_mission_results(df: pd.DataFrame, config_label: str = ""):
    """Plot full mission simulation results.

    Parameters
    ----------
    df : pd.DataFrame
        Output from simulate_mission.
    config_label : str
        Label for the configuration.
    """
    fig = plt.figure(figsize=(16, 14))
    gs = gridspec.GridSpec(4, 2, figure=fig, hspace=0.35, wspace=0.3)

    sol = df["absolute_sol"]

    # 1. Daily energy output
    ax1 = fig.add_subplot(gs[0, :])
    ax1.fill_between(sol, df["daily_energy_wh"], alpha=0.3, color="orange")
    ax1.plot(sol, df["daily_energy_wh"], color="orange", linewidth=0.5)
    ax1.set_ylabel("Daily Energy (Wh)")
    ax1.set_title(f"Mars Bifacial Solar Panel Simulation — {config_label}")
    ax1.grid(True, alpha=0.3)

    # 2. Optical depth (tau)
    ax2 = fig.add_subplot(gs[1, 0])
    ax2.fill_between(sol, df["tau"], alpha=0.4, color="brown")
    ax2.plot(sol, df["tau"], color="brown", linewidth=0.8)
    ax2.set_ylabel("Optical Depth (τ)")
    ax2.set_title("Dust Optical Depth")
    ax2.grid(True, alpha=0.3)

    # 3. Soiling factor
    ax3 = fig.add_subplot(gs[1, 1])
    ax3.plot(sol, df["soiling_factor"], color="green", linewidth=1)
    ax3.set_ylabel("Soiling Factor")
    ax3.set_title("Panel Cleanliness (1.0 = clean)")
    ax3.set_ylim(0, 1.05)
    ax3.grid(True, alpha=0.3)

    # 4. Bifacial gain
    ax4 = fig.add_subplot(gs[2, 0])
    ax4.plot(sol, df["bifacial_gain_pct"], color="purple", linewidth=0.8)
    ax4.set_ylabel("Bifacial Gain (%)")
    ax4.set_title("Rear-Side Energy Contribution")
    ax4.grid(True, alpha=0.3)

    # 5. Crop DLI
    ax5 = fig.add_subplot(gs[2, 1])
    ax5.plot(sol, df["crop_dli_mol"], color="green", linewidth=0.8)
    ax5.axhline(y=8.0, color="red", linestyle="--", alpha=0.7, label="Lettuce min DLI")
    ax5.axhline(y=14.0, color="blue", linestyle="--", alpha=0.7, label="Lettuce optimal DLI")
    ax5.set_ylabel("DLI (mol/m²/day)")
    ax5.set_title("Crop Daily Light Integral")
    ax5.legend(fontsize=8)
    ax5.grid(True, alpha=0.3)

    # 6. Cumulative energy
    ax6 = fig.add_subplot(gs[3, 0])
    cumulative_kwh = df["daily_energy_wh"].cumsum() / 1000
    ax6.plot(sol, cumulative_kwh, color="red", linewidth=2)
    ax6.set_ylabel("Cumulative Energy (kWh)")
    ax6.set_xlabel("Sol")
    ax6.set_title("Cumulative Energy Production")
    ax6.grid(True, alpha=0.3)

    # 7. Solar longitude
    ax7 = fig.add_subplot(gs[3, 1])
    ax7.plot(sol, df["Ls"], color="navy", linewidth=1)
    ax7.set_ylabel("Solar Longitude Ls (°)")
    ax7.set_xlabel("Sol")
    ax7.set_title("Mars Season (Ls)")
    ax7.grid(True, alpha=0.3)

    return fig


def plot_parametric_results(df: pd.DataFrame):
    """Plot parametric sweep results as heatmaps and bar charts.

    Parameters
    ----------
    df : pd.DataFrame
        Output from parametric_sweep.
    """
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))

    # 1. Energy vs Tilt (averaged over other params)
    ax = axes[0, 0]
    tilt_group = df.groupby("tilt_deg")["mean_daily_energy_wh"].mean()
    ax.bar(tilt_group.index, tilt_group.values, color="orange", width=8)
    ax.set_xlabel("Panel Tilt (°)")
    ax.set_ylabel("Mean Daily Energy (Wh)")
    ax.set_title("Energy Output vs Panel Tilt")
    ax.grid(True, alpha=0.3, axis="y")

    # 2. Soiling vs Tilt
    ax = axes[0, 1]
    soiling_group = df.groupby("tilt_deg")["mean_soiling_factor"].mean()
    ax.bar(soiling_group.index, soiling_group.values, color="green", width=8)
    ax.set_xlabel("Panel Tilt (°)")
    ax.set_ylabel("Mean Soiling Factor")
    ax.set_title("Panel Cleanliness vs Tilt (higher = cleaner)")
    ax.set_ylim(0, 1.05)
    ax.grid(True, alpha=0.3, axis="y")

    # 3. Crop DLI vs GCR
    ax = axes[1, 0]
    gcr_group = df.groupby("gcr")["mean_crop_dli"].mean()
    ax.bar([str(g) for g in gcr_group.index], gcr_group.values, color="forestgreen")
    ax.axhline(y=8.0, color="red", linestyle="--", label="Lettuce min")
    ax.set_xlabel("Ground Coverage Ratio")
    ax.set_ylabel("Mean DLI (mol/m²/day)")
    ax.set_title("Crop Light vs Panel Coverage")
    ax.legend()
    ax.grid(True, alpha=0.3, axis="y")

    # 4. Bifacial gain vs Tilt
    ax = axes[1, 1]
    bf_group = df.groupby("tilt_deg")["mean_bifacial_gain_pct"].mean()
    ax.bar(bf_group.index, bf_group.values, color="purple", width=8)
    ax.set_xlabel("Panel Tilt (°)")
    ax.set_ylabel("Mean Bifacial Gain (%)")
    ax.set_title("Rear-Side Contribution vs Tilt")
    ax.grid(True, alpha=0.3, axis="y")

    fig.suptitle("Mars Bifacial Solar Panel — Parametric Analysis", fontsize=14, y=1.01)
    plt.tight_layout()
    return fig


def plot_configuration_comparison(results: list, labels: list):
    """Compare multiple configurations side by side.

    Parameters
    ----------
    results : list of pd.DataFrame
        Mission simulation results for each configuration.
    labels : list of str
        Labels for each configuration.
    """
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    colors = plt.cm.Set2(np.linspace(0, 1, len(results)))

    for i, (df, label, color) in enumerate(zip(results, labels, colors)):
        sol = df["absolute_sol"]

        axes[0, 0].plot(sol, df["daily_energy_wh"], label=label, color=color, linewidth=0.8)
        axes[0, 1].plot(sol, df["soiling_factor"], label=label, color=color, linewidth=1)
        axes[1, 0].plot(sol, df["crop_dli_mol"], label=label, color=color, linewidth=0.8)
        axes[1, 1].plot(sol, df["daily_energy_wh"].cumsum() / 1000, label=label, color=color, linewidth=1.5)

    axes[0, 0].set_ylabel("Daily Energy (Wh)")
    axes[0, 0].set_title("Daily Energy Output")
    axes[0, 0].legend(fontsize=7)
    axes[0, 0].grid(True, alpha=0.3)

    axes[0, 1].set_ylabel("Soiling Factor")
    axes[0, 1].set_title("Panel Cleanliness")
    axes[0, 1].grid(True, alpha=0.3)

    axes[1, 0].set_ylabel("DLI (mol/m²/day)")
    axes[1, 0].set_title("Crop Light Availability")
    axes[1, 0].axhline(y=8.0, color="red", linestyle="--", alpha=0.5)
    axes[1, 0].set_xlabel("Sol")
    axes[1, 0].grid(True, alpha=0.3)

    axes[1, 1].set_ylabel("Cumulative Energy (kWh)")
    axes[1, 1].set_title("Cumulative Production")
    axes[1, 1].set_xlabel("Sol")
    axes[1, 1].grid(True, alpha=0.3)

    fig.suptitle("Configuration Comparison — Arabia Terra", fontsize=13)
    plt.tight_layout()
    return fig
