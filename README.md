# Fuel Route Optimizer

A Django API that returns a driving route between two US locations,
cost-effective fuel stops, and the total fuel cost.

## Setup
```bash
python -m venv venv
venv\Scripts\activate        # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py import_fuel
python manage.py geocode_stations
python manage.py runserver
```

## Endpoints
- `GET /api/route/?start=Dallas, TX&finish=Chicago, IL` (JSON)
- `GET /api/map/?start=Dallas, TX&finish=Chicago, IL` (interactive map)
- `GET /api/health/`

## How it works
1. Start and finish are looked up in a local US city file.
2. One OSRM call returns the route.
3. Stations within about 10 miles of the route are found using a grid.
4. The cheapest station in each route section is kept. The planner buys
   just enough to reach a cheaper station, otherwise it finishes or fills up.

## Assumptions and limitations
- Range is 500 miles and fuel economy is 10 mpg.
- The truck starts empty, so the total covers all fuel for the trip.
- Stations are placed at their city centre; unmatched ones are skipped.
- Grouping stations by section reduces small stops, so the plan is close to,
  but not strictly, the lowest possible cost.
- The OSRM demo server is for light use only.

## Tests
`python manage.py test routing`

## Data credits
US city data: SimpleMaps. Map and routing data: OpenStreetMap contributors.