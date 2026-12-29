import ee

DATASET = "ECMWF/ERA5_LAND/DAILY_AGGR"
START, END = "2021-01-01", "2026-01-01"  # end date is excluded


def _saturation(temp_c):
    return temp_c.multiply(17.625).divide(temp_c.add(243.04)).exp()


def _daily_values(image):
    temp = image.select("temperature_2m").subtract(273.15)
    dew = image.select("dewpoint_temperature_2m").subtract(273.15)
    humidity = _saturation(dew).divide(_saturation(temp)).multiply(100)
    wind = image.select("u_component_of_wind_10m").hypot(
        image.select("v_component_of_wind_10m"))
    # metres per day -> mm per year once averaged
    rain = image.select("total_precipitation_sum").multiply(1000 * 365.25)
    return ee.Image.cat(
        temp.rename("temperature_c"),
        humidity.rename("relative_humidity_pct"),
        wind.rename("wind_speed_ms"),
        rain.rename("annual_rainfall_mm"),
    )


def get_climate(region):
    climate = (ee.ImageCollection(DATASET)
               .filterDate(START, END)
               .map(_daily_values)
               .mean())
    stats = climate.reduceRegion(
        reducer=ee.Reducer.mean(), geometry=region,
        scale=100, maxPixels=1e9,
    ).getInfo()

    if not stats or any(value is None for value in stats.values()):
        return {"error": "No ERA5-Land data here (possibly sea or coast)."}
    result = {key: round(value, 1) for key, value in stats.items()}
    result["period"] = "2021-2025 average"
    return result