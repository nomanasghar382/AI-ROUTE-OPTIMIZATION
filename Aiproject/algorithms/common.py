from data.database import road_network


def calculate_path_cost(path):
    """Calculates total distance of a given path."""
    cost = 0
    for i in range(len(path) - 1):
        cost += road_network[path[i]][path[i + 1]]
    return cost


def calculate_expenses(distance, mileage, petrol_price):
    """Estimates fuel consumption and cost."""
    if mileage <= 0:
        return 0, 0
    fuel_consumed = distance / mileage
    total_cost = fuel_consumed * petrol_price
    return round(fuel_consumed, 2), round(total_cost, 2)
