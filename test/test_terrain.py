from app.earth_engine import make_region
from app.services.terrain import get_terrain

print(get_terrain(make_region(26.15468, 91.7814, 1000)))