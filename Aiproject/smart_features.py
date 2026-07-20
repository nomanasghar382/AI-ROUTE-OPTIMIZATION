"""Real-life trip planning calculations for the AI Route Optimization System."""
from __future__ import annotations

from dataclasses import dataclass, asdict, field
import heapq

from data.database import FULL_ROAD_NETWORK, get_road_info

VEHICLES = {
    "Bike": {"mileage": 40.0, "speed": 55.0, "load_factor": 0.02},
    "Car": {"mileage": 15.0, "speed": 80.0, "load_factor": 0.035},
    "Bus": {"mileage": 5.0, "speed": 65.0, "load_factor": 0.05},
    "Truck": {"mileage": 4.0, "speed": 55.0, "load_factor": 0.07},
    "Electric Vehicle": {"mileage": 6.0, "speed": 80.0, "load_factor": 0.025},
}
TRAFFIC_FACTORS = {"Light": 1.0, "Moderate": 1.22, "Heavy": 1.55}
WEATHER_FACTORS = {"Clear": 1.0, "Rain": 1.18, "Fog": 1.35, "Snow": 1.65, "Storm": 1.80}
ROAD_FACTORS = {"Good": 1.0, "Damaged": 1.28, "Under Construction": 1.55, "Closed": 999.0}
ROAD_SPEED = {"Motorway": 110.0, "Highway": 85.0, "Local Road": 55.0}
TOLL_PER_KM = {"Motorway": 3.2, "Highway": 0.6, "Local Road": 0.0}

PASSENGER_TRANSPORT = {
    "Local Transport": {
        "label": "Local Transport (Wagon / Coaster)",
        "description": "Budget intercity travel via wagon, coaster or mini bus.",
        "fare_per_km": 4.5,
        "base_fare": 180.0,
        "speed_factor": 1.35,
        "comfort": "Basic",
        "operator": "Local operators / General Bus Stand",
    },
    "Daewoo Bus": {
        "label": "Daewoo Bus (AC Intercity)",
        "description": "Scheduled AC service similar to Daewoo or Faisal Movers.",
        "fare_per_km": 9.0,
        "base_fare": 450.0,
        "speed_factor": 1.15,
        "comfort": "Standard AC",
        "operator": "Daewoo / Faisal Movers style",
    },
    "High Standard Vehicle": {
        "label": "High Standard Vehicle (Premium Coach)",
        "description": "Premium AC coach, business van or executive transport.",
        "fare_per_km": 18.0,
        "base_fare": 1200.0,
        "speed_factor": 1.0,
        "comfort": "Premium AC",
        "operator": "Premium / Business Coach",
    },
}

# Known rest / service areas on major Pakistani intercity corridors.
REST_AREAS = {
    "Islamabad": {
        "name": "Islamabad Motorway Service Area",
        "type": "Motorway Rest Stop",
        "facilities": "Fuel, Restaurant, Prayer Area, ATM, Washroom",
    },
    "Rawalpindi": {
        "name": "Rawalpindi GT Road Stop",
        "type": "City Transit Stop",
        "facilities": "Food Court, Pharmacy, Washroom, Local Transport",
    },
    "Hasan Abdal": {
        "name": "Hasan Abdal M-1 Service Plaza",
        "type": "Motorway Rest Stop",
        "facilities": "Fuel, Tea Shop, Prayer Area, Washroom",
    },
    "Haripur": {
        "name": "Haripur Hazara Motorway Stop",
        "type": "Motorway Rest Stop",
        "facilities": "Restaurant, Fuel, Washroom, Rest Area",
    },
    "Abbottabad": {
        "name": "Abbottabad City Rest Point",
        "type": "City Rest Stop",
        "facilities": "Hotel, Restaurant, Hospital, ATM",
    },
    "Mansehra": {
        "name": "Mansehra Highway Service Point",
        "type": "Highway Stop",
        "facilities": "Fuel, Restaurant, Tyre Shop, Washroom",
    },
    "Peshawar": {
        "name": "Peshawar Ring Road Transit Hub",
        "type": "City Transit Stop",
        "facilities": "Daewoo Terminal, Food, ATM, Washroom",
    },
    "Nowshera": {
        "name": "Nowshera M-1 Junction Stop",
        "type": "Motorway Rest Stop",
        "facilities": "Fuel, Snacks, Prayer Area, Washroom",
    },
    "Lahore": {
        "name": "Lahore Thokar / Motorway Terminal",
        "type": "City Transit Stop",
        "facilities": "Daewoo Terminal, Fuel, Hotel, Restaurant, ATM",
    },
    "Gujranwala": {
        "name": "Gujranwala Bypass Service Stop",
        "type": "Highway Stop",
        "facilities": "Restaurant, Fuel, Washroom, Local Transport",
    },
    "Faisalabad": {
        "name": "Faisalabad Interchange Rest Area",
        "type": "Highway Stop",
        "facilities": "Food, Fuel, Pharmacy, Washroom",
    },
    "Multan": {
        "name": "Multan M-4 Service Plaza",
        "type": "Motorway Rest Stop",
        "facilities": "Fuel, Restaurant, Hotel, Prayer Area, ATM",
    },
    "Sukkur": {
        "name": "Sukkur Indus Highway Stop",
        "type": "Highway Stop",
        "facilities": "Restaurant, Fuel, Washroom, Rest Area",
    },
    "Hyderabad": {
        "name": "Hyderabad M-9 Service Point",
        "type": "Motorway Rest Stop",
        "facilities": "Fuel, Food Court, ATM, Washroom",
    },
    "Karachi": {
        "name": "Karachi Northern Bypass Terminal",
        "type": "City Transit Stop",
        "facilities": "Daewoo Terminal, Hotel, Restaurant, ATM, Washroom",
    },
    "Murree": {
        "name": "Murree Expressway Viewpoint Stop",
        "type": "Hill Station Stop",
        "facilities": "Restaurant, Tea, Washroom, Parking",
    },
    "Chakwal": {
        "name": "Chakwal GT Road Rest Point",
        "type": "Highway Stop",
        "facilities": "Fuel, Food, Tyre Shop, Washroom",
    },
    "Sahiwal": {
        "name": "Sahiwal Highway Service Stop",
        "type": "Highway Stop",
        "facilities": "Restaurant, Fuel, Washroom",
    },
    "Bahawalpur": {
        "name": "Bahawalpur Southern Corridor Stop",
        "type": "Highway Stop",
        "facilities": "Food, Fuel, Hotel, Washroom",
    },
    "Quetta": {
        "name": "Quetta Regional Transit Stop",
        "type": "City Transit Stop",
        "facilities": "Restaurant, Fuel, Hospital, ATM",
    },
}


@dataclass
class RestAreaInfo:
    stop_number: int
    city: str
    distance_from_start_km: float
    rest_area_name: str
    stop_type: str
    facilities: str
    suggested_break: str
    segment_from: str
    segment_to: str


@dataclass
class TransportOption:
    mode: str
    label: str
    description: str
    comfort: str
    operator: str
    fare_per_passenger: float
    total_fare: float
    estimated_hours: float
    budget_status: str
    recommended: bool = False


@dataclass
class TripPlan:
    distance_km: float
    travel_minutes: float
    fuel_litres: float
    fuel_cost: float
    toll_cost: float
    total_cost: float
    warnings: list[str]
    rest_stops: list[str]
    budget_status: str
    departure: str
    passenger_fare: float = 0.0
    transport_mode: str = ""
    transport_budget_status: str = ""
    detailed_rest_areas: list[RestAreaInfo] = field(default_factory=list)
    transport_options: list[TransportOption] = field(default_factory=list)

    def as_dict(self):
        return asdict(self)


def _path_distance(path: list[str], round_trip: bool = False) -> float:
    distance = sum(FULL_ROAD_NETWORK[a][b] for a, b in zip(path, path[1:]))
    return distance * 2 if round_trip else distance


def get_route_rest_areas(path: list[str], break_every_km: float = 120.0) -> list[RestAreaInfo]:
    """Return detailed stop/rest-area information along the selected route."""
    if not path or len(path) < 2:
        return []

    stops: list[RestAreaInfo] = []
    cumulative = 0.0
    next_break_at = break_every_km
    stop_number = 0

    for index, (segment_from, segment_to) in enumerate(zip(path, path[1:]), start=1):
        segment_distance = FULL_ROAD_NETWORK[segment_from][segment_to]
        cumulative += segment_distance

        city = segment_to
        area = REST_AREAS.get(city, {
            "name": f"{city} Roadside Stop",
            "type": "General Rest Point",
            "facilities": "Tea, Washroom, Local Shop",
        })

        is_major_city = city in REST_AREAS
        needs_break = cumulative >= next_break_at
        is_destination = index == len(path) - 1

        if is_major_city or needs_break or is_destination:
            stop_number += 1
            if needs_break:
                suggested = "Recommended break (120+ km driving)"
                next_break_at += break_every_km
            elif is_destination:
                suggested = "Destination arrival point"
            else:
                suggested = "Useful refreshment stop"

            stops.append(RestAreaInfo(
                stop_number=stop_number,
                city=city,
                distance_from_start_km=round(cumulative, 1),
                rest_area_name=area["name"],
                stop_type=area["type"],
                facilities=area["facilities"],
                suggested_break=suggested,
                segment_from=segment_from,
                segment_to=segment_to,
            ))

    return stops


def calculate_passenger_fare(distance_km: float, passengers: int, mode: str, round_trip: bool = False) -> float:
    profile = PASSENGER_TRANSPORT[mode]
    total_distance = distance_km * 2 if round_trip else distance_km
    per_passenger = profile["base_fare"] + (total_distance * profile["fare_per_km"])
    return round(per_passenger * max(passengers, 1), 2)


def compare_transport_options(
    path: list[str],
    passengers: int = 1,
    budget: float = 0.0,
    traffic: str = "Moderate",
    weather: str = "Clear",
    road_condition: str = "Good",
    departure_hour: int = 9,
    round_trip: bool = False,
) -> list[TransportOption]:
    """Compare local, Daewoo and premium transport against passenger budget."""
    distance = _path_distance(path, round_trip=round_trip)
    base_hours = sum(
        edge_time_hours(a, b, FULL_ROAD_NETWORK[a][b], "Car", traffic, weather, road_condition, departure_hour)
        for a, b in zip(path, path[1:])
    )
    if round_trip:
        base_hours *= 2

    affordable = []
    options: list[TransportOption] = []

    for mode, profile in PASSENGER_TRANSPORT.items():
        total_fare = calculate_passenger_fare(distance, passengers, mode, round_trip=round_trip)
        per_passenger = round(total_fare / max(passengers, 1), 2)
        estimated_hours = round(base_hours * profile["speed_factor"], 2)

        if budget <= 0:
            budget_status = "No budget set"
        elif total_fare <= budget:
            budget_status = "Within budget"
            affordable.append(mode)
        else:
            budget_status = f"Over budget by {total_fare - budget:,.0f} PKR"

        options.append(TransportOption(
            mode=mode,
            label=profile["label"],
            description=profile["description"],
            comfort=profile["comfort"],
            operator=profile["operator"],
            fare_per_passenger=per_passenger,
            total_fare=total_fare,
            estimated_hours=estimated_hours,
            budget_status=budget_status,
        ))

    if affordable:
        cheapest = min(affordable, key=lambda m: calculate_passenger_fare(distance, passengers, m, round_trip))
        for option in options:
            if option.mode == cheapest:
                option.recommended = True
    elif budget > 0:
        cheapest = min(options, key=lambda item: item.total_fare)
        cheapest.recommended = True

    return options


def recommend_transport_mode(
    path: list[str],
    passengers: int = 1,
    budget: float = 0.0,
    preferred_mode: str | None = None,
    round_trip: bool = False,
) -> str:
    options = compare_transport_options(path, passengers, budget, round_trip=round_trip)
    if preferred_mode in PASSENGER_TRANSPORT:
        selected = next((item for item in options if item.mode == preferred_mode), None)
        if selected and (budget <= 0 or selected.total_fare <= budget):
            return preferred_mode
    recommended = next((item.mode for item in options if item.recommended), "Daewoo Bus")
    return recommended


def edge_time_hours(a: str, b: str, distance: float, vehicle: str, traffic: str, weather: str,
                      road_condition: str, departure_hour: int, transport_mode: str | None = None) -> float:
    info = get_road_info(a, b)
    speed = min(VEHICLES[vehicle]["speed"], ROAD_SPEED.get(info["type"], 55.0))
    if transport_mode in PASSENGER_TRANSPORT:
        speed = speed / PASSENGER_TRANSPORT[transport_mode]["speed_factor"]
    peak = 1.20 if departure_hour in range(7, 10) or departure_hour in range(16, 20) else 1.0
    night = 1.10 if departure_hour >= 22 or departure_hour <= 5 else 1.0
    factor = TRAFFIC_FACTORS[traffic] * WEATHER_FACTORS[weather] * ROAD_FACTORS[road_condition] * peak * night
    return distance / max(speed, 1.0) * factor


def calculate_trip(path, vehicle="Car", traffic="Moderate", weather="Clear", road_condition="Good",
                   fuel_price=280.0, mileage=None, passengers=1, luggage_kg=0.0, budget=0.0,
                   departure_hour=9, round_trip=False, transport_mode: str = "Daewoo Bus",
                   use_passenger_transport: bool = False):
    distance = _path_distance(path, round_trip=round_trip)
    base_mileage = float(mileage or VEHICLES[vehicle]["mileage"])
    load = max(0, passengers - 1) * 0.018 + max(0.0, luggage_kg) / 100.0 * VEHICLES[vehicle]["load_factor"]
    effective_mileage = max(base_mileage * (1.0 - min(load, 0.35)), 0.5)
    hours = sum(
        edge_time_hours(
            a, b, FULL_ROAD_NETWORK[a][b], vehicle, traffic, weather, road_condition,
            departure_hour, transport_mode if use_passenger_transport else None,
        )
        for a, b in zip(path, path[1:])
    )
    if round_trip:
        hours *= 2

    fuel = distance / effective_mileage
    fuel_cost = fuel * fuel_price
    toll = sum(
        FULL_ROAD_NETWORK[a][b] * TOLL_PER_KM.get(get_road_info(a, b)["type"], 0)
        for a, b in zip(path, path[1:])
    )
    if round_trip:
        toll *= 2

    if transport_mode not in PASSENGER_TRANSPORT:
        transport_mode = recommend_transport_mode(path, passengers, budget, transport_mode, round_trip)

    transport_options = compare_transport_options(
        path, passengers, budget, traffic, weather, road_condition, departure_hour, round_trip,
    )
    passenger_fare = calculate_passenger_fare(distance, passengers, transport_mode, round_trip=round_trip)
    selected_transport = next((item for item in transport_options if item.mode == transport_mode), None)
    transport_budget_status = selected_transport.budget_status if selected_transport else "No budget set"

    warnings = []
    if road_condition == "Closed":
        warnings.append("Selected road condition is Closed; travel is not recommended.")
    if weather in {"Fog", "Snow", "Storm"}:
        warnings.append(f"High-risk weather: {weather}. Drive slowly and check official alerts.")
    if traffic == "Heavy":
        warnings.append("Heavy traffic may cause major delays.")
    if hours >= 6:
        warnings.append("Long journey: schedule breaks and avoid driver fatigue.")
    if use_passenger_transport and budget > 0 and passenger_fare > budget:
        warnings.append(
            f"Selected {transport_mode} exceeds budget. Consider Local Transport or increase budget."
        )

    detailed_rest_areas = get_route_rest_areas(path)
    stops = [
        f"Stop {area.stop_number}: {area.city} — {area.rest_area_name} ({area.facilities})"
        for area in detailed_rest_areas
    ]

    vehicle_total = fuel_cost + toll
    total = passenger_fare if use_passenger_transport else vehicle_total
    budget_status = "No budget set" if budget <= 0 else (
        "Within budget" if total <= budget else f"Over budget by {total - budget:,.0f} PKR"
    )

    return TripPlan(
        round(distance, 1),
        round(hours * 60, 1),
        round(fuel, 2),
        round(fuel_cost, 2),
        round(toll, 2),
        round(total, 2),
        warnings,
        stops,
        budget_status,
        f"{departure_hour:02d}:00",
        passenger_fare=passenger_fare,
        transport_mode=transport_mode,
        transport_budget_status=transport_budget_status,
        detailed_rest_areas=detailed_rest_areas,
        transport_options=transport_options,
    )


def alternative_routes(start, goal, limit=3):
    """Return up to three loop-free routes ordered by distance."""
    heap = [(0.0, [start])]
    results = []
    seen_paths = set()
    while heap and len(results) < limit:
        cost, path = heapq.heappop(heap)
        node = path[-1]
        if node == goal:
            key = tuple(path)
            if key not in seen_paths:
                results.append((path, cost))
                seen_paths.add(key)
            continue
        for neighbor, weight in FULL_ROAD_NETWORK.get(node, {}).items():
            if neighbor not in path and len(path) < 18:
                heapq.heappush(heap, (cost + weight, path + [neighbor]))
    return results


def smart_algorithm(priority: str, network_size: int) -> str:
    if priority in {"Shortest", "Cheapest", "Fastest"}:
        return "A*" if network_size > 20 else "UCS"
    return "BFS"
