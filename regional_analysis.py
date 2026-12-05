from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
grid = ["region", "x", "y"]

def count_cells(path, lookup):
    """
    Takes the collision dataset and counts how many collisions and
    how many serious/fatal collisions occured in each 1 km grid cell within each region
    """
    
    cols = ["local_authority_ons_district", "collision_severity", "collision_year",
            "location_easting_osgr", "location_northing_osgr"]
    
    data = pd.read_csv(path, usecols=cols)
    data["region"] = data["local_authority_ons_district"].map(lookup)
    
    valid = data.dropna(subset=["region", "location_easting_osgr", "location_northing_osgr"]).copy()
    valid["x"] = valid["location_easting_osgr"] // 1000
    valid["y"] = valid["location_northing_osgr"] // 1000
    valid["severe"] = valid["collision_severity"].isin([1, 2])
    
    return valid.groupby(grid)["severe"].agg(["size", "sum"])

def analyze(path24, path25, national_draws=None):
    """
    Uses the 2024 collision data to select the top 5% of grid cells in each region,
    then checks how many serious/fatal collisions occurred in those same cells in 2025
    """
    
    lookup = pd.read_csv(HERE / "lookup.csv").dropna().drop_duplicates().set_index("code").region
    
    train = count_cells(path24, lookup)
    test = count_cells(path25, lookup)
    
    rows = []
    
    rng = np.random.default_rng(2024) # Generates random priorities to break ties at the 5% cutoff
    random_rng = np.random.default_rng(2025) # Generates random selections for the baseline

    # Analyse each region separately
    for region, group in train.groupby(level="region"):
        k = int(np.ceil(len(group) * 0.05)) # Only top 5% of candidate grid cells

        # Gets serious/fatal collision counts in 2025 for the same cells
        observed = test.loc[region, "sum"]
        hits = observed.reindex(group.droplevel("region").index, fill_value=0).to_numpy()
        total = int(observed.sum()) 
        row = {"region": region, "candidate_cells": len(group), "selected_cells": k, "severe_2025": total}
        ties = []

        # Compares selection based on total collisions and serious/fatal collisions
        for name, col in [("all_collisions", "size"), ("severity", "sum")]:
            counts = group[col].to_numpy()
            selected = np.argsort(-counts, kind="stable")[:k] # Cells with the highest 2024 collision counts

            # Identify cells above the selections threshold and cells tied at it
            cut = counts[selected[-1]]
            fixed = counts > cut
            tied = np.flatnonzero(counts == cut)
            slots = k - fixed.sum()

            # Calculates how many serious/fatal collisions the selected cells captured
            row[name + "_hits"] = hits[selected].sum()
            row[name + "_pct"] = 100 * hits[selected].sum() / total
            row[name + "_tied"] = len(tied)
            row[name + "_slots"] = slots
            
            ties.append((hits[fixed].sum(), tied, slots))

        # Tests how much the results change depending on tied cells selection
        differences = []
        for _ in range(1000):
            priority = rng.random(len(group)) # Each cell gets a random priority
            values = []
            
            for fixed_hits, tied, slots in ties:
                chosen = tied[np.argsort(priority[tied])[:slots]]
                values.append(fixed_hits + hits[chosen].sum()) # 2025 total captures
                
            differences.append(100 * (values[1] - values[0]) / total) # Difference in coverage between two selection methods
            
        row["difference_pp"] = row["severity_pct"] - row["all_collisions_pct"]
        row["tie_p05_pp"], row["tie_p95_pp"] = np.quantile(differences, [0.05, 0.95])
        
        draws = np.zeros(1000, dtype=int) # Baseline

        # Compare against random selection
        for trial in range(len(draws)):
            chosen = random_rng.choice(len(group), size=k, replace=False)
            draws[trial] = hits[chosen].sum()

        # Combines regional random selections for the national analysis    
        if national_draws is not None:
            national_draws += draws
            
        shares = 100 * draws / total # Random region baseline coverage
        
        row["random_mean_pct"] = shares.mean()
        row["random_p05_pct"], row["random_p95_pct"] = np.quantile(shares, [0.05, 0.95])
        rows.append(row)
                   
    return pd.DataFrame(rows)


if __name__ == "__main__":
    national_draws = np.zeros(1000, dtype=int)
    results = analyze(*sys.argv[1:], national_draws=national_draws)
    
    total = results["severe_2025"].sum()
    shares = 100 * national_draws / total # National random coverage
    
    summary = pd.DataFrame({
        "method": ["All collisions", "Serious or fatal only", "Random baseline"],
        "coverage_pct": [100 * results["all_collisions_hits"].sum() / total,
                         100 * results["severity_hits"].sum() / total, shares.mean()],
        "p05_pct": [np.nan, np.nan, np.quantile(shares, 0.05)],
        "p95_pct": [np.nan, np.nan, np.quantile(shares, 0.95)],})
    
    summary.to_csv(HERE / "national_results.csv", index=False)
    results.to_csv(HERE / "regional_results.csv", index=False)
