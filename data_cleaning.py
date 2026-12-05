import pandas as pd
import numpy as np

casualties_raw = pd.read_csv("dft-road-casualty-statistics-casualty-2025.csv", dtype={"collision_index": str})
collisions_raw = pd.read_csv("dft-road-casualty-statistics-collision-2025.csv",  dtype={"collision_index": str})
vehicles_raw = pd.read_csv("dft-road-casualty-statistics-vehicle-2025.csv",  dtype={"collision_index": str})

raw_shapes = {"collisions": collisions_raw.shape, "vehicles":   vehicles_raw.shape, "casualties": casualties_raw.shape,}
print("Raw shapes:", raw_shapes)

# Use only the necessary columns
casualties_cols = [
    "collision_index", "collision_year",
    "vehicle_reference", "casualty_reference", "casualty_class",
    "casualty_severity", "casualty_type", "escooter_flag"]

collisions_cols = [
    "collision_index", "collision_year",
    "location_easting_osgr", "location_northing_osgr", "longitude", "latitude",
    "collision_severity", "number_of_vehicles", "number_of_casualties",
    "date", "day_of_week", "time", "road_type",
    "speed_limit", "light_conditions", "weather_conditions",
    "road_surface_conditions","urban_or_rural_area"]

vehicles_cols = [
    "collision_index", "collision_year",
    "vehicle_reference", "vehicle_type", "escooter_flag",]

casualties = casualties_raw[[c for c in casualties_cols if c in casualties_raw.columns]].copy()
collisions = collisions_raw[[c for c in collisions_cols if c in collisions_raw.columns]].copy()
vehicles   = vehicles_raw[[c for c in vehicles_cols if c in vehicles_raw.columns]].copy()

# Verify the source keys and the number of related records for each collision.
collision_ids = collisions["collision_index"]
if collision_ids.isna().any() or not collision_ids.is_unique:
    raise ValueError("Missing or duplicate collision_index in the collisions table.")

for records, reference, count_column in [
    (vehicles, "vehicle_reference", "number_of_vehicles"),
    (casualties, "casualty_reference", "number_of_casualties"),
]:
    keys = records[["collision_index", reference]]
    if keys.isna().any().any() or keys.duplicated().any():
        raise ValueError(f"Missing or duplicate key in {reference} records.")
    if not records["collision_index"].isin(collision_ids).all():
        raise ValueError(f"Unknown collision_index in {reference} records.")
    counts = records.groupby("collision_index").size()
    if collision_ids.map(counts).fillna(0).ne(collisions[count_column]).any():
        raise ValueError(f"Related records disagree with {count_column}.")

# Replace missing codes
casualties_neg1 = ["casualty_class", "casualty_severity", "casualty_type", "escooter_flag"]
collisions_neg1 = ["collision_severity", "day_of_week", "road_type",
                   "speed_limit", "light_conditions", "weather_conditions",
                   "road_surface_conditions", "urban_or_rural_area"]
vehicles_neg1 = ["vehicle_type", "escooter_flag"]

casualties[casualties_neg1] = casualties[casualties_neg1].replace(-1, np.nan)
collisions[collisions_neg1] = collisions[collisions_neg1].replace(-1, np.nan)
vehicles[vehicles_neg1] = vehicles[vehicles_neg1].replace(-1,np.nan)

for col in ["weather_conditions", "road_surface_conditions", "road_type"]:
    collisions[col] = collisions[col].replace(9, np.nan)
collisions["urban_or_rural_area"] = collisions["urban_or_rural_area"].replace(3, np.nan)
collisions["speed_limit"] = collisions["speed_limit"].replace(99, np.nan)
vehicles["vehicle_type"] = vehicles["vehicle_type"].replace(99, np.nan)

# Date and time
collisions["date"] = pd.to_datetime(collisions["date"], format="%d/%m/%Y", errors="coerce")
collisions["month"] = collisions["date"].dt.month
collisions["hour"] = pd.to_datetime(collisions["time"], format="%H:%M", errors="coerce").dt.hour

# Numeric codes to readable labels
severity_map = {1: "Fatal", 2: "Serious", 3: "Slight"}

weather_map = {1: "Fine", 2: "Raining", 3: "Snow",
               4: "Fine", 5: "Raining", 6: "Snow",
               7: "Fog or mist", 8: "Other"}

wind_map = {1: False, 2: False, 3: False, 4: True, 5: True, 6: True}

light_map = {1: "Daylight", 4: "Darkness - lights lit", 5: "Darkness - lights unlit",
             6: "Darkness - no lighting", 7: "Darkness - lighting unknown"}

surface_map = {1: "Dry", 2: "Wet or damp", 3: "Snow", 4: "Frost or ice",
               5: "Flood over 3cm", 6: "Oil or diesel", 7: "Mud"}

road_type_map = {1: "Roundabout", 2: "One way street", 3: "Dual carriageway",
                 6: "Single carriageway", 7: "Slip road", 12: "One way/Slip road"}

urban_map = {1: "Urban", 2: "Rural"}

cas_class_map = {1: "Driver/Rider", 2: "Passenger", 3: "Pedestrian"}

casualties["severity_label"] = casualties["casualty_severity"].map(severity_map)
casualties["casualty_class_label"] = casualties["casualty_class"].map(cas_class_map)

collisions["collision_severity"] = collisions["collision_severity"].map(severity_map)
collisions["weather"] = collisions["weather_conditions"].map(weather_map)
collisions["high_winds"] = collisions["weather_conditions"].map(wind_map).astype("boolean")
collisions["light"] = collisions["light_conditions"].map(light_map)
collisions["surface"] = collisions["road_surface_conditions"].map(surface_map)
collisions["road_type"] = collisions["road_type"].map(road_type_map)
collisions["area_type"] = collisions["urban_or_rural_area"].map(urban_map)

# Aggregate vehicle & casualty flags to 1 row per collision
vehicle_flags = vehicles.assign(is_escooter_v = (vehicles["escooter_flag"] == 1),
                                is_cyclist_v = (vehicles["vehicle_type"] == 1),
                                is_motorcycle_v = vehicles["vehicle_type"].isin([2,3,4,5,23,97]),
                                is_car_v = (vehicles["vehicle_type"] == 9)).groupby("collision_index", as_index=False).agg(
                                    has_escooter_v = ("is_escooter_v", "any"),
                                    has_cyclist = ("is_cyclist_v", "any"),
                                    has_motorcycle = ("is_motorcycle_v", "any"),
                                    has_car = ("is_car_v", "any")
                                )

casualties_flags = casualties.assign(is_escooter_c = (casualties["escooter_flag"] == 1),
                                     is_pedestrian = (casualties["casualty_class"] == 3),
                                     is_fatal = (casualties["casualty_severity"] == 1)).groupby("collision_index", as_index=False).agg(
                                         has_escooter_c = ("is_escooter_c", "any"),
                                         has_pedestrian_casualty = ("is_pedestrian", "any"),
                                         fatal_casualties = ("is_fatal", "sum")
                                     )

collisions_clean = (collisions.merge(vehicle_flags, on="collision_index", how="left", validate="one_to_one").merge(casualties_flags, on="collision_index", how="left", validate="one_to_one"))
collisions_clean["has_escooter"] = (collisions_clean["has_escooter_v"].fillna(False) |
                                     collisions_clean["has_escooter_c"].fillna(False))
bool_cols = ["has_cyclist", "has_motorcycle", "has_car", "has_pedestrian_casualty"]
collisions_clean[bool_cols] = collisions_clean[bool_cols].fillna(False).astype(bool)
collisions_clean["fatal_casualties"] = collisions_clean["fatal_casualties"].fillna(0).astype(int)
raw_cols = ["day_of_week", "time", "light_conditions",
            "weather_conditions", "road_surface_conditions", "urban_or_rural_area",
            "has_escooter_v", "has_escooter_c"]
collisions_clean = collisions_clean.drop(columns=raw_cols)

collisions_clean.to_csv("collisions_clean.csv", index=False)
casualties.to_csv("casualties_clean.csv", index=False)
vehicles.to_csv("vehicles_clean.csv", index=False)

print("--- Cleaned ---")
print(f"Casualties : {raw_shapes['casualties']} -> {casualties.shape}")
print(f"Collisions : {raw_shapes['collisions']} -> {collisions_clean.shape} (collisions_clean)")
print(f"Vehicles : {raw_shapes['vehicles']} -> {vehicles.shape}")
print(f"2025 E-scooter collisions: {collisions_clean['has_escooter'].sum():,}")


