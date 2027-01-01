import os

import httpx
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "https://api.geoapify.com/v1"


def _call(method, path, params=None, body=None):
    key = os.getenv("GEOAPIFY_API_KEY")
    if not key:
        return {"error": "GEOAPIFY_API_KEY is not set."}
    try:
        response = httpx.request(
            method, f"{BASE_URL}/{path}",
            params={**(params or {}), "apiKey": key}, json=body, timeout=30,
        )
        response.raise_for_status()
        return response.json()
    # don't include the exception text: it contains the URL with your key
    except httpx.HTTPStatusError as error:
        return {"error": f"Geoapify returned HTTP {error.response.status_code}."}
    except (httpx.HTTPError, ValueError) as error:
        return {"error": f"Geoapify request failed ({type(error).__name__})."}


def get_address(latitude, longitude):
    data = _call("GET", "geocode/reverse",
                 params={"lat": latitude, "lon": longitude, "format": "json"})
    if "error" in data:
        return data
    if not data.get("results"):
        return {"error": "No address found for this point."}
    place = data["results"][0]
    keys = ("formatted", "suburb", "city", "state", "country")
    return {key: place[key] for key in keys if key in place}


def get_travel_times(latitude, longitude, destinations, mode="walk"):
    """destinations: {name: (latitude, longitude)}; mode: walk or drive."""
    if not destinations:
        return {"error": "No destinations to route to."}
    body = {
        "mode": mode,
        "sources": [{"location": [longitude, latitude]}],  # lon first
        "targets": [{"location": [lon, lat]} for lat, lon in destinations.values()],
    }
    data = _call("POST", "routematrix", body=body)
    if "error" in data:
        return data

    result = {}
    for name, route in zip(destinations, data["sources_to_targets"][0]):
        if route.get("distance") is None or route.get("time") is None:
            result[name] = {"error": "no route found"}
        else:
            result[name] = {"distance_m": round(route["distance"]),
                            "minutes": round(route["time"] / 60, 1)}
    return {"mode": mode, "routes": result}