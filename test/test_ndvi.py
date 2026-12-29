from app.earth_engine import make_region
from app.services.ndvi import get_ndvi

radius = 1000
print(get_ndvi(make_region(26.15468, 91.7814, radius), radius))