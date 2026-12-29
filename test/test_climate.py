from app.earth_engine import make_region
from app.services.climate import get_climate

result = get_climate(make_region(26.15468,91.7814,1000))
print(result)


