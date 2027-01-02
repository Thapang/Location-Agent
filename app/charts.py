def build_charts(data: dict) -> list:
    charts = []

    land = data.get("check_land_cover", {}).get("land_cover_percent")
    if land:
        charts.append({"type": "pie", "title": "Land cover", "unit": "%",
                       "labels": list(land), "values": list(land.values())})

    routes = data.get("check_travel_times", {}).get("routes", {})
    good = {name: r["minutes"] for name, r in routes.items() if "minutes" in r}
    if good:
        mode = data["check_travel_times"]["mode"]
        charts.append({"type": "bar", "title": f"Minutes to nearest ({mode})",
                       "unit": "min", "labels": list(good),
                       "values": list(good.values())})

    places = data.get("check_nearby_places", {}).get("places", {})
    counts = {name: p["count"] for name, p in places.items() if p["count"]}
    if counts:
        charts.append({"type": "bar", "title": "Mapped places nearby",
                       "unit": "places", "labels": list(counts),
                       "values": list(counts.values())})
    return charts