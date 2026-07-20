from data.database import road_network
from .common import calculate_path_cost


def run_bfs(start, goal):
    """Breadth-First Search (Uninformed)"""
    queue = [[start]]
    visited = set()
    nodes_explored = 0

    while queue:
        path = queue.pop(0)
        node = path[-1]

        if node not in visited:
            visited.add(node)
            nodes_explored += 1

            if node == goal:
                cost = calculate_path_cost(path)
                return path, cost, nodes_explored

            for neighbor in road_network.get(node, {}):
                new_path = list(path)
                new_path.append(neighbor)
                queue.append(new_path)

    return None, 0, nodes_explored
