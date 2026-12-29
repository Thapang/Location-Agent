from datetime import date, timedelta

import ee

DATASET = "COPERNICUS/S2_SR_HARMONIZED"
# no data, defective, cloud shadow, clouds, cirrus, snow
BAD_CLASSES = [0, 1, 3, 8, 9, 10, 11]


def _mask_clouds(image):
    scl = image.select("SCL")
    good = scl.remap(BAD_CLASSES, [0] * len(BAD_CLASSES), 1)
    return image.updateMask(good)


def get_ndvi(region, radius_m):
    end = date.today()
    start = end - timedelta(days=365)
    scale = 10 if radius_m <= 1000 else 20

    collection = (ee.ImageCollection(DATASET)
                  .filterBounds(region)
                  .filterDate(start.isoformat(), end.isoformat())
                  .filter(ee.Filter.lt("CLOUDY_PIXEL_PERCENTAGE", 60))
                  .map(_mask_clouds))

    count = collection.size().getInfo()
    if count == 0:
        return {"error": "No usable Sentinel-2 images for this area."}

    ndvi = collection.median().normalizedDifference(["B8", "B4"]).rename("ndvi")
    stats = ndvi.reduceRegion(
        reducer=ee.Reducer.mean(), geometry=region,
        scale=scale, maxPixels=1e9, tileScale=4,
    ).getInfo()

    if stats.get("ndvi") is None:
        return {"error": "No cloud-free pixels in this area."}

    return {
        "ndvi_mean": round(stats["ndvi"], 2),
        "period": f"{start} to {end}",
        "images_searched": count,
    }