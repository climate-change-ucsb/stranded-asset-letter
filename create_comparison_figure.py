"""Create the final two-panel country comparison figure."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.ticker import PercentFormatter


ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
OUT.mkdir(exist_ok=True)

HIGHLIGHTS = {
    "CHN": ("China", "#D55E00"),
    "IND": ("India", "#0072B2"),
    "USA": ("USA", "#009E73"),
    "SAU": ("Saudi Arabia", "#CC79A7"),
    "RUS": ("Russia", "#7A5195"),
    #"AUS": ("Australia", "#E69F00"),
}

OFFSETS_A = {
    "CHN": (8, 8), "IND": (8, -14), "USA": (8, 10),
    "SAU": (8, -18), "RUS": (8, 10), "AUS": (-74, 8),
}
OFFSETS_B = {
    "CHN": (8, -18), "IND": (8, -14), "USA": (8, 10),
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


def main():
    paper = pd.read_excel(ROOT / "our paper.xlsx", sheet_name="Figure 2")
    paper = paper.rename(columns={paper.columns[0]: "ISO3"})
    panel_a = pd.DataFrame(
        {
            "ISO3": paper["ISO3"],
            "SAC": paper.iloc[:, 1] + paper.iloc[:, 2],
            "BCM": paper.iloc[:, 5],
        }
    ).dropna()

    outcomes = pd.read_excel(ROOT / "Figure 1.xlsx", sheet_name="Capped")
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
    ax.scatter(panel_a["SAC"], panel_a["BCM"], s=18, color="#A9A9A9", alpha=0.72, zorder=2)
    add_diagonal(ax, panel_a["SAC"], panel_a["BCM"])
    label_countries(ax, panel_a, "SAC", "BCM", OFFSETS_A)
    ax.set_title("A. Benefits of climate-change mitigation\nand stranded-asset costs, 2020–2050", loc="center", fontsize=14, 
                 #fontweight="bold"
                 )
    ax.set_xlabel("Stranded-asset cost (trillion 2020 USD)", fontsize= 12)
    ax.set_ylabel("Benefits of climate-change mitigation (trillion 2020 USD)", fontsize= 12)
    ax.tick_params(axis="both", labelsize=12)

    ax = axes[1]
    ax.scatter(panel_b["avoided_damage"], panel_b["rent_loss"], s=18, color="#A9A9A9", alpha=0.72, zorder=2)
    add_diagonal(ax, panel_b["avoided_damage"], panel_b["rent_loss"])
    label_countries(ax, panel_b, "avoided_damage", "rent_loss", OFFSETS_B)
    ax.set_title("B. Avoided economic damages and\nfossil-fuel rent loss, mid-century", loc="center", fontsize=14, 
                 #fontweight="bold"
                 )
    ax.set_xlabel("Avoided economic damage (% of GDP)", fontsize= 12)
    ax.set_ylabel("Fossil-fuel rent loss (% of GDP)", fontsize= 12)
    ax.xaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=1))
    ax.yaxis.set_major_formatter(PercentFormatter(xmax=1, decimals=1))
    ax.tick_params(axis="both", labelsize=12)

    fig.savefig(OUT / "sac_bcm_and_midcentury_outcomes.png", dpi=320, bbox_inches="tight")
    fig.savefig(OUT / "sac_bcm_and_midcentury_outcomes.pdf", bbox_inches="tight")


if __name__ == "__main__":
    main()

plt.show()
