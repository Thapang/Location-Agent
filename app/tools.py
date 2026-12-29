import ee
from langchain.tools import ToolRuntime, tool

from app.context import Location
from app.earth_engine import init_ee


def make_region(loc: Location):
    init_ee()
    return ee.Geometry.Point([loc.longitude, loc.latitude]).buffer(loc.radius_m)


