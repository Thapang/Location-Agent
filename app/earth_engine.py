import os
from functools import lru_cache

import ee
from dotenv import load_dotenv

load_dotenv()


@lru_cache  # connect only once
def init_ee():
    ee.Initialize(project=os.environ["EE_PROJECT"])


def make_region(latitude, longitude, radius_m=500):
    init_ee()
    return ee.Geometry.Point([longitude, latitude]).buffer(radius_m)    