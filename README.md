# I5 — Severe Road Collision Hotspot Prediction
__Kristofer Voodla, Kristjan Saluvere__

__Project files__  
`dft-road-casualty-statistics-collision-2025.csv` - Contains the 2025 collision records used to evaluate how many serious or fatal collisions occurred in the selected areas.  

`dft-road-casualty-statistics-casualty-2025.csv` - Contains one record per casualty, including injury severity and road user type. The collision ID links each casualty to the corresponding collision.  

`dft-road-casualty-statistics-vehicle-2025.csv` - Contains one record per vehicle involved in a reported collision. The cleaning script uses it to identify which vehicle types were involved in each collision.  

`dft-road-casualty-statistics-collision-2024.csv` - Contains the 2024 collision records used to select potential hotspots.  

`collisions_clean.csv` - Contains the cleaned 2025 data used for severity analysis, with one row per collision and fields such as weather, road type and collision severity.  

`dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025.xlsx` - Official Department for Transport data guide explaining the variables and codes used in the source files.  

`data_cleaning.py` - Cleans the 2025 collision, vehicle and casualty records, converts coded values into readable labels, and combines vehicle and casualty information into one row per collision. Outputs `collisions_clean.csv`.

`lookup.csv` - Maps local authority codes to the regions used in the analysis.  

`regional_analysis.py` - The main script that runs the hotspot test. It uses 2024 crash data to guess which 1 km² areas will have the most serious/fatal crashes in 2025. It tests three rules: all past crashes, only serious/fatal past crashes and random selection. It evaluates each rule on actual 2025 crashes and saves the results to `national_results.csv` and `regional_results.csv`.

`national_results.csv` - The overall results of Great Britain scores. Shows what percentage of 2025 serious/fatal crashes each of the three methods caught.

`regional_results.csv` - Contains the number of selected cells and the coverage of every method in each of the 11 regions.  

`regions.geojson` - Contains the region boundaries used to draw the map of Great Britain.  

`regional_map.py` - Reads `national_results.csv`, `regional_results.csv`, and `regions.geojson` to generate the national comparison chart (`national_comparison.svg`) and the regional map and chart (`regional_map.svg`).

`zoom.py` - Generates `zoom_100km.svg`, comparing 2024 top 5% hotspots (all collisions vs. serious/fatal only) against actual 2025 serious/fatal collisions in a 100 km × 100 km West Midlands window.

`IDS2026_HW07.ipynb` - Introduces the original research questions and explores the 2025 road safety data.

`IDS2026_HW10.ipynb` - Presents the final hotspot prediction methods, evaluates them on 2025 collisions, and displays the national comparison chart and regional map.  

## Motivation and Goals

Road safety authorities operate with limited resources for inspections, enforcement and infrastructure improvements, making effective hotspot prioritization important. Since serious and fatal collisions are relatively rare, relying only on previous severe collisions may overlook areas with consistently high overall collision activity.

Using official Great Britain STATS19 police reported injury collision data (2024–2025), this project tests whether ranking 1 km × 1 km grid cells by all prior collisions (including slight ones) captures more future serious and fatal collisions than ranking by prior serious/fatal collisions alone or selecting cells at random. STATS19 is the official system used by police forces in Great Britain to record road collisions that result in injury and are reported to the police.  

### Overall Project Goals
- **Evaluate hotspot prediction:** Test whether ranking 1 km × 1 km grid cells by all prior collisions captures more future serious and fatal collisions than severity-only ranking or random selection, both nationally and across all 11 regions.
- **Explore geographical patterns:** Compare how hotspot coverage and the gap between methods vary across Great Britain's regions.
- **Explore collision severity (initial analysis):** Examine how collision severity relates to weather conditions, vehicle involvement, and timing in the 2025 dataset (`IDS2026_HW07.ipynb`).

## Methodology

1. **Data preparation:** Using 2024 and 2025 Great Britain collision records, we assign each collision to a 1 km × 1 km grid cell (`location_easting_osgr`, `location_northing_osgr`) and map it to one of 11 regions via ONS local authority district codes (`lookup.csv`).
2. **Historical collision counts:** For every grid cell with at least one collision in 2024, we calculate two counts: total collisions (slight, serious, and fatal) and serious/fatal collisions only.
3. **Rank and select hotspots:** Within each region, we rank active 2024 cells in descending order under each count and select the top 5% (rounded up).
4. **Random baseline:** In each region, we randomly sample the same number of active cells without replacement and repeat this 1,000 times to estimate expected random coverage.
5. **Evaluate on unseen data:** Using 2025 serious and fatal collisions, we calculate the percentage of all serious and fatal collisions occurring inside the cells selected by each method, both nationally and per region.


## Reproducing the Analysis

To reproduce the project, download or clone the repository and make sure the original datasets and supporting files are available in the project directory.

1. **Run the hotspot prediction analysis** to generate `national_results.csv` and `regional_results.csv` (the script uses fixed random seeds, so the numbers will match exactly):
`python3 regional_analysis.py dft-road-casualty-statistics-collision-2024.csv dft-road-casualty-statistics-collision-2025.csv`

2. **Generate the figures** (`national_comparison.svg` and `regional_map.svg`):
   `python3 regional_map.py`

3. **Generate the West Midlands 100 km × 100 km comparison figure** (`zoom_100km.svg`):
   `python3 zoom.py`

All scripts and notebooks should be run from the project directory so that the file paths work correctly.

**Note on `data_cleaning.py` and `collisions_clean.csv`:** The script was created for our initial project plan to clean and filter the 2025 collision, casualty, and vehicle datasets, but it is not needed to reproduce the final hotspot analysis because our approach and plans changed. For more context on the original plan, data cleaning, how our approach changed and earlier exploratory work, see `IDS2026_HW07.ipynb` and `IDS2026_HW10.ipynb`.
