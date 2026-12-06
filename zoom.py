from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = Path(__file__).resolve().parent

def plot_zoom(center_x=407, center_y=287, size_km=100):
    """
    Compare 2024 top 5% hotspots (all collisions vs. serious/fatal only)
    against actual 2025 serious/fatal collisions in a 100 x 100 km window.
    """

    cols = ["collision_severity", "location_easting_osgr", "location_northing_osgr"]
    collisions24 = pd.read_csv("dft-road-casualty-statistics-collision-2024.csv", usecols=cols).dropna()
    collisions25 = pd.read_csv("dft-road-casualty-statistics-collision-2025.csv",usecols=cols).dropna()

    # Create 1 km grid coordinates for 2024
    collisions24["x"] = (collisions24["location_easting_osgr"] // 1000).astype(int)
    collisions24["y"] = (collisions24["location_northing_osgr"] // 1000).astype(int)
    collisions24["severe"] = collisions24["collision_severity"].isin([1, 2])

    # Create 1 km grid coordinates for 2025
    collisions25["x"] = (collisions25["location_easting_osgr"] // 1000).astype(int)
    collisions25["y"] = (collisions25["location_northing_osgr"] // 1000).astype(int)
    collisions25["severe"] = collisions25["collision_severity"].isin([1, 2])

    # Count collisions
    collision_counts24 = collisions24.groupby(["x", "y"])["severe"].agg(all24="size", severe24="sum")
    collision_counts25 = collisions25.groupby(["x", "y"])["severe"].agg(all25="size", severe25="sum")
    cells = collision_counts24.join(collision_counts25, how="outer").fillna(0).reset_index()

    # Selecting the study area (100 km x 100 km)
    center_x, center_y = 407, 287
    size_km = 100
    half = size_km // 2
    x_min, x_max = center_x - half, center_x + half - 1
    y_min, y_max = center_y - half, center_y + half - 1

    # Only grid squares
    box = cells[(cells["x"] >= x_min) & (cells["x"] <= x_max) &
        (cells["y"] >= y_min) & (cells["y"] <= y_max)].copy()

    # Top 5% hotspots
    active24 = box[box["all24"] > 0]
    k = int(np.ceil(len(active24) * 0.05))
    top_all = active24.sort_values(["all24", "x", "y"], ascending=[False, True, True]).head(k)
    top_severe = active24.sort_values(["severe24", "x", "y"], ascending=[False, True, True]).head(k)

    # Measure how well the hotspots perform
    total_severe25 = int(box["severe25"].sum())
    coverage_all = 100 * top_all["severe25"].sum() / total_severe25
    coverage_sev = 100 * top_severe["severe25"].sum() / total_severe25
    hit_all = int((top_all["severe25"] > 0).sum())
    hit_severe = int((top_severe["severe25"] > 0).sum())

    # Grid of actual 2025 collisions
    grid = np.zeros((size_km, size_km))

    for row in box.itertuples():
        x = int(row.x) - x_min
        y = int(row.y) - y_min 
        grid[y, x] = row.severe25

    # Create the two graphs
    fig, axes = plt.subplots(1, 2, figsize=(12, 6), sharex=True)

    extent = [x_min - 0.5, x_max + 0.5, y_min - 0.5, y_max + 0.5] # Map boundaries

    panels = [(axes[0], top_all, "steelblue",
        f"All 2024 collisions (top {k} cells)\nCoverage: {coverage_all:.1f}% ({hit_all}/{k} cells hit)"),
        (axes[1], top_severe, "darkorange",
        f"Serious/fatal 2024 only (top {k} cells)\nCoverage: {coverage_sev:.1f}% ({hit_severe}/{k} cells hit)"),]

    for ax, selected, color, title in panels: # Draws the actual 2025 collisions
        img = ax.imshow(
            grid,
            origin="lower",
            extent=extent,
            cmap="Greys",
            vmin=0,
            vmax=5,
            interpolation="nearest",)

        for row in selected.itertuples(): # Draws the coloured hotsport squares
            rect = Rectangle(
                (row.x - 0.5, row.y - 0.5), 1, 1,
                fill=False, edgecolor=color, linewidth=1.1)
            ax.add_patch(rect)

        ax.plot([], [], marker="s", linestyle="none", markersize=7,
                markerfacecolor="none", markeredgecolor=color, markeredgewidth=1.4,
                label="Selected top 5% (2024)")

        ax.set_title(title)
        ax.set_xlabel("British National Grid Easting (km)")
        ax.set_aspect("equal")
        ax.legend()

    axes[0].set_ylabel("British National Grid Northing (km)")
    axes[1].set_ylabel("British National Grid Northing (km)")

    fig.subplots_adjust(left=0.07, right=0.88, top=0.8, bottom=0.12, wspace=0.2)
    cbar_ax = fig.add_axes([0.90, 0.12, 0.02, 0.68])
    cbar = fig.colorbar(img, cax=cbar_ax, ticks=[0, 1, 2, 3, 4, 5])
    cbar.ax.set_yticklabels(["0", "1", "2", "3", "4", "5+"])
    cbar.set_label("Actual 2025 serious/fatal collisions per 1 km² cell")

    """fig.suptitle("Predicting 2025 Severe Road Collisions from 2024 Hotspots",
    fontsize=13.5, fontweight="bold", y=0.95)

    fig.text(0.5, 0.89,
    "Top 5% 1 km² cells in the West Midlands & surroundings (100 × 100 km) vs. actual 2025 severe crashes",
    ha="center", fontsize=10.5, color="#444444")"""

    fig.suptitle("Predicted Hotspots (2024) vs. Actual Severe Collisions (2025) — West Midlands & Surroundings (100 × 100 km)",
        fontsize=12.5, fontweight="bold")

    return fig

if __name__ == "__main__":
    fig = plot_zoom()
    fig.savefig(HERE / "zoom_100km.svg", format="svg", bbox_inches="tight")
    plt.show()
    plt.close(fig)
