import math

import ee

DATASET = "USGS/SRTMGL1_003"
DIRECTIONS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


def get_terrain(region):
    elevation = ee.Image(DATASET).rename("elevation")
    slope = ee.Terrain.slope(elevation).rename("slope")
    # flat ground has no meaningful facing direction
    aspect = (ee.Terrain.aspect(elevation)
              .multiply(math.pi / 180)
              .updateMask(slope.gte(2)))
    image = ee.Image.cat(elevation, slope,
                         aspect.sin().rename("east"),
                         aspect.cos().rename("north"))

    reducer = ee.Reducer.mean().combine(ee.Reducer.minMax(), sharedInputs=True)
    stats = image.reduceRegion(
        reducer=reducer, geometry=region, scale=30, maxPixels=1e9,
    ).getInfo()

    if stats.get("elevation_mean") is None:
        return {"error": "No SRTM elevation data for this area."}

    facing = "flat"
    east, north = stats.get("east_mean"), stats.get("north_mean")
    if east is not None and north is not None:
        degrees = math.degrees(math.atan2(east, north)) % 360
        facing = DIRECTIONS[round(degrees / 45) % 8]

    return {
        "elevation_mean_m": round(stats["elevation_mean"], 1),
        "elevation_min_m": stats["elevation_min"],
        "elevation_max_m": stats["elevation_max"],
        "slope_mean_deg": round(stats["slope_mean"], 1),
        "slope_max_deg": round(stats["slope_max"], 1),
        "slopes_mostly_face": facing,
    }