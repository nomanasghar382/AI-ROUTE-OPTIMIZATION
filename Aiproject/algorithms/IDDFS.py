from data.database import road_network
from .common import calculate_path_cost


def run_iddfs(start, goal, max_depth=20):
    """Iterative Deepening DFS (Uninformed)"""

    def dls(current_node, current_goal, depth_limit, current_path, current_visited):
        nonlocal nodes_explored
        nodes_explored += 1
        current_visited.add(current_node)

        if current_node == current_goal:
            return current_path

        if depth_limit <= 0:
            return None

        for neighbor in road_network.get(current_node, {}):
            if neighbor not in current_visited:
                result = dls(
                    neighbor, current_goal, depth_limit - 1,
                    current_path + [neighbor], current_visited.copy()
                )
                if result is not None:
                    return result
        return None

    nodes_explored = 0

    for depth in range(max_depth):
        visited = set()
        result_path = dls(start, goal, depth, [start], visited)

        if result_path is not None:
            cost = calculate_path_cost(result_path)
            return result_path, cost, nodes_explored

    return None, 0, nodes_explored
