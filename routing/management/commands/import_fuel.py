import csv
from pathlib import Path
from decimal import Decimal

from django.core.management.base import BaseCommand
from routing.models import FuelStation


class Command(BaseCommand):
    help = "Import fuel stations from CSV"

    def handle(self, *args, **kwargs):

        file_path = (
            Path(__file__).resolve().parents[2]
            / "data"
            / "fuel-prices.csv"
        )

        stations = []
        seen = set()

        with open(file_path, newline="", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            for row in reader:
                key = tuple(row.items())

                if key in seen:
                    continue

                seen.add(key)

                stations.append(
                    FuelStation(
                        opis_id=int(row["OPIS Truckstop ID"]),
                        name=row["Truckstop Name"],
                        address=row["Address"],
                        city=row["City"],
                        state=row["State"],
                        rack_id=int(row["Rack ID"]),
                        retail_price=Decimal(row["Retail Price"]),
                    )
                )

        FuelStation.objects.bulk_create(
            stations,
            batch_size=1000
        )

        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully imported {len(stations)} fuel stations."
            )
        )