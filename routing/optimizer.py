def plan_fuel_stops(stations, total_miles, max_range=500, mpg=10):
    near_start = [s for s in stations if s["mile"] <= 25]
    if not near_start:
        raise ValueError("No fuel station found near the start.")

    current = dict(min(near_start, key=lambda s: s["price"]), mile=0.0)
        
    cheapest = {}
    for s in stations:
        if 25 < s["mile"] < total_miles:
            section = int(s["mile"] // 100)
            if section not in cheapest or s["price"] < cheapest[section]["price"]:
                cheapest[section] = s
    ahead = sorted(cheapest.values(), key=lambda s: s["mile"])

    fuel = 0.0  # fuel in the tank, measured in miles
    total_cost = 0.0
    stops = []

    while True:
        pos = current["mile"]
        reachable = [s for s in ahead if pos < s["mile"] <= pos + max_range]
        cheaper = next(
            (s for s in reachable if s["price"] < current["price"]), None
        )

        if cheaper:  # buy just enough to get to the cheaper station
            target, need = cheaper, cheaper["mile"] - pos
        elif total_miles - pos <= max_range:  # buy just enough to finish
            target, need = None, total_miles - pos
        elif reachable:  # fill up, then go to the best station in range
            target, need = min(reachable, key=lambda s: s["price"]), max_range
        else:
            raise ValueError("No fuel station within range on this route.")

        buy = max(need - fuel, 0)
        if buy > 0:
            gallons = buy / mpg
            cost = gallons * current["price"]
            total_cost += cost
            stops.append({
                **current,
                "city": current["city"].strip(),
                "gallons": round(gallons, 2),
                "cost": round(cost, 2),
            })

        end = target["mile"] if target else total_miles
        fuel += buy - (end - pos)
        if target is None:
            return stops, round(total_cost, 2)
        current = target