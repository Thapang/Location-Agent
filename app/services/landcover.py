import ee

DATASET = "ESA/WorldCover/v200"  # land cover as of 2021

CLASS_NAMES = {
    10: "tree_cover", 20: "shrubland", 30: "grassland", 40: "cropland",
    50: "built_up", 60: "bare_or_sparse", 70: "snow_and_ice", 80: "water",
    90: "herbaceous_wetland", 95: "mangroves", 100: "moss_and_lichen",
}


def get_landcover(region, radius_m):
    scale = 10 if radius_m <= 1000 else 20
    landcover = ee.ImageCollection(DATASET).first().select("Map")

    stats = ee.Image.pixelArea().addBands(landcover).reduceRegion(
        reducer=ee.Reducer.sum().group(groupField=1, groupName="class"),
        geometry=region, scale=scale, maxPixels=1e9, tileScale=4,
    ).getInfo()

    groups = stats.get("groups", [])
    total = sum(group["sum"] for group in groups)
    if total == 0:
        return {"error": "No land cover data for this area."}

    groups.sort(key=lambda group: group["sum"], reverse=True)
    return {
        "land_cover_percent": {
            CLASS_NAMES.get(group["class"], str(group["class"])):
                round(100 * group["sum"] / total, 1)
            for group in groups
        },
        "data_year": 2021,
    }