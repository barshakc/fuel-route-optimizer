from hashlib import md5

import requests
from django.core.cache import cache
from django.http import JsonResponse

from .optimizer import plan_fuel_stops
from .services import find_location, get_route, stations_along_route


def health_check(request):
    return JsonResponse({"status": "ok"})


def build_plan(start, finish):
    key = md5(f"{start}|{finish}".lower().encode()).hexdigest()
    plan = cache.get(key)
    if plan:
        return plan

    miles, points = get_route(find_location(start), find_location(finish))
    stops, total = plan_fuel_stops(stations_along_route(points, miles), miles)

    plan = {
        "start": start,
        "finish": finish,
        "distance_miles": round(miles, 1),
        "total_gallons": round(miles / 10, 2),
        "total_fuel_cost": total,
        "fuel_stops": stops,
        # every 10th point keeps the response small
        "route": {
            "type": "LineString",
            "coordinates": points[::10] + [points[-1]],
        },
    }
    cache.set(key, plan, 3600)
    return plan


def route_plan(request):
    start = request.GET.get("start", "").strip()
    finish = request.GET.get("finish", "").strip()
    if not start or not finish:
        return JsonResponse({"error": "Provide start and finish."}, status=400)

    try:
        return JsonResponse(build_plan(start, finish))
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)
    except requests.RequestException:
        return JsonResponse({"error": "Routing service unavailable."}, status=502)