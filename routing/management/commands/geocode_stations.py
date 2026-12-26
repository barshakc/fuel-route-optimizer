import csv

from django.conf import settings
from django.core.management.base import BaseCommand

from routing.models import FuelStation


def normalize(city):
    city = city.lower().replace(".", "").replace("'", "")
    city = " ".join(city.split())
    for long, short in (("saint ", "st "), ("fort ", "ft "), ("mount ", "mt ")):
        if city.startswith(long):
            city = short + city[len(long):]
    return city


class Command(BaseCommand):
    help = "Add city coordinates to fuel stations"

    def handle(self, *args, **options):
        path = settings.BASE_DIR / "routing" / "data" / "uscities.csv"
        cities = {}

        with open(path, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                key = (normalize(row["city"]), row["state_id"])
                cities.setdefault(key, (float(row["lat"]), float(row["lng"])))

        matched = []
        unmatched = 0
        for station in FuelStation.objects.all():
            key = (normalize(station.city), station.state.strip().upper())
            if key in cities:
                station.latitude, station.longitude = cities[key]
                matched.append(station)
            else:
                unmatched += 1

        FuelStation.objects.bulk_update(
            matched, ["latitude", "longitude"], batch_size=500
        )
        self.stdout.write(f"Matched: {len(matched)}, unmatched: {unmatched}")