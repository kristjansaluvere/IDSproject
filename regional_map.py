import json
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
import pandas as pd

HERE = Path(__file__).resolve().parent

def plot_regions():
    """
    Draw a map of Great Britain and a comparison chart for its 11 regions.
    """
    
    results = pd.read_csv(HERE / "regional_results.csv")
    shapes = json.loads((HERE / "regions.geojson").read_text(encoding="utf-8"))

    # Find the center of each region
    centers = {}
    for feature in shapes["features"]:
        region = feature["properties"]["na"].replace(" (ENGLAND)", "")
        
        geom = feature["geometry"]
        
        polygons = geom["coordinates"]
        if geom["type"] == "Polygon":
            polygons = [polygons]
        polygon = max(polygons, key=lambda p: len(p[0]))
        x = [point[0] for point in polygon[0]]
        y = [point[1] for point in polygon[0]]
        centers[region] = ((min(x) + max(x)) / 2, (min(y) + max(y)) / 2)

    # Sort regions North to South
    results["region_upper"] = results["region"].str.upper()
    results["latitude"] = results["region_upper"].map({name: center[1] for name, center in centers.items()})
    results = results.sort_values("latitude", ascending=False).reset_index(drop=True)
    results["number"] = range(1, len(results) + 1)
    results["label"] = results["number"].astype(str) + ". " + results["region"]

    fig, (geo, chart) = plt.subplots(1, 2, figsize=(11.5, 6.4), layout="constrained")

    # Draw the map
    colors = plt.get_cmap("YlGnBu")
    scale = Normalize(0, 6)

    for feature in shapes["features"]:
        region = feature["properties"]["na"].replace(" (ENGLAND)", "")
        geom = feature["geometry"]
        
        polygons = geom["coordinates"]
        if geom["type"] == "Polygon":
            polygons = [polygons]

        # Color for the region
        difference = -results.loc[results["region_upper"] == region, "difference_pp"].iloc[0]
        color = colors(scale(difference))

        for polygon in polygons:
            x = [point[0] for point in polygon[0]]
            y = [point[1] for point in polygon[0]]
            geo.fill(x, y, color=color, edgecolor="white", linewidth=0.45)

        # Region numbers
        number = results.loc[results["region_upper"] == region, "number"].iloc[0]
        cx, cy = centers[region]
        if region == "SOUTH EAST":
            cy -= 0.35
        
        geo.text(cx, cy, str(number),
            ha="center", va="center", fontsize=8.5, fontweight="bold", color="#243038",
            bbox=dict(boxstyle="circle,pad=0.18", facecolor="white", edgecolor="#555555", linewidth=0.6))

    geo.set_aspect(1.8)
    geo.axis("off")
    geo.set_title("All collisions vs. serious or fatal only", loc="left")

    bar = fig.colorbar(ScalarMappable(norm=scale, cmap=colors), ax=geo, orientation="horizontal", shrink=0.75)
    bar.set_label("All-collision ranking advantage (percentage points)")

    # Dumbbell chart
    for row in results.itertuples():
        chart.plot([row.severity_pct, row.all_collisions_pct], [row.label] * 2, color="#adbac1", lw=2, zorder=1)
        chart.text(row.severity_pct - 0.6, row.label, f"{row.severity_pct:.1f}%",
                   va="center", ha="right", fontsize=8.5, color="#c85b24")
        chart.text(row.all_collisions_pct + 0.6, row.label, f"{row.all_collisions_pct:.1f}%",
                   va="center", ha="left", fontsize=8.5, color="#12597c", fontweight="bold")

    chart.scatter(results["severity_pct"], results["label"],
                  color="#c85b24", label="Serious or fatal only", s=45)

    chart.scatter(results["all_collisions_pct"], results["label"],
                  color="#12597c", label="All 2024 collisions", s=45)
    
    chart.invert_yaxis()
    chart.set_xlim(0, 28)
    chart.set_xlabel("Share of 2025 serious or fatal collisions (%)")
    chart.set_title("Coverage in selected grid cells", loc="left")
    chart.legend(frameon=False, loc="lower center",
                 bbox_to_anchor=(0.5, -0.23), ncol=2)
    chart.grid(axis="x", alpha=0.2)

    chart.spines["top"].set_visible(False)
    chart.spines["right"].set_visible(False)
    chart.spines["left"].set_visible(False)
    return fig

def plot_national():
    """
    Creates a bar chart comparing the three selection methods
    """
    
    results = pd.read_csv(HERE / "national_results.csv")
    fig, ax = plt.subplots(figsize=(7, 3.4), layout="constrained")
    bars = ax.barh(results.method, results.coverage_pct, color=["#12597c", "#c85b24", "#79848d"])
    ax.invert_yaxis()
    baseline = results.loc[results.method == "Random baseline"].iloc[0]
    ax.plot([baseline.p05_pct, baseline.p95_pct], [baseline.method] * 2, "|-", color="black", lw=1.8)
    
    for bar, row in zip(bars, results.itertuples()):
        x = row.p95_pct if pd.notna(row.p95_pct) else row.coverage_pct
        ax.text(x + 0.3, bar.get_y() + bar.get_height()/2, f"{row.coverage_pct:.2f}%", va="center")
    ax.set_xlim(0, results.coverage_pct.max() * 1.22)
    
    ax.set_xlabel("Share of 2025 serious or fatal collisions (%)")
    ax.set_title("Hotspot coverage in Great Britain", loc="left")
    fig.text(0.01, -0.04, "Random baseline: mean and central 90% of 1,000 draws.", fontsize=9)
    ax.spines[["top", "right", "left"]].set_visible(False)
    
    return fig
