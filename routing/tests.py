from django.test import SimpleTestCase

from .optimizer import plan_fuel_stops


def station(mile, price):
    return {"mile": mile, "price": price, "city": "Test"}


class FuelPlanTests(SimpleTestCase):
    def test_short_trip_needs_one_stop(self):
        stops, total = plan_fuel_stops([station(0, 3.0)], 300)
        self.assertEqual(len(stops), 1)
        self.assertEqual(total, 90.0)

    def test_buys_only_enough_to_reach_cheaper_station(self):
        stops, total = plan_fuel_stops(
            [station(0, 4.0), station(300, 3.0)], 800
        )
        self.assertEqual([s["gallons"] for s in stops], [30.0, 50.0])
        self.assertEqual(total, 270.0)

    def test_gap_longer_than_range_fails(self):
        with self.assertRaises(ValueError):
            plan_fuel_stops([station(0, 3.0)], 1200)

    def test_no_station_near_start_fails(self):
        with self.assertRaises(ValueError):
            plan_fuel_stops([station(100, 3.0)], 300)