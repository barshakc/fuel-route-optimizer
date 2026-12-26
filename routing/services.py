import csv
from functools import lru_cache
from math import asin, cos, radians, sin, sqrt

import requests
from django.conf import settings

from routing.management.commands.geocode_stations import normalize
from routing.models import FuelStation

OSRM_URL = "https://router.project-osrm.org/route/v1/driving/"
METERS_PER_MILE = 1609.344
CELL = 0.25  # grid cell size in degrees


@lru_cache(maxsize=1)
def load_cities():
    path = settings.BASE_DIR / "routing" / "data" / "uscities.csv"
    cities = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = (normalize(row["city"]), row["state_id"])
            cities.setdefault(key, (float(row["lat"]), float(row["lng"])))
    return cities


def find_location(text):
    """Turn 'Dallas, TX' into (lat, lon)."""
    city, _, state = text.rpartition(",")
    key = (normalize(city), state.strip().upper())
    if key not in load_cities():
        raise ValueError(f"Unknown US location: '{text}'. Use 'City, ST'.")
    return load_cities()[key]


def get_route(start, finish):
    """One OSRM call. Returns (miles, [[lon, lat], ...])."""
    url = f"{OSRM_URL}{start[1]},{start[0]};{finish[1]},{finish[0]}"
    response = requests.get(
        url,
        params={"overview": "full", "geometries": "geojson"},
        headers={"User-Agent": "fuel-route-optimizer"},
        timeout=15,
    )
    response.raise_for_status()
    route = response.json()["routes"][0]
    return route["distance"] / METERS_PER_MILE, route["geometry"]["coordinates"]


def haversine(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(radians, (lat1, lon1, lat2, lon2))
    a = (sin((lat2 - lat1) / 2) ** 2
         + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2)
    return 2 * 3958.8 * asin(sqrt(a))


def stations_along_route(points, total_miles, max_offset=10):
    # Keep about one route point per mile, stored in a grid for fast lookup
    grid = {}
    travelled = last_kept = 0.0
    prev_lon, prev_lat = points[0]
    for i, (lon, lat) in enumerate(points):
        travelled += haversine(prev_lat, prev_lon, lat, lon)
        prev_lon, prev_lat = lon, lat
        if i == 0 or travelled - last_kept >= 1:
            last_kept = travelled
            cell = (int(lat // CELL), int(lon // CELL))
            grid.setdefault(cell, []).append((lat, lon, travelled))
    scale = total_miles / travelled if travelled else 1

    found = {}
    stations = FuelStation.objects.filter(latitude__isnull=False).values(
        "opis_id", "name", "address", "city", "state",
        "retail_price", "latitude", "longitude",
    )
    for s in stations:
        row, col = int(s["latitude"] // CELL), int(s["longitude"] // CELL)
        best = None
        for r in (row - 1, row, row + 1):
            for c in (col - 1, col, col + 1):
                for lat, lon, mile in grid.get((r, c), []):
                    d = haversine(s["latitude"], s["longitude"], lat, lon)
                    if d <= max_offset and (best is None or d < best[0]):
                        best = (d, mile)
        if best:
            s["mile"] = round(best[1] * scale, 1)
            s["price"] = float(s.pop("retail_price"))
            # Duplicate IDs: keep the cheapest price
            old = found.get(s["opis_id"])
            if old is None or s["price"] < old["price"]:
                found[s["opis_id"]] = s

    return sorted(found.values(), key=lambda s: s["mile"])