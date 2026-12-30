"""Create the final two-panel country comparison figure."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

GDP_SCENARIO = "SSP2"
GDP_DISCOUNT_RATE = 0.03
GDP_BASE_YEAR = 2020
GDP_END_YEAR = 2050

HIGHLIGHTS = {
    "CHN": ("China", "#D55E00"),
    "IND": ("India", "#0072B2"),
    "USA": ("USA", "#009E73"),
    "SAU": ("Saudi Arabia", "#CC79A7"),
    "RUS": ("Russia", "#7A5195"),
    #"AUS": ("Australia", "#E69F00"),
}

OFFSETS_A = {
    "CHN": (8, 8), "IND": (8, -14), "USA": (8, 0),
    "SAU": (8, 0), "RUS": (8, -8), "AUS": (-74, 8),
}
OFFSETS_B = {
    "CHN": (8, -12), "IND": (8, -14), "USA": (8, 6),
    "SAU": (8, -16), "RUS": (8, 9), "AUS": (-78, 9),
}


def add_diagonal(ax, x, y):
    low = min(np.nanmin(x), np.nanmin(y))
    high = max(np.nanmax(x), np.nanmax(y))
    pad = max((high - low) * 0.05, 0.001)
    limits = (low - pad, high + pad)
    ax.plot(limits, limits, color="#555555", lw=1.0, ls="--", zorder=1)
    ax.set_xlim(limits)
    ax.set_ylim(limits)


def add_net_outcome_note(ax):
    ax.text(
        0.03,
        0.97,
        "Net benefits",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=14,
        color="k",
        zorder=6,
    )
    
    ax.text(
        0.8,
        0.06,
        "Net losses",
        transform=ax.transAxes,
        ha="left",
        va="top",
        fontsize=14,
        color="k",
        zorder=6,
    )



def label_countries(ax, data, x_name, y_name, offsets):
    for iso, (name, color) in HIGHLIGHTS.items():
        row = data.loc[data["ISO3"].eq(iso)].iloc[0]
        ax.scatter(row[x_name], row[y_name], s=44, color=color, zorder=4)
        ax.annotate(
            name,
            (row[x_name], row[y_name]),
            xytext=offsets[iso],
            textcoords="offset points",
            color=color,
            fontsize=11,
            fontweight="semibold",
            zorder=5,
        )


def cumulative_discounted_gdp():
    """Return 2020–2050 GDP in 2020 trillions of USD, by country."""
    gdp = pd.read_csv(ROOT / "gdp_output.csv")
    gdp = gdp.loc[
        gdp["SSP"].eq(GDP_SCENARIO)
        & gdp["year"].between(GDP_BASE_YEAR, GDP_END_YEAR)
    ].copy()
    annual_years = range(GDP_BASE_YEAR, GDP_END_YEAR + 1)
    gdp = (
        gdp.pivot(index="year", columns="ISO3", values="gdp")
        .reindex(annual_years)
        .interpolate(method="index", limit_area="inside")
        .stack()
        .rename("gdp")
        .reset_index()
    )
    gdp["discounted_gdp"] = gdp["gdp"] / (
        1 + GDP_DISCOUNT_RATE
    ) ** (gdp["year"] - GDP_BASE_YEAR)
    return (
        gdp.groupby("ISO3", as_index=False)["discounted_gdp"]
        .sum()
        .rename(columns={"discounted_gdp": "cumulative_gdp"})
        .assign(cumulative_gdp=lambda data: data["cumulative_gdp"] / 1_000)
    )


def main():
    paper = pd.read_excel(ROOT / "Figure 1.xlsx", sheet_name="Capped")
    selected = paper.loc[
        (paper["Period"] == "mid-century")
        & (paper["Scenario"] == "stringent")
        & paper["Asset"].isin(
            ["Avoided economic damage", "Total fossil fuel rent loss"]
        )
    ]
    panel_a = selected.pivot(index="ISO3", columns="Asset", values="Value").reset_index()
    panel_a = panel_a.rename(columns={"Avoided economic damage": "avoided_damage"})
    panel_a["rent_loss"] = -panel_a["Total fossil fuel rent loss"]
    

    outcomes = pd.read_excel(ROOT / "Figure_1_update_fftot_d3_recapped.xlsx", sheet_name="Capped")
    selected = outcomes.loc[
        (outcomes["Period"] == "mid-century")
        & (outcomes["Scenario"] == "stringent")
        & outcomes["Asset"].isin(
            ["Avoided economic damage", "Total fossil fuel rent loss"]
        )
    ]
    panel_b = selected.pivot(index="ISO3", columns="Asset", values="Value").reset_index()
    panel_b = panel_b.rename(columns={"Avoided economic damage": "avoided_damage"})
    panel_b["rent_loss"] = -panel_b["Total fossil fuel rent loss"]

    plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=(12.4, 6.5))
    fig.subplots_adjust(left=0.09, right=0.985, bottom=0.17, top=0.84, wspace=0.31)

    ax = axes[0]
    ax.scatter(panel_a["rent_loss"],panel_a["avoided_damage"], s=18, color="#A9A9A9", alpha=0.72, zorder=2)
    add_diagonal(ax, panel_a["rent_loss"], panel_a["avoided_damage"])
    add_net_outcome_note(ax)
    label_countries(ax, panel_a, "rent_loss", "avoided_damage", OFFSETS_A)
    ax.set_title("A. Avoided economic damages and fossil fuel rent losses\nw/o calibration, 2020-2050", loc="center", fontsize=14, 
                 #fontweight="bold"
                 )
    ax.set_ylabel("Avoided economic damages (% of cumulative GDP)", fontsize= 12)
    ax.set_xlabel("Fossil fuel rent losses (% of cumulative GDP)", fontsize= 12)
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=1))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=1))
    ax.tick_params(axis="both", labelsize=12)

    ax.set_xlim([-0.002,0.1])
    ax.set_ylim([-0.002,0.01])
    
    ax = axes[1]
    ax.scatter(panel_b["rent_loss"],panel_b["avoided_damage"], s=18, color="#A9A9A9", alpha=0.72, zorder=2)
    add_diagonal(ax, panel_b["rent_loss"], panel_b["avoided_damage"])
    add_net_outcome_note(ax)
    label_countries(ax, panel_b, "rent_loss", "avoided_damage", OFFSETS_B)
    ax.set_title("B. Avoided economic damages and fossil fuel rent losses\nw/ calibration, 2020-2050", loc="center", fontsize=14, 
                 #fontweight="bold"
                 )
    ax.set_ylabel("Avoided economic damages (% of cumulative GDP)", fontsize= 12)
    ax.set_xlabel("Fossil fuel rent losses (% of cumulative GDP)", fontsize= 12)
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=1))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=1))
    ax.tick_params(axis="both", labelsize=12)

    ax.set_xlim([-0.002,0.1])
    ax.set_ylim([-0.002,0.01])
    
    fig.savefig(OUT / "sac_bcm_and_midcentury_outcomes1.png", dpi=320, bbox_inches="tight")
    fig.savefig(OUT / "sac_bcm_and_midcentury_outcomes1.pdf", bbox_inches="tight")


if __name__ == "__main__":
    main()

plt.show()
