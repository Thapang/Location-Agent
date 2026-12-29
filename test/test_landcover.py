from app.earth_engine import make_region
from app.services.landcover import get_landcover

radius = 1000
print(get_landcover(make_region(26.15468, 91.7814, radius), radius))