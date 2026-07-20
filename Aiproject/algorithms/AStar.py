import heapq
from data.database import road_network, heuristics


def run_astar(start, goal):
    """A* Search (Informed)"""
    queue = [(heuristics.get(start, 0), 0, [start])]
    visited = set()
    nodes_explored = 0

    while queue:
        estimated_total, cost, path = heapq.heappop(queue)
        node = path[-1]

        if node not in visited:
            visited.add(node)
            nodes_explored += 1

            if node == goal:
                return path, cost, nodes_explored

            for neighbor, weight in road_network.get(node, {}).items():
                if neighbor not in visited:
                    new_cost = cost + weight
                    priority = new_cost + heuristics.get(neighbor, 0)
                    heapq.heappush(queue, (priority, new_cost, path + [neighbor]))

    return None, 0, nodes_explored
