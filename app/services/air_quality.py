import httpx

URL = "https://air-quality-api.open-meteo.com/v1/air-quality"


def get_air_quality(latitude, longitude):
    params = {"latitude": latitude, "longitude": longitude,
              "hourly": "pm2_5,pm10", "past_days": 30, "forecast_days": 1}
    try:
        response = httpx.get(URL, params=params, timeout=30)
        response.raise_for_status()
        hourly = response.json()["hourly"]
    except (httpx.HTTPError, ValueError, KeyError) as error:
        return {"error": f"Air quality request failed: {error}"}

    result = {"period": "about the last 30 days"}
    for name in ("pm2_5", "pm10"):
        values = [v for v in hourly.get(name, []) if v is not None]
        if not values:
            return {"error": "No air quality data for this point."}
        result[f"{name}_avg_ugm3"] = round(sum(values) / len(values), 1)
    return result