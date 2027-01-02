import ee

DATASET = "JRC/GSW1_4/GlobalSurfaceWater"  # satellite record, 1984-2025


def get_water_history(region):
    occurrence = ee.Image(DATASET).select("occurrence").unmask(0)
    image = ee.Image.cat(
        occurrence.gt(0).rename("ever"),
        occurrence.gt(0).And(occurrence.lt(75)).rename("sometimes"),
    )
    stats = image.reduceRegion(
        reducer=ee.Reducer.mean(), geometry=region,
        scale=30, maxPixels=1e9,
    ).getInfo()

    if stats.get("ever") is None:
        return {"error": "No surface water data for this area."}
    return {
        "area_with_water_ever_seen_percent": round(100 * stats["ever"], 1),
        "area_with_water_only_sometimes_percent": round(100 * stats["sometimes"], 1),
        "period": "1984-2021",
    }