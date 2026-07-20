from data.database import road_network
from .common import calculate_path_cost


def run_dfs(start, goal):
    """Depth-First Search (Uninformed)"""
    stack = [[start]]
    visited = set()
    nodes_explored = 0

    while stack:
        path = stack.pop()
        node = path[-1]

        if node not in visited:
            visited.add(node)
            nodes_explored += 1

            if node == goal:
                cost = calculate_path_cost(path)
                return path, cost, nodes_explored

            neighbors = list(road_network.get(node, {}).keys())
            for neighbor in reversed(neighbors):
                if neighbor not in visited:
                    stack.append(path + [neighbor])

    return None, 0, nodes_explored
