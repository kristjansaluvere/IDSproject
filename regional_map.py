import json
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
import pandas as pd

HERE = Path(__file__).resolve().parent


def plot_regions():
    results = pd.read_csv(HERE / "regional_results.csv").sort_values("difference_pp")
    shapes = json.loads((HERE / "regions.geojson").read_text(encoding="utf-8"))
    advantage = (-results.set_index("region").difference_pp).rename(index=str.upper)
    fig, (geo, chart) = plt.subplots(1, 2, figsize=(11, 6.3), layout="constrained")
    colors = plt.get_cmap("YlGnBu")
    scale = Normalize(0, 6)
    
    for feature in shapes["features"]:
        region = feature["properties"]["na"].replace(" (ENGLAND)", "")
        color = colors(scale(advantage[region]))
        geom = feature["geometry"]
        polygons = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for polygon in polygons:
            x, y = zip(*polygon[0])
            geo.fill(x, y, color=color, edgecolor="white", linewidth=0.45)
            
    geo.set_aspect(1.8)
    geo.axis("off")
    geo.set_title("All collisions vs. serious or fatal only", loc="left")
    bar = fig.colorbar(ScalarMappable(norm=scale, cmap=colors), ax=geo, orientation="horizontal", shrink=0.75)
    bar.set_label("All-collision ranking advantage (percentage points)")
    
    for row in results.itertuples():
        chart.plot([row.severity_pct, row.all_collisions_pct], [row.region]*2, color="#adbac1", lw=2)
        
    for column, label, color in [("all_collisions_pct", "All 2024 collisions", "#12597c"), ("severity_pct", "Serious or fatal only", "#c85b24")]:
        chart.scatter(results[column], results.region, label=label, color=color, s=40, zorder=3)
        
    chart.invert_yaxis()
    chart.set_xlim(0, 25)
    chart.set_xlabel("Share of 2025 serious or fatal collisions (%)")
    chart.set_title("Coverage in selected grid cells", loc="left")
    chart.legend(frameon=False, loc="lower center", bbox_to_anchor=(0.5,-0.23), ncol=2)
    chart.grid(axis="x", alpha=0.2)
    chart.spines[["top","right","left"]].set_visible(False)
    return fig

def plot_national():
    results = pd.read_csv(HERE / "national_results.csv")
    fig, ax = plt.subplots(figsize=(7, 3.4), layout="constrained")
    bars = ax.barh(results.method, results.coverage_pct, color=["#12597c", "#c85b24", "#79848d"])
    ax.invert_yaxis()
    random = results.loc[results.method == "Random baseline"].iloc[0]
    ax.plot([random.p05_pct, random.p95_pct], [random.method] * 2, "|-", color="black", lw=1.8)
    
    for bar, row in zip(bars, results.itertuples()):
        x = row.p95_pct if pd.notna(row.p95_pct) else row.coverage_pct
        ax.text(x + 0.3, bar.get_y() + bar.get_height()/2, f"{row.coverage_pct:.2f}%", va="center")
    ax.set_xlim(0, results.coverage_pct.max() * 1.22)
    
    ax.set_xlabel("Share of 2025 serious or fatal collisions (%)")
    ax.set_title("Hotspot coverage in Great Britain", loc="left")
    fig.text(0.01, -0.04, "Random baseline: mean and central 90% of 1,000 draws.", fontsize=9)
    ax.spines[["top", "right", "left"]].set_visible(False)
    
    return fig
