from typing import Literal

from langchain.tools import ToolRuntime, tool

from app.context import Location
from app.earth_engine import make_region
from app.services.climate import get_climate
from app.services.geoapify import get_address, get_travel_times
from app.services.landcover import get_landcover
from app.services.ndvi import get_ndvi
from app.services.osm import get_osm_data
from app.services.terrain import get_terrain
from app.services.air_quality import get_air_quality
from app.services.water import get_water_history


def _earth_engine(service, loc: Location, *args) -> dict:
    """Run an Earth Engine service; return an error instead of crashing."""
    try:
        region = make_region(loc.latitude, loc.longitude, loc.radius_m)
        return service(region, *args)
    except Exception as error:
        return {"error": f"Earth Engine check failed: {error}"}


@tool
def check_climate(runtime: ToolRuntime[Location]) -> dict:
    """Average temperature, humidity, wind and annual rainfall, 2021-2025."""
    return _earth_engine(get_climate, runtime.context)


@tool
def check_terrain(runtime: ToolRuntime[Location]) -> dict:
    """Elevation, slope and the direction slopes face."""
    return _earth_engine(get_terrain, runtime.context)


@tool
def check_land_cover(runtime: ToolRuntime[Location]) -> dict:
    """Percent of the area that is built up, trees, crops, water etc. (2021)."""
    return _earth_engine(get_landcover, runtime.context, runtime.context.radius_m)


@tool
def check_vegetation(runtime: ToolRuntime[Location]) -> dict:
    """Greenness (NDVI) of the area over the last 12 months."""
    return _earth_engine(get_ndvi, runtime.context, runtime.context.radius_m)


@tool
def check_nearby_places(runtime: ToolRuntime[Location]) -> dict:
    """Mapped hospitals, schools, food, parks, water, transport, roads and
    buildings nearby. Distances are straight-line."""
    loc = runtime.context
    return get_osm_data(loc.latitude, loc.longitude, loc.radius_m)


@tool
def check_travel_times(
    runtime: ToolRuntime[Location], mode: Literal["walk", "drive"] = "walk"
) -> dict:
    """Real route distance and minutes to the nearest hospital, school and
    bus stop found within the radius."""
    loc = runtime.context
    data = get_osm_data(loc.latitude, loc.longitude, loc.radius_m)
    if "error" in data:
        return data
    places = data["places"]
    destinations = {
        name: (places[name]["nearest_lat"], places[name]["nearest_lon"])
        for name in ("hospitals", "schools", "bus_stops")
        if places[name]["count"]
    }
    return get_travel_times(loc.latitude, loc.longitude, destinations, mode)

@tool
def check_air_quality(runtime: ToolRuntime[Location]) -> dict:
    """Average PM2.5 and PM10 over the last 30 days, at city-area detail."""
    loc = runtime.context
    return get_air_quality(loc.latitude, loc.longitude)


@tool
def check_water_history(runtime: ToolRuntime[Location]) -> dict:
    """Where satellites have seen surface water. It misses much street and
    short-lived flooding, so zero does not mean no flood risk."""
    return _earth_engine(get_water_history, runtime.context)


@tool
def check_address(runtime: ToolRuntime[Location]) -> dict:
    """Locality, city and state of the selected point."""
    loc = runtime.context
    return get_address(loc.latitude, loc.longitude)


TOOLS = [
    check_climate, check_terrain, check_land_cover, check_vegetation,
    check_nearby_places, check_travel_times, check_address,check_air_quality,check_water_history
]




