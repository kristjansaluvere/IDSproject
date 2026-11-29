# I5 — Road Collision Hotspot Prediction and Severity Analysis
__Kristofer Voodla, Kristjan Saluvere__

__Project files__  
`dft-road-casualty-statistics-collision-2025.csv` - Contains the 2025 collision records used to evaluate how many serious or fatal collisions occurred in the selected areas.  

`dft-road-casualty-statistics-casualty-2025.csv` - Contains one record per casualty, including injury severity and road user type. The collision ID links each casualty to the corresponding collision.  

`dft-road-casualty-statistics-vehicle-2025.csv` - Contains one record per vehicle involved in a reported collision. The cleaning script uses it to identify which vehicle types were involved in each collision.  

`dft-road-casualty-statistics-collision-2024.csv` - Contains the 2024 collision records used to select potential hotspots.  

`collisions_clean.csv` - Contains the cleaned 2025 data used for severity analysis, with one row per collision and fields such as weather, road type and collision severity.  

`dft-road-casualty-statistics-road-safety-open-dataset-data-guide-2025 (1).xlsx` - Official Department for Transport data guide explaining the variables and codes used in the source files.  

`data_cleaning.py` - Cleans the 2025 collision, vehicle and casualty records, converts coded values into readable labels, and combines vehicle and casualty information into one row per collision. 

`Regional_analysis.py` - Compares three hotspot selection methods using 2024 and 2025 collision data and writes the national and regional results to CSV files.  

`regional_map.py` - Reads the results and creates the national comparison chart (plot_national()) and the regional map and chart (plot_regions()).  

`lookup.csv` - Maps local authority codes to the regions used in the analysis.  

`regions.geojson` - Contains the region boundaries used to draw the map of Great Britain.  

`national_results.csv` - Contains national coverage for all three methods and the range from the random baseline simulations.  

`regional_results.csv` - Contains the number of selected cells and the coverage of each method in each region.  

`IDS2026_HW07.ipynb` - Introduces the original research questions and explores the 2025 road safety data, including how collision severity varies by weather condition.  

`IDS2026_HW10.ipynb` - Presents the final hotspot prediction methods, evaluates them on 2025 collisions, and displays the national comparison chart and regional map.  

## Motivation and Goals

Road safety authorities operate with limited resources for inspections, enforcement, and infrastructure improvements, making effective hotspot prioritization important. Since serious and fatal collisions are relatively rare, relying only on previous severe collisions may overlook areas with consistently high overall collision activity.

Using official Great Britain STATS19 road safety data from 2024–2025, this project investigates whether total collision frequency provides a stronger spatial signal for identifying future serious and fatal collision hotspots. We also explore regional differences in hotspot coverage and examine how collision severity and vehicle involvement relate to weather conditions and collision timing.

### Overall Project Goals

- **Evaluate hotspot prediction.** Determine whether ranking grid cells by all previous collisions identifies more future serious and fatal collisions than severity-based ranking or random selection, both nationally and across the 11 regions.
- **Explore geographical patterns.** Examine how hotspot coverage and collision concentration vary across Great Britain, and consider whether geographical characteristics such as urban and rural settings or road environments could help explain regional differences.
- **Investigate collision severity.** Explore how weather conditions and vehicle involvement relate to collision severity and the timing of recorded collisions.

### 1. Spatial Hotspot Prediction (2024 -> 2025)

- **Grid.** Divide Great Britain into 1 × 1 km cells using `location_easting_osgr` and `location_northing_osgr`, grouped into 11 regions.
- **Methods.** Using 2024 data, select the top 5% of active cells in each region based on all collisions. Compare this with selecting the same number of cells based only on serious or fatal collisions, and benchmark both against random selection.
- **Evaluation.** Measure the percentage of serious or fatal collisions in 2025 that occurred within the selected cells. All methods select the same number of cells per region, keeping the comparison fair.
- **Output.** A regional map and a national comparison chart showing how much of the 2025 serious or fatal collisions each method captures (19.04% for all-collision ranking, 15.47% for severity-based ranking, and 3.89% for random selection).

### 2. Descriptive Analyses (2025)

- **Weather and severity.** How does collision severity vary across weather conditions? Use a heatmap based on the cleaned `weather` column to compare the proportions of slight, serious, and fatal collisions within each weather category, alongside the number of recorded collisions.

## Reproducing the Analysis

To reproduce the project, download or clone the repository and make sure the original STATS19 datasets and supporting files are available in the project directory.

Start by running `data_cleaning.py` to clean and combine the 2025 collision, vehicle and casualty data. This generates `collisions_clean.csv`, which is used for the descriptive analysis.

Next, run `Regional_analysis.py` to perform the hotspot analysis using the 2024 and 2025 collision datasets. This generates `national_results.csv` and `regional_results.csv`, containing the national and regional results.

Finally, open `IDS2026_HW10.ipynb` and run the notebook cells in order to reproduce the analysis and visualizations, including the national comparison chart, regional map and weather severity heatmap.

`IDS2026_HW07.ipynb` contains the original data exploration and initial research questions.

All scripts and notebooks should be run from the project directory so that the file paths work correctly.
