from collections import Counter
from math import asin, cos, radians, sin, sqrt

import httpx

OVERPASS_URL = "https://overpass-api.de/api/interpreter"
HEADERS = {"User-Agent": "geo-analytics-api/1.0", "Accept": "application/json"}

# result name -> (OSM key, value)
CATEGORIES = {
    "hospitals": ("amenity", "hospital"),
    "schools": ("amenity", "school"),
    "restaurants": ("amenity", "restaurant"),
    "cafes": ("amenity", "cafe"),
    "parks": ("leisure", "park"),
    "gardens": ("leisure", "garden"),
    "forests": ("landuse", "forest"),
    "water_bodies": ("natural", "water"),
    "rivers": ("waterway", "river"),
    "streams": ("waterway", "stream"),
    "bus_stops": ("highway", "bus_stop"),
    "railway_stations": ("railway", "station"),
}


def _build_query(latitude, longitude, radius_m):
    around = f"(around:{radius_m},{latitude},{longitude})"
    # nwr = points, outlines and relations
    places = "".join(f'nwr["{k}"="{v}"]{around};' for k, v in CATEGORIES.values())
    return (
        "[out:json][timeout:25];"
        f'way["building"]{around};out count;'  # count only, don't download
        f'({places}way["highway"]{around};);out tags center;'
    )


def _distance_m(lat1, lon1, lat2, lon2):
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return round(2 * 6_371_000 * asin(sqrt(a)))


def _summarise(elements, latitude, longitude):
    buildings = 0
    roads = Counter()
    places = {name: {"count": 0} for name in CATEGORIES}

    for element in elements:
        tags = element.get("tags", {})
        if element["type"] == "count":
            buildings = int(tags.get("total", 0))
            continue

        matched = False
        for name, (key, value) in CATEGORIES.items():
            if tags.get(key) != value:
                continue
            matched = True
            entry = places[name]
            entry["count"] += 1
            point = element.get("center", element)
            distance = _distance_m(latitude, longitude, point["lat"], point["lon"])

            if "nearest_m" not in entry or distance < entry["nearest_m"]:
                entry["nearest_m"] = distance
                entry["nearest_name"] = tags.get("name", "unnamed")
                entry["nearest_lat"] = point["lat"]
                entry["nearest_lon"] = point["lon"]

            # if "nearest_m" not in entry or distance < entry["nearest_m"]:
            #     entry["nearest_m"] = distance
            #     entry["nearest_name"] = tags.get("name", "unnamed")

        if not matched and element["type"] == "way" and "highway" in tags:
            roads[tags["highway"]] += 1

    return {
        "buildings_mapped": buildings,
        "road_segments_by_type": dict(roads.most_common()),
        "places": places,
    }


def get_osm_data(latitude, longitude, radius_m):
    try:
        response = httpx.post(
            OVERPASS_URL,
            data={"data": _build_query(latitude, longitude, radius_m)},
            headers=HEADERS,
            timeout=35,
            follow_redirects=True,
        )
        response.raise_for_status()
        data = response.json()
    except (httpx.HTTPError, ValueError) as error:
        return {"error": f"OpenStreetMap request failed: {error}"}

    if "remark" in data:  # server-side timeout or memory limit
        return {"error": f"OpenStreetMap result incomplete: {data['remark']}"}

    return _summarise(data.get("elements", []), latitude, longitude)