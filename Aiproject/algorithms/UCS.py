import heapq
from data.database import road_network


def run_ucs(start, goal):
    """Uniform Cost Search (Cost-Based)"""
    queue = [(0, [start])]
    visited = set()
    nodes_explored = 0

    while queue:
        cost, path = heapq.heappop(queue)
        node = path[-1]

        if node not in visited:
            visited.add(node)
            nodes_explored += 1

            if node == goal:
                return path, cost, nodes_explored

            for neighbor, weight in road_network.get(node, {}).items():
                if neighbor not in visited:
                    heapq.heappush(queue, (cost + weight, path + [neighbor]))

    return None, 0, nodes_explored
