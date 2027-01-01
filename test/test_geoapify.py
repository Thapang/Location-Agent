from app.services.geoapify import get_address, get_travel_times
from app.services.osm import get_osm_data

lat, lon = 26.15468, 91.7814
print(get_address(lat, lon))

places = get_osm_data(lat, lon, 1000)["places"]
destinations = {
    name: (places[name]["nearest_lat"], places[name]["nearest_lon"])
    for name in ("hospitals", "schools", "bus_stops")
    if places[name]["count"]
}
print(get_travel_times(lat, lon, destinations))