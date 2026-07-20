from data.database import road_network, heuristics
from .common import calculate_path_cost


def run_hill_climbing(start, goal):
    """Hill Climbing (Local Search based on Heuristics)"""
    current = start
    path = [current]
    nodes_explored = 1

    while current != goal:
        neighbors = road_network.get(current, {})
        if not neighbors:
            return None, 0, nodes_explored

        best_neighbor = None
        best_h = float('inf')

        for neighbor in neighbors:
            h = heuristics.get(neighbor, float('inf'))
            if h < best_h:
                best_h = h
                best_neighbor = neighbor

        current_h = heuristics.get(current, float('inf'))
        if best_h >= current_h:
            return None, 0, nodes_explored

        current = best_neighbor
        path.append(current)
        nodes_explored += 1

    cost = calculate_path_cost(path)
    return path, cost, nodes_explored
